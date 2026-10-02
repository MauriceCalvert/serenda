"""The register script keyed (voice, bar, window) (prelude_voices.md S4.3, S10 C12).

A split bar's later window carries the principal's seat, derived by the one seat rule from the bar's first
window: it equals the support root fill 2 seats there once the walk seat is stamped, clear of the window's PLANNED
runner root (the line-plan door's, docs/Tier3_Design/figure_memory.md S3.4; the fixture carries fill 1's door at
the trajectory seat, `tests.runner_door_fixture`). The validators, the ledger and the R2 trace read w=0 only, so a
later window changes none of them; the ladder attaches later windows exactly as the solve does. Must-rejects (E007):
a window the bar does not have, a later window on a TACET first window, a w=0 or a skipped window in `later`, an
unscripted voice.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import FigurationSpec, GestureCell, HarmonicGrid, HarmonicSlot, Scoring
from common.domain_register import BarWindow, RegisterEvent, RegisterFrame, RegisterScript
from common.domain_register_ledger import SeamRow
from common.domain_plan import GaitVariant
from common.testing.dto_builders import a_scoring, a_seat_targets, a_textured, a_variant, a_per_voice_reach
from common.testing.scoring_builders import a_keyboard_scoring
from planner.plan_invariants_register import validate_register_plan
from planner.register_lanes import plan_lanes, stamp_lanes
from planner.register_events import classify_events
from planner.register_frame_draw import draw_frame
from planner.register_frame_load import load_register_frame
from planner.register_ladder import apply_ladder
from planner.register_later_windows import with_later_windows
from planner.register_ledger_build import build_seam_ledger
from planner.register_rank_bounds import reach_bounds_by_voice
from planner.register_script_solve import solve_register_script
from planner.register_trace import register_plan_lines
from register.chord_window import bar_windows
from register.skeleton import key_pos_midi
from register.span_frame import seat_target
from register.support_seat import planned_support_seat_at, support_target
from tests.runner_door_fixture import with_runner_door

_BL = Fraction(1)
_TOTAL = 4
_CELL = GestureCell(intervals=(2, 2, 2, -2), durations=(Fraction(1, 8),) * 5)
_LOOSE = {"continuation": 99, "entry": 99, "sequence_walk": 99, "exchange": 99, "gather": 99}


def _slot(start: Fraction, end: Fraction, root_pc: int, pcs: set[int]) -> HarmonicSlot:
    return HarmonicSlot(start=start, end=end, local_key="C", function="T", numeral="I", root_pc=root_pc,
                        chord_pcs=frozenset(pcs), raised_natural_pcs=frozenset(), is_dominant_prep=False)


def _grid() -> HarmonicGrid:
    """C | F then G at the half (the one split bar) | G | C."""
    half = _BL / 2
    return HarmonicGrid(slots=(
        _slot(Fraction(0), _BL, 0, {0, 4, 7}),
        _slot(_BL, _BL + half, 5, {5, 9, 0}), _slot(_BL + half, 2 * _BL, 7, {7, 11, 2}),
        _slot(2 * _BL, 3 * _BL, 7, {7, 11, 2}), _slot(3 * _BL, 4 * _BL, 0, {0, 4, 7})))


Setup = tuple[Scoring, list[FigurationSpec], RegisterFrame, tuple[RegisterEvent, ...]]


def _planned(lead_part: int) -> GaitVariant:
    """The figure register trajectory of a span led by *lead_part*, stamped flat at its runner's seat target over
    the whole piece: the octave the planner hands the seat (K4: a span with none is refused at `figure_seat`)."""
    return a_variant(register_targets=(seat_target(seats=a_seat_targets(), part=lead_part, above_runner=False),)
                     * _TOTAL)


def _setup(*, lead_part: int = 0) -> Setup:
    scoring = a_keyboard_scoring()      # the formation states the ledger's order pair (keyboard_2's one)
    # S1.4 B3: the walk is the texture's principal.
    figs = with_runner_door(figurations=[a_textured(spec=FigurationSpec(
        start_bar=1, bars=_TOTAL, from_key="C", progression=(1, 4, 5, 1), spun_cell=_CELL,
        gait_variant=_planned(lead_part), lead_part=lead_part), scoring=scoring)], grid=_grid(), bar_length=_BL,
        scoring=scoring)
    frame = draw_frame(scoring=scoring, slice_name="preludes", total_bars=_TOTAL, seed=3)
    events = classify_events(figurations=figs, entries=[], episodes=[], grid=_grid(),
                             total_bars=_TOTAL, bar_length=_BL)
    return scoring, figs, frame, events


def _solve(setup: Setup) -> RegisterScript:
    scoring, figs, frame, events = setup
    return solve_register_script(frame=frame, events=events, figurations=figs, entries=[], episodes=[],
                                 grid=_grid(), scoring=scoring, total_bars=_TOTAL, bar_length=_BL)


def _render_picks(*, script: RegisterScript, setup: Setup) -> dict[tuple[int, int, int], BarWindow]:
    """The ORACLE, independent of the derivation: stamp the bars' FIRST-window walk seats exactly as production
    does (`register_lanes`, with the later windows left out -- they are what is under test), then seat every
    later chord window of every split bar by the seat rule itself: aimed at the bar's walk seat
    (`planned_support_seat_at` on `support_target` of window 0), bounded by the bar's first window."""
    scoring, figs, _frame, _events = setup
    lanes = plan_lanes(script=replace(script, later={}), figurations=figs, scoring=scoring, total_bars=_TOTAL,
                       bar_length=_BL)
    picks: dict[tuple[int, int, int], BarWindow] = {}
    for spec in figs:
        stamped = replace(spec, gait_variant=stamp_lanes(gv=spec.gait_variant, lanes=lanes))
        walk = spec.texture.principal
        for bar in range(spec.start_bar, spec.start_bar + spec.bars):
            first = script.bars[walk][bar - 1]
            for w, win in list(enumerate(bar_windows(bar=bar, bar_length=_BL, grid=_grid())))[1:]:
                sup = planned_support_seat_at(slot=win.slot, spec=stamped, bar=bar, w=w, frame_key="C",
                                              sup_inst=scoring.assignments[walk],
                                              sup_target=support_target(spec=stamped, bar=bar, w=0))
                picks[(walk, bar, w)] = BarWindow(target=key_pos_midi("C")(sup), lo=first.lo, hi=first.hi)
    return picks


@pytest.mark.parametrize("lead_part", [0, 1], ids=["soprano", "bass"])
def check_a_split_bar_states_the_render_seat_of_its_later_window(lead_part: int) -> None:
    """Soprano-led (the support below, nearest its aim) and bass-led (above, at or below its aim)."""
    setup = _setup(lead_part=lead_part)
    script = _solve(setup)
    walk = setup[1][0].texture.principal
    assert set(script.later) == {(walk, 2, 1)}, "only the split bar, and only the principal"
    assert script.later == _render_picks(script=script, setup=setup)
    first, later = script.bars[walk][1], script.later[(walk, 2, 1)]
    assert (first.target % 12, later.target % 12) == (5, 7), "the first window seats F, the later G"


def check_the_validators_the_ledger_and_r2_read_the_first_window_only() -> None:
    """A later window no compass holds changes no validator verdict, no ledger row and no R2 line -- and the
    same window as the bar's FIRST does, so the fixture violates."""
    setup = _setup()
    scoring, _figs, frame, events = setup
    script = _solve(setup)
    key = next(iter(script.later))
    walk = key[0]
    m4 = reach_bounds_by_voice(artefact=load_register_frame(slice_name="preludes"), scoring=scoring)
    wild = BarWindow(target=0, lo=0, hi=0)

    def read(s: RegisterScript) -> tuple[tuple[SeamRow, ...], tuple[str, ...], list[str]]:
        ledger = build_seam_ledger(figurations=[], grid=None, script=s, events=events, frame=frame, scoring=scoring, m4_bounds=m4,
                                   bar_length=_BL)
        return (ledger, validate_register_plan(ledger=ledger, script=s, frame=frame, scoring=scoring,
                                               bar_length=_BL, report_only=True),
                register_plan_lines(script=s, frame=frame, bar_length=_BL, violations=(), regime="script"))

    assert read(replace(script, later={key: wild})) == read(script)
    first_wild = replace(script, bars={**script.bars, walk: script.bars[walk][:1] + (wild,) + script.bars[walk][2:]})
    assert read(first_wild)[1] != read(script)[1], "the fixture must violate where the validators DO read"


def check_the_ladder_attaches_the_later_windows_as_the_solve_does() -> None:
    """The ladder re-solves the first windows, so it must re-derive the later ones from ITS first windows,
    never carry the unladdered script's. Rung 1 moves this split bar's first window (asserted: the fixture's
    point), so a ladder that dropped the later windows, or kept stale ones, fails the render-pick oracle."""
    setup = _setup()
    scoring, figs, frame, events = setup
    solved = _solve(setup)
    laddered = apply_ladder(frame=frame, events=events, figurations=figs, entries=[], episodes=[], grid=_grid(),
                            scoring=scoring, total_bars=_TOTAL, bar_length=_BL,
                            m4_bounds=a_per_voice_reach(_LOOSE), violations=("forced",))
    walk = next(iter(solved.later))[0]
    assert laddered.bars[walk][1] != solved.bars[walk][1], "fixture: rung 1 must move the split bar's first window"
    assert laddered.later == _render_picks(script=laddered, setup=setup)
    assert laddered.later != solved.later, "the moved first window must move the later one with it"


def check_no_grid_no_later_windows() -> None:
    """The imitative entry seat solves before its grid exists: nothing to split."""
    script = RegisterScript(bars={0: (BarWindow(60, 55, 70),)}, events=())
    assert with_later_windows(script=script, figurations=[], grid=None, scoring=a_scoring(), bar_length=_BL) is script


# ---- the accessor, and must reject (E007) --------------------------------------------------------------------

_W0 = BarWindow(target=48, lo=43, hi=55)
_W1 = BarWindow(target=43, lo=43, hi=55)


def check_window_reads_the_later_window_and_keeps_the_event_guard() -> None:
    script = RegisterScript(bars={1: (_W0, _W0)}, events=(), later={(1, 2, 1): _W1})
    assert script.window(voice=1, bar=2, bar_length=_BL, w=1) == _W1
    assert script.window(voice=1, bar=2, bar_length=_BL) == _W0
    guarded = replace(script, events=(RegisterEvent(kind="entry", onset=_BL, carriage={}),))
    with pytest.raises(AssertionError, match="needs an onset"):
        guarded.window(voice=1, bar=2, bar_length=_BL, w=1)


@pytest.mark.parametrize("voice, bar, w", [(1, 1, 1), (1, 2, 2), (0, 2, 1)], ids=["unsplit", "beyond", "other voice"])
def check_a_window_the_bar_does_not_have_is_refused(voice: int, bar: int, w: int) -> None:
    script = RegisterScript(bars={0: (_W0, _W0), 1: (_W0, _W0)}, events=(), later={(1, 2, 1): _W1})
    with pytest.raises(AssertionError, match="is not scripted"):
        script.window(voice=voice, bar=bar, bar_length=_BL, w=w)


@pytest.mark.parametrize("bars, later, match", [
    ({1: (_W0, None)}, {(1, 2, 1): _W1}, "on a TACET bar"),
    ({1: (_W0, _W0)}, {(1, 2, 0): _W1}, "w >= 1"),
    ({1: (_W0, _W0)}, {(1, 2, 2): _W1}, "skips window 1"),
    ({1: (_W0, _W0)}, {(0, 2, 1): _W1}, "a scripted voice"),
    ({1: (_W0, _W0)}, {(1, 3, 1): _W1}, "a bar of the piece"),
], ids=["tacet first window", "w=0", "skipped window", "unscripted voice", "bar out of range"])
def check_a_malformed_later_window_is_refused(bars: dict[int, tuple[BarWindow | None, ...]],
                                              later: dict[tuple[int, int, int], BarWindow], match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        RegisterScript(bars=bars, events=(), later=later)
