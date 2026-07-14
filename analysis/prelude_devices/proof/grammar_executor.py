"""PROOF executor: run a grammar.yaml into notes (operator 2026-07-13).

The thin seed of the general-purpose executor. Reads a grammar.yaml + a seed, walks the
device schedule, folds each device's harmony op into a chord-per-bar plan, realises each
device's verbs onto that plan via the Verb-ISA primitives, and enforces the rules
(role_braid: one voice runs, one holds). Deterministic given (grammar, seed) -- A005.
Writes a .note file the round-trip analyser reads back.

This proves the CONTRACT, not good music yet: grammar.yaml -> notes -> (analyser recovers
the grammar). Scope: one key, 4/4, two voices, probabilities are 1.0 (seed unused here).

  python analysis/prelude_devices/proof/grammar_executor.py <grammar.yaml> <out.note>
"""
from __future__ import annotations

import sys
from fractions import Fraction

import yaml

_PC = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
_NAME = {n: i for i, n in enumerate(_PC)}
# natural-minor diatonic triad quality by degree above the tonic (semitones)
_MINOR_TRIAD = {0: "min", 2: "dim", 3: "maj", 5: "min", 7: "min", 8: "maj", 10: "maj"}
_SOP_BASE = 60      # soprano runs around C5
_BASS_BASE = 45     # bass holds around A2


def _triad(root_pc: int, tonic_pc: int, dominant: bool = False) -> set[int]:
    q = "maj" if dominant else _MINOR_TRIAD.get((root_pc - tonic_pc) % 12, "maj")
    third = 4 if q == "maj" else 3
    return {root_pc, (root_pc + third) % 12, (root_pc + 7) % 12}


def _walk(schedule: dict) -> list[str]:
    """Deterministic walk START -> ... -> END (proof: single 1.0 transitions)."""
    cur = max(schedule["start"], key=schedule["start"].get)
    out = [cur]
    while cur != "END":
        succ = schedule["transitions"].get(cur, {"END": 1.0})
        cur = max(succ, key=succ.get)
        if cur != "END":
            out.append(cur)
    return out


def _plan(grammar: dict) -> list[tuple[int, set[int], str, bool]]:
    """A (root_pc, chord_pcs, device, is_dominant) per bar, folded from the device harmony ops."""
    tonic = _NAME[grammar["meta"]["tonic"]]
    bars: list[tuple[int, set[int], str, bool]] = []
    for dev in _walk(grammar["schedule"]):
        h = grammar["devices"][dev]["harmony"]
        if h["op"] == "sequence":                       # descend a fifth per unit
            for k in range(h["units"]):
                r = (tonic - 7 * k) % 12
                bars.append((r, _triad(r, tonic), dev, False))
        elif h["op"] == "cadence":                      # V (raised) then i
            v = (tonic + 7) % 12
            bars.append((v, _triad(v, tonic, dominant=True), dev, True))
            bars.append((tonic, _triad(tonic, tonic), dev, False))
    return bars


def _ascend(chord: set[int], base: int, n: int) -> list[int]:
    """n chord-tone midis ascending from `base`, wrapping within an octave -> a tiled arpeggio."""
    out: list[int] = []
    cur = base
    for _ in range(n):
        while cur % 12 not in chord:
            cur += 1
        out.append(cur)
        cur += 1
        if cur > base + 12:
            cur = base
    return out


def _scale_down(tonic_pc: int, top: int, n: int) -> list[int]:
    """A descending run through the key's natural-minor scale from `top` -- the cadential
    scale (V.scale, direction down)."""
    scale = {(tonic_pc + s) % 12 for s in (0, 2, 3, 5, 7, 8, 10)}
    out: list[int] = []
    cur = top
    for _ in range(n):
        out.append(cur)
        cur -= 1
        while cur % 12 not in scale:
            cur -= 1
    return out


def execute(grammar: dict) -> list[tuple[Fraction, int, Fraction, int, int]]:
    """Return notes (offset, midi, dur, track, bar). Track 0 = soprano (runs), 1 = bass (holds)."""
    bars = _plan(grammar)
    tonic = _NAME[grammar["meta"]["tonic"]]
    notes: list[tuple[Fraction, int, Fraction, int, int]] = []
    s16 = Fraction(1, 16)
    for bi, (root, chord, dev, dom) in enumerate(bars, start=1):
        start = Fraction(bi - 1)
        is_close_scale = grammar["devices"][dev]["harmony"]["op"] == "cadence" and not dom
        # --- soprano (running voice: V.arpeggio, or V.scale in the final cadence bar) ---
        if is_close_scale:
            line = _scale_down(tonic, _SOP_BASE + 12, 16)      # descend to the tonic
        else:
            line = _ascend(chord, _SOP_BASE, 16)
        for i, m in enumerate(line):
            notes.append((start + i * s16, m, s16, 0, bi))
        # --- bass (holding voice: root, whole note) -- role_braid: one runs, one holds ---
        bass_m = _BASS_BASE + ((root - _BASS_BASE) % 12)
        notes.append((start, bass_m, Fraction(1), 1, bi))
    return notes


def to_note(notes, path: str) -> None:
    lines = ["offset,midi,duration,track,bar,beat,pitch"]
    for off, m, d, tr, bar in sorted(notes, key=lambda x: (x[0], -x[1])):
        beat = float((off % 1) * 4 + 1)
        lines.append(f"{float(off):.4f},{m},{float(d):.4f},{tr},{bar},{beat:.2f},{_PC[m%12]}{m//12-1}")
    open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    gpath = sys.argv[1] if len(sys.argv) > 1 else "analysis/prelude_devices/proof/grammar_min.yaml"
    out = sys.argv[2] if len(sys.argv) > 2 else "analysis/prelude_devices/proof/out.note"
    grammar = yaml.safe_load(open(gpath, encoding="utf-8"))
    to_note(execute(grammar), out)
    print(f"executed {gpath} -> {out}")
