"""Order expanded material producers before their consumers."""
from typing import Callable, Iterator, Mapping

from .tree_frame import Frame
from .tree_schedule_schema import PORTS
from .tree_values import require


def references(value: object) -> Iterator[Mapping]:
    for _, ref in referenced(value):
        yield ref


def referenced(value: object, path: tuple[str, ...] = ()) -> Iterator[tuple[tuple[str, ...], Mapping]]:
    if isinstance(value, Mapping):
        if set(value) == {"ref"}:
            yield path, value["ref"]
        else:
            for key, child in value.items():
                yield from referenced(child, (*path, key))
    elif isinstance(value, tuple):
        for index, child in enumerate(value):
            yield from referenced(child, (*path, str(index)))


def producer_order(frames: tuple[Frame, ...], target: Callable[[Frame, Mapping], Frame]) -> tuple[Frame, ...]:
    done: set[str] = set()
    visiting: set[str] = set()
    order: list[Frame] = []

    def visit(node: Frame) -> None:
        if node.address in done:
            return
        require(node.address not in visiting, node.address, "cyclic producer dependency")
        visiting.add(node.address)
        for ref in references(node.args):
            producer = target(node, ref)
            if ref["port"] not in ("start", "end", "span"):
                visit(producer)
        visiting.remove(node.address)
        done.add(node.address)
        order.append(node)

    priority = {"walk": 0, "cadence": 1}
    for node in sorted(frames, key=lambda frame: priority.get(frame.op, 2)):
        if node.op in PORTS or node.op == "choose":
            visit(node)
    return tuple(order)
