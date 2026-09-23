"""The close's LINE-SOURCE rows (prelude_voices.md S4.9 "Close line-source rows"; S10 C15, C16).

A retrieved Bach final is drawn by one of two walks, chosen by the close's line count: the LANDING FRAME
(the two landing voices of any appropriate final) or the ACTUATOR VOICES (the per-actuator voices of a final
with at least N, reduced by register). Which count takes which row, and the two flags a consumer reads --
the seat convention and the body-floor walk -- are DATA (`data/cadences/line_sources.yaml`), gated here: the
file must name exactly the rows `common.constants.CLOSE_ROWS` knows, give a row only the line counts its walk
can yield (`common.domain_cadence.row_yields`), and repeat no key. The walk bound to each row is
`cadence_line_walks`'s; this module imports none of them, so the seat (`cadence_retrieval.seatable_in`) can
read a final's row by id (`row_source`) without an import cycle. `line_source(voice_count)` serves the draw,
`final_coverage.final_drawable` and the finals census; `row_source(row)` whatever holds a drawn final
(`RetrievedFinal.line_source`, S1.0 C16): the seat, the floor walk and the render.
"""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from common.artefact_gates import exact_keys, unique_yaml
from common.constants import (CADENCE_LINE_SOURCES_PATH, CLOSE_MIN_LINES, CLOSE_ROWS, CLOSE_SEAT_PER_LINE,
                              CLOSE_SEAT_SHARED)
from common.domain_cadence import row_yields

_SEATS: frozenset[str] = frozenset({CLOSE_SEAT_SHARED, CLOSE_SEAT_PER_LINE})


@dataclass(frozen=True)
class LineSource:
    row: str             # CLOSE_ROWS
    seat: str            # CLOSE_SEAT_SHARED | CLOSE_SEAT_PER_LINE
    floor_walk: bool     # re-walked above the register plan's body floor (#0417)


def parse_line_sources(*, raw: object, source: str) -> dict[int, LineSource]:
    """The gated rows, keyed by line count."""
    top = exact_keys(raw=raw, keys=frozenset({"rows", "by_line_count"}), source=source)
    rows_raw = exact_keys(raw=top["rows"], keys=frozenset(CLOSE_ROWS), source=f"{source} rows (the known close rows)")
    rows = {row: _row(row=row, raw=value, source=f"{source} rows.{row}") for row, value in rows_raw.items()}
    counts = top["by_line_count"]
    assert isinstance(counts, dict) and all(isinstance(n, int) and not isinstance(n, bool) for n in counts), (
        f"{source} by_line_count: expected a mapping of integer line counts, got {counts!r}")
    assert counts and sorted(counts) == list(range(CLOSE_MIN_LINES, CLOSE_MIN_LINES + len(counts))), (
        f"{source} by_line_count: the counts must run from {CLOSE_MIN_LINES} without a gap, got {sorted(counts)}")
    assert all(isinstance(row, str) and row in rows for row in counts.values()), (
        f"{source} by_line_count names row(s) {[r for r in counts.values() if not isinstance(r, str) or r not in rows]} "
        f"not in rows {sorted(rows)}")
    assert all(row_yields(row=row, lines=n) for n, row in counts.items()), (
        f"{source} by_line_count gives a row a line count its walk cannot yield "
        f"{[(n, row) for n, row in counts.items() if not row_yields(row=row, lines=n)]}: the landing frame is two "
        f"lines, the actuator voices three or more")
    assert set(counts.values()) == set(rows), (
        f"{source} by_line_count reaches no line count for row(s) {sorted(set(rows) - set(counts.values()))}: a "
        f"row no close can be drawn by is dead data -- map it or drop it")
    return {n: rows[row] for n, row in counts.items()}


def _row(*, row: str, raw: object, source: str) -> LineSource:
    fields = exact_keys(raw=raw, keys=frozenset({"seat", "floor_walk"}), source=source)
    assert fields["seat"] in _SEATS, f"{source}: seat {fields['seat']!r} is not one of {sorted(_SEATS)}"
    assert isinstance(fields["floor_walk"], bool), f"{source}: floor_walk must be true or false, got {fields['floor_walk']!r}"
    return LineSource(row=row, seat=fields["seat"], floor_walk=fields["floor_walk"])


@lru_cache(maxsize=1)
def _rows(path: Path = CADENCE_LINE_SOURCES_PATH) -> dict[int, LineSource]:
    return parse_line_sources(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=str(path)),
                              source=str(path))


def line_counts() -> tuple[int, ...]:
    """Every close line count a row is given for, ascending."""
    return tuple(sorted(_rows()))


def line_source(*, voice_count: int) -> LineSource:
    """The row a close of *voice_count* lines is drawn by."""
    rows = _rows()
    assert voice_count in rows, (
        f"no close line-source row for {voice_count} lines: {CADENCE_LINE_SOURCES_PATH.name} maps {sorted(rows)} -- "
        f"a {voice_count}-line close has no walk; add its row (and the walk it names) before a genre asks for it")
    return rows[voice_count]


def row_source(*, row: str) -> LineSource:
    """The row a drawn final is tagged with (`RetrievedFinal.line_source`), by id."""
    rows = {source.row: source for source in _rows().values()}
    assert row in rows, f"no close line-source row {row!r} in {CADENCE_LINE_SOURCES_PATH.name}: rows {sorted(rows)}"
    return rows[row]
