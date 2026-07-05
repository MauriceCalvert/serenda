"""Load genre and affect files, overlay brief, and return a ResolvedBrief."""

import logging
from pathlib import Path

from common.domain import ResolvedBrief
from common.constants import (
    STRETTO_SEQUENCE_WARNING,  # noqa: F401  (re-exported for tests)
)
from brief.brief_resolver_genre import resolve_genre
from brief.brief_resolver_instrument import resolve_instrument
from brief.brief_resolver_affect import resolve_affect
from brief.brief_resolver_journey import resolve_journey
from brief.brief_resolver_tempo import resolve_tempo

logger = logging.getLogger(__name__)


def resolve(
    genres_dir: Path,
    affects_dir: Path,
    brief: dict,
) -> ResolvedBrief:
    """Load genre and affect files, overlay brief, and return a ResolvedBrief."""

    genre = resolve_genre(genres_dir=genres_dir, brief=brief)
    merged = genre.merged
    instrument = resolve_instrument(merged=merged, voice_count=genre.voice_count)
    subject_modulates = bool(merged.get("subject_modulates", False))
    opening_octave = int(merged.get("opening_octave", 4))

    # Step 2 -- Resolve affect.
    affect_name = brief.get("affect", merged["default_affect"])
    affect = resolve_affect(affects_dir=affects_dir, affect_name=affect_name)

    journey = resolve_journey(
        merged=merged,
        brief=brief,
        model=genre.model,
        metre=genre.metre,
        mode=affect.mode,
        key_set=affect.key_set,
        knobs=genre.knobs,
        subject_modulates=subject_modulates,
    )

    tempo = resolve_tempo(
        merged=merged,
        metre=genre.metre,
        tempo_term=affect.tempo_term,
        notes_per_bar_raw=affect.notes_per_bar_raw,
    )

    return ResolvedBrief(
        genre=brief["genre"],
        composition_model=genre.composition_model,
        figure_family=genre.figure_family,
        figure_trading=genre.figure_trading,
        affect=affect_name,
        mode=journey.mode,
        home_key=journey.home_key,
        subject_key_path=journey.subject_key_path,
        answer_key_path=journey.answer_key_path,
        archetype=journey.archetype,
        archetype_pinned=journey.archetype_pinned,
        metre=tuple(genre.metre),
        voice_count=genre.voice_count,
        subject_length_bars=genre.knobs.subject_length_bars,
        inversion_distances=list(genre.knobs.inversion_distances),
        stretto=genre.knobs.stretto,
        opening_degree=genre.knobs.opening_degree,
        harmonic_rhythm=genre.harmonic_rhythm,
        scope=genre.scope,
        opening_octave=opening_octave,
        codetta=genre.knobs.codetta,
        subject_modulates=subject_modulates,
        answer_interval=journey.answer_interval,
        exordium=journey.exordium_name,
        instrument_profile=instrument.instrument_profile,
        forces=instrument.forces,
        ensemble=instrument.ensemble,
        lead_strategy=genre.lead_strategy,
        seed=journey.seed,
        sequenceability_weight=affect.sequenceability_weight,
        rhythmic_archetype=affect.rhythmic_archetype,
        notes_per_bar=tuple(affect.notes_per_bar_raw),
        contour=affect.contour,
        interval_vocabulary=affect.interval_vocabulary,
        humanisation_intensity=tempo.humanisation_intensity,
        tempo_bpm=tempo.tempo_bpm,
        tempo_term=affect.tempo_term,
        anacrusis=journey.anacrusis,
    )
