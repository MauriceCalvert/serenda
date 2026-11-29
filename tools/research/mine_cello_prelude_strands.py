# lawcheck: M008 measurement tool, one function per statistic
r"""Measure the IMPLIED STRANDS inside the single line of Bach's solo-cello preludes (M3).

    .venv\Scripts\python.exe tools\research\mine_cello_prelude_strands.py --db D:\projects\serenda\corpus\canonical.db

How one line carries a bass, a top and inner notes. Population: the preferred movement 1 of BWV
1007-1012 (catalogue query, never a hard-coded id), per METRE SEGMENT, so BWV 1011 splits into its 4/4
introduction and its 3/8 fugue (the fugue is flagged out-of-family); BWV 1006/1 (solo violin Preludio) is
a comparator. Writes `data/mined/cello_preludes/strands.yaml`. Exit code 0: a measurement, not a gate.

NO VOICE SEPARATION (CLAUDE.md "Musical Analysis": separation was built, measured and refused). Nothing
here assigns a note to a voice. Every statistic is PER WINDOW: the window's LOWEST sounding pitch (the
BASS of the window), its HIGHEST (the TOP), and the rest (INNER). No per-note label is written.

INPUTS.
  * Notes: tNote under the movement's actuators, junk excluded, every actuator MERGED into one line;
    a second note of the same pitch at the same tick is a duplicate and dropped (the longer gate kept).
    The read is asserted note-for-note equal to `canonical_reader.load_movement`. Positions come from
    `canonical_grid` (the corpus's own bar grid). `release_tick` is a MIDI GATE: used only to see a
    note still sounding into a later window (HELD-IN: gate end more than `_HOLD_TOLERANCE` past the
    window start), never as notation.
  * Ornaments: a run of >= `_TRILL_MIN_NOTES` single-note onsets at IOI <= 1/32 alternating two
    pitches <= 2 semitones apart is a sequencer-realised trill; every onset of it after the first is
    dropped (counted in `meta.ornament_onsets_dropped`), so a trill does not flood the inner notes.
  * Chords: M2's published chord grid, `data/mined/cello_preludes/implied_harmony.yaml` (the reader
    of `tools/research/mine_cello_prelude_harmony.py`). Its corpus stamp and interpret version are asserted equal
    to this DB's, and its movement ids to this catalogue query. A grid row with no chord (unexplained)
    stays a window; its notes carry no chord function.

WINDOWS (two levels).
  * CHORD windows = M2's grid spans (mostly one per bar: M2 found one chord per bar in 0.78-0.99 of
    bars). Two windows are ADJACENT when one ends where the next starts (M2 omits silent spans).
  * FIGURE windows = the half bar in duple metres (4/4; 12/8 = two dotted halves), the beat in 3/4;
    none in 3/8 (the fugue's beat is one eighth, so its chord window, the bar, is its figure too).
  * SLOTS: a note's slot = (onset - window start) / currency, the currency being the part's modal
    inter-onset interval; a note off that grid keeps its fraction ('3/2'). A held-in pitch has no slot.

STATISTICS, per part and level.
  1. BASS and TOP: slot of the pitch's first strike in the window; strikes of that pitch per window
     and per bar; its IOI in currency units (and gates held past the next onset); its CHORD FUNCTION
     (root / third / fifth / seventh / nct against the window's chord; per note, the chord window
     holding its onset); motion between adjacent windows (same / step <= 2 st / third / fourth /
     tritone / fifth / sixth / seventh / octave / beyond, signed). The TOP at each ROOT CHANGE: holds a
     common tone (same pitch, in both chords), repeats a pitch that is not common, steps, or leaps.
     The first strike's POSITION among the window's onsets (first / other / last) and its metric level
     in the bar, with the function split by position; bass motion also between windows whose bass
     OPENS both windows (the struck bass line without run-bottoms).
     RESTATED: share of figure windows whose bass (top) pitch equals their chord window's.
  2. PEDAL RUNS: maximal runs of >= 2 adjacent chord windows with ONE bass (top) pitch. Typed by how the
     pitch recurs over the run's onset groups: HELD (some window only holds it), REITERATED (modal
     strike period 1 onset), ALTERNATING (period 2: bariolage), RE-STRUCK (period >= 3). Strike rate:
     every figure window or faster / about once a bar / sparser (>= 0.75 of the count). Degree =
     semitones above the home tonic and above the bar's tKeyArea tonic; roots above the run. A run of
     >= 2 bars under >= 2 roots is a PEDAL; under one root it is a held chord, reported apart.
  3. VOICE-LEADING PROOFS (chord windows).
     SEVENTH: a seventh chord whose seventh sounds; RESOLVED when the next adjacent window sounds a
     pitch 1-2 semitones below a sounding seventh pitch (same octave). Controls: the step below an
     OCTAVE away in the next window (same harmony, other register: isolates the strand), the step
     ABOVE in the next, and the step below in the PREVIOUS window. Split by whether the next root differs.
     LEADING TONE, two frames: FUNCTIONAL (a major/dom7 window whose next root is a fifth below: the
     leading tone is its third; a diminished/dim7/half-dim7 window whose next root is a semitone up:
     its root) and KEY (tKeyArea: a major/dom7 chord on the key's dominant or a diminished-type chord
     on its leading tone; leading tone = tonic - 1). RESOLVED when the next window sounds the pitch a
     semitone above; controls: the semitone above an octave away in the next window, the semitone
     BELOW in the next, the semitone above in the previous.
     PARALLELS: adjacent windows whose bass-top intervals are the same perfect class (0 or 7 mod 12,
     both > 0): parallel (both move, same direction), contrary, oblique, repeated; with the count of
     same-class pairs expected if windows were independent (pairs x class share squared).
  4. INNER notes (chord windows: struck, neither the bass nor the top pitch): chord-tone share;
     non-chord tones by metric level of the onset (bar, half bar, beat, sub-beat, ...), line approach
     and departure (to the nearest pitch of the adjacent onset group: repeat / step / leap), type
     (passing, neighbour, appoggiatura, escape, leap-both, repeated), and whether a step neighbour lies
     within two onset groups (the implied-strand step). The same for inner CHORD tones is the baseline.
  5. WHERE THE HARMONY IS STATED: per figure slot and per bar slot, the functions of the notes struck
     there and the share of bass/top/inner; the slot at which the root, third, fifth and seventh are
     FIRST struck in each chord window; share of chord windows whose triad is complete inside the
     first figure window. `figure_slots_no_adjacency` is the SAME per-slot histogram over only those
     figure windows in which no onset sounds a pitch the onset before it sounded -- the population the
     composer's own no-adjacency law leaves (#0491, operator ruling 2026-09-22). `figure_slots` beside
     it stays the whole-population read and is what S22.5's family scalars are promoted from.
     `figure_level_no_adjacency` reads the same population's PER-WINDOW statistics -- the strands' strike
     counts and first-strike slots, their interval, and CARRYING: how often a figure window strikes its
     chord window's bass pitch and, of those, how often first on slot 0 (the bass clock's conditional;
     `figure_level.carrying` is the same over every window).
  6. VALIDATION: hand-read passages (bass/top pitch and slot, read from the notes before the first run)
     and the earlier ad-hoc claims inside this scope.

CIRCULARITY (the method's main weakness, quantified in the data): M2's reader breaks chord ties in
favour of a chord containing the bass and then rooted on it, requires every non-chord tone to have a
step neighbour within two onset groups, and requires chord tones to carry >= 0.5 of the weighted mass.
So "bass is the root", "non-chord tones move by step" and the chord-tone shares are partly the reader's
own rules; the data counts the tie-settled windows and gives chord-tone baselines beside them.
"""
from __future__ import annotations

import argparse
import bisect
import sqlite3
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import groupby
from pathlib import Path

import yaml

from analysis.io.canonical_grid import MovementGrid, movement_grid
from analysis.io.canonical_reader import load_movement
from analysis.io.corpus_provenance import require_current_interpret, stamp_of, to_json
from analysis.io.corpus_reader import pitch_name
from common.constants import (PIECE_LEAP_MIN_SEMITONES, PIECE_PERFECT_SEMITONE_CLASSES,
                              PIECE_STEP_MAX_SEMITONES, PITCH_CLASS_NAMES)
from corpus.tools.canonical.canonical_interpret import INTERPRET_VERSION
from corpus.tools.canonical.decorate_key import home_key
from corpus.tools.canonical.decorate_music import name_to_pc
from theory.chord_spelling import QUALITY_OFFSETS, SEVENTH_QUALITIES
from theory.melodic_motion import COARSE_CLASSES, coarse_class, motion_class

_REPO: Path = Path(__file__).resolve().parents[2]
_OUT_DIR: Path = _REPO / "data" / "mined" / "cello_preludes"
_OUT_YAML: str = "strands.yaml"
_HARMONY_YAML: Path = _OUT_DIR / "implied_harmony.yaml"

_CATALOG: str = "BWV"
_ORDINAL: int = 1
_CELLO: tuple[str, ...] = ("1007", "1008", "1009", "1010", "1011", "1012")
_COMPARATOR: tuple[str, ...] = ("1006",)
_OUT_OF_FAMILY: frozenset[str] = frozenset({"BWV 1011 fugue", "BWV 1006"})
_SELECT_SQL: str = (
    "SELECT m.ID, w.catalog_number FROM tMovement m JOIN tFile f ON f.ID = m.file "
    "JOIN tWork w ON w.ID = f.work WHERE m.preferred = 1 AND w.catalog = ? AND m.ordinal = ? "
    "AND w.catalog_number = ?")
_NOTE_SQL: str = (
    "SELECT n.ID, a.ID, a.ordinal, n.midiNote, n.onset_tick, n.release_tick FROM tNote n "
    "JOIN tActuator a ON a.ID = n.actuator LEFT JOIN tNoteJunk j ON j.note = n.ID "
    "WHERE a.movement = :movement AND j.note IS NULL ORDER BY n.onset_tick, a.ordinal, n.midiNote")

_TIME_GRID: int = 7680                       # holds ppq 384 and 480 grids exactly
_OCTAVE: int = 12
_HOLD_TOLERANCE: Fraction = Fraction(1, 32)  # a gate must reach this far into a window to be held-in
_TRILL_MAX_IOI: Fraction = Fraction(1, 32)
_TRILL_MIN_NOTES: int = 6
_COMPOUND_BEAT: int = 3
_STRAND_REACH: int = 2                       # onset groups searched for an implied-strand step
_MUST_BE_CHORD_TONE: float = 0.9             # a slot this consonant is reported as a chord-tone slot
_MIN_SLOT_NOTES: int = 10
_TOP_ROWS: int = 6
_ROUND: int = 3
_FUNCTIONS: tuple[str, ...] = ("root", "third", "fifth", "seventh", "nct")
_FUNCTION_OF_INTERVAL: dict[int, str] = {0: "root", 3: "third", 4: "third", 6: "fifth", 7: "fifth",
                                         8: "fifth", 9: "seventh", 10: "seventh", 11: "seventh"}
_SEVENTH_INTERVALS: frozenset[int] = frozenset({9, 10, 11})
_DOMINANT_QUALITIES: frozenset[str] = frozenset({"major", "dom7"})
_LEADING_QUALITIES: frozenset[str] = frozenset({"diminished", "dim7", "halfdim7"})
_FIFTH_DOWN: int = 5                         # root interval folded up: a fifth down = a fourth up
_THIRD_MAX: int = 4
_PEDAL_TYPES: tuple[str, ...] = ("held", "reiterated", "alternating", "re_struck", "single_strike")
_PEDAL_MIN_BARS: int = 2                     # a PEDAL is a run of >= this many bars ...
_PEDAL_MIN_ROOTS: int = 2                    # ... under >= this many distinct roots (one root: a held chord)
_NOT_DISCRIMINATING: float = 0.9             # a control reaching this share of the test's rate: the test proves little
_LEVELS: tuple[str, ...] = ("bar", "half_bar", "beat", "sub_beat", "sub_sub_beat", "finer")
_FIGURE_RATE_FLOOR: float = 0.75             # strikes per figure window that count as once per figure window
_SEMITONE: int = 1
_MAJOR_THIRD: int = 4
_DOMINANT: int = 7
_CLAIM_DOMINANT_FROM, _CLAIM_DOMINANT_TO = 0.51, 0.74   # the earlier claim's range, tested as stated
_CLAIM_TONIC_FROM: float = 0.8
_CLAIM_MARGIN: float = 0.02                  # a start this close to a claimed range is reported as a near miss
_TIE_BY_BASS: tuple[str, ...] = ("tie:bass_in_chord", "tie:bass_root")

# HAND-READ PASSAGES, read from the notes (a tick dump of the DB) BEFORE this tool first ran:
# (part, level, bar, window number in the bar (1-based), bass, bass slot, top, top slot); a slot of
# None is a held-in pitch. Chord-level window numbers assume M2 reads the bar as one chord.
_PASSAGES: tuple[tuple[str, str, int, int, str, int | None, str, int | None], ...] = (
    ("BWV 1007", "chord", 1, 1, "G2", 0, "B3", 2), ("BWV 1007", "chord", 2, 1, "G2", 0, "C4", 2),
    ("BWV 1007", "chord", 3, 1, "G2", 0, "C4", 2), ("BWV 1007", "chord", 4, 1, "G2", 0, "B3", 2),
    ("BWV 1007", "figure", 1, 1, "G2", 0, "B3", 2), ("BWV 1007", "figure", 1, 2, "G2", 0, "B3", 2),
    ("BWV 1007", "figure", 2, 1, "G2", 0, "C4", 2), ("BWV 1007", "figure", 2, 2, "G2", 0, "C4", 2),
    ("BWV 1007", "figure", 3, 1, "G2", 0, "C4", 2), ("BWV 1007", "figure", 3, 2, "G2", 0, "C4", 2),
    ("BWV 1007", "figure", 4, 1, "G2", 0, "B3", 2), ("BWV 1007", "figure", 4, 2, "G2", 0, "B3", 2),
    ("BWV 1008", "chord", 1, 1, "D3", 0, "A3", 4), ("BWV 1008", "chord", 2, 1, "C#3", 0, "A#3", 4),
    ("BWV 1008", "figure", 1, 1, "D3", 0, "F3", 2), ("BWV 1008", "figure", 1, 2, "A3", 0, "A3", 0),
    ("BWV 1008", "figure", 1, 3, "D3", 3, "A3", None),
    ("BWV 1009", "chord", 45, 1, "G2", 0, "F4", 2), ("BWV 1009", "chord", 46, 1, "G2", 0, "E4", 2),
    ("BWV 1009", "figure", 45, 1, "G2", 0, "F4", 2), ("BWV 1009", "figure", 45, 3, "G2", 0, "F4", 2),
    ("BWV 1009", "figure", 46, 2, "G2", 0, "E4", 2),
    ("BWV 1010", "chord", 1, 1, "D#2", 0, "D#4", 1), ("BWV 1010", "chord", 2, 1, "D#2", 0, "D#4", 1),
    ("BWV 1010", "figure", 1, 1, "D#2", 0, "D#4", 1), ("BWV 1010", "figure", 1, 2, "A#2", 3, "A#3", 0),
    ("BWV 1011 intro", "chord", 1, 1, "C2", 0, "F3", 11),
    ("BWV 1011 intro", "figure", 1, 1, "C2", 0, "C3", 0),
    ("BWV 1011 intro", "figure", 1, 2, "C3", 0, "F3", 3),
    ("BWV 1012", "chord", 1, 1, "D3", 0, "D4", 11), ("BWV 1012", "chord", 2, 1, "D3", 0, "D4", 11),
    ("BWV 1012", "figure", 1, 1, "D3", 0, "F#3", 5), ("BWV 1012", "figure", 1, 2, "D3", 0, "D4", 5),
)
# Function checks read by hand from the notes and the plain harmony: (part, bar, expected bass function).
_BASS_FUNCTIONS: tuple[tuple[str, int, str], ...] = (
    ("BWV 1007", 1, "root"), ("BWV 1007", 2, "fifth"), ("BWV 1007", 17, "fifth"),
    ("BWV 1009", 45, "root"), ("BWV 1009", 46, "fifth"), ("BWV 1010", 1, "root"),
    ("BWV 1010", 5, "fifth"), ("BWV 1012", 1, "root"),
)
# Voice-leading pairs read by hand from the notes: (part, bar of the dominant window, its seventh, the
# seventh's resolution, its leading tone, the leading tone's resolution). BWV 1009 b45 G2 B3 F4 B3 x3 ->
# b46 G2 C4 E4 C4 x3 (G7 -> C); BWV 1010 b18 D#2 C#4 A#3 G3 A#3 D#3 G3 C#3 -> b19 G#2 C4 G#3 D#3 G#3 C3
# D#3 G#2 (Eb7 -> Ab: Db4 -> C4, G3 -> Ab3).
_VOICE_LEADING: tuple[tuple[str, int, str, str, str, str], ...] = (
    ("BWV 1009", 45, "F4", "E4", "B3", "C4"),
    ("BWV 1010", 18, "C#4", "C4", "G3", "G#3"),
)


# ----------------------------------------------------------------------------------------------
# Reading
# ----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Tone:
    """One distinct pitch struck at one onset of the merged line."""
    midi: int
    onset: Fraction      # whole notes from the movement's notated origin
    release: Fraction    # MIDI gate end, whole notes
    group: int           # index of its onset group (after ornament drops)
    bar: int
    ioi: Fraction        # to the next onset group; the last runs to its bar end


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

    @property
    def bar_len(self) -> Fraction:
        return Fraction(self.num, self.den)

    @property
    def beat(self) -> Fraction:
        compound = self.num % _COMPOUND_BEAT == 0 and self.num > _COMPOUND_BEAT  # lawcheck: L028 metre numerator divisibility names the beat unit
        return Fraction(_COMPOUND_BEAT if compound else 1, self.den)

    @property
    def beats(self) -> int:
        count = self.bar_len / self.beat
        assert count.denominator == 1, f"{self.label}: bar {self.bar_len} is not whole beats of {self.beat}"
        return int(count)

    @property
    def figure_len(self) -> Fraction | None:
        """Half bar in duple metres, the beat in simple triple metres, none when the beat is the currency."""
        if self.beats % 2 == 0:  # lawcheck: L028 beats-per-bar parity picks half bar vs beat
            return self.bar_len / 2
        if self.beat <= self.currency * 2:
            return None
        return self.beat

    @property
    def metre(self) -> str:
        return f"{self.num}/{self.den}"

    def bar_start(self, bar: int) -> Fraction:
        return self.at_whole + (bar - self.bars_before - 1) * self.bar_len  # lawcheck: L028 bar index to time, a coordinate conversion within the metre segment

    @property
    def bars(self) -> int:
        return self.bar_hi - self.bar_lo + 1


@dataclass(frozen=True)
class Chord:
    root: int
    quality: str

    @property
    def pcs(self) -> frozenset[int]:
        return frozenset((self.root + o) % _OCTAVE for o in QUALITY_OFFSETS[self.quality])  # lawcheck: L028 pitch-class fold

    @property
    def name(self) -> str:
        return f"{PITCH_CLASS_NAMES[self.root]}:{self.quality}"


@dataclass(frozen=True)
class Window:
    lo: Fraction
    hi: Fraction
    bar: int
    index: int              # 1-based window number inside its bar
    chord: Chord | None
    key: tuple[int, str]    # tKeyArea key of the bar, from M2's grid
    flags: str
    m2_bass: str | None


@dataclass(frozen=True)
class Strand:
    """Per-window statistics: the lowest / highest sounding pitch and every tone struck in the window."""
    window: Window
    struck: tuple[Tone, ...]
    held_in: tuple[Tone, ...]
    bass: int
    top: int

    @property
    def sounding(self) -> frozenset[int]:
        return frozenset(t.midi for t in self.struck + self.held_in)

    def first(self, midi: int) -> Tone | None:
        return next((t for t in self.struck if t.midi == midi), None)

    def strikes(self, midi: int) -> int:
        return sum(1 for t in self.struck if t.midi == midi)


def _exact(whole_notes: float | Fraction) -> Fraction:
    """A metre segment's position as an exact fraction (the metre map may carry it as a float)."""
    exact = Fraction(whole_notes).limit_denominator(_TIME_GRID)
    assert abs(float(exact) - float(whole_notes)) < 1e-9, f"{whole_notes} whole notes is off the {_TIME_GRID} grid"
    return exact


def _pc(midi: int) -> int:
    return midi % _OCTAVE  # lawcheck: L028 pitch-class fold of a MIDI number


def _share(part: float, whole: float) -> float | None:
    return round(part / whole, _ROUND) if whole else None


def _shares(counter: Counter, keys: tuple[str, ...] | None = None) -> dict[str, float | None]:
    total = sum(counter.values())
    names = keys if keys is not None else tuple(k for k, _v in counter.most_common())
    return {k: _share(counter[k], total) for k in names}


def _select(conn: sqlite3.Connection, numbers: tuple[str, ...]) -> dict[str, int]:
    out: dict[str, int] = {}
    for number in numbers:
        rows = conn.execute(_SELECT_SQL, (_CATALOG, _ORDINAL, number)).fetchall()
        assert len(rows) == 1, (
            f"{_CATALOG} {number} movement {_ORDINAL}: {len(rows)} preferred movements, expected exactly "
            f"one. The cello-suite split (#0461) must be in this corpus; rebuild with build_canonical.cmd.")
        out[number] = int(rows[0][0])
    return out


def _raw_notes(conn: sqlite3.Connection, movement: int, grid: MovementGrid) -> list[tuple[int, int, int, int, int]]:
    """(note id, actuator id, midi, onset tick, release tick), asserted equal to `load_movement`'s read."""
    rows = [(int(n), int(a), int(m), int(on), int(rel)) for n, a, _o, m, on, rel
            in conn.execute(_NOTE_SQL, {"movement": movement})]
    assert rows, f"movement {movement}: no notes"
    theirs = Counter((r.bar, r.beat, r.midi, r.track) for r in load_movement(conn, movement).rows)
    mine = Counter()
    for _n, actuator, midi, onset, release in rows:
        assert release >= onset, f"movement {movement}: a release_tick precedes its onset_tick at tick {onset}"
        bar, beat = grid.bar_beat(onset_tick=onset)
        mine[(bar, float(beat), midi, str(actuator))] += 1
    assert theirs == mine, (
        f"movement {movement}: this tool's note read disagrees with load_movement "
        f"({sum((theirs - mine).values())} rows only there, {sum((mine - theirs).values())} only here); "
        f"fix the SQL here, not the reader")
    return rows


def _groups(rows: list[tuple[int, int, int, int, int]], grid: MovementGrid) -> tuple[list[dict[int, int]], list[int], int]:
    """Onset groups {midi: release tick} in tick order, their ticks, and the duplicates dropped."""
    by_tick: dict[int, dict[int, int]] = defaultdict(dict)
    duplicates = 0
    for _n, _a, midi, onset, release in rows:
        if midi in by_tick[onset]:
            duplicates += 1
            by_tick[onset][midi] = max(by_tick[onset][midi], release)
            continue
        by_tick[onset][midi] = release
    ticks = sorted(by_tick)
    return [by_tick[t] for t in ticks], ticks, duplicates


def _ornament_drops(groups: list[dict[int, int]], offsets: list[Fraction]) -> set[int]:
    """Indices of trill onsets after each run's first (see the docstring)."""
    def link(j: int) -> bool:
        a, b, c = groups[j], groups[j + 1], groups[j + 2]
        if any(len(g) != 1 for g in (a, b, c)):
            return False
        if offsets[j + 1] - offsets[j] > _TRILL_MAX_IOI or offsets[j + 2] - offsets[j + 1] > _TRILL_MAX_IOI:
            return False
        (pa,), (pb,), (pc,) = a, b, c
        return pa == pc and 0 < abs(pa - pb) <= PIECE_STEP_MAX_SEMITONES

    links = [link(j) for j in range(len(groups) - 2)]
    drops: set[int] = set()
    j = 0
    while j < len(links):
        if not links[j]:
            j += 1
            continue
        k = j
        while k + 1 < len(links) and links[k + 1]:
            k += 1
        if k - j + 3 >= _TRILL_MIN_NOTES:
            drops.update(range(j + 1, k + 3))
        j = k + 1
    return drops


def _tones(conn: sqlite3.Connection, movement: int) -> tuple[list[Tone], MovementGrid, dict[str, int]]:
    grid = movement_grid(conn, movement)
    rows = _raw_notes(conn, movement, grid)
    groups, ticks, duplicates = _groups(rows, grid)
    offsets = [grid.offset(onset_tick=t) for t in ticks]
    drops = _ornament_drops(groups, offsets)
    kept = [i for i in range(len(groups)) if i not in drops]
    tones: list[Tone] = []
    for g, i in enumerate(kept):
        bar = grid.bar_beat(onset_tick=ticks[i])[0]
        nxt = offsets[kept[g + 1]] if g + 1 < len(kept) else None
        seg = next(s for s in reversed(grid.metre.segments) if s.at_whole <= offsets[i])
        bar_end = _exact(seg.at_whole) + (bar - seg.bars_before) * Fraction(seg.num, seg.den)  # lawcheck: L028 bar index to time, a coordinate conversion
        ioi = (nxt if nxt is not None else bar_end) - offsets[i]
        for midi in sorted(groups[i]):
            tones.append(Tone(midi=midi, onset=offsets[i], release=grid.offset(onset_tick=groups[i][midi]),
                              group=g, bar=bar, ioi=ioi))
    return tones, grid, {"notes_read": len(rows), "same_pitch_duplicates_dropped": duplicates,
                         "ornament_onsets_dropped": len(drops), "onset_groups_kept": len(kept)}


def _currency(tones: list[Tone], bar_lo: int, bar_hi: int) -> Fraction:
    """The modal inter-onset interval of the part (ties to the shorter)."""
    iois = Counter()
    seen: set[int] = set()
    for t in tones:
        if bar_lo <= t.bar <= bar_hi and t.group not in seen:
            seen.add(t.group)
            iois[t.ioi] += 1
    best = max(iois.values())
    return min(i for i, c in iois.items() if c == best)


def _parse_key(text: str) -> tuple[int, str]:
    tonic, _sep, mode = str(text).strip().partition(" ")
    assert mode in ("major", "minor"), f"key {text!r} is not '<tonic> major|minor'"
    return name_to_pc(tonic), mode


def _harmony_doc(conn: sqlite3.Connection, db: Path, ids: dict[str, int]) -> dict:
    doc = yaml.safe_load(_HARMONY_YAML.read_text(encoding="utf-8"))
    assert isinstance(doc, dict) and "parts" in doc and "meta" in doc, (
        f"{_HARMONY_YAML}: not M2's implied-harmony data; run tools\\research\\mine_cello_prelude_harmony.py first")
    stamp = to_json(stamp_of(conn, str(db)))
    assert doc["meta"]["corpus"] == stamp, (
        f"{_HARMONY_YAML} was mined from another corpus generation ({doc['meta']['corpus']}) than {db} "
        f"({stamp}); re-run tools\\research\\mine_cello_prelude_harmony.py on this DB first")
    assert doc["meta"]["interpret_version"] == INTERPRET_VERSION, (
        f"{_HARMONY_YAML}: interpret {doc['meta']['interpret_version']} but the code is {INTERPRET_VERSION}; "
        f"re-run tools\\research\\mine_cello_prelude_harmony.py")
    theirs = doc["meta"]["movements"] | doc["meta"]["comparator"]
    for number, movement in ids.items():
        assert theirs.get(f"BWV {number}") == movement, (
            f"{_HARMONY_YAML}: BWV {number} is movement {theirs.get(f'BWV {number}')} there, {movement} here")
    return doc


def _parts(conn: sqlite3.Connection, number: str, movement: int, blocks: dict[str, dict],
           tones: list[Tone], grid: MovementGrid) -> list[tuple[Part, dict]]:
    home = home_key(conn, movement)
    assert home is not None, f"BWV {number}: the catalogue states no home key"
    out: list[tuple[Part, dict]] = []
    mine = {k: v for k, v in blocks.items() if k == f"BWV {number}" or k.startswith(f"BWV {number} ")}
    assert len(mine) == len(grid.metre.segments), (
        f"BWV {number}: {len(grid.metre.segments)} metre segments but {len(mine)} M2 parts")
    for (label, block), seg in zip(mine.items(), grid.metre.segments):
        lo, hi = (int(b) for b in block["bars"])
        assert lo == seg.bars_before + 1 and block["metre"] == f"{seg.num}/{seg.den}", (
            f"{label}: M2 part bars {lo}-{hi} {block['metre']} do not match metre segment "
            f"{seg.num}/{seg.den} from bar {seg.bars_before + 1}")
        out.append((Part(label=label, number=number, movement=movement, num=seg.num, den=seg.den,
                         at_whole=_exact(seg.at_whole), bars_before=seg.bars_before, bar_lo=lo, bar_hi=hi,
                         home=home, currency=_currency(tones, lo, hi)), block))
    return out


def _chord_windows(part: Part, block: dict) -> list[Window]:
    columns = block["grid_columns"]
    col = {name: columns.index(name) for name in ("bar", "beat_lo", "beats", "whole_notes", "root_pc",
                                                  "quality", "bass", "tkeyarea_key", "flags")}
    out: list[Window] = []
    for row in block["grid"]:
        bar, beat_lo, beats = int(row[col["bar"]]), int(row[col["beat_lo"]]), int(row[col["beats"]])
        lo = part.bar_start(bar) + (beat_lo - 1) * part.beat  # lawcheck: L028 beat index to time within one bar, a coordinate conversion
        hi = lo + beats * part.beat  # lawcheck: L028 beat count to time, a coordinate conversion
        assert abs(float(hi - lo) - float(row[col["whole_notes"]])) < 1e-9, (
            f"{part.label} bar {bar}: M2 row spans {row[col['whole_notes']]} whole notes, not {beats} beats of {part.beat}")
        root = row[col["root_pc"]]
        chord = None if root is None else Chord(root=int(root), quality=str(row[col["quality"]]))
        index = 1 + sum(1 for w in out if w.bar == bar)
        out.append(Window(lo=lo, hi=hi, bar=bar, index=index, chord=chord,
                          key=_parse_key(row[col["tkeyarea_key"]]), flags=str(row[col["flags"]] or ""),
                          m2_bass=row[col["bass"]]))
    return out


def _figure_windows(part: Part, chords: list[Window]) -> list[Window]:
    size = part.figure_len
    if size is None:
        return []
    starts = [w.lo for w in chords]
    out: list[Window] = []
    for bar in range(part.bar_lo, part.bar_hi + 1):
        count = part.bar_len / size
        assert count.denominator == 1, f"{part.label}: figure window {size} does not divide the bar"
        for k in range(int(count)):
            lo = part.bar_start(bar) + k * size  # lawcheck: L028 window index to time within one bar, a coordinate conversion
            host = _host(chords, starts, lo)
            key = host.key if host is not None else chords[0].key
            out.append(Window(lo=lo, hi=lo + size, bar=bar, index=k + 1,
                              chord=host.chord if host is not None else None, key=key, flags="", m2_bass=None))
    return out


def _host(windows: list[Window], starts: list[Fraction], at: Fraction) -> Window | None:
    i = bisect.bisect_right(starts, at) - 1
    if i < 0 or not windows[i].lo <= at < windows[i].hi:
        return None
    return windows[i]


def _strands(windows: list[Window], tones: list[Tone]) -> list[Strand]:
    onsets = [t.onset for t in tones]
    longest = max(t.release - t.onset for t in tones)
    out: list[Strand] = []
    for w in windows:
        a, b = bisect.bisect_left(onsets, w.lo), bisect.bisect_left(onsets, w.hi)
        struck = tuple(tones[a:b])
        back = bisect.bisect_left(onsets, w.lo - longest)
        held = tuple(t for t in tones[back:a] if t.release > w.lo + _HOLD_TOLERANCE)
        pitches = [t.midi for t in struck + held]
        if not pitches:
            continue
        out.append(Strand(window=w, struck=struck, held_in=held, bass=min(pitches), top=max(pitches)))
    return out


def _adjacent(strands: list[Strand]) -> list[tuple[Strand, Strand]]:
    return [(a, b) for a, b in zip(strands, strands[1:]) if a.window.hi == b.window.lo]


# ----------------------------------------------------------------------------------------------
# Labels
# ----------------------------------------------------------------------------------------------

def _function(chord: Chord | None, midi: int) -> str | None:
    if chord is None:
        return None
    interval = (midi - chord.root) % _OCTAVE  # lawcheck: L028 pitch-class interval fold
    if interval not in QUALITY_OFFSETS[chord.quality]:
        return "nct"
    return _FUNCTION_OF_INTERVAL[interval]


def _note_function(chords: list[Window], starts: list[Fraction], tone: Tone) -> str | None:
    host = _host(chords, starts, tone.onset)
    return _function(host.chord if host is not None else None, tone.midi)


def _slot(part: Part, window: Window, tone: Tone) -> Fraction:
    """Position in the window in currency units; a note off the currency grid keeps its fraction."""
    return (tone.onset - window.lo) / part.currency  # lawcheck: L028 time over time, a coordinate conversion to currency units


def _slot_out(slot: Fraction | str) -> int | str:
    if isinstance(slot, str):
        return slot
    return int(slot) if slot.denominator == 1 else str(slot)


def _slot_counts(counter: Counter) -> dict[str, int]:
    """A slot histogram in slot order, `held_in` / `absent` last."""
    numeric = sorted(k for k in counter if not isinstance(k, str))
    named = sorted(k for k in counter if isinstance(k, str))
    return {str(_slot_out(k)): counter[k] for k in numeric + named}


def _position(s: Strand, tone: Tone) -> str:
    groups = sorted({t.group for t in s.struck})
    if tone.group == groups[0]:
        return "first_onset"
    return "last_onset" if tone.group == groups[-1] else "other_onset"


def _head(s: Strand, midi: int) -> bool:
    """The pitch is struck in the window's first onset group."""
    first = s.first(midi)
    return first is not None and _position(s, first) == "first_onset"


def _level(part: Part, tone: Tone) -> str:
    pos = tone.onset - part.bar_start(tone.bar)
    levels: list[tuple[Fraction, str]] = [(part.bar_len, "bar")]
    if part.beats % 2 == 0 and part.beats > 2:  # lawcheck: L028 beats-per-bar parity: does the bar halve into beat groups
        levels.append((part.bar_len / 2, "half_bar"))
    sub = part.beat / _COMPOUND_BEAT if part.beat.numerator == _COMPOUND_BEAT else part.beat / 2
    levels += [(part.beat, "beat"), (sub, "sub_beat"), (sub / 2, "sub_sub_beat")]
    return next((name for length, name in levels if pos % length == 0), "finer")  # lawcheck: L028 metric level test of a position against a level length, same unit


def _degree(midi: int, tonic: int) -> int:
    return (midi - tonic) % _OCTAVE  # lawcheck: L028 pitch-class interval fold


def _where(part: Part, bar: int) -> float:
    return round((bar - part.bar_lo) / part.bars, _ROUND)


# ----------------------------------------------------------------------------------------------
# 1. Bass and top
# ----------------------------------------------------------------------------------------------

def stat_strand(part: Part, strands: list[Strand], chords: list[Window], which: str) -> dict:
    starts = [w.lo for w in chords]
    slot, ordinal, strikes, ioi, func, where, level = Counter(), Counter(), Counter(), Counter(), Counter(), Counter(), Counter()
    by_where: dict[str, Counter] = defaultdict(Counter)
    by_index: dict[int, Counter] = defaultdict(Counter)
    held_gate = 0
    per_bar = 0.0
    bar_time = Fraction(0)
    for s in strands:
        pitch = s.bass if which == "bass" else s.top
        first = s.first(pitch)
        n = s.strikes(pitch)
        strikes[min(n, 4)] += 1
        per_bar += n
        bar_time += (s.window.hi - s.window.lo) / part.bar_len
        chord = s.window.chord
        if first is not None:
            host = _host(chords, starts, first.onset)
            chord = host.chord if host is not None else None
        f = _function(chord, pitch) or "no_chord"
        func[f] += 1
        position = "held_in" if first is None else _position(s, first)
        where[position] += 1
        by_where[position][f] += 1
        at = "held_in" if first is None else _slot(part, s.window, first)
        slot[at] += 1
        by_index[s.window.index][at] += 1
        if first is None:
            continue
        ordinal[1 + sorted({t.group for t in s.struck}).index(first.group)] += 1
        level[_level(part, first)] += 1
        units = first.ioi / part.currency
        ioi[str(units) if units <= 4 else "5-8" if units <= 8 else "9+"] += 1
        held_gate += first.release - first.onset >= first.ioi + part.currency
    n_w = len(strands)
    with_chord = n_w - func["no_chord"]
    tie = sum(1 for s in strands if any(t in s.window.flags for t in _TIE_BY_BASS))
    positions = ("first_onset", "other_onset", "last_onset", "held_in")
    out = {
        "windows": n_w,
        "first_strike_slot": _slot_counts(slot),
        "first_strike_slot_0_share": _share(slot[0], n_w),
        "first_strike_onset_position": {k: where[k] for k in positions},
        "first_strike_onset_position_shares": _shares(where, positions),
        "first_strike_onset_ordinal": {str(k): v for k, v in sorted(ordinal.items())},
        "first_strike_metric_level_in_bar": {k: level[k] for k in _LEVELS if level[k]},
        "strikes_per_window": {("4+" if k == 4 else str(k)): v for k, v in sorted(strikes.items())},
        "strikes_per_bar_mean": round(per_bar / float(bar_time), _ROUND) if bar_time else None,
        "first_strike_ioi_currency_units": dict(sorted(ioi.items())),
        "first_strike_gate_past_next_onset": held_gate,
        "function_counts": {k: func[k] for k in _FUNCTIONS + ("no_chord",)},
        "function_shares_of_chord_windows": {k: _share(func[k], with_chord) for k in _FUNCTIONS},
        "function_shares_by_onset_position": {
            p: {"n": sum(by_where[p][k] for k in _FUNCTIONS), **_shares(Counter({k: by_where[p][k] for k in _FUNCTIONS}), _FUNCTIONS)}
            for p in positions if by_where[p]},
        "windows_whose_chord_a_bass_tie_break_chose": tie,
    }
    if len(by_index) > 1:
        out["first_strike_slot_by_window_number_in_bar"] = {str(i): _slot_counts(c) for i, c in sorted(by_index.items())}
    return out


def stat_bass_root_without_ties(strands: list[Strand]) -> dict:
    """The bass-is-root share with the windows whose root M2 settled by a bass tie-break removed."""
    kept = [s for s in strands if s.window.chord is not None and not any(t in s.window.flags for t in _TIE_BY_BASS)]
    root = sum(1 for s in kept if _function(s.window.chord, s.bass) == "root")
    return {"windows": len(kept), "bass_root_share": _share(root, len(kept))}


def stat_motion(strands: list[Strand], which: str, heads_only: bool = False) -> dict:
    """Motion between adjacent windows; `heads_only` keeps pairs whose pitch opens both windows."""
    moves = Counter()
    coarse = Counter()
    sizes: list[int] = []
    for a, b in _adjacent(strands):
        pa, pb = (a.bass, b.bass) if which == "bass" else (a.top, b.top)
        if heads_only and not (_head(a, pa) and _head(b, pb)):
            continue
        d = pb - pa
        moves[motion_class(d)] += 1
        coarse[coarse_class(d)] += 1
        sizes.append(abs(d))
    up = sum(v for k, v in moves.items() if k.startswith("up_"))
    down = sum(v for k, v in moves.items() if k.startswith("down_"))
    n = sum(moves.values())
    return {"moves": n, "same_step_leap": _shares(coarse, COARSE_CLASSES),
            "up_share": _share(up, n), "down_share": _share(down, n),
            "median_size_semitones": sorted(sizes)[len(sizes) // 2] if sizes else None,
            # The SIZE histogram over the moves that moved. S22.2 found the size pools across the
            # family (1.40x) where the class mix does not (3.80x), and the class counts below cannot
            # re-derive it -- a `third` is three semitones or four. Published so the family constant
            # is a reading rather than a mapping someone invented between names and semitones.
            "size_semitones_when_moved": dict(sorted(Counter(s for s in sizes if s).items())),
            "by_class": dict(moves.most_common())}


def stat_contour(strands: list[Strand], which: str) -> dict:
    """Runs of moves in one direction (repeats neither break nor extend a run)."""
    runs: list[tuple[int, int, str]] = []   # (moves, semitones, direction)
    cur_dir, cur_n, cur_span, cur_start = 0, 0, 0, None
    longest: dict[str, tuple[int, int, str]] = {}
    pairs = _adjacent(strands)
    for a, b in pairs:
        d = (b.bass - a.bass) if which == "bass" else (b.top - a.top)
        if d == 0:
            continue
        sign = 1 if d > 0 else -1
        if sign != cur_dir:
            if cur_n:
                runs.append((cur_n, cur_span, cur_start))
            cur_dir, cur_n, cur_span, cur_start = sign, 0, 0, f"{a.window.bar}.{a.window.index}"
        cur_n += 1
        cur_span += d
    if cur_n:
        runs.append((cur_n, cur_span, cur_start))
    lengths = Counter(min(n, 5) for n, _s, _st in runs)
    for n, span, start in runs:
        key = "up" if span > 0 else "down"
        if key not in longest or (n, abs(span)) > (longest[key][0], abs(longest[key][1])):
            longest[key] = (n, span, start)
    return {"direction_runs": len(runs),
            "run_length_moves": {("5+" if k == 5 else str(k)): v for k, v in sorted(lengths.items())},
            "longest": {k: {"moves": v[0], "semitones": v[1], "from_window": v[2]} for k, v in sorted(longest.items())}}


def stat_top_at_changes(strands: list[Strand]) -> dict:
    kinds = Counter()
    for a, b in _adjacent(strands):
        ca, cb = a.window.chord, b.window.chord
        if ca is None or cb is None or ca.root == cb.root:
            continue
        d = b.top - a.top
        if d == 0:
            kinds["holds_common_tone" if _pc(a.top) in ca.pcs & cb.pcs else "repeats_non_common_pitch"] += 1
        elif abs(d) <= PIECE_STEP_MAX_SEMITONES:
            kinds["step"] += 1
        elif abs(d) <= _THIRD_MAX:
            kinds["third"] += 1
        else:
            kinds["leap_fourth_or_more"] += 1
    common_available = sum(1 for a, b in _adjacent(strands) if a.window.chord and b.window.chord
                           and a.window.chord.root != b.window.chord.root
                           and _pc(a.top) in a.window.chord.pcs & b.window.chord.pcs)
    keys = ("holds_common_tone", "repeats_non_common_pitch", "step", "third", "leap_fourth_or_more")
    return {"root_changes": sum(kinds.values()), "counts": {k: kinds[k] for k in keys},
            "shares": _shares(kinds, keys),
            "changes_where_the_old_top_is_common_to_both_chords": common_available,
            "common_tone_held_share_of_those": _share(kinds["holds_common_tone"], common_available)}


def stat_bass_at_changes(strands: list[Strand]) -> dict:
    change, hold = Counter(), Counter()
    for a, b in _adjacent(strands):
        if a.window.chord is None or b.window.chord is None:
            continue
        d = b.bass - a.bass
        bucket = hold if a.window.chord.root == b.window.chord.root else change
        bucket["same" if d == 0 else "step" if abs(d) <= PIECE_STEP_MAX_SEMITONES else "leap"] += 1
    keys = ("same", "step", "leap")
    return {"at_root_change": {"n": sum(change.values()), **_shares(change, keys)},
            "at_root_hold": {"n": sum(hold.values()), **_shares(hold, keys)}}


def stat_carrying(part: Part, figures: list[Strand], chord_strands: list[Strand]) -> dict:
    """How often a figure window CARRIES its chord window's bass -- strikes that pitch at all -- and, of
    those, how often it strikes it FIRST on slot 0: the conditional the weave's bass clock drew (a window was
    pinned only if it carried, #0491; the weave was deleted, `docs/Tier3_Design/cello_prelude_passage.md` S5.5).

    `figure_level.bass.first_strike_slot_0_share` is the MARGINAL over every window, clear ones
    included, and a clock that pins a carrying window at that rate pins too few. The chord window's
    lowest pitch stands for the bar's anchor, as `stat_restated` reads it; on the no-adjacency population
    it gives the same counts as the census's own bar anchor (statistic 8): 39/62 for BWV 1007, 87/157
    for BWV 1009."""
    starts = [s.window.lo for s in chord_strands]
    windows = [s.window for s in chord_strands]
    by_lo = {s.window.lo: s for s in chord_strands}
    carrying = opening = 0
    for f in figures:
        host = _host(windows, starts, f.window.lo)
        first = None if host is None else f.first(by_lo[host.lo].bass)
        if first is None:
            continue
        carrying += 1
        opening += _slot(part, f.window, first) == 0
    return {"windows": len(figures), "carrying": carrying, "carrying_share": _share(carrying, len(figures)),
            "opening": opening, "opens_given_carries_share": _share(opening, carrying)}


def stat_figure_no_adjacency(part: Part, figures: list[Strand], chords: list[Window],
                             chord_strands: list[Strand]) -> dict:
    """The PER-WINDOW figure statistics the composer reads, over only the windows its no-adjacency law
    can write (#0491, operator ruling 2026-09-22): `harmony_stated.figure_slots_no_adjacency`'s population.

    One event, one population. The weave's per-slot table is already read over it; the strands' strike
    counts, their interval and the clock's conditional measure the SAME windows' two extremes, so they are
    read over the same windows. Motion BETWEEN windows is not a per-window statistic and stays with
    `figure_level`. What the filter removes is not a random sample: every BWV 1007 window whose extremes
    sit closer than a fourth restates a pitch inside itself (4 of 4)."""
    kept = [s for s in figures if _no_adjacent_repeat(s)]
    return {"windows": len(figures), "windows_kept": len(kept),
            "bass": stat_strand(part, kept, chords, "bass"), "top": stat_strand(part, kept, chords, "top"),
            "bass_top_interval": stat_interval(kept), "carrying": stat_carrying(part, kept, chord_strands)}


def stat_restated(figures: list[Strand], chord_strands: list[Strand]) -> dict:
    starts = [s.window.lo for s in chord_strands]
    windows = [s.window for s in chord_strands]
    by_lo = {s.window.lo: s for s in chord_strands}
    counts = Counter()
    for f in figures:
        host = _host(windows, starts, f.window.lo)
        if host is None or host.hi - host.lo <= f.window.hi - f.window.lo:
            continue
        c = by_lo[host.lo]
        counts["n"] += 1
        counts["bass"] += f.bass == c.bass
        counts["top"] += f.top == c.top
        counts["bass_pc"] += _pc(f.bass) == _pc(c.bass)
    return {"figure_windows_inside_longer_chord_windows": counts["n"],
            "same_bass_pitch_share": _share(counts["bass"], counts["n"]),
            "same_bass_pitch_class_share": _share(counts["bass_pc"], counts["n"]),
            "same_top_pitch_share": _share(counts["top"], counts["n"])}


def stat_interval(strands: list[Strand]) -> dict:
    """How far the window's TOP sits above its BASS. `sizes` is the whole histogram and not merely its
    percentiles, because it is what SEATS a planned roof: a band admitted uniformly, or weighted by the
    BAR's own histogram, puts every window at the bar's maximum -- the bar's top being the max over its
    windows, its median gap is 16 semitones in BWV 1007 against 12 here, and 15 against 8 in BWV 1009."""
    spans = sorted(s.top - s.bass for s in strands)
    classes = Counter()
    for s in strands:
        span = s.top - s.bass
        classes["single_pitch" if span == 0 else "perfect_octave_class" if _pc(span) == 0
                else "perfect_fifth_class" if _pc(span) == _DOMINANT else "other"] += 1
    n = len(spans)
    return {"median_semitones": spans[n // 2] if n else None,
            "p10": spans[n // 10] if n else None, "p90": spans[(9 * n) // 10] if n else None,
            "band": [spans[0], spans[-1]] if n else None,
            "sizes": {str(size): spans.count(size) for size in sorted(set(spans))},
            "class_shares": _shares(classes, ("single_pitch", "perfect_octave_class", "perfect_fifth_class", "other"))}


def stat_m2_bass_agreement(strands: list[Strand]) -> dict:
    agree = sum(1 for s in strands if s.window.m2_bass == pitch_name(s.bass))
    return {"windows": len(strands), "same_as_m2_grid_bass": agree}


# ----------------------------------------------------------------------------------------------
# 2. Pedal runs
# ----------------------------------------------------------------------------------------------

def stat_pedals(part: Part, strands: list[Strand], which: str) -> dict:
    runs: list[list[Strand]] = []
    for s in strands:
        pitch = s.bass if which == "bass" else s.top
        last = runs[-1][-1] if runs else None
        same = last is not None and last.window.hi == s.window.lo and (last.bass if which == "bass" else last.top) == pitch
        if same:
            runs[-1].append(s)
        else:
            runs.append([s])
    rows = [_pedal_row(part, run, which) for run in runs if len(run) >= 2]
    kinds = Counter(r["type"] for r in rows)
    long_rows = [r for r in rows if r["length_bars"] >= _PEDAL_MIN_BARS]
    pedal_rows = [r for r in long_rows if _is_pedal(r)]
    return {"runs_of_2_plus_windows": len(rows), "types": {k: kinds[k] for k in _PEDAL_TYPES},
            "runs_of_2_plus_bars": len(long_rows),
            "types_of_2_plus_bar_runs": dict(sorted(Counter(r["type"] for r in long_rows).items())),
            "pedals_2_plus_bars_under_2_plus_roots": len(pedal_rows),
            "pedal_types": {k: sum(1 for r in pedal_rows if r["type"] == k) for k in _PEDAL_TYPES},
            "pedal_strike_rates": dict(sorted(Counter(r["strike_rate"] for r in pedal_rows).items())),
            "pedal_degrees_above_home_tonic": dict(sorted(Counter(r["semitones_above_home_tonic"] for r in pedal_rows).items())),
            "pedal_bar_share": _share(sum(r["length_bars"] for r in pedal_rows), part.bars),
            "one_chord_runs_2_plus_bars": len(long_rows) - len(pedal_rows),
            "runs": rows}


def _is_pedal(row: dict) -> bool:
    """The pedal table's PEDAL: a run row of >= _PEDAL_MIN_BARS bars under >= _PEDAL_MIN_ROOTS distinct roots."""
    return row["length_bars"] >= _PEDAL_MIN_BARS and row["distinct_roots_above"] >= _PEDAL_MIN_ROOTS


def _pedal_row(part: Part, run: list[Strand], which: str) -> dict:
    pitch = run[0].bass if which == "bass" else run[0].top
    hits = sorted({t.group for s in run for t in s.struck if t.midi == pitch})
    groups = sorted({t.group for s in run for t in s.struck})
    periods = Counter(b - a for a, b in zip(hits, hits[1:]))
    modal = min(p for p, c in periods.items() if c == max(periods.values())) if periods else None
    held = any(s.first(pitch) is None for s in run)
    kind = "held" if held else "single_strike" if modal is None else {1: "reiterated", 2: "alternating"}.get(modal, "re_struck")
    roots: list[str] = []
    for s in run:
        name = s.window.chord.name if s.window.chord else "none"
        if not roots or roots[-1] != name:
            roots.append(name)
    length = sum((s.window.hi - s.window.lo) for s in run) / part.bar_len
    per_bar = len(hits) / float(length) if length else 0.0
    figures = float(part.bar_len / (part.figure_len or part.bar_len))
    rate = ("every_figure_window_or_faster" if per_bar >= _FIGURE_RATE_FLOOR * figures
            else "about_once_a_bar" if per_bar >= _FIGURE_RATE_FLOOR else "sparser_than_once_a_bar")
    key_tonic, key_mode = run[0].window.key
    return {"pitch": pitch_name(pitch), "bars": [run[0].window.bar, run[-1].window.bar], "windows": len(run),
            "length_bars": round(float(length), _ROUND), "at": _where(part, run[0].window.bar),
            "ends_at": _where(part, run[-1].window.bar + 1),
            "semitones_above_home_tonic": _degree(pitch, part.home[0]),
            "semitones_above_tkeyarea_tonic": _degree(pitch, key_tonic),
            "tkeyarea_key": f"{PITCH_CLASS_NAMES[key_tonic]} {key_mode}",
            "type": kind, "modal_strike_period_onsets": modal,
            "strike_share_of_onsets": _share(len(hits), len(groups)),
            "strikes_per_bar": round(per_bar, _ROUND), "strike_rate": rate,
            "distinct_roots_above": len({r for r in roots if r != "none"}), "chords_above": roots}


# ----------------------------------------------------------------------------------------------
# 3. Voice-leading proofs
# ----------------------------------------------------------------------------------------------

def _strand_of(s: Strand, midi: int) -> str:
    return "bass" if midi == s.bass else "top" if midi == s.top else "inner"


def stat_sevenths(strands: list[Strand]) -> dict:
    by_lo = {s.window.lo: s for s in strands}
    by_hi = {s.window.hi: s for s in strands}
    c = Counter()
    notes = Counter()
    by_quality: dict[str, Counter] = defaultdict(Counter)
    for s in strands:
        chord = s.window.chord
        if chord is None or chord.quality not in SEVENTH_QUALITIES:
            continue
        c["seventh_chord_windows"] += 1
        offset = max(QUALITY_OFFSETS[chord.quality] & _SEVENTH_INTERVALS)
        pc = (chord.root + offset) % _OCTAVE  # lawcheck: L028 pitch-class fold
        sevenths = sorted(m for m in s.sounding if _pc(m) == pc)
        nxt, prv = by_lo.get(s.window.hi), by_hi.get(s.window.lo)
        if not sevenths:
            c["seventh_not_sounding"] += 1
            continue
        if nxt is None or nxt.window.chord is None:
            c["no_adjacent_next_chord"] += 1
            continue
        group = "next_root_differs" if nxt.window.chord.root != chord.root else "next_root_same"
        below = [m for m in sevenths if {m - 1, m - 2} & nxt.sounding]
        above = [m for m in sevenths if {m + 1, m + 2} & nxt.sounding]
        before = [m for m in sevenths if prv is not None and {m - 1, m - 2} & prv.sounding]
        octave = [m for m in sevenths if {m - step + k for step in (1, 2) for k in (-_OCTAVE, _OCTAVE)} & nxt.sounding]
        c[f"{group}:n"] += 1
        c[f"{group}:resolved_below_in_next"] += bool(below)
        c[f"{group}:control_step_above_in_next"] += bool(above)
        c[f"{group}:control_step_below_in_previous"] += bool(before)
        c[f"{group}:control_step_below_an_octave_away_in_next"] += bool(octave)
        by_quality[chord.quality][f"{group}:n"] += 1
        by_quality[chord.quality][f"{group}:resolved"] += bool(below)
        if group != "next_root_differs":
            continue
        for m in sevenths:
            here = _strand_of(s, m)
            notes[f"{here}:n"] += 1
            target = next((x for x in (m - 1, m - 2) if x in nxt.sounding and _pc(x) in nxt.window.chord.pcs),
                          next((x for x in (m - 1, m - 2) if x in nxt.sounding), None))
            if target is None:
                continue
            notes[f"{here}:resolved"] += 1
            notes[f"{here}:resolved_to_{_strand_of(nxt, target)}"] += 1
            notes["resolution_is_chord_tone_of_next"] += _pc(target) in nxt.window.chord.pcs
    return {"windows": _proof_block(c), "seventh_pitches_when_next_root_differs": dict(sorted(notes.items())),
            "by_quality": {q: dict(sorted(v.items())) for q, v in sorted(by_quality.items())}}


def _proof_block(c: Counter) -> dict:
    out: dict = {k: c[k] for k in ("seventh_chord_windows", "seventh_not_sounding", "no_adjacent_next_chord") if k in c}
    for group in ("next_root_differs", "next_root_same"):
        n = c[f"{group}:n"]
        out[group] = {"n": n, "resolved_below_in_next_share": _share(c[f"{group}:resolved_below_in_next"], n),
                      "control_step_above_in_next_share": _share(c[f"{group}:control_step_above_in_next"], n),
                      "control_step_below_in_previous_share": _share(c[f"{group}:control_step_below_in_previous"], n),
                      "control_step_below_an_octave_away_in_next_share": _share(c[f"{group}:control_step_below_an_octave_away_in_next"], n)}
    return out


def stat_leading_tone(strands: list[Strand]) -> dict:
    by_lo = {s.window.lo: s for s in strands}
    by_hi = {s.window.hi: s for s in strands}
    out: dict = {}
    for frame in ("functional", "tkeyarea_key"):
        c = Counter()
        strands_hit = Counter()
        for s in strands:
            chord, nxt = s.window.chord, by_lo.get(s.window.hi)
            lt_pc = _leading_pc(frame, s, nxt)
            if lt_pc is None:
                continue
            c["dominant_windows"] += 1
            tones = sorted(m for m in s.sounding if _pc(m) == lt_pc)
            if not tones:
                c["leading_tone_not_sounding"] += 1
                continue
            if nxt is None:
                c["no_adjacent_next"] += 1
                continue
            prv = by_hi.get(s.window.lo)
            up = [m for m in tones if m + 1 in nxt.sounding]
            c["n"] += 1
            c["resolved_up_in_next"] += bool(up)
            c["control_semitone_down_in_next"] += any(m - 1 in nxt.sounding for m in tones)
            c["control_semitone_up_in_previous"] += prv is not None and any(m + 1 in prv.sounding for m in tones)
            c["control_semitone_up_an_octave_away_in_next"] += any({m + 1 - _OCTAVE, m + 1 + _OCTAVE} & nxt.sounding for m in tones)
            for m in tones:
                strands_hit[f"{_strand_of(s, m)}:n"] += 1
                if m + 1 in nxt.sounding:
                    strands_hit[f"{_strand_of(s, m)}:resolved_to_{_strand_of(nxt, m + 1)}"] += 1
        n = c["n"]
        out[frame] = {"dominant_windows": c["dominant_windows"], "leading_tone_not_sounding": c["leading_tone_not_sounding"],
                      "no_adjacent_next": c["no_adjacent_next"], "n": n,
                      "resolved_up_in_next_share": _share(c["resolved_up_in_next"], n),
                      "control_semitone_down_in_next_share": _share(c["control_semitone_down_in_next"], n),
                      "control_semitone_up_in_previous_share": _share(c["control_semitone_up_in_previous"], n),
                      "control_semitone_up_an_octave_away_in_next_share": _share(c["control_semitone_up_an_octave_away_in_next"], n),
                      "leading_tone_pitches_by_window_position": dict(sorted(strands_hit.items()))}
    return out


def _leading_pc(frame: str, s: Strand, nxt: Strand | None) -> int | None:
    chord = s.window.chord
    if chord is None:
        return None
    if frame == "functional":
        if nxt is None or nxt.window.chord is None:
            return None
        step = (nxt.window.chord.root - chord.root) % _OCTAVE  # lawcheck: L028 root interval fold
        if chord.quality in _DOMINANT_QUALITIES and step == _FIFTH_DOWN:
            return (chord.root + _MAJOR_THIRD) % _OCTAVE  # lawcheck: L028 pitch-class fold
        if chord.quality in _LEADING_QUALITIES and step == _SEMITONE:
            return chord.root
        return None
    tonic = s.window.key[0]
    leading = (tonic - _SEMITONE) % _OCTAVE  # lawcheck: L028 pitch-class fold
    dominant = (tonic + _DOMINANT) % _OCTAVE  # lawcheck: L028 pitch-class fold
    if chord.quality in _DOMINANT_QUALITIES and chord.root == dominant:
        return leading
    if chord.quality in _LEADING_QUALITIES and chord.root == leading:
        return leading
    return None


def stat_parallels(strands: list[Strand]) -> dict:
    kinds = Counter()
    listed: list[str] = []
    pairs = 0
    for a, b in _adjacent(strands):
        ia, ib = a.top - a.bass, b.top - b.bass
        if ia == 0 or ib == 0:
            continue
        pairs += 1
        if _pc(ia) not in PIECE_PERFECT_SEMITONE_CLASSES or _pc(ia) != _pc(ib):
            continue
        name = "octave" if _pc(ia) == 0 else "fifth"
        db, dt = b.bass - a.bass, b.top - a.top
        motion = ("repeated" if db == 0 and dt == 0 else "oblique" if db == 0 or dt == 0
                  else "parallel" if (db > 0) == (dt > 0) else "contrary")
        kinds[f"{motion}_{name}s"] += 1
        if motion == "parallel":
            listed.append(f"{a.window.bar}.{a.window.index}->{b.window.bar}.{b.window.index} "
                          f"{pitch_name(a.bass)}/{pitch_name(a.top)} -> {pitch_name(b.bass)}/{pitch_name(b.top)}")
    keys = tuple(f"{m}_{n}s" for n in ("fifth", "octave") for m in ("parallel", "contrary", "oblique", "repeated"))
    classes = Counter(_pc(s.top - s.bass) for s in strands if s.top != s.bass)
    windows = sum(classes.values())
    expected = {name: round(pairs * (classes[pc] / windows) ** 2, 1) if windows else None
                for name, pc in (("fifth", _DOMINANT), ("octave", 0))}
    observed = {name: sum(kinds[f"{m}_{name}s"] for m in ("parallel", "contrary", "oblique", "repeated"))
                for name in ("fifth", "octave")}
    return {"adjacent_pairs_with_two_pitches": pairs, "counts": {k: kinds[k] for k in keys},
            "same_perfect_class_pairs_observed": observed,
            "same_perfect_class_pairs_expected_if_windows_were_independent": expected, "parallels": listed}


# ----------------------------------------------------------------------------------------------
# 4. Inner notes
# ----------------------------------------------------------------------------------------------

def stat_inner(part: Part, strands: list[Strand], tones: list[Tone], chords: list[Window]) -> dict:
    starts = [w.lo for w in chords]
    by_group: dict[int, list[int]] = defaultdict(list)
    for t in tones:
        by_group[t.group].append(t.midi)
    func = Counter()
    nct_level, nct_type, ct_type = Counter(), Counter(), Counter()
    nct_strand, ct_strand = Counter(), Counter()
    for s in strands:
        for t in s.struck:
            if t.midi in (s.bass, s.top):
                continue
            f = _note_function(chords, starts, t)
            func[f if f is not None else "no_chord"] += 1
            if f is None:
                continue
            kind = _approach_type(t, by_group)
            near = _strand_steps(t, by_group)
            if f == "nct":
                nct_level[_level(part, t)] += 1
                nct_type[kind] += 1
                nct_strand.update(near)
                continue
            ct_type[kind] += 1
            ct_strand.update(near)
    n_ct = sum(func[k] for k in _FUNCTIONS[:-1])
    n_nct = func["nct"]
    types = ("passing", "neighbour", "appoggiatura", "escape", "leap_both", "repeated", "edge")
    return {"inner_notes": sum(func.values()), "function_counts": {k: func[k] for k in _FUNCTIONS + ("no_chord",)},
            "chord_tone_share": _share(n_ct, n_ct + n_nct),
            "nct_metric_level": dict(nct_level.most_common()),
            "nct_line_type": {k: nct_type[k] for k in types}, "nct_line_type_shares": _shares(nct_type, types),
            "chord_tone_line_type_shares_baseline": _shares(ct_type, types),
            "nct_step_neighbour_within_2_groups_share": {k: _share(nct_strand[k], n_nct) for k in ("before", "after", "either")},
            "chord_tone_step_neighbour_within_2_groups_share_baseline": {k: _share(ct_strand[k], n_ct) for k in ("before", "after", "either")}}


def _nearest(midi: int, group: list[int] | None) -> int | None:
    if not group:
        return None
    return min(group, key=lambda m: (abs(m - midi), m))


def _approach_type(t: Tone, by_group: dict[int, list[int]]) -> str:
    before, after = _nearest(t.midi, by_group.get(t.group - 1)), _nearest(t.midi, by_group.get(t.group + 1))
    if before is None or after is None:
        return "edge"
    a, d = t.midi - before, after - t.midi
    if a == 0 or d == 0:
        return "repeated"
    step_in, step_out = abs(a) <= PIECE_STEP_MAX_SEMITONES, abs(d) <= PIECE_STEP_MAX_SEMITONES
    if step_in and step_out:
        return "passing" if (a > 0) == (d > 0) else "neighbour"
    if step_out:
        return "appoggiatura"
    if step_in:
        return "escape"
    return "leap_both"


def _strand_steps(t: Tone, by_group: dict[int, list[int]]) -> list[str]:
    def near(offsets: range) -> bool:
        return any(0 < abs(m - t.midi) <= PIECE_STEP_MAX_SEMITONES for k in offsets for m in by_group.get(t.group + k, []))
    before, after = near(range(-_STRAND_REACH, 0)), near(range(1, _STRAND_REACH + 1))
    return [k for k, v in (("before", before), ("after", after), ("either", before or after)) if v]


# ----------------------------------------------------------------------------------------------
# 5. Where the harmony is stated
# ----------------------------------------------------------------------------------------------

def stat_slots(part: Part, strands: list[Strand], chords: list[Window], level: str) -> dict:
    starts = [w.lo for w in chords]
    per: dict[int, Counter] = defaultdict(Counter)
    off_grid = 0
    for s in strands:
        for t in s.struck:
            if (t.onset - s.window.lo) % part.currency:  # lawcheck: L028 on-grid test of a time against the currency, same unit
                off_grid += 1
            f = _note_function(chords, starts, t)
            row = per[_slot(part, s.window, t)]
            row[f if f is not None else "no_chord"] += 1
            row[_strand_of(s, t.midi)] += 1
    rows = []
    for slot in sorted(per):
        r = per[slot]
        n = sum(r[k] for k in _FUNCTIONS)
        rows.append({"slot": _slot_out(slot), "notes": n, **{k: r[k] for k in _FUNCTIONS},
                     "chord_tone_share": _share(n - r["nct"], n),
                     "bass_share": _share(r["bass"], r["bass"] + r["top"] + r["inner"]),
                     "top_share": _share(r["top"], r["bass"] + r["top"] + r["inner"])})
    firm = [r["slot"] for r in rows if r["notes"] >= _MIN_SLOT_NOTES and (r["chord_tone_share"] or 0) >= _MUST_BE_CHORD_TONE]
    return {"level": level, "currency_whole_notes": str(part.currency), "off_grid_notes": off_grid,
            "chord_tone_slots_at_or_above_0.9": firm, "rows": rows}


def stat_slots_no_adjacency(part: Part, strands: list[Strand], chords: list[Window], level: str) -> dict:
    """`stat_slots` over ONLY the windows the generator's no-adjacency law can write (#0491).

    S4e's chord-statement band was read off EVERY figure window, but the weave's deal gave a window one
    pitch per slot and forbade a slot the pitch the slot before it sounded, so a window holding such a
    repeat inside it was one that generator could never write (the weave was deleted,
    `docs/Tier3_Design/cello_prelude_passage.md` S5.5). A band read off a
    population that ignores a constraint the generator obeys measures a different generator
    (operator ruling 2026-09-22), so this is the same histogram over the population the law leaves.

    `figure_slots` beside it is UNTOUCHED and stays the whole-population read: the surface miner promoted
    S22.5's family scalars off it (both left with the weave), and those are not what the ruling
    re-derives. The window BOUNDARY is untouched here too, exactly as it is in the deal -- the
    family's runs of two are seam events (11 of 13 straddle a beat or a bar line) and a figure window
    IS that seam."""
    read = [(s, _no_adjacent_repeat(s)) for s in strands]
    kept = [s for s, clean in read if clean]
    starts = [w.lo for w in chords]
    lost: Counter = Counter()
    for s, clean in read:
        if clean:
            continue
        for t in s.struck:
            f = _note_function(chords, starts, t)
            lost[f if f is not None else "no_chord"] += 1
    return stat_slots(part, kept, chords, level) | {
        "windows": len(strands), "windows_kept": len(kept), "windows_dropped": len(strands) - len(kept),
        "dropped_notes": sum(lost.values()),
        "dropped_note_functions": {k: lost[k] for k in _FUNCTIONS + ("no_chord",)}}


def _no_adjacent_repeat(s: Strand) -> bool:
    """No onset of the window sounds a pitch the onset before it sounded (the deal's own law).

    ONSET GROUPS, never slot indices: a slot carrying no onset is a pitch still ringing and the law
    binds the STRIKE, which is what the generator's slots are. A double stop is one group, so the
    test is that two adjacent groups share no pitch."""
    groups = [frozenset(t.midi for t in g) for _at, g in groupby(s.struck, key=lambda t: t.group)]
    return all(not (a & b) for a, b in zip(groups, groups[1:]))


def stat_first_statement(part: Part, strands: list[Strand]) -> dict:
    first_slot: dict[str, Counter] = {k: Counter() for k in _FUNCTIONS[:-1]}
    complete = n = 0
    figure = part.figure_len if part.figure_len is not None else part.bar_len
    for s in strands:
        chord = s.window.chord
        if chord is None:
            continue
        n += 1
        seen: dict[str, Fraction] = {}
        for t in s.struck:
            f = _function(chord, t.midi)
            if f in first_slot and f not in seen:
                seen[f] = _slot(part, s.window, t)
        for f, counter in first_slot.items():
            if f == "seventh" and chord.quality not in SEVENTH_QUALITIES:
                continue
            counter[seen.get(f, "absent")] += 1
        limit = figure / part.currency  # lawcheck: L028 time over time, the figure window in currency units
        complete += all(f in seen and seen[f] < limit for f in ("root", "third", "fifth"))
    out = {}
    for f, counter in first_slot.items():
        total = sum(counter.values())
        slots = sorted(k for k, v in counter.items() for _i in range(v) if k != "absent")
        out[f] = {"windows": total, "absent_share": _share(counter["absent"], total),
                  "slot_0_share": _share(counter[0], total),
                  "median_slot": _slot_out(slots[len(slots) // 2]) if slots else None,
                  "top_slots": {str(_slot_out(k)): v for k, v in counter.most_common(_TOP_ROWS)}}
    return {"chord_windows": n, "triad_complete_within_first_figure_window_share": _share(complete, n), "first_struck": out}


# ----------------------------------------------------------------------------------------------
# 6. Validation and claims
# ----------------------------------------------------------------------------------------------

def validate_passages(levels: dict[str, dict[str, list[Strand]]], parts: dict[str, Part]) -> dict:
    rows, agree = [], 0
    for label, level, bar, index, bass, bass_slot, top, top_slot in _PASSAGES:
        s = next((x for x in levels[label][level] if x.window.bar == bar and x.window.index == index), None)
        part = parts[label]
        got = None if s is None else (pitch_name(s.bass), _slot_or_held(part, s, s.bass), pitch_name(s.top),
                                      _slot_or_held(part, s, s.top))
        ok = got == (bass, bass_slot, top, top_slot)
        agree += ok
        rows.append({"part": label, "level": level, "window": f"{bar}.{index}",
                     "expected": [bass, bass_slot, top, top_slot], "measured": list(got) if got else None, "agree": ok})
    return {"passages": len(rows), "agree": agree, "rows": rows}


def _slot_or_held(part: Part, s: Strand, midi: int) -> int | str | None:
    """The first strike's slot (as written to YAML), or None for a held-in pitch."""
    first = s.first(midi)
    return None if first is None else _slot_out(_slot(part, s.window, first))


def validate_functions(levels: dict[str, dict[str, list[Strand]]]) -> dict:
    rows, agree = [], 0
    for label, bar, expected in _BASS_FUNCTIONS:
        s = next(x for x in levels[label]["chord"] if x.window.bar == bar)
        got = _function(s.window.chord, s.bass)
        agree += got == expected
        rows.append({"part": label, "bar": bar, "chord": s.window.chord.name if s.window.chord else None,
                     "bass": pitch_name(s.bass), "expected": expected, "measured": got})
    return {"bars": len(rows), "agree": agree, "rows": rows}


def validate_voice_leading(levels: dict[str, dict[str, list[Strand]]]) -> dict:
    rows = []
    for label, bar, seventh, resolution, leading, tonic in _VOICE_LEADING:
        chord_level = levels[label]["chord"]
        s = next(x for x in chord_level if x.window.bar == bar)
        nxt = next((x for x in chord_level if x.window.lo == s.window.hi), None)
        names = {pitch_name(m) for m in s.sounding}
        next_names = {pitch_name(m) for m in nxt.sounding} if nxt else set()
        rows.append({"part": label, "bar": bar, "chord": s.window.chord.name if s.window.chord else None,
                     "next_chord": nxt.window.chord.name if nxt and nxt.window.chord else None,
                     "seventh_sounds": seventh in names, "resolution_in_next": resolution in next_names,
                     "leading_tone_sounds": leading in names, "its_resolution_in_next": tonic in next_names})
    return {"rows": rows}


def claims(levels: dict[str, dict[str, list[Strand]]], pedals: dict[str, dict], parts: dict[str, Part]) -> list[dict]:
    out: list[dict] = []
    fig = levels["BWV 1007"]["figure"]
    opening = [s for s in fig if s.window.bar <= 4]
    g2 = sum(1 for s in opening if pitch_name(s.bass) == "G2" and _slot_or_held(parts["BWV 1007"], s, s.bass) == 0)
    cell = " ".join(pitch_name(t.midi) for t in opening[0].struck)
    runs = [r for r in pedals["BWV 1007"]["bass"]["runs"] if r["pitch"] == "G2" and r["bars"][0] == 1]
    out.append({"claim": "BWV 1007 bars 1-4 over a G2 tonic pedal, one 8-note cell per half bar, G2 its first note",
                "measured": {"half_bars_with_bass_G2_at_slot_0": f"{g2}/{len(opening)}", "bar_1_first_half_bar": cell,
                             "chord_level_bass_run": runs[0] if runs else None},
                "verdict": "confirmed" if g2 == len(opening) == 8 and runs and runs[0]["bars"][1] >= 4 else "refuted"})
    out.append(_bariolage_claim(levels, parts))
    out.append(_climb_claim(levels))
    out.append(_tonic_close_claim(pedals, parts))
    out.append(_dominant_pedal_claim(pedals))
    return out


def _bariolage_claim(levels: dict[str, dict[str, list[Strand]]], parts: dict[str, Part]) -> dict:
    fig = [s for s in levels["BWV 1007"]["figure"] if 31 <= s.window.bar <= 36]
    position = Counter()
    hits = total = 0
    groups: list[int] = []
    for s in fig:
        a3 = [t for t in s.struck if pitch_name(t.midi) == "A3"]
        hits += len(a3)
        total += len({t.group for t in s.struck})
        groups += [t.group for t in a3]
        position[_strand_of(s, a3[0].midi) if a3 else "absent"] += 1
    periods = Counter(b - a for a, b in zip(groups, groups[1:]))
    alternating = bool(periods) and periods.most_common(1)[0][0] == 2 and position["absent"] == 0
    return {"claim": "BWV 1007 open-A pedal bariolage bars 31-36",
            "measured": {"a3_share_of_onsets": _share(hits, total), "strike_periods_onsets": dict(sorted(periods.items())),
                         "a3_position_in_half_bar_windows": dict(sorted(position.items()))},
            "verdict": (f"confirmed as an alternating A3 (modal period 2) in every half bar; it is the half bar's top in "
                        f"{position['top']}, inner in {position['inner']}, lowest in {position['bass']} of {len(fig)}")
            if alternating else "refuted"}


def _climb_claim(levels: dict[str, dict[str, list[Strand]]]) -> dict:
    fig = [s for s in levels["BWV 1007"]["figure"] if 37 <= s.window.bar <= 38]
    basses = [pitch_name(s.bass) for s in fig]
    tops = [pitch_name(s.top) for s in fig]
    line = [t.midi for s in fig for t in s.struck if pitch_name(t.midi) != "D3"]
    best = (0, 0)
    start = 0
    for i in range(1, len(line) + 1):
        if i == len(line) or line[i] - line[i - 1] != _SEMITONE:
            best = max(best, (i - start, start))
            start = i
    length, at = best
    climb = f"{pitch_name(line[at])}-{pitch_name(line[at + length - 1])} ({length} notes)" if length else None
    return {"claim": "BWV 1007 D pedal with a chromatic climb G3-F#4 at bars 37-38",
            "measured": {"half_bar_basses": basses, "half_bar_tops": tops,
                         "longest_semitone_ascent_in_the_notes_other_than_D3": climb},
            "verdict": (f"D3 pedal confirmed (lowest in all {len(fig)} half bars); the climb is {climb}, "
                        f"so it starts below G3") if set(basses) == {"D3"} else "D3 pedal refuted"}


def _tonic_close_claim(pedals: dict[str, dict], parts: dict[str, Part]) -> dict:
    found = {}
    for label in ("BWV 1007", "BWV 1008", "BWV 1009", "BWV 1010", "BWV 1011 fugue", "BWV 1012"):
        rows = [r for r in pedals[label]["bass"]["runs"]
                if _is_pedal(r) and r["semitones_above_home_tonic"] == 0 and r["at"] >= _CLAIM_TONIC_FROM]
        found[label] = [f"{r['pitch']} bars {r['bars'][0]}-{r['bars'][1]} at {r['at']} {r['type']}, "
                        f"{r['length_bars']} bars under {r['distinct_roots_above']} roots" for r in rows]
    closes = sum(1 for v in found.values() if v)
    return {"claim": "a tonic close from ~0.9 in five of six; BWV 1010 closes on a tonic pedal",
            "measured": found,
            "verdict": f"{closes} of {len(found)} have a tonic bass PEDAL starting at >= {_CLAIM_TONIC_FROM}, a PEDAL as "
                       f"the pedal table defines it (a bass run of >= {_PEDAL_MIN_BARS} bars under >= "
                       f"{_PEDAL_MIN_ROOTS} distinct roots; a one-root run is a held chord, not counted); BWV 1010: "
                       f"{'yes' if found['BWV 1010'] else 'no'}"}


def _dominant_pedal_claim(pedals: dict[str, dict]) -> dict:
    found, inside, near = {}, [], []
    for label in ("BWV 1007", "BWV 1008", "BWV 1009", "BWV 1010", "BWV 1011 intro", "BWV 1011 fugue", "BWV 1012"):
        rows = [r for r in pedals[label]["bass"]["runs"] if r["semitones_above_home_tonic"] == _DOMINANT
                and r["length_bars"] >= 2]
        found[label] = [f"{r['pitch']} bars {r['bars'][0]}-{r['bars'][1]} at {r['at']} {r['type']}" for r in rows]
        if any(_CLAIM_DOMINANT_FROM <= r["at"] <= _CLAIM_DOMINANT_TO for r in rows):
            inside.append(label)
        elif any(_CLAIM_DOMINANT_FROM - _CLAIM_MARGIN <= r["at"] <= _CLAIM_DOMINANT_TO + _CLAIM_MARGIN for r in rows):
            near.append(label)
    return {"claim": "a dominant pedal starting between 0.51 and 0.74 of the length",
            "measured": found,
            "verdict": f"{len(inside)} of 7 parts have a home-dominant bass run of >= 2 bars starting in 0.51-0.74 "
                       f"({', '.join(inside)}); within {_CLAIM_MARGIN} of the range: {', '.join(near) or 'none'} "
                       f"(at = (bar - 1) / bars)"}


# ----------------------------------------------------------------------------------------------
# Driver
# ----------------------------------------------------------------------------------------------

def measure_part(part: Part, block: dict, tones: list[Tone]) -> tuple[dict, dict[str, list[Strand]]]:
    in_part = [t for t in tones if part.bar_lo <= t.bar <= part.bar_hi]
    chords = _chord_windows(part, block)
    chord_strands = _strands(chords, in_part)
    fig_windows = _figure_windows(part, chords)
    fig_strands = _strands(fig_windows, in_part) if fig_windows else []
    levels = {"chord": chord_strands, "figure": fig_strands}
    out: dict = {"movement": part.movement, "metre": part.metre, "bars": [part.bar_lo, part.bar_hi],
                 "home_key": f"{PITCH_CLASS_NAMES[part.home[0]]} {part.home[1]}", "family": part.label not in _OUT_OF_FAMILY,
                 "currency_whole_notes": str(part.currency),
                 "figure_window_whole_notes": str(part.figure_len) if part.figure_len else None,
                 "chord_windows": len(chord_strands), "figure_windows": len(fig_strands)}
    for name, strands in (("chord_level", chord_strands), ("figure_level", fig_strands)):
        if not strands:
            out[name] = None
            continue
        out[name] = {
            "bass": stat_strand(part, strands, chords, "bass") | {"motion": stat_motion(strands, "bass"),
                                                                  "motion_between_window_opening_basses": stat_motion(strands, "bass", heads_only=True),
                                                                  "at_chord_changes": stat_bass_at_changes(strands)},
            "top": stat_strand(part, strands, chords, "top") | {"motion": stat_motion(strands, "top"),
                                                                "contour": stat_contour(strands, "top"),
                                                                "at_chord_changes": stat_top_at_changes(strands)},
            "bass_top_interval": stat_interval(strands),
            "parallels": stat_parallels(strands),
        }
    out["chord_level"]["bass"]["root_share_without_bass_tie_breaks"] = stat_bass_root_without_ties(chord_strands)
    out["chord_level"]["bass"]["agreement_with_m2_bass_column"] = stat_m2_bass_agreement(chord_strands)
    out["restated_in_figure_windows"] = stat_restated(fig_strands, chord_strands) if fig_strands else None
    if fig_strands:
        out["figure_level"]["carrying"] = stat_carrying(part, fig_strands, chord_strands)
    out["figure_level_no_adjacency"] = (stat_figure_no_adjacency(part, fig_strands, chords, chord_strands)
                                        if fig_strands else None)
    out["pedals"] = {"bass": stat_pedals(part, chord_strands, "bass"), "top": stat_pedals(part, chord_strands, "top")}
    out["proofs"] = {"sevenths": stat_sevenths(chord_strands), "leading_tone": stat_leading_tone(chord_strands)}
    out["inner"] = stat_inner(part, chord_strands, in_part, chords)
    fig_level = fig_strands if fig_strands else chord_strands
    fig_label = "figure window" if fig_strands else "chord window (the bar)"
    out["harmony_stated"] = {
        "figure_slots": stat_slots(part, fig_level, chords, fig_label),
        "figure_slots_no_adjacency": stat_slots_no_adjacency(part, fig_level, chords, fig_label),
        "bar_slots": stat_slots(part, _bar_strands(part, chords, in_part), chords, "bar"),
        "first_struck_in_chord_window": stat_first_statement(part, chord_strands)}
    out["chord_window_series"] = stat_series(part, chord_strands)
    return out, levels


def _bar_strands(part: Part, chords: list[Window], tones: list[Tone]) -> list[Strand]:
    bars = [Window(lo=part.bar_start(b), hi=part.bar_start(b + 1), bar=b, index=1, chord=None, key=chords[0].key,
                   flags="", m2_bass=None) for b in range(part.bar_lo, part.bar_hi + 1)]
    return _strands(bars, tones)


def stat_series(part: Part, strands: list[Strand]) -> dict:
    """One row per chord window: window statistics only (lowest / highest pitch), never a per-note label."""
    rows = []
    for s in strands:
        c = s.window.chord
        rows.append([f"{s.window.bar}.{s.window.index}", c.name if c else None,
                     pitch_name(s.bass), _slot_or_held(part, s, s.bass), _function(c, s.bass), s.strikes(s.bass),
                     pitch_name(s.top), _slot_or_held(part, s, s.top), _function(c, s.top), len({t.group for t in s.struck})])
    return {"columns": ["window", "chord_m2", "bass", "bass_first_slot", "bass_function", "bass_strikes",
                        "top", "top_first_slot", "top_function", "onsets"], "rows": rows}


def _summary(parts: dict[str, dict]) -> dict:
    rows = {}
    for label, p in parts.items():
        c, f = p["chord_level"], p["figure_level"]
        sev = p["proofs"]["sevenths"]["windows"]["next_root_differs"]
        lt = p["proofs"]["leading_tone"]["functional"]
        restated = p["restated_in_figure_windows"]
        rows[label] = {
            "family": p["family"], "chord_windows": p["chord_windows"], "figure_windows": p["figure_windows"],
            "bass_first_strike_position": c["bass"]["first_strike_onset_position_shares"],
            "bass_first_strike_position_figure_level": f["bass"]["first_strike_onset_position_shares"] if f else None,
            "bass_function": c["bass"]["function_shares_of_chord_windows"],
            "bass_function_when_it_opens_the_window": c["bass"]["function_shares_by_onset_position"].get("first_onset"),
            "bass_root_without_tie_breaks": c["bass"]["root_share_without_bass_tie_breaks"]["bass_root_share"],
            "bass_strikes_per_bar": c["bass"]["strikes_per_bar_mean"],
            "bass_motion": c["bass"]["motion"]["same_step_leap"],
            "bass_motion_between_opening_basses": c["bass"]["motion_between_window_opening_basses"]["same_step_leap"]
            | {"n": c["bass"]["motion_between_window_opening_basses"]["moves"]},
            "bass_restated_in_each_figure_window": restated["same_bass_pitch_share"] if restated else None,
            "top_first_strike_position": c["top"]["first_strike_onset_position_shares"],
            "top_function": c["top"]["function_shares_of_chord_windows"],
            "top_motion": c["top"]["motion"]["same_step_leap"],
            "top_at_root_changes": c["top"]["at_chord_changes"]["shares"],
            "seventh_resolution": {"n": sev["n"], "step_below_in_next": sev["resolved_below_in_next_share"],
                                   "control_step_below_octave_away_in_next": sev["control_step_below_an_octave_away_in_next_share"],
                                   "control_step_above_in_next": sev["control_step_above_in_next_share"],
                                   "control_step_below_in_previous": sev["control_step_below_in_previous_share"]},
            "leading_tone_resolution": {"n": lt["n"], "semitone_up_in_next": lt["resolved_up_in_next_share"],
                                        "control_semitone_up_octave_away_in_next": lt["control_semitone_up_an_octave_away_in_next_share"],
                                        "control_semitone_down_in_next": lt["control_semitone_down_in_next_share"],
                                        "control_semitone_up_in_previous": lt["control_semitone_up_in_previous_share"]},
            "parallel_fifths_octaves_chord_level": [c["parallels"]["counts"]["parallel_fifths"], c["parallels"]["counts"]["parallel_octaves"]],
            "parallel_fifths_octaves_figure_level": [f["parallels"]["counts"]["parallel_fifths"], f["parallels"]["counts"]["parallel_octaves"]] if f else None,
            "inner_chord_tone_share": p["inner"]["chord_tone_share"],
            "inner_nct_line_types": p["inner"]["nct_line_type_shares"],
            "inner_chord_tone_line_types_baseline": p["inner"]["chord_tone_line_type_shares_baseline"],
            "bass_pedals_2_plus_bars_under_moving_roots": {"n": p["pedals"]["bass"]["pedals_2_plus_bars_under_2_plus_roots"],
                                                           "types": p["pedals"]["bass"]["pedal_types"],
                                                           "strike_rates": p["pedals"]["bass"]["pedal_strike_rates"],
                                                           "degrees": p["pedals"]["bass"]["pedal_degrees_above_home_tonic"],
                                                           "bar_share": p["pedals"]["bass"]["pedal_bar_share"]},
            "top_pedals_2_plus_bars_under_moving_roots": {"n": p["pedals"]["top"]["pedals_2_plus_bars_under_2_plus_roots"],
                                                          "types": p["pedals"]["top"]["pedal_types"]},
            "triad_complete_in_first_figure_window": p["harmony_stated"]["first_struck_in_chord_window"]["triad_complete_within_first_figure_window_share"],
            "chord_tone_figure_slots": p["harmony_stated"]["figure_slots"]["chord_tone_slots_at_or_above_0.9"],
        }
    return rows


# (summary key, path into the summary row) for the family min-max table.
_RANGE_KEYS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("bass_opens_the_chord_window", ("bass_first_strike_position", "first_onset")),
    ("bass_is_the_last_onset", ("bass_first_strike_position", "last_onset")),
    ("bass_root", ("bass_function", "root")), ("bass_third", ("bass_function", "third")),
    ("bass_fifth", ("bass_function", "fifth")), ("bass_seventh", ("bass_function", "seventh")),
    ("bass_nct", ("bass_function", "nct")),
    ("bass_root_when_it_opens_the_window", ("bass_function_when_it_opens_the_window", "root")),
    ("bass_nct_when_it_opens_the_window", ("bass_function_when_it_opens_the_window", "nct")),
    ("bass_strikes_per_bar", ("bass_strikes_per_bar",)),
    ("bass_restated_in_each_figure_window", ("bass_restated_in_each_figure_window",)),
    ("opening_bass_motion_step", ("bass_motion_between_opening_basses", "step")),
    ("opening_bass_motion_same", ("bass_motion_between_opening_basses", "same")),
    ("top_step_at_root_change", ("top_at_root_changes", "step")),
    ("top_holds_common_tone_at_root_change", ("top_at_root_changes", "holds_common_tone")),
    ("seventh_step_below_in_next", ("seventh_resolution", "step_below_in_next")),
    ("seventh_control_octave_away", ("seventh_resolution", "control_step_below_octave_away_in_next")),
    ("leading_tone_up_in_next", ("leading_tone_resolution", "semitone_up_in_next")),
    ("leading_tone_control_octave_away", ("leading_tone_resolution", "control_semitone_up_octave_away_in_next")),
    ("inner_chord_tone_share", ("inner_chord_tone_share",)),
    ("inner_nct_passing", ("inner_nct_line_types", "passing")),
    ("inner_nct_neighbour", ("inner_nct_line_types", "neighbour")),
    ("triad_complete_in_first_figure_window", ("triad_complete_in_first_figure_window",)),
)


def _negative_results(summary: dict[str, dict], parts: dict[str, dict]) -> dict:
    """What the measurement did NOT find, per part, so an absence is data rather than silence."""
    out: dict = {}
    out["held_pedal_runs_bass_or_top"] = {
        k: v["pedals"]["bass"]["types"]["held"] + v["pedals"]["top"]["types"]["held"] for k, v in parts.items()}
    out["chord_windows_whose_bass_only_sounds_from_an_earlier_onset"] = {
        k: v["chord_level"]["bass"]["first_strike_onset_position"]["held_in"] for k, v in parts.items()}
    out["bass_first_strikes_whose_gate_outlasts_the_next_onset"] = {
        k: v["chord_level"]["bass"]["first_strike_gate_past_next_onset"] for k, v in parts.items()}
    weak_lt, weak_7 = [], []
    for k, row in summary.items():
        lt, sev = row["leading_tone_resolution"], row["seventh_resolution"]
        if lt["n"] and lt["control_semitone_up_octave_away_in_next"] >= _NOT_DISCRIMINATING * lt["semitone_up_in_next"]:
            weak_lt.append(f"{k}: {lt['semitone_up_in_next']} vs octave control "
                           f"{lt['control_semitone_up_octave_away_in_next']} (n {lt['n']})")
        if sev["n"] and sev["control_step_below_octave_away_in_next"] >= _NOT_DISCRIMINATING * sev["step_below_in_next"]:
            weak_7.append(f"{k}: {sev['step_below_in_next']} vs octave control "
                          f"{sev['control_step_below_octave_away_in_next']} (n {sev['n']})")
    out["leading_tone_test_not_register_specific"] = weak_lt
    out["seventh_test_not_register_specific"] = weak_7
    out["parts_without_a_figure_slot_that_is_a_chord_tone_at_0.9"] = [
        k for k, row in summary.items() if not row["chord_tone_figure_slots"]]
    out["parallels_against_chance_chord_level"] = {
        k: {"parallel_fifths_octaves": v["chord_level"]["parallels"]["counts"]["parallel_fifths"]
            + v["chord_level"]["parallels"]["counts"]["parallel_octaves"],
            "same_class_pairs_observed": v["chord_level"]["parallels"]["same_perfect_class_pairs_observed"],
            "expected_if_independent": v["chord_level"]["parallels"]["same_perfect_class_pairs_expected_if_windows_were_independent"]}
        for k, v in parts.items()}
    return out


def _family_ranges(summary: dict[str, dict]) -> dict:
    out: dict = {"parts": [k for k, v in summary.items() if v["family"]]}
    for name, path in _RANGE_KEYS:
        values: dict[str, float] = {}
        for label, row in summary.items():
            node = row
            for key in path:
                node = node.get(key) if isinstance(node, dict) else None
            if row["family"] and node is not None:
                values[label] = node
        out[name] = {"min": min(values.values()), "max": max(values.values()), "per_part": values} if values else None
    return out


_HEADER: str = """\
# IMPLIED STRANDS inside the single line of Bach's solo-cello preludes (BWV 1007-1012, movement 1): M3.
# Measured by tools/research/mine_cello_prelude_strands.py from corpus/canonical.db (never the .note files), on the
# chord windows of data/mined/cello_preludes/implied_harmony.yaml (M2). Method: the tool docstring.
# NO VOICE SEPARATION: every figure is a statistic PER WINDOW (lowest sounding pitch = bass, highest = top,
# the rest = inner); no note carries a voice label here.
# Bars 1-based. A window is written bar.n (n = its 1-based number inside the bar). `at` = (bar - first bar)
# / bars. Slots count the part's currency (modal inter-onset interval) from the window start; `held_in` =
# the pitch only sounds on from an earlier onset (MIDI gate). Degrees are SEMITONES above a tonic
# (0 tonic, 2 supertonic, 4/3 mediant, 5 subdominant, 7 dominant, 9/8 submediant, 11 leading tone, 10 subtonic).
# Proof controls: the same step an OCTAVE away in the next window (isolates register), the wrong-direction
# step in the next window, the right-direction step in the PREVIOUS window. `family_ranges` = min-max over
# the six family parts with every per-part value beside it; `negative_results` lists what was NOT found.
# `harmony_stated.figure_slots_no_adjacency` is the same per-slot table over only the windows in which no
# onset repeats the pitch of the onset before it (#0491); `figure_slots` is the whole-population read.
# `figure_level_no_adjacency` is the per-window strand statistics over that same population, with
# `carrying` -- how often a figure window strikes its chord window's bass, and first on slot 0 given it does.
# BWV 1011 is two parts (intro 4/4 bars 1-26; fugue 3/8 bars 27-223, family: false); BWV 1006/1 (solo
# violin) is a comparator (family: false). n = 6 preludes: per-prelude values first, never pooled alone.
# Regenerate: .venv\\Scripts\\python.exe tools\\research\\mine_cello_prelude_strands.py --db <main>\\corpus\\canonical.db
"""


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", type=Path, required=True)
    args = ap.parse_args(argv)
    assert args.db.is_file(), f"corpus DB not found: {args.db} (it lives in the main checkout's corpus/)"
    conn = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
    require_current_interpret(conn, str(args.db))
    cello_ids, comparator_ids = _select(conn, _CELLO), _select(conn, _COMPARATOR)
    harmony = _harmony_doc(conn, args.db, cello_ids | comparator_ids)
    parts_out: dict[str, dict] = {}
    comparator_out: dict[str, dict] = {}
    levels: dict[str, dict[str, list[Strand]]] = {}
    part_of: dict[str, Part] = {}
    reading: dict[str, dict[str, int]] = {}
    for ids, blocks, sink in ((cello_ids, harmony["parts"], parts_out), (comparator_ids, harmony["comparator"], comparator_out)):
        for number, movement in ids.items():
            tones, grid, counts = _tones(conn, movement)
            reading[f"BWV {number}"] = counts
            for part, block in _parts(conn, number, movement, blocks, tones, grid):
                sink[part.label], levels[part.label] = measure_part(part, block, tones)
                part_of[part.label] = part
    pedals = {k: v["pedals"] for k, v in (parts_out | comparator_out).items()}
    doc = {
        "meta": {"slice": {"catalog": _CATALOG, "numbers": list(_CELLO), "ordinal": _ORDINAL, "preferred": 1,
                           "query": _SELECT_SQL},
                 "movements": {f"BWV {k}": v for k, v in cello_ids.items()},
                 "comparator": {f"BWV {k}": v for k, v in comparator_ids.items()},
                 "corpus": to_json(stamp_of(conn, str(args.db))), "interpret_version": INTERPRET_VERSION,
                 "harmony_input": "data/mined/cello_preludes/implied_harmony.yaml (stamp and ids asserted equal)",
                 "reading": reading,
                 "parameters": {"hold_tolerance_whole_notes": str(_HOLD_TOLERANCE), "trill_max_ioi": str(_TRILL_MAX_IOI),
                                "trill_min_notes": _TRILL_MIN_NOTES, "strand_reach_groups": _STRAND_REACH,
                                "chord_tone_slot_floor": _MUST_BE_CHORD_TONE, "min_slot_notes": _MIN_SLOT_NOTES}},
        "validation": {"passages": validate_passages(levels, part_of), "bass_functions": validate_functions(levels),
                       "voice_leading_pairs": validate_voice_leading(levels)},
        "claims": claims(levels, pedals, part_of),
        "family_ranges": _family_ranges(_summary(parts_out)),
        "negative_results": _negative_results(_summary(parts_out | comparator_out), parts_out | comparator_out),
        "summary": _summary(parts_out),
        "comparator_summary": _summary(comparator_out),
        "parts": parts_out,
        "comparator": comparator_out,
    }
    conn.close()
    _OUT_DIR.mkdir(parents=True, exist_ok=True)
    (_OUT_DIR / _OUT_YAML).write_text(
        _HEADER + yaml.safe_dump(doc, sort_keys=False, default_flow_style=None, width=140, allow_unicode=False),
        encoding="utf-8")
    v = doc["validation"]
    print(f"passages {v['passages']['agree']}/{v['passages']['passages']}, bass functions "
          f"{v['bass_functions']['agree']}/{v['bass_functions']['bars']}")
    for label, row in (doc["summary"] | doc["comparator_summary"]).items():
        print(label, row["bass_first_strike_position"], row["bass_function"], row["seventh_resolution"],
              row["leading_tone_resolution"], row["parallel_fifths_octaves_chord_level"])
    print(f"wrote {_OUT_DIR / _OUT_YAML}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
