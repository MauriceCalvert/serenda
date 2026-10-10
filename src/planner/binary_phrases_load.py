"""Load the PHRASE PLAN table (`data/mined/<slice>/binary_phrases.yaml`, `tools/mine_binary_phrases.py`).

Where a binary movement closes inside each half (scarlatti_phrase_design.md S2.1, P1): the sample of bars between
successive cadences, and per third of the half the interior closes by type -- HC, PAC, IAC, DC
(`analysis.phrase_cadences.phrase_table`). Absolutely defensive: external data, every level checked by exact key set,
the gaps non-negative integers in ascending order, every third holding at least one close.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from axis_draw.axis_artefact import parse_corpus_stamp
from common.artefact_gates import count, exact_keys, unique_yaml
from common.constants import MINED_DIR

BINARY_PHRASES_FILE: str = "binary_phrases.yaml"
THIRDS: tuple[str, ...] = ("first", "middle", "last")
# The interior close types, in the table's order (analysis.phrase_cadences.INTERIOR_TYPES, the miner's).
INTERIOR_TYPES: tuple[str, ...] = ("HC", "PAC", "IAC", "DC")


@dataclass(frozen=True)
class PhraseTable:
    gaps: tuple[int, ...]
    # third -> (type, count) in INTERIOR_TYPES order
    interior: Mapping[str, tuple[tuple[str, int], ...]]


def _share(*, raw: object, source: str) -> tuple[tuple[str, int], ...]:
    fields: dict = exact_keys(raw=raw, keys=frozenset(INTERIOR_TYPES), source=source)
    share = tuple((k, count(raw=fields[k], source=f"{source}.{k}")) for k in INTERIOR_TYPES)
    assert sum(n for _k, n in share) >= 1, f"{source}: no interior close measured in this third; re-mine the table"
    return share


def parse_binary_phrases(*, raw: object, source: str) -> PhraseTable:
    """The table validated; refuses anything off-schema with a message naming the field."""
    fields: dict = exact_keys(raw=raw, keys=frozenset({"corpus_stamp", "population", "gaps", "interior"}),
                              source=source)
    parse_corpus_stamp(raw=fields["corpus_stamp"], source=f"{source}.corpus_stamp")
    count(raw=fields["population"], source=f"{source}.population")
    raw_gaps: object = fields["gaps"]
    assert isinstance(raw_gaps, list) and raw_gaps, f"{source}.gaps: expected a non-empty list of bar counts"
    gaps: tuple[int, ...] = tuple(count(raw=g, source=f"{source}.gaps[{i}]") for i, g in enumerate(raw_gaps))
    assert list(gaps) == sorted(gaps), f"{source}.gaps: must ascend; re-run tools/mine_binary_phrases.py"
    interior: dict = exact_keys(raw=fields["interior"], keys=frozenset(THIRDS), source=f"{source}.interior")
    return PhraseTable(gaps=gaps, interior={t: _share(raw=interior[t], source=f"{source}.interior.{t}")
                                            for t in THIRDS})


def load_binary_phrases(*, slice_name: str) -> PhraseTable:
    """Load and validate data/mined/<slice_name>/binary_phrases.yaml."""
    assert slice_name and not any(c in slice_name for c in "/\\") and slice_name not in (".", ".."), (
        f"the binary phrases table must name one slice folder under data/mined, got {slice_name!r}; fix the genre file")
    path = MINED_DIR / slice_name / BINARY_PHRASES_FILE
    assert path.exists(), (
        f"no binary phrases table at {path}; mine it: .venv\\Scripts\\python.exe tools\\mine_binary_phrases.py "
        f"--db <main checkout>\\corpus\\scarlatti.db")
    return parse_binary_phrases(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=str(path)), source=str(path))
