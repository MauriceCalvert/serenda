"""The grammar-tree registry + chain walkers (doc SS3 structural fields).

The registry is a plain ``dict[str, GrammarNode]`` (like the composition_model
MODELS table). ``ancestor_chain`` follows ``extends`` to the root and returns the
chain root->leaf, guarding against a cycle (a broken tree) and a runaway depth
(L011). ``collect_mixins`` gathers the chain's mixins once, in first-seen order.
"""
from baroque_grammar.grammar_node import GrammarNode

_MAX_CHAIN = 32


def get_node(*, registry: dict, node_id: str) -> GrammarNode:
    node: "GrammarNode | None" = registry.get(node_id)
    assert node is not None, (
        f"unknown grammar node {node_id!r}; known: {sorted(registry)}")
    return node


def ancestor_chain(*, registry: dict, leaf_id: str) -> list[GrammarNode]:
    """The spine root->leaf; asserts an acyclic chain terminating at the root."""
    chain: list[GrammarNode] = []
    seen: set[str] = set()
    cursor: "str | None" = leaf_id
    while cursor is not None:
        assert cursor not in seen, f"cycle in extends at node {cursor!r}"
        assert len(chain) < _MAX_CHAIN, f"extends chain deeper than {_MAX_CHAIN} at {cursor!r}"
        seen.add(cursor)
        node: GrammarNode = get_node(registry=registry, node_id=cursor)
        chain.append(node)
        cursor = node.extends
    chain.reverse()
    return chain


def collect_mixins(*, registry: dict, chain: list[GrammarNode]) -> list[GrammarNode]:
    """Every mixin declared anywhere on the chain, first-seen order, de-duplicated."""
    out: list[GrammarNode] = []
    seen: set[str] = set()
    for node in chain:
        for mixin_id in node.mixins:
            if mixin_id in seen:
                continue
            seen.add(mixin_id)
            out.append(get_node(registry=registry, node_id=mixin_id))
    return out
