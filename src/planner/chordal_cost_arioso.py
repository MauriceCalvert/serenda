"""The ARIOSO's own costs of a chordal body's choice at a strike (docs/Tier3_Design/toccata.md S6u, S6v), read by
`planner.chordal_cost.head_cost` from the request's `vary_from` (the arioso's first strike, after the fast section where
one comes first) and nowhere before it: the approved chordal body and the fast section are not theirs. One unit each, a
cost, never a veto (CLAUDE.md: a rule a listener named). Split out of `planner.chordal_cost` at the M008 gate.

- `returns`: the top's line sounding the half bar before it AGAIN, the same pitches in the same rhythm (Bob's "rocks back
  and forth on two notes", Gm/1005 b16; Bach's ariosos 0-3 such half bars in 36-44, S6u);
- `parallel_seconds`: the walker and the top moving TOGETHER the same way from a second or seventh into another. Each
  line is admitted alone against the chord, and their interval to each other was never read (Bob's BLOCKER on C/1000
  b11, A4/B3 to G4/A3: the quarter appoggiatura's fall beside the accompaniment's step down; S6s.9's mechanism, S6v);
- `astray`: the top's line at a strike (its notes' mean) lying a third or more from its ARCH home, one unit a third
  (Bob's "the top line circles around C5", Gm/1005 and C/1000: the arch was planned and read only as the last
  tie-break; toccata.md S6dd), and the top's LEAP to its head, one unit a third, so the arch is followed by step
  and never bought with a leap (C/1000 b14's C#5 to B5, Bob's BLOCKER; S6dd.3).
"""
from __future__ import annotations

from planner.chordal_bass import relative
from planner.chordal_heads import TOP, ChordalRequest, Step

_PITCH_CLASSES: int = 12
_SECONDS: frozenset[int] = frozenset({1, 2, 10, 11})    # a second or a seventh, any compound, as an interval class
_THIRD: int = 4                                         # `astray`'s unit: a major third, the top's free step (S6dd)


def _arioso(r: ChordalRequest, k: int) -> bool:
    return r.vary_from is not None and r.strikes[k].onset >= r.vary_from


def returns(r: ChordalRequest, *, k: int, step: Step, before: Step | None) -> int:
    """One unit where the top's line at strike *k* sounds the half bar before it again (module docstring)."""
    if (r.returns_from is None or r.strikes[k].onset < r.returns_from or before is None
            or TOP in step.held | before.held):
        return 0
    now = relative(r.top_line(k=k, head=step.heads[TOP])[0], r.strikes[k].onset)
    return 1 if len(now) > 1 and now == relative(r.top_line(k=k - 1, head=before.heads[TOP])[0],
                                                 r.strikes[k - 1].onset) else 0


def astray(r: ChordalRequest, *, k: int, step: Step, prev: tuple[int, ...] | None) -> int:
    """One unit for each third (`_THIRD`) between the top's line at strike *k* -- its notes' mean, the head where it
    strikes one note -- and its arch home. The line, not the head: Dm/1002 b14's drawn bass cell ran a head on the arch
    an octave down, and the next head resolved there (S6dd). A held head is a suspension's, priced by its quota, never
    here. Plus one unit a third the head leaps from the top's last note *prev*: what a leap toward the arch saves,
    it pays (module docstring)."""
    if not _arioso(r, k) or TOP in step.held:
        return 0
    leap: int = 0 if prev is None else abs(step.heads[TOP] - prev[TOP]) // _THIRD
    pitches = [m for _o, _d, m in r.top_line(k=k, head=step.heads[TOP])[0]] or [step.heads[TOP]]
    return leap + int(abs(sum(pitches) / len(pitches) - r.home(k=k, i=TOP)) // _THIRD)


def parallel_seconds(r: ChordalRequest, *, k: int, step: Step) -> int:
    """One unit for each onset where the walker and the top move together into a second or seventh from one (module
    docstring)."""
    if not _arioso(r, k) or step.walker is None or TOP in step.held:
        return 0
    top = {o: m for o, _d, m in r.top_line(k=k, head=step.heads[TOP])[0]}
    walk = {o: m for o, _d, m in r.walk(k=k, head=step.heads[step.walker])[0]}
    walk.setdefault(r.strikes[k].onset, step.heads[step.walker])
    pairs: list[tuple[int, int]] = []
    for o in sorted(set(top) | set(walk)):
        a = top.get(o, pairs[-1][0] if pairs else None)
        b = walk.get(o, pairs[-1][1] if pairs else None)
        if a is not None and b is not None:
            pairs.append((a, b))
    return sum(1 for (a, b), (c, d) in zip(pairs, pairs[1:])
               if (a - b) % _PITCH_CLASSES in _SECONDS and (c - d) % _PITCH_CLASSES in _SECONDS  # lawcheck: L028 ic
               and (c - a) * (d - b) > 0)
