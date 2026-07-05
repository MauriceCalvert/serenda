"""Disk/cache loaders for prelude recipes (defensive: external data).

Reads ``forms.yaml`` (a sibling of this module in the fortspinnung package),
caches the raw ``forms`` mapping once, and hands each named recipe to
``parse_form`` (forms_parse). A missing file or malformed top level throws at
source with a fix-obvious message rather than degrading silently.
"""

from pathlib import Path

import yaml

from figuration.fortspinnung.forms_parse import parse_form
from figuration.fortspinnung.forms_recipe import PreludeForm

_FORMS_PATH: Path = Path(__file__).resolve().parent / "forms.yaml"
_CACHE: dict[str, dict] = {}


def _forms_data() -> dict:
    if "forms" not in _CACHE:
        assert _FORMS_PATH.exists(), f"fortspinnung forms missing: {_FORMS_PATH}"
        raw = yaml.safe_load(_FORMS_PATH.read_text(encoding="ascii"))
        assert isinstance(raw, dict) and "forms" in raw, (
            f"{_FORMS_PATH}: top level must be a mapping with a 'forms' key"
        )
        forms = raw["forms"]
        assert isinstance(forms, dict) and forms, (
            f"{_FORMS_PATH}: 'forms' must be a non-empty mapping, got {forms!r}"
        )
        _CACHE["forms"] = forms
    return _CACHE["forms"]


def load_form(name: str) -> PreludeForm:
    """The named prelude form from ``forms.yaml`` (defensive: external data)."""
    forms = _forms_data()
    assert name in forms, f"{_FORMS_PATH}: form {name!r} not defined (have {sorted(forms)})"
    return parse_form(name, forms[name])


def form_names() -> tuple[str, ...]:
    """All forms defined in ``forms.yaml``, sorted (for CLI choices)."""
    return tuple(sorted(_forms_data()))
