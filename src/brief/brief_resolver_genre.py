"""Load the genre file, overlay the brief, and validate the genre-level knobs.

Extracted verbatim from brief_resolver.resolve (M008 size split): the genre-load,
core-field validation, composition-model selection, and form-axis knob resolution.
brief_resolver re-imports resolve_genre and orchestrates the remaining steps.
"""

from dataclasses import dataclass
from pathlib import Path

import yaml

from composition_model import VALID_COMPOSITION_MODELS, get_model
from composition_model.base import CompositionModel, ModelKnobs
from common.constants import (
    FIGURATION_FIGURE_TRADING_DEFAULT,
    FIGURE_FAMILY_DEFAULT,
    LEAD_STRATEGY_DEFAULT,
    VALID_FIGURE_FAMILIES,
    VALID_LEAD_STRATEGIES,
)

VALID_HARMONIC_RHYTHM: frozenset = frozenset({"bar", "half_bar", "beat"})
VALID_SCOPE: frozenset = frozenset({"short", "medium", "extended"})


@dataclass(frozen=True)
class GenreResolution:
    """The genre-derived values resolve threads into the ResolvedBrief."""

    merged: dict
    metre: list
    voice_count: int
    composition_model: str
    model: CompositionModel
    figure_family: str
    figure_trading: bool
    lead_strategy: str
    knobs: ModelKnobs
    harmonic_rhythm: str
    scope: str


def _load_and_overlay(*, genres_dir: Path, brief: dict) -> dict:
    """Load the genre YAML and overlay the brief's keys onto it."""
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
    return merged


def _validate_core(*, merged: dict) -> tuple[list, int, str, CompositionModel]:
    """Validate metre and voice_count and select the composition model."""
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
    # (prelude_probe.md section 4.2). Defaults to imitative so every existing
    # genre is unaffected.
    composition_model = str(merged.get("composition_model", "imitative"))
    if composition_model not in VALID_COMPOSITION_MODELS:
        raise ValueError(
            f"composition_model must be in {sorted(VALID_COMPOSITION_MODELS)}, "
            f"got {composition_model!r}"
        )
    model = get_model(composition_model)
    return metre, voice_count, composition_model, model


def _resolve_form_knobs(
    *, merged: dict, model: CompositionModel, voice_count: int,
) -> tuple[str, bool, str, ModelKnobs, str, str]:
    """Resolve figure/lead knobs, the model's subject knobs, and rhythm/scope."""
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
    # byte-identical. A strict bool -- a typo'd string is a hard error, not a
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
    # stays fully typed (genre_pluralism.md section 11).
    knobs = model.resolve_knobs(merged=merged, voice_count=voice_count)

    harmonic_rhythm = merged.get("harmonic_rhythm")
    if harmonic_rhythm not in VALID_HARMONIC_RHYTHM:
        raise ValueError(f"harmonic_rhythm must be in {VALID_HARMONIC_RHYTHM}, got {harmonic_rhythm!r}")

    scope = merged.get("scope")
    if scope not in VALID_SCOPE:
        raise ValueError(f"scope must be in {VALID_SCOPE}, got {scope!r}")
    return figure_family, figure_trading, lead_strategy, knobs, harmonic_rhythm, scope


def resolve_genre(*, genres_dir: Path, brief: dict) -> GenreResolution:
    """Load+overlay the genre, validate core fields, and resolve the form knobs."""
    merged = _load_and_overlay(genres_dir=genres_dir, brief=brief)
    metre, voice_count, composition_model, model = _validate_core(merged=merged)
    figure_family, figure_trading, lead_strategy, knobs, harmonic_rhythm, scope = (
        _resolve_form_knobs(merged=merged, model=model, voice_count=voice_count)
    )
    return GenreResolution(
        merged=merged,
        metre=metre,
        voice_count=voice_count,
        composition_model=composition_model,
        model=model,
        figure_family=figure_family,
        figure_trading=figure_trading,
        lead_strategy=lead_strategy,
        knobs=knobs,
        harmonic_rhythm=harmonic_rhythm,
        scope=scope,
    )
