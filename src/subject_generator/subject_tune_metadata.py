"""Key and metre declarations for named MIDI tunes."""

from pathlib import Path

from common.yaml_cache import read_yaml
from subject_generator.subject_import_read import declared_key


def _source_metadata(path: Path) -> dict:
    registry = path.parent / "tunes.yaml"
    if not registry.is_file():
        return {}
    data = read_yaml(registry)
    assert isinstance(data, dict), f"{registry} must be a tune metadata mapping."
    item = data.get(path.stem, {})
    assert isinstance(item, dict) and set(item) <= {"key", "metre"}, f"Invalid tune metadata for {path.name}."
    return item


def tune_key(path: Path) -> str | None:
    key = declared_key(path) or _source_metadata(path).get("key")
    assert key is None or isinstance(key, str), f"Invalid source key for {path.name}."
    return key


def tune_metre(path: Path, embedded: tuple[int, int] | None) -> tuple[int, int] | None:
    if embedded is not None:
        return embedded
    metre = _source_metadata(path).get("metre")
    if metre is None:
        return None
    assert isinstance(metre, list) and len(metre) == 2 and all(type(n) is int and n > 0 for n in metre), (
        f"Invalid source metre for {path.name}.")
    return metre[0], metre[1]
