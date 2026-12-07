"""Resolve composer form choices and register operator-supplied MIDI subjects."""

from pathlib import Path

from common.yaml_cache import read_yaml as read_cached_yaml

from assembly.suite_home_key import suite_home_key
from composer_compatibility import resolve_compatible
from brief.brief_genre_names import musical_preset_name, public_genre_name
from brief.brief_genre_variants import genre_variants
from brief.brief_intricacy import intricacy_choices
from composer_affekts import affect_options
from composer_options import resolve_binding
from composer_variants import seeded_variant
from common.constants import KEY_PC, WEAVE_LINE_COUNT
from composer_automatic_subject import automatic_subject
from composer_subject_actions import subject_pin, subject_request, with_library_subject_length
from common.domain_brief import ResolvedBrief
from common.formation_binding import load_default_binding
from mix.consort import load_consort
from mix.consort_layouts import canonical_consort_name
from driver_scoring import GENRES_DIR
from composer_tune_frame import tune_frame

ROOT = Path(__file__).resolve().parents[2]
BRIEF_KEYS = {"genre", "variant", "affect", "consort", "seed", "home_key", "title", "intricacy",
              "metre", "ornamentation", "playback_tempo_bpm", "duration_seconds", "voice_count", "consort_layout", "tune", "subject_length_bars"}


def read_yaml(path: Path) -> dict:
    value = read_cached_yaml(path)
    assert isinstance(value, dict), f"{path} must contain a YAML mapping."
    return value


def genres() -> list[str]:
    presets = {path.stem: read_yaml(path) for path in GENRES_DIR.glob("*.yaml")}
    backing = {target for name, data in presets.items()
               for target in genre_variants(preset=name, data=data).values() if target != name}
    return sorted(public_genre_name(name) for name, data in presets.items() if name not in backing and not data.get("disabled"))


def resolve_input(data: dict) -> dict:
    brief = {key: value for key, value in data.items() if key in BRIEF_KEYS and value not in (None, "")}
    if isinstance(brief.get("genre"), str):
        brief["genre"] = public_genre_name(brief["genre"])
    if isinstance(brief.get("consort"), str):
        brief["consort"] = canonical_consort_name(brief["consort"])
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


def subject_lines(resolved: ResolvedBrief) -> int:
    """The thematic lines the piece seats from its subject: a three-part imitative piece takes the subject and both
    countersubjects, the organ toccata always draws a committed subject (`manual_pedal.generate_pair`), and every
    other model needs only the subject, so `solo` (the subject alone) is a choice only below `WEAVE_LINE_COUNT`."""
    if resolved.composition_model == "manual_pedal":
        return WEAVE_LINE_COUNT
    return resolved.thematic_voices if resolved.composition_model == "imitative" else 1


def _resolve(brief: dict) -> ResolvedBrief:
    return resolve_compatible(brief)


def preview_instruments(*, consort: str | None, voice_count: int, layout: str | None = None) -> tuple[str, ...]:
    if consort is None:
        return load_default_binding(voice_count=voice_count).instruments
    _, consort_mix = load_consort(consort, voice_count=voice_count, layout=layout)
    return tuple(mix.name for mix in consort_mix.mixes)


def preview(data: dict) -> dict:
    """Full preview for callers that need both the menus and the musical choices."""
    from composer_preview import preview_controls, preview_subject

    controls = preview_controls(data)
    subject = preview_subject(data)
    return {**controls, **subject, "warning": controls["warning"] or subject["warning"]}


def compose_brief(data: dict, uploads: Path) -> tuple[dict, str]:
    brief = resolve_input(with_library_subject_length(data))
    preset = read_yaml(GENRES_DIR / f"{musical_preset_name(brief['genre'])}.yaml")
    if preset.get("form") == "assembly":
        work = {key: brief[key] for key in ("genre", "seed", "home_key", "title", "ornamentation") if key in brief}
        if work.get("home_key") in (None, "auto"):
            work["home_key"] = suite_home_key(preset["occasion"])
        return work, work.get("title", preset["title"])
    brief, resolved = resolve_binding(brief, resolve=_resolve)
    assert resolved.composition_model != "cantus_variation" or brief.get("tune"), "Choose the tune to vary."
    title = resolved.title or resolved.genre.replace("_", " ").title()
    assert resolved.intricacy in intricacy_choices(invertible=resolved.invertible, lines=subject_lines(resolved)), (
        f"Intricacy {resolved.intricacy!r} composes the subject alone, which cannot seat the "
        f"{subject_lines(resolved)} thematic lines of this {resolved.voice_count}-voice {resolved.genre}. "
        f"Choose ordinary or above.")
    pins = subject_pin(data, uploads, resolved)
    if not pins and (choice := automatic_subject(brief, resolved, resolve=_resolve)) is not None:
        # The Auto draw fixes the key and the length the library has a subject for, but never pins the subject: a
        # pinned subject that fails certification is refused outright, while the seed's draw walks to the next
        # certified one (driver_weave._planned_pair).
        pins = {"home_key": choice.home_key, "subject_length_bars": choice.bars}
    return {**brief, **pins}, title


def import_subject(data: dict, uploads: Path) -> dict:
    return subject_request(data, uploads, resolve=lambda body: resolve_binding(
        resolve_input(body), resolve=_resolve)[1])
