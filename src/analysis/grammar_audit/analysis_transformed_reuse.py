"""Recover later diatonic, contrary-motion and rescaled forms of a figure."""
from fractions import Fraction
from functools import cache
from itertools import chain
from typing import NamedTuple

from analysis.grammar_audit.analysis_melodic_paths import pitch_level
from analysis.grammar_audit.audit_cells import OCTAVE, SCALES
from analysis.grammar_audit.audit_part_fit import SpanProof
from analysis.grammar_audit.audit_recurrent_figures import MIN_REUSE_ATTACKS
from analysis.grammar_audit.audit_types import Attack

_MIN_PITCHES = 4
_CHROMATIC = tuple(range(OCTAVE))
_RATIOS = (Fraction(1, 2), Fraction(1), Fraction(2))
Signature = tuple[tuple[Fraction, ...], tuple[int, ...], int, Fraction]


class Occurrence(NamedTuple):
    events: tuple[Attack, ...]
    frame: tuple[int, ...]

    def image(self, first: Attack, frame: tuple[int, ...], scale: Fraction, direction: int) -> tuple[Attack, ...]:
        source_level = pitch_level(self.events[0].pitch, self.frame)
        target_level = pitch_level(first.pitch, frame)
        image: list[Attack] = []
        for event in self.events:
            level = target_level + direction * (pitch_level(event.pitch, self.frame) - source_level)
            octave, degree = divmod(level, len(frame))
            image.append(Attack(first.part, first.at + (event.at - self.events[0].at) * scale,
                                octave * OCTAVE + frame[degree]))
        return tuple(image)


@cache
def _frames(pcs: frozenset[int]) -> tuple[tuple[int, ...], ...]:
    chromatic = (_CHROMATIC,)
    return chromatic + tuple(tuple(sorted(frame)) for frame in SCALES if pcs <= frame)


def _windows(line: tuple[Attack, ...]) -> tuple[tuple[Attack, ...], ...]:
    windows = (line[start:start + MIN_REUSE_ATTACKS] for start in range(len(line) - MIN_REUSE_ATTACKS + 1))
    return tuple(window for window in windows
                 if window[0].at < window[-1].at and all(a.at < b.at for a, b in zip(window, window[1:]))
                 and len({attack.pitch for attack in window}) >= _MIN_PITCHES)


def _match(index: dict[Signature, Occurrence], events: tuple[Attack, ...], frame: tuple[int, ...],
           rhythm: tuple[Fraction, ...], moves: tuple[int, ...], span: Fraction) -> tuple[SpanProof, SpanProof] | None:
    first = events[0]
    for ratio in _RATIOS:
        for direction in (1, -1):
            key = rhythm, tuple(direction * move for move in moves), len(frame), span / ratio
            source = index.get(key)
            if source is None or source.events[0].at >= first.at:
                continue
            if source.events[0].part == first.part and source.events[-1].at >= first.at:
                continue
            shift = first.pitch - source.events[0].pitch
            if direction == 1 and ratio == 1 and all(b.pitch == a.pitch + shift for a, b in zip(source.events, events)):
                continue
            expected = source.image(first, frame, ratio, direction)
            assert expected == events, "transformed figure differs from source"
            kind = "contrary-motion return" if direction == -1 else "rescaled return" if ratio != 1 else "diatonic return"
            return SpanProof("transformed figure model", source.events), SpanProof(kind, expected, source.events)
    return None


def transformed_reuse(lines: tuple[tuple[Attack, ...], ...]) -> tuple[SpanProof, ...]:
    index: dict[Signature, Occurrence] = {}
    proofs: dict[SpanProof, None] = {}
    windows = sorted(chain.from_iterable(_windows(line) for line in lines),
                     key=lambda window: (window[0].at, window[0].part))
    for events in windows:
        first = events[0]
        span = events[-1].at - first.at
        rhythm = tuple((attack.at - first.at) / span for attack in events)
        for frame in _frames(frozenset(attack.pitch % OCTAVE for attack in events)):
            origin = pitch_level(first.pitch, frame)
            moves = tuple(pitch_level(attack.pitch, frame) - origin for attack in events)
            pair = _match(index, events, frame, rhythm, moves, span)
            if pair is not None:
                proofs.update(dict.fromkeys(pair))
            index.setdefault((rhythm, moves, len(frame), span), Occurrence(events, frame))
    return tuple(proofs)
