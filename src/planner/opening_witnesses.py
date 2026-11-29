"""Loader for the free opening's witness rows (docs/Tier3_Design/toccata.md S6c.2 layer 1, S6d.2): the free-line
passages, the hand-overs into the next section and the Adagio openings, mined into a `data/mined/<slice>/` file by
`tools/research/mine_toccata_openings.py`.

A sectional genre names the SLICE its sections draw from with `plan_models:` (e.g. `manualiter_toccata`), and the
Form reads the slice's witness file under `data/mined/` (`manualiter_toccata/t1.yaml`), so the measurements travel with
the genre that reads them (`opening_witnesses_path` validates the path).

Every row carries the METRE it was read in: a per-bar rate is a fact of its bar, so a draw takes only the rows of
the piece's own metre (`planner.opening_draw`; toccata.md S6d.2, the critique's F1: 915 is in 3/2, 914 in 3/4).

Absolutely defensive (CLAUDE.md): every level is validated by exact key-set equality and every value by type and
range, so a malformed artefact throws naming the file, the row and the key.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from axis_draw.axis_artefact import CorpusStampFields, parse_corpus_stamp
from common.artefact_gates import exact_keys, unique_yaml
from common.constants import MINED_DIR
from common.domain_sweep import LANDINGS
from planner.opening_witness_rows import (
    AdagioRow, FreeLineRow, HandoverRow, adagio_row, free_line_row, handover_row,
)

_SCHEMA: str = "witnesses"
_TOP_KEYS: frozenset[str] = frozenset({"corpus_stamp", "schema", "slice", "tool", "free_line", "handover",
                                       "adagio_opening"})
_REFUSED_COMPONENTS: frozenset[str] = frozenset({"", ".", ".."})


@dataclass(frozen=True)
class OpeningWitnesses:
    corpus: CorpusStampFields
    slice_name: str
    free_line: tuple[FreeLineRow, ...]
    handover: tuple[HandoverRow, ...]           # drawable rows only: bass or top landings
    adagio_opening: tuple[AdagioRow, ...]


def opening_witnesses_path(*, named: object, source: str) -> Path:
    """The mined artefact *named* (a forward-slashed path under `data/mined/`), validated."""
    assert isinstance(named, str) and "\\" not in named, (
        f"{source}: opening_witnesses must be a forward-slashed path under data/mined/, got {named!r}")
    parts: list[str] = named.split("/")
    assert not set(parts) & _REFUSED_COMPONENTS, (
        f"{source}: opening_witnesses {named!r} holds an empty, '.' or '..' component; name a file under "
        f"data/mined/ by its folder and file name (e.g. toccata/t1.yaml)")
    path: Path = MINED_DIR.joinpath(*parts)
    assert path.is_file(), f"{source}: opening_witnesses names {path}, which does not exist; run its miner"
    return path


def _rows(raw: object, *, parse, source: str) -> tuple:
    assert isinstance(raw, list) and raw, f"{source}: must be a non-empty list of rows"
    return tuple(parse(r, source=f"{source}[{i}]") for i, r in enumerate(raw))


def load_opening_witnesses(path: Path) -> OpeningWitnesses:
    """The witness rows of *path*, validated; refused naming the file, the row and the key."""
    source: str = str(path)
    raw = exact_keys(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=source), keys=_TOP_KEYS,
                     source=source)
    assert raw["schema"] == _SCHEMA, f"{source}: schema {raw['schema']!r} is not {_SCHEMA!r}"
    hands = tuple(h for h in _rows(raw["handover"], parse=handover_row, source=f"{source}: handover")
                  if h.into in LANDINGS)
    assert hands, f"{source}: no hand-over lands in the bass or the top, so no landing can be drawn"
    return OpeningWitnesses(
        corpus=parse_corpus_stamp(raw=raw["corpus_stamp"], source=f"{source}: corpus_stamp"),
        slice_name=str(raw["slice"]),
        free_line=_rows(raw["free_line"], parse=free_line_row, source=f"{source}: free_line"),
        handover=hands,
        adagio_opening=_rows(raw["adagio_opening"], parse=adagio_row, source=f"{source}: adagio_opening"))
