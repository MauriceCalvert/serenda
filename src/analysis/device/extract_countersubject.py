"""Bach's GENUINE countersubject windows from plain corpus rows (pure core of the countersubject-
figure mine; sg_engaging_subjects_solution.md section 4.7).

A countersubject is the line the first voice plays against the first answer -- not the lowest part
over a subject's opening bars, which is mostly an accompanying bass. Per movement:

  * voice A = the actuator whose first note sounds first (tie: the lower MIDI ordinal); voice B = the
    next actuator to start; later actuators are ignored. L = onset(B) - onset(A), and the WINDOW is
    [onset(B), onset(B) + L).
  * SKIPPED and counted by reason: fewer than two sounding actuators; L under one beat (B enters with
    A); A silent (no sounding note) for more than half the window; fewer than 3 distinct onsets of A
    in the window.
  * the countersubject (CS) is A's line, the answer B's, one note per onset, each keeping the note on
    the side AWAY from the other voice: the CS its highest and the answer its lowest when the CS lies
    above (median MIDI of every note A attacks in the window against B's, a tie counting as above),
    the reverse when below.

The population query and its 78-movement assertion are `extract_countersubject_io`'s; timing,
spelling and the beat are `extract_countersubject_streams`'; the tables are
`extract_countersubject_tables` and `extract_countersubject_motion`.
"""
from __future__ import annotations

import statistics
from fractions import Fraction

from analysis.device.countersubject_types import (
    CsCensus, CsLine, CsMovementRow, CsNote, CsNoteRow, CsWindow,
)
from analysis.device.extract_countersubject_streams import metre_of, streams_of

_MIN_CS_ATTACKS: int = 3
_VOICES: int = 2
_SILENT_SHARE_MAX: Fraction = Fraction(1, 2)
SKIP_ONE_VOICE: str = "fewer than two sounding actuators"
SKIP_EARLY_ENTRY: str = "B enters < 1 beat after A"
SKIP_SILENT: str = "A silent > half the window"
SKIP_SPARSE: str = f"fewer than {_MIN_CS_ATTACKS} CS attacks"


def _covered(notes: list[CsNote], lo: Fraction, hi: Fraction) -> Fraction:
    """How long, within [lo, hi), at least one of `notes` sounds."""
    spans = sorted((max(n.onset, lo), min(n.end, hi)) for n in notes if n.end > lo and n.onset < hi)
    total: Fraction = Fraction(0)
    reach: Fraction = lo
    for start, stop in spans:
        total += max(stop - max(start, reach), Fraction(0))
        reach = max(reach, stop)
    return total


def _line(notes: list[CsNote], *, highest: bool, t1: Fraction) -> CsLine:
    """One note per onset before t1, keeping a chordal onset's highest or lowest note."""
    chosen: dict[Fraction, CsNote] = {}
    for n in (n for n in notes if n.onset < t1):
        cur: CsNote | None = chosen.get(n.onset)
        if cur is None or (n.midi > cur.midi if highest else n.midi < cur.midi):
            chosen[n.onset] = n
    ordered: tuple[CsNote, ...] = tuple(chosen[t] for t in sorted(chosen))
    return CsLine(notes=ordered, onsets=tuple(n.onset for n in ordered))


def extract_window(row: CsMovementRow, notes: list[CsNoteRow]) -> CsWindow | str:
    """The movement's countersubject window, or the reason it is skipped."""
    metre, beat, beats_per_bar = metre_of(row)
    streams: dict[int, list[CsNote]] = streams_of(row, notes)
    if len(streams) < _VOICES:
        return SKIP_ONE_VOICE
    a_ord, b_ord = sorted(streams, key=lambda o: (streams[o][0].onset, o))[:_VOICES]
    tb: Fraction = streams[b_ord][0].onset
    length: Fraction = tb - streams[a_ord][0].onset
    if length < beat:
        return SKIP_EARLY_ENTRY
    t1: Fraction = tb + length
    if length - _covered(streams[a_ord], tb, t1) > _SILENT_SHARE_MAX * length:
        return SKIP_SILENT
    a_in: list[CsNote] = [n for n in streams[a_ord] if tb <= n.onset < t1]
    if len({n.onset for n in a_in}) < _MIN_CS_ATTACKS:
        return SKIP_SPARSE
    a_median = statistics.median(n.midi for n in a_in)
    b_median = statistics.median(n.midi for n in streams[b_ord] if tb <= n.onset < t1)
    above: bool | None = None if a_median == b_median else a_median > b_median
    return CsWindow(label=row.label, metre=metre, beat=beat, bar=Fraction(*metre),
                    beats_per_bar=beats_per_bar, tb=tb, t1=t1,
                    cs_line=_line(streams[a_ord], highest=above is not False, t1=t1),
                    ans_line=_line(streams[b_ord], highest=above is False, t1=t1))


def extract_windows(movements: list[tuple[CsMovementRow, list[CsNoteRow]]]) -> CsCensus:
    """Every movement's window, the skipped ones counted by reason."""
    windows: list[CsWindow] = []
    skipped: dict[str, int] = {}
    for row, notes in movements:
        got: CsWindow | str = extract_window(row, notes)
        if isinstance(got, str):
            skipped[got] = skipped.get(got, 0) + 1
            continue
        windows.append(got)
    return CsCensus(movements=len(movements), windows=tuple(windows), skipped=skipped)
