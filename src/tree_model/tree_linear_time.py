"""Solve sparse exact linear placement equations."""
from dataclasses import dataclass
from fractions import Fraction as F

from .tree_budget import Budget
from .tree_values import require

Coefficients = dict[int, F]


@dataclass(frozen=True)
class Linear:
    constant: F
    coefficients: Coefficients

    def __sub__(self, other: "Linear") -> "Linear":
        coefficients = dict(self.coefficients)
        for index, factor in other.coefficients.items():
            coefficients[index] = coefficients.get(index, F(0)) - factor
        return Linear(self.constant - other.constant, {index: f for index, f in coefficients.items() if f})


def solve(equations: list[tuple[str, Linear]], names: tuple[str, ...], budget: Budget) -> dict[int, F]:
    """Eliminate in stable column order and require a unique solution."""
    pivots: dict[int, Linear] = {}
    for address, equation in equations:
        budget.spend(address)
        row = equation
        while row.coefficients:
            index = min(row.coefficients)
            factor = row.coefficients[index]
            if index not in pivots:
                pivots[index] = Linear(row.constant / factor, {i: c / factor for i, c in row.coefficients.items()})
                break
            pivot = pivots[index]
            row = row - Linear(pivot.constant * factor, {i: c * factor for i, c in pivot.coefficients.items()})
        else:
            require(row.constant == 0, address, "inconsistent placement equations", "infeasible")
    missing = tuple(name for index, name in enumerate(names) if index not in pivots)
    require(not missing, names[0], f"underdetermined placement: {', '.join(missing)}", "infeasible")
    values: dict[int, F] = {}
    for index in sorted(pivots, reverse=True):
        row = pivots[index]
        known = sum(coeff * values[key] for key, coeff in row.coefficients.items() if key != index)
        values[index] = budget.time(-row.constant - known, names[index])
    return values
