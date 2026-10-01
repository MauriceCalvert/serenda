"""figure_memory_f1_units -- F1's two reading units over one movement, the bar and the tHarmony chord window
(docs/Tier3_Design/figure_memory.md sec 2.1 F1), and the tally every F1/F6 statistic adds into.

Harvested from output/nvoice_parts/m1/understand/corpus_carry_probe.py (its `read` and the head of `analyse`,
:66-98). A unit holds every note STRUCK in it, all actuators merged, as (actuator, midi, onset key): the key is
the onset's place in the unit at GRID steps per whole note. The BAR unit is the probe's own. The WINDOW unit
reads the same statistics over tHarmony's chord windows: a note belongs to the window its onset lies in, and a
note in no window (tHarmony leaves gaps) is COUNTED as outside, never dropped.

A unit's CHORD is the one window that covers it whole. Every window covers itself. A bar has one only where a
single window spans the entire bar; a bar with a chord change, or one tHarmony does not cover, has none, and
every statistic that reads a chord counts it as unrooted.

The running actuator is pinned per movement (probe :86-89): the most distinct (bar, onset key) onsets, a tie
going to the actuator that sounds first (onset tick, then pitch) -- the probe's dict order.

Every function is pure over an `FmMovement` and its windows, so the M1.1 reporter reads ours through the same
code (sec 2.1 "Ours").
"""
from __future__ import annotations

import bisect
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Iterable, Mapping, Sequence

from figure_memory_corpus import FmActuator, FmMovement
from nvoice_chord_window import ChordWindow
from nvoice_settings import EPS

GRID = 384    # onset keys per whole note (corpus_carry_probe.py:40)
UNIT_BAR = "bar"
UNIT_WINDOW = "window"
Struck = tuple[int, int, int]    # (actuator ordinal, midi, onset key in the unit)


@dataclass(frozen=True)
class Units:
    unit: str                                    # UNIT_BAR or UNIT_WINDOW
    runner: int                                  # the pinned running actuator's ordinal
    members: Mapping[int, tuple[Struck, ...]]    # sounding unit (bar number, window index), ascending -> its notes
    chords: Mapping[int, int]                    # sounding unit -> the index of the one window covering it whole
    outside: int                                 # notes in no unit (bars: 0, the reader asserts the bar clock)


@dataclass(frozen=True)
class Tally:
    """Counts and value lists, added across units, movements and populations (`merged`)."""
    counts: Counter[str] = field(default_factory=Counter)
    lists: defaultdict[str, list[float]] = field(default_factory=lambda: defaultdict(list))


def merged(tallies: Iterable[Tally]) -> Tally:
    out = Tally()
    for t in tallies:
        out.counts.update(t.counts)
        for name, values in t.lists.items():
            out.lists[name].extend(values)
    return out


def onset_key(position: float) -> int:
    return int(round(position * GRID))


def runner_of(m: FmMovement) -> int:
    """The running actuator's ordinal, pinned for the whole movement (module docstring)."""
    assert m.actuators and all(a.notes for a in m.actuators), (
        f"{m.key.label}: every actuator read must sound a note; an empty actuator cannot be weighed as the runner")

    def weight(a: FmActuator) -> tuple[int, int, int]:
        return len({(n.bar, onset_key(n.in_bar)) for n in a.notes}), -a.notes[0].onset_tick, -a.notes[0].midi
    return max(m.actuators, key=weight).ordinal


def pitches(u: Units) -> dict[int, list[int]]:
    """S_u: each sounding unit's distinct struck pitches, ascending (probe :91)."""
    return {i: sorted({midi for _a, midi, _k in struck}) for i, struck in u.members.items()}


def _window_at(windows: Sequence[ChordWindow], t: float) -> int | None:
    i = bisect.bisect_right(windows, t + EPS, key=lambda w: w.onset) - 1
    return i if i >= 0 and windows[i].end > t + EPS else None


def bar_units(m: FmMovement, windows: Sequence[ChordWindow], runner: int) -> Units:
    members: defaultdict[int, list[Struck]] = defaultdict(list)
    for n in m.notes:
        members[n.bar].append((n.actuator, n.midi, onset_key(n.in_bar)))
    starts = {b: _window_at(windows, (b - 1) * m.bar_len) for b in members}
    chords = {b: i for b, i in starts.items() if i is not None and windows[i].end >= b * m.bar_len - EPS}
    return Units(UNIT_BAR, runner, {b: tuple(members[b]) for b in sorted(members)}, chords, 0)


def window_units(m: FmMovement, windows: Sequence[ChordWindow], runner: int) -> Units:
    members: defaultdict[int, list[Struck]] = defaultdict(list)
    notes = m.notes
    placed = [(n, i) for n in notes if (i := _window_at(windows, n.offset)) is not None]
    for n, i in placed:
        members[i].append((n.actuator, n.midi, onset_key(n.offset - windows[i].onset)))
    return Units(UNIT_WINDOW, runner, {i: tuple(members[i]) for i in sorted(members)}, {i: i for i in members},
                 len(notes) - len(placed))
