"""Coarse rhetorical phase map: exordium / body / conclusion (Tier 2, T4 `tSection`).

Ported from the retired `analysis/interpret/section.py` with ONE substantive change: it takes a
bar RANGE, not a `max_bar`.

Bars in this corpus are FILE-ABSOLUTE -- a windowed encoding's movement-relative bar is a
consumer derivation, never a stored rebase (spec) -- so a movement cut from a combined source
runs bars 137..180. The old `_thirds(max_bar)` split 1..max_bar, which for that movement invents
an exordium at bar 1 covering 136 bars of a different movement. The fault would have been
invisible: the rows are well-formed, the confidences unchanged, and only the numbers are wrong.

A SUBJECTIVE segmentation (low confidence -- the verify tail): the opening home statement is
the exordium, the final key area the conclusion, the modulating middle the body. With no
modulation detected the movement is split in thirds. Pure + deterministic.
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


def sections(areas: list[tuple[int, int, str]], bar_lo: int, bar_hi: int) -> list[Section]:
    """``areas`` = (bar_lo, bar_hi, key) key areas in order; ``bar_lo``/``bar_hi`` the
    movement's own absolute bar span. Consecutive same-key areas coalesce first (the windowed
    detector is granular); >=2 runs -> exordium = first run, conclusion = last run, body =
    between; otherwise split the movement's bars in thirds."""
    assert bar_lo <= bar_hi, (
        f"bar range {bar_lo}..{bar_hi} is inverted; a movement's lowest bar cannot exceed its "
        f"highest. Bars are file-absolute, so both come from the notes themselves.")
    runs = _merge_runs(areas)
    if len(runs) >= 2:
        return _by_areas(runs)
    return _thirds(bar_lo, bar_hi, runs[0][2] if runs else "?")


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


def _thirds(bar_lo: int, bar_hi: int, kind: str) -> list[Section]:
    span = bar_hi - bar_lo + 1
    if span < 3:
        return [Section("body", bar_lo, bar_hi, kind, _CONF_THIRDS)]
    a, b = bar_lo + span // 3 - 1, bar_lo + 2 * span // 3 - 1
    return [Section("exordium", bar_lo, a, kind, _CONF_THIRDS),
            Section("body", a + 1, b, kind, _CONF_THIRDS),
            Section("conclusion", b + 1, bar_hi, kind, _CONF_THIRDS)]
