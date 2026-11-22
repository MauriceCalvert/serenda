"""Bound the resources consumed by finite planning."""
from dataclasses import dataclass
from fractions import Fraction
from math import lcm

from .tree_values import require


@dataclass  # L022-exempt Monotone budget shared by planner branches.
class Budget:
    limits: dict
    states: int = 0
    steps: int = 0
    denominator: int = 1

    def spend(self, address: str, *, state: bool = False) -> None:
        self.steps += int(not state)
        self.states += int(state)
        require(self.steps <= self.limits["max_steps"], address, "max_steps exhausted", "solver_limit")
        require(self.states <= self.limits["max_states"], address, "max_states exhausted", "solver_limit")

    def time(self, value: Fraction, address: str) -> Fraction:
        self.denominator = lcm(self.denominator, value.denominator)
        require(self.denominator <= self.limits["max_denominator"], address,
                "common time denominator exceeds max_denominator", "solver_limit")
        return value
