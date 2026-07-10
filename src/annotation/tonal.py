"""Tonal-plan derivations shared by the header, the marks and the validator
(annotation.md S4, S17).

A piece has one home **key** (set once) and visits several **key areas**
(confirmed by cadence). The key-area timeline is the single tonal statement:
the header prints it, the Tonal `Mod` marks are its change points, and the
regions that carry the tension-arc samples are its spans (S17: region
boundaries align with key areas). All derivations read the plan read-only.
"""

from fractions import Fraction

from common.domain import DramaturgicArc, FormalPlan, HarmonicGrid, ResolvedBrief


def key_area_timeline(
    plan: FormalPlan, brief: ResolvedBrief,
) -> tuple[tuple[int, str], ...]:
    """The visited key areas as (bar, key), 1-based, deduped: the home key at
    bar 1, then every key a section establishes (entry / episode / figuration)
    or a cadence confirms. Where two sources name a key at one bar the
    later-confirming source wins (a cadence over a section opening)."""
    by_bar: dict[int, str] = {1: brief.home_key}
    for fig in plan.figurations:
        by_bar[fig.start_bar] = fig.from_key
    for ep in plan.episodes:
        by_bar[ep.start_bar] = ep.from_key
    for entry in plan.entries:
        by_bar[entry.bar] = entry.local_key
    for cad in plan.cadences:            # cadences confirm: they win a tie
        by_bar[cad.bar] = cad.local_key
    for bar, key in plan.key_areas:      # the tour genre's realised journey (its
        by_bar[bar] = key                # sections are empty; the grid is the truth)
    ordered: list[tuple[int, str]] = sorted(by_bar.items())
    out: list[tuple[int, str]] = []
    for bar, key in ordered:
        if not out or out[-1][1] != key:  # drop a run of the same key
            out.append((bar, key))
    return tuple(out)


def regions(
    key_areas: tuple[tuple[int, str], ...], total_bars: int,
) -> tuple[tuple[int, int], ...]:
    """Region spans (start_bar, end_bar) between consecutive key-area bars;
    the last region runs to the final bar (S17: a region groups sections that
    share a key area)."""
    assert key_areas, "key_area_timeline is empty -- the home key at bar 1 is the floor"
    spans: list[tuple[int, int]] = []
    for i, (bar, _key) in enumerate(key_areas):
        end: int = key_areas[i + 1][0] - 1 if i + 1 < len(key_areas) else total_bars
        spans.append((bar, max(bar, end)))
    return tuple(spans)


def sample_tension(
    arc: DramaturgicArc, region_spans: tuple[tuple[int, int], ...],
) -> tuple[float, ...]:
    """One tension sample per region: the PEAK of the per-bar curve across the
    region (the peak marks climax placement, S4). The curve is index-0 = bar 1."""
    curve: list[float] = arc.tension_curve
    out: list[float] = []
    for start, end in region_spans:
        window: list[float] = curve[start - 1:end]  # 1-based bars -> 0-based slice
        out.append(max(window) if window else 0.0)
    return tuple(out)


def grid_keys_at_bar(
    grid: HarmonicGrid, bar: int, bar_length: Fraction,
) -> frozenset[str]:
    """The set of local keys the harmonic grid sounds during *bar* -- the
    ground truth a `Mod`/key-area label is checked against (S9)."""
    bar_start: Fraction = (bar - 1) * bar_length
    bar_end: Fraction = bar * bar_length
    return frozenset(
        slot.local_key for slot in grid.slots
        if slot.start < bar_end and slot.end > bar_start
    )
