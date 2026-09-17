"""The closing WINDOW of a Bach final: sounding lengths, the clip, and the final-chord hold.

Split from extract_bach_finals for M008. Pure functions over rows already read from the corpus;
no I/O. See extract_bach_finals.py for how they compose into a vocabulary entry, and finding
#0347 for why a note's SOUNDING length is not its inter-onset interval.
"""

from bach_finals_features import WINDOW_BARS
from common.currency import currency_class


def sounding_rows(rows: list, bar_whole: float) -> list:
    """(actuator, offset, duration, midi), with the FINAL CHORD restored (#0347).

    ``vNoteStrict.Duration`` is the inter-onset interval and is NULL wherever ``durationDoubt`` is
    set -- 399068 of the 2007005 notes in Bach's final-cadence movements, 20%. Filtering those out
    (what this miner did) did not shorten them, it DELETED them: in BWV 528, BWV 1000 and BWV 543
    EVERY voice of the final chord carries a doubtful duration, so the closing window was built with
    the final sonority missing and the stored close landed on whatever sounded before it.

    A doubtful note is re-admitted only where its absence is that defect -- when it belongs to the
    FINAL CHORD, i.e. it is still sounding at the movement's last onset. Its gate answers only that
    yes/no question and is never stored as a length: a MIDI gate is a release time, not notation, and
    storing one puts an off-grid duration into the window that `is_dyadic` then rejects outright
    (measured: doing so cost 305 of the 537 gestures). The stored length is notational -- a bar,
    which `_hold_final_chord` then normalises to the window end, so every duration stays dyadic.

    Doubtful notes elsewhere in the movement stay excluded, exactly as before: their IOI is truncated
    rather than undefined, and rescuing them is a different question from this finding's.
    """
    # Over EVERY row: offsets are never NULL, and where the whole final chord is doubtful (BWV 528,
    # BWV 1000) a last onset taken from the reliable notes alone would point BEFORE that chord.
    last_onset: float = max((float(o) for _a, o, _d, _m, _ot, _rt, _p in rows), default=0.0)
    out: list = []
    for actuator, offset, duration, midi, onset_tick, release_tick, ppq in rows:
        if duration is not None:
            out.append((int(actuator), float(offset), float(duration), int(midi)))
            continue
        assert release_tick is not None and onset_tick is not None, (
            f"note on actuator {actuator} at offset {offset} has neither a Duration nor a "
            f"release_tick, so it cannot be placed at all -- the corpus build is wrong")
        sounds_at_close: bool = float(offset) + (release_tick - onset_tick) / (ppq * 4) >= last_onset
        if sounds_at_close:
            # It sounds THROUGH the close -- which is why it is re-admitted -- so it sounds until
            # the end. Length runs to the movement's last bar end, not one bar from its own onset:
            # a note sustaining in from earlier would otherwise stop before the final chord it is
            # being restored for, leaving a spurious short note mid-window.
            out.append((int(actuator), float(offset),
                        round(last_onset + bar_whole - float(offset), 6), int(midi)))
    return out


def window_start(rows: list, bar_whole: float) -> float:
    """Where the closing window opens: WINDOW_BARS bars before the last sounding note ends."""
    return max(o + d for _a, o, d, _m in rows) - WINDOW_BARS * bar_whole


def body_currency(rows: list, bar_whole: float) -> str | None:
    """The `common.currency` class of a movement's BODY -- every sounding note that starts before
    the closing window, the music the final closes -- or None for a movement with nothing before its
    window. The running-final draw admits a final only for a piece running in this currency
    (`cadence.finals_surface`). The close's own motion is NOT stored: it is judged at the draw on the
    lines a piece actually stamps, which a whole-window measure cannot see."""
    start: float = window_start(rows, bar_whole)
    body: list[float] = [d for _a, o, d, _m in rows if o < start]
    return currency_class(body) if body else None


def actuated_window(rows: list, bar_whole: float) -> list:
    """The last WINDOW_BARS bars as (actuator, onset, duration, midi), each sustained-in note clipped
    to the window start so the gesture is exactly that span (onsets normalise into it).

    A voice sounding at the window's LAST attack is then held to the window end (#0347): a final
    cadence is held, and a MIDI gate that lifts early is a performance artefact, not the notation --
    BWV 913's final chord gates at a sixteenth. Only a voice present at that last attack is held, so
    one that dropped out earlier still rests through the close (which the >=3-voice draw relies on).
    """
    end: float = max(o + d for _a, o, d, _m in rows)
    start: float = window_start(rows, bar_whole)
    clipped: list = []
    for actuator, o, d, m in rows:
        if o + d > start:
            onset: float = max(o, start)
            clipped.append((actuator, round(onset - start, 6), round(o + d - onset, 6), m))
    return _hold_final_chord(clipped, span=round(end - start, 6))


def _hold_final_chord(clipped: list, *, span: float) -> list:
    """Extend to ``span`` every voice's last note that is still sounding at the window's last attack."""
    last_attack: float = max(o for _a, o, _d, _m in clipped)
    last_of: dict = {}
    for i, (actuator, o, _d, _m) in enumerate(clipped):
        if actuator not in last_of or o > clipped[last_of[actuator]][1]:
            last_of[actuator] = i
    held: list = list(clipped)
    for i in last_of.values():
        actuator, o, d, m = held[i]
        if o + d > last_attack:            # sounding at the final attack -> it is in the last chord
            held[i] = (actuator, o, round(span - o, 6), m)
    return held
