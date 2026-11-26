"""Load the genre file, overlay the brief, and validate the genre-level knobs.

Extracted verbatim from brief_resolver.resolve (M008 size split): the genre-load,
core-field validation, composition-model selection, and form-axis knob resolution.
brief_resolver re-imports resolve_genre and orchestrates the remaining steps.
"""

from dataclasses import dataclass
from pathlib import Path


from brief.brief_genre_variants import read_genre, select_genre_variant
from brief.brief_voice_count import assert_voice_count_keys, project_voice_count_settings, thematic_voices_of, voice_count_of

from brief.brief_keys import assert_known_keys
from brief.brief_mined_gate import assert_not_declared_in_genre_file
from brief.brief_resolver_lead import resolve_lead_strategy
from brief.brief_scoring_compatibility import assert_preset_consort

from common.constants import PIECE_VALID_METRE_DENOMINATORS
from composition_model import VALID_COMPOSITION_MODELS, get_model
from composition_model.base import CompositionModel, ModelKnobs
from theory.metre import has_half_bar

# The figuration Form is EXCISED (T10), and with it the figure-family vocabulary
# (IDIOM_FIGURE_FAMILY / VALID_FIGURE_FAMILIES / FIGURE_FAMILY_DEFAULT). `brief.figure_family`
# survives only as a now-inert brief label: nothing reads it after the excision (device_schedule
# stamps the REAL per-span family on each FigurationSpec via device_isa). Kept as a field rather
# than removed to avoid rippling the domain/brief-dump; a lab pin still passes through unchanged.
_FIGURE_FAMILY_VESTIGIAL: str = "arpeggio"

VALID_HARMONIC_RHYTHM: frozenset = frozenset({"bar", "half_bar", "beat"})
_HALF_BAR: str = "half_bar"
_BAR: str = "bar"


def resolved_harmonic_rhythm(*, declared: str, metre: tuple[int, int]) -> str:
    """The piece's harmonic rhythm: the genre's declared one, with `half_bar` narrowed to `bar` on a
    metre whose bar has no half beat (`theory.metre.has_half_bar` -- 3/4, 3/8, 9/8). Measured, not
    assumed (prelude_break_plan.md S5.3 B3): Bach's triple-metre preludes keep one chord in about
    half their bars with no structural correlate, so there is no half-bar clock there to state. The
    metre is seed-drawn on some presets, which is why this is resolved per piece and not in the
    genre file; the brief (and the score header) then names the clock the piece actually has."""
    return _BAR if declared == _HALF_BAR and not has_half_bar(metre=metre) else declared
VALID_SCOPE: frozenset = frozenset({"short", "medium", "extended"})

# Genre/brief knobs retired 2026-09-15 -- most deleted with the Forms that read them, `name` because
# nothing ever read it. A genre file or brief that still sets one is REFUSED with the reason, never
# silently ignored (L021) -- the treatment the
# retired `composition_model:` field gets in _load_and_overlay. Checked before the #0380 allowlist
# (brief_keys), so a retired name keeps its "where it went" message. Key -> where the capability went.
_RETIRED_KNOBS: dict[str, str] = {
    "figure_trading": "the figuration Form that read it was excised (T10); the prelude's figure "
                      "trade between the hands is the device_schedule D.trade device",
    "harmonic_shape": "the figuration Form that read it was excised (T10); the WTC 846 arc is the "
                      "prelude_arch Form",
    "da_capo": "the sectional Form that read it was excised (D3); vm_migration.md S5.6a records "
               "how to restore it",
    "bass_idiom": "the spun_thread WHEEL that read it (the Rameau pedal_leap bass) was deleted "
                  "2026-09-15 with its renderer; no live Form has a bass-idiom switch",
    "codetta": "the imitative Form validated it but nothing read it after the kopfmotiv engine's "
               "codetta generator was deleted (128812bf): a library subject carries no codetta "
               "tail, and a close belongs to the cadence-architecture axis (axes.md S8). Retired "
               "2026-09-15 (#0375); restore it only together with a generator that reads it",
    "name": "read by nothing: the preset file's stem is the genre's identity, and no header ever "
            "printed it (#0380, operator 2026-09-15)",
    "figure_hold_windows": "the solo line's weave engine that read it (how many figure windows held the "
                           "principal figure, #0513) was deleted when the cello moved onto the passage "
                           "engine (cello_prelude_passage.md S5.5); the passage engine holds each "
                           "passage's figure by its own records",
    "instrumentation": "retired at the N-voice parts core's K1 and deleted with its ResolvedBrief field at its "
                       "K12 (nvoice_parts.md S10.6 item 158): who plays is a consort -- name the players with "
                       "`consort: <data/consorts/ stem>`. A `.brief` written before K12 carries "
                       "`instrumentation: null`: delete that line, or compose from the keys "
                       "publish_folder._PASSED_KEYS projects (never publish.cmd, which publishes a new bundle)",
}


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
    # The THEMATIC count (`brief_voice_count.thematic_voices_of`): the parts that carry the subject, the formation's
    # `eligible`; equal to voice_count on every shipped formation (trio_continuo's accompanying parts were deleted
    # 2026-10-07, and `formation_rules` refuses a part outside `eligible`).
    thematic_voices: int
    occasion: str
    idiom: str | None
    composition_model: str
    model: CompositionModel
    figure_family: str
    lead_strategy: str
    knobs: ModelKnobs
    harmonic_rhythm: str
    scope: str


def _load_and_overlay(*, genres_dir: Path, brief: dict) -> dict:
    """Load the genre YAML and overlay the brief's keys onto it. Refuses, in order, a borrow
    declared in the file, a retired knob, the retired `composition_model:` field, a `lead_strategy`
    in the genre FILE (a brief key since the parts core's K10: the file states `lead: {strategy}`)
    -- each with its own reason -- then any key no reader reads (brief_keys, #0380)."""
    # Step 1 -- Load genre file and overlay brief.
    if "genre" not in brief:
        raise ValueError("brief must contain genre")
    genre_path = genres_dir / f"{brief['genre']}.yaml"
    _, genre_file, _variant = select_genre_variant(
        preset=str(brief["genre"]), data=read_genre(preset=str(brief["genre"]), genres_dir=genres_dir),
        requested=brief.get("variant"), genres_dir=genres_dir)

    assert_not_declared_in_genre_file(genre_file=genre_file, genre_path_name=genre_path.name)

    from mix.consort_layouts import canonical_consort_name, resolve_layout
    merged: dict = {
        key: canonical_consort_name(value) if key == "consort" and isinstance(value, str) else value
        for key, value in {**genre_file, **brief}.items()
    }
    assert_preset_consort(preset=genre_path.stem, actual=merged.get("consort"), expected=genre_file.get("consort"))
    if "consort" in brief and brief["consort"] != genre_file.get("consort") and "consort_layout" not in brief:
        merged.pop("consort_layout", None)
    if "voice_counts" in genre_file and "voice_count" in brief and "consort_layout" not in brief:
        default_layout = merged.get("consort_layout")
        if default_layout is not None:
            _, layout = resolve_layout(merged["consort"], layout=default_layout)
            if len(layout["voices"]) != brief["voice_count"]:
                merged.pop("consort_layout")
    # Older written briefs recorded a null legacy lock beside the general canon spec.
    if brief.get("canon") is None and brief.get("canon_spec") is not None:
        merged["canon"] = genre_file.get("canon")
    retired: list[str] = sorted(set(merged) & set(_RETIRED_KNOBS))
    assert not retired, (
        f"{genre_path.name} or its brief sets retired knob(s) {retired}: "
        + "; ".join(f"`{k}` -- {_RETIRED_KNOBS[k]}" for k in retired)
        + ". Remove the key."
    )
    # The Form axis field was renamed in the Phase-0 hard migration (ruling S9.1 -- no alias
    # window). Refused here, before the allowlist, so the message names the rename rather than
    # reporting an unknown key.
    assert "composition_model" not in merged, (
        "genre YAML/brief uses the retired field `composition_model:`; rename it "
        "to `form:` (genre_taxonomy.md S9.1 -- the Form axis field was renamed)."
    )
    # The lead strategy is a BRIEF key (every written `.brief` records it); a genre file states its lead policy
    # in the `lead:` block (nvoice_parts.md S10.6 item 119). Checked on the FILE, never `merged`, which a brief
    # legitimately overlays it onto.
    assert "lead_strategy" not in genre_file, (
        f"{genre_path.name} sets `lead_strategy:`, which is a brief key since the parts core's K10; a genre file "
        f"states its lead policy in the block `lead: {{strategy: {genre_file['lead_strategy']}}}` -- move it there"
    )
    assert_voice_count_keys(genre_file=genre_file, brief=brief, genre_path_name=genre_path.name)
    assert_known_keys(genre_file=genre_file, genre_path_name=genre_path.name, brief=brief)
    return merged


def _validate_core(*, merged: dict) -> tuple[list, int, str, CompositionModel]:
    """Validate metre and voice_count and select the composition model."""
    # Validate genre-level fields.
    metre = merged.get("metre")
    if (
        not isinstance(metre, list)
        or len(metre) != 2
        or not all(isinstance(x, int) for x in metre)
        or metre[1] not in PIECE_VALID_METRE_DENOMINATORS
    ):
        raise ValueError(
            f"metre must be a list of two ints with denominator in {sorted(PIECE_VALID_METRE_DENOMINATORS)}, got {metre!r}"
        )

    voice_count = voice_count_of(merged=merged)
    # 2-4 voices (operator 2026-07-08, "2.5 voices"): the historical duet (2) and
    # chordal keyboard (3) plus 4 -- a keyboard texture with inner fill voices (the
    # harpsichord4 consort). No shipped preset declares 4 since the fortspinnung genre
    # that did (its two lines over the full Vordersatz triad) was culled at ca21c0b0.
    # The imitative planners' old {2,3} self-limit is gone (the parts core's K10, nvoice_parts.md
    # S10.6 item 124): plan_entries (entry_planner_sequence) refuses a lead cycle under two parts
    # or longer than the pair's line count, so an imitative 4 waits for a 4-line library.
    # 1 joined them 2026-09-18 with the `solo_line` Form (cello_prelude.md S8.1): ONE sounding
    # line that carries its own harmony -- the texture of Bach's cello preludes, which is neither
    # merged voices nor a voice-dropped duet. Every pair-scoped rule downstream no-ops at one voice
    # rather than refusing it (piece_checker's `_all_voice_pairs([0])` is empty), and the Forms that
    # genuinely need a partner keep their own floor (the keyboard formations, plan_episodes, the DCP
    # solver).
    if voice_count not in {1, 2, 3, 4}:
        raise ValueError(f"voice_count must be 1, 2, 3, or 4, got {voice_count!r}")

    # The Form axis (genre_taxonomy.md S2/S4). The genre YAML field is `form:`
    # (a stale `composition_model:` was already refused in _load_and_overlay, naming
    # the rename); the vector resolver has already pinned it onto the brief. A genre
    # on a Form whose resolve_knobs supplies inert defaults (periodic, device_schedule,
    # prelude_arch) legitimately omits the subject/answer geometry knobs; their
    # validation is gated on the model.
    composition_model = str(merged.get("form", "imitative"))
    if composition_model not in VALID_COMPOSITION_MODELS:
        raise ValueError(
            f"form must be in {sorted(VALID_COMPOSITION_MODELS)}, "
            f"got {composition_model!r}"
        )
    model = get_model(composition_model)
    return metre, voice_count, composition_model, model


def _resolve_form_knobs(
    *, merged: dict, brief: dict, model: CompositionModel, thematic_voices: int,
) -> tuple[str, str, ModelKnobs, str, str]:
    """Resolve figure/lead knobs, the model's subject knobs, and rhythm/scope."""
    figure_family = _resolve_figure_family(merged=merged)

    # Form-axis lead-rotation strategy (Phase 4): how the lead hands off across rotating entries --
    # a brief's `lead_strategy`, else the genre's optional `lead: {strategy}` block, else round_robin
    # (brief_resolver_lead, the parts core's K10).
    lead_strategy = resolve_lead_strategy(merged=merged, brief=brief)

    # The Form-axis grammar owns the subject/answer geometry knobs: the
    # imitative model validates them from the genre YAML; non-imitative
    # models supply inert, schema-valid defaults so the shared ResolvedBrief
    # stays fully typed (composition_model.base.ModelKnobs).
    # The subject geometry is the THEMATIC parts' (an inversion distance per thematic pair), not every part's.
    knobs = model.resolve_knobs(merged=merged, thematic_voices=thematic_voices)

    harmonic_rhythm = merged.get("harmonic_rhythm")
    if harmonic_rhythm not in VALID_HARMONIC_RHYTHM:
        raise ValueError(f"harmonic_rhythm must be in {VALID_HARMONIC_RHYTHM}, got {harmonic_rhythm!r}")

    scope = merged.get("scope")
    if scope not in VALID_SCOPE:
        raise ValueError(f"scope must be in {VALID_SCOPE}, got {scope!r}")
    return (figure_family, lead_strategy, knobs, harmonic_rhythm, scope)


def resolve_genre(*, genres_dir: Path, brief: dict) -> GenreResolution:
    """Load+overlay the genre, validate core fields, and resolve the form knobs."""
    merged = _load_and_overlay(genres_dir=genres_dir, brief=brief)
    metre, voice_count, composition_model, model = _validate_core(merged=merged)
    merged = project_voice_count_settings(merged=merged, brief=brief, voice_count=voice_count)
    thematic_voices: int = thematic_voices_of(merged=merged, voice_count=voice_count)
    (figure_family, lead_strategy, knobs,
     harmonic_rhythm, scope) = _resolve_form_knobs(
        merged=merged, brief=brief, model=model, thematic_voices=thematic_voices)
    return GenreResolution(
        merged=merged,
        metre=metre,
        voice_count=voice_count,
        thematic_voices=thematic_voices,
        occasion=str(merged.get("occasion", brief.get("genre", ""))),
        idiom=merged.get("idiom"),
        composition_model=composition_model,
        model=model,
        figure_family=figure_family,
        lead_strategy=lead_strategy,
        knobs=knobs,
        harmonic_rhythm=harmonic_rhythm,
        scope=scope,
    )
