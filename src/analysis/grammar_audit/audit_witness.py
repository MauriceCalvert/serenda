"""Verify a small, falsifiable musical claim against the score."""
from collections import Counter
from collections.abc import Callable, Sequence
from fractions import Fraction
from typing import NamedTuple, cast

from analysis.grammar_audit.audit_types import Attack, Claim, Score, Window
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from analysis.grammar_audit.audit_pitch_rules import PITCH_RULES


class Verdict(NamedTuple):
    name: str
    matched: bool
    evidence: frozenset[Attack]
    detail: str


def _time(raw: object) -> Fraction:
    assert type(raw) in (str, int), f"expected exact rational time, got {raw!r}"
    return Fraction(cast(str | int, raw))


def _fields(raw: object, size: int) -> list[object]:
    assert isinstance(raw, list) and len(raw) == size, f"expected {size} fields, got {raw!r}"
    return raw


def _window(raw: object) -> Window:
    part, start, stop = _fields(raw, 3)
    assert type(part) is int and part >= 1, f"invalid actuator ordinal {part!r}"
    window = Window(part, _time(start), _time(stop))
    assert 0 <= window.start < window.stop, f"invalid window {window}"
    return window


def _attack(raw: object) -> Attack:
    part, at, pitch = _fields(raw, 3)
    assert type(part) is int and part >= 1 and type(pitch) is int and 0 <= pitch < 128, raw
    return Attack(part, _time(at), pitch)


def _events(score: Score, window: Window) -> tuple[Attack, ...]:
    return tuple(note.attack for note in score.notes if window.contains(note.attack))


def _first(events: Counter[Attack]) -> str:
    if not events:
        return "none"
    attack = min(events, key=lambda event: (event.at, event.part, event.pitch))
    return f"part {attack.part}, at {attack.at}, MIDI {attack.pitch}"


def _compare(claim: Claim, source: Sequence[Attack], expected: Sequence[Attack],
             actual: Sequence[Attack]) -> Verdict:
    missing = Counter(expected) - Counter(actual)
    extra = Counter(actual) - Counter(expected)
    if missing or extra:
        return Verdict(claim.name, False, frozenset(), f"missing {_first(missing)}; unexpected {_first(extra)}")
    return Verdict(claim.name, True, frozenset((*source, *actual)), f"{len(actual)} attacks")


def _copy(score: Score, claim: Claim) -> Verdict:
    source, target = _window(claim.data["source"]), _window(claim.data["target"])
    assert source != target and source.start <= target.start, f"{claim.name}: expected distinct windows in order"
    delay = _time(claim.data.get("terminal_delay", 0))
    assert delay >= 0 and source.stop - source.start + delay == target.stop - target.start, (
        f"{claim.name}: destination duration must include the terminal delay")
    events = _events(score, source)
    if not events:
        return Verdict(claim.name, False, frozenset(), "source window has no attacks")
    pitches = PITCH_RULES[claim.operation](tuple(event.pitch for event in events), claim.data)
    offsets = tuple(event.at - source.start for event in events)
    times = tuple(target.start + at for at in (*offsets[:-1], offsets[-1] + delay))
    expected = tuple(Attack(target.part, at, pitch) for at, pitch in zip(times, pitches, strict=True))
    return _compare(claim, events, expected, _events(score, target))


def _sounding_together(score: Score, claim: Claim) -> Verdict:
    held, entering = _attack(claim.data["held"]), _attack(claim.data["entry"])
    assert held.at < entering.at and held.part != entering.part, f"{claim.name}: expected a prior hold in another part"
    holds = [note for note in score.notes if note.attack == held]
    count = sum(note.attack == entering for note in score.notes)
    if len(holds) != 1 or count != 1:
        return Verdict(claim.name, False, frozenset(), "expected exactly one hold and one entry attack")
    note = holds[0]
    if note.release_doubt or not entering.at < note.end:
        return Verdict(claim.name, False, frozenset(), f"no certified sounding hold at {entering.at}")
    return Verdict(claim.name, True, frozenset((held, entering)), f"one entry during the hold at {entering.at}")


def _sonority(score: Score, claim: Claim) -> Verdict:
    start, stop = map(_time, _fields(claim.data["window"], 2))
    assert 0 <= start < stop, f"{claim.name}: invalid sonority window"
    pcs = claim.data["pitch_classes"]
    octave = PIECE_OCTAVE_SEMITONES
    assert isinstance(pcs, list) and pcs and all(type(pc) is int and 0 <= pc < octave for pc in pcs), pcs
    notes = frozenset(note.attack for note in score.notes if start <= note.attack.at < stop
                      or note.attack.at < start < note.end and not note.release_doubt)
    actual = {attack.pitch % octave for attack in notes}
    if actual != set(pcs):
        return Verdict(claim.name, False, frozenset(), f"expected pitch classes {pcs}; observed {sorted(actual)}")
    return Verdict(claim.name, True, notes, f"pitch classes {sorted(actual)} at {start} through {stop}")


_OPERATIONS: dict[str, Callable[[Score, Claim], Verdict]] = {
    **dict.fromkeys(PITCH_RULES, _copy),
    "sounding_together": _sounding_together,
    "sonority": _sonority,
}


def verify(score: Score, claim: Claim) -> Verdict:
    assert claim.operation in _OPERATIONS, f"{claim.name}: unknown operation {claim.operation!r}"
    return _OPERATIONS[claim.operation](score, claim)
