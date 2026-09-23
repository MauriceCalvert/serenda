# lawcheck: M008 audit report, one flat function per step of the written-out-repeat measurement
"""Written-out repeats in a solo-string source: where they are, and whether the two passes agree.

Part of `tools/corpus/solo_strings_audit.py` (violin_prelude.md S5.1 "Repeats"). The idea is the cello
diagnostic's (`output/solo_strings_extraction/suite_repeats.py`): a repeat written out is the notes of
[s, s+L) recurring at [s+L, s+2L), so the merged line is compared with itself shifted by every lag L
on a fine onset grid (a slot per demisemiquaver, keyed by the set of pitches struck in it). A lag is
EXACT, in ticks, so a second pass that enters off its twin's place in the bar (#0474) is found and
named rather than missed, which a per-bar signature cannot do. Per-bar signatures are what the passes
are then REPORTED in: every difference is placed in pass 1's bar with its twin bar.

A window matches when its BODY -- all but its VOLTA, the last `_VOLTA_BARS` bars and never more than a
quarter of the section, where a first ending or the next section's upbeat lives -- disagrees at no more
than `_BODY_MISS` of its struck slots. Candidates are taken longest first; sections may share a volta's
worth of bars (an upbeat sits in the last bar of the section before). Where a section ends as the one
before it ends, its repeat can be read rotated onto that one; every equally good start is kept, and a
repeat another candidate clashes with slides to one that clears the clash, so the sections tile the
movement (1012/6: A 4 x2 + B 20 x2, not a 20-bar B swallowing A). A shorter repeat lying wholly inside
one PASS of a longer one is NESTED: when it begins where that pass begins and leaves a section's worth
of the pass after it, it is the shape of a repeat sign that jumped back to the wrong section (A A B A A
B, the cello's five playback errors); otherwise it is an internal literal repetition (a phrase and its
answer, 1007/6), reported and not judged. A section heard a third time is counted.

The two passes are compared note by note on their exact lag: every (onset, pitch) one pass has and the
other lacks, marked `tail` (inside the volta) or `body` (a written-out repeat has no business
differing there). Gate and velocity differences of matching notes are listed apart: performance,
recorded and never mined.

What this cannot see: a section entry that drifts against the PREVIOUS section rather than against its
own twin (four of the twelve #0474 cello seams were of that kind). The pass lag is then exact and only
the entry positions (`entry_at`) disagree, which is legitimate when two sections have different
upbeats; the comparator diff sees the drift as a run of disagreeing bars.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

from solo_strings_audit_midi import BarGrid, SourceNote, bar_quarters, locate
from solo_strings_audit_names import at_text, pitch_name, where_of

_SLOTS_PER_QUARTER: int = 8       # a demisemiquaver: the #0474 seam drifts were one to six of these
_MIN_SECTION_BARS: int = 4        # the shortest repeated section of BWV 1001-1012 (1010 Bourree II A)
_VOLTA_BARS: int = 2              # the longest first ending of BWV 1001-1006 (1003/3 B)
_VOLTA_PART: int = 4              # ... and never more than a quarter of its section
_BODY_MISS: float = 0.2           # one wrong bar in the 6-bar body of an 8-bar section is 1/6
_HASH_MASK: int = (1 << 62) - 1


@dataclass(frozen=True)
class Tandem:
    start: int                    # file tick of pass 1's first onset
    lag: int                      # ticks from pass 1 to pass 2
    passes: int
    nested: tuple[tuple[int, int, bool], ...]   # (start tick, lag, begins where its pass begins)


def _volta(lag: int, bar: int) -> int:
    """The tail of a section a first ending may occupy, in the unit `lag` and `bar` share."""
    return min(_VOLTA_BARS * bar, lag // _VOLTA_PART)


def _slot_hashes(notes: tuple[SourceNote, ...], origin: int, res: int) -> tuple[np.ndarray, dict]:
    struck: dict[int, list[int]] = defaultdict(list)
    first_tick: dict[int, int] = {}
    for note in notes:
        slot = (note.onset - origin) // res
        struck[slot].append(note.pitch)
        first_tick.setdefault(slot, note.onset)
    table = np.zeros(max(struck) + 1, dtype=np.int64)
    for slot, pitches in struck.items():
        table[slot] = (hash(tuple(sorted(pitches))) & _HASH_MASK) | 1
    return table, first_tick


def _window_counts(table: np.ndarray, lag: int, body: int) -> tuple[np.ndarray, np.ndarray]:
    a, b = table[:-lag], table[lag:]
    struck = (a != 0) | (b != 0)
    miss = (a != b) & struck
    cum_miss = np.concatenate(([0], np.cumsum(miss)))
    cum_struck = np.concatenate(([0], np.cumsum(struck)))
    return cum_miss[body:] - cum_miss[:-body], cum_struck[body:] - cum_struck[:-body]


def _candidates(table: np.ndarray, bar_slots: int) -> list[tuple[int, int, int, tuple[int, ...]]]:
    """(misses, start slot, lag slots, admissible starts): the best start of every run of matching
    windows, per lag, with every start of the run that matches as well (a section whose end equals
    the end of the section before can be read rotated; selection picks among these)."""
    found = []
    for lag in range(_MIN_SECTION_BARS * bar_slots, (len(table) + _VOLTA_BARS * bar_slots) // 2 + 1):
        volta = _volta(lag, bar_slots)
        misses, struck = _window_counts(table, lag, lag - volta)
        head = table[: len(misses)]
        ok = (head != 0) & (head == table[lag: lag + len(misses)]) & (misses <= _BODY_MISS * struck)
        starts = np.nonzero(ok)[0]
        runs = np.split(starts, np.nonzero(np.diff(starts) > volta)[0] + 1) if len(starts) else []
        for run in runs:
            least = int(misses[run].min())
            ties = tuple(int(x) for x in run[misses[run] == least])
            found.append((least, ties[0], lag, ties))
    return found


def _agrees(one: np.ndarray, other: np.ndarray) -> bool:
    struck = (one != 0) | (other != 0)
    return bool(((one != other) & struck).sum() <= _BODY_MISS * struck.sum())


def _passes(table: np.ndarray, start: int, lag: int, bar_slots: int) -> int:
    """How many times the section is heard: 2, or more when a further copy follows the second."""
    body = lag - _volta(lag, bar_slots)
    one = table[start: start + body]
    count = 2
    while start + count * lag + body <= len(table) and _agrees(
            one, table[start + count * lag: start + count * lag + body]):
        count += 1
    return count


def _overlap(lo: int, hi: int, other_lo: int, other_hi: int) -> int:
    return min(hi, other_hi) - max(lo, other_lo)


def _home(start: int, lag: int, kept: list[list], bar_slots: int) -> tuple[list, bool] | None:
    """The nested list of the kept repeat one of whose PASSES holds this candidate, and whether the
    candidate replays from that pass's start with at least a section's worth of the pass after it."""
    for k_start, k_lag, nested, _ in kept:
        volta = _volta(k_lag, bar_slots)
        for lo in (k_start, k_start + k_lag):
            if _overlap(start, start + 2 * lag, lo, lo + k_lag) >= 2 * lag - volta:
                rest = lo + k_lag - (start + 2 * lag)
                return nested, abs(start - lo) <= volta and rest >= _MIN_SECTION_BARS * bar_slots
    return None


def _clashes(start: int, lag: int, kept: list[list], bar_slots: int) -> list[list]:
    return [k for k in kept if _overlap(start, start + 2 * lag, k[0], k[0] + 2 * k[1]) > _volta(k[1], bar_slots)]


def _make_room(start: int, lag: int, kept: list[list], bar_slots: int) -> bool:
    """Slide each kept repeat this candidate clashes with to another of its admissible starts, when
    that clears the clash without a new one -- sections tile the movement, so coverage wins."""
    moves = []
    for clash in _clashes(start, lag, kept, bar_slots):
        others = [k for k in kept if k is not clash]
        free = [s for s in clash[3] if not _clashes(s, clash[1], others, bar_slots)
                and _overlap(s, s + 2 * clash[1], start, start + 2 * lag) <= _volta(lag, bar_slots)]
        if not free:
            return False
        moves.append((clash, min(free, key=lambda s: abs(s - clash[0]))))
    for clash, new_start in moves:
        clash[0] = new_start
    return True


def find_tandems(notes: tuple[SourceNote, ...], grid: BarGrid) -> list[Tandem]:
    """Every written-out repeat, in order of its first pass: longest first, a nested one recorded
    against the pass that holds it, a clashing one kept when the repeats it clashes with can slide."""
    assert grid.ppq % _SLOTS_PER_QUARTER == 0, f"ppq {grid.ppq} is not a multiple of {_SLOTS_PER_QUARTER}"
    res = grid.ppq // _SLOTS_PER_QUARTER
    table, first_tick = _slot_hashes(notes, grid.origin, res)
    bar_slots = int(bar_quarters(grid, notes[0].onset) * _SLOTS_PER_QUARTER)
    kept: list[list] = []
    for _, start, lag, ties in sorted(_candidates(table, bar_slots), key=lambda c: (-c[2], c[0], c[1])):
        home = _home(start, lag, kept, bar_slots)
        if home is not None:
            home[0].append((first_tick[start], first_tick[start + lag] - first_tick[start], home[1]))
            continue
        if _clashes(start, lag, kept, bar_slots) and not _make_room(start, lag, kept, bar_slots):
            continue
        kept.append([start, lag, [], ties])
    return sorted((Tandem(start=first_tick[s], lag=first_tick[s + lag] - first_tick[s],
                          passes=_passes(table, s, lag, bar_slots), nested=tuple(sorted(n)))
                   for s, lag, n, _ in kept), key=lambda t: t.start)


def _pass_notes(notes: tuple[SourceNote, ...], lo: int, hi: int) -> dict[tuple[int, int], list]:
    rows: dict[tuple[int, int], list] = defaultdict(list)
    for note in notes:
        if lo <= note.onset < hi:
            rows[(note.onset - lo, note.pitch)].append(note)
    return rows


def _performance(one: dict, two: dict, grid: BarGrid) -> list[dict]:
    rows = []
    for key in sorted(set(one) & set(two)):
        for first, second in zip(one[key], two[key]):
            gates = (first.release - first.onset, second.release - second.onset)
            if gates[0] != gates[1] or first.velocity != second.velocity:
                rows.append(where_of(grid, first.onset) | {
                    "pitch": pitch_name(key[1]), "gate": list(gates),
                    "velocity": [first.velocity, second.velocity]})
    return rows


def compare_passes(notes: tuple[SourceNote, ...], grid: BarGrid, tandem: Tandem) -> dict:
    """Pass 1 against pass 2, note by note on the exact lag."""
    one = _pass_notes(notes, tandem.start, tandem.start + tandem.lag)
    two = _pass_notes(notes, tandem.start + tandem.lag, tandem.start + 2 * tandem.lag)
    tail_from = tandem.lag - _volta(tandem.lag, int(bar_quarters(grid, tandem.start) * grid.ppq))
    by_place: dict[int, dict] = {}
    for key in sorted(set(one) | set(two)):
        extra = len(one.get(key, [])) - len(two.get(key, []))
        if extra == 0:
            continue
        rel = key[0]
        entry = by_place.setdefault(rel, where_of(grid, tandem.start + rel) | {
            "twin_bar": locate(grid, tandem.start + tandem.lag + rel)[0],
            "where": "tail" if rel >= tail_from else "body", "pass1": [], "pass2": []})
        entry["pass1" if extra > 0 else "pass2"] += [pitch_name(key[1])] * abs(extra)
    return {"differences": [by_place[k] for k in sorted(by_place)],
            "performance": _performance(one, two, grid)}


def _span(grid: BarGrid, tandem: Tandem) -> tuple[int, int, Fraction, Fraction]:
    """(first bar, bars per pass, entry position, drift of the twin's entry) -- drift in quarters,
    signed and under half a bar, so a pass 8 bars less 336 ticks reads 8 bars, drift -336."""
    first, entry = locate(grid, tandem.start)
    second, twin_entry = locate(grid, tandem.start + tandem.lag)
    bar = bar_quarters(grid, tandem.start)
    drift = twin_entry - entry
    carry = (1 if drift > bar / 2 else 0) - (1 if drift <= -bar / 2 else 0)
    return first, second - first + carry, entry, drift - carry * bar


def section_map(tandems: list[Tandem], grid: BarGrid, last_bar: int) -> list[dict]:
    """Repeated sections in bars, labelled in order, with the unrepeated spans between them."""
    sections, bar, label = [], 1, ord("A")
    for tandem in tandems:
        first, bars, entry, drift = _span(grid, tandem)
        if first > bar:
            sections.append({"label": "-", "first_bar": bar, "bars": first - bar, "passes": 1})
        same_metre = bar_quarters(grid, tandem.start) == bar_quarters(grid, tandem.start + tandem.lag)
        sections.append({
            "label": chr(label), "first_bar": first, "bars": bars, "passes": tandem.passes,
            "entry_at": at_text(entry), "lag_ticks": tandem.lag, "on_grid": drift == 0 and same_metre,
            "entry_drift_ticks": int(drift * grid.ppq),
            "nested": [where_of(grid, s) | {"lag_ticks": lag, "at_pass_start": at_start}
                       for s, lag, at_start in tandem.nested]})
        label += 1
        bar = first + tandem.passes * bars
    if bar <= last_bar:
        sections.append({"label": "-", "first_bar": bar, "bars": last_bar - bar + 1, "passes": 1})
    return sections


def section_summary(sections: list[dict]) -> str:
    return " + ".join(f"{s['label']} {s['bars']}" + (f" x{s['passes']}" if s["passes"] > 1 else "")
                      for s in sections)


def repeat_report(notes: tuple[SourceNote, ...], grid: BarGrid, last_bar: int) -> dict:
    tandems = find_tandems(notes, grid)
    sections = section_map(tandems, grid, last_bar)
    passes = [where_of(grid, t.start) | {"lag_ticks": t.lag} | compare_passes(notes, grid, t)
              for t in tandems]
    return {"sections": sections, "summary": section_summary(sections), "passes": passes}
