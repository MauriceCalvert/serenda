"""The LITERAL-LOOP refusal of a `beat_bass` line (#528): the checker's `literal_repeat`, an ERROR kind, read through
its own finder (`checker.repetition.find_loops`, hard mode -- the authority `_check_literal_repeats` reads, L017) on
the bass as it will sound.

The moving bass is a deterministic function of the lead and the harmony, so a harmony held across bars of pulses
(Cm/17 bars 13-14: one chord, six 16ths a bar, the line sweeping its three tones) or a restated two-bar unit (C/14
bars 49-54, Bm/22 bars 71-73) made it loop one cell three times -- an ERROR no two-position search state can see.
Generators are hard on ERROR kinds (CLAUDE.md *Out of the rut*), so `gait.gait_bass_priced.priced_line` refuses a
prefix whose last note completes a loop and walks on to the next-best line.

The stream is the bass voice's: the CONTEXT (the bass the piece sounds before the span, spans and cadence stamps,
when it runs up to the span) and the prefix, each pitch the one the speller will sound (`GaitBassBeat.raised_pcs`, as
the candidates test the compass); a COMPLETE line continues into AFTER, the bass of the stamp that follows the span
(C/14: the stamp's held tonic completed the third copy). A loop must END at the stream's last note to be new: the
prefix without it was accepted. So the finder reads only from the earliest start of a periodic tail (three copies of
a period ending at the last note, extended back while the period holds); a stream with no such tail completes no
loop and is not read.
"""
from __future__ import annotations

from fractions import Fraction

from checker.repetition import _MIN_VOICE_EVENTS, find_loops   # the finder reads no shorter voice: the window keeps
from checker.repetition_scan import _MIN_LOOP_COPIES as _COPIES  # at least that many events, as the checker's voice has
from checker.repetition_scan import _MIN_PERIOD_EVENTS as _MIN_PERIOD
from common.domain import Note
from gait.gait_bass import GaitBassBeat
from gait.gait_bass_priced import Refuse

Symbol = tuple[int, Fraction]


def _tail_start(symbols: list[Symbol]) -> int | None:
    """The earliest index of a periodic tail ending at the last symbol (module docstring), or None."""
    n: int = len(symbols)
    starts: list[int] = []
    for period in range(_MIN_PERIOD, n // _COPIES + 1):
        if any(symbols[i] != symbols[i - period] for i in range(n - 1, n - 1 - (_COPIES - 1) * period, -1)):
            continue
        start: int = n - _COPIES * period
        while start > 0 and symbols[start - 1] == symbols[start - 1 + period]:
            start -= 1
        starts.append(start)
    return min(starts) if starts else None


def _sounding(beat: GaitBassBeat, pos: int) -> int:
    midi: int = beat.pos_midi(pos)
    return midi + 1 if midi % 12 in beat.raised_pcs else midi  # lawcheck: L028 pitch class of a MIDI pitch


def sounding_notes(*, beats: list[GaitBassBeat], line: list[int], voice: int) -> list[Note]:
    """The bass *line* (positions over *beats*) as the speller will sound it: the stream a later refusal reads."""
    return [Note(pitch=_sounding(b, p), onset=b.onset, duration=b.duration, voice=voice, degree=1)
            for b, p in zip(beats, line)]


def _completes(*, notes: list[Note], voice: int, metre: tuple[int, int], bar_length: Fraction) -> bool:
    """Whether the stream's last note completes a hard literal loop (module docstring)."""
    start: int | None = _tail_start([(n.pitch, n.duration) for n in notes])
    if start is None:
        return False
    last_bar: int = int(notes[-1].onset / bar_length) + 1
    window: list[Note] = notes[max(0, min(start, len(notes) - _MIN_VOICE_EVENTS)):]
    return any(w.end_bar >= last_bar for w in find_loops(
        by_voice={voice: window}, metre=metre, hard=True, open_strings=None))


def loop_refusal(*, beats: list[GaitBassBeat], context: list[Note], after: list[Note], voice: int,
                 metre: tuple[int, int], bar_length: Fraction) -> Refuse:
    """The refusal `priced_line` reads: True when the prefix's last note -- or, the line complete, a note of the
    stamp after it -- completes a hard literal loop."""
    before: list[Note] = sorted(context, key=lambda n: (n.onset, -n.pitch))
    tail: list[Note] = sorted(after, key=lambda n: (n.onset, -n.pitch))

    def refuse(line: list[int]) -> bool:
        notes: list[Note] = before + sounding_notes(beats=beats, line=line, voice=voice)
        ends: range = range(len(notes), len(notes) + (len(tail) if len(line) == len(beats) else 0) + 1)
        stream: list[Note] = notes + tail
        return any(_completes(notes=stream[:end], voice=voice, metre=metre, bar_length=bar_length) for end in ends)

    return refuse
