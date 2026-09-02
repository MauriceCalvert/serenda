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
    `_MIN_CELL_BARS` distinct bars -- a through-composed prelude has no invariant cell and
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

Pure core over plain rows + a thin DB reader (`mine_slice_cells`), so every property is
testable without a corpus. Movements are excluded loud-and-counted, never silently: no
catalogue key, metre changes mid-movement, or no admissible bars.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from fractions import Fraction

# A figure-bearing bar-group needs at least this many sounding notes: two notes carry one
# interval, which any accompaniment matches; three is the smallest spinnable shape.
_MIN_CELL_NOTES: int = 3
# Admission floor for the modal cell: the source must have STATED it in at least this many
# distinct bars (module docstring -- a count, never a coverage ratio, and eight because it
# is the engine's own minimum piece length).
_MIN_CELL_BARS: int = 8
# Mined IOIs must land on the legal note-carry grid (LEGAL_GRID is 1/32): a duration with a
# larger denominator is an unquantised triplet/ornament residue this vocabulary refuses.
_GRID_DENOMINATOR: int = 32
# Sub-bar statement reduction: try the largest statement count first so the smallest
# repeating statement wins (a bar stating a quarter-bar figure four times is that figure).
_STATEMENT_COUNTS: tuple[int, ...] = (4, 3, 2)

# The major/minor scale semitone sets, index = diatonic level within the octave.
_MAJOR_STEPS: tuple[int, ...] = (0, 2, 4, 5, 7, 9, 11)
_MINOR_STEPS: tuple[int, ...] = (0, 2, 3, 5, 7, 8, 10)   # natural minor (L007)


@dataclass(frozen=True)
class NoteRow:
    """One non-junk note as the miner reads it: actuator + bar/beat + offset + pitch."""
    actuator: int
    bar: int
    beat: float
    offset: Fraction
    midi: int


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


def _steps_of(mode: str) -> tuple[int, ...]:
    """The mode's scale-step semitone offsets. The corpus states only major and minor
    through `stated_key` (anything else -- 'C Dorian', 'A major / G major' -- is not one
    clean key and never reaches here), so an unknown mode is a divergence, not a case."""
    assert mode in ("major", "minor"), (
        f"unknown mode {mode!r}: analysis.io.corpus_key states only 'major' or 'minor'. "
        f"If the corpus gained a mode, this mine needs its scale, not a default.")
    return _MINOR_STEPS if mode == "minor" else _MAJOR_STEPS


def _diatonic_level(midi: int, tonic_pc: int, steps: tuple[int, ...]) -> int:
    """The note's diatonic LEVEL in a tonic-rooted level space: 7 levels per octave,
    level % 7 == 0 on the tonic. Chromatic notes FLOOR to the scale tone below (monotone
    in midi, so interval signs stay honest: G-F#-E in C reads -1, -1). Snapping keeps the
    STEP contour of a tonicised statement; it never invents a pitch downstream -- only
    this mine's contour reading uses it."""
    n = midi - tonic_pc
    octave, r = divmod(n, 12)
    idx = max(i for i, s in enumerate(steps) if s <= r)
    return octave * 7 + idx


def _bar_group_cell(
    notes: list[NoteRow], den: int, num: int, tonic_pc: int, steps: tuple[int, ...],
) -> "tuple[tuple[int, ...], tuple[Fraction, ...], int] | None":
    """One (actuator, bar) group -> (intervals, durations, anchor_level), or None when the
    group is not a clean monophonic figure statement (too few notes, a chord, an
    off-grid duration, or bar/beat arithmetic that disagrees between its notes)."""
    if len(notes) < _MIN_CELL_NOTES:
        return None
    notes = sorted(notes, key=lambda n: n.offset)
    onsets = [n.offset for n in notes]
    if any(b - a <= 0 for a, b in zip(onsets, onsets[1:])):
        return None                               # a chord or zero IOI: not a figure line
    beat_len = Fraction(1, den)
    starts = {n.offset - Fraction(n.beat - 1).limit_denominator(_GRID_DENOMINATOR) * beat_len
              for n in notes}
    if len(starts) != 1:
        return None                               # bar/beat arithmetic drifts: refuse
    bar_end = next(iter(starts)) + Fraction(num, den)
    if notes[-1].offset >= bar_end:
        return None
    # The statement's PERIOD is measured from the BAR LINE, never from the voice's first NOTE
    # (#0311). A figure whose voice rests at the bar line -- BWV 846's soprano enters on slot 3,
    # the bass minim and inner dotted-crotchet holding beneath it -- carries that rest as part of
    # its rhythm, not padding. So the final duration is whatever makes the bar cell span the WHOLE
    # bar: `Fraction(num, den) - onsets[-1] + onsets[0]` is the bar length minus the interior span
    # (the absolute bar offset cancels in `onsets[0] - onsets[-1]`). Equivalently the last note's
    # IOI wraps to the next statement's first onset, which by periodicity opens after the same
    # leading rest -- so the bar cell's k statements are identical and `_reduce_statement` finds
    # the period. Measured to `bar_end` alone the leading rest was dropped and the final group came
    # up short by it, breaking the reduction -- the canonical C-major figure was emitted as a 7/8
    # blob no metre can tile.
    durations = ([b - a for a, b in zip(onsets, onsets[1:])]
                 + [Fraction(num, den) - onsets[-1] + onsets[0]])
    if any(d <= 0 or (_GRID_DENOMINATOR % d.denominator) != 0 for d in durations):
        return None                               # off the 1/32 composition grid
    levels = [_diatonic_level(n.midi, tonic_pc, steps) for n in notes]
    intervals = tuple(b - a for a, b in zip(levels, levels[1:]))
    return _reduce_statement(intervals, tuple(durations)) + (levels[0],)


def _reduce_statement(
    intervals: tuple[int, ...], durations: tuple[Fraction, ...],
) -> tuple[tuple[int, ...], tuple[Fraction, ...]]:
    """Reduce a bar to its repeating STATEMENT where one exists: k identical duration
    groups whose interior intervals agree (the SEAM interval joining statements is free --
    each statement re-anchors, exactly as the spin re-anchors). Largest k wins, so the
    smallest genuine statement is emitted; a bar with no sub-bar period IS the cell."""
    n = len(durations)
    for k in _STATEMENT_COUNTS:
        if n % k or n // k < _MIN_CELL_NOTES:
            continue
        m = n // k
        if any(durations[i] != durations[i % m] for i in range(n)):
            continue
        interior = [tuple(intervals[j * m: j * m + m - 1]) for j in range(k)]
        if any(g != interior[0] for g in interior[1:]):
            continue
        return interior[0], durations[:m]
    return intervals, durations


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
        if meta["tonic_pc"] is None:
            _skip("corpus states no clean home key")
            continue
        if meta["time_num"] is None:
            _skip("no metre")
            continue
        if meta["metre_changes"]:
            _skip("metre changes mid-movement")
            continue
        tonic_pc, mode = int(meta["tonic_pc"]), str(meta["mode"])
        steps = _steps_of(mode)
        num, den = int(meta["time_num"]), int(meta["time_den"])
        groups: dict[tuple[int, int], list[NoteRow]] = {}
        for row in rows_by_movement[mid]:
            groups.setdefault((row.actuator, row.bar), []).append(row)
        by_shape: dict[tuple, dict] = {}
        for (_act, bar), notes in groups.items():
            got = _bar_group_cell(notes, den, num, tonic_pc, steps)
            if got is None:
                continue
            intervals, durations, anchor = got
            if any(a == b == 0 for a, b in zip(intervals, intervals[1:])):
                continue                # a repeated-note drone is no one's identity cell
            signs = tuple((i > 0) - (i < 0) for i in intervals)
            slot = by_shape.setdefault(
                (signs, durations), {"bars": set(), "anchors": {}, "exact": {}})
            slot["bars"].add(bar)
            degree = anchor % 7 + 1
            slot["anchors"][degree] = slot["anchors"].get(degree, 0) + 1
            slot["exact"][intervals] = slot["exact"].get(intervals, 0) + 1
        if not by_shape:
            _skip("no admissible figure bars")
            continue
        (_signs, durations), best = max(
            by_shape.items(), key=lambda kv: (len(kv[1]["bars"]), kv[0]))
        bars = len(best["bars"])
        if bars < _MIN_CELL_BARS:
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


def mine_slice_cells(conn: sqlite3.Connection, movements: list[int]) -> CellVocab:
    """The thin DB reader over `vNoteStrict` + `vMovement` + `tMovementMetre`, feeding the
    pure mine. Junk notes and NULL-bar notes are excluded at the query.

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
        # real toccata's right hand varies bar to bar while the bass oscillation is dead-regular.
        # The row read is restricted to the highest-mean-pitch actuator (tActuator.ordinal is
        # MIDI order, NOT register -- CLAUDE.md -- so the pitch mean is the register signal). Done
        # in SQL so `mine_cells` stays a PURE reducer over the rows it is given.
        rows_by_movement[mid] = [
            NoteRow(actuator=int(r[0]), bar=int(r[1]), beat=float(r[2]),
                    offset=Fraction(str(r[3])).limit_denominator(_GRID_DENOMINATOR),
                    midi=int(r[4]))
            for r in conn.execute(
                "SELECT actuator, bar, beat, Offset, midiNote FROM vNoteStrict "
                "WHERE movement = ? AND junk_reason IS NULL AND bar IS NOT NULL "
                "AND actuator = (SELECT actuator FROM vNoteStrict "
                "                WHERE movement = ? AND junk_reason IS NULL AND bar IS NOT NULL "
                "                GROUP BY actuator ORDER BY AVG(midiNote) DESC, actuator LIMIT 1) "
                "ORDER BY actuator, bar, Offset", (mid, mid))
        ]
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
