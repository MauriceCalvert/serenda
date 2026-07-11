"""Literal-loop scanning on a bare (pitch, duration) symbol stream -- the
low-level kernel of the repetition gate (see `checker.repetition`).

Split out from `checker.repetition` for module-size (M008): this layer knows
nothing of `Note`, voice, or bar numbering. It answers one question over a flat
symbol stream -- where does the (pitch, duration) pattern repeat a qualifying
melodic cell? -- and the parent module maps those index runs back onto notes and
warnings.

Deterministic and pure (A005/A008).
"""

from fractions import Fraction

# The repeated cell must recur at least this many times to read as a loop
# (two copies is a single restatement -- antecedent/consequent, an echo -- which
# is idiomatic, not a rut).
_MIN_LOOP_COPIES: int = 3
# Period 1 is a single reiterated / held pitch: a pedal point. Loops start at 2.
_MIN_PERIOD_EVENTS: int = 2
# The repeating cell must contain at least this many DISTINCT pitches to read as
# a melodic rut rather than an idiomatic oscillation. A pedal (1 distinct), a
# tremolo or bariolage (2 alternating pitches, e.g. BWV 1006 Preludio), a turn
# figure (3) are perpetual-motion idioms, not the "repetitive" complaint; the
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

# HARD-fault thresholds (operator ruling 2026-07-11: the same set of notes played
# IDENTICALLY 3+ times in a row is a hard fault, not merely a warning). A pedal is
# still exempt (period 1, handled by _MIN_PERIOD_EVENTS), but the idiom-sparing floors
# the WARNING gate uses are dropped: a "set of notes" is >= 2 distinct pitches, of any
# length. A broken-chord prelude is still spared because over CHANGING harmony its
# pitches change bar to bar (never a LITERAL loop); only a literally identical repeat
# bites.
_HARD_MIN_CELL_DISTINCT_PITCHES: int = 2
_HARD_MIN_CELL_BAR_FRACTION: Fraction = Fraction(0)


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
    for period in range(_MIN_PERIOD_EVENTS, max_period + 1):
        run_start: int | None = None
        for i in range(period, n + 1):
            match: bool = i < n and symbols[i] == symbols[i - period]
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
    cell_duration: Fraction = sum(
        (symbols[k][1] for k in range(start, start + period)), Fraction(0)
    )
    return cell_duration >= min_fraction * bl
