"""Coarse rhetorical phase map: exordium / body / conclusion (spec T4 ``tSection``). A
SUBJECTIVE segmentation (low confidence -- the verify tail): the opening home statement
is the exordium, the final key area the conclusion, the modulating middle the body. With
no modulation detected the piece is split in thirds. Pure + deterministic.
"""
from __future__ import annotations

from dataclasses import dataclass

_CONF = 0.4         # by key areas -- still subjective
_CONF_THIRDS = 0.2  # no harmonic markers at all -- weaker


@dataclass(frozen=True)
class Section:
    phase: str
    bar_lo: int
    bar_hi: int
    kind: str
    confidence: float


def sections(areas: list[tuple[int, int, str]], max_bar: int) -> list[Section]:
    """``areas`` = (bar_lo, bar_hi, key) key areas in order. Consecutive same-key areas
    coalesce first (the windowed detector is granular); >=2 runs -> exordium=first run,
    conclusion=last run, body=between; otherwise split the bars in thirds."""
    runs = _merge_runs(areas)
    if len(runs) >= 2:
        return _by_areas(runs)
    return _thirds(max_bar, runs[0][2] if runs else "?")


def _merge_runs(areas: list[tuple[int, int, str]]) -> list[tuple[int, int, str]]:
    runs: list[tuple[int, int, str]] = []
    for lo, hi, key in areas:
        if runs and runs[-1][2] == key:
            runs[-1] = (runs[-1][0], hi, key)
        else:
            runs.append((lo, hi, key))
    return runs


def _by_areas(areas: list[tuple[int, int, str]]) -> list[Section]:
    first, last = areas[0], areas[-1]
    out = [Section("exordium", first[0], first[1], first[2], _CONF)]
    if last[0] > first[1] + 1:
        out.append(Section("body", first[1] + 1, last[0] - 1, "modulating", _CONF))
    out.append(Section("conclusion", last[0], last[1], last[2], _CONF))
    return out


def _thirds(max_bar: int, kind: str) -> list[Section]:
    if max_bar < 3:
        return [Section("body", 1, max(max_bar, 1), kind, _CONF_THIRDS)]
    a, b = max_bar // 3, 2 * max_bar // 3
    return [Section("exordium", 1, a, kind, _CONF_THIRDS),
            Section("body", a + 1, b, kind, _CONF_THIRDS),
            Section("conclusion", b + 1, max_bar, kind, _CONF_THIRDS)]
