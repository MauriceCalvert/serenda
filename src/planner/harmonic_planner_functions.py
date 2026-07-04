"""Harmonic function table (data/harmony/functions.yaml) loader.

The mode -> root-degree -> (numeral, function) table that the resolve pass
(harmonic_planner_resolve) reads to name each slot's chord. Hoisted out of
harmonic_planner (M008) as a cohesive sibling; the cache and validation live
with the loader they serve.
"""

import logging
from pathlib import Path

import yaml

from common.constants import _ROOT, HARMONIC_FUNCTIONS

_logger: logging.Logger = logging.getLogger(__name__)

_FUNCTIONS_PATH: Path = _ROOT / "data" / "harmony" / "functions.yaml"
_FUNCTION_TABLE_CACHE: dict[str, dict[int, tuple[str, str]]] | None = None


def _load_function_table() -> dict[str, dict[int, tuple[str, str]]]:
    """mode -> root degree -> (numeral, function), validated."""
    global _FUNCTION_TABLE_CACHE
    if _FUNCTION_TABLE_CACHE is not None:
        return _FUNCTION_TABLE_CACHE
    assert _FUNCTIONS_PATH.exists(), (
        f"Harmonic function table not found: {_FUNCTIONS_PATH}"
    )
    with _FUNCTIONS_PATH.open(encoding="ascii") as fh:
        raw: dict = yaml.safe_load(fh)
    table: dict[str, dict[int, tuple[str, str]]] = {}
    for mode in ("major", "minor"):
        assert mode in raw, f"functions.yaml missing mode {mode!r}"
        table[mode] = {}
        for degree in range(1, 8):
            assert degree in raw[mode], (
                f"functions.yaml {mode}: missing degree {degree}"
            )
            entry: dict = raw[mode][degree]
            numeral: str = str(entry["numeral"])
            function: str = str(entry["function"])
            assert function in HARMONIC_FUNCTIONS, (
                f"functions.yaml {mode} degree {degree}: function "
                f"{function!r} not in {sorted(HARMONIC_FUNCTIONS)}"
            )
            table[mode][degree] = (numeral, function)
    _FUNCTION_TABLE_CACHE = table
    return table
