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
  and never bought with a leap (C/1000 b14's C#5 to B5, Bob's BLOCKER; S6dd.3);
- `resolves_under`: a part ending a strike on a dissonance whose every lawful resolution lies under the next strike's
  bass line, one unit a part, read one strike early (Bob's "track 2 runs below the left-hand bass ... 6/4 chords on
  strong beats" on C/1000, Dm/1002 and D/1010; the search backtracks on dead ends, never on cost). A NUDGE: priced
  at the crossing's own weight it traded Dm/1002's crossing for octaves in the outer voices, Bob's BLOCKER (S6ee.2);
- `tendency`: the top leaving a TENDENCY tone (`chordal_figure.leans`: a tritone inside its slot's chord) by more than
  a step, one unit -- a nudge, not the resolution law, and blind to direction (Bob on C/1000 and D/1010: sevenths and
  leading tones abandoned at the joins; S6gg);
- `walk_astray`: the walker's line at a strike (its notes' mean, its head included) lying a third or more from the
  part's drawn home, one unit a third: S6dd's reading of the top, for the walker (Bob on C/1000, Am/1206, D/1010:
  inner parts leaping back to their homes after a falling walk; S6kk).
"""
from __future__ import annotations

from planner.chordal_bass import relative
from planner.chordal_figure import leans
from planner.chordal_figure import dissonant
from planner.chordal_heads import TOP, ChordalRequest, Step, options
from planner.chordal_lines import strike_notes
from planner.chordal_suspend import _resolves

_PITCH_CLASSES: int = 12
_SECONDS: frozenset[int] = frozenset({1, 2, 10, 11})    # a second or a seventh, any compound, as an interval class
_STEP: int = 2                                          # `tendency`'s step: a whole tone or less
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


def walk_astray(r: ChordalRequest, *, k: int, step: Step) -> int:
    """One unit for each third (`_THIRD`) between the walker's line at strike *k* -- its notes' mean, its head
    included -- and the walking part's drawn home (module docstring)."""
    if not _arioso(r, k) or step.walker is None:
        return 0
    i = step.walker
    pitches = [step.heads[i]] + [m for _o, _d, m in r.walk(k=k, head=step.heads[i])[0]]
    return int(abs(sum(pitches) / len(pitches) - r.home(k=k, i=i)) // _THIRD)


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


def resolves_under(r: ChordalRequest, *, k: int, step: Step) -> int:
    """One unit for each part whose last note over strike *k* is a dissonance and every head the resolution law
    leaves it at strike *k* + 1 (`options` toward it, through `_resolves`, never the bass's key) lies at or under the
    next strike's bass line. Nothing where no head is left: a dead end, the search's own (module docstring)."""
    if not _arioso(r, k) or k + 1 >= len(r.strikes):
        return 0
    nxt = r.strikes[k + 1]
    bass_hi: int = max(m for o, _d, m in r.bass_notes if nxt.onset <= o < nxt.onset + nxt.duration)
    lasts: tuple[int, ...] = tuple(strike_notes(r, k=k, i=i, step=step)[-1][2] for i in range(len(r.parts)))
    held_from = tuple((m, nxt.onset) for m in lasts)       # `_resolves` reads each part's last pitch alone
    cost: int = 0
    for i, last in enumerate(lasts):
        if not dissonant(pitch=last, slot=r.slots[k]):
            continue
        heads = [p for p in options(r, k=k + 1, i=i, toward=last)
                 if p != nxt.bass and _resolves(r, k=k + 1, i=i, head=p, held_from=held_from)]
        cost += min((1 if p <= bass_hi else 0 for p in heads), default=0)
    return cost


def tendency(r: ChordalRequest, *, k: int, step: Step, prev: tuple[int, ...] | None) -> int:
    """One unit where the top's last note before strike *k* (*prev*) is a tendency tone of the slot it sounded over and
    the top's first sounded note at *k* -- as `chordal_suspend._resolves` reads it -- lies more than a step from it
    (module docstring)."""
    if not _arioso(r, k) or prev is None or k == 0 or TOP in step.held:
        return 0
    if not leans(pitch=prev[TOP], slot=r.slots[k - 1]):
        return 0
    first: int = (r.top_line(k=k, head=step.heads[TOP])[0] or [(r.strikes[k].onset, r.strikes[k].duration,
                                                                 step.heads[TOP])])[0][2]
    return 1 if abs(first - prev[TOP]) > _STEP else 0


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
