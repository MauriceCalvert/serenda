"""Tests for exordium recipe loading and resolution."""

import tempfile
from fractions import Fraction
from pathlib import Path

import pytest

from common.domain import (
    ExordiumEvent,
    ExordiumRecipe,
    GeneratedSubjectPair,
    ResolvedBrief,
    SubjectZones,
)
from exordium.exordium_recipe import (
    load_recipe,
    resolve_material,
    resolve_onset,
    resolve_recipe,
)
from tests.genre_fixture import a_composable_genre


def _make_pair(
    stretto_offset: Fraction | None = Fraction(1, 2),
) -> GeneratedSubjectPair:
    """Build a minimal GeneratedSubjectPair for testing."""
    return GeneratedSubjectPair(
        subject_degrees=[1, 2, 3, 4],
        subject_durations=[Fraction(1, 4)] * 4,
        answer_degrees=[5, 6, 7, 1],
        answer_durations=[Fraction(1, 4)] * 4,
        # A real answer: the 1-2 head holds no structural dominant (counterpoint.answer.derive_answer_type).
        answer_type="real",
        cs1_degrees=[3, 2, 1, 7],
        cs1_durations=[Fraction(1, 4)] * 4,
        cs2_degrees=None,
        cs2_durations=None,
        subject_pitch_levels=[0, 1, 2, 3],
        cs1_pitch_levels=[0, -1, -2, -3],
        cs2_pitch_levels=None,
        zones=SubjectZones(
            kopfmotiv_end=2,
            fortspinnung_end=3,
            kadenz_end=4,
            codetta_end=None,
        ),
        home_key="C",
        metre=(4, 4),
        stretto_offset=stretto_offset,
    )


def _make_brief(
    voice_count: int = 2,
    exordium: str = "standard_exposition",
) -> ResolvedBrief:
    """Build a minimal ResolvedBrief for testing."""
    return ResolvedBrief(
        genre=a_composable_genre(),
        affect="Freude",
        mode="major",
        home_key="C",
        subject_key_path=["C", "G"],
        answer_key_path=None,
        archetype="scalar",
        metre=(4, 4),
        voice_count=voice_count,
        thematic_voices=voice_count,
        subject_length_bars=2,
        inversion_distances=[7],
        stretto="required",
        opening_degree=1,
        harmonic_rhythm="bar",
        scope="medium",
        opening_octave=4,
        subject_modulates=False,
        answer_interval=8,
        exordium=exordium,        seed=42,
        rhythmic_archetype="running",
    )


# --- load_recipe tests ---


def check_load_standard_exposition() -> None:
    """load_recipe('standard_exposition') returns correct ExordiumRecipe."""
    recipe: ExordiumRecipe = load_recipe(name="standard_exposition")
    assert recipe.name == "standard_exposition"
    assert recipe.voice_count == (2, 4)
    assert len(recipe.events) == 3


def check_load_stretto_exposition() -> None:
    """load_recipe('stretto_exposition') has stretto_offset onset."""
    recipe: ExordiumRecipe = load_recipe(name="stretto_exposition")
    assert recipe.name == "stretto_exposition"
    assert len(recipe.events) == 3
    assert recipe.events[1].onset == "stretto_offset"


def check_load_inverted_answer() -> None:
    """load_recipe('inverted_answer') has subject_inverted material."""
    recipe: ExordiumRecipe = load_recipe(name="inverted_answer")
    assert recipe.name == "inverted_answer"
    assert len(recipe.events) == 3
    assert recipe.events[1].material == "subject_inverted"


def check_load_nonexistent() -> None:
    """load_recipe('nonexistent') raises FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        load_recipe(name="nonexistent")


def check_load_invalid_material() -> None:
    """A recipe YAML with invalid material raises AssertionError."""
    yaml_content: str = (
        "name: bad_material\n"
        "voice_count: [2, 4]\n"
        "events:\n"
        "  - voice: 0\n"
        '    material: bagpipes\n'
        '    onset: "0"\n'
    )
    with tempfile.TemporaryDirectory() as tmpdir:
        path: Path = Path(tmpdir) / "bad_material.yaml"
        path.write_text(yaml_content, encoding="utf-8")
        with pytest.raises(AssertionError):
            load_recipe(name="bad_material", exordia_dir=Path(tmpdir))


def check_load_duplicate_voice_onset() -> None:
    """A recipe with duplicate (voice, onset) raises AssertionError."""
    yaml_content: str = (
        "name: dup_onset\n"
        "voice_count: [2, 4]\n"
        "events:\n"
        "  - voice: 0\n"
        '    material: subject\n'
        '    onset: "0"\n'
        "  - voice: 0\n"
        '    material: answer\n'
        '    onset: "0"\n'
    )
    with tempfile.TemporaryDirectory() as tmpdir:
        path: Path = Path(tmpdir) / "dup_onset.yaml"
        path.write_text(yaml_content, encoding="utf-8")
        with pytest.raises(AssertionError):
            load_recipe(name="dup_onset", exordia_dir=Path(tmpdir))


# --- resolve_onset tests ---


def check_resolve_onset_zero() -> None:
    """resolve_onset('0', pair) returns Fraction(0)."""
    pair: GeneratedSubjectPair = _make_pair()
    result: Fraction = resolve_onset(onset_str="0", pair=pair)
    assert result == Fraction(0)


def check_resolve_onset_subject_end() -> None:
    """resolve_onset('subject_end', pair) returns sum of subject_durations."""
    pair: GeneratedSubjectPair = _make_pair()
    expected: Fraction = sum(pair.subject_durations, Fraction(0))
    result: Fraction = resolve_onset(onset_str="subject_end", pair=pair)
    assert result == expected


def check_resolve_onset_stretto() -> None:
    """resolve_onset('stretto_offset', pair) returns pair.stretto_offset."""
    pair: GeneratedSubjectPair = _make_pair(stretto_offset=Fraction(1, 2))
    result: Fraction = resolve_onset(onset_str="stretto_offset", pair=pair)
    assert result == Fraction(1, 2)


def check_resolve_onset_fraction_string() -> None:
    """resolve_onset('1/2', pair) returns Fraction(1, 2)."""
    pair: GeneratedSubjectPair = _make_pair()
    result: Fraction = resolve_onset(onset_str="1/2", pair=pair)
    assert result == Fraction(1, 2)


# --- resolve_material tests ---


def check_resolve_material_subject() -> None:
    """resolve_material('subject', pair) returns subject fields; a diatonic
    (CP-SAT) pair has no alteration."""
    pair: GeneratedSubjectPair = _make_pair()
    degrees, durations, pls, alteration = resolve_material(material="subject", pair=pair)
    assert degrees == list(pair.subject_degrees)
    assert durations == list(pair.subject_durations)
    assert pls == list(pair.subject_pitch_levels)
    assert alteration is None


def check_resolve_material_silent() -> None:
    """resolve_material('silent', pair) returns three empty lists and no alteration."""
    pair: GeneratedSubjectPair = _make_pair()
    degrees, durations, pls, alteration = resolve_material(material="silent", pair=pair)
    assert degrees == []
    assert durations == []
    assert pls == []
    assert alteration is None


def check_resolve_material_carries_alteration() -> None:
    """A mined subject's per-note alteration rides resolve_material through."""
    import dataclasses
    base: GeneratedSubjectPair = _make_pair()
    alt: list[int] = [0] * len(base.subject_degrees)
    alt[0] = 1  # a sharp on the head
    pair: GeneratedSubjectPair = dataclasses.replace(base, subject_alteration=alt)
    _degrees, _durations, _pls, alteration = resolve_material(material="subject", pair=pair)
    assert alteration == alt


def check_event_notes_applies_alteration() -> None:
    """A per-note alteration sharps/flats ONLY the realised MIDI it names; None
    leaves the line diatonic (falsifying: without the +1 the pitch is unchanged)."""
    import dataclasses
    from exordium.exordium_span_events import event_notes
    from common.domain import ExordiumEvent
    base: ExordiumEvent = ExordiumEvent(
        voice=0, material="subject", onset=Fraction(0),
        degrees=[1, 2, 3], durations=[Fraction(1, 4)] * 3, pitch_levels=[0, 1, 2],
    )
    raw0, _e0 = event_notes(rev=base, octave=5, key="C",
                            exposition_end=Fraction(10))
    raw1, _e1 = event_notes(rev=dataclasses.replace(base, alteration=[0, 1, 0]),
                            octave=5, key="C",
                            exposition_end=Fraction(10))
    p0: list[int] = [r[3] for r in raw0]
    p1: list[int] = [r[3] for r in raw1]
    assert p1[1] == p0[1] + 1, "the altered note must be +1 semitone"
    assert p1[0] == p0[0] and p1[2] == p0[2], "other notes must be unchanged"


# --- resolve_recipe tests ---


def check_resolve_recipe_standard() -> None:
    """resolve_recipe for standard_exposition returns 3 events in onset order."""
    recipe: ExordiumRecipe = load_recipe(name="standard_exposition")
    pair: GeneratedSubjectPair = _make_pair()
    brief: ResolvedBrief = _make_brief()
    events: list[ExordiumEvent] = resolve_recipe(
        recipe=recipe, pair=pair, brief=brief,
    )
    assert len(events) == 3
    # First event: subject at onset 0.
    assert events[0].onset == Fraction(0)
    assert events[0].material == "subject"
    # Second and third: at subject_end.
    subj_end: Fraction = sum(pair.subject_durations, Fraction(0))
    assert events[1].onset == subj_end
    assert events[2].onset == subj_end


def check_resolve_recipe_voice_count_mismatch() -> None:
    """A recipe with voice_count=(3,4) and brief voice_count=2 raises AssertionError."""
    yaml_content: str = (
        "name: three_voice\n"
        "voice_count: [3, 4]\n"
        "events:\n"
        "  - voice: 0\n"
        '    material: subject\n'
        '    onset: "0"\n'
    )
    with tempfile.TemporaryDirectory() as tmpdir:
        path: Path = Path(tmpdir) / "three_voice.yaml"
        path.write_text(yaml_content, encoding="utf-8")
        recipe: ExordiumRecipe = load_recipe(
            name="three_voice", exordia_dir=Path(tmpdir),
        )
        pair: GeneratedSubjectPair = _make_pair()
        brief: ResolvedBrief = _make_brief(voice_count=2)
        with pytest.raises(AssertionError):
            resolve_recipe(recipe=recipe, pair=pair, brief=brief)


def check_resolve_material_subject_inverted_reflects_the_subjects_own_leaps() -> None:
    """subject_inverted is the subject upside down, leaps included: a subject rising a sixth
    (C4 A4, levels 0 5) and falling back a fourth (E4, level 2) inverts to a sixth DOWN (C4 E3,
    level -5) and a fourth up (level -2). REJECT the shortest-path rebuild, which reads the inverted
    degrees 1 3 6 as 0 2 5 -- a third up where the inverted subject falls a sixth."""
    import dataclasses
    pair: GeneratedSubjectPair = dataclasses.replace(
        _make_pair(), subject_degrees=[1, 6, 3], subject_durations=[Fraction(1, 4)] * 3,
        subject_pitch_levels=[0, 5, 2])
    degrees, durations, levels, alteration = resolve_material(material="subject_inverted", pair=pair)
    assert levels == [0, -5, -2]
    assert degrees == [1, 3, 6]
    assert levels != [0, 2, 5]
    assert durations == [Fraction(1, 4)] * 3 and alteration is None
