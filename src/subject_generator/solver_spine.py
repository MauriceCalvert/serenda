"""The var-index spine drawn before the core solver contributors (M008
module-size split of ``solver``).

``_build_core_spine`` owns the ``CpModel`` object and creates the ``d_*``
degree vars that precede contributor idx 0, then returns the ``BuildState`` the
contributors thread. It was relocated VERBATIM out of ``solver.py`` -- same
var-creation order, same pre-computed locals -- so the built CP-SAT model is
byte-identical. Imports ONLY the leaf ``solver_seam`` (for ``SolverContext`` and
``BuildState``) plus stdlib + cp_model; never ``solver`` or ``countersubject``,
so the import DAG stays acyclic.
"""

from fractions import Fraction

from ortools.sat.python import cp_model

from subject_generator.solver_seam import (
    BuildState,
    SolverContext,
)


def _build_core_spine(ctx: SolverContext, n: int) -> BuildState:
    """Draw the var-index spine that the contributors build on, then return the
    ``BuildState`` they thread.

    The spine is NOT a contributor: it owns the model object and creates the
    only variables that precede contributor idx 0 (the ``d_*`` degree vars at
    creation indices 0..n-1). Relocating any of it into the contributor list
    would renumber every later creation index and break byte identity, so it
    stays the dedicated prologue (spec sec 2/3). It also fixes the prefix
    degrees and pre-computes the pure-Python locals every later block reads --
    ``onsets``, ``prefix_len``, ``max_span``, ``pl_lb``/``pl_ub`` -- none of
    which create a CP-SAT var, so computing them here (rather than at their
    former inline positions) is model-invisible while keeping the contributors
    from recomputing them.
    """
    model: cp_model.CpModel = cp_model.CpModel()

    # Step 1: Variables
    d: list[cp_model.IntVar] = [
        model.new_int_var(lb=1, ub=7, name=f"d_{i}") for i in range(n)
    ]

    # Fix prefix degrees (kopfmotiv positions when CS body is solved together)
    if ctx.melodic.prefix_degrees is not None:
        for k in range(min(len(ctx.melodic.prefix_degrees), n)):
            model.add(d[k] == ctx.melodic.prefix_degrees[k])

    # Pre-compute onsets
    onsets: list[Fraction] = []
    pos: Fraction = ctx.melodic.zone_onset
    for dur in ctx.melodic.durations:
        onsets.append(pos)
        pos += dur

    # The prefix length read by the suspension, weak-budget, prefix-transition
    # and repeat-ban blocks (the former in-block ``prefix_n0``/``prefix_len``
    # are this same value; published once here so no block recomputes it).
    prefix_len: int = len(ctx.melodic.prefix_degrees) if ctx.melodic.prefix_degrees is not None else 0

    # Register span/tessitura bounds read by the pitch-level track and the
    # span/line-span blocks (no var creation here).
    max_span: int = ctx.register.max_span_diatonic if ctx.register.max_span_diatonic is not None else 14
    if ctx.register.tessitura_pl_bounds is not None:
        pl_lb: int = ctx.register.tessitura_pl_bounds[0]
        pl_ub: int = ctx.register.tessitura_pl_bounds[1]
    else:
        pl_lb = -max_span
        pl_ub = max_span

    return BuildState(
        model=model,
        n=n,
        onsets=onsets,
        prefix_len=prefix_len,
        max_span=max_span,
        pl_lb=pl_lb,
        pl_ub=pl_ub,
        d=d,
        objective_terms=[],
        rep_bool={},
    )
