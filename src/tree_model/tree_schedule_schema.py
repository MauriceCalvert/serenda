"""Validate the shape of each authored schedule expression."""
from typing import Mapping

from .loader import mapping, named, positive
from .tree_values import require

PORTS = {
    "walk": ("harmony",), "make_figure": ("material", "statement"),
    "carry_figure": ("material", "statement"), "state": ("material", "statement"),
    "chordal": ("support", "attacks"), "hold": ("held",), "cadence": ("close",),
    "rest": (), "trajectory": ("attacks",),
}
OPS = {
    "walk": "rules from via to entry exit",
    "trajectory": "rules profile role harmony",
    "make_figure": "rules style harmony role register",
    "carry_figure": "source projection harmony role anchor",
    "state": "source transform role anchor harmony",
    "chordal": "harmony roles rule",
    "hold": "harmony role anchor",
    "cadence": "rules tail_harmony target roles",
}

def validate_node(node: Mapping, ids: set[str], roles: set[str], where: str) -> None:
    require(isinstance(node, Mapping) and len(node) == 2 and "id" in node, where, "invalid node")
    ident = node["id"]
    named(ident, where)
    require(ident not in ids, where, f"duplicate node ID {ident}")
    ids.add(ident)
    op = next(key for key in node if key != "id")
    spec = node[op]
    where = f"{where}/{ident}"
    fields = {"par": "span voices branches", "repeat": "count node", "choose": "ports options",
              "device": "op span voices args", "rest": "span voices"}
    require(op == "seq" or op in fields, where, f"unknown schedule operator {op}")
    if op != "seq":
        mapping(spec, fields[op], where)
    if op in ("par", "device", "rest"):
        require(len(set(spec["voices"])) == len(spec["voices"]) and set(spec["voices"]) <= roles,
                where, "invalid role list")
    if op == "device":
        require(spec["op"] in OPS, where, f"unknown device {spec['op']}")
        mapping(spec["args"], OPS[spec["op"]], where)
    validate_children(spec, op, ids, roles, where)


def validate_children(spec: object, op: str, ids: set[str], roles: set[str], where: str) -> None:
    if op == "seq":
        require(spec, where, "empty sequence")
        for child in spec:
            validate_node(child, ids, roles, where)
    if op == "par":
        require(spec["branches"], where, "empty parallel branches")
        for branch in spec["branches"]:
            mapping(branch, "at node", where)
            validate_node(branch["node"], ids, roles, where)
    if op == "repeat":
        validate_node(spec["node"], ids, roles, where)
    if op == "choose":
        require(spec["options"], where, "empty choice")
        for option in spec["options"]:
            mapping(option, "id weight node export", where)
            named(option["id"], where)
            positive(option["weight"], where)
            require(option["id"] not in ids, where, "duplicate option ID")
            ids.add(option["id"])
            require(set(option["export"]) == set(spec["ports"]), where, "choice export mismatch")
            validate_node(option["node"], ids, roles, where)
