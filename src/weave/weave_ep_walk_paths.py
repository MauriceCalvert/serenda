# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""Pass 1's complete walks BEST-FIRST (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.14.9 Y3): A* from the
last layer of weave_ep_walk.forward -- a partial walk's priority is its first state's exact forward value plus the
suffix's value, so complete walks pop in exact objective order. The caller tests each for the path-global hard law
two contents cannot hold (weave_ep_episode.walk_lawful: no literal repeat in the foundation's line); the first
passing walk is the optimum of the lawful walks.
"""
import heapq
from collections.abc import Iterator
from functools import lru_cache

import numpy as np

from weave.weave_ep_content import Content, walking
from weave.weave_ep_layer import Layer
from weave.weave_ep_sets import Sets
from weave.weave_ep_trans import WIDTH, Vec
from weave.weave_ep_walk import States, column
from weave.weave_walk_frame import Frame


def paths(fr: Frame, sets: Sets, layers: list[tuple[Layer, States]]) -> Iterator[tuple[Vec, list[Content]]]:
    """Complete walks best-first (module docstring)."""
    if len(layers) < len(walking(fr)) or not len(layers[-1][1].content):
        return
    @lru_cache(maxsize=512)
    def predecessors(layer: int, state: int) -> tuple[tuple[int, Vec, Vec], ...]:
        lay, st = layers[layer]
        prev, pst = layers[layer - 1]
        rows, totals, codes, ok = column(fr, sets, prev, pst, lay, np.array([st.content[state]]))
        return tuple((int(rows[r]), tuple(totals[r, 0].tolist()),
                      tuple((totals[r, 0] - pst.value[rows[r]]).tolist()))
                     for r in np.nonzero(ok[:, 0] & (codes[:, 0] == st.code[state]))[0])

    heap: list = []
    last: int = len(layers) - 1
    for s, value in enumerate(layers[-1][1].value):
        heapq.heappush(heap, (tuple(value.tolist()), last, (s,), s, (0,) * WIDTH, ()))
    while heap:
        prio, j, order, s, suffix, tail = heapq.heappop(heap)
        lay, st = layers[j]
        chain = (lay.cands[int(st.content[s])],) + tail
        if j == 0:
            yield prio, list(chain)
            continue
        for previous, total, increment in predecessors(j, s):
            prio = tuple(a + b for a, b in zip(total, suffix, strict=True))
            value = tuple(a + b for a, b in zip(increment, suffix, strict=True))
            # Equal lower bounds are explored deepest first to complete a candidate before its siblings.
            heapq.heappush(heap, (prio, j - 1, (*order, previous), previous, value, chain))
