# lawcheck: M008 measurement tool, one function per statistic
r"""Measure TEXTURE CHANGES against FORM EVENTS, and every MULTI-STOP, in Bach's solo-cello preludes
(cello-prelude round 2, S4: design-doc gaps G3 and G7).

    .venv\Scripts\python.exe tools\mine_cello_prelude_texture.py --db D:\projects\serenda\corpus\canonical.db

Writes data/mined/cello_preludes/texture.yaml. A measurement, never a gate: exit code 0.

POPULATION. The PREFERRED movement 1 of BWV 1007, 1008, 1009 (the family, operator ruling R1), selected by
catalogue (tMovement -> tFile -> tWork), never by id. BWV 1010 and 1012 are read for G7's final chord only.
Each is one metre segment (asserted). Bars are 1-based; a POSITION is (bar - 1) / bars.

INPUTS (round-1 data, REUSED, never re-derived; each asserted to carry this corpus's stamp and movement ids):
  * arc.yaml -- the FORM EVENTS: key regions, graded cadences, tonicisations, half cadences, bass pedals,
    phases (names and what opened each), the close window;
  * figures.yaml -- per-bar figure class, stable family passages, exact-period regions (the figure unit),
    bar currency runs, stream breaks, fast runs, silences, restatements;
  * register.yaml -- per-bar lowest / highest / median pitch; its multi-stop inventory (a cross-check);
  * implied_harmony.yaml -- M2's chord grid, read at each multi-stop (its reader errors are inherited);
  * the notes (tNote onset/release ticks, both actuators merged, junk excluded) for the co-onset groups,
    their gates, the silences around them and the note-by-note approach to the final chord.
  Definitions the round-1 tools own are IMPORTED from them, never restated: the figure families and the
  step size (figures), the open strings and the octave (register), the pedal-block length, the close window
  and the silence floor (arc; asserted equal to arc.yaml's recorded parameters).

G3 METHOD.
  * FORM EVENTS, each a point in whole notes from the movement start: KEY_REGION (every arc region after
    the first, at its first bar and beat), CADENCE (graded cadences at bar:beat), TONICISATION (arrival
    bar:beat), HALF_CADENCE (bar), PEDAL_BLOCK_START / PEDAL_BLOCK_END (arc's bass pedals under changing
    harmony of >= the arc block length: the first bar, and the bar after the last), RETURN (a figures.yaml
    restatement -- identical bar class, bar-1 recurrence of class literal/octave/transposed/near, or a
    non-immediate passage return -- whose source and target bars lie in different arc phases, so a
    sequence leg inside one phase is not a return), PHASE_BOUNDARY (every arc phase after the first).
    A phase boundary opened ONLY by texture reasons (a figure-family change, a silence, a non-bass
    reiterated pedal) is PHASE_BOUNDARY_TEXTURE: comparing texture with it would be circular.
    EVENT SETS: INDEPENDENT (primary) = every kind except phase_boundary_texture; MAJOR = key_region,
    cadence, half_cadence, pedal-block start/end, return (no tonicisations, no phase boundaries: the
    sparse, structural events); ALL = independent + phase_boundary_texture. Each kind is also tested alone.
  * TEXTURE CHANGES, each a point: FIGURE_FAMILY (a bar whose figures.yaml family differs from the
    previous bar's), FIGURE_FAMILY_STABLE (variant: the start of a stable family passage of a different
    family from the previous passage), UNIT (the first bar of an exact-period region and the bar after
    it ends), NOTE_VALUE (the first bar of each bar-currency run after the first), RHYTHM_BREAK (a stream
    break -- an IOI >= 2x the currency -- chained with the breaks that follow it without a gap, at the
    first; and the start of every 32nd-note fast run), SILENCE (the onset that follows a gap >= the silence
    floor), MULTISTOP (the first co-onset group of a run of consecutive co-onset groups), REGISTER_LEAP (a
    bar whose lowest, highest or median pitch moves >= an octave from the previous bar's). ANY = the union
    of all classes but figure_family_stable; ANY_NON_FAMILY = ANY without figure_family (bar-level family
    changes fill about half the bars and would otherwise dominate the union). A change at the part's
    first instant is not a change.
  * DISTANCE: for every change the signed distance to the nearest event (change - event; negative = the
    change comes first), in beats (the metre's denominator unit) and bars.
  * BASELINE: a CIRCULAR SHIFT of the change positions by every whole number of bars 1..bars-1 modulo the
    part length, events held fixed. Whole bars keep each change's metric position, so the null does not
    reward the trivial alignment of bar-line changes with bar-line events. Per shift: the mean absolute
    distance and the count of coincident changes (distance 0). P_AS_CLOSE = the share of shifts whose mean
    distance is <= the observed; P_AS_COINCIDENT = the share of shifts with >= as many coincident
    changes. Small = texture changes sit nearer form events than their own spacing explains. POOLED over
    the three preludes: every combination of per-prelude shifts (up to 41 x 62 x 87), statistic = the
    total over preludes. BODY: the same test with the close window (arc's last bars) cut off both
    changes and events, shifting within the body.
  * PHASE TYPES: every arc phase's bars counted by figure family; phase names pooled by name and by TYPE
    (`_phase_type`: opening, spin, sequence, dominant_pedal, other_bass_pedal, reiterated_pedal,
    tonic_pedal_close, return, close; a `_to_close` suffix is dropped and flagged).

G7 METHOD.
  * A MULTI-STOP is a CO-ONSET GROUP: >= 2 notes on one onset tick (both actuators; unisons kept). KIND:
    CHORD (>= 3 distinct pitches), DYAD (2), UNISON (1 distinct pitch), TRILL_OVERLAP (a dyad a step apart
    with a figures.yaml fast run starting within a beat: a trill's first note sounding over its main note).
  * GEOMETRY [MEAS]: pitches, intervals from the lowest (semitones and mod 12), note count, the lowest note
    and whether it is an open-string pitch (C2 G2 D3 A3), gates in beats, actuators.
  * SPREAD [MEAS]: whether the MIDI rolls a chord -- the nearest DIFFERENT onset before and after the group,
    and per prelude every pair of distinct onsets closer than `_ROLL_WINDOW` (a 64th).
  * CHORD [READER]: M2's span covering the onset (root, quality, degree in the home key, M2 inversion),
    the function of the GROUP's own lowest note in that chord, the group's pitch classes outside the chord
    and the chord tones it omits; beside it the templates (triads, sevenths) that contain the group's
    pitch-class set on its own [MEAS]. HAND readings for every group in 1007/1008/1009 and 1010's final.
  * CONTEXT [MEAS]: final bar; a graded / half cadence or tonicisation arriving at, or taking its dominant
    from, the group's bar and beat; arc pedals over the bar; a silence (>= the floor) before or after; the
    inter-onset interval to the next onset (a chord STROKE); arc phase or key region starting at the bar;
    inside arc's close window; the run of consecutive multi-stops it belongs to.
  * FINAL CHORD: the last co-onset group, whether it sits in the last bar, and the approach -- the last two
    bars before the final bar, note by note from the DB [MEAS], M2's chords there [READER] and a hand
    reading [HAND].

VALIDATION. (1) The co-onset inventory against register.yaml's multi-stops plus its dropped same-pitch
duplicates. (2) The hand chord readings against M2 (root and quality agreement). (3) A hand list of the
texture changes read from BWV 1007's notes BEFORE the detector first ran, against the detected union.
(4) Per arc phase, arc's own figure-class counts against the per-bar classes read here.

Deterministic: no RNG, sorted iteration, exact Fractions for time.
"""
from __future__ import annotations

import argparse
import itertools
import sqlite3
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from statistics import median

import yaml

from analysis.io.canonical_grid import MovementGrid, movement_grid
from analysis.io.corpus_provenance import require_current_interpret, stamp_of, to_json
from analysis.io.corpus_reader import pitch_name
from common.constants import PITCH_CLASS_NAMES
from mine_cello_prelude_arc import _CLOSE_BARS, _PEDAL_BLOCK_BARS, _SILENCE_MIN, _TIME_GRID
from mine_cello_prelude_figures import _FAMILY_OF, _FLOURISH_IOI, _STEP_MAX
from mine_cello_prelude_register import _CELLO as _OPEN_STRINGS
from mine_cello_prelude_register import _OCTAVE
from theory.chord_spelling import QUALITY_TEMPLATES, quality_pcs

_REPO: Path = Path(__file__).resolve().parents[1]
_DATA: Path = _REPO / "data" / "mined" / "cello_preludes"
_OUT_YAML: Path = _DATA / "texture.yaml"
_ARC_YAML: Path = _DATA / "arc.yaml"
_FIGURES_YAML: Path = _DATA / "figures.yaml"
_REGISTER_YAML: Path = _DATA / "register.yaml"
_HARMONY_YAML: Path = _DATA / "implied_harmony.yaml"

_CATALOG: str = "BWV"
_ORDINAL: int = 1
_CORE: tuple[str, ...] = ("1007", "1008", "1009")
_CONTRAST: tuple[str, ...] = ("1010", "1012")
_SELECT_SQL: str = (
    "SELECT m.ID, w.catalog_number FROM tMovement m JOIN tFile f ON f.ID = m.file "
    "JOIN tWork w ON w.ID = f.work WHERE m.preferred = 1 AND w.catalog = ? AND m.ordinal = ? "
    "AND w.catalog_number = ?")
_NOTE_SQL: str = (
    "SELECT n.onset_tick, n.release_tick, n.midiNote, a.ordinal, n.velocity FROM tNote n JOIN tActuator a ON a.ID = n.actuator "
    "LEFT JOIN tNoteJunk j ON j.note = n.ID WHERE a.movement = ? AND j.note IS NULL "
    "ORDER BY n.onset_tick, n.midiNote, a.ordinal")

_PC: int = 12
_ROLL_WINDOW: Fraction = Fraction(1, 64)    # whole notes: distinct onsets this close would be a spread chord
_DECIMALS: int = 3
_BEAT_DECIMALS: int = 4
_MIN_CHORD_PITCHES: int = 3
_TRIAD_SIZE: int = 3

# Event kinds and sets (docstring).
_K_REGION: str = "key_region"
_K_CADENCE: str = "cadence"
_K_TONICISATION: str = "tonicisation"
_K_HALF: str = "half_cadence"
_K_BLOCK_START: str = "pedal_block_start"
_K_BLOCK_END: str = "pedal_block_end"
_K_RETURN: str = "return"
_K_PHASE: str = "phase_boundary"
_K_PHASE_TEXTURE: str = "phase_boundary_texture"
_EVENT_KINDS: tuple[str, ...] = (_K_REGION, _K_CADENCE, _K_TONICISATION, _K_HALF, _K_BLOCK_START, _K_BLOCK_END,
                                 _K_RETURN, _K_PHASE, _K_PHASE_TEXTURE)
_EVENT_SETS: dict[str, frozenset[str]] = {
    "independent": frozenset(_EVENT_KINDS) - {_K_PHASE_TEXTURE},
    "major": frozenset({_K_REGION, _K_CADENCE, _K_HALF, _K_BLOCK_START, _K_BLOCK_END, _K_RETURN}),
    "all": frozenset(_EVENT_KINDS),
}
_PRIMARY_SET: str = "independent"
# Phase-boundary reasons arc derives from the TEXTURE itself (a boundary opened only by these is circular).
_TEXTURE_REASONS: tuple[str, ...] = ("figure family", "silence", "upper pedal", "inner pedal", "lower pedal")
_RETURN_BAR1_CLASSES: frozenset[str] = frozenset({"literal", "octave", "transposed", "near"})

# Texture classes (docstring).
_C_FAMILY: str = "figure_family"
_C_FAMILY_STABLE: str = "figure_family_stable"
_C_UNIT: str = "unit"
_C_VALUE: str = "note_value"
_C_BREAK: str = "rhythm_break"
_C_SILENCE: str = "silence"
_C_MULTISTOP: str = "multistop"
_C_REGISTER: str = "register_leap"
_C_ANY: str = "any"
_C_ANY_NON_FAMILY: str = "any_non_family"
_PRIMARY_CLASSES: tuple[str, ...] = (_C_FAMILY, _C_UNIT, _C_VALUE, _C_BREAK, _C_SILENCE, _C_MULTISTOP, _C_REGISTER)
_CLASSES: tuple[str, ...] = _PRIMARY_CLASSES + (_C_FAMILY_STABLE, _C_ANY, _C_ANY_NON_FAMILY)
_REGISTER_SERIES: tuple[str, ...] = ("lo", "hi", "median")

# Multi-stop kinds.
_M_CHORD: str = "chord"
_M_DYAD: str = "dyad"
_M_UNISON: str = "unison"
_M_TRILL: str = "trill_overlap"
_FUNCTION_OF_OFFSET: dict[int, str] = {0: "root", 3: "third", 4: "third", 6: "fifth", 7: "fifth", 8: "fifth",
                                       9: "seventh", 10: "seventh", 11: "seventh"}

# HAND READINGS of every multi-stop in BWV 1007, 1008 and 1009 and of 1010's final chord, read from the notes
# (the DB, bars around each group) before this tool first ran: (BWV, bar, beat, root, quality, function of
# the group's lowest note, reading). Quality is M2's vocabulary where one fits; `sus4` = a triad with its
# fourth in place of its third; a dyad or unison carries the harmony of its beat.
_HAND_CHORDS: tuple[tuple[str, int, str, str, str, str, str], ...] = (
    ("1007", 33, "3.75", "D", "major", "fifth",
     "unison A3 inside the A3 bariolage (open A3 doubling the stopped A3); bar 33 is V (D) over D3"),
    ("1007", 35, "2.75", "A", "minor7", "root",
     "unison A3 on the bariolage; bar 35 sounds only C4 B3 A3 G3 over the repeated A3: ii7 with B passing"),
    ("1007", 35, "3.75", "A", "minor7", "root", "as 35:2.75"),
    ("1007", 36, "1.25", "A", "dom7", "root",
     "unison A3; bar 36 is the repeated A3 under G3 F#3 E3: V7/V without its third, into V at bar 37"),
    ("1007", 36, "2.25", "A", "dom7", "root", "as 36:1.25"),
    ("1007", 42, "1", "G", "major", "root", "final I, G2 B3 G4: no fifth; follows V7 over the D3 pedal"),
    ("1008", 48, "1", "C#", "diminished", "fifth",
     "C#-E-G over G2 = the dominant seventh of D minor without its root, after bar 47's G#dim7 (viio7/V); "
     "a quarter-note stroke then two beats of silence; bar 49 turns to G minor"),
    ("1008", 54, "1", "C#", "dim7", "root",
     "C#2 A#2 G3 = C# dim7 without E (viio7 of D minor), root position; a falling scale follows to D2 (i) at 55"),
    ("1008", 59, "1", "A", "dom7", "root", "V7 without fifth over the A2 pedal, whole-bar stroke"),
    ("1008", 60, "1", "D", "minor", "fifth", "i6/4 over the A2 pedal"),
    ("1008", 61, "1", "A", "sus4", "root",
     "V with its fourth suspended: D4 over A2 E3, falling to C#4 at bar 62 (no G or A#: not E half-dim7)"),
    ("1008", 62, "1", "A", "major", "root", "V"),
    ("1008", 63, "1", "D", "minor", "root", "final i, doubled root; C#4 rises to D4, the A2 bass falls a fifth"),
    ("1009", 77, "1", "G", "dom7", "seventh",
     "V4/2, all four tones; a quarter-note stroke, two beats of silence, F2 resolves to E2 (I6) at bar 78"),
    ("1009", 79, "1", "A", "halfdim7", "fifth",
     "A-C-D#-G without C over the chromatic bass E2-D#2-D2-C2 (bars 78-81): iio7 of V; G2 open-string common tone"),
    ("1009", 80, "1", "G", "dom7", "fifth", "V4/3, a stroke then silence"),
    ("1009", 81, "1", "C", "major", "root", "I, doubled root, open C2 and G2"),
    ("1009", 81, "2", "G", "sus4", "root",
     "G2 D3 held two beats under C4, which falls to B3 on beat 3: V4-3 (the C2 is not re-struck)"),
    ("1009", 82, "1", "C", "major", "root", "I over the C2 tonic pedal"),
    ("1009", 83, "1", "C", "dom7", "root", "I7 = V7/IV over the pedal"),
    ("1009", 84, "1", "F", "major", "fifth", "IV6/4 over the pedal"),
    ("1009", 85, "1", "B", "dim7", "pedal",
     "B-D-G#(=A-flat) without F over the C2 pedal: viio7 of C, the pedal formula I I7 IV6/4 viio7 I; "
     "its D and B rise to E and C in the sixths that follow"),
    ("1009", 85, "2", "B", "diminished", "third", "sixth D3+B3: the viio7 kept"),
    ("1009", 85, "2.25", "C", "major", "third", "sixth E3+C4: I"),
    ("1009", 85, "2.5", "B", "diminished", "third", "as 85:2"),
    ("1009", 85, "2.75", "C", "major", "third", "as 85:2.25"),
    ("1009", 85, "3", "B", "diminished", "third", "as 85:2"),
    ("1009", 85, "3.25", "C", "major", "third", "as 85:2.25"),
    ("1009", 85, "3.5", "B", "diminished", "third", "as 85:2"),
    ("1009", 85, "3.75", "C", "major", "third", "as 85:2.25"),
    ("1009", 86, "1.25", "G", "major", "third",
     "not a chord: the trill's first C4 (a 32nd) sounds over the B3 16th; a leading-tone trill of V"),
    ("1009", 88, "1", "C", "major", "root", "final I, a quarter-note chord, open C2 and G2"),
    ("1010", 91, "1", "D#", "major", "root", "final I (E-flat), root position, a quarter-note chord"),
)
_HAND_QUALITY_ONLY: frozenset[str] = frozenset({"sus4"})

# HAND READING of the approach to the final chord: the last two bars before the final bar and the final bar.
_HAND_APPROACH: dict[str, dict[int, str]] = {
    "1007": {40: "V with a suspended fourth over the D3 pedal: G4 A3 D3, no C or E (M2's ii7 needs them)",
             41: "V7: F#4 (the G4 falls to it), C4 (the seventh), D3",
             42: "I: C4 -> B3 and F#4 -> G4 resolve in register; the D3 bass falls to G2"},
    "1008": {61: "V with a suspended fourth: A2 E3 D4 held a bar",
             62: "V: A2 E3 C#4 (D4 -> C#4 across the bar line)",
             63: "i: D2 A2 F3 D4; C#4 -> D4, bass A2 -> D2"},
    "1009": {86: "V: B3, then a 32nd-note trill C4/B3 with no bass, the leading tone trilled",
             87: "I: C4 then a falling C-major scale to C3 and G2 E2 G2 -- bar 1 restated literally",
             88: "I: C2 G2 E3 C4, a quarter-note chord after the G2 that ends bar 87"},
    "1010": {89: "V7 of E-flat (low confidence): a rising scale from B-flat carrying A-flat; M2 reads IM7",
             90: "V7: a D/E-flat 32nd trill (the leading tone) then a falling B-flat7 scale to F2",
             91: "I: E-flat2 B-flat2 G3 E-flat4, a quarter-note chord; bass F2 -> E-flat2"},
    "1012": {102: "V7: C#4 E4 G4 A4 with passing D, F#, B rising to C#5 (M2's C# half-dim7 is its rootless form)",
             103: "I: a falling D-major arpeggio D5 to F#3",
             104: "I: the arpeggio falls to D2 and rises D2 A2 F#3 D4; the last sound is a held single D4, no chord"},
}

# HAND-COMPUTED nearest independent events for a sample of texture changes (read off form_events by hand):
# (BWV, change bar:beat, class, nearest event bar:beat, signed distance in beats).
_HAND_DISTANCES: tuple[tuple[str, str, str, str, Fraction], ...] = (
    ("1007", "22:2.5", "rhythm_break", "25:1", Fraction(-21, 2)),
    ("1007", "39:1", "unit", "37:3", Fraction(6)),
    ("1007", "23:1", "register_leap", "25:1", Fraction(-8)),
    ("1008", "49:1", "silence", "47:1", Fraction(6)),
    ("1008", "54:1", "multistop", "53:1", Fraction(3)),
    ("1009", "86:1.25", "multistop", "86:1", Fraction(1, 4)),
    ("1009", "2:1", "register_leap", "4:1", Fraction(-6)),
    ("1009", "72:1", "register_leap", "74:1", Fraction(-6)),
)

# HAND LIST of the texture changes heard in BWV 1007, read from its notes BEFORE the detector first ran:
# bar -> what changes.
_HAND_TEXTURE_1007: dict[int, str] = {
    5: "the eight-note broken-chord unit gives way to a mixed figure",
    6: "a G3/A3 step oscillation over C#3",
    8: "the bass drops to E2, a new broken-chord figure",
    13: "a new D#3/F#3/A3 figure",
    14: "a falling scale",
    15: "a C3/D3 oscillation over F#2",
    16: "the opening broken-chord type returns over G2",
    19: "a scale falling to D2",
    20: "a new low figure on C#2 then C2",
    22: "a held D4 breaks the sixteenths",
    23: "a rising scale in a higher register",
    29: "an eighth D2 then falling scale legs",
    31: "the A3 bariolage begins",
    33: "unison double stops on A3 begin",
    37: "the D3 pedal alternation and chromatic climb",
    39: "the apex G4 alternation figure",
    42: "the final chord",
}


# ----------------------------------------------------------------------------------------------
# Data
# ----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Note:
    tick: int
    release: int
    midi: int
    actuator: int
    velocity: int
    at: Fraction
    end: Fraction
    bar: int
    beat: Fraction


@dataclass(frozen=True)
class Piece:
    number: str
    movement: int
    num: int
    den: int
    bars: int
    ppq: int
    notes: tuple[Note, ...]

    @property
    def label(self) -> str:
        return f"{_CATALOG} {self.number}"

    @property
    def bar_len(self) -> Fraction:
        return Fraction(self.num, self.den)

    @property
    def beat_len(self) -> Fraction:
        return Fraction(1, self.den)

    @property
    def length(self) -> Fraction:
        return self.bars * self.bar_len

    def pos(self, bar: int, beat: Fraction) -> Fraction:
        return (bar - 1) * self.bar_len + (beat - 1) * self.beat_len

    def bar_of(self, at: Fraction) -> int:
        return int(at / self.bar_len) + 1

    def where(self, at: Fraction) -> str:
        bar = self.bar_of(at)
        beat = 1 + (at - (bar - 1) * self.bar_len) / self.beat_len
        return f"{bar}:{_num(beat)}"

    def frac(self, bar: int) -> float:
        return round((bar - 1) / self.bars, _DECIMALS)


@dataclass(frozen=True)
class Point:
    at: Fraction
    kind: str
    detail: str


# ----------------------------------------------------------------------------------------------
# Inputs
# ----------------------------------------------------------------------------------------------

def _num(x: Fraction) -> int | float:
    return int(x) if x.denominator == 1 else round(float(x), _BEAT_DECIMALS)


def _select(conn: sqlite3.Connection, numbers: tuple[str, ...]) -> dict[str, int]:
    out: dict[str, int] = {}
    for number in numbers:
        rows = conn.execute(_SELECT_SQL, (_CATALOG, _ORDINAL, number)).fetchall()
        assert len(rows) == 1, (
            f"{_CATALOG} {number} movement {_ORDINAL}: {len(rows)} preferred movements, expected exactly one. "
            f"Check tWork/tMovement for the catalogue entry.")
        out[number] = int(rows[0][0])
    return out


def _load_yaml(path: Path) -> dict:
    assert path.is_file(), (
        f"{path} is missing. It is an input of this measurement: regenerate it with its round-1 tool "
        f"(tools/mine_cello_prelude_*.py) first.")
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(doc, dict), f"{path}: expected a YAML mapping at the top"
    return doc


def _check_inputs(docs: dict[str, dict], stamp: dict, ids: dict[str, int]) -> None:
    """Every input carries this corpus's stamp and the DB's movement ids; arc's parameters match its code."""
    stamps = {"arc": docs["arc"]["meta"]["corpus"], "figures": docs["figures"]["meta"]["corpus"],
              "register": docs["register"]["meta"]["corpus_stamp"], "harmony": docs["harmony"]["meta"]["corpus"]}
    for name, found in stamps.items():
        assert found == stamp, (
            f"{name} input was measured on another corpus generation ({found}); re-run its round-1 tool "
            f"(tools/mine_cello_prelude_*.py) on this DB first.")
    for number, movement in ids.items():
        label = f"{_CATALOG} {number}"
        assert docs["arc"]["meta"]["movement_ids"][label] == movement, f"arc.yaml: {label} is not movement {movement}"
        assert docs["figures"]["meta"]["movement_ids"][number] == movement, f"figures.yaml: {label} != {movement}"
        assert docs["register"]["meta"]["movement_ids"][number] == movement, f"register.yaml: {label} != {movement}"
        assert docs["harmony"]["meta"]["movements"][label] == movement, f"implied_harmony.yaml: {label} != {movement}"
    params = docs["arc"]["meta"]["parameters"]
    assert int(params["close_bars"]) == _CLOSE_BARS and Fraction(str(params["silence_min_whole_notes"])) == _SILENCE_MIN, (
        "arc.yaml was written with other close-window / silence parameters than tools/mine_cello_prelude_arc.py "
        "now defines; re-run the arc tool first.")


def _piece(conn: sqlite3.Connection, number: str, movement: int) -> Piece:
    grid: MovementGrid = movement_grid(conn, movement)
    segments = grid.metre.segments
    assert len(segments) == 1 and segments[0].at_whole == 0, (
        f"{_CATALOG} {number}: {len(segments)} metre segments; this measurement reads single-metre preludes only")
    bar_len = Fraction(segments[0].num, segments[0].den)
    notes: list[Note] = []
    for tick, release, midi, actuator, velocity in conn.execute(_NOTE_SQL, (movement,)):
        at = grid.offset(onset_tick=int(tick))
        bar = int(at / bar_len) + 1
        assert bar == grid.bar_beat(onset_tick=int(tick))[0], f"{_CATALOG} {number}: tick {tick} bar disagrees with the grid"
        notes.append(Note(tick=int(tick), release=int(release), midi=int(midi), actuator=int(actuator), velocity=int(velocity),
                          at=at, end=grid.offset(onset_tick=int(release)), bar=bar,
                          beat=1 + (at - (bar - 1) * bar_len) * segments[0].den))
    assert notes, f"{_CATALOG} {number}: movement {movement} has no sounding notes"
    return Piece(number=number, movement=movement, num=segments[0].num, den=segments[0].den,
                 bars=max(n.bar for n in notes), ppq=grid.ppq, notes=tuple(notes))


def _figure_section(figures: dict, piece: Piece) -> dict:
    sections = figures["movements"][piece.number]["sections"]
    assert len(sections) == 1 and sections[0]["bars"] == [1, piece.bars], (
        f"figures.yaml: {piece.label} is not one section over bars 1-{piece.bars}")
    return sections[0]


def _register_part(register: dict, piece: Piece) -> dict:
    found = [p for p in register["preludes"] if str(p["catalog_number"]) == piece.number]
    assert len(found) == 1 and len(found[0]["parts"]) == 1, f"register.yaml: no single part for {piece.label}"
    part = found[0]["parts"][0]
    assert part["bars"] == [1, piece.bars], f"register.yaml: {piece.label} bars {part['bars']} != 1-{piece.bars}"
    return part


def _arc_part(arc: dict, piece: Piece) -> dict:
    part = arc["parts"][piece.label]
    assert part["bars"] == [1, piece.bars], f"arc.yaml: {piece.label} bars {part['bars']} != 1-{piece.bars}"
    return part


def _harmony_part(harmony: dict, piece: Piece) -> dict:
    part = harmony["parts"][piece.label]
    assert part["bars"] == [1, piece.bars], f"implied_harmony.yaml: {piece.label} bars {part['bars']} != 1-{piece.bars}"
    return part


def _bar_beat(text: str) -> tuple[int, Fraction]:
    bar, _, beat = str(text).partition(":")
    return int(bar), Fraction(beat or "1")


def _bar_range(text: str) -> tuple[int, int]:
    lo, _, hi = str(text).partition("-")
    return int(lo), int(hi or lo)


def _co_onset_groups(piece: Piece) -> list[tuple[Note, ...]]:
    """Every onset tick carrying >= 2 notes, notes low to high."""
    by_tick: dict[int, list[Note]] = defaultdict(list)
    for n in piece.notes:
        by_tick[n.tick].append(n)
    return [tuple(sorted(v, key=lambda n: (n.midi, n.actuator))) for _t, v in sorted(by_tick.items()) if len(v) > 1]


def _onsets(piece: Piece) -> list[Fraction]:
    return sorted({n.at for n in piece.notes})


# ----------------------------------------------------------------------------------------------
# G3: form events
# ----------------------------------------------------------------------------------------------

def _phase_of_bar(arc_part: dict) -> dict[int, int]:
    out: dict[int, int] = {}
    for ph in arc_part["phases"]:
        for bar in range(int(ph["bars"][0]), int(ph["bars"][1]) + 1):
            out[bar] = int(ph["phase"])
    return out


def region_events(piece: Piece, arc_part: dict) -> list[Point]:
    return [Point(at=piece.pos(int(r["bars"][0]), Fraction(int(r["beat_lo"]))), kind=_K_REGION,
                  detail=f"{r['key']} ({r['relation']}, {r['status']})") for r in arc_part["regions"][1:]]


def cadence_events(piece: Piece, arc_part: dict) -> list[Point]:
    return [Point(at=piece.pos(int(c["bar"]), Fraction(str(c["beat"]))), kind=_K_CADENCE,
                  detail=f"{c['grade']} into {c['key']} ({c['relation']})") for c in arc_part["cadences"]]


def tonicisation_events(piece: Piece, arc_part: dict) -> list[Point]:
    out: list[Point] = []
    for text in arc_part["tonicisations"]:
        head, _, rest = str(text).partition(" ")
        bar, beat = _bar_beat(head)
        out.append(Point(at=piece.pos(bar, beat), kind=_K_TONICISATION, detail=rest))
    return out


def half_cadence_events(piece: Piece, arc_part: dict) -> list[Point]:
    return [Point(at=piece.pos(int(h["bar"]), Fraction(1)), kind=_K_HALF,
                  detail=f"{h['chord']} in {h['key']}: {'; '.join(h['why'])}") for h in arc_part["half_cadences"]]


def _is_block(pedal: dict) -> bool:
    return bool(pedal["kind_bass"]) and pedal["harmony"] == "pedal" and int(pedal["length_bars"]) >= _PEDAL_BLOCK_BARS


def pedal_block_events(piece: Piece, arc_part: dict) -> list[Point]:
    out: list[Point] = []
    for p in arc_part["pedals"]:
        if not _is_block(p):
            continue
        lo, hi = int(p["bars"][0]), int(p["bars"][1])
        name = f"{p['pitch']} {lo}-{hi} ({p['degree_home']})"
        out.append(Point(at=piece.pos(lo, Fraction(1)), kind=_K_BLOCK_START, detail=name))
        if hi < piece.bars:
            out.append(Point(at=piece.pos(hi + 1, Fraction(1)), kind=_K_BLOCK_END, detail=name))
    return out


def _restatements(section: dict) -> list[tuple[int, int, str]]:
    """(source bar, target bar, what) for every figures.yaml restatement that could be a return."""
    returns = section["returns"]
    out: list[tuple[int, int, str]] = []
    for klass in returns["identical_bar_classes"]:
        bars = sorted(int(b) for b in klass)
        out.extend((a, b, f"bar {b} = bar {a} (identical)") for a, b in zip(bars, bars[1:]))
    for rec in returns["bar1_recurrences"]:
        if rec["class"] in _RETURN_BAR1_CLASSES:
            out.append((1, int(rec["bar"]), f"bar {rec['bar']} recalls bar 1 ({rec['class']})"))
    for rec in returns["passage_returns"]:
        if not rec["immediate"]:
            out.append((int(rec["bars"][0]), int(rec["returns_at"][0]),
                        f"bars {rec['returns_at'][0]}-{rec['returns_at'][1]} restate {rec['bars'][0]}-{rec['bars'][1]} "
                        f"({rec['class']}, shift {rec['shift']})"))
    return out


def return_events(piece: Piece, arc_part: dict, section: dict) -> list[Point]:
    phase = _phase_of_bar(arc_part)
    seen: dict[int, str] = {}
    for source, target, what in _restatements(section):
        if phase[source] != phase[target] and target not in seen:
            seen[target] = what
    return [Point(at=piece.pos(bar, Fraction(1)), kind=_K_RETURN, detail=what) for bar, what in sorted(seen.items())]


def _texture_derived(reasons: list[str]) -> bool:
    return all(any(str(r).startswith(t) for t in _TEXTURE_REASONS) for r in reasons)


def phase_events(piece: Piece, arc_part: dict) -> list[Point]:
    out: list[Point] = []
    for ph in arc_part["phases"][1:]:
        reasons = [str(r) for r in ph["opened_by"]]
        kind = _K_PHASE_TEXTURE if _texture_derived(reasons) else _K_PHASE
        out.append(Point(at=piece.pos(int(ph["bars"][0]), Fraction(1)), kind=kind,
                         detail=f"phase {ph['phase']} {ph['name']}: {'; '.join(reasons)}"))
    return out


def form_events(piece: Piece, arc_part: dict, section: dict) -> list[Point]:
    points = (region_events(piece, arc_part) + cadence_events(piece, arc_part) + tonicisation_events(piece, arc_part)
              + half_cadence_events(piece, arc_part) + pedal_block_events(piece, arc_part)
              + return_events(piece, arc_part, section) + phase_events(piece, arc_part))
    for p in points:
        assert 0 <= p.at < piece.length, f"{piece.label}: form event {p} outside the part"
    return sorted(points, key=lambda p: (p.at, p.kind, p.detail))


# ----------------------------------------------------------------------------------------------
# G3: texture changes
# ----------------------------------------------------------------------------------------------

def bar_classes(section: dict) -> dict[int, str]:
    out: dict[int, str] = {}
    for item in section["figures"]["bar_class_strip"]:
        span, _, rest = str(item).partition(":")
        lo, hi = _bar_range(span)
        for bar in range(lo, hi + 1):
            out[bar] = rest.split()[0]
    return out


def bar_families(section: dict, piece: Piece) -> dict[int, str]:
    classes = bar_classes(section)
    assert sorted(classes) == list(range(1, piece.bars + 1)), f"figures.yaml: {piece.label} bar classes have holes"
    for c in classes.values():
        assert c in _FAMILY_OF, f"figures.yaml: figure class {c!r} has no family in the figures tool's _FAMILY_OF"
    return {bar: _FAMILY_OF[c] for bar, c in classes.items()}


def family_changes(piece: Piece, section: dict) -> list[Point]:
    fam = bar_families(section, piece)
    return [Point(at=piece.pos(bar, Fraction(1)), kind=_C_FAMILY, detail=f"{fam[bar - 1]} -> {fam[bar]}")
            for bar in range(2, piece.bars + 1) if fam[bar] != fam[bar - 1]]


def stable_family_changes(piece: Piece, section: dict) -> list[Point]:
    passages = []
    for item in section["figures"]["stable_family_passages"]:
        span, _, family = str(item).partition(":")
        passages.append((*_bar_range(span), family))
    return [Point(at=piece.pos(b[0], Fraction(1)), kind=_C_FAMILY_STABLE, detail=f"{a[2]} {a[0]}-{a[1]} -> {b[2]} {b[0]}-{b[1]}")
            for a, b in zip(passages, passages[1:]) if a[2] != b[2]]


def unit_changes(piece: Piece, section: dict) -> list[Point]:
    out: list[Point] = []
    for item in section["exact_period_regions"]:
        span, _, period = str(item).partition(":")
        lo, hi = _bar_range(span)
        out.append(Point(at=piece.pos(lo, Fraction(1)), kind=_C_UNIT, detail=f"exact period {period} begins ({lo}-{hi})"))
        if hi < piece.bars:
            out.append(Point(at=piece.pos(hi + 1, Fraction(1)), kind=_C_UNIT, detail=f"exact period {period} ends ({lo}-{hi})"))
    return out


def note_value_changes(piece: Piece, section: dict) -> list[Point]:
    runs = [str(r) for r in section["rhythm"]["bar_currency_runs"]]
    out: list[Point] = []
    for before, run in zip(runs, runs[1:]):
        span, _, value = run.partition(":")
        out.append(Point(at=piece.pos(_bar_range(span)[0], Fraction(1)), kind=_C_VALUE,
                         detail=f"bar currency {before.partition(':')[2]} -> {value}"))
    return out


def rhythm_breaks(piece: Piece, section: dict) -> list[Point]:
    """Stream breaks chained while each starts where the previous one's IOI ends; every fast run's start."""
    out: list[Point] = []
    chain_end: Fraction | None = None
    for brk in section["rhythm"]["stream_breaks"]:
        at = piece.pos(*_bar_beat(brk["at"]))
        ioi = Fraction(str(brk["ioi"]))
        if chain_end is None or at != chain_end:
            out.append(Point(at=at, kind=_C_BREAK, detail=f"stream break {brk['pitches']} {brk['ioi']}"))
        chain_end = at + ioi
    for run in section["rhythm"]["fast_runs"]:
        out.append(Point(at=piece.pos(*_bar_beat(run["at"])), kind=_C_BREAK,
                         detail=f"fast run ({run['kind']}, {run['notes']} notes)"))
    return out


def silence_changes(piece: Piece, section: dict) -> list[Point]:
    return [Point(at=piece.pos(*_bar_beat(s["before"])), kind=_C_SILENCE,
                  detail=f"onset after {s['sixteenths']} sixteenths of silence") for s in section["silences"]]


def multistop_runs(piece: Piece, groups: list[tuple[Note, ...]]) -> list[list[tuple[Note, ...]]]:
    """Consecutive co-onset groups with no single-note onset between them."""
    group_ticks = {g[0].tick for g in groups}
    by_tick = {g[0].tick: g for g in groups}
    runs: list[list[tuple[Note, ...]]] = []
    previous_was_group = False
    for tick in sorted({n.tick for n in piece.notes}):
        if tick not in group_ticks:
            previous_was_group = False
            continue
        if not previous_was_group:
            runs.append([])
        runs[-1].append(by_tick[tick])
        previous_was_group = True
    return runs


def multistop_changes(piece: Piece, groups: list[tuple[Note, ...]]) -> list[Point]:
    return [Point(at=run[0][0].at, kind=_C_MULTISTOP,
                  detail=f"{len(run)} group(s) from {'+'.join(pitch_name(n.midi) for n in run[0])}")
            for run in multistop_runs(piece, groups)]


def register_leaps(piece: Piece, register_part: dict) -> list[Point]:
    per_bar = register_part["register"]["per_bar"]
    assert int(per_bar["first_bar"]) == 1, f"register.yaml: {piece.label} per-bar series does not start at bar 1"
    found: dict[int, list[str]] = defaultdict(list)
    for series in _REGISTER_SERIES:
        values = per_bar[series]
        assert len(values) == piece.bars, f"register.yaml: {piece.label} {series} series is not one value per bar"
        for i in range(1, len(values)):
            if abs(values[i] - values[i - 1]) >= _OCTAVE:
                found[i + 1].append(f"{series} {values[i - 1]} -> {values[i]}")
    return [Point(at=piece.pos(bar, Fraction(1)), kind=_C_REGISTER, detail="; ".join(d)) for bar, d in sorted(found.items())]


def texture_changes(piece: Piece, section: dict, register_part: dict, groups: list[tuple[Note, ...]]) -> dict[str, list[Point]]:
    raw: dict[str, list[Point]] = {
        _C_FAMILY: family_changes(piece, section), _C_UNIT: unit_changes(piece, section),
        _C_VALUE: note_value_changes(piece, section), _C_BREAK: rhythm_breaks(piece, section),
        _C_SILENCE: silence_changes(piece, section), _C_MULTISTOP: multistop_changes(piece, groups),
        _C_REGISTER: register_leaps(piece, register_part), _C_FAMILY_STABLE: stable_family_changes(piece, section)}
    out = {c: sorted((p for p in pts if 0 < p.at < piece.length), key=lambda p: (p.at, p.detail)) for c, pts in raw.items()}
    out[_C_ANY] = _union([p for c in _PRIMARY_CLASSES for p in out[c]], _C_ANY)
    out[_C_ANY_NON_FAMILY] = _union([p for c in _PRIMARY_CLASSES if c != _C_FAMILY for p in out[c]], _C_ANY_NON_FAMILY)
    return out


def _union(points: list[Point], kind: str) -> list[Point]:
    by_at: dict[Fraction, list[str]] = defaultdict(list)
    for p in points:
        by_at[p.at].append(p.kind)
    return [Point(at=at, kind=kind, detail="+".join(sorted(set(k)))) for at, k in sorted(by_at.items())]


# ----------------------------------------------------------------------------------------------
# G3: distances and the circular-shift baseline
# ----------------------------------------------------------------------------------------------

def nearest(at: Fraction, events: list[Fraction]) -> Fraction:
    """Signed distance change - nearest event (ties to the earlier event)."""
    i = bisect_left(events, at)
    candidates = [at - events[j] for j in (i - 1, i) if 0 <= j < len(events)]
    return min(candidates, key=lambda d: (abs(d), -d))


def shifted_positions(changes: list[Fraction], shift_bars: int, piece: Piece, span_bars: int) -> list[Fraction]:
    span = span_bars * piece.bar_len
    return [(at + shift_bars * piece.bar_len) % span for at in changes]  # lawcheck: L028 circular-shift null model: a time position wrapped by the span's own time length


def shift_table(piece: Piece, changes: list[Fraction], events: list[Fraction], span_bars: int) -> list[tuple[Fraction, int]]:
    """(sum of absolute distances in beats, coincident count) for every whole-bar shift 1..span_bars-1."""
    out: list[tuple[Fraction, int]] = []
    for k in range(1, span_bars):
        dists = [abs(nearest(at, events)) / piece.beat_len for at in shifted_positions(changes, k, piece, span_bars)]
        out.append((sum(dists, Fraction(0)), sum(1 for d in dists if d == 0)))
    return out


@dataclass(frozen=True)
class Alignment:
    piece: Piece
    n: int
    total_beats: Fraction
    coincident: int
    within_beat: int
    within_bar: int
    median_beats: Fraction
    shifts: list[tuple[Fraction, int]]


def alignment(piece: Piece, changes: list[Point], events: list[Point], span_bars: int) -> Alignment | None:
    span = span_bars * piece.bar_len
    ch = [p.at for p in changes if p.at < span]
    ev = sorted({p.at for p in events if p.at < span})
    if not ch or not ev:
        return None
    dists = [abs(nearest(at, ev)) / piece.beat_len for at in ch]
    beats_per_bar = piece.bar_len / piece.beat_len
    return Alignment(piece=piece, n=len(ch), total_beats=sum(dists, Fraction(0)), coincident=sum(1 for d in dists if d == 0),
                     within_beat=sum(1 for d in dists if d <= 1), within_bar=sum(1 for d in dists if d <= beats_per_bar),
                     median_beats=Fraction(median(dists)), shifts=shift_table(piece, ch, ev, span_bars))


def alignment_row(a: Alignment) -> dict:
    means = sorted(s / a.n for s, _c in a.shifts)
    return {"n": a.n, "mean_abs_beats": round(float(a.total_beats / a.n), _DECIMALS),  # lawcheck: L028 a mean: summed beat distances over their own count
            "median_abs_beats": _num(a.median_beats),
            "coincident": f"{a.coincident}/{a.n}", "within_1_beat": f"{a.within_beat}/{a.n}",
            "within_1_bar": f"{a.within_bar}/{a.n}",
            "shifts": len(a.shifts), "shift_mean_abs_beats_median": round(float(median(means)), _DECIMALS),
            "shift_coincident_mean": round(sum(c for _s, c in a.shifts) / len(a.shifts), _DECIMALS),
            "p_as_close": round(sum(1 for s, _c in a.shifts if s <= a.total_beats) / len(a.shifts), _DECIMALS),
            "p_as_coincident": round(sum(1 for _s, c in a.shifts if c >= a.coincident) / len(a.shifts), _DECIMALS)}


def _combinations_at_most(arrays: list[list[Fraction]], limit: Fraction) -> int:
    """How many picks of one value per array sum to <= limit (the last array bisected)."""
    last = sorted(arrays[-1])
    return sum(bisect_right(last, limit - sum(pick, Fraction(0))) for pick in itertools.product(*arrays[:-1]))


def pooled_row(rows: list[Alignment]) -> dict | None:
    if not rows:
        return None
    n = sum(a.n for a in rows)
    total = sum((a.total_beats for a in rows), Fraction(0))
    coincident = sum(a.coincident for a in rows)
    combos = 1
    for a in rows:
        combos *= len(a.shifts)
    close = _combinations_at_most([[s for s, _c in a.shifts] for a in rows], total)
    as_coincident = _combinations_at_most([[Fraction(-c) for _s, c in a.shifts] for a in rows], Fraction(-coincident))
    return {"preludes": len(rows), "n": n, "mean_abs_beats": round(float(total / n), _DECIMALS),  # lawcheck: L028 a mean: summed beat distances over their own count
            "coincident": f"{coincident}/{n}",
            "shift_coincident_mean": round(sum(sum(c for _s, c in a.shifts) / len(a.shifts) for a in rows), _DECIMALS),
            "within_1_bar": f"{sum(a.within_bar for a in rows)}/{n}",
            "shift_combinations": combos, "p_as_close": round(close / combos, _DECIMALS),
            "p_as_coincident": round(as_coincident / combos, _DECIMALS)}


def change_rows(piece: Piece, changes: list[Point], events: list[Point]) -> list[str]:
    """One compact line per change: where, what, nearest independent event, signed distance."""
    ev_at = sorted({p.at for p in events})
    kinds: dict[Fraction, list[str]] = defaultdict(list)
    for p in events:
        kinds[p.at].append(p.kind)
    beats_per_bar = piece.bar_len / piece.beat_len
    out: list[str] = []
    for p in changes:
        d = nearest(p.at, ev_at)
        beats = d / piece.beat_len
        out.append(f"{piece.where(p.at)} {p.kind} [{p.detail}] -> {piece.where(p.at - d)} "
                   f"{'+'.join(sorted(set(kinds[p.at - d])))}: {_num(beats)} beats ({_num(beats / beats_per_bar)} bars)")
    return out


# ----------------------------------------------------------------------------------------------
# G3: figure family per phase type
# ----------------------------------------------------------------------------------------------

def _phase_type(name: str) -> str:
    base = name.removesuffix("_to_close")
    if base in ("opening_statement", "tonic_pedal_head"):
        return "opening"
    if base.startswith("dominant_pedal"):
        return "dominant_pedal"
    if base == "tonic_pedal_close":
        return "tonic_pedal_close"
    if "reiterated_pedal" in base:
        return "reiterated_pedal"
    if base.startswith("pedal_on_"):
        return "other_bass_pedal"
    if base in ("opening_return", "opening_transposed"):
        return "return"
    if base in ("sequence", "close"):
        return base
    assert base.endswith("spin") or base.startswith("spin_in_"), f"arc.yaml: phase name {name!r} has no type in _phase_type"
    return "spin"


def phase_family_rows(piece: Piece, arc_part: dict, section: dict) -> list[dict]:
    fam = bar_families(section, piece)
    rows: list[dict] = []
    for ph in arc_part["phases"]:
        lo, hi = int(ph["bars"][0]), int(ph["bars"][1])
        counts = Counter(fam[b] for b in range(lo, hi + 1))
        rows.append({"phase": int(ph["phase"]), "name": ph["name"], "type": _phase_type(str(ph["name"])),
                     "to_close": str(ph["name"]).endswith("_to_close"), "bars": [lo, hi],
                     "families": dict(sorted(counts.items()))})
    return rows


def _share_table(counts: Counter) -> dict[str, str]:
    total = sum(counts.values())
    return {k: f"{v}/{total} = {v / total:.2f}" for k, v in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))}


def pooled_phase_families(rows_by_piece: dict[str, list[dict]], key: str) -> dict[str, dict]:
    pooled: dict[str, Counter] = defaultdict(Counter)
    members: dict[str, list[str]] = defaultdict(list)
    for label, rows in rows_by_piece.items():
        for r in rows:
            pooled[r[key]].update(r["families"])
            members[r[key]].append(f"{label.split()[-1]} {r['bars'][0]}-{r['bars'][1]}")
    return {k: {"phases": len(members[k]), "where": members[k], "bar_shares": _share_table(pooled[k])}
            for k in sorted(pooled)}


# ----------------------------------------------------------------------------------------------
# G7: multi-stops
# ----------------------------------------------------------------------------------------------

def group_kind(group: tuple[Note, ...], piece: Piece, section: dict) -> str:
    distinct = sorted({n.midi for n in group})
    if len(distinct) == 1:
        return _M_UNISON
    if len(distinct) >= _MIN_CHORD_PITCHES:
        return _M_CHORD
    fast_starts = [piece.pos(*_bar_beat(r["at"])) for r in section["rhythm"]["fast_runs"]]
    near_run = any(0 <= s - group[0].at <= piece.beat_len for s in fast_starts)
    return _M_TRILL if distinct[1] - distinct[0] <= _STEP_MAX and near_run else _M_DYAD


def m2_span(harmony_part: dict, piece: Piece, at: Fraction) -> dict:
    cols = harmony_part["grid_columns"]
    found: list[dict] = []
    for row in harmony_part["grid"]:
        d = dict(zip(cols, row))
        whole = Fraction(d["whole_notes"]).limit_denominator(_TIME_GRID)
        start = (int(d["bar"]) - 1) * piece.bar_len + (int(d["beat_lo"]) - 1) * whole / int(d["beats"])
        if start <= at < start + whole:
            found.append(d)
    assert len(found) == 1, f"implied_harmony.yaml: {len(found)} grid spans cover {piece.label} {piece.where(at)}, expected one"
    return found[0]


def lowest_function(lowest_pc: int, root_pc: int, quality: str) -> str:
    offset = (lowest_pc - root_pc) % _PC  # lawcheck: L028 pitch-class interval fold
    if offset not in quality_pcs(root_pc=0, quality=quality):
        return "not_a_chord_tone"
    return _FUNCTION_OF_OFFSET[offset]


def template_readings(pcs: frozenset[int]) -> list[str]:
    """Triads and sevenths whose pitch-class set contains the group's (smallest templates first)."""
    if len(pcs) < _TRIAD_SIZE:
        return []
    found = [(len(offs), PITCH_CLASS_NAMES[root], quality) for quality, offs in QUALITY_TEMPLATES for root in range(_PC)
             if pcs <= quality_pcs(root_pc=root, quality=quality)]
    if not found:
        return ["none"]
    smallest = min(size for size, _r, _q in found)
    return [f"{r}:{q}" for size, r, q in found if size == smallest]


def silence_around(piece: Piece, group: tuple[Note, ...]) -> tuple[Fraction, Fraction | None]:
    """(gap before the group, gap after the group's latest release) in whole notes; None after the last onset."""
    at = group[0].at
    before = [n.end for n in piece.notes if n.at < at]
    gap_before = at - max(before) if before and max(before) < at else Fraction(0)
    sounding = [n.end for n in piece.notes if n.at <= at]
    later = [n.at for n in piece.notes if n.at > at]
    if not later:
        return gap_before, None
    return gap_before, max(Fraction(0), min(later) - max(sounding))


def _cadence_context(piece: Piece, group: tuple[Note, ...], arc_part: dict) -> list[str]:
    where = (group[0].bar, group[0].beat)
    out: list[str] = []
    for c in arc_part["cadences"]:
        if (int(c["bar"]), Fraction(str(c["beat"]))) == where:
            out.append(f"arrival of a {c['grade']}-grade cadence into {c['key']}")
        if _bar_beat(str(c["dominant"]).split()[0]) == where:
            out.append(f"dominant of the {c['grade']}-grade cadence at {c['bar']}:{c['beat']} into {c['key']}")
    for text in arc_part["tonicisations"]:
        head, _, rest = str(text).partition(" ")
        if _bar_beat(head) == where:
            out.append(f"arrival of a tonicisation {rest.split(' from ')[0]}")
        if _bar_beat(rest.split(" from ")[-1].split()[0]) == where:
            out.append(f"dominant of the tonicisation at {head}")
    for h in arc_part["half_cadences"]:
        if int(h["bar"]) == group[0].bar:
            out.append(f"half cadence bar ({h['chord']} in {h['key']})")
    return out


def group_context(piece: Piece, group: tuple[Note, ...], arc_part: dict, run_of: dict[int, tuple[int, int]]) -> dict:
    bar = group[0].bar
    gap_before, gap_after = silence_around(piece, group)
    later = [n.at for n in piece.notes if n.at > group[0].at]
    run_index, run_len = run_of[group[0].tick]
    return {
        "final_bar": bar == piece.bars,
        "cadence": _cadence_context(piece, group, arc_part),
        "pedals": [f"{p['pitch']} {p['bars'][0]}-{p['bars'][1]} {p['position']}{' block' if _is_block(p) else ''}"
                   for p in arc_part["pedals"] if int(p["bars"][0]) <= bar <= int(p["bars"][1])],
        "silence_before_beats": _num(gap_before / piece.beat_len) if gap_before >= _SILENCE_MIN else 0,
        "silence_after_beats": None if gap_after is None else (_num(gap_after / piece.beat_len) if gap_after >= _SILENCE_MIN else 0),
        "ioi_to_next_beats": None if not later else _num((min(later) - group[0].at) / piece.beat_len),
        "phase_starts_here": [f"{ph['phase']} {ph['name']}" for ph in arc_part["phases"] if int(ph["bars"][0]) == bar],
        "region_starts_here": [f"{r['key']} ({r['relation']})" for r in arc_part["regions"] if int(r["bars"][0]) == bar],
        "in_close_window": bar > piece.bars - _CLOSE_BARS,
        "run": f"{run_index}/{run_len}",
    }


def spread(piece: Piece, group: tuple[Note, ...]) -> dict:
    onsets = _onsets(piece)
    i = onsets.index(group[0].at)
    before = onsets[i] - onsets[i - 1] if i > 0 else None
    after = onsets[i + 1] - onsets[i] if i + 1 < len(onsets) else None
    return {"onset_ticks_distinct": len({n.tick for n in group}),
            "prev_onset_whole_notes": None if before is None else str(before),
            "next_onset_whole_notes": None if after is None else str(after),
            "rolled_neighbour": any(d is not None and d < _ROLL_WINDOW for d in (before, after))}


def multistop_row(piece: Piece, group: tuple[Note, ...], section: dict, harmony_part: dict, arc_part: dict,
                  run_of: dict[int, tuple[int, int]]) -> dict:
    midis = [n.midi for n in group]
    low = midis[0]
    pcs = frozenset(m % _PC for m in midis)  # lawcheck: L028 pitch-class fold
    span = m2_span(harmony_part, piece, group[0].at)
    m2: dict = {"span": f"{span['bar']}:{span['beat_lo']}+{span['beats']}", "root": span["root"], "quality": span["quality"],
                "degree_home": span["degree_home"], "m2_inversion": span["inversion"], "m2_bass": span["bass"]}
    if span["root_pc"] is not None:
        chord = quality_pcs(root_pc=int(span["root_pc"]), quality=str(span["quality"]))
        m2 |= {"group_lowest_is": lowest_function(low % _PC, int(span["root_pc"]), str(span["quality"])),  # lawcheck: L028 pitch-class fold
               "group_pcs_outside_chord": [PITCH_CLASS_NAMES[p] for p in sorted(pcs - chord)],
               "chord_tones_omitted": [PITCH_CLASS_NAMES[p] for p in sorted(chord - pcs)]}
    return {
        "at": f"{group[0].bar}:{_num(group[0].beat)}", "position": piece.frac(group[0].bar),
        "kind": group_kind(group, piece, section),
        "pitches": "+".join(pitch_name(m) for m in midis), "notes": len(group), "distinct_pitches": len(set(midis)),
        "intervals_from_lowest": [m - low for m in midis[1:]],
        "intervals_mod_12": [(m - low) % _PC for m in midis[1:]],  # lawcheck: L028 pitch-class interval fold
        "lowest": pitch_name(low), "lowest_open_string": low in _OPEN_STRINGS,
        "open_strings_sounding": [pitch_name(m) for m in sorted(set(midis)) if m in _OPEN_STRINGS],
        "actuators": [n.actuator for n in group],
        "gates_beats": [_num((n.end - n.at) / piece.beat_len) for n in group],
        "spread": spread(piece, group),
        "own_pitch_class_set": [PITCH_CLASS_NAMES[p] for p in sorted(pcs)],
        "templates_containing_the_set": template_readings(pcs),
        "m2_chord_READER": m2,
        "local_key_arc": next((r["key"] for r in arc_part["regions"] if int(r["bars"][0]) <= group[0].bar <= int(r["bars"][1])), None),
        "context": group_context(piece, group, arc_part, run_of),
    }


def run_positions(piece: Piece, groups: list[tuple[Note, ...]]) -> dict[int, tuple[int, int]]:
    out: dict[int, tuple[int, int]] = {}
    for run in multistop_runs(piece, groups):
        for i, g in enumerate(run):
            out[g[0].tick] = (i + 1, len(run))
    return out


def onset_spread_summary(piece: Piece, groups: list[tuple[Note, ...]]) -> dict:
    onsets = _onsets(piece)
    gaps = [b - a for a, b in zip(onsets, onsets[1:])]
    near_group = 0
    group_at = {g[0].at for g in groups}
    for a, b in zip(onsets, onsets[1:]):
        if b - a < _FLOURISH_IOI and (a in group_at or b in group_at):
            near_group += 1
    return {"co_onset_groups": len(groups), "onset_ticks_per_group": sorted({len({n.tick for n in g}) for g in groups}),
            "distinct_onset_pairs_closer_than_a_64th": sum(1 for g in gaps if g < _ROLL_WINDOW),
            "smallest_gap_between_distinct_onsets": str(min(gaps)),
            "groups_with_an_onset_closer_than_a_32nd": near_group,
            "distinct_velocities_in_the_movement": sorted({n.velocity for n in piece.notes})}


def multistop_summary(rows: list[dict]) -> dict:
    n = len(rows)
    chords = [r for r in rows if r["kind"] == _M_CHORD]
    return {"groups": n, "by_kind": dict(sorted(Counter(r["kind"] for r in rows).items())),
            "chords_by_note_count": dict(sorted(Counter(r["notes"] for r in chords).items())),
            "lowest_open_string": f"{sum(1 for r in rows if r['lowest_open_string'])}/{n}",
            "chords_lowest_open_string": f"{sum(1 for r in chords if r['lowest_open_string'])}/{len(chords)}",
            "chords_in_close_window": f"{sum(1 for r in chords if r['context']['in_close_window'])}/{len(chords)}",
            "chords_final_bar": f"{sum(1 for r in chords if r['context']['final_bar'])}/{len(chords)}",
            "chords_silence_after": f"{sum(1 for r in chords if r['context']['silence_after_beats'])}/{len(chords)}",
            "chords_m2_degree_home": dict(sorted(Counter(str(r['m2_chord_READER']['degree_home']) for r in chords).items())),
            "chords_lowest_is_m2": dict(sorted(Counter(str(r['m2_chord_READER'].get('group_lowest_is')) for r in chords).items())),
            "first_chord_position": min((r["position"] for r in chords), default=None)}


def approach(piece: Piece, harmony_part: dict) -> dict:
    """The last two bars before the final bar and the final bar, note by note, with M2's chords and the hand reading."""
    hand = _HAND_APPROACH[piece.number]
    out: dict = {}
    cols = harmony_part["grid_columns"]
    for bar in range(piece.bars - 2, piece.bars + 1):
        by_at: dict[Fraction, list[Note]] = defaultdict(list)
        for n in piece.notes:
            if n.bar == bar:
                by_at[n.at].append(n)
        notes = [f"{_num(v[0].beat)}:{'+'.join(pitch_name(n.midi) for n in sorted(v, key=lambda n: n.midi))}"
                 f"/{_num((max(n.end for n in v) - at) / piece.beat_len)}" for at, v in sorted(by_at.items())]
        m2 = [dict(zip(cols, row)) for row in harmony_part["grid"] if int(row[0]) == bar]
        assert bar in hand, f"_HAND_APPROACH: {piece.label} has no hand reading for bar {bar}"
        out[bar] = {"notes_MEAS": " ".join(notes),
                    "m2_READER": [f"{d['beat_lo']}+{d['beats']} {d['degree_home']} ({d['root']} {d['quality']}, bass {d['bass']})"
                                  for d in m2],
                    "hand_HAND": hand[bar]}
    return out


def final_chord(piece: Piece, groups: list[tuple[Note, ...]], rows: list[dict], harmony_part: dict) -> dict:
    last_onset = max(n.at for n in piece.notes)
    last_group = groups[-1] if groups else None
    final_row = next((r for r in rows if r["at"] == f"{last_group[0].bar}:{_num(last_group[0].beat)}"), None) if last_group else None
    return {"last_onset": piece.where(last_onset),
            "last_sound_is_a_multistop": last_group is not None and last_group[0].at == last_onset,
            "last_multistop": final_row,
            "last_multistop_in_final_bar": last_group is not None and last_group[0].bar == piece.bars,
            "approach": approach(piece, harmony_part)}


# ----------------------------------------------------------------------------------------------
# Validation
# ----------------------------------------------------------------------------------------------

def inventory_check(piece: Piece, groups: list[tuple[Note, ...]], register_part: dict) -> dict:
    mine_multi = {(g[0].bar, g[0].beat) for g in groups if len({n.midi for n in g}) > 1}
    mine_unison = {(g[0].bar, g[0].beat) for g in groups if len({n.midi for n in g}) == 1}
    theirs_multi = {(int(i["at"]["bar"]), Fraction(str(i["at"]["beat"]))) for i in register_part["multistops"]["items"]}
    theirs_dup = {_bar_beat(str(d).split()[0]) for d in register_part["duplicates"]["dropped"]}
    theirs_unison = theirs_dup - theirs_multi
    return {"groups_here": len(groups), "register_yaml_multistops": len(theirs_multi),
            "register_yaml_duplicate_only_onsets": len(theirs_unison),
            "agree": len(mine_multi & theirs_multi) + len(mine_unison & theirs_unison),
            "only_here": sorted(f"{b}:{_num(x)}" for b, x in (mine_multi - theirs_multi) | (mine_unison - theirs_unison)),
            "only_in_register_yaml": sorted(f"{b}:{_num(x)}" for b, x in (theirs_multi - mine_multi) | (theirs_unison - mine_unison))}


def _hand_contains(root: str, quality: str, pcs: list[str]) -> bool:
    if quality in _HAND_QUALITY_ONLY:
        return False
    chord = quality_pcs(root_pc=PITCH_CLASS_NAMES.index(root), quality=quality)
    return all(PITCH_CLASS_NAMES.index(p) in chord for p in pcs)


def hand_chord_check(rows_by_number: dict[str, list[dict]]) -> dict:
    by_at = {(num, r["at"]): r for num, rows in rows_by_number.items() for r in rows}
    out_rows: list[str] = []
    read = root_agree = quality_agree = quality_scored = function_agree = 0
    chords = chord_root_agree = same_set_other_root = 0
    for number, bar, beat, root, quality, function, text in _HAND_CHORDS:
        key = (number, f"{bar}:{_num(Fraction(beat))}")
        assert key in by_at, f"_HAND_CHORDS: no multi-stop at {_CATALOG} {key[0]} {key[1]}"
        m2 = by_at[key]["m2_chord_READER"]
        read += 1
        r_ok = m2["root"] == root
        root_agree += r_ok
        if quality not in _HAND_QUALITY_ONLY:
            quality_scored += 1
            quality_agree += r_ok and m2["quality"] == quality
        f_ok = r_ok and m2.get("group_lowest_is") == function
        function_agree += f_ok
        if by_at[key]["kind"] == _M_CHORD:
            chords += 1
            chord_root_agree += r_ok
            m2_contains = m2["root"] is not None and not m2.get("group_pcs_outside_chord")
            same_set_other_root += (not r_ok) and m2_contains and _hand_contains(root, quality, by_at[key]["own_pitch_class_set"])
        out_rows.append(f"{_CATALOG} {number} {key[1]} {by_at[key]['pitches']}: hand {root} {quality} (lowest = {function}) | "
                        f"M2 {m2['root']} {m2['quality']} {m2['degree_home']} | root {'agree' if r_ok else 'DIFFER'} | {text}")
    return {"read": read, "root_agree_with_m2": f"{root_agree}/{read}",
            "chords_3_plus_pitches_root_agree": f"{chord_root_agree}/{chords}",
            "chords_differing_where_both_readings_contain_every_sounding_pitch_class": same_set_other_root,
            "root_and_quality_agree": f"{quality_agree}/{quality_scored}",
            "root_and_lowest_function_agree": f"{function_agree}/{read}", "rows": out_rows}


def hand_texture_check(piece: Piece, changes: dict[str, list[Point]]) -> dict:
    detected: dict[int, list[str]] = defaultdict(list)
    for p in changes[_C_ANY]:
        detected[piece.bar_of(p.at)].append(p.detail)
    same = [b for b in _HAND_TEXTURE_1007 if b in detected]
    near = [b for b in _HAND_TEXTURE_1007 if any(abs(b - d) <= 1 for d in detected)]
    return {"hand_changes": len(_HAND_TEXTURE_1007), "found_same_bar": f"{len(same)}/{len(_HAND_TEXTURE_1007)}",
            "found_within_1_bar": f"{len(near)}/{len(_HAND_TEXTURE_1007)}",
            "missed": [f"{b}: {t}" for b, t in sorted(_HAND_TEXTURE_1007.items()) if b not in detected],
            "detected_bars": len(detected),
            "detected_not_hand_listed": [f"{b}: {'; '.join(d)}" for b, d in sorted(detected.items()) if b not in _HAND_TEXTURE_1007]}


def hand_distance_check(pieces: list[Piece], changes: dict[str, dict[str, list[Point]]], events: dict[str, list[Point]]) -> dict:
    by_number = {p.number: p for p in pieces}
    agree = 0
    rows: list[str] = []
    for number, where, cls, event_where, beats in _HAND_DISTANCES:
        piece = by_number[number]
        at = piece.pos(*_bar_beat(where))
        assert any(c.at == at for c in changes[piece.label][cls]), f"_HAND_DISTANCES: no {cls} change at {piece.label} {where}"
        ev = sorted({e.at for e in events[piece.label] if e.kind in _EVENT_SETS[_PRIMARY_SET]})
        d = nearest(at, ev)
        ok = piece.where(at - d) == event_where and d / piece.beat_len == beats
        agree += ok
        rows.append(f"{piece.label} {where} {cls}: hand {event_where} {_num(beats)} | tool {piece.where(at - d)} {_num(d / piece.beat_len)}")
    return {"checked": len(_HAND_DISTANCES), "agree": agree, "rows": rows}


def phase_class_check(piece: Piece, arc_part: dict, section: dict) -> dict:
    classes = bar_classes(section)
    agree = 0
    misses: list[str] = []
    for ph in arc_part["phases"]:
        mine = Counter(classes[b] for b in range(int(ph["bars"][0]), int(ph["bars"][1]) + 1))
        ok = dict(mine) == {str(k): int(v) for k, v in ph["figure_classes"].items()}
        agree += ok
        if not ok:
            misses.append(f"phase {ph['phase']}: arc {ph['figure_classes']} here {dict(mine)}")
    return {"phases": len(arc_part["phases"]), "agree": agree, "misses": misses}


# ----------------------------------------------------------------------------------------------
# Assembly
# ----------------------------------------------------------------------------------------------

def alignment_tables(pieces: list[Piece], changes: dict[str, dict[str, list[Point]]], events: dict[str, list[Point]],
                     body: bool) -> dict:
    out: dict = {}
    for cls in _CLASSES:
        per_set: dict = {}
        for set_name, kinds in _EVENT_SETS.items():
            rows: list[Alignment] = []
            table: dict = {}
            for piece in pieces:
                span = piece.bars - _CLOSE_BARS if body else piece.bars
                a = alignment(piece, changes[piece.label][cls], [e for e in events[piece.label] if e.kind in kinds], span)
                table[piece.label] = None if a is None else alignment_row(a)
                if a is not None:
                    rows.append(a)
            table["pooled"] = pooled_row(rows)
            per_set[set_name] = table
        out[cls] = per_set
    return out


def kind_tables(pieces: list[Piece], changes: dict[str, dict[str, list[Point]]], events: dict[str, list[Point]]) -> dict:
    """Pooled alignment of each texture class with each form-event kind alone."""
    out: dict = {}
    for cls in _CLASSES:
        row: dict = {}
        for kind in _EVENT_KINDS:
            alignments = [a for piece in pieces
                          if (a := alignment(piece, changes[piece.label][cls], [e for e in events[piece.label] if e.kind == kind],
                                             piece.bars)) is not None]
            pooled = pooled_row(alignments)
            row[kind] = None if pooled is None else (
                f"n {pooled['n']} ({pooled['preludes']} preludes), mean {pooled['mean_abs_beats']} beats, "
                f"coincident {pooled['coincident']}, p_as_close {pooled['p_as_close']}, p_as_coincident {pooled['p_as_coincident']}")
        out[cls] = row
    return out


def g3(pieces: list[Piece], docs: dict[str, dict], groups: dict[str, list[tuple[Note, ...]]]) -> tuple[dict, dict, dict]:
    events: dict[str, list[Point]] = {}
    changes: dict[str, dict[str, list[Point]]] = {}
    phase_rows: dict[str, list[dict]] = {}
    for piece in pieces:
        arc_part = _arc_part(docs["arc"], piece)
        section = _figure_section(docs["figures"], piece)
        events[piece.label] = form_events(piece, arc_part, section)
        changes[piece.label] = texture_changes(piece, section, _register_part(docs["register"], piece), groups[piece.label])
        phase_rows[piece.label] = phase_family_rows(piece, arc_part, section)
    primary = _EVENT_SETS[_PRIMARY_SET]
    doc = {
        "form_events": {p.label: [f"{p.where(e.at)} ({p.frac(p.bar_of(e.at))}) {e.kind}: {e.detail}" for e in events[p.label]]
                        for p in pieces},
        "form_event_counts": {p.label: dict(sorted(Counter(e.kind for e in events[p.label]).items())) for p in pieces},
        "texture_change_counts": {p.label: {c: len(changes[p.label][c]) for c in _CLASSES} for p in pieces},
        "texture_changes_vs_nearest_independent_event": {
            p.label: {c: change_rows(p, changes[p.label][c], [e for e in events[p.label] if e.kind in primary])
                      for c in _PRIMARY_CLASSES + (_C_FAMILY_STABLE,)} for p in pieces},
        "alignment_whole_part": alignment_tables(pieces, changes, events, body=False),
        "alignment_body_without_close_window": alignment_tables(pieces, changes, events, body=True),
        "alignment_by_single_event_kind_pooled": kind_tables(pieces, changes, events),
        "figure_family_by_phase": {"per_prelude": phase_rows,
                                   "pooled_by_phase_name": pooled_phase_families(phase_rows, "name"),
                                   "pooled_by_phase_type": pooled_phase_families(phase_rows, "type")},
    }
    return doc, changes, events


def g7(pieces: list[Piece], contrast: list[Piece], docs: dict[str, dict], groups: dict[str, list[tuple[Note, ...]]]) -> tuple[dict, dict[str, list[dict]]]:
    rows_by_number: dict[str, list[dict]] = {}
    doc: dict = {"multistops": {}, "summary": {}, "onset_spread": {}, "final_chord": {}}
    for piece in pieces + contrast:
        arc_part = _arc_part(docs["arc"], piece)
        harmony_part = _harmony_part(docs["harmony"], piece)
        section = _figure_section(docs["figures"], piece)
        run_of = run_positions(piece, groups[piece.label])
        core = piece.number in _CORE
        rows = [multistop_row(piece, g, section, harmony_part, arc_part, run_of) for g in groups[piece.label]]
        rows_by_number[piece.number] = rows
        doc["onset_spread"][piece.label] = onset_spread_summary(piece, groups[piece.label])
        doc["final_chord"][piece.label] = final_chord(piece, groups[piece.label], rows, harmony_part)
        if core:
            doc["multistops"][piece.label] = rows
            doc["summary"][piece.label] = multistop_summary(rows)
    doc["summary"]["family_pooled"] = multistop_summary([r for p in pieces for r in rows_by_number[p.number]])
    return doc, rows_by_number


_HEADER: str = r"""# S4 TEXTURE CHANGES AGAINST FORM EVENTS (G3) AND THE MULTI-STOPS (G7) of Bach's solo-cello preludes
# BWV 1007, 1008, 1009 (the family, ruling R1); BWV 1010 and 1012 for the final chord only.
# Generated by tools/mine_cello_prelude_texture.py from corpus/canonical.db plus the round-1 data
# (arc.yaml, figures.yaml, register.yaml, implied_harmony.yaml; stamps asserted). Do not hand-edit.
# Bars 1-based; positions (bar - 1) / bars; beats in the metre's denominator unit (quarters here).
# Tags: _MEAS computed from the notes, _READER inherited from M2's chord reader, _HAND read by hand.
# n = 3: per-prelude values sit beside every pooled figure. Negative results are data: [] / 0 / null = measured, absent.
# p_as_close / p_as_coincident: share of whole-bar circular shifts at least as aligned as observed (small = aligned).
# Regenerate: .venv\Scripts\python.exe tools\mine_cello_prelude_texture.py --db D:\projects\serenda\corpus\canonical.db
"""


class _NoAliasDumper(yaml.SafeDumper):
    """A safe dumper that writes a shared list twice instead of as a YAML anchor and alias."""

    def ignore_aliases(self, data: object) -> bool:
        return True


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", type=Path, required=True)
    args = ap.parse_args(argv)
    assert args.db.is_file(), f"corpus DB not found: {args.db} (it lives in the main checkout's corpus/)"
    conn = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
    require_current_interpret(conn, str(args.db))
    stamp = to_json(stamp_of(conn, str(args.db)))
    ids = _select(conn, _CORE + _CONTRAST)
    docs = {"arc": _load_yaml(_ARC_YAML), "figures": _load_yaml(_FIGURES_YAML), "register": _load_yaml(_REGISTER_YAML),
            "harmony": _load_yaml(_HARMONY_YAML)}
    _check_inputs(docs, stamp, ids)
    pieces = [_piece(conn, n, ids[n]) for n in _CORE]
    contrast = [_piece(conn, n, ids[n]) for n in _CONTRAST]
    conn.close()
    groups = {p.label: _co_onset_groups(p) for p in pieces + contrast}
    g3_doc, changes, events = g3(pieces, docs, groups)
    g7_doc, rows_by_number = g7(pieces, contrast, docs, groups)
    doc = {
        "meta": {"measure": "S4 texture changes against form events (G3) and multi-stops (G7)",
                 "tool": "tools/mine_cello_prelude_texture.py",
                 "slice": {"catalog": _CATALOG, "core": list(_CORE), "contrast_final_chord_only": list(_CONTRAST),
                           "ordinal": _ORDINAL, "preferred": 1, "query": _SELECT_SQL},
                 "movement_ids": {f"{_CATALOG} {k}": v for k, v in ids.items()},
                 "corpus": stamp,
                 "inputs": {"arc": "data/mined/cello_preludes/arc.yaml (stamp and ids asserted)",
                            "figures": "data/mined/cello_preludes/figures.yaml (stamp and ids asserted)",
                            "register": "data/mined/cello_preludes/register.yaml (stamp and ids asserted)",
                            "implied_harmony": "data/mined/cello_preludes/implied_harmony.yaml (stamp and ids asserted)"},
                 "parameters": {"pedal_block_min_bars (arc)": _PEDAL_BLOCK_BARS, "close_window_bars (arc)": _CLOSE_BARS,
                                "silence_min_whole_notes (arc)": str(_SILENCE_MIN), "register_leap_semitones": _OCTAVE,
                                "register_series": list(_REGISTER_SERIES), "step_semitones (figures)": _STEP_MAX,
                                "fast_ioi_whole_notes (figures)": str(_FLOURISH_IOI),
                                "roll_window_whole_notes": str(_ROLL_WINDOW),
                                "open_strings (register)": [pitch_name(m) for m in _OPEN_STRINGS],
                                "event_sets": {k: sorted(v) for k, v in _EVENT_SETS.items()},
                                "texture_reasons_for_a_texture_derived_phase_boundary": list(_TEXTURE_REASONS)}},
        "validation": {
            "multistop_inventory_vs_register_yaml": {p.label: inventory_check(p, groups[p.label], _register_part(docs["register"], p))
                                                     for p in pieces + contrast},
            "hand_chords_vs_m2": hand_chord_check(rows_by_number),
            "hand_texture_changes_bwv1007_vs_detected_union": hand_texture_check(pieces[0], changes[pieces[0].label]),
            "hand_nearest_event_distances": hand_distance_check(pieces, changes, events),
            "arc_phase_figure_classes_vs_per_bar_classes": {p.label: phase_class_check(p, _arc_part(docs["arc"], p),
                                                                                       _figure_section(docs["figures"], p))
                                                            for p in pieces}},
        "g3_texture_vs_form": g3_doc,
        "g7_multistops": g7_doc,
    }
    _OUT_YAML.write_text(_HEADER + yaml.dump(doc, Dumper=_NoAliasDumper, sort_keys=False, default_flow_style=None,
                                             width=150, allow_unicode=False), encoding="utf-8")
    v = doc["validation"]
    print(f"hand chords: root agree {v['hand_chords_vs_m2']['root_agree_with_m2']}; "
          f"hand texture 1007 found {v['hand_texture_changes_bwv1007_vs_detected_union']['found_same_bar']}")
    for cls in (_C_ANY, _C_ANY_NON_FAMILY, _C_MULTISTOP):
        print(f"{cls:16s} pooled {g3_doc['alignment_whole_part'][cls][_PRIMARY_SET]['pooled']}")
    print(f"wrote {_OUT_YAML}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
