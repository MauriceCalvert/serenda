"""Per-window helpers for the whole-piece form digest (analysis_harness.md move B).

Split out of form_digest.py so the digest orchestrator stays within the M008 cap.
Each window of up to four bars yields a stats line and a bass pitch class for the
digest's tonal path. Attack density uses the number of bars the window covers.

TWO MARKERS WERE DELETED HERE (#0257, #0259), and those deletions are the module's
current shape:

  * the CADENCE/ARREST flag was `any(r.duration >= 0.5)` -- an ABSOLUTE whole-note
    threshold knowing nothing of the bar. In 3/2 (bar = 1.5 whole notes) an ordinary bass
    note changing once per bar trips it in EVERY window; in 3/8 (bar = 0.375) a note held
    a full bar cannot trip it at all. Measured over 1,053 prelude windows: 55.56% flagged,
    88.6% where the bar is >= 1.5 whole notes against 3.5% where it is <= 0.5 -- a 25.4x
    spread driven by the time signature alone -- 19 movements flagging every window, and
    16 of 77 failing to flag the window holding their own final cadence.
  * the `~bX` RETURN marker compared at most the first twelve onsets of a window,
    position-wise and interval-only, at a magic 0.7 overlap. Scale-free and rhythm-free,
    so any two arpeggio bars over related harmony matched: it reported `~b1(OPENING)` --
    which `form.js` taught the agent to read as a da-capo -- in 21 of 77 preludes,
    including BWV 846, which is 35 bars of unbroken semiquavers and returns to nothing.

Neither is recalibrated here, because the corpus answers both questions better and now
gets to: `tCadence` and `tTheme` are read by `analysis.form.tier2_report`, with the
`method` and `confidence` that make them weighable. The governing rule these two failed,
and the one the plan states: **every heuristic the digest presents to the agent ships a
measured fire rate, or it is not presented as a fact.**

What survives is measurement, not judgement. `homo` is the share of the longest actuator's
onsets coinciding with another's -- defined, reproducible, no threshold -- and `bass_pc` is
a count. Neither publishes a fire rate because neither fires.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace

from analysis.io.corpus_reader import Row, dur_name, voices
from common.constants import PITCH_CLASS_NAMES

_PC = PITCH_CLASS_NAMES        # the internal sharp default (common/constants, #0255)
WIN_BARS = 4          # digest window (bars)


@dataclass(frozen=True)
class WindowStat:
    line: str
    bass: str


def bass_pc(win: list[Row]) -> str:
    if not win:
        return "-"
    low = min(win, key=lambda r: r.midi)
    lows = [r.midi for r in win if r.midi <= low.midi + 4]
    return _PC[Counter(p % 12 for p in lows).most_common(1)[0][0]]


def window_rows(rows: list[Row], lo: int, hi: int) -> list[Row]:
    return [r for r in rows if lo <= r.bar < hi]


def bar_length(header: dict) -> float:
    """Whole notes per bar from the header's INITIAL time signature. Throws on a
    missing/degenerate metre so a bad piece is loud, not silently mis-barred. Hoisted
    here from form_digest when the single-piece digest became a second consumer
    (A007): both corpora's headers carry the same lowercase timenum/timeden keys."""
    num, den = str(header.get("timenum", "")), str(header.get("timeden", ""))
    assert num.isdigit() and den.isdigit() and int(num) > 0 and int(den) > 0, (
        f"digest: piece has no usable metre (timenum={num!r} timeden={den!r}); "
        f"cannot derive bars from offset")
    return int(num) / int(den)


def bar_of(offset: float, bar_len: float) -> int:
    """1-indexed bar for a whole-note `offset` under a constant `bar_len` (whole
    notes per bar). The corpus tNote.bar/beat are unreliable -- the corpus builder
    mis-computed them for most pieces (confirmed against the raw MIDI; see
    workflow/findings/0155). Derive the bar from the reliable offset + the header
    metre rather than trusting the stored field."""
    assert bar_len > 0, f"bar_of: bar_len must be > 0 whole notes, got {bar_len!r}"
    return int(offset // bar_len) + 1


def rebar(rows: list[Row], bar_len: float) -> list[Row]:
    """New rows with `bar` derived from offset + metre (defensive re-bar over the
    corrupt tNote.bar). Frozen input rows are left untouched; beat is not recomputed
    (the digest never reads it)."""
    return [replace(r, bar=bar_of(r.offset, bar_len)) for r in rows]


def window_stat(w0: int, w1: int, win: list[Row], max_bar: int) -> WindowStat:
    """One window's digest line + the bass pitch-class the tonal path accumulates.

    The treble/bass pair is by MEAN PITCH, matching `features._treble_bass` (#0256): this
    line used to take `ranked[0]` and `ranked[-1]` of a BUSYNESS ordering and then label
    them by pitch, so on a three-stream window the reported ratio could compare the two
    busiest and silently omit the bass -- the same defect as the feature table's, in the
    surface the agent reads rather than in the row it thresholds.
    """
    streams = sorted(voices(win).values(), key=lambda v: sum(x.midi for x in v) / len(v))
    treble, bass = streams[-1], streams[0]
    busiest = max(streams, key=len)
    last_bar = min(w1 - 1, max_bar)
    npb = round(len(win) / (last_bar - w0 + 1), 1)
    ratio = f"{len(treble)}:{len(bass)}" if len(streams) > 1 else f"{len(win)}:0"
    others = {round(r.offset, 4) for v in streams if v is not busiest for r in v}
    homo = round(sum(1 for r in busiest if round(r.offset, 4) in others) / len(busiest), 2)
    lo, hi = min(r.midi for r in win), max(r.midi for r in win)
    line = (f"b{w0:<3}-{last_bar:<4}    {dur_name(min(r.duration for r in win)):<7} "
            f"{npb:<6} {ratio:<6} {homo:<5} {lo}-{hi:<7} {bass_pc(win):<7}")
    return WindowStat(line=line, bass=bass_pc(win))
