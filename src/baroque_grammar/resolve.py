"""RESOLVE -- fold an ancestor chain + mixins into one GroundGrammar (doc SS2.7, SS6 stage 1).

Pure and seed-free. The constraint meet is order-independent (confluent); the
default cascade is rank-pinned; the sentence fold is linear along the single spine
under the preservation invariant, checked node-by-node. The folded sentence is
flattened + type-checked to Accept before RESOLVE returns -- a chain yields either
exactly one GroundGrammar or a located hard error (no fallback).
"""
from baroque_grammar.constraint_fold import fold_constraints
from baroque_grammar.constraint_map import ConstraintMap
from baroque_grammar.default_cascade import cascade_defaults
from baroque_grammar.flatten import flatten
from baroque_grammar.grammar_node import GrammarNode
from baroque_grammar.ground_grammar import GroundGrammar
from baroque_grammar.node_registry import ancestor_chain, collect_mixins
from baroque_grammar.phase import Phase
from baroque_grammar.sentence_patch import apply_patches
from baroque_grammar.sentence_preserve import assert_preservation, assert_spine_only
from baroque_grammar.sigma_check import type_check

_DEFAULT_VOICES = 2


def _fold_constraints(*, chain: list, mixins: list) -> ConstraintMap:
    layers = [(n.id, n.constraint_map()) for n in chain]
    layers += [(m.id, m.constraint_map()) for m in mixins]
    return fold_constraints(layers=layers)


def _fold_sentence(*, chain: list[GrammarNode]) -> tuple[Phase, ...]:
    sentence: tuple[Phase, ...] = chain[0].base_sentence
    for node in chain[1:]:
        assert_spine_only(node=node.id, is_mixin=False, patch_count=len(node.patches))
        child = apply_patches(phases=sentence, patches=node.patches, node=node.id)
        assert_preservation(node=node.id, ancestor_phases=sentence, child_phases=child)
        sentence = child
    return sentence


def _voice_count(*, constraints: ConstraintMap) -> int:
    band = constraints.get(dimension="voices")
    return band[1] if band is not None else _DEFAULT_VOICES


def resolve(*, registry: dict, leaf_id: str) -> GroundGrammar:
    """Fold the chain for ``leaf_id`` into one GroundGrammar (or a located error)."""
    chain = ancestor_chain(registry=registry, leaf_id=leaf_id)
    mixins = collect_mixins(registry=registry, chain=chain)
    for mixin in mixins:
        assert_spine_only(node=mixin.id, is_mixin=True, patch_count=len(mixin.patches))
    constraints = _fold_constraints(chain=chain, mixins=mixins)
    sentence = _fold_sentence(chain=chain)
    steps = flatten(node=leaf_id, phases=sentence)
    sigma_end = type_check(
        node=leaf_id, steps=steps, voices=_voice_count(constraints=constraints),
        panel_ceiling=constraints.get(dimension="panel_ceiling"))
    return GroundGrammar(
        node_id=leaf_id, constraints=constraints, sentence=sentence,
        defaults=cascade_defaults(chain=chain, mixins=mixins),
        seed_surface=chain[-1].seed_surface, sigma_end=sigma_end,
        instantiable=chain[-1].is_instantiable())
