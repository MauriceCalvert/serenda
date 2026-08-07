"""The augmented-second revert must not eat the FLAT side (planner_authority.md S10.3).

``_revert_augmented_seconds`` exists to clean up after suppression: where suppression leaves a
raised note three semitones from an unaltered neighbour, the raise reverts too, so no augmented
second is left behind. It was written when only RAISES existed, and it identifies its target
through two proxies that were safe then and are false now that the lowered channel is live:

  1. ``out != midis`` proxies "was RAISED" -- a LOWERED note satisfies it too.
  2. ``gap == 3 semitones`` proxies "is an augmented second" -- a MINOR THIRD is also three
     semitones.

Proxy 2 was safe only because proxy 1 constrained it: a raised note three semitones from a
natural one, inside a diatonic line, genuinely is the raised-7th-against-natural-6th case. Admit
lowerings and a three-semitone gap is usually just a minor third.

Measured on prelude/C/1000 (planner_authority.md S11.7b): G4 -> Bb4 in the I slot and C5 -> Eb5
in the IV slot are plain minor thirds, and the loop reverted both -- so the chord's declared
seventh sounded natural, and `chord_not_stated` reported a tone the planner had asked for and the
speller had thrown away.

An augmented second is a SECOND stretched to three semitones, so the test is on the interval in
its NATURAL form -- a second (one or two semitones) -- not on the altered gap alone. Both proxies
are repaired here; repairing only the first would leave minor thirds reverting wherever a raise
sits beside one.

The rejecting fixtures: `check_a_lowered_note_a_minor_third_below_...` and its end-to-end sibling
both FAIL on the unrepaired loop, which reverts the lowering.
"""
from fractions import Fraction

from common.testing.dto_builders import a_grid, a_slot
# `grid_harmony` imports `spell_lines` back from `grid_harmony_spelling` at its own foot, so
# the spelling module must be reached THROUGH it -- importing the sibling first hits the
# half-initialised package. The public entry point is `grid_harmony` by design (see its docstring).
from theory.grid_harmony import spell_lines
from theory.grid_harmony_spelling import _revert_augmented_seconds

# G4, B4 and the Bb the slot's declared lowering makes of the B: a MINOR THIRD, not an
# augmented second, and the exact pair measured in bar 23 of prelude/C/1000.
_G4: int = 67
_B4: int = 71
_B_FLAT4: int = 70
_B_NATURAL_PC: int = 11
# F4, G4 and the G# a raised leading tone makes of the G: a genuine AUGMENTED SECOND, since
# F -> G is a second in natural form.
_F4: int = 65
_G4_NAT: int = 67
_G_SHARP4: int = 68


def _reverted(*, out: list[int], naturals: list[int]) -> list[int]:
    line = list(out)
    _revert_augmented_seconds(out_line=line, midis=naturals)
    return line


def check_a_lowered_note_a_minor_third_from_its_neighbour_SURVIVES() -> None:
    """THE REJECT FIXTURE. G -> Bb is a minor third; the unrepaired loop sees three semitones
    with one side altered and reverts the Bb to B natural, deleting the chord's seventh."""
    got = _reverted(out=[_G4, _B_FLAT4], naturals=[_G4, _B4])
    assert got == [_G4, _B_FLAT4], (
        f"a lowering a minor third from an unaltered neighbour must survive the loop -- "
        f"G-Bb is not an augmented second; got {got}")


def check_a_genuine_augmented_second_STILL_reverts() -> None:
    """The loop's actual purpose, kept. F -> G is a second in natural form, so F -> G# is three
    semitones across a second: an augmented second, and the raise reverts."""
    got = _reverted(out=[_F4, _G_SHARP4], naturals=[_F4, _G4_NAT])
    assert got == [_F4, _G4_NAT], (
        f"a raised 7th an augmented second above a natural 6th must still revert; got {got}")


def check_the_loop_reverts_a_RAISE_on_either_side() -> None:
    """The symmetry is kept: the raise reverts whichever side of the pair carries it. The pair
    must DESCEND for this case -- with the raise on the lower side an ascending three-semitone
    gap needs the naturals a third apart, which is not an augmented second at all."""
    got = _reverted(out=[_G_SHARP4, _F4], naturals=[_G4_NAT, _F4])
    assert got == [_G4_NAT, _F4], (
        f"a descending augmented second (G# down to F) must revert its raise too; got {got}")


def check_a_LOWERING_is_never_reverted_even_across_a_true_second() -> None:
    """Proxy 1, pinned independently of proxy 2. D -> E is a second, so Db -> E really is three
    semitones across a second -- and it is still not the loop's business. Pass 3 has no descent
    exception by design: lowered-6 and lowered-7 are 61% of Bach's major-mode chromatic content,
    and a revert here would delete modal mixture exactly where the corpus puts it."""
    d4, e4, d_flat4 = 62, 64, 61
    got = _reverted(out=[d_flat4, e4], naturals=[d4, e4])
    assert got == [d_flat4, e4], (
        f"a lowering must never be reverted by the augmented-second cleanup; got {got}")


def check_END_TO_END_a_declared_lowering_reaches_the_output() -> None:
    """The bar-23 repro through the real speller. A slot declaring B lowered, a line sounding G
    then B: the B must come out as Bb. Falsifiable on the unrepaired loop, which returns B
    natural -- which is how the planner's seventh went missing while every layer above looked
    correct."""
    grid = a_grid(slots=(a_slot(
        start=Fraction(0), end=Fraction(1),
        chord_pcs=frozenset({0, 4, 7, 10}),
        lowered_natural_pcs=frozenset({_B_NATURAL_PC}),
    ),))
    got = spell_lines(
        lines=[([_G4, _B4], [Fraction(0), Fraction(1, 4)])], grid=grid)
    assert got == [[_G4, _B_FLAT4]], (
        f"the slot declares B lowered, so the line must sound G then Bb; got {got}")
