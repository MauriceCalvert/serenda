"""COLLISION between two parts on different bodies: S5.3's definition paragraph, on the census's clock.

docs/Tier3_Design/nvoice_parts.md S5.3: "a unison of more than `collision_max_beats`, or >= 2 consecutive common onsets
in unison, outside a cadence arrival". Read on the slice table (`checker.part_slices`) over the pair's JOINT attacks,
with the exemptions of `checker.part_collision_attacks`:

- A RUN is a maximal sequence of consecutive joint attacks at which both attack the same pitch. Any other joint
  attack ends it; so does a slice in which either part is silent, between two of its unison attacks; an EXEMPT attack
  does not count and ends it too. A run of at least `collision_run_onsets` counted attacks is a collision.
- A HELD unison is a maximal stretch of consecutive slices in which both parts sound the same pitch: a re-attack does
  not break it, a slice in which either part is silent does. Its exempt time is every slice inside a cadence span
  (rule 1) plus the time from an exempt arrival attack (rule 2) until either part's next attack; it is a collision
  when its NON-exempt time exceeds `collision_max_beats` beats of the bars it lies in.
- S5.3's host sentence ("unless ... a single passing slice") is read the same way: a unison attack with no unison
  attack beside it, held no longer than `collision_max_beats`, passes.

Overlapping or abutting detections of one pair merge into ONE hit, naming the condition(s) that fired and the
pitch(es). The beat is the caller's, per bar: the checker's `theory.metre.beat_length` at the final gate.
"""
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from fractions import Fraction

from common.pair_relations_load import PairRelations, exact

from checker.part_collision_attacks import Cadence, JointAttack, arrival_at, in_cadence, joint_attacks
from checker.part_slices import SliceTable

COLLISION_RUN: str = "unison_run"
COLLISION_HELD: str = "held_unison"


@dataclass(frozen=True)
class CollisionHit:
    """One maximal collision stretch of the pair: its first bar (0-based), where, on which pitch(es), by which
    condition(s); the longest counted run and the most non-exempt held beats found in it."""
    pair: tuple[int, int]
    first_bar: int
    start: Fraction
    end: Fraction
    pitches: tuple[int, ...]
    conditions: tuple[str, ...]
    run_attacks: int
    held_beats: Fraction


@dataclass(frozen=True)
class Exempted:
    """A unison joint attack rule 2 exempted: the pair, its time and bar, the bass voice and its two pitches."""
    pair: tuple[int, int]
    time: Fraction
    bar: int
    voice: int
    previous: int
    arrival: int


@dataclass(frozen=True)
class CollisionReport:
    hits: tuple[CollisionHit, ...]
    exempted: tuple[Exempted, ...]


# One detection before merging: (start, end, condition, pitches, run attacks, held beats).
_Found = tuple[Fraction, Fraction, str, frozenset[int], int, Fraction]


def _slice_end(table: SliceTable, k: int) -> Fraction:
    return table.starts[k + 1] if k + 1 < len(table.starts) else table.bar_lines[-1]


def _silent_between(table: SliceTable, pair: tuple[int, int], p: JointAttack, j: JointAttack) -> bool:
    ks = range(bisect_left(table.starts, max(p.a_onset, p.b_onset)), bisect_left(table.starts, min(j.a_onset, j.b_onset)))
    return any(table.top(k, pair[0]) is None or table.top(k, pair[1]) is None for k in ks)


def _runs(table: SliceTable, pair: tuple[int, int], joints: tuple[JointAttack, ...], exempt: list[bool],
          r: PairRelations) -> list[_Found]:
    segments: list[list[JointAttack]] = [[]]
    for j, excused in zip(joints, exempt):
        counted = j.unison and not excused
        if not counted or (segments[-1] and _silent_between(table, pair, segments[-1][-1], j)):
            segments.append([])
        if counted:
            segments[-1].append(j)
    return [(s[0].time, _slice_end(table, bisect_right(table.starts, max(s[-1].a_onset, s[-1].b_onset)) - 1),
             COLLISION_RUN, frozenset(j.a_top for j in s), len(s), Fraction(0))
            for s in segments if len(s) >= r.collision_run_onsets]


def _exempt_slices(table: SliceTable, pair: tuple[int, int], joints: tuple[JointAttack, ...], arrivals: list[bool],
                   cadences: tuple[Cadence, ...]) -> set[int]:
    """Rule 1's slices, and rule 2's: from an exempt arrival until either part's next attack."""
    out = {k for k, t in enumerate(table.starts) if in_cadence(t, pair, cadences)}
    la, lb = table.line(pair[0]), table.line(pair[1])
    for j in (j for j, arrived in zip(joints, arrivals) if arrived):
        ia, ib = la.at(j.a_onset), lb.at(j.b_onset)
        until = min(la.onsets[ia + 1] if ia + 1 < len(la.onsets) else table.bar_lines[-1],
                    lb.onsets[ib + 1] if ib + 1 < len(lb.onsets) else table.bar_lines[-1])
        out |= set(range(bisect_left(table.starts, j.time), bisect_left(table.starts, until)))
    return out


def _held(table: SliceTable, pair: tuple[int, int], exempt: set[int], bar_beats: tuple[Fraction, ...],
          collision_max_beats: int) -> list[_Found]:
    found: list[_Found] = []
    k, n = 0, len(table.starts)
    while k < n:
        first, beats, pitches = k, Fraction(0), set()
        while k < n and table.top(k, pair[0]) is not None and table.top(k, pair[0]) == table.top(k, pair[1]):
            beats += Fraction(0) if k in exempt else table.weights[k] / bar_beats[table.bars[k]]
            pitches.add(table.top(k, pair[0]))
            k += 1
        if beats > collision_max_beats:
            found.append((table.starts[first], _slice_end(table, k - 1), COLLISION_HELD, frozenset(pitches), 0, beats))
        k += k == first
    return found


def _merged(table: SliceTable, pair: tuple[int, int], found: list[_Found]) -> list[CollisionHit]:
    groups: list[list[_Found]] = []
    for f in sorted(found, key=lambda f: (f[0], f[1])):
        if groups and f[0] <= max(g[1] for g in groups[-1]):
            groups[-1].append(f)
            continue
        groups.append([f])
    return [CollisionHit(pair=pair, first_bar=bisect_right(table.bar_lines, g[0][0]) - 1, start=g[0][0],
                         end=max(f[1] for f in g), pitches=tuple(sorted(set().union(*(f[3] for f in g)))),
                         conditions=tuple(sorted({f[2] for f in g})), run_attacks=max(f[4] for f in g),
                         held_beats=max(f[5] for f in g)) for g in groups]


def collision_report(table: SliceTable, pairs: list[tuple[int, int]], r: PairRelations, bar_beats: tuple[Fraction, ...],
                     collision_max_beats: int, cadences: tuple[Cadence, ...] = ()) -> CollisionReport:
    """Every pair's collisions, and every unison attack rule 2 exempted (module docstring)."""
    assert len(bar_beats) == len(table.bar_lines) - 1, (
        f"collision_report: one beat per bar, {len(table.bar_lines) - 1} bars, got {len(bar_beats)} beats")
    hits: list[CollisionHit] = []
    exempted: list[Exempted] = []
    for pair in pairs:
        joints = joint_attacks(table.line(pair[0]), table.line(pair[1]), exact(r.coincidence_tolerance))
        arrivals = [arrival_at(table, j.time) for j in joints]
        exempted += [Exempted(pair=pair, time=j.time, bar=bisect_right(table.bar_lines, j.time) - 1, voice=a.voice,
                              previous=a.previous, arrival=a.arrival)
                     for j, a in zip(joints, arrivals) if a is not None and j.unison]
        exempt = [a is not None or in_cadence(j.time, pair, cadences) for j, a in zip(joints, arrivals)]
        excused = _exempt_slices(table, pair, joints, [a is not None for a in arrivals], cadences)
        hits += _merged(table, pair, _runs(table, pair, joints, exempt, r)
                        + _held(table, pair, excused, bar_beats, collision_max_beats))
    return CollisionReport(hits=tuple(hits), exempted=tuple(exempted))
