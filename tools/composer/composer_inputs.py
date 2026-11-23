"""Resolve composer form choices and register operator-supplied MIDI subjects."""

from pathlib import Path

import yaml

from brief.brief_resolver import resolve
from common.constants import KEY_PC
from composer_prize_draw import prize_draw
from composer_subject_import import register_subject, registered_subject, subject_frame
from common.domain_brief import ResolvedBrief
from common.formation_binding import load_default_binding
from mix.consort import load_consort
from mix.consort_layouts import CONSORTS_DIR, consort_document
from driver_scoring import AFFECTS_DIR, GENRES_DIR
from planner.peer_rhythm_source import profiled_metres
from composer_tune_frame import tune_frame
from subject_generator.subject_import_tune import tune_sources

ROOT = Path(__file__).resolve().parents[2]
BRIEF_KEYS = {"genre", "consort", "seed", "home_key", "title", "intricacy",
              "metre", "ornamentation", "playback_tempo_bpm", "duration_seconds", "voice_count", "consort_layout", "tune"}


def read_yaml(path: Path) -> dict:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(value, dict), f"{path} must contain a YAML mapping."
    return value


def genres() -> list[str]:
    return sorted(path.stem for path in GENRES_DIR.glob("*.yaml")
                  if not read_yaml(path).get("disabled"))


def resolve_input(data: dict) -> dict:
    brief = {key: value for key, value in data.items() if key in BRIEF_KEYS and value not in (None, "")}
    assert brief.get("genre") in genres(), "Choose an enabled genre."
    seed = brief.get("seed")
    assert type(seed) is int and 1000 <= seed <= 9999, "Seed must be between 1000 and 9999."
    key = brief.get("home_key")
    assert key is None or isinstance(key, str) and key.removesuffix("m") in KEY_PC, "Choose a valid key."
    if (name := brief.get("tune")) is not None:
        brief.update(tune_frame(name, tuple(brief.get("metre") or _resolve(brief).metre)))
    return brief


def _resolve(brief: dict) -> ResolvedBrief:
    return resolve(GENRES_DIR, AFFECTS_DIR, brief)


def _eligible_metres(brief: dict, resolved: ResolvedBrief) -> list[str]:
    eligible = {tuple(resolved.metre)}
    for metre in profiled_metres() - eligible:
        try:  # lawcheck: L001 the production resolver refuses ineligible metre pins
            _resolve({**brief, "metre": list(metre)})
        except (AssertionError, ValueError):
            continue
        eligible.add(metre)
    return [f"{n}/{d}" for n, d in sorted(eligible)]


def preview_instruments(*, consort: str | None, voice_count: int, layout: str | None = None) -> tuple[str, ...]:
    if consort is None:
        return load_default_binding(voice_count=voice_count).instruments
    _, consort_mix = load_consort(consort, voice_count=voice_count, layout=layout)
    return tuple(mix.name for mix in consort_mix.mixes)


def consort_options(brief: dict, voice_count: int) -> dict[str, list[str]]:
    options: dict[str, list[str]] = {}
    for path in sorted(CONSORTS_DIR.glob("*.yaml")):
        name = path.stem
        data = consort_document(name)
        layouts = data.get("layouts", {"": data})
        for layout, variant in layouts.items():
            if len(variant["voices"]) != voice_count:
                continue
            candidate = {**brief, "consort": name, "consort_layout": layout or None, "voice_count": voice_count}
            try:  # lawcheck: L001 the production resolver is the authority for genre and formation compatibility
                _resolve(candidate)
            except (AssertionError, ValueError):
                continue
            options.setdefault(name, []).append(layout)
    return options


def preview(data: dict) -> dict:
    brief = resolve_input(data)
    resolved = _resolve(brief)
    preset = read_yaml(GENRES_DIR / f"{resolved.genre}.yaml")
    consorts = consort_options(brief, resolved.voice_count)
    try:  # lawcheck: L001 show the resolver's prize refusal while keeping the controls editable
        draw = prize_draw(brief=brief, resolved=resolved, preset=preset)
        subject, warning = (draw[1] if draw else None), ""
    except AssertionError as error:
        subject, warning = None, str(error)
    return {
        "key": resolved.home_key.removesuffix("m"),
        "keys": sorted(KEY_PC),
        "mode": "minor" if resolved.home_key.endswith("m") else "major",
        "title": resolved.title or resolved.genre.replace("_", " ").title(),
        "intricacy": resolved.intricacy,
        "tempo": resolved.playback_tempo_bpm or resolved.tempo_bpm,
        "metre": "/".join(map(str, resolved.metre)),
        "metres": _eligible_metres(brief, resolved),
        "ornament": resolved.ornamentation,
        "consorts": list(consorts),
        "consort_layouts": consorts,
        "consort_layout": resolved.consort_layout,
        "voice_count": resolved.voice_count,
        "voice_counts": preset.get("voice_counts", [resolved.voice_count]),
        "form": resolved.composition_model,
        "tunes": tune_sources() if resolved.composition_model == "cantus_variation" else (),
        "instruments": preview_instruments(consort=resolved.consort, voice_count=resolved.voice_count, layout=resolved.consort_layout),
        "subject": subject,
        "warning": warning,
    }


def compose_brief(data: dict, uploads: Path) -> dict:
    brief = resolve_input(data)
    resolved = _resolve(brief)
    assert resolved.composition_model != "cantus_variation" or brief.get("tune"), "Choose the tune to vary."
    token = data.get("import_token")
    if token:
        imported = registered_subject(token, uploads)
        assert imported["frame"] == subject_frame(resolved) and imported["key"] == resolved.home_key, (
            "Key or subject frame changed. Choose the custom MIDI again.")
        return {**brief, "subject_stem": imported["stem"], "subject_library": "imported",
                "subject_length_bars": resolved.subject_length_bars}
    preset = read_yaml(GENRES_DIR / f"{brief['genre']}.yaml")
    draw = prize_draw(brief=brief, resolved=resolved, preset=preset)
    if draw is None:
        return brief
    return {**brief, "subject_prizes_only": True, "subject_length_bars": draw[0]}


def import_subject(data: dict, uploads: Path) -> dict:
    return register_subject(data, brief=_resolve(resolve_input(data)), uploads=uploads)
