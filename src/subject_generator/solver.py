"""CP-SAT constraint solver for pitch sequences.

The solver's BODY is countersubject-AGNOSTIC (Wave 4b): the 7 CS-specific
contributors live in ``cs_contributions``, and the shared seam (the input
dataclasses, the ``ModelContribution`` protocol, ``BuildState``, ``ABORT``,
and the parallel-perfect helper) lives in the LEAF ``solver_seam``. This
module is now a FACADE (M008 module-size split): the var-index spine, the
shared derived tables, and the 18 core (CS-agnostic) contributors have been
relocated into cohesive sibling modules and are re-imported here, so the
``_CONTRIBUTORS`` list and ``solve_pitch_sequence`` driver resolve unchanged.
Every public seam name is likewise RE-EXPORTED so existing importers of
``subject_generator.solver`` resolve unchanged.

The core contributors live in the sibling modules (M008 split):
  solver_tables             -- the 5 derived lookup tables + ``_both_directions``
  solver_spine              -- ``_build_core_spine`` (the var-index prologue)
  solver_degree_constraints -- idx 0, 3, 4, 5 (degree-domain hard constraints)
  solver_pitch_level        -- idx 6, 7, 8 (pl track + degree<->pl coupling)
  solver_contour_span       -- idx 9, 10 (contour + span constraints)
  solver_objective_figure   -- idx 13, 14 (figure placement + repeat bans)
  solver_objective_bonuses  -- idx 15..21 (soft bonus/penalty objectives)

The import DAG is acyclic: ``solver_seam`` and ``solver_tables`` are leaves;
each sibling imports the seam (and the tables when it needs one); both
``solver`` and ``cs_contributions`` import the seam; ``solver`` imports every
sibling; nothing imports ``solver`` back from a seam, table, sibling, or
``cs_contributions``. ``countersubject`` keeps importing ``solve_pitch_sequence``
(and the re-exported dataclasses) from ``solver``.
"""

from ortools.sat.python import cp_model

# Re-export the seam's public names from ``solver`` (Wave 4b): every existing
# importer does ``from subject_generator.solver import X`` -- keep X resolving.
from subject_generator.solver_seam import (
    ABORT,
    BuildState,
    CounterpointSpec,
    CounterpointWeights,
    FixedVoice,
    MelodicSpec,
    ModelContribution,
    ObjectiveWeights,
    RegisterBounds,
    SolverContext,
)
from subject_generator.cs_contributions import (
    _ContraryMotionObj,
    _ParallelPerfectAvoidance,
    _StrettoCompatibility,
    _StrongBeatConsonanceGate,
    _StrongBeatDissonanceObj,
    _SuspensionReification,
    _SuspensionRewardObj,
)
# The var-index spine + the 18 core (CS-agnostic) contributors relocated into
# cohesive siblings (M008 module-size split); re-imported so ``_CONTRIBUTORS``
# and ``solve_pitch_sequence`` reference the same objects as before.
from subject_generator.solver_spine import _build_core_spine
from subject_generator.solver_degree_constraints import (
    _ClosingDegree,
    _JunctionD0,
    _TonicRecurrence,
    _WeakBeatBudget,
)
from subject_generator.solver_pitch_level import (
    _DegreePlCoupling,
    _Pl0Anchor,
    _PitchLevels,
)
from subject_generator.solver_contour_span import (
    _Contour,
    _SpanBlock,
)
from subject_generator.solver_objective_figure import (
    _FigurePlacement,
    _OscillationRepeatBans,
)
from subject_generator.solver_objective_bonuses import (
    _AscendingBiasObj,
    _DirectionContinuityObj,
    _LeapBonusObj,
    _LineSpanExcessObj,
    _SpanBonusObj,
    _SpanExcessPenaltyObj,
    _StepwiseBonusObj,
)

__all__ = [
    "ABORT",
    "BuildState",
    "CounterpointSpec",
    "CounterpointWeights",
    "FixedVoice",
    "MelodicSpec",
    "ModelContribution",
    "ObjectiveWeights",
    "RegisterBounds",
    "SolverContext",
    "solve_pitch_sequence",
]


# The ordered contributor list -- list index == emission order (spec sec 3).
# idx 1 (_SuspensionReification) and idx 2 (_StrongBeatConsonanceGate) are
# inseparable co-producers (susp_cons_ is born inside idx 2, gated on rep_bool
# from idx 1); they stay two entries. The `[CS]` entries (idx 1, 2, 11, 12, 22,
# 23, 24) are imported from ``cs_contributions`` (Wave 4b relocated them out of
# this module); the list ORDER is unchanged, so the built model is byte-identical.
_CONTRIBUTORS: list[ModelContribution] = [
    _JunctionD0(),                  # 0  core
    _SuspensionReification(),       # 1  [CS] #0092 keep-live, writes rep_bool
    _StrongBeatConsonanceGate(),    # 2  [CS] core-seeded, reads rep_bool, may abort
    _WeakBeatBudget(),              # 3  core
    _TonicRecurrence(),             # 4  core
    _ClosingDegree(),               # 5  core
    _PitchLevels(),                 # 6  core, writes pl
    _Pl0Anchor(),                   # 7  core, writes span_tuples
    _DegreePlCoupling(),            # 8  core, reads span_tuples/rep_bool
    _Contour(),                     # 9  core
    _SpanBlock(),                   # 10 core, writes pl_min/pl_max/span_lo/span_hi
    _ParallelPerfectAvoidance(),    # 11 [CS]
    _StrettoCompatibility(),        # 12 [CS]
    _FigurePlacement(),             # 13 core
    _OscillationRepeatBans(),       # 14 core, reads rep_bool
    _AscendingBiasObj(),            # 15 core
    _SpanBonusObj(),                # 16 core
    _SpanExcessPenaltyObj(),        # 17 core, reads pl_min/pl_max by identity
    _LineSpanExcessObj(),           # 18 core, reads span_lo/span_hi
    _LeapBonusObj(),                # 19 core
    _StepwiseBonusObj(),            # 20 core
    _DirectionContinuityObj(),      # 21 core
    _ContraryMotionObj(),           # 22 [CS]
    _StrongBeatDissonanceObj(),     # 23 [CS] #0036 / #0092 keep-live
    _SuspensionRewardObj(),         # 24 [CS] #0037 / #0092 keep-live, reads rep_bool
]


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def solve_pitch_sequence(
    ctx: SolverContext,
) -> tuple[list[int], list[int]] | None:
    """Build and solve a CP-SAT model. Return (degrees, pitch_levels) or None."""
    n: int = len(ctx.melodic.durations)
    assert n > 0, "Empty duration list"

    # Draw the var-index spine, then run the contributors in emission order.
    # ``emit`` mutates ``st`` in place so each ``add_*``/objective-append keeps
    # its exact ordinal (the only way the model stays byte-identical). A block
    # that aborts mid-build sets ``st.aborted``; the original early-return None
    # is reproduced here.
    st: BuildState = _build_core_spine(ctx=ctx, n=n)
    for contribution in _CONTRIBUTORS:
        contribution.emit(ctx=ctx, st=st)
        if st.aborted:
            return None

    if st.objective_terms:
        st.model.maximize(sum(st.objective_terms))

    # Step 10: Solve
    solver: cp_model.CpSolver = cp_model.CpSolver()
    # #0020 (v1_5 N1, OD-D): the budget is CP-SAT's DETERMINISTIC
    # time, not wall-clock -- the same search effort on any machine
    # under any load, so same brief + seed returns the same incumbent
    # everywhere. (The wall-clock limit made borderline solves
    # load-dependent: seed 13 returned two different subjects from
    # the same code.) Units map 1:1 from the historical budget;
    # ctx.time_limit_ms is deterministic milliseconds since this
    # change. No wall-clock backstop -- it would reintroduce the
    # nondeterminism in exactly the heavy cases.
    solver.parameters.max_deterministic_time = ctx.time_limit_ms / 1000
    solver.parameters.num_workers = 1  # single thread for determinism
    status: int = solver.solve(st.model)
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        degrees_out: list[int] = [solver.value(st.d[i]) for i in range(n)]
        assert st.pl is not None
        pls_out: list[int] = [solver.value(st.pl[i]) for i in range(n)]
        return degrees_out, pls_out
    return None
