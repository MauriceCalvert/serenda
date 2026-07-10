"""Whole-piece FORM digest for the Telemann keyboard fantaisies (TWV 33).

Reads the FULL pieces from gestures/corpus/telemann.db (the corpus was rebuilt to
full depth 2026-07-10; extract_features.py windows to the opening, this reads it all)
and emits, per canonical fantaisie, a legible structural digest the form-analysis
agents interpret: a windowed texture/tonal timeline, a thematic-return map (where
earlier material recurs -> ritornello/da capo), and cadence candidates (long-note /
rest arrivals). The raw note stream stays queryable in the DB for drill-down.

    python form_digest.py --db <path>/gestures/corpus/telemann.db --out <dir>

One `<dir>/fantaisie_NN.txt` per piece. Reuses extract_features for the DB layer.
"""
from __future__ import annotations

import argparse
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sqlite3

from extract_features import (  # noqa: E402
    Row, _dur_name, _voice_of, canonical_set, load_piece,
)

_PC = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
_WIN_BARS = 4          # digest window
_LONG = 0.5            # a note >= a half note = an arrival/pedal
_SIM_HITS = 0.7        # interval-signature overlap to call a return


def _bass_pc(win: list[Row]) -> str:
    if not win:
        return "-"
    low = min(win, key=lambda r: r.midi)
    lows = [r.midi for r in win if r.midi <= low.midi + 4]
    return _PC[Counter(p % 12 for p in lows).most_common(1)[0][0]]


def _win_sig(win: list[Row], voices_all: dict[str, list[Row]]) -> tuple[int, ...]:
    """The window's lead-voice melodic-interval signature (for return detection)."""
    top = sorted(win, key=lambda r: (r.offset, -r.midi))
    seen: dict[float, int] = {}
    for r in top:
        seen.setdefault(r.offset, r.midi)
    line = [seen[o] for o in sorted(seen)][:12]
    return tuple(b - a for a, b in zip(line, line[1:]))


def _similar(a: tuple[int, ...], b: tuple[int, ...]) -> float:
    if not a or not b:
        return 0.0
    n = min(len(a), len(b))
    return sum(1 for i in range(n) if a[i] == b[i]) / n


def _window_rows(rows: list[Row], bar_length_bars: int, lo: int, hi: int) -> list[Row]:
    return [r for r in rows if lo <= r.bar < hi]


def digest(conn: sqlite3.Connection, num: int, pid: int) -> str:
    header, rows = load_piece(conn, pid, limit=0)
    if not rows:
        return f"### Fantaisie No.{num}: no notes\n"
    voices = _voice_of(rows)
    max_bar = max(r.bar for r in rows)
    key = f'{header.get("inferpitch","?")} {header.get("infermode","?")[:3]}'
    metre = f'{header.get("timenum","?")}/{header.get("timeden","?")}'
    lines = [
        f"### Fantaisie No.{num}  (piece_id {pid})",
        f"key(inferred, verify) {key} | metre {metre} | tempo {header.get('tempo','?')} "
        f"| {max_bar} bars | {len(rows)} notes | {len(voices)} voices",
        f"  (inferred key is NOISE -- read it from the notes; metre is the INITIAL "
        f"signature, changes are not recorded so watch for a currency/feel shift)",
        "",
        "window        curr    n/bar  RH:LH  homo  reg(lo-hi)  bassPC  return",
    ]
    sigs: list[tuple[int, tuple[int, ...]]] = []
    path: list[str] = []
    cadences: list[int] = []
    for w0 in range(1, max_bar + 1, _WIN_BARS):
        w1 = w0 + _WIN_BARS
        win = _window_rows(rows, _WIN_BARS, w0, w1)
        if not win:
            continue
        wv = _voice_of(win)
        ranked = sorted(wv.values(), key=len, reverse=True)
        rh = max(ranked[0], ranked[-1], key=lambda v: sum(x.midi for x in v) / len(v))
        lh = min(ranked[0], ranked[-1], key=lambda v: sum(x.midi for x in v) / len(v))
        curr = _dur_name(min(r.duration for r in win))
        npb = round(len(win) / _WIN_BARS, 1)
        ratio = f"{len(rh)}:{len(lh)}" if len(ranked) > 1 else f"{len(win)}:0"
        others = {round(r.offset, 4) for v in ranked[1:] for r in v}
        homo = round(sum(1 for r in ranked[0] if round(r.offset, 4) in others) / len(ranked[0]), 2)
        lo, hi = min(r.midi for r in win), max(r.midi for r in win)
        sig = _win_sig(win, wv)
        ret = ""
        for (ow, osig) in sigs:
            if _similar(sig, osig) >= _SIM_HITS and len(sig) >= 5:
                ret = f"~b{ow}" + ("(OPENING)" if ow == 1 else "")
                break
        sigs.append((w0, sig))
        path.append(_bass_pc(win))
        if any(r.duration >= _LONG for r in win) or npb < 3:
            cadences.append(w0)
        lines.append(
            f"b{w0:<3}-{min(w1-1,max_bar):<4}    {curr:<7} {npb:<6} {ratio:<6} "
            f"{homo:<5} {lo}-{hi:<7} {_bass_pc(win):<7} {ret}"
        )
    lines += [
        "",
        f"TONAL PATH (bass-root per {_WIN_BARS}-bar window): " + " ".join(path),
        f"CADENCE / ARREST windows (long note or sparse): "
        + " ".join(f"b{b}" for b in cadences),
        f"RETURNS: windows marked ~bX above recur earlier material; ~b1(OPENING) = a "
        f"ritornello/da-capo of the head.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.normpath(os.path.join(here, "..", "..", ".."))
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=os.path.join(root, "gestures", "corpus", "telemann.db"))
    ap.add_argument("--out", default=os.path.join(here, "form_digests"))
    args = ap.parse_args()
    assert os.path.isfile(args.db), f"telemann.db not found at {args.db!r}"
    os.makedirs(args.out, exist_ok=True)
    conn = sqlite3.connect(args.db)
    chosen = canonical_set(conn)
    for num, pid in sorted(chosen.items()):
        text = digest(conn, num, pid)
        path = os.path.join(args.out, f"fantaisie_{num:02d}.txt")
        with open(path, "w", encoding="utf-8") as h:
            h.write(text)
    print(f"wrote {len(chosen)} form digests to {args.out}", file=sys.stdout)  # CLI


if __name__ == "__main__":
    main()
