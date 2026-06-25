"""Model-level CP-SAT snapshot for the countersubject solver paths.

WHY THIS EXISTS (subject_generator_decomposition.md sec 7.1 / 7.5 #1)
--------------------------------------------------------------------
The upcoming contributor-protocol refactor moves countersubject-specific
CP-SAT blocks OUT of the "generic" ``solve_pitch_sequence``. CP-SAT is
ORDER-SENSITIVE: the same constraint set added in a different order can
break a solver tie and change the emitted ``.note``. The end-to-end
``.note`` guard (cs_byte_identity_guard_test.py) is necessary but coarse:
it proves the final bytes are unchanged on a handful of inputs, but it
cannot localise a regression to the model layer, and -- critically -- it
CANNOT reach two narrowly-gated CS blocks at all (see the NB below).

This module captures the BUILT CpModel (not its solution) as a stable text
snapshot in EMISSION ORDER -- the ordered variables, constraints and
objective ``(var, coeff)`` terms. It pins the intermediate the refactor
must reproduce, so a contributor move that re-orders constraint emission is
caught at the model layer even when the final solution happens to be the
same.

NB -- HISTORY: both CS blocks below WERE unreachable through ``compose()``
until #0092 restored them:
  * Suspension reification (``cs_contributions._SuspensionReification``) was
    gated on ``len(fixed_voices) == 1`` AND a suspension bonus > 0. Every CS
    solve in generate.py passes TWO fixed voices (subject+answer for CS1,
    subject+cs1 for CS2), so ``susp_active`` was always False in the live
    pipeline. #0092 GENERALISED the gate to ``len(fixed_voices) >= 1`` (suspend
    against the subject, fixed_voices[0]; resolution consonant against every
    other voice), so the block now fires through ``compose()`` -- the
    ``cs_two_voice_suspension`` case below pins that live shape, and
    cs_suspension_two_voice_test.py is the production-reachability proof.
  * The unprepared strong-beat-dissonance price
    (``cs_contributions._StrongBeatDissonanceObj``) fires only when
    ``strong_beat_dissonance_penalty > 0``; #0092 lifted it off 0 in
    data/rules/cs_weights.yaml, so it is now live through ``compose()`` too.
This snapshot harness STILL drives ``solve_pitch_sequence`` DIRECTLY with
crafted contexts -- the model-layer proof instrument localises an emission-
order regression more precisely than the end-to-end ``.note`` guard, and the
single-fixed-voice cases (cs_suspension_reification, cs_strong_beat_dissonance)
remain useful witnesses of the per-voice blocks in isolation.

HOW THE MODEL IS CAPTURED WITHOUT TOUCHING src/
-----------------------------------------------
``solve_pitch_sequence`` builds its ``CpModel`` internally and discards it.
To read the built proto we install (via monkeypatch, test-scope only) a
recording shim over ``solver.cp_model.CpModel`` that remembers the last model
instance it created. The shim is a thin pass-through: it changes no solver
behaviour, it only retains a handle so the test can read ``.Proto()`` after
the solve. No production code is modified.

DETERMINISM VERDICT (see check_model_text_is_deterministic_run_to_run):
  ortools 9.15's ``CpModel.Proto()`` text form (``str(proto)``) is emitted
  in construction order, names variables by the deterministic strings the
  solver assigns (``d_0``, ``susp_rep_3``, ...), and references variables by
  integer creation index -- NO addresses, NO run-varying ids. Building the
  same context twice yields byte-identical text, so it IS a usable golden.

ALWAYS-ON (finding #0094): the golden-comparison case
(``check_model_snapshot_matches_golden``) runs in EVERY plain ``pytest`` /
runtests.cmd invocation -- it builds CpModels only (no full render), so its
cost is acceptable for the default suite, and a contributor constraint-
emission re-order fails the default run, not only under an env var. This
mirrors cs_byte_identity_guard_test.py: the COMPARE is unconditional, only the
REGEN (``check_regenerate_model_snapshot_goldens``) is env-gated. Regenerate
the golden the same way the .note goldens regenerate:
  SERENDA_REGEN_GOLDENS=1 python -m pytest tests/cs_solver_model_snapshot_test.py
"""

import os
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest

from subject_generator import solver as solver_mod
from subject_generator.solver import (
    CounterpointSpec,
    CounterpointWeights,
    FixedVoice,
    MelodicSpec,
    ObjectiveWeights,
    RegisterBounds,
    SolverContext,
    solve_pitch_sequence,
)

GOLDEN_DIR: Path = Path(__file__).resolve().parent / "golden" / "cs_model_snapshot"


# ---------------------------------------------------------------------------
# Recording shim: a test-scope wrapper over the solver's CpModel symbol that
# remembers every model instance it constructs, so the test can read the
# built proto after the solve. Pure pass-through -- no behaviour change.
# ---------------------------------------------------------------------------


class _ModelRecorder:
    """Replaces ``solver.cp_model.CpModel`` for the duration of one solve and
    captures the last-built model. ``solve_pitch_sequence`` constructs exactly
    one model per call, so ``.last`` is that model after the call returns."""

    def __init__(self, real_cls: Any) -> None:
        self._real_cls: Any = real_cls
        self.models: list[Any] = []

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        model: Any = self._real_cls(*args, **kwargs)
        self.models.append(model)
        return model

    @property
    def last(self) -> Any:
        assert self.models, "no CpModel was built -- the shim captured nothing"
        return self.models[-1]


def _capture_model_text(ctx: SolverContext, monkeypatch: pytest.MonkeyPatch) -> str:
    """Solve ``ctx`` and return ``str(model.Proto())`` -- the emission-order
    text of the built CpModel. The monkeypatch is reverted by pytest at the
    end of the test, so no global state leaks between cases."""
    recorder: _ModelRecorder = _ModelRecorder(real_cls=solver_mod.cp_model.CpModel)
    monkeypatch.setattr(solver_mod.cp_model, "CpModel", recorder)
    solve_pitch_sequence(ctx=ctx)
    return str(recorder.last.Proto())


# ---------------------------------------------------------------------------
# Crafted contexts that exercise the two compose()-unreachable CS blocks.
# Each is a small, fully-specified CS-body solve against a moving fixed voice
# so that a held suspension and a sustain-clash both arise.
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SnapshotCase:
    label: str
    ctx: SolverContext

    @property
    def golden_name(self) -> str:
        return f"{self.label}.model.txt"


def _fixed_voice(
    degrees: list[int],
    consonance_only: bool = False,
) -> FixedVoice:
    """A fixed voice over five crotchets whose attacks move under the CS.
    The single-voice cases pass [1, 3, 2, 5, 1] so a prepared-then-dissonant
    held note (a suspension) is licit at a strong index and a fixed attack
    lands DURING a CS sustain (the #0036 target). The two-voice and abort
    cases pass additional voices so the live double-counterpoint shape (and
    an over-constrained empty strong beat) are exercised."""
    durations: list[Fraction] = [Fraction(1)] * 5
    onsets: list[Fraction] = []
    pos: Fraction = Fraction(0)
    for d in durations:
        onsets.append(pos)
        pos += d
    return FixedVoice(
        degrees=degrees,
        durations=durations,
        onsets=onsets,
        distance=7,
        consonance_only=consonance_only,
    )


def _fixed_voice_single() -> FixedVoice:
    """The single moving 'subject' voice the suspension/SBD cases couple
    against (its attacks move under the CS)."""
    return _fixed_voice(degrees=[1, 3, 2, 5, 1])


def _suspension_ctx() -> SolverContext:
    """Single fixed voice + non-zero suspension bonuses => the suspension
    reification block fires (susp_active True; interior strong indices give a
    non-empty susp_indices)."""
    weights: ObjectiveWeights = ObjectiveWeights(
        figure_weight=100,
        ascending_bonus=10,
        span_bonus=0,
        leap_bonus=20,
        stepwise_bonus=15,
    )
    # Mirrors the live data/rules/cs_weights.yaml (60/40), so the snapshot pins
    # the production-relevant model, not an invented one.
    cp_weights: CounterpointWeights = CounterpointWeights(
        contrary_motion_bonus=30,
        strong_beat_dissonance_penalty=0,
        suspension_individual_bonus=40,
        suspension_chain_bonus=60,
    )
    return SolverContext(
        melodic=MelodicSpec(
            mode="major",
            metre=(4, 4),
            harmonic_slots=["I"] * 5,
            inversion_distances=[7],
            durations=[Fraction(1)] * 5,
            zone_onset=Fraction(0),
            strong_indices=[0, 2, 4],
            weak_indices=[1, 3],
            kopfmotiv_intervals=None,
            zone_tag="fortspinnung",
            closing_degrees=None,
            tonic_max_recurrence=99,
            max_leap_diatonic=4,
            contour="mixed",
        ),
        register=RegisterBounds(
            max_span_diatonic=14,
            max_descent_diatonic=7,
        ),
        counterpoint=CounterpointSpec(
            fixed_voices=[_fixed_voice_single()],
            suspension_types=frozenset(),
            variable_intervals=frozenset(),
            stretto_offsets=None,
        ),
        objective_weights=weights,
        counterpoint_weights=cp_weights,
        time_limit_ms=2000,
    )


def _strong_beat_dissonance_ctx() -> SolverContext:
    """Single fixed voice + non-zero strong_beat_dissonance_penalty => the
    unprepared strong-beat-dissonance price block fires. A dotted-crotchet
    sustain at note 0 means the fixed voice's beat-1 attack lands inside it
    (the D013 offset Step 2 misses)."""
    durations: list[Fraction] = [
        Fraction(3, 2), Fraction(1, 2), Fraction(1), Fraction(1), Fraction(1),
    ]  # onsets 0, 1.5, 2, 3, 4; fixed attack at 1.0 sounds under CS note 0
    weights: ObjectiveWeights = ObjectiveWeights(
        figure_weight=100,
        ascending_bonus=10,
        span_bonus=0,
        leap_bonus=20,
        stepwise_bonus=15,
    )
    cp_weights: CounterpointWeights = CounterpointWeights(
        contrary_motion_bonus=30,
        strong_beat_dissonance_penalty=25,
        suspension_individual_bonus=0,
        suspension_chain_bonus=0,
    )
    return SolverContext(
        melodic=MelodicSpec(
            mode="major",
            metre=(4, 4),
            harmonic_slots=["I"] * 5,
            inversion_distances=[7],
            durations=durations,
            zone_onset=Fraction(0),
            strong_indices=[0, 2, 4],
            weak_indices=[1, 3],
            kopfmotiv_intervals=None,
            zone_tag="fortspinnung",
            closing_degrees=None,
            tonic_max_recurrence=99,
            max_leap_diatonic=4,
            contour="mixed",
        ),
        register=RegisterBounds(
            max_span_diatonic=14,
            max_descent_diatonic=7,
        ),
        counterpoint=CounterpointSpec(
            fixed_voices=[_fixed_voice_single()],
            suspension_types=frozenset(),
            variable_intervals=frozenset(),
            stretto_offsets=None,
        ),
        objective_weights=weights,
        counterpoint_weights=cp_weights,
        time_limit_ms=2000,
    )


def _double_counterpoint_ctx() -> SolverContext:
    """TWO moving fixed voices -- the live compose() shape (subject+answer for
    CS1, subject+cs1 for CS2). The pre-existing snapshot cases use ONE fixed
    voice; this closes the witness gap (spec sec 1). The parallel-perfect
    avoidance block (Step 8) iterates over EVERY fixed voice and emits a
    per-voice forbidden-assignments table, so two moving voices produce
    strictly more forbidden tables than one -- the reachability proof below."""
    weights: ObjectiveWeights = ObjectiveWeights(
        figure_weight=100,
        ascending_bonus=10,
        span_bonus=0,
        leap_bonus=20,
        stepwise_bonus=15,
    )
    cp_weights: CounterpointWeights = CounterpointWeights(
        contrary_motion_bonus=30,
        strong_beat_dissonance_penalty=0,
        suspension_individual_bonus=0,
        suspension_chain_bonus=0,
    )
    return SolverContext(
        melodic=MelodicSpec(
            mode="major",
            metre=(4, 4),
            harmonic_slots=["I"] * 5,
            inversion_distances=[7],
            durations=[Fraction(1)] * 5,
            zone_onset=Fraction(0),
            strong_indices=[0, 2, 4],
            weak_indices=[1, 3],
            kopfmotiv_intervals=None,
            zone_tag="fortspinnung",
            closing_degrees=None,
            tonic_max_recurrence=99,
            max_leap_diatonic=4,
            contour="mixed",
        ),
        register=RegisterBounds(
            max_span_diatonic=14,
            max_descent_diatonic=7,
        ),
        counterpoint=CounterpointSpec(
            fixed_voices=[
                _fixed_voice(degrees=[1, 3, 2, 5, 1]),
                _fixed_voice(degrees=[5, 1, 4, 2, 5]),
            ],
            suspension_types=frozenset(),
            variable_intervals=frozenset(),
            stretto_offsets=None,
        ),
        objective_weights=weights,
        counterpoint_weights=cp_weights,
        time_limit_ms=2000,
    )


def _two_voice_suspension_ctx() -> SolverContext:
    """TWO moving fixed voices AND non-zero suspension bonuses -- the LIVE
    double-counterpoint suspension shape (#0092). Before #0092 the reification
    was gated on len(fixed_voices)==1, so it was dead through compose(); now it
    suspends against the SUBJECT (fixed_voices[0]) and requires the resolution
    consonant against every OTHER fixed voice too. This case pins the
    additional per-other-voice resolution-consonance AllowedAssignments the
    single-fixed-voice suspension case (_suspension_ctx) cannot emit -- so the
    #0094 always-on gate tracks the new constraints' emission order. The subject
    (voice 0) moves under the held CS so a prepared suspension is licit; the
    answer (voice 1) is a second moving voice whose resolution-consonance the
    new block enforces."""
    weights: ObjectiveWeights = ObjectiveWeights(
        figure_weight=100,
        ascending_bonus=10,
        span_bonus=0,
        leap_bonus=20,
        stepwise_bonus=15,
    )
    # Mirrors the live data/rules/cs_weights.yaml (60/40 + SBD 25 after #0092).
    cp_weights: CounterpointWeights = CounterpointWeights(
        contrary_motion_bonus=30,
        strong_beat_dissonance_penalty=25,
        suspension_individual_bonus=40,
        suspension_chain_bonus=60,
    )
    return SolverContext(
        melodic=MelodicSpec(
            mode="major",
            metre=(4, 4),
            harmonic_slots=["I"] * 5,
            inversion_distances=[7],
            durations=[Fraction(1)] * 5,
            zone_onset=Fraction(0),
            strong_indices=[0, 2, 4],
            weak_indices=[1, 3],
            kopfmotiv_intervals=None,
            zone_tag="fortspinnung",
            closing_degrees=None,
            tonic_max_recurrence=99,
            max_leap_diatonic=4,
            contour="mixed",
        ),
        register=RegisterBounds(
            max_span_diatonic=14,
            max_descent_diatonic=7,
        ),
        counterpoint=CounterpointSpec(
            fixed_voices=[
                _fixed_voice(degrees=[1, 5, 6, 6, 1]),
                _fixed_voice(degrees=[3, 3, 4, 4, 3]),
            ],
            suspension_types=frozenset(),
            variable_intervals=frozenset(),
            stretto_offsets=None,
        ),
        objective_weights=weights,
        counterpoint_weights=cp_weights,
        time_limit_ms=2000,
    )


def _line_span_ctx() -> SolverContext:
    """``line_span_excess_penalty>0`` AND ``global_pl_bounds`` set so the
    running-global span (``eff_min``/``eff_max``) is what the line-span cost
    measures, distinct from this zone's local ``pl_min``/``pl_max`` (Step 7b /
    block H). The soft target is deliberately tiny so the excess var is born.
    Exercises the eff_*-vs-pl_* split the single-voice cases never reach."""
    weights: ObjectiveWeights = ObjectiveWeights(
        figure_weight=100,
        ascending_bonus=10,
        span_bonus=0,
        leap_bonus=20,
        stepwise_bonus=15,
        # Non-zero so block H emits the line-span excess term; tiny target so
        # the excess upper bound is positive and the var is created. line_span_*
        # STAYS on ObjectiveWeights (block H is voice-agnostic, not CS).
        line_span_excess_penalty=50,
        line_span_soft_target=2,
    )
    cp_weights: CounterpointWeights = CounterpointWeights(
        contrary_motion_bonus=30,
        strong_beat_dissonance_penalty=0,
        suspension_individual_bonus=0,
        suspension_chain_bonus=0,
    )
    return SolverContext(
        melodic=MelodicSpec(
            mode="major",
            metre=(4, 4),
            harmonic_slots=["I"] * 5,
            inversion_distances=[7],
            durations=[Fraction(1)] * 5,
            zone_onset=Fraction(0),
            strong_indices=[0, 2, 4],
            weak_indices=[1, 3],
            kopfmotiv_intervals=None,
            zone_tag="fortspinnung",
            closing_degrees=None,
            tonic_max_recurrence=99,
            max_leap_diatonic=4,
            contour="mixed",
        ),
        register=RegisterBounds(
            max_span_diatonic=14,
            max_descent_diatonic=7,
            # global_pl_bounds set => eff_min/eff_max materialise as the running
            # global span the line-span cost reads instead of pl_min/pl_max.
            global_pl_bounds=(-2, 4),
        ),
        counterpoint=CounterpointSpec(
            fixed_voices=[_fixed_voice_single()],
            suspension_types=frozenset(),
            variable_intervals=frozenset(),
            stretto_offsets=None,
        ),
        objective_weights=weights,
        counterpoint_weights=cp_weights,
        time_limit_ms=2000,
    )


def _stretto_ctx() -> SolverContext:
    """``stretto_offsets`` set => the stretto-compatibility block (Step 8b)
    fires, forbidding parallel perfects between the CS and the incoming
    subject entry shifted by the offset. Adds forbidden-assignment tables the
    non-stretto cases do not have -- the reachability proof below."""
    weights: ObjectiveWeights = ObjectiveWeights(
        figure_weight=100,
        ascending_bonus=10,
        span_bonus=0,
        leap_bonus=20,
        stepwise_bonus=15,
    )
    cp_weights: CounterpointWeights = CounterpointWeights(
        contrary_motion_bonus=30,
        strong_beat_dissonance_penalty=0,
        suspension_individual_bonus=0,
        suspension_chain_bonus=0,
    )
    return SolverContext(
        melodic=MelodicSpec(
            mode="major",
            metre=(4, 4),
            harmonic_slots=["I"] * 5,
            inversion_distances=[7],
            durations=[Fraction(1)] * 5,
            zone_onset=Fraction(0),
            strong_indices=[0, 2, 4],
            weak_indices=[1, 3],
            kopfmotiv_intervals=None,
            zone_tag="fortspinnung",
            closing_degrees=None,
            tonic_max_recurrence=99,
            max_leap_diatonic=4,
            contour="mixed",
        ),
        register=RegisterBounds(
            max_span_diatonic=14,
            max_descent_diatonic=7,
        ),
        counterpoint=CounterpointSpec(
            fixed_voices=[_fixed_voice_single()],
            suspension_types=frozenset(),
            variable_intervals=frozenset(),
            # One stretto entry a crotchet in: the incoming subject overlaps
            # the CS, so the block emits parallel-perfect forbidden pairs.
            stretto_offsets=[Fraction(1)],
        ),
        objective_weights=weights,
        counterpoint_weights=cp_weights,
        time_limit_ms=2000,
    )


def _abort_ctx() -> SolverContext:
    """Over-constrained fixed voices: two consonance-only voices at degrees 4
    and 5 sounding together leave NO CS degree consonant with both at the
    strong beats, so Step 2's strong-beat consonance gate empties and
    ``solve_pitch_sequence`` returns None (the exact early-out the 4a-2 ABORT
    sentinel replaces). This is build-deterministic -- the empty allowed set
    is a property of the model build, not of solver search -- so the None is
    reproducible (spec sec 7.5 #5: abort<->return-None proven, not asserted)."""
    weights: ObjectiveWeights = ObjectiveWeights(
        figure_weight=100,
        ascending_bonus=10,
        span_bonus=0,
        leap_bonus=20,
        stepwise_bonus=15,
    )
    cp_weights: CounterpointWeights = CounterpointWeights(
        contrary_motion_bonus=30,
        strong_beat_dissonance_penalty=0,
        suspension_individual_bonus=0,
        suspension_chain_bonus=0,
    )
    return SolverContext(
        melodic=MelodicSpec(
            mode="major",
            metre=(4, 4),
            harmonic_slots=["I"] * 5,
            inversion_distances=[7],
            durations=[Fraction(1)] * 5,
            zone_onset=Fraction(0),
            strong_indices=[0, 2, 4],
            weak_indices=[1, 3],
            kopfmotiv_intervals=None,
            zone_tag="fortspinnung",
            closing_degrees=None,
            tonic_max_recurrence=99,
            max_leap_diatonic=4,
            contour="mixed",
        ),
        register=RegisterBounds(
            max_span_diatonic=14,
            max_descent_diatonic=7,
        ),
        counterpoint=CounterpointSpec(
            fixed_voices=[
                _fixed_voice(degrees=[4, 4, 4, 4, 4], consonance_only=True),
                _fixed_voice(degrees=[5, 5, 5, 5, 5], consonance_only=True),
            ],
            suspension_types=frozenset(),
            variable_intervals=frozenset(),
            stretto_offsets=None,
        ),
        objective_weights=weights,
        counterpoint_weights=cp_weights,
        time_limit_ms=2000,
    )


SNAPSHOT_CASES: tuple[SnapshotCase, ...] = (
    SnapshotCase(label="cs_suspension_reification", ctx=_suspension_ctx()),
    SnapshotCase(label="cs_strong_beat_dissonance", ctx=_strong_beat_dissonance_ctx()),
    SnapshotCase(label="cs_double_counterpoint", ctx=_double_counterpoint_ctx()),
    SnapshotCase(
        label="cs_two_voice_suspension", ctx=_two_voice_suspension_ctx(),
    ),
    SnapshotCase(label="cs_line_span", ctx=_line_span_ctx()),
    SnapshotCase(label="cs_stretto", ctx=_stretto_ctx()),
)

# The abort case is NOT a golden-snapshot case: it returns None at Step 2, so
# it builds only a partial model. Its proof is the None return itself
# (check_abort_context_returns_none), not an emission-order golden.
_ABORT_CASE: SnapshotCase = SnapshotCase(label="cs_abort", ctx=_abort_ctx())


def _golden_path(case: SnapshotCase) -> Path:
    return GOLDEN_DIR / case.golden_name


# ---------------------------------------------------------------------------
# Reachability proof: the crafted contexts actually trigger the two blocks.
# Falsifiable -- it asserts the block's signature variable names appear in the
# captured model text. If a refactor renamed or dropped those vars, this
# fails, flagging that the snapshot no longer exercises the intended block.
# ---------------------------------------------------------------------------


def check_suspension_block_is_exercised(monkeypatch: pytest.MonkeyPatch) -> None:
    case: SnapshotCase = SNAPSHOT_CASES[0]
    text: str = _capture_model_text(ctx=case.ctx, monkeypatch=monkeypatch)
    # The reification block names its reified-repeat bools "susp_rep_{k}" and
    # the held-consonance bools "susp_cons_{k}". Their presence proves the
    # block (gated on len(fixed_voices)==1 AND a suspension bonus>0) fired --
    # a path compose() never reaches.
    assert "susp_rep_" in text, (
        "the suspension reification block did not fire for the crafted "
        "single-fixed-voice + suspension-bonus context; the snapshot is not "
        "exercising the compose()-unreachable suspension path it exists for"
    )
    assert "susp_cons_" in text


def check_two_voice_suspension_block_is_exercised(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """#0092: the reification fires for the LIVE two-fixed-voice shape (it was
    gated on len(fixed_voices)==1 before #0092, so this path was dead through
    compose()). The two-voice case emits the SAME susp_rep_/susp_cons_ bools as
    the single-voice case PLUS a per-other-voice resolution-consonance
    AllowedAssignments at each suspension index, so it carries strictly more
    constraints than the single-voice suspension case -- the proof the second
    fixed voice's suspension handling fired."""
    two_voice_text: str = _capture_model_text(
        ctx=_case_by_label(label="cs_two_voice_suspension").ctx,
        monkeypatch=monkeypatch,
    )
    one_voice_text: str = _capture_model_text(
        ctx=_case_by_label(label="cs_suspension_reification").ctx,
        monkeypatch=monkeypatch,
    )
    assert "susp_rep_" in two_voice_text, (
        "the suspension reification did not fire for the LIVE two-fixed-voice "
        "shape -- the #0092 generalisation (len>=1, suspend against the "
        "subject) is not in effect"
    )
    assert two_voice_text.count("constraints {") > one_voice_text.count(
        "constraints {",
    ), (
        "the two-fixed-voice suspension case did not emit more constraints "
        "than the single-fixed-voice case -- the per-other-voice "
        "resolution-consonance constraint the #0092 generalisation adds for "
        "the second fixed voice did not fire"
    )


def check_strong_beat_dissonance_block_is_exercised(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    case: SnapshotCase = SNAPSHOT_CASES[1]
    text: str = _capture_model_text(ctx=case.ctx, monkeypatch=monkeypatch)
    # The #0036 price block names its bools "sbd_{vi}_{j}_{k}_{class}" and
    # "sbd_pay_...". Their presence proves the block (gated on
    # strong_beat_dissonance_penalty>0) fired -- dead through compose().
    assert "sbd_" in text, (
        "the strong-beat-dissonance price block did not fire for the crafted "
        "sustain context; the snapshot is not exercising the #0036 path"
    )


def _case_by_label(label: str) -> SnapshotCase:
    """Resolve a snapshot case by label so the reachability checks survive a
    reordering of SNAPSHOT_CASES (they target a block, not a list position)."""
    matches: list[SnapshotCase] = [c for c in SNAPSHOT_CASES if c.label == label]
    assert len(matches) == 1, f"expected exactly one case labelled {label!r}"
    return matches[0]


# The proto renders an add_forbidden_assignments table as a `table` constraint
# carrying `negated: true`. Counting that marker localises the parallel-perfect
# avoidance / stretto emission without depending on a per-voice variable name.
_FORBIDDEN_TABLE_MARKER: str = "negated: true"


def check_double_counterpoint_emits_two_voice_forbidden_tables(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Spec sec 1 proof column: TWO-voice add_forbidden_assignments in the
    double-counterpoint case. The parallel-perfect avoidance block (Step 8)
    emits one forbidden-assignments table per moving fixed voice, so the
    two-voice model carries strictly more forbidden tables than the
    one-voice suspension case -- proving the SECOND voice's block fired."""
    two_voice_text: str = _capture_model_text(
        ctx=_case_by_label(label="cs_double_counterpoint").ctx,
        monkeypatch=monkeypatch,
    )
    one_voice_text: str = _capture_model_text(
        ctx=_case_by_label(label="cs_suspension_reification").ctx,
        monkeypatch=monkeypatch,
    )
    two_voice_tables: int = two_voice_text.count(_FORBIDDEN_TABLE_MARKER)
    one_voice_tables: int = one_voice_text.count(_FORBIDDEN_TABLE_MARKER)
    assert two_voice_tables > one_voice_tables, (
        "the double-counterpoint case did not emit more forbidden-assignment "
        f"tables ({two_voice_tables}) than the single-fixed-voice case "
        f"({one_voice_tables}); the second fixed voice's parallel-perfect "
        "avoidance block did not fire -- the snapshot is not exercising the "
        "live two-fixed-voice shape it was added for"
    )


def check_line_span_eff_bounds_distinct_from_local(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Spec sec 1 proof column: eff_min/eff_max distinct from pl_min/pl_max in
    the line-span case. global_pl_bounds materialises the running-global span
    vars (eff_min/eff_max); the local-zone span vars (pl_min/pl_max) coexist;
    and line_span_excess_penalty>0 with a tiny target creates the cost var.
    All four named vars present proves block H read the global span, not the
    local one -- the eff_*-vs-pl_* split the single-voice cases never reach."""
    text: str = _capture_model_text(
        ctx=_case_by_label(label="cs_line_span").ctx, monkeypatch=monkeypatch,
    )
    assert 'name: "eff_min"' in text and 'name: "eff_max"' in text, (
        "eff_min/eff_max not emitted for the line-span case; global_pl_bounds "
        "did not materialise the running-global span vars block H reads"
    )
    assert 'name: "pl_min"' in text and 'name: "pl_max"' in text, (
        "pl_min/pl_max not emitted; the local-zone span vars block H must be "
        "DISTINCT from are missing -- the eff_*-vs-pl_* split is not exercised"
    )
    assert 'name: "line_span_excess"' in text, (
        "line_span_excess not emitted; block H's relaxable line-span cost did "
        "not fire (penalty>0 with a tiny soft target should create the var)"
    )


def check_stretto_emits_forbidden_tables(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Spec sec 1 proof column: stretto forbidden-assignments in the stretto
    case. Step 8b forbids parallel perfects between the CS and the incoming
    subject entry shifted by the offset, so a context WITH stretto_offsets
    carries strictly more forbidden tables than the same shape without."""
    stretto_text: str = _capture_model_text(
        ctx=_case_by_label(label="cs_stretto").ctx, monkeypatch=monkeypatch,
    )
    no_stretto_text: str = _capture_model_text(
        ctx=_case_by_label(label="cs_suspension_reification").ctx,
        monkeypatch=monkeypatch,
    )
    stretto_tables: int = stretto_text.count(_FORBIDDEN_TABLE_MARKER)
    no_stretto_tables: int = no_stretto_text.count(_FORBIDDEN_TABLE_MARKER)
    assert stretto_tables > no_stretto_tables, (
        "the stretto case did not emit more forbidden-assignment tables "
        f"({stretto_tables}) than the no-stretto case ({no_stretto_tables}); "
        "the stretto-compatibility block (Step 8b) did not fire -- the "
        "snapshot is not exercising the stretto_offsets shape it was added for"
    )


def check_abort_context_returns_none() -> None:
    """Spec sec 7.5 #5: the over-constrained ``cs_abort`` context returns None.
    Two consonance-only fixed voices a fourth apart empty Step 2's strong-beat
    consonance gate, so solve_pitch_sequence early-returns None at build time.
    This pins the abort<->return-None equivalence the 4a-2 ABORT sentinel must
    preserve. Falsifiable: a feasible context here would make it fail."""
    result: tuple[list[int], list[int]] | None = solve_pitch_sequence(
        ctx=_ABORT_CASE.ctx,
    )
    assert result is None, (
        "the cs_abort context was expected to be infeasible (over-constrained "
        "fixed voices empty Step 2's strong-beat consonance gate) but "
        f"solve_pitch_sequence returned {result!r}; the abort path the 4a-2 "
        "ABORT sentinel replaces is no longer exercised"
    )


# ---------------------------------------------------------------------------
# Determinism verdict: build the SAME context twice and assert the captured
# model text is byte-identical. This is the claim 7.5 #1 demands settled --
# that ortools' model emission is reproducible run-to-run, so the text is a
# usable finer-grained golden than the .note. Always runs (cheap, no golden).
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("case", SNAPSHOT_CASES, ids=lambda c: c.label)
def check_model_text_is_deterministic_run_to_run(
    case: SnapshotCase, monkeypatch: pytest.MonkeyPatch,
) -> None:
    first: str = _capture_model_text(ctx=case.ctx, monkeypatch=monkeypatch)
    second: str = _capture_model_text(ctx=case.ctx, monkeypatch=monkeypatch)
    assert first == second, (
        f"{case.label}: the built CpModel text differs between two builds of "
        f"the SAME context -- ortools model emission is NOT deterministic "
        f"run-to-run here, so str(model.Proto()) cannot be a stable golden. "
        f"Fall back to the .note guard (cs_byte_identity_guard_test.py)."
    )
    # Sanity: the text is non-trivial and carries the emission-order markers a
    # golden relies on (named vars + ordered constraints), not an empty proto.
    assert "variables {" in first and "constraints {" in first, (
        f"{case.label}: captured proto text lacks variables/constraints "
        f"sections -- the recorder captured the wrong (empty) model"
    )


# ---------------------------------------------------------------------------
# Golden snapshot comparison -- ALWAYS-ON (finding #0094). The order golden is
# the finer-grained proof instrument for the contributor refactor: if a CS
# block moves and changes constraint EMISSION ORDER (even with identical final
# bytes), this golden fails where the .note guard might not. It builds CpModels
# only (no full render) so it is cheap enough to run in the default suite,
# matching the cs_byte_identity_guard_test.py convention: the COMPARE runs
# unconditionally, only the REGEN is env-gated. This makes a contributor
# re-order fail a plain ``pytest`` / runtests.cmd run, not only under
# ``SERENDA_MODEL_SNAPSHOT=1``.
# ---------------------------------------------------------------------------


def _assert_text_matches_golden(case: SnapshotCase, text: str) -> None:
    """Compare a captured (or perturbed) model text against ``case``'s committed
    golden, asserting exact equality. This is the SINGLE comparison path the
    always-on guard and the falsifiability self-test below both drive (A007), so
    the self-test proves the guard the DEFAULT suite runs -- not a private
    re-implementation of it."""
    golden: Path = _golden_path(case)
    assert golden.exists(), (
        f"{case.label}: model-snapshot golden {golden} is missing. Generate "
        f"it with SERENDA_REGEN_GOLDENS=1 "
        f"python -m pytest tests/cs_solver_model_snapshot_test.py"
    )
    expected: str = golden.read_text(encoding="utf-8")
    assert text == expected, (
        f"{case.label}: the built CpModel changed -- the constraint/objective "
        f"emission no longer matches tests/golden/cs_model_snapshot/"
        f"{case.golden_name}. If a contributor refactor RE-ORDERED CS "
        f"constraint emission, that is the regression this golden exists to "
        f"catch -- fix the refactor. If the change is intended and reviewed, "
        f"regenerate with SERENDA_REGEN_GOLDENS=1 in the SAME commit."
    )


def check_regenerate_model_snapshot_goldens(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """(Re)write every model-snapshot golden. Env-gated like the .note guard's
    regen case so a normal run never rewrites a golden -- only an explicit
    ``SERENDA_REGEN_GOLDENS=1`` does, in the SAME commit as an intended,
    reviewed model change."""
    if not os.environ.get("SERENDA_REGEN_GOLDENS"):
        pytest.skip("set SERENDA_REGEN_GOLDENS=1 to (re)write the model goldens")
    GOLDEN_DIR.mkdir(parents=True, exist_ok=True)
    for case in SNAPSHOT_CASES:
        text: str = _capture_model_text(ctx=case.ctx, monkeypatch=monkeypatch)
        _golden_path(case).write_text(text, encoding="utf-8", newline="\n")


@pytest.mark.parametrize("case", SNAPSHOT_CASES, ids=lambda c: c.label)
def check_model_snapshot_matches_golden(
    case: SnapshotCase, monkeypatch: pytest.MonkeyPatch,
) -> None:
    text: str = _capture_model_text(ctx=case.ctx, monkeypatch=monkeypatch)
    _assert_text_matches_golden(case=case, text=text)


# ---------------------------------------------------------------------------
# Falsifiability fixture (CLAUDE.md: a validator ships with a fixture it must
# reject; finding #0094: the gate must BITE BY DEFAULT). This drives the EXACT
# comparison path the always-on guard runs (``_assert_text_matches_golden``)
# against a deliberately RE-ORDERED model text and asserts it raises. Because
# the comparison reads the committed golden from disk and is itself unguarded,
# a passing self-test here proves a contributor constraint-emission re-order
# would FAIL a plain ``pytest`` run -- the structural guarantee #0094 demands.
# A snapshot that cannot fail proves nothing.
# ---------------------------------------------------------------------------


def _reorder_two_constraints(text: str) -> str:
    """Swap two adjacent ``constraints {`` blocks in proto text -- a faithful
    stand-in for a contributor moving one CS constraint past another (the exact
    emission-order regression the golden exists to catch). Returns text that
    differs from ``text`` only by that re-order."""
    marker: str = "constraints {"
    blocks: list[int] = [
        i for i, line in enumerate(text.splitlines()) if line.strip().startswith(marker)
    ]
    assert len(blocks) >= 2, (
        "captured model text has fewer than two constraint blocks to swap -- "
        "cannot stage an emission-order re-order for the falsifiability fixture"
    )
    lines: list[str] = text.splitlines()
    first_start: int = blocks[0]
    second_start: int = blocks[1]
    second_end: int = blocks[2] if len(blocks) > 2 else len(lines)
    head: list[str] = lines[:first_start]
    block_one: list[str] = lines[first_start:second_start]
    block_two: list[str] = lines[second_start:second_end]
    tail: list[str] = lines[second_end:]
    reordered: list[str] = head + block_two + block_one + tail
    return "\n".join(reordered)


def check_default_gate_rejects_a_reordered_model(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    case: SnapshotCase = SNAPSHOT_CASES[0]
    text: str = _capture_model_text(ctx=case.ctx, monkeypatch=monkeypatch)
    # Sanity: the unperturbed capture matches the committed golden -- i.e. the
    # always-on guard is GREEN before we perturb, so the rejection below is
    # attributable to the re-order and not to a stale golden.
    _assert_text_matches_golden(case=case, text=text)
    reordered: str = _reorder_two_constraints(text=text)
    assert reordered != text, (
        "swapping two constraint blocks produced identical text -- the snapshot "
        "is order-INSENSITIVE and the default gate would not catch a CS "
        "constraint-emission re-order, the exact regression it exists to flag"
    )
    # Feed the re-ordered text through the SAME comparison the default suite
    # runs. It must reject it -- proving the gate bites without SERENDA_MODEL_
    # SNAPSHOT=1, against the committed golden, in a plain pytest run.
    with pytest.raises(AssertionError):
        _assert_text_matches_golden(case=case, text=reordered)
