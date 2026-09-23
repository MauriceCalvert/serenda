"""Which SOURCES a slice admits -- the descriptor half that is about the instrument the
music was written for, rather than its catalogue address (`catalog`, `numbers`) or its
texture (`max_actuators`).

It answers one question, and it is the one operator ruling 2026-09-21 settled (#0523): a
SOLO BOWED STRING is not a keyboard source. `features._treble_bass` splits a movement
into its highest- and lowest-mean stream and every field downstream is named treble/bass;
an unaccompanied violin or cello has ONE line, whose double stops the encoding spreads
across actuators, so that split does not read the music coarsely -- it reads a different
music. The same argument `add_slice_args` already makes for `--max-actuators` against an
organ texture, made against the other end of the corpus. The six cello-suite preludes
entered the keyboard `preludes` slice the moment the #0461 rebuild loaded the suites, and
nothing refused them: the descriptor said `voice_roles: keyboard_2hand` and no clause
enforced it.

The exclusion is stated as the catalogue's own SCORING, never as a list of BWV numbers.
Movement ids do not survive a rebuild and a number list would be a second catalogue that
goes stale behind the first; `tWork.scoring` is what the catalogue asserts about the
source, so the filter follows a catalogue edit rather than drifting behind one. That is
also why the labels are CHECKED rather than trusted: a re-spelled scoring would silently
re-admit the very movements this refuses, which is the same silent-drift class #0523 is
about, so a declared label the corpus does not carry throws.

`Vl` and `Vc` are the catalogue's spellings for the unaccompanied violin and cello works
(BWV 1001-1006 and 1007-1012). BWV 1006 was once NOT reached, deliberately: the catalogue
filed it under section `lute` with no scoring, so on the corpus's own statement it was the
lute suite, and reading it as a solo string here would have been this module inventing a
fact the catalogue did not assert. The catalogue was wrong and was fixed there, not here:
operator ruling 2026-09-23 (Q7, "fix it; accept the moves") scores it `Vl`, Partita No. 3
for violin, so 1006/1 leaves the keyboard `preludes` slice and 1006/5 `peer_rhythm`.
"""
from __future__ import annotations

import sqlite3

SOLO_STRING_SCORINGS: tuple[str, ...] = ("Vl", "Vc")


def stated_scorings(conn: sqlite3.Connection) -> frozenset[str]:
    """Every scoring this corpus states, or a throw when it cannot state any."""
    assert any(row[1] == "scoring" for row in conn.execute("PRAGMA table_info(tWork)")), (
        "tWork has no 'scoring' column, so this corpus cannot say which works are for a "
        "solo bowed string and a slice cannot refuse them. `scoring` is a canonical-schema "
        "catalogue field; a legacy composer DB has no tWork at all. Select against "
        "canonical.db, or pass admit_solo_string=True to say the question does not apply.")
    rows = conn.execute(
        "SELECT DISTINCT scoring FROM tWork WHERE COALESCE(scoring, '') <> ''").fetchall()
    return frozenset(str(r[0]) for r in rows)


def solo_string_clause(conn: sqlite3.Connection, *,
                       slice_name: str) -> tuple[str, dict[str, object]]:
    """The `vMovement` clause that keeps solo-string sources out, and its parameters."""
    carried = stated_scorings(conn)
    missing = [label for label in SOLO_STRING_SCORINGS if label not in carried]
    assert not missing, (
        f"slice {slice_name!r} excludes solo-string sources, but this corpus states no "
        f"work scored {missing}. Either the catalogue re-spelled a scoring -- in which "
        f"case SOLO_STRING_SCORINGS must follow it, or unaccompanied strings are silently "
        f"back in a keyboard population -- or this corpus holds none, in which case say "
        f"so with admit_solo_string=True. It states: {sorted(carried)}.")
    keys = [f"solo_string_{i}" for i, _ in enumerate(SOLO_STRING_SCORINGS)]
    clause = ("work NOT IN (SELECT ID FROM tWork WHERE scoring IN ("
              + ", ".join(":" + key for key in keys) + "))")
    return clause, dict(zip(keys, SOLO_STRING_SCORINGS))
