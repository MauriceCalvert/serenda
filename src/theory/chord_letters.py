"""theory.chord_letters -- a slot chord's member LETTERS, and a letter's degree in a key (G3d,
`docs/Tier3_Design/scarlatti_grips/design.md` S3.3).

A grip tone's degree is its chord LETTER, not the sharp-default degree of its pitch class: the chord is stacked in
thirds over its root, so bII in C spells D-flat F A-flat (degree 2, which `output.spelling.spell_voice` folds to
D-flat), never C-sharp E-sharp G-sharp. The one path every grip tone that is a chord member takes; a passing grip
tone's letter is its position's, an octave grip's its line note's (the candidates', S6.5).

Letters are indices 0..6 into `common.constants.NOTE_LETTERS` (0 = C .. 6 = B).
"""
from common.constants import NATURAL_PC, NOTE_LETTERS
from common.domain import HarmonicSlot

_PCS: int = 12
_LETTERS: int = len(NOTE_LETTERS)
# Semitones above the root -> letters above it: the root itself, a 2nd (1-2), a 3rd (3-4), a 4th (5), a 5th (6-8:
# diminished, perfect, augmented), a 7th (9-11: the diminished seventh is a 7th, never a 6th).
_LETTER_STEPS: tuple[int, ...] = (0, 1, 1, 2, 2, 3, 4, 4, 4, 6, 6, 6)
# A signed semitone offset folded into -5..6, so a flat reads negative.
_FOLD_BELOW: int = 5
# A member sits within ONE semitone of its letter's natural (a single sharp or flat).
_MAX_ALTER: int = 1


def _alteration(*, pc: int, letter: int) -> int:
    """The signed semitones from *letter*'s natural pitch class to *pc*, in -5..6."""
    natural: int = NATURAL_PC[NOTE_LETTERS[letter]]
    return (pc - natural + _FOLD_BELOW) % _PCS - _FOLD_BELOW  # lawcheck: L028 pitch-class wrap


def _stack(*, slot: HarmonicSlot, root_letter: int) -> dict[int, int]:
    """Each chord pc -> its letter when the chord is stacked in thirds over *root_letter*."""
    return {
        pc: (root_letter + _LETTER_STEPS[(pc - slot.root_pc) % _PCS]) % _LETTERS  # lawcheck: L028 pitch-class wrap
        for pc in slot.chord_pcs
    }


def member_letters(*, slot: HarmonicSlot) -> dict[int, int]:
    """Each slot chord pc -> its LETTER index (0=C .. 6=B): the root letter is the one that stacks every member in
    thirds above it (interval above the root 3-4 st -> +2 letters, 6-8 -> +4, 9-11 -> +6, 1-2 -> +1, 5 -> +3) with
    each member within one semitone of its letter's natural; among valid root letters, the fewest altered members,
    then the sharp side. A chord no letter stacks is refused (a numeral the grammar does not admit)."""
    assert slot.root_pc in slot.chord_pcs, (
        f"slot {slot.numeral} in {slot.local_key}: root pc {slot.root_pc} is not in its chord {sorted(slot.chord_pcs)}")
    ranked: list[tuple[int, int, int, dict[int, int]]] = []
    for root_letter in range(_LETTERS):
        letters: dict[int, int] = _stack(slot=slot, root_letter=root_letter)
        alters: list[int] = [_alteration(pc=pc, letter=letter) for pc, letter in letters.items()]
        if all(abs(a) <= _MAX_ALTER for a in alters):
            ranked.append((sum(1 for a in alters if a), -sum(alters), root_letter, letters))
    assert ranked, (
        f"slot {slot.numeral} in {slot.local_key} (root pc {slot.root_pc}, chord {sorted(slot.chord_pcs)}): no root "
        f"letter stacks every member in thirds within one accidental -- the grid drew a chord the numeral grammar "
        f"does not admit; fix its numeral or chord_pcs at the planner")
    return min(ranked, key=lambda r: r[:3])[3]


def letter_degree(*, letter: int, local_key: str) -> int:
    """The 1-based degree of *letter* in *local_key* (spell_voice reads (degree, local_key) back to the letter)."""
    assert 0 <= letter < _LETTERS, f"letter index {letter} outside 0..{_LETTERS - 1}"
    assert local_key[:1] in NOTE_LETTERS, f"key {local_key!r} has no letter tonic"
    return (letter - NOTE_LETTERS.index(local_key[0])) % _LETTERS + 1  # lawcheck: L028 letter wrap -- identity
