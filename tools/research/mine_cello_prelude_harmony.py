# lawcheck: M008 measurement tool, one function per statistic
"""Measure the IMPLIED HARMONY of Bach's solo-cello preludes and their harmonic clock (M2).

    .venv\\Scripts\\python.exe tools\\research\\mine_cello_prelude_harmony.py --db <main>\\corpus\\canonical.db

Population: the preferred movement 1 of BWV 1007-1012 (catalogue query, never a hard-coded id),
measured PER METRE SEGMENT, so BWV 1011 splits into its 4/4 introduction and its 3/8 fugue. BWV 1006/1
(solo violin) is a comparator, BWV 846/1 a reader check (a keyboard prelude every edition reads one
chord per bar). Writes `data/mined/cello_preludes/implied_harmony.yaml` and the slice's
`provenance.json`. Exit code 0 always: a measurement, not a gate.

**Why not tHarmony.** The corpus identifier withholds a beat window unless its duration profile names
one root clearly; a single line states a chord across a beat or a bar, never inside one instant, so
tHarmony names 9 spans in 104 bars of BWV 1012. It is kept as a cross-check only.

**The reader (one line, all actuators merged; co-onset notes are multi-stops).**
  * A NOTE'S WEIGHT is its clipped duration times the metric weight of its onset: bar 1.0, half bar
    0.75 (bars of an even number of beats), beat 0.5, sub-beat 0.35, the next level 0.25, finer 0.2.
    The beat is the quarter (4/4, 3/4), the dotted quarter (12/8), the eighth (3/8).
  * A CHORD is a template from `theory.chord_spelling`: major, minor, diminished triads, dominant, minor,
    half-diminished, diminished and major sevenths (the augmented triad is excluded).
    A span is EXPLAINED by a chord when (1) its first onset group holding a non-pedal note holds a
    chord tone (or only steps from a consonant pedal), (2) every non-chord tone is LEGAL, (3) at least
    two chord pitch classes sound, (4) the weighted chord-tone share (precision) reaches the floor.
  * A non-chord tone is LEGAL when a note within two onset groups either side (the implied second
    voice of a figure is one group away) lies a semitone or tone from it and is a chord tone inside
    the span or any note outside it, AND that neighbour is metrically at least as strong or comes
    after it (an accented dissonance must resolve forward by step; every level below the beat counts
    as one off-beat level here); or when it opens a two-note passing run in one direction that
    reaches such a note.
  * A PEDAL is a pitch that is, in each of two or more consecutive bars, the BASS ANCHOR (the lowest
    note of the bar's first onset group, with nothing more than a step below it) -- a bass pedal -- or
    at least a third of the onsets -- a reiterated pedal, reported but not exempted. A bass pedal's notes
    are exempt from legality; when not a chord tone they sit outside the precision; its pitch class
    counts as sounding for recall.
  * The BASS is the span's lowest note, or its bass pedal when one sounds (a lower neighbour below a
    pedal is not the bass).
  * PARSIMONY: a chord that only adds tones to a smaller chord which also explains the span is dropped
    when the added tones carry under 15% of the weighted mass and every such note steps to or from an
    adjacent note (F#h7 = A minor + a passing F#). A dominant seventh whose added tone is its root is
    never dropped for the leading-tone triad (a sounding root makes V7).
  * The best chord maximises precision x recall (recall = template pitch classes sounding). Rivals
    within the ambiguity margin are FLAGGED and settled by a stated chain: the bass is a chord tone,
    then is the root, then the chord is diatonic to the tKeyArea key, then score, then template order.
  * PER BAR every segmentation into contiguous beats is tried; the reading is the one with the FEWEST
    chords (the coarsest explanation), then the metrically strongest change points, then the higher
    duration-weighted score. A beat nothing explains is UNEXPLAINED (no chord) and its bar is left
    out of the clock. Equal rival segmentations are flagged.
  * A diminished seventh takes as root the leading tone of the chord it resolves to (a diminished
    triad keeps its template root).
  * Chords per bar are RUNS OF EQUAL ROOTS inside the bar (the keyboard clock's definition).

Local key = tKeyArea (the corpus layer, a 5-bar smoothed profile detector); the reader's own key
evidence is the resolution of dominant-type chords (applied dominants, to which degree they point).

Validation lives in the tool: five hand-read bar sets (two calibration, three hold-out) written from the
notes before the runs they score, with the order of rule revisions recorded beside each set.
"""
from __future__ import annotations

import argparse
import bisect
import itertools
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction
from pathlib import Path

import yaml

from analysis.io.canonical_grid import movement_grid
from analysis.io.canonical_reader import load_movement
from analysis.io.corpus_provenance import require_current_interpret, stamp_of, to_json
from analysis.io.corpus_reader import pitch_name
from common.constants import PITCH_CLASS_NAMES
from corpus.tools.canonical.canonical_interpret import INTERPRET_VERSION
from corpus.tools.canonical.decorate_key import home_key
from corpus.tools.canonical.decorate_music import name_to_pc
from corpus.tools.canonical.quantise_rebar import MetreSegment, bar_and_beat
from theory.chord_spelling import QUALITY_TEMPLATES

_REPO: Path = Path(__file__).resolve().parents[2]
_OUT_DIR: Path = _REPO / "data" / "mined" / "cello_preludes"
_OUT_YAML: str = "implied_harmony.yaml"
_OUT_PROVENANCE: str = "provenance.json"
_KEYBOARD_CLOCK: Path = _REPO / "data" / "mined" / "_corpus" / "half_bar_clock.yaml"

_CATALOG: str = "BWV"
_ORDINAL: int = 1
_CELLO: tuple[str, ...] = ("1007", "1008", "1009", "1010", "1011", "1012")
_COMPARATOR: tuple[str, ...] = ("1006",)
_READER_CHECK: tuple[str, ...] = ("846",)
# BWV 1011 is one movement with a metre change at bar 27; its two segments are named for the reader.
_SEGMENT_NAMES: dict[str, tuple[str, ...]] = {"1011": ("intro", "fugue")}
_SELECT_SQL: str = (
    "SELECT m.ID, w.catalog_number FROM tMovement m JOIN tFile f ON f.ID = m.file "
    "JOIN tWork w ON w.ID = f.work WHERE m.preferred = 1 AND w.catalog = ? AND m.ordinal = ? "
    "AND w.catalog_number = ?")

# Time: the corpus grids are dyadic at ppq 384 and 480; 7680 holds both exactly.
_TIME_GRID: int = 7680
# Metric weights by level (see the docstring); a position below every level takes the last.
_W_BAR, _W_HALF, _W_BEAT, _W_SUB, _W_SUBSUB, _W_FINE, _W_FLOOR = 1.0, 0.75, 0.5, 0.35, 0.25, 0.2, 0.15
_STEP: frozenset[int] = frozenset({1, 2})           # semitones that make a melodic step
_PITCH_CLASSES: int = 12
# The task's vocabulary: triads (major, minor, diminished) and the sevenths (dominant, minor, half-diminished,
# diminished, major). The augmented triad is left out: symmetric, it ties across three roots on any
# two-note span and won such ties in the first readings; Bach's single lines here imply none.
_TEMPLATES: tuple[tuple[str, frozenset[int]], ...] = tuple(
    (q, o) for q, o in QUALITY_TEMPLATES if q != "augmented")
_OFFSETS: dict[str, frozenset[int]] = dict(_TEMPLATES)
_TIE_EPS: float = 1e-9


@dataclass(frozen=True)
class Params:
    """The reader's knobs; the sensitivity block re-runs the headline numbers under variants."""
    precision_floor: float = 0.5
    ambiguity_margin: float = 0.05
    neighbour_groups: int = 2        # onset groups either side searched for a step neighbour
    passing_run: bool = True         # a two-note passing run is legal
    pedal_exempt: bool = True        # BASS pedals only; a reiterated upper pitch is reported, not exempted
    pedal_min_bars: int = 2
    pedal_share: float = 1 / 3
    extra_tone_min_share: float = 0.15   # a tone that extends a smaller explaining chord must carry this
    split_gain: float | None = None      # None = coarsest; else a further chord must raise the mean score this much


_VARIANTS: dict[str, Params] = {
    "default": Params(),
    "floor_0.40": Params(precision_floor=0.40),
    "floor_0.65": Params(precision_floor=0.65),
    "neighbour_1_group": Params(neighbour_groups=1),
    "no_passing_run": Params(passing_run=False),
    "no_pedal_exemption": Params(pedal_exempt=False),
    "extra_tone_share_0": Params(extra_tone_min_share=0.0),
    "extra_tone_share_0.25": Params(extra_tone_min_share=0.25),
    "split_gain_0.05": Params(split_gain=0.05),
    "split_gain_0.10": Params(split_gain=0.10),
}

_SEVENTHS: frozenset[str] = frozenset({"dom7", "minor7", "halfdim7", "dim7", "major7"})
_DOMINANT_TYPE: frozenset[str] = frozenset({"major", "dom7"})
_LEADING_TYPE: frozenset[str] = frozenset({"diminished", "dim7", "halfdim7"})
_TARGET_TYPE: frozenset[str] = frozenset({"major", "minor", "dom7", "minor7", "major7"})
_LOWER_CASE: frozenset[str] = frozenset({"minor", "diminished", "minor7", "halfdim7", "dim7"})
_SUFFIX: dict[str, str] = {"major": "", "minor": "", "diminished": "o", "augmented": "+",
                           "dom7": "7", "minor7": "7", "halfdim7": "h7", "dim7": "o7", "major7": "M7"}
_ROMAN: tuple[str, ...] = ("I", "II", "III", "IV", "V", "VI", "VII")
# interval above the tonic -> (scale step 0-6, accidental) against the major / the natural minor scale.
_MAJOR_STEP: dict[int, tuple[int, str]] = {
    0: (0, ""), 1: (1, "b"), 2: (1, ""), 3: (2, "b"), 4: (2, ""), 5: (3, ""), 6: (3, "#"),
    7: (4, ""), 8: (5, "b"), 9: (5, ""), 10: (6, "b"), 11: (6, "")}
_MINOR_STEP: dict[int, tuple[int, str]] = {
    0: (0, ""), 1: (1, "b"), 2: (1, ""), 3: (2, ""), 4: (2, "#"), 5: (3, ""), 6: (3, "#"),
    7: (4, ""), 8: (5, ""), 9: (5, "#"), 10: (6, ""), 11: (6, "#")}
# Diatonic pitch classes above the tonic: the major scale; natural + harmonic minor.
_DIATONIC: dict[str, frozenset[int]] = {"major": frozenset({0, 2, 4, 5, 7, 9, 11}),
                                        "minor": frozenset({0, 2, 3, 5, 7, 8, 10, 11})}
_MOTION: dict[int, str] = {0: "unison", 1: "step_up", 2: "step_up", 3: "third_up", 4: "third_up",
                           5: "fifth_down", 6: "tritone", 7: "fifth_up", 8: "third_down",
                           9: "third_down", 10: "step_down", 11: "step_down"}
_TOP_RUNS: int = 5
_RUN_THRESHOLD_BARS: tuple[int, ...] = (1, 2, 4)

# CALIBRATION bars: read by hand from the notes before the first run (BWV 1007 bars 1-8 and 25 while
# designing the reader). The first run failed 12 of them, and three rules were revised on those failures
# (bass-only pedal exemption, the extra-tone parsimony, leading-tone re-rooting) -- so these are NOT a
# clean test. Each chord position lists the readings accepted; a diminished seventh accepts any root.
_HAND: tuple[tuple[str, int, str, tuple[tuple[str, ...], ...]], ...] = (
    ("1007", 1, "G2 D3 B3 A3 B3 D3 B3 D3 x2", (("G:major",),)),
    ("1007", 2, "G2 E3 C4 B3 C4 E3 C4 E3 x2", (("C:major",),)),
    ("1007", 3, "G2 F#3 C4 B3 C4 F#3 C4 F#3 x2", (("F#:diminished", "D:dom7"),)),
    ("1007", 4, "G2 G3 B3 A3 B3 G3 B3 G3 | G2 G3 B3 A3 B3 G3 B3 F#3", (("G:major",),)),
    ("1007", 6, "C#3 G3 A3 G3 A3 G3 A3 G3 x2", (("A:dom7",),)),
    ("1007", 7, "F#3 A3 D4 C#4 D4 A3 G3 A3 | F#3 A3 G3 A3 D3 F#3 E3 D3", (("D:major",),)),
    ("1007", 8, "E2 B2 G3 F#3 G3 B2 G3 B2 x2", (("E:minor",),)),
    ("1007", 11, "G#3 D3 F3 E3 F3 D3 G#3 D3 | B3 D3 F3 E3 F3 D3 G#3 D3", (("G#:dim7",),)),
    ("1007", 12, "C3 E3 A3 B3 C4 A3 E3 D3 | C3 E3 A3 B3 C4 A3 F#3 E3", (("A:minor",),)),
    ("1007", 13, "D#3 F#3 D#3 F#3 A3 F#3 A3 F#3 x2", (("D#:diminished", "B:dom7"),)),
    ("1007", 15, "F#2 C3 D3 C3 D3 C3 D3 C3 x2", (("D:dom7",),)),
    ("1007", 16, "G2 B2 F3 E3 F3 B2 F3 B2 x2", (("G:dom7",),)),
    ("1007", 17, "G2 C3 E3 D3 E3 C3 E3 C3 x2", (("C:major",),)),
    ("1007", 20, "C#2 A2 E3 F#3 G3 E3 F#3 G3 x2", (("A:dom7",),)),
    ("1007", 21, "C2 A2 D3 E3 F#3 D3 E3 F#3 x2", (("D:dom7",),)),
    ("1007", 25, "D2 A2 D3 F#3 A3 B3 C4 A3 | B3 G3 D3 C3 B2 G2 A2 B2", (("D:dom7",), ("G:major",))),
    ("1007", 42, "G2+B3+G4", (("G:major",),)),
    ("1008", 18, "B2 D3 G#3 B3 | D4 C4 | B3 A3 G#3 A3", (("G#:diminished", "E:dom7"),)),
    ("1008", 19, "C3 E3 A3 C4 | E4 C4 | B3 A3 G#3 A3", (("A:minor",),)),
    ("1008", 20, "D3 F3 A3 D4 | F4 E4 | D4 C4 B3 D4", (("D:minor",),)),
    ("1008", 57, "F2 A2 D3 F3 | A3 D3 F3 A3 | D4 A#3 C4 A3", (("D:minor",),)),
    ("1008", 59, "C#4+G3+A2", (("A:dom7",),)),
    ("1008", 63, "D4+F3+A2+D2", (("D:minor",),)),
    ("1009", 21, "A3 D#3 A3 B3 x3", (("B:dom7",),)),
    ("1009", 37, "E3 G2 C2 G2 x2 | E3 D3 C3 B2", (("C:major",),)),
    ("1009", 40, "B2 F#3 D4 F#3 x2 | B2 A3 G3 F#3", (("B:minor",),)),
    ("1009", 45, "G2 B3 F4 B3 x3", (("G:dom7",),)),
    ("1009", 46, "G2 C4 E4 C4 x3", (("C:major",),)),
    ("1009", 88, "C4+E3+G2+C2", (("C:major",),)),
    ("1010", 1, "D#2 D#4 A#3 G3 A#3 D#3 G3 A#2 (eighths)", (("D#:major",),)),
    ("1010", 3, "D#2 C#4 A#3 G3 A#3 D#3 G3 A#2", (("D#:dom7",),)),
    ("1010", 5, "D#2 C4 G#3 D#3 G#3 C3 D#3 G#2", (("G#:major",),)),
    ("1010", 7, "D#2 G#3 F3 D3 F3 A#2 D3 G#2", (("A#:dom7",),)),
    ("1010", 11, "C2 D#4 C4 G3 C4 D#3 G3 C3", (("C:minor",),)),
    ("1010", 91, "D#4+G3+A#2+D#2", (("D#:major",),)),
    ("1011", 217, "A#3+G3+C3+E2", (("C:dom7",),)),
    ("1011", 219, "C4+D#3+F#2", (("F#:dim7",),)),
    ("1011", 223, "C4+E3+G2+C2", (("C:major",),)),
    ("1012", 1, "D3 D3+D3 D3 | D3 D3+D3 F#3 | D3 D3+D3 A3 | D3 D3+D3 D4", (("D:major",),)),
    ("1012", 12, "A3 A3+A3 A3 | A3 A3+A3 C#4 | A3 A3+A3 E4 | A3 A3+A3 A4", (("A:major",),)),
    ("1012", 23, "E3 E3+E3 D#3 | E3 E3+E3 F#3 | G3 E3+E3 F#3 | E3 E3+E3 D#3", (("E:minor",),)),
    ("1012", 59, "D2 F#2 A2 C3 D3 F#3 A3 D4 A3 F#3 D3 C3", (("D:dom7",),)),
    ("1012", 104, "A3 F#3 D3 F#3 D3 A2 D2 A2 F#3 D4", (("D:major",),)),
)
# SECOND CALIBRATION set: read by hand after the first revision and before its run. That run failed 7 of
# them and the rules were revised again (dominant-seventh root kept, pedal mass in the parsimony, stepwise
# decoration test, off-beat levels merged for legality, triads no longer re-rooted) -- NOT a clean test.
_CALIBRATION_2: tuple[tuple[str, int, str, tuple[tuple[str, ...], ...]], ...] = (
    ("1007", 10, "F#3 E3 D3 D4 A3 D4 F#3 A3 | D3 E3 F#3 A3 G3 F#3 E3 D3", (("D:major",),)),
    ("1007", 19, "G2 D3 B3 A3 B3 G3 F#3 E3 | D3 C3 B2 A2 G2 F#2 E2 D2", (("G:major",),)),
    ("1007", 39, "G4 B3 D3 B3 G4 B3 G4 B3 x2", (("G:major",),)),
    ("1007", 41, "F#4 C4 D3 C4 F#4 C4 F#4 C4 x2", (("D:dom7",),)),
    ("1008", 5, "A#2 D3 F3 A3 | D4 C4 | A#3 A3 G3 F3", (("A#:major7",),)),
    ("1008", 7, "A2 C3 E3 G3 | C4 A#3 | A3 G3 F3 E3", (("A:minor7",),)),
    ("1008", 9, "G2 A#2 D3 F3 | A#3 A3 | G3 F3 E3 G3", (("G:minor7",),)),
    ("1008", 33, "C#3 B2 C#3 E3 | A3 E3 C#3 E3 | A2 G3 F3 E3", (("A:major", "A:dom7"),)),
    ("1008", 41, "F3 E3 D3 E3 | F3 D3 A3 F3 | D4 A3 F3 D3", (("D:minor",),)),
    ("1008", 44, "G4 E4 C#4 E4 | A3 C#4 E4 F4 | G4 F4 G4 E4", (("A:dom7",),)),
    ("1008", 45, "F4 D4 C#4 D4 | A3 C#4 D4 E4 | F4 E4 F4 D4", (("D:minor",),)),
    ("1009", 15, "E3 G3 E3 C#3 | A2 B2 C#3 D3 | E3 F3 G3 E3", (("A:dom7",),)),
    ("1009", 16, "F3 D4 A3 F3 | D3 E3 F3 G3 | A3 B3 C4 A3", (("D:minor",),)),
    ("1009", 17, "B3 D4 B3 G#3 | E3 F#3 G#3 A3 | B3 C4 D4 B3", (("E:dom7",),)),
    ("1009", 62, "G3 C#3 G3 A3 x3", (("A:dom7",),)),
    ("1009", 64, "F3 B2 F3 G3 x3", (("G:dom7",),)),
    ("1009", 66, "C3 F#2 C3 D3 x3", (("D:dom7",),)),
    ("1009", 70, "B2 D2 B2 F3 x3", (("B:diminished", "G:dom7"),)),
    ("1010", 13, "A2 D#4 C4 F3 A3 C3 D#3 A2 (eighths)", (("F:dom7",),)),
    ("1010", 14, "F2 D#4 C4 A3 C4 F3 A3 D#3", (("F:dom7",),)),
    ("1010", 15, "A#2 D4 A#3 F3 A#3 D3 F3 A#2", (("A#:major",),)),
    ("1010", 25, "B2 D4 G#3 F3 G#3 D3 F3 B2", (("B:dim7",),)),
    ("1010", 41, "C4 A2 C3 F#3 A3 F#3 C4 A3", (("F#:diminished", "D:dom7", "F#:dim7"),)),
    ("1010", 44, "A3 D3 F#3 A3 C4 A3 D4 A3", (("D:dom7",),)),
    ("1010", 52, "D2 C4 A3 F#3 A3 D3 F#3 A2", (("D:dom7",),)),
    ("1010", 54, "D2 A#3 G3 D3 G3 A#2 D3 G2", (("G:minor",),)),
    ("1011", 21, "A#3+D3+G2 | A#3 G3 F3 D#3 | D3 C3 A#2 A2 | A#2 G2 A2 A#2", (("G:minor",),)),
    ("1011", 172, "D#3+G2 G3 | C4 D#3 | F3 D#3", (("C:minor",),)),
    ("1011", 173, "D3+G2 F3 | B3 G#3 | G3 F3", (("G:dom7", "B:dim7"),)),
    ("1011", 174, "D#3+G2 G3 | C4 D#3 | F3 D#3", (("C:minor",),)),
    ("1012", 3, "B3 D3 G3 | B3 C#4 D4 | A3 D3 F#3 | A3 C#4 D4", (("G:major",), ("D:major",))),
    ("1012", 10, "A4 A3 B3 | C#4 E4 B3 | C#4 A4 E4 | C#4 E4 C#4", (("A:major",),)),
    ("1012", 21, "E4 E3 F#3 | G3 B3 F#3 | G3 E4 B3 | G3 B3 G3", (("E:minor",),)),
    ("1012", 33, "D4 B3 F#4 | D4 B3 F#4 | D4 B3 C#4 | D4 E4 F#4", (("B:minor",),)),
    ("1012", 46, "B3 F#3 E3 | D3 F#3 C#3 | D3 B2 D3 | F#3 B3 F#3", (("B:minor",),)),
    ("1012", 48, "A3 E3 D3 | C#3 E3 B2 | C#3 A2 C#3 | E3 A3 E3", (("A:major",),)),
    ("1012", 60, "B2 G2 A2 | B2 D3 A2 | B2 G2 A2 | B2 G3 A2", (("G:major",),)),
    ("1012", 70, "A3 F#4 D5 | F#4 D4 E4 | F#4 D5 E4 | F#4 D5 D4", (("D:major",),)),
    ("1012", 72, "A3 A4 F#5 | A4 F#4 G4 | A4 F#5 G4 | A4 F#5 F#4", (("D:major",),)),
)
# FIRST HOLD-OUT: read by hand after the second revision and before that reader ran, which agreed on 44
# of 52. Two design defects its misses exposed were then fixed (the bass-pedal anchor, the tie preferring a
# chord that contains the bass), so its score below is from a reader it helped correct.
_HOLDOUT_BEFORE_FIX: tuple[int, int] = (44, 52)
# The second hold-out's score (strict, roots, bars) before three defects were fixed after it was read:
# a moving neighbour of a consonant pedal failed the head rule, a lower neighbour under a pedal was taken
# as the bass, and the augmented triad won symmetric ties (BWV 1012 bar 23 read D# augmented over E).
_HOLDOUT_2_BEFORE_POST_FIXES: tuple[int, int, int] = (33, 35, 44)
_HOLDOUT_1: tuple[tuple[str, int, str, tuple[tuple[str, ...], ...]], ...] = (
    ("1007", 5, "G2 E3 B3 A3 B3 G3 F#3 G3 | E3 G3 F#3 G3 B2 D3 C#3 B2", (("E:minor",),)),
    ("1007", 27, "A3 G3 F#3 G3 G3 E3 C#3 B2 | A2 C#3 E3 G3 A3 C#4 D4 C#4", (("A:dom7",),)),
    ("1007", 28, "D4 A3 F#3 E3 F#3 A3 D3 F#3 | A2 D3 C#3 B2 A2 G2 F#2 E2", (("D:major",),)),
    ("1007", 29, "D2 C4 B3 | A3 G3 F#3 E3 | D3 C4 B3 A3 | G3 F#3 E3 D3", (("D:dom7",),)),
    ("1008", 6, "E3 G3 A#3 D4 | C4 A3 A#3 G3 | F3 E3 G3 A#2", (("E:halfdim7",),)),
    ("1008", 8, "D3 F3 A3 C4 | A#3 G3 A3 F3 | E3 F3 A3 F3", (("D:minor7",),)),
    ("1008", 36, "D3 A3 D4 E4 | F4 D4 A3 F3 | D3 C4 A#3 A3", (("D:minor",),)),
    ("1008", 47, "D4 B3 A3 B3 | F3 G#3 B3 C#4 | D4 C#4 D4 B3", (("G#:dim7",),)),
    ("1008", 53, "A#2 G2 F#2 G2 | D#2 G2 D2 G2 | D#2 G2 A#2 D2", (("G:minor",),)),
    ("1008", 55, "D2 A2 D3 E3 | F3 E3 D3 C3 | A#2 A2 G2 F2", (("D:minor",),)),
    ("1008", 56, "E2 A2 C#3 E3 | G3 F3 E3 D3 | C#3 B2 A2 G2", (("A:dom7",),)),
    ("1008", 58, "G2 D3 G3 A3 | A#3 G3 F#3 G3 | D#4 G3 D4 G3", (("G:minor",),)),
    ("1009", 3, "D3 C3 B2 A2 | G2 A2 B2 C3 | D3 E3 F3 D3", (("G:dom7", "G:major"),)),
    ("1009", 20, "E2 B2 D3 A3 | G#3 B3 E3 G#3 | B3 D4 C4 G#3", (("E:dom7",),)),
    ("1009", 22, "C4 E3 A3 B3 x2 | C4 E3 B3 C4", (("A:minor",),)),
    ("1009", 27, "C3 A2 C3 E3 x2 | A3 C4 A3 E3", (("A:minor",),)),
    ("1009", 29, "D3 B2 D3 G3 x2 | B3 D4 B3 G3", (("G:major",),)),
    ("1009", 38, "A2 E3 C4 E3 x2 | A2 G3 F3 E3", (("A:minor",),)),
    ("1009", 41, "G3 B2 E2 B2 x2 | G3 F3 E3 D3", (("E:minor",),)),
    ("1009", 56, "G2 E3 C4 E3 | G2 E3 E4 E3 | G2 E3 C4 E3", (("C:major",),)),
    ("1009", 58, "G2 D#3 C4 D#3 | G2 D#3 D#4 D#3 | G2 D#3 C4 D#3", (("C:minor",),)),
    ("1009", 67, "B2 G2 B2 D3 x2 | B2 F2 B2 D3", (("G:dom7", "G:major"),)),
    ("1010", 9, "D#2 G3 D#3 A#2 D#3 G2 A#2 D#2 (eighths)", (("D#:major",),)),
    ("1010", 10, "D2 G3 D#3 A#2 D#3 G2 A#2 D2", (("D#:major7",),)),
    ("1010", 12, "A#2 D#4 C4 G3 C4 D#3 G3 A#2", (("C:minor7",),)),
    ("1010", 17, "G2 C#4 A#3 D#3 G3 A#2 D#3 G2", (("D#:dom7",),)),
    ("1010", 19, "G#2 C4 G#3 D#3 G#3 C3 D#3 G#2", (("G#:major",),)),
    ("1010", 22, "D#2 G#3 F3 C3 F3 G#2 C3 D#2", (("F:minor",),)),
    ("1010", 27, "C2 D#4 C4 G3 C4 D#3 G3 C3", (("C:minor",),)),
    ("1010", 29, "A#2 E4 C4 G3 C4 E3 G3 C3", (("C:dom7",),)),
    ("1010", 31, "G#2 F4 C4 G#3 C4 F3 G#3 E3", (("F:minor",),)),
    ("1010", 45, "G2 A#3 G3 D3 G3 A#2 D3 G2", (("G:minor",),)),
    ("1010", 62, "G2 A#3 G3 D3 G3 A#2 D3 F#2", (("G:minor",),)),
    ("1010", 66, "G#2 C4 G#3 F3 G#3 C3 F3 G#2", (("F:minor",),)),
    ("1010", 74, "D#3 B2 D#3 G#3 B3 G#3 D#4 B3", (("G#:minor",),)),
    ("1010", 78, "F#3 A#2 D#3 F#3 A#3 F#3 D#4 A#3", (("D#:minor",),)),
    ("1011", 1, "C3+C2 | C3 G2 A2 B2 | C3 D3 D#3 F3 | D#3 D3 D#3 C3", (("C:minor",),)),
    ("1011", 210, "G#2+C2 C3 | F3 G#2 | A#2 G#2", (("F:minor",),)),
    ("1011", 211, "G2+C2 A#2 | E3 C#3 | C3 A#2", (("C:dom7",),)),
    ("1011", 213, "G2+C2 A#2 | E3 C#3 | C3 A#2", (("C:dom7",),)),
    ("1011", 216, "G2+D#2 G3 | F3 D#3 | D3 C3", (("C:minor",),)),
    ("1012", 14, "F#4 A3 D4 | F#4 G#4 A4 | E4 A3 C#4 | E4 G#4 A4", (("D:major",), ("A:major",))),
    ("1012", 22, "E3 E4 F#3 | G3 B3 F#3 | G3 E4 B3 | G3 B3 G3", (("E:minor",),)),
    ("1012", 36, "D4 B4 F#4 | D4 B4 F#4 | D4 B4 A4 | G#4 A4 B4", (("B:minor",),)),
    ("1012", 50, "F#3 A3 G3 | F#3 A3 E3 | F#3 D3 E3 | F#3 A3 B3", (("D:major",),)),
    ("1012", 54, "G2 G2+G2 G2 | G2 G2+G2 B2 | G2 G2+G2 D3 | G2 G2+G2 G3", (("G:major",),)),
    ("1012", 64, "F#3 D3 E3 | F#3 A3 E3 | F#3 D3 E3 | F#3 D4 E3", (("D:major",),)),
    ("1012", 66, "G#3 E3 F#3 | G#3 B3 C#4 | D4 B3 A3 | G#3 B3 F#3", (("E:dom7",),)),
    ("1012", 68, "C#4 A3 B3 | C#4 E4 F#4 | G4 E4 D4 | C#4 E4 B3", (("A:dom7",),)),
    ("1012", 92, "D3 D3+D3 D3 | D3 D3+D3 F#3 | D3 D3+D3 A3 | D3 D3+D3 D4", (("D:major",),)),
    ("1012", 100, "D3 F#3 A3 | D4 A3 F#3 | D3 F#3 A3 | C4 A3 F#3", (("D:dom7", "D:major"),)),
    ("1012", 101, "D3 G3 B3 | D4 B3 D4 | G4 D4 G4 | B4 G4 E4", (("G:major",),)),
)
# SECOND HOLD-OUT: read by hand after the pedal-anchor fix and before that reader ran (33/44 strict,
# 35/44 roots). Three defects were fixed after reading it (see _HOLDOUT_2_BEFORE_POST_FIXES).
_HOLDOUT_2: tuple[tuple[str, int, str, tuple[tuple[str, ...], ...]], ...] = (
    ("1007", 23, "A3 F#3 D3 E3 F#3 G3 A3 B3 | C4 A3 F#3 G3 A3 B3 C4 D4", (("D:dom7", "D:major"),)),
    ("1007", 24, "D#4 D4 C#4 D4 D4 C4 B3 C4 | C4 A3 F#3 E3 D3 A2 B2 C3", (("D:dom7", "D:major"),)),
    ("1008", 1, "D3 F3 | A3 F3 E3 D3", (("D:minor",),)),
    ("1008", 11, "D3 A2 A#2 D3 | G3 A#3 A3 C4 | A#3 G3 D4 F3", (("G:minor", "G:minor7"),)),
    ("1008", 12, "E3 B2 C3 E3 | G3 D3 E3 C3 | A#2 G2 E3 A#2", (("C:dom7", "C:major"),)),
    ("1008", 34, "F3 E3 F3 A3 | D4 A3 F3 A3 | D3 C4 A#3 A3", (("D:minor",),)),
    ("1008", 42, "G#2 F3 | D4 F4 E4 D4", (("G#:diminished", "G#:dim7", "E:dom7"),)),
    ("1008", 46, "E4 C#4 B3 C#4 | A3 B3 C#4 D4 | E4 D4 E4 C#4", (("A:major",),)),
    ("1008", 50, "C#3 E3 G3 A3 | A#3 A3 | G3 F#3 G3 E4", (("C#:dim7",),)),
    ("1009", 4, "E3 F3 E3 D3 | C3 D3 E3 F3 | G3 A3 B3 C4", (("C:major",),)),
    ("1009", 5, "D4 C4 B3 A3 | G3 A3 B3 C4 | D4 E4 F4 D4", (("G:dom7", "G:major"),)),
    ("1009", 6, "E4 F4 E4 D4 | C4 C4 B3 A3 | G3 F3 E3 D3", (("C:major",),)),
    ("1009", 23, "D4 E3 B3 C4 x2 | D4 B3 G#3 F#3", (("E:dom7",),)),
    ("1009", 28, "C3 A2 C3 E3 x2 | A3 C4 A3 F3", (("A:minor",),)),
    ("1009", 39, "F3 A2 D2 A2 x2 | F3 E3 D3 C3", (("D:minor",),)),
    ("1009", 42, "C3 G3 E4 G3 x2 | C3 A#3 A3 G3", (("C:dom7", "C:major"),)),
    ("1009", 43, "A3 C3 F2 C3 x2 | A3 G3 F3 E3", (("F:major",),)),
    ("1009", 57, "G2 F3 B3 F3 | G2 F3 D4 F3 | G2 F3 B3 F3", (("G:dom7",),)),
    ("1009", 63, "F3 D3 A3 G3 | F3 E3 D3 C3 | F3 D3 F3 C3", (("D:minor", "D:minor7"),)),
    ("1009", 65, "E3 C3 G3 F3 | E3 D3 C3 B2 | C3 A2 C3 G2", (("C:major",),)),
    ("1009", 68, "A#2 E2 A#2 C3 x3", (("C:dom7",),)),
    ("1009", 80, "B3+F3+G2+D2", (("G:dom7",),)),
    ("1010", 16, "G#2 D4 A#3 F3 A#3 D3 F3 G#2 (eighths)", (("A#:dom7",),)),
    ("1010", 20, "G2 C4 G#3 D#3 G#3 C3 D#3 G2", (("G#:major7",),)),
    ("1010", 26, "G2 D4 B3 F3 G#3 D3 F3 B2", (("G:dom7", "B:dim7"),)),
    ("1010", 28, "C2 D#4 C4 G3 C4 D#3 G3 C3", (("C:minor",),)),
    ("1010", 35, "F2 A#3 G#3 E3 F3 G#2 C3 F2", (("F:minor",),)),
    ("1010", 46, "F2 A#3 G3 D3 G3 A#2 D3 G2", (("G:minor7",),)),
    ("1010", 47, "D#2 A#3 G3 D3 G3 A#2 D3 G2", (("D#:major7",),)),
    ("1010", 48, "D2 A#3 G3 D3 G3 A#2 D3 G2", (("G:minor",),)),
    ("1010", 53, "D2 C4 A3 F#3 A3 D3 F#3 A2", (("D:dom7",),)),
    ("1010", 64, "G2 C#4 A#3 G3 A#3 E3 G3 A#2", (("C#:dim7",),)),
    ("1010", 67, "C3 F3 G#3 F3 C4 F3 D4 F3", (("F:minor",),)),
    ("1010", 79, "F#3 D#3 A#3 F#3 D#3 A#2 F#3 D#3", (("D#:minor",),)),
    ("1010", 86, "D#2 C4 G#3 D#3 G#3 C3 D#3 G#2", (("G#:major",),)),
    ("1011", 212, "G#2+C2 C3 | F3 G#2 | A#2 G#2", (("F:minor",),)),
    ("1012", 47, "D3 B3 F#3 | D3 F#3 C#3 | D3 B2 D3 | F#3 A3 G#3", (("B:minor",),)),
    ("1012", 49, "C#3 G3 E3 | C#3 E3 B2 | C#3 A2 C#3 | E3 F#3 G3", (("A:dom7",),)),
    ("1012", 52, "B3 G3 A3 | B3 D4 A3 | B3 G4 D4 | B3 D4 A3", (("G:major",),)),
    ("1012", 56, "E3 G2 C3 | E3 F#3 G3 | D3 G2 B2 | D3 F#3 G3", (("C:major",), ("G:major",))),
    ("1012", 61, "B2 G2 A2 | B2 D3 A2 | B2 G2 A2 | B2 G3 E3", (("G:major",),)),
    ("1012", 65, "F#3 D3 E3 | F#3 A3 E3 | F#3 D3 E3 | F#3 D4 B3", (("D:major",),)),
    ("1012", 69, "C#4 A3 B3 | C#4 E4 F#4 | G4 A4 B4 | C#5 D5 E5", (("A:dom7",),)),
    ("1012", 103, "D5 A4 F#4 | A4 F#4 D4 | F#4 D4 A4 | D4 A3 F#3", (("D:major",),)),
)
# THIRD, CLEAN HOLD-OUT: read by hand from the notes after the final rule change and BEFORE the final
# reader ran. Nothing was changed after its result was read: the reader's accuracy estimate. (No BWV 1007
# or 1011 bars: their unambiguous bars were used up by the earlier sets.)
_HOLDOUT_3: tuple[tuple[str, int, str, tuple[tuple[str, ...], ...]], ...] = (
    ("1008", 2, "C#3 E3 G3 A3 | A#3 A3 G3 F3", (("A:dom7",),)),
    ("1008", 3, "E3 G3 A#3 C#4 | E4 A#3 | A3 G3 F3 E3", (("C#:dim7",),)),
    ("1008", 15, "A#2 A2 G2 A#2 | D3 C3 A#2 A2", (("G:minor",),)),
    ("1008", 24, "A2 B2 C3 E3 | A3 B3 C4 A3 | E3 C3 A2 G2", (("A:minor",),)),
    ("1008", 31, "F3 G3 A3 C#4 | D4 A3 G3 F3 | A3 F3 E3 D3", (("D:minor",),)),
    ("1008", 35, "G3 F3 G3 C#4 | E4 C#4 G3 C#4 | A2 G3 F3 E3", (("A:dom7",),)),
    ("1008", 38, "F3 G3 A3 C#3 | D3 E3 F3 G3 | A3 F3 D4 F3", (("D:minor",),)),
    ("1009", 1, "C4 B3 A3 | G3 F3 E3 D3 | C3 G2 E2 G2", (("C:major",),)),
    ("1009", 12, "D3 C3 D3 E3 | F#3 E3 D3 C3 | B2 D3 A2 D3", (("D:dom7",),)),
    ("1009", 13, "G2 D3 E3 F#3 | G3 A3 B3 C4 | D4 C4 B3 A3", (("G:major",),)),
    ("1009", 44, "D3 A3 F4 A3 x2 | D3 A3 B3 C4", (("D:minor",),)),
    ("1009", 55, "G2 F3 B3 F3 | G2 F3 D4 F3 | G2 F3 B3 F3", (("G:dom7",),)),
    ("1009", 76, "B3 A3 B3 G3 | F3 E3 F3 D3 | B2 A2 B2 G2", (("G:dom7",),)),
    ("1010", 18, "D#2 C#4 A#3 G3 A#3 D#3 G3 C#3 (eighths)", (("D#:dom7",),)),
    ("1010", 21, "F2 G#3 D3 B2 D3 G#2 B2 F2", (("B:dim7",),)),
    ("1010", 23, "D2 G#3 F3 B2 F3 G2 G#2 D2", (("B:dim7", "G:dom7"),)),
    ("1010", 24, "C2 G#3 F3 C3 F3 G#2 C3 F2", (("F:minor",),)),
    ("1010", 30, "A#2 E4 C4 G3 C4 E3 G3 A#2", (("C:dom7",),)),
    ("1010", 36, "D#2 G#3 F3 C3 F3 G#2 C3 D#2", (("F:minor", "F:minor7"),)),
    ("1010", 42, "D#4 G2 C3 D#3 G3 D#3 C4 G3", (("C:minor",),)),
    ("1010", 43, "D#4 F#2 A2 C3 D#3 C3 F#3 C3", (("F#:dim7",),)),
    ("1010", 55, "D2 A#3 G3 D3 G3 A#2 D3 G2", (("G:minor",),)),
    ("1010", 63, "G2 A#2 D3 G3 A#3 G3 D4 F3", (("G:minor", "G:minor7"),)),
    ("1010", 65, "C#3 G2 A#2 E3 G3 E3 C#4 E3", (("C#:dim7",),)),
    ("1010", 68, "A2 D#4 C4 A3 C4 D#3 F#3 C3", (("F#:dim7",),)),
    ("1012", 8, "C#3 A2 C#3 | E3 F#3 G#3 | A3 C#3 E3 | G#3 A3 B3", (("A:major",),)),
    ("1012", 9, "C#4 E3 G#3 | A3 C#4 D4 | E4 A3 C#4 | E4 F#4 G#4", (("A:major",),)),
    ("1012", 11, "A3 A4 B3 | C#4 E4 B3 | C#4 A4 E4 | C#4 E4 C#4", (("A:major",),)),
    ("1012", 51, "C4 A3 G3 | F#3 A3 E3 | F#3 D3 F#3 | A3 B3 C4", (("D:dom7",),)),
    ("1012", 53, "B3 G3 A3 | B3 D4 A3 | B3 G4 D4 | B3 G3 D3", (("G:major",),)),
    ("1012", 62, "C#3 A2 B2 | C#3 E3 F#3 | G3 E3 D3 | C#3 E3 B2", (("A:dom7",),)),
    ("1012", 63, "C#3 A2 B2 | C#3 E3 F#3 | G3 A3 B3 | C#4 D4 E4", (("A:dom7",),)),
    ("1012", 102, "C#4 E4 D4 | E4 G4 F#4 | G4 B4 A4 | B4 D5 C#5", (("A:dom7",),)),
)


# ----------------------------------------------------------------------------------------------
# Notes, metre and pedals
# ----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Note:
    onset: Fraction
    end: Fraction
    midi: int
    bar: int
    group: int        # index of the note's onset group in the whole movement
    weight: float     # metric weight of the onset


@dataclass(frozen=True)
class Part:
    work: str
    name: str
    movement: int
    segment: MetreSegment
    bar_lo: int
    bar_hi: int

    @property
    def bar_len(self) -> Fraction:
        return Fraction(self.segment.num, self.segment.den)

    @property
    def compound(self) -> bool:
        return self.segment.num % 3 == 0 and self.segment.num > 3  # lawcheck: L028 metre grouping test on the numerator

    @property
    def beat(self) -> Fraction:
        return Fraction(3, self.segment.den) if self.compound else Fraction(1, self.segment.den)

    @property
    def beats(self) -> int:
        count = self.bar_len / self.beat
        assert count.denominator == 1, f"{self.work}: bar {self.bar_len} is not whole beats of {self.beat}"
        return int(count)

    @property
    def metre(self) -> str:
        return f"{self.segment.num}/{self.segment.den}"

    def bar_start(self, bar: int) -> Fraction:
        return self.segment.at_whole + (bar - self.segment.bars_before - 1) * self.bar_len


@dataclass(frozen=True)
class Pedal:
    midi: int
    bar_lo: int
    bar_hi: int
    kind: str         # bass | reiterated | mixed


def _pc(midi: int) -> int:
    """A MIDI number's pitch class."""
    return midi % _PITCH_CLASSES  # lawcheck: L028 pitch-class fold of a MIDI number, a coordinate wrap


def _levels(part: Part) -> list[tuple[Fraction, float]]:
    """(level length, weight) from the bar down, per the docstring."""
    out: list[tuple[Fraction, float]] = [(part.bar_len, _W_BAR)]
    if part.beats % 2 == 0 and part.beats > 2:  # lawcheck: L028 does the bar divide into two equal beat groups
        out.append((part.bar_len / 2, _W_HALF))
    out.append((part.beat, _W_BEAT))
    sub: Fraction = part.beat / 3 if part.compound else part.beat / 2
    out += [(sub, _W_SUB), (sub / 2, _W_SUBSUB), (sub / 4, _W_FINE)]
    return out


def _weight(pos_in_bar: Fraction, levels: list[tuple[Fraction, float]]) -> float:
    for length, weight in levels:
        if pos_in_bar % length == 0:
            return weight
    return _W_FLOOR


def _select(conn: sqlite3.Connection, numbers: tuple[str, ...]) -> dict[str, int]:
    out: dict[str, int] = {}
    for number in numbers:
        rows = conn.execute(_SELECT_SQL, (_CATALOG, _ORDINAL, number)).fetchall()
        assert len(rows) == 1, (
            f"{_CATALOG} {number} movement {_ORDINAL}: {len(rows)} preferred movements, expected "
            f"exactly one. Check tWork/tMovement for the catalogue entry.")
        out[number] = int(rows[0][0])
    return out


def _parts(conn: sqlite3.Connection, number: str, movement: int) -> tuple[list[Part], list[tuple]]:
    """The movement's metre segments as parts, and its raw rows (offset, dur, midi, bar)."""
    grid = movement_grid(conn, movement)
    piece = load_movement(conn, movement)
    raw = [(Fraction(r.offset).limit_denominator(_TIME_GRID),
            Fraction(r.duration).limit_denominator(_TIME_GRID), r.midi, r.bar) for r in piece.rows]
    last_bar: int = max(b for _o, _d, _m, b in raw)
    segs = grid.metre.segments
    names = _SEGMENT_NAMES.get(number, ())
    assert not names or len(names) == len(segs), (
        f"BWV {number}: {len(segs)} metre segments but {len(names)} segment names in _SEGMENT_NAMES")
    parts: list[Part] = []
    for index, seg in enumerate(segs):
        hi = segs[index + 1].bars_before if index + 1 < len(segs) else last_bar
        name = names[index] if names else "whole"
        parts.append(Part(work=f"BWV {number}", name=name, movement=movement, segment=seg,
                          bar_lo=seg.bars_before + 1, bar_hi=hi))
    return parts, raw


def _notes(parts: list[Part], raw: list[tuple]) -> list[Note]:
    """Every note with its onset group (movement-wide) and metric weight (its part's metre)."""
    onsets = sorted({o for o, _d, _m, _b in raw})
    group_of = {o: i for i, o in enumerate(onsets)}
    out: list[Note] = []
    for onset, dur, midi, bar in sorted(raw, key=lambda r: (r[0], r[2])):
        part = next(p for p in parts if p.bar_lo <= bar <= p.bar_hi)
        weight = _weight(onset - part.bar_start(bar), _levels(part))
        out.append(Note(onset=onset, end=onset + dur, midi=midi, bar=bar, group=group_of[onset],
                        weight=weight))
    return out


def _pedals(part: Part, notes: list[Note], params: Params) -> list[Pedal]:
    """Maximal runs of bars in which one pitch is the BASS ANCHOR or a third of the onsets.

    The bass anchor is the lowest note of the bar's first onset group, provided no note of the bar lies
    more than a step below it (a lower neighbour does not break a pedal; a bass line that descends does)."""
    qualifies: dict[int, dict[int, set[str]]] = {}
    for bar in range(part.bar_lo, part.bar_hi + 1):
        in_bar = [n for n in notes if n.bar == bar]
        if not in_bar:
            qualifies[bar] = {}
            continue
        first = min(n.onset for n in in_bar)
        anchor = min(n.midi for n in in_bar if n.onset == first)
        counts = Counter(n.midi for n in in_bar)
        kinds: dict[int, set[str]] = defaultdict(set)
        if all(n.midi >= anchor - max(_STEP) for n in in_bar):
            kinds[anchor].add("bass")
        for midi, count in counts.items():
            if count >= 2 and count >= params.pedal_share * len(in_bar):
                kinds[midi].add("reiterated")
        qualifies[bar] = dict(kinds)
    out: list[Pedal] = []
    for midi in sorted({m for q in qualifies.values() for m in q}):
        bar = part.bar_lo
        while bar <= part.bar_hi:
            if midi not in qualifies[bar]:
                bar += 1
                continue
            lo = bar
            kinds: set[str] = set()
            all_bass = all_reit = True
            while bar <= part.bar_hi and midi in qualifies[bar]:
                all_bass &= "bass" in qualifies[bar][midi]
                all_reit &= "reiterated" in qualifies[bar][midi]
                bar += 1
            if bar - lo >= params.pedal_min_bars:
                kind = "bass" if all_bass else "reiterated" if all_reit else "mixed"
                out.append(Pedal(midi=midi, bar_lo=lo, bar_hi=bar - 1, kind=kind))
    return sorted(out, key=lambda p: (p.bar_lo, p.midi))


# ----------------------------------------------------------------------------------------------
# The span reader
# ----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Chord:
    root: int
    quality: str
    precision: float
    recall: float

    @property
    def score(self) -> float:
        return self.precision * self.recall

    @property
    def pcs(self) -> frozenset[int]:
        return frozenset((self.root + o) % 12 for o in _OFFSETS[self.quality])  # lawcheck: L028 pitch-class fold


@dataclass(frozen=True)
class SpanReading:
    lo: Fraction
    hi: Fraction
    silent: bool
    chord: Chord | None
    bass_midi: int | None
    bass_late: bool
    flags: tuple[str, ...]
    pedal_midis: tuple[int, ...]


@dataclass(frozen=True)
class Context:
    part: Part
    notes: list[Note]
    onsets: list[Fraction]
    groups: list[list[Note]]
    pedal_of_bar: dict[int, frozenset[int]]
    key_of_bar: dict[int, tuple[str, int, str]]
    params: Params
    max_dur: Fraction


def _span_notes(ctx: Context, lo: Fraction, hi: Fraction) -> list[Note]:
    start = bisect.bisect_left(ctx.onsets, lo - ctx.max_dur)
    stop = bisect.bisect_left(ctx.onsets, hi)
    return [n for n in ctx.notes[start:stop] if n.end > lo and n.onset < hi]


def _is_pedal(ctx: Context, note: Note) -> bool:
    return ctx.params.pedal_exempt and note.midi in ctx.pedal_of_bar.get(note.bar, frozenset())


def _strength(note: Note) -> float:
    """Metric strength for legality: every level below the beat is one 'off-beat' level."""
    return note.weight if note.weight >= _W_BEAT else _W_SUB


def _neighbour_ok(ctx: Context, note: Note, other: Note, pcs: frozenset[int], lo: Fraction,
                  hi: Fraction) -> bool:
    """`other` is a chord tone inside the span or any note outside it, metrically as strong or later."""
    inside = lo <= other.onset < hi
    if inside and _pc(other.midi) not in pcs:
        return False
    return _strength(other) >= _strength(note) or other.onset > note.onset


def _legal(ctx: Context, note: Note, pcs: frozenset[int], lo: Fraction, hi: Fraction) -> bool:
    """A non-chord tone reached or left by step from an admissible neighbour (see the docstring)."""
    reach = ctx.params.neighbour_groups
    for d in range(-reach, reach + 1):
        g = note.group + d
        if d == 0 or not 0 <= g < len(ctx.groups):
            continue
        for other in ctx.groups[g]:
            if abs(other.midi - note.midi) in _STEP and _neighbour_ok(ctx, note, other, pcs, lo, hi):
                return True
    if not ctx.params.passing_run:
        return False
    for d in (-1, 1):
        g1, g2 = note.group + d, note.group + 2 * d
        if not (0 <= g1 < len(ctx.groups) and 0 <= g2 < len(ctx.groups)):
            continue
        for mid in ctx.groups[g1]:
            step1 = mid.midi - note.midi
            if abs(step1) not in _STEP or not lo <= mid.onset < hi or _pc(mid.midi) in pcs:
                continue
            for far in ctx.groups[g2]:
                step2 = far.midi - mid.midi
                if abs(step2) in _STEP and (step1 > 0) == (step2 > 0) and \
                        _neighbour_ok(ctx, note, far, pcs, lo, hi):
                    return True
    return False


def _head_ok(ctx: Context, head_groups: list[list[Note]], pcs: frozenset[int]) -> bool:
    """The span's first onset group holding a non-pedal note holds a chord tone -- or every non-pedal note of
    it is a step from a CONSONANT pedal note in an adjacent group (a bariolage neighbour of the pedal)."""
    for group in head_groups:
        moving = [n for n in group if not _is_pedal(ctx, n)]
        if not moving:
            continue
        if any(_pc(n.midi) in pcs for n in moving):
            return True
        return all(_neighbours_consonant_pedal(ctx, n, pcs) for n in moving)
    return any(_pc(n.midi) in pcs for group in head_groups for n in group)


def _neighbours_consonant_pedal(ctx: Context, note: Note, pcs: frozenset[int]) -> bool:
    for d in (-1, 1):
        g = note.group + d
        if 0 <= g < len(ctx.groups) and any(
                _is_pedal(ctx, o) and _pc(o.midi) in pcs and abs(o.midi - note.midi) in _STEP
                for o in ctx.groups[g]):
            return True
    return False


def _evaluate(ctx: Context, span: list[Note], head_groups: list[list[Note]], root: int, quality: str,
              lo: Fraction, hi: Fraction) -> Chord | None:
    pcs = frozenset((root + o) % 12 for o in _OFFSETS[quality])
    if not _head_ok(ctx, head_groups, pcs):
        return None
    sounding = {_pc(n.midi) for n in span}
    if len(sounding & pcs) < 2:
        return None
    hit = total = 0.0
    for n in span:
        chord_tone = _pc(n.midi) in pcs
        if _is_pedal(ctx, n) and not chord_tone:
            continue
        mass = _mass(n, lo, hi)
        total += mass
        if chord_tone:
            hit += mass
            continue
        if not _legal(ctx, n, pcs, lo, hi):
            return None
    if total <= 0 or hit / total < ctx.params.precision_floor - _TIE_EPS:
        return None
    return Chord(root=root, quality=quality, precision=hit / total, recall=len(sounding & pcs) / len(pcs))


def _mass(note: Note, lo: Fraction, hi: Fraction) -> float:
    return float(min(note.end, hi) - max(note.onset, lo)) * note.weight


def _decorative(ctx: Context, span: list[Note], extra: frozenset[int]) -> bool:
    """Every note of the extra pitch classes steps to or from an ADJACENT onset group."""
    for n in span:
        if _pc(n.midi) not in extra:
            continue
        adjacent = [o for d in (-1, 1) if 0 <= n.group + d < len(ctx.groups) for o in ctx.groups[n.group + d]]
        if not any(abs(o.midi - n.midi) in _STEP for o in adjacent):
            return False
    return True


def _parsimonious(ctx: Context, found: list[Chord], pc_mass: dict[int, float],
                  span: list[Note]) -> tuple[list[Chord], tuple[str, ...]]:
    """Drop a chord whose extra tones over a smaller EXPLAINING chord are light stepwise decoration.

    A seventh (or an added root, as in F#h7 = A minor + F#) is dropped when a smaller chord also explains
    the span, the tones it adds carry less than `extra_tone_min_share` of the weighted mass (pedal
    included: it sounds), and every one of those notes steps to or from an adjacent note. A dominant
    seventh whose added tone is its ROOT is never dropped for the leading-tone triad: a sounding root
    makes V7, not vii-o (the rootless reading stays for a span where the root is silent)."""
    total = sum(pc_mass.values())
    kept: list[Chord] = []
    dropped: list[str] = []
    for big in found:
        light = total > 0 and any(
            small.pcs < big.pcs
            and not (big.quality == "dom7" and big.root in big.pcs - small.pcs)
            and sum(pc_mass.get(pc, 0.0) for pc in big.pcs - small.pcs) / total < ctx.params.extra_tone_min_share
            and _decorative(ctx, span, big.pcs - small.pcs)
            for small in found)
        if light:
            dropped.append(_label(big))
        else:
            kept.append(big)
    return kept, ((f"decoration_not_chord_tone:{'|'.join(dropped)}",) if dropped else ())


def _diatonic(chord: Chord, tonic: int, mode: str) -> bool:
    return all((pc - tonic) % 12 in _DIATONIC[mode] for pc in chord.pcs)  # lawcheck: L028 pitch-class interval fold


def _label(chord: Chord) -> str:
    return f"{PITCH_CLASS_NAMES[chord.root]}:{chord.quality}"


def _choose(ctx: Context, found: list[Chord], bass_pc: int, bar: int,
            pc_mass: dict[int, float], span: list[Note]) -> tuple[Chord, tuple[str, ...]]:
    """The best chord, with rivals inside the ambiguity margin flagged and the deciding rule named."""
    order = {q: i for i, (q, _o) in enumerate(_TEMPLATES)}
    found, pflags = _parsimonious(ctx, found, pc_mass, span)
    found = sorted(found, key=lambda c: (-c.score, c.root, order[c.quality]))
    best = found[0]
    rivals = [c for c in found if c.score >= best.score - ctx.params.ambiguity_margin - _TIE_EPS]
    if len(rivals) == 1:
        return best, pflags
    names = "|".join(_label(c) for c in rivals)
    _key, tonic, mode = ctx.key_of_bar[bar]
    steps: tuple[tuple[str, object], ...] = (
        ("bass_in_chord", lambda c: bass_pc in c.pcs), ("bass_root", lambda c: c.root == bass_pc),
        ("key", lambda c: _diatonic(c, tonic, mode)))
    pool = rivals
    for rule, test in steps:
        kept = [c for c in pool if test(c)]
        if kept and len(kept) < len(pool):
            pool = kept
        if len(pool) == 1:
            return pool[0], (f"tie:{rule}", f"rivals:{names}") + pflags
    top = [c for c in pool if c.score >= pool[0].score - _TIE_EPS]
    rule = "score" if len(top) == 1 else "template_order"
    return pool[0], (f"tie:{rule}", f"rivals:{names}") + pflags


def _read_span(ctx: Context, lo: Fraction, hi: Fraction, bar: int) -> SpanReading:
    span = _span_notes(ctx, lo, hi)
    if not span:
        return SpanReading(lo, hi, True, None, None, False, (), ())
    pedal_notes = [n for n in span if _is_pedal(ctx, n)]
    bass = min(pedal_notes or span, key=lambda n: (n.midi, n.onset))
    pedals = tuple(sorted({n.midi for n in span if _is_pedal(ctx, n)}))
    free = sorted((n for n in span if not _is_pedal(ctx, n) and n.onset >= lo), key=lambda n: n.onset)
    held = [n for n in span if not _is_pedal(ctx, n) and n.onset < lo]
    if not free and not held:
        return SpanReading(lo, hi, False, None, bass.midi, False, ("unexplained:pedal_only",), pedals)
    opening = sorted((n for n in span if n.onset >= lo), key=lambda n: n.onset)
    head_groups: list[list[Note]] = []
    for n in opening:
        if not head_groups or head_groups[-1][0].onset != n.onset:
            head_groups.append([])
        head_groups[-1].append(n)
    if not head_groups:
        head_groups = [held]
    found = [c for root in range(12) for quality, _o in _TEMPLATES
             if (c := _evaluate(ctx, span, head_groups, root, quality, lo, hi)) is not None]
    first = min(n.onset for n in span)
    late = bass.onset > max(first, lo)
    if not found:
        return SpanReading(lo, hi, False, None, bass.midi, late, ("unexplained",), pedals)
    pc_mass: dict[int, float] = defaultdict(float)
    for n in span:
        pc_mass[_pc(n.midi)] += _mass(n, lo, hi)
    chord, flags = _choose(ctx, found, _pc(bass.midi), bar, dict(pc_mass), span)
    if _weak_root_seventh(chord, span, bass):
        flags = flags + ("weak_root_seventh",)
    return SpanReading(lo, hi, False, chord, bass.midi, late, flags, pedals)


def _weak_root_seventh(chord: Chord, span: list[Note], bass: Note) -> bool:
    """The validation's main miss class: a minor/major/half-diminished seventh whose root sounds only off
    the beat and not as the bass -- often a triad plus a leapt or anticipating sixth (Em7 for G + E)."""
    if chord.quality not in ("minor7", "major7", "halfdim7") or _pc(bass.midi) == chord.root:
        return False
    return all(_strength(n) < _W_BEAT for n in span if _pc(n.midi) == chord.root)


@dataclass(frozen=True)
class BarReading:
    bar: int
    spans: tuple[SpanReading, ...]
    beats: tuple[tuple[int, int], ...]     # (first beat index, beat count) per span
    flags: tuple[str, ...]

    @property
    def explained(self) -> bool:
        return all(s.silent or s.chord is not None for s in self.spans)

    def roots(self) -> list[int]:
        """Runs of equal roots over the sounding spans (the keyboard clock's chord count)."""
        out: list[int] = []
        for s in self.spans:
            if s.chord is not None and (not out or out[-1] != s.chord.root):
                out.append(s.chord.root)
        return out


def _read_bar(ctx: Context, bar: int, cache: dict) -> BarReading:
    part = ctx.part
    start = part.bar_start(bar)
    levels = _levels(part)
    options = []
    for cuts in itertools.product((False, True), repeat=part.beats - 1):
        bounds = [0] + [i + 1 for i, c in enumerate(cuts) if c] + [part.beats]
        readings: list[SpanReading] = []
        for a, b in zip(bounds, bounds[1:]):
            if (a, b) not in cache:
                cache[(a, b)] = _read_span(ctx, start + a * part.beat, start + b * part.beat, bar)
            readings.append(cache[(a, b)])
        unexplained = [(a, b) for (a, b), r in zip(zip(bounds, bounds[1:]), readings)
                       if not r.silent and r.chord is None]
        if any(b - a > 1 for a, b in unexplained):
            continue
        sounding = [r for r in readings if not r.silent]
        change = sum(_weight(k * part.beat, levels) for k in bounds[1:-1])
        score = sum(float(r.hi - r.lo) * r.chord.score for r in sounding if r.chord is not None)
        key = (len(unexplained), len(sounding), -change, -score)
        options.append((key, bounds, readings))
    assert options, f"{part.work} bar {bar}: no segmentation (a single-beat span is always allowed)"
    options.sort(key=lambda o: o[0])
    best_key, bounds, readings = options[0]
    if ctx.params.split_gain is not None:
        best_key, bounds, readings = _split_by_gain(ctx, options)
    flags: tuple[str, ...] = ()
    if len(options) > 1:
        k2 = options[1][0]
        if k2[:3] == best_key[:3] and abs(k2[3] - best_key[3]) <= ctx.params.ambiguity_margin * float(part.bar_len):
            alt = "/".join(str(b) for b in options[1][1][1:-1])
            flags = (f"split_ambiguous:alt_cut_at_beats_{alt}",)
    spans = tuple(readings)
    beats = tuple((a, b - a) for a, b in zip(bounds, bounds[1:]))
    return BarReading(bar=bar, spans=spans, beats=beats, flags=flags)


def _split_by_gain(ctx: Context, options: list) -> tuple:
    """Sensitivity variant: add a chord while doing so raises the bar's mean score by `split_gain`."""
    clean = [o for o in options if o[0][0] == options[0][0][0]]
    best_per_count: dict[int, tuple] = {}
    for option in clean:
        best_per_count.setdefault(option[0][1], option)
    count = min(best_per_count)
    bar_len = float(ctx.part.bar_len)
    while count + 1 in best_per_count and (
            best_per_count[count][0][3] - best_per_count[count + 1][0][3]) / bar_len >= ctx.params.split_gain:
        count += 1
    return best_per_count[count]


def _reroot_dim7(bars: list[BarReading]) -> list[BarReading]:
    """A diminished seventh (a symmetric chord: its template root is arbitrary) takes as root the leading
    tone of the chord it resolves to, when that tone belongs to it. A diminished TRIAD keeps its root."""
    seq = [(i, j) for i, br in enumerate(bars) for j, s in enumerate(br.spans) if not s.silent]
    new_spans = [list(br.spans) for br in bars]
    for k, (i, j) in enumerate(seq[:-1]):
        s = new_spans[i][j]
        ni, nj = seq[k + 1]
        nxt = new_spans[ni][nj]
        if s.chord is None or s.chord.quality != "dim7" or nxt.chord is None:
            continue
        if nxt.chord.quality not in _TARGET_TYPE:
            continue
        target = (nxt.chord.root - 1) % 12
        if target in s.chord.pcs and target != s.chord.root:
            chord = replace(s.chord, root=target)
            new_spans[i][j] = replace(s, chord=chord, flags=s.flags + ("dim7_rerooted",))
    return [replace(br, spans=tuple(sp)) for br, sp in zip(bars, new_spans)]


def read_part(ctx: Context) -> list[BarReading]:
    bars = [_read_bar(ctx, bar, {}) for bar in range(ctx.part.bar_lo, ctx.part.bar_hi + 1)]
    return _reroot_dim7(bars)


# ----------------------------------------------------------------------------------------------
# Keys and labels
# ----------------------------------------------------------------------------------------------

def _key_areas(conn: sqlite3.Connection, movement: int, bars: range) -> dict[int, tuple[str, int, str]]:
    rows = conn.execute("SELECT bar_lo, bar_hi, key, mode FROM tKeyArea WHERE movement = ? ORDER BY bar_lo",
                        (movement,)).fetchall()
    out: dict[int, tuple[str, int, str]] = {}
    for lo, hi, key, mode in rows:
        for bar in range(int(lo), int(hi) + 1):
            out[bar] = (str(key), name_to_pc(str(key).split()[0]), str(mode))
    missing = [b for b in bars if b not in out]
    assert not missing, f"movement {movement}: tKeyArea covers no row for bars {missing[:5]}"
    return out


def _degree(root: int, quality: str | None, tonic: int, mode: str) -> str:
    step, acc = (_MAJOR_STEP if mode == "major" else _MINOR_STEP)[(root - tonic) % 12]
    numeral = _ROMAN[step]
    if quality is None:
        return acc + numeral
    return acc + (numeral.lower() if quality in _LOWER_CASE else numeral) + _SUFFIX[quality]


def _inversion(chord: Chord, bass_pc: int) -> int | None:
    """0 root, 1 third, 2 fifth, 3 seventh in the bass; None when the bass is not a chord tone."""
    offsets = sorted(_OFFSETS[chord.quality])
    interval = (bass_pc - chord.root) % 12
    return offsets.index(interval) if interval in offsets else None


# ----------------------------------------------------------------------------------------------
# Statistics
# ----------------------------------------------------------------------------------------------

def _share(part: float, whole: float) -> float:
    return round(part / whole, 3) if whole else 0.0


@dataclass(frozen=True)
class Run:
    """Consecutive sounding spans sharing a root, across bar lines."""
    root: int
    qualities: tuple[str, ...]
    bar_lo: int
    beat_lo: int
    whole: Fraction
    spans: tuple[tuple[int, SpanReading], ...]


def _runs(bars: list[BarReading]) -> list[Run | None]:
    """Root runs in order; an unexplained span is a None that breaks the sequence."""
    out: list[Run | None] = []
    for br in bars:
        for (first, _n), s in zip(br.beats, br.spans):
            if s.silent:
                continue
            if s.chord is None:
                out.append(None)
                continue
            last = out[-1] if out else None
            if last is not None and last.root == s.chord.root:
                out[-1] = replace(last, qualities=last.qualities + (s.chord.quality,),
                                  whole=last.whole + (s.hi - s.lo), spans=last.spans + ((br.bar, s),))
            else:
                out.append(Run(root=s.chord.root, qualities=(s.chord.quality,), bar_lo=br.bar,
                               beat_lo=first + 1, whole=s.hi - s.lo, spans=((br.bar, s),)))
    return out


def stat_clock(part: Part, bars: list[BarReading]) -> dict:
    explained = [b for b in bars if b.explained and any(not s.silent for s in b.spans)]
    kinds = Counter(min(len(b.roots()), 3) for b in explained)
    second = Counter()
    for b in explained:
        if len(b.roots()) == 2:
            idx = next(k for k, s in enumerate(b.spans) if s.chord is not None and s.chord.root == b.roots()[1])
            second[b.beats[idx][0] + 1] += 1
    n = len(explained)
    per_bar = [len(b.roots()) for b in explained]
    return {"metre": part.metre, "beat_unit_whole": str(part.beat), "bars": len(bars), "explained_bars": n,
            "unexplained_bars": len(bars) - n, "one": _share(kinds[1], n), "two": _share(kinds[2], n),
            "three_plus": _share(kinds[3], n),
            "mean_chords_per_bar": round(sum(per_bar) / n, 3) if n else 0.0,
            "second_chord_beat": dict(sorted(second.items())),
            "split_ambiguous_bars": sum(1 for b in bars if b.flags)}


def stat_runs(part: Part, runs: list[Run | None]) -> dict:
    real = [r for r in runs if r is not None]
    ordered = sorted(real, key=lambda r: (-r.whole, r.bar_lo))
    lengths = [r.whole / part.bar_len for r in real]
    total = sum(lengths) or Fraction(1)
    return {
        "runs": len(real),
        "longest": [{"bar_lo": r.bar_lo, "beat_lo": r.beat_lo, "bars": round(float(r.whole / part.bar_len), 3),
                     "root": PITCH_CLASS_NAMES[r.root], "qualities": sorted(set(r.qualities))}
                    for r in ordered[:_TOP_RUNS]],
        "time_share_in_runs_of_at_least": {f"{k}_bars": round(float(sum(x for x in lengths if x >= k) / total), 3)
                                           for k in _RUN_THRESHOLD_BARS},
        "median_run_bars": round(float(sorted(lengths)[len(lengths) // 2]), 3) if lengths else 0.0,
    }


def stat_held_across_barline(bars: list[BarReading]) -> dict:
    lines = held = 0
    for a, b in zip(bars, bars[1:]):
        la = [s for s in a.spans if not s.silent]
        fb = [s for s in b.spans if not s.silent]
        if not la or not fb or la[-1].chord is None or fb[0].chord is None:
            continue
        lines += 1
        held += la[-1].chord.root == fb[0].chord.root
    return {"bar_lines_read": lines, "chord_held_over": held, "share": _share(held, lines)}


def stat_motion(runs: list[Run | None]) -> dict:
    motion = Counter()
    for a, b in zip(runs, runs[1:]):
        if a is None or b is None:
            continue
        motion[_MOTION[(b.root - a.root) % 12]] += 1
    n = sum(motion.values())
    return {"moves": n, "counts": dict(sorted(motion.items())),
            "shares": {k: _share(v, n) for k, v in sorted(motion.items())},
            "falling_fifth_share": _share(motion["fifth_down"], n)}


def stat_quality(runs: list[Run | None], bars: list[BarReading]) -> dict:
    count = Counter()
    dur = Counter()
    for br in bars:
        for s in br.spans:
            if s.chord is not None:
                count[s.chord.quality] += 1
                dur[s.chord.quality] += float(s.hi - s.lo)
    n, t = sum(count.values()), sum(dur.values())
    return {"spans": n, "count": dict(sorted(count.items())),
            "time_share": {k: _share(v, t) for k, v in sorted(dur.items())},
            "seventh_time_share": _share(sum(v for k, v in dur.items() if k in _SEVENTHS), t),
            "dim7_spans": count["dim7"],
            "weak_root_seventh_spans": sum(1 for br in bars for sp in br.spans if "weak_root_seventh" in sp.flags),
            "weak_root_seventh_time_share": _share(sum(float(sp.hi - sp.lo) for br in bars for sp in br.spans
                                                       if "weak_root_seventh" in sp.flags), t)}


def _function(a: Run, b: Run | None, tonic: int, mode: str) -> tuple[str, int] | None:
    """(class, target root) for a dominant- or leading-tone-type chord, or None when it is neither."""
    qa = a.qualities[-1]
    diatonic = _DIATONIC[mode]
    if qa in _DOMINANT_TYPE:
        chromatic = (a.root + 4 - tonic) % 12 not in diatonic or (
            qa == "dom7" and (a.root + 10 - tonic) % 12 not in diatonic)
        target = (a.root + 5) % 12
    elif qa in _LEADING_TYPE:
        chromatic = (a.root - tonic) % 12 not in diatonic
        target = (a.root + 1) % 12
    else:
        return None
    resolves = b is not None and b.root == target and b.qualities[0] in _TARGET_TYPE
    if resolves and target == tonic:
        return "to_tonic", target
    if resolves and chromatic:
        return "applied_chromatic", target
    if resolves:
        return "diatonic_resolution", target
    if chromatic and qa != "major":
        return "chromatic_unresolved", target
    if chromatic:
        return "chromatic_major_unresolved", target
    return None


def stat_applied(runs: list[Run | None], home: tuple[int, str], key_of_bar: dict) -> dict:
    out: dict = {}
    for frame in ("home", "local"):
        classes = Counter()
        targets = Counter()
        family = Counter()
        for a, b in zip(runs, runs[1:] + [None]):
            if a is None:
                continue
            tonic, mode = home if frame == "home" else key_of_bar[a.bar_lo][1:]
            got = _function(a, b, tonic, mode)
            if got is None:
                continue
            cls, target = got
            classes[cls] += 1
            if cls == "applied_chromatic":
                targets[_degree(target, None, tonic, mode)] += 1
                family["dominant_type" if a.qualities[-1] in _DOMINANT_TYPE else "leading_tone_type"] += 1
        out[frame] = {"classes": dict(sorted(classes.items())),
                      "applied_target_degrees": dict(targets.most_common()),
                      "applied_by_family": dict(sorted(family.items()))}
    return out


def stat_degrees(bars: list[BarReading], home: tuple[int, str], key_of_bar: dict) -> dict:
    tonic, mode = home
    root_time = Counter()
    label_count = Counter()
    fit = Counter()
    total = 0.0
    for br in bars:
        for s in br.spans:
            if s.chord is None:
                continue
            w = float(s.hi - s.lo)
            total += w
            root_time[_degree(s.chord.root, None, tonic, mode)] += w
            label_count[_degree(s.chord.root, s.chord.quality, tonic, mode)] += 1
            _k, lt, lm = key_of_bar[br.bar]
            fit["diatonic_to_home"] += w * _diatonic(s.chord, tonic, mode)
            fit["diatonic_to_tkeyarea"] += w * _diatonic(s.chord, lt, lm)
    return {"root_degree_time_share": {k: _share(v, total) for k, v in root_time.most_common()},
            "label_count_top": dict(label_count.most_common(12)),
            "chord_time_diatonic_share": {k: _share(v, total) for k, v in sorted(fit.items())}}


def stat_hold(part: Part, bars: list[BarReading]) -> dict:
    """Keyboard-clock correlate: one-chord share of bars whose FIRST root falls a fifth into the next bar."""
    hold = defaultdict(Counter)
    by_bar = {b.bar: b for b in bars if b.explained and b.roots()}
    for bar, br in by_bar.items():
        nxt = by_bar.get(bar + 1)
        if nxt is None:
            continue
        cls = "falling_fifth" if (nxt.roots()[0] - br.roots()[0]) % 12 == 5 else "other"  # lawcheck: L028 root interval fold
        hold[cls]["bars"] += 1
        hold[cls]["one"] += len(br.roots()) == 1
    return {k: {"bars": v["bars"], "one": _share(v["one"], v["bars"])} for k, v in sorted(hold.items())}


def stat_pedals(part: Part, pedals: list[Pedal], bars: list[BarReading], home: tuple[int, str],
                key_of_bar: dict) -> dict:
    tonic, mode = home
    rows = []
    inside_bars = set()
    for p in pedals:
        seq: list[str] = []
        roots: list[int] = []
        against = total = 0.0
        for br in bars:
            if not p.bar_lo <= br.bar <= p.bar_hi:
                continue
            inside_bars.add(br.bar)
            for s in br.spans:
                if s.chord is None:
                    continue
                w = float(s.hi - s.lo)
                total += w
                against += w * (_pc(p.midi) not in s.chord.pcs)
                if not roots or roots[-1] != s.chord.root:
                    roots.append(s.chord.root)
                    seq.append(_degree(s.chord.root, s.chord.quality, tonic, mode))
        _k, lt, lm = key_of_bar[p.bar_lo]
        rows.append({"pitch": pitch_name(p.midi), "bars": [p.bar_lo, p.bar_hi], "length_bars": p.bar_hi - p.bar_lo + 1,
                     "at": round((p.bar_lo - part.bar_lo) / (part.bar_hi - part.bar_lo + 1), 3),
                     "kind": p.kind, "pedal_degree_home": _degree(_pc(p.midi), None, tonic, mode),
                     "pedal_degree_tkeyarea": _degree(_pc(p.midi), None, lt, lm),
                     "chords": seq, "distinct_roots": len(set(roots)),
                     "chord_time_not_containing_pedal": _share(against, total)})
    moving = [r for r in rows if r["distinct_roots"] >= 2]
    ex = [b for b in bars if b.explained and b.roots()]
    cpb_in = [len(b.roots()) for b in ex if b.bar in inside_bars]
    cpb_out = [len(b.roots()) for b in ex if b.bar not in inside_bars]
    return {"stretches": rows, "stretches_with_harmonic_motion": len(moving),
            "mean_chords_per_bar_inside_pedals": round(sum(cpb_in) / len(cpb_in), 3) if cpb_in else None,
            "mean_chords_per_bar_outside_pedals": round(sum(cpb_out) / len(cpb_out), 3) if cpb_out else None}


def _grid(part: Part, bars: list[BarReading], home: tuple[int, str], key_of_bar: dict) -> list[list]:
    tonic, mode = home
    rows = []
    for br in bars:
        for (first, count), s in zip(br.beats, br.spans):
            if s.silent:
                continue
            key, lt, lm = key_of_bar[br.bar]
            flags = list(s.flags) + list(br.flags)
            if s.pedal_midis:
                flags.append("pedal:" + "+".join(pitch_name(m) for m in s.pedal_midis))
            if s.bass_late:
                flags.append("bass_not_on_onset")
            if s.chord is None:
                rows.append([br.bar, first + 1, count, float((s.hi - s.lo)), None, None, None,
                             s.bass_midi % 12 if s.bass_midi is not None else None,
                             pitch_name(s.bass_midi) if s.bass_midi is not None else None, key, None, None, None,
                             None, ";".join(flags)])
                continue
            c = s.chord
            inv = _inversion(c, s.bass_midi % 12)
            if inv is None:
                flags.append("bass_not_chord_tone")
            rows.append([br.bar, first + 1, count, float(s.hi - s.lo), c.root, PITCH_CLASS_NAMES[c.root], c.quality,
                         s.bass_midi % 12, pitch_name(s.bass_midi), key, _degree(c.root, c.quality, lt, lm),
                         _degree(c.root, c.quality, tonic, mode), inv, round(c.score, 3), ";".join(flags)])
    return rows


# ----------------------------------------------------------------------------------------------
# Validation
# ----------------------------------------------------------------------------------------------

def _accepts(expected: tuple[str, ...], root: int, qualities: tuple[str, ...]) -> bool:
    for item in expected:
        name, quality = item.split(":")
        exp_root = name_to_pc(name)
        if quality == "dim7" and "dim7" in qualities:
            if (root - exp_root) % 3 == 0:  # lawcheck: L028 a dim7 repeats every minor third
                return True
            continue
        if root == exp_root and quality in qualities:
            return True
    return False


def validate_hand(readings: dict[str, list[BarReading]], table: tuple) -> dict:
    rows = []
    agree = root_agree = 0
    for number, bar, notes, expected in table:
        br = next(b for b in readings[f"BWV {number}"] if b.bar == bar)
        runs: list[tuple[int, tuple[str, ...]]] = []
        for s in br.spans:
            if s.chord is None:
                continue
            if runs and runs[-1][0] == s.chord.root:
                runs[-1] = (runs[-1][0], runs[-1][1] + (s.chord.quality,))
            else:
                runs.append((s.chord.root, (s.chord.quality,)))
        ok = br.explained and len(runs) == len(expected) and all(
            _accepts(e, r, q) for e, (r, q) in zip(expected, runs))
        root_ok = br.explained and len(runs) == len(expected) and all(
            any(r == name_to_pc(item.split(":")[0]) or ("dim7" in item and "dim7" in q and
                                                        (r - name_to_pc(item.split(":")[0])) % 3 == 0)
                for item in e) for e, (r, q) in zip(expected, runs))
        agree += ok
        root_agree += root_ok
        read = [f"{PITCH_CLASS_NAMES[r]}:{'/'.join(dict.fromkeys(q))}" for r, q in runs]
        if not br.explained:
            read.append("UNEXPLAINED")
        bass = [pitch_name(s.bass_midi) for s in br.spans if s.chord is not None]
        rows.append({"work": f"BWV {number}", "bar": bar, "notes": notes,
                     "expected": [" or ".join(e) for e in expected], "read": read, "bass": bass,
                     "agree": bool(ok), "root_agree": bool(root_ok)})
    return {"bars": len(rows), "agree": agree, "root_agree": root_agree, "rows": rows}


def validate_tharmony(conn: sqlite3.Connection, part: Part, bars: list[BarReading]) -> dict:
    grid = movement_grid(conn, part.movement)
    rows = conn.execute("SELECT onset, span, root_pc, quality FROM tHarmony WHERE movement = ? ORDER BY onset",
                        (part.movement,)).fetchall()
    spans = [s for b in bars for s in b.spans if s.chord is not None]
    compared = root_ok = both_ok = 0
    disagreements = []
    for onset, span, root, quality in rows:
        lo = Fraction(onset).limit_denominator(_TIME_GRID)
        hi = lo + Fraction(span).limit_denominator(_TIME_GRID)
        bar = bar_and_beat(offset=lo, metre=grid.metre)[0]
        if not part.bar_lo <= bar <= part.bar_hi:
            continue
        overlap = defaultdict(Fraction)
        for s in spans:
            ov = min(hi, s.hi) - max(lo, s.lo)
            if ov > 0:
                overlap[(s.chord.root, s.chord.quality)] += ov
        compared += 1
        if not overlap:
            disagreements.append({"bar": bar, "tharmony": f"{PITCH_CLASS_NAMES[root]}:{quality}", "reader": None})
            continue
        mine = max(overlap.items(), key=lambda kv: (kv[1], -kv[0][0]))[0]
        root_ok += mine[0] == int(root)
        both_ok += mine == (int(root), str(quality))
        if mine[0] != int(root):
            disagreements.append({"bar": bar, "tharmony": f"{PITCH_CLASS_NAMES[root]}:{quality}",
                                  "reader": f"{PITCH_CLASS_NAMES[mine[0]]}:{mine[1]}"})
    return {"tharmony_spans": compared, "root_agree": root_ok, "root_and_quality_agree": both_ok,
            "root_disagreements": disagreements}


# ----------------------------------------------------------------------------------------------
# Driver
# ----------------------------------------------------------------------------------------------

def _context(conn: sqlite3.Connection, part: Part, notes: list[Note], params: Params) -> tuple[Context, list[Pedal]]:
    groups: list[list[Note]] = []
    for n in notes:
        if not groups or groups[-1][0].onset != n.onset:
            groups.append([])
        groups[-1].append(n)
    pedals = _pedals(part, notes, params)
    pedal_of_bar: dict[int, set[int]] = defaultdict(set)
    for p in pedals:
        if p.kind != "bass":
            continue
        for bar in range(p.bar_lo, p.bar_hi + 1):
            pedal_of_bar[bar].add(p.midi)
    ctx = Context(part=part, notes=notes, onsets=[n.onset for n in notes], groups=groups,
                  pedal_of_bar={b: frozenset(v) for b, v in pedal_of_bar.items()},
                  key_of_bar=_key_areas(conn, part.movement, range(part.bar_lo, part.bar_hi + 1)),
                  params=params, max_dur=max(n.end - n.onset for n in notes))
    return ctx, pedals


def _label_of(part: Part) -> str:
    return part.work if part.name == "whole" else f"{part.work} {part.name}"


def measure(conn: sqlite3.Connection, numbers: dict[str, int], params: Params, full: bool) -> dict:
    out: dict = {}
    for number, movement in numbers.items():
        parts, raw = _parts(conn, number, movement)
        notes = _notes(parts, raw)
        home = home_key(conn, movement)
        assert home is not None, f"BWV {number}: the catalogue states no home key"
        for part in parts:
            ctx, pedals = _context(conn, part, notes, params)
            bars = read_part(ctx)
            runs = _runs(bars)
            block: dict = {"movement": movement, "metre": part.metre, "bars": [part.bar_lo, part.bar_hi],
                           "home_key": f"{PITCH_CLASS_NAMES[home[0]]} {home[1]}",
                           "clock": stat_clock(part, bars), "motion": stat_motion(runs)}
            if full:
                block.update({"hold": stat_hold(part, bars), "runs": stat_runs(part, runs),
                              "held_across_barline": stat_held_across_barline(bars),
                              "quality": stat_quality(runs, bars),
                              "applied": stat_applied(runs, home, ctx.key_of_bar),
                              "degrees": stat_degrees(bars, home, ctx.key_of_bar),
                              "pedals": stat_pedals(part, pedals, bars, home, ctx.key_of_bar),
                              "tharmony_crosscheck": validate_tharmony(conn, part, bars),
                              "grid_columns": ["bar", "beat_lo", "beats", "whole_notes", "root_pc", "root",
                                               "quality", "bass_pc", "bass", "tkeyarea_key", "degree_tkeyarea",
                                               "degree_home", "inversion", "score", "flags"],
                              "grid": _grid(part, bars, home, ctx.key_of_bar)})
            block["_bars"] = bars
            out[_label_of(part)] = block
    return out


def _keyboard_reference() -> dict:
    raw = yaml.safe_load(_KEYBOARD_CLOCK.read_text(encoding="utf-8"))
    out: dict = {"source": "data/mined/_corpus/half_bar_clock.yaml (91 keyboard preludes, tHarmony beat reading, "
                           "frozen 2026-08-03 corpus; read, not re-mined)"}
    for pop in ("all", "swap_dialogue"):
        out[pop] = {m: {k: raw[pop]["clock"][m][k] for k in ("named", "one", "two", "three_plus")}
                    for m in ("4/4", "3/4", "3/8", "12/8") if m in raw[pop]["clock"]}
        out[pop]["hold"] = raw[pop]["hold"]
    return out


def _summary(cello: dict) -> dict:
    by_metre: dict = defaultdict(dict)
    for label, block in cello.items():
        c = block["clock"]
        by_metre[block["metre"]][label] = {"one": c["one"], "two": c["two"], "three_plus": c["three_plus"],
                                           "mean": c["mean_chords_per_bar"], "unexplained_bars": c["unexplained_bars"],
                                           "falling_fifth_share": block["motion"]["falling_fifth_share"]}
    return dict(by_metre)


def _sensitivity(conn: sqlite3.Connection, numbers: dict[str, int]) -> dict:
    out: dict = {}
    for name, params in _VARIANTS.items():
        got = measure(conn, numbers, params, full=False)
        out[name] = {label: {"one": b["clock"]["one"], "mean": b["clock"]["mean_chords_per_bar"],
                             "unexplained_bars": b["clock"]["unexplained_bars"],
                             "falling_fifth_share": b["motion"]["falling_fifth_share"]}
                     for label, b in got.items()}
    return out


def _strip(blocks: dict) -> dict:
    return {k: {kk: vv for kk, vv in v.items() if kk != "_bars"} for k, v in blocks.items()}


_HEADER: str = """\
# IMPLIED HARMONY of Bach's solo-cello preludes (BWV 1007-1012, movement 1) and their harmonic clock.
# Measured by tools/research/mine_cello_prelude_harmony.py from corpus/canonical.db (never the .note files).
# The reader is a single-line chord reader (method in the tool docstring): per bar, the
# fewest chords whose templates explain every note as a chord tone, a pedal, or a stepwise and
# forward-resolving non-chord tone. Bars 1-based; `at` fractions are (bar - first bar) / bars.
# Grid rows: `beat_lo`/`beats` count the part's beat (quarter in 4/4 and 3/4, dotted quarter in 12/8,
# eighth in 3/8); root/bass pitch classes 0-11 (C=0) with sharp names. Chords per bar = runs of equal roots
# within a bar. Degrees: roman numeral on the key's major / natural-minor
# scale with b/# for chromatic roots, cased by quality, suffix o dim, o7 dim7, h7 half-dim7, 7 dom7/minor7,
# M7 major7, + augmented. `degree_tkeyarea` reads the corpus tKeyArea key of the bar; `degree_home` the
# catalogue key. BWV 1011 is measured as two parts (intro 4/4 bars 1-26, fugue 3/8 bars 27-223).
# BWV 1006/1 (solo violin) is a comparator; BWV 846/1 a reader check. n = 6: per-prelude values first.
# Regenerate: .venv\\Scripts\\python.exe tools\\research\\mine_cello_prelude_harmony.py --db <main>\\corpus\\canonical.db
"""


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", type=Path, required=True)
    args = ap.parse_args(argv)
    assert args.db.is_file(), f"corpus DB not found: {args.db} (it lives in the main checkout's corpus/)"
    conn = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
    require_current_interpret(conn, str(args.db))
    cello_ids = _select(conn, _CELLO)
    comparator_ids = _select(conn, _COMPARATOR)
    check_ids = _select(conn, _READER_CHECK)
    params = Params()
    cello = measure(conn, cello_ids, params, full=True)
    comparator = measure(conn, comparator_ids, params, full=True)
    check = measure(conn, check_ids, params, full=True)
    by_work = {k: v["_bars"] for k, v in cello.items()} | {
        "BWV 1011": cello["BWV 1011 intro"]["_bars"] + cello["BWV 1011 fugue"]["_bars"]}
    hand = {"calibration_1": validate_hand(by_work, _HAND),
            "calibration_2": validate_hand(by_work, _CALIBRATION_2),
            "holdout_1": validate_hand(by_work, _HOLDOUT_1)
            | {"agree_before_post_holdout_fix": _HOLDOUT_BEFORE_FIX[0]},
            "holdout_2_clean": validate_hand(by_work, _HOLDOUT_2)
            | {"agree_before_post_holdout_fixes": _HOLDOUT_2_BEFORE_POST_FIXES[0],
               "root_agree_before_post_holdout_fixes": _HOLDOUT_2_BEFORE_POST_FIXES[1]},
            "holdout_3_clean": validate_hand(by_work, _HOLDOUT_3)}
    stamp = to_json(stamp_of(conn, str(args.db)))
    slice_block = {"catalog": _CATALOG, "numbers": list(_CELLO), "ordinal": _ORDINAL, "preferred": 1,
                   "query": _SELECT_SQL}
    doc = {
        "meta": {"slice": slice_block, "movements": {f"BWV {k}": v for k, v in cello_ids.items()},
                 "comparator": {f"BWV {k}": v for k, v in comparator_ids.items()},
                 "reader_check": {f"BWV {k}": v for k, v in check_ids.items()},
                 "corpus": stamp, "interpret_version": INTERPRET_VERSION,
                 "parameters": {k: round(v, 3) if isinstance(v, float) else v
                                for k, v in vars(params).items()}},
        "validation": {"hand_read_bars": hand},
        "summary_by_metre": _summary(_strip(cello)),
        "keyboard_reference": _keyboard_reference(),
        "sensitivity": _sensitivity(conn, cello_ids),
        "parts": _strip(cello),
        "comparator": _strip(comparator),
        "reader_check": {k: {kk: vv for kk, vv in v.items() if kk not in ("grid", "grid_columns")}
                         for k, v in _strip(check).items()},
    }
    conn.close()
    _OUT_DIR.mkdir(parents=True, exist_ok=True)
    (_OUT_DIR / _OUT_YAML).write_text(
        _HEADER + yaml.safe_dump(doc, sort_keys=False, default_flow_style=None, width=140, allow_unicode=False),
        encoding="utf-8")
    provenance = {"slice": {"name": "cello_preludes", **slice_block},
                  "movements": sorted(cello_ids.values()),
                  "movement_by_work": {f"BWV {k}": v for k, v in cello_ids.items()},
                  "comparators": {f"BWV {k}": v for k, v in comparator_ids.items()},
                  "corpus": stamp, "interpret_version": INTERPRET_VERSION}
    (_OUT_DIR / _OUT_PROVENANCE).write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    for name, block in hand.items():
        print(f"hand-read {name} bars: {block['agree']}/{block['bars']} agree, roots {block['root_agree']}")
    for label, block in _strip(cello).items():
        c = block["clock"]
        print(f"{label:18s} {c['metre']:5s} bars {c['bars']:3d} unexpl {c['unexplained_bars']:3d} "
              f"one {c['one']:.3f} two {c['two']:.3f} 3+ {c['three_plus']:.3f} mean {c['mean_chords_per_bar']:.2f} "
              f"ff {block['motion']['falling_fifth_share']:.3f}")
    print(f"wrote {_OUT_DIR / _OUT_YAML} and {_OUT_PROVENANCE}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
