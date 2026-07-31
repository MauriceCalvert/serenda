"""The Tier-2 read edge: which movements are interpretable, and their decorated notes.

Every Tier-2 pass reads through here, so the three things the old `analysis/interpret/`
resolved per module are resolved ONCE:

  * THE ROSTER. The unit is the movement, taken from `vMovement` -- the header/membership
    surface -- never from a raw id. `piece_ids` is gone with `tPiece`. The view resolves
    `preferred` (E14), so a Tier-2 pass never chooses between two readings of one movement.
  * THE NOTES. Read through `decorate_read.read_movement`, which has no default melodic-doubt
    policy, so each pass NAMES its policy at its call site. That forcing function must not be
    bypassed and is not re-implemented here: this module has no SQL of its own against
    `tNoteDeco`. Tier 2's chosen policy is `'flagged'` with an explicit branch -- see
    `MEL_POLICY` below.
  * THE BAR AXIS. Three Tier-2 layers are bar-keyed (`tKeyArea`, `tCadence`, `tSection`) and
    a movement whose metre the corpus refused carries no bar at all, rather than having one
    defaulted to 4/4. `bar_range` returns None for those, and the bar-keyed passes SKIP them
    and report the count. A key area over invented bars would be a Tier-2 label resting on
    the exact SPEC section 0 sin this corpus exists to retire.

BARS RESTART AT 1 FOR EACH MOVEMENT (E2/E13). They used to be FILE-ABSOLUTE -- the third
movement of a combined file opened at bar 214 -- because the bar axis was a property of the
source. It is now the movement's own: `canonical_quantise` takes the movement's first onset
as its bar 1, since a movement's notes are exactly the notes under its actuators (E3) and no
stored window is involved.

`bar_range` still returns the PAIR rather than a maximum, and that is not vestigial: a
movement whose opening bars carry no sounding note legitimately starts above 1, so nothing
downstream may assume the low bound either way.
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
    """A movement's Tier-2 identity: enough to label a row and to state its work's genre.

    NO `variant`. A work's key is catalog + catalog_number and nothing else (E1), so there
    is no variant to carry; `vMovement.section` is not a replacement for it, being the
    catalogue's own section label and a different fact entirely.

    `work_genre` REPLACES a catalogue read. It comes from `tWork.genre` (E16 moved genre
    into the schema), so T6 takes the movement's form witness from the DB rather than
    re-opening `bach_catalogue.yaml` at interpret time -- which E11 forbids outright: after
    the build the DB is authoritative and nothing joins to the catalogue at read time.
    """
    movement:       int
    work:           int
    catalog:        str
    catalog_number: str
    work_title:     str
    work_genre:     str
    ordinal:        int
    movement_title: str


def movements(conn: sqlite3.Connection) -> list[MovementRef]:
    """Every preferred movement, in id order."""
    rows = conn.execute(
        "SELECT ID, work, catalog, catalog_number, work_title, work_genre, ordinal, "
        "movement_title FROM vMovement ORDER BY ID").fetchall()
    assert rows, (
        "vMovement is empty, so this DB has no canonical movements to interpret. Either the "
        "selection phase has not run or the view is missing -- interpreting nothing and "
        "reporting success is how an unfinished corpus passes for an analysed one.")
    return [MovementRef(movement=int(r[0]), work=int(r[1]), catalog=str(r[2]),
                        catalog_number=str(r[3]), work_title=str(r[4]),
                        work_genre=str(r[5] or ""), ordinal=int(r[6]),
                        movement_title=str(r[7])) for r in rows]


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


def by_stream(rows: list[DecoNote]) -> dict[int, list[DecoNote]]:
    """Notes grouped by ACTUATOR, each list in (offset, midi) order.

    The read unit is the given actuator, not a voice: the voice surface was excised (SPEC
    section 4a) and the old code used the voice as an opaque label, so every Tier-2 pass
    that grouped by voice groups by actuator unchanged. Re-sorting is not optional -- the SQL
    order is an identity order, and anything indexing a neighbour needs a positional one
    (#0193).
    """
    grouped: dict[int, list[DecoNote]] = {}
    for row in rows:
        grouped.setdefault(row.actuator, []).append(row)
    for stream in grouped.values():
        stream.sort(key=lambda n: (n.offset, n.midi))
    return grouped


def lowest_stream(rows: list[DecoNote]) -> int | None:
    """The actuator with the lowest mean pitch -- the bass-bearing line.

    Replaces `bass_voice`, which asked the same question of the excised voice label. Mean
    pitch is what both old implementations used, so the substitution is faithful; where one
    actuator carries two lines its mean sits between them, which is the accepted cost of
    reading streams (the separator was built, measured and refused -- SPEC section 4a).

    MEAN PITCH, NEVER `tActuator.ordinal`. The ordinal is MIDI order and is explicitly NOT
    register (E7): over 1202 multi-actuator movements it runs top-line-first in 787 and
    bass-first in 9, so reading it as register would name the treble as the bass two thirds
    of the time.

    The tie-break changed with the key and is stated rather than slipped in: `sorted` over
    integer actuator ids resolves an exact mean-pitch tie by LOWEST ACTUATOR ID -- MIDI
    order -- where it used to resolve lexicographically over `'<track>:<channel>'`. Both are
    arbitrary; this one is at least a stated convention.
    """
    sums: dict[int, list[int]] = {}
    for n in rows:
        acc = sums.setdefault(n.actuator, [0, 0])
        acc[0] += n.midi
        acc[1] += 1
    if not sums:
        return None
    return min(sorted(sums), key=lambda s: sums[s][0] / sums[s][1])
