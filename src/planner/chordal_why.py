"""WHY a chordal body's half bar holds its chord (docs/Tier3_Design/toccata.md S6n.4): the trace's reading of each
fallback, on the request before any hold.

For the top, its candidate heads filter by filter (the chord tones near its home, the line in range, no wrong note, a
last note that can resolve: `planner.chordal_options.options`); then the head sets, and those the held-key rule keeps
(S6l.14). Since the executor (plan_execute.md S7.2) a half bar holds only where no set plays its cell alone.
"""
from __future__ import annotations

from planner.chordal_figure import resolvable, unresolved
from planner.chordal_heads import NEAR, TOP, ChordalRequest
from planner.chordal_suspend import head_sets

_PITCH_CLASSES: int = 12


def why_held(r: ChordalRequest, *, k: int) -> str:
    """Strike *k*'s reading (module docstring), one line."""
    slot, home = r.slots[k], r.home(k=k, i=TOP)
    tones = [p for p in range(int(home) - NEAR, int(home) + NEAR + 1)
             if p % _PITCH_CLASSES in slot.chord_pcs]  # lawcheck: L028 pc
    lines = [(h, r.top_line(k=k, head=h)[0]) for h in tones]
    ranged = [(h, ns) for h, ns in lines if all(r.top_range[0] <= p <= r.top_range[1] for _o, _d, p in ns)]
    right = [(h, ns) for h, ns in ranged if not unresolved(notes=ns, head=h, slot=slot)]
    ends = [h for h, ns in right if resolvable(last=ns[-1][2], slot=slot, after=r.after(k))]
    sets, playable = (len(head_sets(r, k=k, held_from=(), keys=keys)) for keys in (False, True))
    return (f"strike {k + 1} ({r.roles[k].kind}) top: tones {len(tones)} > in range {len(ranged)} > no wrong note "
            f"{len(right)} > resolvable {len(ends)}; sets {sets}, playable {playable}")

