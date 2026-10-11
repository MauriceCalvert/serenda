"""The PLAN of a struck support's inner parts (docs/Tier3_Design/plan_execute.md S4.1, S7.2): before any head set is
chosen, each strike's PLAUSIBLE sets, read backward from the span's last strike -- exact, no rendering, no checker
(S6 decision 1). The executor (`planner.support_inner_search.plan_inner`) chooses among them only.

A set at strike k is plausible where
- the HANDS hold it as struck: the bass, the heads and the runner's reserve above the alto (`support_reserve.reserve`,
  S6f.1) -- the 24-seed measurement found seven supports dead where every set the walk could reach failed the hands;
- and, but at the span's last strike, the WALKING part's walk from it (`support_inner.walk`, the consonant skip
  allowed: S4h) ARRIVES at the walking head of some plausible set at strike k+1, every note of the walk held by the
  hands with the holding parts, the bass and the reserve (Em/1023: fifteen sets the walk reached on paper and none it
  could walk).
"""
from __future__ import annotations

from planner.support_inner import ABOVE_ALL, InnerRequest, head_sets, walk
from planner.support_reserve import reserve
from playability.playability_body_reach import body_can_hold

Heads = tuple[int, ...]


def plausible(r: InnerRequest) -> list[frozenset[Heads]]:
    """Each strike's plausible head sets (module docstring); refused, naming the strike, where one has none."""
    walker: int = len(r.parts) - 1
    out: list[frozenset[Heads]] = [frozenset()] * len(r.strikes)
    for k in reversed(range(len(r.strikes))):
        ahead: frozenset[int] = frozenset(h[walker] for h in out[k + 1]) if k + 1 < len(r.strikes) else frozenset()
        out[k] = frozenset(h for h in head_sets(r, k=k) if _holds(r, k=k, h=h, walking=h[walker])
                           and (k + 1 == len(r.strikes) or any(_arrives(r, k=k, h=h, nxt=w) for w in ahead)))
        assert out[k], (
            f"support {r.witness}: no inner parts {r.parts} around homes {r.homes} can be held at strike {k + 1} of "
            f"{len(r.strikes)} over bass {r.strikes[k].bass} with the runner's reserve, walking on to a set held after "
            f"it ({len(head_sets(r, k=k))} head sets)")
    return out


def _holds(r: InnerRequest, *, k: int, h: Heads, walking: int) -> bool:
    """Whether the hands hold set *h* at strike *k* with its walking part on *walking*: the bass, the heads, the reserve."""
    room: list[int] = [m for _o, _d, m in reserve(r, [h] * (k + 1))[k:k + 1]]
    return body_can_hold(tuple(sorted((r.strikes[k].bass,) + h[:-1] + (walking,) + tuple(room))), r.body.reach)


def _arrives(r: InnerRequest, *, k: int, h: Heads, nxt: int) -> bool:
    """Whether the walking part walks from *h*'s head at strike *k* into *nxt*, every note held (module docstring)."""
    walker: int = len(r.parts) - 1
    found = walk(r, k=k, head=h[walker], nxt=nxt, below=r.strikes[k].bass,
                 above=h[walker - 1] if walker else ABOVE_ALL, before=(), skip=True)
    return found is not None and all(_holds(r, k=k, h=h, walking=m) for _o, _d, m in found[0])


def continues(r: InnerRequest, *, k: int, h: Heads, before: tuple[int, ...], plan: list[frozenset[Heads]]) -> bool:
    """Whether the walking part, having walked *before* into *h* at strike *k*, walks on from it into some plausible set
    at strike k+1 without restating *before* (a literal repeat, `support_inner.walk`): read when *h* is chosen, the walk
    into it then known (Em/1023: nine sets the plan's walk reached, each only by restating the slot before)."""
    if k + 1 == len(r.strikes):
        return True
    walker: int = len(r.parts) - 1
    for w in frozenset(x[walker] for x in plan[k + 1]):
        found = walk(r, k=k, head=h[walker], nxt=w, below=r.strikes[k].bass,
                     above=h[walker - 1] if walker else ABOVE_ALL, before=before, skip=True)
        if found is not None and all(_holds(r, k=k, h=h, walking=m) for _o, _d, m in found[0]):
            return True
    return False
