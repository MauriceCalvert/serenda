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
the re-mined slice: 15 drawable cells at 4/4 carrying TEN distinct rhythms, against the
generator's one.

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
from subject_generator.spun_cell import generate_subject_cell
from theory.metre import bar_length

# The two legal `cell_source` values; anything else is a genre-YAML typo, and a typo that
# silently fell through to a default would be the identity defect all over again.
CELL_SOURCE_MINED: str = "mined"
CELL_SOURCE_GENERATOR: str = "subject_generator"

# One parsed vocabulary per file per process (the same shape as the recipes cache).
_VOCAB_CACHE: dict[Path, tuple[GestureCell, ...]] = {}
# Statements per bar at which the rotation actually turns. `spin_bar_figure` advances its anchor
# index once per statement, so ONE statement pins the bar to `anchors[0]` and two is the least
# that moves it. Ranks the draw (`_rotates`); it is never a filter -- as a hard gate this same
# number empties the pool at 3/8.
_MIN_ROTATING_STATEMENTS: int = 2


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


def _rotates(cell: GestureCell, bl: Fraction) -> bool:
    """Does this cell STATE more than once per bar, so the rotation actually turns?

    `spin_bar_figure` advances its anchor index once per statement, so a cell spanning the whole
    bar pins every bar to `anchors[0]` and the rotation is inert. Only cells that state at least
    twice make `rotation_anchors` reachable at all.

    Read alongside `_fits_metre`, which guarantees the span divides the bar exactly -- so the
    statement count is exact and this is a comparison, not a rounding. A cell that does NOT fit the
    metre never reaches the draw, so the ratio here is always an integer."""
    span: Fraction = sum(cell.durations, Fraction(0))
    assert span > 0, f"cell {cell.intervals} has non-positive span {span}"
    return bl / span >= _MIN_ROTATING_STATEMENTS


def _rotating_first(pool: list[GestureCell], bl: Fraction) -> list[GestureCell]:
    """*pool* reordered so cells that ROTATE come first -- a preference, never a filter.

    A STABLE sort over an already-shuffled pool, which is the whole design: the seeded shuffle
    still decides the order WITHIN each rank, so the draw stays deterministic (A005) and two
    pieces on one seed still differ only where the seed differs. Every cell is still present and
    still reachable, so none of the three gates below can be emptied by this -- which is why it
    is a sort and not a fourth gate. A hard ">= 2 statements" filter empties the pool at 3/8,
    and a gate that can empty a legal metre is a bug, not a tuning.

    It ranks the WHOLE vocabulary, before the metre gate, so a cell that cannot tile this bar
    sorts harmlessly among the non-rotating -- `_fits_metre` rejects it either way, and ranking
    a rejected cell costs nothing."""
    return sorted(pool, key=lambda c: not _rotates(c, bl))


def _interesting(cell: GestureCell) -> bool:
    """kopfmotiv's `no_repeat`, kept at the draw: no consecutive repeated pitch."""
    return all(step != 0 for step in cell.intervals)


def _fits_metre(cell: GestureCell, bl: Fraction) -> bool:
    """The statement must divide the composing bar, so tiling states it whole.

    **MEASURED CONSEQUENCE, recorded 2026-08-05, REPAIRED 2026-08-08** by the rotating-first
    ranking in `_draw_mined_cell` (operator ruling; planner_authority.md S11.7c unit 2). This gate
    was added on reasoning, not measurement, and is not one of the two the 2026-08-04 ruling named.
    At 4/4 it admits 15 of 46 mined cells; **10 of the 15 span a WHOLE BAR and 5 rotate**
    (re-measured 2026-08-08 -- this docstring said 8 whole-bar, a sub-count that went stale at a
    re-mine which left its total of 15 correct). Every audition seed drew a span-1 cell, so
    `spin_bar_figure`'s tiling loop ran ONCE per bar, its rotation index never advanced, and
    `rotation_anchors`' stated purpose ("consecutive statements open on DIFFERENT chord tones ...
    whose frequent recurrence the checker reads as a literal loop") was inert in every bar of every
    piece. Before/after on the same briefs and the same rng stream: the retired generator gave
    **5.33 statements/bar**, this gate gave **1.00**.

    **The gate itself STAYS** -- a statement that does not divide the bar cannot tile it -- and the
    repair is a PREFERENCE at the draw, never a second filter here. A hard ">= 2 statements" rule
    EMPTIES the pool at 3/8, and a gate that can empty a legal metre is a bug, not a tuning. The
    exclusion of BWV 846 and 846a (span 7/8, the canonical C-major prelude figure) is deliberate and
    costed: that C2 variant sounded 38.9% of its figure notes over a chord they were not seated for.

    **Neither repair reduces verbatim-bar duplication**, which is a harmonic fact rather than a cell
    one (campaign section 5.14). This buys figural variation WITHIN a bar and does not touch the
    recurrence half of "one figure, ninety-six times".
    """
    span: Fraction = sum(cell.durations, Fraction(0))
    return 0 < span <= bl and (bl / span).denominator == 1


def draw_cell(
    *, brief: ResolvedBrief, rng: random.Random,
    seats: "Callable[[GestureCell], bool] | None" = None,
) -> GestureCell:
    """The piece's invariant cell, from the source its GENRE declares.

    An unknown `cell_source` throws naming both legal values: falling through to a default
    is how one path silently kept a stale source through a rescope."""
    assert brief.cell_source in (CELL_SOURCE_MINED, CELL_SOURCE_GENERATOR), (
        f"genre {brief.genre!r}: cell_source={brief.cell_source!r} is not one of "
        f"{CELL_SOURCE_MINED!r} (the slice's mined cell vocabulary) or "
        f"{CELL_SOURCE_GENERATOR!r} (the kopfmotiv search). Fix the genre YAML.")
    if brief.cell_source == CELL_SOURCE_GENERATOR:
        return generate_subject_cell(brief=brief, rng=rng, seats=seats)
    return _draw_mined_cell(brief=brief, rng=rng, seats=seats)


def _draw_mined_cell(
    *, brief: ResolvedBrief, rng: random.Random,
    seats: "Callable[[GestureCell], bool] | None",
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
    # ROTATING CELLS FIRST -- a PREFERENCE, never a filter (operator ruling 2026-08-08;
    # planner_authority.md S11.7c unit 2). A whole-bar cell makes `spin_bar_figure` tile ONCE, so
    # its rotation index never advances and `rotation_anchors`' whole purpose was inert in every
    # bar of every piece (`_fits_metre`, measured: 5.33 statements/bar -> 1.00).
    pool = _rotating_first(pool, bl)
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
