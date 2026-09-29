"""Build an SFZ patch from single-note samples, calibrated region by region.

The patch the render plays is GENERATED, from measurements, because what a sample set gets
wrong by default is measurable.

**Level.** Sample sets are not level-matched. The VPO cello this work replaced answered one
CC1 with levels spanning 12.1 dB -- the top of the instrument 12 dB louder than the bottom --
which the operator heard at once as *"you're trying to separate the voices by making the
soprano half louder"* (2026-09-18); the Philharmonia takes that replaced it differ by take
as well as by key -- a "0.25 s" forte can sit 25-35 dB under its own body for 300 ms while
the bow leans in (``tools/build_philharmonia_cello_patch.py``).
Every region therefore carries a ``volume`` that brings its own measured loudness to the
median of its population, so register balance is a musical decision rather than an artefact
of which note happened to be recorded loudest.

**Pitch.** Real playing is not equal temperament, and a sample set carries the player's
intonation: measured, the Philharmonia cello's 738 prepared takes sit between -71 and +44
cents of A440, nine in ten between -22 and +13. Every region carries a ``tune`` that
cancels its own measured offset, so the temperament (``publisher.sfz_temper``) is laid on an
instrument in tune with itself rather than on a drift.

**Dynamics are LAYERS**, crossfaded on the dynamic CC: a real cello changes timbre with bow
pressure, and one layer under a gain curve is the flat sound no change of loudness escapes.

**Articulations are SWITCHES.** A region may declare a switch key, so one patch can hold a
short bow and a sustained one and let the render choose per note -- which is what a figure of
100 ms notes needs, and what no amount of shaping a long sample can imitate.
"""
from dataclasses import dataclass

# Equal POWER, not equal gain. Two dynamic layers are different takes, so they are
# uncorrelated: summed at half gain each they land 3 dB down, and a phrase sweeping the
# controller dips at every crossover. Powers add, so a power curve keeps the level flat
# across the handover.
_XF_CURVE: str = "power"
# The most a calibration may move one sample. Past this it is not a level outlier but a
# different recording (a note played as a slow swell, say), and the caller is told.
MAX_TRIM_DB: float = 12.0


@dataclass(frozen=True)
class Region:
    """One sample, on one key, in one dynamic band of one articulation."""

    sample: str
    key: int
    cents: float                        # measured; the region cancels it
    loudness_db: float                  # measured; the region levels it to its median
    fade_in: tuple[int, int]            # dynamic-CC values over which this band arrives
    fade_out: tuple[int, int] | None    # ... and leaves; None = it is the top band
    switch_key: int | None = None       # the articulation switch, or None where none is used
    offset: int = 0                     # frame to start at (0 = the sample's own start)

    def lines(self, median_db: float, dynamic_cc: int) -> list[str]:
        """This region as SFZ, levelled to *median_db*."""
        wanted: float = median_db - self.loudness_db
        volume: float = round(max(-MAX_TRIM_DB, min(MAX_TRIM_DB, wanted)), 2)
        out: list[str] = [
            "<region>",
            f"sample={self.sample}",
            f"pitch_keycenter={self.key}",
            f"lokey={self.key}",
            f"hikey={self.key}",
            f"tune={round(-self.cents):d}",
            f"volume={volume:g}",
            f"xfin_locc{dynamic_cc}={self.fade_in[0]}",
            f"xfin_hicc{dynamic_cc}={self.fade_in[1]}",
        ]
        if self.fade_out is not None:
            out += [f"xfout_locc{dynamic_cc}={self.fade_out[0]}",
                    f"xfout_hicc{dynamic_cc}={self.fade_out[1]}"]
        if self.offset:
            out.append(f"offset={self.offset:d}")
        if self.switch_key is not None:
            out.append(f"sw_last={self.switch_key}")
        return out + [""]


Band = tuple[tuple[int, int], tuple[int, int] | None]


def bands(count: int, span: tuple[int, int], overlap: int) -> list[Band]:
    """*count* crossfaded dynamic bands across *span* of the dynamic CC, as (fade_in,
    fade_out) pairs.

    Computed per key, not once for the patch, because which dynamics a library recorded
    varies note by note: a key with three of them should still travel the whole dynamic range
    rather than fall silent where the fourth would have been."""
    assert count >= 1, "a key needs at least one dynamic band"
    low, high = span
    assert low < high, f"a dynamic span must ascend, got {span}"
    if count == 1:
        return [((0, 0), None)]
    step: float = (high - low) / count
    out: list[Band] = []
    for index in range(count):
        start: int = round(low + index * step)
        stop: int = round(low + (index + 1) * step)
        # The quietest band arrives at ZERO, not at the bottom of the span: a region that
        # fades in at 20 is silent at CC 0, so an instrument whose bands all start inside the
        # span says nothing at all to a caller that sends no CC -- which is exactly what the
        # temperament probe does, and how this was found (40 of 40 probe notes unreadable).
        fade_in: tuple[int, int] = ((0, 0) if index == 0
                                    else (start - overlap, start + overlap))
        fade_out: tuple[int, int] | None = (None if index == count - 1
                                            else (stop - overlap, stop + overlap))
        out.append((fade_in, fade_out))
    return out


def clamped(regions: list[Region], median_db: float) -> list[Region]:
    """The regions whose correction the bound bites into -- what the caller reports."""
    return [r for r in regions if abs(median_db - r.loudness_db) > MAX_TRIM_DB]


def patch_text(*, header: list[str], groups: list[tuple[list[str], list[Region]]],
               medians: dict[str, float], dynamic_cc: int,
               switch_range: tuple[int, int] | None = None) -> str:
    """The whole patch: a ``<control>`` header, then one ``<group>`` per articulation with
    its regions. ``medians`` maps each region's sample name to the level its population is
    levelled to, so one patch can hold populations recorded at different levels."""
    assert groups, "a patch needs at least one group"
    out: list[str] = [f"// {line}" for line in header]
    out += ["", "<control>", f"xf_cccurve={_XF_CURVE}", ""]
    for opcodes, regions in groups:
        assert regions, "a group with no regions would be dead text"
        out += ["<group>", *opcodes]
        if switch_range is not None:
            out += [f"sw_lokey={switch_range[0]}", f"sw_hikey={switch_range[1]}"]
        out.append("")
        for region in sorted(regions, key=lambda r: (r.key, r.fade_in)):
            assert region.sample in medians, f"no median level for {region.sample}"
            out += region.lines(medians[region.sample], dynamic_cc)
    return "\n".join(out).rstrip("\n") + "\n"
