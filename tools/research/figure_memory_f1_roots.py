"""figure_memory_f1_roots -- F1's statistic 12: strand motion by root motion
(docs/Tier3_Design/figure_memory.md sec 2.1 F1:194-195; output/nvoice_parts/m1/understand/corpus.md sec 2.4 (12)).

Over each adjacent pair (u, u+1) of sounding units, both with a chord (`figure_memory_f1_units`: every window; a
bar only where one window covers it whole), the ROOT MOTION is the interval class between the two tHarmony roots:
same 0, step 1-2, third 3-4, fifth 5 (a fourth is a fifth inverted), tritone 6. The strands of the pair are read
as statistic 2 (`figure_memory_f1_pairs`): nearest strands always, rank strands where the cardinalities are equal,
each tabled by its root motion. A pair lacking a chord on either side is counted as unrooted, never dropped.
F1 reads it on the pattern carry regime only.
"""
from __future__ import annotations

from typing import Sequence

from figure_memory_f1_pairs import klass, nearest_moves, rank_moves
from figure_memory_f1_row import strand_table
from figure_memory_f1_units import Tally, Units, pitches
from nvoice_chord_window import ChordWindow
from nvoice_settings import PITCH_CLASSES

ROOT_MOTIONS = ("fifth", "third", "step", "same", "tritone")
_BY_CLASS = {0: "same", 1: "step", 2: "step", 3: "third", 4: "third", 5: "fifth", 6: "tritone"}
UNROOTED = "unrooted"


def root_motion(r1: int, r2: int) -> str:
    d = (r2 - r1) % PITCH_CLASSES
    return _BY_CLASS[min(d, PITCH_CLASSES - d)]


def _motion(u: Units, windows: Sequence[ChordWindow], b: int) -> str:
    if b not in u.chords or b + 1 not in u.chords:
        return UNROOTED
    return root_motion(windows[u.chords[b]].root_pc, windows[u.chords[b + 1]].root_pc)


def root_tally(u: Units, windows: Sequence[ChordWindow]) -> Tally:
    t, s = Tally(), pitches(u)
    pairs = [(b, _motion(u, windows, b)) for b in sorted(s) if b + 1 in s]
    for b, motion in pairs:
        ds = rank_moves(s[b], s[b + 1]) if motion != UNROOTED else None
        near = nearest_moves(s[b], s[b + 1]) if motion != UNROOTED else []
        t.counts.update({"pairs": 1, f"{motion}:pairs": 1, f"{motion}:equal_card": ds is not None})
        t.counts.update(f"{motion}_near:{klass(d)}" for d in near)
        t.counts.update(f"{motion}_rank:{klass(d)}" for d in ds or ())
    return t


def root_table(t: Tally) -> dict[str, object]:
    c = t.counts
    return {"pairs": c["pairs"], "unrooted_pairs": c[f"{UNROOTED}:pairs"],
            "by_root_motion": {m: {"pairs": c[f"{m}:pairs"], "equal_cardinality": c[f"{m}:equal_card"],
                                   "rank_strands": strand_table(c, f"{m}_rank"),
                                   "nearest_strands": strand_table(c, f"{m}_near")} for m in ROOT_MOTIONS}}
