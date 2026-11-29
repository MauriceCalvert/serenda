"""The countersubject-figure mine's corpus reader and YAML emitter (IO around the pure core).

`read_movements` reads the population into the plain rows `extract_countersubject` consumes, over
the canonical chain tNote -> tActuator -> tMovement -> tFile -> tWork (joins, never tick windows),
junk notes excluded; `emit` writes the committed artefact, deterministic byte for byte.
"""
from __future__ import annotations

import sqlite3

from analysis.device.countersubject_types import (
    CsCensus, CsMovementRow, CsNoteRow, CsTables,
)

# 15 inventions + 15 sinfonias + 48 WTC fugues. A different count means the corpus was rebuilt with
# a different selection, and the population must be re-checked before any number is trusted.
_EXPECTED_MOVEMENTS: int = 78

_MOVEMENTS_SQL: str = """
SELECT w.catalog_number, m.genre, m.time_num, m.time_den, m.origin_tick, f.ppq, m.key, w.work_key,
       (SELECT COUNT(*) FROM tMovementMetre mm WHERE mm.movement = m.ID), m.ID
FROM tMovement m JOIN tFile f ON f.ID = m.file JOIN tWork w ON w.ID = f.work
WHERE m.preferred = 1 AND w.catalog = 'BWV' AND w.catalog_number GLOB '[0-9][0-9][0-9]'
  AND ((CAST(w.catalog_number AS INTEGER) BETWEEN 772 AND 801 AND m.genre IN ('invention', 'sinfonia'))
    OR (CAST(w.catalog_number AS INTEGER) BETWEEN 846 AND 893 AND m.genre = 'fugue'))
ORDER BY CAST(w.catalog_number AS INTEGER), m.ordinal"""

_NOTES_SQL: str = """
SELECT a.ordinal, n.midiNote, n.onset_tick, n.release_tick, n.Duration, n.durationDoubt
FROM tNote n JOIN tActuator a ON a.ID = n.actuator LEFT JOIN tNoteJunk j ON j.note = n.ID
WHERE a.movement = ? AND j.note IS NULL
ORDER BY n.onset_tick, a.ordinal, n.midiNote"""

POPULATION: str = (
    "preferred movements of BWV 772-801 of corpus genre invention or sinfonia and BWV 846-893 of "
    "genre fugue; voice A = the actuator sounding first (tie: lower MIDI ordinal), voice B = the next "
    "to start, L = onset(B) - onset(A), window [onset(B), onset(B) + L); the countersubject is A's "
    "line in the window, the answer B's, one note per onset keeping the side away from the other "
    "voice; skipped: L under one beat, A silent for more than half the window, fewer than 3 "
    "countersubject attacks")

_HEADER: tuple[str, ...] = (
    "# Bach's GENUINE countersubject figures -- the line the first voice plays against the first",
    "# answer -- mined by analysis.device.extract_countersubject over the preferred inventions,",
    "# sinfonias and WTC fugues (meta.population). Pitch is transposed by each movement's key label to",
    "# C major / A minor and spelled with sharps. BWV 873's catalogue key WAS the defect this header",
    "# used to name -- C-sharp major for a C-sharp minor fugue, spelling its countersubject three",
    "# accidentals off. It was fixed at source and the catalogue now says minor, so this table reads",
    "# the corrected key: that is the whole of its movement since the 2026-08-03 mine, and it is one",
    "# leap re-spelled from an augmented second to a third. Every table and key is",
    "# defined in data/mined/_corpus/_readme.md; the design is sg_engaging_subjects_solution.md 4.7.",
    "# The three PER-BEAT tables (beat_attacks, beat_patterns, figures_by_attacks) are taken over the",
    "# CROTCHET beat and nothing else -- 4/4, 3/4 and 2/4 -- because the beat, not the metre, is what",
    "# they are distributions of (#0493). meta.beats_by_beat_width names every width the corpus holds.",
    "# The compound_* tables are the same three taken over the DOTTED-CROTCHET beat (6/8, 9/8, 12/8): a thin table,",
    "# 45 beats, read as it stands for the compound metres and never pooled into the crotchet one.",
    "# Regenerable: python tools/research/mine_countersubject_figures.py")


def read_movements(conn: sqlite3.Connection) -> list[tuple[CsMovementRow, list[CsNoteRow]]]:
    """Every population movement's header and its non-junk notes."""
    movements = conn.execute(_MOVEMENTS_SQL).fetchall()
    assert len(movements) == _EXPECTED_MOVEMENTS, (
        f"expected {_EXPECTED_MOVEMENTS} preferred invention/sinfonia/fugue movements, got "
        f"{len(movements)}: the corpus was rebuilt with a different selection -- re-check the population")
    out: list[tuple[CsMovementRow, list[CsNoteRow]]] = []
    for number, genre, num, den, origin, ppq, key, work_key, changes, mid in movements:
        row = CsMovementRow(
            label=f"BWV {number} {genre}", time_num=None if num is None else int(num),
            time_den=None if den is None else int(den), origin_tick=int(origin), ppq=int(ppq),
            key_label=key if key is not None else work_key, metre_changes=int(changes))
        notes = [CsNoteRow(ordinal=int(o), midi=int(m), onset_tick=int(t),
                           release_tick=None if r is None else int(r),
                           duration=None if d is None else float(d), duration_doubt=int(q))
                 for o, m, t, r, d, q in conn.execute(_NOTES_SQL, (int(mid),))]
        out.append((row, notes))
    return out


def _quoted(text: str) -> str:
    """A YAML single-quoted scalar (a literal quote doubled), so '1010' stays a string key."""
    return "'" + text.replace("'", "''") + "'"


def _flow(counts: dict[str, int] | dict[int, int]) -> str:
    """A one-line YAML mapping in the dict's own order; string keys quoted, integer keys bare."""
    return "{" + ", ".join(
        f"{_quoted(k) if isinstance(k, str) else k}: {n}" for k, n in counts.items()) + "}"


def emit(*, census: CsCensus, tables: CsTables, stamp_json: str) -> str:
    """The committed YAML: provenance and census first, then every table."""
    lines: list[str] = [*_HEADER, "meta:", f"  corpus: {stamp_json}",
                        f"  population: {_quoted(POPULATION)}", f"  movements: {census.movements}",
                        f"  used: {len(census.windows)}",
                        f"  skipped: {_flow(dict(sorted(census.skipped.items())))}",
                        f"  windows: {len(census.windows)}", f"  beats: {tables.beats}",
                        f"  beats_crotchet: {tables.beats_crotchet}",
                        f"  beats_by_beat_width: {_flow(tables.beats_by_beat_width)}",
                        f"  excluded: {_flow(dict(sorted(tables.excluded.items())))}",
                        f"  beats_compound: {tables.beats_compound}",
                        f"  excluded_compound: {_flow(dict(sorted(tables.excluded_compound.items())))}",
                        "beat_attacks:"]
    lines += [f"  {b}: [{', '.join(str(n) for n in row)}]" for b, row in enumerate(tables.beat_attacks)]
    for name, nested in (("beat_patterns", tables.beat_patterns),
                         ("figures_by_attacks", tables.figures_by_attacks)):
        lines += [f"{name}:"] + [f"  {k}: {_flow(counts)}" for k, counts in nested.items()]
    lines += ["compound_beat_attacks:"]
    lines += [f"  {b}: [{', '.join(str(n) for n in row)}]" for b, row in enumerate(tables.compound_beat_attacks)]
    for name, nested in (("compound_beat_patterns", tables.compound_beat_patterns),
                         ("compound_figures_by_attacks", tables.compound_figures_by_attacks)):
        lines += [f"{name}:"] + [f"  {k}: {_flow(counts)}" for k, counts in nested.items()]
    lines += [f"{name}: {_flow(counts)}" for name, counts in (
        ("strong_attack_verticals", tables.strong_attack_verticals),
        ("skeleton_moves", tables.skeleton_moves), ("skeleton_turns", tables.skeleton_turns),
        ("note_moves", tables.note_moves), ("note_turns", tables.note_turns),
        ("leap_sizes", tables.leap_sizes))]
    return "\n".join(lines) + "\n"
