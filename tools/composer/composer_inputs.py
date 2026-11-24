"""Resolve composer form choices and register operator-supplied MIDI subjects."""

from dataclasses import replace
from pathlib import Path

import yaml

from brief.brief_resolver import resolve
from brief.brief_genre_variants import genre_variants
from brief.brief_intricacy import intricacy_choices
from composer_affekts import affect_options
from composer_options import consort_options, preview_binding, resolve_binding
from composer_variants import seeded_variant, variant_names
from common.constants import KEY_PC
from brief.brief_prize_frames import PrizeOption, draws_prizes, prize_options
from composer_subject_actions import subject_pin, subject_request
from composer_subject_import import subject_frame
from common.domain_brief import ResolvedBrief
from common.formation_binding import load_default_binding
from mix.consort import load_consort
from driver_scoring import AFFECTS_DIR, GENRES_DIR
from planner.peer_rhythm_source import profiled_metres
from composer_tune_frame import tune_frame
from subject_generator.subject_import_tune import tune_sources

ROOT = Path(__file__).resolve().parents[2]
BRIEF_KEYS = {"genre", "variant", "affect", "consort", "seed", "home_key", "title", "intricacy",
              "metre", "ornamentation", "playback_tempo_bpm", "duration_seconds", "voice_count", "consort_layout", "tune", "subject_length_bars"}


def read_yaml(path: Path) -> dict:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(value, dict), f"{path} must contain a YAML mapping."
    return value


def genres() -> list[str]:
    presets = {path.stem: read_yaml(path) for path in GENRES_DIR.glob("*.yaml")}
    backing = {target for name, data in presets.items()
               for target in genre_variants(preset=name, data=data).values() if target != name}
    return sorted(name for name, data in presets.items() if name not in backing and not data.get("disabled"))


def resolve_input(data: dict) -> dict:
    brief = {key: value for key, value in data.items() if key in BRIEF_KEYS and value not in (None, "")}
    assert brief.get("genre") in genres(), "Choose an enabled genre."
    affect = brief.get("affect")
    assert affect is None or isinstance(affect, str) and affect in affect_options(), "Choose an available Affekt."
    seed = brief.get("seed")
    assert type(seed) is int and 1000 <= seed <= 9999, "Seed must be between 1000 and 9999."
    if brief.get("variant") == "auto":
        brief["variant"] = seeded_variant(genre=brief["genre"], genres_dir=GENRES_DIR, seed=seed)
    key = brief.get("home_key")
    assert key is None or isinstance(key, str) and (key == "auto" or key.removesuffix("m") in KEY_PC), "Choose a valid key."
    if (name := brief.get("tune")) is not None:
        stated = brief.get("metre")
        frame = tune_frame(name, tuple(stated or _resolve(brief).metre))
        assert stated is None or tuple(stated) == tuple(frame["metre"]), (
            f"This tune uses {'/'.join(map(str, frame['metre']))}. Choose that time signature."
        )
        if key not in (None, "auto"):
            frame["home_key"] = key
        brief.update(frame)
    return brief


def _resolve(brief: dict) -> ResolvedBrief:
    return resolve(GENRES_DIR, AFFECTS_DIR, brief)


def _automatic_prize(brief: dict, resolved: ResolvedBrief) -> PrizeOption | None:
    option = next(prize_options(brief=brief, resolved=resolved), None)
    assert option is not None or not draws_prizes(resolved), (
        "No eligible subject prize. Change the key, metre or subject length, or choose a custom subject."
    )
    return option


def _eligible_metres(brief: dict, resolved: ResolvedBrief) -> list[str]:
    eligible = set()
    current = {tuple(resolved.metre)}
    candidates = current if brief.get("tune") else profiled_metres() | current
    for metre in candidates:
        candidate = {**brief, "metre": list(metre)}
        try:  # lawcheck: L001 the same resolver and subject source preflight both menu choices and Compose
            option = _resolve(candidate)
            _automatic_prize(candidate, option)
        except (AssertionError, ValueError):
            continue
        eligible.add(metre)
    return [f"{n}/{d}" for n, d in sorted(eligible)]


def preview_instruments(*, consort: str | None, voice_count: int, layout: str | None = None) -> tuple[str, ...]:
    if consort is None:
        return load_default_binding(voice_count=voice_count).instruments
    _, consort_mix = load_consort(consort, voice_count=voice_count, layout=layout)
    return tuple(mix.name for mix in consort_mix.mixes)


def preview(data: dict) -> dict:
    brief = resolve_input(data)
    brief, resolved, binding_warning = preview_binding(brief, resolve=_resolve)
    preset = read_yaml(GENRES_DIR / f"{resolved.genre}.yaml")
    counts = preset.get("voice_counts", [resolved.voice_count])
    scoring_by_count = {count: consort_options(brief, count, resolve=_resolve) for count in counts}
    consorts = scoring_by_count[resolved.voice_count]
    selected_consort = resolved.consort
    try:  # lawcheck: L001 show the resolver's prize refusal while keeping the controls editable
        option = _automatic_prize(brief, resolved)
        subject, warning = (option.subject if option else None), ""
    except AssertionError as error:
        option, subject, warning = None, None, str(error)
    return {
        "variants": variant_names(brief["genre"], GENRES_DIR),
        "variant": data.get("variant") or "standard",
        "selected_variant": brief.get("variant", "standard"),
        "affekt": resolved.affect,
        "affekts": affect_options(),
        "key": (option.home_key if option else resolved.home_key).removesuffix("m"),
        "keys": sorted(KEY_PC),
        "mode": "minor" if resolved.home_key.endswith("m") else "major",
        "title": resolved.title or resolved.genre.replace("_", " ").title(),
        "intricacy": resolved.intricacy,
        "intricacy_choices": intricacy_choices(invertible=resolved.invertible),
        "tempo": resolved.playback_tempo_bpm or resolved.tempo_bpm,
        "metre": "/".join(map(str, resolved.metre)),
        "metres": _eligible_metres(brief, resolved),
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
        "tunes": tune_sources() if resolved.composition_model == "cantus_variation" else (),
        "instruments": preview_instruments(consort=resolved.consort, voice_count=resolved.voice_count, layout=resolved.consort_layout),
        "subject": subject,
        "subject_choice": None if option is None else {
            "frame": subject_frame(replace(resolved, subject_length_bars=option.bars)), "stem": option.subject},
        "warning": binding_warning or warning,
        "consort_reset": bool(binding_warning) and "consort" not in brief,
    }


def compose_brief(data: dict, uploads: Path) -> tuple[dict, str]:
    brief = resolve_input(data)
    brief, resolved = resolve_binding(brief, resolve=_resolve)
    assert resolved.composition_model != "cantus_variation" or brief.get("tune"), "Choose the tune to vary."
    title = resolved.title or resolved.genre.replace("_", " ").title()
    pins = subject_pin(data, uploads, resolved)
    if not pins and draws_prizes(resolved):
        _automatic_prize(brief, resolved)
        pins = {"subject_prizes_only": True}
    return {**brief, **pins}, title


def import_subject(data: dict, uploads: Path) -> dict:
    return subject_request(data, uploads, resolve=lambda body: _resolve(resolve_input(body)))
