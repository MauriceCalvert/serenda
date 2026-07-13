"""Falsifiable fixtures for the sentence-patch ops (doc SS2.4, build step 4).

Positive: bind fills the root BODY hole with the Prelude arch and it flattens +
type-checks; override merges params without swapping the verb; insert splices and
preservation still holds. Negative (each MUST raise): a mixin patching the
sentence; a child dropping an ancestor phase; a child reordering one; an insert id
colliding an existing id; a bind onto a non-hole.
"""
import pytest

from baroque_grammar.flatten import flatten
from baroque_grammar.phase import phase
from baroque_grammar.sentence_patch import Bind, Insert, Override, apply_patches
from baroque_grammar.sentence_preserve import assert_preservation, assert_spine_only
from baroque_grammar.sentence_tree import all_ids, find
from baroque_grammar.sigma_check import type_check
from baroque_grammar.sigma_state import Region
from baroque_grammar.verb_name import Verb


def _arch() -> tuple:
    """The Prelude family body: STATE -> SPIN -> SWAP -> GATHER -> CLOSE(terminal)."""
    return (
        phase(id="state", verb=Verb.STATE, params={"referent": "H"}),
        phase(id="spin", verb=Verb.SPIN, params={"referent": "H"}),
        phase(id="swap", verb=Verb.SWAP, params={"referent": "H"}),
        phase(id="gather", verb=Verb.GATHER, params={"target_region": Region.home}),
        phase(id="fin", verb=Verb.CLOSE,
              params={"finality": "terminal", "locus_region": Region.home}),
    )


def _root() -> tuple:
    return (phase(id="BODY", hole=True),)


def _bound() -> tuple:
    """The root BODY hole bound to the arch as a transparent group."""
    return apply_patches(
        phases=_root(), node="Prelude",
        patches=(Bind(target="BODY", verb=None, sub=_arch()),))


# --- Positive ------------------------------------------------------------------

def check_bind_fills_hole_and_flattens():
    """Binding BODY yields a group whose flattened arch type-checks (the anchor)."""
    bound = _bound()
    assert all_ids(phases=bound) == ["BODY", "state", "spin", "swap", "gather", "fin"]
    steps = flatten(node="Prelude", phases=bound)
    end = type_check(node="Prelude", steps=steps, voices=2, panel_ceiling=1)
    assert end.terminal_owed is False


def check_override_merges_without_swapping_verb():
    """override adds a param and keeps the verb (Override carries no verb field)."""
    patched = apply_patches(
        phases=_bound(), node="RoundedBinary",
        patches=(Override(target="spin", params=(("target_region", Region.away1),)),))
    spin = find(phases=patched, target="spin")
    assert spin.get(key="target_region") is Region.away1 and spin.verb is Verb.SPIN


def check_insert_splices_and_preserves():
    """Inserting a medial close after spin keeps every ancestor id in order."""
    ancestor = _bound()
    child = apply_patches(
        phases=ancestor, node="RoundedBinary",
        patches=(Insert(anchor="spin", before=False, phase=phase(
            id="medial", verb=Verb.CLOSE,
            params={"finality": "interior", "locus_region": Region.away1})),))
    assert "medial" in all_ids(phases=child)
    assert_preservation(node="RoundedBinary", ancestor_phases=ancestor, child_phases=child)


# --- Negative ------------------------------------------------------------------

def check_mixin_cannot_patch_sentence():
    """A mixin declaring any sentence patch is a located error (spine-only, SS2.4)."""
    with pytest.raises(AssertionError, match=r"MIXIN may not patch"):
        assert_spine_only(node="MinorMix", is_mixin=True, patch_count=1)


def check_child_dropping_ancestor_phase_rejected():
    """Preservation rejects a child that drops an ancestor phase."""
    ancestor = (phase(id="a"), phase(id="b"), phase(id="c"))
    child = (phase(id="a"), phase(id="c"))
    with pytest.raises(AssertionError, match=r"dropped or reordered"):
        assert_preservation(node="bad", ancestor_phases=ancestor, child_phases=child)


def check_child_reordering_ancestor_phase_rejected():
    """Preservation rejects a child that reorders ancestor phases."""
    ancestor = (phase(id="a"), phase(id="b"), phase(id="c"))
    child = (phase(id="a"), phase(id="c"), phase(id="b"))
    with pytest.raises(AssertionError, match=r"dropped or reordered"):
        assert_preservation(node="bad", ancestor_phases=ancestor, child_phases=child)


def check_insert_id_collision_rejected():
    """An insert whose new id already exists is a located hard error."""
    with pytest.raises(AssertionError, match=r"COLLIDES"):
        apply_patches(
            phases=_bound(), node="bad",
            patches=(Insert(anchor="spin", before=False, phase=phase(id="fin")),))


def check_bind_onto_non_hole_rejected():
    """Binding a phase that is not a HOLE is a located hard error."""
    with pytest.raises(AssertionError, match=r"is not a HOLE"):
        apply_patches(
            phases=_bound(), node="bad",
            patches=(Bind(target="spin", verb=Verb.STATE),))
