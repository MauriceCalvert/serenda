import logging
import random
from pathlib import Path

import pytest

from brief.brief_resolver import resolve, STRETTO_SEQUENCE_WARNING
from common.domain import ResolvedBrief


@pytest.fixture
def dirs():
    root = Path(__file__).parent.parent
    return {
        "genres_dir": root / "data" / "genres",
        "affects_dir": root / "data" / "rhetoric" / "affects",
    }


def check_resolve_minimal_major(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention"},
    )
    assert isinstance(result, ResolvedBrief)
    assert result.genre == "invention"
    assert result.mode == "major"


def check_resolve_minimal_minor(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "fugue_2", "affect": "Klage"},
    )
    assert result.mode == "minor"


# ---------------------------------------------------------------------------
# Phase 3.1 (composer_gesture_steering): a forced home_key resolves the mode
# ---------------------------------------------------------------------------


def check_forced_minor_key_flips_major_affect_mode(dirs):
    """Forcing a minor home_key on a major affect must resolve mode=minor --
    the trailing 'm' is no longer silently dropped (the §3.1 bug). Falsifiable:
    before the fix this returned 'major' and forced D#m yielded D# major."""
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "affect": "Freude", "home_key": "Am"},
    )
    assert result.home_key == "Am"
    assert result.mode == "minor", "a forced minor key must win over the major affect"
    # the single mode variable drives the cadence labels -> minor tonic area
    assert result.subject_key_path[0] == "Am"


def check_forced_major_key_flips_minor_affect_mode(dirs):
    """Forcing a major home_key on a minor affect must resolve mode=major."""
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "affect": "Klage", "home_key": "C"},
    )
    assert result.mode == "major", "a forced major key must win over the minor affect"


def check_auto_home_key_keeps_affect_mode(dirs):
    """'auto' is a sentinel, not a literal key: mode stays the affect's and the
    key is drawn from its key_set (which encodes that mode)."""
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "affect": "Klage", "home_key": "auto"},
    )
    assert result.mode == "minor", "auto must keep the affect's (minor) mode"
    assert result.home_key != "auto", "auto must resolve to a real key, not stay literal"
    assert result.home_key.endswith("m"), "Klage's key_set is minor"


def check_forced_same_mode_key_does_not_spuriously_flip(dirs):
    """A forced key matching the affect's mode leaves mode unchanged."""
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "affect": "Freude", "home_key": "G"},
    )
    assert result.mode == "major" and result.home_key == "G"


def check_anacrusis_from_genre_with_brief_override(dirs):
    """v1.2 item 6: the invention genre carries a 1/8 entrance breath;
    a brief can override it (including back to zero)."""
    from fractions import Fraction

    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention"},
    )
    assert result.anacrusis == Fraction(1, 8)
    flat = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "anacrusis": "0"},
    )
    assert flat.anacrusis == Fraction(0)


def check_humanisation_intensity_from_genre_with_brief_override(dirs):
    """The one performance knob is genre-owned (every shipped genre sets
    it) and a brief can override it."""
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention"},
    )
    assert result.humanisation_intensity == 0.35
    louder = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "humanisation_intensity": 0.6},
    )
    assert louder.humanisation_intensity == 0.6


def check_humanisation_intensity_out_of_range_rejected(dirs):
    """External data is faulty until proven otherwise: a value outside
    [0, 1] must be rejected at resolve time, not deep in the renderer."""
    with pytest.raises(AssertionError):
        resolve(
            genres_dir=dirs["genres_dir"],
            affects_dir=dirs["affects_dir"],
            brief={"genre": "invention", "humanisation_intensity": 1.5},
        )


def check_minor_brief_journey_keeps_minor_tonic(dirs):
    """#0012: a minor brief's tonic areas must resolve to the minor
    tonic, not the parallel major."""
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "affect": "Klage", "home_key": "Am"},
    )
    path = result.subject_key_path
    assert path[0] == "Am", f"journey opens in {path[0]!r}, not Am"
    assert path[-1] == "Am", f"journey returns to {path[-1]!r}, not Am"
    assert "A" not in path, f"parallel-major tonic in journey: {path}"


def check_sinfonia_resolves_an_ensemble_and_its_binding(dirs):
    """The sinfonia wind trio is now bound by an ENSEMBLE (render_mix spec
    section 2), which SUPERSEDES forces. The genre names ensemble: bfo_wind_trio;
    the ensemble's binding ALSO populates forces (the compose-side instrument map),
    so the subject generator's compass clamp + scoring see the consort exactly as a
    forces: genre did -- byte-identical engraving (spec section 2.1)."""
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "sinfonia"},
    )
    assert result.ensemble == "bfo_wind_trio"
    assert result.forces == ("flute_concert", "oboe_damore", "bassoon")


def check_forces_override_still_resolves(dirs):
    """forces remains a valid binding for a genre that names no ensemble; a brief
    override names two real instruments and resolves through to .forces."""
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "forces": ["flute_concert", "bassoon"]},
    )
    assert result.forces == ("flute_concert", "bassoon")
    assert result.ensemble is None


def check_ensemble_and_forces_are_mutually_exclusive(dirs):
    """An ensemble supersedes forces, so naming BOTH is an authoring error (the
    operator ruling). Falsifiable: drop the guard and this stops raising."""
    with pytest.raises(ValueError, match="supersedes forces"):
        resolve(
            genres_dir=dirs["genres_dir"],
            affects_dir=dirs["affects_dir"],
            brief={"genre": "invention",
                   "forces": ["flute_concert", "bassoon"],
                   "ensemble": "bfo_wind_trio"},
        )


def check_unknown_ensemble_rejected_at_resolve(dirs):
    """An ensemble name with no data/ensembles/<name>.yaml is caught at the
    declarative surface. Falsifiable: drop the existence check and this stops
    raising."""
    with pytest.raises(ValueError, match="does not exist"):
        resolve(
            genres_dir=dirs["genres_dir"],
            affects_dir=dirs["affects_dir"],
            brief={"genre": "invention", "ensemble": "no_such_ensemble"},
        )


def check_forces_unknown_instrument_rejected_at_resolve(dirs):
    """A forces name with no instrument file is an authoring error caught
    at the declarative surface (A003), not deep in the scoring pass.
    Falsifiable: drop the registry check and this stops raising."""
    with pytest.raises(ValueError, match="does not exist"):
        resolve(
            genres_dir=dirs["genres_dir"],
            affects_dir=dirs["affects_dir"],
            brief={
                "genre": "sinfonia",
                "forces": ["recorder_alto", "recorder_tenor", "tromba_marina"],
            },
        )


def check_simultaneity_defaults_to_independent(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention"},
    )
    assert result.simultaneity == "independent"


def check_simultaneity_chordal_resolves(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "simultaneity": "chordal"},
    )
    assert result.simultaneity == "chordal"


def check_simultaneity_unknown_value_rejected(dirs):
    """The Texture knob is a closed set; a typo is a hard error, not a
    silent fallback. Falsifiable: widen VALID_SIMULTANEITIES and this passes."""
    with pytest.raises(ValueError, match="simultaneity"):
        resolve(
            genres_dir=dirs["genres_dir"],
            affects_dir=dirs["affects_dir"],
            brief={"genre": "invention", "simultaneity": "block"},
        )


def check_lead_strategy_defaults_to_round_robin(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention"},
    )
    assert result.lead_strategy == "round_robin"


def check_lead_strategy_woven_resolves(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "lead_strategy": "woven"},
    )
    assert result.lead_strategy == "woven"


def check_lead_strategy_unknown_value_rejected(dirs):
    with pytest.raises(ValueError, match="lead_strategy"):
        resolve(
            genres_dir=dirs["genres_dir"],
            affects_dir=dirs["affects_dir"],
            brief={"genre": "invention", "lead_strategy": "freeform"},
        )


def check_resolve_brief_overrides_genre(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "harmonic_rhythm": "beat"},
    )
    assert result.harmonic_rhythm == "beat"


def check_resolve_affect_override(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "affect": "Klage"},
    )
    assert result.mode == "minor"


def check_resolve_home_key_in_brief(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "home_key": "G"},
    )
    assert result.home_key == "G"


def check_resolve_seed_determinism(dirs):
    result1 = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "seed": 42},
    )
    result2 = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "seed": 42},
    )
    assert result1 == result2


def check_resolve_seed_variation(dirs):
    # Freude key_set is [C, G, D, A, F] (5 elements).
    # Use random.Random to predict which key each seed selects.
    key_set = ["C", "G", "D", "A", "F"]
    seed_a = 0
    seed_b = 4
    key_a = random.Random(seed_a).choice(key_set)
    key_b = random.Random(seed_b).choice(key_set)
    result_a = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "seed": seed_a},
    )
    result_b = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "seed": seed_b},
    )
    assert result_a.home_key == key_a
    assert result_b.home_key == key_b
    assert key_a != key_b


def check_resolve_subject_modulates_builds_answer_path(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "subject_modulates": True, "home_key": "C"},
    )
    assert result.answer_key_path is not None
    assert len(result.answer_key_path) == len(result.subject_key_path)


def check_resolve_no_modulation_answer_path_none(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention"},
    )
    assert result.answer_key_path is None


def check_resolve_unknown_genre(dirs):
    with pytest.raises(FileNotFoundError):
        resolve(
            genres_dir=dirs["genres_dir"],
            affects_dir=dirs["affects_dir"],
            brief={"genre": "nonexistent"},
        )


def check_resolve_unknown_affect(dirs):
    with pytest.raises(FileNotFoundError):
        resolve(
            genres_dir=dirs["genres_dir"],
            affects_dir=dirs["affects_dir"],
            brief={"genre": "invention", "affect": "Unknown"},
        )


def check_resolve_missing_genre_key(dirs):
    with pytest.raises(ValueError, match="brief must contain genre"):
        resolve(
            genres_dir=dirs["genres_dir"],
            affects_dir=dirs["affects_dir"],
            brief={},
        )


def check_resolve_bad_harmonic_rhythm(dirs):
    with pytest.raises(ValueError):
        resolve(
            genres_dir=dirs["genres_dir"],
            affects_dir=dirs["affects_dir"],
            brief={"genre": "invention", "harmonic_rhythm": "triplet"},
        )


def check_resolve_scope_truncates_journey(dirs):
    """Journey = exposition labels + seed-selected development route +
    final I.

    Invention has answer_interval 8 -> exposition ["I", "I"]; scope
    short truncates the development pool to 3 stops, and the v1.3
    seed route picks the pool or a one-shorter subset: 2 + (2 or 3)
    + 1 concrete keys. Deterministic per seed."""
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "scope": "short", "home_key": "C"},
    )
    assert len(result.subject_key_path) in (5, 6)
    assert result.subject_key_path[0] == "C"
    assert result.subject_key_path[-1] == "C"
    again = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "scope": "short", "home_key": "C"},
    )
    assert again.subject_key_path == result.subject_key_path


def check_resolve_explicit_key_journey_overrides_scope(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "key_journey": ["I", "V"], "home_key": "C"},
    )
    assert len(result.subject_key_path) == 2


def check_resolve_l021_warning_stretto_sequence(dirs, caplog):
    with caplog.at_level(logging.WARNING, logger="brief.brief_resolver"):
        result = resolve(
            genres_dir=dirs["genres_dir"],
            affects_dir=dirs["affects_dir"],
            brief={"genre": "fugue_2", "archetype": "sequence"},
        )
    assert result is not None
    assert STRETTO_SEQUENCE_WARNING in caplog.text


def check_resolve_instrument_profile_requires_rest_no_breath_unit(dirs, tmp_path):
    genre_yaml = tmp_path / "wind.genre.yaml"
    genre_yaml.write_text(
        "name: wind\n"
        "composition_model: imitative\n"
        "default_affect: Freude\n"
        "metre: [4, 4]\n"
        "voice_count: 2\n"
        "subject_length_bars: 2\n"
        "inversion_distances: [7]\n"
        "stretto: optional\n"
        "opening_degree: 1\n"
        "harmonic_rhythm: bar\n"
        "scope: medium\n"
        "codetta: optional\n"
        "subject_modulates: false\n"
        "opening_octave: 5\n"
        "key_journey_major: [I, V, vi, ii, I]\n"
        "key_journey_minor: [i, III, v, iv, i]\n"
        "archetype_bias: [scalar]\n"
        "instrument_profile:\n"
        "  name: wind\n"
        "  max_leap: 9\n"
        "  requires_rest: true\n",
        encoding="ascii",
    )
    with pytest.raises(ValueError):
        resolve(
            genres_dir=tmp_path,
            affects_dir=dirs["affects_dir"],
            brief={"genre": "wind"},
        )


def check_resolve_exordium_override_survives(dirs):
    """Regression for finding #0007: brief_resolver read the impossible
    key "../exordium", silently discarding every exordium override."""
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "exordium": "stretto_exposition"},
    )
    assert result.exordium == "stretto_exposition"


def check_resolve_exordium_genre_default(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention"},
    )
    assert result.exordium == "standard_exposition"
