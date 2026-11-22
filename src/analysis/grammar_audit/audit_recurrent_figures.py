"""Recover bounded recurring material using exact pitch and onset transforms."""
from collections import defaultdict
from fractions import Fraction
from typing import NamedTuple

from analysis.grammar_audit.audit_cells import MAX_CELL_ATTACKS
from analysis.grammar_audit.audit_part_fit import SpanProof
from analysis.grammar_audit.audit_types import Attack, Score

MIN_REUSE_ATTACKS = 6
Pattern = tuple[tuple[Fraction, int], ...]


class Place(NamedTuple):
    line: tuple[Attack, ...]
    index: int


def _lines(score: Score) -> tuple[tuple[Attack, ...], ...]:
    parts: dict[int, list[Attack]] = defaultdict(list)
    for note in score.notes:
        parts[note.attack.part].append(note.attack)
    return tuple(tuple(parts[part]) for part in sorted(parts))


def _positions(line: tuple[Attack, ...]) -> tuple[tuple[Attack, Pattern, Place], ...]:
    deltas = tuple((right.at - left.at, right.pitch - left.pitch) for left, right in zip(line, line[1:]))
    return tuple((line[i], deltas[i:i + MIN_REUSE_ATTACKS - 1], Place(line, i))
                 for i in range(len(line) - MIN_REUSE_ATTACKS + 1)
                 if not i or line[i - 1].at < line[i].at)


def _end_is_whole(line: tuple[Attack, ...], stop: int) -> bool:
    return stop == len(line) or line[stop - 1].at < line[stop].at


def _pair(model: Place, image: Place) -> tuple[SpanProof, SpanProof] | None:
    left, i = model
    right, j = image
    anchor, destination = left[i], right[j]
    length = min(MAX_CELL_ATTACKS, len(left) - i, len(right) - j)
    if anchor.part == destination.part:
        length = min(length, j - i)
    delta = destination.pitch - anchor.pitch
    lag = destination.at - anchor.at
    if lag <= 0 or length < MIN_REUSE_ATTACKS:
        return None
    expected = tuple(Attack(destination.part, attack.at + lag, attack.pitch + delta)
                     for attack in left[i:i + length])
    limit = next((index for index, (a, b) in enumerate(zip(expected, right[j:j + length])) if a != b), length)
    length = next((size for size in range(limit, MIN_REUSE_ATTACKS - 1, -1)
                   if _end_is_whole(left, i + size) and _end_is_whole(right, j + size)), 0)
    if not length:
        return None
    source = left[i:i + length]
    return SpanProof("recurrent figure model", source), SpanProof("recurrent figure image", expected[:length], source)


def recurrent_figures(score: Score) -> tuple[SpanProof, ...]:
    index: dict[Pattern, Place] = {}
    accepted: dict[SpanProof, None] = {}
    positions = sorted((item for line in _lines(score) for item in _positions(line)),
                       key=lambda item: (item[0].at, item[0].part))
    for _attack, signature, place in positions:
        if len({event.pitch for event in place.line[place.index:place.index + MIN_REUSE_ATTACKS]}) < 3:
            continue
        source = index.setdefault(signature, place)
        pair = _pair(source, place)
        if pair is not None:
            accepted.update(dict.fromkeys(pair))
    return tuple(accepted)
