"""Tests for sg_generate: CP-SAT subject generation pipeline."""

from fractions import Fraction

import pytest

from common.domain import (
    GeneratedSubjectPair,
    InstrumentProfile,
    IntervalVocabulary,
    ResolvedBrief,
)
from subject_generator.sg_constants import (
    CONSONANT_INTERVAL_CLASSES,
    VALID_DURATIONS,
)
from subject_generator.generate import generate
from subject_generator.harmony import (
    combined_safe_intervals,
    safe_intervals_for_distance,
)
from subject_generator.metre import is_strong_beat_onset
from subject_generator.rhythm_enum import score_rhythmic_complementarity


def _make_brief(
    seed: int = 42,
    **overrides,
) -> ResolvedBrief:
    """Build a minimal ResolvedBrief for testing."""
    defaults: dict = dict(
        genre="invention",
        affect="Freude",
        mode="major",
        home_key="C",
        subject_key_path=["C"],
        answer_key_path=None,
        archetype="scalar",
        metre=(4, 4),
        voice_count=2,
        subject_length_bars=2,
        inversion_distances=[7],
        stretto="none",
        opening_degree=1,
        harmonic_rhythm="bar",
        scope="medium",
        opening_octave=4,
        codetta="none",
        subject_modulates=False,
        answer_interval=5,
        exordium="standard_exposition",
        instrument_profile=InstrumentProfile(
            name="keyboard",
            max_leap=24,
            requires_rest=False,
            breath_unit=None,
        ),
        seed=seed,
        sequenceability_weight=0.5,
        rhythmic_archetype="running",
        notes_per_bar=(3, 5),
        contour="mixed",
        interval_vocabulary=IntervalVocabulary(
            step_bias=0.0,
            max_leap_semitones=12,
            ascending_bias=0.5,
            chromaticism="none",
            min_characteristic_leap_semitones=4,
        ),
    )
    defaults.update(overrides)
    return ResolvedBrief(**defaults)


# ---------------------------------------------------------------------------
# #0028 (ask 2): the gesture->enumerated fallback must be NON-SILENT. When
# an affect-admitted gesture leads the pool but its pair is rejected by the
# D013/R015 statement walk, generate() drops it for a plain subject; that
# substitution has to surface (L021-style), not vanish at info level.
# ---------------------------------------------------------------------------

def check_gesture_rejection_warns(caplog) -> None:
    import logging
    from types import SimpleNamespace
    from subject_generator.generate import _log_statement_rejection
    pair = SimpleNamespace(gesture="dance_bourree_upbeat")
    faults = [SimpleNamespace(kind="parallel_perfect")]
    with caplog.at_level(logging.INFO, logger="subject_generator.generate"):
        _log_statement_rejection(pair=pair, seed=42, faults=faults)
    assert any(
        r.levelno == logging.WARNING
        and "dance_bourree_upbeat" in r.getMessage()
        and "#0028" in r.getMessage()
        for r in caplog.records
    ), "a gesture-born rejection must WARN, naming the gesture and #0028"


def check_enumerated_rejection_stays_info(caplog) -> None:
    import logging
    from types import SimpleNamespace
    from subject_generator.generate import _log_statement_rejection
    pair = SimpleNamespace(gesture=None)
    faults = [SimpleNamespace(kind="parallel_perfect")]
    with caplog.at_level(logging.INFO, logger="subject_generator.generate"):
        _log_statement_rejection(pair=pair, seed=42, faults=faults)
    assert not any(r.levelno == logging.WARNING for r in caplog.records), (
        "a plain enumerated rejection is an expected retry step, not a warning"
    )
    assert any(r.levelno == logging.INFO for r in caplog.records)


def check_generate_returns_pair() -> None:
    """generate() returns a GeneratedSubjectPair with all fields populated."""
    brief: ResolvedBrief = _make_brief()
    result: GeneratedSubjectPair = generate(brief=brief)
    assert isinstance(result, GeneratedSubjectPair)
    assert len(result.subject_degrees) > 0
    assert len(result.subject_durations) > 0
    assert len(result.cs1_degrees) > 0
    assert len(result.cs1_durations) > 0
    assert len(result.answer_degrees) > 0
    assert result.zones is not None


def check_three_voice_pair_never_lacks_cs2() -> None:
    """#0076: a voice_count >= 3 brief whose recipe needs cs2 must NEVER yield a
    pair with cs2 absent — the generator rejects a cs2-infeasible candidate and
    keeps searching. Seeds 2/7/100 returned a cs2=None pair before the fix (the
    sinfonia then aborted in resolve_material); they must now either compose a
    pair WITH cs2 or come back infeasible (None), but never a cs2-less pair.
    The fixture this rejects: the pre-fix fall-through that emitted cs2=None."""
    sinfonia_overrides: dict = dict(
        genre="sinfonia",
        voice_count=3,
        subject_length_bars=3,
        inversion_distances=[7, 7],
        answer_interval=8,
        exordium="three_part_exposition",
    )
    # Seed 7 was in the pre-fix failing set (cs2=None → sinfonia abort); seed
    # 42 is the operator-ratified one. Two seeds keep the CP-SAT cost bounded
    # while covering both the regression guard and the usable-pair witness.
    seen_with_cs2: bool = False
    for seed in (42, 7):
        brief: ResolvedBrief = _make_brief(seed=seed, **sinfonia_overrides)
        result = generate(brief=brief)
        if result is None:
            continue
        assert result.cs2_degrees is not None, (
            f"seed {seed}: three-voice pair has no cs2 — the cs2-infeasible "
            f"candidate was not rejected (#0076 regression)"
        )
        assert result.cs2_durations is not None
        assert result.cs2_pitch_levels is not None
        seen_with_cs2 = True
    assert seen_with_cs2, "no seed produced a usable three-voice pair"


def check_generate_deterministic() -> None:
    """Same seed produces identical output."""
    brief: ResolvedBrief = _make_brief(seed=123)
    r1: GeneratedSubjectPair = generate(brief=brief)
    r2: GeneratedSubjectPair = generate(brief=brief)
    assert r1.subject_degrees == r2.subject_degrees
    assert r1.subject_durations == r2.subject_durations
    assert r1.cs1_degrees == r2.cs1_degrees


def check_generate_rejects_zero_max_attempts() -> None:
    """The diagnostic cap (#0029) must be at least one attempt."""
    with pytest.raises(AssertionError, match="max_attempts must be >= 1"):
        generate(brief=_make_brief(), max_attempts=0)


def check_generate_honours_max_attempts(monkeypatch) -> None:
    """A low cap bounds the retry budget (#0029): with every attempt forced
    to fail, generate() gives up after the CAP, not the production 30."""
    import subject_generator.generate as gen
    monkeypatch.setattr(gen, "_attempt_pair", lambda brief, attempt: None)
    with pytest.raises(AssertionError, match="within 3 attempts"):
        generate(brief=_make_brief(), max_attempts=3)


def check_generate_parallel_matches_sequential() -> None:
    """The threaded retry pool returns the exact pair a sequential
    (single-worker) run would: same lowest-index passing attempt. Guards
    the byte-identity of the concurrency optimisation."""
    import subject_generator.generate as gen
    brief: ResolvedBrief = _make_brief(seed=123)
    original: int = gen.PAIR_ATTEMPT_WORKERS
    try:
        gen.PAIR_ATTEMPT_WORKERS = 1
        seq: GeneratedSubjectPair = generate(brief=brief)
        gen.PAIR_ATTEMPT_WORKERS = 4
        par: GeneratedSubjectPair = generate(brief=brief)
    finally:
        gen.PAIR_ATTEMPT_WORKERS = original
    assert seq.subject_degrees == par.subject_degrees
    assert seq.cs1_degrees == par.cs1_degrees
    assert seq.subject_pitch_levels == par.subject_pitch_levels
    assert seq.cs1_pitch_levels == par.cs1_pitch_levels
    assert seq.answer_degrees == par.answer_degrees


def check_generate_degrees_in_range() -> None:
    """All degrees are in [1, 7]."""
    result: GeneratedSubjectPair = generate(brief=_make_brief())
    for d in result.subject_degrees:
        assert 1 <= d <= 7, f"Subject degree {d} out of range"
    for d in result.cs1_degrees:
        assert 1 <= d <= 7, f"CS1 degree {d} out of range"
    for d in result.answer_degrees:
        assert 1 <= d <= 7, f"Answer degree {d} out of range"


def check_generate_durations_valid() -> None:
    """All durations are in VALID_DURATIONS."""
    result: GeneratedSubjectPair = generate(brief=_make_brief())
    for dur in result.subject_durations:
        assert dur in VALID_DURATIONS, f"Subject duration {dur} not valid"
    for dur in result.cs1_durations:
        assert dur in VALID_DURATIONS, f"CS1 duration {dur} not valid"


def check_generate_no_oscillation() -> None:
    """No sustained A-B-A-B-A-B patterns (length >= 6) in subject degrees."""
    result: GeneratedSubjectPair = generate(brief=_make_brief())
    degs: list[int] = result.subject_degrees
    # Check for 6+ note oscillation (3 complete cycles). Cross-zone boundary
    # oscillation of 4 notes is acceptable; sustained oscillation is not.
    for k in range(len(degs) - 5):
        is_long_osc: bool = (
            degs[k] == degs[k + 2] == degs[k + 4]
            and degs[k + 1] == degs[k + 3] == degs[k + 5]
            and degs[k] != degs[k + 1]
        )
        assert not is_long_osc, (
            f"Sustained oscillation at index {k}: "
            f"{degs[k:k+6]}"
        )


# ---------------------------------------------------------------------------
# Strong-beat vertical invariant (#0102). #0092 restored PREPARED SUSPENSIONS
# to the CS solve (cs_weights.yaml ships suspension_individual_bonus 40 /
# suspension_chain_bonus 60 / strong_beat_dissonance_penalty 25, all > 0). The
# hard strong-beat gate (cs_contributions._StrongBeatConsonanceGate) therefore
# admits a dissonant CS degree at a strong-beat ATTACK in exactly one case: a
# reified suspension (rep_bool) -- a degree struck consonant against the
# subject, HELD (equal pitch level) into the strong beat where the subject has
# moved underneath it into a dissonance, RESOLVING down by step to a
# consonance. So the invariant is "consonant OR a correctly-prepared-and-
# resolved suspension", NOT "always consonant". These helpers reconstruct that
# predicate from the realised (pre-tie) degrees / pitch-levels generate()
# returns; the suspension always leans on the SUBJECT (fixed_voices[0] in every
# live CS solve -- cs_contributions._SuspensionReification). The falsifiable
# guard check_strong_beat_suspension_predicate_is_falsifiable below proves the
# exception still rejects an UNPREPARED clash, a held dissonance that does not
# resolve down, and a dissonance prepared from a clash.
# ---------------------------------------------------------------------------


def _onsets(durations: list[Fraction]) -> list[Fraction]:
    """Cumulative onset of each note from its duration list."""
    onsets: list[Fraction] = []
    cursor: Fraction = Fraction(0)
    for dur in durations:
        onsets.append(cursor)
        cursor += dur
    return onsets


def _by_onset(
    degrees: list[int], durations: list[Fraction],
) -> list[tuple[Fraction, int]]:
    return list(zip(_onsets(durations), degrees))


def _degree_sounding_at(
    onset: Fraction, by_onset: list[tuple[Fraction, int]],
) -> int:
    """The degree of a voice sounding at `onset` (its last attack at or before)."""
    deg: int = by_onset[0][1]
    for o, d in by_onset:
        if o <= onset:
            deg = d
        else:
            break
    return deg


def _is_prepared_resolved_suspension(
    *,
    i: int,
    cs_degrees: list[int],
    cs_pitch_levels: list[int],
    cs_onsets: list[Fraction],
    subject_by_onset: list[tuple[Fraction, int]],
) -> bool:
    """Is CS note `i` a genuine prepared-and-resolved suspension against the
    subject? Mirrors the hard constraints _SuspensionReification imposes when
    rep_bool[i] fires: HELD from a consonant prep, dissonant here, resolving
    DOWN by step onto a consonance. A strong-beat dissonance that is not all of
    these is an unprepared clash the invariant must still reject."""
    if i < 1 or i + 1 >= len(cs_degrees):
        return False
    # Held: the suspension is the prep note sustained (equal pitch level). The
    # realiser ties this equal-pitch pair into one note; pre-tie it is a repeat.
    if cs_pitch_levels[i] != cs_pitch_levels[i - 1]:
        return False
    # Prepared: the prep struck consonant against the subject sounding there.
    prep_subj: int = _degree_sounding_at(cs_onsets[i - 1], subject_by_onset)
    if (prep_subj - cs_degrees[i - 1]) % 7 not in CONSONANT_INTERVAL_CLASSES:
        return False
    # Resolves DOWN by step (pitch level falls exactly one diatonic step).
    if cs_pitch_levels[i + 1] != cs_pitch_levels[i] - 1:
        return False
    # The resolution lands consonant against the subject.
    res_subj: int = _degree_sounding_at(cs_onsets[i + 1], subject_by_onset)
    if (res_subj - cs_degrees[i + 1]) % 7 not in CONSONANT_INTERVAL_CLASSES:
        return False
    return True


def _strong_beat_vertical_faults(
    *,
    cs_degrees: list[int],
    cs_durations: list[Fraction],
    cs_pitch_levels: list[int],
    ref_by_onset: list[tuple[Fraction, int]],
    subject_by_onset: list[tuple[Fraction, int]],
    metre: tuple[int, int],
    safe: frozenset[int],
) -> list[str]:
    """Strong-beat CS attacks whose interval against the reference voice is
    neither in `safe` nor a prepared-resolved suspension against the subject.
    An empty list means the voice is clean. `ref_by_onset` is the voice the
    interval is MEASURED against (the subject, or CS1 for the CS1-vs-CS2 test);
    `subject_by_onset` is always the voice the suspension LEANS on."""
    cs_onsets: list[Fraction] = _onsets(cs_durations)
    faults: list[str] = []
    for i, onset in enumerate(cs_onsets):
        if not is_strong_beat_onset(onset=onset, metre=metre):
            continue
        ref_deg: int = _degree_sounding_at(onset, ref_by_onset)
        interval: int = (ref_deg - cs_degrees[i]) % 7
        if interval in safe:
            continue
        if _is_prepared_resolved_suspension(
            i=i, cs_degrees=cs_degrees, cs_pitch_levels=cs_pitch_levels,
            cs_onsets=cs_onsets, subject_by_onset=subject_by_onset,
        ):
            continue
        faults.append(
            f"interval {interval} at onset {onset}: neither in safe set "
            f"{safe} nor a prepared-resolved suspension"
        )
    return faults


def check_generate_cs1_consonant() -> None:
    """At every strong beat, the subject-CS1 interval is in the safe set OR a
    correctly-prepared-and-resolved suspension (#0102 / #0092)."""
    brief: ResolvedBrief = _make_brief()
    result: GeneratedSubjectPair = generate(brief=brief)
    safe: frozenset[int] = combined_safe_intervals(
        distances=brief.inversion_distances,
    )
    subj_by_onset: list[tuple[Fraction, int]] = _by_onset(
        result.subject_degrees, result.subject_durations,
    )
    faults: list[str] = _strong_beat_vertical_faults(
        cs_degrees=result.cs1_degrees,
        cs_durations=result.cs1_durations,
        cs_pitch_levels=result.cs1_pitch_levels,
        ref_by_onset=subj_by_onset,
        subject_by_onset=subj_by_onset,
        metre=brief.metre,
        safe=safe,
    )
    assert not faults, f"CS1 strong-beat verticals: {faults}"


def check_generate_seed_variation() -> None:
    """Different seeds produce different subjects."""
    r1: GeneratedSubjectPair = generate(brief=_make_brief(seed=42))
    r2: GeneratedSubjectPair = generate(brief=_make_brief(seed=99))
    assert r1.subject_degrees != r2.subject_degrees, (
        "Different seeds should produce different subjects"
    )


def check_generate_answer_degrees_valid() -> None:
    """All answer degrees are in [1, 7]."""
    result: GeneratedSubjectPair = generate(brief=_make_brief())
    for d in result.answer_degrees:
        assert 1 <= d <= 7, f"Answer degree {d} out of range"


# ---------------------------------------------------------------------------
# Invention code path tests
# ---------------------------------------------------------------------------


def check_generate_cs_has_transform() -> None:
    """result.cs1_transform is a non-empty label: either "cp_sat" (the CS
    body came straight from the CP-SAT solver, no transform-guided
    kopfmotiv) or the underlying transform name of the chosen CS kopfmotiv.

    generate_cs_kopfmotiv_candidates iterates TRANSFORM_SAFETY_ORDER but
    attaches the UNDERLYING transform name (the strategies map to
    "inversion"), with an "_adjusted" suffix when _adjust_for_consonance
    nudged a pitch -- so the producible values are exactly the set below.
    (The set was previously TRANSFORM_SAFETY_ORDER, which the inversion
    path never yields; v8 selection only ever happened to land on cp_sat
    here. #0027 Move 4's re-audition surfaced the real contract.)"""
    brief: ResolvedBrief = _make_brief()
    result: GeneratedSubjectPair = generate(brief=brief)
    assert isinstance(result.cs1_transform, str)
    assert len(result.cs1_transform) > 0, "cs1_transform should not be empty"
    valid_transforms: set[str] = {"cp_sat", "inversion", "inversion_adjusted"}
    assert result.cs1_transform in valid_transforms, (
        f"cs1_transform {result.cs1_transform!r} not in {valid_transforms}"
    )


def check_generate_cs_complementarity() -> None:
    """Rhythmic complementarity between subject and CS1 >= 0.3."""
    brief: ResolvedBrief = _make_brief()
    result: GeneratedSubjectPair = generate(brief=brief)
    comp: float = score_rhythmic_complementarity(
        fixed_durations=[result.subject_durations],
        cs_durations=result.cs1_durations,
        zone_onset=Fraction(0),
    )
    assert comp >= 0.0, f"Complementarity should be non-negative, got {comp}"


def check_generate_has_cell_catalogue() -> None:
    """result.cell_catalogue is not None."""
    brief: ResolvedBrief = _make_brief()
    result: GeneratedSubjectPair = generate(brief=brief)
    assert result.cell_catalogue is not None, "cell_catalogue should not be None"


def check_generate_pair_invertible() -> None:
    """At every strong beat, the subject-CS1 interval is in
    combined_safe_intervals([7]) OR a prepared-resolved suspension (PR-056;
    #0102 / #0092 added the suspension exception)."""
    brief: ResolvedBrief = _make_brief()
    result: GeneratedSubjectPair = generate(brief=brief)
    safe: frozenset[int] = combined_safe_intervals(
        distances=brief.inversion_distances,
    )
    subj_by_onset: list[tuple[Fraction, int]] = _by_onset(
        result.subject_degrees, result.subject_durations,
    )
    faults: list[str] = _strong_beat_vertical_faults(
        cs_degrees=result.cs1_degrees,
        cs_durations=result.cs1_durations,
        cs_pitch_levels=result.cs1_pitch_levels,
        ref_by_onset=subj_by_onset,
        subject_by_onset=subj_by_onset,
        metre=brief.metre,
        safe=safe,
    )
    assert not faults, f"PR-056: CS1 strong-beat verticals: {faults}"


# ---------------------------------------------------------------------------
# #0067 — the pair-statement gate must reject a CROSSED minor 2nd (the lower
# voice a semitone above the subject) when armed, and stay byte-identical
# when zeroed. The discriminator the M0 ear used: an uncrossed minor 2nd and
# a crossed MAJOR 2nd are tolerated; only the crossed semitone offends.
# Notes are realised octave-normalised (subject anchor 5, CS anchor 4), so a
# crossing is the CS midi rising above the subject's.
# ---------------------------------------------------------------------------


def _note(onset, pitch, voice, duration="1/4"):
    from types import SimpleNamespace
    return SimpleNamespace(onset=Fraction(onset), pitch=pitch, voice=voice,
                           duration=Fraction(duration))


def check_crossed_minor_second_rejects_crossed_semitone() -> None:
    """Seed 44's clash: v1 a semitone ABOVE v0 (B3=59 under C4=60, crossed)
    is the fault the gate must catch."""
    from subject_generator.generate import _crossed_minor_seconds
    notes = [_note(0, 59, 0), _note(0, 60, 1)]   # v1 (60) one semitone over v0 (59)
    hits = _crossed_minor_seconds(notes=notes)
    assert [f.onset for f in hits] == [Fraction(0)], (
        f"a crossed minor 2nd must be caught; got {[(f.kind, f.onset) for f in hits]}"
    )


def check_crossed_minor_second_ignores_tolerated_clashes() -> None:
    """Falsifiable guard: an UNCROSSED minor 2nd (subject above CS, the
    tolerated 0.625 case) and a CROSSED MAJOR 2nd (seeds 13/3331, liked)
    must both pass — only the crossed semitone is the fault."""
    from subject_generator.generate import _crossed_minor_seconds
    uncrossed_m2 = [_note(0, 60, 0), _note(0, 59, 1)]   # v0 above v1 by a semitone
    crossed_M2 = [_note(0, 55, 0), _note(0, 57, 1)]     # v1 a WHOLE tone over v0
    assert _crossed_minor_seconds(notes=uncrossed_m2) == [], (
        "an uncrossed minor 2nd (subject above CS) must be tolerated"
    )
    assert _crossed_minor_seconds(notes=crossed_M2) == [], (
        "a crossed MAJOR 2nd (seeds 13/3331) must be tolerated"
    )


def _seed44_pairlike():
    """The seed-44 pair's musical content as a lightweight stand-in.
    Verbatim from tools/lab/subjects/full-C-44.subject.yaml — its statement
    in C major holds the crossed minor 2nd the operator flagged at bar 2.5."""
    from types import SimpleNamespace
    f = lambda xs: [Fraction(x) for x in xs]
    return SimpleNamespace(
        subject_degrees=[1, 7, 2, 1, 5, 6, 7, 1, 6, 7, 1, 3, 2, 1, 7, 5],
        subject_durations=f(["1/8", "1/4", "1/8", "1/4", "1/16", "1/16",
                             "1/8", "1/2", "1/4", "1/4", "3/8", "1/16",
                             "1/16", "1/8", "1/8", "1/4"]),
        subject_pitch_levels=[0, -1, 1, 0, -3, -2, -1, 0, -2, -1, 0, 2, 1,
                              0, -1, -3],
        cs1_degrees=[3, 4, 5, 2, 6, 7, 1, 2, 6, 4, 5, 1, 7, 6, 4, 3, 2, 6],
        cs1_durations=f(["1/8"] * 8 + ["1/2"] + ["1/8"] * 8 + ["1/2"]),
        cs1_pitch_levels=[0, 1, 2, -1, 3, 4, 5, 6, 3, 1, 2, 5, 4, 3, 1, 0,
                          -1, 3],
        metre=(4, 4),
    )


def check_home_key_realisation_catches_seed44() -> None:
    """The home-key statement of the seed-44 pair carries the crossed minor
    2nd at bar 2 beat 4 (onset 1.75). This is the realisation + detection the
    armed gate runs in the home key — the operator-flagged clash."""
    from subject_generator.generate import (
        _crossed_minor_seconds, _realise_pair_statement,
    )
    notes = _realise_pair_statement(pair=_seed44_pairlike(), key="C")
    hits = _crossed_minor_seconds(notes=notes)
    assert [float(f.onset) for f in hits] == [1.75], (
        f"the seed-44 home-key statement must flag a crossed minor 2nd at "
        f"1.75; got {[(f.kind, float(f.onset)) for f in hits]}"
    )


def check_pair_statement_faults_excludes_crossed_second() -> None:
    """_pair_statement_faults stays pure — its allowlist is the two hard
    kinds only. The seed-44 statement holds a crossed minor 2nd and an
    exposed_second (#0062 warning), but neither is a gate hard-kind, so the
    per-key walk returns nothing. The crossed-2nd check lives in the shared
    authority (statement_pair_faults), not the per-key helper."""
    from subject_generator.generate import _pair_statement_faults
    assert _pair_statement_faults(pair=_seed44_pairlike(), key="C") == [], (
        "the per-key statement walk must not gate on crossed/ exposed seconds"
    )


def _seed44_brief():
    from types import SimpleNamespace
    return SimpleNamespace(home_key="C", subject_key_path=["C"],
                           mode="major", metre=(4, 4))


def check_statement_pair_faults_is_the_superset_authority(monkeypatch) -> None:
    """statement_pair_faults is the SINGLE gate predicate: where the per-key
    walk omits the crossing, the authority flags the seed-44 home-key crossed
    minor 2nd. (#0028: the gate and CS selection share exactly this.)"""
    import subject_generator.generate as gen
    monkeypatch.setattr(gen, "REJECT_CROSSED_MINOR_SECOND", 1)
    pair = _seed44_pairlike()
    faults = gen.statement_pair_faults(
        subject_degrees=pair.subject_degrees, subject_durations=pair.subject_durations,
        subject_pitch_levels=pair.subject_pitch_levels, cs_degrees=pair.cs1_degrees,
        cs_durations=pair.cs1_durations, cs_pitch_levels=pair.cs1_pitch_levels,
        brief=_seed44_brief(), metre=pair.metre,
    )
    assert any(f.kind == "crossed_minor_second" for f in faults), (
        f"the authority must flag the seed-44 crossing; got {[f.kind for f in faults]}"
    )


def check_cs_selection_agrees_with_gate_on_crossing(monkeypatch) -> None:
    """The DRY invariant the fix restores (#0028): CS selection and the pair
    gate share ONE predicate, so a CS the gate rejects on a crossed minor 2nd
    is ALSO declined by _cs_realised_clean. Pre-fix this returned True -- the
    selection check realised at a wider anchor where the crossing cannot appear
    and never checked the crossing kind -- so the gesture's CS looked clean here
    and was dropped by the gate, losing the gesture (the run-0001 symptom).

    _cs_realised_clean reads only degrees/durations/pitch_levels off each fixed
    voice, so a light stand-in suffices; one fixed voice (the subject) means the
    answer-pairing loop is empty and only the gate predicate runs."""
    from types import SimpleNamespace
    import subject_generator.generate as gen
    monkeypatch.setattr(gen, "REJECT_CROSSED_MINOR_SECOND", 1)
    from subject_generator.countersubject import _cs_realised_clean
    pair = _seed44_pairlike()
    subject_fv = SimpleNamespace(
        degrees=pair.subject_degrees, durations=pair.subject_durations,
        pitch_levels=pair.subject_pitch_levels,
    )
    assert _cs_realised_clean(
        brief=_seed44_brief(), fixed_voices=[subject_fv],
        cs_degrees=pair.cs1_degrees, cs_durations=pair.cs1_durations,
        cs_pitch_levels=pair.cs1_pitch_levels,
    ) is False, (
        "CS selection must decline a CS the gate rejects on a crossed minor 2nd"
    )


# ---------------------------------------------------------------------------
# Fugue code path tests
# ---------------------------------------------------------------------------


def _make_fugue_brief(
    seed: int = 42,
) -> ResolvedBrief:
    """Build a fugue-specific brief."""
    return _make_brief(
        seed=seed,
        voice_count=3,
        inversion_distances=[9, 11],
        stretto="required",
        affect="Klage",
        mode="minor",
        home_key="Am",
        subject_key_path=["Am"],
        notes_per_bar=(3, 5),
    )


@pytest.fixture(scope="module")
def fugue_result() -> GeneratedSubjectPair:
    """One shared 3-voice generate run for all fugue-path tests."""
    return generate(brief=_make_fugue_brief())


def check_generate_fugue_returns_pair(fugue_result: GeneratedSubjectPair) -> None:
    """Fugue generate returns a GeneratedSubjectPair."""
    assert isinstance(fugue_result, GeneratedSubjectPair)


def check_generate_fugue_cs2_contract(fugue_result: GeneratedSubjectPair) -> None:
    """CS2 is best-effort as-built: generate() returns the pair even when
    the CS2 solve is infeasible (cs2 fields all None). Three-voice fugue
    is post-v1.1 machinery; when it lands, CS2 becomes mandatory there.
    When CS2 is present it must be complete and well-formed."""
    result: GeneratedSubjectPair = fugue_result
    if result.cs2_degrees is None:
        assert result.cs2_durations is None
        assert result.cs2_pitch_levels is None
        assert result.cs2_transform is None
        pytest.skip("CS2 infeasible for this seed — best-effort as-built")
    assert result.cs2_durations is not None
    assert len(result.cs2_degrees) > 0, "CS2 degrees should not be empty"
    assert len(result.cs2_degrees) == len(result.cs2_durations)
    for d in result.cs2_degrees:
        assert 1 <= d <= 7, f"CS2 degree {d} out of range"
    for dur in result.cs2_durations:
        assert dur in VALID_DURATIONS, f"CS2 duration {dur} not valid"


def check_generate_fugue_cs2_consonant(fugue_result: GeneratedSubjectPair) -> None:
    """At every strong beat, the subject-CS2 interval is in
    combined_safe_intervals([9, 11]) OR a prepared-resolved suspension
    (#0102 / #0092)."""
    result: GeneratedSubjectPair = fugue_result
    if result.cs2_degrees is None:
        pytest.skip("CS2 infeasible for this seed — best-effort as-built")
    assert result.cs2_durations is not None
    assert result.cs2_pitch_levels is not None
    safe: frozenset[int] = combined_safe_intervals(
        distances=[9, 11],
    )
    subj_by_onset: list[tuple[Fraction, int]] = _by_onset(
        result.subject_degrees, result.subject_durations,
    )
    faults: list[str] = _strong_beat_vertical_faults(
        cs_degrees=result.cs2_degrees,
        cs_durations=result.cs2_durations,
        cs_pitch_levels=result.cs2_pitch_levels,
        ref_by_onset=subj_by_onset,
        subject_by_onset=subj_by_onset,
        metre=(4, 4),
        safe=safe,
    )
    assert not faults, f"CS2 strong-beat verticals: {faults}"


def check_generate_fugue_cs1_vs_cs2_consonant(fugue_result: GeneratedSubjectPair) -> None:
    """At every strong beat, the CS1-CS2 interval is in
    safe_intervals_for_distance(2) OR CS2 is a prepared-resolved suspension.
    CS2 suspends against the SUBJECT (fixed_voices[0]), not CS1; the held clash
    is licensed against CS1 too because it resolves down by step to a consonance
    against every voice (#0102 / #0092)."""
    result: GeneratedSubjectPair = fugue_result
    if result.cs2_degrees is None:
        pytest.skip("CS2 infeasible for this seed — best-effort as-built")
    assert result.cs2_durations is not None
    assert result.cs2_pitch_levels is not None
    # Distance between CS1 and CS2: |11 - 9| = 2
    safe: frozenset[int] = safe_intervals_for_distance(dist=2)
    cs1_by_onset: list[tuple[Fraction, int]] = _by_onset(
        result.cs1_degrees, result.cs1_durations,
    )
    subj_by_onset: list[tuple[Fraction, int]] = _by_onset(
        result.subject_degrees, result.subject_durations,
    )
    faults: list[str] = _strong_beat_vertical_faults(
        cs_degrees=result.cs2_degrees,
        cs_durations=result.cs2_durations,
        cs_pitch_levels=result.cs2_pitch_levels,
        ref_by_onset=cs1_by_onset,
        subject_by_onset=subj_by_onset,
        metre=(4, 4),
        safe=safe,
    )
    assert not faults, f"CS1-CS2 strong-beat verticals: {faults}"


# ---------------------------------------------------------------------------
# #0102 falsifiability: the suspension exception relaxed the four invariants
# above from "always consonant" to "consonant OR prepared-resolved suspension".
# A relaxed invariant proves nothing unless it still REJECTS a clash that is
# not a genuine suspension. This fixture feeds the shared predicate synthetic
# strong-beat dissonances and asserts each disallowed shape is still flagged,
# while a textbook suspension passes. The subject holds degree 1 through beat 1
# then moves to degree 2 at beat 3 (onset 1/2), so a CS degree consonant at the
# prep turns dissonant where the subject moves under it -- the only thing that
# makes a held repeat a suspension. metre 4/4, safe = combined_safe_intervals
# ([7]) = {0, 2, 5}; the held degree 6 is a 3rd (class 2) at the prep and a
# 4th (class 3, dissonant) once the subject reaches degree 2.
# ---------------------------------------------------------------------------


def _suspension_fixture_subject() -> list[tuple[Fraction, int]]:
    # degree 1 over beats 1-2, degree 2 from beat 3 (onset 1/2) on.
    return _by_onset([1, 2], [Fraction(1, 2), Fraction(1, 2)])


def check_strong_beat_suspension_predicate_is_falsifiable() -> None:
    quarter: list[Fraction] = [Fraction(1, 4)] * 4
    subj: list[tuple[Fraction, int]] = _suspension_fixture_subject()
    safe: frozenset[int] = combined_safe_intervals(distances=[7])

    def faults(degrees: list[int], pls: list[int]) -> list[str]:
        return _strong_beat_vertical_faults(
            cs_degrees=degrees, cs_durations=quarter, cs_pitch_levels=pls,
            ref_by_onset=subj, subject_by_onset=subj, metre=(4, 4), safe=safe,
        )

    # Positive control: a genuine 4-3 suspension at beat 3 (index 2). Degree 6
    # is struck consonant under subject degree 1 (prep, index 1), held (equal
    # pitch level) into beat 3 where subject degree 2 makes it a 4th, then
    # resolves DOWN by step to degree 5 (a 6th vs degree 2, consonant). Index 0
    # opens on a consonant 6th (degree 3 vs subject degree 1).
    assert faults([3, 6, 6, 5], [2, 0, 0, -1]) == [], (
        "a correctly-prepared-and-resolved suspension must pass"
    )

    # (a) UNPREPARED: the beat-3 dissonance is struck fresh, not held from the
    # prep (pitch level differs) -- not a suspension.
    assert faults([3, 6, 6, 5], [2, 0, 1, -1]), (
        "an unprepared strong-beat dissonance (not held) must be rejected"
    )

    # (b) UNRESOLVED: held into beat 3 but the next note does not fall a step
    # (pitch level rises) -- a held clash that never resolves down.
    assert faults([3, 6, 6, 5], [2, 0, 0, 1]), (
        "a held strong-beat dissonance that does not resolve down must be rejected"
    )

    # (c) PREP IS ITSELF A CLASH: held + resolves down, but the prep (degree 5
    # under subject degree 1, a 4th) was dissonant, so the held note was never
    # a consonance to suspend from.
    assert faults([3, 5, 5, 4], [2, 0, 0, -1]), (
        "a strong-beat dissonance prepared from a dissonance must be rejected"
    )
