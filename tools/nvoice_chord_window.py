"""`tHarmony`'s beat-window chord labels, and where a pitch class sits inside one.

A Tier-2 layer, refused when it is stale. What a quality IS comes from `theory.chord_spelling`, the
ONE home of that table -- "a second copy of this table is the kind of duplication that stays correct
until exactly the moment it matters". The offsets are a set; sorted, they are the tertian stack, whose
first three are root, third and fifth for every quality the corpus labels.
"""
from __future__ import annotations

import bisect
import sqlite3
from dataclasses import dataclass
from typing import Sequence

from analysis.io.corpus_provenance import require_current_interpret
from theory.chord_spelling import QUALITY_OFFSETS
from nvoice_settings import EPS, PITCH_CLASSES


# A007: `theory.chord_spelling` is the ONE home of what a quality is ("a second copy of this table is the
# kind of duplication that stays correct until exactly the moment it matters"), so this module reads it
# rather than restating it. The offsets are a set; sorted they are the tertian stack, whose first three
# are root, third and fifth for every template the corpus labels.
TRIAD_SIZE = 3

# The tertian stack read as names, in order. A007: three S0 tools spelled this tuple; it lives once here
# beside the table it indexes.
CHORD_MEMBER_NAMES = ("root", "third", "fifth", "seventh")

_HARMONY_SQL = "SELECT onset, span, root_pc, quality FROM tHarmony WHERE movement = ? ORDER BY onset"

@dataclass(frozen=True)
class ChordWindow:
    onset: float
    end: float
    root_pc: int
    quality: str
    members: frozenset[int]    # every labelled pc (sevenths included)
    triad: frozenset[int]      # root, third, fifth

def chord_window(onset: float, span: float, root_pc: int, quality: str) -> ChordWindow:
    assert quality in QUALITY_OFFSETS, f"tHarmony quality {quality!r} is not one of {sorted(QUALITY_OFFSETS)}"
    assert span > 0, f"tHarmony window at {onset} has span {span}; a window must have length"
    assert 0 <= root_pc < PITCH_CLASSES, f"tHarmony root_pc {root_pc} outside 0..11"
    intervals = sorted(QUALITY_OFFSETS[quality])
    return ChordWindow(onset=onset, end=onset + span, root_pc=root_pc, quality=quality,
                       members=frozenset((root_pc + i) % PITCH_CLASSES for i in intervals),
                       triad=frozenset((root_pc + i) % PITCH_CLASSES for i in intervals[:TRIAD_SIZE]))

def chord_windows(conn: sqlite3.Connection, db_path: str, movement_id: int) -> tuple[ChordWindow, ...]:
    """tHarmony beat-window labels (Tier 2: refused when the layer is stale). They label sevenths generously (sec 3.5)."""
    require_current_interpret(conn, db_path)
    return tuple(chord_window(float(o), float(s), int(r), str(q)) for o, s, r, q in conn.execute(_HARMONY_SQL, (movement_id,)))

def is_seventh(window: ChordWindow) -> bool:
    """Does this labelled chord carry a seventh above its root? (More members than a triad.)"""
    return len(QUALITY_OFFSETS[window.quality]) > TRIAD_SIZE

def seventh_pc(window: ChordWindow) -> int:
    """The pitch class of a seventh chord's seventh -- the fourth degree of its tertian stack."""
    assert is_seventh(window), f"{window.quality!r} is a triad; it has no seventh"
    return (window.root_pc + sorted(QUALITY_OFFSETS[window.quality])[TRIAD_SIZE]) % PITCH_CLASSES

def chord_member_pcs(root_pc: int, quality: str) -> dict[str, int]:
    """A labelled chord's members by NAME -- root, third, fifth and (when it has one) seventh.

    The tertian stack in order, read off `theory.chord_spelling`'s one table (A007): a set of offsets
    sorted IS root, third, fifth, seventh for every quality the corpus labels.
    """
    assert quality in QUALITY_OFFSETS, f"tHarmony quality {quality!r} is not one of {sorted(QUALITY_OFFSETS)}"
    return {CHORD_MEMBER_NAMES[i]: (root_pc + iv) % PITCH_CLASSES
            for i, iv in enumerate(sorted(QUALITY_OFFSETS[quality]))}

def chord_degree(window: ChordWindow, pc: int) -> str:
    """Where a pitch class sits in a labelled chord: root, third, fifth, seventh, or non_chord."""
    members = chord_member_pcs(window.root_pc, window.quality)
    named = [name for name, member in members.items() if member == pc]
    return named[0] if named else "non_chord"

def chord_at(windows: Sequence[ChordWindow], t: float) -> ChordWindow | None:
    i = bisect.bisect_right(windows, t + EPS, key=lambda w: w.onset) - 1
    return windows[i] if i >= 0 and windows[i].end > t + EPS else None
