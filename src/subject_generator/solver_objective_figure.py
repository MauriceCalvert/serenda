"""Core (CS-agnostic) figure-placement + motif-integrity contributors (M008
module-size split of ``solver``).

Two blocks concerned with the melodic figure/motif shape:
  idx 13 ``_FigurePlacement``       -- kopfmotiv cell + inversion placement
                                       reward; appends to ``st.objective_terms``
  idx 14 ``_OscillationRepeatBans`` -- hard k+2 oscillation ban + adjacent-repeat
                                       ban with the prefix/suspension exemptions

Each ``emit`` is a VERBATIM move of its former inline block in ``solver.py`` --
same ``model.*`` call sequence, same var-creation order, same objective-append
ordinal -- so the built CP-SAT model is byte-identical. Imports ONLY the leaf
``solver_seam`` (for ``SolverContext``/``BuildState``) and ``solver_tables``
(for ``_VALID_PAIRS_BY_INTERVAL``); never ``solver`` or ``countersubject``, so
the import DAG stays acyclic.
"""

from ortools.sat.python import cp_model

from subject_generator.solver_seam import (
    BuildState,
    SolverContext,
)
from subject_generator.solver_tables import _VALID_PAIRS_BY_INTERVAL


class _FigurePlacement:
    """idx 13 (core). Step 9: figure placement (kopfmotiv cell + inversion).
    Appends to ``st.objective_terms``."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Figure placement
        if ctx.melodic.kopfmotiv_intervals is not None and len(ctx.melodic.kopfmotiv_intervals) > 0:
            cell_len: int = len(ctx.melodic.kopfmotiv_intervals) + 1
            for p in range(st.n - cell_len + 1):
                # Original intervals
                placed: cp_model.IntVar = st.model.new_bool_var(name=f"fig_{p}")
                for i in range(len(ctx.melodic.kopfmotiv_intervals)):
                    interval: int = ctx.melodic.kopfmotiv_intervals[i]
                    valid_pairs: list[tuple[int, int]] = _VALID_PAIRS_BY_INTERVAL.get(
                        interval, [],
                    )
                    if not valid_pairs:
                        st.model.add(placed == 0)
                        break
                    st.model.add_allowed_assignments(
                        [st.d[p + i], st.d[p + i + 1]],
                        valid_pairs,
                    ).only_enforce_if(placed)
                st.objective_terms.append(placed * ctx.objective_weights.figure_weight)

                # Inverted intervals
                placed_inv: cp_model.IntVar = st.model.new_bool_var(name=f"fig_inv_{p}")
                for i in range(len(ctx.melodic.kopfmotiv_intervals)):
                    interval_inv: int = -ctx.melodic.kopfmotiv_intervals[i]
                    valid_pairs_inv: list[tuple[int, int]] = _VALID_PAIRS_BY_INTERVAL.get(
                        interval_inv, [],
                    )
                    if not valid_pairs_inv:
                        st.model.add(placed_inv == 0)
                        break
                    st.model.add_allowed_assignments(
                        [st.d[p + i], st.d[p + i + 1]],
                        valid_pairs_inv,
                    ).only_enforce_if(placed_inv)
                st.objective_terms.append(placed_inv * ctx.objective_weights.figure_weight)


class _OscillationRepeatBans:
    """idx 14 (core, reads ``st.rep_bool``/``st.prefix_len``). Hard oscillation
    ban (k+2) + adjacent-repeat ban with the prefix/suspension exemptions."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Hard oscillation ban (D010: generators prevent) and repeated-degree
        # ban. The k+2 oscillation ban stays unconditional: _adjust_for_consonance
        # can legitimately leave a k+2 oscillation in a v8 CS prefix, and the
        # solver's rejection of it is load-bearing (output depends on it), so it
        # must not be carved out. The ADJACENT repeat ban is exempt for a
        # prefix-internal pair that already repeats in the fixed prefix: those
        # degrees are given data (the transformed CS kopfmotiv) and a hold-based
        # head legitimately repeats a degree (no_repeat is the adjacent-only
        # waivable interest gate, Phase S; mirrors the #0021 prefix carve-out).
        # The exemption fires only on an actual fixed adjacent repeat, which
        # _adjust_for_consonance's contour guard never produces in the v8 path,
        # so the v8 model is byte-identical (verified at Step 3, seeds 42/7/13/
        # 99/2026 at gesture_pool_bias 0 and 1.0).
        prefix_len: int = st.prefix_len
        for k in range(st.n - 2):
            st.model.add(st.d[k] != st.d[k + 2])
        for k in range(st.n - 1):
            if (k + 1 < prefix_len
                    and ctx.melodic.prefix_degrees[k] == ctx.melodic.prefix_degrees[k + 1]):
                continue
            # #0037: the held suspension transition (k -> k+1 into a sanctioned
            # suspension index) is the one place an adjacent repeat is allowed.
            # rep_bool[k+1] carries the prepared/dissonant/resolving validity,
            # so the repeat is a real suspension, never a free re-articulation.
            if (k + 1) in st.rep_bool:
                continue
            st.model.add(st.d[k] != st.d[k + 1])
