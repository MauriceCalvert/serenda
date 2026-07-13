"""The Prelude-line tree: resolve + type-check + the regression anchor (build step 7).

Every leaf resolves to one GroundGrammar and type-checks to Accept. The
ThroughComposed sentence reproduces the shipped _phase_spans arch structurally
(doc SS10): STATE -> SPIN -> SWAP -> GATHER(dominant) -> GATHER(tonic) -> CLOSE, all
spinning one referent -- the byte-anchor comes once the verb bodies land (step 9).
Operator rulings appear as algebra: the mandatory SWAP; no interior cadence; the
recap's lock via TRANSIT(retransition).
"""
from baroque_grammar.flatten import flatten
from baroque_grammar.prelude_ids import (
    HEAD, RB_MAJOR, RB_MINOR, TC_MAJOR, TC_MINOR,
)
from baroque_grammar.prelude_tree import registry
from baroque_grammar.resolve import resolve
from baroque_grammar.sentence_tree import all_ids, find
from baroque_grammar.sigma_state import Region
from baroque_grammar.verb_name import Verb

_LEAVES = (TC_MAJOR, TC_MINOR, RB_MAJOR, RB_MINOR)


def _verbs(*, leaf: str) -> list:
    gg = resolve(registry=registry(), leaf_id=leaf)
    return [s.view.verb for s in flatten(node=leaf, phases=gg.sentence)]


def check_every_leaf_resolves_and_typechecks():
    """All four Prelude leaves resolve to an instantiable, accepting GroundGrammar."""
    reg = registry()
    for leaf in _LEAVES:
        gg = resolve(registry=reg, leaf_id=leaf)
        assert gg.instantiable is True, leaf
        assert gg.sigma_end.terminal_owed is False, leaf
        assert gg.sigma_end.pedal is False, leaf


def check_through_composed_reproduces_shipped_arch():
    """The resolved ThroughComposed verb-arch equals the shipped _phase_spans:
    STATE, SPIN, SWAP, GATHER(dom), GATHER(tonic), CLOSE -- the regression anchor."""
    gg = resolve(registry=registry(), leaf_id=TC_MAJOR)
    steps = flatten(node=TC_MAJOR, phases=gg.sentence)
    assert [s.view.verb for s in steps] == [
        Verb.STATE, Verb.SPIN, Verb.SWAP, Verb.GATHER, Verb.GATHER, Verb.CLOSE]
    gathers = [s.view.target_region for s in steps if s.view.verb is Verb.GATHER]
    assert gathers == [Region.dominant_of_home, Region.home]  # dominant pedal then tonic
    material = [s.view.referent for s in steps if s.view.referent is not None]
    assert set(material) == {HEAD}  # one invariant cell spins the whole arch


def check_prelude_mandatory_swap_present():
    """Carrier-swap is non-negotiable: every Prelude leaf carries a SWAP phase (SS2.8)."""
    for leaf in _LEAVES:
        assert Verb.SWAP in _verbs(leaf=leaf), leaf


def check_through_composed_forbids_interior_cadence():
    """The 'no interior cadences' ruling as algebra: cadence_inventory meets to the
    terminal-home flag only, and the sentence has no interior CLOSE (D017)."""
    gg = resolve(registry=registry(), leaf_id=TC_MAJOR)
    assert gg.constraints.get(dimension="cadence_inventory") == frozenset({"terminal_home"})
    steps = flatten(node=TC_MAJOR, phases=gg.sentence)
    interiors = [s for s in steps if s.view.verb is Verb.CLOSE and s.view.finality == "interior"]
    assert interiors == []


def check_rounded_binary_recap_follows_retransition():
    """RoundedBinary type-checks BECAUSE the recap's dominant_locked came from a
    TRANSIT(retransition) that precedes it in the sentence (doc SS5)."""
    gg = resolve(registry=registry(), leaf_id=RB_MINOR)
    ids = all_ids(phases=gg.sentence)
    assert ids.index("retrans") < ids.index("reprise")
    assert find(phases=gg.sentence, target="retrans").verb is Verb.TRANSIT
    assert find(phases=gg.sentence, target="reprise").get(key="recap") is True


def check_minor_leaf_narrows_mode_traits_and_picardy():
    """+Minor meets mode to {minor}, adds the minor-third trait, and allows Picardy."""
    gg = resolve(registry=registry(), leaf_id=TC_MINOR)
    assert gg.constraints.get(dimension="mode") == frozenset({"minor"})
    assert "minor_third" in gg.constraints.get(dimension="cell_traits")
    assert find(phases=gg.sentence, target="fin").get(key="picardy") == "allowed"


def check_major_leaf_narrows_mode_only():
    """+Major meets mode to {major} and keeps the base spinnable/swap traits."""
    gg = resolve(registry=registry(), leaf_id=TC_MAJOR)
    assert gg.constraints.get(dimension="mode") == frozenset({"major"})
    traits = gg.constraints.get(dimension="cell_traits")
    assert "spinnable" in traits and "swap_complementary" in traits
