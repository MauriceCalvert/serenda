"""L judges the SOUNDING surface, and departs only where spelling-neutral (docs/Tier3_Design/figure_memory.md A.0
R33 and R33b; planner/line_kernel_segment.py, line_kernel_probe.py, line_kernel_types.spelling_neutral), on the
kernel's SYNTHETIC adapters (tests/line_kernel_test.Synth: positions are MIDI pitches; a window states X(s), the pitch
classes the speller raises in it, which `heard` hands each layer as its `Spelling`). The runner is part 0, fixed; the
line is part 1, below it; 4/4. The neighbour clauses (R33b's 3 and 4) are read off a real speller in
tests/spun_line_sounding_test.py.

- L reads G's note at the pitch it SOUNDS (`Layer.sounds`): a natural fifth whose note sounds raised is no member,
  so L leaves it (the 006 bar 29 phantom cure); a natural sixth whose note sounds raised into a fifth is one, and the
  member L cures names the pitch it sounds.
- Must-reject: a departure onto a pitch class the slot raises is no departure -- L keeps G, and the member stands,
  blocked by `spelling`; where G's own note is on one, L keeps that onset and cures elsewhere.
- Must-reject: a layer whose sounding pitch nobody spelled is refused.
"""
from collections.abc import Sequence
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import Note
from common.domain_line_plan import MemberRef, Residual
from planner.line_kernel import Layer, greedy_line
from planner.line_kernel_solve import LineSolve, plan_line
from tests.line_kernel_test import Q, Synth, heard, window

_METRE: tuple[int, int] = (4, 4)
# The runner over G = (65, 67): C5 D5 over F4 G4, parallel fifths into beat 2 -- one member.
_RUNNER: dict[int, list[Note]] = {0: [Note(pitch=p, onset=i * Q, duration=Q, voice=0, degree=0)
                                      for i, p in enumerate((72, 74))]}


def _g(cands: tuple[tuple[int, ...], ...], *, raised: frozenset[int] = frozenset()) -> tuple[Layer, ...]:
    return greedy_line(adapter=Synth(), windows=[window(bar=1, part=1, start=Fraction(0), cands=cands, raised=raised)])


def _solve(layers: Sequence[Layer]) -> LineSolve:
    return plan_line(layers=heard(layers), fixed=_RUNNER, metre=_METRE, priced=True, domain=None)


def check_l_leaves_a_natural_fifth_that_sounds_augmented() -> None:
    # The slot raises F (pc 5), and G's F4 sounds F#4: F#4 -> G4 under C5 -> D5 is a tritone into a fifth. L's view is
    # the sounding one, so there is no member to cure; the natural view would move G4.
    layers = _g(((65,), (67, 69)), raised=frozenset({5}))
    solve = _solve((replace(layers[0], sounds=66), layers[1]))
    assert (solve.midis, solve.departures, solve.members, solve.residuals) == ((65, 67), (), 0, ())
    assert _solve(_g(((65,), (67, 69)))).departures == (1,)


def check_l_cures_a_sixth_that_sounds_a_fifth_naming_its_sounding_pitches() -> None:
    # The slot raises E (pc 4): G's E4 sounds F4, so C5/F4 -> D5/G4 is a member the natural view cannot see. L cures it
    # at beat 2 (G4 -> A4, both neutral), and the member it cures names F4, the pitch the checker reads.
    layers = _g(((64,), (67, 69)), raised=frozenset({4}))
    solve = _solve((replace(layers[0], sounds=65), layers[1]))
    assert (solve.midis, solve.departures) == ((64, 69), (1,))
    assert solve.cures == ((MemberRef(onset=Q, voices=(0, 1), pitches=(72, 65, 74, 67)),),)


def check_a_departure_onto_a_raised_pitch_class_is_no_departure() -> None:
    """Must-reject: the one cure, A4, lies on a pitch class the slot raises, so it is no departure; the member stands,
    blocked by `spelling` -- never named a `trade`, which L's optimality would refuse."""
    solve = _solve(_g(((65,), (67, 69)), raised=frozenset({9})))
    assert (solve.midis, solve.departures, solve.members) == ((65, 67), (), 1)
    fifths = MemberRef(onset=Q, voices=(0, 1), pitches=(72, 65, 74, 67))
    assert solve.residuals == ((1, Residual(member=fifths, blocked_by="spelling")),)


def check_g_s_note_on_a_raised_pitch_class_keeps_its_onset() -> None:
    """Must-reject: G's G4 lies on a pitch class the slot raises (sounding natural here, its raise suppressed), so L
    may not move it -- A4 there is refused although neutral -- and L cures at beat 1 instead (F4 -> E4)."""
    solve = _solve(_g(((65, 64), (67, 69, 64)), raised=frozenset({7})))
    assert (solve.midis, solve.departures, solve.members) == ((64, 67), (0,), 0)


def check_an_unspelled_layer_is_refused() -> None:
    """Must-reject: L judges the sounding surface, so a layer no one spelled is refused, naming its onset."""
    with pytest.raises(AssertionError, match=r"second_voice v1 bar 1 onset 0.*no sounding pitch"):
        plan_line(layers=_g(((65,), (67, 69))), fixed=_RUNNER, metre=_METRE, priced=True, domain=None)
