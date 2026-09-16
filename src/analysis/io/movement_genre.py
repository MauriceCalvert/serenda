"""The catalogue GENRE of each canonical movement, read for a caller that groups a region by it.

The gesture floor (`analysis.gesture.gesture_floor`) calibrates how far Bach separates from
himself on his catalogued genres, so it needs the genre of every movement in his two-voice
region. `selection.select_movements` answers the inverse question -- which movements one named
genre holds -- and refuses an empty answer, so walking the genre vocabulary through it would
refuse every genre that has no two-voice movement. This reads the column once instead.

An EMPTY genre is the catalogue WITHHOLDING one (`canonical_entity_model.md` S2: `''` is the
withheld marker), never a genre called "". It is returned as it is stored, and a caller must
read it as "no genre"; the floor does, and an uncatalogued movement calibrates nothing.
"""
from __future__ import annotations

import sqlite3

from analysis.io.corpus_provenance import is_canonical_schema

# `ids` is interpolated, never a caller's string: `int()` builds it (the `restrict` rationale in
# analysis.gesture.gesture_regions -- a region can hold more ids than SQLite binds).
_GENRE_SQL: str = "SELECT ID, genre FROM vMovement WHERE ID IN ({ids})"


def movement_genres(conn: sqlite3.Connection, *, movements: tuple[int, ...]) -> dict[int, str]:
    """`{movement id -> catalogue genre}` for every given movement, `''` where none is stated."""
    assert is_canonical_schema(conn=conn), (
        "movement_genres: this is a legacy corpus DB, which has no catalogue genre. The genre "
        "is a canonical.db fact (vMovement.genre); point this at canonical.db.")
    assert movements, (
        "movement_genres: an empty movement set names no genre; pass the region's movement ids.")
    ids = ", ".join(str(int(movement)) for movement in movements)
    genres = {int(mid): str(genre)
              for mid, genre in conn.execute(_GENRE_SQL.format(ids=ids)).fetchall()}
    missing = sorted(set(movements) - set(genres))
    assert not missing, (
        f"movement_genres: {len(missing)} movement(s) are not preferred movements in vMovement "
        f"(first {missing[:5]}), so the caller's region reads an encoding the view does not "
        f"expose. Build the region from preferred movements (gesture_regions does).")
    return genres
