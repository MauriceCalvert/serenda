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
from common.domain_line_plan import RawNote
from realizer.spun_weave import _envelope_class, weave_quality_tones
from register.skeleton import key_pos_midi

_PM = key_pos_midi("C")
_METRE: tuple[int, int] = (4, 4)
# C-major positions: 28=C4(60) 29=D4(62) 30=E4(64) 31=F4(65) 32=G4(67) 27=B3(59)


def _slot(*, root_pc: int, chord_pcs: frozenset[int],
          raised: frozenset[int] = frozenset(),
          start: Fraction = Fraction(0), end: Fraction = Fraction(1)) -> HarmonicSlot:
    # Raises only: the slot has no flat side (#0360).
    return HarmonicSlot(
        start=start, end=end, local_key="C", function="T", numeral="I", root_pc=root_pc,
        chord_pcs=chord_pcs, raised_natural_pcs=raised, is_dominant_prep=False)


def _weave(notes: list[RawNote], slot: HarmonicSlot, *, base_pos: int) -> list[RawNote]:
    return weave_quality_tones(
        notes=notes, slot=slot, base_pos=base_pos, metre=_METRE, pos_midi=_PM,
        figure_below=False, inst_low=36, inst_high=84)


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
    """C7 in a C frame: the seventh is pitch class 10, and sharp-side that is a RAISED A --
    degree 6 -- not a lowered B (#0360). The weave must move exactly one weak note onto
    natural A in the nearest octave (the speller raises it to B-flat), and the opening +
    both strong beats must stand untouched.

    The winner moved with the target: reaching A instead of B, the nearest step-tied weak
    candidate is E4 on the second half of beat 3, not D4 on beat 2. Same discharge, same
    sounding pitch, one degree across."""
    slot = _slot(root_pc=0, chord_pcs=frozenset({0, 4, 7, 10}), raised=frozenset({9}))
    out = _weave(list(_RUN), slot, base_pos=28)
    assert out[4] == (Fraction(3, 4), Fraction(1, 8), 69, 6), (
        f"the weave must land E4 on A4 (natural 69, degree 6); got {out[4]}")
    assert [out[i] for i in (0, 1, 2, 3, 5)] == [_RUN[i] for i in (0, 1, 2, 3, 5)], (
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
    slot = _slot(root_pc=0, chord_pcs=frozenset({0, 4, 7, 10}), raised=frozenset({9}))
    once = _weave(list(_RUN), slot, base_pos=28)
    assert _weave(list(once), slot, base_pos=28) == once


def check_a_bar_with_no_weak_onset_declines():
    """Two half-notes on the strong beats: no weak onset exists, so the weave must decline
    (the honest ceiling -- the relief gate keeps this shape off quality-bearing bars)."""
    relief = [(Fraction(0), Fraction(1, 2), 64, 3), (Fraction(1, 2), Fraction(1, 2), 60, 1)]
    slot = _slot(root_pc=0, chord_pcs=frozenset({0, 4, 7, 10}), raised=frozenset({9}))
    assert _weave(list(relief), slot, base_pos=28) == relief


def check_the_stutter_guard_refuses_an_equal_neighbour():
    """A sub-bar slot [0, 3/8) whose only candidate would duplicate the next note's pitch
    (a B3 just OUTSIDE the slot window, so it discharges nothing): the weave must decline
    rather than emit a repeated-note stutter. With that neighbour a step away instead, the
    same candidate is taken -- the pair falsifies the guard in both directions."""
    slot = _slot(root_pc=0, chord_pcs=frozenset({0, 4, 7, 10}), raised=frozenset({9}),
                 end=Fraction(3, 8))
    # The duplicate is A3, not B3: sharp-side the owed tone is reached through degree 6
    # (#0360), so that is the pitch a candidate would stutter against.
    stutter = [
        (Fraction(0), Fraction(1, 4), 60, 1),
        (Fraction(1, 4), Fraction(1, 8), 62, 2),   # the only in-window weak candidate
        (Fraction(3, 8), Fraction(1, 8), 57, 6),   # A3, outside the slot window
        (Fraction(1, 2), Fraction(1, 2), 64, 3),
    ]
    assert _weave(list(stutter), slot, base_pos=28) == stutter
    clear = [stutter[0], stutter[1],
             (Fraction(3, 8), Fraction(1, 8), 59, 7),   # B3 instead: no stutter
             stutter[3]]
    out = _weave(list(clear), slot, base_pos=28)
    assert out[1] == (Fraction(1, 4), Fraction(1, 8), 57, 6)


def check_an_unreachable_owed_tone_is_REJECTED():
    """A chord pc no diatonic degree reaches, with no alteration declared, is a
    planner/slot disagreement -- the weave must throw the same contract chord_snap_offsets
    enforces, never quietly leave the tone unstated."""
    slot = _slot(root_pc=0, chord_pcs=frozenset({0, 4, 7, 1}))
    with pytest.raises(AssertionError, match="owes quality tone"):
        _weave(list(_RUN), slot, base_pos=28)


@pytest.mark.parametrize("figure_below, free, toward, too_far", [(True, 40, 62, 63), (False, 70, 46, 45)],
                         ids=["figure below its second voice", "figure above it"])
def check_the_envelope_widens_freely_on_the_figures_own_side(figure_below: bool, free: int, toward: int,
                                                             too_far: int) -> None:
    """The weave's side is a SIDE (`figure_below`, the planned texture's: the runner not above its principal; the
    parts core's K5 split it from the opening's `runner_is_foundation`): against the bar's envelope [48, 60] a woven
    pitch past the figure's FREE edge ranks 1 however far, one toward the second voice ranks 2 up to two semitones
    past the envelope and is refused beyond. Falsifiable against a weave that ignored the side: the two rows swap."""
    lo, hi = 48, 60
    assert _envelope_class(nat=54, lo=lo, hi=hi, figure_below=figure_below) == 0
    assert _envelope_class(nat=free, lo=lo, hi=hi, figure_below=figure_below) == 1
    assert _envelope_class(nat=toward, lo=lo, hi=hi, figure_below=figure_below) == 2
    assert _envelope_class(nat=too_far, lo=lo, hi=hi, figure_below=figure_below) is None
