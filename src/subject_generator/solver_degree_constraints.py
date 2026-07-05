"""Core (CS-agnostic) degree-domain constraint contributors (M008 module-size
split of ``solver``).

These four blocks constrain the ``d_*`` degree vars directly:
  idx 0 ``_JunctionD0``       -- step away from the preceding zone's last degree
  idx 3 ``_WeakBeatBudget``   -- weak-beat distance budget (C05)
  idx 4 ``_TonicRecurrence``  -- tonic recurrence cap
  idx 5 ``_ClosingDegree``    -- allowed closing degrees

Each ``emit`` is a VERBATIM move of its former inline block in ``solver.py`` --
same ``model.*`` call sequence, same var-creation order -- so the built CP-SAT
model is byte-identical. Imports ONLY the leaf ``solver_seam`` (for
``SolverContext``/``BuildState``) and ``solver_tables`` (for ``_both_directions``
and ``_WEAK_COST_TUPLES``); never ``solver`` or ``countersubject``, so the
import DAG stays acyclic.
"""

from ortools.sat.python import cp_model

from subject_generator.solver_seam import (
    BuildState,
    SolverContext,
)
from subject_generator.solver_tables import (
    _WEAK_COST_TUPLES,
    _both_directions,
)


class _JunctionD0:
    """idx 0 (core). Step 1a: junction constraint -- step away from the
    preceding zone's last degree. Adds a constraint only (no var)."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Step 1a: Junction constraint -- step away from preceding zone's last
        # degree.  Excludes distance 0 (repetition) so the fort must begin
        # with melodic movement, not a repeated pitch.  Uses bidirectional
        # intervals: any degree reachable within max_leap in either direction.
        if ctx.melodic.preceding_degree is not None:
            allowed_junction: list[int] = []
            for a in range(1, 8):
                if a == ctx.melodic.preceding_degree:
                    continue
                raw: int = a - ctx.melodic.preceding_degree
                dirs: tuple[int, int] = _both_directions(raw=raw)
                if any(abs(dd) <= ctx.melodic.max_leap_diatonic for dd in dirs):
                    allowed_junction.append(a)
            assert len(allowed_junction) > 0, (
                f"No degrees reachable from preceding_degree={ctx.melodic.preceding_degree} "
                f"within max_leap_diatonic={ctx.melodic.max_leap_diatonic} (excluding repetition)"
            )
            st.model.add_allowed_assignments(
                [st.d[0]], [(a,) for a in allowed_junction],
            )


class _WeakBeatBudget:
    """idx 3 (core). Step 3: weak-beat distance budget (C05)."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Step 3: Weak-beat distance budget (C05)
        # Total diatonic distance across all weak-beat steps may not exceed
        # n_weak + 5. Individual leaps are allowed; only the sum is capped.
        prefix_len: int = st.prefix_len
        weak_costs: list[cp_model.IntVar] = []
        for k in ctx.melodic.weak_indices:
            if k < prefix_len or k == 0:
                continue
            cost_k: cp_model.IntVar = st.model.new_int_var(
                lb=0, ub=6, name=f"wcost_{k}",
            )
            st.model.add_allowed_assignments(
                [st.d[k - 1], st.d[k], cost_k], _WEAK_COST_TUPLES,
            )
            weak_costs.append(cost_k)
        if weak_costs:
            budget: int = len(ctx.melodic.weak_indices) + 5
            st.model.add(sum(weak_costs) <= budget)


class _TonicRecurrence:
    """idx 4 (core). Step 4: tonic recurrence cap."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Step 4: Tonic recurrence
        if ctx.melodic.zone_tag != "kadenz" and ctx.melodic.tonic_max_recurrence < 99:
            tonic_bools: list[cp_model.IntVar] = []
            for k in range(st.n):
                is_tonic: cp_model.IntVar = st.model.new_bool_var(name=f"tonic_{k}")
                st.model.add(st.d[k] == 1).only_enforce_if(is_tonic)
                st.model.add(st.d[k] != 1).only_enforce_if(is_tonic.negated())
                tonic_bools.append(is_tonic)
            st.model.add(sum(tonic_bools) <= ctx.melodic.tonic_max_recurrence)


class _ClosingDegree:
    """idx 5 (core). Step 5: closing degree."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Step 5: Closing degree
        if ctx.melodic.closing_degrees is not None:
            st.model.add_allowed_assignments(
                [st.d[-1]],
                [(a,) for a in ctx.melodic.closing_degrees],
            )
