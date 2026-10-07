"""The SEARCH that plans the runner over a support with inner parts (docs/Tier3_Design/toccata.md S6e.4 item 6, S6f):
depth-first over the heads (`realizer.support_beats`), RANKED. At each head the candidate segments -- each candidate
next head (never the current head nor the one before it) by up to `SHAPES` step paths -- are priced in full, the
candidate head's own note included (S6f.4), and tried cheapest first, ties to the arch. A note below the window's floor (into the alto) costs one, as a crossing does; only
a note past the hand's range, or a moment the hands cannot hold, fails hard. Split out of `realizer.support_beats` at
the M008 gate.
"""
from __future__ import annotations

from fractions import Fraction

from realizer.line_steps import chord_positions, sounding
from realizer.support_beats import BRANCH, BUDGET, SHAPES, BeatRequest, candidates, heads, hollow
from realizer.support_cost import support_cost
from realizer.support_paths import no_false_relation, scale_ways
from register.skeleton import PosMidi, key_pos_midi


def _price(r: BeatRequest, *, pm: PosMidi, k: int, path: list[int]) -> int | None:
    """A path's own cost inside strike *k*'s window: a note under the floor or over the planning ceiling costs one; a
    note past the hand's range fails hard (None)."""
    lo, hi = r.windows[k]
    pitches: list[int] = [sounding(pos=q, pm=pm, slot=r.slots[k]) for q in path]
    if any(p > hi for p in pitches):
        return None
    return sum(1 for p in pitches if p < lo or p > r.soft_ceiling)


def _segments(r: BeatRequest, *, pm: PosMidi, a: int, b: int, q: int, back: int | None) -> list[tuple[int, int, list[int]]]:
    """(own cost, next head, path) for the notes a..b-1 starting on *q*: into each candidate head at *b*, or -- for the
    last run (b past the end) -- onto the chord tones nearest the last window's middle."""
    k: int = r.strike(a)
    slot, window = r.slots[k], r.windows[k]
    out: list[tuple[int, int, list[int]]] = []
    if b == len(r.notes):
        ends = sorted(chord_positions(pm=pm, slot=slot, lo=window[0], hi=window[1]),
                      key=lambda e: (abs(sounding(pos=e, pm=pm, slot=slot) - sum(window) / 2), e))
        for end in ends[:BRANCH]:
            for p in scale_ways(pm=pm, slot=slot, start=q, target=end, n=b - a)[:SHAPES]:
                own = _price(r, pm=pm, k=k, path=list(p))
                if own is not None:
                    out.append((own, end, list(p)))
        return out
    nxt: int = r.strike(b)
    for cand in [c for c in candidates(r, i=b, pm=pm) if c not in (q, back)][:BRANCH]:
        for p in scale_ways(pm=pm, slot=slot, start=q, target=cand, n=b - a + 1)[:SHAPES]:
            path = list(p[:-1])
            own = _price(r, pm=pm, k=k, path=path)
            if own is None:
                continue
            relation: int = 0 if nxt == k or no_false_relation(path=path, pm=pm, slot=slot, following=r.slots[nxt],
                                                                head=cand) else 1
            out.append((own + relation + hollow(r, i=b, pm=pm, q=cand), cand, path))
    return out


def plan_beats(r: BeatRequest) -> list[tuple[Fraction, Fraction, int, int]]:
    """The runner's notes (onset, value, MIDI, position): heads searched cheapest first (module docstring); refused,
    naming how far it reached, only where every segment fails a hard check."""
    pm: PosMidi = key_pos_midi(key=r.key)
    idx: list[int] = heads(r) + [len(r.notes)]
    tried: list[int] = [0]

    def line(positions: list[int]) -> list[tuple[Fraction, Fraction, int]]:
        return [(o, v, sounding(pos=p, pm=pm, slot=r.slots[r.strike(i)]))
                for i, ((o, v), p) in enumerate(zip(r.notes, positions))]

    def search(j: int, q: int, done: list[int]) -> list[int] | None:
        if j == len(idx) - 1:
            return done
        a, b = idx[j], idx[j + 1]
        priced: list[tuple[int, int, int, list[int]]] = []
        for rank, (own, nxt, path) in enumerate(_segments(r, pm=pm, a=a, b=b, q=q,
                                                          back=done[idx[j - 1]] if j else None)):
            tried[0] += 1
            # The candidate head is priced WITH its path (S6f.4): the beat it lands on is where an octave with an inner
            # part shows, and priced only at the next step it could no longer be avoided.
            ahead: list[int] = done + path + ([nxt] if b < len(r.notes) else [])
            warn = None if tried[0] > BUDGET else support_cost(
                {**r.support, r.part: line(ahead)}, body=r.body, metre=r.metre, since=r.notes[a][0],
                against=r.part)
            if warn is not None:
                priced.append((own + warn, rank, nxt, path))
        for _price_, _rank, nxt, path in sorted(priced, key=lambda t: (t[0], t[1])):
            found = search(j + 1, nxt, done + path)
            if found is not None:
                return found
        return None

    first = candidates(r, i=0, pm=pm)
    first = sorted(first[:BRANCH], key=lambda q: hollow(r, i=0, pm=pm, q=q))
    found = next((f for f in (search(0, q, []) for q in first) if f is not None), None)
    assert found is not None, (
        f"support {r.plan.draw.witness}: no runner over the inner parts passes the HARD checks (the hand's range, the "
        f"hands' reach) against parts {sorted(r.support)} ({tried[0]} segments priced, budget {BUDGET})")
    return [(o, v, m, p) for (o, v, m), p in zip(line(found), found)]
