"""The close's LINE-SOURCE rows (prelude_voices.md S4.9 "Close line-source rows"; S10 C15).

A retrieved Bach final is drawn by one of two walks, chosen by the close's line count: the LANDING FRAME
(`cadence_retrieval.draw_outer_frame` over `outer_frame_finals`: the two landing voices of any appropriate
final) or the ACTUATOR VOICES (`cadence_retrieval_voices.draw_voices` over `voice_finals`: the per-actuator
voices of a final with at least N, reduced by register). Which count takes which row, and the two flags a
consumer reads -- the seat convention and the body-floor walk -- are DATA (`data/cadences/line_sources.yaml`,
gated here); the walk is bound to the row id here, the registry refusing a row it has no walk for and a
walk no row names. So the draw (`draw_retrieved_final`), the resolver's predicate (`final_coverage.
final_drawable`), the floor walk (`planner.cadence_final_draw.refloor_final`) and the finals census read
one row where each held its own `voice_count == 2` branch. Every other difference between the rows is
what the walk and the renderer do (the design's table), not row data.
"""
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

from common.artefact_gates import exact_keys, unique_yaml
from common.constants import CADENCE_LINE_SOURCES_PATH
from common.domain import RetrievedFinal
from cadence.cadence_retrieval import draw_outer_frame, outer_frame_finals
from cadence.cadence_retrieval_voices import draw_voices, voice_finals

ROW_LANDING_FRAME: str = "landing_frame"
ROW_ACTUATOR_VOICES: str = "actuator_voices"
SEAT_SHARED: str = "shared"          # one whole-octave shift moves the gesture as one body
SEAT_PER_LINE: str = "per_line"      # each line seated in its own compass
_SEATS: frozenset[str] = frozenset({SEAT_SHARED, SEAT_PER_LINE})
_MIN_LINES: int = 2                  # a close is at least a bass and a soprano


@dataclass(frozen=True)
class LineSource:
    row: str             # ROW_LANDING_FRAME | ROW_ACTUATOR_VOICES
    seat: str            # SEAT_SHARED | SEAT_PER_LINE
    floor_walk: bool     # re-walked above the register plan's body floor (#0417)


def _frame_draw(*, voice_count: int, **request: object) -> RetrievedFinal:
    return draw_outer_frame(**request)


def _frame_finals(*, voice_count: int, **request: object) -> Iterator[RetrievedFinal]:
    return outer_frame_finals(**request)


def _voice_finals(**request: object) -> Iterator[RetrievedFinal]:
    return voice_finals(**request, require_third=False)   # the full set: final_drawable's own tier


# row id -> (its draw, its finals walk from a seeded index, the line counts the walk can yield): the landing
# frame is the two landing voices, the actuator voices a reduction to three or more.
_WALKS: dict[str, tuple[Callable[..., RetrievedFinal], Callable[..., Iterator[RetrievedFinal]], Callable[[int], bool]]] = {
    ROW_LANDING_FRAME: (_frame_draw, _frame_finals, lambda n: n == _MIN_LINES),
    ROW_ACTUATOR_VOICES: (draw_voices, _voice_finals, lambda n: n > _MIN_LINES),
}


def parse_line_sources(*, raw: object, source: str) -> dict[int, LineSource]:
    """The gated rows, keyed by line count."""
    top = exact_keys(raw=raw, keys=frozenset({"rows", "by_line_count"}), source=source)
    rows_raw = exact_keys(raw=top["rows"], keys=frozenset(_WALKS), source=f"{source} rows (the registry's walks)")
    rows = {row: _row(row=row, raw=value, source=f"{source} rows.{row}") for row, value in rows_raw.items()}
    counts = top["by_line_count"]
    assert isinstance(counts, dict) and all(isinstance(n, int) and not isinstance(n, bool) for n in counts), (
        f"{source} by_line_count: expected a mapping of integer line counts, got {counts!r}")
    assert counts and sorted(counts) == list(range(_MIN_LINES, _MIN_LINES + len(counts))), (
        f"{source} by_line_count: the counts must run from {_MIN_LINES} without a gap, got {sorted(counts)}")
    assert all(isinstance(row, str) and row in rows for row in counts.values()), (
        f"{source} by_line_count names row(s) {[r for r in counts.values() if not isinstance(r, str) or r not in rows]} "
        f"not in rows {sorted(rows)}")
    assert all(_WALKS[row][2](n) for n, row in counts.items()), (
        f"{source} by_line_count gives a row a line count its walk cannot yield "
        f"{[(n, row) for n, row in counts.items() if not _WALKS[row][2](n)]}: the landing frame is two lines, the "
        f"actuator voices three or more")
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


def draw_row_final(*, source: LineSource, mode: str, metre: tuple[int, int], subdivision: Fraction, variant: int,
               voice_count: int, tonic_pc: int, compasses: tuple[tuple[int, int], ...]) -> RetrievedFinal:
    """The row's draw: the first seatable final of its seeded walk."""
    draw = _WALKS[source.row][0]
    return draw(mode=mode, metre=metre, subdivision=subdivision, variant=variant, voice_count=voice_count,
                tonic_pc=tonic_pc, compasses=compasses)


def walk_finals(*, source: LineSource, mode: str, metre: tuple[int, int], subdivision: Fraction, variant: int,
                voice_count: int) -> Iterator[RetrievedFinal]:
    """The row's finals walk from the seeded index (every appropriate, stampable, fit, landing final)."""
    walk = _WALKS[source.row][1]
    return walk(mode=mode, metre=metre, subdivision=subdivision, variant=variant, voice_count=voice_count)
