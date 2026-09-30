"""The ENTRY-SEAM law: how an episode may hand its two voices to the stamp that follows it.

`docs/Tier4_Specs/fingerprints_w1_form.md` S4.7c (*The entry seam*), measured on Bach by
`tools/mine_entry_seam.py` (`data/mined/<slice>/entry_seam.yaml`), which classes Bach's own
episode-to-entry joins with THIS module, so the law and its measurement cannot drift apart.

A POSITIVE law, complete by construction: it names what is ALLOWED, so a candidate the law admits
is lawful whatever interval it sounds, and nothing depends on a list of forbidden intervals being
exhaustive (the refusal gate this replaces blacklisted two intervals and handed the seam to a
candidate that leapt a seventh -- S4.7c, *The 24-25 seam*).

- **Melody, per voice**: from its last note into its first note of the stamp, each voice moves by a
  step, a consonant leap (a third, fourth, fifth, sixth or octave, SPELLED -- an augmented or
  diminished one is not consonant), a repeat into an opening that then MOVES, or a dissonant leap (a
  tritone, a seventh, an altered third or sixth, anything beyond the octave) that the stamp's next
  note in that voice leaves by step. An augmented second is never lawful, and neither is a repeat
  into an opening that repeats its first note: the voice would sound one pitch three times across
  the seam and the entry could not be heard to begin (Bob, D/37 bar 42, 2026-09-30; every Bach
  repeat into an entry, 13 of 13 in the inventions and duetti, enters an opening that moves).
- **Parallels, per pair**: the episode's closing vertical does not move into the stamp's opening
  vertical by parallel perfect intervals (D013's own predicate, `is_parallel_perfect_pair`).

SPELLING is the engine's sharp-only reading (#0360): a pitch class in its key's natural scale is
that natural, any other is the natural a semitone below raised (`theory.grid_harmony.degree_of_pc`).
Both pitches of a move are spelled in ONE key, the key of its ARRIVAL (the stamp's first note):
the seam is where the key changes, and the move is heard into the key it arrives in. D/37 bar 24:
D#5 into C5 in E minor is the raised seventh falling to the lowered sixth, an augmented second
that only the letters see; spelled in the episode's B minor the C would read B#, a third.
"""
from __future__ import annotations

from dataclasses import dataclass

from checker.piece_checker_parallels import is_parallel_perfect_pair
from theory.grid_harmony import degree_of_pc
from theory.melodic_motion import SAME, STEP, size_name

REPEAT: str = "repeat"
STEP_MOVE: str = "step"
CONSONANT_LEAP: str = "consonant leap"
RESOLVED_LEAP: str = "dissonant leap resolved by step"
UNRESOLVED_LEAP: str = "dissonant leap unresolved"
AUGMENTED_SECOND: str = "augmented second"
REPEAT_INTO_REPEAT: str = "repeat into a repeated opening"
# Every class `join_move` returns, in the order a report lists them.
MOVE_CLASSES: tuple[str, ...] = (
    STEP_MOVE, CONSONANT_LEAP, REPEAT, RESOLVED_LEAP, UNRESOLVED_LEAP, AUGMENTED_SECOND,
    REPEAT_INTO_REPEAT)
# The law's allowed set: the spine (a step) and its partners.
LAWFUL_MOVES: frozenset[str] = frozenset({STEP_MOVE, CONSONANT_LEAP, REPEAT, RESOLVED_LEAP})

# `theory.melodic_motion` size names a consonant leap can take (its tritone, seventh and
# beyond_octave are the dissonant ones).
_CONSONANT_SIZES: frozenset[str] = frozenset({"third", "fourth", "fifth", "sixth", "octave"})
_LETTERS: str = "CDEFGAB"
# The semitones a PERFECT, MAJOR or MINOR interval of each generic size spans, unison to seventh
# (index = letter steps); a leap outside its size's set is augmented or diminished.
_UNALTERED_SEMITONES: tuple[frozenset[int], ...] = (
    frozenset({0, 12}), frozenset({1, 2}), frozenset({3, 4}), frozenset({5}), frozenset({7}),
    frozenset({8, 9}), frozenset({10, 11}))
_AUGMENTED_SECOND_SEMITONES: int = 3


def _letter(*, midi: int, key: str) -> int:
    """The pitch's letter index, C = 0 .. B = 6, read off *key*'s natural scale (sharp-only)."""
    degree: int = degree_of_pc(pc=midi % 12, key=key)  # lawcheck: L028 midi -> pitch class
    return (_LETTERS.index(key[0]) + degree - 1) % 7  # lawcheck: L028 letter wrap -- identity


def _altered(*, last: int, first: int, key: str) -> bool:
    """True when the leap is augmented or diminished by its letters in *key* (within an octave)."""
    upper, lower = max(last, first), min(last, first)
    steps: int = (_letter(midi=upper, key=key) - _letter(midi=lower, key=key)) % 7  # lawcheck: L028 letter wrap -- identity
    return upper - lower not in _UNALTERED_SEMITONES[steps]


def join_move(*, last: int, first: int, second: int | None, key: str) -> str:
    """The class of one voice's move from its last episode pitch *last* into the stamp's *first*,
    *second* being the stamp's next pitch in that voice (None when it has none) and *key* the
    arrival's key, the one both pitches are spelled in."""
    size: int = abs(first - last)
    name: str = size_name(size)
    if name == SAME:
        return REPEAT_INTO_REPEAT if second == first else REPEAT
    if name == STEP:
        return STEP_MOVE
    altered: bool = name != "beyond_octave" and _altered(last=last, first=first, key=key)
    if altered and size == _AUGMENTED_SECOND_SEMITONES:
        return AUGMENTED_SECOND
    if name in _CONSONANT_SIZES and not altered:
        return CONSONANT_LEAP
    if second is not None and size_name(abs(second - first)) == STEP:
        return RESOLVED_LEAP
    return UNRESOLVED_LEAP


@dataclass(frozen=True)
class StampOpening:
    """One voice's opening in the stamp after an episode: its first two pitches there (the second
    None when the stamp gives it one note), and the key its first is spelled in."""
    first: int
    second: int | None
    key: str


def seam_lawful(
    *, closing: tuple[int, int], openings: tuple[StampOpening | None, StampOpening | None],
    opening_vertical: tuple[int, int] | None,
) -> bool:
    """The whole law at one seam, for a pair of voices in one fixed order: *closing* their last
    sounding pitches in the episode, *openings* their openings in the stamp (None for a voice the
    stamp does not sound), *opening_vertical* the stamp's first common vertical (the #0008 seam
    contract's, None when the pair shares no offset there). Lawful iff every sounding voice moves
    lawfully and the closing vertical does not move into the opening one by parallel perfects."""
    for last, opening in zip(closing, openings):
        if opening is not None and join_move(
                last=last, first=opening.first, second=opening.second, key=opening.key,
        ) not in LAWFUL_MOVES:
            return False
    return opening_vertical is None or not is_parallel_perfect_pair(
        a1=closing[0], b1=closing[1], a2=opening_vertical[0], b2=opening_vertical[1])
