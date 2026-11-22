"""Produce one-note bridges from already bound material and sounding support."""
from collections import defaultdict
from itertools import groupby

from analysis.grammar_audit.audit_cells import OCTAVE
from analysis.grammar_audit.audit_part_fit import PartFit, SpanProof
from analysis.grammar_audit.audit_types import Attack, Note, Score

_FIFTH = 7
_SECONDS = (1, 2)


def _fifth_pickup(left: Attack, right: Attack, observed: Attack, support: Note) -> Attack | None:
    if (not support.attack.at <= observed.at < support.end or support.release_doubt
            or support.attack.part == observed.part
            or support.attack.pitch % OCTAVE != right.pitch % OCTAVE):
        return None
    pitch = right.pitch + _FIFTH
    if abs(pitch - left.pitch) in _SECONDS and observed.at < right.at:
        return Attack(observed.part, observed.at, pitch)
    return None


def bridges(score: Score, parts: tuple[PartFit, ...]) -> tuple[SpanProof, ...]:
    accepted = {event for part in parts for proof in part.proof for event in proof.attacks}
    streams: dict[int, list[Attack]] = defaultdict(list)
    for note in score.notes:
        streams[note.attack.part].append(note.attack)
    needed = {middle: (left, right) for line in streams.values()
              for left, middle, right in zip(line, line[1:], line[2:])
              if left in accepted and right in accepted and middle not in accepted
              and left.at < middle.at < right.at}
    active: list[Note] = []
    result: list[SpanProof] = []
    for at, group in groupby(score.notes, key=lambda item: item.attack.at):
        incoming = tuple(group)
        active = [earlier for earlier in active if earlier.end > at] + list(incoming)
        for note in incoming:
            if note.attack not in needed:
                continue
            left, right = needed[note.attack]
            support = next((other.attack for other in active
                            if _fifth_pickup(left, right, note.attack, other) == note.attack), None)
            if support is not None:
                result.append(SpanProof("supported fifth connector", (note.attack,), (left, support, right)))
    return tuple(result)
