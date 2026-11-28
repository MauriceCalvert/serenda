# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units; the close's values are GRID CELLS (SpinContext.unit each)

"""THE LIBRARY'S CLOSE: the last two notes of a library subject (subject_quality_first.md addendum A5, operator
ruling E1, 2026-09-29). The canons keep counterpoint.gesture_close, untouched: this module is the library's own,
so canon isolation holds by structure.

TIME FIRST. `draw_close_values` draws the (lead, final) VALUES before the chain is laid, by Bach's count
(counterpoint.subject_endings.close_value_pairs: the last two note values of his subjects), over the pairs on the
grid that seat backward from the subject's end -- each admitted at its onset (A1: theory.metric_grid, M1-M3, a
lead as long as the beat starting on one). The chain's last slot is then laid budget-exact so that exactly these
two values remain (A5 step 4). None when no pair of Bach's seats there: the caller refuses its draft.

THEN PITCH, `library_close`:
1. The FINAL DEGREE is drawn first, from Bach's subject endings for the subject's opening degree over ALL SEVEN
   degrees (`ending_weights`, E1): a library subject may end off the final chord, running on into its
   countersubject as 41% of Bach's opening-1 subjects do.
2. EXACTLY ONE LEAD before it. Every (lead, final) seat onto that degree qualifies when the lead is reached from
   the chain's last note, and the final from the lead, by a step or a CLEAN leap on the whole line's realisation
   (A3, theory.melodic_leap: so never a unison, a seventh, a tritone or anything altered); the lead joins the
   line under the operations' seam contract (counterpoint.spin_seam.admissible: no re-strike, no x,-x,x, the ambitus
   cap); and no leading-note duty is broken over the CLOSED line (A4, theory.leading_tone_duty: an open duty
   carried to the chain's end is paid here or the seat does not qualify).
3. Where a seat's final sounds the subject's FIRST PITCH and another qualifying seat of the same degree does not,
   only those others stay. LISTENER-NAMED BOUND (D018/E007), stricter than Bach by design, under the operator's
   delegation of his ear to Bob (2026-09-21). Bob, five times: "comes back to the note it left"; Bach ends on his
   first pitch in 6.4% of subjects.
4. The APPROACH -- the (steps, semitones) a seat realises into the final -- is drawn by Bach's count
   (close_approaches, the unison never offered) over the approaches the staying seats make: a restriction of his
   distribution, never a new number, so an interval he never wrote into a last note is never drawn and one with
   two qualifying seats weighs no more than one with a single seat. The lead is then one of the seats making it,
   at equal odds (the octave of one lead degree: a third up or a sixth down), and the final is seated at the level
   the drawn approach gives from it.
5. The values are the ones drawn first, re-admitted at the running metric state (M3 reads what the chain left).
6. When nothing qualifies the close is refused (None, D008): the caller redraws the draft, never this degree.
"""
import random
from collections.abc import Sequence
from fractions import Fraction
from functools import cache

from common.constants import DIATONIC_DEGREE_COUNT
from counterpoint.gesture_spin import Note, weighted_key
from counterpoint.spin_seam import SpinContext, admissible, line_degrees, realised
from counterpoint.subject_endings import close_approaches, close_value_pairs, ending_weights
from theory.leading_tone_duty import duty_broken
from theory.melodic_leap import CLEAN_LEAPS, SECOND, clean
from theory.metre import bar_length, beat_length
from theory.metre_beats import grid_onsets_in_range
from theory.metric_grid import MetricState

_ALL_DEGREES: frozenset[int] = frozenset(range(1, DIATONIC_DEGREE_COUNT + 1))
_CLEAN_SIZES: tuple[int, ...] = tuple(sorted({SECOND} | CLEAN_LEAPS))
_OFFSETS: tuple[int, ...] = tuple(sorted({sign * size for size in _CLEAN_SIZES for sign in (-1, 1)}))


def _values_seat(state: MetricState, lead: Fraction, final: Fraction) -> bool:
    """A1 for the lead then the final laid from *state*: M1-M3 each, a lead as long as the beat on a beat."""
    return (state.admits(lead) and (lead < beat_length(state.metre) or state.on_beat)
            and state.after(lead).admits(final))


@cache
def _seated_pairs(end: Fraction, metre: tuple[int, int], unit: Fraction) -> dict[tuple[Fraction, Fraction], int]:
    """Bach's (lead, final) value pairs, with their counts, that seat backward from *end* on the *unit* grid: a
    function of the end, the metre and the grid alone, so it is worked out once per process."""
    bar: Fraction = bar_length(metre)
    grid: set[Fraction] = {bar - onset for onset in grid_onsets_in_range(
        start=Fraction(0), end=bar, metre=metre, step=unit)}     # every grid value up to a bar (M2)
    return {pair: n for pair, n in close_value_pairs(grid).items()
            if pair[0] + pair[1] <= end and _values_seat(MetricState(metre=metre, onset=end - pair[0] - pair[1]), *pair)}


def draw_close_values(*, end: Fraction, metre: tuple[int, int], unit: Fraction,
                      rng: random.Random) -> tuple[int, int] | None:
    """The close's (lead, final) values in cells of *unit*, drawn by Bach's count over his pairs on the grid that
    seat backward from *end* (the subject's end, whole notes from its bar-1 downbeat); None when none seats."""
    assert end > 0 and unit > 0 and (end / unit).denominator == 1, (
        f"a subject ending at {end} on a {unit} grid: the end is positive and on the grid the chain lays in")
    seated = _seated_pairs(end, metre, unit)
    if not seated:
        return None
    lead, final = weighted_key(seated, list(seated), rng)
    return int(lead / unit), int(final / unit)


def _approach(*, line: Sequence[int], lead: int, final: int, ctx: SpinContext,
              approaches: dict[tuple[int, int], int]) -> tuple[tuple[int, int] | None, bool]:
    """The (steps, semitones) the seat (lead, final) realises into the final -- None when Bach never closed so or
    the seat breaks A3, A4 or the seam contract -- and whether its final sounds the subject's first pitch."""
    joined: list[int] = [*line, lead, final]
    midi, _alteration = realised(levels=joined, ctx=ctx)
    approach: tuple[int, int] = (final - lead, midi[-1] - midi[-2])
    qualifies: bool = (approaches.get(approach, 0) > 0 and clean(levels=approach[0], semitones=approach[1])
                       and admissible(line_levels=line, cand_levels=[lead, final], ctx=ctx, restatement=False,
                                      leap_fill_seam=False)
                       and not duty_broken(levels=joined, key=ctx.home_key, bound_from=ctx.h, closed=True,
                                           degrees=line_degrees(levels=joined, opening_degree=ctx.opening_degree),
                                           natural_minor=ctx.natural_minor))
    return (approach if qualifies else None), midi[-1] == midi[0]


def close_seats(*, line_levels: Sequence[int], ctx: SpinContext,
                degree: int) -> dict[tuple[int, int], tuple[int, int]]:
    """Every qualifying (lead, final) level pair closing the line *line_levels* (from the head's first note) onto
    *degree*, with the (steps, semitones) it realises into the final, in level order; a final on the subject's
    first pitch only when no other seat qualifies. Empty when none does."""
    assert line_levels and degree in _ALL_DEGREES, f"a close of a {len(line_levels)}-note line onto degree {degree}"
    approaches: dict[tuple[int, int], int] = close_approaches()
    seats: dict[tuple[int, int], tuple[int, int]] = {}
    home: set[tuple[int, int]] = set()
    for lead in (line_levels[-1] + offset for offset in _OFFSETS):
        for final in (lead + offset for offset in _OFFSETS):
            if line_degrees(levels=[final], opening_degree=ctx.opening_degree)[0] != degree:
                continue
            approach, on_first = _approach(line=line_levels, lead=lead, final=final, ctx=ctx, approaches=approaches)
            if approach is not None:
                seats[(lead, final)] = approach
            if approach is not None and on_first:
                home.add((lead, final))
    away: dict[tuple[int, int], tuple[int, int]] = {seat: a for seat, a in seats.items() if seat not in home}
    return away if away else seats


def library_close(*, line_levels: Sequence[int], ctx: SpinContext, state: MetricState, values: tuple[int, int],
                  rng: random.Random) -> list[Note] | None:
    """The close of the line *line_levels* (from the head's first note), laid from the metric *state* the chain
    ends in, on the (lead, final) cell *values* `draw_close_values` drew: [(lead level, cells), (final level,
    cells)], or None when the values no longer seat there or no seat qualifies for the drawn final degree."""
    lead_cells, final_cells = values
    assert lead_cells > 0 and final_cells > 0 and state.metre == ctx.metre, (
        f"close values {values} in {state.metre} for a {ctx.metre} line: two positive cell counts, one metre")
    if not _values_seat(state, lead_cells * ctx.unit, final_cells * ctx.unit):
        return None
    weights: dict[int, Fraction] = ending_weights(_ALL_DEGREES, ctx.opening_degree)
    degree: int = weighted_key({d: float(w) for d, w in weights.items()}, sorted(weights), rng)
    seats: dict[tuple[int, int], tuple[int, int]] = close_seats(line_levels=line_levels, ctx=ctx, degree=degree)
    if not seats:
        return None
    approach: tuple[int, int] = weighted_key(close_approaches(), sorted(set(seats.values())), rng)
    lead, final = rng.choice([seat for seat, into in seats.items() if into == approach])
    return [(lead, lead_cells), (final, final_cells)]
