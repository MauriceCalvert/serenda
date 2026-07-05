"""Core (CS-agnostic) pitch-level track + degree<->pl coupling contributors
(M008 module-size split of ``solver``).

These three blocks create and constrain the ``pl_*`` pitch-level vars:
  idx 6 ``_PitchLevels``      -- pl vars + junction pl[0]; writes ``st.pl``
  idx 7 ``_Pl0Anchor``        -- the bidirectional pl-transition table; writes
                                 ``st.span_tuples``
  idx 8 ``_DegreePlCoupling`` -- per-transition degree<->pl coupling (incl. the
                                 prefix waiver and suspension hold)

Each ``emit`` is a VERBATIM move of its former inline block in ``solver.py`` --
same ``model.*`` call sequence, same var-creation order -- so the built CP-SAT
model is byte-identical. Imports ONLY the leaf ``solver_seam`` (for
``SolverContext``/``BuildState``) and ``solver_tables`` (for ``_both_directions``);
never ``solver`` or ``countersubject``, so the import DAG stays acyclic.
"""

from ortools.sat.python import cp_model

from subject_generator.solver_seam import (
    BuildState,
    SolverContext,
)
from subject_generator.solver_tables import _both_directions


class _PitchLevels:
    """idx 6 (core). Step 6+7+7b: pitch-level vars + junction pl[0]. Writes
    ``st.pl``."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        # Step 6+7+7b: Pitch-level tracking with bidirectional intervals.
        #
        # Each degree pair (a, b) has TWO valid diatonic intervals:
        #   raw = b - a          (e.g. 1->5 = +4, ascending fourth)
        #   alt = raw -/+ 7      (e.g. 1->5 = -3, descending third)
        # The solver picks the direction that satisfies contour + span + leap.
        # This replaces separate Step 6 (leap pairs) and Step 7 (contour pairs).
        pl: list[cp_model.IntVar] = [
            st.model.new_int_var(lb=st.pl_lb, ub=st.pl_ub, name=f"pl_{k}")
            for k in range(st.n)
        ]
        st.pl = pl

        # Junction: pl[0] from preceding zone (bidirectional).
        if ctx.melodic.preceding_degree is not None:
            junction_tuples: list[tuple[int, int]] = []
            for a in range(1, 8):
                raw: int = a - ctx.melodic.preceding_degree
                for dd in _both_directions(raw=raw):
                    if abs(dd) > ctx.melodic.max_leap_diatonic:
                        continue
                    jpl: int = ctx.register.initial_pitch_level + dd
                    if st.pl_lb <= jpl <= st.pl_ub:
                        junction_tuples.append((a, jpl))
            assert len(junction_tuples) > 0, (
                f"No valid junction pitch levels from preceding_degree="
                f"{ctx.melodic.preceding_degree} at initial_pitch_level={ctx.register.initial_pitch_level}"
            )
            st.model.add_allowed_assignments([st.d[0], pl[0]], junction_tuples)
        else:
            st.model.add(pl[0] == ctx.register.initial_pitch_level)


class _Pl0Anchor:
    """idx 7 (core). The bidirectional pl-transition table over all note pairs
    (the legacy 'pl0 anchor' span block). Writes ``st.span_tuples``."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        assert st.pl is not None
        pl: list[cp_model.IntVar] = st.pl
        # Bidirectional transition table: each (a, b) pair gets both directions,
        # filtered by max_leap_diatonic.
        span_tuples: list[tuple[int, int, int, int]] = []
        for a in range(1, 8):
            for b in range(1, 8):
                if a == b:
                    continue
                raw = b - a
                for dd in _both_directions(raw=raw):
                    if abs(dd) > ctx.melodic.max_leap_diatonic:
                        continue
                    for lv in range(st.pl_lb, st.pl_ub + 1):
                        nlv: int = lv + dd
                        if st.pl_lb <= nlv <= st.pl_ub:
                            span_tuples.append((a, b, lv, nlv))
        st.span_tuples = span_tuples


class _DegreePlCoupling:
    """idx 8 (core, reads ``st.span_tuples``/``st.rep_bool``/``st.prefix_len``).
    The per-transition degree<->pl coupling table, incl. the prefix-internal
    waiver and the suspension hold."""

    def emit(self, ctx: SolverContext, st: BuildState) -> None:
        assert st.pl is not None
        assert st.span_tuples is not None
        pl: list[cp_model.IntVar] = st.pl
        span_tuples: list[tuple[int, int, int, int]] = st.span_tuples
        prefix_len: int = st.prefix_len
        for k in range(st.n - 1):
            if k < prefix_len and k + 1 < prefix_len:
                # Prefix-internal transition: the degrees are fixed data
                # (the transformed CS kopfmotiv) whose intervals may
                # exceed this zone's leap cap, so the generic span table
                # cannot apply -- but the pl track must still FOLLOW the
                # known degrees (#0021: unlinked prefix pls let the
                # objective park them on any shape, emitting degree/pl
                # mismatches that crashed the exordium's L025 writer).
                # Link pl to the known pair bidirectionally, cap waived.
                assert ctx.melodic.prefix_degrees is not None
                a_deg: int = ctx.melodic.prefix_degrees[k]
                b_deg: int = ctx.melodic.prefix_degrees[k + 1]
                deltas: tuple[int, int] | tuple[int] = (
                    (0,) if a_deg == b_deg
                    else _both_directions(raw=b_deg - a_deg)
                )
                prefix_tuples: list[tuple[int, int]] = [
                    (lv, lv + dd)
                    for dd in deltas
                    for lv in range(st.pl_lb, st.pl_ub + 1)
                    if st.pl_lb <= lv + dd <= st.pl_ub
                ]
                st.model.add_allowed_assignments(
                    [pl[k], pl[k + 1]], prefix_tuples,
                )
                continue
            # #0037: the transition INTO a sanctioned suspension index may be
            # a held repeat (same degree, same pitch level) -- the only way
            # d[k+1]==d[k] is allowed, and only with pl[k+1]==pl[k], so the
            # held note keeps its pitch. Every other transition is unchanged.
            tuples_here: list[tuple[int, int, int, int]] = span_tuples
            if (k + 1) in st.rep_bool:
                tuples_here = span_tuples + [
                    (a, a, lv, lv)
                    for a in range(1, 8)
                    for lv in range(st.pl_lb, st.pl_ub + 1)
                ]
            st.model.add_allowed_assignments(
                [st.d[k], st.d[k + 1], pl[k], pl[k + 1]], tuples_here,
            )
