"""Per-window helpers for the whole-piece form digest (analysis_harness.md move B).

Split out of form_digest.py so the digest orchestrator stays within the M008 cap.
Each 4-bar window yields a legible stats line plus the fields the digest accumulates
(lead-voice interval signature, bass pitch-class, cadence-arrest flag).
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace

from analysis.io.corpus_reader import Row, dur_name, voices

_PC = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
WIN_BARS = 4          # digest window (bars)
_LONG = 0.5           # a note >= a half note = an arrival/pedal
_SIM_HITS = 0.7       # interval-signature overlap to call a thematic return


@dataclass(frozen=True)
class WindowStat:
    line: str
    sig: tuple[int, ...]
    bass: str
    cadence: bool


def bass_pc(win: list[Row]) -> str:
    if not win:
        return "-"
    low = min(win, key=lambda r: r.midi)
    lows = [r.midi for r in win if r.midi <= low.midi + 4]
    return _PC[Counter(p % 12 for p in lows).most_common(1)[0][0]]


def win_sig(win: list[Row]) -> tuple[int, ...]:
    """The window's lead-voice melodic-interval signature (for return detection)."""
    seen: dict[float, int] = {}
    for r in sorted(win, key=lambda r: (r.offset, -r.midi)):
        seen.setdefault(r.offset, r.midi)
    line = [seen[o] for o in sorted(seen)][:12]
    return tuple(b - a for a, b in zip(line, line[1:]))


def similar(a: tuple[int, ...], b: tuple[int, ...]) -> float:
    if not a or not b:
        return 0.0
    n = min(len(a), len(b))
    return sum(1 for i in range(n) if a[i] == b[i]) / n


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


def _return_marker(sig: tuple[int, ...], sigs: list[tuple[int, tuple[int, ...]]]) -> str:
    for prev_bar, prev_sig in sigs:
        if similar(sig, prev_sig) >= _SIM_HITS and len(sig) >= 5:
            return f"~b{prev_bar}" + ("(OPENING)" if prev_bar == 1 else "")
    return ""


def window_stat(w0: int, w1: int, win: list[Row], max_bar: int,
                sigs: list[tuple[int, tuple[int, ...]]]) -> WindowStat:
    """One window's digest line + its accumulated fields."""
    ranked = sorted(voices(win).values(), key=len, reverse=True)
    mean = lambda v: sum(x.midi for x in v) / len(v)
    rh = max(ranked[0], ranked[-1], key=mean)
    lh = min(ranked[0], ranked[-1], key=mean)
    npb = round(len(win) / WIN_BARS, 1)
    ratio = f"{len(rh)}:{len(lh)}" if len(ranked) > 1 else f"{len(win)}:0"
    others = {round(r.offset, 4) for v in ranked[1:] for r in v}
    homo = round(sum(1 for r in ranked[0] if round(r.offset, 4) in others) / len(ranked[0]), 2)
    lo, hi = min(r.midi for r in win), max(r.midi for r in win)
    sig = win_sig(win)
    line = (f"b{w0:<3}-{min(w1 - 1, max_bar):<4}    {dur_name(min(r.duration for r in win)):<7} "
            f"{npb:<6} {ratio:<6} {homo:<5} {lo}-{hi:<7} {bass_pc(win):<7} "
            f"{_return_marker(sig, sigs)}")
    return WindowStat(line=line, sig=sig, bass=bass_pc(win),
                      cadence=any(r.duration >= _LONG for r in win) or npb < 3)
