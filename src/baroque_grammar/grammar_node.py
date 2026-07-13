"""GrammarNode -- a partial grammar stored as its DELTA only (doc SS3).

A node carries exactly one spine parent (``extends``), optional constraint+default
mixins, its constraint deltas (a point in the product lattice), its default
deltas, its sentence patches (spine nodes only), and -- for the root -- a
``base_sentence`` that seeds the fold. ``mixin_class`` ranks a mixin in the
default cascade (spine < mode < national < character) and is None for spine nodes.
Frozen (L022); dicts are packed to key-sorted pair tuples by the ``grammar_node``
factory so authoring stays dict-shaped.
"""
from dataclasses import dataclass

from baroque_grammar.phase import Phase

_ABSTRACT = "abstract"
_INSTANTIABLE = "instantiable"


@dataclass(frozen=True)
class GrammarNode:
    id: str
    extends: "str | None"
    mixins: tuple[str, ...]
    is_mixin: bool
    mixin_class: "str | None"
    abstractness: str
    constraints: tuple[tuple[str, object], ...]
    defaults: tuple[tuple[str, object], ...]
    patches: tuple
    base_sentence: tuple[Phase, ...]
    seed_surface: tuple[str, ...]

    def constraint_map(self) -> dict:
        return dict(self.constraints)

    def default_map(self) -> dict:
        return dict(self.defaults)

    def is_instantiable(self) -> bool:
        return self.abstractness == _INSTANTIABLE


def grammar_node(
    *, id: str, extends: "str | None" = None, mixins: tuple[str, ...] = (),
    is_mixin: bool = False, mixin_class: "str | None" = None, abstract: bool = True,
    constraints: "dict | None" = None, defaults: "dict | None" = None,
    patches: tuple = (), base_sentence: tuple[Phase, ...] = (),
    seed_surface: tuple[str, ...] = (),
) -> GrammarNode:
    """Build a GrammarNode, packing constraint/default dicts into sorted pairs."""
    return GrammarNode(
        id=id, extends=extends, mixins=tuple(mixins), is_mixin=is_mixin,
        mixin_class=mixin_class,
        abstractness=_INSTANTIABLE if not abstract else _ABSTRACT,
        constraints=tuple(sorted((constraints or {}).items(), key=lambda kv: kv[0])),
        defaults=tuple(sorted((defaults or {}).items(), key=lambda kv: kv[0])),
        patches=tuple(patches), base_sentence=tuple(base_sentence),
        seed_surface=tuple(seed_surface),
    )
