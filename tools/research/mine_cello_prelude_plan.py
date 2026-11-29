# lawcheck: M008 measurement tool, one function per statistic
r"""Measure the PLAN LAYERS of Bach's solo-cello preludes (round 2, S3; doc gaps G5, G6, G9).

    .venv\Scripts\python.exe tools\research\mine_cello_prelude_plan.py --db D:\projects\serenda\corpus\canonical.db

Writes data/mined/cello_preludes/plan.yaml. A measurement, never a gate: exit code 0.

POPULATION. The PREFERRED movement 1 of BWV 1007, 1008, 1009 (the family, operator ruling R1) and BWV 1012 (the
fourth example of the arc SHAPE) for G5 and G6; those plus BWV 1010 as contrast for G9. Selected by catalogue
(tMovement -> tFile -> tWork), never by id. Each is one metre segment (asserted). Bars are 1-based; a position
`at` is (bar - 1) / bars.

REUSE (A007): nothing a round-1 YAML publishes is re-derived. Each YAML's corpus stamp and movement ids (and the
interpret version where it carries one) are asserted equal to this DB's.
  * strands.yaml `chord_window_series`: per chord window its LOWEST sounding pitch (the window's bass), the slot of
    that pitch's first strike, its highest pitch; the part's currency and figure window.
  * implied_harmony.yaml `grid`: each window's span (bar, beat_lo, beats), chord, degree_home, tKeyArea key.
  * register.yaml: per-bar lo / hi, the 4-bar windows, the apex and nadir, the extreme band (2 semitones).
  * arc.yaml: key regions, phases, graded cadences, half cadences, tonicisations, pedals, first departure.
  * figures.yaml: tiles_list (exact id, shape id, class, first pitch per tile) and melodic sequences.
NOTES (tNote under the movement's actuators, junk excluded, actuators MERGED, a second note of one pitch at one
tick dropped; asserted note-for-note equal to `load_movement`) are read only for what no YAML publishes: the
lowest pitch on a window's FIRST and LAST beat, the highest pitch per FIGURE window (strands.yaml's figure window:
half bar in 4/4 and 12/8, beat in 3/4), step chains into and out of the apex, and note contexts at pedal edges.
Where these overlap a YAML they are checked against it (`validation`).

G5 THE BASS AS A PLAN. Three series: register.yaml's per-BAR LOW (the plan level; roots from the bar's first and
last chord window), strands.yaml's chord-window LOWEST pitch (its first strike off slot 0 marks a run bottom rather
than a struck bass) and the window's FIRST-BEAT bass (lowest pitch struck on its first beat, the arc tool's cadential
bass; moves only, a sensitivity). A MOVE joins ADJACENT members only (one ends where the next starts).
  * moves: signed size classes; DIRECTION PERSISTENCE P(a nonzero move keeps the previous nonzero move's sign)
    against chance p_up^2 + p_down^2; STEP PERSISTENCE P(a same-direction step follows a step) against chance
    sum over directions of (steps that way / steps) x (steps that way / moves).
  * runs: DIRECTION runs (same-sign moves; a repeat neither extends nor breaks a run, a gap between windows breaks
    it) and STEP runs (same-sign moves of 1-2 semitones; a repeat, a leap or a reversal ends one). Length
    histograms in moves; runs of >= 3 moves listed with position and arc phase.
  * leaps (>= 3 semitones; whole-octave moves counted apart) and where they land: every move's ARRIVAL window is
    tagged with the arc events on it (a key region start after the first, a phase start after the first, a graded
    cadence arrival, a half cadence, a tonicisation arrival, a bass pedal's first bar, the bar after a bass pedal,
    a root change). Tag counts for leaps, octave moves, steps and repeats, beside all moves as the baseline.
  * pedal edges: every arc.yaml BASS pedal (block = >= 3 bars under changing harmony; tonic = degree I; dominant =
    V). ENTRY from the nearest window before its first bar (lowest, first-beat and last-beat bass; the gap is given
    when a silent span the grid omits lies between) to the pedal pitch; EXIT from the pedal pitch to the nearest
    window after its last bar; the pedal's first strike (bar, slot from the bar start); the notes around both edges.
  * arrivals: every arc.yaml graded cadence, half cadence and tonicisation. The arrival window's and the nearest
    previous window's first-beat bass and lowest pitch as degrees of the ARRIVAL key (semitones above its tonic,
    named against the major scale: 1 b2 2 b3 3 4 #4 5 b6 6 b7 7), and the approach: STRUCTURAL (previous
    first-beat bass -> arrival first-beat bass) and MELODIC (previous window's last-beat bass -> arrival
    first-beat bass).
  * the lowest-note curve: register.yaml's 4-bar windows; the nadir; for every run of bars reaching it, the per-bar
    lows from 8 bars before to 4 after and the non-increasing run of per-bar lows into it; the pull
    P(next bar's low is higher | this bar's low is in the bottom decile), as in G6.

G6 THE CLIMB AND THE RETREAT (per-bar highs from register.yaml).
  * APEX: register.yaml's apex pitch, its first bar and the first run of bars sounding it.
  * CLIMB and RETREAT by an ENVELOPE WALK of width w in {1, 2} bars (w = 2 absorbs sequences whose legs alternate a
    high and a low bar): the envelope e(b) is the highest of the w bar highs ending at b (climb, walking back from
    the apex's first bar) or starting at b (retreat, walking forward from the end of the apex's first run). The
    walk keeps the running minimum m and stops at the first bar whose envelope exceeds m + band (register.yaml's
    2-semitone extreme band). The climb START (retreat END) is the bar nearest the apex that set m; gain (loss) =
    apex - m semitones.
  * HOW, inside each stretch: the per-figure-window highest pitch and its moves (toward the apex / retreat
    direction: semitone, tone, third, fourth or more; repeat; away); bar-high moves one and two bars apart (a 2-bar
    sequence leg shows only in the second); figures.yaml sequences overlapping the stretch; tile pairs one tile, one
    bar and two bars apart, each classed as one exact figure repeated literally or transposed (same exact id, same
    or other first pitch), its shape re-fitted (same shape id), its contour kept (same contour id) or new; register
    leaps (>= 5 semitones) between bar highs.
  * STEP CHAINS at the apex: the longest chain of rising 1-2 semitone links ending at the apex's first strike, each
    link reaching back at most 2 onset groups (strands.yaml's implied-strand reach), and the longest chain of
    falling links starting from the apex's last strike in its first run. Links, of them semitone links, and the
    chain's first note.
  * CONTOUR: per-bar highs (and lows, the bass under the climb) from 8 bars before the apex's first bar to 8 after.
    ISOLATION: the highest bar high outside the stretch from the width-2 climb start to the width-2 retreat end.
  * PULL: P(next bar's high is lower | this bar's high is in the part's top decile, i.e. >= the nearest-rank 90th
    percentile of bar highs), with counts. Baselines: the share of all bar pairs whose next high is lower, and the
    RANDOM-ORDER expectation (for each selected bar, the share of the other bars whose high is lower, averaged): what
    regression to the mean alone would give if bar order carried no register plan.

G9 OPENINGS (BWV 1007, 1008, 1009; 1010 and 1012 as contrast). Bars 1-8, per bar: the arc key region and phase;
each chord window (chord, degree in the home key, tKeyArea key, lowest pitch and its slot, first-beat bass); the
bar's lo / hi; its tiles; the arc.yaml pedals covering it. The opening progression: arc.yaml's first departure
(region, start bar, entry: sequence / applied dominant / pivot / direct), the degree string up to it, the first
chord holding a pitch class outside the home collection (major scale; minor: natural minor plus raised 6th and
7th), the first arc arrival (any grade, tonicisations included), the first graded cadence in another key, and
figures.yaml sequences within one bar of the seam.

VALIDATION: facts read by hand from a note dump BEFORE this tool first ran (`_HAND_*`); the first-beat bass against
arc.yaml's cadence first-beat bass; the window lowest from the notes against strands.yaml's (held-in gates may
differ); the highest figure-window pitch per bar against register.yaml's bar high.

Deterministic: no RNG, sorted iteration, exact Fractions for time.
"""
from __future__ import annotations

import argparse
import bisect
import math
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from analysis.io.canonical_grid import MovementGrid, movement_grid
from analysis.io.canonical_reader import load_movement
from analysis.io.corpus_provenance import require_current_interpret, stamp_of, to_json
from analysis.io.corpus_reader import pitch_name
from common.constants import PIECE_LEAP_MIN_SEMITONES, PIECE_STEP_MAX_SEMITONES, PITCH_CLASS_NAMES
from corpus.tools.canonical.canonical_interpret import INTERPRET_VERSION
from corpus.tools.canonical.decorate_music import name_to_pc
from theory.chord_spelling import QUALITY_OFFSETS

_REPO: Path = Path(__file__).resolve().parents[2]
_DATA: Path = _REPO / "data" / "mined" / "cello_preludes"
_OUT_YAML: Path = _DATA / "plan.yaml"

_CATALOG: str = "BWV"
_ORDINAL: int = 1
_ARC_PARTS: tuple[str, ...] = ("1007", "1008", "1009", "1012")
_OPENING_PARTS: tuple[str, ...] = ("1007", "1008", "1009", "1010", "1012")
_FAMILY: tuple[str, ...] = ("1007", "1008", "1009")
_SELECT_SQL: str = (
    "SELECT m.ID, w.catalog_number FROM tMovement m JOIN tFile f ON f.ID = m.file "
    "JOIN tWork w ON w.ID = f.work WHERE m.preferred = 1 AND w.catalog = ? AND m.ordinal = ? "
    "AND w.catalog_number = ?")
_NOTE_SQL: str = (
    "SELECT n.ID, a.ID, a.ordinal, n.midiNote, n.onset_tick, n.release_tick FROM tNote n "
    "JOIN tActuator a ON a.ID = n.actuator LEFT JOIN tNoteJunk j ON j.note = n.ID "
    "WHERE a.movement = :movement AND j.note IS NULL ORDER BY n.onset_tick, a.ordinal, n.midiNote")

_TIME_GRID: int = 7680                  # holds the corpus's ppq 384 and 480 grids exactly
_OCTAVE: int = 12
_COMPOUND_BEAT: int = 3
_OPENING_BARS: int = 8
_CONTOUR_BARS: int = 8
_NADIR_AFTER_BARS: int = 4
_ENVELOPE_WIDTHS: tuple[int, ...] = (1, 2)
_DECILE: float = 0.9
_STRAND_REACH: int = 2                  # onset groups a step link may reach (strands.yaml's implied-strand reach)
_CONTEXT_ONSETS: int = 4
_REGISTER_LEAP: int = 5                 # a bar-high move this large is a register leap
_RUN_LIST_MIN: int = 3
_HISTOGRAM_CAP: int = 5
_SEAM_REACH: int = 1                    # bars around a departure seam searched for a sequence
_BLOCK_MIN_BARS: int = 3                # arc.yaml's pedal BLOCK: a bass pedal this long under changing harmony
_ROUND: int = 3
_SEMITONE: int = 1
_THIRD_MAX: int = 4
_DEGREE_NAMES: tuple[str, ...] = ("1", "b2", "2", "b3", "3", "4", "#4", "5", "b6", "6", "b7", "7")
_MOVE_CLASSES: tuple[tuple[int, str], ...] = (
    (0, "same"), (2, "step"), (4, "third"), (5, "fourth"), (6, "tritone"), (7, "fifth"), (9, "sixth"),
    (11, "seventh"), (12, "octave"))
_COLLECTION: dict[str, frozenset[int]] = {"major": frozenset({0, 2, 4, 5, 7, 9, 11}),
                                          "minor": frozenset({0, 2, 3, 5, 7, 8, 9, 10, 11})}
_GRADED: frozenset[str] = frozenset({"cadence", "strong"})
_TONICISATION: re.Pattern[str] = re.compile(r"(\d+):(\d+) (\S+) \((.+)\) from (\d+):(\d+) (\S+)")
_BAR_BEAT: re.Pattern[str] = re.compile(r"(\d+):(\d+) (\S+)")
_PITCH: re.Pattern[str] = re.compile(r"([A-G]#?)(-?\d+)")
_TILE_FIELDS: int = 6
_HELD: str = "-"                        # figures.yaml's first pitch of a held (silent-onset) tile

# HAND-READ from a dump of the merged notes (bar: onsets in order), read BEFORE this tool first ran.
# Openings, bars 1-8: (lowest pitch, highest pitch) per bar.
_HAND_OPENING: dict[str, tuple[tuple[str, str], ...]] = {
    "1007": (("G2", "B3"), ("G2", "C4"), ("G2", "C4"), ("G2", "B3"), ("G2", "B3"), ("C#3", "A3"), ("D3", "D4"),
             ("E2", "G3")),
    "1008": (("D3", "A3"), ("C#3", "A#3"), ("E3", "E4"), ("A2", "A3"), ("A#2", "D4"), ("A#2", "D4"), ("A2", "C4"),
             ("D3", "C4")),
    "1009": (("E2", "C4"), ("C2", "C3"), ("G2", "F3"), ("C3", "C4"), ("G3", "F4"), ("D3", "F4"), ("C3", "E4"),
             ("C3", "A3")),
}
# Openings: (first bar whose chord holds a pitch class outside the home collection, or None within bars 1-8;
# the opening bass pedal as 'pitch first-last', or None). 1007 b6 A7/C#; 1009 b8 D7; 1008 none (C# is its raised 7th).
_HAND_OPENING_HARMONY: dict[str, tuple[int | None, str | None]] = {
    "1007": (6, "G2 1-5"), "1008": (None, None), "1009": (8, None)}
# Apex step chains: (apex first bar, apex pitch, rising links into its first strike, of them semitone links, the
# chain's first pitch; falling links out of its last strike in the first run, of them semitone links).
# 1007 b37-39 D3 E3 F3 ... F#4 G4 against the D3 pedal; 1008 b43-44 A3 B3 C#4 D4 E4 F4 G4 against A3;
# 1009 b48 G4 leapt to from B3; 1012 b73 G5 leapt to from B4, left in b74 by G5 F#5 E5 D5 C#5.
_HAND_APEX: dict[str, tuple[int, str, int, int, str | None, int, int]] = {
    "1007": (39, "G4", 16, 15, "D3", 1, 1), "1008": (44, "G4", 6, 2, "A3", 1, 0),
    "1009": (48, "G4", 0, 0, None, 0, 0), "1012": (73, "G5", 0, 0, None, 4, 2)}
# Envelope walk at width 1 from bar highs read by hand: (climb start bar, gain; retreat end bar or None, loss).
_HAND_WALK: dict[str, tuple[int, int, int | None, int | None]] = {
    "1007": (36, 10, 41, 1), "1008": (39, 12, 49, 9), "1009": (47, 5, 49, 7), "1012": (68, 12, None, None)}
# Pedal edges by window lowest: (pedal pitch, first bar, previous bar's lowest or None, next bar's lowest).
_HAND_PEDAL_EDGES: dict[str, tuple[tuple[str, int, str | None, str], ...]] = {
    "1007": (("G2", 1, None, "C#3"), ("D3", 37, "E3", "G2")),
    "1008": (("A3", 43, "G#2", "F3"),),
    "1009": (("G2", 45, "D3", "C#3"), ("C2", 81, "D2", "B3")),
}


# ----------------------------------------------------------------------------------------------
# Reading
# ----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Onset:
    """One onset group of the merged line: every distinct pitch struck at one tick."""
    offset: Fraction     # whole notes from the movement's notated origin
    bar: int
    pitches: tuple[int, ...]


@dataclass(frozen=True)
class Part:
    label: str
    number: str
    movement: int
    num: int
    den: int
    at_whole: Fraction
    bars_before: int
    bar_lo: int
    bar_hi: int
    home: tuple[int, str]
    currency: Fraction
    figure: Fraction

    @property
    def bar_len(self) -> Fraction:
        return Fraction(self.num, self.den)

    @property
    def beat(self) -> Fraction:
        compound = self.num % _COMPOUND_BEAT == 0 and self.num > _COMPOUND_BEAT  # lawcheck: L028 metre numerator divisibility names the beat unit
        return Fraction(_COMPOUND_BEAT if compound else 1, self.den)

    @property
    def bars(self) -> int:
        return self.bar_hi - self.bar_lo + 1

    def bar_start(self, bar: int) -> Fraction:
        return self.at_whole + (bar - self.bars_before - 1) * self.bar_len  # lawcheck: L028 bar index to time, a coordinate conversion within the metre segment

    def at(self, bar: int) -> float:
        return round((bar - self.bar_lo) / self.bars, _ROUND)

    def slot(self, offset: Fraction, bar: int) -> int | str:
        units = (offset - self.bar_start(bar)) / self.currency  # lawcheck: L028 time over time, a position in currency units
        return int(units) if units.denominator == 1 else str(units)


@dataclass(frozen=True)
class Window:
    """One chord window of implied_harmony.yaml's grid with strands.yaml's lowest / highest pitch."""
    wid: str
    bar: int
    index: int
    start: Fraction
    end: Fraction
    root: int | None
    quality: str | None
    chord: str
    degree_home: str | None
    tkeyarea: str
    lowest: int
    lowest_slot: int | str | None
    top: int
    first_beat_bass: int | None
    last_beat_bass: int | None
    struck_lowest: int | None


@dataclass(frozen=True)
class Piece:
    part: Part
    onsets: tuple[Onset, ...]
    offsets: tuple[Fraction, ...]
    windows: tuple[Window, ...]
    hi: dict[int, int]
    lo: dict[int, int]
    arc: dict
    register: dict
    section: dict
    strands: dict

    def window_at(self, bar: int, beat: int) -> Window:
        start = self.part.bar_start(bar) + (beat - 1) * self.part.beat  # lawcheck: L028 beat index to time within one bar
        found = next((w for w in self.windows if w.start == start), None)
        assert found is not None, (
            f"{self.part.label}: no chord window starts at bar {bar} beat {beat}; arc.yaml and "
            f"implied_harmony.yaml disagree about the grid, re-run tools\\research\\mine_cello_prelude_arc.py")
        return found

    def first_window(self, bar: int) -> Window | None:
        return next((w for w in self.windows if w.bar == bar), None)

    def last_window(self, bar: int) -> Window | None:
        return next((w for w in reversed(self.windows) if w.bar == bar), None)

    def before(self, w: Window) -> Window | None:
        """The nearest earlier window (adjacent, or across a silent span the grid omits)."""
        return next((x for x in reversed(self.windows) if x.end <= w.start), None)

    def after(self, w: Window) -> Window | None:
        """The nearest later window (adjacent, or across a silent span the grid omits)."""
        return next((x for x in self.windows if x.start >= w.end), None)


def _exact(whole_notes: float | Fraction) -> Fraction:
    exact = Fraction(whole_notes).limit_denominator(_TIME_GRID)
    assert abs(float(exact) - float(whole_notes)) < 1e-9, f"{whole_notes} whole notes is off the {_TIME_GRID} grid"
    return exact


def _midi(name: str) -> int:
    match = _PITCH.fullmatch(str(name))
    assert match is not None, f"pitch {name!r} is not a sharp-spelled scientific pitch such as 'C#3'"
    midi = name_to_pc(match.group(1)) + (int(match.group(2)) + 1) * _OCTAVE  # lawcheck: L028 scientific pitch name to MIDI number, a coordinate conversion
    assert pitch_name(midi) == name, f"pitch {name!r} does not round-trip ({pitch_name(midi)})"
    return midi


def _name(midi: int | None) -> str | None:
    return None if midi is None else pitch_name(midi)


def _share(part: float, whole: float) -> float | None:
    return round(part / whole, _ROUND) if whole else None


def _key(text: str) -> tuple[int, str]:
    tonic, _sep, mode = str(text).strip().partition(" ")
    assert mode in _COLLECTION, f"key {text!r} is not '<tonic> major|minor'"
    return name_to_pc(tonic), mode


def _degree(midi: int | None, tonic: int) -> str | None:
    return None if midi is None else _DEGREE_NAMES[(midi - tonic) % _OCTAVE]  # lawcheck: L028 pitch-class interval fold


def _load(name: str) -> dict:
    doc = yaml.safe_load((_DATA / name).read_text(encoding="utf-8"))
    assert isinstance(doc, dict) and "meta" in doc, f"{_DATA / name}: not round-1 cello-prelude data; re-run its tool"
    return doc


def _check_inputs(docs: dict[str, dict], stamp: dict, ids: dict[str, int]) -> dict[str, str]:
    """Assert every input YAML was mined from this corpus generation and these movements."""
    stamps = {"implied_harmony.yaml": docs["implied_harmony.yaml"]["meta"]["corpus"],
              "figures.yaml": docs["figures.yaml"]["meta"]["corpus"],
              "register.yaml": docs["register.yaml"]["meta"]["corpus_stamp"],
              "arc.yaml": docs["arc.yaml"]["meta"]["corpus"],
              "strands.yaml": docs["strands.yaml"]["meta"]["corpus"]}
    movements = {"implied_harmony.yaml": docs["implied_harmony.yaml"]["meta"]["movements"],
                 "figures.yaml": {f"BWV {k}": v for k, v in docs["figures.yaml"]["meta"]["movement_ids"].items()},
                 "register.yaml": {f"BWV {k}": v for k, v in docs["register.yaml"]["meta"]["movement_ids"].items()},
                 "arc.yaml": docs["arc.yaml"]["meta"]["movement_ids"],
                 "strands.yaml": docs["strands.yaml"]["meta"]["movements"]}
    for name, theirs in stamps.items():
        assert theirs == stamp, (
            f"{_DATA / name} was mined from another corpus generation ({theirs}) than this DB ({stamp}); "
            f"re-run its tool on this DB first")
        for number, movement in ids.items():
            assert movements[name].get(f"BWV {number}") == movement, (
                f"{_DATA / name}: BWV {number} is movement {movements[name].get(f'BWV {number}')} there, "
                f"{movement} here; re-run its tool")
    for name in ("implied_harmony.yaml", "strands.yaml"):
        assert docs[name]["meta"]["interpret_version"] == INTERPRET_VERSION, (
            f"{_DATA / name}: interpret {docs[name]['meta']['interpret_version']} but the code is {INTERPRET_VERSION}")
    return {name: "corpus stamp and movement ids asserted equal" for name in stamps}


def _select(conn: sqlite3.Connection, numbers: tuple[str, ...]) -> dict[str, int]:
    out: dict[str, int] = {}
    for number in numbers:
        rows = conn.execute(_SELECT_SQL, (_CATALOG, _ORDINAL, number)).fetchall()
        assert len(rows) == 1, (
            f"{_CATALOG} {number} movement {_ORDINAL}: {len(rows)} preferred movements, expected exactly one. "
            f"The cello-suite split (#0461) must be in this corpus; rebuild with build_canonical.cmd.")
        out[number] = int(rows[0][0])
    return out


def _onsets(conn: sqlite3.Connection, movement: int, grid: MovementGrid) -> tuple[Onset, ...]:
    """Onset groups of the merged line, the read asserted equal to `load_movement`'s."""
    rows = [(int(a), int(m), int(on)) for _n, a, _o, m, on, _rel in conn.execute(_NOTE_SQL, {"movement": movement})]
    assert rows, f"movement {movement}: no notes"
    theirs = Counter((r.bar, r.beat, r.midi, r.track) for r in load_movement(conn, movement).rows)
    mine: Counter = Counter()
    by_tick: dict[int, set[int]] = defaultdict(set)
    for actuator, midi, tick in rows:
        bar, beat = grid.bar_beat(onset_tick=tick)
        mine[(bar, float(beat), midi, str(actuator))] += 1
        by_tick[tick].add(midi)
    assert theirs == mine, (
        f"movement {movement}: this tool's note read disagrees with load_movement "
        f"({sum((theirs - mine).values())} rows only there, {sum((mine - theirs).values())} only here); fix the SQL here")
    return tuple(Onset(offset=grid.offset(onset_tick=t), bar=grid.bar_beat(onset_tick=t)[0],
                       pitches=tuple(sorted(by_tick[t]))) for t in sorted(by_tick))


def _part(number: str, movement: int, grid: MovementGrid, harmony: dict, strands: dict, arc: dict) -> Part:
    segments = grid.metre.segments
    assert len(segments) == 1, f"BWV {number}: {len(segments)} metre segments; this tool reads one-metre preludes only"
    seg = segments[0]
    assert harmony["metre"] == f"{seg.num}/{seg.den}" == strands["metre"] == arc["metre"], (
        f"BWV {number}: metre {seg.num}/{seg.den} but the YAMLs say {harmony['metre']} / {strands['metre']} / {arc['metre']}")
    lo, hi = (int(b) for b in harmony["bars"])
    assert [lo, hi] == list(strands["bars"]) == list(arc["bars"]), f"BWV {number}: the YAMLs disagree on the bars"
    assert strands["figure_window_whole_notes"] is not None, f"BWV {number}: strands.yaml names no figure window"
    return Part(label=f"BWV {number}", number=number, movement=movement, num=seg.num, den=seg.den,
                at_whole=_exact(seg.at_whole), bars_before=seg.bars_before, bar_lo=lo, bar_hi=hi,
                home=_key(arc["home_key"]), currency=Fraction(strands["currency_whole_notes"]),
                figure=Fraction(strands["figure_window_whole_notes"]))


def _windows(part: Part, block: dict, series: dict, onsets: tuple[Onset, ...],
             offsets: tuple[Fraction, ...]) -> tuple[Window, ...]:
    columns = block["grid_columns"]
    col = {name: columns.index(name) for name in ("bar", "beat_lo", "beats", "whole_notes", "root_pc", "quality",
                                                  "degree_home", "tkeyarea_key")}
    rows = {row[0]: dict(zip(series["columns"], row)) for row in series["rows"]}
    count: Counter = Counter()
    out: list[Window] = []
    for row in block["grid"]:
        bar = int(row[col["bar"]])
        count[bar] += 1
        s = rows.get(f"{bar}.{count[bar]}")
        if s is None:
            continue
        start = part.bar_start(bar) + (int(row[col["beat_lo"]]) - 1) * part.beat  # lawcheck: L028 beat index to time within one bar
        end = start + int(row[col["beats"]]) * part.beat  # lawcheck: L028 beat count to time
        assert abs(float(end - start) - float(row[col["whole_notes"]])) < 1e-9, (
            f"{part.label} bar {bar}: grid row spans {row[col['whole_notes']]} whole notes, not {end - start}")
        struck = onsets[bisect.bisect_left(offsets, start):bisect.bisect_left(offsets, end)]
        first = [p for o in struck if o.offset < start + part.beat for p in o.pitches]
        last = [p for o in struck if o.offset >= end - part.beat for p in o.pitches]
        root = row[col["root_pc"]]
        out.append(Window(wid=s["window"], bar=bar, index=count[bar], start=start, end=end,
                          root=None if root is None else int(root),
                          quality=None if root is None else str(row[col["quality"]]),
                          chord=str(s["chord_m2"]) if s["chord_m2"] else "none", degree_home=row[col["degree_home"]],
                          tkeyarea=str(row[col["tkeyarea_key"]]), lowest=_midi(s["bass"]),
                          lowest_slot=s["bass_first_slot"], top=_midi(s["top"]),
                          first_beat_bass=min(first, default=None), last_beat_bass=min(last, default=None),
                          struck_lowest=min((p for o in struck for p in o.pitches), default=None)))
    assert len(out) == len(series["rows"]), (
        f"{part.label}: {len(series['rows'])} strands.yaml windows but {len(out)} matched the harmony grid")
    return tuple(out)


def _per_bar(part: Part, values: list[int | None], first_bar: int) -> dict[int, int]:
    assert first_bar == part.bar_lo and len(values) == part.bars, f"{part.label}: register.yaml per_bar does not cover the part"
    return {first_bar + i: v for i, v in enumerate(values) if v is not None}


def _piece(conn: sqlite3.Connection, number: str, movement: int, docs: dict[str, dict]) -> Piece:
    label = f"BWV {number}"
    grid = movement_grid(conn, movement)
    harmony = docs["implied_harmony.yaml"]["parts"][label]
    strands = docs["strands.yaml"]["parts"][label]
    arc = docs["arc.yaml"]["parts"][label]
    part = _part(number, movement, grid, harmony, strands, arc)
    reg_movement = next(m for m in docs["register.yaml"]["preludes"] if m["catalog_number"] == number)
    assert len(reg_movement["parts"]) == 1, f"{label}: register.yaml holds {len(reg_movement['parts'])} parts"
    register = reg_movement["parts"][0]
    sections = docs["figures.yaml"]["movements"][number]["sections"]
    assert len(sections) == 1 and list(sections[0]["bars"]) == [part.bar_lo, part.bar_hi], (
        f"{label}: figures.yaml sections do not match the part")
    onsets = _onsets(conn, movement, grid)
    offsets = tuple(o.offset for o in onsets)
    per_bar = register["register"]["per_bar"]
    return Piece(part=part, onsets=onsets, offsets=offsets,
                 windows=_windows(part, harmony, strands["chord_window_series"], onsets, offsets),
                 hi=_per_bar(part, per_bar["hi"], per_bar["first_bar"]),
                 lo=_per_bar(part, per_bar["lo"], per_bar["first_bar"]),
                 arc=arc, register=register, section=sections[0], strands=strands)


# ----------------------------------------------------------------------------------------------
# Shared labels
# ----------------------------------------------------------------------------------------------

def _move_class(d: int) -> str:
    size = abs(d)
    name = next((n for limit, n in _MOVE_CLASSES if size <= limit), "beyond_octave")
    return name if d == 0 else f"{'up' if d > 0 else 'down'}_{name}"


def _coarse(d: int) -> str:
    size = abs(d)
    if size == 0:
        return "same"
    if size <= PIECE_STEP_MAX_SEMITONES:
        return "step"
    return "octave" if size % _OCTAVE == 0 else "leap"  # lawcheck: L028 whole-octave test of an interval


def _phase(piece: Piece, bar: int) -> str | None:
    return next((p["name"] for p in piece.arc["phases"] if p["bars"][0] <= bar <= p["bars"][1]), None)


def _region(piece: Piece, bar: int) -> str | None:
    return next((r["key"] for r in reversed(piece.arc["regions"]) if r["bars"][0] <= bar <= r["bars"][1]), None)


def _tonicisations(piece: Piece) -> list[tuple[int, int, str, str, str]]:
    """(bar, beat, relation, key, 'from bar:beat chord') per arc.yaml tonicisation string."""
    out = []
    for text in piece.arc["tonicisations"]:
        match = _TONICISATION.fullmatch(text)
        assert match is not None, f"{piece.part.label}: arc.yaml tonicisation {text!r} is not 'b:b rel (key) from b:b chord'"
        out.append((int(match.group(1)), int(match.group(2)), match.group(3), match.group(4),
                    f"{match.group(5)}:{match.group(6)} {match.group(7)}"))
    return out


def _bass_pedals(piece: Piece) -> list[dict]:
    return [p for p in piece.arc["pedals"] if p["kind_bass"]]


def _is_block(pedal: dict) -> bool:
    """arc.yaml's PEDAL BLOCK: a bass pedal of >= 3 bars under changing harmony."""
    return pedal["length_bars"] >= _BLOCK_MIN_BARS and pedal["harmony"] == "pedal"


def _notes(onsets: tuple[Onset, ...]) -> str:
    return " ".join("+".join(pitch_name(p) for p in o.pitches) for o in onsets)


def _figure_tops(piece: Piece, bar_a: int, bar_b: int) -> list[tuple[str, int]]:
    """(bar.k, highest pitch struck) per figure window of bars bar_a..bar_b (a silent window is skipped)."""
    part = piece.part
    per_bar = part.bar_len / part.figure
    assert per_bar.denominator == 1, f"{part.label}: figure window {part.figure} does not divide the bar"
    out: list[tuple[str, int]] = []
    for bar in range(max(bar_a, part.bar_lo), min(bar_b, part.bar_hi) + 1):
        for k in range(int(per_bar)):
            lo = part.bar_start(bar) + k * part.figure  # lawcheck: L028 window index to time within one bar
            struck = piece.onsets[bisect.bisect_left(piece.offsets, lo):bisect.bisect_left(piece.offsets, lo + part.figure)]
            pitches = [p for o in struck for p in o.pitches]
            if pitches:
                out.append((f"{bar}.{k + 1}", max(pitches)))
    return out


@dataclass(frozen=True)
class Tile:
    """One figures.yaml tiles_list row."""
    bar: int
    position: str
    exact: str
    shape: str
    contour: str
    klass: str
    first: int | None     # None for a held tile ('-')


def _tiles(piece: Piece) -> list[Tile]:
    out = []
    for text in piece.section["figures"]["tiles_list"]:
        fields = str(text).split(" ")
        assert len(fields) == _TILE_FIELDS, f"{piece.part.label}: figures.yaml tile {text!r} is not 6 fields"
        position, exact, shape, contour, klass, first = fields
        out.append(Tile(bar=int(position.split(":")[0]), position=position, exact=exact, shape=shape, contour=contour,
                        klass=klass, first=None if first == _HELD else _midi(first)))
    return out


# ----------------------------------------------------------------------------------------------
# G5 the bass as a plan
# ----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Point:
    """One member of a bass series: a chord window (its lowest or first-beat bass) or a bar (its lowest pitch)."""
    label: str
    bar: int
    start: Fraction
    end: Fraction
    pitch: int
    slot: int | str | None
    root_in: int | None     # the chord root at the point's start
    root_out: int | None    # the chord root at the point's end


def _window_points(piece: Piece, attr: str) -> list[Point]:
    return [Point(label=w.wid, bar=w.bar, start=w.start, end=w.end, pitch=getattr(w, attr),
                  slot=w.lowest_slot if attr == "lowest" else None, root_in=w.root, root_out=w.root)
            for w in piece.windows if getattr(w, attr) is not None]


def _bar_points(piece: Piece) -> list[Point]:
    """register.yaml's per-bar lows; the roots are the bar's first and last chord windows'."""
    part = piece.part
    out = []
    for bar, low in sorted(piece.lo.items()):
        first, last = piece.first_window(bar), piece.last_window(bar)
        out.append(Point(label=str(bar), bar=bar, start=part.bar_start(bar), end=part.bar_start(bar + 1), pitch=low,
                         slot=None, root_in=None if first is None else first.root,
                         root_out=None if last is None else last.root))
    return out


def _moves(points: list[Point]) -> list[tuple[Point, Point, int]]:
    return [(a, b, b.pitch - a.pitch) for a, b in zip(points, points[1:]) if a.end == b.start]


def stat_bass_moves(points: list[Point]) -> dict:
    moves = _moves(points)
    n = len(moves)
    up = sum(1 for _a, _b, d in moves if d > 0)
    down = sum(1 for _a, _b, d in moves if d < 0)
    chained = [(x[2], y[2]) for x, y in zip(moves, moves[1:]) if x[1] is y[0]]
    nonzero = [(x, y) for x, y in chained if x and y]
    same_sign = sum(1 for x, y in nonzero if (x > 0) == (y > 0))
    steps = {sign: sum(1 for _a, _b, d in moves if 0 < d * sign <= PIECE_STEP_MAX_SEMITONES) for sign in (1, -1)}
    after_step = [(x, y) for x, y in chained if 0 < abs(x) <= PIECE_STEP_MAX_SEMITONES]
    step_on = sum(1 for x, y in after_step if 0 < abs(y) <= PIECE_STEP_MAX_SEMITONES and (x > 0) == (y > 0))
    all_steps = sum(steps.values())
    chance_step = sum((s / all_steps) * (s / n) for s in steps.values()) if all_steps and n else None
    out = {
        "moves": n, "up": up, "down": down, "same": n - up - down,
        "coarse": dict(sorted(Counter(_coarse(d) for _a, _b, d in moves).items())),
        "classes": dict(Counter(_move_class(d) for _a, _b, d in moves).most_common()),
        "direction_persistence": {"pairs": len(nonzero), "same_sign": same_sign,
                                  "share": _share(same_sign, len(nonzero)),
                                  "chance": round((up / (up + down)) ** 2 + (down / (up + down)) ** 2, _ROUND) if up + down else None},
        "step_persistence": {"steps_followed": len(after_step), "same_direction_step_next": step_on,
                             "share": _share(step_on, len(after_step)),
                             "chance": round(chance_step, _ROUND) if chance_step is not None else None},
    }
    struck = [d for a, b, d in moves if a.slot == 0 and b.slot == 0]
    if any(p.slot is not None for p in points):
        out["between_points_whose_lowest_is_struck_at_slot_0"] = {
            "moves": len(struck), "coarse": dict(sorted(Counter(_coarse(d) for d in struck).items()))}
    return out


def _run_row(piece: Piece, run: list[tuple[Point, Point, int]]) -> dict:
    a, b = run[0][0], run[-1][1]
    path = [a.pitch] + [m[1].pitch for m in run]
    return {"from": a.label, "to": b.label, "moves": sum(1 for m in run if m[2]), "semitones": b.pitch - a.pitch,
            "path": " ".join(pitch_name(p) for p in path), "at": piece.part.at(a.bar), "end_at": piece.part.at(b.bar),
            "phase": _phase(piece, a.bar)}


def _direction_runs(moves: list[tuple[Point, Point, int]]) -> list[list[tuple[Point, Point, int]]]:
    runs: list[list[tuple[Point, Point, int]]] = []
    cur: list[tuple[Point, Point, int]] = []
    for m in moves:
        signs = [x[2] > 0 for x in cur if x[2]]
        broken = bool(cur) and (cur[-1][1] is not m[0] or (m[2] != 0 and bool(signs) and signs[0] != (m[2] > 0)))
        if broken:
            runs.append(cur)
            cur = []
        if m[2] == 0 and not cur:
            continue
        cur.append(m)
    runs.append(cur)
    trimmed = []
    for run in runs:
        while run and run[-1][2] == 0:
            run = run[:-1]
        if run:
            trimmed.append(run)
    return trimmed


def _step_runs(moves: list[tuple[Point, Point, int]]) -> list[list[tuple[Point, Point, int]]]:
    runs: list[list[tuple[Point, Point, int]]] = []
    cur: list[tuple[Point, Point, int]] = []
    for m in moves:
        step = 0 < abs(m[2]) <= PIECE_STEP_MAX_SEMITONES
        if cur and step and cur[-1][1] is m[0] and (cur[-1][2] > 0) == (m[2] > 0):
            cur.append(m)
            continue
        if cur:
            runs.append(cur)
        cur = [m] if step else []
    if cur:
        runs.append(cur)
    return runs


def _histogram(lengths: list[int]) -> dict[str, int]:
    counts = Counter(min(n, _HISTOGRAM_CAP) for n in lengths)
    return {(f"{k}+" if k == _HISTOGRAM_CAP else str(k)): v for k, v in sorted(counts.items())}


def stat_bass_runs(piece: Piece, points: list[Point]) -> dict:
    moves = _moves(points)
    out = {}
    for name, runs in (("direction_runs", _direction_runs(moves)), ("step_runs", _step_runs(moves))):
        rows = [_run_row(piece, r) for r in runs]
        out[name] = {"n": len(rows), "length_moves": _histogram([r["moves"] for r in rows]),
                     "up_down": dict(sorted(Counter("up" if r["semitones"] > 0 else "down" for r in rows).items())),
                     f"runs_of_{_RUN_LIST_MIN}_plus_moves": [r for r in rows if r["moves"] >= _RUN_LIST_MIN]}
    return out


def _label(w: Window | None, by_bar: bool) -> str | None:
    return None if w is None else (str(w.bar) if by_bar else w.wid)


def _events(piece: Piece, by_bar: bool) -> dict[str, set[str]]:
    """Point labels (window ids, or bar numbers when `by_bar`) on which each arc.yaml form event lands."""
    events: dict[str, set[str | None]] = defaultdict(set)
    for region in piece.arc["regions"][1:]:
        events["key_region_start"].add(_label(piece.window_at(region["bars"][0], region["beat_lo"]), by_bar))
    for phase in piece.arc["phases"][1:]:
        events["phase_start"].add(_label(piece.first_window(phase["bars"][0]), by_bar))
    for cadence in piece.arc["cadences"]:
        if cadence["grade"] in _GRADED:
            events["graded_cadence_arrival"].add(_label(piece.window_at(cadence["bar"], cadence["beat"]), by_bar))
    for half in piece.arc["half_cadences"]:
        events["half_cadence"].add(_label(piece.first_window(half["bar"]), by_bar))
    for bar, beat, _rel, _key, _src in _tonicisations(piece):
        events["tonicisation_arrival"].add(_label(piece.window_at(bar, beat), by_bar))
    for pedal in _bass_pedals(piece):
        events["bass_pedal_first_bar"].add(_label(piece.first_window(pedal["bars"][0]), by_bar))
        events["bar_after_bass_pedal"].add(_label(piece.first_window(pedal["bars"][1] + 1), by_bar))
    return {k: {x for x in v if x is not None} for k, v in events.items()}


def _tags(events: dict[str, set[str]], a: Point, b: Point) -> list[str]:
    tags = [t for t in sorted(events) if b.label in events[t]]
    if a.root_out is not None and b.root_in is not None and a.root_out != b.root_in:
        tags.append("root_change")
    return tags


def stat_bass_leaps(piece: Piece, points: list[Point], by_bar: bool) -> dict:
    moves = _moves(points)
    events = _events(piece, by_bar)
    names = sorted(events) + ["root_change"]
    tagged = [(a, b, d, _tags(events, a, b)) for a, b, d in moves]
    table = {}
    for group in ("all", "leap", "octave", "step", "same"):
        rows = [t for t in tagged if group == "all" or _coarse(t[2]) == group]
        form = sum(1 for t in rows if set(t[3]) - {"root_change"})
        table[group] = {"n": len(rows), "on_any_form_event": form, "on_any_form_event_share": _share(form, len(rows)),
                        **{name: sum(1 for t in rows if name in t[3]) for name in names}}
    leaps = [t for t in tagged if _coarse(t[2]) in ("leap", "octave")]
    slots = "" if by_bar else " slots {}/{}"
    return {
        "arrival_tags_by_move_group": table,
        "leap_sizes": dict(Counter(_move_class(t[2]) for t in leaps).most_common()),
        "leaps": [f"{a.label}->{b.label} {d:+d} {pitch_name(a.pitch)}->{pitch_name(b.pitch)}{slots.format(a.slot, b.slot)}"
                  f" at {piece.part.at(b.bar)} [{', '.join(tags)}]" for a, b, d, tags in leaps],
    }


def _edge(w: Window | None, pedal: int, entering: bool, gap: Fraction) -> dict | None:
    if w is None:
        return None
    sign = 1 if entering else -1
    lowest = (pedal - w.lowest) * sign
    first = None if w.first_beat_bass is None else (pedal - w.first_beat_bass) * sign
    last = None if w.last_beat_bass is None else (pedal - w.last_beat_bass) * sign
    return {"window": w.wid, "gap_whole_notes": str(gap), "chord": w.chord, "degree_home": w.degree_home, "lowest": pitch_name(w.lowest),
            "lowest_slot": w.lowest_slot, "first_beat_bass": _name(w.first_beat_bass), "last_beat_bass": _name(w.last_beat_bass),
            "lowest_move": lowest, "lowest_move_class": _move_class(lowest),
            "first_beat_move": first, "first_beat_move_class": None if first is None else _move_class(first),
            "last_beat_move": last, "last_beat_move_class": None if last is None else _move_class(last)}


def stat_pedal_edges(piece: Piece) -> dict:
    part = piece.part
    rows = []
    for pedal in _bass_pedals(piece):
        first_bar, last_bar = pedal["bars"]
        pitch = _midi(pedal["pitch"])
        head, tail = piece.first_window(first_bar), piece.last_window(last_bar)
        prev, nxt = piece.before(head), piece.after(tail)
        start, end = part.bar_start(first_bar), part.bar_start(last_bar + 1)
        a, b = bisect.bisect_left(piece.offsets, start), bisect.bisect_left(piece.offsets, end)
        strike = next(o for o in piece.onsets[a:b] if pitch in o.pitches)
        tail_bar = bisect.bisect_left(piece.offsets, part.bar_start(last_bar))
        rows.append({
            "pitch": pedal["pitch"], "bars": pedal["bars"], "length_bars": pedal["length_bars"], "at": pedal["at"],
            "harmony": pedal["harmony"], "degree_home": pedal["degree_home"], "local_key_at_start": pedal["local_key_at_start"],
            "block": _is_block(pedal), "tonic": pedal["degree_home"] == "I", "dominant": pedal["degree_home"] == "V",
            "first_strike": {"bar": strike.bar, "slot": part.slot(strike.offset, strike.bar)},
            "phase": _phase(piece, first_bar),
            "entry": _edge(prev, pitch, True, Fraction(0) if prev is None else head.start - prev.end),
            "exit": _edge(nxt, pitch, False, Fraction(0) if nxt is None else nxt.start - tail.end),
            "notes_at_entry": f"{_notes(piece.onsets[max(0, a - _CONTEXT_ONSETS):a])} | {_notes(piece.onsets[a:a + _CONTEXT_ONSETS])}",
            "notes_at_exit": f"{_notes(piece.onsets[max(tail_bar, b - _CONTEXT_ONSETS):b])} | {_notes(piece.onsets[b:b + _CONTEXT_ONSETS])}",
        })
    return {"pedals": rows, "summary": _edge_summary(rows)}


def _edge_summary(rows: list[dict]) -> dict:
    out = {}
    for name, keep in (("blocks", lambda r: r["block"]), ("tonic", lambda r: r["tonic"]),
                       ("dominant", lambda r: r["dominant"]), ("all", lambda r: True)):
        chosen = [r for r in rows if keep(r)]
        out[name] = {"n": len(chosen),
                     "entry_lowest_move": dict(sorted(Counter(r["entry"]["lowest_move_class"] for r in chosen if r["entry"]).items())),
                     "entry_last_beat_move": dict(sorted(Counter(r["entry"]["last_beat_move_class"] for r in chosen if r["entry"]).items())),
                     "exit_lowest_move": dict(sorted(Counter(r["exit"]["lowest_move_class"] for r in chosen if r["exit"]).items())),
                     "no_entry_part_start": sum(1 for r in chosen if r["entry"] is None),
                     "no_exit_part_end": sum(1 for r in chosen if r["exit"] is None),
                     "first_strike_slot": dict(sorted(Counter(str(r["first_strike"]["slot"]) for r in chosen).items()))}
    return out


def _arrivals(piece: Piece) -> list[tuple[str, int, int, str, str]]:
    """(kind, bar, beat, key, label) per arc.yaml graded cadence, half cadence and tonicisation."""
    out = [("cadence_" + c["grade"], c["bar"], c["beat"], c["key"], f"{c['relation']} from {c['dominant']}")
           for c in piece.arc["cadences"] if c["grade"] in _GRADED]
    out += [("half_cadence", h["bar"], 1, h["key"], f"{h['chord']} ({'; '.join(h['why'])})") for h in piece.arc["half_cadences"]]
    out += [("tonicisation", bar, beat, key, f"{rel} from {src}") for bar, beat, rel, key, src in _tonicisations(piece)]
    return sorted(out, key=lambda r: (r[1], r[2], r[0]))


def stat_arrival_bass(piece: Piece) -> dict:
    rows = []
    for kind, bar, beat, key, label in _arrivals(piece):
        tonic = _key(key)[0]
        w = piece.window_at(bar, beat)
        prev = piece.before(w)
        row = {"kind": kind, "at_bar_beat": f"{bar}:{beat}", "at": piece.part.at(bar), "key": key, "label": label,
               "arrival": {"window": w.wid, "chord": w.chord, "first_beat_bass": _name(w.first_beat_bass),
                           "first_beat_degree": _degree(w.first_beat_bass, tonic), "lowest": pitch_name(w.lowest),
                           "lowest_degree": _degree(w.lowest, tonic), "lowest_slot": w.lowest_slot},
               "previous": None, "structural_move": None, "melodic_move": None}
        if prev is not None:
            row["previous"] = {"window": prev.wid, "gap_whole_notes": str(w.start - prev.end), "chord": prev.chord, "first_beat_bass": _name(prev.first_beat_bass),
                               "first_beat_degree": _degree(prev.first_beat_bass, tonic), "lowest": pitch_name(prev.lowest),
                               "lowest_degree": _degree(prev.lowest, tonic), "last_beat_bass": _name(prev.last_beat_bass),
                               "last_beat_degree": _degree(prev.last_beat_bass, tonic)}
            row["structural_move"] = _approach(prev.first_beat_bass, w.first_beat_bass, tonic)
            row["melodic_move"] = _approach(prev.last_beat_bass, w.first_beat_bass, tonic)
        rows.append(row)
    return {"arrivals": rows, "summary": _arrival_summary(rows)}


def _approach(a: int | None, b: int | None, tonic: int) -> dict | None:
    if a is None or b is None:
        return None
    return {"semitones": b - a, "class": _move_class(b - a), "degrees": f"{_degree(a, tonic)}->{_degree(b, tonic)}"}


def _arrival_summary(rows: list[dict]) -> dict:
    out = {}
    for kind in sorted({r["kind"] for r in rows}) + ["all"]:
        chosen = [r for r in rows if kind in ("all", r["kind"])]
        moved = [r for r in chosen if r["structural_move"]]
        melodic = [r for r in chosen if r["melodic_move"]]
        out[kind] = {"n": len(chosen),
                     "arrival_first_beat_degree": dict(Counter(r["arrival"]["first_beat_degree"] for r in chosen).most_common()),
                     "structural_degrees": dict(Counter(r["structural_move"]["degrees"] for r in moved).most_common()),
                     "structural_coarse": dict(sorted(Counter(_coarse(r["structural_move"]["semitones"]) for r in moved).items())),
                     "melodic_coarse": dict(sorted(Counter(_coarse(r["melodic_move"]["semitones"]) for r in melodic).items())),
                     "melodic_classes": dict(Counter(r["melodic_move"]["class"] for r in melodic).most_common())}
    return out


def _pull(values: dict[int, int], top: bool) -> dict:
    """P(the next bar moves back toward the middle | this bar is in the top (bottom) decile), with baselines."""
    bars = sorted(values)
    ordered = sorted(values.values())
    n = len(ordered)
    rank = math.ceil(_DECILE * n) - 1
    threshold = ordered[rank] if top else ordered[n - 1 - rank]
    back = (lambda here, there: there < here) if top else (lambda here, there: there > here)
    pairs = [(b, values[b], values[b + 1]) for b in bars if b + 1 in values]
    chosen = [(b, h, x) for b, h, x in pairs if (h >= threshold if top else h <= threshold)]
    toward = sum(1 for _b, h, x in chosen if back(h, x))
    equal = sum(1 for _b, h, x in chosen if x == h)
    expected = [sum(1 for v in ordered if back(h, v)) / (n - 1) for _b, h, _x in chosen]
    all_back = sum(1 for _b, h, x in pairs if back(h, x))
    return {"decile_threshold": pitch_name(threshold), "bars_selected_with_a_next_bar": len(chosen),
            "next_moves_back": toward, "next_equal": equal, "next_moves_further": len(chosen) - toward - equal,
            "share_back": _share(toward, len(chosen)),
            "baseline_all_bar_pairs": {"pairs": len(pairs), "moves_back": all_back, "share": _share(all_back, len(pairs))},
            "baseline_random_order_expectation": round(sum(expected) / len(expected), _ROUND) if expected else None,
            "selected_bars": [f"{b}:{pitch_name(h)}->{pitch_name(x)}" for b, h, x in chosen]}


def stat_low_curve(piece: Piece) -> dict:
    reg = piece.register["register"]
    nadir = reg["nadir"]
    value = int(nadir["midi"])
    runs = []
    for first, last in nadir["bars_at_extreme"]:
        start = first
        while start - 1 in piece.lo and piece.lo[start - 1] >= piece.lo[start]:
            start -= 1
        prev = piece.lo.get(first - 1)
        runs.append({"bars": [first, last], "at": piece.part.at(first), "phase": _phase(piece, first),
                     "previous_bar_low": _name(prev), "move_into_nadir": None if prev is None else value - prev,
                     "non_increasing_run_into_it": {"from_bar": start, "from": pitch_name(piece.lo[start]),
                                                    "semitones": value - piece.lo[start], "bars": first - start},
                     "lows": " ".join(f"{b}:{pitch_name(piece.lo[b])}" for b in range(first - _CONTOUR_BARS, first + _NADIR_AFTER_BARS + 1)
                                      if b in piece.lo)})
    return {"windows_4_bar_low": [f"{w['bars'][0]}-{w['bars'][1]} {pitch_name(w['lo'])} at {w['frac']}" for w in reg["windows_4_bar"]],
            "nadir": {"pitch": nadir["pitch"], "first_bar": nadir["first"]["bar"], "at": piece.part.at(nadir["first"]["bar"]),
                      "runs": runs},
            "pull_bottom_decile_low_next_bar_higher": _pull(piece.lo, top=False)}


# ----------------------------------------------------------------------------------------------
# G6 the climb and the retreat
# ----------------------------------------------------------------------------------------------

def _apex(piece: Piece) -> tuple[int, int, int]:
    """(apex pitch, first bar, last bar of the first run of bars sounding it) from register.yaml."""
    apex = piece.register["register"]["apex"]
    first_run = apex["bars_at_extreme"][0]
    assert apex["first"]["bar"] == first_run[0], f"{piece.part.label}: register.yaml apex first bar is not its first run"
    return int(apex["midi"]), int(first_run[0]), int(first_run[1])


def _envelope(values: dict[int, int], bar: int, width: int, forward: bool) -> int:
    span = range(bar, bar + width) if forward else range(bar - width + 1, bar + 1)
    return max(values[b] for b in span if b in values)


def _walk(values: dict[int, int], origin: int, width: int, band: int, step: int) -> tuple[int, int, bool] | None:
    """The bar nearest `origin` holding the walk's running minimum, that minimum, and whether the walk stopped on
    the band (False: it ran off the part's edge). See the docstring: ENVELOPE WALK."""
    best: tuple[int, int] | None = None
    bar = origin + step
    while bar in values:
        e = _envelope(values, bar, width, step > 0)
        if best is not None and e > best[1] + band:
            return best[0], best[1], True
        if best is None or e < best[1]:
            best = (bar, e)
        bar += step
    return None if best is None else (best[0], best[1], False)


def _line_move(d: int) -> str:
    if d == 0:
        return "repeat"
    if d < 0:
        return "away"
    return next(n for limit, n in ((_SEMITONE, "semitone"), (PIECE_STEP_MAX_SEMITONES, "tone"), (_THIRD_MAX, "third"),
                                   (sys.maxsize, "fourth_or_more")) if d <= limit)


def _tile_relation(x: Tile, y: Tile) -> str:
    """How tile y restates tile x: one exact figure (literal or transposed), its shape re-fitted, its contour, or new."""
    if x.exact == y.exact:
        moved = x.first is not None and y.first is not None and x.first != y.first
        return "exact_transposed" if moved else "exact_literal"
    if x.shape == y.shape:
        return "shape_kept_refit"
    return "contour_kept" if x.contour == y.contour else "new"


def _tile_pairs(piece: Piece, bar_a: int, bar_b: int) -> dict:
    """Tile relations at lags of one tile, one bar and two bars (a 2-bar sequence leg or an echo pair)."""
    tiles = [t for t in _tiles(piece) if bar_a <= t.bar <= bar_b]
    per_bar = piece.part.bar_len / Fraction(piece.section["tile_whole_notes"])
    assert per_bar.denominator == 1, f"{piece.part.label}: figures.yaml tile does not divide the bar"
    keys = ("exact_literal", "exact_transposed", "shape_kept_refit", "contour_kept", "new")
    out: dict = {"tiles": len(tiles), "classes": dict(Counter(t.klass for t in tiles).most_common())}
    for lag in sorted({1, int(per_bar), 2 * int(per_bar)}):
        pairs = list(zip(tiles, tiles[lag:]))
        kinds = Counter(_tile_relation(x, y) for x, y in pairs)
        out[f"lag_{lag}_tiles"] = {"pairs": len(pairs), **{k: kinds[k] for k in keys},
                                   "transpositions": [f"{x.position}->{y.position} {y.first - x.first:+d}" for x, y in pairs
                                                      if _tile_relation(x, y) == "exact_transposed"]}
    return out


def _how(piece: Piece, bar_a: int, bar_b: int, sign: int) -> dict:
    """How a stretch moves toward (sign +1: up, -1: down) its end, read from figure-window and bar highs."""
    tops = _figure_tops(piece, bar_a, bar_b)
    moves = [(y[1] - x[1]) * sign for x, y in zip(tops, tops[1:])]
    kinds = Counter(_line_move(d) for d in moves)
    toward = sum(1 for d in moves if d > 0)
    bar_moves = [(b, piece.hi[b + 1] - piece.hi[b]) for b in range(bar_a, bar_b) if b in piece.hi and b + 1 in piece.hi]
    sequences = [f"{s['tier']} {s['bars'][0]}-{s['bars'][1]} legs {s['legs']} leg {s['leg_bars']} bar(s) "
                 f"transposition {s['transposition_semitones']} {s['direction']}"
                 for s in piece.section["sequences"] if s["bars"][0] <= bar_b and s["bars"][1] >= bar_a]
    return {"figure_window_tops": " ".join(f"{label}:{pitch_name(p)}" for label, p in tops),
            "figure_window_top_moves": {k: kinds[k] for k in ("semitone", "tone", "third", "fourth_or_more", "repeat", "away")},
            "toward_share": _share(toward, len(moves)),
            "chromatic_share_of_toward_moves": _share(kinds["semitone"], toward),
            "bar_high_moves": " ".join(f"{b}->{b + 1}:{d:+d}" for b, d in bar_moves),
            "bar_high_moves_two_bars_apart": " ".join(
                f"{b}->{b + 2}:{piece.hi[b + 2] - piece.hi[b]:+d}" for b in range(bar_a, bar_b - 1)
                if b in piece.hi and b + 2 in piece.hi),
            "register_leaps_between_bar_highs": [f"{b}->{b + 1} {d:+d}" for b, d in bar_moves if d * sign >= _REGISTER_LEAP],
            "sequences_overlapping": sequences,
            "tiles": _tile_pairs(piece, bar_a, bar_b)}


def _chains(groups: list[tuple[int, ...]]) -> dict[tuple[int, int], tuple[int, int, tuple[int, int]]]:
    """(group, pitch) -> (rising step links, of them semitones, chain start) for the longest chain ending there."""
    best: dict[tuple[int, int], tuple[int, int, tuple[int, int]]] = {}
    for g, pitches in enumerate(groups):
        for p in pitches:
            chosen = (0, 0, (g, p))
            for back in range(1, _STRAND_REACH + 1):
                if g - back < 0:
                    break
                for q in groups[g - back]:
                    if not 0 < p - q <= PIECE_STEP_MAX_SEMITONES:
                        continue
                    links, semis, start = best[(g - back, q)]
                    option = (links + 1, semis + (p - q == _SEMITONE), start)
                    if option[:2] > chosen[:2]:
                        chosen = option
            best[(g, p)] = chosen
    return best


def _chain_start(piece: Piece, index: int, pitch: int) -> dict:
    onset = piece.onsets[index]
    return {"pitch": pitch_name(pitch), "bar": onset.bar, "slot": piece.part.slot(onset.offset, onset.bar)}


def stat_apex_chains(piece: Piece) -> dict:
    pitch, first_bar, run_end = _apex(piece)
    onsets = piece.onsets
    n = len(onsets)
    first = next(i for i, o in enumerate(onsets) if o.bar == first_bar and pitch in o.pitches)
    last = max(i for i, o in enumerate(onsets) if first_bar <= o.bar <= run_end and pitch in o.pitches)
    groups = [o.pitches for o in onsets]
    rise = _chains(groups)[(first, pitch)]
    fall = _chains(groups[::-1])[(n - 1 - last, pitch)]
    return {"apex_first_strike": _chain_start(piece, first, pitch),
            "rising_chain_into_first_strike": {"links": rise[0], "semitone_links": rise[1],
                                               "starts_at": _chain_start(piece, rise[2][0], rise[2][1])},
            "previous_onsets": _notes(onsets[max(0, first - _STRAND_REACH):first]),
            "apex_last_strike_in_first_run": _chain_start(piece, last, pitch),
            "falling_chain_from_last_strike": {"links": fall[0], "semitone_links": fall[1],
                                               "ends_at": _chain_start(piece, n - 1 - fall[2][0], fall[2][1])},
            "next_onsets": _notes(onsets[last + 1:last + 1 + _STRAND_REACH])}


def _stretch(piece: Piece) -> tuple[int, int]:
    """Bars from the widest climb start to the widest retreat end (the apex run where a walk finds none)."""
    pitch, first_bar, run_end = _apex(piece)
    width = max(_ENVELOPE_WIDTHS)
    climb = _walk(piece.hi, first_bar, width, _band(piece), -1)
    retreat = _walk(piece.hi, run_end, width, _band(piece), 1)
    return (first_bar if climb is None else climb[0] - width + 1,
            run_end if retreat is None else retreat[0] + width - 1)


def _band(piece: Piece) -> int:
    return int(piece.register["register"]["apex"]["band_semitones"])


def stat_climb(piece: Piece) -> dict:
    pitch, first_bar, _run_end = _apex(piece)
    out = {}
    for width in _ENVELOPE_WIDTHS:
        walk = _walk(piece.hi, first_bar, width, _band(piece), -1)
        if walk is None:
            out[f"width_{width}"] = None
            continue
        bar, low, stopped = walk
        out[f"width_{width}"] = {"start_envelope_bars": [bar - width + 1, bar], "start_high": pitch_name(low),
                                 "gain_semitones": pitch - low, "bars_to_apex": first_bar - bar, "start_at": piece.part.at(bar),
                                 "walk_ran_to_part_start": not stopped,
                                 "start_phase": _phase(piece, bar), "how": _how(piece, bar - width + 1, first_bar, 1)}
    return out


def stat_retreat(piece: Piece) -> dict:
    pitch, _first_bar, run_end = _apex(piece)
    out = {}
    for width in _ENVELOPE_WIDTHS:
        walk = _walk(piece.hi, run_end, width, _band(piece), 1)
        if walk is None:
            out[f"width_{width}"] = {"none": f"the part ends at the apex run (bar {run_end})"}
            continue
        bar, low, stopped = walk
        out[f"width_{width}"] = {"end_envelope_bars": [bar, bar + width - 1], "end_high": pitch_name(low),
                                 "loss_semitones": pitch - low, "bars_from_apex_run": bar - run_end,
                                 "end_at": piece.part.at(bar), "end_phase": _phase(piece, bar),
                                 "walk_ran_to_part_end": not stopped,
                                 "how": _how(piece, run_end, bar + width - 1, -1)}
    return out


def stat_apex_context(piece: Piece) -> dict:
    pitch, first_bar, run_end = _apex(piece)
    apex = piece.register["register"]["apex"]
    last = piece.arc["home_dominant_pedals"]["last"]
    blocks = [p for p in _bass_pedals(piece) if p["bars"][0] <= first_bar <= p["bars"][1]]
    contour = [b for b in range(first_bar - _CONTOUR_BARS, first_bar + _CONTOUR_BARS + 1) if b in piece.hi]
    return {"pitch": pitch_name(pitch), "band_semitones": _band(piece), "first_bar": first_bar, "first_run": [first_bar, run_end], "at": piece.part.at(first_bar),
            "bars_at_extreme": apex["bars_at_extreme"], "band_bar_runs": apex["band_bar_runs"],
            "phase": _phase(piece, first_bar), "key_region": _region(piece, first_bar),
            "bass_pedal_under_apex": [f"{p['pitch']} {p['bars'][0]}-{p['bars'][1]} {p['degree_home']} {p['harmony']}" for p in blocks],
            "last_home_dominant_pedal": None if last is None else f"{last['pitch']} {last['bars'][0]}-{last['bars'][1]}",
            "apex_first_bar_inside_last_home_dominant_pedal": None if last is None else last["apex_first_bar_inside"],
            "highest_bar_high_outside_the_width_2_climb_and_retreat": _runner_up(piece, pitch, *_stretch(piece)),
            "contour_bar_highs": " ".join(f"{b}:{pitch_name(piece.hi[b])}" for b in contour),
            "contour_bar_lows": " ".join(f"{b}:{pitch_name(piece.lo[b])}" for b in contour if b in piece.lo)}


def _runner_up(piece: Piece, pitch: int, lo: int, hi: int) -> dict | None:
    """The highest bar high outside bars lo..hi, and every bar sounding it."""
    rest = {b: v for b, v in piece.hi.items() if not lo <= b <= hi}
    if not rest:
        return None
    top = max(rest.values())
    return {"outside_bars": [lo, hi], "pitch": pitch_name(top), "below_apex_semitones": pitch - top,
            "bars": [b for b, v in sorted(rest.items()) if v == top]}


def stat_pull(pieces: dict[str, Piece]) -> dict:
    out = {label: _pull(p.hi, top=True) for label, p in pieces.items()}
    fam = [out[f"BWV {n}"] for n in _FAMILY]
    n = sum(r["bars_selected_with_a_next_bar"] for r in fam)
    back = sum(r["next_moves_back"] for r in fam)
    pairs = sum(r["baseline_all_bar_pairs"]["pairs"] for r in fam)
    all_back = sum(r["baseline_all_bar_pairs"]["moves_back"] for r in fam)
    weighted = sum(r["baseline_random_order_expectation"] * r["bars_selected_with_a_next_bar"] for r in fam)
    out["family_pooled_1007_1008_1009"] = {"bars_selected": n, "next_lower": back, "share": _share(back, n),
                                           "baseline_all_pairs_share": _share(all_back, pairs),
                                           "baseline_random_order_expectation": round(weighted / n, _ROUND) if n else None}
    return out


# ----------------------------------------------------------------------------------------------
# G9 openings
# ----------------------------------------------------------------------------------------------

def _pedals_over(piece: Piece, bar: int) -> list[str]:
    return [f"{p['pitch']} {p['position']} {p['bars'][0]}-{p['bars'][1]} {p['degree_home']} {p['harmony']}"
            for p in piece.arc["pedals"] if p["bars"][0] <= bar <= p["bars"][1]]


def stat_opening_bars(piece: Piece) -> list[dict]:
    tiles = _tiles(piece)
    rows = []
    for bar in range(piece.part.bar_lo, piece.part.bar_lo + _OPENING_BARS):
        windows = [w for w in piece.windows if w.bar == bar]
        rows.append({
            "bar": bar, "key_region": _region(piece, bar), "phase": _phase(piece, bar),
            "chords": [f"{w.wid} {w.chord} {w.degree_home} (tKeyArea {w.tkeyarea})" for w in windows],
            "lowest": [f"{w.wid} {pitch_name(w.lowest)} slot {w.lowest_slot}" for w in windows],
            "first_beat_bass": [_name(w.first_beat_bass) for w in windows],
            "bar_lo": _name(piece.lo.get(bar)), "bar_hi": _name(piece.hi.get(bar)),
            "tiles": [f"{t.position} {t.exact} {t.shape} {t.contour} {t.klass}" for t in tiles if t.bar == bar],
            "pedals": _pedals_over(piece, bar)})
    return rows


def _outside(piece: Piece, w: Window) -> list[str]:
    if w.root is None:
        return []
    tonic, mode = piece.part.home
    pcs = sorted((w.root + o) % _OCTAVE for o in QUALITY_OFFSETS[w.quality])  # lawcheck: L028 pitch-class fold of a chord template
    return [PITCH_CLASS_NAMES[pc] for pc in pcs if (pc - tonic) % _OCTAVE not in _COLLECTION[mode]]  # lawcheck: L028 pitch-class interval fold


def stat_opening_progression(piece: Piece) -> dict:
    departure = piece.arc["events"]["first_departure"]
    seam = departure["bars"][0]
    home = f"{PITCH_CLASS_NAMES[piece.part.home[0]]} {piece.part.home[1]}"
    upto = [w for w in piece.windows if w.bar <= seam]
    outside = next((w for w in piece.windows if _outside(piece, w)), None)
    foreign = sorted([(c["bar"], c["beat"], f"cadence ({c['grade']}) into {c['key']}") for c in piece.arc["cadences"] if c["key"] != home]
                     + [(bar, beat, f"tonicisation {rel} ({key}) from {src}") for bar, beat, rel, key, src in _tonicisations(piece)
                        if key != home])
    before = [w for w in upto if w.bar < seam]
    return {
        "first_departure": {"key": departure["key"], "relation": departure["relation"], "region_bars": departure["bars"],
                            "at": departure["at"], "entry": departure["entry"]},
        "bars_before_departure_region": seam - piece.part.bar_lo,
        "degrees_up_to_departure_bar": " ".join(f"{w.wid}:{w.degree_home}" for w in upto),
        "root_changes_before_departure_bar": sum(1 for x, y in zip(before, before[1:]) if x.root != y.root),
        "first_chord_outside_home_collection": None if outside is None else {
            "window": outside.wid, "chord": outside.chord, "degree_home": outside.degree_home,
            "outside_pitch_classes": _outside(piece, outside), "at": piece.part.at(outside.bar)},
        "first_arc_arrival_in_another_key_any_grade": None if not foreign else f"{foreign[0][0]}:{foreign[0][1]} {foreign[0][2]}",
        "first_graded_cadence_in_another_key": next((f"{c['bar']} {c['grade']} {c['key']} ({c['relation']})"
                                                     for c in piece.arc["cadences"] if c["grade"] in _GRADED and c["key"] != home), None),
        "opening_tonic_pedal": piece.arc["events"]["opening_tonic_pedal"],
        "first_graded_cadence": next((f"{c['bar']} {c['grade']} {c['key']} ({c['relation']})" for c in piece.arc["cadences"]
                                      if c["grade"] in _GRADED), None),
        "sequences_near_seam": [f"{s['tier']} {s['bars'][0]}-{s['bars'][1]} legs {s['legs']} {s['direction']}"
                                for s in piece.section["sequences"]
                                if s["bars"][0] <= seam + _SEAM_REACH and s["bars"][1] >= seam - _SEAM_REACH],
        "first_phases": piece.arc["events"]["phase_names"][:2],
    }


# ----------------------------------------------------------------------------------------------
# Validation
# ----------------------------------------------------------------------------------------------

def validate_first_beat_bass(pieces: dict[str, Piece]) -> dict:
    rows, agree, n = [], 0, 0
    for label, piece in pieces.items():
        for c in piece.arc["cadences"]:
            dom = _BAR_BEAT.match(c["dominant"])
            assert dom is not None, f"{label}: arc.yaml cadence dominant {c['dominant']!r} is not 'bar:beat chord'"
            pair = (piece.window_at(int(dom.group(1)), int(dom.group(2))), piece.window_at(c["bar"], c["beat"]))
            mine = [None if w.first_beat_bass is None else PITCH_CLASS_NAMES[w.first_beat_bass % _OCTAVE] for w in pair]  # lawcheck: L028 pitch-class fold
            n += 1
            ok = mine == list(c["first_beat_bass"])
            agree += ok
            if not ok:
                rows.append(f"{label} {c['bar']}: arc {c['first_beat_bass']} here {mine}")
    return {"cadences": n, "agree": agree, "disagreements": rows}


def validate_lowest(pieces: dict[str, Piece]) -> dict:
    out = {}
    for label, piece in pieces.items():
        differ = [f"{w.wid} strands {pitch_name(w.lowest)} struck {_name(w.struck_lowest)}"
                  for w in piece.windows if w.struck_lowest != w.lowest]
        out[label] = {"windows": len(piece.windows), "agree": len(piece.windows) - len(differ), "differ": differ}
    return out


def validate_bar_highs(pieces: dict[str, Piece]) -> dict:
    out = {}
    for label, piece in pieces.items():
        tops: dict[int, int] = {}
        for name, pitch in _figure_tops(piece, piece.part.bar_lo, piece.part.bar_hi):
            bar = int(name.split(".")[0])
            tops[bar] = max(tops.get(bar, pitch), pitch)
        differ = [f"{b}: register {pitch_name(v)} figure windows {_name(tops.get(b))}" for b, v in sorted(piece.hi.items())
                  if tops.get(b) != v]
        out[label] = {"bars": len(piece.hi), "agree": len(piece.hi) - len(differ), "differ": differ}
    return out


def validate_hand(pieces: dict[str, Piece], g5: dict, g6: dict, g9: dict) -> dict:
    rows = []
    for number, bars in _HAND_OPENING.items():
        piece = pieces[f"BWV {number}"]
        for bar, (low, high) in enumerate(bars, start=piece.part.bar_lo):
            got = (pitch_name(min(w.lowest for w in piece.windows if w.bar == bar)), pitch_name(piece.hi[bar]))
            rows.append(_hand_row(f"BWV {number} opening bar {bar} lowest/highest", [low, high], list(got)))
    for number, (outside_bar, pedal) in _HAND_OPENING_HARMONY.items():
        prog = g9[f"BWV {number}"]["progression"]
        first = prog["first_chord_outside_home_collection"]
        got_bar = None if first is None else int(first["window"].split(".")[0])
        got_bar = got_bar if got_bar is not None and got_bar <= _OPENING_BARS else None
        opening = prog["opening_tonic_pedal"]
        got_pedal = None if opening is None else f"{opening['pitch']} {opening['bars'][0]}-{opening['bars'][1]}"
        rows.append(_hand_row(f"BWV {number} first chord outside the home collection (bars 1-8)", outside_bar, got_bar))
        rows.append(_hand_row(f"BWV {number} opening tonic pedal", pedal, got_pedal))
    for number, (bar, pitch, links, semis, start, fall, fall_semis) in _HAND_APEX.items():
        chains = g6[f"BWV {number}"]["apex_chains"]
        rise = chains["rising_chain_into_first_strike"]
        got_start = rise["starts_at"]["pitch"] if rise["links"] else None
        rows.append(_hand_row(f"BWV {number} apex first bar and pitch", [bar, pitch],
                              [chains["apex_first_strike"]["bar"], chains["apex_first_strike"]["pitch"]]))
        rows.append(_hand_row(f"BWV {number} rising chain into the apex (links, semitone links, start)",
                              [links, semis, start], [rise["links"], rise["semitone_links"], got_start]))
        down = chains["falling_chain_from_last_strike"]
        rows.append(_hand_row(f"BWV {number} falling chain from the apex (links, semitone links)", [fall, fall_semis],
                              [down["links"], down["semitone_links"]]))
    for number, (start, gain, end, loss) in _HAND_WALK.items():
        climb = g6[f"BWV {number}"]["climb"]["width_1"]
        rows.append(_hand_row(f"BWV {number} climb width 1 (start bar, gain)", [start, gain],
                              [climb["start_envelope_bars"][1], climb["gain_semitones"]]))
        if end is None:
            continue
        retreat = g6[f"BWV {number}"]["retreat"]["width_1"]
        rows.append(_hand_row(f"BWV {number} retreat width 1 (end bar, loss)", [end, loss],
                              [retreat.get("end_envelope_bars", [None])[0], retreat.get("loss_semitones")]))
    for number, edges in _HAND_PEDAL_EDGES.items():
        table = g5[f"BWV {number}"]["pedal_edges"]["pedals"]
        for pitch, bar, before, after in edges:
            row = next((r for r in table if r["pitch"] == pitch and r["bars"][0] == bar), None)
            got = None if row is None else [None if row["entry"] is None else row["entry"]["lowest"],
                                            None if row["exit"] is None else row["exit"]["lowest"]]
            rows.append(_hand_row(f"BWV {number} pedal {pitch} from bar {bar}: previous / next bar lowest", [before, after], got))
    return {"checks": len(rows), "agree": sum(1 for r in rows if r["agree"]), "rows": rows}


def _hand_row(name: str, expected: object, measured: object) -> dict:
    return {"check": name, "expected": expected, "measured": measured, "agree": expected == measured}


# ----------------------------------------------------------------------------------------------
# Driver
# ----------------------------------------------------------------------------------------------

def _g5(piece: Piece) -> dict:
    windows, bars = _window_points(piece, "lowest"), _bar_points(piece)
    return {"windows": len(piece.windows),
            "bar_lows": {"moves": stat_bass_moves(bars), "runs": stat_bass_runs(piece, bars),
                         "leaps": stat_bass_leaps(piece, bars, by_bar=True)},
            "window_lowest": {"moves": stat_bass_moves(windows), "runs": stat_bass_runs(piece, windows),
                              "leaps": stat_bass_leaps(piece, windows, by_bar=False)},
            "window_first_beat_bass": {"moves": stat_bass_moves(_window_points(piece, "first_beat_bass"))},
            "pedal_edges": stat_pedal_edges(piece),
            "arrivals": stat_arrival_bass(piece),
            "low_curve": stat_low_curve(piece)}


def _g6(piece: Piece) -> dict:
    return {"apex": stat_apex_context(piece), "apex_chains": stat_apex_chains(piece),
            "climb": stat_climb(piece), "retreat": stat_retreat(piece)}


def _negative_results(g5: dict, g6: dict, g9: dict) -> dict:
    out: dict = {}
    for series in ("bar_lows", "window_lowest"):
        tables = {label: v[series]["leaps"]["arrival_tags_by_move_group"] for label, v in g5.items()}
        out[f"{series}_leaps_not_more_often_on_form_events_than_all_moves"] = [
            f"{label}: leaps {t['leap']['on_any_form_event_share']} (n {t['leap']['n']}) vs all moves "
            f"{t['all']['on_any_form_event_share']} (n {t['all']['n']})"
            for label, t in tables.items()
            if (t["leap"]["on_any_form_event_share"] or 0) <= (t["all"]["on_any_form_event_share"] or 0)]
        persistence = {label: v[series]["moves"]["direction_persistence"] for label, v in g5.items()}
        out[f"{series}_direction_persistence_not_above_chance"] = [
            f"{label}: {d['share']} (n {d['pairs']}) vs chance {d['chance']}" for label, d in persistence.items()
            if (d["share"] or 0) <= (d["chance"] or 0)]
    out["apex_reached_without_a_rising_step_chain"] = [
        label for label, v in g6.items() if v["apex_chains"]["rising_chain_into_first_strike"]["links"] == 0]
    out["no_retreat_beyond_the_band_width_1"] = [
        label for label, v in g6.items()
        if v["retreat"]["width_1"].get("loss_semitones", 0) <= v["apex"]["band_semitones"]]
    out["openings_without_a_bass_pedal"] = [label for label, v in g9.items() if v["progression"]["opening_tonic_pedal"] is None]
    out["openings_without_a_chord_outside_home_collection_in_bars_1_8"] = [
        label for label, v in g9.items() if v["progression"]["first_chord_outside_home_collection"] is None
        or int(v["progression"]["first_chord_outside_home_collection"]["window"].split(".")[0]) > _OPENING_BARS]
    return out


_HEADER: str = """\
# PLAN LAYERS of Bach's solo-cello preludes (round 2, S3): the bass as a plan (G5), the climb to the highest note
# and the retreat (G6), the openings (G9). Written by tools/research/mine_cello_prelude_plan.py; method in its docstring.
# Reuses data/mined/cello_preludes/{strands,implied_harmony,register,arc,figures}.yaml (stamps asserted) and reads
# corpus/canonical.db notes only for first/last-beat basses, figure-window highs, apex step chains and edge contexts.
# NO VOICE SEPARATION: 'lowest' / 'highest' are per-window statistics (strands.yaml), never per-note voice labels.
# Bars 1-based; `at` = (bar - 1) / bars; a window is bar.n (n = its number in the bar); slots count the part's
# currency from the bar (pedal strikes, chain notes) or the window (strands.yaml's lowest_slot). Degrees in G5
# arrivals are semitones above the ARRIVAL key's tonic named against the major scale (1 b2 2 b3 3 4 #4 5 b6 6 b7 7).
# G5/G6 parts: BWV 1007 1008 1009 (family) and 1012 (arc-shape example); G9 adds BWV 1010 as contrast.
# n is tiny (3 family preludes): read per prelude, never pooled alone.
# Regenerate: .venv\\Scripts\\python.exe tools\\research\\mine_cello_prelude_plan.py --db <main>\\corpus\\canonical.db
"""


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", type=Path, required=True)
    args = ap.parse_args(argv)
    assert args.db.is_file(), f"corpus DB not found: {args.db} (it lives in the main checkout's corpus\\)"
    conn = sqlite3.connect(f"file:{args.db.resolve().as_posix()}?mode=ro", uri=True)
    require_current_interpret(conn, str(args.db))
    ids = _select(conn, _OPENING_PARTS)
    docs = {name: _load(name) for name in ("implied_harmony.yaml", "figures.yaml", "register.yaml", "arc.yaml", "strands.yaml")}
    stamp = to_json(stamp_of(conn, str(args.db)))
    inputs = _check_inputs(docs, stamp, ids)
    pieces = {f"BWV {n}": _piece(conn, n, ids[n], docs) for n in _OPENING_PARTS}
    conn.close()
    arc_pieces = {f"BWV {n}": pieces[f"BWV {n}"] for n in _ARC_PARTS}
    g5 = {label: _g5(p) for label, p in arc_pieces.items()}
    g6 = {label: _g6(p) for label, p in arc_pieces.items()}
    g9 = {label: {"bars": stat_opening_bars(p), "progression": stat_opening_progression(p)} for label, p in pieces.items()}
    doc = {
        "meta": {"measure": "S3 plan layers: bass as a plan (G5), climb and retreat (G6), openings (G9)",
                 "tool": "tools/research/mine_cello_prelude_plan.py",
                 "slice": {"catalog": _CATALOG, "numbers": list(_OPENING_PARTS), "ordinal": _ORDINAL, "preferred": 1,
                           "query": _SELECT_SQL, "g5_g6_parts": list(_ARC_PARTS), "family": list(_FAMILY)},
                 "movement_ids": {f"BWV {k}": v for k, v in ids.items()},
                 "corpus": stamp, "interpret_version": INTERPRET_VERSION, "inputs": inputs,
                 "parameters": {"opening_bars": _OPENING_BARS, "contour_bars": _CONTOUR_BARS, "envelope_widths": list(_ENVELOPE_WIDTHS),
                                "extreme_band_semitones": "register.yaml apex band_semitones", "decile": _DECILE,
                                "strand_reach_onset_groups": _STRAND_REACH, "register_leap_semitones": _REGISTER_LEAP,
                                "step_max_semitones": PIECE_STEP_MAX_SEMITONES, "leap_min_semitones": PIECE_LEAP_MIN_SEMITONES}},
        "validation": {"hand_read": validate_hand(pieces, g5, g6, g9),
                       "first_beat_bass_vs_arc_cadences": validate_first_beat_bass(arc_pieces),
                       "window_lowest_notes_vs_strands": validate_lowest(pieces),
                       "bar_high_from_figure_windows_vs_register": validate_bar_highs(pieces)},
        "negative_results": _negative_results(g5, g6, g9),
        "g6_pull_top_decile_next_bar_lower": stat_pull(arc_pieces),
        "g5_bass": g5,
        "g6_climb": g6,
        "g9_openings": g9,
    }
    _OUT_YAML.write_text(_HEADER + yaml.safe_dump(doc, sort_keys=False, default_flow_style=None, width=140,
                                                  allow_unicode=False), encoding="utf-8")
    hand = doc["validation"]["hand_read"]
    print(f"hand-read {hand['agree']}/{hand['checks']}; first-beat bass vs arc "
          f"{doc['validation']['first_beat_bass_vs_arc_cadences']['agree']}/{doc['validation']['first_beat_bass_vs_arc_cadences']['cadences']}")
    for row in hand["rows"]:
        if not row["agree"]:
            print(f"  HAND MISMATCH {row['check']}: expected {row['expected']} measured {row['measured']}")
    print(f"wrote {_OUT_YAML}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
