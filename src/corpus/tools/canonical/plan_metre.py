"""A movement's metre and key (E13). Pure.

Metre and key are MOVEMENT facts, and the catalogue is canonical for them -- but only
where it speaks. It speaks for 24 movements of the corpus, because its `time_sig` comes
from Humdrum kern editions and covers a fraction of what the corpus holds; the MIDI
fills the rest, and `metre_authority` records which, so no consumer has to guess what it
is reading. A WORK-level catalogue value is an aggregate over every digitised movement
of the BWV and is never read here: the catalogue file names those columns
`*_aggregate`, so the mistake is not available.

TEMPO IS DROPPED, ENTIRE. 111,497 events, 59 per file, 736 distinct values in one file,
changing inside 82% of movements, with 988 instants where two tracks state different
tempi at once. That is rubato and ritardandi painted in by a sequencer -- the same
species as control_change and pitch_bend, and it goes with them.

KEY DOES NOT CHANGE AND IS NOT MODELLED. Only 29 movements show a change and 23 of them
involve C major, which is a sequencer resetting to zero accidentals rather than a
modulation; the loader ignores a mid-movement reset to C.

A NUMERATOR-1 SIGNATURE IS AN ANACRUSIS MARKER, NOT A METRE (finding 0220). Measured on
the raw bytes: BWV711 states `1/4` at tick 0 and `3/4` at tick 192, one crotchet later
at ppq 192 -- the sequencer wrote the pickup bar as its own short bar. Corpus-wide, 269
of the 285 such events with a successor (94.4%) are followed by a real metre exactly one
such bar later. The events are given data and are read faithfully; what may not happen
is a movement taking one as its metre, which is how 74 movements came to serve an
Allemande in 1/16.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from corpus.tools.canonical.canonical_constants import METRE_MIN_NUMERATOR
from corpus.tools.canonical.midi_load.load_rows import KeySigRow, TimeSigRow

_SINGLE_METRE = re.compile(r"^\s*(\d+)\s*/\s*(\d+)\s*$")
_KEY_RESET = "C"
# A whole note is four quarters; a bar of num/den is num of them. Guard on the bar walk in
# `notated_origin` -- a corpus movement is under 2,000 bars, so anything past this is a
# malformed metre stream rather than long music (L011: a while loop needs a ceiling).
_QUARTERS_PER_WHOLE = 4
_MAX_BARS_WALKED = 100_000


@dataclass(frozen=True)
class MetrePlan:
    time_num: int | None
    time_den: int | None
    authority: str                              # 'catalogue' | 'midi' | 'none'
    key_sig: str | None
    changes: tuple[tuple[int, int, int], ...]   # (at_tick, num, den), after the start
    # The movement's NOTATED start: the bar line at or before its window, not its first
    # sounding note (#0225). Decided HERE because it cannot be recovered later -- the window
    # boundary is discarded after planning and the numerator-1 anacrusis markers are filtered
    # out below, so by quantise time nothing survives that could tell a pickup from a downbeat.
    origin_tick: int = 0


def bar_ticks(*, num: int, den: int, ppq: int) -> int:
    """One bar of num/den in ticks. Exact: a metre the tick grid cannot express is a fault to
    report, not a rounding to absorb."""
    numerator = _QUARTERS_PER_WHOLE * ppq * num
    assert numerator % den == 0, (
        f"a bar of {num}/{den} is not a whole number of ticks at ppq {ppq} "
        f"({numerator}/{den}); the file's grid cannot express its own metre")
    return numerator // den


def _bar_line_at_or_before(*, events: list, target: int, ppq: int) -> int | None:
    """The greatest bar line at or before `target`, or None where no signature governs it.

    Numerator-1 signatures are counted HERE, unlike everywhere else. `plan_metre` filters them
    out because an anacrusis is not a metre (#0220) -- but it IS a bar, and a short one, so
    counting it is exactly what puts the following bar line on the real downbeat.
    """
    if not events or events[0].at_tick > target:
        return None
    cursor: int = events[0].at_tick
    index: int = 0
    for _ in range(_MAX_BARS_WALKED):
        while index + 1 < len(events) and events[index + 1].at_tick <= cursor:
            index += 1
        step = bar_ticks(num=events[index].num, den=events[index].den, ppq=ppq)
        if cursor + step > target:
            return cursor
        cursor += step
    raise AssertionError(
        f"walked {_MAX_BARS_WALKED} bars from tick {events[0].at_tick} without reaching "
        f"{target}: the time-signature stream is malformed, not the music long")


def notated_origin(*, time_sigs: tuple[TimeSigRow, ...], tick_lo: int, ppq: int) -> int:
    """The tick of the bar line at or before `tick_lo` -- where the movement's WINDOW is
    notated to begin, which is not where it first sounds.

    `MIN(onset_tick)` is the first NOTE, and that is the notated downbeat only when the
    movement opens on the beat with no rest. Where it does not -- an upbeat, a leading rest, a
    window boundary inside a combined file -- anchoring on it rotates every bar and beat in the
    movement by that offset, silently, and a note notated on beat 2 is stored as beat 1
    (#0225). Measured over the 3/4 sarabandes and menuets: 6 of 59 movements start off the bar
    line, by a whole number of beats or a clean fraction of one -- an upbeat, not noise.

    Where no signature is in force at `tick_lo`, `tick_lo` is returned: no metre means no bar
    lines to align to, and bar/beat are withheld for that movement anyway.

    This is the WINDOW's bar line, not the music's: see `music_origin`.
    """
    line = _bar_line_at_or_before(
        events=sorted(time_sigs, key=lambda row: row.at_tick), target=tick_lo, ppq=ppq)
    return tick_lo if line is None else line


def music_origin(*, time_sigs: tuple[TimeSigRow, ...], tick_lo: int,
                 first_onset: int | None, ppq: int) -> int:
    """Where the movement's MUSIC is notated to begin: the bar line of the bar its first note
    falls in, which skips any whole leading bar that sounds nothing at all (#0242).

    `notated_origin` alone anchors on the window, and for a single-movement file that window
    starts at the FILE's tick 0. A sequencer writing a count-in bar therefore has that bar
    absorbed into the music, and every bar number in the movement runs one high. Measured on
    the 2026-08-01 corpus: 541 of 1,242 metred preferred movements, 426 of them landing on the
    second bar line EXACTLY -- which is not a population of opening rests.

    The corpus falsifies itself, so this is not an appeal to the printed score. Of 463
    (work, ordinal) groups holding more than one reading, **269 have one reading leading a full
    bar while a sibling does not**, and 228 of those 269 open on the same pitch -- the same
    music, encoded twice, one of them a bar late. Applying this rule takes those 228 from
    **0 agreeing on the lead to 182**. The residue is edition difference (one score writes a
    pickup the other absorbs), not something this rule causes. It also restores BWV 855's fugue
    to the 42 bars measured by hand from the printed score.

    IT IS NOT #0225 REGRESSING, and the distinction is the whole safety argument. #0225's
    defect was anchoring ON the first note, which rotates the grid by an arbitrary fraction of a
    bar so a note notated on beat 2 is stored as beat 1. This advances by WHOLE BARS only, so
    every note keeps its position within its bar and only the bar's NUMBER changes. That is why
    BWV 772's `1 bar + 1 semiquaver` becomes `1 semiquaver` -- the count-in goes, the upbeat
    Bach writes survives exactly.

    What it gives up: a movement that genuinely opens with a whole bar of rest in EVERY part
    would be numbered a bar early. No such movement was found. The 83 groups where two source
    families both wrote a leading bar mostly disagree about the sub-bar remainder while agreeing
    about the whole bar, which is the signature of a shared export convention rather than of
    shared music -- and a keyboard piece that opens on a bar of total silence is not a thing the
    repertoire does.
    """
    events = sorted(time_sigs, key=lambda row: row.at_tick)
    window = _bar_line_at_or_before(events=events, target=tick_lo, ppq=ppq)
    if window is None or first_onset is None:
        return tick_lo if window is None else window
    started = _bar_line_at_or_before(events=events, target=first_onset, ppq=ppq)
    assert started is not None and started >= window, (
        f"the bar line before the first note ({started}) is before the bar line before the "
        f"window ({window}); the note sounds outside the movement it was assigned to")
    return started


def catalogue_metre(time_sig: str | None) -> tuple[int, int] | None:
    """A catalogue movement's metre, or None where it states none or several.

    A value reading `3/4; 4/4` is a SUMMARY, not a metre. 40 of the 216 movement-level
    values hold more than one, and taking the first would turn a summary into a claim.
    """
    if not time_sig:
        return None
    found = _SINGLE_METRE.match(time_sig)
    if found is None:
        return None
    num, den = int(found.group(1)), int(found.group(2))
    return None if num < METRE_MIN_NUMERATOR else (num, den)


def _in_force(rows: list, *, tick_lo: int):
    """The row governing tick_lo: greatest at_tick <= tick_lo, ties to the LAST stated
    in file order (MIDI semantics). None where the file states nothing before it -- never
    a default."""
    before = [r for r in rows if r.at_tick <= tick_lo]
    if not before:
        return None
    return max(before, key=lambda r: (r.at_tick, r.number, r.seq))


def plan_metre(*, time_sigs: tuple[TimeSigRow, ...], key_sigs: tuple[KeySigRow, ...],
               tick_lo: int, tick_hi: int, ppq: int, first_onset: int | None,
               from_catalogue: tuple[int, int] | None) -> MetrePlan:
    # The origin is computed from the UNFILTERED stream, before the numerator-1 rows are
    # dropped below: an anacrusis is not a metre but it IS a bar, and counting it is what puts
    # the next bar line on the real downbeat (#0225). It then skips any whole leading bar that
    # sounds nothing, which is a sequencer's count-in and not the music (#0242).
    origin = music_origin(time_sigs=time_sigs, tick_lo=tick_lo,
                          first_onset=first_onset, ppq=ppq)
    real = [r for r in time_sigs if r.num >= METRE_MIN_NUMERATOR]
    keys = [k for k in key_sigs if not k.key.startswith(_KEY_RESET) or k.at_tick <= tick_lo]
    key_row = _in_force(keys, tick_lo=tick_lo)
    # The movement's metre is the one in force at its NOTATED ORIGIN (dcml_programme.md S3,
    # 2026-10-08), which lies AFTER the window start wherever `music_origin` skipped a leading bar
    # that sounds nothing. Read at the window start instead, a file stating only an anacrusis
    # marker there carried no metre at all (14 preferred movements), and one stating a
    # sequencer's default 4/4 ahead of its real metre carried 4/4 as its header (BWV 78/1,
    # 248/4, 1060/2, 661/1). Where the origin is at or before the window start, nothing moves.
    anchor = max(tick_lo, origin)
    start = _in_force(real, tick_lo=anchor)
    inside = sorted({(r.at_tick, r.num, r.den) for r in real
                     if anchor < r.at_tick < tick_hi})
    changes: list[tuple[int, int, int]] = []
    current = (start.num, start.den) if start is not None else None
    for at_tick, num, den in inside:
        if (num, den) == current:
            continue
        changes.append((at_tick, num, den))
        current = (num, den)
    if from_catalogue is not None:
        return MetrePlan(time_num=from_catalogue[0], time_den=from_catalogue[1],
                         authority="catalogue",
                         key_sig=None if key_row is None else key_row.key,
                         changes=tuple(changes), origin_tick=origin)
    if start is None:
        return MetrePlan(time_num=None, time_den=None, authority="none",
                         key_sig=None if key_row is None else key_row.key,
                         changes=tuple(changes), origin_tick=origin)
    return MetrePlan(time_num=start.num, time_den=start.den, authority="midi",
                     key_sig=None if key_row is None else key_row.key,
                     changes=tuple(changes), origin_tick=origin)
