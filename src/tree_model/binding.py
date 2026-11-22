"""Resolve material and context references and bind their finite relations."""
from dataclasses import dataclass
from fractions import Fraction as F
from typing import Iterator, Mapping

from .kernels import Kernels
from .loader import ResourceStore, mapping
from .tree_values import TreeError, require
from .quantities import quantity
from .tree_frame import Frame, resolve
from .tree_schedule_schema import PORTS

def references(value: object) -> Iterator[Mapping]:
    if isinstance(value, Mapping):
        if set(value) == {"ref"}:
            yield value["ref"]
        else:
            for child in value.values():
                yield from references(child)
    elif isinstance(value, tuple):
        for child in value:
            yield from references(child)


@dataclass(frozen=True)
class ReferenceResolver:
    frames: tuple[Frame, ...]
    env: Mapping
    bar: F
    resources: ResourceStore
    kinds: Mapping

    def target(self, origin: Frame, ref: Mapping) -> Frame:
        mapping(ref, "node port index", origin.address)
        node = resolve(self.frames, origin, {key: ref[key] for key in ("node", "index")})
        port = ref["port"]
        require(port in ("start", "end", "span") or port in PORTS.get(node.op, ())
                or node.op == "choose" and port in node.args,
                origin.address, f"{node.address} has no port {port!r}")
        require(port != "material" or origin.start > node.start, origin.address,
                f"material must start after {node.address}", "infeasible")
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
        done: set[str] = set()
        visiting: set[str] = set()
        order = []
        def visit(node: Frame) -> None:
            if node.address in done:
                return
            require(node.address not in visiting, node.address, "cyclic producer dependency")
            visiting.add(node.address)
            for ref in references(node.args):
                target = self.target(node, ref)
                if ref["port"] not in ("start", "end", "span"):
                    visit(target)
            visiting.remove(node.address)
            done.add(node.address)
            order.append(node)
        priority = {"walk": 0, "cadence": 1}
        for node in sorted(self.frames, key=lambda frame: priority.get(frame.op, 2)):
            if node.op in PORTS or node.op == "choose":
                visit(node)
        return tuple(order)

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
            yield from musical(order, resolver, kernels, index + 1, selected | {frame.address: result})
    except TreeError as error:
        if error.kind != "infeasible":
            raise
