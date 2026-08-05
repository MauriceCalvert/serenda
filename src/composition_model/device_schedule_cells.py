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


def _interesting(cell: GestureCell) -> bool:
    """kopfmotiv's `no_repeat`, kept at the draw: no consecutive repeated pitch."""
    return all(step != 0 for step in cell.intervals)


def _fits_metre(cell: GestureCell, bl: Fraction) -> bool:
    """The statement must divide the composing bar, so tiling states it whole.

    **MEASURED CONSEQUENCE, recorded 2026-08-05 and NOT yet repaired** (campaign section 5.14; awaiting
    an operator ruling because either repair changes every prelude's identity and needs a fresh
    audition). This gate was added here on reasoning, not measurement, and it is not one of the
    two the 2026-08-04 ruling named. At 4/4 it admits 15 of 46 mined cells, 8 of the 15 span a
    WHOLE BAR, and all five audition seeds drew a span-1 cell -- so `spin_bar_figure`'s tiling
    loop runs ONCE per bar, its rotation index never advances, and `rotation_anchors`' stated
    purpose ("consecutive statements open on DIFFERENT chord tones ... whose frequent recurrence
    the checker reads as a literal loop") is inert in every bar of every piece. Before/after on
    the same briefs and the same rng stream: the retired generator gave **5.33 statements/bar**,
    this gate gives **1.00**. It also excludes BWV 846 and 846a -- the canonical C-major prelude
    figure -- at span 7/8.

    The two candidate repairs are costed in section 5.14: a hard ">= 2 statements" rule EMPTIES the pool
    at 3/8 (a gate that can empty a legal metre is a bug, not a tuning), while a ranked preference
    -- rotating cells drawn first, non-rotating still reachable, the idiom `seats` already uses --
    cannot. Neither reduces the verbatim-bar duplication, which is a harmonic fact rather than a
    cell one (section 5.14).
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
