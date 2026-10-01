"""Fill 2's L on the SOUNDING surface (planner/spun_line_solve.py, spun_line_span.span_spelled, spun_line_spelling;
docs/Tier3_Design/figure_memory.md A.0 R33, R33b, S7.5), the runner part 0 above the line part 1, one 4/4 bar of
quarters.

- L reads each span's G surface as the render's speller sounds it: under a slot that raises A, the runner's A4 sounds
  A#4, so A4/D3 -> C5/F3 is no member and L leaves it (006 bar 29's phantom cure is gone); A#4/D#4 -> B4/E4 IS one,
  and L cures it, the departure and the member it cures carrying the pitches that sound -- which the trace prints, so
  a trace line and a FAULTS line name one pitch alike (S7.5).
- R33b: L departs only where the speller can re-spell nothing (`line_kernel_types.spelling_neutral` on the facts
  `spun_line_spelling` reads off G's surface). Each must-reject below is a departure that WOULD cure a member and that
  the speller would re-spell. The RULE refuses it, so the member stands, blocked by `spelling`. Its control stubs the
  rule out: L then departs, and the post-solve assert (`assert_sounding`, L030) refuses the surface it re-spelled.
  - H1 (clause 1, across a slot): the runner's F4 at the end of A minor's i steps into V's G#4, so the first pass
    raises it (pass 2); a natural F3 in the i window would suppress it;
  - the A-minor case (clause 1, in one slot): the same melodic-minor F#4 under V;
  - clause 2: G's own F3 suppresses that F#4; leaving it would lift the suppression;
  - clause 3: G's previous F3 keeps its natural form only because the line falls by step from it (a raise the chord
    does not hold); a departure that does not fall would raise it;
  - H2 (clause 4): an F3 a whole tone below a raised G#3 in the next slot is raised itself (pass 2);
  - H3 (clause 4): in C major, an F3 before V/vi's raised G#3, which does not lead, reverts the G#3 (augmented second);
  - H4 (clause 4, G's note): G's own F3 already reverted that G#3; leaving it would restore the raise.
- One admitted departure in the two-slot A minor bar, on a pitch class only the next slot raises, re-spells nothing,
  and the assert passes it.
"""
from dataclasses import dataclass
from fractions import Fraction

import pytest

from common.constants_figuration import FIGURE_FAMILY_GESTURE
from common.constants_texture import SEAT_CLASS_PRINCIPAL, SEAT_ROLE_COMPANION
from common.domain import HarmonicGrid
from common.domain_line_plan import Departure, LinePlan, MemberRef, PlannedWindow, RawNote, Residual
from common.testing.dto_builders import a_grid, a_slot
from planner.line_kernel import greedy_line
from planner.spun_line_solve import Planned, assert_sounding, plan_segment, sounding
from realizer.spun_plan_trace import plan_lines
from tests.line_kernel_test import Q, Synth, window
from tests.spun_line_solve_test import _line, _spec

_ZERO: Fraction = Fraction(0)
_HALF: Fraction = Fraction(1, 2)
_METRE: tuple[int, int] = (4, 4)
# C major with A raised (A4 -> A#4), a chord that holds no A#: the speller's rules read as they are.
_RAISES_A: HarmonicGrid = a_grid(slots=(a_slot(raised_natural_pcs=frozenset({9})),))
# A minor's V (E G# B), raising G: the ascending F G of a line becomes F# G# (the melodic minor, `spell_line` pass 2).
_AM_V: HarmonicGrid = a_grid(slots=(a_slot(local_key="Am", function="D", numeral="V", root_pc=4,
                                          chord_pcs=frozenset({4, 8, 11}), raised_natural_pcs=frozenset({7})),))
# A minor's i (raising nothing) for the first half bar, then V (raising G).
_AM_I_V: HarmonicGrid = a_grid(slots=(
    a_slot(end=_HALF, local_key="Am", numeral="i", root_pc=9, chord_pcs=frozenset({9, 0, 4})),
    a_slot(start=_HALF, local_key="Am", function="D", numeral="V", root_pc=4, chord_pcs=frozenset({4, 8, 11}),
           raised_natural_pcs=frozenset({7}))))
# C major's I (raising nothing), then V/vi (E G# B, raising G).
_C_I_VVI: HarmonicGrid = a_grid(slots=(
    a_slot(end=_HALF),
    a_slot(start=_HALF, function="D", numeral="V/vi", root_pc=4, chord_pcs=frozenset({4, 8, 11}),
           raised_natural_pcs=frozenset({7}))))
# C major's I under a raise its chord does not hold (a W3 approach's forward raise of F): pass 1's descent exception
# keeps a stepwise-falling F natural.
_C_RAISES_F: HarmonicGrid = a_grid(slots=(a_slot(raised_natural_pcs=frozenset({5})),))


def _notes(*pitches: int) -> tuple[RawNote, ...]:
    return tuple((i * Q, Q, p, 1) for i, p in enumerate(pitches))


def _plan(runner: tuple[int, ...], cands: tuple[tuple[int, ...], ...], grid: HarmonicGrid = _RAISES_A) -> Planned:
    planned = greedy_line(adapter=Synth(), windows=[window(bar=1, part=1, start=_ZERO, cands=cands)])
    g = {(1, 0): _notes(*(lay.midi for lay in planned))}
    (notes, departs, residuals), = plan_segment(run=[(_spec(1), _line(layers=planned, notes=g))],
                                                sounded={0: {(1, 0): _notes(*runner)}}, metre=_METRE, grid=grid)
    return notes, departs, residuals


def check_l_leaves_a_fifth_the_speller_makes_augmented() -> None:
    # A4/D3 -> C5/F3 are fifths in natural pitches, but the runner sounds A#4: no member, so no cure (F3 -> G3 at beat
    # 2 would be one).
    notes, departs, residuals = _plan(runner=(69, 72), cands=((50,), (53, 55)))
    assert notes == {(1, 0): _notes(50, 53)} and departs == {} and residuals == {}


def check_l_cures_a_fifth_only_the_sounding_surface_holds_and_traces_its_pitches() -> None:
    # A4/D#4 is a tritone in natural pitches; sounded, A#4/D#4 -> B4/E4 are fifths. L cures them at beat 2 (E4 -> D4).
    _notes_l, departs, residuals = _plan(runner=(69, 71), cands=((63,), (64, 62)))
    fifths = MemberRef(onset=Q, voices=(0, 1), pitches=(70, 63, 71, 64))
    assert departs == {(1, 0): (Departure(onset=Q, reference_midi=64, planned_midi=62, cures=(fifths,)),)}
    assert residuals == {}
    window_ = PlannedWindow(klass=SEAT_CLASS_PRINCIPAL, role=SEAT_ROLE_COMPANION, win_start=_ZERO, win_end=2 * Q,
                            notes=_notes(63, 62), runner=None, line=LinePlan(
                                family=FIGURE_FAMILY_GESTURE, solver="planned", departures=departs[(1, 0)],
                                residuals=()))
    traced, = plan_lines(windows={1: {(1, 0): window_}}, metre=_METRE)
    assert traced.endswith("G E4 -> L D4 cures metric_parallels bar 1 beat 2 A#4/D#4 -> B4/E4"), traced


def _assert_on(grid: HarmonicGrid, runner: tuple[int, int], g: tuple[int, int], planned: tuple[int, int]) -> None:
    run = [(_spec(1), _line(notes={(1, 0): _notes(*g)}))]
    sounded = {0: {(1, 0): _notes(*runner)}}
    g_heard = sounding(run=run, sounded=sounded, grid=grid, picked=[line.notes for _spec_, line in run])
    assert_sounding(run=run, sounded=sounded, grid=grid, planned=[{(1, 0): _notes(*planned)}], g_heard=g_heard)


def check_the_sounding_assert_passes_a_neutral_departure_that_moves_no_spelling() -> None:
    _assert_on(_AM_V, runner=(65, 67), g=(52, 59), planned=(57, 59))


def check_the_sounding_assert_refuses_a_departure_onto_a_raised_pitch_class() -> None:
    """Must-reject: G3 under A minor's V is raised by the speller, so the departure does not sound its natural pitch."""
    with pytest.raises(AssertionError, match=r"\(1, Fraction\(0, 1\)\), 56\)"):
        _assert_on(_AM_V, runner=(65, 67), g=(52, 59), planned=(55, 59))


def check_the_sounding_assert_refuses_a_departure_that_respells_the_runner() -> None:
    """Must-reject: F3 lies on no pitch class the slot raises (R33's neutral), yet its natural F suppresses the runner's
    ascending F#4 (`spell_line` pass 2), and the G#4 after it then reverts (an augmented second): G's surface
    sounded F#4 G#4, L's would sound F4 G4."""
    with pytest.raises(AssertionError, match=r"re-spelled the surface L judged"):
        _assert_on(_AM_V, runner=(65, 67), g=(52, 59), planned=(53, 59))


# ---- R33b: the rule refuses what the speller would re-spell --------------------------------------------------------

@dataclass(frozen=True)
class _Case:
    """One must-reject: the bar (grid, runner, the line's candidates, G's first), the member the hazardous departure
    at beat 2 would cure, and the first (part, onset) -> pitch the assert names once the rule is stubbed out."""
    grid: HarmonicGrid
    runner: tuple[int, ...]
    cands: tuple[tuple[int, ...], ...]
    member: tuple[int, int, int, int]
    respelled: str


_CASES: dict[str, _Case] = {
    # E4/A3 -> F#4/B3 fifths; F3 in i would suppress the runner's F#4, raised against V's G#4 in the NEXT slot.
    "h1_clause1_across_a_slot": _Case(_AM_I_V, (64, 65, 67, 69), ((57,), (59, 53), (52,), (60,)), (64, 57, 66, 59),
                                      r"\(\(0, Fraction\(1, 4\)\), 65\)"),
    # The same melodic-minor F#4 under one V slot.
    "a_minor_clause1_in_one_slot": _Case(_AM_V, (64, 65, 67), ((57,), (59, 53), (60,)), (64, 57, 66, 59),
                                         r"\(\(0, Fraction\(1, 4\)\), 65\)"),
    # G's F3 suppresses the runner's F#4 (E4/E3 -> F4/F3 octaves); leaving it for D3 lifts the suppression.
    "clause2_g_suppresses": _Case(_AM_V, (64, 65, 67, 69), ((52,), (53, 50), (59,), (57,)), (64, 52, 65, 53),
                                  r"\(\(0, Fraction\(1, 4\)\), 66\)"),
    # G's F3 falls by step and stays natural (C5/F3 -> B4/E3 twelfths); A3 instead would raise it.
    "clause3_after_a_raisable_note": _Case(_C_RAISES_F, (72, 71), ((53,), (52, 57)), (72, 53, 71, 52),
                                           r"\(\(1, Fraction\(0, 1\)\), 54\)"),
    # E4/E3 -> D4/D3 octaves; F3 a whole tone below V's raised G#3 would be raised itself (pass 2).
    "h2_clause4_pass2": _Case(_AM_I_V, (64, 62, 71, 72), ((52,), (50, 53), (55,), (57,)), (64, 52, 62, 50),
                              r"\(\(1, Fraction\(1, 4\)\), 54\)"),
    # C4/C3 -> E4/E3 octaves; F3 -> G#3 into V/vi is an augmented second, and the G#3, which does not lead, reverts.
    "h3_clause4_revert": _Case(_C_I_VVI, (60, 64, 71, 71), ((48,), (52, 53), (55,), (52,)), (60, 48, 64, 52),
                               r"\(\(1, Fraction\(1, 2\)\), 55\)"),
    # G's F3 -> G#3 already reverted the G#3 (C4/C3 -> F4/F3 octaves); leaving F3 for E3 restores the raise.
    "h4_clause4_g_s_note": _Case(_C_I_VVI, (60, 65, 71, 71), ((48,), (53, 52), (55,), (52,)), (60, 48, 65, 53),
                                 r"\(\(1, Fraction\(1, 2\)\), 56\)"),
}


@pytest.mark.parametrize("name", sorted(_CASES))
def check_the_rule_refuses_a_departure_the_speller_would_respell(name: str) -> None:
    """Must-reject: L keeps G's line, and the member stands, blocked by `spelling`."""
    case = _CASES[name]
    notes, departs, residuals = _plan(runner=case.runner, cands=case.cands, grid=case.grid)
    assert notes == {(1, 0): _notes(*(c[0] for c in case.cands))} and departs == {}
    member = MemberRef(onset=Q, voices=(0, 1), pitches=case.member)
    assert residuals == {(1, 0): (Residual(member=member, blocked_by="spelling"),)}


@pytest.mark.parametrize("name", sorted(_CASES))
def check_without_the_rule_l_departs_and_the_assert_refuses(name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """The control: with `spelling_neutral` stubbed to admit everything, L takes the cure, and the post-solve assert
    refuses the surface the speller re-spells -- so the rule, not some other protection, is what keeps G's note."""
    case = _CASES[name]
    for module in ("planner.line_kernel_segment", "planner.line_kernel_probe"):
        monkeypatch.setattr(f"{module}.spelling_neutral", lambda **_kw: True)
    with pytest.raises(AssertionError, match=case.respelled):
        _plan(runner=case.runner, cands=case.cands, grid=case.grid)


def check_a_neutral_departure_beside_a_slot_change_is_admitted_and_respells_nothing() -> None:
    """H1's bar, cured at beat 2 by G3 instead: G is a pitch class the NEXT slot raises, but no raise of slot i, where
    X(i) holds only F; A3 before it is no raise, and E3 after it sounds natural. L departs, and the post-solve assert
    passes the surface (the speller suppresses within a slot only, so the runner's G#4 in V stands)."""
    _notes_l, departs, residuals = _plan(runner=(64, 65, 67, 69), cands=((57,), (59, 55), (52,), (60,)), grid=_AM_I_V)
    fifths = MemberRef(onset=Q, voices=(0, 1), pitches=(64, 57, 66, 59))
    assert departs == {(1, 0): (Departure(onset=Q, reference_midi=59, planned_midi=55, cures=(fifths,)),)}
    assert residuals == {}
