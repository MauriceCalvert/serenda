"""Literal-loop scanning on a bare (pitch, duration) symbol stream -- the
low-level kernel of the repetition gate (see `checker.repetition`).

Split out from `checker.repetition` for module-size (M008): this layer knows
nothing of `Note`, voice, or bar numbering. It answers one question over a flat
symbol stream -- where does the (pitch, duration) pattern repeat a qualifying
melodic cell? -- and the parent module maps those index runs back onto notes and
warnings.

Deterministic and pure (A005/A008).
"""

from collections.abc import Iterator
from fractions import Fraction

import numpy as np

# The repeated cell must recur at least this many times to read as a loop
# (two copies is a single restatement -- antecedent/consequent, an echo -- which
# is idiomatic, not a rut).
_MIN_LOOP_COPIES: int = 3
# Period 1 is a single reiterated / held pitch: a pedal point. Loops start at 2.
_MIN_PERIOD_EVENTS: int = 2
# The repeating cell must contain at least this many DISTINCT pitches to read as
# a melodic rut rather than an idiomatic oscillation. A pedal (1 distinct), a
# tremolo or bariolage (2 alternating pitches), a turn figure (3) are perpetual-
# motion idioms, not the "repetitive" complaint -- for this WARNING floor. The
# HARD floor below drops it, so there BWV 1006/1's bariolage over the open E5
# (bars 16-28) IS a literal loop, and it is spared by P1 instead, the open-string
# pedal of an unaccompanied bowed line (`checker.repetition_pedal`, D019); the
# operator's flagged loops are 14-event cells of ~9 distinct pitches. This is
# also what keeps a broken-chord prelude honest: BWV 846 repeats an arpeggio
# SHAPE over changing harmony, so its pitches change bar to bar and it is never
# a literal loop -- but a literal loop of a genuine figure has many distinct
# pitches, so the threshold bites the ruts and spares the idioms.
_MIN_CELL_DISTINCT_PITCHES: int = 4
# ...and the cell must span at least this fraction of a bar: a whole melodic
# gesture looping, not a sub-beat arpeggiation. Chord-sustaining figuration
# (a beat of broken chord re-struck to hold a harmony -- the BWV 846 / Italian
# Concerto idiom) uses cells a quarter to a half bar long; a rut loops a
# bar-scale figure. The operator's flagged loops are ~7/8-bar cells. Measured
# against 250 real Bach pieces, 3/4 bar cleanly parts the ruts from the idiom.
_MIN_CELL_BAR_FRACTION: Fraction = Fraction(3, 4)
# Cap the loop period so cost is O(events * _MAX_PERIOD_EVENTS), not O(events^2),
# and because a "rut" is a short/medium cell, not a piece-length reprise.
_MAX_PERIOD_EVENTS: int = 256
_BATCH_MIN_EVENTS: int = 128

# HARD-fault thresholds (operator ruling 2026-07-11: the same set of notes played
# IDENTICALLY 3+ times in a row is a hard fault, not merely a warning). A pedal is
# still exempt (period 1, handled by _MIN_PERIOD_EVENTS), and an open-string pedal
# bariolage by P1 downstream (`checker.repetition._voice_loops`), but the idiom-sparing floors
# the WARNING gate uses are dropped: a "set of notes" is >= 2 distinct pitches, of any
# length. A broken-chord prelude is still spared because over CHANGING harmony its
# pitches change bar to bar (never a LITERAL loop); only a literally identical repeat
# bites.
_HARD_MIN_CELL_DISTINCT_PITCHES: int = 2
_HARD_MIN_CELL_BAR_FRACTION: Fraction = Fraction(0)

# ...but a genuine 2-pitch OSCILLATION -- a bariolage, an octave drum, a tremolo:
# a low-distinct perpetual-motion idiom, not a melodic rut -- is spared under the
# hard gate UNLESS it drones across a multi-bar span (operator ruling 2026-07-12,
# #0158). A cell with more than this many distinct pitches is a real figure and
# stays caught at any span (the original 3-pitch arpeggio-rut the hard gate was
# built for is 3 distinct, so it is unaffected); a cell at or below it must span
# `checker.repetition._MIN_LOOP_BARS` bars to count. The pedal (1 distinct) is already exempt upstream.
_HARD_OSCILLATION_MAX_DISTINCT: int = 2
LOOP_MIN_BARS: int = 3
_FIGURE_MIN_LOOP_BARS: int = 1


def hard_loop_bars(*, distinct_pitches: int) -> int:
    """Minimum onset-bar span for a qualifying hard repeat cell."""
    return LOOP_MIN_BARS if distinct_pitches <= _HARD_OSCILLATION_MAX_DISTINCT else _FIGURE_MIN_LOOP_BARS


def literal_runs(
    symbols: list[tuple[int, Fraction]],
    bl: Fraction,
    hard: bool = False,
) -> list[tuple[int, int, int]]:
    """Every maximal run whose (pitch,duration) symbol stream has period `p`
    (`_MIN_PERIOD_EVENTS <= p <= _MAX_PERIOD_EVENTS`) sustained for at least
    `_MIN_LOOP_COPIES` full copies AND whose cell qualifies. `hard` (the operator's
    3-in-a-row rule) drops the idiom-sparing distinct-pitch / bar-fraction floors,
    keeping only the pedal exemption. Returns (start_index, end_index, period), end
    exclusive. O(n * _MAX_PERIOD_EVENTS)."""
    min_distinct: int = _HARD_MIN_CELL_DISTINCT_PITCHES if hard else _MIN_CELL_DISTINCT_PITCHES
    min_fraction: Fraction = _HARD_MIN_CELL_BAR_FRACTION if hard else _MIN_CELL_BAR_FRACTION
    n: int = len(symbols)
    max_period: int = min(_MAX_PERIOD_EVENTS, n // _MIN_LOOP_COPIES)
    runs: list[tuple[int, int, int]] = []
    ids: dict[tuple[int, Fraction], int] = {}
    encoded = [ids.setdefault(symbol, len(ids)) for symbol in symbols]
    if n >= _BATCH_MIN_EVENTS:
        for start, end, period in _batch_runs(encoded, max_period):
            if _cell_qualifies(symbols, start, period, bl, min_distinct, min_fraction):
                runs.append((start, end, period))
        return runs
    for period in range(_MIN_PERIOD_EVENTS, max_period + 1):
        run_start: int | None = None
        for i in range(period, n + 1):
            match: bool = i < n and encoded[i] == encoded[i - period]
            if match:
                if run_start is None:
                    run_start = i - period
                continue
            if run_start is not None:
                if (
                    i - run_start >= _MIN_LOOP_COPIES * period
                    and _cell_qualifies(
                        symbols=symbols, start=run_start, period=period, bl=bl,
                        min_distinct=min_distinct, min_fraction=min_fraction,
                    )
                ):
                    runs.append((run_start, i, period))
                run_start = None
    return runs


def _batch_runs(encoded: list[int], max_period: int) -> Iterator[tuple[int, int, int]]:
    """The scalar scan's maximal runs, in period and onset order."""
    ids = np.asarray(encoded)
    for period in range(_MIN_PERIOD_EVENTS, max_period + 1):
        mismatches = np.flatnonzero(ids[period:] != ids[:-period])
        boundaries = np.concatenate(([-1], mismatches, [len(ids) - period]))
        found = np.flatnonzero(np.diff(boundaries) - 1 >= (_MIN_LOOP_COPIES - 1) * period)
        for at in found:
            yield int(boundaries[at] + 1), int(boundaries[at + 1] + period), period


def _cell_qualifies(
    symbols: list[tuple[int, Fraction]],
    start: int,
    period: int,
    bl: Fraction,
    min_distinct: int,
    min_fraction: Fraction,
) -> bool:
    """True if the repeating cell qualifies: at least `min_distinct` distinct pitches
    (a pedal / oscillation has fewer), AND at least `min_fraction` of a bar long. The
    WARNING gate passes the idiom-sparing floors; the HARD gate passes the relaxed ones
    (module docstring)."""
    distinct: set[int] = {symbols[k][0] for k in range(start, start + period)}
    if len(distinct) < min_distinct:
        return False
    if not min_fraction:
        return True
    cell_duration: Fraction = sum(
        (symbols[k][1] for k in range(start, start + period)), Fraction(0)
    )
    return cell_duration >= min_fraction * bl


def figure_loop_span(*, period: int) -> int:
    """How many symbols a hard loop of *period* occupies: `_MIN_LOOP_COPIES` copies of its cell."""
    return _MIN_LOOP_COPIES * period


def figure_loop_periods(*, length: int) -> range:
    """Every cell period a stream of *length* symbols can hold a hard loop of (empty when none)."""
    return range(_MIN_PERIOD_EVENTS, length // _MIN_LOOP_COPIES + 1)


def closes_figure_loop(*, symbols: list[tuple[int, Fraction]], period: int) -> bool:
    """Whether the stream's LAST `figure_loop_span(period)` (pitch, duration) symbols are identical
    copies of ONE cell of *period* symbols holding more than `_HARD_OSCILLATION_MAX_DISTINCT`
    pitches -- a FIGURE, which the hard gate calls an error at any span (`literal_runs(hard=True)`
    with `checker.repetition._min_loop_bars`). The one definition a solver reads to refuse writing the loop the checker
    would fault (episode.solver_path_history, episode_renderer_v2.md S4.6a). A two-pitch oscillation
    counts only across `checker.repetition._MIN_LOOP_BARS` bars and a pedal not at all: those stay the checker's."""
    assert period >= _MIN_PERIOD_EVENTS, (
        f"a loop period of {period} is under the {_MIN_PERIOD_EVENTS}-event floor the checker "
        f"scans (a period of one is a pedal, exempt)")
    span: int = figure_loop_span(period=period)
    if len(symbols) < span:
        return False
    tail: list[tuple[int, Fraction]] = symbols[-span:]
    if any(tail[i] != tail[i - period] for i in range(period, span)):
        return False
    return len({pitch for pitch, _duration in tail[:period]}) > _HARD_OSCILLATION_MAX_DISTINCT
