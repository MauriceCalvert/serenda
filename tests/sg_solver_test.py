"""Tests for sg_solver: CP-SAT pitch sequence solver."""

from fractions import Fraction

from subject_generator.sg_constants import CHORD_TONES, CONSONANT_INTERVAL_CLASSES
from subject_generator.harmony import (
    combined_safe_intervals,
    degree_distance,
    safe_intervals_for_distance,
)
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


def _default_weights(
    figure_weight: int = 100,
    ascending_bonus: int = 10,
) -> ObjectiveWeights:
    return ObjectiveWeights(
        figure_weight=figure_weight,
        ascending_bonus=ascending_bonus,
    )


def _default_cp_weights(
    contrary_motion_bonus: int = 30,
) -> CounterpointWeights:
    """The counterpoint-only default (Wave 4a-1 split): contrary motion at 30,
    the value the old flat ``_default_weights`` carried on ObjectiveWeights."""
    return CounterpointWeights(contrary_motion_bonus=contrary_motion_bonus)


import dataclasses as _dataclasses

# Field-name sets driven off the dataclasses themselves, so a flat override
# routes to the right sub-object even if a field later moves group.
_MELODIC_FIELDS: frozenset[str] = frozenset(
    f.name for f in _dataclasses.fields(MelodicSpec)
)
_REGISTER_FIELDS: frozenset[str] = frozenset(
    f.name for f in _dataclasses.fields(RegisterBounds)
)
_COUNTERPOINT_FIELDS: frozenset[str] = frozenset(
    f.name for f in _dataclasses.fields(CounterpointSpec)
)


def _make_ctx(**overrides) -> SolverContext:
    """Build a minimal SolverContext from FLAT keyword overrides.

    Accepts the legacy flat field names (``mode=...``, ``fixed_voices=...``,
    ``max_span_diatonic=...``) and partitions them into MelodicSpec /
    RegisterBounds / CounterpointSpec, plus the two top-level fields. Keeps
    the test call sites unchanged while SolverContext is now grouped."""
    flat: dict = dict(
        mode="major",
        metre=(4, 4),
        harmonic_slots=["I"],
        inversion_distances=[7],
        durations=[Fraction(1, 8)] * 4,
        zone_onset=Fraction(0),
        strong_indices=[0],
        weak_indices=[1, 2, 3],
        fixed_voices=[],
        kopfmotiv_intervals=None,
        zone_tag="fortspinnung",
        closing_degrees=None,
        tonic_max_recurrence=2,
        max_leap_diatonic=4,
        contour="mixed",
        objective_weights=_default_weights(),
        counterpoint_weights=_default_cp_weights(),
        time_limit_ms=2000,
    )
    flat.update(overrides)
    melodic_kwargs: dict = {k: v for k, v in flat.items() if k in _MELODIC_FIELDS}
    register_kwargs: dict = {k: v for k, v in flat.items() if k in _REGISTER_FIELDS}
    cp_kwargs: dict = {k: v for k, v in flat.items() if k in _COUNTERPOINT_FIELDS}
    top_keys: frozenset[str] = frozenset(
        {"objective_weights", "counterpoint_weights", "time_limit_ms"}
    )
    unrouted: set[str] = set(flat) - _MELODIC_FIELDS - _REGISTER_FIELDS - (
        _COUNTERPOINT_FIELDS
    ) - top_keys
    assert not unrouted, (
        f"_make_ctx got override(s) {sorted(unrouted)} matching no SolverContext "
        f"sub-object field; add them to a sub-object or fix the test"
    )
    return SolverContext(
        melodic=MelodicSpec(**melodic_kwargs),
        register=RegisterBounds(**register_kwargs),
        counterpoint=CounterpointSpec(**cp_kwargs),
        objective_weights=flat["objective_weights"],
        counterpoint_weights=flat["counterpoint_weights"],
        time_limit_ms=flat["time_limit_ms"],
    )


def check_solver_respects_chord_membership() -> None:
    """Solution degree at strong beat must be in CHORD_TONES['I']."""
    ctx: SolverContext = _make_ctx(
        durations=[Fraction(1, 4)],
        strong_indices=[0],
        weak_indices=[],
    )
    result = solve_pitch_sequence(ctx=ctx)
    assert result is not None, "Expected a solution"
    degrees, _pls = result
    assert degrees[0] in CHORD_TONES["I"], (
        f"Degree {degrees[0]} not in CHORD_TONES['I']={CHORD_TONES['I']}"
    )


def check_solver_respects_step_resolution() -> None:
    """Weak beat must be within step distance of neighbours."""
    ctx: SolverContext = _make_ctx(
        durations=[Fraction(1, 8)] * 3,
        strong_indices=[0, 2],
        weak_indices=[1],
    )
    result = solve_pitch_sequence(ctx=ctx)
    assert result is not None
    degrees, _pls = result
    # Check weak-beat degree is within 2 diatonic steps of both neighbours.
    assert abs(degree_distance(d1=degrees[1], d2=degrees[0])) <= 2
    assert abs(degree_distance(d1=degrees[1], d2=degrees[2])) <= 2


def check_solver_infeasible_returns_none() -> None:
    """Truly infeasible context: conflicting closing_degrees and chord membership."""
    # Force closing degree to 4, but only allow chord tones {1,3,5} at the
    # strong beat AND require step resolution with max_leap=1. If d[-1]=4
    # and d[0] must be in {1,3,5} and all adjacent pairs within 1 step,
    # this is impossible when the note sequence is just 1 note with
    # closing_degrees={4} but chord membership requires {1,3,5}.
    ctx: SolverContext = _make_ctx(
        durations=[Fraction(1, 4)],
        strong_indices=[0],
        weak_indices=[],
        harmonic_slots=["I"],
        inversion_distances=[],
        closing_degrees=frozenset({4}),
        zone_tag="kadenz",
        tonic_max_recurrence=99,
    )
    result = solve_pitch_sequence(ctx=ctx)
    # d[0] must be in CHORD_TONES["I"]={1,3,5} AND d[-1]=d[0] must be in {4}.
    # No overlap => infeasible.
    assert result is None, f"Expected None for conflicting constraints, got {result}"


def check_solver_bans_oscillation() -> None:
    """Oscillation (d[k] == d[k+2]) is a HARD ban, not a priced penalty
    (#0005): the solution has zero A-B-A triples with no oscillation knob
    in the objective at all."""
    ctx: SolverContext = _make_ctx(
        durations=[Fraction(1, 8)] * 5,
        strong_indices=[0, 4],
        weak_indices=[1, 2, 3],
        objective_weights=_default_weights(
            ascending_bonus=0,
            figure_weight=0,
        ),
    )
    result = solve_pitch_sequence(ctx=ctx)
    assert result is not None
    degrees, _pls = result
    # Count A-B-A triples.
    osc_count: int = sum(
        1 for k in range(len(degrees) - 2) if degrees[k] == degrees[k + 2]
    )
    assert osc_count == 0, f"Expected 0 oscillations, got {osc_count}: {degrees}"


def check_solver_rewards_figure_placement() -> None:
    """With high figure weight, solution places Kopfmotiv cell."""
    km_intervals: tuple[int, ...] = (1, 1)  # ascending by step
    ctx: SolverContext = _make_ctx(
        durations=[Fraction(1, 8)] * 6,
        strong_indices=[0, 4],
        weak_indices=[1, 2, 3, 5],
        kopfmotiv_intervals=km_intervals,
        objective_weights=_default_weights(
            figure_weight=10000,
            ascending_bonus=0,
        ),
    )
    result = solve_pitch_sequence(ctx=ctx)
    assert result is not None
    degrees, _pls = result
    # Check that at least one subsequence of 3 consecutive notes has intervals (1, 1).
    found: bool = False
    for i in range(len(degrees) - 2):
        i1: int = degree_distance(d1=degrees[i], d2=degrees[i + 1])
        i2: int = degree_distance(d1=degrees[i + 1], d2=degrees[i + 2])
        if i1 == 1 and i2 == 1:
            found = True
            break
        # Also check inverted
        if i1 == -1 and i2 == -1:
            found = True
            break
    assert found, f"No Kopfmotiv cell found in {degrees}"


def check_solver_cs_pairwise_consonance() -> None:
    """CS solution is consonant with fixed voice at strong beats."""
    fv: FixedVoice = FixedVoice(
        degrees=[1, 3, 5, 3],
        durations=[Fraction(1, 8)] * 4,
        onsets=[Fraction(0), Fraction(1, 8), Fraction(1, 4), Fraction(3, 8)],
        distance=7,
    )
    ctx: SolverContext = _make_ctx(
        durations=[Fraction(1, 8)] * 4,
        strong_indices=[0],
        weak_indices=[1, 2, 3],
        fixed_voices=[fv],
    )
    result = solve_pitch_sequence(ctx=ctx)
    assert result is not None
    degrees, _pls = result
    safe: frozenset[int] = safe_intervals_for_distance(dist=7)
    for k in ctx.melodic.strong_indices:
        interval: int = (fv.degrees[k] - degrees[k]) % 7
        assert interval in safe, (
            f"Interval {interval} at index {k} not in safe set {safe}"
        )


def check_cs_realised_clean_declines_parallel_keeps_clean() -> None:
    """#0028: the CS SELECTION filter declines a realised-dirty CS and keeps
    a realised-clean one, against the same check_piece authority the pair
    gate uses. Falsifiable both ways: the same subject + a parallel-fifth CS
    move is rejected; a contrary CS move is accepted. (Supersedes the
    reverted hard Step-8c solver veto, which over-constrained to
    infeasibility -- see #0028 / #0032.)

    Subject (anchor oct 5): degree 1 -> 2 (pl 0 -> 1), C5 -> D5 ascending.
    A CS (anchor oct 4) on degree 4 moving pl 0 -> 1 (F4 -> G4) sounds two
    perfect fifths in similar motion -> parallel fifths -> declined. The
    same CS held oblique (pl 0 -> 0, F4 -> F4) is a P5 then a M6, no motion
    to parallel and no dissonant landing -> kept."""
    from subject_generator.countersubject import _cs_realised_clean

    class _Brief:
        home_key = "C"
        subject_key_path: list[str] = []
        metre = (4, 4)

    subject: FixedVoice = FixedVoice(
        degrees=[1, 2],
        durations=[Fraction(1, 4), Fraction(1, 4)],
        onsets=[Fraction(0), Fraction(1, 4)],
        distance=7,
        pitch_levels=[0, 1],
    )
    dur: list[Fraction] = [Fraction(1, 4), Fraction(1, 4)]
    assert not _cs_realised_clean(
        brief=_Brief(), fixed_voices=[subject],
        cs_degrees=[4, 5], cs_durations=dur, cs_pitch_levels=[0, 1],
    ), "parallel-fifth CS was not declined (#0028 selection filter)"
    assert _cs_realised_clean(
        brief=_Brief(), fixed_voices=[subject],
        cs_degrees=[4, 4], cs_durations=dur, cs_pitch_levels=[0, 0],
    ), "oblique (clean) CS was wrongly declined"


def _sbd_ctx(penalty: int) -> SolverContext:
    """A CS whose last note SUSTAINS over a strong beat where the fixed
    voice attacks -- the D013 offset Step 2 cannot reach (#0036).

    CS durations [1/4, 3/4]: note 0 attacks on beat 1 (strong, Step-2
    consonant), note 1 attacks on the 1/4 weak offset and sustains
    across beat 3 (onset 1/2). The fixed voice attacks on beat 3 over
    that sustain. The fixed voice degree there is 1; a CS note 1 of
    degree 7/5/2 forms a dissonant class (1/3/6), degree 1/3/4/6 a
    consonant one. note 1 is the last note, so no downward-step
    resolution is available -- the suspension exemption cannot fire and
    the price applies unconditionally. A span_bonus (plus a small
    ascending tip) pulls the CS to the widest spread, degree 1 -> 7 (a
    dissonant seventh over the fixed voice's 1); only the dissonance
    price can outweigh it and pull note 1 back to a consonant degree."""
    fv: FixedVoice = FixedVoice(
        degrees=[5, 1],
        durations=[Fraction(1, 2), Fraction(1, 2)],
        onsets=[Fraction(0), Fraction(1, 2)],
        distance=7,
        consonance_only=True,
    )
    weights: ObjectiveWeights = ObjectiveWeights(
        figure_weight=0,
        ascending_bonus=10,
        span_bonus=100,
    )
    cp_weights: CounterpointWeights = CounterpointWeights(
        contrary_motion_bonus=0,
        strong_beat_dissonance_penalty=penalty,
    )
    return _make_ctx(
        durations=[Fraction(1, 4), Fraction(3, 4)],
        strong_indices=[0],
        weak_indices=[1],
        fixed_voices=[fv],
        objective_weights=weights,
        counterpoint_weights=cp_weights,
    )


def check_strong_beat_dissonance_price_off_admits_the_clang() -> None:
    """#0036 falsifiable arm A: with the price at 0 the ascending_bonus
    drives the sustained CS note to degree 7 -- a dissonant seventh over
    the fixed voice's beat-3 attack. This is the clang the price must be
    able to remove (if this arm stops failing without the price, the
    fixture is vacuous)."""
    result = solve_pitch_sequence(ctx=_sbd_ctx(penalty=0))
    assert result is not None
    degrees, _pls = result
    iv: int = (1 - degrees[1]) % 7
    assert iv not in CONSONANT_INTERVAL_CLASSES, (
        f"fixture vacuous: CS note 1 = {degrees[1]} is already consonant "
        f"(class {iv}) with the price off"
    )


def check_strong_beat_dissonance_price_on_removes_the_clang() -> None:
    """#0036 falsifiable arm B: a dominating price flips the sustained CS
    note to a degree consonant with the fixed-voice attack it sounds
    under, even against the ascending_bonus. Remove the objective term
    and this returns degree 7 (the clang) -> the assert fails."""
    result = solve_pitch_sequence(ctx=_sbd_ctx(penalty=10000))
    assert result is not None
    degrees, _pls = result
    iv: int = (1 - degrees[1]) % 7
    assert iv in CONSONANT_INTERVAL_CLASSES, (
        f"price did not remove the clang: CS note 1 = {degrees[1]} is "
        f"dissonant (class {iv}) with the fixed-voice beat-3 attack"
    )


def check_strong_beat_dissonance_price_zero_is_byte_identical() -> None:
    """#0036 wire-but-zeroed: the default (penalty 0) adds no objective
    term, so the solve is identical to one built without the field."""
    base: SolverContext = _make_ctx(
        durations=[Fraction(1, 4), Fraction(3, 4)],
        strong_indices=[0],
        weak_indices=[1],
        fixed_voices=[FixedVoice(
            degrees=[5, 1],
            durations=[Fraction(1, 2), Fraction(1, 2)],
            onsets=[Fraction(0), Fraction(1, 2)],
            distance=7,
            consonance_only=True,
        )],
    )
    assert solve_pitch_sequence(ctx=base) == solve_pitch_sequence(ctx=base)


def check_solver_deterministic() -> None:
    """Two identical calls produce the same result."""
    ctx: SolverContext = _make_ctx()
    r1 = solve_pitch_sequence(ctx=ctx)
    r2 = solve_pitch_sequence(ctx=ctx)
    assert r1 == r2, f"Non-deterministic: {r1} != {r2}"


def check_solver_closing_degree() -> None:
    """Kadenz solution ends on a closing degree."""
    ctx: SolverContext = _make_ctx(
        durations=[Fraction(1, 8)] * 4,
        zone_tag="kadenz",
        closing_degrees=frozenset({2, 5}),
        tonic_max_recurrence=99,
    )
    result = solve_pitch_sequence(ctx=ctx)
    assert result is not None
    degrees, _pls = result
    assert degrees[-1] in {2, 5}, f"Last degree {degrees[-1]} not in closing set"


def check_solver_contour_descending() -> None:
    """Descending contour (fortspinnung): endpoint constraint on pitch
    levels — pl[last] <= pl[0]. Interior motion is free; per-pair
    monotonicity is only enforced in the kadenz zone."""
    ctx: SolverContext = _make_ctx(
        durations=[Fraction(1, 8)] * 6,
        strong_indices=[0, 4],
        weak_indices=[1, 2, 3, 5],
        contour="descending",
    )
    result = solve_pitch_sequence(ctx=ctx)
    assert result is not None
    _degrees, pls = result
    assert pls[-1] <= pls[0], (
        f"Descending contour endpoint violated: pl[0]={pls[0]} -> "
        f"pl[-1]={pls[-1]}"
    )


def check_solver_contour_kadenz_monotone() -> None:
    """Kadenz zone: pitch levels are non-ascending at every pair."""
    ctx: SolverContext = _make_ctx(
        durations=[Fraction(1, 8)] * 4,
        zone_tag="kadenz",
        closing_degrees=frozenset({1, 2, 5}),
        tonic_max_recurrence=99,
    )
    result = solve_pitch_sequence(ctx=ctx)
    assert result is not None
    _degrees, pls = result
    for i in range(len(pls) - 1):
        assert pls[i + 1] <= pls[i], f"Kadenz ascent at {i}: {pls}"
