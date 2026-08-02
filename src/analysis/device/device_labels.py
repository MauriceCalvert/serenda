"""Decoration labelling primitives for the device analyser (Part 1).

Pure per-note / per-half-bar labels the `device_probe.decorate` orchestrator composes
into the decorated text: scale-degree and rhythm tokens, half-bar harmony inference,
bar-window bounds, and the vs-bass cross-relation flags. Split out of `device_probe`
so the orchestrator stays within the M008 size cap. Deterministic; no RNG.

Token: PITCH.OCT:DEG:RHY:FLAGS
  DEG  scale degree vs the tonic (1 b2 2 b3 3 4 #4 5 b6 6 b7 7)
  RHY  note-value denominator (16=16th ... 1=whole, 32=32nd; trailing '.' = dotted)
  FLAGS '='chord-tone / 'x'NCT; then vs bass '~'dissonant 'P'perfect 's'suspension.
"""
from __future__ import annotations

from collections import Counter

from analysis.io.corpus_reader import Row
from common.constants import PITCH_CLASS_NAMES

# The internal sharp-default spelling, hoisted to common/constants at #0255 when a
# fourth copy would otherwise have been written. Aliased rather than renamed at every
# use: `_PC[...]` reads as a table lookup here and the module has many of them.
_PC = PITCH_CLASS_NAMES
_DEGREE = {0: "1", 1: "b2", 2: "2", 3: "b3", 4: "3", 5: "4",
           6: "#4", 7: "5", 8: "b6", 9: "6", 10: "b7", 11: "7"}
_CONSONANT = {0, 3, 4, 7, 8, 9}
_PERFECT = {0, 7}
# How long a dissonance must be HELD (whole-note units, so an 8th) before it reads as a
# suspension rather than a passing clash. A suspension leans: it is prepared, it sounds
# long enough on the strong half-bar to be heard as strain, then it steps down.
_SUSPENSION_MIN_HOLD: float = 0.125


def deg(pc: int, tonic: int) -> str:
    """Scale-degree token of pitch-class *pc* against *tonic*."""
    return _DEGREE[(pc - tonic) % 12]


def rhy(dur: float) -> str:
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


def bar_bounds(rows: list[Row]) -> dict[int, tuple[float, float]]:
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
    """Best-fit triad label (degree:quality) over a duration-weighted pc window."""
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
    return f"{deg(best, tonic)}:{bq}"


def half_of(offset: float, bar: int, bounds: dict[int, tuple[float, float]]) -> int:
    """0 = first half-bar, 1 = second half-bar (midpoint split)."""
    s, ln = bounds[bar]
    return 0 if offset < s + ln / 2 else 1


def bass_at(bass: list[Row], t: float) -> "Row | None":
    """The bass note sounding at time *t* (last started <= t and still sounding)."""
    cur = None
    for r in bass:
        if r.offset > t + 1e-9:
            break
        if r.offset + r.duration > t + 1e-9:
            cur = r
    return cur


def harm_label(rows: list[Row], bounds: dict[int, tuple[float, float]],
               tonic: int, bar: int, half: int) -> str:
    """Inferred harmony over one half-bar window (all voices, duration-weighted)."""
    s, ln = bounds[bar]
    lo, hi = s + half * ln / 2, s + (half + 1) * ln / 2
    win = [(r.midi, min(r.offset + r.duration, hi) - max(r.offset, lo))
           for r in rows if r.offset < hi and r.offset + r.duration > lo]
    return _implied(win, tonic)


def chord_pcs(label: str, tonic: int) -> set[int]:
    """The three pitch classes of a harmony label (inverse of `harm_label`)."""
    if label == "-":
        return set()
    d, q = label.split(":")
    inv = {v: k for k, v in _DEGREE.items()}
    root = (tonic + inv[d]) % 12
    return {root, (root + (4 if q == "M" else 3)) % 12, (root + (6 if q == "d" else 7)) % 12}


def token(r: Row, tonic: int, chord: set[int], is_upper: bool,
          bass_note: "Row | None", next_midi: "int | None", strong: bool) -> str:
    """One decorated token for note *r* (see module docstring). `chord` = the half-bar's
    chord pcs; `is_upper` = not the bass voice; `bass_note` = the bass sounding under it."""
    flags = "=" if r.midi % 12 in chord else "x"
    if is_upper and bass_note is not None:
        ic = abs(r.midi - bass_note.midi) % 12
        if ic not in _CONSONANT:
            if (strong and r.duration >= _SUSPENSION_MIN_HOLD
                    and next_midi is not None and 0 < r.midi - next_midi <= 2):
                flags += "s"                             # suspension: HELD dissonance (>=8th), steps down
            else:
                flags += "~"
        elif ic in _PERFECT:
            flags += "P"
    return f"{_PC[r.midi % 12]}{r.midi // 12 - 1}:{deg(r.midi % 12, tonic)}:{rhy(r.duration)}:{flags}"


def voice_tokens(line: list[Row], vi: int, nv: int, bar: int,
                 bounds: dict[int, tuple[float, float]], harm_by: dict[tuple[int, int], str],
                 tonic: int, bass: list[Row]) -> str:
    """The space-joined decorated tokens for voice *vi*'s notes in *bar*."""
    parts: list[str] = []
    for r in line:
        if r.bar != bar:
            continue
        idx = line.index(r)          # first-occurrence index (matches the original tok exactly)
        half = half_of(r.offset, r.bar, bounds)
        is_upper = vi != nv - 1
        bnote = bass_at(bass, r.offset + 1e-6) if is_upper else None
        nxt = line[idx + 1].midi if idx + 1 < len(line) else None
        parts.append(token(r, tonic, chord_pcs(harm_by[(bar, half)], tonic),
                           is_upper, bnote, nxt, half == 0))
    return " ".join(parts)
