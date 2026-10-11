"""A cell's LINE realised from a part's head (docs/Tier3_Design/toccata.md S6i.3, the critique's F2): one half bar of an
idea in the top or the bass.

- **Rhythm:** the line's own onsets and lengths, exactly. Where its first attack is after the half bar's start, the part
  sounds its head until then (the struck chord).
- **Pitch:** the line's EXACT intervals from the head, each semitone step taken as the nearest diatonic interval of the
  slot's key (`generic`: its sign kept, an octave seven steps), sounded over the slot (its raised naturals). A 0 is a
  re-strike of the same note. A line with no attack holds its head through the half bar.
- **Its price** (S6f's unit): one for every note reached or left by a skip (a third or more) that is no tone of the
  slot's chord -- a non-chord tone is a passing or neighbour note, entered and left by step (S6f.2's ruling on the walk).
"""
from __future__ import annotations

from fractions import Fraction

from checker.repetition import find_loops_in_notes
from common.domain import HarmonicSlot, Note
from planner.cell_rows import HALF, Line
from realizer.line_steps import pos_sounding, sounding
from register.skeleton import key_pos_midi

_PITCH_CLASSES: int = 12
# A semitone step's size in scale steps: a second 1, a third 2, a fourth 3, a tritone or fifth 4, a sixth 5, a seventh
# 6, an octave 7 (the nearest diatonic interval; a larger leap keeps its octaves).
_GENERIC: tuple[int, ...] = (0, 1, 1, 2, 2, 3, 4, 4, 5, 5, 6, 6)
_OCTAVE_STEPS: int = 7
_SKIP: int = 2                  # a move of this many scale steps or more is a skip
_STEP_SEMITONES: int = 2        # a move of this many semitones or fewer is a step
_TRITONE: int = 6               # an augmented fourth or diminished fifth, as an interval class (`leans`)
_SEVENTHS: frozenset[int] = frozenset({9, 10, 11})   # a chord's seventh above its root (9: a diminished seventh)
_PLAYABLE_OCTAVE: int = 60     # the octave `playable_top` tries its heads in: the reading is octave-free

Notes = list[tuple[Fraction, Fraction, int]]


def generic(semitones: int) -> int:
    """*semitones* as scale steps, signed."""
    size: int = abs(semitones)
    steps: int = _OCTAVE_STEPS * (size // _PITCH_CLASSES) + _GENERIC[size % _PITCH_CLASSES]  # lawcheck: L028 octaves
    return steps if semitones >= 0 else -steps


def line_notes(*, line: Line, onset: Fraction, head: int, slot: HarmonicSlot) -> tuple[Notes, int]:
    """The line's notes over the half bar from *onset* and its price (module docstring)."""
    if not line.onsets:
        return [(onset, HALF, head)], 0
    pm = key_pos_midi(key=slot.local_key)
    positions: list[int] = [pos_sounding(pm=pm, slot=slot, midi=head)]
    for s in line.steps:
        positions.append(positions[-1] + generic(s))
    pitches: list[int] = [sounding(pos=q, pm=pm, slot=slot) for q in positions]
    chord: frozenset[int] = slot.chord_pcs
    price: int = sum(1 for i in range(1, len(positions))
                     if pitches[i] % _PITCH_CLASSES not in chord  # lawcheck: L028 pc
                     and (abs(positions[i] - positions[i - 1]) >= _SKIP
                          or i + 1 < len(positions) and abs(positions[i + 1] - positions[i]) >= _SKIP))
    notes: Notes = [(onset, line.onsets[0], head)] if line.onsets[0] else []
    return notes + [(onset + o, d, p) for o, d, p in zip(line.onsets, line.lengths, pitches[1:])], price


def dissonant(*, pitch: int, slot: HarmonicSlot) -> bool:
    """Whether *pitch* is no triad tone of *slot*: a non-chord tone, or the chord's seventh (S6i.4). Read on the slot's
    OWN chord: a quality-blind fifth let a tritone over a major root pass as one (S6n.5, Bob's BLOCKER on C/1000
    b17-18: E5 held over B-flat major, left by a leap)."""
    return (pitch % _PITCH_CLASSES not in slot.chord_pcs  # lawcheck: L028 pc
            or (pitch - slot.root_pc) % _PITCH_CLASSES in _SEVENTHS)  # lawcheck: L028 interval class above the root


def leans(*, pitch: int, slot: HarmonicSlot) -> bool:
    """Whether *pitch* is a TENDENCY tone of *slot*: a tritone from another tone of its chord -- the leading-tone
    triad's fifth over its root, the dominant seventh's third and seventh -- which Bach resolves by step though it is a
    chord tone
    (toccata.md S6gg, Bob on C/1000: "the exposed seventh B-flat4 ... leaps up a tritone")."""
    return any((pitch - pc) % _PITCH_CLASSES == _TRITONE for pc in slot.chord_pcs)  # lawcheck: L028 interval class


def resolvable(*, last: int, slot: HarmonicSlot, after: HarmonicSlot | None) -> bool:
    """Whether a line ending on *last* can resolve: a consonance, or a dissonance with a tone of the next slot's chord a
    step away (S6i.5: the next head is then held to that step, `chordal_suspend._resolves`) or AT it -- an ANTICIPATION,
    the dissonance a tone of the chord that arrives (toccata_implement.md S4f.2: Gm/1005 b13, B-flat4 over V into i,
    refused as unresolvable, left the arioso's strike no head and the search 20,000 choices to find it)."""
    if not dissonant(pitch=last, slot=slot):
        return True
    return after is not None and any((last + d) % _PITCH_CLASSES in after.chord_pcs  # lawcheck: L028 pc
                                     for d in range(-_STEP_SEMITONES, _STEP_SEMITONES + 1))


def unresolved(*, notes: Notes, head: int, slot: HarmonicSlot) -> bool:
    """Whether a line has a WRONG NOTE: a dissonance both entered and left by a skip of a third or more, neither passing,
    neighbour nor suspension (Bob's BLOCKER, Dm/1002 b18; hard by S6f.2's ruling on passing-tone treatment)."""
    pitches: list[int] = [head] + [p for _o, _d, p in notes]
    return any(dissonant(pitch=b, slot=slot) and abs(b - a) > _STEP_SEMITONES and abs(c - b) > _STEP_SEMITONES
               for a, b, c in zip(pitches, pitches[1:], pitches[2:]))


def playable_top(*, line: Line, onset: Fraction, slot: HarmonicSlot, after: HarmonicSlot | None) -> bool:
    """Whether a cell's top *line* can be played over *slot* from SOME chord tone: no wrong note and an end that can
    resolve into *after* -- both read by pitch class and interval, so one octave of heads decides (S6n.5: a cell that
    cannot yields to its kind's next before the half bar holds its chord)."""
    heads = [_PLAYABLE_OCTAVE + pc for pc in sorted(slot.chord_pcs)]
    return any(not unresolved(notes=ns, head=h, slot=slot) and resolvable(last=ns[-1][2], slot=slot, after=after)
               for h in heads for ns in [line_notes(line=line, onset=onset, head=h, slot=slot)[0]])


def loops_alone(notes: Notes, metre: tuple[int, int]) -> bool:
    """Whether *notes*, one part's line over a half bar, are a literal LOOP on their own (`find_loops_in_notes`, the
    hard reading, an ERROR): a cell whose figure repeats three times from any head (E/1004 b15's variant, 71 70 68
    struck four times over, killed the 24-seed measurement's last body: plan_execute.md S7.2)."""
    return bool(find_loops_in_notes([Note(pitch=m, onset=o, duration=d, voice=0, degree=1) for o, d, m in notes],
                                    metre, hard=True))
