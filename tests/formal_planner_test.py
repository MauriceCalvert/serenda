"""Tests for the FormalPlan assembler: key/arc/cadence/entry planners,
the runtime invariant mirror of formal_plan.als, and the tracer."""

from fractions import Fraction
from pathlib import Path

import pytest

import tracer as tracer_mod
from common.constants import _ROOT
from common.domain import (
    CadenceSpec,
    FormalPlan,
    GeneratedSubjectPair,
    Instrument,
    InstrumentProfile,
    IntervalVocabulary,
    ResolvedBrief,
    Scoring,
    SubjectZones,
)
from planner import arc_planner, cadence_planner, entry_planner, formal_planner
from planner.key_planner import (
    allocate_key_bars,
    dominant,
    is_major,
    key_at_bar,
    relative,
    subdominant,
    supertonic_minor,
    tonic_midi_class,
)
from tracer import Fault, get_tracer, reset_tracer, set_trace_enabled


TEMPLATES: Path = _ROOT / "data" / "cadences" / "templates.yaml"


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


def _make_scoring() -> Scoring:
    upper: Instrument = Instrument(
        name="harpsichord_rh", sounding_low=53, sounding_high=89,
        written_low=53, written_high=89, transposition=0, monophonic=False,
    )
    lower: Instrument = Instrument(
        name="harpsichord_lh", sounding_low=29, sounding_high=65,
        written_low=29, written_high=65, transposition=0, monophonic=False,
    )
    return Scoring(
        assignments={0: upper, 1: lower},
        preferences={0: "high", 1: "low"},
    )


def _make_pair() -> GeneratedSubjectPair:
    """Two-bar 4/4 subject + CS with simple zones (km 4, fort 2, kad 2)."""
    return GeneratedSubjectPair(
        subject_degrees=[1, 3, 5, 3, 4, 6, 7, 1],
        subject_durations=[Fraction(1, 8)] * 4 + [Fraction(1, 4)] * 2 + [Fraction(1, 2)] * 2,
        answer_degrees=[5, 7, 2, 7, 1, 3, 4, 5],
        answer_durations=[Fraction(1, 8)] * 4 + [Fraction(1, 4)] * 2 + [Fraction(1, 2)] * 2,
        answer_type="tonal",
        cs1_degrees=[5, 3, 1, 5, 6, 4, 2, 3],
        cs1_durations=[Fraction(1, 4)] * 2 + [Fraction(1, 8)] * 4 + [Fraction(1, 2)] * 2,
        cs2_degrees=None,
        cs2_durations=None,
        subject_pitch_levels=[0, 2, 4, 2, 3, 5, 6, 7],
        cs1_pitch_levels=[0, -2, -4, 0, 1, -1, -3, -2],
        cs2_pitch_levels=None,
        zones=SubjectZones(
            kopfmotiv_end=4, fortspinnung_end=6, kadenz_end=8, codetta_end=None,
        ),
        home_key="C",
        metre=(4, 4),
        cs1_transform="cp_sat",
        stretto_offset=Fraction(1, 2),
    )


def _make_brief(**overrides) -> ResolvedBrief:
    defaults: dict = dict(
        genre="invention",
        affect="Freude",
        mode="major",
        home_key="C",
        subject_key_path=["C", "C", "G", "Am", "Dm", "C"],
        answer_key_path=None,
        archetype="scalar",
        metre=(4, 4),
        voice_count=2,
        subject_length_bars=2,
        inversion_distances=[7],
        stretto="expected",
        opening_degree=1,
        harmonic_rhythm="bar",
        scope="medium",
        opening_octave=4,
        codetta="none",
        subject_modulates=False,
        answer_interval=8,
        exordium="standard_exposition",
        instrument_profile=InstrumentProfile(
            name="harpsichord", max_leap=12, requires_rest=False, breath_unit=None,
        ),
        seed=42,
        sequenceability_weight=0.9,
        rhythmic_archetype="running",
        notes_per_bar=(4, 7),
        contour="arch",
        interval_vocabulary=IntervalVocabulary(
            step_bias=0.7, max_leap_semitones=7, ascending_bias=0.6,
            chromaticism="none", min_characteristic_leap_semitones=4,
        ),
    )
    defaults.update(overrides)
    return ResolvedBrief(**defaults)


# ---------------------------------------------------------------------------
# key_planner
# ---------------------------------------------------------------------------


def check_allocate_key_bars_dedupes_and_anchors() -> None:
    journey = allocate_key_bars(
        keys=["C", "C", "G", "Am", "Dm", "C"], total_bars=34,
    )
    assert journey[0] == (1, "C")
    assert [k for _, k in journey] == ["C", "G", "Am", "Dm", "C"]
    bars = [b for b, _ in journey]
    assert bars == sorted(bars)
    assert journey[-1][0] == round(34 * 0.8)
    assert all(1 <= b <= 34 for b in bars)


def check_allocate_key_bars_too_short_asserts() -> None:
    with pytest.raises(AssertionError):
        allocate_key_bars(keys=["C", "G", "C"], total_bars=4)


def check_key_at_bar() -> None:
    journey = [(1, "C"), (13, "G"), (27, "C")]
    assert key_at_bar(key_journey=journey, bar=1) == "C"
    assert key_at_bar(key_journey=journey, bar=13) == "G"
    assert key_at_bar(key_journey=journey, bar=26) == "G"
    assert key_at_bar(key_journey=journey, bar=34) == "C"


def check_key_arithmetic() -> None:
    assert dominant("C") == "G" and dominant("F") == "C"
    assert dominant("Am") == "Em"
    assert subdominant("G") == "C" and subdominant("C") == "F"
    assert relative("C") == "Am" and relative("Am") == "C"
    assert relative("G") == "Em"
    assert supertonic_minor("C") == "Dm" and supertonic_minor("G") == "Am"
    assert is_major("C") and not is_major("Am")
    assert tonic_midi_class("Am") == 9


# ---------------------------------------------------------------------------
# arc_planner
# ---------------------------------------------------------------------------


def check_plan_arc_arch_curve() -> None:
    arc = arc_planner.plan_arc(
        total_bars=34, curve_name="arch", scoring=_make_scoring(),
    )
    assert len(arc.tension_curve) == 34
    assert all(0.0 <= t <= 1.0 for t in arc.tension_curve)
    # arch peaks at 75% position (0.9), so the climax sits near bar 26.
    assert arc.climax_bar == round(0.75 * 33) + 1
    assert arc.tension_curve[arc.climax_bar - 1] == max(arc.tension_curve)
    # Apices: both voices at the 80th percentile of their ranges (the
    # lower voice mirrors the upper so the climax stays coupled).
    assert arc.register_apex_upper == 53 + round(0.8 * 36)
    assert arc.register_apex_lower == 29 + round(0.8 * 36)


def check_plan_arc_unknown_curve_asserts() -> None:
    with pytest.raises(AssertionError, match="not in"):
        arc_planner.plan_arc(
            total_bars=34, curve_name="nonexistent", scoring=_make_scoring(),
        )


def check_tension_at_bounds() -> None:
    arc = arc_planner.plan_arc(
        total_bars=20, curve_name="arch", scoring=_make_scoring(),
    )
    assert arc_planner.tension_at(arc=arc, bar=1) == arc.tension_curve[0]
    with pytest.raises(IndexError):
        arc_planner.tension_at(arc=arc, bar=0)
    with pytest.raises(IndexError):
        arc_planner.tension_at(arc=arc, bar=21)


def check_register_target_within_range_all_bars() -> None:
    scoring = _make_scoring()
    arc = arc_planner.plan_arc(total_bars=34, curve_name="arch", scoring=scoring)
    for bar in range(1, 35):
        for voice in (0, 1):
            lo, hi = arc_planner.register_target(
                arc=arc, voice=voice, bar=bar, scoring=scoring, total_bars=34,
            )
            inst = scoring.assignments[voice]
            assert inst.sounding_low <= lo < hi <= inst.sounding_high
            assert hi - lo >= 7


# ---------------------------------------------------------------------------
# cadence_planner tables
# ---------------------------------------------------------------------------


def check_cadence_type_table() -> None:
    assert cadence_planner.cadence_type_for(tension=0.1, structural_weight="final") == "PAC"
    # v1.1 item 4: a peak-tension major arrival refuses to close.
    assert cadence_planner.cadence_type_for(tension=0.8, structural_weight="major") == "DC"
    assert cadence_planner.cadence_type_for(tension=0.9, structural_weight="final") == "PAC"
    assert cadence_planner.cadence_type_for(tension=0.7, structural_weight="major") == "PAC"
    assert cadence_planner.cadence_type_for(tension=0.45, structural_weight="major") == "IAC"
    assert cadence_planner.cadence_type_for(tension=0.2, structural_weight="major") == "HC"
    # v1.3 item 9 (operator: resolve): the minor DC row — a
    # peak-tension minor arrival also refuses to close.
    assert cadence_planner.cadence_type_for(tension=0.9, structural_weight="minor") == "DC"
    assert cadence_planner.cadence_type_for(tension=0.5, structural_weight="minor") == "HC"


def check_cadence_template_selection() -> None:
    """v1.1 item 3c: PAC templates vary with tension; other types keep
    their base template."""
    assert cadence_planner.template_for(
        cadence_type="PAC", tension=0.8, is_final=False,
    ) == "cadenza_doppia"
    assert cadence_planner.template_for(
        cadence_type="PAC", tension=0.5, is_final=False,
    ) == "cadenza_composta"
    assert cadence_planner.template_for(
        cadence_type="PAC", tension=0.45, is_final=True,
    ) == "cadenza_trillata"
    assert cadence_planner.template_for(
        cadence_type="PAC", tension=0.2, is_final=True,
    ) == "cadenza_composta"
    assert cadence_planner.template_for(
        cadence_type="HC", tension=0.9, is_final=False,
    ) == "half_cadence"


def check_suspension_table() -> None:
    assert cadence_planner.suspension_for(tension=0.8, inversion_interval=9) == "4-3"
    assert cadence_planner.suspension_for(tension=0.8, inversion_interval=7) == "7-6"
    assert cadence_planner.suspension_for(tension=0.5, inversion_interval=7) == "7-6"
    assert cadence_planner.suspension_for(tension=0.3, inversion_interval=7) is None


# ---------------------------------------------------------------------------
# entry_planner units
# ---------------------------------------------------------------------------


def check_treatment_table() -> None:
    """v1.1 item 2: the table proposes treatments again (the
    realisation gate in _build_entry disposes)."""
    pair = _make_pair()
    assert entry_planner.treatment_for(
        section="exposition", tension=0.9, voice_count=2, pair=pair,
    ) == "statement"
    assert entry_planner.treatment_for(
        section="development", tension=0.8, voice_count=2, pair=pair,
    ) == "stretto"
    assert entry_planner.treatment_for(
        section="development", tension=0.6, voice_count=2, pair=pair,
    ) == "inversion"
    assert entry_planner.treatment_for(
        section="development", tension=0.4, voice_count=2, pair=pair,
    ) == "fragmentation"
    assert entry_planner.treatment_for(
        section="development", tension=0.2, voice_count=2, pair=pair,
    ) == "statement"
    no_stretto = GeneratedSubjectPair(
        **{**pair.__dict__, "stretto_offset": None},
    )
    assert entry_planner.treatment_for(
        section="development", tension=0.8, voice_count=2, pair=no_stretto,
    ) == "inversion"
    assert entry_planner.treatment_for(
        section="peroration", tension=0.7, voice_count=2, pair=no_stretto,
    ) == "statement"


def _scalar_canon_pair() -> GeneratedSubjectPair:
    """A subject that is a rising diatonic scale, imitated at a 7-note
    (an octave) stretto delay: at every common offset both voices sound
    an octave apart and step up together -- parallel octaves. The octave
    class is INVARIANT under both octave shift and voice inversion, so
    neither the anchor grid nor a crossing can escape it. The realisation
    gate must therefore REJECT the stretto rather than ship the parallel
    (#0023 Layer 2)."""
    import dataclasses as _dc
    pls: list[int] = list(range(16))
    return _dc.replace(
        _make_pair(),
        subject_degrees=[(pl % 7) + 1 for pl in pls],
        subject_durations=[Fraction(1, 8)] * 16,
        subject_pitch_levels=pls,
        stretto_offset=Fraction(7, 8),
    )


def check_irreducible_stretto_parallel_is_rejected_at_source() -> None:
    """#0023 Layer 2 + #0050: the realisation gate never ships a stretto
    with a self-imitation parallel.

    The octave-canon fixture parallels octaves at its canonical octave
    delay, and the octave class is invariant under both octave shift and
    voice inversion -- so with the delay PINNED to the canonical (the
    pre-#0050 world, here forced by stubbing the delay candidate set) the
    anchor grid cannot escape it and the gate must fall back to a
    fault-free non-stretto entry. Falsifiable: stub-pinned, the stretto
    candidate must parallel AND the shipped entry must not be a stretto.

    #0050 adds the stretto DELAY as a search dimension: at a non-octave
    delay the same scale imitates in thirds/sevenths, not octaves, so the
    gate now PREFERS re-delaying to a clean stretto over dropping the
    device. Falsifiable: with the full candidate set the shipped entry is
    a parallel-free stretto whose delay has moved off the canonical."""
    from checker.piece_checker import check_piece
    from entry.entry_renderer import render_entry

    pair = _scalar_canon_pair()
    scoring = _make_scoring()
    total_bars: int = 32
    arc = arc_planner.plan_arc(
        total_bars=total_bars, curve_name="arch", scoring=scoring,
    )
    bl: Fraction = Fraction(pair.metre[0], pair.metre[1])
    canonical: Fraction = pair.stretto_offset

    # --- Pre-#0050 world: delay pinned to the canonical octave offset. ---
    real_candidates = entry_planner._stretto_delay_candidates
    entry_planner._stretto_delay_candidates = (
        lambda canonical, subject_durations, metre: [canonical]
    )
    try:
        # Arm 1: pinned, the stretto candidate carries a parallel the
        # octave-anchor grid cannot escape (else the fixture is vacuous).
        _spec, pinned_faults = entry_planner._best_candidate_for_treatment(
            bar=10, local_key="C", lead_voice=1, treatment="stretto",
            entry_bars=2, pair=pair, arc=arc, scoring=scoring,
            total_bars=total_bars,
        )
        assert any(f.kind == "parallel_perfect" for f in pinned_faults), (
            f"fixture is not an irreducible-at-canonical stretto: {pinned_faults}"
        )
        # Arm 2: pinned, _build_entry falls back to a fault-free non-stretto.
        pinned_spec = entry_planner._build_entry(
            bar=10, local_key="C", lead_voice=1, treatment="stretto",
            entry_bars=2, pair=pair, arc=arc, scoring=scoring,
            total_bars=total_bars, voice_count=2,
        )
        assert pinned_spec.treatment != "stretto", (
            "the parallel-faulting stretto was shipped, not rejected"
        )
        pinned_notes = render_entry(spec=pinned_spec, pair=pair, bar_length=bl)
        assert not any(
            f.kind == "parallel_perfect"
            for f in check_piece(notes=pinned_notes, metre=pair.metre)
        ), "the fallback entry still parallels"
    finally:
        entry_planner._stretto_delay_candidates = real_candidates

    # --- #0050 world: the delay search resolves the parallel in place. ---
    spec = entry_planner._build_entry(
        bar=10, local_key="C", lead_voice=1, treatment="stretto",
        entry_bars=2, pair=pair, arc=arc, scoring=scoring,
        total_bars=total_bars, voice_count=2,
    )
    assert spec.treatment == "stretto", (
        "a clean re-delayed stretto exists; the gate dropped the device anyway"
    )
    assert spec.delay != canonical, (
        "the gate kept the paralleling canonical delay instead of re-delaying"
    )
    notes = render_entry(spec=spec, pair=pair, bar_length=bl)
    assert not any(
        f.kind == "parallel_perfect"
        for f in check_piece(notes=notes, metre=pair.metre)
    ), "the re-delayed stretto still parallels"


def _force_flush_peroration_args() -> dict:
    """A layout where the full 2-bar dominant-prep peroration position
    collides with a development entry, so the pre-#0035 code fell back to
    the flush position (entry ending one bar before the cadence, leaving
    no episode bar for the close's preparation).

    total_bars 20, entry_bars 2, final PAC at 20 ([19, 20]). Full-prep
    candidate = 19 - 2 - 2 = bar 15; an intermediate cadence at 13 places
    a development entry at [14, 15], so bar 15 is taken and the full-prep
    position is rejected -- exactly the #0035 squeeze."""
    scoring = _make_scoring()
    total_bars: int = 20
    arc = arc_planner.plan_arc(
        total_bars=total_bars, curve_name="arch", scoring=scoring,
    )

    def _cad(bar: int, is_final: bool) -> CadenceSpec:
        tension: float = arc_planner.tension_at(arc=arc, bar=bar)
        template_name: str = cadence_planner.template_for(
            cadence_type="PAC", tension=tension, is_final=is_final,
        )
        return CadenceSpec(
            bar=bar, cadence_type="PAC", local_key="C",
            suspension=cadence_planner.suspension_for(
                tension=tension, inversion_interval=7,
            ),
            bars=2,
            octaves=cadence_planner._octaves_for(
                template_name=template_name, local_key="C",
                start_bar=bar - 1, arc=arc, scoring=scoring,
                total_bars=total_bars, metre=(4, 4), templates_path=TEMPLATES,
            ),
            template=template_name,
        )

    cadences = [_cad(bar=13, is_final=False), _cad(bar=20, is_final=True)]
    return dict(
        key_journey=[(1, "C")],
        cadences=cadences,
        arc=arc,
        pair=_make_pair(),
        voice_count=2,
        total_bars=total_bars,
        scoring=scoring,
    )


def check_peroration_reserves_a_pre_cadential_bar() -> None:
    """#0035: a terminal PAC always keeps at least one episode bar before
    it for the dominant preparation -- the peroration never lands flush
    against the close. Falsifiable: the pre-#0035 flush fallback put an
    entry on bar total_bars - 2 (here bar 18), the bar
    harmonic_planner._apply_dominant_prep walks back into; that made the
    prep skip. The fixture forces that fallback path."""
    args = _force_flush_peroration_args()
    entries = entry_planner.plan_entries(**args)
    total_bars: int = args["total_bars"]
    prep_bar: int = total_bars - 2  # where _apply_dominant_prep starts
    owned: set[int] = set()
    for e in entries:
        owned.update(range(e.bar, e.bar + e.entry_bars))
    assert prep_bar not in owned, (
        f"bar {prep_bar} (the terminal PAC's prep bar) is entry-owned: "
        f"{sorted(owned)} -- the peroration was placed flush (#0035)"
    )
    # The full-prep position is blocked here, so the peroration takes the
    # one-bar-reserving fallback rather than being dropped: an entry ends
    # exactly two bars before the cadence resolves.
    assert any(e.bar + e.entry_bars - 1 == total_bars - 3 for e in entries), (
        "expected a peroration at the one-bar-prep fallback position"
    )
    assert entry_planner.plan_entries(**args) == entries, "non-deterministic"


def check_final_cadence_voices_stay_within_spacing_ceiling() -> None:
    """#0038: the final cadence's soprano-bass span must stay within
    PIECE_MAX_SPACING_SEMITONES. The cadenza_trillata close on a 30-bar
    arch lands the soprano apex over a low dominant-pedal bass; pre-#0038
    that gap was 31 semitones (one over the ceiling). _octaves_for lifts
    the bass pedal so the running span is bounded. Falsifiable: without
    the lift the span is 31 and this assert fails."""
    from common.constants import PIECE_MAX_SPACING_SEMITONES
    scoring = _make_scoring()
    arc = arc_planner.plan_arc(
        total_bars=30, curve_name="arch", scoring=scoring,
    )
    octaves = cadence_planner._octaves_for(
        template_name="cadenza_trillata", local_key="C", start_bar=29,
        arc=arc, scoring=scoring, total_bars=30, metre=(4, 4),
        templates_path=TEMPLATES,
    )
    template = cadence_planner.load_cadence_template(
        templates_path=TEMPLATES, name="cadenza_trillata", metre=(4, 4),
    )
    sop_v, bass_v = sorted(octaves)
    sop_pitches = [
        entry_planner._degree_octave_midi(degree=d, octave=o, key="C")
        for d, o in zip(template.soprano.degrees, octaves[sop_v])
    ]
    bass_pitches = [
        entry_planner._degree_octave_midi(degree=d, octave=o, key="C")
        for d, o in zip(template.bass.degrees, octaves[bass_v])
    ]
    span = max(sop_pitches) - min(bass_pitches)
    assert span <= PIECE_MAX_SPACING_SEMITONES, (
        f"final cadence span {span} > ceiling {PIECE_MAX_SPACING_SEMITONES} "
        f"(soprano max {max(sop_pitches)}, bass min {min(bass_pitches)})"
    )
    # No voice crossing: every bass note stays below the soprano floor.
    assert max(bass_pitches) < min(sop_pitches), (
        f"bass max {max(bass_pitches)} crosses soprano min {min(sop_pitches)}"
    )


def check_assign_octaves_stays_in_register() -> None:
    octaves = entry_planner.assign_octaves(
        degrees=[1, 3, 5, 3, 4, 6, 7, 1], key="C", register=(60, 72),
    )
    pitches = [
        entry_planner._degree_octave_midi(degree=d, octave=o, key="C")
        for d, o in zip([1, 3, 5, 3, 4, 6, 7, 1], octaves)
    ]
    assert all(60 <= p <= 72 for p in pitches), pitches


def check_assign_octaves_prefers_register_over_proximity() -> None:
    """Degrees [5, 1] in C, register (60, 72): from G4=67 the nearest
    C is C5=72 or C4=60 (tie at 5 -> prefer lower octave -> C4=60);
    C3=48 (outside) must not be chosen."""
    octaves = entry_planner.assign_octaves(degrees=[5, 1], key="C", register=(60, 72))
    pitch = entry_planner._degree_octave_midi(degree=1, octave=octaves[1], key="C")
    assert pitch in (60, 72)


def check_assign_octaves_impossible_register_raises() -> None:
    with pytest.raises(ValueError, match="No octave places"):
        entry_planner.assign_octaves(degrees=[1, 2], key="C", register=(61, 62))


# ---------------------------------------------------------------------------
# Full assembly
# ---------------------------------------------------------------------------


def _plan() -> FormalPlan:
    return formal_planner.plan(
        brief=_make_brief(),
        pair=_make_pair(),
        scoring=_make_scoring(),
        tension_curve="arch",
    )


def check_plan_returns_validated_formal_plan() -> None:
    plan = _plan()
    assert plan.coverage_validated is True
    assert plan.genre == "invention"
    assert plan.voice_count == 2
    # Seed-aware form (v1.3 item 1): bars drawn from the genre range,
    # deterministic per seed.
    lo, hi = formal_planner.GENRE_BARS_RANGE["invention"]
    assert lo <= plan.total_bars <= hi
    assert _plan().total_bars == plan.total_bars  # same seed, same form
    assert len(plan.entries) >= 2
    assert len(plan.cadences) >= 1
    assert len(plan.episodes) >= 1


def check_plan_exposition_shape() -> None:
    plan = _plan()
    expo = sorted(plan.entries, key=lambda e: e.bar)[:2]
    assert expo[0].bar == 1 and expo[0].lead_voice == 0
    assert expo[0].treatment == "statement"
    assert expo[1].bar == 1 + expo[0].entry_bars and expo[1].lead_voice == 1


def check_plan_last_cadence_is_final_pac() -> None:
    plan = _plan()
    last = max(plan.cadences, key=lambda c: c.bar)
    assert last.cadence_type == "PAC"
    assert last.bar == plan.total_bars
    assert last.local_key == "C"


def check_plan_stretto_iff_delay() -> None:
    plan = _plan()
    for e in plan.entries:
        assert (e.treatment == "stretto") == (e.delay is not None)


def check_plan_octaves_present_for_active_voices() -> None:
    plan = _plan()
    for e in plan.entries:
        assert e.lead_voice in e.octaves
        assert len(e.octaves[e.lead_voice]) > 0
    for c in plan.cadences:
        assert sorted(c.octaves) == [0, 1]


def check_validate_invariants_rejects_gap() -> None:
    plan = _plan()
    with pytest.raises(ValueError, match="Coverage gaps"):
        formal_planner.validate_plan_invariants(
            entries=plan.entries,
            episodes=plan.episodes[:-1] if len(plan.episodes) > 1 else [],
            cadences=plan.cadences,
            total_bars=plan.total_bars,
            voice_count=plan.voice_count,
        )


def check_validate_invariants_rejects_short_total() -> None:
    with pytest.raises(ValueError, match="below the invention minimum"):
        formal_planner.plan(
            brief=_make_brief(),
            pair=_make_pair(),
            scoring=_make_scoring(),
            tension_curve="arch",
            total_bars=8,
        )


# ---------------------------------------------------------------------------
# Tracer
# ---------------------------------------------------------------------------


def check_tracer_disabled_by_default(tmp_path: Path) -> None:
    reset_tracer()
    set_trace_enabled(False)
    t = get_tracer()
    t.start(genre="invention", affect="Freude", key="C", output_dir=tmp_path)
    assert t.write(tmp_path) is None
    assert list(tmp_path.iterdir()) == []


def check_tracer_plan_and_write(tmp_path: Path) -> None:
    set_trace_enabled(True)
    t = reset_tracer()
    t.start(genre="invention", affect="Freude", key="C", output_dir=tmp_path)
    plan = _plan()
    t.trace_plan(plan=plan, affect="Freude", tempo=96)
    out = t.get_output()
    assert f"L1 Plan: {plan.total_bars} bars" in out
    assert "L2 Entry" in out
    assert "L2 Episode" in out
    assert "L2 Cadence" in out
    t.trace_faults(faults=[])
    assert "Faults: 0 error(s), 0 warning(s)" in t.get_output()
    t.trace_faults(faults=[
        Fault(bar=3, beat=1.0, category="parallel_perfect", message="G/D to A/E"),
    ])
    assert "parallel_perfect" in t.get_output()
    assert "3.1" in t.get_output()
    path = t.write(tmp_path)
    assert path is not None and path.exists()
    assert path.suffix == ".trace"
    set_trace_enabled(False)
    reset_tracer()


def check_tracer_singleton() -> None:
    assert get_tracer() is get_tracer()
