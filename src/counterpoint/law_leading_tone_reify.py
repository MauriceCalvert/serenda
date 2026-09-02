# Degree convention: 1-based (tonic=1, leading tone=7)

"""CP-SAT reification primitives for the minor leading-tone law (design S5, stage E).

Small, pure model-builders shared by `law_leading_tone`: set membership, a two-input AND,
a pinned-zero bool, the per-cell 'attacks a diatonic second in a direction' flag, and the
backward 'value at the next attack, carried across sustains' recurrence that
`melodic_resolution` uses for resolution. Split out to keep both modules under M008.
"""

from ortools.sat.python import cp_model

from counterpoint.model_grid import GridModel


def member(
    m: cp_model.CpModel, variables: list[cp_model.IntVar],
    allowed: list[tuple[int, ...]], name: str,
) -> cp_model.IntVar:
    """A bool == (*variables* is one of the *allowed* tuples)."""
    b: cp_model.IntVar = m.new_bool_var(name)
    m.add_allowed_assignments(variables, allowed).only_enforce_if(b)
    m.add_forbidden_assignments(variables, allowed).only_enforce_if(b.negated())
    return b


def reify_and(
    m: cp_model.CpModel, x: cp_model.IntVar, y: cp_model.IntVar, name: str,
) -> cp_model.IntVar:
    """A bool == (x AND y)."""
    b: cp_model.IntVar = m.new_bool_var(name)
    m.add_bool_and([x, y]).only_enforce_if(b)
    m.add_bool_or([x.negated(), y.negated()]).only_enforce_if(b.negated())
    return b


def zero_bool(m: cp_model.CpModel, name: str) -> cp_model.IntVar:
    b: cp_model.IntVar = m.new_bool_var(name)
    m.add(b == 0)
    return b


def pos_step_into(gm: GridModel, v: int, direction: int, tag: str) -> list[cp_model.IntVar]:
    """Per cell: this cell ATTACKS a diatonic second in *direction* (the pos delta from the
    previous cell equals *direction*, +1 up / -1 down). False at cell 0 (no predecessor)."""
    m: cp_model.CpModel = gm.model
    into: list[cp_model.IntVar] = [zero_bool(m, f"psi0_{tag}_{v}")]
    for c in range(1, gm.n_cells):
        eq: cp_model.IntVar = m.new_bool_var(f"pdeq_{tag}_{v}_{c}")
        m.add(gm.pos[v][c] - gm.pos[v][c - 1] == direction).only_enforce_if(eq)
        m.add(gm.pos[v][c] - gm.pos[v][c - 1] != direction).only_enforce_if(eq.negated())
        into.append(reify_and(m, gm.attack[v][c], eq, f"psi_{tag}_{v}_{c}"))
    return into


def carry_from_next(
    gm: GridModel, v: int, value: list[cp_model.IntVar], tag: str,
) -> list[cp_model.IntVar]:
    """Backward recurrence (mirrors melodic_resolution): out[c] takes *value* at the NEXT
    attack cell, carried across sustains to the note at c. *value* is read only where the
    next cell attacks, so pass an attack-gated flag (a step-into) or a sounding flag whose
    attacked reading is wanted (a raised leading tone)."""
    m: cp_model.CpModel = gm.model
    n: int = gm.n_cells
    out: list[cp_model.IntVar] = [m.new_bool_var(f"cfn_{tag}_{v}_{c}") for c in range(n)]
    m.add(out[n - 1] == 0)
    for c in range(n - 2, -1, -1):
        nxt = gm.attack[v][c + 1]
        m.add(out[c] == value[c + 1]).only_enforce_if(nxt)
        m.add(out[c] == out[c + 1]).only_enforce_if(nxt.negated())
    return out
