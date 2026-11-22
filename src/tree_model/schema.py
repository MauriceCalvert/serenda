"""Validate references and operator ports in every authored branch."""
from typing import Iterator, Mapping

from .tree_dependency import references
from .loader import ResourceStore, mapping
from .tree_schema_nodes import AuthoredNode, AuthoredTree, TIME_PORTS
from .tree_values import require


def inspect_variant(variant: Mapping, name: str, resources: ResourceStore) -> None:
    root = AuthoredNode(name, (), (), TIME_PORTS)
    tree = AuthoredTree({name: root})
    tree.sections(variant, name)
    validate_predicates(variant, name, tree.nodes, root)
    acyclic(check_input_types(tree.nodes, tree.inputs, resources), tree.nodes)


def check_input_types(nodes: Mapping, inputs: list, resources: ResourceStore) -> dict[str, set[str]]:
    graph: dict[str, set[str]] = {ident: set() for ident in nodes}
    for item in inputs:
        for ref in references(item.expr):
            target = find_ref(nodes, item.scope, ref, port=True)
            if ref["port"] not in TIME_PORTS:
                graph[item.owner].add(ref["node"])
            if item.expected:
                require(target.ports[ref["port"]] == item.expected, item.scope.address,
                        f"{target.address}/{ref['port']} must supply {item.expected}")
        for ref in resource_refs(item.expr):
            require(ref in resources.data, item.scope.address, f"unknown resource {ref}")
            if item.expected:
                require(resources.data[ref]["kind"] == item.expected, item.scope.address,
                        f"resource {ref} must be {item.expected}")
        if item.expected:
            require(isinstance(item.expr, Mapping) and set(item.expr) in ({"ref"}, {"resource"}),
                    item.scope.address, f"{item.expected} requires a typed reference")
    return graph


def validate_predicates(variant: Mapping, name: str, nodes: Mapping, root: AuthoredNode) -> None:
    for constraint in variant["constraints"]:
        require(isinstance(constraint, Mapping) and len(constraint) == 1, name, "invalid predicate")
        op, pair = next(iter(constraint.items()))
        require(isinstance(pair, tuple) and len(pair) == 2, name, "predicate needs two operands")
        require(op in ("eq", "le", "before", "overlaps", "same_anchor", "continue"), name, f"unknown predicate {op}")
        for operand in pair:
            if op in ("eq", "le"):
                for ref in references(operand):
                    find_ref(nodes, root, ref, port=True)
            else:
                find_ref(nodes, root, operand, port=False)


def find_ref(nodes: Mapping, owner: AuthoredNode, ref: Mapping, *, port: bool) -> AuthoredNode:
    mapping(ref, "node port index" if port else "node index", owner.address)
    require(ref["node"] in nodes, owner.address, f"unknown producer {ref['node']}")
    target = nodes[ref["node"]]
    require(dict(target.scopes).items() <= dict(owner.scopes).items(), owner.address,
            f"producer {target.address} is inside a closed option")
    dimensions = len(set(target.repeats) - set(owner.repeats))
    indic = ref["index"]
    require(isinstance(indic, tuple) and len(indic) == dimensions
            and all(value == "last" or type(value) is int and value >= 0 for value in indic),
            owner.address, f"invalid repeat indices for {target.address}")
    require(not port or ref["port"] in target.ports, owner.address,
            f"unknown output port at {target.address}")
    return target


def resource_refs(value: object) -> Iterator[str]:
    if isinstance(value, Mapping):
        if set(value) == {"resource"}:
            yield value["resource"]
        else:
            for child in value.values():
                yield from resource_refs(child)
    elif isinstance(value, tuple):
        for child in value:
            yield from resource_refs(child)


def acyclic(graph: Mapping, nodes: Mapping) -> None:
    done: set[str] = set()
    pending: list[str] = []

    def visit(key: str) -> None:
        if key in done:
            return
        require(key not in pending, nodes[key].address, f"reference cycle {' -> '.join((*pending, key))}")
        pending.append(key)
        for target in sorted(graph[key]):
            visit(target)
        pending.pop()
        done.add(key)

    for key in sorted(graph):
        visit(key)
