"""L's PROVENANCE (planner/line_kernel_cures.py, line_kernel_probe.py, line_kernel_members.py;
docs/Tier3_Design/figure_memory.md S3.5, S4.3 "What that means musically", S7.5), on the kernel's SYNTHETIC adapters
(tests/line_kernel_test.Synth: positions are MIDI pitches, each onset lists its candidates in order).

The runner is part 0, fixed; the line is part 1, below it; 4/4, so the beat is a quarter.
- A member G has and L lacks is CURED, with the checker's own address and the grid pair it names; each maximal run of
  consecutive departures is attributed the cured members within two beats of it, and every departure of the run
  carries them; runs further apart carry their own.
- A member L keeps is a RESIDUAL, charged to its latest planned line note and named by the first protection, in
  `LINE_BLOCKS`' order, by which every cure is out -- the LATEST of its cures' first failures: `fixed` (no line note
  may move), `breath` (none may, one held as a phrase breath's fixed point), `compass` (no candidate removes it), each of S4.3's protections, `domain` (D_d) -- and none on G's own
  fixed spans.
- Must-reject: a member set off the checker's, a cured member with no departed note, and an admissible cure that
  lowers L's objective (L would not be optimal) each refuse (L030).
"""
from collections.abc import Hashable, Sequence
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import Note
from common.domain_line_plan import MemberRef, Residual
from planner import line_kernel_members
from planner.line_kernel import Layer, fixed_layer, greedy_line
from planner.line_kernel_cures import blocked_by, provenance
from planner.line_kernel_members import class_members
from planner.line_kernel_probe import solved
from planner.line_kernel_segment import prepare
from planner.line_kernel_solve import LineSolve, plan_line
from planner.line_kernel_types import Mark, Place
from tests.line_kernel_test import Q, Synth, SynthOnset, heard, window

_METRE: tuple[int, int] = (4, 4)
_ZERO: Fraction = Fraction(0)


def _runner(pitches: Sequence[int], *, start: Fraction = _ZERO) -> dict[int, list[Note]]:
    """Part 0: one quarter per pitch from *start*."""
    return {0: [Note(pitch=p, onset=start + i * Q, duration=Q, voice=0, degree=0) for i, p in enumerate(pitches)]}


def _g(synth: Synth, cands: tuple[tuple[int, ...], ...], *, start: Fraction = _ZERO, per: int = 2,
       quality: frozenset[int] = frozenset()) -> tuple[Layer, ...]:
    """G over one span of bar 1 in windows of *per* onsets (two: no apex unless asked)."""
    return greedy_line(adapter=synth, windows=[
        window(bar=1, part=1, start=start + i * Q, w=i // per, cands=cands[i:i + per], quality=quality)
        for i in range(0, len(cands), per)])


def _solve(layers: Sequence[Layer], fixed: dict[int, list[Note]], *, domain: int | None = None) -> LineSolve:
    return plan_line(layers=heard(layers), fixed=fixed, metre=_METRE, priced=True, domain=domain)


def _fifths(at: int, a1: int, b1: int, a2: int, b2: int) -> MemberRef:
    """The member whose arrival sounds at quarter *at*: (a1, b1) -> (a2, b2), runner over line."""
    return MemberRef(onset=at * Q, voices=(0, 1), pitches=(a1, b1, a2, b2))


def _blocks(solve: LineSolve) -> list[tuple[int, str]]:
    return [(m, r.blocked_by) for m, r in solve.residuals]


# ---- the members ------------------------------------------------------------------------------------------------

def check_the_members_are_the_checkers_with_the_grid_pair_it_names() -> None:
    notes = {**_runner((72, 74, 76)), 1: [Note(pitch=p, onset=i * Q, duration=Q, voice=1, degree=0)
                                          for i, p in enumerate((65, 67, 69))]}
    assert sorted(class_members(notes=notes, lines=frozenset({1}), metre=_METRE).values(), key=lambda m: m.onset) == [
        _fifths(1, 72, 65, 74, 67), _fifths(2, 74, 67, 76, 69)]


def check_a_member_set_off_the_checkers_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """Must-reject: the kernel's member identity is the checker's, asserted pair by pair (L017)."""
    notes = {**_runner((72, 74)), 1: [Note(pitch=p, onset=i * Q, duration=Q, voice=1, degree=0)
                                      for i, p in enumerate((65, 67))]}
    monkeypatch.setattr(line_kernel_members, "find_pair_metric_parallels", lambda *a, **k: [])
    with pytest.raises(AssertionError, match="are not the checker's"):
        class_members(notes=notes, lines=frozenset({1}), metre=_METRE)


# ---- cures ------------------------------------------------------------------------------------------------------

def check_a_departure_carries_the_member_it_cures() -> None:
    # G = (65, 67) under (72, 74): parallel fifths; L moves 67 to 69 (the kernel's own fixture).
    solve = _solve(_g(Synth(), ((65, 64), (67, 69, 64))), _runner((72, 74)))
    assert solve.departures == (1,) and solve.cures == ((_fifths(1, 72, 65, 74, 67),),) and solve.residuals == ()


def check_a_run_of_departures_carries_every_member_it_cures() -> None:
    # G = (65, 67, 72, 74) under (72, 74, 79, 81): fifths into every quarter. 65 and 74 cannot move; L moves 67 to 64
    # (curing the first two) and 72 to 69 (the third): ONE run of two departures, each carrying all three.
    solve = _solve(_g(Synth(), ((65,), (67, 64), (72, 69), (74,))), _runner((72, 74, 79, 81)))
    cured = (_fifths(1, 72, 65, 74, 67), _fifths(2, 74, 67, 79, 72), _fifths(3, 79, 72, 81, 74))
    assert solve.midis == (65, 64, 69, 74) and solve.departures == (1, 2) and solve.cures == (cured, cured)


def check_a_run_is_attributed_every_cure_within_two_beats() -> None:
    # G = (65, 67, 69) under (72, 74, 76); 67 cannot move, so each member is cured at its own outer note -- two runs,
    # each within two beats of both members, so each carries both (FM S4.3: the members a run removes within two beats).
    solve = _solve(_g(Synth(), ((65, 64), (67,), (69, 71))), _runner((72, 74, 76)))
    both = (_fifths(1, 72, 65, 74, 67), _fifths(2, 74, 67, 76, 69))
    assert solve.departures == (0, 2) and solve.cures == (both, both)


def check_runs_further_apart_than_two_beats_carry_their_own_cures() -> None:
    # Fifths into beat 2 and into beat 3 of bar 2, five beats apart; the middle notes cannot move.
    solve = _solve(_g(Synth(), ((65, 64), (67,), (64,), (65,), (64,), (67,), (69, 71))),
                   _runner((72, 74, 72, 74, 72, 74, 76)))
    assert solve.departures == (0, 6) and solve.cures == ((_fifths(1, 72, 65, 74, 67),), (_fifths(6, 74, 67, 76, 69),))


def check_a_cured_member_with_no_departed_note_is_refused() -> None:
    """Must-reject: a member gone from L's line while none of its notes departs (the surfaces disagree off the
    line)."""
    layers = heard(_g(Synth(), ((65, 64), (67, 69, 64))))
    fixed = _runner((72, 74))
    prep = prepare(layers=layers, fixed=fixed, metre=_METRE)
    forged = replace(solved(prep=prep, picks=(65, 67), midis=(65, 69), members=0), sounds=(65, 69))
    with pytest.raises(AssertionError, match="with none of its notes departed"):
        provenance(prep=prep, fixed=fixed, metre=_METRE, line=forged, domain=None)


# ---- residuals --------------------------------------------------------------------------------------------------

def check_no_candidate_that_removes_the_member_is_compass() -> None:
    # The family's hard filters admit G's notes alone, so no move removes the member.
    solve = _solve(_g(Synth(), ((65,), (67,))), _runner((72, 74)))
    assert solve.residuals == ((1, Residual(member=_fifths(1, 72, 65, 74, 67), blocked_by="compass")),)


def check_a_candidate_that_keeps_the_member_is_no_cure() -> None:
    # 53 at beat 1 sounds a twelfth under 72 and still rises in parallel into 67's fifth, so it keeps the member and
    # is no cure; the one cure, 64, attacks dissonant.
    def free(onset: SynthOnset, pos: int) -> tuple[Mark, ...]:
        return (Mark(name="attack", level=int(pos == 64), form=0),)
    solve = _solve(_g(Synth(free=free), ((65, 64, 53), (67,))), _runner((72, 74)))
    assert _blocks(solve) == [(1, "attack")]


def check_a_line_note_that_may_not_move_is_fixed() -> None:
    # The planned note is held at G (a shadow's octave joins it); the next is the shadow's own fixed layer.
    planned = replace(_g(Synth(), ((65, 64),))[0], held=True)
    shadow = fixed_layer(place=Place(part=1, bar=1, onset=Q, end=2 * Q, window=(1, 1), quality=frozenset(),
                                     seventh=None), pick=67, midi=67)
    assert _blocks(_solve((planned, shadow), _runner((72, 74)))) == [(0, "fixed")]


def check_a_line_note_a_phrase_breath_holds_names_breath() -> None:
    # The same member, its planned note held as a phrase breath's fixed point (`Layer.breath`): `breath`, never
    # `fixed` -- the residual names the breath that bars every cure (LINE_BLOCKS, stage BR).
    planned = replace(_g(Synth(), ((65, 64),))[0], held=True, breath=True)
    shadow = fixed_layer(place=Place(part=1, bar=1, onset=Q, end=2 * Q, window=(1, 1), quality=frozenset(),
                                     seventh=None), pick=67, midi=67)
    assert _blocks(_solve((planned, shadow), _runner((72, 74)))) == [(0, "breath")]


def check_a_member_on_g_s_own_fixed_span_is_no_residual() -> None:
    shadow = tuple(fixed_layer(place=Place(part=1, bar=1, onset=i * Q, end=(i + 1) * Q, window=(1, 0),
                                           quality=frozenset(), seventh=None), pick=p, midi=p)
                   for i, p in enumerate((65, 67)))
    solve = _solve(shadow, _runner((72, 74)))
    assert solve.members == 1 and solve.residuals == ()


def check_every_cure_worse_at_the_attack_is_attack() -> None:
    def free(onset: SynthOnset, pos: int) -> tuple[Mark, ...]:
        return (Mark(name="attack", level=int(pos in (64, 69)), form=0),)
    assert _blocks(_solve(_g(Synth(free=free), ((65, 64), (67, 69, 64))), _runner((72, 74)))) == [(1, "attack")]


def check_every_cure_worse_on_an_edge_key_is_prefix() -> None:
    keys = {65: (0, 0), 67: (1, 1), 69: (0, 2), 64: (2, 0)}

    def edge(onset: SynthOnset, state: Hashable, pos: int) -> tuple[Mark, ...]:
        return tuple(Mark(name="prefix", level=level, form=0) for level in keys[pos])
    assert _blocks(_solve(_g(Synth(edge=edge), ((65,), (67, 69, 64))), _runner((72, 74)))) == [(1, "prefix")]


def check_a_cure_dropping_a_quality_tone_is_quality() -> None:
    # G's 67 states the window's quality tone G (pc 7); the one cure, 69, drops it.
    solve = _solve(_g(Synth(), ((65,), (67, 69)), quality=frozenset({7})), _runner((72, 74)))
    assert _blocks(solve) == [(1, "quality")]


def check_a_cure_above_g_s_apex_is_apex() -> None:
    # One window of three strikes, G = (65, 67, 60): its apex is 67, so the one cure, 72 there, is out.
    solve = _solve(_g(Synth(), ((65,), (67, 72), (60,)), per=3), _runner((72, 74, 76)))
    assert _blocks(solve) == [(1, "apex")]


def _history(second: int) -> dict[int, list[Note]]:
    """Part 1 sounds 65 then *second* before the line starts at beat 3; the runner enters with it."""
    fixed = _runner((72, 74), start=2 * Q)
    fixed[1] = [Note(pitch=65, onset=_ZERO, duration=Q, voice=1, degree=0),
                Note(pitch=second, onset=Q, duration=Q, voice=1, degree=0)]
    return fixed


def check_a_cure_forming_an_l_only_instance_is_named_by_its_kind() -> None:
    # The only cure, 69 at beat 4, makes part 1 sound 65 69 65 69: an x-y-x-y G does not carry.
    solve = _solve(_g(Synth(), ((65,), (67, 69)), start=2 * Q), _history(69))
    assert _blocks(solve) == [(1, "xyxy")]


def check_the_blocker_is_the_latest_of_the_cures_first_failures() -> None:
    # Two cures: 64 at beat 3 attacks dissonant (`attack`), 69 at beat 4 forms the x-y-x-y (`xyxy`); every cure is out
    # only once `xyxy` is applied, so that is the blocker.
    def free(onset: SynthOnset, pos: int) -> tuple[Mark, ...]:
        return (Mark(name="attack", level=int(pos == 64), form=0),)
    solve = _solve(_g(Synth(free=free), ((65, 64), (67, 69)), start=2 * Q), _history(69))
    assert solve.departures == () and _blocks(solve) == [(1, "xyxy")]


def check_a_cure_outside_d_d_is_domain() -> None:
    solve = _solve(_g(Synth(), ((65, 64), (67, 69, 64))), _runner((72, 74)), domain=0)
    assert solve.departures == () and _blocks(solve) == [(1, "domain")]


def check_an_admissible_cure_below_l_s_objective_is_refused() -> None:
    """Must-reject: a line that keeps a member an admissible cure removes is not L's optimum (L030)."""
    layers = heard(_g(Synth(), ((65, 64), (67, 69, 64))))
    fixed = _runner((72, 74))
    prep = prepare(layers=layers, fixed=fixed, metre=_METRE)
    unpriced = solved(prep=prep, picks=(65, 67), midis=(65, 67), members=1)
    key = next(iter(prep.arrival_of))
    with pytest.raises(AssertionError, match="L is not optimal"):
        blocked_by(prep=prep, line=unpriced, key=key, domain=None)
