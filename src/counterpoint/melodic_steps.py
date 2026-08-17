"""Melodic-step booleans per voice (design S5): approached-by-step / down-step
attacks, and the move/direction flags the parallel law reads."""

from ortools.sat.python import cp_model

from common.constants import PIECE_STEP_MAX_SEMITONES
from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel


def add_steps(gm: GridModel, md: Melodic, v: int) -> None:
    """Populate md.step_into / down_step_into / moved / up for voice v."""
    m: cp_model.CpModel = gm.model
    n: int = gm.n_cells
    step: int = PIECE_STEP_MAX_SEMITONES
    lo, hi = gm.frame.voice_ranges[v]
    into: list[cp_model.IntVar] = [_zero_bool(m, f"sin_{v}_0")]
    down: list[cp_model.IntVar] = [_zero_bool(m, f"dsi_{v}_0")]
    moved: list[cp_model.IntVar] = [_zero_bool(m, f"mv_{v}_0")]
    up: list[cp_model.IntVar] = [_zero_bool(m, f"up_{v}_0")]
    step_up: tuple[int, ...] = tuple(range(-step, 0)) + tuple(range(1, step + 1))  # {-2,-1,1,2}
    step_down: tuple[int, ...] = tuple(range(-step, 0))                            # {-2,-1}
    for c in range(1, n):
        d = m.new_int_var(lo - hi, hi - lo, f"mstep_{v}_{c}")
        m.add(d == gm.midi[v][c] - gm.midi[v][c - 1])
        into.append(_reify_gated_member(m, d, gm.attack[v][c], step_up, f"sin_{v}_{c}"))
        down.append(_reify_gated_member(m, d, gm.attack[v][c], step_down, f"dsi_{v}_{c}"))
        mv = m.new_bool_var(f"mv_{v}_{c}")
        m.add(d != 0).only_enforce_if(mv)
        m.add(d == 0).only_enforce_if(mv.negated())
        moved.append(mv)
        u = m.new_bool_var(f"up_{v}_{c}")
        m.add(d > 0).only_enforce_if(u)
        m.add(d <= 0).only_enforce_if(u.negated())
        up.append(u)
    md.step_into.append(into)
    md.down_step_into.append(down)
    md.moved.append(moved)
    md.up.append(up)


def _zero_bool(m: cp_model.CpModel, name: str) -> cp_model.IntVar:
    b: cp_model.IntVar = m.new_bool_var(name)
    m.add(b == 0)
    return b


def _reify_gated_member(
    m: cp_model.CpModel, d: cp_model.IntVar, gate: cp_model.IntVar,
    values: tuple[int, ...], name: str,
) -> cp_model.IntVar:
    """A bool == (gate is set AND d in *values*). *values* is an explicit small set."""
    member: cp_model.IntVar = m.new_bool_var(f"{name}_in")
    tuples = [(x,) for x in values]
    m.add_allowed_assignments([d], tuples).only_enforce_if(member)
    m.add_forbidden_assignments([d], tuples).only_enforce_if(member.negated())
    b: cp_model.IntVar = m.new_bool_var(name)
    m.add_bool_and([gate, member]).only_enforce_if(b)
    m.add_bool_or([gate.negated(), member.negated()]).only_enforce_if(b.negated())
    return b
