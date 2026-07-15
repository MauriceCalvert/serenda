"""Device-analyser, Part 1 -- DECORATE a piece for verb / device / rule discovery.

Operator 2026-07-13: the analyser has two parts. (1) THIS script extracts a piece
from bach.db to a machine-understandable, DECORATED representation -- every note tagged
with objective analytical values. (2) The model then PATTERN-MATCHES the output to
DISCOVER the three categories -- VERBS (short gestures), DEVICES (sequencers), RULES
(generative substrate constraints). This script names none of them; it only supplies
labels.

Decorations per note (unambiguous token  PITCH.OCT:DEG:RHY:FLAGS):
  DEG  = scale degree vs the tonic (tonal identity): 1 b2 2 b3 3 4 #4 5 b6 6 b7 7
  RHY  = duration in 16ths (rhythmic identity): 16 8 8. 4 4. 2(=32nd) 1(=64th) 32(=half) ...
  FLAGS: '='=chord tone / 'x'=non-chord tone (vs the inferred harmony);
         then vs the BASS voice: '~'=dissonant, 'P'=perfect interval, 's'=SUSPENSION
         (a note held across a strong beat, dissonant, resolving down by step).
N voices are supported: voices are sorted high->low (v0 = soprano ... vN = bass);
harmony is inferred per HALF-BAR from all voices (metre-safe: windows come from the
data's own bar onsets, not an assumed 4/4). Deterministic; no RNG.

Usage: python -m analysis.device.device_probe <piece_id> [<tonic e.g. A> <major|minor>]
"""
from __future__ import annotations

import os
import sys
from collections import Counter

from analysis.io.corpus_reader import Row, load_piece, open_ro, voices
from analysis.io.worksets import default_corpus

# The device catalogue was mined from bach.db; the DB is resolved via the shared
# corpus resolver (SERENDA_CORPUS or <repo>/gestures/corpus), never a hardcoded path.
_DB = os.path.join(default_corpus(), "bach.db")
_PC = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
_SIXTEENTH = 0.0625
_DEGREE = {0: "1", 1: "b2", 2: "2", 3: "b3", 4: "3", 5: "4",
           6: "#4", 7: "5", 8: "b6", 9: "6", 10: "b7", 11: "7"}
_CONSONANT = {0, 3, 4, 7, 8, 9}
_PERFECT = {0, 7}


def _deg(pc: int, tonic: int) -> str:
    return _DEGREE[(pc - tonic) % 12]


def _rhy(dur: float) -> str:
    """Note value as its denominator: 16=16th, 8=8th, 4=quarter, 2=half, 1=whole,
    32=32nd; a trailing '.' = dotted (1.5x the plain value)."""
    if dur <= 0:
        return "?"
    denom = 1.0 / dur
    for base in (1, 2, 4, 8, 16, 32, 64):
        if abs(denom - base) < base * 0.08:
            return str(base)
        if abs(denom - base / 1.5) < base * 0.08:        # dotted note -> denom = base/1.5
            return f"{base}."
    return f"~{dur:.3g}"


def guess_key(rows: list[Row]) -> tuple[str, str]:
    """Infer (tonic_name, mode) from the piece itself: the tonic is the final bass
    note's pitch class (Baroque pieces close on the tonic); the mode is minor if the
    minor third above it out-sounds the major third across the piece. Avoids the DB's
    unreliable key-inference and the missing-from-filename problem."""
    bass_track = min(rows, key=lambda r: 0).track  # placeholder; real bass chosen below
    by_track: dict[str, list[Row]] = {}
    for r in rows:
        by_track.setdefault(r.track, []).append(r)
    bass_track = min(by_track, key=lambda k: sum(x.midi for x in by_track[k]) / len(by_track[k]))
    last = max(by_track[bass_track], key=lambda r: r.offset)
    tonic = last.midi % 12
    pcs = Counter(r.midi % 12 for r in rows)
    mode = "minor" if pcs[(tonic + 3) % 12] >= pcs[(tonic + 4) % 12] else "major"
    return _PC[tonic], mode


def _bar_bounds(rows: list[Row]) -> dict[int, tuple[float, float]]:
    """{bar: (start_offset, length)} from the data's own bar onsets -- metre-safe."""
    starts: dict[int, float] = {}
    for r in rows:
        starts[r.bar] = min(starts.get(r.bar, r.offset), r.offset)
    bars = sorted(starts)
    out: dict[int, tuple[float, float]] = {}
    for i, b in enumerate(bars):
        nxt = starts[bars[i + 1]] if i + 1 < len(bars) else max(
            r.offset + r.duration for r in rows if r.bar == b)
        out[b] = (starts[b], nxt - starts[b])
    return out


def _implied(win: list[tuple[int, float]], tonic: int) -> str:
    if not win:
        return "-"
    w: Counter = Counter()
    for pc, d in win:
        w[pc % 12] += max(d, 0)
    best, score, bq = 0, -1e9, "M"
    for root in range(12):
        for q, third in (("M", 4), ("m", 3), ("d", 3)):
            fifth = 6 if q == "d" else 7
            tones = {root, (root + third) % 12, (root + fifth) % 12}
            sc = sum(v for pc, v in w.items() if pc in tones) - 0.4 * sum(
                v for pc, v in w.items() if pc not in tones)
            if sc > score:
                best, score, bq = root, sc, q
    return f"{_deg(best, tonic)}:{bq}"


def _half(offset: float, bar: int, bounds: dict[int, tuple[float, float]]) -> int:
    s, ln = bounds[bar]
    return 0 if offset < s + ln / 2 else 1


def _bass_at(bass: list[Row], t: float) -> "Row | None":
    cur = None
    for r in bass:
        if r.offset > t + 1e-9:
            break
        if r.offset + r.duration > t + 1e-9:
            cur = r
    return cur


def decorate(piece_id: int, tonic_name: str, mode: str) -> str:
    tonic = _PC.index(tonic_name)
    conn = open_ro(_DB)
    piece = load_piece(conn, piece_id)
    vs = voices(piece.rows)
    order = sorted(vs, key=lambda k: -sum(r.midi for r in vs[k]) / len(vs[k]))
    lines = [vs[k] for k in order]                       # v0 soprano ... vN bass
    bass = lines[-1]
    bounds = _bar_bounds(piece.rows)
    nbars = max(r.bar for r in piece.rows)
    nv = len(lines)

    harm_cache: dict[tuple[int, int], str] = {}

    def harm(bar: int, half: int) -> str:
        if (bar, half) in harm_cache:
            return harm_cache[(bar, half)]
        s, ln = bounds[bar]
        lo, hi = s + half * ln / 2, s + (half + 1) * ln / 2
        win = [(r.midi, min(r.offset + r.duration, hi) - max(r.offset, lo))
               for r in piece.rows if r.offset < hi and r.offset + r.duration > lo]
        harm_cache[(bar, half)] = _implied(win, tonic)
        return harm_cache[(bar, half)]

    def chord_pcs(label: str) -> set[int]:
        if label == "-":
            return set()
        d, q = label.split(":")
        inv = {v: k for k, v in _DEGREE.items()}
        root = (tonic + inv[d]) % 12
        return {root, (root + (4 if q == "M" else 3)) % 12, (root + (6 if q == "d" else 7)) % 12}

    def tok(r: Row, vi: int, line: list[Row], idx: int) -> str:
        h = harm(r.bar, _half(r.offset, r.bar, bounds))
        ct = "=" if r.midi % 12 in chord_pcs(h) else "x"
        flags = ct
        if vi != nv - 1:                                 # not the bass: cross vs bass
            b = _bass_at(bass, r.offset + 1e-6)
            if b is not None:
                ic = abs(r.midi - b.midi) % 12
                if ic not in _CONSONANT:
                    nxt = line[idx + 1].midi if idx + 1 < len(line) else None
                    strong = _half(r.offset, r.bar, bounds) == 0
                    if strong and r.duration >= 0.125 and nxt is not None and 0 < r.midi - nxt <= 2:
                        flags += "s"                     # suspension: HELD dissonance (>=8th), steps down
                    else:
                        flags += "~"
                elif ic in _PERFECT:
                    flags += "P"
        return f"{_PC[r.midi%12]}{r.midi//12-1}:{_deg(r.midi%12,tonic)}:{_rhy(r.duration)}:{flags}"

    out = [f"# piece {piece_id}  tonic {tonic_name} {mode}  bars {nbars}  voices {nv}"]
    vlabel = ["S", "A", "T", "B", "B2", "B3"][:nv] if nv <= 6 else [f"v{i}" for i in range(nv)]
    for bar in range(1, nbars + 1):
        if bar not in bounds:                            # metre-safe: skip empty bar numbers
            continue
        counts = [sum(1 for r in ln if r.bar == bar) for ln in lines]
        out.append(f"\n-- bar {bar:2d}  harm {harm(bar,0)}|{harm(bar,1)}  n={counts} --")
        for vi, ln in enumerate(lines):
            seq = [r for r in ln if r.bar == bar]
            toks = " ".join(tok(r, vi, ln, ln.index(r)) for r in seq)
            if toks:
                out.append(f"  {vlabel[vi]}: {toks}")
    out.append("\n# token PITCH:DEG:RHY:FLAGS  RHY=note value (16=16th 8=8th 4=quarter 2=half"
               " 1=whole 32=32nd; '.'=dotted).  FLAGS: '='chordtone 'x'NCT; vs bass"
               " '~'diss 'P'perfect 's'suspension.  DEG vs tonic: 1 b2 2 b3 3 4 #4 5 b6 6 b7 7.")
    return "\n".join(out)


if __name__ == "__main__":
    assert len(sys.argv) in (2, 3, 4), (
        "usage: python analysis/device_probe.py <piece_id> [<tonic> <major|minor> | auto]")
    pid = int(sys.argv[1])
    if len(sys.argv) <= 3:
        conn = open_ro(_DB)
        tonic_name, mode = guess_key(load_piece(conn, pid).rows)
    else:
        tonic_name, mode = sys.argv[2], sys.argv[3]
    print(decorate(pid, tonic_name, mode))
