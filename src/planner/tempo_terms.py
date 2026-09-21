"""The tempo WORDS and the speed each one means, read from `data/rhetoric/tempo_terms.yaml` (finding #0065).

Ear-set musical data, so it is a data file, not a code table (operator 2026-09-17: "they really should be
yaml"). Its keys are also the closed set of words an affect, genre or brief may name, so the valid set and
the speeds can no longer drift apart -- they were two hand-synced code copies until then.

The file is external data and is refused, naming the fix, when it is malformed: a missing or unknown key,
a non-positive or non-integer speed, a word out of slowest-to-fastest order (the words mean something
relative to each other), or an alla-breve floor that names no word of the table.
"""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import yaml

from common.constants import TEMPO_TERMS_PATH

_KEYS: frozenset[str] = frozenset({"reference_notes_per_quarter",
                                  "reference_notes_per_compound_beat",
                                  "terms", "alla_breve_floor"})
_FLOOR_KEYS: frozenset[str] = frozenset({"half_bpm", "term"})


@dataclass(frozen=True)
class TempoTerms:
    """The loaded table. `words` runs slowest first, each with its quarter-note bpm at the reference
    density; `alla_breve_term` is the word the alla-breve half-beat floor `alla_breve_half_bpm` was set on."""

    reference_notes_per_quarter: float
    reference_notes_per_compound_beat: float
    words: tuple[tuple[str, int], ...]
    alla_breve_half_bpm: int
    alla_breve_term: str

    def bpm(self, word: str) -> int:
        """The quarter-note bpm *word* means at the reference density."""
        return dict(self.words)[word]


def _positive_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


@lru_cache(maxsize=None)
def load_tempo_terms(path: Path = TEMPO_TERMS_PATH) -> TempoTerms:
    """The tempo-word table at *path*, validated (module docstring)."""
    data: object = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict) and set(data) == _KEYS, (
        f"{path}: expected exactly the keys {sorted(_KEYS)}, got "
        f"{sorted(data) if isinstance(data, dict) else type(data).__name__}")
    reference: object = data["reference_notes_per_quarter"]
    compound_reference: object = data["reference_notes_per_compound_beat"]
    assert isinstance(reference, (int, float)) and not isinstance(reference, bool) and reference > 0, (
        f"{path}: reference_notes_per_quarter must be a positive number, got {reference!r}")
    assert isinstance(compound_reference, (int, float)) and not isinstance(
            compound_reference, bool) and compound_reference > 0, (
        f"{path}: reference_notes_per_compound_beat must be a positive number, got "
        f"{compound_reference!r}")
    terms: object = data["terms"]
    assert isinstance(terms, dict) and terms and all(
        isinstance(word, str) and word and _positive_int(bpm) for word, bpm in terms.items()), (
        f"{path}: terms must map each tempo word to a positive integer bpm, got {terms!r}")
    speeds: list[int] = list(terms.values())
    assert all(slow < fast for slow, fast in zip(speeds, speeds[1:])), (
        f"{path}: terms must run slowest first, each word strictly faster than the one before; got "
        f"{list(terms.items())}")
    floor: object = data["alla_breve_floor"]
    assert isinstance(floor, dict) and set(floor) == _FLOOR_KEYS and _positive_int(floor["half_bpm"]) \
        and floor["term"] in terms, (
        f"{path}: alla_breve_floor must be {{half_bpm: <positive int>, term: <a word of terms>}}, "
        f"got {floor!r}")
    return TempoTerms(
        reference_notes_per_quarter=float(reference),
        reference_notes_per_compound_beat=float(compound_reference),
        words=tuple(terms.items()),
        alla_breve_half_bpm=floor["half_bpm"], alla_breve_term=floor["term"])


def tempo_term_names() -> frozenset[str]:
    """The closed set of tempo words an affect, genre or brief may name: the table's own keys."""
    return frozenset(word for word, _bpm in load_tempo_terms().words)
