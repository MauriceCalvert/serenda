"""The roots a body walk does not DRAW, and the one law that binds them to the bars it does (#0527).

The device-schedule walk plans one root per bar, but three passes after it fix what some bars SOUND
whatever the walk drew there -- the final dominant prep (V/V then V), the elided seam pivot (V of the
incoming key) and the pre-cadence gather (V7 ... I over its pedal) -- and a phrase close is appended
verbatim. Measured over prelude and toccata_prelude seeds 1-30 (59 pieces), the walk's one-root-per-bar
law (operator 2026-08-16) checked what it planned, not what sounded, and 32 barlines in 25 pieces sounded
one root twice outside the gather's authored hold (prelude_break_plan.md S5.3, the #0527 note).

So every such bar reaches the walk BEFORE it walks, as a `FixedRoot`, and the walk's laws read ROOT SETS
in pitch classes: a key seam compares what sounds, and a minor degree 6 or 7 carries the semitone the
quality draw may raise its root by (#0360, `theory.locally_complete.unstatable_members`), because that
draw happens after the walk and the walk must not be surprised by it. Inside one key two degrees' root
sets are equal or disjoint, so every single-key walk reads exactly as it did in degrees.

`legal_after` is the law over a run of fixed bars and is shared by the walk's lookahead and the phrase
plan's close draw (A007), so the two cannot drift apart.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from planner.harmonic_grammar_sampler import _violates_tail
from planner.key_planner import dominant
from theory.grid_harmony import dominant_triad_pcs, natural_scale_pcs, triad_pcs
from theory.harmony import parse_key
from theory.locally_complete import locally_complete_qualities, unstatable_members

_PCS: int = 12
_SUPERTONIC, _DOMINANT, _LEADING = 2, 5, 7


@dataclass(frozen=True)
class Approach:
    """What the bar BEFORE an applied dominant may not sound: these ROOTS, or a chord holding any of
    these MEMBERS (the natural forms of the pitches the applied dominant raises -- the cross-relation)."""

    roots: frozenset[int]
    members: frozenset[int]


@dataclass(frozen=True)
class FixedRoot:
    """A bar whose root is decided outside the walk's draw, stated as a degree of *key*. A `hold` is an
    authored held root (the gather's second and later V7) that the run law does not count; *approach*
    constrains the bar before (the final prep's V/V)."""

    key: str
    degree: int
    hold: bool = False
    approach: Approach | None = None

    def __post_init__(self) -> None:
        assert 1 <= self.degree <= 7, f"a fixed root is a diatonic degree 1-7 of {self.key}, got {self.degree}"


def root_set(*, key: str, degree: int) -> frozenset[int]:
    """Every pitch class a plain diatonic slot on *degree* of *key* may be rooted on: its natural pc, and
    the pc above it where a quality the draw may choose there is unstatable on the natural root (#0360:
    the harmonic and melodic minor's raised 7 and 6)."""
    pc: int = natural_scale_pcs(key=key)[degree - 1]
    mode: str = parse_key(key=key)[1]
    raised: bool = any(unstatable_members(mode=mode, degree=degree, quality=q)
                       for q in locally_complete_qualities(mode=mode, degree=degree))
    return frozenset({pc, (pc + 1) % _PCS}) if raised else frozenset({pc})  # lawcheck: L028 pitch-class wrap


def final_approach(*, home: str) -> Approach:
    """The approach to the final prep's V/V (#0527 Q1, prelude_break_plan.md S5.3). Bach's twenty motion
    preludes approach it from IV/iv with 4 -> #4 IN THE BASS, i, VI or vi -- never V, never vii, never the
    V/V's root across a barline; the prep sounds a root-position V/V, so a chord holding the natural of a
    pitch it raises is a cross-relation (blind Bob on toccata G/1: C -> C#). Leaves I, iii, vi (major) and
    i, III (minor)."""
    naturals: tuple[int, ...] = natural_scale_pcs(key=home)
    raised: frozenset[int] = dominant_triad_pcs(key=dominant(key=home)) - frozenset(naturals)
    return Approach(
        roots=frozenset(naturals[d - 1] for d in (_SUPERTONIC, _DOMINANT, _LEADING)),
        members=frozenset((pc - 1) % _PCS for pc in raised))  # lawcheck: L028 a raised pitch's natural


def approach_admits(*, approach: Approach, key: str, degree: int) -> bool:
    """Whether a plain slot on *degree* of *key* may stand before the applied dominant *approach* guards."""
    return (not root_set(key=key, degree=degree) & approach.roots
            and not triad_pcs(key=key, root_degree=degree) & approach.members)


def legal_after(
    *, history: Sequence[frozenset[int]], run: Sequence[FixedRoot], max_root_run: int,
) -> bool:
    """Whether *run* may follow *history* (root sets, oldest first): no run of one root past
    *max_root_run* and no third turn of an alternation (`_violates_tail`) at any bar of it, an authored
    hold not counted, and every bar of it admitted by the next bar's approach."""
    roots: list[frozenset[int]] = list(history)
    for k, fixed in enumerate(run):
        nxt: FixedRoot | None = run[k + 1] if k + 1 < len(run) else None
        if nxt is not None and nxt.approach is not None and not approach_admits(
                approach=nxt.approach, key=fixed.key, degree=fixed.degree):
            return False
        here: frozenset[int] = root_set(key=fixed.key, degree=fixed.degree)
        if fixed.hold and roots and roots[-1] & here:
            continue
        roots.append(here)
        if _violates_tail(roots, max_root_run=max_root_run):
            return False
    return True
