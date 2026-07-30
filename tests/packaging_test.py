"""pyproject.toml is the SINGLE declaration of the import root -- keep it complete.

setuptools' package finder discovers directories with an `__init__.py`. It does not
discover loose top-level modules, so `src/driver.py` and its siblings have to be listed
by hand as `py-modules`. Nothing fails visibly when that list goes stale: the editable
install puts all of src/ on the path regardless, so the omission only surfaces as a
quietly incomplete real build. This asserts the list matches the tree instead.

The falsifying case is the realistic one: add a module at the top of src/ and forget the
declaration, and `check_py_modules_lists_every_loose_src_module` fails naming it.
"""
from __future__ import annotations

import tomllib
from pathlib import Path

_REPO: Path = Path(__file__).resolve().parent.parent
_SRC: Path = _REPO / "src"
_PYPROJECT: Path = _REPO / "pyproject.toml"


def _config() -> dict:
    """The parsed pyproject.toml."""
    return tomllib.loads(_PYPROJECT.read_text(encoding="utf-8"))


def check_py_modules_lists_every_loose_src_module() -> None:
    declared: set[str] = set(_config()["tool"]["setuptools"]["py-modules"])
    actual: set[str] = {path.stem for path in _SRC.glob("*.py")}
    assert declared == actual, (
        f"pyproject.toml py-modules is out of step with src/. "
        f"Missing from pyproject: {sorted(actual - declared)}. "
        f"Listed but absent from src/: {sorted(declared - actual)}."
    )


def check_package_dir_maps_the_src_root() -> None:
    """package-dir must be exactly {"": "src"}. Any other shape makes setuptools pick a
    non-static editable strategy -- a generated file map that goes stale when files are
    added, instead of a plain .pth pointing at src/."""
    assert _config()["tool"]["setuptools"]["package-dir"] == {"": "src"}, (
        'package-dir must be {"": "src"} so the editable install stays a static .pth')


def check_dependencies_are_declared_in_exactly_one_place() -> None:
    """requirements.txt was the old declaration and is now pyproject's `dependencies`.
    Two lists of pinned versions drift; there must be only one."""
    assert not (_REPO / "requirements.txt").exists(), (
        "requirements.txt is back beside pyproject.toml's [project].dependencies; "
        "two dependency lists drift apart -- keep the pyproject one only")
