"""Inferred (pitch name, mode) <-> diatonic Key helpers. No DB.

Relocated out of corpus_io (which keeps the DB open for the sample-generation
special case) so the analysis path is DB-free.
"""
from typing import Optional

from vendor.barok.diatonic.core.key import Key, Mode

from common.constants import PITCH_CLASS_NAMES
from corpus.pipeline.constants import PITCH_CLASS_BY_NAME


def build_key(name: Optional[str], mode_str: Optional[str]) -> Optional[Key]:
    """Build a Key from an inferred (pitch name, mode) pair, or None if absent."""
    if name is None or mode_str is None:
        return None
    assert name in PITCH_CLASS_BY_NAME, (
        f"unknown inferpitch '{name}' -- extend PITCH_CLASS_BY_NAME in constants.py"
    )
    assert mode_str in ("major", "minor"), f"unexpected infermode '{mode_str}'"
    mode = Mode.MAJOR if mode_str == "major" else Mode.MINOR
    return Key(PITCH_CLASS_BY_NAME[name], mode)


def mode_name(key: Key) -> str:
    """'major' / 'minor' for a Key's mode."""
    return "major" if key.mode == Mode.MAJOR else "minor"


def tonic_name(key: Key) -> str:
    """Sharp-spelled tonic note name, e.g. 'F'."""
    return PITCH_CLASS_NAMES[key.tonic]
