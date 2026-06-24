"""Falsifiability fixture for the Wave-4b contributor relocation.

The model-snapshot golden (``cs_solver_model_snapshot_test.py``) exists to catch
a contributor MOVE that re-orders CP-SAT emission. This module is its
falsifiability proof (CLAUDE.md: a validator ships with a fixture it must
reject): it deliberately swaps two ADJACENT contributors in a COPY of
``solver._CONTRIBUTORS`` and asserts the built model text CHANGES. If the swap
did NOT change the model, the snapshot would be order-insensitive and could not
catch the exact regression Wave 4b risks -- a CS contributor relocated to the
wrong list position.

The swap target is idx 23 (``_StrongBeatDissonanceObj``) and idx 24
(``_SuspensionRewardObj``) -- the two trailing CS objective contributors named
in the spec. A context that fires BOTH (a single fixed voice with non-zero
suspension bonuses AND a non-zero strong-beat-dissonance penalty) is required:
swapping two blocks that emit nothing would be invisible. The test proves
  * the REAL list builds the same model as itself (control: green), and
  * the SWAPPED list builds a DIFFERENT model (the snapshot catches a reorder).

The real ``_CONTRIBUTORS`` is never mutated: the swap is applied to a COPY
installed by monkeypatch for one solve and reverted by pytest, so the live
order the production goldens pin stays untouched.
"""

from fractions import Fraction
from typing import Any

import pytest

from subject_generator import solver as solver_mod
from subject_generator.solver import (
    CounterpointSpec,
    CounterpointWeights,
    FixedVoice,
    MelodicSpec,
    ModelContribution,
    ObjectiveWeights,
    RegisterBounds,
    SolverContext,
    solve_pitch_sequence,
)

# The two adjacent contributors swapped to prove the snapshot is order-sensitive.
_SWAP_LO: int = 23
_SWAP_HI: int = 24


class _ModelRecorder:
    """Captures every ``CpModel`` the solver builds so the test can read the
    built proto after the solve. Pure pass-through -- no behaviour change.
    Mirrors the recorder in ``cs_solver_model_snapshot_test.py``."""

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
    recorder: _ModelRecorder = _ModelRecorder(real_cls=solver_mod.cp_model.CpModel)
    monkeypatch.setattr(solver_mod.cp_model, "CpModel", recorder)
    solve_pitch_sequence(ctx=ctx)
    return str(recorder.last.Proto())


def _fixed_voice(degrees: list[int]) -> FixedVoice:
    durations: list[Fraction] = [Fraction(1)] * 5
    onsets: list[Fraction] = []
    pos: Fraction = Fraction(0)
    for _ in durations:
        onsets.append(pos)
        pos += Fraction(1)
    return FixedVoice(
        degrees=degrees,
        durations=durations,
        onsets=onsets,
        distance=7,
    )


def _both_blocks_ctx() -> SolverContext:
    """A single-fixed-voice CS solve that fires BOTH idx 23 (the strong-beat
    dissonance price, penalty>0) AND idx 24 (the suspension reward, suspension
    bonuses>0 -> idx 1 reifies a non-empty ``rep_bool``). With both blocks
    emitting, a 23<->24 swap re-orders real constraint emission and the model
    text changes. A dotted-crotchet sustain at note 0 puts the fixed voice's
    beat-1 attack inside a CS sustain (the #0036 D013 offset idx 23 prices)."""
    durations: list[Fraction] = [
        Fraction(3, 2), Fraction(1, 2), Fraction(1), Fraction(1), Fraction(1),
    ]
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
        suspension_individual_bonus=40,
        suspension_chain_bonus=60,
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
            fixed_voices=[_fixed_voice(degrees=[1, 3, 2, 5, 1])],
            suspension_types=frozenset(),
            variable_intervals=frozenset(),
            stretto_offsets=None,
        ),
        objective_weights=weights,
        counterpoint_weights=cp_weights,
        time_limit_ms=2000,
    )


def check_both_target_blocks_actually_fire(monkeypatch: pytest.MonkeyPatch) -> None:
    """Precondition for the swap proof: the chosen context must make BOTH
    swapped blocks emit, or the swap would be invisible and prove nothing.
    Asserts the signature bools of idx 23 (``sbd_``) and idx 24 (``susp_rep_``,
    reified by idx 1 and rewarded by idx 24) are both present."""
    text: str = _capture_model_text(ctx=_both_blocks_ctx(), monkeypatch=monkeypatch)
    assert "sbd_" in text, (
        "idx 23 (_StrongBeatDissonanceObj) did not fire for the reorder "
        "fixture context; the 23<->24 swap would be invisible"
    )
    assert "susp_rep_" in text, (
        "idx 24's suspension reward has no rep_bool to reward (idx 1 did not "
        "reify a suspension); the 23<->24 swap would be invisible"
    )


def check_real_list_is_deterministic(monkeypatch: pytest.MonkeyPatch) -> None:
    """Control: the REAL ``_CONTRIBUTORS`` order builds the same model twice.
    This is the green half -- the real list must stay stable for the swapped
    list's difference to mean 'the swap changed it', not 'the build is noisy'."""
    first: str = _capture_model_text(ctx=_both_blocks_ctx(), monkeypatch=monkeypatch)
    second: str = _capture_model_text(ctx=_both_blocks_ctx(), monkeypatch=monkeypatch)
    assert first == second, (
        "the real _CONTRIBUTORS order built two different models for the same "
        "context -- the build is non-deterministic, so the swap proof below "
        "cannot attribute a difference to the reorder"
    )


def check_swapping_two_contributors_changes_the_model(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The falsifiability proof: swapping idx 23 and idx 24 in a COPY of
    ``_CONTRIBUTORS`` produces a DIFFERENT built model than the real order.
    RED on the swap is the whole point -- it shows the model-snapshot golden
    actually catches a contributor-emission reorder (the Wave-4b risk). If this
    assertion ever passes-through (swap == real), the snapshot is
    order-INSENSITIVE and proves nothing."""
    ctx: SolverContext = _both_blocks_ctx()
    real_text: str = _capture_model_text(ctx=ctx, monkeypatch=monkeypatch)

    real_list: list[ModelContribution] = solver_mod._CONTRIBUTORS
    assert len(real_list) > _SWAP_HI, (
        f"_CONTRIBUTORS has {len(real_list)} entries; cannot swap idx "
        f"{_SWAP_LO}/{_SWAP_HI}"
    )
    swapped_list: list[ModelContribution] = list(real_list)
    swapped_list[_SWAP_LO], swapped_list[_SWAP_HI] = (
        swapped_list[_SWAP_HI], swapped_list[_SWAP_LO],
    )
    # Sanity: the swap actually changed the order (the two entries differ).
    assert type(swapped_list[_SWAP_LO]) is not type(real_list[_SWAP_LO]), (
        "the two swapped contributors are the same type -- the swap is a no-op"
    )
    monkeypatch.setattr(solver_mod, "_CONTRIBUTORS", swapped_list)
    swapped_text: str = _capture_model_text(ctx=ctx, monkeypatch=monkeypatch)

    assert swapped_text != real_text, (
        "swapping contributors idx 23 (_StrongBeatDissonanceObj) and idx 24 "
        "(_SuspensionRewardObj) produced an IDENTICAL built model -- the "
        "constraint-emission snapshot is order-INSENSITIVE and would NOT catch "
        "a CS contributor relocated to the wrong list position, the exact "
        "regression the Wave-4b model-snapshot golden exists to flag"
    )
