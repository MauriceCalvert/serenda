"""Texture gate -- measure a composed two-voice .note against real-Bach targets.

The bach_ruler measures a single line's interval/duration/pitch-class KL vs Bach but is
BLIND to voice balance and texture (operator 2026-07-13). This is its texture counterpart:
it reads a composed .note (offset,midi,duration,track,bar,beat,pitch), splits the two
voices by track, and scores the dialogue against the numbers measured from the real Bach
2-part inventions (docs/Tier3_Design/baroque_grammar_dialogue_rework.md; the analysis
workflow ground-grammar-rework). It ships able to REJECT the soloist-over-drone texture
(the current engine) -- a validator that never fails proves nothing.

Discriminators (why per-BAR, not per-track): the carrier-swap flips which track runs, so a
whole-piece per-track density ratio averages the drone away. The drone shows up per bar:
one voice attacks ~16 slots while the other holds ~2. So the gate measures the per-bar
busy:quiet onset ratio and counts "drone bars", plus the grid metrics (interlock, coverage,
longest hold/carry) and the per-voice note-value mix.

Usage:  python tools/texture_gate.py <path-to.note>
Exit 0 if every hard target passes, 1 otherwise (so it can gate a pipeline).
"""
from __future__ import annotations

import statistics
import sys
from dataclasses import dataclass

_SIXTEENTH: float = 0.0625
_EPS: float = 1e-6

# --- Bach targets (measured; see the design doc). (lo, hi) inclusive bands. ---
_INTERLOCK_BAND: tuple[float, float] = (40.0, 62.0)   # % single-voice of active slots (Bach ~48)
_COVERAGE_MIN: float = 88.0                            # % 16th-slots with any onset (Bach >=90, minor 97-100)
_BAR_RATIO_MED_MAX: float = 2.2                        # per-bar busy:quiet onset ratio, median (Bach ~1.5)
_DRONE_BARS_MAX_FRAC: float = 0.10                     # frac of bars that are figure+drone (Bach ~0)
_MID_HOLD_MAX_16THS: float = 8.0                       # longest mid-piece sustain (Bach cap ~4-6; final bar exempt)
_SIXTEENTH_FRAC_BAND: tuple[float, float] = (0.42, 0.72)  # per-voice 16th share (Bach ~0.60)
# A "drone bar": one voice attacks >= this while the partner attacks <= this.
_DRONE_BUSY_MIN: int = 8
_DRONE_QUIET_MAX: int = 3


@dataclass(frozen=True)
class Note:
    offset: float
    midi: int
    duration: float
    track: int
    bar: int


def _read_note(path: str) -> list[Note]:
    with open(path, encoding="utf-8") as fh:
        lines = [ln.strip() for ln in fh if ln.strip()]
    assert lines, f"{path}: empty .note"
    rows = [ln for ln in lines if not ln.startswith("##")]
    assert rows and rows[0].startswith("offset,"), (
        f"{path}: first data row is not the offset,... header (got {rows[0]!r})")
    out: list[Note] = []
    for ln in rows[1:]:
        f = ln.split(",")
        assert len(f) >= 5, f"{path}: short row {ln!r}"
        out.append(Note(offset=float(f[0]), midi=int(f[1]), duration=float(f[2]),
                        track=int(f[3]), bar=int(f[4])))
    assert out, f"{path}: no note rows"
    return out


def _slot(offset: float) -> int:
    return int(round(offset / _SIXTEENTH))


def _by_track(notes: list[Note]) -> dict[int, list[Note]]:
    out: dict[int, list[Note]] = {}
    for n in notes:
        out.setdefault(n.track, []).append(n)
    return out


@dataclass(frozen=True)
class Metric:
    name: str
    value: float
    ok: bool
    band: str


def _bar_ratio_metrics(voices: dict[int, list[Note]], tracks: tuple[int, int]) -> tuple[Metric, Metric]:
    a, b = tracks
    bars = sorted({n.bar for n in voices[a]} | {n.bar for n in voices[b]})
    counts_a = {bar: 0 for bar in bars}
    counts_b = {bar: 0 for bar in bars}
    for n in voices[a]:
        counts_a[n.bar] += 1
    for n in voices[b]:
        counts_b[n.bar] += 1
    ratios: list[float] = []
    drone_bars = 0
    for bar in bars:
        ca, cb = counts_a[bar], counts_b[bar]
        if ca == 0 or cb == 0:
            continue
        hi, lo = max(ca, cb), min(ca, cb)
        ratios.append(hi / lo)
        if hi >= _DRONE_BUSY_MIN and lo <= _DRONE_QUIET_MAX:
            drone_bars += 1
    med = statistics.median(ratios) if ratios else 0.0
    drone_frac = drone_bars / len(bars) if bars else 0.0
    return (
        Metric("per-bar busy:quiet ratio (median)", med, med <= _BAR_RATIO_MED_MAX,
               f"<= {_BAR_RATIO_MED_MAX} (Bach ~1.5)"),
        Metric("drone bars (frac: one voice runs, other holds)", drone_frac,
               drone_frac <= _DRONE_BARS_MAX_FRAC, f"<= {_DRONE_BARS_MAX_FRAC:.2f} (Bach ~0)"),
    )


def _grid_metrics(voices: dict[int, list[Note]], tracks: tuple[int, int]) -> tuple[Metric, Metric]:
    a, b = tracks
    onsets_a = {_slot(n.offset) for n in voices[a]}
    onsets_b = {_slot(n.offset) for n in voices[b]}
    lo = min(min(onsets_a), min(onsets_b))
    hi = max(max(onsets_a), max(onsets_b))
    both = one = 0
    for s in range(lo, hi + 1):
        ina, inb = s in onsets_a, s in onsets_b
        if ina and inb:
            both += 1
        elif ina or inb:
            one += 1
    active = both + one
    interlock = one / active * 100 if active else 0.0
    coverage = active / (hi - lo + 1) * 100
    return (
        Metric("interlock (single-voice % of active slots)", interlock,
               _INTERLOCK_BAND[0] <= interlock <= _INTERLOCK_BAND[1],
               f"{_INTERLOCK_BAND[0]:.0f}-{_INTERLOCK_BAND[1]:.0f}% (Bach ~48)"),
        Metric("composite coverage (% 16th slots with onset)", coverage,
               coverage >= _COVERAGE_MIN, f">= {_COVERAGE_MIN:.0f}% (Bach >=90)"),
    )


def _hold_metric(notes: list[Note]) -> Metric:
    """Longest sustained note OUTSIDE the final bar, in 16ths (the drone hallmark).
    The final bar's whole-note tonic is the one sanctioned long hold, so it is exempt."""
    final_bar = max(n.bar for n in notes)
    mid = [n for n in notes if n.bar < final_bar]
    longest = max((n.duration / _SIXTEENTH for n in mid), default=0.0)
    return Metric("longest mid-piece sustain (16ths)", longest,
                  longest <= _MID_HOLD_MAX_16THS + _EPS,
                  f"<= {_MID_HOLD_MAX_16THS:.0f} (final-bar hold exempt)")


def _mix_metric(voices: dict[int, list[Note]], tracks: tuple[int, int]) -> Metric:
    """Per-voice 16th share, averaged over the two voices (Bach ~0.60)."""
    shares: list[float] = []
    for t in tracks:
        durs = [n.duration for n in voices[t]]
        n16 = sum(1 for d in durs if abs(d - _SIXTEENTH) < _EPS)
        shares.append(n16 / len(durs) if durs else 0.0)
    mix = sum(shares) / len(shares)
    return Metric("per-voice 16th share (mean)", mix,
                  _SIXTEENTH_FRAC_BAND[0] <= mix <= _SIXTEENTH_FRAC_BAND[1],
                  f"{_SIXTEENTH_FRAC_BAND[0]:.2f}-{_SIXTEENTH_FRAC_BAND[1]:.2f} (Bach ~0.60)")


def score(path: str) -> list[Metric]:
    notes = _read_note(path)
    voices = _by_track(notes)
    assert len(voices) == 2, (
        f"{path}: texture gate expects exactly 2 voices/tracks, got {sorted(voices)}")
    tracks = tuple(sorted(voices))  # (0, 1)
    r_med, r_drone = _bar_ratio_metrics(voices, tracks)
    m_int, m_cov = _grid_metrics(voices, tracks)
    return [r_med, r_drone, m_int, m_cov, _hold_metric(notes), _mix_metric(voices, tracks)]


def render(path: str) -> tuple[str, bool]:
    """The gate report for a .note plus whether every target passed."""
    metrics = score(path)
    lines = [f"texture gate: {path}", f"{'metric':44s} {'value':>8s}  {'':4s} band"]
    all_ok = True
    for m in metrics:
        all_ok = all_ok and m.ok
        lines.append(f"{m.name:44s} {m.value:8.2f}  {'PASS' if m.ok else 'FAIL'}  {m.band}")
    lines.append(f"\n{'ALL TARGETS MET' if all_ok else 'TEXTURE OFF-TARGET'}")
    return "\n".join(lines), all_ok


if __name__ == "__main__":
    assert len(sys.argv) == 2, "usage: python tools/texture_gate.py <path-to.note>"
    text, ok = render(sys.argv[1])
    print(text)
    raise SystemExit(0 if ok else 1)
