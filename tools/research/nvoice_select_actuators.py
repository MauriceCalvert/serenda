"""The ACTUATORS family: the movement read raw, every sounding actuator, no texture gate.

Figure memory's M1.0 populations (`docs/Tier3_Design/figure_memory.md` sec 2.1, `m1_pilot` and `m1_carry`) are
catalogue sets, not texture selections: the pilot is kept exactly although the STREAMS gates refuse six of its
eleven (BWV 851.1, 855.1 and 940.1 chordal, 872.1 adjacent medians, 939.1 chordal, 941.1 crossing). So this family
asks only what makes a movement READABLE as that population states it:

  * it is no refused SOURCE (the family's `reject_duplicate_sources` / `reject_number_sets`, data);
  * it sounds one of the population's LISTED actuator counts -- an actuator is counted when it carries a non-junk
    note, the same count the pilot probe printed (`understand/corpus_carry_probe.out`, "actuators");
  * it is barred (a metre, and a bar on every note), since every M1.0 statistic is read in bars.

A metre change and a double stop are NOT refused here: they are the reading tool's refusals, counted there
(`tools/research/figure_memory_corpus.py`), so a member carrying one is refused AND counted rather than stopping the
re-derivation. `tActuator.ordinal` is MIDI order, never register; nothing here orders the actuators.
"""
from __future__ import annotations

import sqlite3
from typing import Sequence

from nvoice_bar_clock import REASON_UNBARRED
from nvoice_movement_key import BWV, MovementKey, resolve
from nvoice_settings import ACTUATORS, DUPLICATE_SOURCES, FAMILY_ACTUATORS, POPULATION_DATA, numbers_of
from nvoice_stream_read import _meta
from nvoice_verdict import Verdict, _verdict

# Per actuator carrying a non-junk note: its note count, its last bar, and how many of its notes carry no bar.
_ACTUATOR_SQL = (
    "SELECT a.ordinal, COUNT(n.ID), MAX(n.bar), SUM(CASE WHEN n.bar IS NULL THEN 1 ELSE 0 END) "
    "FROM tActuator a JOIN tNote n ON n.actuator = a.ID "
    "WHERE a.movement = ? AND NOT EXISTS (SELECT 1 FROM tNoteJunk j WHERE j.note = n.ID) "
    "GROUP BY a.ordinal ORDER BY a.ordinal")


def _source_reasons(key: MovementKey) -> list[str]:
    """Why this movement's SOURCE is refused. What counts as refused is `data/selection/`, as for STREAMS."""
    duplicate = ACTUATORS.reject_duplicate_sources and key in DUPLICATE_SOURCES
    reasons = [DUPLICATE_SOURCES[key]] if duplicate else []
    return reasons + [POPULATION_DATA.number_sets[n].reject_reason for n in ACTUATORS.reject_number_sets
                      if key.catalog == BWV and key.number in numbers_of(n)]


def select_actuators(conn: sqlite3.Connection, key: MovementKey,
                     voice_counts: Sequence[int]) -> tuple[Verdict, None]:
    """ACTUATORS family. No piece is assembled (there is no rank order to settle): the reading tool reads it."""
    assert voice_counts, f"{key.label}: the actuators family reads at a LISTED count; none was given"
    movement_id = resolve(conn, [key])[key]
    num, den, _ppq, genre = _meta(conn, movement_id)
    rows = conn.execute(_ACTUATOR_SQL, (movement_id,)).fetchall()
    assert rows, f"{key.label}: no actuator carries a non-junk note, so there is nothing to read"
    sounding = len(rows)
    unbarred = num is None or any(int(r[3]) > 0 for r in rows)
    reasons = _source_reasons(key)
    reasons += [] if sounding in voice_counts else [f"{sounding} actuators, not one of {list(voice_counts)}"]
    reasons += [REASON_UNBARRED] if unbarred else []
    bars = 0 if unbarred else max(int(r[2]) for r in rows)
    return _verdict(key, movement_id, FAMILY_ACTUATORS, sounding, f"{num}/{den}", genre, reasons, n_bars=bars), None
