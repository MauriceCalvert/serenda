"""Where a device-schedule piece's invariant cell comes from -- the two sources, dispatched.

Operator ruling 2026-08-04, RESCOPING the 2026-07-13 law: the subject generator is
mandatory for SUBJECT material (the imitative path) only. A PRELUDE cell is a FIGURE --
harmony-master, tiled -- and its canonical source is the slice's own mined cell
vocabulary (`analysis.device.extract_cell_vocab`, promoted per slice as
`data/grammars/device_schedule/<schedule_type>_cells.yaml`): each entry is a source
movement's invariant cell, rhythm + contour, spin-capable by PROVENANCE (the source
demonstrably tiled it). The generator lost that seat because at prelude speed it could
emit only uniform [1/16]*n runs (`_running_patterns_at_speed`) -- ONE rhythm identity for
every seed, which is what "every prelude sounds the same, despite rng" was. Measured on
the re-mined slice (after the #0311 leading-rest fix): 20 drawable cells at 4/4 carrying
FOURTEEN distinct rhythms, against the generator's one.

The source is a per-genre property (`brief.cell_source`), not one global answer, because
the ruling named the PRELUDE path and `device_schedule_model` is shared: `invention_schedule`
runs the same model and its cell is a subject, so it keeps the generator. Repointing both
would implement the ruling's generalisation rather than the ruling.

Kept at DRAW time for both sources (the ruling's own terms): the SEATABILITY gate (the
caller's *seats* callable, #0163) and the INTEREST gate. For the mined pool the interest
gate is `no_repeat` alone -- the enumeration-tuned tonic-cap and characteristic-leap
heuristics are NOT applied, because a mined cell is pre-judged by provenance exactly as
#0027 ruled for curated gestures. A metre gate keeps out a cell whose statement does not
divide the composing bar; tiling would truncate its identity every bar.
"""
from __future__ import annotations

import random
from fractions import Fraction
from pathlib import Path
from typing import Callable

import yaml

from common.domain import GestureCell, ResolvedBrief
from composition_model.device_schedule_geometry import GRAMMARS_DIR
from subject_generator.spun_cell import (
    SubjectCellRequest,
    figure_cell_request,
    generate_subject_cell,
    subject_cell_request,
)
from theory.metre import bar_length

# The two legal `cell_source` values; anything else is a genre-YAML typo, and a typo that
# silently fell through to a default would be the identity defect all over again.
CELL_SOURCE_MINED: str = "mined"
CELL_SOURCE_GENERATOR: str = "subject_generator"

# The two legal `cell_kind` values -- WHICH invocation contract the generator is called
# under. Separate from `cell_source` because both device-schedule genres draw from the
# generator and need different contracts: the invention's cell is a SUBJECT (the fugal head
# geometry), the prelude's is a FIGURE (sized by tiling, no leap required). The genre names
# one; the contract builder states every parameter.
CELL_KIND_SUBJECT: str = "subject"
CELL_KIND_FIGURE: str = "figure"
_CELL_REQUEST_BUILDERS: dict[str, "Callable[[ResolvedBrief], SubjectCellRequest]"] = {
    CELL_KIND_SUBJECT: subject_cell_request,
    CELL_KIND_FIGURE: figure_cell_request,
}

# One parsed vocabulary per file per process (the same shape as the recipes cache).
_VOCAB_CACHE: dict[Path, tuple[GestureCell, ...]] = {}
# The density floor at the draw, in figure notes per composing bar. A cell's notes/bar is
# note-count x statements-per-bar, and the mined pool at 4/4 runs 3 -> 32 (a gentle arpeggio to a
# wall-to-wall toccata); a plain draw below ~16 is thinner than any Bach prelude. Bach's floor is
# the boredom-dashboard p10, 15.69 notes/bar, rounded to the integer 16 -- the pool is integer-
# valued at 4/4 and clusters {3,4,6,8} below against {16,32} above, so any line in (8,16] selects
# the same six cells and 16 is the natural one. Ranks the draw (`_dense_first`); NEVER a filter --
# as a hard gate a floor empties a legal metre exactly as the retired ">= 2 statements" rule did
# at 3/8 (planner_authority.md S11.11).
_DENSITY_FLOOR_NPB: int = 16


def _load_vocab(path: Path) -> tuple[GestureCell, ...]:
    if path in _VOCAB_CACHE:
        return _VOCAB_CACHE[path]
    assert path.exists(), (
        f"no cell vocabulary at {path}. Mine the slice (tools/analyse.cmd emits "
        f"data/mined/<slice>/cell_vocabulary.yaml, phase 12) and promote it beside the "
        f"slice's schedule grammar.")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict) and isinstance(data.get("cells"), list) and data["cells"], (
        f"{path} must be a mapping with a non-empty `cells:` list; got "
        f"{type(data).__name__}")
    cells: list[GestureCell] = []
    for raw in data["cells"]:
        intervals = tuple(int(i) for i in raw["intervals"])
        durations = tuple(Fraction(str(d)) for d in raw["durations"])
        assert len(durations) == len(intervals) + 1, (
            f"{path}: cell {raw.get('source')} has {len(intervals)} intervals against "
            f"{len(durations)} durations; a cell carries one duration per note")
        cells.append(GestureCell(intervals=intervals, durations=durations))
    got = tuple(cells)
    _VOCAB_CACHE[path] = got
    return got


def _notes_per_bar(cell: GestureCell, bl: Fraction) -> Fraction:
    """How many figure notes this cell sounds per composing bar: its note count times its
    statements per bar (`bl / span`). Ranks the draw (`_dense_first`); never a filter.

    Read alongside `_fits_metre`, which guarantees the span divides the bar exactly for any cell
    that REACHES the draw -- so for a drawable cell the statement count is an integer and this is a
    note count times a whole number. It ranks the WHOLE vocabulary, before the metre gate, so a cell
    that cannot tile this bar is ranked harmlessly among the rest and `_fits_metre` rejects it
    either way -- ranking a rejected cell costs nothing."""
    span: Fraction = sum(cell.durations, Fraction(0))
    assert span > 0, f"cell {cell.intervals} has non-positive span {span}"
    return len(cell.durations) * (bl / span)


def _dense_first(pool: list[GestureCell], bl: Fraction) -> list[GestureCell]:
    """*pool* reordered so cells that CLEAR the density floor come first -- a preference, never a
    filter, and it SUPERSEDES the rotating-first ranking it replaces (planner_authority.md S11.11).

    A STABLE sort over an already-shuffled pool, which is the whole design: the seeded shuffle
    still decides the order WITHIN each rank, so the draw stays deterministic (A005) and two
    pieces on one seed still differ only where the seed differs. Every cell is still present and
    still reachable, so none of the three gates below can be emptied by this -- which is why it
    is a sort and not a fourth gate. A hard floor empties the pool wherever no cell clears it (as
    the retired ">= 2 statements" rule does at 3/8), and a gate that can empty a legal metre is a
    bug, not a tuning.

    It ranks the WHOLE vocabulary, before the metre gate, so a cell that cannot tile this bar
    sorts harmlessly among the below-floor cells -- `_fits_metre` rejects it either way, and
    ranking a rejected cell costs nothing."""
    return sorted(pool, key=lambda c: _notes_per_bar(c, bl) < _DENSITY_FLOOR_NPB)


def _interesting(cell: GestureCell) -> bool:
    """kopfmotiv's `no_repeat`, kept at the draw: no consecutive repeated pitch."""
    return all(step != 0 for step in cell.intervals)


# CONTOUR ranking (vm_migration.md S5.6). A caller that wants a SHAPE -- an arpeggio (leaps) or a
# scale (steps) -- ranks the pool by how strongly each cell matches it, instead of by density. The
# `prelude_arch` Form uses this: it is the WTC 846 broken-chord arch, so it asks for `"arpeggio"`
# and the draw returns 846's own figure rather than the densest cell (which the density floor,
# calibrated on the two-voice p10, wrongly prefers over a calm one-voice broken chord). It is NOT
# wired to `brief.idiom` -- that axis was retired from device_schedule (#0306) -- but passed
# explicitly by the model that wants it, so the shipped `prelude` genre's density draw is unchanged.
_CONTOUR_ARPEGGIO: str = "arpeggio"
_CONTOUR_SCALAR: str = "scalar"


def _contour_score(cell: GestureCell, target: str) -> float:
    """The fraction of *cell*'s intervals matching *target*: leaps (>= a third) for an arpeggio,
    steps (a second) for a scale. Ranks the draw; never a filter."""
    n = len(cell.intervals)
    if n == 0:
        return 0.0
    if target == _CONTOUR_ARPEGGIO:
        return sum(1 for i in cell.intervals if abs(i) >= 2) / n
    return sum(1 for i in cell.intervals if abs(i) == 1) / n     # scalar


def _contour_first(pool: list[GestureCell], target: str) -> list[GestureCell]:
    """*pool* reordered so cells whose contour matches *target* sort first -- a preference over
    the seeded shuffle, STABLE (shuffle order kept within an equal score), so the draw stays
    deterministic (A005)."""
    return sorted(pool, key=lambda c: -_contour_score(c, target))


def _fits_metre(cell: GestureCell, bl: Fraction) -> bool:
    """The statement must divide the composing bar, so tiling states it whole.

    **MEASURED CONSEQUENCE, recorded 2026-08-05, re-measured after #0311.** This gate was added on
    reasoning, not measurement, and is not one of the two the 2026-08-04 ruling named. At 4/4 it
    admits **23 of 46** mined cells; of those 23, **15 span a WHOLE BAR and 8 rotate**, and their
    notes/bar runs 3 -> 32 (planner_authority.md S11.11a). A plain draw lands anywhere on that
    spread, and below ~16 the piece is thinner than any Bach prelude -- seed 1000's span-1/2
    `(-1, 2)` cell came out at 8.6 notes/bar against Bach's p10 of 15.69.

    **REPAIRED 2026-08-13 by the density floor in `_draw_mined_cell`** (operator ruling;
    planner_authority.md S11.11): cells clearing 16 notes/bar are drawn first, the rest still
    reachable. It SUPERSEDES the 2026-08-08 rotating-first ranking, which demoted exactly the
    whole-bar dense figures the density goal needs (855/877/887 and the 923 toccata).

    **The gate itself STAYS** -- a statement that does not divide the bar cannot tile it -- and the
    repair is a PREFERENCE at the draw, never a second filter here. A hard floor EMPTIES the pool
    wherever nothing clears it (as the retired ">= 2 statements" rule does at 3/8), and a gate that
    can empty a legal metre is a bug, not a tuning. BWV 846 and 846a were once excluded here (mined
    span 7/8), and that exclusion was blamed on the gate as "deliberate and costed" -- but the gate
    is right and its INPUT was wrong: the cell mine measured the statement from the first NOTE, not
    the bar line, so it dropped the soprano's leading rest and emitted a 7/8 blob no metre can tile
    (#0311). With the mine measuring from the bar line the figure reduces to its true six-note
    half-bar statement (span 1/2, `(2, 3, -5, 2, 3)`), which tiles 4/4 twice and is now admitted.

    **The floor does not reduce verbatim-bar duplication**, which is a harmonic fact rather than a
    cell one (campaign section 5.14). It buys density at the draw and does not touch the recurrence
    half of "one figure, ninety-six times".
    """
    span: Fraction = sum(cell.durations, Fraction(0))
    return 0 < span <= bl and (bl / span).denominator == 1


def draw_cell(
    *, brief: ResolvedBrief, rng: random.Random,
    seats: "Callable[[GestureCell], bool] | None" = None,
    prefer_contour: "str | None" = None,
) -> GestureCell:
    """The piece's invariant cell, from the source its GENRE declares.

    `prefer_contour` ("arpeggio"/"scalar") ranks a MINED draw by shape instead of density -- the
    Form that wants a shape passes it (prelude_arch asks for "arpeggio"). None keeps the density
    ranking, so the shipped device_schedule genres are unchanged. Ignored on the generator path,
    whose contract is the request builder's.

    An unknown `cell_source` or `cell_kind` throws naming the legal values: falling through
    to a default is how one path silently kept a stale source through a rescope."""
    assert brief.cell_source in (CELL_SOURCE_MINED, CELL_SOURCE_GENERATOR), (
        f"genre {brief.genre!r}: cell_source={brief.cell_source!r} is not one of "
        f"{CELL_SOURCE_MINED!r} (the slice's mined cell vocabulary) or "
        f"{CELL_SOURCE_GENERATOR!r} (the kopfmotiv search). Fix the genre YAML.")
    if brief.cell_source == CELL_SOURCE_GENERATOR:
        assert brief.cell_kind in _CELL_REQUEST_BUILDERS, (
            f"genre {brief.genre!r}: cell_kind={brief.cell_kind!r} is not one of "
            f"{sorted(_CELL_REQUEST_BUILDERS)} -- {CELL_KIND_SUBJECT!r} is the fugal head "
            f"contract, {CELL_KIND_FIGURE!r} the tiled motion-prelude figure. Fix the "
            f"genre YAML.")
        request: SubjectCellRequest = _CELL_REQUEST_BUILDERS[brief.cell_kind](brief)
        return generate_subject_cell(
            brief=brief, rng=rng, request=request, seats=seats)
    return _draw_mined_cell(brief=brief, rng=rng, seats=seats, prefer_contour=prefer_contour)


def _draw_mined_cell(
    *, brief: ResolvedBrief, rng: random.Random,
    seats: "Callable[[GestureCell], bool] | None",
    prefer_contour: "str | None" = None,
) -> GestureCell:
    """The seed's figure cell: a seeded shuffle of the slice vocabulary, first candidate
    past the metre + interest (+ *seats*, when given) gates. The same rng stream drawn
    twice gives the same order, so the seat pass returns the probe's cell whenever the
    probe already seats. Never a silent fallback: an empty draw names each gate's toll
    so the fix (widen the vocabulary, the compass, or the metre) is obvious."""
    path = GRAMMARS_DIR / f"{brief.schedule_type}_cells.yaml"
    pool = list(_load_vocab(path))
    rng.shuffle(pool)
    bl: Fraction = bar_length(metre=brief.metre)
    # RANK the shuffled pool: by CONTOUR when the caller asks for a shape (prelude_arch wants an
    # arpeggio, and the density floor would otherwise bury 846's calm broken chord under the dense
    # cells), else DENSE FIRST -- the shipped device_schedule default (operator ruling 2026-08-13;
    # planner_authority.md S11.11), a preference never a filter, byte-unchanged here.
    pool = _contour_first(pool, prefer_contour) if prefer_contour is not None else _dense_first(pool, bl)
    unfit = dull = unseated = 0
    for cell in pool:
        if not _fits_metre(cell, bl):
            unfit += 1
            continue
        if not _interesting(cell):
            dull += 1
            continue
        if seats is not None and not seats(cell):
            unseated += 1
            continue
        return cell
    assert False, (
        f"no drawable cell among {len(pool)} in {path.name} (brief seed {brief.seed}, "
        f"metre {brief.metre[0]}/{brief.metre[1]}): {unfit} do not divide the bar, "
        f"{dull} fail no_repeat, {unseated} over-reach the spun seat on this scoring's "
        f"figure compass. Widen the vocabulary (re-mine the slice), the figure voice's "
        f"compass, or compose in a metre the slice actually uses.")
