"""Independent repetition auditor for out_woven_A.json.

Law audited (repetition only):
  - A voice stating the IDENTICAL bar (pitches + rhythm) 3x consecutively = violation.
  - A voice stating identical rhythm + contour (interval sequence) 4x consecutively = violation.
  - Transposed copies are legal (under the identical-bar rule; the contour rule catches them at 4x).
Also reports the maximum consecutive identical-bar run and identical-contour run per voice.
"""
from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path
from typing import Any

SURFACE = Path(__file__).with_name("out_woven_A.json")
N_BARS = 18
N_VOICES = 3


def load_notes() -> list[tuple[Fraction, Fraction, int, int]]:
    raw = json.loads(SURFACE.read_text(encoding="utf-8"))
    notes: list[tuple[Fraction, Fraction, int, int]] = []
    for row in raw["notes"]:
        onset, duration, _spelled, midi, voice, _prov = row
        notes.append((Fraction(onset), Fraction(duration), int(midi), int(voice)))
    notes.sort(key=lambda n: (n[3], n[0], n[2]))
    return notes


def bars_for_voice(
    notes: list[tuple[Fraction, Fraction, int, int]], voice: int
) -> list[list[tuple[Fraction, Fraction, int]]]:
    """Bar b (0-based) holds (offset_in_bar, duration, midi) for notes with onset in [b, b+1)."""
    bars: list[list[tuple[Fraction, Fraction, int]]] = [[] for _ in range(N_BARS)]
    for onset, duration, midi, v in notes:
        if v != voice:
            continue
        bar = int(onset)  # floor; onsets are non-negative Fractions
        assert 0 <= bar < N_BARS, f"onset {onset} outside the declared {N_BARS} bars"
        bars[bar].append((onset - bar, duration, midi))
    for content in bars:
        content.sort()
    return bars


def exact_signature(bar: list[tuple[Fraction, Fraction, int]]) -> tuple[Any, ...]:
    """Pitches + rhythm, exact."""
    return tuple((off, dur, midi) for off, dur, midi in bar)


def contour_signature(bar: list[tuple[Fraction, Fraction, int]]) -> tuple[Any, ...]:
    """Rhythm (offsets+durations) + contour (successive interval sequence in semitones)."""
    rhythm = tuple((off, dur) for off, dur, _midi in bar)
    intervals = tuple(bar[i + 1][2] - bar[i][2] for i in range(len(bar) - 1))
    return (rhythm, intervals)


def runs(signatures: list[tuple[Any, ...]]) -> list[tuple[int, int]]:
    """Consecutive equal-signature runs as (start_bar_0based, length)."""
    out: list[tuple[int, int]] = []
    start = 0
    for i in range(1, len(signatures) + 1):
        if i == len(signatures) or signatures[i] != signatures[i - 1]:
            out.append((start, i - start))
            start = i
    return out


def main() -> None:
    notes = load_notes()
    report: dict[str, Any] = {"violations": [], "max_runs": {}, "empty_bars": {}}
    for voice in range(N_VOICES):
        bars = bars_for_voice(notes, voice)
        empties = [b + 1 for b in range(N_BARS) if not bars[b]]
        report["empty_bars"][f"v{voice}"] = empties

        exact_sigs = [exact_signature(b) for b in bars]
        contour_sigs = [contour_signature(b) for b in bars]

        # Empty bars carry no statement: exclude them from "stating the identical bar" by
        # giving each empty bar a unique signature (so it also breaks any run through it).
        for i, b in enumerate(bars):
            if not b:
                exact_sigs[i] = ("EMPTY", i)
                contour_sigs[i] = ("EMPTY", i)

        exact_runs = runs(exact_sigs)
        contour_runs = runs(contour_sigs)

        max_exact = max((ln for st, ln in exact_runs if bars[st]), default=0)
        max_contour = max((ln for st, ln in contour_runs if bars[st]), default=0)
        report["max_runs"][f"v{voice}"] = {
            "identical_bar": max_exact,
            "identical_contour": max_contour,
        }

        for st, ln in exact_runs:
            if ln >= 3 and bars[st]:
                report["violations"].append(
                    {
                        "voice": voice,
                        "rule": "identical_bar_3x",
                        "bars_1based": [st + 1, st + ln],
                        "run_length": ln,
                        "bar_content": [
                            [str(o), str(d), m] for o, d, m in bars[st]
                        ],
                    }
                )
        for st, ln in contour_runs:
            if ln >= 4 and bars[st]:
                report["violations"].append(
                    {
                        "voice": voice,
                        "rule": "identical_rhythm_contour_4x",
                        "bars_1based": [st + 1, st + ln],
                        "run_length": ln,
                        "rhythm": [
                            [str(o), str(d)] for o, d in contour_sigs[st][0]
                        ],
                        "intervals": list(contour_sigs[st][1]),
                    }
                )

    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
