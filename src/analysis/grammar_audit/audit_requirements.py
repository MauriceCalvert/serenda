"""Inventory observable requirements without trusting an inferred formal reading."""
from collections import defaultdict
from fractions import Fraction
from itertools import groupby
from typing import NamedTuple

from analysis.grammar_audit.audit_time_scaling import scaled_excerpt
from analysis.grammar_audit.audit_types import Note, Score


class Requirement(NamedTuple):
    code: str
    at: str
    bar: int | None
    detail: str


def _simultaneous(notes: tuple[Note, ...]) -> Requirement | None:
    for (at, part), group in groupby(notes, key=lambda note: (note.attack.at, note.attack.part)):
        events = tuple(group)
        pitches = sorted({note.attack.pitch for note in events})
        if len(pitches) > 1:
            return Requirement("simultaneous-pitches-in-one-actuator", str(at), events[0].bar,
                               f"actuator {part} attacks MIDI pitches {pitches} together")
    return None


def _overlap(notes: tuple[Note, ...]) -> Requirement | None:
    live: dict[int, list[Note]] = defaultdict(list)
    for (at, part), group in groupby(notes, key=lambda note: (note.attack.at, note.attack.part)):
        events = tuple(group)
        older = [note for note in live[part] if note.end > at]
        sounding = next(((prior, note) for prior in older for note in events
                         if prior.attack.pitch != note.attack.pitch), None)
        if sounding:
            prior, note = sounding
            return Requirement("independent-releases-in-one-actuator", str(at), note.bar,
                               f"actuator {part}: MIDI {prior.attack.pitch} sounds into attack {note.attack.pitch}")
        live[part] = older + [note for note in events if not note.release_doubt and note.end > at]
    return None


def _metre(score: Score) -> Requirement | None:
    previous = score.movement.numerator, score.movement.denominator
    for change in score.metre_changes:
        current = (change.numerator, change.denominator)
        if change.at > 0 and None not in previous and current != previous:
            return Requirement("metre-change-within-movement", str(change.at), None,
                               f"signature changes from {previous} to {current}")
        previous = current
    return None


def _scaling(notes: tuple[Note, ...]) -> Requirement | None:
    match = scaled_excerpt(notes)
    if match is None:
        return None
    first, image, ratio = match
    return Requirement("scaled-recurrence", str(image.attack.at), image.bar,
                       f"eight attacks retain pitch shape and intervals in time at scale {ratio}; "
                       f"source actuator {first.attack.part} at {first.attack.at}, "
                       f"image actuator {image.attack.part}")


def inventory(score: Score) -> tuple[Requirement, ...]:
    observations = (_simultaneous(score.notes), _overlap(score.notes), _metre(score), _scaling(score.notes))
    return tuple(item for item in observations if item is not None)


def source_gaps(score: Score) -> tuple[str, ...]:
    movement = score.movement
    missing = ["initial metre has no canonical value"] if None in (movement.numerator, movement.denominator) else []
    doubtful = sum(note.release_doubt for note in score.notes)
    if doubtful:
        missing.append(f"{doubtful} MIDI releases are marked doubtful")
    if any(note.attack.at < Fraction(0) for note in score.notes):
        missing.append("one or more attacks precede the canonical time origin")
    return tuple(missing)
