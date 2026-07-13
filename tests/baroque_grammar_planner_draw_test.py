"""The cell pool + single seeded draw, over the REAL mined vocab (build step 8).

Verifies the mined-grammar crux: the Prelude leaves have non-empty pools drawn
from gestures/vocab (the "verify non-empty pools" requirement, doc SS9 step 7);
the draw is deterministic (A005) yet varies the mined cell across seeds; the
empty-pool DIAGNOSTIC fires with the culprit trait (doc SS8 decision 10); a minor
final draws Picardy; an abstract node refuses a seed.
"""
import random

import pytest

from baroque_grammar.cell_pool import build_pool
from baroque_grammar.cell_vocab_mined import mined_cells
from baroque_grammar.planner_draw import draw_plan
from baroque_grammar.prelude_ids import (
    RB_MAJOR, RB_MINOR, TC_MAJOR, TC_MINOR, THROUGH_COMPOSED,
)
from baroque_grammar.prelude_tree import registry
from baroque_grammar.resolve import resolve

_HOME_KEYS = ("C", "G", "D", "A", "E", "F")
_AWAY_POLES = ("dominant", "relative")
_LEAVES = (TC_MAJOR, TC_MINOR, RB_MAJOR, RB_MINOR)


def _cells():
    return mined_cells()


def _traits(*, leaf: str) -> frozenset:
    return resolve(registry=registry(), leaf_id=leaf).constraints.get(dimension="cell_traits")


def check_every_prelude_leaf_has_a_nonempty_pool():
    """Each Prelude leaf's resolved cell_traits selects >= 1 real mined gesture."""
    cells = _cells()
    for leaf in _LEAVES:
        pool = build_pool(cells=cells, required_traits=_traits(leaf=leaf))
        assert len(pool) >= 1, leaf


def check_minor_pool_is_within_the_major_pool():
    """The Minor pool (adds minor_third) is a non-empty subset of the Major pool."""
    cells = _cells()
    major = {c.id for c in build_pool(cells=cells, required_traits=_traits(leaf=TC_MAJOR))}
    minor = {c.id for c in build_pool(cells=cells, required_traits=_traits(leaf=TC_MINOR))}
    assert minor and minor <= major and len(minor) <= len(major)


def check_draw_is_deterministic():
    """Same (node, seed) yields a byte-identical Plan (A005)."""
    gg = resolve(registry=registry(), leaf_id=RB_MINOR)
    cells = _cells()
    p1 = draw_plan(ground=gg, cells=cells, rng=random.Random(1000), seed=1000,
                   home_keys=_HOME_KEYS, away_poles=_AWAY_POLES)
    p2 = draw_plan(ground=gg, cells=cells, rng=random.Random(1000), seed=1000,
                   home_keys=_HOME_KEYS, away_poles=_AWAY_POLES)
    assert p1 == p2
    assert p1.away_pole in _AWAY_POLES and p1.picardy is True


def check_seeds_draw_varied_cells():
    """Distinct seeds draw distinct mined cells (the mined-variety property)."""
    gg = resolve(registry=registry(), leaf_id=TC_MAJOR)
    cells = _cells()
    drawn = {draw_plan(ground=gg, cells=cells, rng=random.Random(s), seed=s,
                       home_keys=_HOME_KEYS, away_poles=_AWAY_POLES).cell.id
             for s in range(1000, 1012)}
    assert len(drawn) >= 2


def check_empty_pool_diagnostic_names_the_culprit():
    """An unsatisfiable trait yields the read-only empty-pool diagnostic (decision 10)."""
    with pytest.raises(AssertionError, match=r"cell pool EMPTY.*harpsichord_only"):
        build_pool(cells=_cells(), required_traits=frozenset({"harpsichord_only"}))


def check_major_final_takes_no_picardy():
    """Picardy is a minor-only point-narrow: a Major leaf never sets it."""
    gg = resolve(registry=registry(), leaf_id=RB_MAJOR)
    plan = draw_plan(ground=gg, cells=_cells(), rng=random.Random(1000), seed=1000,
                     home_keys=_HOME_KEYS, away_poles=_AWAY_POLES)
    assert plan.picardy is False


def check_abstract_node_refuses_a_seed():
    """Only instantiable leaves accept a seed; an abstract node is a located error."""
    gg = resolve(registry=registry(), leaf_id=THROUGH_COMPOSED)
    with pytest.raises(AssertionError, match=r"is abstract"):
        draw_plan(ground=gg, cells=_cells(), rng=random.Random(1000), seed=1000,
                  home_keys=_HOME_KEYS, away_poles=_AWAY_POLES)
