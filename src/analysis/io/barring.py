"""Which movements the corpus could BAR -- served as a query, never assumed.

`tNote.bar`/`tNote.beat` are NULL for every note of a movement whose metre map was
unusable. That is DESIGNED behaviour and it is correct: `quantise_rebar` refuses to
invent a metre rather than repeat the old importer's `(4,4)` fallback, which quantised
every piece as 4/4 and is the sin the canonical corpus exists to retire. The absence is
therefore a FACT the corpus states, and this module is how the analysis layer reads it --
the same shape as `vNoteStrict`, which serves duration refusal as a query rather than as
a nullable column a consumer must remember to test.

The state is never PARTIAL: a movement is barred throughout or not at all (invariant 13
withholds per movement), so "barrable" is a property of the movement and one query
answers it for a whole slice.

Two consumers, and they need different things:

  * a READER handed one movement (`canonical_reader.load_movement`) must REFUSE it with a
    diagnosis -- naming the movement, what `metre_authority` says about why, and that
    bar-anchored analysis is unavailable for it. A `TypeError` from `int(None)` is not a
    diagnosis;
  * a DRIVER handed a slice must PARTITION it and say so. Silently analysing the barrable
    subset would be the same class of error as the `(4,4)` fallback -- a quiet, plausible,
    wrong answer -- so the count travels in the run record beside the slice's own size.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass

_NAMED = 12   # enough ids to recognise the set, few enough to read in a report

# One movement is enough to condemn the movement (the withholding is never partial), so
# this asks for existence rather than counting.
_ONE_UNBARRED_SQL = (
    "SELECT 1 FROM tNote n JOIN tActuator a ON a.ID = n.actuator "
    "WHERE a.movement = :movement AND n.bar IS NULL LIMIT 1"
)
_UNBARRED_SQL = (
    "SELECT DISTINCT a.movement FROM tNote n JOIN tActuator a ON a.ID = n.actuator "
    "WHERE n.bar IS NULL"
)
_AUTHORITY_SQL = "SELECT metre_authority FROM tMovement WHERE ID = :movement"


@dataclass(frozen=True)
class Barring:
    """A slice split by whether the corpus could bar each movement, in slice order."""
    barrable: tuple[int, ...]
    unbarred: tuple[int, ...]


def metre_authority(conn: sqlite3.Connection, movement_id: int) -> str:
    """What the corpus says supplied this movement's metre: `catalogue`, `midi`, `none`.

    `none` means the source stated no time signature at all; anything else means one WAS
    stated but the resulting map was unusable (a first signature not at offset 0, or a
    change falling mid-bar). The two have different fixes, so the diagnosis names which.
    """
    row = conn.execute(_AUTHORITY_SQL, {"movement": movement_id}).fetchone()
    return "" if row is None else str(row[0] or "")


def is_barrable(conn: sqlite3.Connection, movement_id: int) -> bool:
    """Whether every note of this movement carries a bar number."""
    return conn.execute(
        _ONE_UNBARRED_SQL, {"movement": movement_id}).fetchone() is None


def _refusal(conn: sqlite3.Connection, movement_id: int) -> str:
    """The diagnosis for an unbarred movement. Reached only when one is refused --
    `assert` evaluates its message lazily, so the extra query costs nothing when the
    movement is fine."""
    authority = metre_authority(conn, movement_id)
    cause = ("the source states no time signature at all"
             if authority == "none" else
             f"a metre IS stated (metre_authority={authority!r}) but its map was "
             f"unusable -- the first signature is not at offset 0, or a change falls "
             f"mid-bar")
    return (
        f"movement {movement_id}: the corpus could not bar it, so every note carries a "
        f"NULL bar/beat and bar-anchored analysis is unavailable for it. Cause: {cause}. "
        f"This is DESIGNED -- quantise_rebar withholds a metre rather than defaulting to "
        f"4/4 -- so the fix is not here: either analyse a barrable movement "
        f"(analysis.io.barring.partition_barrable filters a slice), or repair the metre "
        f"at source in docs/Tier6_Reference/bach_catalogue.yaml and rebuild."
    )


def assert_barrable(conn: sqlite3.Connection, movement_id: int) -> None:
    """Refuse a movement the corpus declined to bar, naming the cause and the fix."""
    assert is_barrable(conn, movement_id), _refusal(conn, movement_id)


def partition_barrable(conn: sqlite3.Connection,
                       movement_ids: tuple[int, ...]) -> Barring:
    """Split a slice into the movements that can be bar-analysed and those that cannot.

    ONE query for the whole corpus rather than one per movement: the unbarred set is 116
    movements against 1,226, so reading it whole and intersecting is cheaper than 1,226
    existence checks, and it keeps the driver's cost independent of the slice's size.
    """
    unbarred_all = {int(r[0]) for r in conn.execute(_UNBARRED_SQL)}
    barrable = tuple(m for m in movement_ids if m not in unbarred_all)
    unbarred = tuple(m for m in movement_ids if m in unbarred_all)
    return Barring(barrable=barrable, unbarred=unbarred)


def barring_note(barring: Barring, *, slice_name: str) -> str:
    """The sentence a run record must carry when a slice lost movements, else `''`."""
    if not barring.unbarred:
        return ""
    total = len(barring.barrable) + len(barring.unbarred)
    shown = ", ".join(str(m) for m in barring.unbarred[:_NAMED])
    more = "" if len(barring.unbarred) <= _NAMED else (
        f", ... and {len(barring.unbarred) - _NAMED} more")
    return (f"slice {slice_name!r} analyses {len(barring.barrable)} of {total} movements: "
            f"{len(barring.unbarred)} carry no bar numbers because the corpus could not "
            f"determine their metre, and every bar-anchored phase excludes them "
            f"({shown}{more})")
