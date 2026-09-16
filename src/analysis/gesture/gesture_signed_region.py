"""Bach's two-voice region with his written-out ORNAMENTS signed: the engine's own vocabulary.

A composed `.note` carries no ornament notes. The engine composes an ornament as a SIGN on the
note it decorates and the player realises it. `canonical.db` records what the source MIDI
holds, so a trill arrives as a run of alternating notes (finding #0235). Over Bach's two-voice
region (258 movements, measured 2026-09-16) 2.1% of the notes are such ornament notes, 133
movements carry some, and they move the region's centre by about half a unit of the gesture
scale: toward turns and neighbour figures, away from leaps, and up in the sequence fraction,
because a trill is a two-note cell repeated. Those are the features on which composed pieces
differ from Bach, so the floor's INSIDE condition reads Bach in the composer's vocabulary,
through `analysis.io.canonical_stream`, the one place the corpus becomes engine-shaped notes.

The COMPOSER regions stay as the corpus encodes them (`gesture_regions`). A legacy DB's
durations are gate times quantised onto the note-value grid, so its ornaments no longer carry
the off-grid values the collapse recognises, and comparing composers means reading every
composer in one encoding. `docs/Tier3_Design/gesture_floor.md` S3 has the measurement.
"""
from __future__ import annotations

import random
import sqlite3

from analysis.gesture.gesture_features import feature_vector
from analysis.gesture.gesture_regions import piece_tonics
from analysis.io.canonical_grid import movement_grid
from analysis.io.canonical_stream import signed_streams
from analysis.io.corpus_reader import Row, open_ro
from corpus.tools.canonical.quantise_rebar import bar_and_beat


def signed_rows(conn: sqlite3.Connection, *, movement: int) -> tuple[list[Row], tuple[str, ...]]:
    """One movement's notes with its ornaments signed, as the harness's `Row`s, plus every
    ornament group the collapse declined to name (left as notes, `ornament_collapse`).

    Bar and beat come from the movement's own metre map, so a metre change is honoured.
    `signed_streams` takes a single metre only to NAME a collapsed ornament (a trill or a
    mordent, by the beat it spans), a name no gesture feature reads, so the first segment's
    metre is passed."""
    grid = movement_grid(conn=conn, movement_id=movement)
    first = grid.metre.segments[0]
    streams, refused = signed_streams(conn=conn, movement_id=movement, grid=grid,
                                      metre=(first.num, first.den))
    rows: list[Row] = []
    for actuator, stream in streams.items():
        for note in stream:
            bar, beat = bar_and_beat(offset=note.onset, metre=grid.metre)
            rows.append(Row(offset=float(note.onset), midi=note.pitch,
                            duration=float(note.duration), track=str(actuator), bar=bar,
                            beat=float(beat), pitch=""))
    return rows, refused


def signed_region_by_unit(db_path: str, *, movements: tuple[int, ...],
                          rng: random.Random | None = None,
                          ) -> tuple[dict[int, list[float]], tuple[str, ...]]:
    """`({movement: 29-d vector}, the collapse's refusals)` over `movements`, ornaments signed
    (``rng`` given => contour-scrambled, the order control). A movement whose signed notes no
    longer reduce to a clean two-voice vector is absent from the map, for the caller to report.
    """
    assert movements, (
        "signed_region_by_unit: no movements were given. Pass the units of Bach's two-voice "
        "region (gesture_regions.region_by_unit) -- an empty region judges nothing.")
    conn = open_ro(db_path=db_path)
    tonics = piece_tonics(conn=conn, movements=movements)
    unkeyed = sorted(set(movements) - set(tonics))
    assert not unkeyed, (
        f"signed_region_by_unit: {len(unkeyed)} movement(s) are not two-voice units with a "
        f"stated key (first {unkeyed[:5]}); build the movement set from region_by_unit.")
    region: dict[int, list[float]] = {}
    refusals: list[str] = []
    for movement in movements:
        rows, refused = signed_rows(conn=conn, movement=movement)
        refusals.extend(f"movement {movement}: {why}" for why in refused)
        vector = feature_vector(rows=rows, tonic=tonics[movement], rng=rng)
        if vector is not None:
            region[movement] = vector
    conn.close()
    return region, tuple(refusals)
