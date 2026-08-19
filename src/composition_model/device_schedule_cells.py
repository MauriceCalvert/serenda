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
# A salient LEAP at the draw: an interval a FIFTH or wider (>= 4 diatonic steps). Narrower
# skips -- thirds and fourths -- read as broken-chord figuration, not a leap: the operator heard
# the WTC 847 cell (which skips thirds and a fourth) as "running scalar 16ths without leaps",
# against 846/850 whose sixths read AS leaps. A cell earns its place in the shuffled draw by
# carrying such a leap OR a rhythm change; a cell with NEITHER is "bland by construction"
# (operator ruling 2026-08-19) and sorts last. This replaces the density floor as the draw's
# ranking key -- density-first always preferred the one densest cell, which was the uniform
# scalar run, and lost the leap + rhythm variety the ear wants (superseding planner_authority.md
# S11.11's density-first preference; the metre/interest/seat gates below are unchanged).
_FIGURE_LEAP_STEPS: int = 4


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


def _is_bland(cell: GestureCell) -> bool:
    """The operator's 'bland by construction': a running figure with NO salient leap (nothing a
    fifth or wider, `_FIGURE_LEAP_STEPS`) AND no rhythm variation (one duration throughout). A
    leap or a rhythm change is what lifts a cell above the flat scalar run; a cell with neither is
    demoted at the draw so a seed reaches for it only when every interesting cell fails a gate."""
    has_leap: bool = any(abs(i) >= _FIGURE_LEAP_STEPS for i in cell.intervals)
    has_rhythm_variety: bool = len(set(cell.durations)) > 1
    return not (has_leap or has_rhythm_variety)


def _variety_first(pool: list[GestureCell]) -> list[GestureCell]:
    """*pool* reordered so the INTERESTING cells (a leap or a rhythm change) come first and the
    bland ones last -- a preference, never a filter (operator ruling 2026-08-19, superseding the
    density-first ranking planner_authority.md S11.11).

    A STABLE sort over the already-shuffled pool: the seeded shuffle still decides the order
    WITHIN the interesting tier -- so successive seeds draw DIFFERENT interesting cells, the
    cross-seed variety density-first lost by always preferring the one densest cell (the uniform
    scalar run) -- and within the bland tier. Every cell stays present and reachable, so none of
    the three gates below can be emptied by this: it is a sort, not a fourth gate."""
    return sorted(pool, key=_is_bland)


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

    This gate was added on reasoning, not measurement, and is not one of the two the 2026-08-04
    ruling named. A statement that does not divide the bar cannot tile it: it would be truncated at
    every bar line, contradicting the metre. BWV 846 and 846a were once excluded here (mined span
    7/8), and that exclusion was blamed on the gate -- but the gate is right and its INPUT was
    wrong: the cell mine measured the statement from the first NOTE, not the bar line, so it dropped
    the soprano's leading rest and emitted a 7/8 blob no metre can tile (#0311). With the mine
    measuring from the bar line the figure reduces to its true six-note half-bar statement
    (span 1/2, `(2, 3, -5, 2, 3)`), which tiles 4/4 twice and is now admitted -- the arpeggio the
    variety-first draw needs.

    **The gate is a filter; the DRAW ORDER is a preference** (`_variety_first`, operator ruling
    2026-08-19). The former density-floor ranking (planner_authority.md S11.11) preferred the one
    densest cell, which at 4/4 was the uniform scalar run -- "bland by construction"; variety-first
    replaces it so a leap or a rhythm change ranks a cell ahead of that run. A hard floor EMPTIES
    the pool wherever nothing clears it (as the retired ">= 2 statements" rule does at 3/8), and a
    gate that can empty a legal metre is a bug, not a tuning -- which is why ranking, not a floor,
    carries the preference.
    """
    span: Fraction = sum(cell.durations, Fraction(0))
    return 0 < span <= bl and (bl / span).denominator == 1


def draw_cell(
    *, brief: ResolvedBrief, rng: random.Random,
    seats: "Callable[[GestureCell], bool] | None" = None,
    prefer_contour: "str | None" = None,
) -> GestureCell:
    """The piece's invariant cell, from the source its GENRE declares.

    `prefer_contour` ("arpeggio"/"scalar") ranks a MINED draw by shape instead of by variety --
    the Form that wants a shape passes it (prelude_arch asks for "arpeggio"). None keeps the
    variety-first ranking (interesting cells before bland, shuffled within), so the shipped
    device_schedule genres draw a different interesting cell per seed. Ignored on the generator
    path, whose contract is the request builder's.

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
    # arpeggio), else VARIETY FIRST -- interesting cells (a leap or a rhythm change) before the
    # bland scalar run, shuffled within so successive seeds draw different interesting cells
    # (operator ruling 2026-08-19, superseding the density-first default). A preference, never a
    # filter.
    pool = _contour_first(pool, prefer_contour) if prefer_contour is not None else _variety_first(pool)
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
