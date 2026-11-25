"""Select a genre's named presets before resolving its Form and scoring."""

from pathlib import Path

from common.yaml_cache import read_yaml

from brief.brief_genre_names import musical_preset_name
from brief.brief_voice_count import voice_count_of


_STANDARD = "standard"


def read_genre(*, preset: str, genres_dir: Path, required: bool = True) -> dict:
    assert preset and "/" not in preset and "\\" not in preset and preset not in (".", ".."), (
        f"genre {preset!r} must be a bare preset name")
    path = genres_dir / f"{musical_preset_name(preset)}.yaml"
    if not required and not path.exists():
        return {}
    data = read_yaml(path)
    assert isinstance(data, dict), f"{path} must be a YAML mapping"
    return data


def genre_settings(data: dict) -> dict:
    """Project the keys read by Form and scoring resolvers."""
    return {key: value for key, value in data.items() if key != "variants"}


def genre_variants(*, preset: str, data: dict) -> dict[str, str]:
    """Read the genre's named variants. Every genre has a standard preset."""
    variants = data.get("variants", {_STANDARD: {"preset": preset}})
    assert isinstance(variants, dict) and _STANDARD in variants, (
        f"{preset}.yaml variants must be a mapping with a standard entry")
    result: dict[str, str] = {}
    for name, settings in variants.items():
        assert isinstance(name, str) and name.isidentifier(), (
            f"{preset}.yaml has an invalid variant name {name!r}")
        assert isinstance(settings, dict) and set(settings) in ({"preset"}, {"settings"}), (
            f"{preset}.yaml variant {name!r} must declare either a preset reference or inline settings")
        target = settings.get("preset", preset)
        assert isinstance(target, str) and target, (
            f"{preset}.yaml variant {name!r} must name a settings preset")
        assert "settings" not in settings or (name != _STANDARD and isinstance(settings["settings"], dict)
                                              and settings["settings"]), (
            f"{preset}.yaml variant {name!r} must declare non-empty inline settings for a named variant")
        result[name] = target
    assert result[_STANDARD] == preset, f"{preset}.yaml standard variant must use its own settings"
    return result


def select_genre_variant(
    *, preset: str, data: dict, requested: object, genres_dir: Path,
) -> tuple[str, dict, str | None]:
    variants = genre_variants(preset=preset, data=data)
    name = _STANDARD if requested is None else requested
    assert isinstance(name, str) and name in variants, (
        f"unknown variant {name!r} for genre {preset!r}; choose from {', '.join(variants)}")
    target = variants[name]
    inline = data.get("variants", {}).get(name, {}).get("settings")
    if inline is not None:
        assert "occasion" not in inline, f"{preset}.yaml variant {name!r} inherits the genre occasion"
        return preset, {"occasion": data["occasion"], "idiom": data.get("idiom"), **inline}, name
    if target == preset:
        return preset, genre_settings(data), None
    selected = read_genre(preset=target, genres_dir=genres_dir)
    assert selected.get("occasion") == data.get("occasion"), (
        f"{preset}.yaml variant {name!r} uses {target!r} from a different occasion")
    return target, genre_settings(selected), None


def describe_genre_variants(*, preset: str, genres_dir: Path) -> list[str]:
    data = read_genre(preset=preset, genres_dir=genres_dir)
    rows: list[str] = []
    for name in genre_variants(preset=preset, data=data):
        _, settings, _variant = select_genre_variant(preset=preset, data=data, requested=name, genres_dir=genres_dir)
        count = voice_count_of(merged=settings)
        parts = "parts depend on consort" if count is None else f"{count} parts"
        consort = settings.get("consort") or "no default consort"
        rows.append(f"{name}: {parts}, {consort}" + (" (default variant)" if name == _STANDARD else ""))
    return rows
