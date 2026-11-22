"""Construct simultaneous pitches with a shared chord or consonant interval."""
from collections import defaultdict
from functools import cache
from itertools import groupby
from typing import NamedTuple

from analysis.grammar_audit.audit_cells import OCTAVE
from analysis.grammar_audit.audit_part_fit import SpanProof
from analysis.grammar_audit.audit_types import Attack, Note, Score
from theory.chord_spelling import QUALITY_TEMPLATES, SEVENTH_QUALITIES, quality_pcs

_DYADS = frozenset((0, 3, 4, 5, 6, 7, 8, 9))
_FOURTH_FIFTH = frozenset(frozenset((root, (root + 5) % OCTAVE, (root + 7) % OCTAVE))
                        for root in range(OCTAVE))
_ROOTED_SEVENTHS = tuple((root, quality_pcs(root_pc=root, quality=name))
                         for name in sorted(SEVENTH_QUALITIES) for root in range(OCTAVE))
_CHORDS = tuple(quality_pcs(root_pc=root, quality=name)
                for name, _steps in QUALITY_TEMPLATES for root in range(OCTAVE))


class Grip(NamedTuple):
    anchor: Attack
    chord: tuple[int, ...]
    seats: tuple[tuple[int, int], ...]

    def render(self) -> tuple[Attack, ...]:
        return tuple(Attack(self.anchor.part, self.anchor.at, octave * OCTAVE + self.chord[degree])
                     for degree, octave in self.seats)


@cache
def grip_profile(local: frozenset[int], vertical: frozenset[int]) -> tuple[int, ...]:
    if (len(local) <= 2 and (max(local) - min(local)) in _DYADS) or local in _FOURTH_FIFTH:
        return tuple(sorted(local))
    exact = next((chord for chord in _CHORDS if chord == local or chord == vertical and local <= chord), ())
    if not exact and len(local) == 3 and any(root in local and local < chord for root, chord in _ROOTED_SEVENTHS):
        return tuple(sorted(local))
    return tuple(sorted(exact))


def _grip(events: tuple[Attack, ...], pcs: frozenset[int]) -> Grip | None:
    local = frozenset(event.pitch % OCTAVE for event in events)
    profile = grip_profile(local, pcs)
    if not profile:
        return None
    return Grip(events[0], profile, tuple((profile.index(event.pitch % OCTAVE), event.pitch // OCTAVE)
                                          for event in events))


def grips(score: Score) -> tuple[SpanProof, ...]:
    active: list[Note] = []
    result: list[SpanProof] = []
    for at, group in groupby(score.notes, key=lambda item: item.attack.at):
        incoming = tuple(group)
        active = [note for note in active if at < note.end and not note.release_doubt] + list(incoming)
        chord = frozenset(note.attack.pitch % OCTAVE for note in active)
        parts: dict[int, list[Attack]] = defaultdict(list)
        for note in incoming:
            parts[note.attack.part].append(note.attack)
        for attacks in parts.values():
            events = tuple(attacks)
            if len(events) > 1 and (grip := _grip(events, chord)) is not None:
                assert grip.render() == events, "voicing did not reproduce its fitted chord"
                result.append(SpanProof("chord grip", grip.render()))
    return tuple(result)
