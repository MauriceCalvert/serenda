# lawcheck: M008 audit report, one flat function per step of the source-against-edition diff
"""The source against the comparator edition, bar by bar on the source's own bar grid.

Part of `tools/corpus/solo_strings_audit.py` (violin_prelude.md S5.2). The edition is PLAYED (repeats
expanded, `solo_strings_audit_score`) and slid onto the source by one shift: the source's first onset
minus the edition's first non-grace onset. That shift is itself a finding -- it must equal the
corpus's padded-bar convention (0 for a movement whose bar 1 is full, bar - pickup for an upbeat), or
the source's bar lines are rotated against the edition's.

Both sides are then bucketed on the SOURCE's grid and each bar's multiset of (position in the bar in
quarters, MIDI pitch) compared. A disagreeing bar is listed with both contents and one class, first
match wins:

- `ornament` the edition ornaments a note here (trill, turn, mordent, appoggiatura, grace, arpeggio)
             and every difference is that ornament realised: each extra source note lies within a
             whole tone of an ornamented pitch, inside its span (from a semiquaver before it to its
             tied end); each missing edition note is an ornamented or grace note, or lies in such a
             span; and the ornamented pitch itself still sounds in its span (a grace may go unplayed).
             Excused, not an error.
- `pitch`    same onsets, different pitches (a wrong note or a wrong accidental);
- `rhythm`   same pitches, different onsets;
- `missing`  the source lacks edition notes and adds none; `extra` the reverse;
- `mixed`    anything else.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from typing import Callable

from solo_strings_audit_midi import BarGrid, SourceNote, bar_quarters, locate_whole, quarters
from solo_strings_audit_names import at_text, pitch_name
from solo_strings_audit_score import ComparatorScore, ScoreNote

_QUARTERS_PER_WHOLE: int = 4
_NEIGHBOUR: int = 2                   # semitones: a trill, turn or mordent stays within a whole tone
_LEAD: Fraction = Fraction(1, 4)      # quarters: a realisation may start a semiquaver early
_RUN_BARS: int = 4                    # consecutive disagreeing bars that read as a drift, not a slip


@dataclass(frozen=True)
class Placed:
    bar: int
    at: Fraction
    pitch: int
    q: Fraction                       # quarters from the movement's notated start


@dataclass(frozen=True)
class BarDiff:
    bar: int
    source_only: tuple[Placed, ...]
    edition_only: tuple[Placed, ...]
    source: tuple[Placed, ...]
    edition: tuple[Placed, ...]


def alignment(notes: tuple[SourceNote, ...], grid: BarGrid, score: ComparatorScore) -> dict:
    """The shift that lays the edition on the source, and whether it keeps the edition's bar lines."""
    first_source = quarters(grid, notes[0].onset)
    first_edition = min(n.onset for n in score.notes if "grace" not in n.ornaments)
    shift = first_source - first_edition
    expected = score.first_bar - score.pickup if score.pickup else Fraction(0)
    return {"shift": shift, "expected_shift": expected, "grid_agrees": shift == expected}


def _place(grid: BarGrid, q: Fraction, pitch: int) -> Placed:
    bar, at = locate_whole(grid, q / _QUARTERS_PER_WHOLE)
    return Placed(bar=bar, at=at, pitch=pitch, q=q)


def bar_diffs(notes: tuple[SourceNote, ...], grid: BarGrid, score: ComparatorScore,
              shift: Fraction) -> tuple[list[BarDiff], int, int]:
    source = [_place(grid, quarters(grid, n.onset), n.pitch) for n in notes]
    edition = [_place(grid, n.onset + shift, n.pitch) for n in score.notes]
    by_bar: dict[int, tuple[list, list]] = defaultdict(lambda: ([], []))
    for placed in source:
        by_bar[placed.bar][0].append(placed)
    for placed in edition:
        by_bar[placed.bar][1].append(placed)
    diffs = []
    for bar in sorted(by_bar):
        mine, theirs = by_bar[bar]
        extra = Counter(map(_key, mine)) - Counter(map(_key, theirs))
        lack = Counter(map(_key, theirs)) - Counter(map(_key, mine))
        if not extra and not lack:
            continue
        diffs.append(BarDiff(bar=bar, source=tuple(mine), edition=tuple(theirs),
                             source_only=_pick(mine, extra), edition_only=_pick(theirs, lack)))
    return diffs, max(p.bar for p in source), max(p.bar for p in edition)


def _key(p: Placed) -> tuple[Fraction, int]:
    return p.at, p.pitch


def _pick(placed: list[Placed], wanted: Counter) -> tuple[Placed, ...]:
    left = Counter(wanted)
    chosen = []
    for p in sorted(placed, key=_key):
        if left[_key(p)] > 0:
            left[_key(p)] -= 1
            chosen.append(p)
    return tuple(chosen)


def _spans(score: ComparatorScore, shift: Fraction) -> list[tuple[Fraction, Fraction, ScoreNote]]:
    return [(n.onset + shift - _LEAD, max(n.end, n.onset + _LEAD) + shift, n)
            for n in score.notes if n.ornaments]


def _in_span(p: Placed, spans: list) -> bool:
    """The note lies inside an ornament's span, within a whole tone of the ornamented pitch."""
    return any(lo <= p.q < hi and abs(p.pitch - n.pitch) <= _NEIGHBOUR for lo, hi, n in spans)


def _is_ornament(diff: BarDiff, spans: list, source: tuple[Placed, ...], shift: Fraction) -> bool:
    here = [(lo, hi, n) for lo, hi, n in spans if any(lo <= p.q < hi for p in diff.edition + diff.source)]
    if not here:
        return False
    ornamented = {(n.onset + shift, n.pitch) for _, _, n in here}
    sounded = all("grace" in n.ornaments or any(p.pitch == n.pitch and lo <= p.q < hi for p in source)
                  for lo, hi, n in here)
    return (sounded and all(_in_span(p, here) for p in diff.source_only)
            and all((p.q, p.pitch) in ornamented or _in_span(p, here) for p in diff.edition_only))


_SHAPES: tuple[tuple[str, Callable[[BarDiff], bool]], ...] = (
    ("pitch", lambda d: sorted(p.at for p in d.source_only) == sorted(p.at for p in d.edition_only)),
    ("rhythm", lambda d: sorted(p.pitch for p in d.source_only) == sorted(p.pitch for p in d.edition_only)),
    ("missing", lambda d: not d.source_only),
    ("extra", lambda d: not d.edition_only),
)


def classify(diff: BarDiff, spans: list, source: tuple[Placed, ...], shift: Fraction) -> str:
    if _is_ornament(diff, spans, source, shift):
        return "ornament"
    return next((name for name, shape in _SHAPES if shape(diff)), "mixed")


def _notes_text(placed: tuple[Placed, ...]) -> list[str]:
    return [f"{at_text(p.at)} {pitch_name(p.pitch)}" for p in sorted(placed, key=_key)]


def disagreement_runs(bars: list[int]) -> list[list[int]]:
    """[first, last] of every run of at least `_RUN_BARS` consecutive disagreeing bars: the shape a
    drifted section entry or a missing or extra bar leaves behind it."""
    runs: list[list[int]] = []
    for bar in sorted(bars):
        if runs and bar == runs[-1][1] + 1:
            runs[-1][1] = bar
            continue
        runs.append([bar, bar])
    return [r for r in runs if r[1] - r[0] + 1 >= _RUN_BARS]


def _first_metre(grid: BarGrid) -> str:
    segment = grid.metre.segments[0]
    return f"{segment.num}/{segment.den}"


def comparator_report(notes: tuple[SourceNote, ...], grid: BarGrid, score: ComparatorScore) -> dict:
    align = alignment(notes, grid, score)
    diffs, source_bars, edition_bars = bar_diffs(notes, grid, score, align["shift"])
    spans = _spans(score, align["shift"])
    everything = tuple(_place(grid, quarters(grid, n.onset), n.pitch) for n in notes)
    rows = [{"bar": d.bar, "class": classify(d, spans, everything, align["shift"]),
             "source_only": _notes_text(d.source_only), "edition_only": _notes_text(d.edition_only),
             "source": _notes_text(d.source), "edition": _notes_text(d.edition)} for d in diffs]
    return {
        "files": list(score.files), "direction": "edition expanded to the source's played order",
        "shift_quarters": at_text(align["shift"]), "expected_shift_quarters": at_text(align["expected_shift"]),
        "grid_agrees": align["grid_agrees"], "edition_pickup_quarters": at_text(score.pickup),
        "edition_first_bar_quarters": at_text(score.first_bar),
        "source_bar1_quarters": at_text(bar_quarters(grid, grid.origin)),
        "source_bars": source_bars, "edition_bars": edition_bars,
        "edition_metres": list(score.metres), "source_metre": _first_metre(grid),
        "edition_fifths": sorted(set(score.fifths)),
        "edition_repeat_spans_quarters": [at_text(s) for s in score.repeat_spans],
        "edition_endings": list(score.endings),
        "classes": dict(Counter(r["class"] for r in rows)),
        "runs": disagreement_runs([r["bar"] for r in rows if r["class"] != "ornament"]),
        "disagreeing_bars": rows,
    }
