"""Section grid, key journey, and coverage invariant for the FortspinnungModel.

The tower's PlanStep stream carries a key per chord (``key_pc``/``mode``); this
module quantises it to whole bars -- the currency the bar-centric formal planner
speaks -- as the key journey (for tracing) and the FigurationSpec tiling (for
the checker's section grid, driver_sections._plan_sections). The fortspinnung
coverage invariant is the figuration model's coverage clause WITHOUT the shared
final-PAC clause: the tour's own close is the single PAC (render_body emits it),
so the plan takes zero SHARED cadences (prelude_refactor_plan.md item 1a.1).
"""

from fractions import Fraction

from common.domain import FigurationSpec
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.plan import PlanStep
from planner.plan_invariants_checks import assert_coverage

_SHARP: tuple[str, ...] = (
    "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B",
)


def key_name(key: Key) -> str:
    """The serenda key string for a fortspinnung Key (sharp notation, ``Am`` for
    minor) -- the form theory.harmony.parse_key round-trips and the shared grid
    and checker read as ``HarmonicSlot.local_key``."""
    return _SHARP[key.pc % 12] + ("m" if key.mode == "minor" else "")


def _key_at(
    plan: tuple[PlanStep, ...], onsets: tuple[Fraction, ...], t: Fraction,
) -> str:
    """The key sounding at whole-note offset ``t``: the last PlanStep whose onset
    is at or before ``t``. The close region past the final step falls through to
    that step -- a lock step in the home key -- so the close reads as home."""
    for i in range(len(plan) - 1, -1, -1):
        if onsets[i] <= t:
            return key_name(Key(plan[i].key_pc, plan[i].mode))
    return key_name(Key(plan[0].key_pc, plan[0].mode))


def _runs(keys: list[str]) -> list[tuple[int, int, str]]:
    """Consecutive-equal runs as (start_bar, bars, key), 1-based."""
    runs: list[tuple[int, int, str]] = []
    start: int = 1
    for b in range(2, len(keys) + 1):
        if keys[b - 1] != keys[b - 2]:
            runs.append((start, b - start, keys[start - 1]))
            start = b
    runs.append((start, len(keys) + 1 - start, keys[start - 1]))
    return runs


def _bar_runs(
    plan: tuple[PlanStep, ...], onsets: tuple[Fraction, ...],
    total_bars: int, bl: Fraction,
) -> list[tuple[int, int, str]]:
    keys: list[str] = [
        _key_at(plan, onsets, (b - 1) * bl) for b in range(1, total_bars + 1)
    ]
    return _runs(keys)


def key_journey(
    plan: tuple[PlanStep, ...], onsets: tuple[Fraction, ...],
    total_bars: int, bl: Fraction,
) -> list[tuple[int, str]]:
    """The per-bar key journey [(start_bar, key), ...] the tour travels."""
    return [(s, k) for s, _n, k in _bar_runs(plan, onsets, total_bars, bl)]


def figurations(
    plan: tuple[PlanStep, ...], onsets: tuple[Fraction, ...],
    total_bars: int, bl: Fraction,
) -> list[FigurationSpec]:
    """One FigurationSpec per key run, tiling [1, total_bars]. Placement only:
    render_body renders the tower events directly, not from these spans -- they
    exist so the checker's section grid covers the piece."""
    return [
        FigurationSpec(start_bar=s, bars=n, from_key=k, lead_voice=0,
                       progression=tuple([1] * n))
        for s, n, k in _bar_runs(plan, onsets, total_bars, bl)
    ]


def validate_fortspinnung_invariants(
    figuration_spans: list[FigurationSpec], total_bars: int,
) -> None:
    """Coverage/non-overlap of the figuration tiling -- the figuration invariant
    set MINUS the shared final-PAC clause (the tour's own close is the single
    PAC). Falsifiable: a gap or overlap raises (fixture in
    fortspinnung_model_test)."""
    owners: dict[int, list[str]] = {b: [] for b in range(1, total_bars + 1)}
    for fg in figuration_spans:
        assert fg.bars >= 1, f"figuration span at bar {fg.start_bar} has no bars"
        for b in range(fg.start_bar, fg.start_bar + fg.bars):
            assert 1 <= b <= total_bars, f"figuration bar {b} out of bounds"
            owners[b].append(f"Figuration@{fg.start_bar}")
    assert_coverage(
        owners=owners, gap_label="Fortspinnung coverage",
        overlap_label="Fortspinnung section",
    )
