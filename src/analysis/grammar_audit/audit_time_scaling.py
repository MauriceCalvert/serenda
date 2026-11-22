"""Find exact transposed contours heard at two different attack rates."""
from collections import defaultdict
from collections.abc import Iterator
from fractions import Fraction

from analysis.grammar_audit.audit_types import Note

_WINDOW = 8
_MIN_PITCHES = 4
_RATIOS = (Fraction(1, 2), Fraction(2))
Signature = tuple[tuple[int, ...], tuple[Fraction, ...]]


def _windows(notes: tuple[Note, ...]) -> Iterator[tuple[Note, Note, Fraction, Signature]]:
    parts: dict[int, list[Note]] = defaultdict(list)
    for note in notes:
        parts[note.attack.part].append(note)
    for events in parts.values():
        for index in range(len(events) - _WINDOW + 1):
            window = events[index:index + _WINDOW]
            first, last = window[0], window[-1]
            times = tuple(note.attack.at for note in window)
            if not all(left < right for left, right in zip(times, times[1:])):
                continue
            pitches = tuple(note.attack.pitch - first.attack.pitch for note in window)
            if len(set(pitches)) < _MIN_PITCHES:
                continue
            length = last.attack.at - first.attack.at
            offsets = tuple((time - first.attack.at) / length for time in times)
            yield first, last, length, (pitches, offsets)


def scaled_excerpt(notes: tuple[Note, ...]) -> tuple[Note, Note, Fraction] | None:
    """Return a pair of exact attack-pattern matches. Overlapping same-part windows are excluded."""
    index: dict[tuple[Signature, Fraction], list[tuple[Note, Note]]] = defaultdict(list)
    for first, last, length, signature in _windows(notes):
        for ratio in _RATIOS:
            candidates = index.get((signature, length / ratio), ())
            match = next((prior for prior, end in candidates
                          if prior.attack.part != first.attack.part
                          or end.attack.at < first.attack.at or last.attack.at < prior.attack.at), None)
            if match is not None:
                return match, first, ratio
        index[(signature, length)].append((first, last))
    return None
