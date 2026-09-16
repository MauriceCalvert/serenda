"""Tests for the FormalPlan assembler: key/arc/cadence/entry planners,
the runtime plan invariants, and the tracer.

`_make_brief` constructs a `ResolvedBrief` directly and never resolves
`data/genres/`, so the genre is an opaque LABEL here and `_GENRE` is a placeholder
(M010: no code hard-codes a genre). Where a test needs the length geometry it asks
`_genre_length_bounds` for it rather than indexing a genre-keyed table by hand --
roster-independent, and a better assertion besides.
"""

import dataclasses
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
    IntervalVocabulary,
    ResolvedBrief,
    Scoring,
    SubjectZones,
)
from planner import arc_planner, cadence_planner, entry_planner, formal_planner
from planner import entry_planner_build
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

# An opaque label. `_make_brief` never resolves `data/genres/`, so any string serves and
# naming a real genre would pin this file to a roster it does not consult (M010).
_GENRE: str = "placeholder_genre"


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
        genre=_GENRE,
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
        subject_modulates=False,
        answer_interval=8,
        exordium="standard_exposition",        seed=42,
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
    # Apices: each voice at the 80th percentile of its OWN range (voice 0 the
    # upper instrument, voice 1 the lower).
    assert arc.register_apex[0] == 53 + round(0.8 * 36)
    assert arc.register_apex[1] == 29 + round(0.8 * 36)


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


# The old tension type-table (`cadence_type_for`) and tension template-table
# (`template_for`) were replaced by the canonical cadence policy (finding
# #0071): type follows the structural slot, realisation follows the tells and a
# seeded variant. Those decisions are now covered by cadence_policy_test.py.


def check_suspension_table() -> None:
    assert cadence_planner.suspension_for(tension=0.8, inversion_interval=9) == "4-3"
    assert cadence_planner.suspension_for(tension=0.8, inversion_interval=7) == "7-6"
    assert cadence_planner.suspension_for(tension=0.5, inversion_interval=7) == "7-6"
    assert cadence_planner.suspension_for(tension=0.3, inversion_interval=7) is None


# ---------------------------------------------------------------------------
# entry_planner units
# ---------------------------------------------------------------------------


def check_treatment_table() -> None:
    """The device arc the development deploys (the table PROPOSES; the
    realisation gate in _build_entry disposes). Grounded in the Bach two-part
    inventions: prime between, INVERSION on a rotating ~1/3 schedule (by
    dev_index), STRETTO near the dramaturgic peak."""
    pair = _make_pair()
    # Exposition is always a plain statement.
    assert entry_planner.treatment_for(
        span="exposition", tension=0.9, voice_count=2, pair=pair,
    ) == "statement"
    # The peak (tension >= STRETTO_DEV_TENSION) deploys a stretto when viable.
    assert entry_planner.treatment_for(
        span="development", tension=0.8, voice_count=2, pair=pair,
    ) == "stretto"
    # Below the peak, INVERSION lands on the rotating 1/3 slot (dev_index % 3 == 2)
    # and prime elsewhere -- independent of the exact tension.
    assert entry_planner.treatment_for(
        span="development", tension=0.6, voice_count=2, pair=pair, dev_index=2,
    ) == "inversion"
    assert entry_planner.treatment_for(
        span="development", tension=0.6, voice_count=2, pair=pair, dev_index=0,
    ) == "statement"
    assert entry_planner.treatment_for(
        span="development", tension=0.4, voice_count=2, pair=pair, dev_index=1,
    ) == "statement"
    no_stretto = GeneratedSubjectPair(
        **{**pair.__dict__, "stretto_offset": None},
    )
    # The peak without a viable stretto still deploys a device: inversion.
    assert entry_planner.treatment_for(
        span="development", tension=0.8, voice_count=2, pair=no_stretto,
    ) == "inversion"
    assert entry_planner.treatment_for(
        span="peroration", tension=0.7, voice_count=2, pair=no_stretto,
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


def check_irreducible_stretto_parallel_redelays_or_surfaces(monkeypatch) -> None:
    """#0050 + no-fallback (operator ruling 2026-08-24): the gate resolves a
    self-imitation parallel by RE-DELAYING the stretto, and when it cannot it
    ships the stretto AS a stretto with the parallel surfaced -- it NEVER
    substitutes another treatment (the #0023 statement/inversion fallback is
    retired; fallback is a sin).

    The octave-canon fixture parallels octaves at its canonical octave delay, and
    the octave class is invariant under both octave shift and voice inversion -- so
    with the delay PINNED to the canonical (here forced by stubbing the delay
    candidate set) the anchor grid cannot escape it. The entry is kept as a stretto
    and the parallel SURFACES (a warning since 2026-08-28, not a gate) rather than
    the device being substituted. Falsifiable: stub-pinned, the stretto candidate
    must parallel AND the shipped entry is STILL a stretto that carries the parallel
    (not a substituted clean treatment).

    #0050 adds the stretto DELAY as a search dimension: at a non-octave delay the
    same scale imitates in thirds/sevenths, not octaves, so the gate re-delays to a
    clean stretto WITHIN the treatment. Falsifiable: with the full candidate set the
    shipped entry is a parallel-free stretto whose delay has moved off the
    canonical."""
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

    # --- Pre-#0050 world: delay pinned to the canonical octave offset. The
    # monkeypatch fixture restores the real candidate set at teardown even if an
    # assertion below fails (no try/except, L001); undo() restores it in-test
    # before the #0050 world span.
    # _stretto_delay_candidates + _best_candidate_for_treatment now live in the
    # entry_planner_build sibling (M008 split); patch where the name is looked up.
    monkeypatch.setattr(
        entry_planner_build, "_stretto_delay_candidates",
        lambda canonical, subject_durations, metre: [canonical],
    )
    # Arm 1: pinned, the stretto candidate carries a parallel the octave-anchor grid cannot escape
    # (else the fixture is vacuous). parallel_perfect is a WARNING at the piece level since 2026-08-28
    # (checker_bach_calibration.md), so the entry planner's error-only tally no longer carries it --
    # verify the parallel on the candidate's rendered surface instead.
    _spec, _ = entry_planner._best_candidate_for_treatment(
        bar=10, local_key="C", lead_voice=1, treatment="stretto",
        entry_bars=2, pair=pair, arc=arc, scoring=scoring,
        total_bars=total_bars,
    )
    assert any(
        f.kind == "parallel_perfect"
        for f in check_piece(notes=render_entry(spec=_spec, pair=pair, bar_length=bl),
                             metre=pair.metre)
    ), "fixture is not an irreducible-at-canonical stretto (the pinned candidate must parallel)"
    # Arm 2: pinned (no clean delay available), _build_entry keeps the entry AS a
    # stretto and SURFACES the parallel -- it never substitutes another treatment
    # (fallback retired, operator ruling 2026-08-24). E010 gates the faulty surface.
    pinned_spec = entry_planner._build_entry(
        bar=10, local_key="C", lead_voice=1, treatment="stretto",
        entry_bars=2, pair=pair, arc=arc, scoring=scoring,
        total_bars=total_bars, voice_count=2,
    )
    assert pinned_spec.treatment == "stretto", (
        "the entry was substituted to another treatment -- the retired fallback"
    )
    pinned_notes = render_entry(spec=pinned_spec, pair=pair, bar_length=bl)
    assert any(
        f.kind == "parallel_perfect"
        for f in check_piece(notes=pinned_notes, metre=pair.metre)
    ), "the pinned stretto should ship its irreducible parallel (surfaced, not substituted away)"
    monkeypatch.undo()  # restore the real candidates for the #0050 world below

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
    """A layout where the full 2-bar dominant-prep peroration position is
    blocked, so the peroration must take the one-bar-prep fallback rather than
    landing flush against the close (leaving no episode bar for its preparation).

    total_bars 20, entry_bars 2, final PAC at 20 ([19, 20]). Full-prep candidate
    = 19 - 2 - 2 = bar 15; an intermediate cadence at 15 (bars [14, 15]) occupies
    it, so the full-prep position is rejected and the peroration takes the
    one-bar-prep fallback at bar 16 (ending at 17) -- exactly the #0035 squeeze.
    (Under the density-grid development this is a `continuous_flow: false` shape:
    the block is the interior cadence itself, not a per-cadence development
    entry, which the grid no longer plants.)"""
    scoring = _make_scoring()
    total_bars: int = 20
    arc = arc_planner.plan_arc(
        total_bars=total_bars, curve_name="arch", scoring=scoring,
    )

    def _cad(bar: int, is_final: bool) -> CadenceSpec:
        tension: float = arc_planner.tension_at(arc=arc, bar=bar)
        # This fixture only needs a valid 2-bar PAC; the composta is the
        # ungated default realisation (the peroration logic under test is
        # independent of which PAC template is stamped).
        template_name: str = "cadenza_composta"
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
                is_final=is_final,
            ),
            template=template_name,
        )

    cadences = [_cad(bar=15, is_final=False), _cad(bar=20, is_final=True)]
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


def check_final_cadence_bass_is_grounded() -> None:
    """P1.3: the FINAL cadence grounds its bass on a low root rather than the
    arc's raised final-bar register, so the close resolves low. The #0038 lift
    no longer applies to the final (the spacing ceiling is a warning there); it
    still bounds INTERIOR cadences. Two falsifiable claims: (1) with the is_final
    grounding inert the final bass would sit at the same register as the
    interior path -- so min(final_bass) must be strictly below min(interior_bass);
    (2) the interior path's span stays within the ceiling (the #0038 lift)."""
    from common.constants import PIECE_MAX_SPACING_SEMITONES
    scoring = _make_scoring()
    arc = arc_planner.plan_arc(
        total_bars=30, curve_name="arch", scoring=scoring,
    )
    template = cadence_planner.load_cadence_template(
        templates_path=TEMPLATES, name="cadenza_finale", metre=(4, 4),
    )

    def _pitches(is_final: bool) -> tuple[list[int], list[int]]:
        octaves = cadence_planner._octaves_for(
            template_name="cadenza_finale", local_key="C", start_bar=29,
            arc=arc, scoring=scoring, total_bars=30, metre=(4, 4),
            templates_path=TEMPLATES, is_final=is_final,
        )
        sop_v, bass_v = sorted(octaves)
        sop = [
            entry_planner._degree_octave_midi(degree=d, octave=o, key="C")
            for d, o in zip(template.soprano.degrees, octaves[sop_v])
        ]
        bass = [
            entry_planner._degree_octave_midi(degree=d, octave=o, key="C")
            for d, o in zip(template.bass.degrees, octaves[bass_v])
        ]
        return sop, bass

    final_sop, final_bass = _pitches(is_final=True)
    interior_sop, interior_bass = _pitches(is_final=False)

    # (1) The final grounds the bass strictly lower than the non-final path.
    assert min(final_bass) < min(interior_bass), (
        f"final bass min {min(final_bass)} not grounded below the interior "
        f"path's {min(interior_bass)} (P1.3 grounding inert)"
    )
    # No voice crossing in either: every bass note stays below the soprano floor.
    assert max(final_bass) < min(final_sop), (
        f"final bass max {max(final_bass)} crosses soprano min {min(final_sop)}"
    )
    assert max(interior_bass) < min(interior_sop), (
        f"interior bass max {max(interior_bass)} crosses soprano min "
        f"{min(interior_sop)}"
    )
    # (2) The #0038 lift still bounds the INTERIOR cadence span to the ceiling.
    interior_span = max(interior_sop) - min(interior_bass)
    assert interior_span <= PIECE_MAX_SPACING_SEMITONES, (
        f"interior cadence span {interior_span} > ceiling "
        f"{PIECE_MAX_SPACING_SEMITONES}"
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


def check_a_form_with_no_geometry_is_rejected() -> None:
    """The "no third state" gate, at the granularity the 2026-08-06 ruling moved it to.

    It replaces `genre_length_test`'s `check_a_genre_in_neither_route_is_rejected`, which
    went with the assert it covered: the authored route resolves through TWO tables, so
    the question is whether the FORM declares a geometry, never whether the GENRE tunes
    one. An unknown genre is legal -- it takes the form's default -- and an unknown form
    is not, because nothing is left to default to.
    """
    with pytest.raises(AssertionError, match="no default bar geometry"):
        formal_planner._genre_length_bounds(genre=_GENRE, form="not_a_form")


def check_an_untuned_genre_takes_its_forms_default() -> None:
    """The other half: the gate is on the form, so a genre absent from both tuned tables
    resolves rather than throwing."""
    form: str = _make_brief().composition_model
    assert _GENRE not in formal_planner.GENRE_BARS_RANGE
    got = formal_planner._genre_length_bounds(genre=_GENRE, form=form)
    assert got == (formal_planner._FORM_DEFAULT_MIN_BARS[form],
                   formal_planner._FORM_DEFAULT_BARS_RANGE[form])


def check_plan_returns_validated_formal_plan() -> None:
    plan = _plan()
    assert plan.coverage_validated is True
    assert plan.genre == _GENRE
    assert plan.voice_count == 2
    # Seed-aware form (v1.3 item 1): bars drawn from the genre range,
    # deterministic per seed.
    _min, (lo, hi) = formal_planner._genre_length_bounds(
        genre=_GENRE, form=_make_brief().composition_model)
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


def check_plan_last_cadence_is_audible_final() -> None:
    # The final close is a distinctly audible AUTHENTIC cadence -- perfect (PAC) or,
    # since the cadence redesign, the imperfect/tenth (IAC) drawn from the family
    # (operator ruling 2026-07-21: any audible cadence may close, not only a PAC;
    # LastCadenceIsPAC -> LastCadenceIsAudible). The default genre draws the authentic
    # family, so the close is one of {PAC, IAC}.
    plan = _plan()
    last = max(plan.cadences, key=lambda c: c.bar)
    assert last.cadence_type in ("PAC", "IAC")
    assert last.bar == plan.total_bars
    assert last.local_key == "C"


def check_plan_appends_the_final_past_the_declared_body() -> None:
    """The close engine (close_append, unified_close.md Stage 3): the body's spans fill exactly
    `body_bars`, the final cadence starts on the very next bar, and the piece is the body plus
    the final's own span -- the S5.10 shape the post-close gate asserts on every plan."""
    plan = _plan()
    final = max(plan.cadences, key=lambda c: c.bar)
    assert plan.total_bars == plan.body_bars + final.bars
    assert final.bar - final.bars + 1 == plan.body_bars + 1
    reach = max(
        [e.bar + e.entry_bars - 1 for e in plan.entries]
        + [ep.start_bar + ep.bars - 1 for ep in plan.episodes]
    )
    assert reach == plan.body_bars
    assert len(plan.arc.tension_curve) == plan.total_bars   # padded over the appended close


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
        # A TEMPLATE cadence carries a per-voice octave for both voices; a RETRIEVED
        # final (template is None) draws its register from the mined Bach gesture, so
        # its octaves are legitimately empty and it must instead carry the gesture it
        # renders from (cadence-retrieval landing ffc2cbe4; finding 0319).
        if c.template is None:
            assert c.octaves == {}
            assert c.retrieved is not None
        else:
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


def check_plan_no_longer_takes_a_pinned_total() -> None:
    """Length is an OUTPUT: `plan` derives or draws the BODY and takes no total (S4.3).

    This replaces `check_validate_invariants_rejects_short_total`, whose contract moved
    in two directions at once: `--bars` became a driver-level REQUEST guarded there
    against MIN_BODY_BARS (S4.4), and the per-genre minimum became a statement about the
    length the PIECE will have, so it moved to the post-close gate (S4.3 step 6). The
    close-independent body floor is witnessed in `genre_length_test` on both draw routes.
    """
    with pytest.raises(TypeError, match="total_bars"):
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
    t.start(genre=_GENRE, affect="Freude", key="C", output_dir=tmp_path)
    assert t.write(tmp_path) is None
    assert list(tmp_path.iterdir()) == []


def check_tracer_plan_and_write(tmp_path: Path) -> None:
    set_trace_enabled(True)
    t = reset_tracer()
    t.start(genre=_GENRE, affect="Freude", key="C", output_dir=tmp_path)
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
        Fault(bar=3, beat=Fraction(1), category="parallel_perfect", message="G/D to A/E"),
    ])
    assert "parallel_perfect" in t.get_output()
    assert "bar 3" in t.get_output()
    path = t.write(tmp_path)
    assert path is not None and path.exists()
    assert path.suffix == ".trace"
    set_trace_enabled(False)
    reset_tracer()


def check_tracer_singleton() -> None:
    assert get_tracer() is get_tracer()


def check_the_exposition_answer_entry_is_planned_in_the_dominant() -> None:
    """The exposition entry the recipe gives the answer is keyed to the dominant (G in C) when the answer transposes;
    REJECT: no answer voice named, or an octave answer, keeps the home key."""
    args = _force_flush_peroration_args()
    real = dataclasses.replace(args["pair"], answer_type="real")
    keyed = entry_planner.plan_entries(**{**args, "pair": real}, answer_voices=frozenset({1}))
    assert [(e.bar, e.local_key) for e in keyed[:2]] == [(1, "C"), (1 + keyed[0].entry_bars, "G")]
    assert entry_planner.plan_entries(**{**args, "pair": real})[1].local_key == "C"
    octave = dataclasses.replace(real, answer_type="octave")
    assert entry_planner.plan_entries(**{**args, "pair": octave}, answer_voices=frozenset({1}))[1].local_key == "C"


def check_a_tonal_answer_entry_is_harmonised_window_by_window() -> None:
    """The exposition's tonal answer keeps its home-key run (answered at the fourth) as its own slot: the entry
    carries key windows C then G, and the harmony windows of its first bar are cut where the step changes as well
    as at the half bar -- C, then G, then G (#0462). REJECT: a real answer (one run) has no key windows."""
    from planner.harmonic_planner_windows import entry_protos
    args = _force_flush_peroration_args()
    pair = dataclasses.replace(args["pair"], answer_type="tonal")
    runs = ((Fraction(0), 3), (Fraction(1, 4), 4))
    entries = entry_planner.plan_entries(**{**args, "pair": pair}, answer_voices=frozenset({1}), answer_runs=runs)
    answer = entries[1]
    assert answer.local_key == "G" and answer.key_windows == ((Fraction(0), "C"), (Fraction(1, 4), "G"))
    protos = entry_protos(bar=answer.bar, entry=answer, bl=Fraction(1), metre=(4, 4), sounding=(),
                          is_key_arrival=False)
    start = Fraction(answer.bar - 1)
    assert [(p.start - start, p.end - start, p.local_key) for p in protos] == [
        (Fraction(0), Fraction(1, 4), "C"), (Fraction(1, 4), Fraction(1, 2), "G"), (Fraction(1, 2), Fraction(1), "G")]
    real = entry_planner.plan_entries(**{**args, "pair": dataclasses.replace(pair, answer_type="real")},
                                      answer_voices=frozenset({1}), answer_runs=((Fraction(0), 4),))
    assert real[1].key_windows == () and real[1].local_key == "G"


def check_a_woven_tonal_answer_entry_is_harmonised_window_by_window() -> None:
    """The WOVEN sinfonia's path (#0462): the exposition's tonal answer keeps its home-key run (answered at the fourth) as its own slot: the entry
    carries key windows C then G, and the harmony grid for its first bar is two slots, C then G, split where the
    step changes. REJECT: a real answer (one run) is one G slot."""
    from planner import harmonic_planner_answer
    args = _force_flush_peroration_args()
    pair = dataclasses.replace(args["pair"], answer_type="tonal")
    runs = ((Fraction(0), 3), (Fraction(1, 4), 4))
    entries = entry_planner.plan_entries(**{**args, "pair": pair}, answer_voices=frozenset({1}), answer_runs=runs)
    answer = entries[1]
    assert answer.local_key == "G" and answer.key_windows == ((Fraction(0), "C"), (Fraction(1, 4), "G"))
    protos = harmonic_planner_answer._entry_window_protos(bar=answer.bar, entry=answer, bl=Fraction(1), pair=pair)
    start = Fraction(answer.bar - 1)
    assert [(p.start - start, p.end - start, p.local_key) for p in protos] == [
        (Fraction(0), Fraction(1, 4), "C"), (Fraction(1, 4), Fraction(1), "G")]
    real = entry_planner.plan_entries(**{**args, "pair": dataclasses.replace(pair, answer_type="real")},
                                      answer_voices=frozenset({1}), answer_runs=((Fraction(0), 4),))
    assert real[1].key_windows == () and real[1].local_key == "G"
