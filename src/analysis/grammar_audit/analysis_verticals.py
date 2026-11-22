"""Construct coordinated chord tones, including attacks above a continued part."""
from collections import defaultdict
from itertools import groupby

from analysis.grammar_audit.analysis_grips import Grip, grip_profile
from analysis.grammar_audit.audit_cells import OCTAVE
from analysis.grammar_audit.audit_part_fit import SpanProof
from analysis.grammar_audit.audit_types import Attack, Note, Score


def _vertical(incoming: tuple[Note, ...], held: tuple[Note, ...]) -> tuple[SpanProof, ...]:
    sounding = held + incoming
    if len({note.attack.part for note in sounding}) < 2:
        return ()
    classes = frozenset(note.attack.pitch % OCTAVE for note in sounding)
    profile = grip_profile(classes, classes)
    if not profile:
        return ()
    by_part: dict[int, list[Attack]] = defaultdict(list)
    for note in incoming:
        by_part[note.attack.part].append(note.attack)
    other_events = tuple(note.attack for note in sounding)
    result: list[SpanProof] = []
    for part, events in by_part.items():
        support = tuple(event for event in other_events if event.part != part)
        if not support:
            continue
        grip = Grip(events[0], profile, tuple((profile.index(event.pitch % OCTAVE), event.pitch // OCTAVE)
                                              for event in events))
        constructed = grip.render()
        assert constructed == tuple(events), "coordinated voicing differs from the attacks"
        result.append(SpanProof("chord with shared support", constructed, support))
    return tuple(result)


def verticals(score: Score) -> tuple[SpanProof, ...]:
    active: tuple[Note, ...] = ()
    result: list[SpanProof] = []
    for at, group in groupby(score.notes, key=lambda note: note.attack.at):
        incoming = tuple(group)
        held = tuple(note for note in active if note.end > at and not note.release_doubt)
        result.extend(_vertical(incoming, held))
        active = held + incoming
    return tuple(result)
