# lawcheck: M008 measurement tool, one function per statistic
r"""Measure THE FAMILY'S SHARED CELL VOCABULARY in Bach's solo-cello preludes (M-J).

    .venv\Scripts\python.exe tools\mine_cello_prelude_cells.py --db D:\projects\serenda\corpus\canonical.db

Writes data/mined/cello_preludes/cells.yaml. A measurement, never a gate: exit code 0.

WHY THIS MEASUREMENT EXISTS. `shape.yaml` reads each prelude at ITS OWN figure unit -- 1007's half bar
of eight sixteenths, 1008's and 1009's beat of four -- which is the right unit for measuring what that
piece does, and the wrong unit for a vocabulary a NEW piece draws from: at the half bar only 1007 has
tiles at all, so a 4/4 piece drawing "a tile of its phase" can only ever draw 1007's, and the operator
read the result as 1007 transposed (2026-09-18). This tool re-tiles all three preludes at the ONE grain
they share -- the notated BEAT, four sixteenths in every one of them -- so the vocabulary is the
family's, and asks whether pooling at that grain actually buys anything (`vocabulary.shared`).

WHAT IS MEASURED.
  M-J1 THE CELL VOCABULARY. Every beat cell as a SHAPE -- its onsets in the part's currency from the
      cell's start, and the PROFILE token of each interior interval (figures' sign x repeat/step/leap).
      A shape carries no pitch and no chord, so two preludes in different keys state the same shape.
      Counted pooled and per prelude, split by the bar's phase type and by whether the cell opens its
      bar, with the SHARED counts: how many shapes more than one prelude writes, and what share of all
      cells those cover. That share is the measurement the design rests on.
  M-J2 HOW A SHAPE BECOMES PITCHES. What a realiser must draw once it holds a shape: the chord MEMBER
      the first onset takes above the cell's hand root; the chord-tone share per SLOT; per profile
      token, the signed size of the interval in DIATONIC steps of the bar's local key beside its size
      in semitones; which slot carries the cell's lowest note; and the cell's SPAN both ways. Each is
      pooled and given per prelude, so a design can see what pooling hides.
  M-J3 THE MOVES AT THIS GRAIN. Every adjacent cell pair's transition (exact repeat / re-fit / new
      shape, succession's own ids rebuilt at the beat) by harmonic context and by whether it crosses a
      bar line -- the table a line draws its move from when no one model owns the piece. Beside it the
      RETURN to the cell TWO BACK, at three strengths (the exact id, the shape id, the bare profile),
      because at this grain a bar's period-2 alternation IS that return and nothing else: 1007 letters
      16 of its 42 bars ABAB, where every adjacent pair is a new shape and every second one is a
      repeat. The BAR PATTERN census is published beside it, per cells-per-bar, as the cross-check.
  M-J4 THE SEAMS AT THIS GRAIN. Every seam's signed semitone size by harmonic context, and whether the
      landing note is the arriving cell's lowest -- the join grammar, re-read at the beat.

POPULATION. The family ruled 2026-09-17 (cello_prelude.md S6 R1): the preferred movement 1 of BWV 1007,
1008 and 1009, selected by catalogue query (figures' `resolve_slice`), never by a hard-coded id. Each is
one metre segment (asserted). n = 3 PRELUDES, and every row says which of them it came from.

THE HARMONIC AUTHORITY IS THE HAND ROOT GRID, as in shape.yaml: `_HAND_ROOTS` in
tools/mine_cello_prelude_chains.py, imported through shape's own `_hand_spans` and asserted against what
chains.yaml published. The M2 chord reader is not read at all.

INPUTS -- REUSED, never re-derived (A007). Everything this tool needs already exists in
tools/mine_cello_prelude_shape.py and its own inputs, and is imported: the sections and the tiler
(`FIG.load_sections`, `FIG.make_tiles`, `FIG.beat_unit`, `FIG.currency`, `FIG.profile`, `FIG.id_map`),
the hand spans (`SH._hand_spans`, `SH._span_index`), the phase of a bar (`SH._phase_of_bar`), the
diatonic reading of a pitch (`SH._diatonic`), the chord member of an interval (`CEN._MEMBER_OF_INTERVAL`,
`CEN._interval`), the local key of a bar (`CH._keys_by_bar`) and the histogram helper (`SH._histogram`).
The transition classes are succession's (`SUC._TRANSITIONS`), rebuilt here at the beat grain from the
same exact/shape ids.

VALIDATION.
  * THE GRAIN. 1008 and 1009 are ALREADY tiled by the beat in shape.yaml, so this tool's cells must be
    their tiles: the cell count, the move table and the seam sizes are asserted equal to shape.yaml's
    published ones for those two. 1007 is the one prelude re-grained, and its own half-bar numbers are
    left alone. This is the cross-check that the re-grain is a re-reading and not a new reading.
  * THE TILING partitions the surface: every onset of the part sits in exactly one cell.
  * `_HAND_CELLS` holds cells read by eye from a note dump -- their notes, profile and diatonic steps --
    each scored against the tool.
  * Every input's corpus stamp is asserted against the DB.

Deterministic: no RNG, sorted iteration, exact Fractions for time.
"""
from __future__ import annotations

import argparse
import hashlib
import sqlite3
import sys
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

import mine_cello_prelude_census as CEN
import mine_cello_prelude_chains as CH
import mine_cello_prelude_figures as FIG
import mine_cello_prelude_shape as SH
import mine_cello_prelude_succession as SUC
from analysis.io.corpus_provenance import require_current_interpret, stamp_of, to_json
from analysis.io.corpus_reader import open_ro, pitch_name
from corpus.tools.canonical.canonical_interpret import INTERPRET_VERSION

_REPO: Path = Path(__file__).resolve().parents[1]
_DATA: Path = _REPO / "data" / "mined" / "cello_preludes"
_OUT: Path = _DATA / "cells.yaml"
_INPUTS: dict[str, Path] = {"figures": _DATA / "figures.yaml", "succession": _DATA / "succession.yaml",
                            "chains": _DATA / "chains.yaml", "census": _DATA / "census.yaml",
                            "arc": _DATA / "arc.yaml", "shape": _DATA / "shape.yaml",
                            "implied_harmony": _DATA / "implied_harmony.yaml"}
_HEADER: str = ("# Cello-prelude M-J -- the family's SHARED CELL VOCABULARY, every prelude re-tiled at the one\n"
                "# grain all three share (the notated beat), and what a realiser needs to turn a shape into\n"
                "# pitches. Generated by tools/mine_cello_prelude_cells.py; do not hand-edit.\n"
                "# Method: the tool's docstring. The harmonic authority is the HAND root grid, never the reader.\n"
                "# Regenerate: .venv\\Scripts\\python.exe tools\\mine_cello_prelude_cells.py --db <main>\\corpus\\canonical.db\n")

_FAMILY: tuple[str, ...] = ("1007", "1008", "1009")
# The two preludes shape.yaml already tiles at this grain: their numbers must come back unchanged.
_ALREADY_AT_THE_BEAT: tuple[str, ...] = ("1008", "1009")
_OCTAVE: int = 12
_ROUND: int = 3
_TRIAD_STEPS: frozenset[int] = frozenset({0, 2, 4})   # diatonic steps above the root that are chord tones
_DIATONIC_STEPS: int = 7
_SAME_ROOT: str = "same_root"
_HELD: str = "root_change_bass_held"
_MOVES: str = "root_change_bass_moves"
_CONTEXTS: tuple[str, ...] = (_SAME_ROOT, _HELD, _MOVES)
_PLACES: tuple[str, ...] = ("bar_line", "inside")
_QUANTILES: tuple[int, ...] = (10, 25, 50, 75, 90)


# ----------------------------------------------------------------------------------------------
# HAND READINGS (read from a note dump of the DB before this tool first ran).
# (work, cell position 'bar:beat', its notes, the profile tokens, the signed diatonic steps).
# ----------------------------------------------------------------------------------------------

_HAND_CELLS: tuple[tuple[str, str, str, tuple[int, ...], tuple[int, ...]], ...] = (
    ("1007", "1:1", "G2 D3 B3 A3", (2, 2, -1), (4, 5, -1)),
    ("1007", "1:2", "B3 D3 B3 D3", (-2, 2, -2), (-5, 5, -5)),
    ("1007", "39:1", "G4 B3 D3 B3", (-2, -2, 2), (-5, -5, 5)),
    ("1007", "39:2", "G4 B3 G4 B3", (-2, 2, -2), (-5, 5, -5)),
    ("1009", "1:1", "C4 B3 A3", (-1, -1), (-1, -1)),
    ("1009", "1:2", "G3 F3 E3 D3", (-1, -1, -1), (-1, -1, -1)),
    ("1009", "1:3", "C3 G2 E2 G2", (-2, -2, 2), (-3, -2, 2)),
    ("1008", "1:1", "D3 F3", (2,), (2,)),
)


# ----------------------------------------------------------------------------------------------
# Inputs
# ----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Cell:
    """One beat cell of one prelude, with everything a realiser would have to reproduce."""
    number:    str
    at:        str
    bar:       int
    beat:      int
    opens_bar: bool
    phase:     str
    root:      int
    key:       CH.Key
    tile:      FIG.Tile
    onsets:    tuple[str, ...]
    profile:   tuple[int, ...]
    steps:     tuple[int, ...]
    semitones: tuple[int, ...]
    members:   tuple[str, ...]
    positions: tuple[int, ...]
    lowest:    int | None

    @property
    def shape(self) -> tuple[tuple[str, ...], tuple[int, ...]]:
        """The drawable SHAPE: the onset grid and the profile, free of pitch, chord and key."""
        return (self.onsets, self.profile)

    @property
    def sounding(self) -> bool:
        return bool(self.tile.events)


@dataclass(frozen=True)
class Prelude:
    """One prelude re-tiled at the beat, with the ids the transition classes read."""
    number:    str
    label:     str
    movement:  int
    section:   FIG.Section
    part:      CH.Part
    cells:     tuple[Cell, ...]
    exact_ids: tuple[int, ...]
    shape_ids: tuple[int, ...]


def _load_yaml(name: str) -> dict:
    path = _INPUTS[name]
    assert path.is_file(), (f"{path} is missing. It is an input of this measurement: run its own tool "
                            f"(tools/mine_cello_prelude_{name}.py) first.")
    with path.open(encoding="utf-8") as handle:
        doc = yaml.safe_load(handle)
    assert isinstance(doc, dict), f"{path} does not hold a mapping"
    return doc


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _check_inputs(docs: dict[str, dict], stamp: dict, ids: dict[str, int]) -> None:
    """Every input was mined from THIS corpus generation, and names the same movements."""
    for name, doc in sorted(docs.items()):
        assert doc["meta"]["corpus"] == stamp, (
            f"{_INPUTS[name]} carries a different corpus stamp than the DB; re-run its tool")
    published = {str(k): int(v) for k, v in docs["chains"]["meta"]["movement_ids"].items()}
    for number, movement in sorted(ids.items()):
        assert published.get(f"BWV {number}") == movement, (
            f"BWV {number} resolves to movement {movement} here but chains.yaml names "
            f"{published.get(f'BWV {number}')}; one of the two is stale")


# ----------------------------------------------------------------------------------------------
# The cells
# ----------------------------------------------------------------------------------------------

def cell_of(p_number: str, tile: FIG.Tile, section: FIG.Section, root: int, key: CH.Key,
            phase: str, unit: Fraction) -> Cell:
    """One beat cell: its shape, and the pitch facts a realiser would have to draw."""
    beat = int((tile.start - section.bar_start(tile.bar)) / tile.length)  # lawcheck: L028 time over time, cells per bar
    marks = [SH._diatonic(e.top, key) for e in tile.events]
    root_step, _alteration = SH._diatonic(root, key)
    return Cell(
        number=p_number, at=f"{tile.bar}:{beat + 1}", bar=tile.bar, beat=beat,
        opens_bar=tile.start == section.bar_start(tile.bar), phase=phase, root=root, key=key, tile=tile,
        onsets=tuple(FIG._fmt((e.onset - tile.start) / unit) for e in tile.events),  # lawcheck: L028 time over time, in currency units
        profile=tuple(FIG.profile(i) for i in tile.intervals), steps=_steps(marks),
        semitones=tuple(tile.intervals),
        members=tuple(CEN._MEMBER_OF_INTERVAL[CEN._interval(e.top, root)] for e in tile.events),
        positions=tuple(index - root_step for index, _a in marks),
        lowest=_lowest_slot(tile))


def _steps(marks: list[tuple[int, int]]) -> tuple[int, ...]:
    """Each interior interval's signed size in DIATONIC steps of the bar's key."""
    return tuple(b - a for (a, _x), (b, _y) in zip(marks, marks[1:]))


def _lowest_slot(tile: FIG.Tile) -> int | None:
    """The slot carrying the cell's lowest note; None for a silent cell."""
    if not tile.events:
        return None
    tops = [e.top for e in tile.events]
    return tops.index(min(tops))


def build(conn: sqlite3.Connection, number: str, movement: int, docs: dict[str, dict]) -> Prelude:
    """One prelude tiled at the notated beat, each cell carrying its hand root and local key."""
    label = f"BWV {number}"
    _grid, sections = FIG.load_sections(conn, movement)
    assert len(sections) == 1, f"{label}: {len(sections)} metre segments; this measurement expects one"
    section = sections[0]
    beat = FIG.beat_unit(section)
    unit = FIG.currency(section.events)
    tiles = FIG.make_tiles(section, beat)
    part = CH._part(number, movement, docs["implied_harmony"])
    spans = SH._hand_spans(number, part, docs["census"]["preludes"][label])
    keys = CH._keys_by_bar(part, docs["arc"]["parts"][label])
    phases = SH._phase_of_bar(part, docs["chains"]["parts"][label])
    cells = tuple(cell_of(number, t, section, spans[SH._span_index(spans, t)].root, keys[t.bar],
                          phases[t.bar], unit) for t in tiles)
    return Prelude(number=number, label=label, movement=movement, section=section, part=part, cells=cells,
                   exact_ids=_ids([t.exact for t in tiles]), shape_ids=_ids([t.shape for t in tiles]))


def _ids(keys: list[tuple]) -> tuple[int, ...]:
    found = FIG.id_map(keys)
    return tuple(found[k] for k in keys)


# ----------------------------------------------------------------------------------------------
# Pairs at this grain
# ----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Pair:
    """Two adjacent cells: how the second moved from the first, and how it joined on."""
    a:          Cell
    b:          Cell
    transition: str
    context:    str
    place:      str
    seam:       int | None
    landing_is_lowest: bool | None


def pair_of(p: Prelude, i: int) -> Pair:
    a, b = p.cells[i], p.cells[i + 1]
    return Pair(a=a, b=b, transition=_transition(p, i), context=SH.context_of(a.root, b.root, a.tile, b.tile),
                place=_PLACES[0] if b.opens_bar else _PLACES[1], seam=SH.seam_of(a.tile, b.tile),
                landing_is_lowest=SH.landing_is_lowest(b.tile))


def _transition(p: Prelude, i: int) -> str:
    """succession's classes, rebuilt from this grain's own ids."""
    if p.exact_ids[i] == p.exact_ids[i + 1]:
        return SUC._TRANSITIONS[0]
    return SUC._TRANSITIONS[1] if p.shape_ids[i] == p.shape_ids[i + 1] else SUC._TRANSITIONS[2]


def pairs_of(p: Prelude) -> list[Pair]:
    return [pair_of(p, i) for i in range(len(p.cells) - 1)]


# ----------------------------------------------------------------------------------------------
# M-J1: the cell vocabulary
# ----------------------------------------------------------------------------------------------

def _shape_name(shape: tuple[tuple[str, ...], tuple[int, ...]]) -> str:
    """A shape as one readable token: its onset grid, then its profile."""
    return f"{'.'.join(shape[0])}|{' '.join(f'{t:+d}' for t in shape[1])}" if shape[1] else f"{'.'.join(shape[0])}|"


def stat_vocabulary(cells: list[Cell]) -> dict:
    """The pooled shape census, and how much of it more than one prelude writes."""
    sounding = [c for c in cells if c.sounding]
    by_shape: dict[tuple, Counter] = {}
    for c in sounding:
        by_shape.setdefault(c.shape, Counter())[c.number] += 1
    shared = {s: n for s, n in by_shape.items() if len(n) > 1}
    return {"cells": len(sounding), "shapes": len(by_shape),
            "shapes_more_than_one_prelude_writes": len(shared),
            "cells_on_a_shared_shape": sum(sum(n.values()) for n in shared.values()),
            "share_of_cells_on_a_shared_shape": round(
                sum(sum(n.values()) for n in shared.values()) / len(sounding), _ROUND) if sounding else None,
            "shapes_all_three_write": sum(1 for n in by_shape.values() if len(n) == len(_FAMILY)),
            "by_prelude": {number: len({c.shape for c in sounding if c.number == number}) for number in _FAMILY},
            "rows": [f"{_shape_name(s)} {sum(n.values())} ("
                     + " ".join(f"{k}:{v}" for k, v in sorted(n.items())) + ")"
                     for s, n in sorted(by_shape.items(), key=lambda kv: (-sum(kv[1].values()), _shape_name(kv[0])))]}


def stat_vocabulary_by_cell(cells: list[Cell]) -> dict:
    """The same census split by the bar's phase type and whether the cell opens its bar -- the cell a
    line actually draws in. `preludes` is how many of the three write ANY shape there: a cell only one
    prelude reaches is a cell where pooling buys nothing, and the design must read that number."""
    out: dict[str, dict] = {}
    for phase in sorted({c.phase for c in cells}):
        for opens in (True, False):
            found = [c for c in cells if c.sounding and c.phase == phase and c.opens_bar == opens]
            name = f"{phase}/{'bar_line' if opens else 'inside'}"
            counts: dict[tuple, Counter] = {}
            for c in found:
                counts.setdefault(c.shape, Counter())[c.number] += 1
            out[name] = {"cells": len(found), "shapes": len(counts),
                         "preludes": len({c.number for c in found}),
                         "shapes_more_than_one_prelude_writes": sum(1 for n in counts.values() if len(n) > 1),
                         "by_prelude": {number: sum(1 for c in found if c.number == number) for number in _FAMILY},
                         # The table a line DRAWS from: how often the family wrote each shape in this
                         # cell, pooled. Sorted by the shape's own name, so the promotion is stable.
                         "counts": {_shape_name(s): sum(n.values()) for s, n in
                                    sorted(counts.items(), key=lambda kv: _shape_name(kv[0]))}}
    return out


def stat_onset_grids(cells: list[Cell]) -> dict:
    """The rhythms a cell takes, pooled and per prelude: the first half of a shape."""
    sounding = [c for c in cells if c.sounding]
    return {"grids": SH._histogram(['.'.join(c.onsets) for c in sounding]),
            "notes_per_cell": SH._histogram([len(c.onsets) for c in sounding]),
            "by_prelude": {number: SH._histogram(['.'.join(c.onsets) for c in sounding if c.number == number])
                           for number in _FAMILY}}


# ----------------------------------------------------------------------------------------------
# M-J2: how a shape becomes pitches
# ----------------------------------------------------------------------------------------------

def _is_chord_tone(position: int) -> bool:
    """A diatonic position counted from the cell's own hand root is a triad tone."""
    return position % _DIATONIC_STEPS in _TRIAD_STEPS  # lawcheck: L028 diatonic-degree wrap


def stat_opening(cells: list[Cell]) -> dict:
    """The chord member the cell's FIRST onset takes above its hand root -- where a realisation starts."""
    sounding = [c for c in cells if c.sounding]
    return {"cells": len(sounding), "member": SH._histogram([c.members[0] for c in sounding]),
            # The same fact as `member`, keyed by the DIATONIC step above the root rather than by the
            # semitone interval: a realiser walks in scale steps, so this is the form it can weigh with.
            "step_above_the_root": SH._histogram(
                [c.positions[0] % _DIATONIC_STEPS for c in sounding]),  # lawcheck: L028 diatonic-degree wrap
            "at_a_bar_line": SH._histogram([c.members[0] for c in sounding if c.opens_bar]),
            "inside_the_bar": SH._histogram([c.members[0] for c in sounding if not c.opens_bar]),
            "opens_on_its_own_lowest_note": sum(1 for c in sounding if c.lowest == 0),
            "lowest_slot": SH._histogram([c.lowest for c in sounding]),
            "by_prelude": {number: SH._histogram([c.members[0] for c in sounding if c.number == number])
                           for number in _FAMILY}}


def stat_chord_tone_by_slot(cells: list[Cell]) -> dict:
    """Per SLOT of the cell, how often its note is a triad tone of the cell's own hand root."""
    sounding = [c for c in cells if c.sounding]
    width = max((len(c.positions) for c in sounding), default=0)
    out: dict[str, dict] = {}
    for slot in range(width):
        found = [c.positions[slot] for c in sounding if len(c.positions) > slot]
        out[str(slot)] = {"n": len(found), "chord_tones": sum(1 for p in found if _is_chord_tone(p)),
                          "share": round(sum(1 for p in found if _is_chord_tone(p)) / len(found), _ROUND) if found else None}
    return {"by_slot": out,
            "whole_cells": {"notes": sum(len(c.positions) for c in sounding),
                            "chord_tones": sum(1 for c in sounding for p in c.positions if _is_chord_tone(p))}}


def stat_interval_sizes(cells: list[Cell]) -> dict:
    """Per PROFILE token, the signed size of the interval in diatonic steps and in semitones -- the one
    thing a realiser must draw once the shape has told it the token."""
    rows: list[tuple[int, int, int, bool]] = [
        (token, step, semitone, _is_chord_tone(c.positions[i + 1]))
        for c in cells if c.sounding
        for i, (token, step, semitone) in enumerate(zip(c.profile, c.steps, c.semitones))]
    out: dict[str, dict] = {}
    for token in sorted({t for t, _s, _m, _c in rows}):
        found = [(s, m, ct) for t, s, m, ct in rows if t == token]
        out[f"{token:+d}"] = {
            "n": len(found), "steps": SH._histogram([s for s, _m, _c in found]),
            "semitones": SH._histogram([m for _s, m, _c in found]),
            "arrives_on_a_chord_tone": sum(1 for _s, _m, ct in found if ct),
            "arrives_on_a_chord_tone_share": round(sum(1 for _s, _m, ct in found if ct) / len(found), _ROUND)}
    return {"intervals": len(rows), "by_profile_token": out}


def _quantiles(values: list[int]) -> dict:
    """Nearest-rank quantiles, so every value printed is a real one."""
    if not values:
        return {"n": 0}
    found = sorted(values)
    out = {"n": len(found), "min": found[0], "max": found[-1]}
    for q in _QUANTILES:
        out[f"p{q}"] = found[min(len(found) - 1, (q * len(found)) // 100)]  # lawcheck: L028 nearest-rank index
    return out


def stat_span(cells: list[Cell]) -> dict:
    """The cell's span: lowest to highest, in semitones and in diatonic steps."""
    sounding = [c for c in cells if c.sounding and len(c.positions) > 1]
    return {"semitones": _quantiles([max(e.top for e in c.tile.events) - min(e.top for e in c.tile.events)
                                     for c in sounding]),
            "steps": _quantiles([max(c.positions) - min(c.positions) for c in sounding]),
            "by_prelude": {number: _quantiles([max(c.positions) - min(c.positions)
                                               for c in sounding if c.number == number]) for number in _FAMILY}}


def stat_bass_to_next(cells: list[Cell]) -> dict:
    """The jump off the cell's own lowest note -- the note struck after it, signed, when there is one."""
    found = [c.tile.events[c.lowest + 1].top - c.tile.events[c.lowest].top
             for c in cells if c.sounding and c.lowest is not None and c.lowest + 1 < len(c.tile.events)]
    return {"signed": _quantiles(found), "histogram": SH._histogram(found)}


# ----------------------------------------------------------------------------------------------
# M-J3 and M-J4: the moves and the seams at this grain
# ----------------------------------------------------------------------------------------------

def stat_moves(pairs: list[Pair]) -> dict:
    """Every pair's transition by harmonic context and bar position -- the move table, at the beat."""
    return {context: {place: {t: sum(1 for q in pairs if q.context == context and q.place == place
                                     and q.transition == t) for t in SUC._TRANSITIONS}
                      for place in _PLACES} for context in _CONTEXTS}


def stat_returns(p: Prelude, pairs: list[Pair]) -> dict:
    """The RETURN to the cell two back -- the period-2 alternation, read as a move.

    At the beat grain a bar lettered ABAB carries no repeat between adjacent cells at all: every
    adjacent pair is a new shape, and what makes it an alternation is that cell 3 restates cell 1.
    Counted at three strengths (the exact id, the shape id, the bare profile) and, like the moves,
    by harmonic context and bar position -- so a line can draw a return where Bach drew one."""
    out: dict[str, dict] = {}
    for context in _CONTEXTS:
        for place in _PLACES:
            found = [i for i, q in enumerate(pairs)
                     if i > 0 and q.context == context and q.place == place and q.b.sounding]
            out[f"{context}/{place}"] = {
                "n": len(found),
                "exact": sum(1 for i in found if p.exact_ids[i + 1] == p.exact_ids[i - 1]),
                "shape": sum(1 for i in found if p.shape_ids[i + 1] == p.shape_ids[i - 1]),
                "profile": sum(1 for i in found if pairs[i].b.shape == p.cells[i - 1].shape)}
    return out


def stat_bar_lowest_cell(preludes: dict[str, Prelude]) -> dict:
    """Which CELL of a bar carries the bar's lowest note -- the fact a line needs to know where the
    planned bass anchor may be sounded. Counted by the cell's index in its bar and by whether the bar's
    lowest note falls in the bar's FIRST cell at all."""
    where: Counter = Counter()
    first = 0
    bars = 0
    for p in preludes.values():
        for bar in range(p.part.bar_lo, p.part.bar_hi + 1):
            found = [c for c in p.cells if c.bar == bar and c.sounding]
            if not found:
                continue
            bars += 1
            low = min(min(e.top for e in c.tile.events) for c in found)
            slots = [i for i, c in enumerate(found) if min(e.top for e in c.tile.events) == low]
            where[slots[0]] += 1
            first += slots[0] == 0
    return {"bars": bars, "lowest_in_the_first_cell": first,
            "share_in_the_first_cell": round(first / bars, _ROUND) if bars else None,
            "by_cell_index": {str(k): where[k] for k in sorted(where)}}


def stat_bar_pattern_vocabulary(preludes: dict[str, Prelude]) -> dict:
    """The bar patterns the family writes, split by how many cells the bar holds -- the cross-check on
    the return above, and the one place where a 4/4 piece has a single prelude behind it."""
    out: dict[str, dict] = {}
    for p in preludes.values():
        for bar in range(p.part.bar_lo, p.part.bar_hi + 1):
            found = [i for i, c in enumerate(p.cells) if c.bar == bar]
            width = str(len(found))
            pattern = SH.bar_pattern(tuple(p.exact_ids[i] for i in found), tuple(p.shape_ids[i] for i in found))
            block = out.setdefault(width, {"bars": 0, "preludes": set(), "patterns": Counter()})
            block["bars"] += 1
            block["preludes"].add(p.number)
            block["patterns"][pattern] += 1
    return {width: {"bars": b["bars"], "preludes": sorted(b["preludes"]),
                    "distinct_patterns": len(b["patterns"]),
                    "patterns": {k: b["patterns"][k] for k in sorted(b["patterns"])}}
            for width, b in sorted(out.items())}


def stat_seams(pairs: list[Pair]) -> dict:
    """Every seam's signed semitone size by harmonic context, and where the landing note sits."""
    read = [q for q in pairs if q.seam is not None]
    return {"n": len(read),
            "sizes_by_context": {c: SH._histogram([q.seam for q in read if q.context == c]) for c in _CONTEXTS},
            "sizes_by_place": {p: SH._histogram([q.seam for q in read if q.place == p]) for p in _PLACES},
            "landing_is_lowest": sum(1 for q in read if q.landing_is_lowest),
            "down": sum(1 for q in read if q.seam < 0), "up": sum(1 for q in read if q.seam > 0),
            "repeat": sum(1 for q in read if q.seam == 0)}


def stat_bar_patterns(p: Prelude) -> dict:
    """Each bar's cells as a pattern over its own cells, exactly as shape.yaml letters a bar."""
    rows: list[str] = []
    for bar in range(p.part.bar_lo, p.part.bar_hi + 1):
        found = [i for i, c in enumerate(p.cells) if c.bar == bar]
        rows.append(f"{bar} {SH.bar_pattern(tuple(p.exact_ids[i] for i in found), tuple(p.shape_ids[i] for i in found))}")
    return {"pattern": SH._histogram([r.split()[1] for r in rows]), "rows": rows}


# ----------------------------------------------------------------------------------------------
# Validation
# ----------------------------------------------------------------------------------------------

def validate_tiling(p: Prelude) -> dict:
    """The cells partition the part's onsets."""
    held = sum(len(c.tile.events) for c in p.cells)
    assert held == len(p.section.events), (
        f"{p.label}: the cells hold {held} onsets but the part has {len(p.section.events)}")
    return {"cells": len(p.cells), "onsets": held,
            "silent_cells": sum(1 for c in p.cells if not c.sounding)}


def validate_against_shape(p: Prelude, pairs: list[Pair], shape: dict) -> dict:
    """For the two preludes shape.yaml ALREADY tiles at the beat, this tool's cells are its tiles.

    The cell count, the move table and the seam sizes must come back identical; 1007 is the one prelude
    re-grained here, and nothing of its own half-bar reading is touched."""
    block = shape["preludes"][p.label]
    if p.number not in _ALREADY_AT_THE_BEAT:
        return {"regrained": True, "half_bar_tiles_in_shape_yaml": block["tiles"], "beat_cells_here": len(p.cells)}
    assert len(p.cells) == block["tiles"], (
        f"{p.label}: {len(p.cells)} beat cells here against shape.yaml's {block['tiles']} tiles at the same grain")
    mine, published = stat_moves(pairs), block["m_e_moves"]
    assert mine == published, f"{p.label}: the move table differs from shape.yaml's at the same grain"
    seams = {c: {str(k): v for k, v in sizes.items()} for c, sizes in block["m_e_seam_sizes"].items()}
    assert stat_seams(pairs)["sizes_by_context"] == seams, (
        f"{p.label}: the seam sizes differ from shape.yaml's at the same grain")
    return {"regrained": False, "tiles_equal": len(p.cells), "moves_equal": True, "seams_equal": True}


def validate_hand(preludes: dict[str, Prelude]) -> dict:
    """The hand-read cells scored against the tool, with the notes printed."""
    rows: list[dict] = []
    agree: Counter = Counter()
    for number, at, notes, profile, steps in _HAND_CELLS:
        found = [c for c in preludes[number].cells if c.at == at]
        assert len(found) == 1, f"hand cell BWV {number} {at}: {len(found)} cells start there"
        c = found[0]
        played = " ".join(pitch_name(e.top) for e in c.tile.events)
        checks = {"notes": (notes, played), "profile": (profile, c.profile), "steps": (steps, c.steps)}
        for name, (expected, measured) in checks.items():
            agree[name] += expected == measured
        rows.append({"cell": f"BWV {number} {at}", "notes": played, "profile": list(c.profile),
                     "steps": list(c.steps),
                     "disagree": {k: f"hand {e} / tool {m}" for k, (e, m) in checks.items() if e != m}})
    return {"cells": len(rows), "agree": {k: f"{agree[k]}/{len(rows)}" for k in sorted(agree)},
            "disagreements": sum(len(r["disagree"]) for r in rows), "rows": rows}


# ----------------------------------------------------------------------------------------------
# Report
# ----------------------------------------------------------------------------------------------

def measure(p: Prelude, pairs: list[Pair], shape: dict) -> dict:
    cells = list(p.cells)
    return {
        "movement": p.movement, "bars": [p.section.bar_lo, p.section.bar_hi],
        "metre": f"{p.section.num}/{p.section.den}",
        "cell_whole_notes": FIG._fmt(FIG.beat_unit(p.section)),
        "currency_whole_notes": FIG._fmt(FIG.currency(p.section.events)),
        "cells": len(p.cells), "pairs": len(pairs),
        "tiling_partitions_the_surface": validate_tiling(p),
        "agreement_with_shape_yaml": validate_against_shape(p, pairs, shape),
        "vocabulary": stat_vocabulary(cells),
        "onset_grids": stat_onset_grids(cells),
        "opening": stat_opening(cells),
        "chord_tone_by_slot": stat_chord_tone_by_slot(cells),
        "interval_sizes": stat_interval_sizes(cells),
        "span": stat_span(cells),
        "bass_to_next": stat_bass_to_next(cells),
        "moves": stat_moves(pairs),
        "returns": stat_returns(p, pairs),
        "seams": stat_seams(pairs),
        "bar_patterns": stat_bar_patterns(p),
        "cell_rows": [f"{c.at} {'.'.join(c.onsets)} [{' '.join(f'{t:+d}' for t in c.profile)}] "
                      f"steps [{' '.join(f'{s:+d}' for s in c.steps)}] {c.phase}"
                      f"{' bar' if c.opens_bar else ''} {' '.join(c.members)}" for c in p.cells],
    }


def _sum_returns(preludes: dict[str, Prelude], pairs: dict[str, list[Pair]]) -> dict:
    """The per-prelude return blocks summed. A return reads the cell TWO BACK, so it is counted inside
    one prelude and added -- never across the seam between two pieces."""
    per = [stat_returns(preludes[number], pairs[number]) for number in _FAMILY]
    return {cell: {field: sum(block[cell][field] for block in per) for field in per[0][cell]}
            for cell in per[0]}


def _currency(preludes: dict[str, Prelude]) -> str:
    """The currency all three preludes count their onsets in; they must agree, or the grain is not one."""
    found = {FIG._fmt(FIG.currency(p.section.events)) for p in preludes.values()}
    assert len(found) == 1, f"the family counts its onsets in {sorted(found)}; there is no one currency"
    return found.pop()


def family_block(preludes: dict[str, Prelude], pairs: dict[str, list[Pair]]) -> dict:
    """The three preludes pooled: the vocabulary a new piece draws from."""
    cells = [c for number in _FAMILY for c in preludes[number].cells]
    everything = [q for number in _FAMILY for q in pairs[number]]
    return {
        "currency_whole_notes": _currency(preludes),
        "returns": _sum_returns(preludes, pairs),
        "bar_pattern_vocabulary": stat_bar_pattern_vocabulary(preludes),
        "bar_lowest_cell": stat_bar_lowest_cell(preludes),
        "preludes": list(_FAMILY), "cells": len(cells), "pairs": len(everything),
        "vocabulary": stat_vocabulary(cells),
        "vocabulary_by_cell": stat_vocabulary_by_cell(cells),
        "onset_grids": stat_onset_grids(cells),
        "opening": stat_opening(cells),
        "chord_tone_by_slot": stat_chord_tone_by_slot(cells),
        "interval_sizes": stat_interval_sizes(cells),
        "span": stat_span(cells),
        "bass_to_next": stat_bass_to_next(cells),
        "moves": stat_moves(everything),
        "seams": stat_seams(everything),
        "note": "n = 3 pieces at ONE grain (the notated beat, four sixteenths in all three). A pooled "
                "number here is a family number; every block also states what each prelude contributed.",
    }


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", type=Path, required=True, help="canonical.db (opened read-only)")
    ap.add_argument("--out", type=Path, default=_OUT, help="output YAML path")
    args = ap.parse_args(argv)
    assert args.db.is_file(), f"corpus DB not found: {args.db} (it lives in the main checkout's corpus/)"
    conn = open_ro(str(args.db))
    require_current_interpret(conn, str(args.db))
    stamp = to_json(stamp_of(conn, str(args.db)))
    ids = FIG.resolve_slice(conn, _FAMILY)
    docs = {name: _load_yaml(name) for name in _INPUTS}
    _check_inputs(docs, stamp, ids)
    preludes = {number: build(conn, number, movement, docs) for number, movement in ids.items()}
    pairs = {number: pairs_of(p) for number, p in preludes.items()}
    doc = {
        "meta": {"measure": "M-J the family's shared cell vocabulary at the notated beat, and how a shape "
                            "becomes pitches",
                 "tool": "tools/mine_cello_prelude_cells.py",
                 "slice": {"catalog": "BWV", "catalog_numbers": list(_FAMILY), "ordinal": 1, "preferred": True,
                           "query": " ".join(FIG._SLICE_SQL.split())},
                 "movement_ids": dict(ids), "corpus": stamp, "interpret_version": INTERPRET_VERSION,
                 "grain": "the notated beat (FIG.beat_unit), four sixteenths in all three preludes",
                 "harmonic_authority": "the HAND root grid (_HAND_ROOTS in tools/mine_cello_prelude_chains.py, "
                                       "imported through shape's _hand_spans); the M2 chord reader is not read",
                 "inputs": {name: {"path": f"data/mined/cello_preludes/{path.name}", "sha256": _sha256(path)}
                            for name, path in sorted(_INPUTS.items())},
                 "parameters": {"step_max_semitones": FIG._STEP_MAX, "triad_steps": sorted(_TRIAD_STEPS),
                                "shape": "the onset grid in the part's currency plus the profile token of "
                                         "each interior interval; it carries no pitch, chord or key"},
                 "notes": ["Bars are 1-based; a cell is named by the 'bar:beat' it starts on.",
                           "A position is a DIATONIC step above the cell's own hand root in its bar's key.",
                           "cell_rows: at grid [profile] steps [diatonic] phase [bar] then the member of "
                           "each slot above the hand root.",
                           "n = 3 preludes; every pooled block states what each contributed."]},
        "validation": {"hand_cells": validate_hand(preludes),
                       "hand_grid": CEN.validate_hand_grid(docs["chains"])},
        "family": family_block(preludes, pairs),
        "preludes": {p.label: measure(p, pairs[number], docs["shape"]) for number, p in preludes.items()},
    }
    conn.close()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(_HEADER + yaml.safe_dump(doc, sort_keys=False, default_flow_style=None, width=160,
                                                 allow_unicode=False), encoding="utf-8")
    family = doc["family"]["vocabulary"]
    print(f"hand cells: {doc['validation']['hand_cells']['agree']} "
          f"({doc['validation']['hand_cells']['disagreements']} disagreements)")
    for label, block in doc["preludes"].items():
        print(f"{label}: {block['cells']} cells, {block['vocabulary']['shapes']} shapes, "
              f"agreement {block['agreement_with_shape_yaml']}")
    print(f"family: {family['cells']} cells, {family['shapes']} shapes, "
          f"{family['shapes_more_than_one_prelude_writes']} written by more than one prelude, "
          f"covering {family['share_of_cells_on_a_shared_shape']} of cells")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
