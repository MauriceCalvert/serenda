"""Convert typed timing expressions into exact placement relations."""
from dataclasses import dataclass
from fractions import Fraction as F
from typing import Mapping

from .tree_dependency import references
from .loader import mapping
from .quantities import quantity
from .schedule import Expansion
from .tree_frame import Frame, resolve
from .tree_linear_time import Linear
from .tree_values import require

TIME_PORTS = ("start", "end", "span")


@dataclass(frozen=True)
class Clock:
    frames: tuple[Frame, ...]
    indices: Mapping
    expansion: Expansion

    def edge(self, frame: Frame, port: str) -> Linear:
        start, end = self.indices[frame.address]
        if port == "span":
            return Linear(F(0), {start: F(-1), end: F(1)})
        return Linear(F(0), {start if port == "start" else end: F(1)})

    def port(self, ref: Mapping, origin: Frame) -> Linear:
        mapping(ref, "node port index", origin.address)
        require(ref["port"] in TIME_PORTS, origin.address, "placement requires a timing port")
        target = resolve(self.frames, origin, {"node": ref["node"], "index": ref["index"]})
        return self.edge(target, ref["port"])

    def expr(self, expr: object, origin: Frame) -> Linear:
        """Use the same typed evaluator on zero and each referenced basis vector."""
        involved = {index for ref in references(expr) for index in self.port(ref, origin).coefficients}

        def evaluate(active: int | None) -> F:
            _, value = quantity(expr, self.expansion.env, self.expansion.kinds, self.expansion.bar,
                                origin.address, "time", lambda ref: self.port(ref, origin).coefficients.get(active, F(0)))
            return value

        constant = evaluate(None)
        coeff = {index: evaluate(index) - constant for index in sorted(involved)}
        return Linear(constant, {index: factor for index, factor in coeff.items() if factor})


def uses_bars(value: object) -> bool:
    if isinstance(value, Mapping):
        return "bars" in value or any(uses_bars(item) for item in value.values())
    return isinstance(value, tuple) and any(uses_bars(item) for item in value)
