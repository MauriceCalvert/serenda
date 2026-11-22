"""State for unresolved hard relations across the onset frontier."""
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from typing import Mapping

from checker.piece_checker_sonority import steps_on_any, struck_second
from common.constants import PIECE_CONSONANT_SEMITONE_CLASSES, PIECE_FINAL_SONORITY_CLASSES, PIECE_VERTICAL_MIN_DURATION

from .tree_demands import Demand
from .tree_tonality import OCTAVE

HeldPitch = tuple[int, int, Fraction]
PendingSecond = tuple[HeldPitch, ...]


@dataclass(frozen=True, order=True)
class State:
    pitches: tuple[HeldPitch, ...] = ()
    seconds: tuple[PendingSecond, ...] = ()
    members: tuple[HeldPitch, ...] = ()


def pending_seconds(state: State, group: tuple[Demand, ...],
                    pitches: Mapping[int, tuple[int, ...]]) -> tuple[PendingSecond, ...] | None:
    at = group[0].onset
    pending = []
    for clash in state.seconds:
        if any(at == release and part in pitches and steps_on_any(nxt=pitches[part], pitch=pitch)
               for part, pitch, release in clash):
            continue
        remaining = tuple(note for note in clash if note[2] > at)
        if not remaining:
            return None
        pending.append(remaining)
    for left, right in combinations(group, 2):
        if min(left.duration, right.duration) < PIECE_VERTICAL_MIN_DURATION:
            continue
        for a in pitches[left.part]:
            for b in pitches[right.part]:
                if struck_second(a, b):
                    pending.append(((left.part, a, at + left.duration), (right.part, b, at + right.duration)))
    return tuple(pending)


def closes(state: State, final_onset: Fraction) -> bool:
    if state.seconds:
        return False
    sounding = [pitch for _, pitch, release in (*state.pitches, *state.members) if release > final_onset]
    bass = min(sounding)
    return all((pitch - bass) % OCTAVE in PIECE_FINAL_SONORITY_CLASSES
               for pitch in sounding)  # lawcheck: L028 Decode final intervals as pitch-class distances.


def voicing_cost(group: tuple[Demand, ...], sounding: Mapping) -> int:
    if len(sounding) != 2 or not any(row.voiced_chord for row in group):
        return 0
    high, low = max(sounding.values()), min(sounding.values())
    interval = (high - low) % OCTAVE  # lawcheck: L028 Fold the vertical into a semitone class.
    if interval not in PIECE_CONSONANT_SEMITONE_CLASSES:
        return 2
    return int(interval == 0)


def sounding_clusters(state: State, group: tuple[Demand, ...], chords: tuple, live: Mapping) -> tuple[dict, tuple]:
    at = group[0].onset
    held = tuple(entry for entry in state.members if entry[2] > at)
    clusters = {part: (pitch, *(tone for owner, tone, _ in held if owner == part)) for part, pitch in live.items()}
    clusters.update({row.part: chord for row, chord in zip(group, chords, strict=True)})
    members = (*held, *((row.part, pitch, at + row.duration)
                       for row, chord in zip(group, chords, strict=True) for pitch in chord[1:]))
    return clusters, tuple(sorted(members))
