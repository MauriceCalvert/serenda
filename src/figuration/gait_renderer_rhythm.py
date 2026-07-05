"""The gait's rhythmic-cell selection: strong-beat pulse, motif candidates and
the per-phrase rhythm plan.

Extracted verbatim from ``gait_renderer`` (M008 size split). These functions
COMPUTE the motif rhythm from the partition engine (rhythm_enumerate), never a
predefined table (the #0073 lesson), and rank the candidates by rhythmic
variety / settledness. ``gait_renderer`` re-exports the public names, so
external callers resolve unchanged.
"""

from fractions import Fraction

from common.constants import (
    GAIT_MELODY_MIN_DURATION,
    GAIT_MOTIF_COUNT_RANGE,
    GAIT_RHYTHM_PLANS,
)
from common.domain import GaitVariant
from theory.metre import is_strong_beat_onset
from theory.rhythm_enumerate import enumerate_rhythm_patterns


def _strong_beat_offsets(bar_length: Fraction, metre: tuple[int, int]) -> list[Fraction]:
    """The in-bar offsets of the strong beats (e.g. beats 1 and 3 of a 3/4 bar)."""
    beat_unit: Fraction = Fraction(1, metre[1])
    offs: list[Fraction] = []
    t: Fraction = Fraction(0)
    while t < bar_length:
        if is_strong_beat_onset(onset=t, metre=metre):
            offs.append(t)
        t += beat_unit
    return offs


def _attacks_all_strong_beats(
    pattern: list[Fraction], strong_offsets: list[Fraction],
) -> bool:
    """True if the pattern's onsets include every strong beat -- so a chord tone
    is freshly struck on each (no passing tone sustains across a strong beat to
    clash with the bass, R015/D013)."""
    onsets: set[Fraction] = set()
    t: Fraction = Fraction(0)
    for dur in pattern:
        onsets.add(t)
        t += dur
    return all(o in onsets for o in strong_offsets)


def _statement_candidates(
    bar_length: Fraction, metre: tuple[int, int],
    count_range: tuple[int, int] = GAIT_MOTIF_COUNT_RANGE,
) -> list[list[Fraction]]:
    """The statement rhythmic cells (one per phrase bar), COMPUTED from the
    partition engine (not a table -- #0073) and ranked by rhythmic variety (most
    asymmetric first, D006). Every candidate ATTACKS every strong beat (the dance
    pulse; a fresh chord tone on each, so no passing tone sustains across a strong
    beat to clash with the bass). ``count_range`` defaults to the legacy gait band
    so the OFF corpus is unchanged; the melody core passes a wider band for its
    seed-drawn density."""
    strong: list[Fraction] = _strong_beat_offsets(bar_length=bar_length, metre=metre)
    cands: list[list[Fraction]] = [
        p for p in enumerate_rhythm_patterns(
            zone_duration=bar_length, metre=metre, zone_onset=Fraction(0),
            zone="fortspinnung", bl=bar_length,
            note_count_range=count_range,
            min_duration=GAIT_MELODY_MIN_DURATION,
            max_orderings=None, filter_duration_runs=True,
        )
        if _attacks_all_strong_beats(p, strong)
    ]
    assert cands, "no gait motif rhythm attacks every strong beat"
    return sorted(cands, key=lambda p: (-len(set(p)), -p[0], len(p), p))


def _cadence_candidates(
    bar_length: Fraction, metre: tuple[int, int],
) -> list[list[Fraction]]:
    """The settled cadence-bar cells (the bar that hands off to the cadence
    stamp), ranked by how long they rest on the final note. Each attacks every
    strong beat."""
    strong: list[Fraction] = _strong_beat_offsets(bar_length=bar_length, metre=metre)
    cands: list[list[Fraction]] = [
        p for p in enumerate_rhythm_patterns(
            zone_duration=bar_length, metre=metre, zone_onset=Fraction(0),
            zone="fortspinnung", bl=bar_length,
            note_count_range=(2, GAIT_MOTIF_COUNT_RANGE[0]),
            min_duration=GAIT_MELODY_MIN_DURATION,
            max_orderings=None, filter_duration_runs=True,
        )
        if _attacks_all_strong_beats(p, strong)
    ]
    assert cands, "no gait cadence-bar rhythm attacks every strong beat"
    return sorted(cands, key=lambda p: (-p[-1], len(p), p))


def _gait_motif(
    bar_length: Fraction,
    metre: tuple[int, int],
    motif_rank: int = 0,
    cadence_rank: int = 0,
) -> tuple[list[Fraction], list[Fraction]]:
    """The primary statement cell and the cadence cell, each selected from its
    ranked candidates modulo the candidate count. rank 0 is the canonical
    (most-varied / most-settled) cell; a seed-drawn rank picks another legal cell.
    Every choice still attacks every strong beat."""
    stmt: list[list[Fraction]] = _statement_candidates(bar_length, metre)
    cad: list[list[Fraction]] = _cadence_candidates(bar_length, metre)
    return stmt[motif_rank % len(stmt)], cad[cadence_rank % len(cad)]


def _phrase_rhythm(
    bar_length: Fraction,
    metre: tuple[int, int],
    variant: "GaitVariant",
    n_bars: int,
    count_range: tuple[int, int] = GAIT_MOTIF_COUNT_RANGE,
) -> list[list[Fraction]]:
    """The per-bar rhythm of a phrase: not one cell repeated, but a PRIMARY and a
    contrasting SECONDARY statement cell arranged across the bars by the variant's
    seed-drawn rhythm plan (e.g. AABA, ABAB), the last bar always the settled
    cadence cell. This is the rhythmic-architecture variety: the phrase has
    bar-to-bar rhythmic shape, not a single repeated motif -- while every bar
    still attacks every strong beat (both cells do), so the bass consonance
    guarantee is untouched. A degenerate plan (or secondary == primary) collapses
    to the single-motif phrase, which stays legal.

    ``count_range`` widens the cell-count band for the melody core. When the
    variant carries a non-zero ``density`` (the core's seed-drawn notes-per-bar),
    the cells are restricted to that note count, so two seeds differ sparse-vs-busy;
    the legacy gait (density 0) keeps the variety-ranked pick."""
    stmt: list[list[Fraction]] = _statement_candidates(
        bar_length, metre, count_range=count_range)
    pool: list[list[Fraction]] = stmt
    if variant.density > 0:
        matched: list[list[Fraction]] = [p for p in stmt if len(p) == variant.density]
        pool = matched if matched else stmt
    primary: list[Fraction] = pool[variant.motif_rank % len(pool)]
    secondary: list[Fraction] = pool[variant.secondary_rank % len(pool)]
    plan: tuple[int, ...] = GAIT_RHYTHM_PLANS[
        variant.rhythm_plan_rank % len(GAIT_RHYTHM_PLANS)
    ]
    cadence_cell: list[Fraction] = _cadence_candidates(bar_length, metre)[
        variant.cadence_rank % len(_cadence_candidates(bar_length, metre))
    ]
    rows: list[list[Fraction]] = []
    for i in range(n_bars):
        if i == n_bars - 1:
            rows.append(cadence_cell)
            continue
        rows.append(secondary if plan[i % len(plan)] else primary)
    return rows
