# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""Pass 2's complete upper paths BEST-FIRST (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.14.3, S8.14.9 Y3):
A* from the last bar of ``weave_ep_uppers.uppers`` -- a partial path's priority is its first node's exact best prefix
plus the suffix's value -- so complete paths pop in exact objective order: the first is the forward's optimum, the
next only where the caller's verify (*accept*) refuses it. The first accepted is the optimum of the lawful uppers.
"""
import heapq
from collections.abc import Callable, Iterator

import numpy as np

from weave.weave_ep_nodes import Node
from weave.weave_ep_pack import Packed
from weave.weave_ep_uppers import Uppers


def paths(up: Uppers, accept: Callable[[list[Node]], bool]) -> Iterator[tuple[Packed, list[Node]]]:
    """Complete upper paths best-first, each the verify's (*accept*) to pass (module docstring)."""
    last: int = len(up.nodes) - 1
    heap: list = [(tuple(int(x) for x in up.fwd[last][j]), j, last, j, tuple(int(x) for x in up.own[last][j]), ())
                  for j in range(len(up.nodes[last]))]
    heapq.heapify(heap)
    tick: int = -1          # pushes count DOWN: among equal priorities the latest push pops first (depth-first), and
                            # predecessors are pushed in reverse so the first in enumeration order leads, as the forward
    while heap:
        prio, _t, u, j, suffix, tail = heapq.heappop(heap)
        chain = (up.nodes[u][j],) + tail
        if u == 0:
            if accept(list(chain)):
                yield prio, list(chain)
            continue
        m = up.column(u, np.array([j]))
        pair: np.ndarray = np.stack([m[0][:, 0], m[1][:, 0], m[2][:, 0]], axis=1) + np.array(suffix, dtype=np.int64)
        rows = list(enumerate(zip((up.fwd[u - 1] + pair).tolist(), (up.own[u - 1] + pair).tolist())))
        for i, (p_i, s_i) in reversed(rows):
            heapq.heappush(heap, (tuple(p_i), tick, u - 1, i, tuple(s_i), chain))
            tick -= 1
