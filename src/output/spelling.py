"""Enharmonic letter spelling -- the #1 tell (notation_output.md S4).

The letter layer over the composed surface. The RAISE decisions (melodic
minor, applied-dominant leading tones, descending naturals, cross-voice
suppression) were already taken upstream by `theory.grid_harmony.spell_line`
/ `spell_lines` at emission -- every renderer routes through them, so the
`Note.pitch` stream arriving here is the raise engine's OUTPUT. Re-invoking
the raise engine on that surface would re-raise deliberately-natural notes
(a D008 surface mutation), so this layer never does: it spells the sounding
pitch it is given, deriving the LETTER from the note's degree in the slot's
local key and the ALTER as the folded semitone offset from that letter's
natural pitch (S4.1). Because generator raises carry their own degree, a
raised degree lands +1 above its own letter (a sharp) and a lowered one -1
(a flat) automatically.

One respelling rule is genuinely decided HERE (S4.1 rule 1, direction): a
figural chromatic that carries its TARGET's degree while sounding a semitone
below it (the figuration chromatic-neighbour construction, which bypasses
spell_lines) folds to alter -1 -- the flat side -- yet resolves UP. Rising
chromatics spell sharp-side, so it is respelled as the raised letter below
(C# before D, never Db before D; and B natural before C, never Cb). A -1
that descends or is leapt away from keeps its flat-side degree reading:
function outranks direction on leaps (S4.1a).
"""

from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from output.pitch_letters import NATURAL_PC, advance, base_letter_of, octave_for
from theory.grid_harmony import slot_at

# Signed alter of a sounding pc measured from a letter's natural pc. Anything
# outside +/-2 semitones of the letter is a spelling-frame fault (S4.1b).
_FOLD: dict[int, int] = {0: 0, 1: 1, 2: 2, 10: -2, 11: -1}


def _fold(midi: int, letter: str, onset: Fraction, voice: int) -> int:
    """The alter that spells *midi* on *letter*, asserted engravable."""
    offset: int = (midi % 12 - NATURAL_PC[letter]) % 12
    assert offset in _FOLD, (
        f"note at onset {onset} in voice {voice} (midi {midi}) sits {offset} "
        f"semitones off letter {letter} -- a triple accidental; the key "
        f"region frame is wrong, extend key_regions to cover this tonicisation"
    )
    return _FOLD[offset]


def _resolves_up_semitone(
    midis: list[int], onsets: list[Fraction], i: int,
) -> bool:
    """Does note *i* step up a semitone into the nearest next-onset note?"""
    later: list[int] = [
        j for j in range(i + 1, len(midis)) if onsets[j] > onsets[i]
    ]
    if not later:
        return False
    nxt_onset: Fraction = onsets[later[0]]
    at_next: list[int] = [j for j in later if onsets[j] == nxt_onset]
    nearest: int = min(at_next, key=lambda j: (abs(midis[j] - midis[i]), midis[j]))
    return midis[nearest] - midis[i] == 1


def spell_voice(
    *,
    midis: list[int],
    degrees: list[int],
    onsets: list[Fraction],
    voice: int,
    grid: HarmonicGrid,
) -> list[tuple[str, int, int]]:
    """(letter, alter, octave) per note of ONE voice line in onset order.

    Pure and deterministic (A005); the sounding pitch is never changed --
    every result satisfies midi_of(letter, alter, octave) == midi (asserted
    at NotatedNote construction)."""
    assert len(midis) == len(degrees) == len(onsets), (
        f"spell_voice: {len(midis)} midis / {len(degrees)} degrees / "
        f"{len(onsets)} onsets"
    )
    out: list[tuple[str, int, int]] = []
    prev_slot_start: Fraction | None = None
    for i, (midi, degree, onset) in enumerate(zip(midis, degrees, onsets)):
        slot: HarmonicSlot = slot_at(grid=grid, onset=onset)
        assert 1 <= degree <= 7, (
            f"note at onset {onset} in voice {voice}: degree {degree} "
            f"outside [1, 7]"
        )
        if (
            i > 0
            and midi == midis[i - 1]
            and degree == degrees[i - 1]
            and slot.start == prev_slot_start
        ):
            out.append(out[-1])  # repeated pitch: first occurrence held (S4.1a)
            continue
        prev_slot_start = slot.start
        letter: str = advance(base_letter_of(slot.local_key), degree - 1)
        alter: int = _fold(midi, letter, onset, voice)
        if alter == -1 and _resolves_up_semitone(midis, onsets, i):
            letter = advance(letter, -1)  # rising chromatic: sharp side
            alter = _fold(midi, letter, onset, voice)
            assert alter in (0, 1, 2), (
                f"note at onset {onset} in voice {voice}: sharp-side respell "
                f"of midi {midi} landed on {letter}{alter:+d} -- the degree "
                f"frame is inconsistent with the sounding pitch"
            )
        out.append((letter, alter, octave_for(midi, letter, alter)))
    return out
