"""Load the genre file, overlay the brief, and validate the genre-level knobs.

Extracted verbatim from brief_resolver.resolve (M008 size split): the genre-load,
core-field validation, composition-model selection, and form-axis knob resolution.
brief_resolver re-imports resolve_genre and orchestrates the remaining steps.
"""

from dataclasses import dataclass
from pathlib import Path

import yaml

from brief.brief_mined_gate import assert_not_declared_in_genre_file

from composition_model import VALID_COMPOSITION_MODELS, get_model
from grammar.grammar_registry import get_grammar
from composition_model.base import CompositionModel, ModelKnobs
from common.constants import (
    FIGURATION_FIGURE_TRADING_DEFAULT,
    HARMONIC_SHAPE_DEFAULT,
    VALID_HARMONIC_SHAPES,
    LEAD_STRATEGY_DEFAULT,
    VALID_LEAD_STRATEGIES,
)

# The figuration Form is EXCISED (T10), and with it the figure-family vocabulary
# (IDIOM_FIGURE_FAMILY / VALID_FIGURE_FAMILIES / FIGURE_FAMILY_DEFAULT). `brief.figure_family`
# survives only as a now-inert brief label: nothing reads it after the excision (device_schedule
# stamps the REAL per-span family on each FigurationSpec via device_isa). Kept as a field rather
# than removed to avoid rippling the domain/brief-dump; a lab pin still passes through unchanged.
_FIGURE_FAMILY_VESTIGIAL: str = "arpeggio"

VALID_HARMONIC_RHYTHM: frozenset = frozenset({"bar", "half_bar", "beat"})
VALID_SCOPE: frozenset = frozenset({"short", "medium", "extended"})


def _resolve_figure_family(*, merged: dict) -> str:
    """The brief's now-INERT figure-family label (the figuration Form is excised, T10).

    Before T10 the figuration Form's Idiom selected a figure family and the figure engine
    dispatched on it. That Form and its family vocabulary are gone; the device_schedule model stamps
    the real family on each FigurationSpec itself (device_isa), and nothing reads `brief.figure_family`.
    So this passes an explicit ``figure_family:`` (a lab pin) straight through and otherwise returns a
    fixed vestigial label -- no closed-set validation, because there is no longer a closed set."""
    explicit: object = merged.get("figure_family")
    return str(explicit) if explicit is not None else _FIGURE_FAMILY_VESTIGIAL


@dataclass(frozen=True)
class GenreResolution:
    """The genre-derived values resolve threads into the ResolvedBrief."""

    merged: dict
    metre: list
    voice_count: int
    occasion: str
    idiom: str | None
    composition_model: str
    model: CompositionModel
    figure_family: str
    figure_trading: bool
    harmonic_shape: str
    grammar: str | None
    lead_strategy: str
    knobs: ModelKnobs
    harmonic_rhythm: str
    scope: str


def _load_and_overlay(*, genres_dir: Path, brief: dict) -> dict:
    """Load the genre YAML and overlay the brief's keys onto it."""
    # Step 1 -- Load genre file and overlay brief.
    if "genre" not in brief:
        raise ValueError("brief must contain genre")
    genre_path = genres_dir / f"{brief['genre']}.yaml"
    if not genre_path.exists():
        raise FileNotFoundError(genre_path)

    with genre_path.open(encoding="utf-8") as fh:
        merged: dict = yaml.safe_load(fh)

    assert_not_declared_in_genre_file(genre_file=merged, genre_path_name=genre_path.name)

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
    # 2-4 voices (operator 2026-07-08, "2.5 voices"): the historical duet (2) and
    # chordal keyboard (3) plus 4 -- the fortspinnung's two lines with the full
    # Vordersatz triad (two inner fill voices). The imitative planners self-limit to
    # {2,3} (entry_planner_sequence), so only the bar-emergent genres reach 4.
    if voice_count not in {2, 3, 4}:
        raise ValueError(f"voice_count must be 2, 3, or 4, got {voice_count!r}")

    # The Form axis (genre_taxonomy.md S2/S4). The genre YAML field is `form:`
    # (the old `composition_model:` was renamed in the Phase-0 hard migration,
    # ruling S9.1 -- no alias window); the vector resolver has already pinned it
    # onto the brief. A stale `composition_model:` is a hard error naming the fix,
    # never a silent miss. A figuration genre (the prelude) legitimately omits the
    # subject/answer geometry knobs; their validation is gated on the model.
    assert "composition_model" not in merged, (
        "genre YAML/brief uses the retired field `composition_model:`; rename it "
        "to `form:` (genre_taxonomy.md S9.1 -- the Form axis field was renamed)."
    )
    composition_model = str(merged.get("form", "imitative"))
    if composition_model not in VALID_COMPOSITION_MODELS:
        raise ValueError(
            f"form must be in {sorted(VALID_COMPOSITION_MODELS)}, "
            f"got {composition_model!r}"
        )
    model = get_model(composition_model)
    return metre, voice_count, composition_model, model


def _resolve_form_knobs(
    *, merged: dict, model: CompositionModel, voice_count: int,
) -> tuple[str, bool, str, str, ModelKnobs, str, str]:
    """Resolve figure/lead knobs, the model's subject knobs, and rhythm/scope."""
    figure_family = _resolve_figure_family(merged=merged)

    # Harmonic-shape opt-in (figuration model only): "cycle" (default, the per-span
    # descending-fifths walk) or "wtc_arc" (the whole-body 846 arc). Validated against
    # the closed set -- a typo'd shape is a hard error, not a silent fall-through
    # (defensive: the genre YAML is untrusted external data).
    harmonic_shape = str(merged.get("harmonic_shape", HARMONIC_SHAPE_DEFAULT))
    if harmonic_shape not in VALID_HARMONIC_SHAPES:
        raise ValueError(
            f"harmonic_shape must be in {sorted(VALID_HARMONIC_SHAPES)}, "
            f"got {harmonic_shape!r}; fix the genre file or brief"
        )

    # The deep-grammar bridge (E2): a genre may name a `data/grammars/<name>/` stack that
    # renders its body instead of the model's. Validated at RESOLVE time against the engine
    # registry rather than at render time, so a typo in a genre YAML fails while the
    # operator is reading the genre file, not eleven phases later inside a model.
    grammar_name = merged.get("grammar")
    if grammar_name is not None:
        get_grammar(str(grammar_name))          # throws, naming the registered set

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
    return (figure_family, figure_trading, harmonic_shape, lead_strategy, knobs,
            harmonic_rhythm, scope,
            None if grammar_name is None else str(grammar_name))


def resolve_genre(*, genres_dir: Path, brief: dict) -> GenreResolution:
    """Load+overlay the genre, validate core fields, and resolve the form knobs."""
    merged = _load_and_overlay(genres_dir=genres_dir, brief=brief)
    metre, voice_count, composition_model, model = _validate_core(merged=merged)
    (figure_family, figure_trading, harmonic_shape, lead_strategy, knobs,
     harmonic_rhythm, scope, grammar) = _resolve_form_knobs(
        merged=merged, model=model, voice_count=voice_count)
    return GenreResolution(
        merged=merged,
        metre=metre,
        voice_count=voice_count,
        occasion=str(merged.get("occasion", brief.get("genre", ""))),
        idiom=merged.get("idiom"),
        composition_model=composition_model,
        model=model,
        figure_family=figure_family,
        figure_trading=figure_trading,
        harmonic_shape=harmonic_shape,
        grammar=grammar,
        lead_strategy=lead_strategy,
        knobs=knobs,
        harmonic_rhythm=harmonic_rhythm,
        scope=scope,
    )
