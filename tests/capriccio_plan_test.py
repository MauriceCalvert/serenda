"""The capriccio's plausibility facts (docs/Tier3_Design/plan_execute.md S7.2): what the plan reads before each choice
the executor commits, found by the 24-seed measurement -- a dissonance ends a strike only where the next strike resolves
it (planner.chordal_lands), the hands hold every onset of a strike (planner.chordal_keys.strike_holds), a struck 2nd
left open is owed to the next strike, no top line loops on its own (planner.chordal_figure.loops_alone), a support's
sets are held and walk on (planner.support_inner_plan), a sweep's run anchor moves on (realizer.sweep_line). Each fact
ships the input it must refuse."""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

import pytest

from planner.chordal_figure import dissonant, loops_alone
from planner.chordal_heads import Step
from planner.chordal_keys import strike_holds
from planner.chordal_lands import _owed, lands
from planner.support_inner_plan import plausible
from realizer.sweep_line import _run_notes
from tests.capriccio_chordal_test import _req
from tests.capriccio_walk_skip_test import _DEAD, _I, _VI, _request


def check_a_dissonance_lands_only_where_the_next_strike_resolves_it() -> None:
    """MUST-REJECT: the tenor ends strike 1 a semitone over the next strike's bass, whose key is the only chord tone a
    step from it (Bb/1012's dead strike); A4 over C major resolves to G4 or B4 over G; a consonance always lands, and so
    does anything at the body's last strike."""
    r = _req()
    bass: int = r.strikes[1].bass
    assert dissonant(pitch=bass + 1, slot=r.slots[0])
    assert not lands(r, k=0, i=2, last=bass + 1)
    assert lands(r, k=0, i=1, last=69)
    assert lands(r, k=0, i=2, last=60)
    assert lands(r, k=1, i=0, last=bass + 1)


def check_the_hands_hold_every_onset_of_a_strike() -> None:
    """MUST-REJECT: a stack four octaves wide over the bass; a close voicing over it is held."""
    r = _req()
    assert not strike_holds(r, k=0, step=Step(heads=(96, 84, 72)))
    assert strike_holds(r, k=0, step=Step(heads=(72, 67, 64)))


def check_a_struck_second_left_open_is_owed_to_the_next_strike() -> None:
    """Two parts striking a 2nd that both hold to the strike's end owe the next strike a step on from one of them; the
    same 2nd with one part stepping on inside the strike owes nothing."""
    r = _req()
    held = {0: [(Fraction(0), Fraction(1, 2), 74)], 1: [(Fraction(0), Fraction(1, 2), 72)], 3: [(Fraction(0), Fraction(1, 2), 48)]}
    stepped = {**held, 1: [(Fraction(0), Fraction(1, 4), 72), (Fraction(1, 4), Fraction(1, 4), 71)]}
    assert _owed(r, k=0, notes=held) == (((0, 74), (1, 72)),)
    assert _owed(r, k=0, notes=stepped) == ()


def check_a_top_line_looping_on_its_own_is_refused() -> None:
    """MUST-REJECT: E/1004 b15's variant, a 3-note figure (B4 A#4 G#4) struck four times in a half bar; the same figure
    falling a step each time is a sequence, not a loop."""
    cell = (Fraction(1, 16), Fraction(1, 32), Fraction(1, 32))

    def line(pitches: list[int]) -> list[tuple[Fraction, Fraction, int]]:
        onsets = [Fraction(14) + Fraction(1, 8) * (i // 3) + sum(cell[:i % 3], Fraction(0)) for i in range(len(pitches))]
        return [(o, cell[i % 3], p) for i, (o, p) in enumerate(zip(onsets, pitches))]

    assert loops_alone(line([71, 70, 68] * 4), (4, 4))
    assert not loops_alone(line([71, 70, 68, 69, 68, 66, 68, 66, 65, 66, 65, 63]), (4, 4))


def check_a_support_no_hand_can_hold_is_refused_before_it_is_executed() -> None:
    """MUST-REJECT: over a low bass, inner parts around G4 and C4 with the runner reserved a ninth above the alto are
    held by no two hands at any strike (D/1002's and G/1008's dead supports); a third above, they are."""
    low = _request(_I, _VI, bass=(36, 35), durations=(Fraction(1), Fraction(1)))
    assert all(plausible(low))
    with pytest.raises(AssertionError, match="can be held"):
        plausible(replace(low, runner_gap=13))
    assert all(plausible(_DEAD))


def check_a_sweep_run_never_restates_an_earlier_run() -> None:
    """A run's anchor moves on along the way it goes until its run restates none, then back against it; MUST-REJECT
    where every anchor within reach restates one; the landing run, fixed, is taken as it is."""
    ladder: list[int] = list(range(30))
    played: list[list[int]] = []
    with pytest.raises(AssertionError, match="restates an earlier run"):
        for _run in range(8):
            played.append(_run_notes(ladder=ladder, here=10, target=13, n=3, first=False, played=played, fixed=False,
                                     witness="W"))
    assert len(played) == 7 and len({tuple(p) for p in played}) == 7
    assert _run_notes(ladder=ladder, here=10, target=13, n=3, first=False, played=played, fixed=True,
                      witness="W") == played[0]
