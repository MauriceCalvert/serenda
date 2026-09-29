# lawcheck: M008 sample-measurement/build tool -- a flat list of single-purpose measurements
# (onset, loudness, take selection) over a wall of measured calibration constants; cutting it
# at a statement count would scatter each measurement away from the patch it builds
r"""Build the Philharmonia cello patch: a short bow and a sustained one, calibrated.

    .venv\Scripts\python.exe tools\build_philharmonia_cello_patch.py --notes P:\Philharmonia\Cello

Reads the decoded samples written by ``tools/prepare_philharmonia_cello.py`` and their
measured pitch, measures each one's loudness, and writes ``cello-philharmonia.sfz`` beside
them.

The library records the same pitch at four LENGTHS, so the patch holds two articulations and
the render picks per note: the SHORT bow (the 0.25 s takes, falling back to 0.5 s) for a note
the performance plays short, and the SUSTAINED bow (1 s, falling back to 1.5 s) for one it
holds. That is the thing the VPO cello it replaced could not do -- its every note was a long
one, and a figure of 100 ms notes heard only the front of it.

Within each articulation, the dynamics the library recorded for that key are laid across the
dynamic CC as crossfaded bands, so loudness moves timbre. Every region is levelled to the
median of its own dynamic (across both articulations, so a switch never jumps in level) and
tuned by its own measured offset.
"""
import argparse
import logging
import statistics
from collections import defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
import yaml

from publisher.sfz_build import (
    Band, MAX_TRIM_DB, Region, bands, clamped, patch_text)

# The two articulations, and which recorded lengths serve each, best first.
_SUSTAINED: str = "sustained"
_ARTICULATIONS: tuple[tuple[str, tuple[str, ...], int], ...] = (
    ("short bow", ("025", "05"), 25),
    (_SUSTAINED, ("1", "15"), 24),
)
# The dynamic SLOTS, quietest first: the same four on every key, so one CC value means one
# dynamic everywhere. The library also recorded `piano`, for 30 of 738 samples; it is left out
# on purpose. Taken as a fifth slot it appeared on 18 keys and not the rest, which both moved
# the band boundaries from key to key and -- because a level taken from a subset of keys is a
# level for those keys, not for that dynamic -- landed 3 dB LOUDER than mezzo-piano, so the
# loudness went up, down, up as a phrase swept the controller. Operator, hearing it: "ghastly,
# the note volumes are all over the place".
_DYNAMICS: tuple[str, ...] = ("pianissimo", "mezzo-piano", "forte", "fortissimo")
# The least a slot must stand above the one below it. The slots are levelled to their own
# measured medians, but a dynamic ladder that does not ascend is not a dynamic ladder, so a
# median that fails this is lifted to it and the lift is reported.
_MIN_SLOT_STEP_DB: float = 2.0
_DYNAMIC_CC: int = 1
# Where the dynamic bands sit on that CC, and how far they overlap. The humanised curve rides
# CC1 between 54 and 85 on this genre, so the bands are placed across a span it actually
# visits rather than across the nominal 0..127.
_BAND_SPAN: tuple[int, int] = (20, 110)
_BAND_OVERLAP: int = 12
_LOW, _HIGH = 36, 76
_GROUP: tuple[str, ...] = (
    # The recorded attack is left alone -- a bowed note's first 20-100 ms is what names the
    # instrument (bowed_string_dynamics.md section 3) and these takes were played at the
    # length they are used at, so there is nothing to skip past.
    "ampeg_attack=0",
    "ampeg_release=0.4",
    "amp_veltrack=0",
    "loop_mode=no_loop",
    "volume=-12",
)
_FRAME_S: float = 0.02
_SOUNDING_BELOW_PEAK_DB: float = 20.0
# Where a region starts, and over how long its level is read. Both answer the same fact: what
# the ear gets of a note of this music is its FRONT (the median note was 104 ms under the 0.38
# staccato fill this was calibrated with on 2026-09-19; under the shipped 0.85 a 59 bpm
# sixteenth sounds ~215 ms), so what matters is the first fraction of a second of whatever
# the sampler plays. These takes do not begin there -- measured, a "0.25 s" forte can sit 25
# to 35 dB under its own body for 300 ms while the bow leans in, so a 100 ms note off it plays
# almost nothing and the next note off a take that speaks at once is 20 dB louder. That is the
# "volumes all over the place".
# Where a region starts: a fixed PRE-ROLL before the note reaches full tone.
#
# Both ends of this were tried and both are wrong. Starting where the note has fully spoken
# gives an onset of loudness and nothing else -- operator: "the attack is volume only, no bow
# bite" -- because the bow's noise lives in the rise, not at the top of it. Starting where the
# sound first leaves the room floor keeps the bite but not a usable instrument: these takes
# rise over anything from 10 ms to 300 ms, so the same played window catches a different part
# of a different shape on every key, and the corrections ran past 20 dB.
#
# A fixed pre-roll aligns them: every note arrives with the same short rise into its body,
# whatever the take did before. Measured over 80 takes at 0/40/80/120/200 ms, 80 ms is the
# knee -- it buys +7 dB of attack noise over starting at the body, for 1.7 dB of extra level
# spread; 120 ms buys 2 dB more bite for 3 dB more spread.
_BODY_BELOW_PEAK_DB: float = 10.0
_PRE_ROLL_S: float = 0.08
# And the level is read over the FRONT of a note. The window was sized on 2026-09-19 under the
# 0.38 staccato fill then in force (the approved fill of the earlier cello patches), when a
# sixteenth sounded 96 ms of its 254 and the median note 104 ms. The shipped fills (staccato
# and default 0.85, data/humanisation/mix/cello.yaml) sound a 59 bpm sixteenth for ~215 ms,
# so 150 ms now reads its first two-thirds -- the stroke and the early body. The patch on
# disk, and the certificate that hashes it, were built with it.
_PLAYED_WINDOW_S: float = 0.15
logger: logging.Logger = logging.getLogger("build_philharmonia_cello_patch")


def _speaks_at(mono: np.ndarray, rate: int) -> int:
    """The frame a region starts at: ``_PRE_ROLL_S`` before this note reaches its body."""
    frame: int = int(_FRAME_S * rate)
    levels: np.ndarray = 20.0 * np.log10(np.maximum(np.array(
        [float(np.sqrt(np.mean(mono[i:i + frame] ** 2)))
         for i in range(0, max(len(mono) - frame, 1), frame)]), 1e-12))
    body: float = float(np.median(levels[levels > levels.max() - _SOUNDING_BELOW_PEAK_DB]))
    arrived: np.ndarray = np.flatnonzero(levels >= body - _BODY_BELOW_PEAK_DB)
    at_body: int = int(arrived[0]) * frame if len(arrived) else 0
    return max(0, at_body - int(_PRE_ROLL_S * rate))


def _played(path: Path) -> tuple[float, int]:
    """(how loud this region plays, the frame it starts at).

    The level is read over ``_PLAYED_WINDOW_S`` FROM the start, not over the whole sample:
    the quantity to match key to key is what the ear gets from a note of this music's length,
    and a metric over the whole file matches the averages of recordings whose shapes differ.
    Plain energy, never A-weighted -- the ear's weighting drops 25 dB at the cello's bottom C,
    so matching perceived loudness would lift the C string into something no cello does."""
    samples, rate = sf.read(path, dtype="float32", always_2d=True)
    mono: np.ndarray = samples.mean(axis=1)
    offset: int = _speaks_at(mono, rate)
    window: np.ndarray = mono[offset:offset + int(_PLAYED_WINDOW_S * rate)]
    assert len(window), f"{path.name} has nothing to play after its start"
    return 20.0 * np.log10(max(float(np.sqrt(np.mean(window ** 2))), 1e-12)), offset


def _take(notes_dir: Path, key: int, lengths: tuple[str, ...], dynamic: str) -> Path | None:
    """The sample for this key and dynamic: the first recorded length that exists."""
    for length in lengths:
        path: Path = notes_dir / f"cello-{key}-{length}-{dynamic}.wav"
        if path.is_file():
            return path
    return None


def _fill(notes_dir: Path, key: int, lengths: tuple[str, ...], dynamic: str) -> Path:
    """This key's sample for a dynamic SLOT. Its own dynamic where the library recorded it;
    failing that the nearest dynamic it did record, at the same articulation -- a substitute
    of the right length and the wrong shade, never a hole in the ladder and never a band that
    silently means something else on this key than on its neighbour."""
    own: Path | None = _take(notes_dir, key, lengths, dynamic)
    if own is not None:
        return own
    order: list[str] = sorted(_DYNAMICS, key=lambda d: abs(
        _DYNAMICS.index(d) - _DYNAMICS.index(dynamic)))
    for nearest in order:
        substitute: Path | None = _take(notes_dir, key, lengths, nearest)
        if substitute is not None:
            return substitute
    raise AssertionError(f"no sample at all for MIDI {key} at lengths {lengths}")


def _regions(notes_dir: Path, pitch: dict[str, float]) -> tuple[
        list[tuple[list[str], list[Region]]], dict[str, float], dict[str, list[Region]]]:
    """The groups, the median level of each dynamic, and the regions by dynamic."""
    by_dynamic: dict[str, list[Region]] = defaultdict(list)
    groups: list[tuple[list[str], list[Region]]] = []
    # The SAME bands on every key: one CC value must mean one dynamic across the instrument.
    spread: list[Band] = bands(len(_DYNAMICS), _BAND_SPAN, _BAND_OVERLAP)
    for name, lengths, switch in _ARTICULATIONS:
        found: list[Region] = []
        for key in range(_LOW, _HIGH + 1):
            takes: list[tuple[str, Path]] = [
                (dynamic, _fill(notes_dir, key, lengths, dynamic)) for dynamic in _DYNAMICS]
            for (dynamic, path), (fade_in, fade_out) in zip(takes, spread):
                assert path.name in pitch, f"{path.name} has no measured pitch"
                level, offset = _played(path)
                region = Region(sample=path.name, key=key, cents=pitch[path.name],
                                loudness_db=level, fade_in=fade_in, fade_out=fade_out,
                                switch_key=switch, offset=offset)
                found.append(region)
                by_dynamic[dynamic].append(region)
        logger.info("%s: %d regions over keys %d-%d", name, len(found), _LOW, _HIGH)
        # `sw_default` so the patch plays without a switch as well: the writer sends one
        # before every note, but an instrument that falls silent when nothing has been sent
        # is a trap for any other caller.
        default: str = "" if name != _SUSTAINED else f"sw_default={switch}"
        groups.append(([*_GROUP, *([default] if default else [])], found))
    medians: dict[str, float] = {}
    target: float | None = None
    for dynamic in _DYNAMICS:
        regions: list[Region] = by_dynamic[dynamic]
        middle: float = statistics.median(r.loudness_db for r in regions)
        if target is not None and middle < target + _MIN_SLOT_STEP_DB:
            logger.warning("  %-13s measures %+.1f, at or under the slot below it; lifted to "
                           "%+.1f so the ladder ascends", dynamic, middle,
                           target + _MIN_SLOT_STEP_DB)
            middle = target + _MIN_SLOT_STEP_DB
        target = middle
        medians.update({r.sample: middle for r in regions})
        logger.info("  %-13s %3d regions, recorded across %4.1f dB, levelled to %6.1f",
                    dynamic, len(regions),
                    max(r.loudness_db for r in regions) - min(r.loudness_db for r in regions),
                    middle)
        for region in clamped(regions, middle):
            logger.warning("    %s wanted %+.1f dB, bounded at %+.1f", region.sample,
                           middle - region.loudness_db, MAX_TRIM_DB)
    return groups, medians, by_dynamic


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--notes", type=Path, required=True, help="the decoded-sample folder")
    args = parser.parse_args()
    pitch_file: Path = args.notes / "pitch.yaml"
    assert pitch_file.is_file(), f"no pitch.yaml in {args.notes}; prepare the samples first"
    pitch: dict[str, float] = yaml.safe_load(pitch_file.read_text(encoding="utf-8"))
    groups, medians, _ = _regions(args.notes, pitch)
    switches: list[int] = sorted(switch for _n, _l, switch in _ARTICULATIONS)
    named: str = ", ".join(f"{switch} {name}" for name, _l, switch in _ARTICULATIONS)
    header: list[str] = [
        "GENERATED by tools/build_philharmonia_cello_patch.py -- do not edit.",
        "",
        "Solo cello, Philharmonia Orchestra sample library (recorded by members of the",
        "orchestra, free to use). Two articulations on switch keys -- "
        f"{named} -- because the library recorded",
        "the same pitch at several LENGTHS: a short note plays a short bow, not the front of",
        "a long one. Within each, the dynamics recorded for that key are crossfaded across",
        f"CC{_DYNAMIC_CC}, so loudness moves timbre. Every region is levelled to the median of",
        "its own dynamic and tuned by its own measured offset.",
    ]
    out: Path = args.notes / "cello-philharmonia.sfz"
    out.write_text(patch_text(header=header, groups=groups, medians=medians,
                              dynamic_cc=_DYNAMIC_CC,
                              switch_range=(switches[0] - 1, switches[-1] + 1)),
                   encoding="utf-8", newline="\n")
    logger.info("wrote %s (%d regions)", out, sum(len(r) for _o, r in groups))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
