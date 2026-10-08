"""A pair's JOINT ATTACKS and the attacks S5.3 exempts from a collision (docs/Tier3_Design/nvoice_parts.md S5.3).

A collision's "common onset" is a JOINT ATTACK: both parts attack. It is never D013's common offset, where one voice
may be sustaining. The two parts' onsets are paired ONE-TO-ONE: exact coincidences first, then the nearest remaining
partner within `coincidence_tolerance`, inclusive, ties going to the earlier, each onset used at most once. The
census's fusion pairing (the earliest partner, many-to-one) is NOT used here: reused, it turns a 32nd hand-off into
a false unison (BWV 1039/2 bars 17, 42 and 107, whose trebles trade a 32nd trill against 16ths). A joint attack's
time is the earlier of its two onsets, and its pitches are the two attacks' tops.

An attack is EXEMPT (the cadence-arrival exemption, operationally) when
1. it lies inside a span the plan marks as a cadence (a name starting `PIECE_CADENCE_SPAN_PREFIX`, the pair in its
   `exempt_pairs` when it names any, as `voice_unison_faults` reads them; a `crossing_exempt` span exempts
   nothing here: the vetoes hold inside a crossing), or
2. it falls on a bar line, the voice sounding the LOWEST note there (every chord member of every voice, a pair
   member included, so a duo's bass counts) attacks there, and the lowest pitch it attacks lies +5 semitones, mod
   12, above the lowest pitch of that voice's OWN previous attack. It reads attacks, never gate ends: BWV 1039/2's
   bass A2 at whole-note 10.375 gates off at 10.4974, before the bar line at 10.5 where it attacks D3, and still
   counts. Rule 2 is a key-free SUPERSET of the design's "the bass moves 5 -> 1 of the local key": every root motion
   by fifth into a bar line passes (I -> IV, each link of a descending-fifths sequence), and so does a unison pair
   that is itself the lowest line while the bass rests; a bass reaching 1 by step does not.
"""
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from fractions import Fraction

from common.constants_piece import PIECE_OCTAVE_SEMITONES

from checker.part_slices import SliceTable, TopLine

# The bass's arrival 5 -> 1, key-free: the arrival's pitch class lies a fourth above (a fifth below) the previous one.
_FIFTH_TO_ROOT: int = 5

# A cadence span as the collision reads it: [start, end) and the ascending pairs it names (None: every pair).
Cadence = tuple[Fraction, Fraction, frozenset[tuple[int, int]] | None]


@dataclass(frozen=True)
class JointAttack:
    """Both parts attack: at `time` (the earlier onset), each on its own onset, each at its top pitch."""
    time: Fraction
    a_onset: Fraction
    b_onset: Fraction
    a_top: int
    b_top: int

    @property
    def unison(self) -> bool:
        return self.a_top == self.b_top


@dataclass(frozen=True)
class Arrival:
    """A rule-2 arrival at a bar line: the voice sounding lowest there, and the lowest pitches of its previous
    attack and of its attack at the bar line."""
    voice: int
    previous: int
    arrival: int


def _near(left_a: list[Fraction], left_b: list[Fraction], tol: Fraction) -> list[tuple[Fraction, Fraction]]:
    """The nearest remaining partners within *tol*, nearest first, ties to the earlier, each onset used once."""
    ordered_b = sorted(left_b)
    candidates = sorted((abs(t - u), min(t, u), t, u) for t in left_a
                        for u in ordered_b[bisect_left(ordered_b, t - tol):bisect_right(ordered_b, t + tol)])
    used_a: set[Fraction] = set()
    used_b: set[Fraction] = set()
    found: list[tuple[Fraction, Fraction]] = []
    for _distance, _earlier, t, u in candidates:
        if t in used_a or u in used_b:
            continue
        used_a.add(t)
        used_b.add(u)
        found.append((t, u))
    return found


def joint_attacks(la: TopLine, lb: TopLine, tol: Fraction) -> tuple[JointAttack, ...]:
    """The pair's joint attacks in time order, paired one-to-one (module docstring)."""
    common = set(la.onsets) & set(lb.onsets)
    near = _near([t for t in la.onsets if t not in common], [u for u in lb.onsets if u not in common], tol)
    paired = sorted([(t, t) for t in sorted(common)] + near, key=lambda tu: (min(tu), tu[0]))
    return tuple(JointAttack(time=min(t, u), a_onset=t, b_onset=u, a_top=la.tops[la.at(t)], b_top=lb.tops[lb.at(u)])
                 for t, u in paired)


def arrival_at(table: SliceTable, t: Fraction) -> Arrival | None:
    """Rule 2 at *t*: the arrival that exempts it, or None (module docstring)."""
    if t not in table.bar_lines[:-1]:
        return None
    sounding = [(p, v) for v, line in zip(table.voices, table.lines) for p in line.sounding(t)]
    low = min((p for p, _ in sounding), default=None)
    bass = [v for p, v in sounding if p == low and table.line(v).at(t) >= 1]
    if not bass:
        return None
    line = table.line(min(bass))
    i = line.at(t)
    if (line.lows[i] - line.lows[i - 1]) % PIECE_OCTAVE_SEMITONES != _FIFTH_TO_ROOT:
        return None
    return Arrival(voice=min(bass), previous=line.lows[i - 1], arrival=line.lows[i])


def in_cadence(t: Fraction, pair: tuple[int, int], cadences: tuple[Cadence, ...]) -> bool:
    """Rule 1: *t* lies inside a cadence span that covers *pair*."""
    return any(start <= t < end and (named is None or pair in named) for start, end, named in cadences)
