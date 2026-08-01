"""A movement's bar grid, DERIVED from the given ticks rather than read off the notes.

`tNote.rawOffset` / `Offset` / `bar` / `beat` are stamped by `canonical_quantise`. For one
build they were anchored on the movement's FIRST NOTE rather than on
`tMovement.origin_tick` -- #0225's fix reached `_origin()` and not the function that stamps
the grid -- so every movement opening on a rest, an upbeat or a window boundary carried a
silently rotated grid. Bach's Invention 1 opens with a semiquaver rest, and the corpus
stamped its first note as bar 1 beat 1. **Fixed and rebuilt 2026-08-01**; the stored columns
are now correct, and certify's `origin_tick` rule holds them so.

This module was written while they were not, and it stays, because what it does is right
independently of that: it takes the grid from the facts the corpus states rather than from
the columns something else derived. That is the difference between a reader that was correct
by luck for one build and one that cannot be wrong. It never repaired the bad columns --
repairing a value downstream is illegal (CLAUDE.md "Problem Handling"; D008), and a reader
that added the rotation back would have been a second, silently divergent grid. It ignores
them, and computes from the two facts the corpus states authoritatively:

  * `tNote.onset_tick` -- GIVEN, never derived (`canonical_reader` already orders by it
    "never by the derived `rawOffset`/`Offset`"); this module extends that rule from
    ordering to VALUES, which is the same rule;
  * `tMovement.origin_tick` -- the notated start, decided once at load by the pure
    `plan_metre.notated_origin` and correct in the live corpus.

Every helper it composes with is the corpus's own (`movement_metre`, `whole_notes`,
`bar_and_beat`), so this is the SAME authority that was meant to assign bar and beat, read
through the anchor that was meant to be used -- not a second walk that could drift (A007).
Once #0225's second fix is rebuilt into the corpus this module's output and the stored
columns agree -- verified 2026-08-01 on the rebuild: 0 of 1,838 metred movements disagree.
Proving that is CERTIFY's job, not this module's; see `anacrusis()` below for the mistake
of trying to do it here.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from fractions import Fraction

from corpus.tools.canonical.canonical_quantise import movement_metre, movement_origin
from corpus.tools.canonical.quantise_grid import whole_notes
from corpus.tools.canonical.quantise_rebar import MetreMap, bar_and_beat

_PPQ_SQL = """
    SELECT f.ppq FROM tMovement m JOIN tFile f ON f.ID = m.file WHERE m.ID = :movement
"""


@dataclass(frozen=True)
class MovementGrid:
    """Everything needed to place a tick in the movement's own bars and beats."""
    origin_tick: int
    ppq: int
    metre: MetreMap

    def offset(self, *, onset_tick: int) -> Fraction:
        """A tick position as whole notes from the movement's NOTATED start."""
        assert onset_tick >= self.origin_tick, (
            f"onset_tick {onset_tick} precedes the movement's notated origin "
            f"{self.origin_tick}, so it sounds before the bar it would be numbered in. "
            f"Either the note belongs to another movement or origin_tick is wrong; "
            f"certify's field rule for origin_tick is what should have caught it.")
        return whole_notes(tick=onset_tick - self.origin_tick, ppq=self.ppq)

    def bar_beat(self, *, onset_tick: int) -> tuple[int, Fraction]:
        """The 1-based bar and denominator-unit beat of a tick position."""
        return bar_and_beat(offset=self.offset(onset_tick=onset_tick), metre=self.metre)


def movement_grid(conn: sqlite3.Connection, movement_id: int) -> MovementGrid:
    """The movement's grid, anchored on its notated origin.

    Refuses a movement whose metre map is unusable rather than defaulting: that absence is
    a fact the corpus states (see `analysis.io.barring`), and a `(4, 4)` guess is the sin
    the canonical corpus exists to retire.
    """
    row = conn.execute(_PPQ_SQL, {"movement": movement_id}).fetchone()
    assert row is not None, (
        f"movement {movement_id}: no tMovement/tFile row, so it has no ppq. Check "
        f"`SELECT * FROM vMovement WHERE ID = {movement_id}`.")
    ppq: int = int(row[0])
    # Through the corpus's own reader, never a second query for the same column: two
    # readings of one fact are free to diverge, which is exactly how #0225 half-landed.
    origin_tick: int = movement_origin(conn, movement_id=movement_id)
    metre: MetreMap = movement_metre(conn, movement_id=movement_id, ppq=ppq)
    assert metre.usable, (
        f"movement {movement_id}: its metre map is unusable ({metre.reason}), so it has "
        f"no bar grid to derive. Analyse a barrable movement "
        f"(analysis.io.barring.partition_barrable filters a slice), or repair the metre "
        f"at source in docs/Tier6_Reference/bach_catalogue.yaml and rebuild.")
    return MovementGrid(origin_tick=origin_tick, ppq=ppq, metre=metre)


def anacrusis(conn: sqlite3.Connection, movement_id: int) -> Fraction:
    """How far into its first bar the movement's first note sounds, in whole notes.

    Zero when it opens on the downbeat; otherwise the size of its upbeat or leading rest.
    A PROPERTY OF THE MUSIC, not a defect measure -- it reads the same before and after
    #0225's fix, because both anchors are unchanged by it.

    It was called `rotation` and documented as "how far the STORED grid is rotated from the
    derived one" for one commit. That was wrong twice over: it never compared the two grids,
    and using it to verify the rebuild returned an unchanged 443 that looked like a failed
    fix. The stored-versus-derived invariant is CERTIFY's (the `origin_tick` field rule
    checks the first note's `rawOffset` against its tick distance from the origin, on every
    movement), and duplicating it here would be a second gate free to disagree with it.
    """
    grid = movement_grid(conn, movement_id)
    row = conn.execute(
        "SELECT MIN(n.onset_tick) FROM tNote n JOIN tActuator a ON a.ID = n.actuator "
        "WHERE a.movement = :movement", {"movement": movement_id}).fetchone()
    assert row is not None and row[0] is not None, (
        f"movement {movement_id}: no notes, so there is no stored grid to compare.")
    first = grid.offset(onset_tick=int(row[0]))
    segment = grid.metre.segments[0]
    return first % Fraction(segment.num, segment.den)
