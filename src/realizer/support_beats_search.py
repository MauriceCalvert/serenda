"""The EXECUTOR of the runner over a support with inner parts (docs/Tier3_Design/plan_execute.md S4.1, S7.2;
toccata.md S6e.4 item 6, S6f): no search. The first head is the least hollow of the candidates; then head by head the
candidate segments -- each candidate next head (never the current head nor the one before it, the nearest `BRANCH`) by
up to `SHAPES` step paths -- are priced in full, the candidate head's own note included (S6f.4), and the cheapest that
passes the hard checks is COMMITTED, ties to the arch. A note below the window's floor (into the alto) costs one, as a
crossing does; only a note past the hand's range, or a moment the hands cannot hold, fails hard. A head with no passing
segment ASSERTS: a plausibility fact the plan lacks. Split out of `realizer.support_beats` at the M008 gate.
"""
from __future__ import annotations

from fractions import Fraction

from realizer.line_steps import chord_positions, sounding
from realizer.support_beats import BRANCH, SHAPES, BeatRequest, candidates, heads, hollow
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
    """The runner's notes (onset, value, MIDI, position), executed (module docstring)."""
    pm: PosMidi = key_pos_midi(key=r.key)
    idx: list[int] = heads(r) + [len(r.notes)]

    def line(positions: list[int]) -> list[tuple[Fraction, Fraction, int]]:
        return [(o, v, sounding(pos=p, pm=pm, slot=r.slots[r.strike(i)]))
                for i, ((o, v), p) in enumerate(zip(r.notes, positions))]

    first = candidates(r, i=0, pm=pm)
    assert first, f"support {r.plan.draw.witness}: the runner has no first head (a plausibility fact the plan lacks)"
    q: int = sorted(first[:BRANCH], key=lambda c: hollow(r, i=0, pm=pm, q=c))[0]
    done: list[int] = []
    for j in range(len(idx) - 1):
        a, b = idx[j], idx[j + 1]
        segs = _segments(r, pm=pm, a=a, b=b, q=q, back=done[idx[j - 1]] if j else None)
        why: list[str] = []
        best: tuple[int, int, int, list[int]] | None = None
        for rank, (own, nxt, path) in enumerate(segs):
            ahead: list[int] = done + path + ([nxt] if b < len(r.notes) else [])
            warn = support_cost({**r.support, r.part: line(ahead)}, body=r.body, metre=r.metre, since=r.notes[a][0],
                                against=r.part, why=why)
            if warn is not None and (best is None or (own + warn, rank) < best[:2]):
                best = (own + warn, rank, nxt, path)
        assert best is not None, (
            f"support {r.plan.draw.witness}: the runner has no segment at head {j + 1} of {len(idx) - 1} from position "
            f"{q} against parts {sorted(r.support)}: {len(segs)} in the hand's range; refused "
            f"{({w: why.count(w) for w in sorted(set(why))})}. A plausibility fact the plan lacks (plan_execute.md "
            f"S7.2): find it, never search past it")
        done, q = done + best[3], best[2]
    return [(o, v, m, p) for (o, v, m), p in zip(line(done), done)]
