"""The elaboration-monotone sentence-patch ops {bind, override, insert} (doc SS2.4).

The ONLY three ops, and there is NO remove and NO reorder -- that is what makes
"sentence refinement" checkable (the preservation invariant, sentence_preserve).
``bind`` fills a HOLE keeping its id; ``override`` merges params last-wins and can
NEVER swap the verb (the Override carries no verb field, so ``replace`` keeps it);
``insert`` splices a phase with a FRESH id (a collision is a hard error). Only
spine nodes call these -- mixins are constraint + default only (assert_spine_only).
"""
from dataclasses import dataclass, replace

from baroque_grammar.grammar_errors import located
from baroque_grammar.phase import Phase
from baroque_grammar.sentence_tree import all_ids, find, insert_relative, replace_phase
from baroque_grammar.verb_name import Verb

_DIM = "sentence"


@dataclass(frozen=True)
class Bind:
    target: str
    verb: "Verb | None" = None
    params: tuple[tuple[str, object], ...] = ()
    sub: tuple[Phase, ...] = ()
    fresh_frame: bool = False


@dataclass(frozen=True)
class Override:
    target: str
    params: tuple[tuple[str, object], ...]


@dataclass(frozen=True)
class Insert:
    anchor: str
    before: bool
    phase: Phase


def _merge_params(
    *, base: tuple[tuple[str, object], ...], over: tuple[tuple[str, object], ...],
) -> tuple[tuple[str, object], ...]:
    merged: dict = dict(base)
    merged.update(dict(over))
    return tuple(sorted(merged.items(), key=lambda kv: kv[0]))


def _apply_bind(*, phases: tuple[Phase, ...], patch: Bind, node: str) -> tuple[Phase, ...]:
    hole = find(phases=phases, target=patch.target)
    assert hole is not None, located(
        node=node, dimension=_DIM, fix=f"bind target {patch.target!r} not found")
    assert hole.hole, located(
        node=node, dimension=_DIM, fix=f"bind target {patch.target!r} is not a HOLE")
    bound = replace(
        hole, verb=patch.verb, params=patch.params or hole.params, hole=False,
        sub=patch.sub, fresh_frame=patch.fresh_frame)
    return replace_phase(phases=phases, target=patch.target, new=bound)


def _apply_override(*, phases: tuple[Phase, ...], patch: Override, node: str) -> tuple[Phase, ...]:
    target = find(phases=phases, target=patch.target)
    assert target is not None, located(
        node=node, dimension=_DIM, fix=f"override target {patch.target!r} not found")
    merged = _merge_params(base=target.params, over=patch.params)
    return replace_phase(phases=phases, target=patch.target, new=replace(target, params=merged))


def _apply_insert(*, phases: tuple[Phase, ...], patch: Insert, node: str) -> tuple[Phase, ...]:
    assert find(phases=phases, target=patch.anchor) is not None, located(
        node=node, dimension=_DIM, fix=f"insert anchor {patch.anchor!r} not found")
    assert patch.phase.id not in all_ids(phases=phases), located(
        node=node, dimension=_DIM,
        fix=f"insert id {patch.phase.id!r} COLLIDES an existing phase id")
    return insert_relative(
        phases=phases, anchor=patch.anchor, before=patch.before, new=patch.phase)


_APPLY = {Bind: _apply_bind, Override: _apply_override, Insert: _apply_insert}


def apply_patches(
    *, phases: tuple[Phase, ...], patches: "tuple", node: str,
) -> tuple[Phase, ...]:
    """Fold a node's patch batch over the sentence (bind/override/insert only)."""
    for patch in patches:
        handler = _APPLY.get(type(patch))
        assert handler is not None, f"unknown sentence patch {type(patch).__name__}"
        phases = handler(phases=phases, patch=patch, node=node)
    return phases
