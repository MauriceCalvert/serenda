"""Four things the raw `tCadence` series counts twice, and what is left when they are not.

The corpus's `degree-arrival` detector states arrivals, not cadences, and the raw series
carries four artefacts that inflate any count taken off it. Each is REMOVED SEPARATELY and
COUNTED, and the cleaned series is reported BESIDE the raw one, never instead of it -- a
reader who disagrees with a pass can add its count back.

  1. **Duplicates.** The corpus holds 187 rows repeating a (movement, bar, type) already
     stated, and BWV 803's final is stored twice. One row per (bar, type).
  2. **A bar apart.** BWV 846 states an arrival at EVERY half bar. Two rows closer than
     `MIN_SPACING_BARS` are one cadence heard once; the stronger is kept, the earlier on a
     tie, because a cadence is named by its strongest statement.
  3. **On an entry.** A row within one bar of a detected entry is a subject restatement the
     arrival detector read as an arrival -- the thematic event is what the listener hears.
  4. **Inside a sequence.** A row inside a detected sequence run is a step of the pattern,
     not a punctuation of it.

`MIN_SPACING_BARS` is a REPORT GRID, not a musical threshold: it says how close two stated
rows must be before this mine treats them as one statement. Nothing downstream draws from
it, and the raw series is untouched.

Passes 3 and 4 need their populations from outside (the entry bars, the sequence runs), so
they are arguments -- this module decides nothing about what an entry or a sequence is.
"""
from __future__ import annotations

from dataclasses import dataclass

from common.constants import CORPUS_CADENCE_TYPES

# Two stated rows closer than this are one cadence for the purpose of counting them.
MIN_SPACING_BARS: int = 2
# How near an entry a row must fall to be read as that entry rather than as an arrival.
_ENTRY_REACH_BARS: int = 1

Row = tuple[int, str, int, str]


@dataclass(frozen=True)
class Hygiene:
    """What survives the four passes, and how many each removed."""
    kept: tuple[Row, ...]
    dropped_duplicate: int
    dropped_spacing: int
    dropped_near_entry: int
    dropped_in_sequence: int


def _dedupe(rows: list[Row]) -> list[Row]:
    """One row per (bar, type); the first stated wins, so strength is not reshuffled."""
    seen: set[tuple[int, str]] = set()
    out: list[Row] = []
    for row in rows:
        if (row[0], row[1]) in seen:
            continue
        seen.add((row[0], row[1]))
        out.append(row)
    return out


def _space(rows: list[Row]) -> list[Row]:
    """Collapse rows closer than `MIN_SPACING_BARS` bars, keeping the stronger."""
    out: list[Row] = []
    for row in rows:
        if out and row[0] - out[-1][0] < MIN_SPACING_BARS:
            if row[2] > out[-1][2]:
                out[-1] = row
            continue
        out.append(row)
    return out


def _inside_run(runs: tuple[tuple[int, int, int], ...], bar: int) -> bool:
    return any(first <= bar < first + length for first, length, _step in runs)


def clean(*, rows: list[Row], entry_bars: frozenset[int],
          runs: tuple[tuple[int, int, int], ...]) -> Hygiene:
    """The four passes, in order, each counted. `rows` are `(bar, type, strength, token)`."""
    for bar, ctype, _strength, _token in rows:
        assert ctype in CORPUS_CADENCE_TYPES, (
            f"cadence type {ctype!r} at bar {bar} is outside the closed set {CORPUS_CADENCE_TYPES}")
        assert bar >= 1, f"bar {bar} is not a 1-based bar number"
    assert all(bar >= 1 for bar in entry_bars), (
        "an entry bar of 0 means an offset was used where a 1-based bar was expected")
    ordered: list[Row] = sorted(rows)
    after_dupe: list[Row] = _dedupe(ordered)
    after_space: list[Row] = _space(after_dupe)
    after_entry: list[Row] = [
        row for row in after_space
        if not any(abs(row[0] - bar) <= _ENTRY_REACH_BARS for bar in entry_bars)]
    kept: list[Row] = [row for row in after_entry if not _inside_run(runs, row[0])]
    return Hygiene(kept=tuple(kept),
                   dropped_duplicate=len(ordered) - len(after_dupe),
                   dropped_spacing=len(after_dupe) - len(after_space),
                   dropped_near_entry=len(after_space) - len(after_entry),
                   dropped_in_sequence=len(after_entry) - len(kept))
