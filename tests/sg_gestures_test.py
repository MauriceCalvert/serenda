"""Tests for Phase S S1 (v1_5 OD-A route c): head-gesture loading,
instantiation, and the kopfmotiv search's gesture pool."""

import random
from fractions import Fraction

from common.domain import InstrumentProfile, IntervalVocabulary, ResolvedBrief
from subject_generator.gestures import (
    GestureSeed,
    _interval_choices,
    gesture_seeds,
    load_head_gestures,
)
from subject_generator.kopfmotiv import search_kopfmotiv
from subject_generator.objective import KopfmotivCandidate


def _make_brief(
    metre: tuple[int, int] = (4, 4),
    ascending_bias: float = 0.5,
) -> ResolvedBrief:
    return ResolvedBrief(
        genre="invention",
        affect="Freude",
        mode="major",
        home_key="C",
        subject_key_path=["C"],
        answer_key_path=None,
        archetype="scalar",
        metre=metre,
        voice_count=2,
        subject_length_bars=(2, 4),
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


def check_search_admits_surviving_gestures_with_bias_and_name() -> None:
    """A leap-bearing gesture seed passes the v8 gates, enters the
    pool with the bias added and its name attached; hold-bearing
    gestures die at the repeat gate (the gates stay authoritative)."""
    brief: ResolvedBrief = _make_brief()
    rhythm_patterns: list[list[Fraction]] = [[Fraction(1, 8)] * 3]
    # triadic_leap_fill shape, one instantiation: leap up 4, back -1,
    # back -1 — degrees 1,5,4,3 close on a chord tone of I, so the
    # strong-beat chord gate admits it.
    alive: GestureSeed = GestureSeed(
        name="triadic_leap_fill",
        intervals=(4, -1, -1),
        durations=(
            Fraction(1, 4), Fraction(1, 8), Fraction(1, 8), Fraction(1, 4),
        ),
    )
    dead: GestureSeed = GestureSeed(
        name="rhythmic_hammer",
        intervals=(0, 0, 0, 1),
        durations=(
            Fraction(1, 8), Fraction(1, 8), Fraction(1, 8),
            Fraction(1, 8), Fraction(1, 4),
        ),
    )
    pool: list[KopfmotivCandidate] = search_kopfmotiv(
        brief=brief,
        harmonic_slots=["I"],
        rhythm_patterns=rhythm_patterns,
        rng=random.Random(42),
        gesture_seeds=[alive, dead],
        gesture_bias=10.0,
    )
    tagged: list[KopfmotivCandidate] = [c for c in pool if c.gesture is not None]
    assert tagged, "the leap-fill gesture must survive the gates"
    assert {c.gesture for c in tagged} == {"triadic_leap_fill"}, (
        "the hold-bearing hammer must die at the repeat gate"
    )
    # The 10.0 bias dwarfs the 0..1 score range (slot security) and
    # clamps to full positional promotion: the gesture-born candidate
    # must lead the pool the continuation will consume.
    assert pool[0].gesture == "triadic_leap_fill"
    assert pool[0].degrees == (1, 5, 4, 3)


def check_search_without_seeds_carries_no_gesture() -> None:
    brief: ResolvedBrief = _make_brief()
    pool: list[KopfmotivCandidate] = search_kopfmotiv(
        brief=brief,
        harmonic_slots=["I"],
        rhythm_patterns=[[Fraction(1, 8)] * 3],
        rng=random.Random(42),
    )
    assert pool and all(c.gesture is None for c in pool)
