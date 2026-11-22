"""Bind a staggered chord to one stroke rate and a shared sounding close."""
from fractions import Fraction
from typing import NamedTuple

from analysis.grammar_audit.analysis_melodic_paths import SPACINGS
from analysis.grammar_audit.audit_cells import OCTAVE
from analysis.grammar_audit.audit_part_fit import SpanProof
from analysis.grammar_audit.audit_types import Attack, Note, Score
from theory.chord_spelling import QUALITY_TEMPLATES, quality_pcs

_MIN_STROKES = 3
_MAX_STROKES = 6
_FAST_STROKE = Fraction(1, 16)
_CHORDS = tuple((root, quality_pcs(root_pc=root, quality=name))
                for name, _steps in QUALITY_TEMPLATES for root in range(OCTAVE))


class Roll(NamedTuple):
    start: Fraction
    step: Fraction
    chord: tuple[int, ...]
    seats: tuple[tuple[int, int, int], ...]

    def render(self) -> tuple[Attack, ...]:
        return tuple(Attack(part, self.start + index * self.step, octave * OCTAVE + self.chord[degree])
                     for index, (part, degree, octave) in enumerate(self.seats))


def _fit(strokes: tuple[Note, ...], step: Fraction) -> Roll | None:
    first, last = strokes[0], strokes[-1]
    if any(note.release_doubt for note in strokes) or not last.attack.at < min(first.end, last.end):
        return None
    if any(left.attack.pitch >= right.attack.pitch or left.end < right.attack.at
           for left, right in zip(strokes, strokes[1:])):
        return None
    pcs = frozenset(note.attack.pitch % OCTAVE for note in strokes)
    root = first.attack.pitch % OCTAVE
    if len(pcs) < _MIN_STROKES or (root, pcs) not in _CHORDS:
        return None
    chord = tuple(sorted(pcs))
    return Roll(first.attack.at, step, chord, tuple(
        (note.attack.part, chord.index(note.attack.pitch % OCTAVE), note.attack.pitch // OCTAVE)
        for note in strokes))


def _roll_at(notes: tuple[Note, ...], start: int) -> Roll | None:
    if start and notes[start - 1].attack.at == notes[start].attack.at:
        return None
    step = notes[start + 1].attack.at - notes[start].attack.at
    if step not in SPACINGS or step >= _FAST_STROKE:
        return None
    stop = min(len(notes), start + _MAX_STROKES)
    for index in range(start + 2, stop):
        if notes[index].attack.at != notes[start].attack.at + (index - start) * step:
            stop = index
            break
    if stop - start < _MIN_STROKES or (stop < len(notes) and notes[stop - 1].attack.at == notes[stop].attack.at):
        return None
    return _fit(notes[start:stop], step)


def chord_rolls(score: Score) -> tuple[SpanProof, ...]:
    proofs: list[SpanProof] = []
    for index in range(len(score.notes) - _MIN_STROKES + 1):
        if (roll := _roll_at(score.notes, index)) is None:
            continue
        expected = roll.render()
        assert expected == tuple(note.attack for note in score.notes[index:index + len(expected)]), "roll differs from source"
        for part in dict.fromkeys(attack.part for attack in expected):
            emitted = tuple(attack for attack in expected if attack.part == part)
            support = tuple(attack for attack in expected if attack.part != part)
            proofs.append(SpanProof("rolled chord", emitted, support))
    return tuple(proofs)
