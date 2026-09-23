"""Mine each device's SPAN -- how many bars it runs -- from one slice's own discovery.

`base_recipes.yaml` binds every device a `span_bars`, and all eight of those numbers were
HAND-AUTHORED: no analysis had ever falsified one. The operator's ear falsified the first
(2026-08-03, `invention_schedule` Am/1000 and C/1003): `D.solo: span_bars: 6` plus the
model-authored opening head gave SEVEN unaccompanied opening bars, rejected as far too long.
Measured on the same fifteen movements the schedule itself was mined from, Bach's solo
exposure runs 1 to 2 bars. This module measures that, per device, so the length stops being
authored and starts being read.

TWO KINDS OF DEVICE, and the corpus separates them itself rather than by anyone's say-so.
`D.trade` (the carrier swap) is detected across a median 95.5% of its movement; every other
device covers at most 16%. So an invention is one GROUND texture with EPISODES cut into it,
which is not what the executor's tiling assumes -- `device_schedule_geometry.tile` lays the
walked devices end to end as a PARTITION. The two readings therefore need different questions:

  * an EPISODE's span is the median length of its CONSECUTIVE RUNS (`device_bars.run_lengths`).
    Not the min-max envelope: `D.sequence.down` in 1367 is detected from bar 3 to bar 47, and
    every one of its actual runs is 3 to 5 bars long.
  * the GROUND's span is the median RESIDUAL -- what is left of a member's own bar count once
    its path's episodes are removed. Under a partition model the
    ground device is definitionally what the episodes do not take, and the calibration is
    falsifiable on its own terms: applied to each member's own device path it must reproduce
    that member's own bar count, and the residual spread is reported rather than smoothed.

WHAT IS DELIBERATELY NOT MINED. `D.imitate` and `D.close` have detectors that report a POINT,
not a duration: `detect_texture.imitate_bars` flags each bar in which a lower voice restates the
head contour (so its runs are 1 bar by construction, in all fifteen), and `detect_devices._close`
returns the final bar plus its dominant predecessor (so its runs are 1 or 2, by construction).
Emitting those as spans would publish the detector's shape as a measurement. They are named in
the report as unmined and keep their authored base recipe until a detector exists that can time
them.

The emitted median is `statistics.median_low`, so the number written is always a length some
movement in the slice actually ran -- never an average of two lengths neither of which occurs.
"""
from __future__ import annotations

import statistics
from collections import Counter
from dataclasses import dataclass

from analysis.device.device_bars import parse_bars, run_lengths

# A device detected across at least this median fraction of its members' bars is the slice's
# GROUND -- the texture the episodes are cut into. A threshold, not a classifier: over the
# inventions the measured fractions are D.trade 0.955 against 0.160 for the next device, so any
# cut in (0.17, 0.95) picks the same single ground. A slice whose devices do NOT separate this
# way has no ground, and then nothing absorbs the residual -- said, not guessed at (see `mine`).
GROUND_COVER_FLOOR: float = 0.50

# Devices whose detector reports WHERE something happens, not HOW LONG it lasts (module
# docstring). Their run lengths are constants of the detector, so they are never emitted.
POINT_MARKER_DEVICES: frozenset[str] = frozenset({"D.imitate", "D.close"})


@dataclass(frozen=True)
class SpanMine:
    """The mined spans for one slice, plus the audit trail that justifies each number."""
    spans:  dict[str, int]      # device -> mined span in bars (absent = keep the base recipe)
    ground: "str | None"        # the device the residual was assigned to, if the slice has one
    report: tuple[str, ...]     # one comment line per device, for the emitted grammar


def _by_device(pieces: list[dict], key) -> dict[str, list]:
    """Collect `key(device_entry, piece)` per device name across the slice's pieces."""
    out: dict[str, list] = {}
    for p in pieces:
        for d in p.get("devices", []) or []:
            name: str = str(d["name"]).strip()
            value = key(d, p)
            if value is not None:
                out.setdefault(name, []).extend(value)
    return out


def _cover(pieces: list[dict], bars_of: dict[int, int]) -> dict[str, list[float]]:
    """Per device, the fraction of each member's bars its detected bars cover."""
    return _by_device(
        pieces,
        lambda d, p: [len(parse_bars(d.get("bars", ""))) / bars_of[int(p["piece_id"])]])


def _ground(cover: dict[str, list[float]]) -> "str | None":
    """The single device covering a median >= GROUND_COVER_FLOOR of its members, or None.

    Two grounds is not a slice this model can size: the residual would have no unique home, and
    silently picking the larger would invent the answer. Fail loud with both names (L021)."""
    hits: list[str] = sorted(
        n for n, fs in cover.items() if statistics.median(fs) >= GROUND_COVER_FLOOR)
    assert len(hits) <= 1, (
        f"the slice has {len(hits)} ground devices ({', '.join(hits)}), each detected across a "
        f"median {GROUND_COVER_FLOOR:.0%}+ of its members. The residual span has no unique home. "
        f"Either the detectors overlap wrongly or this slice is not one texture with episodes -- "
        f"diagnose before mining a length from it.")
    return hits[0] if hits else None


def _residuals(
    *, members: list[dict], spans: dict[str, int], ground: str,
    base_spans: dict[str, int],
) -> list[int]:
    """Per member, the bars its path leaves for the ground once the episodes are taken.
    Non-positive residuals are DROPPED, not clamped: a member whose episodes already
    over-fill it says the episode spans are wrong for that piece, and averaging a clamped 1
    into the median would hide exactly that."""
    out: list[int] = []
    for m in members:
        taken: int = sum(
            spans.get(d, base_spans[d]) for d in m["path"] if d != ground)
        left: int = int(m["bars"]) - taken
        if left > 0:
            out.append(left)
    return out


def _runs_and_ground(
    *, pieces: list[dict], members: list[dict],
) -> tuple[dict[str, list[int]], "str | None"]:
    """Every device's consecutive-run lengths over the members' pieces, and the ground."""
    bars_of: dict[int, int] = {int(m["piece_id"]): int(m["bars"]) for m in members}
    runs: dict[str, list[int]] = _by_device(
        pieces, lambda d, p: run_lengths(d.get("bars", "")) if int(p["piece_id"]) in bars_of
        else None)
    return runs, _ground(_cover([p for p in pieces if int(p["piece_id"]) in bars_of], bars_of))


def span_runs(*, pieces: list[dict], members: list[dict]) -> dict[str, dict[int, int]]:
    """Per EPISODE device (not the ground, not a point marker), `{run length in bars: runs}`:
    the population whose `median_low` is the grammar's `span_bars`, over the same pieces and
    members `mine` is handed. A consumer that DRAWS a span reads this, so the drawn population
    and the median the walk prices are one measurement, never two."""
    runs, ground = _runs_and_ground(pieces=pieces, members=members)
    return {name: dict(sorted(Counter(lengths).items()))
            for name, lengths in sorted(runs.items())
            if lengths and name != ground and name not in POINT_MARKER_DEVICES}


def mine(
    *, pieces: list[dict], members: list[dict], base_spans: dict[str, int],
) -> SpanMine:
    """Mine the slice's per-device spans from its discovery + its members' bar counts.

    `base_spans` is the authored fallback (`base_recipes.yaml`) -- read here only to price the
    devices this pass declines to mine when solving the ground's residual, never emitted. The
    episode medians come from `span_runs`' histograms, so the span a panel draws and the span
    the walk prices are one computation."""
    runs, ground = _runs_and_ground(pieces=pieces, members=members)
    histograms: dict[str, dict[int, int]] = span_runs(pieces=pieces, members=members)
    spans: dict[str, int] = {name: int(statistics.median_low(Counter(h).elements()))
                             for name, h in histograms.items()}
    report: list[str] = [
        f"#   {name:<17} {spans[name]:>3}   median of {sum(histograms[name].values()):>2} "
        f"episode runs ({min(histograms[name])}..{max(histograms[name])} bars)"
        for name in sorted(spans)]
    if ground is not None:
        res: list[int] = _residuals(members=members, spans=spans, ground=ground,
                                    base_spans=base_spans)
        # No member with room left is not an error and not a length either: the ground is
        # DECLINED exactly as a point-marker device is, and keeps its base recipe. Inventing a
        # span from clamped residuals would publish the clamp as the measurement.
        if res:
            spans[ground] = int(statistics.median_low(res))
        report.append(
            f"#   {ground:<17} {spans[ground]:>3}   GROUND: median residual over "
            f"{len(res)}/{len(members)} member paths ({min(res)}..{max(res)} bars)" if res else
            f"#   {ground:<17}   -   GROUND, NOT MINED: not one of the {len(members)} member "
            f"paths leaves it a bar once its episodes are taken -- base_recipes stands")
    for name in sorted(POINT_MARKER_DEVICES & set(runs)):
        report.append(
            f"#   {name:<17}   -   NOT MINED: its detector reports a point, not a duration "
            f"(all {len(runs[name])} runs are {min(runs[name])}..{max(runs[name])} bars by "
            f"construction) -- base_recipes stands")
    return SpanMine(spans=spans, ground=ground, report=tuple(report))
