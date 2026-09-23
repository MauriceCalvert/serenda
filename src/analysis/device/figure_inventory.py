"""A movement's FIGURE INVENTORY -- its first figure, its second, and how the two differ.

#0508's ruled corpus question, and the instrument it named as missing: *does Bach's second
figure in a prelude differ from his first in RHYTHM, in NOTE COUNT, or only in CONTOUR?*
(operator 2026-09-22). Nothing under `data/mined/` recorded more than ONE figure per source
movement -- `cell_vocabulary.yaml` is one row per movement by construction -- so the axis the
ruling named could not be measured at all.

The inventory is the same read as the invariant-cell mine, not a second one.
`cell_bar_shapes.movement_shapes` buckets a movement's bars on the (contour, rhythm) pair,
`extract_cell_vocab.mine_cells` takes the modal bucket, and this takes the RANKING. Rank 1 is
therefore the committed cell itself -- same bucket dict, same ordering key -- so the two
artefacts cannot disagree about what a movement's first figure is, and the tool asserts it row
by row against `cell_vocabulary.yaml` rather than trusting the argument.

WHAT A "SECOND FIGURE" IS HERE, stated because the definition carries the answer. It is the
movement's second most STATED bar-shape, counted in distinct bars, in the same voice the first
was read from (the soprano; operator ruling 2026-08-16 -- a figure-cell vocabulary is the
FIGURE voice's cell). It is not a contiguity claim: nothing here asserts the second figure
occupies a block of its own rather than alternating bar by bar with the first.

THE THREE AXES ARE NESTED, and the report must not read as if they were independent. Two bar
shapes are ONE bucket exactly when their contour and their rhythm both agree, so a pair that
reaches `compare` differs on at least one of them: 'neither' is not a case and the joint
distribution has THREE cells, not four. And a note-count difference IS a rhythm difference --
the duration sequences have different lengths -- so `note_count_differs` is a sub-count of
`rhythm_differs`, never a fourth alternative beside it.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from analysis.device.cell_bar_shapes import movement_shapes
from analysis.device.extract_cell_vocab import MIN_CELL_BARS
from common.figure_currency import modal_value

# How many ranked figures an inventory keeps per movement. The question is about the SECOND;
# a third is kept so a reader can see how fast a movement's ranking falls away, which is what
# tells a second FIGURE from the tail of one figure's harmonic variation.
INVENTORY_DEPTH: int = 3
# The bar floors the second figure is reported at, because the answer must not be a floor's
# artefact. 1 = any runner-up at all; MIN_CELL_BARS = a runner-up that TILES by the very floor
# the first figure had to clear; 4 sits between them.
SECOND_FLOORS: tuple[int, ...] = (1, 4, MIN_CELL_BARS)
# Every key a tally carries beside its `n`. The first six are `compare`'s axes; the last three
# are the joint distribution, which partitions `n`. Named here so an empty floor still reports
# a zero on every axis rather than an absent key a reader would have to interpret.
AXES: tuple[str, ...] = ("rhythm_differs", "rhythm_differs_beyond_period",
                         "note_count_differs", "contour_differs",
                         "contour_differs_over_overlap", "modal_note_value_differs",
                         "rhythm_is_a_tiling", "both_axes", "contour_only", "rhythm_only")


@dataclass(frozen=True)
class FigureRead:
    """One ranked bar-shape of a movement, as a citable figure.

    `intervals` is the MODAL real bar inside the bucket -- an actual statement Bach wrote,
    never an average across bars, which would be nobody's figure."""
    rank: int
    bars: int
    intervals: tuple[int, ...]
    durations: tuple[Fraction, ...]


@dataclass(frozen=True)
class MovementFigures:
    """One movement's ranked figures with the provenance that makes them citable.

    `movement` is the corpus-generation-scoped `tMovement` id, carried so a reader can join
    back to the staged slice; the catalogue number is what identifies the music across a
    rebuild, and an artefact states both."""
    movement: int
    catalog_number: str
    ordinal: int
    title: str
    mode: str
    metre: str
    total_bars: int
    shapes: int                        # distinct bar-shapes the movement states at all
    figures: tuple[FigureRead, ...]


def signs_of(figure: FigureRead) -> tuple[int, ...]:
    """The figure's CONTOUR: the sign of each interval, spelled exactly as
    `composition_model.device_schedule_seat._contour` spells it, so a corpus count and the
    live companion gate are answering the same question."""
    return tuple((i > 0) - (i < 0) for i in figure.intervals)


def modal_note_value(figure: FigureRead) -> Fraction:
    """The figure's modal duration -- `common.figure_currency.modal_value`, the value
    `modal_currency` bins into 8th/16th/32nd.

    Reported raw rather than binned, because the inventory's question is a DIFFERENCE between two
    figures: equal modal values imply an equal currency, unequal ones do not imply an unequal
    currency (two values can share a bin), so a count of differences taken on this is an UPPER
    BOUND on a currency change."""
    return modal_value(figure.durations)


def is_tiling(first: tuple[Fraction, ...], second: tuple[Fraction, ...]) -> bool:
    """Whether the longer duration sequence is the shorter one stated k >= 2 times over.

    That is the same rhythm read at a different statement PERIOD -- a bar the reduction could
    not fold because one of its k statements deviated -- and it must not be counted as a
    second rhythm. Equal lengths are not a tiling; they are the same period."""
    short, long = sorted((first, second), key=len)
    # Every quantity below is a LIST LENGTH -- how many notes a duration sequence holds --
    # so there is no musical unit to cross: the modulo asks whether one sequence divides the
    # other evenly, and the product repeats a tuple rather than scaling a Fraction.
    if not short or len(long) == len(short) or len(long) % len(short):  # lawcheck: L028 lengths
        return False
    return long == short * (len(long) // len(short))  # lawcheck: L028 tuple repetition


def compare(first: FigureRead, second: FigureRead) -> dict[str, bool]:
    """How the SECOND figure differs from the FIRST, on the axes the ruling named.

    `rhythm_differs_beyond_period` is `rhythm_differs` NET of `rhythm_is_a_tiling`: the pair
    whose note VALUES differ, not merely the length of the statement they are counted over. A
    4-note quarter-bar cell and the 12-note bar-long cell that is three of it are an unbroken
    stream of the same note value, and counting that as a second rhythm would overstate the
    axis.

    `contour_differs_over_overlap` is the live engine's own companion test verbatim
    (`device_schedule_seat.companion_admits`: `_contour(cell)[:n] != _contour(head)[:n]`), so
    the corpus says directly how many of Bach's real second figures that gate would admit."""
    n: int = min(len(first.intervals), len(second.intervals))
    return {
        "rhythm_differs": first.durations != second.durations,
        "rhythm_differs_beyond_period": (first.durations != second.durations
                                         and not is_tiling(first.durations, second.durations)),
        "note_count_differs": len(first.durations) != len(second.durations),
        "contour_differs": signs_of(first) != signs_of(second),
        "contour_differs_over_overlap": signs_of(first)[:n] != signs_of(second)[:n],
        "modal_note_value_differs": modal_note_value(first) != modal_note_value(second),
        "rhythm_is_a_tiling": is_tiling(first.durations, second.durations),
    }


def ranked_figures(by_shape: dict[tuple, dict], *, depth: int) -> tuple[FigureRead, ...]:
    """A movement's bar-shapes, most-stated first, down to *depth*.

    The ordering key is `mine_cells`'s own -- `(distinct bars, (signs, durations))` -- so this
    ranking's first element is the cell that mine emits, by construction and not by
    coincidence. Bucket keys are unique, so the order is total and no tie-break is invented."""
    assert depth > 0, f"an inventory keeps at least one figure per movement, got depth {depth}"
    ordered = sorted(by_shape.items(), key=lambda kv: (len(kv[1]["bars"]), kv[0]), reverse=True)
    return tuple(
        FigureRead(rank=n + 1, bars=len(slot["bars"]), durations=durations,
                   intervals=max(sorted(slot["exact"]), key=slot["exact"].__getitem__))
        for n, ((_signs, durations), slot) in enumerate(ordered[:depth]))


def inventory(
    *, rows_by_movement: dict[int, list], meta_by_movement: dict[int, dict],
    depth: int = INVENTORY_DEPTH,
) -> "tuple[tuple[MovementFigures, ...], dict[str, int]]":
    """`(one record per movement with a FIRST figure, the exclusion ledger)`.

    A movement enters only when its rank-1 shape clears `MIN_CELL_BARS` -- the admission the
    committed vocabulary already applies -- because a movement with no first figure has no
    second figure to compare one to. Exclusions are counted per reason, never smoothed over."""
    out: list[MovementFigures] = []
    excluded: dict[str, int] = {}
    for mid in sorted(rows_by_movement):
        meta = meta_by_movement[mid]
        by_shape = movement_shapes(rows_by_movement[mid], meta)
        if isinstance(by_shape, str):
            excluded[by_shape] = excluded.get(by_shape, 0) + 1
            continue
        figures = ranked_figures(by_shape, depth=depth)
        if figures[0].bars < MIN_CELL_BARS:
            reason = "no invariant cell (through-composed)"
            excluded[reason] = excluded.get(reason, 0) + 1
            continue
        out.append(MovementFigures(
            movement=mid,
            catalog_number=str(meta["catalog_number"]), ordinal=int(meta["ordinal"]),
            title=str(meta["title"]), mode=str(meta["mode"]),
            metre=f"{int(meta['time_num'])}/{int(meta['time_den'])}",
            total_bars=int(meta["total_bars"]), shapes=len(by_shape), figures=figures))
    out.sort(key=lambda m: (m.catalog_number, m.ordinal))
    return (tuple(out), excluded)


def axis_tally(records: "tuple[MovementFigures, ...]", *, floor: int) -> dict[str, int]:
    """The pooled counts over every movement whose SECOND figure clears *floor* distinct bars.

    `n` is the denominator every count is stated against and is carried with them: a count
    whose denominator moved with the floor is not comparable to one whose did not. The last
    three keys are the JOINT distribution and they partition `n` exactly, because a pair that
    differs on neither axis is one bucket and cannot exist -- which is asserted, not assumed."""
    pairs = [(m.figures[0], m.figures[1]) for m in records
             if len(m.figures) > 1 and m.figures[1].bars >= floor]
    tally: dict[str, int] = {"n": len(pairs)}
    tally.update(dict.fromkeys(AXES, 0))
    for first, second in pairs:
        axes = compare(first, second)
        rhythm, contour = axes["rhythm_differs"], axes["contour_differs"]
        assert rhythm or contour, (
            f"two bar-shapes agreeing on BOTH contour {signs_of(first)} and rhythm "
            f"{first.durations} are one bucket and cannot be ranked apart; the bucket key in "
            f"cell_bar_shapes.bar_shapes and this comparison have drifted apart")
        for axis, differs in axes.items():
            tally[axis] += int(differs)
        tally["both_axes"] += int(rhythm and contour)
        tally["contour_only"] += int(contour and not rhythm)
        tally["rhythm_only"] += int(rhythm and not contour)
    return tally
