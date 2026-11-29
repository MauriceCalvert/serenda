"""The carrier's RHYTHM: one authored beat-long cell tiled across the span (`data/counterpoint/carrier_rhythm.yaml`).

A carrier figure used to draw each duration independently from the corpus note-value mix
(`counterpoint.diminish._draw_fill`), so no two beats shared a rhythm and no pulse formed. Bach's
two-voice figuration holds ONE rhythmic cell across a span; this module draws that cell once, by the same
stable hash as the rest of the executor (A005: no RNG), and tiles it. The cell's durations must be legal in
the solve's window; a span the cells cannot tile exactly ends in the longest legal values that fit."""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

from common.constants import _ROOT
from common.hashdraw import weighted_choice
from common.yaml_cache import read_yaml
from counterpoint.duration_window import DurationWindow

_PATH: Path = _ROOT / "data" / "counterpoint" / "carrier_rhythm.yaml"
_BEAT: Fraction = Fraction(1, 4)


def _cells() -> list[tuple[float, tuple[Fraction, ...]]]:
    """(weight, durations) per authored cell, validated: each sums to one beat."""
    assert _PATH.is_file(), f"carrier rhythm cells not found: {_PATH}"
    raw = read_yaml(_PATH)
    assert isinstance(raw, dict) and isinstance(raw.get("cells"), list) and raw["cells"], (
        f"{_PATH}: needs a non-empty `cells:` list")
    out: list[tuple[float, tuple[Fraction, ...]]] = []
    for cell in raw["cells"]:
        assert isinstance(cell, dict) and set(cell) == {"weight", "durations"}, (
            f"{_PATH}: a cell is {{weight, durations}}, got {cell!r}")
        weight: float = float(cell["weight"])
        durations: tuple[Fraction, ...] = tuple(Fraction(str(d)) for d in cell["durations"])
        assert weight > 0.0 and durations, f"{_PATH}: cell {cell!r} needs a positive weight and durations"
        assert sum(durations) == _BEAT, f"{_PATH}: cell {cell!r} sums to {sum(durations)}, not one beat {_BEAT}"
        out.append((weight, durations))
    return out


def cell_fill(budget: Fraction, window: DurationWindow, token: str) -> list[Fraction]:
    """A duration sequence filling *budget* exactly: the cell drawn for *token*, tiled whole beat by whole
    beat, then the legal values that fit the remainder, longest first. Every duration is in *window*."""
    assert budget >= 0 and (budget / window.unit).denominator == 1, f"budget {budget} off the {window.unit} grid"
    cells = [(w, d) for w, d in _cells() if all(x in window.legal_durations for x in d)]
    assert cells, f"window {list(window.legal_durations)} excludes every carrier rhythm cell"
    cell: tuple[Fraction, ...] = weighted_choice(token, [d for _w, d in cells], [w for w, _d in cells])
    out: list[Fraction] = []
    remaining: Fraction = budget
    while remaining >= _BEAT:
        out.extend(cell)
        remaining -= _BEAT
    for legal in sorted(window.legal_durations, reverse=True):
        while remaining >= legal:
            out.append(legal)
            remaining -= legal
    assert remaining == 0, f"carrier rhythm left {remaining} of {budget} unfilled"
    return out
