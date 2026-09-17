# lawcheck: M008 measurement tool, one function per statistic
r"""Measure the INSTRUMENT IDIOM AS STYLE in Bach's solo-cello preludes: M-G, the open-string octave
choice, and M-H, leap and span per figure slot and family.

    .venv\Scripts\python.exe tools\mine_cello_prelude_style.py --db D:\projects\serenda\corpus\canonical.db

Writes data/mined/cello_preludes/style.yaml. A measurement, never a gate: exit code 0.

WHY. Operator ruling R2 (cello_prelude.md S6): the cello idiom is modelled as STYLE -- Bach's habits are
measured and reproduced -- and never as a string, position or stretch model. R2 names leap and span per
figure slot and open-string use as the two things to measure; the design-readiness table (S5, row (e))
records that no report gives them. This tool is those two measurements and nothing else. It reads NO
harmony: M-G and M-H are about pitch and time, so the chord reader's 0.63 accuracy (S0, S7) cannot reach
them, and the hand root grid is not needed either.

POPULATION. The family ruled 2026-09-17 (R1): the PREFERRED movement 1 of BWV 1007, 1008 and 1009,
selected by catalogue query (strands' `_SELECT_SQL` through `STR._select`), never by a hard-coded id.
Each is one metre segment (asserted). n = 3 PRELUDES: several devices below occur once, and the rows
say so.

INPUTS -- REUSED, never re-derived (A007); each asserted to carry this DB's corpus stamp and these
movement ids:
  * NOTES for M-G: strands' `_tones` -- the merged single line, same-pitch duplicates dropped,
    sequencer-realised trills reduced to their first onset. One Tone is one distinct pitch struck at one
    onset, so a unison double stop counts once and a real double stop counts twice.
  * PART for M-G: strands' `_parts` over `implied_harmony.yaml` -- the metre segment, the home key and
    the part's CURRENCY (its modal IOI, a sixteenth in all three). Only the segment geometry is taken
    from it; the reader's chord labels are never read. The FIGURE WINDOW is `Part.figure_len`: the half
    bar in duple metres (BWV 1007) and the beat in simple triple metres (BWV 1008, 1009).
  * TILES for M-H: the figures tool's own surface and tiling -- `FIG.load_sections`, `FIG.bar_units`,
    `FIG.section_unit`, `FIG.tile_length`, `FIG.make_tiles`, `FIG.engine_class` and its coarse family map
    `FIG._FAMILY_OF` (arpeggio and alternation are ONE leaping family: cello_prelude.md S2.7). The tile
    unit is the half bar in BWV 1007, the beat in BWV 1009 and the BAR in BWV 1008, which has no figure
    unit. This surface keeps the ornament onsets and the unison doublings that strands drops, so the two
    populations differ by a handful of notes and each section names the one it used.
  * PEDAL REGIONS for the pedal-tone role: `register.yaml`'s own pedal tables -- every region whose
    `kind` is `pedal` and every `downbeat_bass_pedal`. A note is a PEDAL TONE when its pitch is that
    region's pitch and its bar lies inside the region's bars. The periodic detector is register's, not
    re-derived here.
  * CROSS-CHECK: `figures.yaml`'s published unit and tile count per prelude are asserted equal to the
    ones this tool recomputes, so a repair of the figures tool shows up here as a failure.

M-G. OPEN-STRING OCTAVE CHOICE. The open strings are register's `_CELLO` = C2 G2 D3 A3 (MIDI 36 43 50
57). Every note whose PITCH CLASS is C, D, G or A is asked one question: does it sound AT the open-string
octave, or at another octave of the same pitch class? Conditioning on the pitch class is what makes this
a test of the OCTAVE choice rather than of the key -- cello_prelude.md S2.8 already records that the
open-string SHARE follows from the key (tonic and dominant are open strings in G, C and D), so the share
alone proves nothing.
  BASELINE. A share needs the octaves that were AVAILABLE. For a band [lo, hi] the available octaves of a
  pitch class are every MIDI pitch of that class inside the band; under a uniform draw among them the
  chance of landing on the open one is 1 / k when the open pitch is in the band and 0 when it is not.
  Summing that over the notes gives an EXPECTED open count to set the observed one against. Three bands,
  widest first: PIECE, the prelude's own compass; NEIGHBOURHOOD, the lowest-to-highest note of the bar
  and its two neighbours; BAR, the bar's own low-high band. The bar band is the tightest and the most
  circular -- it is drawn from the very notes being classed -- so a note whose bar band offers only ONE
  octave of its class is counted as FORCED and the free subset is reported beside the whole.
  ROLES, per FIGURE WINDOW (the local register context and S2.6's own unit): PEDAL (the register tables
  above), else BASS (the window's lowest struck pitch), else TOP (its highest), else INNER. Pedal wins
  first because a pedal tone is a different job; the roles are also reported with the pedal override off.
  CONTROL. The effect could be register rather than the open string: the low band simply holds more
  notes. So the same observed / expected ratio is taken for each open string's SEMITONE NEIGHBOURS at
  the SAME octave -- F#2 and G#2 among F# and G# notes against G2 among G notes, and so on. A neighbour
  that concentrates on its own low octave as hard as the open string does refutes the open-string
  reading.
  Also published per prelude: the full octave histogram of each of the four pitch classes, counts and
  shares, so a design can read the distribution rather than a summary.

M-H. LEAP AND SPAN PER FIGURE SLOT AND FAMILY. A tile's SLOT is (onset - tile start) / currency; a note
off the currency grid (BWV 1009's bar-86 trill) keeps its fraction as a string slot, strands' `_slot_out`
convention, so it never pollutes an integer slot's table. A tile's FAMILY is `FIG._FAMILY_OF` of its
engine shape class: leaping (the engine's arpeggio and alternation), stepwise (its scale), mixed, held.
  A STEP is one melodic interval, TOP note to top note (the figures tool's definition of the line). Its
  SLOT is the slot it LEAVES and its FAMILY is the family of the tile it leaves. Its POSITION is INSIDE
  when both notes lie in one tile and SEAM when it crosses into the next tile -- the tile's own interval
  list excludes the seam, so a seam step is built here from the last event of one tile and the first of
  the next (empty tiles, the silent beats of BWV 1009's chord bars, are skipped and counted).
  Published: the signed and absolute distribution per family, per position, per slot and per BEAT SLOT
  (slot within the quarter-note beat, which is four sixteenths in all three preludes and so pools across
  them where a raw slot index cannot); the share above a fifth (> 7 semitones) and above an octave
  (> 12), with counts; and the largest step per family with the bar it happens in.
  TILE SPAN is the tile's highest pitch minus its lowest, over ALL pitches (so a double stop counts),
  with the melodic span over top notes beside it; the same > fifth / > octave shares and the largest.
  BASS-SLOT-TO-NEXT is the interval from a tile's lowest TOP note (earliest, when it repeats) to the note
  that follows it -- inside the tile when one follows, else across the seam. This is the statistic that
  makes the idiom audible as a cello: BWV 1009 bars 45-56 strike the open G2, then leap 9 to 17 semitones
  up to the line. It is measured twice: over the TILE and over the FIGURE WINDOW, which differ only in
  BWV 1008, whose tile is the whole bar.

VALIDATION. Two hand tables read from a printed note dump of this DB, scored row by row with the bar or
the tile's notes printed beside each verdict: `_HAND_OPEN`, 16 bars across the three preludes with the
notes of open pitch class counted and the ones at the open octave counted among them; `_HAND_TILES`, 18
tiles with the family, the largest interior step, the bass slot, the bass-to-next interval and the span.
Both cover the two passages the task names: BWV 1007 bars 31-36 (the A3 bariolage) and BWV 1009 bars
45-53 (the falling-fifth chain over the re-struck G2).

Deterministic: no RNG, sorted iteration, exact Fractions for time. Run twice, the bytes are equal.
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

import mine_cello_prelude_figures as FIG
import mine_cello_prelude_register as REG
import mine_cello_prelude_strands as STR
from analysis.io.corpus_provenance import require_current_interpret, stamp_of, to_json
from analysis.io.corpus_reader import open_ro, pitch_name
from corpus.tools.canonical.canonical_interpret import INTERPRET_VERSION

_REPO: Path = Path(__file__).resolve().parents[1]
_DATA: Path = _REPO / "data" / "mined" / "cello_preludes"
_OUT: Path = _DATA / "style.yaml"
_INPUTS: dict[str, Path] = {"figures": _DATA / "figures.yaml", "register": _DATA / "register.yaml"}
# Each input names its corpus stamp under a different meta key (the tools were written apart).
_STAMP_KEY: dict[str, str] = {"figures": "corpus", "register": "corpus_stamp"}

_FAMILY: tuple[str, ...] = ("1007", "1008", "1009")
_OCTAVE: int = 12
_ROUND: int = 3
_QUARTER: Fraction = Fraction(1, 4)          # the beat every family metre counts in (4/4 and 3/4)
_NEIGHBOURHOOD_BARS: int = 1                 # the neighbourhood band reaches this many bars each way
_FIFTH: int = 7                              # semitones: a step LARGER than this is "beyond a fifth"
_SEMITONE_NEIGHBOURS: tuple[int, ...] = (-1, 1)
_ROLES: tuple[str, ...] = ("pedal", "bass", "top", "inner")
_ROLES_NO_PEDAL: tuple[str, ...] = ("bass", "top", "inner")
_FAMILIES: tuple[str, ...] = ("leaping", "stepwise", "mixed", "held")
_POSITIONS: tuple[str, ...] = ("inside", "seam")
_BANDS: tuple[str, ...] = ("piece", "neighbourhood", "bar")
_QUANTILES: tuple[Fraction, ...] = (Fraction(1, 10), Fraction(1, 4), Fraction(1, 2),
                                    Fraction(3, 4), Fraction(9, 10))
_PEDAL_KIND: str = "pedal"                   # register.yaml's region kind; a figure_pivot is not a pedal
_YAML_WIDTH: int = 4096


# ----------------------------------------------------------------------------------------------
# HAND READINGS. Read from a printed note dump of this DB; the tool prints the notes beside each row.
# ----------------------------------------------------------------------------------------------

# M-G, per BAR: (work, bar, notes whose pitch class is C/D/G/A, how many of those at an open-string
#  octave, remark). Counted on the strands population: a unison double stop is ONE note.
_HAND_OPEN: tuple[tuple[str, int, int, int, str], ...] = (
    ("1007", 1, 10, 10, "G2 D3 B3 A3 B3 D3 B3 D3 twice: every C/D/G/A note is an open string"),
    ("1007", 6, 14, 6, "C#3 G3 A3 G3 A3 G3 A3 G3 twice: the four G3 are pc G off the open octave"),
    ("1007", 21, 8, 6, "C2 A2 D3 E3 F#3 D3 E3 F#3 twice: A2 is pc A two octaves under the open A3"),
    ("1007", 31, 10, 7, "bars 31-36 are the A3 bariolage; the first hand pass read 9/8 and disagreed, the "
                        "re-read settles it: A2, G3 and G3 are the three open-class notes off their octave"),
    ("1007", 33, 12, 11, "33:3 slot 3 is a unison A3 double stop, counted once; G3 at 33:3 slot 0 is off"),
    ("1007", 36, 13, 10, "two unison A3 double stops in 36:1, counted once each; three G3 are off"),
    ("1007", 39, 8, 2, "G4 B3 D3 B3 G4 B3 G4 B3 twice: the apex G4 is pc G AWAY from the open G2"),
    ("1007", 42, 2, 1, "the final chord G2 B3 G4: G2 open, G4 not"),
    ("1008", 1, 3, 3, "D3 F3 A3 F3 E3 D3: D3 D3 A3 all open"),
    ("1008", 4, 5, 2, "F3 G3 A3 F3 D3 C3 A#2 A2: A3 and D3 open, G3 C3 A2 not"),
    ("1008", 24, 8, 3, "A2 B2 C3 E3 A3 B3 C4 A3 E3 C3 A2 G2: A3 A3 G2 open"),
    ("1008", 43, 6, 5, "C#4 B3 A3 B3 C#4 A3 D4 A3 E4 A3 F4 A3: five A3 open, D4 not"),
    ("1008", 63, 3, 0, "the final chord D2 A2 F3 D4: not one of its C/D/G/A notes is an open string"),
    ("1009", 1, 7, 4, "C4 B3 A3 / G3 F3 E3 D3 / C3 G2 E2 G2: A3 D3 G2 G2 open, C4 G3 C3 not"),
    ("1009", 45, 3, 3, "G2 B3 F4 B3 three times: the re-struck bass is the open G2"),
    ("1009", 47, 10, 5, "over the same G2 pedal: three G2 and two A3 open, the C4 and D4 not"),
    ("1009", 53, 8, 6, "three G2 and three A3 open; the two G3 are pc G off the open octave"),
    ("1009", 71, 6, 3, "E3 C2 D2 E2 / F2 G2 A2 B2 / C3 D3 E3 F3: C2 G2 D3 open, D2 A2 C3 not"),
)

# M-H, per TILE: (work, 'bar:beat' tile start, family, largest absolute INTERIOR step, bass slot,
#  bass-to-next interval, span over all pitches, remark).
_HAND_TILES: tuple[tuple[str, str, str, int, int, int, int, str], ...] = (
    ("1007", "1:1", "leaping", 9, 0, 7, 16, "G2 D3 B3 A3 B3 D3 B3 D3: the bass is slot 0 and the line leaps a fifth off it"),
    ("1007", "6:1", "stepwise", 6, 0, 6, 8, "C#3 G3 A3 G3 A3 G3 A3 G3: a tritone off the bass, then an oscillation"),
    ("1007", "31:3", "leaping", 5, 0, 5, 5, "E3 A3 F#3 A3 G3 A3 E3 A3: the bariolage span is a fourth"),
    ("1007", "33:3", "mixed", 7, 6, 7, 9, "G3 A3 A3 A3 B3 A3 D3 A3: the lowest note is the D3 at slot 6"),
    ("1007", "36:1", "leaping", 3, 6, 3, 3, "A3 A3 G3 A3 A3 A3 F#3 A3: a three-semitone tile, the narrowest kind"),
    ("1007", "38:3", "leaping", 16, 1, 14, 16, "D#4 D3 E4 D3 F4 D3 F#4 D3: the chromatic climb alternating with the D3 pedal"),
    ("1007", "39:1", "leaping", 9, 2, 9, 17, "G4 B3 D3 B3 G4 B3 G4 B3: the apex bar, the cadential 6-4 over D3"),
    ("1008", "1:1", "leaping", 4, 0, 3, 7, "D3 F3 A3 F3 E3 D3: BWV 1008 has no figure unit, so its tile is the bar"),
    ("1008", "4:1", "stepwise", 4, 10, 1, 12, "F3 G3 A3 F3 D3 C3 A#2 A2: the bass is the LAST note, so its next is the seam"),
    ("1008", "22:1", "stepwise", 9, 0, 9, 9, "C3 A3 G3 F3 C#3 G3 F3 E3 D3 F3 E3 D3: a minor sixth off the bass"),
    ("1008", "43:1", "leaping", 8, 2, 2, 8, "C#4 B3 A3 B3 C#4 A3 D4 A3 E4 A3 F4 A3: the A3 pedal is INSIDE the tile, at slot 2"),
    ("1009", "45:1", "leaping", 16, 0, 16, 22, "G2 B3 F4 B3: sixteen semitones off the open G2"),
    ("1009", "48:2", "leaping", 16, 0, 16, 24, "G2 B3 G4 B3: the apex tile, two octaves of span"),
    ("1009", "53:3", "leaping", 9, 0, 9, 14, "G2 E3 A3 E3: the chain's last leg, the smallest leap off the G2"),
    ("1009", "71:1", "stepwise", 16, 1, 2, 16, "E3 C2 D2 E2: the line DROPS sixteen semitones to the bass, then walks up"),
    ("1009", "78:1", "stepwise", 20, 0, 20, 20, "E2 C4 B3 A3: the largest step of the family, off the bass at slot 0"),
    ("1009", "82:2", "leaping", 8, 1, 8, 10, "C4 E3 C4 D4: over the closing C2 tonic pedal, the bass is the inner E3"),
    ("1009", "85:2", "stepwise", 1, 0, 1, 10, "D3+B3 E3+C4 twice: double stops, so the SPAN is ten and the melodic step one"),
)


# ----------------------------------------------------------------------------------------------
# Inputs
# ----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Step:
    """One melodic interval of the merged line, tagged with the slot and tile it LEAVES."""
    bar: int
    where: str
    slot: int | str
    beat_slot: int | str
    interval: int
    family: str
    position: str


@dataclass(frozen=True)
class TileRow:
    """One figure tile: its family, its slots, its span and where its lowest note leads."""
    where: str
    bar: int
    family: str
    engine: str
    events: int
    lowest: int
    highest: int
    melodic_lowest: int
    melodic_highest: int
    bass_slot: int | str
    bass_to_next: int | None
    bass_to_next_position: str | None


@dataclass(frozen=True)
class Prelude:
    """One prelude: the two surfaces, the tiles, the steps and the pedal pitches."""
    number: str
    label: str
    movement: int
    part: STR.Part
    section: FIG.Section
    unit: Fraction | None
    coverage: float
    tile_len: Fraction
    tiles: tuple[FIG.Tile, ...]
    rows: tuple[TileRow, ...]
    steps: tuple[Step, ...]
    window_rows: tuple[TileRow, ...]
    tones: tuple[STR.Tone, ...]
    roles: dict[int, str]
    counts: dict[str, int]


def _load_yaml(name: str) -> dict:
    path = _INPUTS[name]
    assert path.is_file(), f"{path} is missing: run tools/mine_cello_prelude_{name}.py first"
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(doc, dict) and "meta" in doc, f"{path}: not a cello-prelude measurement (no meta block)"
    return doc


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _check_inputs(docs: dict[str, dict], stamp: dict, ids: dict[str, int]) -> None:
    """Every input measured on THIS corpus generation, and naming THESE movements."""
    for name, doc in sorted(docs.items()):
        key = _STAMP_KEY[name]
        assert doc["meta"][key] == stamp, (
            f"{_INPUTS[name]} was measured on another corpus generation ({doc['meta'][key]}) than this DB "
            f"({stamp}); re-run its tool on this DB first")
        theirs = doc["meta"]["movement_ids"]
        for number, movement in sorted(ids.items()):
            assert theirs.get(number) == movement, (
                f"{_INPUTS[name]}: BWV {number} is movement {theirs.get(number)} there, {movement} here")


def _open_strings() -> tuple[int, ...]:
    """The cello's four open strings, from the register tool's own table: C2 G2 D3 A3."""
    return REG._CELLO


def _open_of_pc() -> dict[int, int]:
    """Pitch class -> the MIDI pitch of the open string sounding it."""
    return {midi % _OCTAVE: midi for midi in _open_strings()}  # lawcheck: L028 pitch-class fold of a MIDI number


def _pedal_pitches(register: dict, number: str) -> tuple[tuple[int, int, int], ...]:
    """(midi, first bar, last bar) of every register.yaml PEDAL region and downbeat bass pedal."""
    found = [p for p in register["preludes"] if p["catalog_number"] == number]
    assert len(found) == 1, f"register.yaml names {len(found)} preludes for BWV {number}, expected one"
    parts = found[0]["parts"]
    assert len(parts) == 1, f"register.yaml gives BWV {number} {len(parts)} parts, expected one metre segment"
    block = parts[0]["pedals"]
    out = [(int(r["midi"]), int(r["start"]["bar"]), int(r["end"]["bar"]))
           for r in block["regions"] if r["kind"] == _PEDAL_KIND]
    out += [(int(r["midi"]), int(r["bars"][0]), int(r["bars"][1])) for r in block["downbeat_bass_pedals"]]
    return tuple(sorted(set(out)))


def _window_index(section: FIG.Section, length: Fraction, onset: Fraction) -> int:
    """Which figure window an onset falls in, counted from the section's first bar line."""
    index = (onset - section.start) / length  # lawcheck: L028 time over time, a coordinate conversion to window units
    return int(index)


def _roles(section: FIG.Section, length: Fraction, tones: tuple[STR.Tone, ...],
           pedals: tuple[tuple[int, int, int], ...]) -> dict[int, str]:
    """Each tone's role in its FIGURE WINDOW: pedal, else bass, else top, else inner."""
    windows: dict[int, list[int]] = {}
    for tone in tones:
        windows.setdefault(_window_index(section, length, tone.onset), []).append(tone.midi)
    out: dict[int, str] = {}
    for i, tone in enumerate(tones):
        pitches = windows[_window_index(section, length, tone.onset)]
        pedal = any(midi == tone.midi and lo <= tone.bar <= hi for midi, lo, hi in pedals)
        out[i] = ("pedal" if pedal else "bass" if tone.midi == min(pitches)
                  else "top" if tone.midi == max(pitches) else "inner")
    return out


def _roles_without_pedal(section: FIG.Section, length: Fraction, tones: tuple[STR.Tone, ...]) -> dict[int, str]:
    """The same roles with the pedal override off, so the override's reach is on the page."""
    return _roles(section, length, tones, ())


def _slot(tile: FIG.Tile, onset: Fraction, currency: Fraction) -> int | str:
    """Position in the tile in currency units; a note off the currency grid keeps its fraction."""
    return STR._slot_out((onset - tile.start) / currency)  # lawcheck: L028 time over time, a conversion to currency units


def _beat_slot(section: FIG.Section, onset: Fraction, currency: Fraction) -> int | str:
    """Position inside the notated quarter beat, the one slot index that pools across the three metres."""
    into = (onset - section.start) / currency  # lawcheck: L028 time over time, a conversion to currency units
    per_beat = _QUARTER / currency  # lawcheck: L028 time over time, a conversion to currency units
    assert per_beat.denominator == 1, f"the quarter beat is not whole currency units ({per_beat})"
    return STR._slot_out(into - int(into / per_beat) * per_beat)  # lawcheck: L028 currency units modulo currency units, one unit throughout


def _non_empty(tiles: tuple[FIG.Tile, ...]) -> tuple[int, ...]:
    """The indices of the tiles holding at least one onset (BWV 1009's chord bars leave some empty)."""
    return tuple(i for i, t in enumerate(tiles) if t.events)


def _family(tile: FIG.Tile) -> str:
    """The figures tool's COARSE family of a tile: arpeggio and alternation are one leaping family."""
    return FIG._FAMILY_OF[tile.engine]


def tile_row(section: FIG.Section, tiles: tuple[FIG.Tile, ...], index: int, currency: Fraction) -> TileRow:
    """One tile's family, compass, bass slot and the step that leaves its bass."""
    tile = tiles[index]
    tops = [e.top for e in tile.events]
    pitches = [p for e in tile.events for p in e.pitches]
    at = tops.index(min(tops))
    following = [j for j in _non_empty(tiles) if j > index]
    nxt = (tile.events[at + 1].top, "inside") if at + 1 < len(tops) else (
        (tiles[following[0]].events[0].top, "seam") if following else (None, None))
    return TileRow(where=FIG.position(section, tile.start), bar=tile.bar, family=_family(tile),
                   engine=tile.engine, events=len(tile.events), lowest=min(pitches), highest=max(pitches),
                   melodic_lowest=min(tops), melodic_highest=max(tops),
                   bass_slot=_slot(tile, tile.events[at].onset, currency),
                   bass_to_next=None if nxt[0] is None else nxt[0] - min(tops),
                   bass_to_next_position=nxt[1])


def steps_of(section: FIG.Section, tiles: tuple[FIG.Tile, ...], currency: Fraction) -> tuple[Step, ...]:
    """Every melodic interval, tagged with the slot, tile and family it LEAVES (inside or at a seam)."""
    out: list[Step] = []
    order = _non_empty(tiles)
    for place, index in enumerate(order):
        tile = tiles[index]
        where = FIG.position(section, tile.start)
        for k, interval in enumerate(tile.intervals):
            event = tile.events[k]
            out.append(Step(bar=event.bar, where=where, slot=_slot(tile, event.onset, currency),
                            beat_slot=_beat_slot(section, event.onset, currency), interval=interval,
                            family=_family(tile), position="inside"))
        if place + 1 < len(order):
            last, first = tile.events[-1], tiles[order[place + 1]].events[0]
            out.append(Step(bar=last.bar, where=where, slot=_slot(tile, last.onset, currency),
                            beat_slot=_beat_slot(section, last.onset, currency),
                            interval=first.top - last.top, family=_family(tile), position="seam"))
    return tuple(out)


def build(conn: sqlite3.Connection, number: str, movement: int, docs: dict[str, dict],
          harmony: dict) -> Prelude:
    """One prelude: both surfaces, the tiles, the steps, the roles and the pedal pitches."""
    raw, grid, counts = STR._tones(conn, movement)
    parts = STR._parts(conn, number, movement, harmony["parts"], raw, grid)
    assert len(parts) == 1, f"BWV {number}: {len(parts)} metre segments, expected one"
    part, _block = parts[0]
    _grid, sections = FIG.load_sections(conn, movement)
    assert len(sections) == 1, f"BWV {number}: the figures tool sees {len(sections)} metre segments"
    section = sections[0]
    unit, coverage = FIG.section_unit(FIG.bar_units(section), section)
    tile_len = FIG.tile_length(section, unit)
    tiles = FIG.make_tiles(section, tile_len)
    window_len = part.figure_len
    assert window_len is not None, f"BWV {number}: {part.metre} names no figure window"
    windows = FIG.make_tiles(section, window_len)
    tones = tuple(raw)
    return Prelude(number=number, label=f"BWV {number}", movement=movement, part=part, section=section,
                   unit=unit, coverage=round(coverage, _ROUND), tile_len=tile_len, tiles=tiles,
                   rows=tuple(tile_row(section, tiles, i, part.currency) for i in _non_empty(tiles)),
                   steps=steps_of(section, tiles, part.currency),
                   window_rows=tuple(tile_row(section, windows, i, part.currency) for i in _non_empty(windows)),
                   tones=tones,
                   roles=_roles(section, window_len, tones, _pedal_pitches(docs["register"], number)),
                   counts=counts)


# ----------------------------------------------------------------------------------------------
# Primitives
# ----------------------------------------------------------------------------------------------

def _share(part: int, whole: int) -> float | None:
    return round(part / whole, _ROUND) if whole else None


def _quantiles(values: list[int]) -> dict[str, object]:
    """Count, mean and the nearest-rank quantiles of a sample; an empty sample reports None."""
    ordered = sorted(values)
    out: dict[str, object] = {"n": len(ordered)}
    if not ordered:
        return out | {"min": None, "max": None, "mean": None} | {f"p{int(q * 100)}": None for q in _QUANTILES}
    out["min"] = ordered[0]
    for q in _QUANTILES:
        rank = int(q * len(ordered))  # lawcheck: L028 a quantile's nearest rank in a sample, not a musical quantity
        out[f"p{int(q * 100)}"] = ordered[min(rank, len(ordered) - 1)]
    return out | {"max": ordered[-1], "mean": round(sum(ordered) / len(ordered), _ROUND)}


def _spread(values: list[int]) -> dict[str, object]:
    """A sample of intervals: its quantiles signed and absolute, and the shares beyond a fifth / octave."""
    sizes = [abs(v) for v in values]
    return {"signed": _quantiles(values), "absolute": _quantiles(sizes),
            "beyond_a_fifth": sum(1 for s in sizes if s > _FIFTH),
            "beyond_a_fifth_share": _share(sum(1 for s in sizes if s > _FIFTH), len(sizes)),
            "beyond_an_octave": sum(1 for s in sizes if s > _OCTAVE),
            "beyond_an_octave_share": _share(sum(1 for s in sizes if s > _OCTAVE), len(sizes)),
            "up": sum(1 for v in values if v > 0), "down": sum(1 for v in values if v < 0),
            "repeat": sum(1 for v in values if v == 0)}


def _slot_key(slot: int | str) -> tuple[int, str]:
    """Sort order for a slot histogram: integer slots first in order, off-grid fractions after."""
    return (0, f"{slot:04d}") if isinstance(slot, int) else (1, str(slot))


def _by_slot(rows: list[tuple[int | str, int]]) -> dict[str, dict[str, object]]:
    """A slot -> interval sample, in slot order, off-grid slots last."""
    grouped: dict[int | str, list[int]] = {}
    for slot, value in rows:
        grouped.setdefault(slot, []).append(value)
    return {str(slot): _spread(grouped[slot]) for slot in sorted(grouped, key=_slot_key)}


def _available(pc: int, lo: int, hi: int) -> tuple[int, ...]:
    """Every MIDI pitch of a pitch class inside a band, lowest first."""
    return tuple(m for m in range(lo, hi + 1) if m % _OCTAVE == pc)  # lawcheck: L028 pitch-class fold of a MIDI number


def _bands(p: Prelude) -> dict[str, dict[int, tuple[int, int]]]:
    """The three register bands, per bar: the piece's compass, the bar's neighbourhood, the bar itself."""
    per_bar: dict[int, list[int]] = {}
    for tone in p.tones:
        per_bar.setdefault(tone.bar, []).append(tone.midi)
    bars = sorted(per_bar)
    compass = (min(t.midi for t in p.tones), max(t.midi for t in p.tones))
    near: dict[int, tuple[int, int]] = {}
    for bar in bars:
        window = [m for b in bars if abs(b - bar) <= _NEIGHBOURHOOD_BARS for m in per_bar[b]]
        near[bar] = (min(window), max(window))
    return {"piece": {bar: compass for bar in bars},
            "neighbourhood": near,
            "bar": {bar: (min(per_bar[bar]), max(per_bar[bar])) for bar in bars}}


# ----------------------------------------------------------------------------------------------
# M-G. Open-string octave choice
# ----------------------------------------------------------------------------------------------

def stat_open_counts(p: Prelude) -> dict[str, object]:
    """How many notes carry an open-string pitch class, and how many of those sound at its octave."""
    opens = _open_of_pc()
    chosen = [t for t in p.tones if t.midi % _OCTAVE in opens]  # lawcheck: L028 pitch-class fold of a MIDI number
    at = [t for t in chosen if t.midi in _open_strings()]
    return {"notes": len(p.tones), "open_pitch_class_notes": len(chosen),
            "open_pitch_class_share": _share(len(chosen), len(p.tones)),
            "at_open_octave": len(at), "at_open_octave_share_of_class": _share(len(at), len(chosen)),
            "at_open_octave_share_of_notes": _share(len(at), len(p.tones))}


def stat_open_by_pitch_class(p: Prelude) -> dict[str, dict[str, object]]:
    """Per open-string pitch class: its notes, the ones at the open octave, and its octave histogram."""
    out: dict[str, dict[str, object]] = {}
    for pc, open_midi in sorted(_open_of_pc().items()):
        notes = [t for t in p.tones if t.midi % _OCTAVE == pc]  # lawcheck: L028 pitch-class fold of a MIDI number
        histogram = Counter(t.midi for t in notes)
        out[pitch_name(open_midi)] = {
            "open_string": pitch_name(open_midi), "notes": len(notes),
            "at_open_octave": sum(1 for t in notes if t.midi == open_midi),
            "share": _share(sum(1 for t in notes if t.midi == open_midi), len(notes)),
            "octave_histogram": {pitch_name(m): histogram[m] for m in sorted(histogram)}}
    return out


def stat_open_baseline(p: Prelude, band: str) -> dict[str, object]:
    """Observed against EXPECTED open-octave notes when the octave is drawn uniformly from a band."""
    bands = _bands(p)[band]
    opens = _open_of_pc()
    observed, expected, forced, forced_open, free, free_open = 0, 0.0, 0, 0, 0, 0
    for tone in p.tones:
        pc = tone.midi % _OCTAVE  # lawcheck: L028 pitch-class fold of a MIDI number
        if pc not in opens:
            continue
        lo, hi = bands[tone.bar]
        choices = _available(pc, min(lo, tone.midi), max(hi, tone.midi))
        hit = 1 if tone.midi == opens[pc] else 0
        observed += hit
        expected += (1 / len(choices)) if opens[pc] in choices else 0.0
        forced, forced_open = (forced + 1, forced_open + hit) if len(choices) == 1 else (forced, forced_open)
        free, free_open = (free, free_open) if len(choices) == 1 else (free + 1, free_open + hit)
    return {"band": band, "open_pitch_class_notes": forced + free, "observed_at_open_octave": observed,
            "expected_at_open_octave": round(expected, _ROUND),
            "ratio_observed_over_expected": round(observed / expected, _ROUND) if expected else None,
            "forced_single_octave": forced, "forced_at_open_octave": forced_open,
            "free_choice": free, "free_at_open_octave": free_open,
            "free_share": _share(free_open, free)}


def stat_open_baselines(p: Prelude) -> dict[str, dict[str, object]]:
    """The observed / expected comparison in all three bands, widest first."""
    return {band: stat_open_baseline(p, band) for band in _BANDS}


def stat_open_by_role(p: Prelude, roles: dict[int, str], names: tuple[str, ...]) -> dict[str, dict[str, object]]:
    """Per role in the figure window: open-pitch-class notes and the share at the open octave."""
    opens = _open_of_pc()
    out: dict[str, dict[str, object]] = {}
    for role in names:
        notes = [t for i, t in enumerate(p.tones) if roles[i] == role]
        chosen = [t for t in notes if t.midi % _OCTAVE in opens]  # lawcheck: L028 pitch-class fold of a MIDI number
        at = [t for t in chosen if t.midi in _open_strings()]
        out[role] = {"notes": len(notes), "open_pitch_class_notes": len(chosen), "at_open_octave": len(at),
                     "share_of_class": _share(len(at), len(chosen)),
                     "median_pitch": pitch_name(sorted(t.midi for t in notes)[len(notes) // 2]) if notes else None}
    return out


def stat_open_by_pitch_class_and_role(p: Prelude) -> dict[str, dict[str, object]]:
    """Per open string, the notes of its class split by role -- the test of whether a high share is a PEDAL.

    BWV 1009's G2 is the case: if almost every G sounding at G2 is a pedal or a window bass, the pitch
    class's open-octave share measures the pedal device, not an octave preference.
    """
    out: dict[str, dict[str, object]] = {}
    for pc, open_midi in sorted(_open_of_pc().items()):
        notes = [(i, t) for i, t in enumerate(p.tones) if t.midi % _OCTAVE == pc]  # lawcheck: L028 pitch-class fold of a MIDI number
        at = [(i, t) for i, t in notes if t.midi == open_midi]
        out[pitch_name(open_midi)] = {
            "notes": len(notes), "at_open_octave": len(at),
            "at_open_octave_by_role": {role: sum(1 for i, _t in at if p.roles[i] == role) for role in _ROLES},
            "class_by_role": {role: sum(1 for i, _t in notes if p.roles[i] == role) for role in _ROLES}}
    return out


def stat_neighbour_control(p: Prelude) -> dict[str, dict[str, object]]:
    """The control: does a SEMITONE NEIGHBOUR concentrate on the same octave as hard as the open string?"""
    out: dict[str, dict[str, object]] = {}
    for pc, open_midi in sorted(_open_of_pc().items()):
        for offset in (0,) + _SEMITONE_NEIGHBOURS:
            target = open_midi + offset
            notes = [t for t in p.tones if t.midi % _OCTAVE == target % _OCTAVE]  # lawcheck: L028 pitch-class fold of a MIDI number
            hits = sum(1 for t in notes if t.midi == target)
            out[pitch_name(target)] = {"is_open_string": offset == 0, "neighbour_of": pitch_name(open_midi),
                                       "notes": len(notes), "at_that_octave": hits,
                                       "share": _share(hits, len(notes))}
    return out


# ----------------------------------------------------------------------------------------------
# M-H. Leap and span per figure slot and family
# ----------------------------------------------------------------------------------------------

def stat_steps_by_family(p: Prelude) -> dict[str, dict[str, object]]:
    """Every melodic interval grouped by the FAMILY of the tile it leaves, plus the largest and its bar."""
    out: dict[str, dict[str, object]] = {}
    for fam in _FAMILIES:
        steps = [s for s in p.steps if s.family == fam]
        if not steps:
            continue
        widest = max(steps, key=lambda s: (abs(s.interval), s.bar))
        out[fam] = _spread([s.interval for s in steps]) | {
            "largest_absolute": abs(widest.interval), "largest_at": f"{widest.where} slot {widest.slot}",
            "largest_signed": widest.interval}
    return out


def stat_steps_by_position(p: Prelude) -> dict[str, dict[str, object]]:
    """Inside a tile against at the seam -- the tile's own interval list excludes the seam."""
    return {pos: _spread([s.interval for s in p.steps if s.position == pos]) for pos in _POSITIONS}


def stat_steps_by_family_and_position(p: Prelude) -> dict[str, dict[str, object]]:
    """The two splits crossed: a seam of a leaping tile is not a seam of a scale."""
    out: dict[str, dict[str, object]] = {}
    for fam in _FAMILIES:
        for pos in _POSITIONS:
            steps = [s.interval for s in p.steps if s.family == fam and s.position == pos]
            if steps:
                out[f"{fam}/{pos}"] = _spread(steps)
    return out


def stat_steps_by_slot(p: Prelude) -> dict[str, dict[str, object]]:
    """The slot the step LEAVES -> its interval sample, inside-tile steps only (a seam leaves the last slot)."""
    return _by_slot([(s.slot, s.interval) for s in p.steps if s.position == "inside"])


def stat_steps_by_slot_and_family(p: Prelude) -> dict[str, dict[str, dict[str, object]]]:
    """The slot table split by family: what a generator draws from at slot 0 of a leaping tile."""
    return {fam: _by_slot([(s.slot, s.interval) for s in p.steps
                           if s.position == "inside" and s.family == fam])
            for fam in _FAMILIES if any(s.family == fam and s.position == "inside" for s in p.steps)}


def stat_steps_by_beat_slot(p: Prelude) -> dict[str, dict[str, object]]:
    """The slot inside the quarter beat -- four sixteenths in all three preludes, so this pools."""
    return _by_slot([(s.beat_slot, s.interval) for s in p.steps if s.position == "inside"])


def stat_tile_spans(p: Prelude, rows: tuple[TileRow, ...]) -> dict[str, dict[str, object]]:
    """Per family: the tile's highest pitch minus its lowest, over all pitches and over top notes."""
    out: dict[str, dict[str, object]] = {}
    for fam in _FAMILIES:
        chosen = [r for r in rows if r.family == fam]
        if not chosen:
            continue
        spans = [r.highest - r.lowest for r in chosen]
        widest = max(chosen, key=lambda r: (r.highest - r.lowest, r.bar))
        out[fam] = {"tiles": len(chosen), "all_pitches": _spread(spans),
                    "melodic_top_notes": _spread([r.melodic_highest - r.melodic_lowest for r in chosen]),
                    "largest": widest.highest - widest.lowest, "largest_at": widest.where}
    return out


def stat_bass_to_next(rows: tuple[TileRow, ...]) -> dict[str, object]:
    """How far the line jumps off its lowest note: the interval from the bass slot to the next note.

    THE DIRECTION IS PARTLY DEFINITIONAL and must not be read as a finding: when the lowest note lies
    INSIDE the tile its successor cannot be lower, or it would be the lowest note itself, so every
    `inside` row is >= 0 by construction. Only the `seam` rows carry a free direction. What the numbers
    DO say is the SIZE of that first move away from the tile's floor, and how it differs by family.
    """
    steps = [r.bass_to_next for r in rows if r.bass_to_next is not None]
    slots = Counter(r.bass_slot for r in rows)
    return {"tiles": len(rows), "measured": len(steps), "spread": _spread(steps),
            "bass_slot_histogram": {str(s): slots[s] for s in sorted(slots, key=_slot_key)},
            "bass_on_slot_0": slots[0], "bass_on_slot_0_share": _share(slots[0], len(rows)),
            "by_position": {pos: _spread([r.bass_to_next for r in rows
                                          if r.bass_to_next_position == pos and r.bass_to_next is not None])
                            for pos in _POSITIONS},
            "by_family": {fam: _spread([r.bass_to_next for r in rows
                                        if r.family == fam and r.bass_to_next is not None])
                          for fam in _FAMILIES if any(r.family == fam for r in rows)}}


def stat_family_shares(p: Prelude, rows: tuple[TileRow, ...]) -> dict[str, object]:
    """The tile census: how many tiles each family holds, and how many onsets they carry."""
    tiles = Counter(r.family for r in rows)
    events = Counter()
    for r in rows:
        events[r.family] += r.events
    return {"tiles": len(rows), "empty_tiles": len(p.tiles) - len(rows),
            "by_family": {fam: {"tiles": tiles[fam], "share": _share(tiles[fam], len(rows)),
                                "onsets": events[fam]} for fam in _FAMILIES if tiles[fam]}}


# ----------------------------------------------------------------------------------------------
# Validation
# ----------------------------------------------------------------------------------------------

def _bar_notes(p: Prelude, bar: int) -> str:
    """The bar's notes as the hand read them (the strands population: a unison double stop is one note)."""
    return " ".join(pitch_name(t.midi) for t in p.tones if t.bar == bar)


def _tile_notes(p: Prelude, where: str) -> str:
    """One tile's onsets as slot:pitches, every pitch of a double stop kept (the figures population)."""
    tile = next(t for t in p.tiles if FIG.position(p.section, t.start) == where)
    return " ".join(f"{_slot(tile, e.onset, p.part.currency)}:{'+'.join(pitch_name(x) for x in e.pitches)}"
                    for e in tile.events)


def validate_figures_agreement(figures: dict, preludes: dict[str, Prelude]) -> dict[str, dict]:
    """The unit and tile count this tool recomputes are the ones figures.yaml published."""
    out: dict[str, dict] = {}
    for number, p in sorted(preludes.items()):
        row = next(r for r in figures["summary"] if r["work"] == p.label)
        published = None if row["unit_bars"] is None else Fraction(str(row["unit_bars"]))
        mine = None if p.unit is None else p.unit / p.section.bar_len  # lawcheck: L028 time over time, a conversion to bar units
        assert published == mine, f"{p.label}: figures.yaml unit {published} bars, this tool {mine}"
        assert int(row["tiles"]) == len(p.tiles), (
            f"{p.label}: figures.yaml published {row['tiles']} tiles, this tool built {len(p.tiles)}")
        out[p.label] = {"unit_bars": None if mine is None else str(mine), "tiles": len(p.tiles),
                        "published_tiles": int(row["tiles"]), "coverage": p.coverage, "agree": True}
    return out


def validate_hand_open(preludes: dict[str, Prelude]) -> dict[str, object]:
    """`_HAND_OPEN` scored bar by bar against the measurement, with the bar's notes printed."""
    rows: list[dict] = []
    opens = _open_of_pc()
    for number, bar, klass, at_open, remark in _HAND_OPEN:
        p = preludes[number]
        notes = [t for t in p.tones if t.bar == bar]
        measured_class = [t for t in notes if t.midi % _OCTAVE in opens]  # lawcheck: L028 pitch-class fold of a MIDI number
        measured_open = [t for t in measured_class if t.midi in _open_strings()]
        rows.append({"work": p.label, "bar": bar,
                     "hand": {"open_pitch_class_notes": klass, "at_open_octave": at_open},
                     "measured": {"open_pitch_class_notes": len(measured_class),
                                  "at_open_octave": len(measured_open)},
                     "agree": klass == len(measured_class) and at_open == len(measured_open),
                     "notes": _bar_notes(p, bar), "remark": remark})
    return {"bars_read": len(rows), "agree": sum(1 for r in rows if r["agree"]),
            "preludes": sorted({r["work"] for r in rows}), "rows": rows}


def validate_hand_tiles(preludes: dict[str, Prelude]) -> dict[str, object]:
    """`_HAND_TILES` scored tile by tile against the measurement, with the tile's notes printed."""
    rows: list[dict] = []
    for number, where, fam, widest, bass_slot, to_next, span, remark in _HAND_TILES:
        p = preludes[number]
        row = next(r for r in p.rows if r.where == where)
        tile = next(t for t in p.tiles if FIG.position(p.section, t.start) == where)
        inside = max((abs(i) for i in tile.intervals), default=0)
        hand = {"family": fam, "largest_interior_step": widest, "bass_slot": bass_slot,
                "bass_to_next": to_next, "span_all_pitches": span}
        measured = {"family": row.family, "largest_interior_step": inside, "bass_slot": row.bass_slot,
                    "bass_to_next": row.bass_to_next, "span_all_pitches": row.highest - row.lowest}
        rows.append({"work": p.label, "where": where, "hand": hand, "measured": measured,
                     "agree": hand == measured, "engine_class": row.engine,
                     "notes": _tile_notes(p, where), "remark": remark})
    return {"tiles_read": len(rows), "agree": sum(1 for r in rows if r["agree"]),
            "preludes": sorted({r["work"] for r in rows}), "rows": rows}


# ----------------------------------------------------------------------------------------------
# Report
# ----------------------------------------------------------------------------------------------

def measure(p: Prelude) -> dict:
    """Every statistic for one prelude: M-G first, then M-H."""
    return {
        "movement": p.movement, "bars": [p.section.bar_lo, p.section.bar_hi], "metre": p.part.metre,
        "home_key": f"{p.part.home[0]} {p.part.home[1]}",
        "currency_whole_notes": str(p.part.currency),
        "figure_window_whole_notes": str(p.part.figure_len),
        "tile_whole_notes": str(p.tile_len), "tile_unit_bar_coverage": p.coverage,
        "surface": p.counts | {"compass": [pitch_name(min(t.midi for t in p.tones)),
                                           pitch_name(max(t.midi for t in p.tones))]},
        "open_strings": {
            "counts": stat_open_counts(p),
            "by_pitch_class": stat_open_by_pitch_class(p),
            "baselines": stat_open_baselines(p),
            "by_role": stat_open_by_role(p, p.roles, _ROLES),
            "by_role_without_the_pedal_override": stat_open_by_role(
                p, _roles_without_pedal(p.section, p.part.figure_len, p.tones), _ROLES_NO_PEDAL),
            "by_pitch_class_and_role": stat_open_by_pitch_class_and_role(p),
            "semitone_neighbour_control": stat_neighbour_control(p)},
        "figures": {
            "census": stat_family_shares(p, p.rows),
            "steps_by_family": stat_steps_by_family(p),
            "steps_by_position": stat_steps_by_position(p),
            "steps_by_family_and_position": stat_steps_by_family_and_position(p),
            "steps_by_slot": stat_steps_by_slot(p),
            "steps_by_slot_and_family": stat_steps_by_slot_and_family(p),
            "steps_by_beat_slot": stat_steps_by_beat_slot(p),
            "tile_span_by_family": stat_tile_spans(p, p.rows),
            "bass_to_next_over_the_tile": stat_bass_to_next(p.rows),
            "bass_to_next_over_the_figure_window": stat_bass_to_next(p.window_rows)},
        "tiles": [{"where": r.where, "bar": r.bar, "family": r.family, "engine": r.engine,
                   "onsets": r.events, "lowest": pitch_name(r.lowest), "highest": pitch_name(r.highest),
                   "span": r.highest - r.lowest, "bass_slot": r.bass_slot,
                   "bass_to_next": r.bass_to_next, "bass_to_next_position": r.bass_to_next_position}
                  for r in p.rows]}


def family_open(preludes: dict[str, Prelude]) -> dict[str, object]:
    """M-G pooled over the three preludes: n = 3 pieces, so every count is printed beside its share."""
    opens = _open_of_pc()
    tones = [t for p in sorted(preludes) for t in preludes[p].tones]
    chosen = [t for t in tones if t.midi % _OCTAVE in opens]  # lawcheck: L028 pitch-class fold of a MIDI number
    at = [t for t in chosen if t.midi in _open_strings()]
    per_class = {}
    for pc, open_midi in sorted(opens.items()):
        notes = [t for t in chosen if t.midi % _OCTAVE == pc]  # lawcheck: L028 pitch-class fold of a MIDI number
        hits = sum(1 for t in notes if t.midi == open_midi)
        per_class[pitch_name(open_midi)] = {"notes": len(notes), "at_open_octave": hits,
                                            "share": _share(hits, len(notes))}
    bands = {band: {"observed": sum(stat_open_baseline(preludes[n], band)["observed_at_open_octave"]
                                    for n in sorted(preludes)),
                    "expected": round(sum(float(stat_open_baseline(preludes[n], band)["expected_at_open_octave"])
                                          for n in sorted(preludes)), _ROUND)} for band in _BANDS}
    return {"preludes": len(preludes), "notes": len(tones), "open_pitch_class_notes": len(chosen),
            "at_open_octave": len(at), "share_of_class": _share(len(at), len(chosen)),
            "share_of_notes": _share(len(at), len(tones)), "by_pitch_class": per_class,
            "baselines": {band: row | {"ratio": round(row["observed"] / row["expected"], _ROUND)
                                       if row["expected"] else None} for band, row in bands.items()}}


def family_figures(preludes: dict[str, Prelude]) -> dict[str, object]:
    """M-H pooled: the slot index does not pool across three tile lengths, the BEAT slot does."""
    steps = [s for n in sorted(preludes) for s in preludes[n].steps]
    rows = [r for n in sorted(preludes) for r in preludes[n].rows]
    return {"preludes": len(preludes), "tiles": len(rows), "steps": len(steps),
            "by_family": {fam: _spread([s.interval for s in steps if s.family == fam])
                          for fam in _FAMILIES if any(s.family == fam for s in steps)},
            "by_position": {pos: _spread([s.interval for s in steps if s.position == pos])
                            for pos in _POSITIONS},
            "by_beat_slot": _by_slot([(s.beat_slot, s.interval) for s in steps if s.position == "inside"]),
            "tile_span_by_family": {fam: _spread([r.highest - r.lowest for r in rows if r.family == fam])
                                    for fam in _FAMILIES if any(r.family == fam for r in rows)},
            "bass_to_next": _spread([r.bass_to_next for r in rows if r.bass_to_next is not None]),
            "bass_to_next_by_family": {
                fam: _spread([r.bass_to_next for r in rows if r.family == fam and r.bass_to_next is not None])
                for fam in _FAMILIES if any(r.family == fam for r in rows)}}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", type=Path, required=True, help="canonical.db (opened read-only)")
    ap.add_argument("--out", type=Path, default=_OUT, help="output YAML path")
    args = ap.parse_args(argv)
    assert args.db.is_file(), f"corpus DB not found: {args.db} (it lives in the main checkout's corpus/)"
    conn = open_ro(str(args.db))
    require_current_interpret(conn, str(args.db))
    stamp = to_json(stamp_of(conn, str(args.db)))
    ids = STR._select(conn, _FAMILY)
    docs = {name: _load_yaml(name) for name in sorted(_INPUTS)}
    _check_inputs(docs, stamp, ids)
    harmony = STR._harmony_doc(conn, args.db, ids)
    preludes = {number: build(conn, number, movement, docs, harmony)
                for number, movement in sorted(ids.items())}
    doc = {
        "meta": {"measure": "M-G the open-string octave choice, M-H leap and span per figure slot and family",
                 "tool": "tools/mine_cello_prelude_style.py",
                 "slice": {"catalog": "BWV", "catalog_numbers": list(_FAMILY), "ordinal": 1,
                           "preferred": True, "query": " ".join(STR._SELECT_SQL.split())},
                 "movement_ids": dict(sorted(ids.items())), "corpus": stamp,
                 "interpret_version": INTERPRET_VERSION,
                 "inputs": {name: {"path": f"data/mined/cello_preludes/{path.name}",
                                   "sha256": _sha256(path), "stamp": "asserted equal"}
                            for name, path in sorted(_INPUTS.items())},
                 "authority": "R2 models the idiom as STYLE: no string, position or stretch model is built "
                              "or consulted. No harmony is read, so the chord reader cannot reach these numbers.",
                 "parameters": {"open_strings": [pitch_name(m) for m in _open_strings()],
                                "neighbourhood_bars_each_way": _NEIGHBOURHOOD_BARS,
                                "beyond_a_fifth_semitones": _FIFTH,
                                "quantiles": [f"p{int(q * 100)}" for q in _QUANTILES],
                                "beat_whole_notes": str(_QUARTER)},
                 "notes": ["Bars are 1-based; a tile is named by the 'bar:beat' of its start.",
                           "M-G counts strands' tones (a unison double stop is one note, trills reduced);",
                           "M-H reads the figures tool's tiles, which keep both. The counts differ by a few notes.",
                           "A slot is (onset - tile start) / currency; an off-grid onset keeps its fraction.",
                           "Quantiles are nearest-rank on the sorted sample, so every value is a real interval.",
                           "bass_to_next: the DIRECTION of an `inside` row is definitional (a note after the "
                           "tile's lowest cannot be lower); read the SIZE, and the direction only at a seam.",
                           "n = 3 preludes: the bariolage, the apex climb and the pedal chain occur ONCE each."]},
        "validation": {"figures_agreement": validate_figures_agreement(docs["figures"], preludes),
                       "hand_open_string_bars": validate_hand_open(preludes),
                       "hand_tiles": validate_hand_tiles(preludes)},
        "family": {"open_strings": family_open(preludes), "figures": family_figures(preludes)},
        "preludes": {p.label: measure(p) for _number, p in sorted(preludes.items())},
    }
    conn.close()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(_HEADER + yaml.safe_dump(doc, sort_keys=False, default_flow_style=None,
                                                 width=_YAML_WIDTH, allow_unicode=False), encoding="utf-8")
    hand_open = doc["validation"]["hand_open_string_bars"]
    hand_tiles = doc["validation"]["hand_tiles"]
    print(f"hand bars {hand_open['agree']}/{hand_open['bars_read']}, "
          f"hand tiles {hand_tiles['agree']}/{hand_tiles['tiles_read']}")
    for label, block in doc["preludes"].items():
        counts = block["open_strings"]["counts"]
        bass = block["figures"]["bass_to_next_over_the_tile"]["spread"]["absolute"]
        print(f"{label}: open pc {counts['open_pitch_class_notes']} notes, "
              f"{counts['at_open_octave']} at the open octave "
              f"({counts['at_open_octave_share_of_class']}); bass-to-next median {bass['p50']}")
    print(f"wrote {args.out}")
    return 0


_HEADER: str = (
    "# THE CELLO IDIOM AS STYLE (operator ruling R2): M-G the open-string octave choice, M-H leap and\n"
    "# span per figure slot and family. Measured by tools/mine_cello_prelude_style.py over BWV 1007,\n"
    "# 1008 and 1009 (movement 1, preferred, by catalogue query). NO string, position or stretch model\n"
    "# is built or consulted, and NO harmony is read: these are pitch-and-time statistics only.\n"
    "# M-G counts strands' tones; M-H reads the figures tool's own tiles and coarse family map, and\n"
    "# `validation.figures_agreement` asserts the unit and tile count against figures.yaml.\n"
    "# Every share carries its count. n = 3 preludes: the bariolage (BWV 1007 bars 31-36), the apex\n"
    "# climb (1007 37-39) and the pedal chain (1009 45-56) each occur ONCE, so their numbers are\n"
    "# examples, not distributions.\n"
    "# Regenerate: .venv\\Scripts\\python.exe tools\\mine_cello_prelude_style.py --db <main>\\corpus\\canonical.db\n"
)

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
