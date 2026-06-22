"""Load genre and affect files, overlay brief, and return a ResolvedBrief."""

import itertools
import logging
import random
from fractions import Fraction
from pathlib import Path

import yaml

from planner import key_journey_resolver
from common.domain import IntervalVocabulary, InstrumentProfile, ResolvedBrief
from exordium.exordium_recipe import load_recipe
from common.constants import (
    _ROOT,
    FIGURE_FAMILY_DEFAULT,
    HUMANISATION_DEFAULT_INTENSITY,
    SEED_FORM_JOURNEY_SALT,
    SEED_FORM_TIER2_SALT,
    SEED_FORM_VARIES_EXORDIUM,
    VALID_FIGURE_FAMILIES,
)

DEFAULT_SEED: int = 42

VALID_COMPOSITION_MODELS: frozenset = frozenset({"imitative", "figuration"})
VALID_STRETTO: frozenset = frozenset({"none", "optional", "expected", "required"})
VALID_HARMONIC_RHYTHM: frozenset = frozenset({"bar", "half_bar", "beat"})
VALID_SCOPE: frozenset = frozenset({"short", "medium", "extended"})
VALID_CODETTA: frozenset = frozenset({"none", "optional", "required"})
VALID_ARCHETYPES: frozenset = frozenset({"scalar", "triadic", "chromatic", "compound", "sequence"})
VALID_CHROMATICISM: frozenset = frozenset({"none", "chromatic_passing", "augmented_sixth"})
VALID_RHYTHMIC_ARCH: frozenset = frozenset({"running", "dotted", "suspensive", "mixed"})
VALID_MODES: frozenset = frozenset({"major", "minor"})
VALID_CONTOURS: frozenset = frozenset({"arch", "ascending", "descending", "mixed"})
VALID_INVERSION_STEPS: frozenset = frozenset({7, 9, 11})
VALID_ANSWER_INTERVALS: frozenset = frozenset({5, 8})
EXORDIA_DIR: Path = _ROOT / "data" / "exordia"

STRETTO_SEQUENCE_WARNING: str = (
    "stretto=required with archetype=sequence: span limit 5st will reject all "
    "sequence heads; consider archetype=scalar or stretto=expected"
)
TRIPLE_INVERSION_WARNING: str = (
    "inversion_distances=[9,11] with stretto=required: combined consonance "
    "check is highly restrictive; expect frequent relaxation"
)

logger = logging.getLogger(__name__)


def resolve(
    genres_dir: Path,
    affects_dir: Path,
    brief: dict,
) -> ResolvedBrief:
    """Load genre and affect files, overlay brief, and return a ResolvedBrief."""

    # Step 1 -- Load genre file and overlay brief.
    if "genre" not in brief:
        raise ValueError("brief must contain genre")
    genre_path = genres_dir / f"{brief['genre']}.genre.yaml"
    if not genre_path.exists():
        raise FileNotFoundError(genre_path)

    with genre_path.open(encoding="utf-8") as fh:
        merged: dict = yaml.safe_load(fh)

    for key, value in brief.items():
        merged[key] = value

    # Validate genre-level fields.
    metre = merged.get("metre")
    if (
        not isinstance(metre, list)
        or len(metre) != 2
        or not all(isinstance(x, int) for x in metre)
        or metre[1] not in {2, 4, 8}
    ):
        raise ValueError(
            f"metre must be a list of two ints with denominator in {{2,4,8}}, got {metre!r}"
        )

    voice_count = merged.get("voice_count")
    if voice_count not in {2, 3}:
        raise ValueError(f"voice_count must be 2 or 3, got {voice_count!r}")

    # The Form axis (docs/Tier3_Design/genre_pluralism.md). A figuration
    # genre (the prelude) is non-imitative and legitimately omits the
    # subject/answer geometry knobs below; gate their validation on the
    # model rather than demanding inert values in the prelude YAML
    # (prelude_probe.md §4.2). Defaults to imitative so every existing
    # genre is unaffected.
    composition_model = str(merged.get("composition_model", "imitative"))
    if composition_model not in VALID_COMPOSITION_MODELS:
        raise ValueError(
            f"composition_model must be in {VALID_COMPOSITION_MODELS}, "
            f"got {composition_model!r}"
        )
    is_imitative = composition_model == "imitative"

    # Probe 2 figure-family lock (figuration model only): the deterministic
    # idiom selector. Defaults to the arpeggio family; validated against the
    # closed set so a typo is a hard error, not a silent fallback.
    figure_family = str(merged.get("figure_family", FIGURE_FAMILY_DEFAULT))
    if figure_family not in VALID_FIGURE_FAMILIES:
        raise ValueError(
            f"figure_family must be in {VALID_FIGURE_FAMILIES}, "
            f"got {figure_family!r}"
        )

    if is_imitative:
        subject_length_bars = merged.get("subject_length_bars")
        if not isinstance(subject_length_bars, int) or isinstance(subject_length_bars, bool) or subject_length_bars <= 0:
            raise ValueError(
                f"subject_length_bars must be a single positive integer (bars), "
                f"got {subject_length_bars!r}"
            )

        inversion_distances = merged.get("inversion_distances")
        if (
            not isinstance(inversion_distances, list)
            or len(inversion_distances) == 0
            or not all(x in VALID_INVERSION_STEPS for x in inversion_distances)
            or len(inversion_distances) != voice_count - 1
        ):
            raise ValueError(
                f"inversion_distances must be non-empty list of values in {VALID_INVERSION_STEPS} "
                f"with len == voice_count - 1 ({voice_count - 1}), got {inversion_distances!r}"
            )

        stretto = merged.get("stretto")
        if stretto not in VALID_STRETTO:
            raise ValueError(f"stretto must be in {VALID_STRETTO}, got {stretto!r}")

        opening_degree = merged.get("opening_degree")
        if opening_degree not in {1, 5}:
            raise ValueError(f"opening_degree must be 1 or 5, got {opening_degree!r}")
    else:
        # Figuration omits the imitative knobs; supply inert, schema-valid
        # defaults so the shared ResolvedBrief stays fully typed. None of
        # these is read on the figuration path (no subject is generated).
        subject_length_bars = 1
        inversion_distances = [7] * (voice_count - 1)
        stretto = "none"
        opening_degree = 1

    harmonic_rhythm = merged.get("harmonic_rhythm")
    if harmonic_rhythm not in VALID_HARMONIC_RHYTHM:
        raise ValueError(f"harmonic_rhythm must be in {VALID_HARMONIC_RHYTHM}, got {harmonic_rhythm!r}")

    scope = merged.get("scope")
    if scope not in VALID_SCOPE:
        raise ValueError(f"scope must be in {VALID_SCOPE}, got {scope!r}")

    if is_imitative:
        codetta = merged.get("codetta")
        if codetta not in VALID_CODETTA:
            raise ValueError(f"codetta must be in {VALID_CODETTA}, got {codetta!r}")

        archetype_bias = merged.get("archetype_bias")
        if (
            not isinstance(archetype_bias, list)
            or len(archetype_bias) == 0
            or not all(x in VALID_ARCHETYPES for x in archetype_bias)
        ):
            raise ValueError(
                f"archetype_bias must be a non-empty list of values in {VALID_ARCHETYPES}, "
                f"got {archetype_bias!r}"
            )
    else:
        codetta = "none"
        archetype_bias = ["scalar"]

    # Parse instrument_profile.
    profile_dict = merged.get("instrument_profile", {})
    name = profile_dict["name"]
    max_leap = int(profile_dict["max_leap"])
    requires_rest = bool(profile_dict["requires_rest"])
    if requires_rest:
        if "breath_unit" not in profile_dict:
            raise ValueError(
                "instrument_profile.breath_unit required when requires_rest is true"
            )
        breath_unit = Fraction(profile_dict["breath_unit"])
    else:
        breath_unit = None
    instrument_profile = InstrumentProfile(
        name=name,
        max_leap=max_leap,
        requires_rest=requires_rest,
        breath_unit=breath_unit,
    )

    subject_modulates = bool(merged.get("subject_modulates", False))
    opening_octave = int(merged.get("opening_octave", 4))

    # Step 2 -- Resolve affect.
    affect_name = brief.get("affect", merged["default_affect"])
    affect_path = affects_dir / f"{affect_name.lower()}.yaml"
    if not affect_path.exists():
        raise FileNotFoundError(affect_path)

    with affect_path.open(encoding="utf-8") as fh:
        affect_data: dict = yaml.safe_load(fh)

    mode = affect_data["mode"]
    rhythmic_archetype = affect_data["rhythmic_archetype"]
    notes_per_bar_raw = affect_data["notes_per_bar"]
    contour = affect_data.get("contour", "mixed")
    sequenceability_weight = float(affect_data["sequenceability_weight"])
    key_set = affect_data["key_set"]
    iv = affect_data["interval_vocabulary"]
    assert "min_characteristic_leap_semitones" in iv, (
        f"affect {affect_name!r} missing interval_vocabulary."
        f"min_characteristic_leap_semitones"
    )
    interval_vocabulary = IntervalVocabulary(
        step_bias=float(iv["step_bias"]),
        max_leap_semitones=int(iv["max_leap_semitones"]),
        ascending_bias=float(iv["ascending_bias"]),
        chromaticism=iv["chromaticism"],
        min_characteristic_leap_semitones=int(iv["min_characteristic_leap_semitones"]),
    )

    # Gesture admission is no longer affect-gated: the #0027 allow-list was
    # removed (composer_gesture_steering.md 2.1, steer-not-dictate). Every
    # pool gesture is admitted and shaped only by the soft bias / congruence
    # steer; the brief carries no allowed_gestures.

    if mode not in VALID_MODES:
        raise ValueError(f"affect mode must be in {VALID_MODES}, got {mode!r}")
    if (
        not isinstance(notes_per_bar_raw, list)
        or len(notes_per_bar_raw) != 2
        or not all(isinstance(x, int) and x > 0 for x in notes_per_bar_raw)
        or notes_per_bar_raw[1] < notes_per_bar_raw[0]
    ):
        raise ValueError(
            f"notes_per_bar must be [min, max] of two positive ints with max >= min, "
            f"got {notes_per_bar_raw!r}"
        )
    if contour not in VALID_CONTOURS:
        raise ValueError(
            f"contour must be in {VALID_CONTOURS}, got {contour!r}"
        )
    if rhythmic_archetype not in VALID_RHYTHMIC_ARCH:
        raise ValueError(
            f"rhythmic_archetype must be in {VALID_RHYTHMIC_ARCH}, got {rhythmic_archetype!r}"
        )
    if not 0.0 <= sequenceability_weight <= 1.0:
        raise ValueError(
            f"sequenceability_weight must be in [0.0, 1.0], got {sequenceability_weight!r}"
        )
    if not 0.0 <= interval_vocabulary.step_bias <= 1.0:
        raise ValueError(
            f"step_bias must be in [0.0, 1.0], got {interval_vocabulary.step_bias!r}"
        )
    if not 0.0 <= interval_vocabulary.ascending_bias <= 1.0:
        raise ValueError(
            f"ascending_bias must be in [0.0, 1.0], got {interval_vocabulary.ascending_bias!r}"
        )
    if interval_vocabulary.chromaticism not in VALID_CHROMATICISM:
        raise ValueError(
            f"chromaticism must be in {VALID_CHROMATICISM}, got {interval_vocabulary.chromaticism!r}"
        )

    # Step 3 -- Choose home_key and build subject_key_path.
    seed = int(brief.get("seed", DEFAULT_SEED))

    # Phase 3.1 (composer_gesture_steering.md): a forced home_key carries its
    # OWN mode (a trailing 'm' = minor; no note name ends in 'm'). Resolve mode
    # from it so forcing the opposite mode actually drives the whole chain --
    # the key journey (below), the cadence labels, and the affect/mode gesture
    # steer -- instead of the 'm' being silently dropped and the affect's mode
    # winning. 'auto' (or an omitted home_key) keeps the affect's mode and
    # picks a key from its key_set (which already encodes that mode).
    forced_key = brief.get("home_key")
    if forced_key is not None and forced_key != "auto":
        home_key = forced_key
        mode = "minor" if home_key.strip().endswith("m") else "major"
    else:
        home_key = random.Random(seed).choice(key_set)

    answer_interval: int = int(merged.get("answer_interval", 5))
    assert answer_interval in VALID_ANSWER_INTERVALS, (
        f"answer_interval must be in {VALID_ANSWER_INTERVALS}, got {answer_interval}"
    )

    exordium_name: str = str(merged.get("exordium", "standard_exposition"))
    if SEED_FORM_VARIES_EXORDIUM and "exordium" not in brief:
        # Tier-2 seed knob (OD-1: wired but frozen at default False).
        available: list[str] = sorted(
            p.stem for p in EXORDIA_DIR.glob("*.yaml")
        )
        exordium_name = random.Random(
            seed + SEED_FORM_TIER2_SALT,
        ).choice(available)
    if is_imitative:
        # The exordium recipe is the exposition realiser; a prelude opens
        # cold on figuration (no exposition), so its recipe is never loaded.
        load_recipe(name=exordium_name, exordia_dir=EXORDIA_DIR)

    mode_key: str = "major" if mode == "major" else "minor"
    tonic: str = "I" if mode == "major" else "i"
    dominant_label: str = "V" if mode == "major" else "v"

    if "key_journey" in brief:
        journey_labels = brief["key_journey"]
    elif not is_imitative:
        # Figuration key plan (prelude_probe.md §4): no subject/answer
        # exposition pair — a tonic-framed development route. The route is
        # the genre's development_journey_* if it ships one, else the
        # minimal I -> V -> I prelude arc. truncate_journey honours scope.
        dev_journey: list[str] = merged.get(
            f"development_journey_{mode_key}", [dominant_label],
        )
        dev_journey = key_journey_resolver.truncate_journey(
            journey=dev_journey, scope=merged["scope"],
        )
        journey_labels = [tonic] + dev_journey + [tonic]
    else:
        dev_journey = merged[f"development_journey_{mode_key}"]
        dev_journey = key_journey_resolver.truncate_journey(
            journey=dev_journey,
            scope=merged["scope"],
        )
        # v1.3 item 1 (OD-1 tier 1): the development ROUTE is a seed
        # choice from the genre pool — the full pool or any
        # order-preserving subset one key shorter. Two seeds stop
        # travelling the same road.
        if len(dev_journey) >= 3:
            variants: list[list[str]] = [list(dev_journey)]
            for combo in itertools.combinations(
                range(len(dev_journey)), len(dev_journey) - 1,
            ):
                variants.append([dev_journey[i] for i in combo])
            dev_journey = random.Random(
                seed + SEED_FORM_JOURNEY_SALT,
            ).choice(variants)

        # Mode-aware tonic labels (#0012): ROMAN_OFFSETS distinguishes
        # "I" (major tonic) from "i" (minor tonic); hardcoded uppercase
        # spelled minor briefs' tonic areas in the parallel major.
        if answer_interval == 5:
            exposition_labels: list[str] = [tonic, dominant_label]
        else:
            exposition_labels = [tonic, tonic]

        journey_labels = exposition_labels + dev_journey + [tonic]

    subject_key_path = key_journey_resolver.resolve_journey(
        home_key=home_key,
        journey=journey_labels,
    )

    if subject_modulates:
        reversed_labels = list(reversed(journey_labels))
        answer_key_path = key_journey_resolver.resolve_journey(
            home_key=home_key,
            journey=reversed_labels,
        )
    else:
        answer_key_path = None

    # Step 4 -- Choose archetype (the subject's interval idiom; inert on the
    # figuration path, where archetype_bias defaulted to ["scalar"]).
    if "archetype" in brief:
        archetype = brief["archetype"]
        if archetype not in VALID_ARCHETYPES:
            raise ValueError(f"archetype {archetype!r} not in VALID_ARCHETYPES")
    else:
        archetype = random.Random(seed + 1).choice(archetype_bias)

    # Anacrusis (v1.2 Phase R item 6): the entrance breath. Data from
    # genre (brief override allowed); zero = downbeat entrances.
    anacrusis: Fraction = Fraction(str(merged.get("anacrusis", "0")))
    assert anacrusis >= 0, f"anacrusis must be >= 0, got {anacrusis}"
    beat_unit: Fraction = Fraction(1, int(metre[1]))
    assert anacrusis <= beat_unit, (
        f"anacrusis {anacrusis} exceeds one beat ({beat_unit}); an "
        f"entrance delayed past its beat is a placement error, not a "
        f"breath"
    )

    # L021 warnings (before building ResolvedBrief). Imitative-only — they
    # speak to subject/stretto geometry the figuration model does not have.
    if is_imitative:
        if stretto == "required" and archetype == "sequence":
            logger.warning(STRETTO_SEQUENCE_WARNING)
        if list(merged["inversion_distances"]) == [9, 11] and stretto == "required":
            logger.warning(TRIPLE_INVERSION_WARNING)

    # Step 9 -- Build and return ResolvedBrief.
    humanisation_intensity = float(
        merged.get("humanisation_intensity", HUMANISATION_DEFAULT_INTENSITY))
    assert 0.0 <= humanisation_intensity <= 1.0, (
        f"humanisation_intensity must lie in [0, 1], got "
        f"{humanisation_intensity}; fix the genre file or brief"
    )

    return ResolvedBrief(
        genre=brief["genre"],
        composition_model=composition_model,
        figure_family=figure_family,
        affect=affect_name,
        mode=mode,
        home_key=home_key,
        subject_key_path=subject_key_path,
        answer_key_path=answer_key_path,
        archetype=archetype,
        metre=tuple(metre),
        voice_count=voice_count,
        subject_length_bars=subject_length_bars,
        inversion_distances=list(inversion_distances),
        stretto=stretto,
        opening_degree=opening_degree,
        harmonic_rhythm=harmonic_rhythm,
        scope=scope,
        opening_octave=opening_octave,
        codetta=codetta,
        subject_modulates=subject_modulates,
        answer_interval=answer_interval,
        exordium=exordium_name,
        instrument_profile=instrument_profile,
        seed=seed,
        sequenceability_weight=sequenceability_weight,
        rhythmic_archetype=rhythmic_archetype,
        notes_per_bar=tuple(notes_per_bar_raw),
        contour=contour,
        interval_vocabulary=interval_vocabulary,
        humanisation_intensity=humanisation_intensity,
        anacrusis=anacrusis,
    )
