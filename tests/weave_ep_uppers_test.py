"""Pass 2 of the walk by construction (design_fortspinnung.md S8.14.3, S8.14.9): the uppers' best-first paths
(``weave_ep_upper_paths`` over ``weave_ep_uppers``' exact forward) come in the order of EXHAUSTIVE enumeration -- on the synthetic episode (``tests.weave_walk_fixture``: bars 3-4 of A minor,
a run bar then the landing), the walk the first pass chooses, every 40th node of each bar kept so every path can be
read; and a path the verify refuses is passed over for the next.
"""
from itertools import product

import numpy as np

from tests.weave_walk_fixture import walk_frame
from weave.weave_ep_pack import add
from weave.weave_ep_sets import episode_sets
from weave.weave_ep_upper_paths import paths
from weave.weave_ep_uppers import uppers
from weave.weave_ep_walk import forward
from weave.weave_ep_walk_paths import paths as walk_paths
from weave.weave_run_rank import RunMemory
from weave.weave_walk_seat import as_notes
from weave.weave_walk_step import prev_bass

_EVERY: int = 40


def _setup():
    fr = walk_frame()
    before = prev_bass(fr)
    sets = episode_sets(fr, RunMemory(), before)
    _vec, walk = next(walk_paths(fr, sets, forward(fr, sets, lambda c: 0, before, before[-1].pitch)))
    notes = as_notes(fr, [n for c in walk for n in c.lead + c.notes])
    nodes = [bb.nodes[::_EVERY] for bb in sets.bars]
    return uppers(fr, notes, nodes), nodes


def _exhaustive(up):
    out = []
    for i, j in product(range(len(up.nodes[0])), range(len(up.nodes[1]))):
        a, b = tuple(int(x) for x in up.own[0][i]), tuple(int(x) for x in up.own[1][j])
        m = up.column(1, np.array([j]))
        out.append((add(add(a, (int(m[0][i, 0]), int(m[1][i, 0]), int(m[2][i, 0]))), b), (i, j)))
    return sorted(out)


def check_the_best_first_uppers_come_in_exhaustive_order() -> None:
    up, nodes = _setup()
    want = _exhaustive(up)
    assert len(want) > 20, f"the fixture must offer paths to compare, got {len(want)}"
    got = []
    for prio, path in paths(up, lambda p: True):
        got.append(prio)
        if len(got) == 20:
            break
    assert got == [w[0] for w in want[:20]]


def check_a_refused_path_gives_way_to_the_next() -> None:
    up, _nodes = _setup()
    want = _exhaustive(up)
    first = up.nodes[0][want[0][1][0]], up.nodes[1][want[0][1][1]]
    prio, path = next(paths(up, lambda p: (p[0], p[1]) != first))
    assert prio == want[1][0] and tuple(path) != first
