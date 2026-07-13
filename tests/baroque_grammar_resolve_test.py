"""The resolution theorem -- fixtures for RESOLVE (doc SS2.7, build step 5).

A fixed set of chains each resolve to exactly ONE GroundGrammar or a located
error, order-independently: the constraint meet is confluent (mixin order does not
change the result); the default cascade is rank-pinned (character over mode); a
widening node is a located hard error.
"""
import pytest

from baroque_grammar.grammar_node import grammar_node
from baroque_grammar.phase import phase
from baroque_grammar.resolve import resolve
from baroque_grammar.sentence_patch import Bind
from baroque_grammar.sigma_state import Region
from baroque_grammar.verb_name import Verb


def _arch() -> tuple:
    return (
        phase(id="state", verb=Verb.STATE, params={"referent": "H"}),
        phase(id="spin", verb=Verb.SPIN, params={"referent": "H"}),
        phase(id="swap", verb=Verb.SWAP, params={"referent": "H"}),
        phase(id="gather", verb=Verb.GATHER, params={"target_region": Region.home}),
        phase(id="fin", verb=Verb.CLOSE,
              params={"finality": "terminal", "locus_region": Region.home}),
    )


def _registry() -> dict:
    nodes = [
        grammar_node(
            id="root", base_sentence=(phase(id="BODY", hole=True),),
            constraints={"mode": frozenset({"major", "minor"}), "voices": (2, 4),
                         "panel_ceiling": None, "cell_traits": frozenset({"spinnable"})}),
        grammar_node(
            id="prelude", extends="root",
            constraints={"panel_ceiling": 1, "voices": (2, 3)},
            patches=(Bind(target="BODY", verb=None, sub=_arch()),)),
        grammar_node(id="tc", extends="prelude", abstract=False,
                     constraints={"panel_ceiling": 0}, seed_surface=("home_key", "cell")),
        grammar_node(id="m_minor", is_mixin=True, mixin_class="mode",
                     constraints={"mode": frozenset({"minor"}),
                                  "cell_traits": frozenset({"minor_third"})},
                     defaults={"tempo": 100}),
        grammar_node(id="m_bach", is_mixin=True, mixin_class="character",
                     constraints={"cell_traits": frozenset({"bach_idiom"})},
                     defaults={"tempo": 120}),
        grammar_node(id="tc_ab", extends="prelude", abstract=False,
                     mixins=("m_minor", "m_bach")),
        grammar_node(id="tc_ba", extends="prelude", abstract=False,
                     mixins=("m_bach", "m_minor")),
        grammar_node(id="bad_wide", extends="prelude", abstract=False,
                     constraints={"panel_ceiling": 3}),
    ]
    return {n.id: n for n in nodes}


def check_resolve_yields_one_ground_grammar():
    """A chain resolves to one GroundGrammar whose sentence type-checked to Accept."""
    reg = _registry()
    gg = resolve(registry=reg, leaf_id="tc")
    assert gg.constraints.get(dimension="panel_ceiling") == 0
    assert gg.constraints.get(dimension="voices") == (2, 3)
    assert gg.instantiable is True
    assert gg.sigma_end.terminal_owed is False


def check_resolve_mixin_order_independent():
    """Mixin declaration order does not change the resolved constraints (confluence)."""
    reg = _registry()
    ab = resolve(registry=reg, leaf_id="tc_ab")
    ba = resolve(registry=reg, leaf_id="tc_ba")
    assert ab.constraints == ba.constraints
    assert ab.constraints.get(dimension="cell_traits") == frozenset(
        {"spinnable", "minor_third", "bach_idiom"})
    assert ab.constraints.get(dimension="mode") == frozenset({"minor"})


def check_resolve_default_cascade_character_wins():
    """The character mixin's tempo default overrides the mode mixin's (rank-pinned)."""
    reg = _registry()
    defaults = dict(resolve(registry=reg, leaf_id="tc_ab").defaults)
    assert defaults["tempo"] == 120


def check_resolve_widening_is_located_error():
    """A node raising an ancestor's panel_ceiling is a located hard error."""
    reg = _registry()
    with pytest.raises(AssertionError, match=r"node=bad_wide dim=panel_ceiling"):
        resolve(registry=reg, leaf_id="bad_wide")


def check_resolve_unknown_node_errors():
    """Resolving an unknown leaf names the known set."""
    reg = _registry()
    with pytest.raises(AssertionError, match=r"unknown grammar node"):
        resolve(registry=reg, leaf_id="nope")
