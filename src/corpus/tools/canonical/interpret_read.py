"""The Tier-2 read edge: which movements are interpretable, and their decorated notes.

Every Tier-2 pass reads through here, so the three things the old `analysis/interpret/`
resolved per module are resolved ONCE:

  * THE ROSTER. The unit is the movement, taken from `vMovement` -- the header/membership
    surface -- never from a raw id. `piece_ids` is gone with `tPiece`.
  * THE NOTES. Read through `decorate_read.read_movement`, which has no default melodic-doubt
    policy, so each pass NAMES its policy at its call site. That forcing function must not be
    bypassed and is not re-implemented here: this module has no SQL of its own against
    `tNoteDeco`. Tier 2's chosen policy is `'flagged'` with an explicit branch -- see
    `MEL_POLICY` below.
  * THE BAR AXIS. Three Tier-2 layers are bar-keyed (`tKeyArea`, `tCadence`, `tSection`) and
    24 movements carry no bar at all, because the corpus refused their metre rather than
    defaulting it to 4/4. `bar_range` returns None for those, and the bar-keyed passes SKIP
    them and report the count. A key area over invented bars would be a Tier-2 label resting
    on the exact S0 sin this corpus exists to retire.

Bars are FILE-ABSOLUTE (spec): a movement cut from a combined source starts at bar 137, not
bar 1. `bar_range` returns the pair so nothing downstream may assume 1.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from corpus.tools.canonical.decorate_read import DecoNote, read_movement

# TIER 2 READS 'flagged', AND BRANCHES. 'strict' would withhold `mel_interval` on 27% of
# notes, and every Tier-2 melodic pass (cells, theme) treats a None interval as a LINE
# BOUNDARY -- so strict would silently shred each line into fragments at every chord and every
# overlapped gate, inventing hundreds of thousands of false line ends. 'flagged' serves the
# interval and `mel_doubt` beside it, which is honest only for a consumer that branches: the
# melodic passes drop a WINDOW containing a doubtful note instead of ending the line there.
MEL_POLICY = "flagged"


@dataclass(frozen=True)
class MovementRef:
    """A movement's Tier-2 identity: enough to label a row and to find its catalogue work."""
    movement:       int
    work:           int
    catalog:        str
    catalog_number: str
    variant:        str
    work_title:     str
    ordinal:        int
    movement_title: str


def movements(conn: sqlite3.Connection) -> list[MovementRef]:
    """Every movement holding a canonical encoding, in id order."""
    rows = conn.execute(
        "SELECT ID, work, catalog, catalog_number, variant, work_title, ordinal, "
        "movement_title FROM vMovement ORDER BY ID").fetchall()
    assert rows, (
        "vMovement is empty, so this DB has no canonical movements to interpret. Either the "
        "selection phase has not run or the view is missing -- interpreting nothing and "
        "reporting success is how an unfinished corpus passes for an analysed one.")
    return [MovementRef(movement=int(r[0]), work=int(r[1]), catalog=str(r[2]),
                        catalog_number=str(r[3]), variant=str(r[4]), work_title=str(r[5]),
                        ordinal=int(r[6]), movement_title=str(r[7])) for r in rows]


def notes(conn: sqlite3.Connection, movement: int) -> list[DecoNote]:
    """The movement's decorated notes under Tier 2's declared melodic-doubt policy."""
    return read_movement(conn, movement, policy=MEL_POLICY)


def bar_range(rows: list[DecoNote]) -> tuple[int, int] | None:
    """(lowest, highest) bar, or None when the corpus refused this movement's metre.

    None is the signal to WITHHOLD every bar-keyed Tier-2 layer for the movement. It is
    all-or-nothing by construction -- a metre is refused for a whole source -- and invariant
    13 gates that, so a partial answer here would mean the corpus disagreed with itself.
    """
    bars = [r.bar for r in rows if r.bar is not None]
    if not bars:
        return None
    return min(bars), max(bars)


def by_stream(rows: list[DecoNote]) -> dict[str, list[DecoNote]]:
    """Notes grouped by STREAM, each list in (offset, midi) order.

    The read unit is the given `(track, channel)` stream, not a voice: the voice surface was
    excised (spec S4a) and the old code used the voice only as an opaque label, so every
    Tier-2 pass that grouped by voice groups by stream unchanged. Re-sorting is not optional
    -- the SQL order is an identity order, and anything indexing a neighbour needs a
    positional one (#0193).
    """
    grouped: dict[str, list[DecoNote]] = {}
    for row in rows:
        grouped.setdefault(row.stream, []).append(row)
    for stream in grouped.values():
        stream.sort(key=lambda n: (n.offset, n.midi))
    return grouped


def lowest_stream(rows: list[DecoNote]) -> str | None:
    """The stream with the lowest mean pitch -- the bass-bearing line.

    Replaces `bass_voice`, which asked the same question of the excised voice label. Mean
    pitch is what both old implementations used, so the substitution is faithful; where a
    stream carries two lines its mean sits between them, which is the accepted cost of
    reading streams (the separator was built, measured and refused -- spec S4a).
    """
    sums: dict[str, list[int]] = {}
    for n in rows:
        acc = sums.setdefault(n.stream, [0, 0])
        acc[0] += n.midi
        acc[1] += 1
    if not sums:
        return None
    return min(sorted(sums), key=lambda s: sums[s][0] / sums[s][1])
