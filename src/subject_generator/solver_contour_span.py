"""Core (CS-agnostic) contour + span constraint contributors (M008 module-size
split of ``solver``).

Two blocks that constrain the pitch-level track's shape and width:
  idx 9  ``_Contour``   -- contour direction via pitch levels
  idx 10 ``_SpanBlock`` -- span/descent constraints; writes ``st.pl_min``/
                           ``st.pl_max`` and ``st.span_lo``/``st.span_hi``

Each ``emit`` is a VERBATIM move of its former inline block in ``solver.py`` --
same ``model.*`` call sequence, same var-creation order -- so the built CP-SAT
model is byte-identical. Imports ONLY the leaf ``solver_seam`` (for
``SolverContext``/``BuildState``) plus cp_model; never ``solver`` or
``countersubject``, so the import DAG stays acyclic.
"""

from ortools.sat.python import cp_model

from subject_generator.solver_seam import (
    BuildState,
    SolverContext,
)


class _Contour:
    """idx 9 (core). Contour via pitch levels."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        assert st.pl is not None
        pl: list[cp_model.IntVar] = st.pl
        # Contour via pitch levels (replaces degree-pair classification).
        if ctx.melodic.zone_tag == "kadenz" and st.n >= 2:
            for k in range(st.n - 1):
                st.model.add(pl[k + 1] <= pl[k])
        elif ctx.melodic.zone_tag == "fortspinnung" and st.n >= 2:
            if ctx.melodic.contour == "ascending":
                st.model.add(pl[st.n - 1] >= pl[0])
            elif ctx.melodic.contour == "descending":
                st.model.add(pl[st.n - 1] <= pl[0])


class _SpanBlock:
    """idx 10 (core). Span constraint. Writes ``st.pl_min``/``st.pl_max`` and
    ``st.span_lo``/``st.span_hi`` (distinct IntVar handles, n >= 2 only)."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        assert st.pl is not None
        pl: list[cp_model.IntVar] = st.pl
        max_span: int = st.max_span
        # Span constraint.
        if st.n >= 2:
            pl_min: cp_model.IntVar = st.model.new_int_var(
                lb=st.pl_lb, ub=st.pl_ub, name="pl_min",
            )
            pl_max: cp_model.IntVar = st.model.new_int_var(
                lb=st.pl_lb, ub=st.pl_ub, name="pl_max",
            )
            st.model.add_min_equality(pl_min, pl)
            st.model.add_max_equality(pl_max, pl)
            if ctx.register.max_span_diatonic is not None:
                st.model.add(pl_max - pl_min <= max_span)

            if ctx.register.max_descent_diatonic is not None:
                st.model.add(pl_min >= -ctx.register.max_descent_diatonic)

            span_lo: cp_model.IntVar = pl_min
            span_hi: cp_model.IntVar = pl_max
            if ctx.register.global_pl_bounds is not None:
                prior_min, prior_max = ctx.register.global_pl_bounds
                eff_min: cp_model.IntVar = st.model.new_int_var(
                    lb=st.pl_lb, ub=st.pl_ub, name="eff_min",
                )
                eff_max: cp_model.IntVar = st.model.new_int_var(
                    lb=st.pl_lb, ub=st.pl_ub, name="eff_max",
                )
                st.model.add_min_equality(eff_min, [pl_min, st.model.new_constant(prior_min)])
                st.model.add_max_equality(eff_max, [pl_max, st.model.new_constant(prior_max)])
                st.model.add(eff_max - eff_min <= max_span)
                # The whole subject line (km+fort+kad) is the running global
                # span, so cost that, not this zone's local slice.
                span_lo = eff_min
                span_hi = eff_max
            st.pl_min = pl_min
            st.pl_max = pl_max
            st.span_lo = span_lo
            st.span_hi = span_hi
