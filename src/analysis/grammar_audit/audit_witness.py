"""Verify a small, falsifiable musical claim against the score."""
from collections import Counter
from collections.abc import Callable, Sequence

from analysis.grammar_audit.audit_cadence_witness import verify_sonority
from analysis.grammar_audit.audit_types import Attack, Claim, Score, Verdict, Window, parse_time
from analysis.grammar_audit.audit_pitch_rules import PITCH_RULES


def _fields(raw: object, size: int) -> list[object]:
    assert isinstance(raw, list) and len(raw) == size, f"expected {size} fields, got {raw!r}"
    return raw


def read_window(raw: object) -> Window:
    part, start, stop = _fields(raw, 3)
    assert type(part) is int and part >= 1, f"invalid actuator ordinal {part!r}"
    window = Window(part, parse_time(start), parse_time(stop))
    assert 0 <= window.start < window.stop, f"invalid window {window}"
    return window


def _attack(raw: object) -> Attack:
    part, at, pitch = _fields(raw, 3)
    assert type(part) is int and part >= 1 and type(pitch) is int and 0 <= pitch < 128, raw
    return Attack(part, parse_time(at), pitch)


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
    return Verdict(claim.name, True, frozenset((*source, *actual)), f"{len(actual)} attacks",
                   tuple(source), tuple(expected))


def _copy(score: Score, claim: Claim) -> Verdict:
    source, target = read_window(claim.data["source"]), read_window(claim.data["target"])
    assert source != target and source.start <= target.start, f"{claim.name}: expected distinct windows in order"
    delay = parse_time(claim.data.get("terminal_delay", 0))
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
    if note.release_doubt:
        return Verdict(claim.name, False, frozenset(), f"MIDI release is doubtful at {held.at}",
                       source_insufficient=True)
    if not entering.at < note.end:
        return Verdict(claim.name, False, frozenset(), f"no certified sounding hold at {entering.at}")
    return Verdict(claim.name, True, frozenset((held, entering)), f"one entry during the hold at {entering.at}")


_OPERATIONS: dict[str, Callable[[Score, Claim], Verdict]] = {
    **dict.fromkeys(PITCH_RULES, _copy),
    "sounding_together": _sounding_together,
    "sonority": verify_sonority,
}


def verify(score: Score, claim: Claim) -> Verdict:
    assert claim.operation in _OPERATIONS, f"{claim.name}: unknown operation {claim.operation!r}"
    return _OPERATIONS[claim.operation](score, claim)
