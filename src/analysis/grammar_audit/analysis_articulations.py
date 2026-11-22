"""Fit a prevailing pitch that is rearticulated or handed to another actuator."""
from collections import defaultdict, deque
from fractions import Fraction

from analysis.grammar_audit.analysis_melodic_paths import SPACINGS
from analysis.grammar_audit.analysis_metre import MetreMap
from analysis.grammar_audit.audit_part_fit import PartFit, SpanProof
from analysis.grammar_audit.audit_types import Attack, Note, Score

_MIN_GATE = Fraction(1, 2)
_HANDOFF_LIMIT = Fraction(1, 4)


def _valid_gate(left: Note, right: Note) -> bool:
    gap = right.attack.at - left.attack.at
    return 0 < gap and not left.release_doubt and gap * _MIN_GATE <= left.end - left.attack.at <= gap


def _same_part(left: Note, right: Note, known: set[Attack], clock: MetreMap | None) -> SpanProof | None:
    before, after = left.attack, right.attack
    if before.pitch != after.pitch or (before in known) == (after in known):
        return None
    if not _valid_gate(left, right):
        return None
    gap = after.at - before.at
    if gap not in SPACINGS and not _bar_pulse(before.at, after.at, clock):
        return None
    anchor = before if before in known else after
    position = anchor.at + (gap if anchor == before else -gap)
    return SpanProof("rearticulated pitch", (Attack(anchor.part, position, anchor.pitch),), (anchor,))


def _bar_pulse(before: Fraction, after: Fraction, clock: MetreMap | None) -> bool:
    if clock is None or before < 0:
        return False
    metre = clock.at(before)
    return metre is not None and clock.at(after) == metre and after - before == Fraction(metre.numerator, metre.denominator)


def _handoff(prior: Note, middle: Note, following: Note, known: set[Attack]) -> SpanProof | None:
    first, transfer, last = prior.attack, middle.attack, following.attack
    if first.part != last.part or transfer.part == first.part or first not in known or last not in known:
        return None
    if transfer.at - first.at not in SPACINGS or last.at - transfer.at not in SPACINGS:
        return None
    if not _valid_gate(prior, middle) or not _valid_gate(middle, following):
        return None
    if prior.end != transfer.at or middle.end != last.at:
        return None
    return SpanProof("pitch handed between actuators", (Attack(transfer.part, prior.end, first.pitch),), (first, last))


def articulations(score: Score, parts: tuple[PartFit, ...], clock: MetreMap | None) -> tuple[SpanProof, ...]:
    known = {event for part in parts for proof in part.proof for event in proof.attacks}
    previous: dict[int, Note] = {}
    by_pitch: dict[int, deque[Note]] = defaultdict(deque)
    result: dict[SpanProof, None] = {}
    for note in score.notes:
        event = note.attack
        prior = previous.get(event.part)
        if prior is not None and (repeated := _same_part(prior, note, known, clock)) is not None:
            result[repeated] = None
        previous[event.part] = note
        same = by_pitch[event.pitch]
        while same and same[0].attack.at < event.at - _HANDOFF_LIMIT - _HANDOFF_LIMIT:
            same.popleft()
        if event in known:
            for middle in same:
                if middle.attack in known or middle.end != event.at or event.at - middle.attack.at > _HANDOFF_LIMIT:
                    continue
                for earlier in same:
                    if middle.attack.at - earlier.attack.at <= _HANDOFF_LIMIT:
                        handoff = _handoff(earlier, middle, note, known)
                        if handoff is not None:
                            result[handoff] = None
        same.append(note)
    return tuple(result)
