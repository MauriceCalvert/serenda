"""Construct fresh conjunct lines and broken chords on a finite rhythmic vocabulary."""
from fractions import Fraction
from typing import NamedTuple

from analysis.grammar_audit.audit_cells import MAX_CELL_ATTACKS, MIN_CELL_ATTACKS, OCTAVE, SCALES, TRIADS
from analysis.grammar_audit.audit_part_fit import SpanProof
from analysis.grammar_audit.audit_types import Attack
from common.constants_duration import VALID_DURATIONS

# Corpus ornament and tuplet attack spacings. These live on the project whole-note grid.
_SMALL_SPACINGS = frozenset(Fraction(1, denominator) for denominator in (12, 24, 48, 64, 96, 192))
SPACINGS = VALID_DURATIONS | _SMALL_SPACINGS | frozenset(Fraction(1, 8) + step for step in _SMALL_SPACINGS)
_MAX_STEP = 2
_MAX_BROKEN_CHORD_LEAP = OCTAVE


class MelodicPath(NamedTuple):
    name: str
    anchor: Attack
    pitch_classes: tuple[int, ...]
    rhythm: tuple[Fraction, ...]
    moves: tuple[int, ...]

    def render(self) -> tuple[Attack, ...]:
        pitch = self.anchor.pitch
        octave, pc = divmod(pitch, OCTAVE)
        level = octave * len(self.pitch_classes) + self.pitch_classes.index(pc)
        position = self.anchor.at
        events = [self.anchor]
        for interval, gap in zip(self.moves, self.rhythm, strict=True):
            level += interval
            octave, degree = divmod(level, len(self.pitch_classes))
            position += gap
            events.append(Attack(self.anchor.part, position, octave * OCTAVE + self.pitch_classes[degree]))
        return tuple(events)


def pitch_level(pitch: int, pitch_classes: tuple[int, ...]) -> int:
    octave, pc = divmod(pitch, OCTAVE)
    return octave * len(pitch_classes) + pitch_classes.index(pc)


def _path(window: tuple[Attack, ...], rhythm: tuple[Fraction, ...]) -> MelodicPath | None:
    pitches = tuple(event.pitch for event in window)
    pcs = {pitch % OCTAVE for pitch in pitches}
    leap = max(abs(right - left) for left, right in zip(pitches, pitches[1:]))
    if len(pcs) < 2 or leap > _MAX_BROKEN_CHORD_LEAP:
        return None
    conjunct = leap <= _MAX_STEP
    if not conjunct and len(pcs) < 3:
        return None
    for frame in SCALES if conjunct else TRIADS:
        if not pcs <= frame:
            continue
        ordered = tuple(sorted(frame))
        levels = tuple(pitch_level(pitch, ordered) for pitch in pitches)
        moves = tuple(right - left for left, right in zip(levels, levels[1:]))
        bound = 1 if conjunct else len(ordered)
        if all(abs(move) <= bound for move in moves):
            return MelodicPath("conjunct path" if conjunct else "broken chord path", window[0], ordered, rhythm, moves)
    return None


def melodic_paths(line: tuple[Attack, ...]) -> tuple[SpanProof, ...]:
    result: list[SpanProof] = []
    gaps = tuple(right.at - left.at for left, right in zip(line, line[1:]))
    for start in range(len(line) - MIN_CELL_ATTACKS + 1):
        available = gaps[start:start + MAX_CELL_ATTACKS - 1]
        length = next((i for i, gap in enumerate(available) if gap not in SPACINGS), len(available))
        for size in range(MIN_CELL_ATTACKS, length + 2):
            window = line[start:start + size]
            if (path := _path(window, available[:size - 1])) is not None:
                assert path.render() == window, "melodic path did not reproduce its fitted window"
                result.append(SpanProof(path.name, path.render()))
    return tuple(result)
