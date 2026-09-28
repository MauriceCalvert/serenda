"""The facts the part-map proposer reads off each actuator: onsets, chords, and who doubles whom.

A DOUBLING is one-directional: actuator A doubles B when at >= `doubling_onset_share` of A's onsets B
attacks within `coincidence_tolerance`, and at those coincident onsets A's top pitch class EQUALS B's top
pitch class in >= `doubling_pc_share` of cases -- an exact or octave duplicate of B's line. Top against
top, not "one of B's notes": an organ hand attacking soprano-and-alto dyads would otherwise be doubled by
BOTH the soprano and the alto, and join them into one line (BWV 244.54, the 2026-09-28 verification). One-directional, because a
colla-parte oboe doubles its violin where it plays and rests where it does not; the violin does not
double the oboe. Two trebles in parallel thirds coincide on every onset and match no pitch class, so
they are never a doubling.

A group of actuators joined by doubling is a candidate for ONE line. Its representative is a SINGLE-LINE copy where
there is one (fewer than half its onsets attacking two or more notes: BWV 1049.1's continuo is also
printed in octaves on two actuators, whose top note sits an octave above the bass it doubles), then
the member with the most onsets (the fullest copy), then the one whose median sits nearest the other
lines' register (the `nvoice_line_merge` rule: it keeps an organ's 8' copy over its 16'), then the lowest
ordinal. Beside a 4' copy the rule can keep the 4' (BWV 655, where a quint mutation copy pulled the
reference up); the reviewed map is the guard, and corrects that one case.
"""
from __future__ import annotations

import bisect
import collections
import statistics
from dataclasses import dataclass
from typing import Mapping, Sequence

from nvoice_settings import PITCH_CLASSES
from nvoice_stream_read import TickNote

_MULTI_NOTE = 2               # an onset attacking this many notes is not a single line's
_SINGLE_LINE_MULTI_MAX = 0.5  # a copy with multi-note onsets under this share is a single-line copy


@dataclass(frozen=True)
class ActuatorFacts:
    ordinal: int
    onsets: tuple[int, ...]                        # distinct onset ticks, ascending
    pitches: Mapping[int, tuple[int, ...]]         # onset tick -> pitches attacked there
    notes: int
    median: float

    def chord_share(self, size: int) -> float:
        """The share of onsets that attack at least `size` notes."""
        return sum(1 for t in self.onsets if len(self.pitches[t]) >= size) / len(self.onsets)


def facts_of(ordinal: int, rows: Sequence[TickNote]) -> ActuatorFacts:
    assert rows, f"facts_of: actuator {ordinal} has no notes; an empty actuator is dropped before this"
    by_onset: dict[int, list[int]] = collections.defaultdict(list)
    for r in rows:
        by_onset[r.onset_tick].append(r.pitch)
    return ActuatorFacts(ordinal, tuple(sorted(by_onset)), {t: tuple(sorted(p)) for t, p in by_onset.items()},
                         len(rows), float(statistics.median(r.pitch for r in rows)))


def doubling_evidence(a: ActuatorFacts, b: ActuatorFacts, tolerance_ticks: int) -> tuple[float, float]:
    """(share of a's onsets b attacks with, share of those at which a's top pitch class is b's top pitch class)."""
    coincident = matched = 0
    for t in a.onsets:
        k = bisect.bisect_left(b.onsets, t - tolerance_ticks)
        if k == len(b.onsets) or b.onsets[k] > t + tolerance_ticks:
            continue
        coincident += 1
        matched += max(a.pitches[t]) % PITCH_CLASSES == max(b.pitches[b.onsets[k]]) % PITCH_CLASSES
    return coincident / len(a.onsets), matched / max(1, coincident)


def representative(group: Sequence[ActuatorFacts], reference: float) -> ActuatorFacts:
    """A single-line copy, then the fullest, then the one nearest the other lines' register, then the lowest ordinal."""
    return min(group, key=lambda f: (f.chord_share(_MULTI_NOTE) >= _SINGLE_LINE_MULTI_MAX, -len(f.onsets),
                                     abs(f.median - reference), f.ordinal))


def groups_of(pairs: Sequence[tuple[int, int]], ordinals: Sequence[int]) -> list[list[int]]:
    """Union the doubling relations into groups; every ordinal lands in exactly one group."""
    parent = {o: o for o in ordinals}

    def root(o: int) -> int:
        while parent[o] != o:
            o = parent[o]
        return o

    for a, b in pairs:
        parent[root(a)] = root(b)
    out: dict[int, list[int]] = collections.defaultdict(list)
    for o in ordinals:
        out[root(o)].append(o)
    return [sorted(g) for g in out.values()]
