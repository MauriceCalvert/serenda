"""Repetition gate -- warn before an audition when a piece collapses into a
literal loop (operator ruling 2026-07-04).

The named nuisance: the majority of audition rejects are "repetitive after bar X"
(or "between bar X and Y"). This gate detects the ONE repetition class a
Bach-safe measure can catch without rejecting real Bach: a LITERAL loop -- a run
of note-events whose (pitch, duration) pattern repeats a short cell
`>= _MIN_LOOP_COPIES` times (see `checker.repetition_scan`) in a single voice,
spanning `>= _MIN_LOOP_BARS` bars.

Why literal, per-voice, on the absolute (pitch, duration) plane -- grounded in a
2026-07-04 study (250 real Bach full pieces from bach.db vs 18 generated
preludes the operator flagged):

- Literal per-voice loops are near-absent in real Bach; the residue is pedal
  points (a single reiterated pitch, period 1), which `_MIN_PERIOD_EVENTS` (in
  `checker.repetition_scan`) exempts, and the bowed BARIOLAGE over an open-string
  pedal (a cell of period >= 2 re-striking an open string on one onset of every
  beat -- BWV 1006/1 bars 16-28, 1007/1 bars 31-33), which the hard gate would
  call a loop and which P1 (`checker.repetition_pedal`, D019) exempts for an
  unaccompanied bowed line, judged per run before the union below. The collapsing
  generated tails DO contain them. Re-measured 2026-09-21 over all 1221
  `corpus/samples/bach` openings: 10 flagged, 0.8%, and the residue is NOT only
  pedals and bariolage -- it is continuo ostinati (BWV 1014/3, 979/1, 997/1,
  978/1), canon grounds (BWV 1074, 1076, 1078, 1087, the Peasant Cantata) and
  ONE repeated ritornello figure in the TOP voice (BWV 972/1, voice 1 at mean
  pitch 76.8 over a bass at 56.8, an 8-event cell 3x across bars 4-7). That last
  is the figure rut this gate exists for, sounded by Bach in the leading line.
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
- And ROLE-BLIND, deliberately: no voice is spared for being the bass, the
  lowest line, or a declared ground. Finding #0351 proposed sparing a voice the
  PLAN declares a ground and was closed `wontfix` (2026-09-21, see
  `workflow/findings/archive/`): nothing declares one. `GeneratorSpec.material
  == "cantus"` is the only ground declaration the system has, it is written in
  two constructors and read by none, `data/cantus/` does not exist, no preset
  sets it and no genre is a ground-bass form -- so no composable piece HAS a
  ground for the gate to cry wolf on. Reopen the question when a ground-bass
  genre exists; until then a heuristic guessing which voice is a ground would be
  a fixer (D008) and a fallback, and the falsifiable guard on that is
  `repetition_test.check_looping_voice_is_flagged_in_either_register`.

Deterministic and pure (A005/A008). A diagnostic: it reports, never raises and
never fixes (D008/D015). Warning tier (D012): it informs the ear before the
audition, it does not gate composition.
"""

from dataclasses import dataclass
from fractions import Fraction

from checker.repetition_pedal import pedal_exempt
from checker.repetition_scan import _HARD_OSCILLATION_MAX_DISTINCT, literal_runs
from common.domain import Note
from theory.metre import bar_length

# A voice shorter than this has too few events to establish a loop.
_MIN_VOICE_EVENTS: int = 8
# ...and the looping span must cover at least this many bars (a one- or two-bar
# echo is not the "repetitive after bar X" complaint). P1's pedal chain is held to the
# same floor (`_voice_loops` passes it to `checker.repetition_pedal.pedal_exempt`).
_MIN_LOOP_BARS: int = 3
# The HARD gate (operator's 3-in-a-row rule) needs no minimum span for a real
# FIGURE: three identical copies IS the fault, whatever the bars covered.
_HARD_MIN_LOOP_BARS: int = 1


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
    hard: bool = False,
) -> list[RepetitionWarning]:
    """Group a flat note list by voice, then detect literal loops per voice. No open strings
    are known here (a `.note` names no instrument), so P1 exempts nothing."""
    return find_loops(by_voice=notes_by_voice(notes=notes), metre=metre, hard=hard, open_strings=None)


def notes_by_voice(*, notes: list[Note]) -> dict[int, list[Note]]:
    """Every note under its voice, in the order given, chords intact: a co-onset member is kept,
    never collapsed to a head (unlike `theory.voice_line.voice_lines`). The one grouping the
    repetition readers share -- this gate and the repeat-run law (`checker.piece_checker_repeat_runs`)."""
    by_voice: dict[int, list[Note]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    return by_voice


def find_loops(
    by_voice: dict[int, list[Note]],
    metre: tuple[int, int],
    hard: bool = False,
    *,
    open_strings: dict[int, frozenset[int]] | None,
) -> list[RepetitionWarning]:
    """Every literal loop in the piece, one warning per maximal looping span
    per voice, ordered by (start_bar, voice).

    `open_strings` maps a voice to the open strings P1 reads (`checker.repetition_pedal`):
    a run that voice sounds as an open-string pedal bariolage is exempt. A voice absent
    from it, or None, is judged without P1. The CALLER scopes it -- the piece checker
    passes an unaccompanied bowed line's alone (`_check_literal_repeats`).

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
        warnings.extend(_voice_loops(
            voice=voice, events=events, metre=metre, hard=hard,
            open_strings=None if open_strings is None else open_strings.get(voice)))
    warnings.sort(key=lambda w: (w.start_bar, w.voice))
    return warnings


def _bar_of(onset: Fraction, bl: Fraction) -> int:
    """1-based bar of an onset (driver.py convention: int(onset/bl) + 1)."""
    return int(onset / bl) + 1


def _voice_loops(
    *,
    voice: int,
    events: list[Note],
    metre: tuple[int, int],
    hard: bool,
    open_strings: frozenset[int] | None,
) -> list[RepetitionWarning]:
    """Literal loops in one voice's ordered event stream. Each literal run is judged
    for P1 BEFORE the union (`checker.repetition_pedal`): an exempt run never reaches
    it, so it can neither report nor lengthen a neighbour's span."""
    if len(events) < _MIN_VOICE_EVENTS:
        return []
    bl: Fraction = bar_length(metre=metre)
    symbols: list[tuple[int, Fraction]] = [(n.pitch, n.duration) for n in events]
    runs: list[tuple[int, int, int]] = [
        run for run in literal_runs(symbols=symbols, bl=bl, hard=hard)
        if open_strings is None or not pedal_exempt(
            events=events, run=run, metre=metre, open_strings=open_strings,
            min_bars=_MIN_LOOP_BARS)]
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
            first=group_start, last=prev, period_at=period_at, hard=hard, runs=runs,
        )
        if warning is not None:
            out.append(warning)
        if idx is not None:
            group_start = idx
            prev = idx
    return out


def _one_cell_drones(*, events: list[Note], runs: list[tuple[int, int, int]], first: int, last: int,
                     bl: Fraction) -> bool:
    """Whether a low-distinct group [first, last] (its first cell a 2-pitch bariolage / drum / tremolo) is a DRONE:
    one of its own runs a real figure (> `_HARD_OSCILLATION_MAX_DISTINCT` pitches), or one run -- one cell, a run
    being maximal -- sounding for `_MIN_LOOP_BARS` bars. The ruling spares an oscillation unless it drones that long
    (operator 2026-07-12, #0158); a MOVING oscillation, a new pair of pitches on every chord, is contiguous runs of
    DIFFERENT cells, which the union joins into one group without their ever droning (toccata_prelude D/52, BWV
    875's cell: a 2-pitch tremolo, one pair a bar, read as one 21-copy loop over bars 1-7)."""
    inside = [(s, e, p) for s, e, p in runs if first <= s and e - 1 <= last]
    return any(len({events[k].pitch for k in range(s, s + p)}) > _HARD_OSCILLATION_MAX_DISTINCT
               or _bar_of(onset=events[e - 1].onset, bl=bl) - _bar_of(onset=events[s].onset, bl=bl) + 1 >= _MIN_LOOP_BARS
               for s, e, p in inside)


def _min_loop_bars(
    events: list[Note], first: int, period: int, hard: bool,
) -> int:
    """The span floor a loop must reach to count. The WARNING gate always needs
    `_MIN_LOOP_BARS`. The HARD gate catches a real FIGURE (> `_HARD_OSCILLATION_MAX_
    DISTINCT` distinct pitches in its cell) at any span, but spares a genuine
    low-distinct 2-pitch oscillation (bariolage / drum / tremolo) unless it drones
    for `_MIN_LOOP_BARS` bars (operator ruling 2026-07-12)."""
    if not hard:
        return _MIN_LOOP_BARS
    distinct: int = len({events[k].pitch for k in range(first, first + period)})
    return _MIN_LOOP_BARS if distinct <= _HARD_OSCILLATION_MAX_DISTINCT else _HARD_MIN_LOOP_BARS


def _group_warning(
    voice: int,
    events: list[Note],
    bl: Fraction,
    first: int,
    last: int,
    period_at: dict[int, int],
    hard: bool,
    runs: list[tuple[int, int, int]],
) -> RepetitionWarning | None:
    """Build a warning for one maximal covered group [first, last], or None if it
    spans fewer bars than its (mode- and distinctness-dependent) floor requires, or is
    a hard-gate oscillation none of whose runs drones (`_one_cell_drones`)."""
    start_bar: int = _bar_of(onset=events[first].onset, bl=bl)
    end_bar: int = _bar_of(onset=events[last].onset, bl=bl)
    period: int = min(period_at[k] for k in range(first, last + 1))
    floor: int = _min_loop_bars(events=events, first=first, period=period, hard=hard)
    if end_bar - start_bar + 1 < floor:
        return None
    if hard and floor == _MIN_LOOP_BARS and not _one_cell_drones(
            events=events, runs=runs, first=first, last=last, bl=bl):
        return None
    copies: int = (last - first + 1) // period
    detail: str = (
        f"voice {voice} loops a {period}-event cell {copies}x across bars "
        f"{start_bar}-{end_bar} (literal pitch+duration repeat)"
    )
    return RepetitionWarning(
        voice=voice, start_bar=start_bar, end_bar=end_bar,
        period_events=period, copies=copies, detail=detail,
    )
