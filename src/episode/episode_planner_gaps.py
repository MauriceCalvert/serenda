"""Gap finding and key lookup for episode planning.

Finds contiguous bar ranges not covered by entries or cadences, splits
those gaps at passing-modulation journey arrivals, and resolves the key
active at a given bar.  Split out of episode_planner for M008 size.
"""
from __future__ import annotations

from common.constants import MIN_EPISODE_BARS
from common.domain import CadenceSpec, EntrySpec


# ---------------------------------------------------------------------------
# Gap finding
# ---------------------------------------------------------------------------


def _find_gaps(
    entries: list[EntrySpec],
    cadences: list[CadenceSpec],
    total_bars: int,
) -> list[tuple[int, int]]:
    """Find contiguous bar ranges not covered by entries or cadences.

    Returns list of (start_bar, bars) tuples, sorted by start_bar.
    """
    covered: set[int] = set()

    for entry in entries:
        for b in range(entry.bar, entry.bar + entry.entry_bars):
            covered.add(b)

    for cadence in cadences:
        # Cadence resolution at bar; approach occupies preceding bars.
        cad_start: int = max(1, cadence.bar - cadence.bars + 1)
        for b in range(cad_start, cadence.bar + 1):
            covered.add(b)

    gaps: list[tuple[int, int]] = []
    gap_start: int | None = None

    for bar in range(1, total_bars + 1):
        if bar not in covered:
            if gap_start is None:
                gap_start = bar
        else:
            if gap_start is not None:
                gaps.append((gap_start, bar - gap_start))
                gap_start = None

    if gap_start is not None:
        gaps.append((gap_start, total_bars - gap_start + 1))

    return gaps


# ---------------------------------------------------------------------------
# Key lookup
# ---------------------------------------------------------------------------


def split_gaps_at_journeys(
    gaps: list[tuple[int, int]],
    key_journey: list[tuple[int, str]],
) -> list[tuple[int, int]]:
    """Split every gap at the journey arrivals inside it (v1_5 N4).

    A demoted arrival (OD-B passing modulation) leaves a gap
    STRADDLING a key change. One episode renders in ONE diatonic
    frame (#0013), so a cross-key span sounds its frame's naturals
    against the other key's grid slots (unwarranted_chromatic
    batch-wide on the Am pieces when first observed). Each
    sub-episode gets its own frame, register anchor and drift
    budget -- the fabric runs through the joint, re-anchored, with no
    cadence and no entry, which is what a passing modulation IS.

    A cut is taken ONLY when BOTH sides stay renderable (>=
    MIN_EPISODE_BARS): with dense re-entries a connective episode can be
    two bars, and cutting it at an interior key arrival would strand a
    one-bar sub-gap the joint-solver cannot build (< 2 knots -- a hard
    render abort). A skipped cut leaves the gap whole across the boundary
    (one frame; the checker may flag a passing cross-key natural), which
    is strictly better than a crash (D015: do not abort).
    """
    out: list[tuple[int, int]] = []
    for gap_start, gap_bars in gaps:
        gap_end: int = gap_start + gap_bars
        cuts: list[int] = sorted(
            jb for jb, _k in key_journey if gap_start < jb < gap_end
        )
        bounds: list[int] = [gap_start]
        for jb in cuts:
            # Take the cut only if the segment it closes and the remainder are
            # both renderable; else leave the boundary uncut (the gap spans it).
            if jb - bounds[-1] >= MIN_EPISODE_BARS and gap_end - jb >= MIN_EPISODE_BARS:
                bounds.append(jb)
        bounds.append(gap_end)
        for seg_start, seg_end in zip(bounds, bounds[1:]):
            out.append((seg_start, seg_end - seg_start))
    return out


def _key_at_bar(key_journey: list[tuple[int, str]], bar: int) -> str:
    """Return the key active at *bar* from the key journey."""
    result: str = key_journey[0][1]
    for journey_bar, key in key_journey:
        if journey_bar <= bar:
            result = key
        else:
            break
    return result
