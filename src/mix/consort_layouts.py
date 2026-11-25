"""Read canonical consort descriptors and resolve an authored layout."""

from common.constants import CONSORTS_DIR
from common.yaml_cache import read_yaml


class IncompatibleConsortLayout(AssertionError):
    """The requested layout or voice count does not match this consort."""


def canonical_consort_name(name: str) -> str:
    """Resolve the historical consort name used in saved briefs."""
    return "recorders_viol" if name == "florence" else name


def consort_document(name: str) -> dict:
    name = canonical_consort_name(name)
    assert name not in {"", ".", ".."} and not {"/", chr(92)}.intersection(name), (
        f"Choose a canonical consort name, got {name!r}.")
    path = CONSORTS_DIR / f"{name}.yaml"
    assert path.is_file(), f"No consort named {name!r} at {path}. Choose a canonical consort."
    data = read_yaml(path)
    assert isinstance(data, dict), f"{path} must contain a YAML mapping."
    return data


def select_layout(data: dict, *, name: str, voice_count: int | None, layout: str | None) -> tuple[str | None, dict]:
    if "layouts" not in data:
        if layout is not None:
            raise IncompatibleConsortLayout(f"{name} has one fixed layout. Remove consort_layout from the brief.")
        return None, data
    variants = data["layouts"]
    defaults = data.get("default_layouts")
    assert isinstance(variants, dict) and isinstance(defaults, dict) and defaults, (
        f"{name} must define layouts and default_layouts.")
    if layout is None:
        count = data.get("default_voice_count") if voice_count is None else voice_count
        if count not in defaults:
            raise IncompatibleConsortLayout(
                f"{name} needs a voice count from {sorted(defaults)} or an explicit consort_layout.")
        layout = defaults[count]
    if not isinstance(layout, str) or layout not in variants:
        raise IncompatibleConsortLayout(f"{name} has no layout {layout!r}. Choose from {sorted(variants)}.")
    selected = variants[layout]
    assert isinstance(selected, dict) and isinstance(selected.get("voices"), list), (
        f"{name} layout {layout!r} must define its voices.")
    if voice_count not in (None, len(selected["voices"])):
        raise IncompatibleConsortLayout(
            f"{name} layout {layout!r} binds {len(selected['voices'])} voices. Choose a layout for {voice_count}.")
    return layout, selected


def certificate_owner(name: str, layout: str | None) -> str:
    owner = canonical_consort_name(name)
    return f"{owner}--{layout}" if layout else owner


def resolve_layout(name: str, *, voice_count: int | None = None, layout: str | None = None) -> tuple[str | None, dict]:
    return select_layout(consort_document(name), name=name, voice_count=voice_count, layout=layout)
