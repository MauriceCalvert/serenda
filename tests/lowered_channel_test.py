"""The LOWERED alteration channel, and the checker it repairs (planner_authority.md S10.3).

`raised_from_chord` was a checker that could not fail. It read every non-diatonic pc as
`(pc - 1) % 12` raised and asserted that natural was diatonic -- but a flat-side pc is ALWAYS a
semitone above some diatonic pc, so the assert passed on the whole flat side and filed it under
the wrong name. In C, A-flat became "G raised": engraved G-sharp, and reverted to a plain G
wherever a line descended into it.

The repair is that the alteration is DECLARED, never inferred, because the chord alone cannot
say which reading is meant.

**Read `check_an_UNDECLARED_flat_side_pc_still_reads_as_RAISED` before believing the repair is
bigger than it is.** It does NOT make the checker fallible -- the ambiguity is irreducible and the
surviving assert is unfalsifiable in every key, which is measured here rather than asserted. What
it repairs is that the old code presented a GUESS as a validated fact.
"""
from fractions import Fraction

import pytest

from common.domain import HarmonicSlot
from common.testing.dto_builders import a_grid, a_slot
from theory.chord_spelling import quality_pcs
from theory.grid_harmony import alterations_from_chord, natural_scale_pcs, spell_line

# `iv` in C major -- the minor subdominant, the cheapest real modal mixture in the design
# (S10.8 step 3a) and the case that refuted this spec's own "it is a chord tone, not a root".
_IV_IN_C: frozenset[int] = quality_pcs(root_pc=5, quality="minor")   # F, A-flat, C
_G: int = 7          # the natural pc A-flat is one semitone above -- the old misfiling
_A: int = 9          # the natural pc A-flat is one semitone below -- the true reading


def check_iv_in_c_is_the_case_that_used_to_misfile():
    """The premise of every other check here, pinned so the fixture cannot rot into a
    tautology: the flat sixth really is a semitone above a diatonic degree, which is why the
    old assert passed."""
    assert sorted(_IV_IN_C) == [0, 5, 8], "iv in C is F, A-flat, C"
    assert (8 - 1) % 12 == _G, (  # lawcheck: L028 pitch-class arithmetic, pc space throughout
        "A-flat sits a semitone above G, which IS diatonic to C")


def check_a_declared_lowering_is_read_as_LOWERED_not_raised():
    raised, lowered = alterations_from_chord(
        chord_pcs=_IV_IN_C, local_key="C", lowers=frozenset({_A}))
    assert lowered == frozenset({_A}), "the A-flat must be filed as a lowered A"
    assert raised == frozenset(), "and must NOT also be filed as a raised G"


def check_an_UNDECLARED_flat_side_pc_still_reads_as_RAISED_and_that_is_irreducible():
    """**This check exists to record a NEGATIVE result, and it was written the other way round
    first.** The intent was to prove the repaired checker rejects an undeclared `iv` in C. It
    cannot, and it must not: pc 8 in C is "G raised" and "A lowered" equally, and pc 8 in A minor
    is the leading tone of a genuine dominant that declares nothing. A chord cannot be asked
    which its author meant.

    `check_the_surviving_assert_is_unfalsifiable_in_every_key` below measures how general that
    is. So raised is a documented DEFAULT here, not a deduction -- which is the actual repair,
    since the old code presented the same guess as a validated fact."""
    raised, lowered = alterations_from_chord(chord_pcs=_IV_IN_C, local_key="C")
    assert raised == frozenset({_G}) and lowered == frozenset()


def check_the_surviving_assert_is_unfalsifiable_in_every_key():
    """The measurement behind the negative result above, kept as a check so nobody writes a
    reject fixture for that assert and is puzzled when it will not fire. In EVERY key every
    chromatic pc sits a semitone above some diatonic pc, so `natural in scale` always holds."""
    for key in ("C", "Am", "G", "Fm", "F#", "Ebm"):
        scale = frozenset(natural_scale_pcs(key=key))
        unreachable = [pc for pc in range(12)
                       if pc not in scale and (pc - 1) % 12 not in scale]  # lawcheck: L028 pc space
        assert not unreachable, (
            f"{key}: pcs {unreachable} would reject -- if this ever fires the assert has "
            f"become falsifiable and the docstring's claim needs revisiting")


def check_lowers_declared_in_the_wrong_frame_is_REJECTED():
    """A caller passing the ALTERED pc (8, the A-flat) instead of the natural it alters (9)
    is the obvious mistake, and it must not read as 'nothing is lowered'."""
    with pytest.raises(AssertionError, match="not diatonic"):
        alterations_from_chord(chord_pcs=_IV_IN_C, local_key="C", lowers=frozenset({8}))


def check_a_genuine_raise_still_reads_as_raised():
    """The dominant of A minor is E, G-sharp, B -- a real raised 7th, and the behaviour that
    must not regress while the flat side is added."""
    raised, lowered = alterations_from_chord(
        chord_pcs=frozenset({4, 8, 11}), local_key="Am")
    assert raised == frozenset({_G}) and lowered == frozenset()


def check_a_pc_declared_BOTH_ways_is_REJECTED_by_the_slot():
    with pytest.raises(AssertionError, match="BOTH raised and lowered"):
        HarmonicSlot(
            start=Fraction(0), end=Fraction(1), local_key="C", function="T", numeral="I",
            root_pc=0, chord_pcs=frozenset({0, 4, 7}),
            raised_natural_pcs=frozenset({_A}), is_dominant_prep=False,
            lowered_natural_pcs=frozenset({_A}))


def _line(midis: list[int], slot: HarmonicSlot) -> list[int]:
    return spell_line(midis=midis,
                      onsets=[Fraction(i, 4) for i in range(len(midis))],
                      grid=a_grid(slots=(slot,)))


def check_a_lowering_SURVIVES_a_stepwise_descent():
    """THE POINT OF THE WHOLE CHANNEL. Pass 1 suppresses a RAISE on a stepwise descent -- a
    falling leading tone is no leading tone. Modal mixture is the opposite case: lowered-7 and
    lowered-6 are 61% of Bach's major-mode chromatic content and descend by nature. Under the
    old misfiling this line emitted A, G (both alterations lost); it must now emit A-flat, G."""
    slot = a_slot(lowered_natural_pcs=frozenset({_A}))
    assert _line([69, 67], slot) == [68, 67], "A descending to G must sound A-flat, then G"


def check_a_lowering_applies_ascending_too():
    slot = a_slot(lowered_natural_pcs=frozenset({_A}))
    assert _line([67, 69], slot) == [67, 68]


def check_the_raise_still_reverts_on_a_stepwise_descent():
    """Pass 1's exception is untouched -- the asymmetry is deliberate, not an oversight."""
    slot = a_slot(raised_natural_pcs=frozenset({_A}))
    assert _line([69, 67], slot) == [69, 67], "the raise is suppressed falling away by step"
    assert _line([69, 74], slot) == [70, 74], "and applies when the line does not fall"


def check_an_empty_channel_leaves_every_line_untouched():
    """Every genre today declares no lowering at all, so an empty channel must be an ordinary
    slot that changes nothing. This is the byte-identity gate in miniature."""
    slot = a_slot()
    assert slot.lowered_natural_pcs == frozenset()
    assert _line([69, 67, 65, 64], slot) == [69, 67, 65, 64]
