"""Bar-level GENERATOR-figure CLASSIFIERS for gesture mining (finding #118, D2).

Classify one voice's bars into the finer GENERATOR alphabet (gesture_stream_method.md
S3): 7 tonal figures from a bar's pitch sequence, 6 rhythmic figures from a bar's (beat,
duration) sequence -- ONE figure per bar, the granularity prove_v2/v3 mined and the
operator ear-approved (research scripts since deleted; read them under
`git show 0d63d788:src/corpus/research/`). Distinct from the ruler's 6-figure window-level measurement
alphabet (gesture_figures); the two are reconciled at deployment (S9). Early-return
classifiers (no if/elif dispatch, A001), ported from prove_v2. This is the MINING
side (analysis produces data/, A009); the alphabet CONSTANTS the composer consumes
live in ``gesture_stream.grammar_figures`` (src/), and the deployer + loader with them.
"""

from analysis.gesture.gesture_figures import Line

_LEAP: int = 5           # a bar with any interval this wide (semitones) is a leap
_STEP: int = 2           # <= a whole tone is scalar motion
_RUN_SHORT: float = 0.125
_QUARTER: float = 0.25


def bar_tonal(pitches: list[int]) -> str:
    """One tonal figure for a bar's pitch sequence (prove_v2.bar_tonal)."""
    if len(pitches) < 2:
        return "repeat"
    iv = [b - a for a, b in zip(pitches, pitches[1:])]
    net = pitches[-1] - pitches[0]
    if sum(1 for x in iv if x == 0) >= max(1, len(iv) // 2):
        return "repeat"
    if any(abs(x) >= _LEAP for x in iv):
        return "leap"
    if all(abs(x) <= _STEP for x in iv):
        return "scale_up" if net >= 2 else "scale_down" if net <= -2 else "neighbour"
    return "skip_up" if net > 0 else "skip_down" if net < 0 else "neighbour"


def bar_rhythm(beat_durs: list[tuple[float, float]]) -> str | None:
    """One rhythm figure for a bar's (beat, duration) sequence, None for an empty bar
    (prove_v2.bar_rhythm)."""
    n = len(beat_durs)
    if n == 0:
        return None
    if n == 1:
        return "sustain"
    durs = [d for _b, d in beat_durs]
    short = sum(1 for d in durs if d <= _RUN_SHORT)
    off = sum(1 for b, _d in beat_durs if abs(b - round(b)) > 0.01)
    if any(abs(d1 - 3 * d2) < 1e-6 for d1, d2 in zip(durs, durs[1:])):
        return "dotted"
    if short >= n * 0.6 and n >= 4:
        return "run"
    if off >= 2:
        return "syncope"
    if all(abs(d - _QUARTER) < 1e-6 for d in durs):
        return "plain"
    return "other"


def bar_figures(line: Line) -> dict[int, tuple[str, str]]:
    """{bar_number: (tonal_figure, rhythm_figure)} for a reduced voice line; empty-rhythm
    bars are dropped. Keyed by bar so succession reads consecutive bars and
    conversation aligns melody and bass on the SAME bar."""
    by_bar: dict[int, list[tuple[float, float, int]]] = {}
    for _offset, midi, dur, bar, beat in line:
        by_bar.setdefault(bar, []).append((beat, dur, midi))
    out: dict[int, tuple[str, str]] = {}
    for bar, raw in by_bar.items():
        notes = sorted(raw)
        rhythm = bar_rhythm([(b, d) for b, d, _m in notes])
        if rhythm is None:
            continue
        out[bar] = (bar_tonal([m for _b, _d, m in notes]), rhythm)
    return out
