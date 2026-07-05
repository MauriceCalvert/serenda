"""Core (CS-agnostic) soft-objective bonus/penalty contributors (M008
module-size split of ``solver``).

The seven soft-objective blocks that append reward/penalty terms to
``st.objective_terms``:
  idx 15 ``_AscendingBiasObj``      -- ascending-motion bonus
  idx 16 ``_SpanBonusObj``          -- reward d_max - d_min
  idx 17 ``_SpanExcessPenaltyObj``  -- penalise tessitura beyond the soft limit
  idx 18 ``_LineSpanExcessObj``     -- #0027 line-span relaxable texture cost
  idx 19 ``_LeapBonusObj``          -- reward non-stepwise intervals
  idx 20 ``_StepwiseBonusObj``      -- reward stepwise intervals
  idx 21 ``_DirectionContinuityObj``-- #0088 direction-continuity reward

Each ``emit`` is a VERBATIM move of its former inline block in ``solver.py`` --
same ``model.*`` call sequence, same var-creation order, same objective-append
ordinal -- so the built CP-SAT model is byte-identical. Imports ONLY the leaf
``solver_seam`` (for ``SolverContext``/``BuildState``) and ``solver_tables``
(for ``_STEP_PAIRS``/``_NON_STEP_PAIRS``); never ``solver`` or
``countersubject``, so the import DAG stays acyclic.
"""

from ortools.sat.python import cp_model

from subject_generator.solver_seam import (
    BuildState,
    SolverContext,
)
from subject_generator.solver_tables import (
    _NON_STEP_PAIRS,
    _STEP_PAIRS,
)


class _AscendingBiasObj:
    """idx 15 (core). Ascending bias objective."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Ascending bias
        if ctx.objective_weights.ascending_bonus > 0:
            for k in range(st.n - 1):
                asc: cp_model.IntVar = st.model.new_bool_var(name=f"asc_{k}")
                st.model.add(st.d[k + 1] > st.d[k]).only_enforce_if(asc)
                st.model.add(st.d[k + 1] <= st.d[k]).only_enforce_if(asc.negated())
                st.objective_terms.append(asc * ctx.objective_weights.ascending_bonus)


class _SpanBonusObj:
    """idx 16 (core). Span bonus objective (d_max - d_min)."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Span bonus: reward d_max - d_min
        if ctx.objective_weights.span_bonus > 0 and st.n >= 2:
            d_max: cp_model.IntVar = st.model.new_int_var(
                lb=1, ub=7, name="d_max",
            )
            d_min: cp_model.IntVar = st.model.new_int_var(
                lb=1, ub=7, name="d_min",
            )
            st.model.add_max_equality(d_max, st.d)
            st.model.add_min_equality(d_min, st.d)
            st.objective_terms.append(
                (d_max - d_min) * ctx.objective_weights.span_bonus
            )


class _SpanExcessPenaltyObj:
    """idx 17 (core, reads ``st.pl_min``/``st.pl_max`` by identity). Soft span
    penalty beyond the soft limit."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Soft span penalty: penalise tessitura exceeding the soft limit.
        # Requires pl_max/pl_min from Step 7b (max_span_diatonic must be set).
        if (ctx.objective_weights.span_excess_penalty > 0
                and ctx.register.max_span_diatonic is not None and st.n >= 2):
            assert st.pl_min is not None and st.pl_max is not None
            actual_span_var: cp_model.IntVar = st.model.new_int_var(
                lb=0, ub=ctx.register.max_span_diatonic, name="actual_span",
            )
            st.model.add(actual_span_var == st.pl_max - st.pl_min)
            soft_lim: int = ctx.objective_weights.span_soft_limit
            excess_ub: int = max(0, ctx.register.max_span_diatonic - soft_lim)
            span_excess: cp_model.IntVar = st.model.new_int_var(
                lb=0, ub=excess_ub, name="span_excess",
            )
            st.model.add_max_equality(span_excess, [actual_span_var - soft_lim, st.model.new_constant(0)])
            st.objective_terms.append(-span_excess * ctx.objective_weights.span_excess_penalty)


class _LineSpanExcessObj:
    """idx 18 (core, reads ``st.span_lo``/``st.span_hi``). #0027 Move 4:
    line-span relaxable texture cost (block H, voice-agnostic)."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # #0027 Move 4: line span as a relaxable texture cost (R014). Penalise
        # the coupling width (the whole subject line via the global running
        # span when present, else this voice's own full span) beyond the soft
        # target so the solve prefers a coupled line, widening the hand only
        # when a sanctioned gesture genuinely cannot be kept narrow. Replaces
        # the hard post-hoc reject in generate()._attempt_pair (now demoted to
        # a safety ceiling). 0 weight = no term (the solve is unchanged).
        if ctx.objective_weights.line_span_excess_penalty > 0 and st.n >= 2:
            assert st.span_lo is not None and st.span_hi is not None
            line_target: int = ctx.objective_weights.line_span_soft_target
            line_excess_ub: int = max(0, (st.pl_ub - st.pl_lb) - line_target)
            if line_excess_ub > 0:
                line_excess: cp_model.IntVar = st.model.new_int_var(
                    lb=0, ub=line_excess_ub, name="line_span_excess",
                )
                st.model.add_max_equality(
                    line_excess,
                    [st.span_hi - st.span_lo - line_target, st.model.new_constant(0)],
                )
                st.objective_terms.append(
                    -line_excess * ctx.objective_weights.line_span_excess_penalty
                )


class _LeapBonusObj:
    """idx 19 (core). Leap bonus objective."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Leap bonus: reward non-stepwise intervals (abs diff > 1)
        if ctx.objective_weights.leap_bonus > 0 and st.n >= 2:
            for k in range(st.n - 1):
                is_leap: cp_model.IntVar = st.model.new_bool_var(name=f"leap_{k}")
                diff_var: cp_model.IntVar = st.model.new_int_var(
                    lb=-6, ub=6, name=f"diff_{k}",
                )
                abs_diff: cp_model.IntVar = st.model.new_int_var(
                    lb=0, ub=6, name=f"abs_diff_{k}",
                )
                st.model.add(diff_var == st.d[k + 1] - st.d[k])
                st.model.add_abs_equality(target=abs_diff, expr=diff_var)
                st.model.add(abs_diff > 1).only_enforce_if(is_leap)
                st.model.add(abs_diff <= 1).only_enforce_if(is_leap.negated())
                st.objective_terms.append(is_leap * ctx.objective_weights.leap_bonus)


class _StepwiseBonusObj:
    """idx 20 (core). Stepwise bonus objective."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Stepwise bonus: reward |degree_distance(d[k], d[k+1])| == 1
        if ctx.objective_weights.stepwise_bonus > 0 and st.n >= 2:
            for k in range(st.n - 1):
                is_step: cp_model.IntVar = st.model.new_bool_var(name=f"step_{k}")
                st.model.add_allowed_assignments(
                    [st.d[k], st.d[k + 1]], list(_STEP_PAIRS),
                ).only_enforce_if(is_step)
                st.model.add_allowed_assignments(
                    [st.d[k], st.d[k + 1]], _NON_STEP_PAIRS,
                ).only_enforce_if(is_step.negated())
                st.objective_terms.append(is_step * ctx.objective_weights.stepwise_bonus)


class _DirectionContinuityObj:
    """idx 21 (core). Direction-continuity reward (#0088)."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        assert st.pl is not None
        pl: list[cp_model.IntVar] = st.pl
        # Direction continuity: reward consecutive intervals sharing direction.
        # Penalises zigzag melodies where every note reverses direction.
        # Uses pitch levels (unambiguous direction) not degrees.
        if st.n >= 3:
            continuity_weight: int = ctx.objective_weights.continuity_weight
            for k in range(st.n - 2):
                # iv[k] = pl[k+1] - pl[k], iv[k+1] = pl[k+2] - pl[k+1]
                # Same direction if both positive or both negative.
                same_dir: cp_model.IntVar = st.model.new_bool_var(name=f"samedir_{k}")
                # both ascending: pl[k+1] > pl[k] AND pl[k+2] > pl[k+1]
                both_asc: cp_model.IntVar = st.model.new_bool_var(name=f"bothasc_{k}")
                st.model.add(pl[k + 1] > pl[k]).only_enforce_if(both_asc)
                st.model.add(pl[k + 2] > pl[k + 1]).only_enforce_if(both_asc)
                # both descending: pl[k+1] < pl[k] AND pl[k+2] < pl[k+1]
                both_desc: cp_model.IntVar = st.model.new_bool_var(name=f"bothdesc_{k}")
                st.model.add(pl[k + 1] < pl[k]).only_enforce_if(both_desc)
                st.model.add(pl[k + 2] < pl[k + 1]).only_enforce_if(both_desc)
                # same_dir = both_asc OR both_desc
                st.model.add_max_equality(same_dir, [both_asc, both_desc])
                st.objective_terms.append(same_dir * continuity_weight)
