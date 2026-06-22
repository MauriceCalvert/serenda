"""Layer 1 (grammar) tests, including the s10 falsifiable fixture: a tree that
skips a preparation - a remote leaf with no licensing tonicization parent -
must not validate."""

from chromatic.cp_types import ChordRegion, ProductionNode
from chromatic.grammar import derive, load_grammar, validate_tree


def check_grammar_loads_and_is_well_formed() -> None:
    prods = load_grammar()
    assert len(prods) >= 10
    ids = {p.id for p in prods}
    assert {"prolong", "cadence", "tonicize_cm_flat6", "pivot_dim7_tritone"} <= ids


def check_derivation_is_deterministic_per_seed() -> None:
    a = derive(home_key="C", budget=6, seed=42)
    b = derive(home_key="C", budget=6, seed=42)
    assert a.regions == b.regions
    assert a.logprob == b.logprob


def check_derivation_yields_regions_and_self_validates() -> None:
    for seed in range(40):
        d = derive(home_key="C", budget=6, seed=seed)
        assert d.regions, f"seed {seed}: empty yield"
        assert all(r.function in {"T", "PD", "D"} for r in d.regions)
        assert validate_tree(tree=d.tree), f"seed {seed}: own derivation rejected"


def check_remote_keys_are_reached_under_some_seed() -> None:
    # The chromatic engine must actually leave home for some draws.
    seen_remote = False
    for seed in range(60):
        d = derive(home_key="C", budget=7, seed=seed)
        if any(r.key != "C" for r in d.regions):
            seen_remote = True
            break
    assert seen_remote, "no draw ever tonicized away from home"


def check_remoteness_never_exceeds_cap() -> None:
    from chromatic.constants import MAX_REMOTENESS
    for seed in range(60):
        d = derive(home_key="C", budget=8, seed=seed)
        assert all(r.remoteness <= MAX_REMOTENESS for r in d.regions)


def _cadence_tree(t_key: str) -> ProductionNode:
    # A 'cadence' node TR -> [D, T] (an identity transform) rooted in C, with
    # the T child placed in *t_key*. validate_tree recomputes the licensed key
    # from each node, so a remote t_key is an unlicensed jump.
    d = ProductionNode(
        symbol="D", key="C", production_id="d_dominant", children=(),
        region=ChordRegion(numeral="V", function="D", key="C", remoteness=0),
    )
    t = ProductionNode(
        symbol="T", key=t_key, production_id="t_tonic", children=(),
        region=ChordRegion(numeral="I", function="T", key=t_key, remoteness=0),
    )
    return ProductionNode(
        symbol="TR", key="C", production_id="cadence", children=(d, t), region=None,
    )


def check_unlicensed_key_jump_is_rejected() -> None:
    # Falsifiable fixture (s10): the T child sits in a remote key (Gb) the
    # identity cadence production does not reach from C. Must be rejected.
    assert validate_tree(tree=_cadence_tree(t_key="Gb")) is False


def check_well_formed_tree_validates() -> None:
    # The same shape with the T child correctly in C must validate (both sides
    # of the falsifiable check).
    assert validate_tree(tree=_cadence_tree(t_key="C")) is True
