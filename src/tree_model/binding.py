"""Resolve material and context references and bind their finite relations."""
from dataclasses import dataclass, replace
from fractions import Fraction as F
from typing import Iterator, Mapping

from .kernels import Kernels
from .loader import ResourceStore, freeze, mapping
from .tree_values import TreeError, require
from .quantities import quantity
from .tree_dependency import producer_order
from .tree_frame import Frame, resolve
from .tree_schedule_schema import PORTS

@dataclass(frozen=True)
class ReferenceResolver:
    frames: tuple[Frame, ...]
    env: Mapping
    bar: F
    resources: ResourceStore
    kinds: Mapping

    def target(self, origin: Frame, ref: Mapping) -> Frame:
        node = self.direct(origin, ref)
        port = ref["port"]
        require(port in ("start", "end", "span") or port in PORTS.get(node.op, ())
                or node.op == "choose" and port in node.args,
                origin.address, f"{node.address} has no port {port!r}")
        is_material = port == "material" or node.output_types.get(port) == "Motif"
        if is_material and not self.internal_export(origin, node):
            producer = self.material_origin(node, port)
            require(origin.start > producer.start, origin.address,
                    f"material must start after {producer.address}", "infeasible")
        return node

    def direct(self, origin: Frame, ref: Mapping) -> Frame:
        mapping(ref, "node port index", origin.address)
        return resolve(self.frames, origin, {key: ref[key] for key in ("node", "index")})

    def internal_export(self, origin: Frame, producer: Frame) -> bool:
        return origin.op == "choose" and origin.address in dict(producer.scopes)

    def material_origin(self, node: Frame, port: str) -> Frame:
        while node.op == "choose":
            expression = node.args[port]
            ref = expression["ref"]
            node = self.direct(node, ref)
            port = ref["port"]
        return node

    def read(self, value: object, origin: Frame, bound: Mapping) -> object:
        if isinstance(value, tuple):
            return tuple(self.read(item, origin, bound) for item in value)
        if not isinstance(value, Mapping):
            return value
        kind = set(value)
        if kind == {"ref"}:
            ref = value["ref"]
            target = self.target(origin, ref)
            port = ref["port"]
            time = {"start": target.start, "end": target.end, "span": target.end - target.start}
            return time[port] if port in time else bound[target.address].ports[port]
        if kind == {"resource"}:
            name = value["resource"]
            require(name in self.resources.data, origin.address, f"unknown resource {name}")
            return self.resources.data[name]
        if len(kind) == 1 and next(iter(kind)) in ("var", "bars", "add", "sub", "mul"):
            _, result = quantity(value, self.env, self.kinds, self.bar, origin.address,
                                 lookup=lambda ref: self.read({"ref": ref}, origin, bound))
            return result
        return {key: self.read(item, origin, bound) for key, item in value.items()}

    def ordered(self) -> tuple[Frame, ...]:
        return producer_order(self.frames, self.target)


def musical(order: tuple[Frame, ...], resolver: ReferenceResolver, kernels: Kernels,
            index: int = 0, bound: dict | None = None) -> Iterator[dict]:
    selected = {} if bound is None else bound
    if index == len(order):
        yield selected
        return
    frame = order[index]
    try:  # lawcheck: L001 A failed musical relation prunes this finite alternative.
        args = resolver.read(frame.args, frame, selected)
        for result in kernels.bind(frame, args):
            yield from musical(order, resolver, kernels, index + 1, selected | {frame.address: replace(result, arguments=freeze(args))})
    except TreeError as error:
        if error.kind != "infeasible":
            raise
