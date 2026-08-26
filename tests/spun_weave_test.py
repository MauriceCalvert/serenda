"""The figure's quality-tone weave (realizer.spun_weave, root_pin.md Stage 3).

The obligation: each essential quality tone (a seventh, a dim/aug fifth) the bar's slot owes
that the figure's literal cell missed takes ONE weak, non-opening onset -- and nothing else
moves. These check the discharge (diatonic and altered), the inertness guarantees (triad,
already-stated, no weak onset), idempotence, the stutter guard, and the must-reject fixture
(an owed tone no degree reaches is a planner fault, never inferred around).
"""
from fractions import Fraction

import pytest

from common.domain import HarmonicSlot
from realizer.spun_cell import RawNote
from realizer.spun_weave import weave_quality_tones
from register.skeleton import key_pos_midi

_PM = key_pos_midi("C")
_METRE: tuple[int, int] = (4, 4)
# C-major positions: 28=C4(60) 29=D4(62) 30=E4(64) 31=F4(65) 32=G4(67) 27=B3(59)


def _slot(*, root_pc: int, chord_pcs: frozenset[int],
          lowered: frozenset[int] = frozenset(),
          start: Fraction = Fraction(0), end: Fraction = Fraction(1)) -> HarmonicSlot:
    return HarmonicSlot(
        start=start, end=end, local_key="C", function="T", numeral="I", root_pc=root_pc,
        chord_pcs=chord_pcs, raised_natural_pcs=frozenset(), is_dominant_prep=False,
        lowered_natural_pcs=lowered)


def _weave(notes: list[RawNote], slot: HarmonicSlot, *, base_pos: int) -> list[RawNote]:
    return weave_quality_tones(
        notes=notes, slot=slot, base_pos=base_pos, metre=_METRE, pos_midi=_PM,
        figure_is_bass=False, inst_low=36, inst_high=84)


# One 4/4 bar in the running shape the spun cell tiles: quarters on the strong beats,
# eighths between. Pitches C4 D4 E4 F4 E4 D4 -- no seventh anywhere.
_RUN: list[RawNote] = [
    (Fraction(0), Fraction(1, 4), 60, 1),
    (Fraction(1, 4), Fraction(1, 8), 62, 2),
    (Fraction(3, 8), Fraction(1, 8), 64, 3),
    (Fraction(1, 2), Fraction(1, 4), 65, 4),
    (Fraction(3, 4), Fraction(1, 8), 64, 3),
    (Fraction(7, 8), Fraction(1, 8), 62, 2),
]


def check_a_plain_triad_is_byte_identical():
    """No quality tones owed -> the weave must not exist (the inertness the elaborate seam
    relies on)."""
    out = _weave(list(_RUN), _slot(root_pc=0, chord_pcs=frozenset({0, 4, 7})), base_pos=28)
    assert out == _RUN


def check_an_altered_seventh_takes_one_weak_onset():
    """C7 in a C frame: the seventh Bb is LOWERED B (natural 11 -> 10). The weave must move
    exactly one weak note onto natural B in the nearest octave (the speller lowers it), and
    the opening + both strong beats must stand untouched. The winner is the step-tied
    candidate nearest its target: D4 on beat 2 -> B3 (displacement 2, step from the opening C4)."""
    slot = _slot(root_pc=0, chord_pcs=frozenset({0, 4, 7, 10}), lowered=frozenset({11}))
    out = _weave(list(_RUN), slot, base_pos=28)
    assert out[1] == (Fraction(1, 4), Fraction(1, 8), 59, 7), (
        f"the weave must land D4 on B3 (natural 59, degree 7); got {out[1]}")
    assert [out[i] for i in (0, 2, 3, 4, 5)] == [_RUN[i] for i in (0, 2, 3, 4, 5)], (
        "everything but the one woven note must be byte-identical")


def check_a_diatonic_seventh_takes_one_weak_onset():
    """Dm7 (root 2, seventh C): a diatonic owed tone, no alteration in play. E4 on beat 2
    steps down to C4."""
    run = [
        (Fraction(0), Fraction(1, 4), 62, 2),
        (Fraction(1, 4), Fraction(1, 8), 64, 3),
        (Fraction(3, 8), Fraction(1, 8), 65, 4),
        (Fraction(1, 2), Fraction(1, 4), 67, 5),
        (Fraction(3, 4), Fraction(1, 8), 65, 4),
        (Fraction(7, 8), Fraction(1, 8), 64, 3),
    ]
    slot = _slot(root_pc=2, chord_pcs=frozenset({2, 5, 9, 0}))
    out = _weave(list(run), slot, base_pos=29)
    assert out[1] == (Fraction(1, 4), Fraction(1, 8), 60, 1), (
        f"the weave must land E4 on C4 (the seventh of Dm7); got {out[1]}")
    assert [out[i] for i in (0, 2, 3, 4, 5)] == [run[i] for i in (0, 2, 3, 4, 5)]


def check_the_weave_is_idempotent():
    """A woven bar owes nothing -- weaving it again must be byte-identical (the postcondition
    the checker's essential set reads)."""
    slot = _slot(root_pc=0, chord_pcs=frozenset({0, 4, 7, 10}), lowered=frozenset({11}))
    once = _weave(list(_RUN), slot, base_pos=28)
    assert _weave(list(once), slot, base_pos=28) == once


def check_a_bar_with_no_weak_onset_declines():
    """Two half-notes on the strong beats: no weak onset exists, so the weave must decline
    (the honest ceiling -- the relief gate keeps this shape off quality-bearing bars)."""
    relief = [(Fraction(0), Fraction(1, 2), 64, 3), (Fraction(1, 2), Fraction(1, 2), 60, 1)]
    slot = _slot(root_pc=0, chord_pcs=frozenset({0, 4, 7, 10}), lowered=frozenset({11}))
    assert _weave(list(relief), slot, base_pos=28) == relief


def check_the_stutter_guard_refuses_an_equal_neighbour():
    """A sub-bar slot [0, 3/8) whose only candidate would duplicate the next note's pitch
    (a B3 just OUTSIDE the slot window, so it discharges nothing): the weave must decline
    rather than emit a repeated-note stutter. With that neighbour a step away instead, the
    same candidate is taken -- the pair falsifies the guard in both directions."""
    slot = _slot(root_pc=0, chord_pcs=frozenset({0, 4, 7, 10}), lowered=frozenset({11}),
                 end=Fraction(3, 8))
    stutter = [
        (Fraction(0), Fraction(1, 4), 60, 1),
        (Fraction(1, 4), Fraction(1, 8), 62, 2),   # the only in-window weak candidate
        (Fraction(3, 8), Fraction(1, 8), 59, 7),   # B3, outside the slot window
        (Fraction(1, 2), Fraction(1, 2), 64, 3),
    ]
    assert _weave(list(stutter), slot, base_pos=28) == stutter
    clear = [stutter[0], stutter[1],
             (Fraction(3, 8), Fraction(1, 8), 57, 6),   # A3 instead: no stutter
             stutter[3]]
    out = _weave(list(clear), slot, base_pos=28)
    assert out[1] == (Fraction(1, 4), Fraction(1, 8), 59, 7)


def check_an_unreachable_owed_tone_is_REJECTED():
    """A chord pc no diatonic degree reaches, with no alteration declared, is a
    planner/slot disagreement -- the weave must throw the same contract chord_snap_offsets
    enforces, never quietly leave the tone unstated."""
    slot = _slot(root_pc=0, chord_pcs=frozenset({0, 4, 7, 1}))
    with pytest.raises(AssertionError, match="owes quality tone"):
        _weave(list(_RUN), slot, base_pos=28)
