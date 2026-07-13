"""Falsifiable fixtures for the constraint lattices + meet fold (doc SS2.2, build step 2).

Each lattice KIND ships a WIDENING fixture that MUST raise naming the node and
dimension (E007: a validator that never rejects proves nothing), an EMPTY-meet
fixture (two constraints contradicting), a positive-narrow fixture, and an
order-independence (confluence) fixture.
"""
import pytest

from baroque_grammar.constraint_fold import fold_constraints
from baroque_grammar.lattice_refines import TonalPlanRef

_FINE = TonalPlanRef(id="fine", refines=frozenset({"fine", "coarse"}))
_COARSE = TonalPlanRef(id="coarse", refines=frozenset({"coarse"}))
_OTHER = TonalPlanRef(id="other", refines=frozenset({"other"}))


def _fold(*layers: tuple[str, dict]):
    return fold_constraints(layers=list(layers))


# --- WIDENING rejects, one per lattice kind (must name node + dimension) --------

def check_set_widening_rejected():
    """SET: a child re-admitting a mode its parent dropped is a located error."""
    with pytest.raises(AssertionError, match=r"node=child dim=mode"):
        _fold(("root", {"mode": frozenset({"major"})}),
              ("child", {"mode": frozenset({"major", "minor"})}))


def check_interval_widening_rejected():
    """INTERVAL: a child widening the voice band beyond its parent is rejected."""
    with pytest.raises(AssertionError, match=r"node=child dim=voices"):
        _fold(("root", {"voices": (2, 3)}), ("child", {"voices": (2, 5)}))


def check_min_widening_rejected():
    """MIN: a child RAISING panel_ceiling above its parent is rejected."""
    with pytest.raises(AssertionError, match=r"node=child dim=panel_ceiling"):
        _fold(("root", {"panel_ceiling": 1}), ("child", {"panel_ceiling": 3}))


def check_conjunction_deltas_union_and_commute():
    """CONJUNCTION: independent cell_traits deltas UNION and commute. Narrow-only is
    STRUCTURAL -- there is no remove op, so widening (clause removal) is
    unrepresentable; the reject is the empty POOL at pool build, not the fold."""
    ab = _fold(("root", {"cell_traits": frozenset({"spinnable"})}),
               ("mode", {"cell_traits": frozenset({"minor_third"})}),
               ("char", {"cell_traits": frozenset({"bach_idiom"})}))
    ba = _fold(("root", {"cell_traits": frozenset({"spinnable"})}),
               ("char", {"cell_traits": frozenset({"bach_idiom"})}),
               ("mode", {"cell_traits": frozenset({"minor_third"})}))
    assert ab.get(dimension="cell_traits") == frozenset(
        {"spinnable", "minor_third", "bach_idiom"})
    assert ab == ba


def check_refines_widening_rejected():
    """REFINES: a child tonal_plan COARSER than its parent is rejected."""
    with pytest.raises(AssertionError, match=r"node=child dim=tonal_plan"):
        _fold(("root", {"tonal_plan": _FINE}), ("child", {"tonal_plan": _COARSE}))


def check_refines_incomparable_rejected():
    """REFINES: two incomparable templates have no meet -- a hard error."""
    with pytest.raises(AssertionError, match=r"INCOMPARABLE"):
        _fold(("root", {"tonal_plan": _COARSE}), ("child", {"tonal_plan": _OTHER}))


# --- EMPTY-meet reject (contradiction, not widening) ----------------------------

def check_empty_meet_rejected():
    """Two legal narrowings whose intersection is empty is a located contradiction."""
    with pytest.raises(AssertionError, match=r"node=minor_mix dim=mode.*EMPTY"):
        _fold(("root", {"mode": frozenset({"major", "minor"})}),
              ("major_mix", {"mode": frozenset({"major"})}),
              ("minor_mix", {"mode": frozenset({"minor"})}))


def check_default_in_constraint_layer_rejected():
    """A DEFAULT dimension smuggled into a constraint layer is a modelling error."""
    with pytest.raises(AssertionError, match=r"schema classes it DEFAULT"):
        _fold(("root", {"tempo": 120}))


# --- Positive narrow + confluence ----------------------------------------------

def check_legal_narrow_folds():
    """A legal chain narrows every dimension and yields the expected point."""
    result = _fold(
        ("root", {"mode": frozenset({"major", "minor"}), "voices": (2, 4),
                  "panel_ceiling": None, "cell_traits": frozenset({"spinnable"})}),
        ("prelude", {"panel_ceiling": 1, "voices": (2, 3)}),
        ("minor", {"mode": frozenset({"minor"}),
                   "cell_traits": frozenset({"spinnable", "minor_third"})}),
    )
    assert result.get(dimension="mode") == frozenset({"minor"})
    assert result.get(dimension="voices") == (2, 3)
    assert result.get(dimension="panel_ceiling") == 1
    assert result.get(dimension="cell_traits") == frozenset({"spinnable", "minor_third"})


def check_fold_is_order_independent():
    """Meet is confluent: two mixin orders yield an EQUAL ConstraintMap (SS2.7)."""
    a = _fold(("root", {"mode": frozenset({"major", "minor"}), "voices": (2, 5)}),
              ("m_mode", {"mode": frozenset({"minor"})}),
              ("m_voices", {"voices": (3, 4)}))
    b = _fold(("root", {"mode": frozenset({"major", "minor"}), "voices": (2, 5)}),
              ("m_voices", {"voices": (3, 4)}),
              ("m_mode", {"mode": frozenset({"minor"})}))
    assert a == b
