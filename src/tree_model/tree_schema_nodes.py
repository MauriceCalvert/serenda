"""Collect the authored IDs, input obligations, and lexical scopes."""
from dataclasses import dataclass, field
from typing import Mapping

from .tree_values import require

PORT_TYPES = {
    "walk": {"harmony": "Harmony"},
    "trajectory": {"attacks": "RhythmPlan"},
    "make_figure": {"material": "Motif", "statement": "Statement"},
    "carry_figure": {"material": "Motif", "statement": "Statement"},
    "state": {"material": "Motif", "statement": "Statement"},
    "chordal": {"support": "Harmony", "attacks": "RhythmPlan"},
    "hold": {"held": "Continuation"},
    "cadence": {"close": "CadencePlan"},
}
ARG_TYPES = {
    "walk": {"rules": "harmonic_rules"},
    "trajectory": {"rules": "trajectory_rules", "harmony": "Harmony"},
    "make_figure": {"rules": "motif_rules", "harmony": "Harmony"},
    "carry_figure": {"source": "Motif", "harmony": "Harmony"},
    "state": {"source": "Motif", "harmony": "Harmony"},
    "chordal": {"rule": "role_rules", "harmony": "Harmony"},
    "hold": {"harmony": "Harmony"},
    "cadence": {"rules": "cadence_rules", "tail_harmony": "Harmony"},
}
TIME_PORTS = {"start": "time", "end": "time", "span": "time"}


@dataclass(frozen=True)
class AuthoredNode:
    address: str
    scopes: tuple[tuple[str, str], ...]
    repeats: tuple[str, ...]
    ports: Mapping


@dataclass(frozen=True)
class Input:
    owner: str
    scope: AuthoredNode
    expr: object
    expected: str = ""


@dataclass(frozen=True)
class AuthoredTree:
    nodes: dict[str, AuthoredNode] = field(default_factory=dict)
    inputs: list[Input] = field(default_factory=list)

    def sections(self, variant: Mapping, name: str) -> None:
        for section in variant["sections"]:
            section_id = section["id"]
            section_path = f"{name}/{section_id}"
            self.nodes[section_id] = AuthoredNode(section_path, (), (), TIME_PORTS)
            for phase in section["phases"]:
                phase_id = phase["id"]
                phase_path = f"{section_path}/{phase_id}"
                self.nodes[phase_id] = AuthoredNode(phase_path, (), (), TIME_PORTS)
                self.visit(phase["schedule"], phase_path, (), ())

    def visit(self, node: Mapping, path: str, repeats: tuple[str, ...], scopes: tuple) -> None:
        ident = node["id"]
        op = next(key for key in node if key != "id")
        spec = node[op]
        address = f"{path}/{ident}"
        ports = spec["ports"] if op == "choose" else PORT_TYPES.get(spec["op"], {}) if op == "device" else {}
        require(not set(ports) & TIME_PORTS.keys(), address, "reserved timing port cannot be redeclared")
        source = AuthoredNode(address, scopes, repeats, dict(ports) | TIME_PORTS)
        self.nodes[ident] = source
        self.children(ident, source, op, spec, address, repeats, scopes)
        if op in ("par", "device", "rest"):
            self.inputs.append(Input(ident, source, spec["span"]))

    def children(self, ident: str, source: AuthoredNode, op: str, spec: object, address: str,
                 repeats: tuple[str, ...], scopes: tuple) -> None:
        collector = {
            "device": self.device,
            "seq": self.sequence,
            "par": self.parallel,
            "repeat": self.repeat,
            "choose": self.choose,
        }.get(op)
        if collector is not None:
            collector(ident, source, spec, address, repeats, scopes)

    def device(self, ident: str, source: AuthoredNode, spec: Mapping, address: str,
               repeats: tuple[str, ...], scopes: tuple) -> None:
        for key, value in spec["args"].items():
            expected = ARG_TYPES.get(spec["op"], {}).get(key, "")
            self.inputs.append(Input(ident, source, value, expected))

    def sequence(self, ident: str, source: AuthoredNode, spec: tuple, address: str,
                 repeats: tuple[str, ...], scopes: tuple) -> None:
        for child in spec:
            self.visit(child, address, repeats, scopes)

    def parallel(self, ident: str, source: AuthoredNode, spec: Mapping, address: str,
                 repeats: tuple[str, ...], scopes: tuple) -> None:
        for branch in spec["branches"]:
            self.inputs.append(Input(ident, source, branch["at"]))
            self.visit(branch["node"], address, repeats, scopes)

    def repeat(self, ident: str, source: AuthoredNode, spec: Mapping, address: str,
               repeats: tuple[str, ...], scopes: tuple) -> None:
        self.inputs.append(Input(ident, source, spec["count"]))
        self.visit(spec["node"], address, (*repeats, ident), scopes)

    def choose(self, ident: str, source: AuthoredNode, spec: Mapping, address: str,
               repeats: tuple[str, ...], scopes: tuple) -> None:
        for option in spec["options"]:
            inside = AuthoredNode(address, (*scopes, (ident, option["id"])), repeats, spec["ports"])
            for port, expr in option["export"].items():
                self.inputs.append(Input(ident, inside, expr, spec["ports"][port]))
            self.visit(option["node"], f"{address}/{option['id']}", repeats, inside.scopes)
