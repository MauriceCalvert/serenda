"""#0092 -- the countersubject suspension reification fires in PRODUCTION.

WHY THIS EXISTS
---------------
Before #0092 the suspension reification block was gated on
``len(fixed_voices) == 1``, but every live countersubject solve passes TWO
fixed voices (subject+answer for CS1, subject+cs1 for CS2), so the block was
dead through ``compose()`` -- the model-snapshot harness reached it only by
driving ``solve_pitch_sequence`` with a crafted SINGLE-fixed-voice context.
Bob ruled RESTORE (workflow/findings/0092): a countersubject with zero
suspensions, and a cadence with no leaning dissonance, is species-one
competence -- correct verticals, no pull.

This module is the production-reachability proof the model-snapshot harness
structurally cannot give. It drives:
  1. ``solve_pitch_sequence`` with the LIVE two-fixed-voice shape and asserts
     the reification's signature vars (``susp_rep_``/``susp_cons_``) appear --
     a path the old ``len==1`` gate made unreachable.
  2. ``compose``-equivalent generation (``imitative.generate_pair``) for the
     finding's cited golden (invention seed 7) and the cadential fugue, and
     asserts the engraved countersubject carries a real prepared+resolved
     suspension (a held note dissonant on the beat, stepping DOWN to a
     consonance), with the fugue's landing in the cadence region.

FALSIFIABILITY (CLAUDE.md: a validator ships with a fixture it must reject)
--------------------------------------------------------------------------
``check_two_voice_suspension_vars_absent_when_bonus_zero`` drives the SAME
two-fixed-voice context with the suspension bonuses at 0 and asserts the
``susp_rep_`` vars are ABSENT -- proving the vars in check (1) are produced by
the LIVE bonus, not always emitted. ``check_invention_seed7_suspension_dies_
without_reification`` re-solves the cited invention with the suspension bonuses
forced to 0 and asserts NO suspension survives -- the fixture that fails if the
feature is ever turned back off (a validator that never fails proves nothing).
"""

import logging
from fractions import Fraction
from typing import Any

import pytest

from brief.brief_resolver import resolve
from composition_model import get_model
from driver import AFFECTS_DIR, GENRES_DIR
from subject_generator import solver as solver_mod
from subject_generator.metre import (
    build_onset_list,
    degree_sounding_at,
    is_strong_beat_onset,
)
from subject_generator.sg_constants import CONSONANT_INTERVAL_CLASSES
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
from tracer import reset_tracer, set_trace_enabled

_logger: logging.Logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Part 1: the reification vars appear in the LIVE two-fixed-voice shape.
# Reuses the model-snapshot recorder pattern (a pure pass-through over the
# solver's CpModel symbol) so the built proto can be read after the solve.
# ---------------------------------------------------------------------------


class _ModelRecorder:
    """Pass-through over ``solver.cp_model.CpModel`` that keeps the last built
    model so the test can read its proto. No behaviour change."""

    def __init__(self, real_cls: Any) -> None:
        self._real_cls: Any = real_cls
        self.models: list[Any] = []

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        model: Any = self._real_cls(*args, **kwargs)
        self.models.append(model)
        return model


def _fixed_voice(degrees: list[int]) -> FixedVoice:
    """A fixed voice over five crotchets whose attacks move under the CS."""
    durations: list[Fraction] = [Fraction(1)] * 5
    onsets: list[Fraction] = build_onset_list(durations=durations)
    return FixedVoice(
        degrees=degrees, durations=durations, onsets=onsets, distance=7,
    )


def _two_voice_ctx(
    suspension_individual_bonus: int,
    suspension_chain_bonus: int,
) -> SolverContext:
    """The LIVE double-counterpoint shape: TWO moving fixed voices (subject +
    answer), the exact shape every ``compose()`` CS1 solve passes. The subject
    (fixed_voices[0]) moves so a prepared suspension is licit against it."""
    weights: ObjectiveWeights = ObjectiveWeights(
        figure_weight=100, ascending_bonus=10, span_bonus=0,
        leap_bonus=20, stepwise_bonus=15,
    )
    cp_weights: CounterpointWeights = CounterpointWeights(
        contrary_motion_bonus=30,
        strong_beat_dissonance_penalty=25,
        suspension_individual_bonus=suspension_individual_bonus,
        suspension_chain_bonus=suspension_chain_bonus,
    )
    return SolverContext(
        melodic=MelodicSpec(
            mode="major", metre=(4, 4), harmonic_slots=["I"] * 5,
            inversion_distances=[7], durations=[Fraction(1)] * 5,
            zone_onset=Fraction(0), strong_indices=[0, 2, 4],
            weak_indices=[1, 3], kopfmotiv_intervals=None,
            zone_tag="fortspinnung", closing_degrees=None,
            tonic_max_recurrence=99, max_leap_diatonic=4, contour="mixed",
        ),
        register=RegisterBounds(max_span_diatonic=14, max_descent_diatonic=7),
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
        time_limit_ms=3000,
    )


def _captured_model_text(
    ctx: SolverContext, monkeypatch: pytest.MonkeyPatch,
) -> str:
    recorder: _ModelRecorder = _ModelRecorder(
        real_cls=solver_mod.cp_model.CpModel,
    )
    monkeypatch.setattr(solver_mod.cp_model, "CpModel", recorder)
    solve_pitch_sequence(ctx=ctx)
    assert recorder.models, "no CpModel was built -- the shim captured nothing"
    return str(recorder.models[-1].Proto())


def check_two_voice_suspension_vars_present_in_production_shape(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """#0092 core: with the LIVE two-fixed-voice shape and the production
    suspension bonuses, the reification block emits its ``susp_rep_`` reified-
    repeat bools and the ``susp_cons_`` held-consonance bools. Before #0092 the
    ``len(fixed_voices) == 1`` gate made this path unreachable -- ``susp_rep_``
    never appeared for any two-voice solve."""
    text: str = _captured_model_text(
        ctx=_two_voice_ctx(
            suspension_individual_bonus=40, suspension_chain_bonus=60,
        ),
        monkeypatch=monkeypatch,
    )
    assert "susp_rep_" in text, (
        "the suspension reification did not fire for the LIVE two-fixed-voice "
        "shape -- the #0092 generalisation is not in effect (the block is "
        "still gated to a single fixed voice)"
    )
    assert "susp_cons_" in text, (
        "the held-consonance gate (susp_cons_) did not fire -- the strong-beat "
        "consonance block is not seeing the reification's rep_bool"
    )


def check_two_voice_suspension_vars_absent_when_bonus_zero(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """FALSIFIABILITY: the SAME two-fixed-voice context with the suspension
    bonuses at 0 must NOT emit ``susp_rep_`` -- proving the vars in the check
    above come from the LIVE bonus, not from the block firing unconditionally.
    If this fails, the 'present' check proves nothing."""
    text: str = _captured_model_text(
        ctx=_two_voice_ctx(
            suspension_individual_bonus=0, suspension_chain_bonus=0,
        ),
        monkeypatch=monkeypatch,
    )
    assert "susp_rep_" not in text, (
        "susp_rep_ appeared with the suspension bonuses at 0 -- the reification "
        "is firing unconditionally, so the production-shape proof above is "
        "vacuous (the var would appear regardless of the bonus)"
    )


# ---------------------------------------------------------------------------
# Part 2: the engraved countersubject carries a real prepared+resolved
# suspension. Drives the SAME generation path compose() uses (imitative
# .generate_pair) for the finding's cited golden and the cadential fugue.
# ---------------------------------------------------------------------------


def _generate_pair(genre: str, key: str, affect: str, seed: int) -> Any:
    brief = resolve(
        genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
        brief={
            "genre": genre, "affect": affect, "home_key": key,
            "tension_curve": "arch", "seed": seed,
        },
    )
    set_trace_enabled(False)
    tracer = reset_tracer()
    model = get_model(brief.composition_model)
    return brief, model.generate_pair(brief=brief, tracer=tracer)


def _suspensions(brief: Any, pair: Any) -> list[dict[str, Any]]:
    """Every true suspension in the kept CS1: a held equal-pitch strong-beat
    pair whose held degree is DISSONANT against the subject sounding under it
    and whose resolution steps DOWN to a consonance against the subject."""
    cs_onsets: list[Fraction] = build_onset_list(
        durations=list(pair.cs1_durations),
    )
    subj_onsets: list[Fraction] = build_onset_list(
        durations=list(pair.subject_durations),
    )

    def subj_at(pos: Fraction) -> int:
        return degree_sounding_at(
            position=pos, onsets=subj_onsets, degrees=pair.subject_degrees,
        )

    out: list[dict[str, Any]] = []
    cs_degrees: list[int] = list(pair.cs1_degrees)
    cs_pls: list[int] = list(pair.cs1_pitch_levels)
    for k in range(1, len(cs_degrees)):
        if cs_degrees[k] != cs_degrees[k - 1]:
            continue
        if cs_pls[k] != cs_pls[k - 1]:
            continue
        if not is_strong_beat_onset(onset=cs_onsets[k], metre=brief.metre):
            continue
        if k + 1 >= len(cs_pls):
            continue
        held_ic: int = (subj_at(cs_onsets[k]) - cs_degrees[k]) % 7
        res_ic: int = (subj_at(cs_onsets[k + 1]) - cs_degrees[k + 1]) % 7
        steps_down: bool = cs_pls[k + 1] == cs_pls[k] - 1
        out.append({
            "k": k,
            "n": len(cs_degrees),
            "held_dissonant": held_ic not in CONSONANT_INTERVAL_CLASSES,
            "resolution_consonant": res_ic in CONSONANT_INTERVAL_CLASSES,
            "steps_down": steps_down,
            "onset": cs_onsets[k],
        })
    return out


def check_invention_seed7_countersubject_leans() -> None:
    """The finding's cited golden (invention seed 7): the engraved CS must now
    carry at least one true suspension -- a held note dissonant on the beat,
    stepping DOWN to a consonance against the subject. Before #0092 this CS was
    species-one polite (Bob: correct verticals, no pull)."""
    brief, pair = _generate_pair(
        genre="invention", key="C", affect="Freude", seed=7,
    )
    susps: list[dict[str, Any]] = _suspensions(brief=brief, pair=pair)
    _logger.info("invention_C_7 suspensions: %s", susps)
    assert susps, (
        "invention seed 7's countersubject carries NO suspension -- the #0092 "
        "restoration did not reach the engraved output (species-one, no lean)"
    )
    for s in susps:
        assert s["held_dissonant"], (
            f"suspension at note {s['k']} is not dissonant against the subject "
            f"-- it is a bare held consonance, not a lean"
        )
        assert s["resolution_consonant"] and s["steps_down"], (
            f"suspension at note {s['k']} does not resolve DOWN by step to a "
            f"consonance -- it is an unprepared/unresolved clash, not a "
            f"prepared suspension"
        )


def check_fugue_seed7_has_cadential_suspension() -> None:
    """The two-voice fugue (seed 7, minor): the engraved CS must carry a
    prepared+resolved suspension landing in the CADENCE region (the last two
    strong-beat CS notes). With the subject the fixed UPPER voice of the
    realised statement, the CS leans from BELOW: the cadential lean reads as a
    bass 2-3 suspension (held dissonant 2nd over the bass resolving DOWN to a
    3rd) -- the inverted voicing of Bob's named 4-3, the same gesture (a held
    note turning consonant into dissonant on the beat and stepping down to
    resolve) the finding requires, not a literal upper-voice 4-3 the fixed
    subject precludes."""
    brief, pair = _generate_pair(
        genre="fugue_2", key="Cm", affect="Klage", seed=7,
    )
    susps: list[dict[str, Any]] = _suspensions(brief=brief, pair=pair)
    _logger.info("fugue_2_Cm_7 suspensions: %s", susps)
    assert susps, (
        "the fugue's countersubject carries NO suspension -- the #0092 "
        "restoration did not reach the engraved output"
    )
    for s in susps:
        assert s["held_dissonant"], (
            f"suspension at note {s['k']} is not dissonant -- not a lean"
        )
        assert s["resolution_consonant"] and s["steps_down"], (
            f"suspension at note {s['k']} does not resolve down by step to a "
            f"consonance -- not a prepared suspension"
        )
    cadential: list[dict[str, Any]] = [
        s for s in susps if s["k"] >= s["n"] - 3
    ]
    assert cadential, (
        f"no suspension lands in the cadence region (last strong-beat notes) "
        f"for the fugue: suspensions at notes "
        f"{[s['k'] for s in susps]} of {susps[0]['n'] if susps else 0} -- the "
        f"cadence is still a bare landing, not a leaning suspension"
    )


def check_invention_seed7_suspension_dies_without_reification() -> None:
    """FALSIFIABILITY: re-solve invention seed 7's countersubject with the
    suspension bonuses forced to 0 (the reification block emits no susp_indices)
    and assert NO suspension survives. This is the fixture that FAILS the moment
    the feature is turned back off -- the validator must be able to fail. It
    monkeypatches the CS-weights loader so the whole pipeline runs with the
    suspension feature dead, then re-checks the engraved CS."""
    import subject_generator.countersubject as cs_mod

    dead_weights: dict[str, int] = {
        "suspension_chain_bonus": 0,
        "suspension_individual_bonus": 0,
        "strong_beat_dissonance_penalty": 0,
    }
    saved_cache: dict[str, int] | None = cs_mod._CS_WEIGHTS_CACHE
    cs_mod._CS_WEIGHTS_CACHE = dead_weights
    try:
        brief, pair = _generate_pair(
            genre="invention", key="C", affect="Freude", seed=7,
        )
        susps: list[dict[str, Any]] = _suspensions(brief=brief, pair=pair)
    finally:
        cs_mod._CS_WEIGHTS_CACHE = saved_cache
    assert not susps, (
        "a suspension survived with the suspension bonuses at 0 -- the held "
        "shape leaked through some path other than the reification, so the "
        "'leans' checks above do not actually prove the reification is what "
        "produces the suspension (the fixture is vacuous)"
    )
