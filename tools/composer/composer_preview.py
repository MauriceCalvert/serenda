"""Resolve command-pane choices and subject previews for the Composer UI."""

from dataclasses import replace
import re

from assembly.suite_home_key import suite_home_key
from assembly.suite_plan import load_suite_plan
from brief.brief_genre_names import musical_preset_name, public_genre_name
from brief.brief_intricacy import intricacy_choices
from composer_automatic_subject import SubjectOption, automatic_subject, draws_library_subject
from common.constants import KEY_PC
from common.domain_brief import ResolvedBrief
from composer_affekts import affect_options
from composer_compatibility import notation_keys
from composer_brief_load import choose_brief, load_brief
from composer_inputs import _resolve, preview, preview_instruments, read_yaml, resolve_input
from composition_model import get_model
from composer_options import consort_options, preview_binding
from composer_subject_import import subject_frame
from composer_subject_reference import reference_model
from composition_model.thematic_itinerary_rules import rules
from subject_generator.subject_dcp_flat_library import flat_entries
from composer_variants import variant_names
from driver_scoring import GENRES_DIR
from planner.peer_rhythm_source import profiled_metres
from subject_generator.subject_import_tune import tune_sources


def _eligible_metres(
    brief: dict, resolved: ResolvedBrief, preferred: str | None,
) -> tuple[dict[str, tuple[ResolvedBrief, SubjectOption | None]], str]:
    eligible: dict[str, tuple[ResolvedBrief, SubjectOption | None]] = {}
    warning = ""
    current = tuple(resolved.metre)
    candidates = {current} if brief.get("tune") else profiled_metres() | {current}
    if get_model(resolved.composition_model).variable_bar_metre and preferred:
        match = re.fullmatch(r"([1-9][0-9]{0,2})/([1-9][0-9]?)", preferred)
        if match:
            candidates = candidates | {(int(match[1]), int(match[2]))}
    if model := reference_model(resolved):
        candidates = set(rules(model).metres)
    if draws_library_subject(resolved):
        frame_metres = {row["frame"].partition("_")[0] for row in flat_entries()}
        candidates = {metre for metre in candidates if f"{metre[0]}-{metre[1]}" in frame_metres} | {current}
    for metre in sorted(candidates):
        candidate = {**brief, "metre": list(metre)}
        try:  # lawcheck: L001 the same resolver and subject source preflight both menu choices and Compose
            point = _resolve(candidate)
            assert point.metre == metre, "This form fixes a different time signature."
            option = automatic_subject(candidate, point, resolve=_resolve)
        except (AssertionError, ValueError) as error:
            if metre == current:
                warning = str(error)
            continue
        eligible[f"{metre[0]}/{metre[1]}"] = point, option
    return eligible, warning


def _assembly_preview(brief: dict, preset: dict) -> dict:
    plan = load_suite_plan(preset["occasion"], seed=brief["seed"])
    first = _resolve({"genre": plan.movements[0].genre, "seed": brief["seed"]})
    default_key = suite_home_key(preset["occasion"])
    key = brief.get("home_key", default_key)
    if key == "auto":
        key = default_key
    return {
        "form": "assembly", "title": preset["title"], "variants": ["standard"],
        "key": key.removesuffix("m"), "keys": sorted(KEY_PC), "mode": "minor" if key.endswith("m") else "major",
        "modes": ["major", "minor"], "metre": "", "metres": [], "affekts": {}, "intricacy_choices": [],
        "ornament": first.ornamentation, "consort": plan.consort, "consorts": [plan.consort],
        "consort_layout": plan.consort_layout, "voice_count": first.voice_count, "voice_counts": [first.voice_count],
        "instruments": preview_instruments(consort=plan.consort, voice_count=first.voice_count, layout=plan.consort_layout),
        "warning": "",
    }


def preview_controls(data: dict) -> dict:
    brief = resolve_input(data)
    preset = read_yaml(GENRES_DIR / f"{musical_preset_name(brief['genre'])}.yaml")
    if preset.get("form") == "assembly":
        return _assembly_preview(brief, preset)
    brief, resolved, binding_warning = preview_binding(brief, resolve=_resolve)
    preset = read_yaml(GENRES_DIR / f"{resolved.genre}.yaml")
    counts = preset.get("voice_counts", [resolved.voice_count])
    scoring_by_count = {count: consort_options(brief, count, resolve=_resolve) for count in counts}
    consorts = scoring_by_count[resolved.voice_count]
    selected_consort = resolved.consort
    model = get_model(resolved.composition_model)
    required_mode = model.required_home_mode
    return {
        "variants": variant_names(brief["genre"], GENRES_DIR),
        "variant": data.get("variant") or "standard",
        "selected_variant": brief.get("variant", "standard"),
        "affekt": resolved.affect,
        "affekts": affect_options(),
        "key": resolved.home_key.removesuffix("m"),
        "keys": [resolved.home_key.removesuffix("m")] if preset.get("fixed_home_key") else notation_keys(resolved.mode),
        "keys_by_mode": {mode: notation_keys(mode) for mode in ("major", "minor")} if not preset.get("fixed_home_key") else {},
        "variable_bar_metre": model.variable_bar_metre,
        "modes": (["minor" if resolved.home_key.endswith("m") else "major"] if preset.get("fixed_home_key")
                  else [required_mode] if required_mode else ["major", "minor"]),
        "mode": "minor" if resolved.home_key.endswith("m") else "major",
        "title": resolved.title or public_genre_name(resolved.genre).replace("_", " ").title(),
        "intricacy": resolved.intricacy,
        "intricacy_choices": intricacy_choices(invertible=resolved.invertible),
        "tempo": resolved.playback_tempo_bpm or resolved.tempo_bpm,
        "metre": "/".join(map(str, resolved.metre)),
        "ornament": resolved.ornamentation,
        "consort": selected_consort,
        "consorts": sorted({name for options in scoring_by_count.values() for name in options}),
        "consort_voice_counts": {name: [count for count, options in scoring_by_count.items() if name in options]
                                 for options in scoring_by_count.values() for name in options},
        "consort_layouts": consorts,
        "consort_layout": resolved.consort_layout,
        "voice_count": resolved.voice_count,
        "voice_counts": [count for count in counts if selected_consort in scoring_by_count[count]] or [resolved.voice_count],
        "form": resolved.composition_model,
        "subject_reference_model": reference_model(resolved),
        "tunes": tune_sources() if resolved.composition_model == "cantus_variation" else (),
        "instruments": preview_instruments(consort=resolved.consort, voice_count=resolved.voice_count, layout=resolved.consort_layout),
        "warning": binding_warning,
        "consort_reset": bool(binding_warning) and "consort" not in brief,
    }


def preview_subject(data: dict) -> dict:
    """Resolve the tune, metre and eligible library subject without rebuilding the scoring menus."""
    brief = resolve_input(data)
    preset = read_yaml(GENRES_DIR / f"{musical_preset_name(brief['genre'])}.yaml")
    if preset.get("form") == "assembly":
        return _assembly_preview(brief, preset)
    brief, resolved, binding_warning = preview_binding(brief, resolve=_resolve)
    default_metre = "/".join(map(str, resolved.metre))
    preferred = data.get("preferred_metre")
    assert preferred is None or isinstance(preferred, str), "Expected a time signature as text."
    eligible, warning = _eligible_metres(brief, resolved, preferred)
    metre = next((choice for choice in (preferred, default_metre) if choice in eligible),
                 next(iter(eligible), default_metre))
    point, option = eligible.get(metre, (resolved, None))
    key = point.home_key if option is None else option.home_key
    return {
        "key": key.removesuffix("m"),
        "mode": "minor" if key.endswith("m") else "major",
        "tempo": point.playback_tempo_bpm or point.tempo_bpm,
        "metre": metre,
        "metres": list(eligible),
        "subject": None if option is None else option.subject,
        "subject_choice": None if option is None else {
            "frame": subject_frame(replace(point, subject_length_bars=option.bars)),
            "stem": option.subject},
        "warning": binding_warning or (warning if not eligible else ""),
    }


PREVIEW_ROUTES = {"/choose-brief": choose_brief, "/load-brief": load_brief, "/preview": preview, "/preview-controls": preview_controls, "/preview-subject": preview_subject}
