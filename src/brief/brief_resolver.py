"""Load genre and affect files, overlay brief, and return a ResolvedBrief."""

import logging
import random
from fractions import Fraction
from pathlib import Path

import yaml

from planner import key_journey_resolver
from planner.tempo import derive_tempo_bpm
from common.domain import IntervalVocabulary, InstrumentProfile, ResolvedBrief
from composition_model import VALID_COMPOSITION_MODELS, get_model
from common.constants import (
    _ROOT,
    VALID_TEMPO_TERMS,
    FIGURATION_FIGURE_TRADING_DEFAULT,
    FIGURE_FAMILY_DEFAULT,
    ENSEMBLES_DIR,
    INSTRUMENTS_DIR,
    HUMANISATION_DEFAULT_INTENSITY,
    SEED_FORM_TIER2_SALT,
    LEAD_STRATEGY_DEFAULT,
    SEED_FORM_VARIES_EXORDIUM,
    SIMULTANEITY_DEFAULT,
    STRETTO_SEQUENCE_WARNING,  # noqa: F401  (re-exported for tests)
    VALID_ANSWER_INTERVALS,
    VALID_ARCHETYPES,
    VALID_FIGURE_FAMILIES,
    VALID_LEAD_STRATEGIES,
    VALID_SIMULTANEITIES,
)

DEFAULT_SEED: int = 42

VALID_HARMONIC_RHYTHM: frozenset = frozenset({"bar", "half_bar", "beat"})
VALID_SCOPE: frozenset = frozenset({"short", "medium", "extended"})
VALID_CHROMATICISM: frozenset = frozenset({"none", "chromatic_passing", "augmented_sixth"})
VALID_RHYTHMIC_ARCH: frozenset = frozenset({"running", "dotted", "suspensive", "mixed"})
VALID_MODES: frozenset = frozenset({"major", "minor"})
VALID_CONTOURS: frozenset = frozenset({"arch", "ascending", "descending", "mixed"})
EXORDIA_DIR: Path = _ROOT / "data" / "exordia"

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
            f"composition_model must be in {sorted(VALID_COMPOSITION_MODELS)}, "
            f"got {composition_model!r}"
        )
    model = get_model(composition_model)

    # Probe 2 figure-family lock (figuration model only): the deterministic
    # idiom selector. Defaults to the arpeggio family; validated against the
    # closed set so a typo is a hard error, not a silent fallback.
    figure_family = str(merged.get("figure_family", FIGURE_FAMILY_DEFAULT))
    if figure_family not in VALID_FIGURE_FAMILIES:
        raise ValueError(
            f"figure_family must be in {VALID_FIGURE_FAMILIES}, "
            f"got {figure_family!r}"
        )

    # Figure-trading opt-in (finding #0072, figuration model only): when True the
    # model alternates the running figure between the soprano and bass registers
    # across spans (the BWV 856 trade). Defaults off so a composed prelude is
    # byte-identical. A strict bool — a typo'd string is a hard error, not a
    # truthy accident (defensive: the brief/YAML is untrusted external data).
    figure_trading_raw = merged.get(
        "figure_trading", FIGURATION_FIGURE_TRADING_DEFAULT,
    )
    if not isinstance(figure_trading_raw, bool):
        raise ValueError(
            f"figure_trading must be a boolean (true/false), got "
            f"{figure_trading_raw!r}; fix the genre file or brief"
        )
    figure_trading: bool = figure_trading_raw

    # Texture-axis simultaneity (Phase 3, voice_instrument_model.md §2): the
    # declarative knob for how the voices align in time, validated against
    # the closed set (voice_count is already pinned to {2,3} above, so a
    # chord always has the voices to sound).
    simultaneity = str(merged.get("simultaneity", SIMULTANEITY_DEFAULT))
    if simultaneity not in VALID_SIMULTANEITIES:
        raise ValueError(
            f"simultaneity must be in {sorted(VALID_SIMULTANEITIES)}, "
            f"got {simultaneity!r}"
        )

    # Form-axis lead-rotation strategy (Phase 4): the declarative knob for
    # how the lead hands off across rotating entries. round_robin (default)
    # is byte-identical to the historical fixed alternation; woven is
    # seed-varied. Validated against the closed set.
    lead_strategy = str(merged.get("lead_strategy", LEAD_STRATEGY_DEFAULT))
    if lead_strategy not in VALID_LEAD_STRATEGIES:
        raise ValueError(
            f"lead_strategy must be in {sorted(VALID_LEAD_STRATEGIES)}, "
            f"got {lead_strategy!r}"
        )

    # The Form-axis grammar owns the subject/answer geometry knobs: the
    # imitative model validates them from the genre YAML; non-imitative
    # models supply inert, schema-valid defaults so the shared ResolvedBrief
    # stays fully typed (genre_pluralism.md §11).
    knobs = model.resolve_knobs(merged=merged, voice_count=voice_count)
    subject_length_bars = knobs.subject_length_bars
    inversion_distances = knobs.inversion_distances
    stretto = knobs.stretto
    opening_degree = knobs.opening_degree
    codetta = knobs.codetta
    archetype_bias = knobs.archetype_bias

    harmonic_rhythm = merged.get("harmonic_rhythm")
    if harmonic_rhythm not in VALID_HARMONIC_RHYTHM:
        raise ValueError(f"harmonic_rhythm must be in {VALID_HARMONIC_RHYTHM}, got {harmonic_rhythm!r}")

    scope = merged.get("scope")
    if scope not in VALID_SCOPE:
        raise ValueError(f"scope must be in {VALID_SCOPE}, got {scope!r}")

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

    # Forces axis (three_voice_texture.md TV-3): an optional per-voice
    # consort. Absent -> the keyboard default (None). When present it is one
    # monophonic instrument name per voice, so its length pins to
    # voice_count; the driver loads each named instrument file when scoring.
    forces_raw = merged.get("forces")
    forces: tuple[str, ...] | None = None
    if forces_raw is not None:
        if not isinstance(forces_raw, list) or not all(
            isinstance(f, str) for f in forces_raw
        ):
            raise ValueError(
                f"forces must be a list of instrument-file names (strings), "
                f"got {forces_raw!r}; fix the genre file or brief"
            )
        if len(forces_raw) != voice_count:
            raise ValueError(
                f"forces lists one instrument per voice, so its length must "
                f"equal voice_count ({voice_count}), got {len(forces_raw)}: "
                f"{forces_raw!r}; fix the genre file or brief"
            )
        # Validate the declarative binding against the instrument registry
        # (A003, voice_instrument_model.md §3): a `forces:` name with no
        # data/instruments/<name>.yaml is an authoring error, caught here at
        # the declarative surface rather than deep in the scoring pass.
        for f in forces_raw:
            if not (INSTRUMENTS_DIR / f"{f}.yaml").exists():
                raise ValueError(
                    f"forces names instrument {f!r} but "
                    f"{INSTRUMENTS_DIR / f'{f}.yaml'} does not exist; "
                    f"fix the genre's forces list or add the instrument file"
                )
        forces = tuple(forces_raw)

    # Ensemble (render_mix spec section 2): a named bundle that SUPERSEDES forces
    # (operator ruling 2026-06-26). Validated thinly here (the file exists); the
    # driver's `load_ensemble` does the deep validation (voice-count match, per-
    # library files) because it owns the voice count and the scoring pass.
    ensemble_raw = merged.get("ensemble")
    ensemble: str | None = None
    if ensemble_raw is not None:
        if not isinstance(ensemble_raw, str) or not ensemble_raw:
            raise ValueError(
                f"ensemble must be a non-empty data/ensembles/<name> stem, got "
                f"{ensemble_raw!r}; fix the genre file or brief"
            )
        if forces is not None:
            raise ValueError(
                f"a genre/brief names BOTH ensemble {ensemble_raw!r} and forces "
                f"{list(forces)}; the ensemble supersedes forces -- drop one "
                f"(operator ruling 2026-06-26)"
            )
        if not (ENSEMBLES_DIR / f"{ensemble_raw}.yaml").exists():
            raise ValueError(
                f"ensemble names {ensemble_raw!r} but "
                f"{ENSEMBLES_DIR / f'{ensemble_raw}.yaml'} does not exist; "
                f"fix the genre's ensemble or add the file"
            )
        ensemble = ensemble_raw
        # The ensemble's binding IS the compose-side instrument map: populate
        # forces from it so the subject generator's compass clamp and the scoring
        # pass see the consort EXACTLY as a forces: genre does (render_mix spec
        # section 2.1, 'feeds the compass clamp exactly as forces does'). Without
        # this the consort would engrave as a keyboard (no compass clamp) and the
        # .note would change for any seed whose subject needs the consort re-span.
        # The render-mix half is loaded separately by the driver (the loader split).
        from mix.ensemble import load_ensemble_binding
        forces = load_ensemble_binding(
            ensemble_raw, voice_count=voice_count).instruments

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

    # Affect-sourced tempo character (finding #0065). Absent OR an explicit
    # null is first-class -- it means "leave the score unmarked" (the urtext
    # invention). A present value must be one of the closed term set; a typo is
    # a hard error, not a silent fallback (the affect YAML is untrusted
    # external data). The bpm is derived from this below, in the planner.
    tempo_term_raw = affect_data.get("tempo_term")
    if tempo_term_raw is not None and tempo_term_raw not in VALID_TEMPO_TERMS:
        raise ValueError(
            f"affect {affect_name!r} tempo_term must be null or one of "
            f"{sorted(VALID_TEMPO_TERMS)}, got {tempo_term_raw!r}; "
            f"fix the affect file"
        )
    tempo_term: str | None = tempo_term_raw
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
    # The exordium recipe is the imitative exposition realiser; a prelude
    # opens cold on figuration (no exposition), so its recipe is never
    # loaded. The model decides (genre_pluralism.md §11).
    model.prepare_exordium(exordium_name=exordium_name, exordia_dir=EXORDIA_DIR)

    mode_key: str = "major" if mode == "major" else "minor"
    tonic: str = "I" if mode == "major" else "i"
    dominant_label: str = "V" if mode == "major" else "v"

    if "key_journey" in brief:
        # An explicit brief route overrides every model's default plan.
        journey_labels = brief["key_journey"]
    else:
        # Each Form-axis grammar travels its own key journey (the imitative
        # exposition+development route, the figuration tonic-framed arc).
        journey_labels = model.journey_labels(
            merged=merged,
            mode_key=mode_key,
            tonic=tonic,
            dominant_label=dominant_label,
            answer_interval=answer_interval,
            seed=seed,
            scope=merged["scope"],
        )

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
    # archetype_pinned (#0101): the kopfmotiv archetype steer fires only on an
    # EXPLICIT pin (A005). A seed draw from archetype_bias is NOT a pin, so a
    # corpus piece (which never carries `archetype` in its brief) leaves the
    # steer dormant and stays byte-identical.
    archetype_pinned: bool = "archetype" in brief
    if archetype_pinned:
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

    # L021 warnings (before building ResolvedBrief): the model emits any
    # brief-time advisories that speak to its own geometry (imitative
    # stretto/inversion; the figuration model has none).
    model.emit_warnings(merged=merged, stretto=stretto, archetype=archetype)

    # Step 9 -- Build and return ResolvedBrief.
    humanisation_intensity = float(
        merged.get("humanisation_intensity", HUMANISATION_DEFAULT_INTENSITY))
    assert 0.0 <= humanisation_intensity <= 1.0, (
        f"humanisation_intensity must lie in [0, 1], got "
        f"{humanisation_intensity}; fix the genre file or brief"
    )
    # Tempo bpm (finding #0065). An explicit `tempo:` in the genre or brief is
    # sovereign -- a dance carries its characteristic notated speed (the minuet
    # declares 159) and the operator may pin any piece. Absent an explicit
    # value, the bpm DESCENDS from the affect's tempo character: the planner
    # derives it from tempo_term x metre x notes_per_bar, so the same term
    # lands at a different bpm in a different context (intent flows down,
    # D002/D005). An unmarked affect (tempo_term is None) derives to the
    # historical default, so an unmarked piece still plays.
    if "tempo" in merged:
        tempo_bpm = int(merged["tempo"])
    else:
        tempo_bpm = derive_tempo_bpm(
            tempo_term=tempo_term,
            metre=tuple(metre),
            notes_per_bar=tuple(notes_per_bar_raw),
        )
    assert tempo_bpm > 0, (
        f"tempo must be a positive integer BPM, got {tempo_bpm}; "
        f"fix the genre file or brief"
    )

    return ResolvedBrief(
        genre=brief["genre"],
        composition_model=composition_model,
        figure_family=figure_family,
        figure_trading=figure_trading,
        affect=affect_name,
        mode=mode,
        home_key=home_key,
        subject_key_path=subject_key_path,
        answer_key_path=answer_key_path,
        archetype=archetype,
        archetype_pinned=archetype_pinned,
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
        forces=forces,
        ensemble=ensemble,
        simultaneity=simultaneity,
        lead_strategy=lead_strategy,
        seed=seed,
        sequenceability_weight=sequenceability_weight,
        rhythmic_archetype=rhythmic_archetype,
        notes_per_bar=tuple(notes_per_bar_raw),
        contour=contour,
        interval_vocabulary=interval_vocabulary,
        humanisation_intensity=humanisation_intensity,
        tempo_bpm=tempo_bpm,
        tempo_term=tempo_term,
        anacrusis=anacrusis,
    )
