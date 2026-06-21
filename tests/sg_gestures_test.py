"""Tests for Phase S S1 (v1_5 OD-A route c): head-gesture loading,
instantiation, and the kopfmotiv search's gesture pool."""

import random
from fractions import Fraction

from common.domain import InstrumentProfile, IntervalVocabulary, ResolvedBrief
import subject_generator.kopfmotiv as kopfmotiv_module
from subject_generator.gestures import (
    GestureSeed,
    _interval_choices,
    _minor_affinity,
    gesture_seeds,
    load_head_gestures,
    mode_congruence,
)
from subject_generator.kopfmotiv import search_kopfmotiv
from subject_generator.objective import KopfmotivCandidate
from subject_generator.sg_constants import GESTURE_MODE_CONGRUENCE_WEIGHT


def _make_brief(
    metre: tuple[int, int] = (4, 4),
    ascending_bias: float = 0.5,
    mode: str = "major",
) -> ResolvedBrief:
    return ResolvedBrief(
        genre="invention",
        affect="Freude",
        mode=mode,
        home_key="C",
        subject_key_path=["C"],
        answer_key_path=None,
        archetype="scalar",
        metre=metre,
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
            name="keyboard", max_leap=24,
            requires_rest=False, breath_unit=None,
        ),
        seed=42,
        sequenceability_weight=0.5,
        rhythmic_archetype="running",
        notes_per_bar=(3, 5),
        contour="mixed",
        interval_vocabulary=IntervalVocabulary(
            step_bias=0.0,
            max_leap_semitones=12,
            ascending_bias=ascending_bias,
            chromaticism="none",
            min_characteristic_leap_semitones=4,
        ),
    )


def check_gesture_table_loads_and_validates() -> None:
    gestures: dict[str, dict] = load_head_gestures()
    assert len(gestures) == 23, f"expected 23 gestures, got {len(gestures)}"
    for name, g in gestures.items():
        assert len(g["durations"]) == len(g["interval_types"]) + 1, name


def check_interval_choices_follow_the_header_rules() -> None:
    assert _interval_choices(interval_type="step", direction=1) == (1,)
    assert _interval_choices(interval_type="step", direction=-1) == (-1,)
    assert _interval_choices(interval_type="skip", direction=1) == (2,)
    assert _interval_choices(interval_type="leap", direction=1) == (3, 4)
    assert _interval_choices(interval_type="leap", direction=-1) == (-3, -4)
    assert _interval_choices(interval_type="back", direction=1) == (-1, -2)
    assert _interval_choices(interval_type="back", direction=-1) == (1, 2)
    assert _interval_choices(interval_type="hold", direction=1) == (0,)


def check_seeds_respect_metre_and_zone_filters() -> None:
    """In 4/4 with a 2-bar subject: 6/8-only gestures are excluded;
    every admitted rhythm satisfies the km zone-duration bounds the
    curated templates satisfy."""
    brief: ResolvedBrief = _make_brief()
    bl: Fraction = Fraction(1)
    total: Fraction = bl * 2
    seeds: list[GestureSeed] = gesture_seeds(
        brief=brief, total_dur=total, length_bars=2, bl=bl,
        rng=random.Random(7),
    )
    assert seeds, "4/4 must admit gesture seeds"
    names: set[str] = {s.name for s in seeds}
    assert "dance_gigue_leaps" not in names, "6/8-only gesture leaked into 4/4"
    min_zone: Fraction = bl / 3
    cap: Fraction = (total - min_zone) / 2
    for s in seeds:
        dur: Fraction = sum(s.durations, Fraction(0))
        assert min_zone <= dur <= cap, f"{s.name}: rhythm {dur} outside zone bounds"
        assert len(s.intervals) + 1 == len(s.durations), s.name


def check_seeds_are_deterministic_per_rng_seed() -> None:
    brief: ResolvedBrief = _make_brief()
    a: list[GestureSeed] = gesture_seeds(
        brief=brief, total_dur=Fraction(2), length_bars=2, bl=Fraction(1),
        rng=random.Random(99),
    )
    b: list[GestureSeed] = gesture_seeds(
        brief=brief, total_dur=Fraction(2), length_bars=2, bl=Fraction(1),
        rng=random.Random(99),
    )
    assert a == b


def check_forced_direction_descends_the_lamento() -> None:
    """chromatic_lamento_4 forces descending: every instantiation's
    intervals must be negative steps regardless of ascending_bias.
    (A 3-bar subject: the lamento's whole-note rhythm needs the
    larger km zone cap.)"""
    brief: ResolvedBrief = _make_brief(ascending_bias=1.0)
    seeds: list[GestureSeed] = gesture_seeds(
        brief=brief, total_dur=Fraction(3), length_bars=3, bl=Fraction(1),
        rng=random.Random(1),
    )
    lamento: list[GestureSeed] = [
        s for s in seeds if s.name == "chromatic_lamento_4"
    ]
    assert lamento, "lamento must instantiate in 4/4"
    for s in lamento:
        assert all(iv == -1 for iv in s.intervals), s.intervals


def check_search_admits_every_gesture_no_allow_list() -> None:
    """composer_gesture_steering 2.1: the affect allow-list is removed, so
    admission is unconditional. BOTH a former-listed and a former-unlisted
    gesture must now enter the pool (biased, name-tagged), subject only to
    the e/f/g legality. Falsifiable: a re-introduced allow-list gate would
    drop the second gesture and fail this check."""
    brief: ResolvedBrief = _make_brief()
    rhythm_patterns: list[list[Fraction]] = [[Fraction(1, 8)] * 3]
    # Both shapes close on a chord tone of I (degrees 1,5,4,3), so the
    # strong-beat chord gate admits them; they differ only by name.
    first: GestureSeed = GestureSeed(
        name="triadic_leap_fill",
        intervals=(4, -1, -1),
        durations=(
            Fraction(1, 4), Fraction(1, 8), Fraction(1, 8), Fraction(1, 4),
        ),
    )
    # Under the old allow-list this name was NOT listed and was rejected;
    # it must now be admitted purely on its (legal) shape. A DISTINCT rhythm
    # keeps it in its own per-rhythm-best slot, so the check measures
    # admission, not the rhythm-dedup tie-break.
    second: GestureSeed = GestureSeed(
        name="triadic_wide_4",
        intervals=(4, -1, -1),
        durations=(
            Fraction(1, 8), Fraction(1, 8), Fraction(1, 8), Fraction(1, 8),
        ),
    )
    pool: list[KopfmotivCandidate] = search_kopfmotiv(
        brief=brief,
        harmonic_slots=["I"],
        rhythm_patterns=rhythm_patterns,
        rng=random.Random(42),
        gesture_seeds=[first, second],
        gesture_bias=10.0,
    )
    tagged: list[KopfmotivCandidate] = [c for c in pool if c.gesture is not None]
    assert {c.gesture for c in tagged} == {"triadic_leap_fill", "triadic_wide_4"}, (
        "every legal gesture must be admitted now that the allow-list is gone"
    )
    # The 10.0 bias dwarfs the 0..1 score range (slot security) and
    # clamps to full positional promotion: a gesture-born candidate must
    # lead the pool the continuation will consume.
    assert pool[0].gesture in ("triadic_leap_fill", "triadic_wide_4")
    assert pool[0].degrees == (1, 5, 4, 3)


def check_gesture_bypasses_interest_gates() -> None:
    """The interest heuristics never judge a curated gesture. An all-stepwise
    head (which the characteristic_leap gate rejects on enumerated
    candidates) is admitted as a gesture regardless."""
    brief: ResolvedBrief = _make_brief()
    # scalar_run_4: three ascending steps -> degrees 1,2,3,4. No realised
    # leap, so _passes_interest_filters (characteristic_leap) would reject
    # it as an enumerated candidate. Strong beat 0 (degree 1) is a chord
    # tone of I, so e/f/g admit it.
    all_step: GestureSeed = GestureSeed(
        name="scalar_run_4",
        intervals=(1, 1, 1),
        durations=(
            Fraction(1, 8), Fraction(1, 8), Fraction(1, 8), Fraction(1, 8),
        ),
    )
    pool: list[KopfmotivCandidate] = search_kopfmotiv(
        brief=brief,
        harmonic_slots=["I"],
        rhythm_patterns=[[Fraction(1, 8)] * 3],
        rng=random.Random(42),
        gesture_seeds=[all_step],
        gesture_bias=10.0,
    )
    tagged: list[KopfmotivCandidate] = [c for c in pool if c.gesture is not None]
    assert {c.gesture for c in tagged} == {"scalar_run_4"}, (
        "an all-step head admitted as a gesture must bypass the "
        "characteristic_leap interest gate"
    )
    assert pool[0].degrees == (1, 2, 3, 4)


def check_search_without_seeds_carries_no_gesture() -> None:
    brief: ResolvedBrief = _make_brief()
    pool: list[KopfmotivCandidate] = search_kopfmotiv(
        brief=brief,
        harmonic_slots=["I"],
        rhythm_patterns=[[Fraction(1, 8)] * 3],
        rng=random.Random(42),
    )
    assert pool and all(c.gesture is None for c in pool)


# ---------------------------------------------------------------------------
# Phase 2.3 (composer_gesture_steering): affect/mode congruence soft steer
# ---------------------------------------------------------------------------


def check_minor_affinity_parsed_from_habitat() -> None:
    """A mined pool entry's mode_distribution -> minor_affinity; absent -> None."""
    mined = {"provenance": {"habitat": {"mode_distribution": {"minor": 3, "major": 1}}}}
    assert _minor_affinity(mined) == 0.75
    assert _minor_affinity({"archetype": "scalar"}) is None, "no habitat -> None"
    empty = {"provenance": {"habitat": {"mode_distribution": {"minor": 0, "major": 0}}}}
    assert _minor_affinity(empty) is None, "empty distribution -> None, not 0/0"


def check_mode_congruence_matches_resolved_mode() -> None:
    """Congruence is the minor-affinity in a minor piece, its complement in a
    major one, and 0 (no steer) when the gesture has no habitat."""
    assert mode_congruence("minor", 0.8) == 0.8
    assert abs(mode_congruence("major", 0.8) - 0.2) < 1e-9
    assert mode_congruence("minor", None) == 0.0
    assert mode_congruence("major", None) == 0.0


def check_congruence_weight_zeroed_by_default() -> None:
    """Wire-but-zeroed: the steer adds exactly 0 at the shipped default."""
    assert GESTURE_MODE_CONGRUENCE_WEIGHT == 0.0


def _hab_seed(name: str, minor_affinity: float, durations: tuple[Fraction, ...]) -> GestureSeed:
    # degrees 1,5,4,3 close on a chord tone of I, so e/f/g admit the seed.
    return GestureSeed(
        name=name, intervals=(4, -1, -1), durations=durations,
        minor_affinity=minor_affinity,
    )


def check_mode_steer_promotes_congruent_gesture(monkeypatch) -> None:
    """With the weight raised, a minor-habitat gesture must lead a minor piece
    over an equally-shaped major-habitat gesture. Falsifiable: at weight 0 the
    two tie on base score and the habitat cannot decide the order."""
    monkeypatch.setattr(kopfmotiv_module, "GESTURE_MODE_CONGRUENCE_WEIGHT", 5.0)
    brief: ResolvedBrief = _make_brief(mode="minor")
    minor_hab = _hab_seed("minor_hab", 1.0,
                          (Fraction(1, 4), Fraction(1, 8), Fraction(1, 8), Fraction(1, 4)))
    major_hab = _hab_seed("major_hab", 0.0,
                          (Fraction(1, 8), Fraction(1, 8), Fraction(1, 8), Fraction(1, 8)))
    pool: list[KopfmotivCandidate] = search_kopfmotiv(
        brief=brief,
        harmonic_slots=["I"],
        rhythm_patterns=[[Fraction(1, 8)] * 3],
        rng=random.Random(42),
        gesture_seeds=[major_hab, minor_hab],  # major first: order must NOT decide
        gesture_bias=10.0,
    )
    tagged = [c for c in pool if c.gesture is not None]
    assert {c.gesture for c in tagged} == {"minor_hab", "major_hab"}, "both admitted"
    assert pool[0].gesture == "minor_hab", (
        "the minor-habitat gesture must lead the minor piece under the steer"
    )


def check_mode_steer_inert_when_zeroed(monkeypatch) -> None:
    """At weight 0 the selection order must NOT depend on habitat: swapping the
    two seeds' mode affinities leaves the pool order identical (byte-identity
    guarantee). Falsifiable: if congruence leaked into selection at weight 0,
    swapping affinities would reorder the pool."""
    monkeypatch.setattr(kopfmotiv_module, "GESTURE_MODE_CONGRUENCE_WEIGHT", 0.0)
    brief: ResolvedBrief = _make_brief(mode="minor")
    durs_a = (Fraction(1, 4), Fraction(1, 8), Fraction(1, 8), Fraction(1, 4))
    durs_b = (Fraction(1, 8), Fraction(1, 8), Fraction(1, 8), Fraction(1, 8))

    def order(aff_a: float, aff_b: float) -> list[str]:
        seeds = [_hab_seed("A", aff_a, durs_a), _hab_seed("B", aff_b, durs_b)]
        pool = search_kopfmotiv(
            brief=brief, harmonic_slots=["I"],
            rhythm_patterns=[[Fraction(1, 8)] * 3], rng=random.Random(42),
            gesture_seeds=seeds, gesture_bias=10.0,
        )
        return [c.gesture for c in pool if c.gesture is not None]

    assert order(1.0, 0.0) == order(0.0, 1.0), (
        "with the weight zeroed, habitat must not influence the pool order"
    )
