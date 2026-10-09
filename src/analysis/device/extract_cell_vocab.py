"""Mine each source movement's INVARIANT CELL -- the figure it tiles -- from one slice.

The identity-bearing invariants of a figuration piece are its cell RHYTHM, its cell
CONTOUR and where the cell sits (operator ruling 2026-08-04, the invariants model behind
"every prelude sounds the same"): the subject generator could state only uniform
[1/16]*n runs at prelude speed, so every seed's prelude carried the same rhythm identity.
This mine reads the identity the sources actually carry: per movement, the modal
(rhythm + contour) pattern its actuators state bar after bar -- BWV 846 states one
broken-chord cell 32 times -- and emits one cell per movement that demonstrably TILES,
so a composed prelude can draw a cell that is spin-capable BY PROVENANCE rather than by
construction.

WHAT THE INVARIANT ACTUALLY IS, measured before this was written and NOT what the first
draft assumed. Keying a movement's recurring bar-cell on its exact diatonic intervals
admits NOTHING -- 0 of 96 preludes -- because Bach holds the cell's RHYTHM and CONTOUR
while its intervals follow the chord: BWV 846 bar 1 is G-C-E and bar 2 is A-D-F, the same
figure over different harmony. Keyed on (rhythm, contour SIGNS) the same movement reads
32 of its 35 bars. So the bucket is the rhythm and the up/down/repeat pattern -- the
identity a listener uses -- and the emitted intervals are the MODAL real bar within that
bucket, i.e. an actual Bach statement rather than an average of several.

What a movement contributes, and what it cannot:

  * a movement contributes its modal bar-cell only when the source STATED it in at least
    `MIN_CELL_BARS` distinct bars -- a through-composed prelude has no invariant cell and
    contributes NOTHING, which is counted in the report rather than smoothed over. The
    floor is a bar COUNT and deliberately not a coverage ratio: measured across the slice a
    30% ratio is a LENGTH filter, not an invariance one (all five movements over 120 bars
    state a cell in >= 8 bars and none reach 30%, and 16 of 17 in the 60-120 band fail it).
    Coverage is recorded as evidence beside each cell instead, where a reader can weigh it.
    The count itself is a JUDGEMENT, not a discovered break -- the admitted count falls
    smoothly (>=6: 57, >=8: 46, >=10: 40, >=16: 21) with no plateau to find. Eight is the
    engine's own body floor (`MIN_BODY_BARS`, the shortest body the composer writes): a cell the
    source stated at least as many times as that has bars will certainly tile one.
  * the cell is reduced to its STATEMENT: a bar stating one half-bar figure twice is one
    half-bar cell, not a bar-long cell (the sub-bar period test below), so the composer's
    tiling can rotate anchors within the bar exactly as the source did;
  * the SEAT evidence (which scale degrees the source anchored the cell on) is recorded
    per cell but not yet consumed: `GestureCell` carries intervals + durations only, and
    widening it is a spin-machinery change this mine must not smuggle in.

The bar-cell READ -- the statement reduction, the diatonic level space, the grid refusal
and the (contour, rhythm) bucket -- is `analysis.device.cell_bar_shapes`, shared with the
figure INVENTORY (#0508) so a movement's rank-1 shape here and its first figure there are
one reading. Pure core over plain rows + a thin DB reader (`mine_slice_cells`), so every
property is testable without a corpus. Movements are excluded loud-and-counted, never silently: no
catalogue key, metre changes mid-movement, or no admissible bars.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from fractions import Fraction

from analysis.device.cell_bar_shapes import GRID_DENOMINATOR, NoteRow, movement_shapes

# Admission floor for the modal cell: the source must have STATED it in at least this many
# distinct bars (module docstring -- a count, never a coverage ratio, and eight because it
# is the engine's own minimum piece length). Read by the figure INVENTORY too, which asks
# the same question of the SECOND figure, so the two floors cannot drift apart.
MIN_CELL_BARS: int = 8


@dataclass(frozen=True)
class MinedCell:
    """One movement's invariant cell, with the provenance that makes it citable."""
    catalog_number: str
    ordinal: int
    title: str
    mode: str                          # 'major' | 'minor'
    metre: str                         # e.g. '4/4'
    intervals: tuple[int, ...]         # signed diatonic steps (GestureCell.intervals)
    durations: tuple[Fraction, ...]    # coupled rhythm (GestureCell.durations)
    bars: int                          # distinct bars stating the cell
    coverage: float                    # bars / movement bars
    anchor_degrees: dict[int, int]     # seat EVIDENCE: opening degree (1..7) -> count


@dataclass(frozen=True)
class CellVocab:
    """The slice's cell vocabulary + the honest exclusion ledger."""
    cells: tuple[MinedCell, ...]
    excluded: dict[str, int]           # reason -> movement count


def mine_cells(
    *, rows_by_movement: dict[int, list[NoteRow]],
    meta_by_movement: dict[int, dict],
) -> CellVocab:
    """The pure mine: per movement, the modal reduced cell + admission, over plain rows.

    `meta_by_movement[mid]` carries catalog_number / ordinal / title / tonic_pc / mode /
    time_num / time_den / total_bars / metre_changes (bool); `tonic_pc` is None where the
    corpus states no clean home key. Exclusions are counted per reason."""
    cells: list[MinedCell] = []
    excluded: dict[str, int] = {}

    def _skip(reason: str) -> None:
        excluded[reason] = excluded.get(reason, 0) + 1

    for mid in sorted(rows_by_movement):
        meta = meta_by_movement[mid]
        by_shape = movement_shapes(rows_by_movement[mid], meta)
        if isinstance(by_shape, str):
            _skip(by_shape)
            continue
        mode, num, den = str(meta["mode"]), int(meta["time_num"]), int(meta["time_den"])
        (_signs, durations), best = max(
            by_shape.items(), key=lambda kv: (len(kv[1]["bars"]), kv[0]))
        bars = len(best["bars"])
        if bars < MIN_CELL_BARS:
            _skip("no invariant cell (through-composed)")
            continue
        # The emitted shape is the MODAL real bar inside the bucket -- an actual statement
        # Bach wrote, never an average across bars (which would be nobody's figure).
        intervals = max(sorted(best["exact"]), key=best["exact"].__getitem__)
        cells.append(MinedCell(
            catalog_number=str(meta["catalog_number"]), ordinal=int(meta["ordinal"]),
            title=str(meta["title"]), mode=mode, metre=f"{num}/{den}",
            intervals=intervals, durations=durations, bars=bars,
            coverage=round(bars / max(1, int(meta["total_bars"])), 3),
            anchor_degrees=dict(sorted(best["anchors"].items())),
        ))
    cells.sort(key=lambda c: (c.catalog_number, c.ordinal))
    return CellVocab(cells=tuple(cells), excluded=excluded)


def slice_rows(
    conn: sqlite3.Connection, movements: list[int],
) -> "tuple[dict[int, list[NoteRow]], dict[int, dict]]":
    """The thin DB reader over `vNoteStrict` + `vMovement` + `tMovementMetre`: the rows and
    the metadata the pure mine reduces. Junk notes and NULL-bar notes are excluded at the
    query. It is public because the figure INVENTORY (#0508) reduces the SAME rows to a
    ranking rather than to one cell, and two answers about one slice must not come from two
    spellings of "which notes".

    The home key comes from `analysis.io.corpus_key.stated_key` -- the ONE place that
    answers it (A007), catalogue before Tier 2 (operator ruling 2026-07-22) -- and its
    None (no clean major/minor key) excludes the movement rather than defaulting."""
    from analysis.io.corpus_key import stated_key
    rows_by_movement: dict[int, list[NoteRow]] = {}
    meta_by_movement: dict[int, dict] = {}
    for mid in movements:
        meta = conn.execute(
            "SELECT catalog_number, ordinal, movement_title, time_num, time_den "
            "FROM vMovement WHERE ID = ?", (mid,)).fetchone()
        assert meta is not None, f"movement {mid} is not in vMovement; stale slice ids?"
        key = stated_key(conn, mid)
        changes = conn.execute(
            "SELECT COUNT(*) FROM tMovementMetre WHERE movement = ?", (mid,)).fetchone()[0]
        total_bars = conn.execute(
            "SELECT COALESCE(MAX(bar), 0) FROM vNoteStrict WHERE movement = ?",
            (mid,)).fetchone()[0]
        meta_by_movement[mid] = {
            "catalog_number": meta[0], "ordinal": meta[1], "title": meta[2],
            "tonic_pc": None if key is None else key.tonic,
            "mode": None if key is None else key.mode,
            "time_num": meta[3], "time_den": meta[4],
            "metre_changes": bool(changes), "total_bars": int(total_bars),
        }
        # SOPRANO ONLY (operator ruling 2026-08-16, vm_migration.md S5.6g): a figure-cell
        # vocabulary is the FIGURE voice's cell, and on a keyboard slice the figure is the top
        # hand. Reading every actuator harvested accompaniment as if it were the figure -- BWV
        # 922's left-hand broken octave `[-7, 7, -7]` won its movement's modal vote because a
        # real capriccio's right hand varies bar to bar while the bass oscillation is dead-regular.
        # The row read is restricted to the highest-mean-pitch actuator (tActuator.ordinal is
        # MIDI order, NOT register -- CLAUDE.md -- so the pitch mean is the register signal). Done
        # in SQL so `mine_cells` stays a PURE reducer over the rows it is given.
        rows_by_movement[mid] = [
            NoteRow(actuator=int(r[0]), bar=int(r[1]), beat=float(r[2]),
                    offset=Fraction(str(r[3])).limit_denominator(GRID_DENOMINATOR),
                    midi=int(r[4]))
            for r in conn.execute(
                "SELECT actuator, bar, beat, Offset, midiNote FROM vNoteStrict "
                "WHERE movement = ? AND junk_reason IS NULL AND bar IS NOT NULL "
                "AND actuator = (SELECT actuator FROM vNoteStrict "
                "                WHERE movement = ? AND junk_reason IS NULL AND bar IS NOT NULL "
                "                GROUP BY actuator ORDER BY AVG(midiNote) DESC, actuator LIMIT 1) "
                "ORDER BY actuator, bar, Offset", (mid, mid))
        ]
    return (rows_by_movement, meta_by_movement)


def mine_slice_cells(conn: sqlite3.Connection, movements: list[int]) -> CellVocab:
    """The slice's invariant-cell vocabulary: `slice_rows` read, `mine_cells` reduced."""
    rows_by_movement, meta_by_movement = slice_rows(conn, movements)
    return mine_cells(rows_by_movement=rows_by_movement, meta_by_movement=meta_by_movement)


def emit(slice_name: str, vocab: CellVocab, *, stamp_json: str) -> str:
    """The committed YAML: provenance first, one cell per line-block, exclusions stated."""
    lines: list[str] = [
        f"# Cell vocabulary for slice '{slice_name}' -- each source movement's invariant",
        "# cell (rhythm + contour + seat evidence), mined by analysis.device.extract_cell_vocab.",
        "# A movement below the tiling floors contributes nothing; the exclusions are counted",
        "# below rather than smoothed over. Seat evidence (anchor_degrees) is recorded, not",
        "# yet consumed: GestureCell carries intervals + durations only.",
        f"meta:",
        f"  slice: {slice_name}",
        f"  corpus: {stamp_json}",
        f"  excluded: {{{', '.join(f'{k!r}: {v}' for k, v in sorted(vocab.excluded.items()))}}}",
        "cells:",
    ]
    for c in vocab.cells:
        lines += [
            f"  - source: {{catalog_number: '{c.catalog_number}', ordinal: {c.ordinal}, "
            f"title: '{c.title}', mode: {c.mode}, metre: '{c.metre}'}}",
            f"    evidence: {{bars: {c.bars}, coverage: {c.coverage}, "
            f"anchor_degrees: {{{', '.join(f'{d}: {n}' for d, n in c.anchor_degrees.items())}}}}}",
            f"    intervals: [{', '.join(str(i) for i in c.intervals)}]",
            f"    durations: [{', '.join(str(d) for d in c.durations)}]",
        ]
    return "\n".join(lines) + "\n"
