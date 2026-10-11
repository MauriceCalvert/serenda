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
    """The runner's notes (onset, value, MIDI, position), executed (module docstring). The first head is chosen WITH
    its first segment: the cheapest pair, the head's hollowness its own cost -- a first head the hands cannot leave
    is no option (capriccio_work D/1016, Em/1023: the least hollow head had no segment the hands could hold)."""
    pm: PosMidi = key_pos_midi(key=r.key)
    idx: list[int] = heads(r) + [len(r.notes)]
    first = candidates(r, i=0, pm=pm)[:BRANCH]
    assert first, f"support {r.plan.draw.witness}: the runner has no first head (a plausibility fact the plan lacks)"
    why: list[str] = []
    opening = [(hollow(r, i=0, pm=pm, q=q) + seg[0], rank, q, seg)
               for rank, q in enumerate(first) for seg in [_best(r, pm=pm, idx=idx, j=0, q=q, done=[], why=why)]
               if seg is not None]
    assert opening, _dead(r, j=0, q=first, why=why, idx=idx)
    _cost, _rank, _q, seg = min(opening, key=lambda t: (t[0], t[1]))
    done, q = list(seg[3]), seg[2]
    for j in range(1, len(idx) - 1):
        why = []
        best = _best(r, pm=pm, idx=idx, j=j, q=q, done=done, why=why)
        assert best is not None, _dead(r, j=j, q=q, why=why, idx=idx)
        done, q = done + best[3], best[2]
    return [(o, v, m, p) for (o, v, m), p in zip(_line(r, pm=pm, positions=done), done)]


def _line(r: BeatRequest, *, pm: PosMidi, positions: list[int]) -> list[tuple[Fraction, Fraction, int]]:
    """The runner's notes at *positions*, sounding over each note's strike."""
    return [(o, v, sounding(pos=p, pm=pm, slot=r.slots[r.strike(i)]))
            for i, ((o, v), p) in enumerate(zip(r.notes, positions))]


def _best(r: BeatRequest, *, pm: PosMidi, idx: list[int], j: int, q: int, done: list[int],
          why: list[str]) -> tuple[int, int, int, list[int]] | None:
    """The cheapest segment from head *j* on position *q* that passes the hard checks (own cost and warnings, rank, next
    head, path), None where none does; the refusals' reasons appended to *why*."""
    a, b = idx[j], idx[j + 1]
    best: tuple[int, int, int, list[int]] | None = None
    for rank, (own, nxt, path) in enumerate(_segments(r, pm=pm, a=a, b=b, q=q, back=done[idx[j - 1]] if j else None)):
        ahead: list[int] = done + path + ([nxt] if b < len(r.notes) else [])
        warn = support_cost({**r.support, r.part: _line(r, pm=pm, positions=ahead)}, body=r.body, metre=r.metre,
                            since=r.notes[a][0], against=r.part, why=why)
        if warn is not None and (best is None or (own + warn, rank) < best[:2]):
            best = (own + warn, rank, nxt, path)
    return best


def _dead(r: BeatRequest, *, j: int, q: object, why: list[str], idx: list[int]) -> str:
    """The refusal of a head no segment leaves."""
    return (f"support {r.plan.draw.witness}: the runner has no segment at head {j + 1} of {len(idx) - 1} from "
            f"{q} against parts {sorted(r.support)}; refused {({w: why.count(w) for w in sorted(set(why))})}. A "
            f"plausibility fact the plan lacks (plan_execute.md S7.2): find it, never search past it")
