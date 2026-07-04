"""Repetition gate -- warn before an audition when a piece collapses into a
literal loop (operator ruling 2026-07-04).

The named nuisance: the majority of audition rejects are "repetitive after bar X"
(or "between bar X and Y"). This gate detects the ONE repetition class a
Bach-safe measure can catch without rejecting real Bach: a LITERAL loop -- a run
of note-events whose (pitch, duration) pattern repeats a short cell
`>= _MIN_LOOP_COPIES` times in a single voice, spanning `>= _MIN_LOOP_BARS` bars.

Why literal, per-voice, on the absolute (pitch, duration) plane -- grounded in a
2026-07-04 study (250 real Bach full pieces from bach.db vs 18 generated
preludes the operator flagged):

- Literal per-voice loops are near-absent in real Bach; the residue is pedal
  points and bariolage (a single reiterated pitch, period 1) which
  `_MIN_PERIOD_EVENTS` exempts. The collapsing generated tails DO contain them.
- Harmonic / figural monotony (same figure re-lit by changing harmony; a
  repeating chord progression) does NOT separate from real Bach -- Bach's own
  preludes score equal or worse on every harmonic-loop measure tried. Gating it
  would reject real Bach (the cardinal sin), so this gate deliberately does not
  attempt it.
- Fortspinnung / harmonic sequence is immune: it transposes, so the absolute
  (pitch, duration) stream is not periodic -- only the interval stream is, and
  we do not key on that.
- The rule is OR across voices, not AND: a single hand locked in an ostinato is
  audibly repetitive even while the other hand moves, so we warn on ANY voice
  that loops -- which is what the ear hears. (A genuine ground bass under a live
  surface is one such voice; in composed output, pre-performance, that is the
  defect we want surfaced, not a written-out structural repeat -- repeats are
  performance, A004.)

Deterministic and pure (A005/A008). A diagnostic: it reports, never raises and
never fixes (D008/D015). Warning tier (D012): it informs the ear before the
audition, it does not gate composition.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.domain import Note
from theory.metre import bar_length

# A voice shorter than this has too few events to establish a loop.
_MIN_VOICE_EVENTS: int = 8
# The repeated cell must recur at least this many times to read as a loop
# (two copies is a single restatement -- antecedent/consequent, an echo -- which
# is idiomatic, not a rut).
_MIN_LOOP_COPIES: int = 3
# ...and the looping span must cover at least this many bars (a one- or two-bar
# echo is not the "repetitive after bar X" complaint).
_MIN_LOOP_BARS: int = 3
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


@dataclass(frozen=True)
class RepetitionWarning:
    """One voice's literal loop: its (pitch,duration) cell of `period_events`
    events recurs `copies` times across bars `start_bar`..`end_bar` (1-based)."""
    voice:         int
    start_bar:     int
    end_bar:       int
    period_events: int
    copies:        int
    detail:        str


def find_loops_in_notes(
    notes: list[Note],
    metre: tuple[int, int],
) -> list[RepetitionWarning]:
    """Group a flat note list by voice, then detect literal loops per voice."""
    by_voice: dict[int, list[Note]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    return find_loops(by_voice=by_voice, metre=metre)


def find_loops(
    by_voice: dict[int, list[Note]],
    metre: tuple[int, int],
) -> list[RepetitionWarning]:
    """Every literal loop in the piece, one warning per maximal looping span
    per voice, ordered by (start_bar, voice).

    A voice's events are ordered by (onset, -pitch) -- a polyphonic track's
    simultaneous notes become consecutive events, so a repeated chord-block is
    still seen as a loop; no monophonic assumption is made (unlike the hard
    checker), because a .note track loaded for a pre-audition check may carry
    chords.
    """
    bl: Fraction = bar_length(metre=metre)
    assert bl > Fraction(0), f"find_loops: non-positive bar length for metre {metre}"

    warnings: list[RepetitionWarning] = []
    for voice in sorted(by_voice):
        events: list[Note] = sorted(by_voice[voice], key=lambda n: (n.onset, -n.pitch))
        warnings.extend(_voice_loops(voice=voice, events=events, bl=bl))
    warnings.sort(key=lambda w: (w.start_bar, w.voice))
    return warnings


def _bar_of(onset: Fraction, bl: Fraction) -> int:
    """1-based bar of an onset (driver.py convention: int(onset/bl) + 1)."""
    return int(onset / bl) + 1


def _voice_loops(
    voice: int,
    events: list[Note],
    bl: Fraction,
) -> list[RepetitionWarning]:
    """Literal loops in one voice's ordered event stream."""
    if len(events) < _MIN_VOICE_EVENTS:
        return []
    symbols: list[tuple[int, Fraction]] = [(n.pitch, n.duration) for n in events]
    runs: list[tuple[int, int, int]] = _literal_runs(symbols=symbols, bl=bl)
    if not runs:
        return []

    # Union the covered event indices, remembering the smallest period covering
    # each, then split into maximal contiguous index groups: one loop each.
    period_at: dict[int, int] = {}
    for start, end, period in runs:
        for k in range(start, end):
            if k not in period_at or period < period_at[k]:
                period_at[k] = period
    covered: list[int] = sorted(period_at)

    out: list[RepetitionWarning] = []
    group_start: int = covered[0]
    prev: int = covered[0]
    for idx in covered[1:] + [None]:
        if idx is not None and idx == prev + 1:
            prev = idx
            continue
        warning: RepetitionWarning | None = _group_warning(
            voice=voice, events=events, bl=bl,
            first=group_start, last=prev, period_at=period_at,
        )
        if warning is not None:
            out.append(warning)
        if idx is not None:
            group_start = idx
            prev = idx
    return out


def _group_warning(
    voice: int,
    events: list[Note],
    bl: Fraction,
    first: int,
    last: int,
    period_at: dict[int, int],
) -> RepetitionWarning | None:
    """Build a warning for one maximal covered group [first, last], or None if
    it spans fewer than `_MIN_LOOP_BARS` bars."""
    start_bar: int = _bar_of(onset=events[first].onset, bl=bl)
    end_bar: int = _bar_of(onset=events[last].onset, bl=bl)
    if end_bar - start_bar + 1 < _MIN_LOOP_BARS:
        return None
    period: int = min(period_at[k] for k in range(first, last + 1))
    copies: int = (last - first + 1) // period
    detail: str = (
        f"voice {voice} loops a {period}-event cell {copies}x across bars "
        f"{start_bar}-{end_bar} (literal pitch+duration repeat)"
    )
    return RepetitionWarning(
        voice=voice, start_bar=start_bar, end_bar=end_bar,
        period_events=period, copies=copies, detail=detail,
    )


def _literal_runs(
    symbols: list[tuple[int, Fraction]],
    bl: Fraction,
) -> list[tuple[int, int, int]]:
    """Every maximal run whose (pitch,duration) symbol stream has period `p`
    (`_MIN_PERIOD_EVENTS <= p <= _MAX_PERIOD_EVENTS`) sustained for at least
    `_MIN_LOOP_COPIES` full copies AND whose cell qualifies as a melodic
    gesture. Returns (start_index, end_index, period), end exclusive.
    O(n * _MAX_PERIOD_EVENTS)."""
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
) -> bool:
    """True if the repeating cell is a melodic gesture worth flagging: enough
    distinct pitches to be more than a pedal / tremolo / oscillation
    (`_MIN_CELL_DISTINCT_PITCHES`), AND long enough to be a whole gesture rather
    than a sub-beat chord-sustaining arpeggiation (`_MIN_CELL_BAR_FRACTION`)."""
    distinct: set[int] = {symbols[k][0] for k in range(start, start + period)}
    if len(distinct) < _MIN_CELL_DISTINCT_PITCHES:
        return False
    cell_duration: Fraction = sum(
        (symbols[k][1] for k in range(start, start + period)), Fraction(0)
    )
    return cell_duration >= _MIN_CELL_BAR_FRACTION * bl
