# lawcheck: M008 measurement tool, one function per statistic
r"""Measure HARMONIC CHAINS, TWO-CHORD BARS and the CHORD-TO-CHORD GRAMMAR of Bach's cello preludes (S2).

    .venv\Scripts\python.exe tools\research\mine_cello_prelude_chains.py --db D:\projects\serenda\corpus\canonical.db

Writes data/mined/cello_preludes/chains.yaml. A measurement, never a gate: exit code 0.
Design gaps served: G2 (harmonic chains as a layer) and G4 (where the two-chord bars fall) of
docs/Tier3_Design/cello_prelude.md, plus the degree grammar a single-line planner walks.

POPULATION. The PREFERRED movement 1 of BWV 1007, 1008, 1009 (the family, operator ruling R1),
selected by catalogue (tMovement -> tFile -> tWork), never by id; BWV 1010, 1011's intro and 1012
are measured by the same code and reported apart, never pooled into the family. A PART is a METRE
SEGMENT, so BWV 1011 is measured over its 4/4 intro (bars 1-26) and not the fugue that follows.
Bars are 1-based; a POSITION is (bar - 1) / bars.

TWO ROOT GRIDS, KEPT APART ON PURPOSE. `_HAND_ROOTS` holds the family's three, hand-read and verified
by a musician. `_READ_ROOTS` holds the other three, MACHINE-READ (2026-09-20) from the notes with the
M2 grid visible, to the same functional convention, each position flagged `firm` or `open`. They are
published as `validation.hand_roots` and `validation.read_roots` and are never merged: a later reader
must be able to tell which grids a musician checked.

INPUTS (reused, never re-derived: A007). Each is asserted to carry this DB's corpus stamp, interpret
version (where it records one) and the movement ids of this catalogue query; the sha256 of each file
read is written into the header, so a later repair of an input is visible:
  * the CHORD GRID, data/mined/cello_preludes/implied_harmony.yaml (M2): one row per explained span --
    bar, first beat, beats, root, quality, bass, inversion; a row with no root is UNEXPLAINED;
  * the KEY REGIONS, CADENCES, TONICISATIONS, HALF CADENCES, PEDALS, PHASES, APEX, HARMONIC SEQUENCES,
    data/mined/cello_preludes/arc.yaml (M1);
  * the per-window BASS series, data/mined/cello_preludes/strands.yaml (M3, `chord_window_series`: one
    row per M2 grid span, the window's lowest pitch and its chord function);
  * the FIGURE TILES (exact / shape ids per tile), melodic SEQUENCES and RETURNS,
    data/mined/cello_preludes/figures.yaml (M4).
  * the notes themselves only to print, beside each hand verdict, the bar that was read.

METHOD.
  * CHORD RUNS. Consecutive grid spans with one ROOT merge into a run (the M2 / M1 convention: a
    quality change on one root is one chord); an unexplained span breaks the run sequence.
  * LOCAL KEY of a span = the M1 key region holding its bar. DEGREE TOKEN = the root's degree in that
    key (`journey_mine.roman`, the corpus degree fold), upper case for major / dom7 / major7, lower for
    minor / minor7, lower + 'o' for the diminished family; the LABEL adds the seventh suffix.
  * ROOT MOTION of a link between two runs, by semitones up mod 12: 1-2 rising step, 3-4 rising third,
    5 falling fifth, 7 rising fifth, 8-9 falling third, 10-11 falling step. A TRITONE (6) is a fifth
    only when it is the diatonic diminished fifth of either chord's key region: in major IV->vii
    falling, vii->IV rising; in minor VI->ii falling, ii->VI rising. Any other tritone breaks.
  * CHAIN = a maximal run of >= 3 successive links of one class (>= 4 chords). Per chain: bars,
    positions, length in chords and in bars, the keys crossed, each chord's degree label, quality and
    M2 inversion; DIATONIC STATUS per chord (every chord pitch class inside the local key's major scale,
    or natural-plus-harmonic minor, else chromatic: an APPLIED DOMINANT when it is major / dom7 and the
    next run's root lies a fifth below, an APPLIED LEADING-TONE chord when diminished-type and the next
    root lies a semitone above, else CHROMATIC OTHER); the SEVENTH PATTERN (every chord / none /
    strictly alternating / mixed); the BASS behaviour from M3's window lowest pitch at each run's first
    window (HELD PEDAL: one pitch over every link; MOSTLY PEDAL: the same pitch over more than half;
    ROOT: the bass is the root in at least half the chords; INVERSION STEPWISE: the bass moves by a
    step in at least half the links; else MIXED; every count is written); M1 bass pedals overlapping;
    the FIGURE behaviour per link from M4's tiles: the last N tiles of the leaving run against the
    first N of the arriving run (N the smaller tile count), each pair EXACT (one exact id: M4's exact
    id is transposition-invariant, so this is an exact transposition), REFIT (one shape id), or NEW
    SHAPE; runs holding no tile start count NO TILE; the same at LAG 2 (a chord against the chord two
    on, which finds a two-chord leg); M4 melodic sequences and M1 harmonic sequences
    overlapping. COVERAGE: bars from each chain's first to last bar, per prelude and per class.
  * FUNCTIONAL-ROOT VARIANT (sensitivity): M2 roots a diminished seventh on its leading tone and a diminished
    triad on its template root, so G#o7 -> Am reads as a rising step. In the variant a diminished-family span
    that holds the leading tone of the next different root, every tone inside that root's rootless dominant
    ninth, takes the dominant's root (G#o7 before A is E); chains, coverage and link shares are re-measured.
  * PERIOD-2 RUNS (hand roots only; M1's harmonic_sequences carries M2's): maximal runs of >= 4 links
    alternating two different chain classes (a step up then a fifth down, repeated).
  * DOWNBEAT CHAINS (secondary): the same chains over the chord sounding at each bar's first beat,
    one per bar, equal roots merged -- what a bar-level plan sees when a bar's second chord is ignored.
  * TWO-CHORD BARS: bars with >= 2 root runs among their spans (M2's clock); bars holding an unexplained
    span are left out of the clock and listed apart. Per bar: the beat of each change, the chords as
    local-key labels, and CONTEXT: a graded cadence (M1 grade cadence or strong), a half cadence or a
    tonicisation arrives within 1 bar; inside a chain; the first or last bar of an M1 phase (the part's
    own ends excluded); inside the apex dominant-pedal block; inside the close phase; inside M4 restated
    material (a melodic sequence, a passage return, an echo pair). Each context's BASELINE is the share
    of all clock bars carrying it.
  * TRANSITION GRAMMAR: spans merged by equal (degree token, key region); counts of token -> token
    transitions, per prelude and pooled over the family, kept apart by the MODE of the leaving chord's key
    region (a major-key "VI" and a minor-key "VI" are different chords); a transition whose two chords lie
    in different regions is counted and tagged (each chord keeps its own local key). The same on the HAND
    roots (root degree numerals only: the hand table reads no quality, so no case). SEVENTHS AND INVERSIONS per token:
    runs, runs holding a seventh quality, the M2 inversion of the run's first span; the root motion
    leaving a seventh chord.
  * PHASE TYPES from M1 phases: bars of the APEX BLOCK (the home-V bass pedal of >= 3 bars under
    changing harmony that holds the apex bar) are PEDAL BLOCK; otherwise the first phase is OPENING,
    the last CLOSE, a phase starting at or after the start of the final home region HOME STRETCH, and
    every other phase EXCURSION. DEGREE DISTRIBUTION per type: span counts and chord-time shares (M2), and
    the hand roots' chord-time shares split bar by bar.

VALIDATION. A ROOT SEQUENCE of every chord change in each prelude (below), scored root by
root against M2 and the variant (at each grid change, primary reading and either reading; and at each M2
root change, whether the grid root differs), with chains, bass, figures, period-2 runs, two-chord bars and
their contexts, transitions and phase-type degrees re-measured on those roots (chains also on the
alternative readings, all alternatives taken at once). The MACHINE-READ three carry, beside that, a FLAG
CENSUS: how many positions are firm, how many open, and -- the number that decides where a musician's time
goes -- how many OPEN readings a period-2 run walks through. Also: hand readings of chain links and of every two-chord bar in BWV 1007, 1008 and 1009,
made from the notes with the M2 grid visible (NOT blind), each scored against the measurement with the
bar's notes printed beside it; the hand-found two-chord bars M2 misses; a cross-check of M1's period-1
harmonic sequences against the falling-fifth chains.

Deterministic: no RNG, sorted iteration, exact Fractions for time.
"""
from __future__ import annotations

import argparse
import hashlib
import sqlite3
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from analysis.harmony.journey_mine import parse_key, roman
from analysis.io.canonical_reader import load_movement
from analysis.io.corpus_provenance import require_current_interpret, stamp_of, to_json
from common.constants import PIECE_STEP_MAX_SEMITONES, PITCH_CLASS_NAMES
from corpus.tools.canonical.canonical_interpret import INTERPRET_VERSION
from corpus.tools.canonical.decorate_music import name_to_pc
from theory.chord_spelling import QUALITY_OFFSETS, SEVENTH_QUALITIES
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_HARMONIC_ST, MINOR_SCALE_ST
from theory.root_motion import LINK_CLASSES, TRITONE, class_by_semitones, link_class

_REPO: Path = Path(__file__).resolve().parents[2]
_DATA: Path = _REPO / "data" / "mined" / "cello_preludes"
_OUT: Path = _DATA / "chains.yaml"
_INPUTS: dict[str, Path] = {"implied_harmony": _DATA / "implied_harmony.yaml", "arc": _DATA / "arc.yaml",
                            "strands": _DATA / "strands.yaml", "figures": _DATA / "figures.yaml"}

_CATALOG: str = "BWV"
_ORDINAL: int = 1
_FAMILY: tuple[str, ...] = ("1007", "1008", "1009")     # hand-read roots, verified by a musician
_READ: tuple[str, ...] = ("1010", "1011", "1012")       # machine-read roots (_READ_ROOTS), never pooled
_PART_LABEL: dict[str, str] = {"1011": "BWV 1011 intro"}  # a part is a METRE SEGMENT; 1011 has two
_SELECT_SQL: str = (
    "SELECT m.ID, w.catalog_number FROM tMovement m JOIN tFile f ON f.ID = m.file "
    "JOIN tWork w ON w.ID = f.work WHERE m.preferred = 1 AND w.catalog = ? AND m.ordinal = ? "
    "AND w.catalog_number = ?")

_PC: int = len(PITCH_CLASS_NAMES)
_TIME_GRID: int = 7680               # the corpus grids are dyadic at ppq 384 and 480; 7680 holds both exactly
_MIN_LINKS: int = 3                  # a chain is >= 3 successive links of one class
_MIN_ALTERNATING_LINKS: int = 4      # a period-2 run alternates two classes over >= 4 links
_CONTEXT_REACH_BARS: int = 1         # a cadence / tonicisation "near" a bar lies within this many bars
_ROUND: int = 3
# The root-motion classes are ONE definition in src/theory/root_motion.py, shared with the solo line's
# walk, which holds these same classes at a model's bars (cello_prelude.md S8.11).
_CLASSES: tuple[str, ...] = LINK_CLASSES
_TRITONE: str = TRITONE
_APPLIED_DOMINANT_MOTION: int = 5    # semitones up to the next root: a fifth below
_APPLIED_LEADING_MOTION: int = 1     # semitones up to the next root: a semitone above
_LEADING_TONE_BELOW: int = 1         # a root's leading tone lies a semitone below it
_DOMINANT_ABOVE: int = 7             # a root's dominant lies a fifth above it
# The rootless dominant ninth of a root X, above X: leading tone, 2nd, 4th, flat 6th (the b9), 6th (the 9).
_ROOTLESS_DOMINANT_OF_NEXT: tuple[int, ...] = (11, 2, 5, 8, 9)

_UPPER: frozenset[str] = frozenset({"major", "dom7", "major7"})
_DIM_TYPE: frozenset[str] = frozenset({"diminished", "dim7", "halfdim7"})
_DOMINANT_TYPE: frozenset[str] = frozenset({"major", "dom7"})
_SUFFIX: dict[str, str] = {"major": "", "minor": "", "diminished": "o", "dom7": "7", "minor7": "7",
                           "halfdim7": "h7", "dim7": "o7", "major7": "M7", "augmented": "+"}
_INVERSION: dict[int | None, str] = {0: "root", 1: "first", 2: "second", 3: "third", None: "bass_not_chord_tone"}
_DIATONIC: dict[str, frozenset[int]] = {
    "major": frozenset(MAJOR_SCALE_ST), "minor": frozenset(MINOR_SCALE_ST) | frozenset(MINOR_HARMONIC_ST)}
_GRADED: frozenset[str] = frozenset({"cadence", "strong"})
_HOME_V: str = "V"
_BLOCK_MIN_BARS: int = 3
_PHASE_TYPES: tuple[str, ...] = ("opening", "excursion", "home_stretch", "pedal_block", "close")
_CONTEXTS: tuple[str, ...] = ("near_graded_cadence", "near_half_cadence", "near_tonicisation", "in_chain",
                              "phase_boundary", "pedal_block", "close", "restated_material")


# ----------------------------------------------------------------------------------------------
# HAND READINGS (made from the notes with the M2 grid visible; see the module docstring).
# ----------------------------------------------------------------------------------------------

# Chain links: (work, 'bar.beat' from, 'bar.beat' to, hand chord from, hand chord to, hand motion class or None
# when ambiguous, remark). A hand root is the FUNCTIONAL root: a diminished chord standing for a rootless
# dominant takes the dominant's root. The measured link is the one leaving the run sounding at `from` into the
# run sounding at `to` when the two runs are adjacent (else None), scored for M2's roots and for the variant.
_HAND_LINKS: tuple[tuple[str, str, str, str, str, str | None, str], ...] = (
    ("1009", "47.1", "48.1", "D7 (D-A-C; no third sounds)", "G", "falling_fifth",
     "C4-B3-A3 descends under a D4 upper pedal over G2; C is a prepared seventh resolving to B"),
    ("1009", "48.1", "49.1", "G", "CM7 (C-B-A-G line under C4)", "falling_fifth", "B (prepared) is the seventh"),
    ("1009", "49.1", "50.1", "CM7", "F/G", "falling_fifth", "seventh B resolves to A"),
    ("1009", "50.1", "51.1", "F/G", "Bh7 (B-A-G-F under B3)", "falling_fifth", "diatonic diminished fifth IV->vii"),
    ("1009", "51.1", "52.1", "Bh7", "Em/G", "falling_fifth", "seventh A resolves to G"),
    ("1009", "52.1", "53.1", "Em/G", "Am7 (A-G-F-E under A3)", "falling_fifth", "G prepared seventh"),
    ("1009", "53.1", "54.1", "Am7", "Dm/G", "falling_fifth", "seventh G resolves to F"),
    ("1009", "54.1", "55.1", "Dm/G", "G7", "falling_fifth", "F held as the seventh of G7"),
    ("1009", "55.1", "56.1", "G7", "C/G", "falling_fifth", "F resolves to E"),
    ("1009", "62.1", "63.1", "A7/C#", "Dm7", "falling_fifth", "C#3-G3 tritone resolves to D3-F3"),
    ("1009", "63.1", "64.1", "Dm7", "G7/B", "falling_fifth", ""),
    ("1009", "66.1", "67.1", "D7/F#", "G7 (B2, then F2 in the bass)", "falling_fifth", ""),
    ("1009", "67.1", "68.1", "G7", "C7/E", "falling_fifth", ""),
    ("1009", "68.1", "69.1", "C7/E", "F/A (E2 passing in the bass at beat 3)", "falling_fifth", ""),
    ("1009", "69.1", "70.1", "F", "G (Bo/D, a rootless G7)", "rising_step",
     "B-D-F resolves to bar 71's C (M2 reads FM7), so it is V7; read as the sequence's own vii it is a falling fifth"),
    ("1009", "70.1", "71.1", "G (rootless)", "C (E3, then a C-major scale from C2)", "falling_fifth",
     "M2 reads bar 71 as FM7 over C2"),
    ("1009", "72.1", "73.1", "C7", "Dm7 (bar 72 transposed up a step)", "rising_step",
     "bars 72-75 are M4's interval sequence, legs +2 +2 +1: C7 Dm7 Em7 FM7, then G7"),
    ("1009", "73.1", "74.1", "Dm7", "Em7", "rising_step", "M2 reads Bh7 then CM7 over the rising bass D3-E3"),
    ("1009", "74.1", "75.1", "Em7", "FM7", "rising_step", "M2 reads CM7 then Dm7"),
    ("1009", "75.1", "76.1", "FM7", "G7", "rising_step", ""),
    ("1009", "64.1", "65.1", "G7/B", "C (then A at beat 3)", "falling_fifth",
     "bar 65 opens E3-C3-G3 on a C chord; M2 reads the whole bar as Am7 over its last note G2"),
    ("1009", "61.1", "62.1", "G then Em7 (G3-E3-G3-D3 at beat 3)", "A7/C#", None,
     "bar 61 opens G-B-A over the last G2 of the pedal; E enters only at beat 3"),
    ("1009", "11.1", "12.1", "Am", "D7/A (D3-F#3-C3; B2 and A2 at beat 3)", "falling_fifth", ""),
    ("1009", "12.1", "13.1", "D7/A", "G", "falling_fifth", "graded cadence into G at bar 13"),
    ("1009", "9.1", "10.1", "Bm (B2-D4-G3 strong beats)", "Em or CM7/B (E3-G3-C3 strong beats)", None,
     "bars 9-10 are an exact down-a-step transposition of bars 7-8 (C, D7/C): literally Bm, CM7/B"),
    ("1009", "10.1", "11.1", "Em or CM7/B", "Am", None, "as above"),
    ("1008", "5.1", "6.1", "BbM7", "Eh7 (E3-G3-Bb3-D4 on the downbeat)", "falling_fifth",
     "diatonic diminished fifth; M2 reads C7 over the Bb2 that ends the bar"),
    ("1008", "6.1", "7.1", "Eh7", "Am7", "falling_fifth", ""),
    ("1008", "7.1", "8.1", "Am7", "Dm7 (D3-F3-A3-C4 on the downbeat)", "falling_fifth", "M2 reads BbM7 over D3"),
    ("1008", "8.1", "9.1", "Dm7", "Gm7", "falling_fifth", ""),
    ("1008", "9.1", "10.1", "Gm7", "Am7", "rising_step", "bars 7-9 and 10-12 are parallel"),
    ("1008", "10.1", "10.3", "Am7", "Dm", "falling_fifth", ""),
    ("1008", "22.3", "23.1", "Dm", "E7(b9) (G#2-D3-E3-F3)", "rising_step", "M2 holds bar 22's C# chord to the bar line"),
    ("1008", "23.1", "24.1", "E7", "Am", "falling_fifth", "with 24-26, a four-chord chain E A D G by hand"),
    ("1008", "10.3", "11.1", "Dm (F3-A3-D3)", "Gm (G3 on beat 2; A2 and A3 on weak sixteenths)", "falling_fifth",
     "M2 reads bar 11 as BbM7: its tie rule prefers a chord holding the lowest note, A2"),
    ("1008", "11.1", "12.1", "Gm", "C7/E", "falling_fifth", "with 10.3-11 and 12-13, a four-chord chain by hand"),
    ("1008", "12.1", "13.1", "C7/E", "F", "falling_fifth", "graded cadence into F at bar 13"),
    ("1008", "24.1", "25.1", "Am", "D7/F# (F#2-A2-C3-D3, Eb neighbour)", "falling_fifth",
     "D3 sounds: M2's F#o7 is D7(b9)"),
    ("1008", "25.1", "26.1", "D7/F#", "Gm", "falling_fifth", ""),
    ("1008", "26.3", "27.1", "F7/A", "Bb/D", "falling_fifth", ""),
    ("1008", "27.3", "28.1", "A7 (C#3-Bb3-A3-G3)", "Dm", "falling_fifth",
     "M2's G diminished {G, Bb, C#} is the rootless A7(b9)"),
    ("1008", "28.3", "29.1", "C7/E", "F", "falling_fifth", ""),
    ("1008", "30.1", "31.1", "A7", "Dm", "falling_fifth", "graded cadence into D minor at bar 31"),
    ("1008", "33.1", "34.1", "A", "Dm", "falling_fifth", ""),
    ("1007", "2.1", "3.1", "C/G", "D7 rootless (F#3-C4 over G2)", "rising_step", ""),
    ("1007", "3.1", "4.1", "D7 rootless", "G", "falling_fifth", ""),
    ("1007", "8.1", "9.1", "Em", "A7/E", "falling_fifth", ""),
    ("1007", "9.1", "10.1", "A7/E", "D", "falling_fifth", "graded cadence into D at bar 10"),
    ("1007", "10.1", "11.1", "D", "E7(b9) as G#o7 (G#3-D3-F3-B3)", "rising_step", ""),
    ("1007", "11.1", "12.1", "E7(b9)", "Am", "falling_fifth", "graded cadence into A minor at bar 12"),
    ("1007", "15.1", "16.1", "D7/F#", "G7", "falling_fifth", ""),
    ("1007", "16.1", "17.1", "G7", "C/G", "falling_fifth", ""),
    ("1007", "17.1", "18.1", "C/G", "D7 rootless (bar 18 = bar 3)", "rising_step",
     "M2 roots bar 18 on C by template order and merges it into bar 17's C run"),
    ("1007", "18.1", "19.1", "D7 rootless", "G", "falling_fifth", ""),
)

# Every chord change of the family read by hand, one root per chord: ('bar.beat', root, alternative root or
# None). Roots are FUNCTIONAL (a diminished chord resolving to the chord its leading tone points at takes the
# dominant's root); an alternative is a second reading the notes support. Read from the notes with the M2 grid
# visible; M1 region keys are used for the diatonic-tritone rule.
_HAND_ROOTS: dict[str, tuple[tuple[str, str, str | None], ...]] = {
    "1007": (
        ("1.1", "G", None), ("2.1", "C", None), ("3.1", "D", None), ("4.1", "G", None), ("5.1", "E", None),
        ("6.1", "A", None), ("7.1", "D", None), ("8.1", "E", None), ("9.1", "A", None), ("10.1", "D", None),
        ("11.1", "E", None), ("12.1", "A", None), ("13.1", "B", "D#"), ("14.1", "E", "G"), ("15.1", "D", None),
        ("16.1", "G", None), ("17.1", "C", None), ("18.1", "D", None), ("19.1", "G", None), ("20.1", "A", None),
        ("21.1", "D", None), ("25.3", "G", None), ("26.3", "A", None), ("28.1", "D", None), ("30.3", "G", None),
        ("31.1", "D", None), ("35.1", "A", "D"), ("36.1", "A", None), ("37.1", "D", None), ("39.1", "G", None),
        ("40.1", "D", "A"), ("41.1", "D", None), ("42.1", "G", None)),
    "1008": (
        ("1.1", "D", None), ("2.1", "A", None), ("4.1", "D", "A#"), ("5.1", "A#", None), ("6.1", "E", "C"),
        ("7.1", "A", None), ("8.1", "D", "A#"), ("9.1", "G", None), ("10.1", "A", None), ("10.3", "D", None),
        ("11.1", "G", "A#"), ("12.1", "C", None), ("13.1", "F", None), ("14.1", "D", None), ("15.1", "G", None),
        ("16.1", "E", None), ("17.1", "F", "D"), ("18.1", "E", None), ("19.1", "A", None), ("20.1", "D", None),
        ("21.1", "E", None), ("22.1", "F", None), ("22.2", "A", None), ("22.3", "D", None), ("23.1", "E", None),
        ("24.1", "A", None), ("25.1", "D", None), ("26.1", "G", None), ("26.3", "F", None), ("27.1", "A#", None),
        ("27.3", "A", None), ("28.1", "D", None), ("28.3", "C", None), ("29.1", "F", None), ("29.3", "E", "G"),
        ("30.1", "A", None), ("31.1", "D", None), ("32.1", "E", "A"), ("33.1", "A", None), ("34.1", "D", None),
        ("35.1", "A", None), ("36.1", "D", None), ("37.1", "G", "D#"), ("38.1", "D", None), ("39.1", "A", None),
        ("41.1", "D", None), ("42.1", "E", None), ("43.1", "A", None), ("45.1", "D", None), ("46.1", "A", None),
        ("47.1", "E", None), ("48.1", "A", None), ("49.1", "G", "D#"), ("50.1", "A", None), ("51.1", "D", "A#"),
        ("53.1", "G", "D#"), ("54.1", "A", None), ("55.1", "D", None), ("56.1", "A", None), ("57.1", "D", None),
        ("58.1", "G", "D#"), ("59.1", "A", None), ("60.1", "D", None), ("61.1", "A", "E"), ("63.1", "D", None)),
    "1009": (
        ("1.1", "C", None), ("3.1", "G", None), ("4.1", "C", None), ("5.1", "G", None), ("6.1", "C", None),
        ("8.1", "D", None), ("9.1", "B", None), ("10.1", "E", "C"), ("11.1", "A", None), ("12.1", "D", None),
        ("13.1", "G", None), ("14.1", "G", "B"), ("15.1", "A", None), ("16.1", "D", None), ("17.1", "E", None),
        ("18.1", "A", None), ("19.1", "B", None), ("20.1", "E", None), ("21.1", "B", None), ("22.1", "A", None),
        ("23.1", "E", None), ("24.1", "A", "F#"), ("25.1", "F", "B"), ("26.1", "E", None), ("27.1", "A", None),
        ("28.1", "A", "F"), ("29.1", "G", None), ("31.1", "C", None), ("33.1", "D", None), ("34.1", "C", None), ("35.1", "D", None),
        ("36.1", "G", None), ("37.1", "C", None), ("38.1", "A", None), ("39.1", "D", None), ("40.1", "B", None),
        ("41.1", "E", None), ("42.1", "C", None), ("43.1", "F", None), ("44.1", "D", None), ("45.1", "G", None),
        ("46.1", "C", None), ("47.1", "D", None), ("48.1", "G", None), ("49.1", "C", None), ("50.1", "F", None),
        ("51.1", "B", None), ("52.1", "E", None), ("53.1", "A", None), ("54.1", "D", None), ("55.1", "G", None),
        ("56.1", "C", None), ("57.1", "G", None), ("58.1", "C", None), ("59.1", "D", None), ("60.1", "D", "F#"), ("61.1", "G", "E"),
        ("62.1", "A", None), ("63.1", "D", None), ("64.1", "G", None), ("65.1", "C", None), ("66.1", "D", None),
        ("67.1", "G", None), ("68.1", "C", None), ("69.1", "F", None), ("70.1", "G", "B"), ("71.1", "C", None),
        ("73.1", "D", None), ("74.1", "E", None), ("75.1", "F", None), ("76.1", "G", None), ("78.1", "C", None),
        ("79.1", "A", None), ("80.1", "G", None), ("81.1", "C", None), ("84.1", "F", None), ("85.1", "E", None),
        ("86.1", "C", None)),
}

# Machine-read functional roots (R10, 2026-09-20). NOT hand-read: produced by reading the notes with
# the M2 grid visible, to the same convention as _HAND_ROOTS, but unverified by a musician. `flag` is
# 'firm' where the reading is defensible from the notes alone and 'open' where it rests on inference
# from the resolution, a rootless reading, or a chromatic bar with two live readings. Beats are M2's
# clock: quarters in 4/4 (1010, 1011), DOTTED quarters in 12/8 (1012), so "74.3" is the seventh eighth.
_READ_ROOTS: dict[str, tuple[tuple[str, str, str | None, str], ...]] = {
    "1010": (
        ("1.1", "D#", None, "firm"), ("5.1", "G#", None, "firm"), ("7.1", "A#", None, "firm"),
        ("9.1", "D#", None, "firm"), ("11.1", "C", None, "firm"), ("13.1", "F", None, "firm"),
        ("15.1", "A#", None, "firm"), ("17.1", "D#", None, "firm"), ("19.1", "G#", None, "firm"),
        ("21.1", "G", None, "firm"), ("22.1", "F", None, "firm"), ("23.1", "G", None, "firm"),
        ("24.1", "F", None, "firm"), ("25.1", "G", None, "firm"), ("27.1", "C", None, "firm"),
        ("31.1", "F", None, "firm"), ("33.1", "C", None, "firm"), ("35.1", "F", None, "firm"),
        ("37.1", "A#", None, "firm"), ("39.1", "D#", None, "firm"), ("41.1", "D", None, "firm"),
        ("42.1", "C", None, "firm"), ("43.1", "D", None, "firm"), ("45.1", "G", None, "firm"),
        ("47.1", "D#", "G", "open"), ("48.1", "G", None, "firm"), ("49.1", "A", None, "firm"),
        ("51.1", "C", "D", "open"), ("52.1", "D", None, "firm"), ("54.1", "G", None, "firm"),
        ("56.1", "A", "D", "open"), ("59.1", "D", None, "firm"), ("60.1", "G", "D", "open"),
        ("60.3", "A", None, "firm"), ("61.1", "D", None, "firm"), ("62.1", "G", None, "firm"),
        ("64.1", "C", None, "firm"), ("66.1", "F", None, "firm"), ("70.1", "A#", None, "firm"),
        ("71.1", "G#", "G", "open"), ("72.1", "A#", "F#", "open"), ("73.1", "D#", None, "firm"),
        ("74.1", "G#", None, "firm"), ("76.1", "F", "C", "open"), ("78.1", "D#", None, "firm"),
        ("80.1", "E", None, "firm"), ("81.3", "A#", "D#", "open"), ("82.1", "D#", None, "firm"),
        ("86.1", "G#", None, "firm"), ("88.1", "A#", None, "firm"), ("89.1", "D#", None, "firm")),
    "1011": (
        ("1.1", "C", None, "firm"), ("2.1", "G", "G#", "firm"), ("3.1", "C", None, "firm"),
        ("4.1", "C", "G", "open"), ("5.1", "F", None, "firm"), ("6.1", "C", None, "firm"),
        ("7.1", "F", None, "firm"), ("8.1", "G", None, "firm"), ("9.1", "C", None, "firm"),
        ("10.1", "G", "D", "open"), ("11.1", "D", None, "firm"), ("12.1", "G", None, "firm"),
        ("12.3", "C", None, "firm"), ("13.1", "A", "D", "open"), ("14.1", "C", None, "firm"),
        ("15.1", "F", None, "firm"), ("16.1", "A#", None, "firm"), ("17.1", "D#", None, "firm"),
        ("18.1", "C", "A", "open"), ("19.1", "D", None, "firm"), ("19.3", "G", None, "firm"),
        ("20.1", "D", None, "firm"), ("21.1", "G", None, "firm"), ("22.1", "C", None, "firm"),
        ("23.1", "D", None, "firm"), ("25.1", "G", None, "firm")),
    "1012": (
        ("1.1", "D", None, "firm"), ("3.1", "G", None, "firm"), ("3.3", "D", None, "firm"),
        ("4.1", "G", None, "firm"), ("4.3", "D", None, "firm"), ("5.1", "G", None, "firm"),
        ("5.3", "A", None, "firm"), ("6.1", "F#", "D", "open"), ("6.3", "B", None, "firm"),
        ("7.1", "A", None, "firm"), ("7.4", "E", None, "firm"), ("8.1", "A", None, "firm"),
        ("14.1", "D", None, "firm"), ("14.3", "A", None, "firm"), ("15.1", "D", None, "firm"),
        ("15.3", "A", None, "firm"), ("16.1", "D", "B", "open"), ("16.3", "E", None, "firm"),
        ("17.1", "C#", "A", "open"), ("17.3", "F#", None, "firm"), ("18.1", "B", None, "firm"),
        ("19.1", "E", None, "firm"), ("31.1", "C#", "E", "open"), ("32.1", "F#", None, "firm"),
        ("33.1", "B", None, "firm"), ("34.1", "G", None, "firm"), ("34.3", "E", None, "firm"),
        ("35.1", "F#", None, "firm"), ("36.1", "B", None, "firm"), ("37.1", "C#", None, "firm"),
        ("38.1", "F#", None, "firm"), ("39.1", "B", "G", "open"), ("40.1", "F#", None, "firm"),
        ("40.3", "C#", "B", "open"), ("42.1", "F#", "B", "open"), ("43.1", "E", None, "firm"),
        ("43.3", "C#", "F#", "open"), ("44.1", "B", "D", "open"), ("45.1", "F#", None, "firm"),
        ("45.3", "B", None, "firm"), ("48.1", "A", None, "firm"), ("50.1", "D", None, "firm"),
        ("52.1", "G", None, "firm"), ("56.1", "C", None, "firm"), ("56.3", "G", None, "firm"),
        ("57.1", "C", None, "firm"), ("57.3", "G", None, "firm"), ("58.1", "D", None, "firm"),
        ("60.1", "G", None, "firm"), ("61.1", "E", "G", "open"), ("62.1", "A", None, "firm"),
        ("64.1", "D", None, "firm"), ("65.1", "B", "D", "open"), ("66.1", "E", None, "firm"),
        ("68.1", "A", None, "firm"), ("70.1", "D", None, "firm"), ("71.1", "A", None, "firm"),
        ("72.1", "D", None, "firm"), ("73.1", "G", "E", "open"), ("74.1", "A", "D", "open"),
        ("74.3", "F#", None, "firm"), ("75.3", "E", None, "firm"), ("76.1", "D", None, "firm"),
        ("76.3", "C#", None, "firm"), ("77.1", "B", None, "firm"), ("77.3", "A", None, "firm"),
        ("78.1", "G", None, "firm"), ("79.1", "F#", None, "firm"), ("80.1", "D", None, "firm"),
        ("81.1", "G", None, "firm"), ("81.3", "E", None, "firm"), ("82.1", "A", None, "firm"),
        ("82.2", "D", None, "firm"), ("82.3", "A", None, "firm"), ("84.1", "D", None, "firm"),
        ("84.3", "A", None, "firm"), ("87.1", "D", "B", "open"), ("88.1", "B", "G", "open"),
        ("89.1", "E", None, "firm"), ("90.1", "A", None, "firm"), ("92.1", "D", None, "firm"),
        ("94.1", "E", None, "firm"), ("95.1", "A", "C#", "open"), ("96.1", "F#", None, "firm"),
        ("96.3", "A", None, "firm"), ("97.1", "D", "B", "open"), ("97.3", "A", None, "firm"),
        ("98.1", "E", "G", "open"), ("99.1", "A", "D", "open"), ("100.1", "D", None, "firm"),
        ("101.1", "G", None, "firm"), ("102.1", "A", None, "firm"), ("103.1", "D", None, "firm")),
}

_FIRM: str = "firm"
_OPEN: str = "open"

# Two-chord bars as M2 reads them: (work, bar, real split?, hand chords, remark).
_HAND_TWO_CHORD: tuple[tuple[str, int, bool, str, str], ...] = (
    ("1007", 24, False, "D7",
     "the beat-1 D#4 is a chromatic upper neighbour of D4 (D#4-D4-C#4-D4), not a D#7 chord"),
    ("1007", 26, True, "G/D | A (beat 3)",
     "the split is real, but the second chord is A (C#4 over A3 with A#/G# neighbours; A7 follows), not F#m"),
    ("1007", 37, False, "D (chromatic climb over the D3 pedal)",
     "beats 3-4 G3-G#3-A3-A#3 are chromatic passing notes of the climb, not a G minor chord"),
    ("1007", 38, False, "D (chromatic climb over the D3 pedal)", "B3-C4-C#4-D4-D#4-E4-F4-F#4 passes to G4"),
    ("1008", 10, True, "Am7 | Dm (beat 3: F3-A3-D3, D#3 neighbour)", ""),
    ("1008", 22, True, "F/C | A7/C# (beat 2) | Dm (beat 3)",
     "a chromatic bass C-C#-D under A-G-F / G-F-E / F-E-D; M2 merges beat 3 into the C# chord"),
    ("1008", 26, True, "Gm | F7/A (beat 3)", "beat 3 is the applied dominant of bar 27's B-flat"),
    ("1008", 27, True, "Bb/D | C#o (A7, beat 3)", "M2 roots the diminished triad on G; same pitch classes"),
    ("1008", 28, True, "Dm | C7/E (beat 3)", "applied dominant of bar 29's F"),
    ("1008", 29, True, "F | E(h7)/G (beat 3, G3-F4-E4-D4)", "predominant before A7 in bar 30; quality unclear"),
    ("1009", 31, False, "C, then C7(9) (beat 3: Bb3-D4-Bb3-G3 over the C3 bass)",
     "the pedal-sequence leg re-voices its chord upward at beat 3 (bars 29, 30 do the same)"),
    ("1009", 36, False, "G7 (bass B2-A2-G2 under F3-G3)", "A2 is a passing bass note, not a B half-diminished chord"),
)

# Two-chord bars by hand that M2 reads as one chord: (work, bar, hand chords, M2 reading remark).
_HAND_MISSED: tuple[tuple[str, int, str, str], ...] = (
    ("1007", 25, "D7 | G (beat 3)", "M2 merges the half-bar V7-I into one Bm7 (the known M2 fault)"),
    ("1007", 30, "D7/C | G/B (beat 3)", "the stepwise-descending scale bar of the 29-30 sequence"),
)


# ----------------------------------------------------------------------------------------------
# Inputs
# ----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Key:
    name: str
    tonic: int
    mode: str


@dataclass(frozen=True)
class Part:
    label: str
    number: str
    movement: int
    family: bool
    bar_lo: int
    bar_hi: int
    bar_len: Fraction
    beat: Fraction
    den: int
    home: Key

    @property
    def bars(self) -> int:
        return self.bar_hi - self.bar_lo + 1

    def at(self, bar: int) -> float:
        return round((bar - self.bar_lo) / self.bars, _ROUND)  # lawcheck: L028 position = bar index over bar count, the doc's convention

    def bar_start(self, bar: int) -> Fraction:
        return (bar - self.bar_lo) * self.bar_len  # lawcheck: L028 bar index to whole notes, one coordinate conversion


@dataclass(frozen=True)
class Span:
    row: int
    bar: int
    beat_lo: int
    start: Fraction
    end: Fraction
    root: int | None
    quality: str | None
    bass: str
    inversion: int | None
    key: Key
    window_bass: str
    window_bass_function: str | None


@dataclass(frozen=True)
class Run:
    root: int                 # M2's root, or the functional root under the variant
    spans: tuple[Span, ...]

    @property
    def start(self) -> Fraction:
        return self.spans[0].start

    @property
    def end(self) -> Fraction:
        return self.spans[-1].end

    @property
    def key(self) -> Key:
        return self.spans[0].key

    @property
    def seventh(self) -> bool:
        return any(s.quality in SEVENTH_QUALITIES for s in self.spans)


def _select(conn: sqlite3.Connection, number: str) -> int:
    rows = conn.execute(_SELECT_SQL, (_CATALOG, _ORDINAL, number)).fetchall()
    assert len(rows) == 1, (
        f"{_CATALOG} {number} movement {_ORDINAL}: {len(rows)} preferred movements, expected exactly one. "
        f"Check tWork/tMovement for the catalogue entry.")
    return int(rows[0][0])


def _load_yaml(name: str) -> dict:
    path = _INPUTS[name]
    assert path.is_file(), f"{path} is missing: regenerate it with tools/mine_cello_prelude_{name.split('_')[-1]}.py"
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(doc, dict) and "meta" in doc, f"{path}: not a cello-prelude measurement (no meta block)"
    return doc


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _check_inputs(docs: dict[str, dict], stamp: dict, ids: dict[str, int]) -> None:
    for name, doc in docs.items():
        assert doc["meta"]["corpus"] == stamp, (
            f"{_INPUTS[name]} was measured on another corpus generation ({doc['meta']['corpus']}) than this DB "
            f"({stamp}); re-run its tool on this DB first")
    for name in ("implied_harmony", "strands"):
        assert docs[name]["meta"]["interpret_version"] == INTERPRET_VERSION, (
            f"{_INPUTS[name]}: interpret {docs[name]['meta']['interpret_version']} but the code is {INTERPRET_VERSION}")
    for number, movement in ids.items():
        label = f"BWV {number}"
        found = {"implied_harmony": docs["implied_harmony"]["meta"]["movements"].get(label),
                 "arc": docs["arc"]["meta"]["movement_ids"].get(label),
                 "strands": docs["strands"]["meta"]["movements"].get(label),
                 "figures": docs["figures"]["meta"]["movement_ids"].get(number)}
        for name, value in found.items():
            assert value == movement, f"{_INPUTS[name]}: {label} is movement {value}, this DB says {movement}"


def _part_label_of(number: str) -> str:
    """The part label this prelude is measured under, which is not the movement label when it has two parts."""
    return _PART_LABEL.get(number, f"BWV {number}")


def _part(number: str, movement: int, harmony: dict) -> Part:
    block = harmony["parts"][_part_label_of(number)]
    num, den = (int(x) for x in str(block["metre"]).split("/"))
    tonic, mode = parse_key(key=str(block["home_key"]))
    lo, hi = (int(b) for b in block["bars"])
    assert int(block["movement"]) == movement, f"BWV {number}: M2 part is movement {block['movement']}, not {movement}"
    return Part(label=_part_label_of(number), number=number, movement=movement, family=number in _FAMILY, bar_lo=lo,
                bar_hi=hi, bar_len=Fraction(num, den), beat=Fraction(str(block["clock"]["beat_unit_whole"])),
                den=den, home=Key(name=str(block["home_key"]), tonic=tonic, mode=mode))


def _key_regions(part: Part, arc_part: dict) -> list[tuple[Fraction, Key]]:
    """(start whole-note, key) per M1 region, in order. A region may begin MID-BAR -- BWV 1010's home
    major returns at 81:3 and BWV 1011's iv at 13:3 -- so a key belongs to a MOMENT, never to a bar."""
    out: list[tuple[Fraction, Key]] = []
    for region in arc_part["regions"]:
        tonic, mode = parse_key(key=str(region["key"]))
        start = part.bar_start(int(region["bars"][0])) + (int(region["beat_lo"]) - 1) * part.beat  # lawcheck: L028 beat index to whole notes
        out.append((start, Key(name=str(region["key"]), tonic=tonic, mode=mode)))
    assert out and out[0][0] == 0, (
        f"{part.label}: the first M1 key region starts at {out[0][0] if out else 'nothing'}, not at the "
        f"part's own first bar; every moment must carry a key")
    assert all(a[0] < b[0] for a, b in zip(out, out[1:])), (
        f"{part.label}: M1 key regions are not in strictly rising order: {[str(t) for t, _k in out]}")
    return out


def _key_at(regions: list[tuple[Fraction, Key]], time: Fraction) -> Key:
    """The key region holding a moment: the last one starting at or before it."""
    return [key for start, key in regions if start <= time][-1]


def _keys_by_bar(part: Part, arc_part: dict) -> dict[int, Key]:
    """The key at each bar's DOWNBEAT -- a region beginning mid-bar owns only the rest of that bar,
    so a bar-level map cannot carry it. Read `_key_at` where the moment matters."""
    regions = _key_regions(part, arc_part)
    return {bar: _key_at(regions, part.bar_start(bar)) for bar in range(part.bar_lo, part.bar_hi + 1)}


def _spans(part: Part, harmony_part: dict, strands_part: dict,
           regions: list[tuple[Fraction, Key]]) -> list[Span]:
    col = {name: i for i, name in enumerate(harmony_part["grid_columns"])}
    series = strands_part["chord_window_series"]
    scol = {name: i for i, name in enumerate(series["columns"])}
    grid, windows = harmony_part["grid"], series["rows"]
    assert len(grid) == len(windows), (
        f"{part.label}: M2 grid has {len(grid)} spans but M3 has {len(windows)} chord windows; re-run strands")
    out: list[Span] = []
    for i, (row, window) in enumerate(zip(grid, windows)):
        bar, beat_lo, beats = int(row[col["bar"]]), int(row[col["beat_lo"]]), int(row[col["beats"]])
        name = None if row[col["root"]] is None else f"{row[col['root']]}:{row[col['quality']]}"
        assert window[scol["window"]].split(".")[0] == str(bar) and window[scol["chord_m2"]] == name, (
            f"{part.label} span {i}: M2 {bar} {name} but M3 window {window[scol['window']]} {window[scol['chord_m2']]}")
        start = part.bar_start(bar) + (beat_lo - 1) * part.beat  # lawcheck: L028 beat index to whole notes
        out.append(Span(row=i, bar=bar, beat_lo=beat_lo, start=start, end=start + beats * part.beat,  # lawcheck: L028 beat count to whole notes
                        root=row[col["root_pc"]], quality=row[col["quality"]], bass=str(row[col["bass"]]),
                        inversion=row[col["inversion"]], key=_key_at(regions, start),
                        window_bass=str(window[scol["bass"]]),
                        window_bass_function=window[scol["bass_function"]]))
    return out


def _context(part: Part, arc_part: dict, figures: dict) -> dict:
    sections = figures["movements"][part.number]["sections"]
    covering = [s for s in sections if [int(b) for b in s["bars"]] == [part.bar_lo, part.bar_hi]]
    assert len(covering) == 1, (
        f"{part.label}: M4 has {len(covering)} metre sections spanning bars {part.bar_lo}-{part.bar_hi} "
        f"(it holds {[s['bars'] for s in sections]}); the part and the figure section must be the same segment")
    sec = covering[0]
    returns = sec["returns"]
    restated: set[int] = set()
    for seq in sec["sequences"] or []:
        restated.update(range(int(seq["bars"][0]), int(seq["bars"][1]) + 1))
    for ret in returns["passage_returns"]:
        restated.update(range(int(ret["bars"][0]), int(ret["bars"][1]) + 1))
        restated.update(range(int(ret["returns_at"][0]), int(ret["returns_at"][1]) + 1))
    for echo in returns["echo_pairs"]:
        restated.update(int(b) for b in echo["bars"])
    return {"graded": sorted(int(c["bar"]) for c in arc_part["cadences"] if c["grade"] in _GRADED),
            "graded_rows": [f"{c['bar']} {c['grade']} {c['key']}" for c in arc_part["cadences"] if c["grade"] in _GRADED],
            "half": sorted(int(c["bar"]) for c in arc_part["half_cadences"]),
            "tonicisations": sorted(int(str(t).split(":")[0]) for t in arc_part["tonicisations"]),
            "phases": [(int(p["bars"][0]), int(p["bars"][1]), str(p["name"])) for p in arc_part["phases"]],
            "block": _apex_block(part, arc_part),
            "return_bar": _final_home_return(part, arc_part),
            "restated": restated,
            "tiles": [_tile(part, t) for t in sec["figures"]["tiles_list"]],
            "sequences": sec["sequences"] or [],
            "harmonic_sequences": arc_part["harmonic_sequences"],
            "bass_pedals": [(int(p["bars"][0]), int(p["bars"][1]), str(p["pitch"])) for p in arc_part["pedals"]
                            if p["kind_bass"]]}


def _apex_block(part: Part, arc_part: dict) -> tuple[int, int, str] | None:
    """The home-V bass pedal block of >= _BLOCK_MIN_BARS holding the apex, or None where there is none.
    BWV 1010's apex falls inside a sequence and under no dominant pedal at all, so that prelude carries
    no PEDAL BLOCK phase type. Two blocks would make the type ambiguous and are refused."""
    apex = [int(b) for b in arc_part["register"]["apex_bars"]]
    found = [(int(p["bars"][0]), int(p["bars"][1]), str(p["pitch"])) for p in arc_part["pedals"]
             if p["kind_bass"] and p["degree_home"] == _HOME_V and p["harmony"] == "pedal"
             and int(p["length_bars"]) >= _BLOCK_MIN_BARS and any(int(p["bars"][0]) <= b <= int(p["bars"][1]) for b in apex)]
    assert len(found) <= 1, (
        f"{part.label}: {len(found)} home-V bass pedal blocks hold the apex {apex}; at most one may, "
        f"or the PEDAL BLOCK phase type is ambiguous")
    return found[0] if found else None


def _final_home_return(part: Part, arc_part: dict) -> int | None:
    """The first bar of M1's closing home region, or None where the part never returns home: BWV 1011's
    INTRO ends in the dominant minor and hands over to the fugue, so it has no home stretch."""
    last = arc_part["regions"][-1]
    if last["status"] != "home" or str(last["key"]) != part.home.name:
        return None
    return int(last["bars"][0])


def _tile(part: Part, text: str) -> tuple[Fraction, str, str]:
    fields = str(text).split()
    bar, beat = fields[0].split(":")
    start = part.bar_start(int(bar)) + (Fraction(beat) - 1) / part.den
    return (start, fields[1], fields[2])


# ----------------------------------------------------------------------------------------------
# Runs, labels and links
# ----------------------------------------------------------------------------------------------

def _span_roots(spans: list[Span], functional: bool) -> list[int | None]:
    """M2's roots; FUNCTIONAL: a diminished-family span holding the leading tone of the next different root, all
    of its tones inside that root's rootless dominant ninth, is read as that dominant (G#o7 before A is E)."""
    out = [s.root for s in spans]
    for i, span in enumerate(spans):
        if not functional or span.root is None or span.quality not in _DIM_TYPE:
            continue
        nxt = next((t for t in spans[i + 1:] if t.root != span.root), None)
        if nxt is None or nxt.root is None:
            continue
        pcs = {(span.root + o) % _PC for o in QUALITY_OFFSETS[span.quality]}  # lawcheck: L028 pitch-class fold
        rootless = {(nxt.root + o) % _PC for o in _ROOTLESS_DOMINANT_OF_NEXT}  # lawcheck: L028 pitch-class fold
        if (nxt.root - _LEADING_TONE_BELOW) % _PC in pcs and pcs <= rootless:  # lawcheck: L028 pitch-class fold
            out[i] = (nxt.root + _DOMINANT_ABOVE) % _PC  # lawcheck: L028 pitch-class fold
    return out


def _runs(spans: list[Span], functional: bool = False) -> list[list[Run]]:
    """Equal-root spans merged; the returned segments are split at every unexplained span."""
    segments: list[list[Run]] = [[]]
    for span, root in zip(spans, _span_roots(spans, functional)):
        if root is None:
            segments.append([])
            continue
        segment = segments[-1]
        if segment and segment[-1].root == root:
            segment[-1] = Run(root=root, spans=segment[-1].spans + (span,))
            continue
        segment.append(Run(root=root, spans=(span,)))
    return [s for s in segments if s]


def _token(root: int, quality: str, key: Key) -> str:
    base = roman(root_pc=root, tonic_pc=key.tonic, tonic_mode=key.mode,
                 token_mode="major" if quality in _UPPER else "minor")
    return base + ("o" if quality in _DIM_TYPE else "")


def _label(span: Span) -> str:
    assert span.root is not None and span.quality is not None, "only an explained span has a label"
    base = roman(root_pc=span.root, tonic_pc=span.key.tonic, tonic_mode=span.key.mode,
                 token_mode="major" if span.quality in _UPPER else "minor")
    return base + _SUFFIX[span.quality]


def _motion_pcs(root_a: int, key_a: Key, root_b: int, key_b: Key) -> str:
    return link_class(root_a=root_a, key_a=(key_a.tonic, key_a.mode), root_b=root_b,
                      key_b=(key_b.tonic, key_b.mode))


def _motion(a: Run, b: Run) -> str:
    return _motion_pcs(a.root, a.spans[-1].key, b.root, b.key)


def _chains_in(segment: list[Run]) -> list[tuple[int, int, str]]:
    """(first run, last run, class) of every maximal run of >= _MIN_LINKS equal-class links."""
    return _chain_bounds([_motion(a, b) for a, b in zip(segment, segment[1:])])


def _chain_bounds(motions: list[str]) -> list[tuple[int, int, str]]:
    """(first chord, last chord, class) of every maximal run of >= _MIN_LINKS equal-class motions."""
    out: list[tuple[int, int, str]] = []
    i = 0
    while i < len(motions):
        j = i
        while j + 1 < len(motions) and motions[j + 1] == motions[i]:
            j += 1
        if motions[i] in _CLASSES and j - i + 1 >= _MIN_LINKS:
            out.append((i, j + 1, motions[i]))
        i = j + 1
    return out


def _pitch_midi(name: str) -> int:
    letters = name.rstrip("-0123456789")
    return (int(name[len(letters):]) + 1) * _PC + name_to_pc(letters)  # lawcheck: L028 scientific octave to MIDI


# ----------------------------------------------------------------------------------------------
# Chains
# ----------------------------------------------------------------------------------------------

def stat_chord_status(run: Run, following: Run | None) -> str:
    """diatonic / applied_dominant / applied_leading_tone / chromatic_other, per the docstring."""
    span = run.spans[0]
    assert span.root is not None and span.quality is not None, "an explained run has a root and a quality"
    pcs = {(span.root + o - span.key.tonic) % _PC for o in QUALITY_OFFSETS[span.quality]}  # lawcheck: L028 pitch-class fold
    if pcs <= _DIATONIC[span.key.mode]:
        return "diatonic"
    up = None if following is None else (following.root - run.root) % _PC  # lawcheck: L028 pitch-class interval fold
    if span.quality in _DOMINANT_TYPE and up == _APPLIED_DOMINANT_MOTION:
        return "applied_dominant"
    if span.quality in _DIM_TYPE and up == _APPLIED_LEADING_MOTION:
        return "applied_leading_tone"
    return "chromatic_other"


def stat_seventh_pattern(runs: list[Run]) -> dict:
    flags = [r.seventh for r in runs]
    alternating = all(a != b for a, b in zip(flags, flags[1:]))
    pattern = ("seventh_on_every_chord" if all(flags) else "no_sevenths" if not any(flags)
               else "alternating" if alternating else "mixed")
    return {"pattern": pattern, "chords_with_seventh": sum(flags), "chords": len(flags),
            "links_leaving_a_seventh": sum(flags[:-1]), "links": len(flags) - 1}


def _bass_block(basses: list[str], is_root: list[bool]) -> dict:
    midis = [_pitch_midi(b) for b in basses]
    moves = [b - a for a, b in zip(midis, midis[1:])]
    same = sum(1 for m in moves if m == 0)
    step = sum(1 for m in moves if 0 < abs(m) <= PIECE_STEP_MAX_SEMITONES)
    root = sum(is_root)
    links = len(moves)
    rules = ((same == links, "held_pedal"), (2 * same > links, "mostly_pedal"),
             (2 * root >= len(basses), "root"), (2 * step >= links, "inversion_stepwise"), (True, "mixed"))
    return {"class": next(label for test, label in rules if test), "basses": basses, "same_pitch_links": same,
            "step_links": step, "leap_links": links - same - step, "root_bass_chords": root, "chords": len(basses)}


def stat_bass_behaviour(runs: list[Run]) -> dict:
    block = _bass_block([r.spans[0].window_bass for r in runs],
                        [r.spans[0].window_bass_function == "root" for r in runs])
    return block | {"functions_m2": [r.spans[0].window_bass_function for r in runs]}


def _tiles_in(start: Fraction, end: Fraction, tiles: list[tuple[Fraction, str, str]]) -> list[tuple[Fraction, str, str]]:
    return [t for t in tiles if start <= t[0] < end]


def _tile_kinds(a: tuple[str, Fraction, Fraction], b: tuple[str, Fraction, Fraction],
                tiles: list[tuple[Fraction, str, str]]) -> list[str]:
    left, right = _tiles_in(a[1], a[2], tiles), _tiles_in(b[1], b[2], tiles)
    n = min(len(left), len(right))
    return ["exact" if x[1] == y[1] else "refit" if x[2] == y[2] else "new_shape"
            for x, y in zip(left[len(left) - n:], right[:n])]


def stat_figure_links(chords: list[tuple[str, Fraction, Fraction]], tiles: list[tuple[Fraction, str, str]]) -> dict:
    """Tiles of each chord against the next chord's (LAG 1) and against the chord two on (LAG 2: a two-chord leg)."""
    out: dict = {}
    for lag in (1, 2):
        totals: Counter = Counter()
        rows: list[str] = []
        for a, b in zip(chords, chords[lag:]):
            kinds = _tile_kinds(a, b, tiles)
            totals.update(kinds or ["no_tile"])
            rows.append(f"{a[0]}->{b[0]}: " + (" ".join(kinds) if kinds else "no_tile"))
        out[f"lag_{lag}"] = {"tile_pairs": {k: totals[k] for k in ("exact", "refit", "new_shape", "no_tile")},
                             "per_pair": rows}
    return out


def _where(run: Run) -> str:
    return f"{run.spans[0].bar}.{run.spans[0].beat_lo}"


def _overlapping(lo: int, hi: int, ranges: list[tuple[int, int, str]]) -> list[str]:
    return [f"{p} {a}-{b}" for a, b, p in ranges if a <= hi and b >= lo]


def stat_chain(part: Part, segment: list[Run], first: int, last: int, cls: str, ctx: dict) -> dict:
    runs = segment[first:last + 1]
    lo, hi = runs[0].spans[0].bar, runs[-1].spans[-1].bar
    following = [segment[i + 1] if i + 1 < len(segment) else None for i in range(first, last + 1)]
    statuses = [stat_chord_status(r, f) for r, f in zip(runs, following)]
    m4 = [f"{s['tier']} {s['bars'][0]}-{s['bars'][1]} legs {s['legs']} step {s['generic_step']}"
          for s in ctx["sequences"] if int(s["bars"][0]) <= hi and int(s["bars"][1]) >= lo]
    m1 = [f"{s['bars'][0]}-{s['bars'][1]} period {s['period']} {' '.join(s['roots'])}"
          for s in ctx["harmonic_sequences"] if int(s["bars"][0]) <= hi and int(s["bars"][1]) >= lo]
    return {"class": cls, "bars": [lo, hi], "at": part.at(lo), "end_at": round((hi - part.bar_lo + 1) / part.bars, _ROUND),  # lawcheck: L028 position over bar count
            "chords": len(runs), "links": len(runs) - 1, "share_of_bars": round((hi - lo + 1) / part.bars, _ROUND),
            "length_bars": round(float((runs[-1].end - runs[0].start) / part.bar_len), _ROUND),
            "starts": f"{runs[0].spans[0].bar}.{runs[0].spans[0].beat_lo}",
            "keys": sorted({r.key.name for r in runs}),
            "chord_labels": [f"{r.spans[0].bar}.{r.spans[0].beat_lo} {_label(r.spans[0])}" for r in runs],
            "qualities": ["/".join(dict.fromkeys(s.quality for s in r.spans)) for r in runs],
            "m2_inversions": [_INVERSION[r.spans[0].inversion] for r in runs],
            "chord_status": statuses, "status_counts": dict(sorted(Counter(statuses).items())),
            "diatonic_throughout": all(s == "diatonic" for s in statuses),
            "sevenths": stat_seventh_pattern(runs), "bass": stat_bass_behaviour(runs),
            "m1_bass_pedals_overlapping": _overlapping(lo, hi, ctx["bass_pedals"]),
            "figures": stat_figure_links([(_where(r), r.start, r.end) for r in runs], ctx["tiles"]),
            "m4_melodic_sequences_overlapping": m4,
            "m1_harmonic_sequences_overlapping": m1}


def stat_chains(part: Part, spans: list[Span], ctx: dict) -> list[dict]:
    out: list[dict] = []
    for segment in _runs(spans):
        out.extend(stat_chain(part, segment, a, b, cls, ctx) for a, b, cls in _chains_in(segment))
    return sorted(out, key=lambda c: (c["bars"][0], c["class"]))


def stat_coverage(part: Part, chains: list[dict]) -> dict:
    bars: set[int] = set()
    by_class: dict[str, set[int]] = defaultdict(set)
    for chain in chains:
        covered = range(chain["bars"][0], chain["bars"][1] + 1)
        bars.update(covered)
        by_class[chain["class"]].update(covered)
    row = {"bars": len(bars), "of": part.bars, "share": round(len(bars) / part.bars, _ROUND), "chains": len(chains)}
    row["by_class"] = {cls: {"bars": len(by_class[cls]), "share": round(len(by_class[cls]) / part.bars, _ROUND),
                             "chains": sum(1 for c in chains if c["class"] == cls)} for cls in _CLASSES}
    return row


def stat_link_classes(spans: list[Span], functional: bool = False) -> dict:
    counts: Counter = Counter()
    for segment in _runs(spans, functional):
        counts.update(_motion(a, b) for a, b in zip(segment, segment[1:]))
    total = sum(counts.values())
    return {"links": total, "counts": {k: counts[k] for k in _CLASSES + (_TRITONE,)},
            "shares": {k: round(counts[k] / total, _ROUND) for k in _CLASSES + (_TRITONE,)}}


def stat_functional_variant(part: Part, spans: list[Span]) -> dict:
    """Chains when diminished-family chords take their functional (rootless-dominant) root."""
    chains: list[dict] = []
    for segment in _runs(spans, functional=True):
        for a, b, cls in _chains_in(segment):
            runs = segment[a:b + 1]
            chains.append({"class": cls, "bars": [runs[0].spans[0].bar, runs[-1].spans[-1].bar], "chords": len(runs),
                           "labels": [f"{_where(r)} {_label(r.spans[0])}"
                                      + ("" if r.root == r.spans[0].root else f" as {PITCH_CLASS_NAMES[r.root]}")
                                      for r in runs]})
    return {"link_classes": stat_link_classes(spans, functional=True), "chain_coverage": stat_coverage(part, chains),
            "chains": chains}


def stat_downbeat_chains(part: Part, spans: list[Span]) -> dict:
    downbeats: list[Span] = []
    for bar in range(part.bar_lo, part.bar_hi + 1):
        first = [s for s in spans if s.bar == bar and s.beat_lo == 1]
        assert len(first) <= 1, f"{part.label} bar {bar}: two grid spans start on beat 1"
        if first:
            downbeats.append(first[0])
    chains: list[dict] = []
    bars: set[int] = set()
    for segment in _runs(downbeats):
        for a, b, cls in _chains_in(segment):
            runs = segment[a:b + 1]
            lo, hi = runs[0].spans[0].bar, runs[-1].spans[-1].bar
            bars.update(range(lo, hi + 1))
            chains.append({"class": cls, "bars": [lo, hi], "chords": len(runs),
                           "labels": [f"{r.spans[0].bar} {_label(r.spans[0])}" for r in runs]})
    return {"chains": chains, "bars": len(bars), "share": round(len(bars) / part.bars, _ROUND)}


# ----------------------------------------------------------------------------------------------
# Phase types, two-chord bars
# ----------------------------------------------------------------------------------------------

def stat_phase_types(part: Part, ctx: dict) -> dict[int, str]:
    block, home_from = ctx["block"], ctx["return_bar"]
    phases = ctx["phases"]
    out: dict[int, str] = {}
    for index, (lo, hi, _name) in enumerate(phases):
        kind = ("opening" if index == 0 else "close" if index == len(phases) - 1
                else "home_stretch" if home_from is not None and lo >= home_from else "excursion")
        for bar in range(lo, hi + 1):
            out[bar] = "pedal_block" if block is not None and block[0] <= bar <= block[1] else kind
    missing = [b for b in range(part.bar_lo, part.bar_hi + 1) if b not in out]
    assert not missing, f"{part.label}: M1 phases leave bars {missing[:5]} untyped"
    return out


def _ranges(bars: list[int]) -> list[str]:
    out: list[list[int]] = []
    for bar in sorted(bars):
        if out and out[-1][1] == bar - 1:
            out[-1][1] = bar
            continue
        out.append([bar, bar])
    return [f"{a}-{b}" if a != b else str(a) for a, b in out]


def _region_spans(part: Part, regions: list[tuple[Fraction, Key]]) -> list[str]:
    """Each M1 key region as "first.beat-last KEY", so a reader can line a chord span up with a key.

    A region may begin MID-BAR, and that beat is kept: BWV 1010 returns to the home major at 81:3 and
    BWV 1011's intro reaches iv at 13:3, so rounding either to a bar would move a modulation."""
    out: list[str] = []
    for index, (start, key) in enumerate(regions):
        end = regions[index + 1][0] if index + 1 < len(regions) else part.bar_start(part.bar_hi + 1)
        first = int(start // part.bar_len) + part.bar_lo  # lawcheck: L028 whole notes to a bar index, one coordinate conversion
        beat = int((start - part.bar_start(first)) / part.beat) + 1  # lawcheck: L028 whole notes to a beat index
        last = int((end - part.bar_len) // part.bar_len) + part.bar_lo  # lawcheck: L028 whole notes to a bar index
        out.append(f"{first}.{beat}-{max(first, last)} {key.name}")
    return out


def _bar_contexts(part: Part, bar: int, ctx: dict, chains: list[dict], types: dict[int, str]) -> dict[str, bool]:
    near = _CONTEXT_REACH_BARS
    inner_starts = {lo for lo, _hi, _n in ctx["phases"][1:]}
    inner_ends = {hi for _lo, hi, _n in ctx["phases"][:-1]}
    return {"near_graded_cadence": any(abs(c - bar) <= near for c in ctx["graded"]),
            "near_half_cadence": any(abs(c - bar) <= near for c in ctx["half"]),
            "near_tonicisation": any(abs(c - bar) <= near for c in ctx["tonicisations"]),
            "in_chain": any(c["bars"][0] <= bar <= c["bars"][1] for c in chains),
            "phase_boundary": bar in inner_starts or bar in inner_ends,
            "pedal_block": types[bar] == "pedal_block", "close": types[bar] == "close",
            "restated_material": bar in ctx["restated"]}


def stat_two_chord_bars(part: Part, spans: list[Span], ctx: dict, chains: list[dict],
                        types: dict[int, str]) -> dict:
    rows: list[dict] = []
    clock: list[int] = []
    unexplained: list[int] = []
    for bar in range(part.bar_lo, part.bar_hi + 1):
        mine = [s for s in spans if s.bar == bar]
        if any(s.root is None for s in mine):
            unexplained.append(bar)
            continue
        clock.append(bar)
        runs = _runs(mine)[0] if mine else []
        if len(runs) < 2:
            continue
        rows.append({"bar": bar, "at": part.at(bar), "phase_type": types[bar],
                     "change_beats": [r.spans[0].beat_lo for r in runs[1:]],
                     "chords": " | ".join(f"{_label(r.spans[0])} ({PITCH_CLASS_NAMES[r.root]}:{r.spans[0].quality})"
                                         for r in runs), "key": runs[0].key.name,
                     "contexts": [k for k, v in _bar_contexts(part, bar, ctx, chains, types).items() if v]})
    baseline = {k: 0 for k in _CONTEXTS}
    for bar in clock:
        for k, v in _bar_contexts(part, bar, ctx, chains, types).items():
            baseline[k] += int(v)
    in_two = Counter(k for row in rows for k in row["contexts"])
    return {"clock_bars": len(clock), "unexplained_bars": unexplained, "two_chord_bars": len(rows),
            "share": round(len(rows) / len(clock), _ROUND), "rows": rows,
            "contexts": {k: {"two_chord_bars": in_two[k], "of": len(rows), "all_clock_bars": baseline[k],
                             "baseline_share": round(baseline[k] / len(clock), _ROUND)} for k in _CONTEXTS}}


# ----------------------------------------------------------------------------------------------
# Grammar
# ----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class TokenRun:
    token: str
    key: Key
    bar: int
    seventh: bool
    inversion: int | None
    root: int


def _token_runs(spans: list[Span]) -> list[list[TokenRun]]:
    segments: list[list[TokenRun]] = [[]]
    for span in spans:
        if span.root is None or span.quality is None:
            segments.append([])
            continue
        token = _token(span.root, span.quality, span.key)
        seg = segments[-1]
        if seg and seg[-1].token == token and seg[-1].key == span.key:
            last = seg[-1]
            seg[-1] = TokenRun(token=token, key=span.key, bar=last.bar, inversion=last.inversion, root=last.root,
                               seventh=last.seventh or span.quality in SEVENTH_QUALITIES)
            continue
        seg.append(TokenRun(token=token, key=span.key, bar=span.bar, seventh=span.quality in SEVENTH_QUALITIES,
                            inversion=span.inversion, root=span.root))
    return [s for s in segments if s]


def stat_transitions(spans: list[Span]) -> dict:
    """Token -> token counts keyed by the MODE of the leaving chord's key region (major and minor apart)."""
    counts: Counter = Counter()
    cross: Counter = Counter()
    for seg in _token_runs(spans):
        for a, b in zip(seg, seg[1:]):
            counts[(a.key.mode, a.token, b.token)] += 1
            cross[(a.key.mode, a.token, b.token)] += int(a.key != b.key)
    return {"counts": counts, "cross_region": cross}


def _by_mode(counts: Counter, cross: Counter) -> dict:
    return {f"{mode}_regions": _matrix(Counter({(a, b): n for (md, a, b), n in counts.items() if md == mode}),
                                       Counter({(a, b): n for (md, a, b), n in cross.items() if md == mode}))
            for mode in ("major", "minor")}


def _hand_timeline(part: Part, number: str) -> list[tuple[Fraction, Fraction, int]]:
    sequence = _hand_sequence(number, alternative=False)
    starts = [_time(part, w) for w, _pc in sequence]
    ends = starts[1:] + [part.bar_start(part.bar_hi + 1)]
    return [(a, b, pc) for a, b, (_w, pc) in zip(starts, ends, sequence)]


def stat_hand_grammar(m: dict, number: str) -> dict:
    """The HAND roots as degree numerals in the M1 local key (root only: no quality, so no case), their
    transitions keyed by the leaving chord's mode, and their chord time per phase type (split bar by bar)."""
    part, regions, types = m["part"], m["regions"], m["types"]
    counts: Counter = Counter()
    cross: Counter = Counter()
    time: dict[str, Counter] = defaultdict(Counter)
    tokens: list[tuple[str, Key]] = []
    for start, end, pc in _hand_timeline(part, number):
        bar = int(start // part.bar_len) + part.bar_lo  # lawcheck: L028 whole notes to a bar index, one coordinate conversion
        key = _key_at(regions, start)
        token = roman(root_pc=pc, tonic_pc=key.tonic, tonic_mode=key.mode, token_mode="major")
        tokens.append((token, key))
        for b in range(bar, part.bar_hi + 1):
            lo, hi = max(start, part.bar_start(b)), min(end, part.bar_start(b + 1))
            if hi <= lo:
                break
            time[types[b]][token] += hi - lo
    for (ta, ka), (tb, kb) in zip(tokens, tokens[1:]):
        counts[(ka.mode, ta, tb)] += 1
        cross[(ka.mode, ta, tb)] += int(ka != kb)
    return {"counts": counts, "cross_region": cross, "time": time}


def _time_block(time: dict[str, Counter]) -> dict:
    out: dict = {}
    for kind in _PHASE_TYPES:
        total = sum(time[kind].values())
        out[kind] = {"whole_notes": float(total), "degrees": {
            t: round(float(time[kind][t] / total), _ROUND) for t in sorted(time[kind], key=lambda t: (-time[kind][t], t))}
            if total else {}}
    return out


def _matrix(counts: Counter, cross: Counter) -> dict:
    by_from: dict[str, Counter] = defaultdict(Counter)
    for (a, b), n in counts.items():
        by_from[a][b] += n
    total = sum(counts.values())
    order = sorted(by_from, key=lambda a: (-sum(by_from[a].values()), a))
    return {"transitions": total, "cross_region_transitions": sum(cross.values()),
            "from": {a: {"n": sum(by_from[a].values()),
                         "to": {b: n for b, n in sorted(by_from[a].items(), key=lambda kv: (-kv[1], kv[0]))}}
                     for a in order},
            "top": [f"{a} -> {b}: {n}" + (f" ({cross[(a, b)]} across a region seam)" if cross[(a, b)] else "")
                    for (a, b), n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:15]]}


def stat_sevenths_inversions(spans: list[Span]) -> dict:
    per: dict[str, Counter] = defaultdict(Counter)
    leaving: Counter = Counter()
    for seg in _token_runs(spans):
        for i, run in enumerate(seg):
            per[run.token]["runs"] += 1
            per[run.token]["with_seventh"] += int(run.seventh)
            per[run.token][f"inversion_{_INVERSION[run.inversion]}"] += 1
            if run.seventh and i + 1 < len(seg) and seg[i + 1].root != run.root:
                up = (seg[i + 1].root - run.root) % _PC  # lawcheck: L028 pitch-class interval fold
                leaving[class_by_semitones(up)] += 1
    return {"per_token": {t: dict(sorted(c.items())) for t, c in sorted(per.items(), key=lambda kv: -kv[1]["runs"])},
            "root_motion_leaving_a_seventh_chord": dict(sorted(leaving.items(), key=lambda kv: -kv[1]))}


def stat_degrees_by_phase_type(spans: list[Span], types: dict[int, str]) -> dict[str, dict]:
    count: dict[str, Counter] = defaultdict(Counter)
    time: dict[str, Counter] = defaultdict(Counter)
    for span in spans:
        if span.root is None or span.quality is None:
            continue
        kind = types[span.bar]
        token = _token(span.root, span.quality, span.key)
        count[kind][token] += 1
        time[kind][token] += span.end - span.start
    return {"count": count, "time": time}


def _phase_block(count: dict[str, Counter], time: dict[str, Counter], bars: Counter) -> dict:
    out: dict = {}
    for kind in _PHASE_TYPES:
        total = sum(time[kind].values())
        out[kind] = {"bars": bars[kind], "spans": sum(count[kind].values()),
                     "degrees": {t: {"spans": count[kind][t], "time_share": round(float(time[kind][t] / total), _ROUND)}
                                 for t in sorted(count[kind], key=lambda t: (-time[kind][t], t))} if total else {}}
    return out


# ----------------------------------------------------------------------------------------------
# Validation
# ----------------------------------------------------------------------------------------------

def _bar_text(rows: list, part: Part, bar: int) -> str:
    groups: dict[int, dict[Fraction, list[str]]] = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r.bar != bar:
            continue
        pos = Fraction(r.offset).limit_denominator(_TIME_GRID) - part.bar_start(bar)
        assert 0 <= pos < part.bar_len, f"{part.label} bar {bar}: a note at {pos} lies outside its bar"
        groups[int(pos // part.beat)][pos].append(r.pitch)
    return " | ".join(" ".join("+".join(v) for _o, v in sorted(g.items())) for _b, g in sorted(groups.items()))


def _run_at(part: Part, spans: list[Span], where: str, functional: bool) -> tuple[int, int, Run] | None:
    """(segment, position in it, run) of the run sounding at 'bar.beat' (the part's beat)."""
    bar, beat = (int(x) for x in where.split("."))
    time = part.bar_start(bar) + (beat - 1) * part.beat  # lawcheck: L028 beat index to whole notes
    for index, segment in enumerate(_runs(spans, functional)):
        for position, run in enumerate(segment):
            if any(s.start <= time < s.end for s in run.spans):
                return (index, position, run)
    return None


def _link_class(part: Part, spans: list[Span], lo: str, hi: str, functional: bool) -> str | None:
    a, b = _run_at(part, spans, lo, functional), _run_at(part, spans, hi, functional)
    adjacent = a is not None and b is not None and a[0] == b[0] and b[1] == a[1] + 1
    return _motion(a[2], b[2]) if adjacent else None


def validate_links(measured: dict[str, dict], notes: dict[str, list]) -> dict:
    rows: list[dict] = []
    tally: Counter = Counter()
    for number, lo, hi, hand_a, hand_b, hand_cls, remark in _HAND_LINKS:
        m = measured[number]
        part = m["part"]
        m2 = _link_class(part, m["spans"], lo, hi, functional=False)
        functional = _link_class(part, m["spans"], lo, hi, functional=True)
        bar_lo, bar_hi = int(lo.split(".")[0]), int(hi.split(".")[0])
        in_chain = any(c["bars"][0] <= bar_lo and bar_hi <= c["bars"][1] and c["class"] == m2 for c in m["chains"])
        verdict = "ambiguous" if hand_cls is None else "agree" if hand_cls == m2 else "disagree"
        functional_verdict = "ambiguous" if hand_cls is None else "agree" if hand_cls == functional else "disagree"
        tally[verdict] += 1
        tally[f"functional_{functional_verdict}"] += 1
        rows.append({"work": f"BWV {number}", "link": f"{lo}->{hi}", "hand": f"{hand_a} -> {hand_b}",
                     "hand_class": hand_cls, "m2_class": m2, "functional_variant_class": functional,
                     "m2_link_in_a_measured_chain": in_chain, "verdict": verdict,
                     "functional_variant_verdict": functional_verdict, "remark": remark,
                     "notes": {b: _bar_text(notes[number], part, b) for b in sorted({bar_lo, bar_hi})}})
    return {"links": len(rows), **{k: tally[k] for k in ("agree", "disagree", "ambiguous")},
            "functional_variant": {k: tally[f"functional_{k}"] for k in ("agree", "disagree", "ambiguous")},
            "rows": rows}


def validate_two_chord(measured: dict[str, dict], notes: dict[str, list]) -> dict:
    rows: list[dict] = []
    tally: Counter = Counter()
    for number, bar, real, hand, remark in _HAND_TWO_CHORD:
        m = measured[number]
        listed = [r for r in m["two_chord"]["rows"] if r["bar"] == bar]
        assert listed, f"BWV {number} bar {bar}: hand table names a two-chord bar M2 does not list; re-read"
        tally["real" if real else "not_real"] += 1
        rows.append({"work": f"BWV {number}", "bar": bar, "m2": listed[0]["chords"], "hand": hand,
                     "split_real": real, "remark": remark, "notes": _bar_text(notes[number], m["part"], bar)})
    per_work = {f"BWV {n}": {"m2_two_chord_bars": measured[n]["two_chord"]["two_chord_bars"],
                             "hand_read": sum(1 for r in _HAND_TWO_CHORD if r[0] == n),
                             "real": sum(1 for r in _HAND_TWO_CHORD if r[0] == n and r[2])} for n in _FAMILY}
    missed = [{"work": f"BWV {n}", "bar": bar, "hand": hand, "remark": remark,
               "m2_two_chord": any(r["bar"] == bar for r in measured[n]["two_chord"]["rows"]),
               "notes": _bar_text(notes[n], measured[n]["part"], bar)} for n, bar, hand, remark in _HAND_MISSED]
    return {"bars": len(rows), "real": tally["real"], "not_real": tally["not_real"], "per_work": per_work,
            "rows": rows, "hand_two_chord_bars_m2_misses": missed}


def _grid(number: str) -> tuple[tuple[str, str, str | None], ...]:
    """One prelude's root grid as (where, root, alternative): the HAND table where a musician read it,
    else the machine READ table with its flag dropped. Exactly one of the two holds each prelude."""
    assert (number in _HAND_ROOTS) != (number in _READ_ROOTS), (
        f"BWV {number} is in {sum((number in _HAND_ROOTS, number in _READ_ROOTS))} root grids; "
        f"a prelude is hand-read or machine-read, never both and never neither")
    if number in _HAND_ROOTS:
        return _HAND_ROOTS[number]
    return tuple((where, root, alt) for where, root, alt, _flag in _READ_ROOTS[number])


def _hand_sequence(number: str, alternative: bool) -> list[tuple[str, int]]:
    """The roots in order, equal consecutive roots merged; `alternative` takes each alternative reading."""
    out: list[tuple[str, int]] = []
    for where, root, alt in _grid(number):
        pc = name_to_pc(alt if alternative and alt is not None else root)
        if out and out[-1][1] == pc:
            continue
        out.append((where, pc))
    return out


def _hand_chain(m: dict, sequence: list[tuple[str, int]], first: int, last: int, cls: str) -> dict:
    part, spans = m["part"], m["spans"]
    starts = [_time(part, w) for w, _pc in sequence] + [part.bar_start(part.bar_hi + 1)]
    chords = [(sequence[i][0], starts[i], starts[i + 1]) for i in range(first, last + 1)]
    windows = [next(s for s in spans if s.start <= c[1] < s.end) for c in chords]
    basses = [w.window_bass for w in windows]
    roots = [sequence[i][1] for i in range(first, last + 1)]
    lo, hi = int(chords[0][0].split(".")[0]), int(chords[-1][0].split(".")[0])
    return {"class": cls, "bars": [lo, hi], "chords": last - first + 1,
            "roots": " ".join(f"{w}:{PITCH_CLASS_NAMES[pc]}" for w, pc in sequence[first:last + 1]),
            "bass": _bass_block(basses, [name_to_pc(b.rstrip("-0123456789")) == r for b, r in zip(basses, roots)]),
            "m1_bass_pedals_overlapping": _overlapping(lo, hi, m["ctx"]["bass_pedals"]),
            "figures": stat_figure_links(chords, m["ctx"]["tiles"])}


def _alternating_bounds(motions: list[str]) -> list[tuple[int, int, str]]:
    """(first chord, last chord, 'class+class') of maximal period-2 runs of two different chain classes."""
    out: list[tuple[int, int, str]] = []
    for i in range(len(motions) - 1):
        if motions[i] == motions[i + 1] or motions[i] not in _CLASSES or motions[i + 1] not in _CLASSES:
            continue
        j = i + 1
        while j + 1 < len(motions) and motions[j + 1] == motions[j - 1]:
            j += 1
        if j - i + 1 >= _MIN_ALTERNATING_LINKS and not (out and out[-1][1] >= j + 1):
            out.append((i, j + 1, f"{motions[i]}+{motions[i + 1]}"))
    return out


def _hand_chains(m: dict, sequence: list[tuple[str, int]]) -> dict:
    part, regions = m["part"], m["regions"]
    bar_of = [int(w.split(".")[0]) for w, _pc in sequence]
    key_of = [_key_at(regions, _time(part, w)) for w, _pc in sequence]
    motions = [_motion_pcs(a[1], key_of[i], b[1], key_of[i + 1])
               for i, (a, b) in enumerate(zip(sequence, sequence[1:]))]
    chains = [_hand_chain(m, sequence, a, b, cls) for a, b, cls in _chain_bounds(motions)]
    counts = Counter(motions)
    alternating = [{"classes": cls, "bars": [bar_of[a], bar_of[b]], "chords": b - a + 1,
                    "roots": " ".join(f"{w}:{PITCH_CLASS_NAMES[pc]}" for w, pc in sequence[a:b + 1])}
                   for a, b, cls in _alternating_bounds(motions)]
    return {"chords": len(sequence), "links": len(motions),
            "link_shares": {k: round(counts[k] / len(motions), _ROUND) for k in _CLASSES + (_TRITONE,)},
            "chains": chains, "chain_coverage": stat_coverage(part, chains), "period_2_runs": alternating}


def _time(part: Part, where: str) -> Fraction:
    bar, beat = (int(x) for x in where.split("."))
    return part.bar_start(bar) + (beat - 1) * part.beat  # lawcheck: L028 beat index to whole notes


def _root_at(part: Part, spans: list[Span], roots: list[int | None], where: str) -> int | None:
    time = _time(part, where)
    found = [r for s, r in zip(spans, roots) if s.start <= time < s.end]
    assert len(found) <= 1, f"{part.label} {where}: {len(found)} grid spans sound at once"
    return found[0] if found else None


def stat_m2_changes_against_hand(part: Part, spans: list[Span], number: str) -> dict:
    """Every M2 root change (literal runs) scored against the hand root sounding at its onset."""
    hand = [(_time(part, w), name_to_pc(r), None if a is None else name_to_pc(a)) for w, r, a in _grid(number)]
    changes = 0
    differs: list[str] = []
    for segment in _runs(spans):
        for run in segment:
            changes += 1
            sounding = [h for h in hand if h[0] <= run.start][-1]
            if run.root not in (sounding[1], sounding[2]):
                differs.append(f"{_where(run)} m2 {PITCH_CLASS_NAMES[run.root]} hand {PITCH_CLASS_NAMES[sounding[1]]}")
    return {"m2_chord_runs": changes, "hand_root_differs": len(differs), "rows": differs}


def stat_hand_two_chord_bars(m: dict, number: str, chains: list[dict]) -> dict:
    part, ctx, types = m["part"], m["ctx"], m["types"]
    sequence = _hand_sequence(number, alternative=False)
    rows: list[dict] = []
    inside = sorted({int(w.split(".")[0]) for w, _pc in sequence if int(w.split(".")[1]) > 1})
    for bar in inside:
        sounding = [PITCH_CLASS_NAMES[pc] for w, pc in sequence if _time(part, w) <= part.bar_start(bar)][-1:]
        later = [f"{w} {PITCH_CLASS_NAMES[pc]}" for w, pc in sequence if int(w.split(".")[0]) == bar and int(w.split(".")[1]) > 1]
        rows.append({"bar": bar, "at": part.at(bar), "phase_type": types[bar], "roots": sounding + later,
                     "contexts": [k for k, v in _bar_contexts(part, bar, ctx, chains, types).items() if v]})
    baseline = Counter(k for bar in range(part.bar_lo, part.bar_hi + 1)
                       for k, v in _bar_contexts(part, bar, ctx, chains, types).items() if v)
    in_two = Counter(k for row in rows for k in row["contexts"])
    return {"bars": len(rows), "of": part.bars, "share": round(len(rows) / part.bars, _ROUND), "rows": rows,
            "contexts": {k: {"two_chord_bars": in_two[k], "of": len(rows), "all_bars": baseline[k],
                             "baseline_share": round(baseline[k] / part.bars, _ROUND)} for k in _CONTEXTS}}


def stat_roots_against_m2(m: dict, number: str, reader: str) -> dict:
    """One grid scored root by root against M2 and against the functional-root variant, at each grid change."""
    part, spans = m["part"], m["spans"]
    literal, functional = _span_roots(spans, False), _span_roots(spans, True)
    tally: Counter = Counter()
    misses: list[str] = []
    for where, root, alt in _grid(number):
        accepted = {name_to_pc(root)} | ({name_to_pc(alt)} if alt is not None else set())
        m2, fn = _root_at(part, spans, literal, where), _root_at(part, spans, functional, where)
        tally["positions"] += 1
        tally["m2_agree"] += int(m2 in accepted)
        tally["m2_agree_primary"] += int(m2 == name_to_pc(root))
        tally["functional_variant_agree"] += int(fn in accepted)
        tally["functional_variant_agree_primary"] += int(fn == name_to_pc(root))
        if m2 not in accepted:
            misses.append(f"{where} {reader} {root}{'/' + alt if alt else ''} m2 "
                          f"{PITCH_CLASS_NAMES[m2] if m2 is not None else 'unexplained'}")
    return {"positions": tally["positions"], "m2_root_agree_either_reading": tally["m2_agree"],
            "m2_root_agree_primary_reading": tally["m2_agree_primary"],
            "m2_root_disagreement_share": round(1 - tally["m2_agree_primary"] / tally["positions"], _ROUND),
            "functional_variant_root_agree_either_reading": tally["functional_variant_agree"],
            "functional_variant_root_agree_primary_reading": tally["functional_variant_agree_primary"],
            "positions_with_an_alternative": sum(1 for r in _grid(number) if r[2] is not None),
            "m2_misses": misses, "m2_changes_scored": stat_m2_changes_against_hand(part, spans, number)}


def stat_read_flags(number: str, period_2_runs: list[dict]) -> dict:
    """The flag census of one MACHINE-READ grid, and where its OPEN readings land. A period-2 run that
    walks through an open reading is a device resting on a guess: that is the short list worth a
    musician's time, and it is the whole reason the readings carry a flag rather than a silent guess."""
    table = _READ_ROOTS[number]
    unknown = sorted({flag for _w, _r, _a, flag in table} - {_FIRM, _OPEN})
    assert not unknown, f"BWV {number}: _READ_ROOTS carries flag(s) {unknown}, not '{_FIRM}' / '{_OPEN}'"
    opens = [where for where, _root, _alt, flag in table if flag == _OPEN]
    walked = {token.split(":")[0] for run in period_2_runs for token in str(run["roots"]).split()}
    inside = [where for where in opens if where in walked]
    return {"positions": len(table), "firm": sum(1 for r in table if r[3] == _FIRM), "open": len(opens),
            "open_share": round(len(opens) / len(table), _ROUND), "open_positions": opens,
            "open_inside_a_period_2_run": len(inside), "those_positions": inside,
            "read": "an OPEN reading inside a period-2 run is a device drawn through a guessed root; "
                    "put these bars in front of a musician before any rule rests on them"}


def validate_read_roots(measured: dict[str, dict]) -> dict:
    """The MACHINE-READ grids: the same scoring as the hand grids, under their own name, plus the flags.

    Kept apart from `hand_roots` on purpose. A later reader must be able to tell which grids a musician
    verified (_HAND_ROOTS) from which one this tool read with the M2 grid visible (_READ_ROOTS)."""
    out: dict = {}
    for number in _READ:
        m = measured[number]
        read = _hand_chains(m, _hand_sequence(number, alternative=False))
        out[m["part"].label] = (
            {"provenance": "machine-read, unverified by a musician (_READ_ROOTS)"}
            | stat_roots_against_m2(m, number, reader="read")
            | {"flags": stat_read_flags(number, read["period_2_runs"]),
               "read_reading": read,
               "read_alternative_reading": _hand_chains(m, _hand_sequence(number, alternative=True)),
               "read_two_chord_bars": stat_hand_two_chord_bars(m, number, read["chains"])})
    return out


def validate_hand_roots(measured: dict[str, dict]) -> dict:
    out: dict = {}
    for number in _FAMILY:
        m = measured[number]
        part = m["part"]
        hand = _hand_chains(m, _hand_sequence(number, alternative=False))
        out[part.label] = {**stat_roots_against_m2(m, number, reader="hand"),
                           "hand_reading": hand,
                           "hand_alternative_reading": _hand_chains(m, _hand_sequence(number, alternative=True)),
                           "hand_two_chord_bars": stat_hand_two_chord_bars(m, number, hand["chains"])}
    return out


def validate_harmonic_sequences(measured: dict[str, dict]) -> dict:
    rows: list[str] = []
    inside = 0
    total = 0
    for number, m in measured.items():
        for seq in m["ctx"]["harmonic_sequences"]:
            if int(seq["period"]) != 1:
                continue
            total += 1
            lo, hi = int(seq["bars"][0]), int(seq["bars"][1])
            hit = [c for c in m["chains"] if c["bars"][0] <= lo and hi <= c["bars"][1]]
            inside += int(bool(hit))
            rows.append(f"BWV {number} M1 {lo}-{hi} {' '.join(seq['roots'])}: "
                        + (f"inside {hit[0]['class']} chain {hit[0]['bars'][0]}-{hit[0]['bars'][1]}" if hit else "no chain"))
    return {"m1_period_1_sequences": total, "inside_a_chain": inside, "rows": rows}


# ----------------------------------------------------------------------------------------------
# Assembly
# ----------------------------------------------------------------------------------------------

def measure_part(part: Part, docs: dict[str, dict]) -> dict:
    arc_part = docs["arc"]["parts"][part.label]
    regions = _key_regions(part, arc_part)
    keys = _keys_by_bar(part, arc_part)
    spans = _spans(part, docs["implied_harmony"]["parts"][part.label], docs["strands"]["parts"][part.label], regions)
    ctx = _context(part, arc_part, docs["figures"])
    chains = stat_chains(part, spans, ctx)
    types = stat_phase_types(part, ctx)
    return {"part": part, "spans": spans, "ctx": ctx, "chains": chains, "types": types, "keys": keys,
            "regions": regions,
            "two_chord": stat_two_chord_bars(part, spans, ctx, chains, types),
            "transitions": stat_transitions(spans), "degrees": stat_degrees_by_phase_type(spans, types)}


def _part_block(m: dict) -> dict:
    part, ctx, types = m["part"], m["ctx"], m["types"]
    bars_by_type = Counter(types.values())
    out = {"movement": part.movement, "family": part.family, "bars": [part.bar_lo, part.bar_hi],
            "home_key": part.home.name,
            "phase_types": {k: _ranges([b for b, t in types.items() if t == k]) for k in _PHASE_TYPES},
            "phases": [f"{lo}-{hi} {name}" for lo, hi, name in ctx["phases"]],
            "key_regions": _region_spans(m["part"], m["regions"]),
            "apex_block": (f"{ctx['block'][2]} {ctx['block'][0]}-{ctx['block'][1]}"
                           if ctx["block"] is not None else "none: no home-V bass pedal holds the apex"),
            "final_home_return_bar": ctx["return_bar"],
            "link_classes": stat_link_classes(m["spans"]),
            "chain_coverage": stat_coverage(part, m["chains"]), "chains": m["chains"],
            "functional_root_variant": stat_functional_variant(part, m["spans"]),
            "downbeat_chains": stat_downbeat_chains(part, m["spans"]),
            "two_chord_bars": m["two_chord"],
            "transitions": _by_mode(m["transitions"]["counts"], m["transitions"]["cross_region"]),
            "sevenths_and_inversions": stat_sevenths_inversions(m["spans"]),
            "degrees_by_phase_type": _phase_block(m["degrees"]["count"], m["degrees"]["time"], bars_by_type)}
    if part.family:
        hand = stat_hand_grammar(m, part.number)
        out["hand_grammar"] = {"transitions": _by_mode(hand["counts"], hand["cross_region"]),
                               "root_degrees_by_phase_type": _time_block(hand["time"])}
    return out


def _family_block(measured: dict[str, dict]) -> dict:
    counts: Counter = Counter()
    cross: Counter = Counter()
    count: dict[str, Counter] = defaultdict(Counter)
    time: dict[str, Counter] = defaultdict(Counter)
    bars: Counter = Counter()
    contexts: dict[str, Counter] = defaultdict(Counter)
    hand_counts: Counter = Counter()
    hand_cross: Counter = Counter()
    hand_time: dict[str, Counter] = defaultdict(Counter)
    for number in _FAMILY:
        m = measured[number]
        hand = stat_hand_grammar(m, number)
        hand_counts.update(hand["counts"])
        hand_cross.update(hand["cross_region"])
        for kind in _PHASE_TYPES:
            hand_time[kind].update(hand["time"][kind])
        counts.update(m["transitions"]["counts"])
        cross.update(m["transitions"]["cross_region"])
        bars.update(m["types"].values())
        for kind in _PHASE_TYPES:
            count[kind].update(m["degrees"]["count"][kind])
            time[kind].update(m["degrees"]["time"][kind])
        for k, v in m["two_chord"]["contexts"].items():
            contexts[k].update({"two_chord_bars": v["two_chord_bars"], "of": v["of"], "all_clock_bars": v["all_clock_bars"]})
        contexts["_clock"]["bars"] += m["two_chord"]["clock_bars"]
    clock = contexts.pop("_clock")["bars"]
    return {"works": [f"BWV {n}" for n in _FAMILY], "transitions_m2": _by_mode(counts, cross),
            "transitions_hand_roots": _by_mode(hand_counts, hand_cross),
            "root_degrees_by_phase_type_hand": _time_block(hand_time),
            "degrees_by_phase_type_m2": _phase_block(count, time, bars),
            "two_chord_bar_contexts": {k: dict(v) | {"baseline_share": round(v["all_clock_bars"] / clock, _ROUND)}
                                       for k, v in contexts.items()},
            "chain_coverage_m2": {f"BWV {n}": _part_block_coverage(measured[n]["part"], measured[n]["chains"])
                                  for n in _FAMILY}}


def _family_hand(hand_roots: dict) -> dict:
    """The family view on the HAND roots: chain coverage and two-chord bar contexts, pooled."""
    contexts: dict[str, Counter] = defaultdict(Counter)
    bars = 0
    for label, block in hand_roots.items():
        two = block["hand_two_chord_bars"]
        bars += two["of"]
        for k, v in two["contexts"].items():
            contexts[k].update({"two_chord_bars": v["two_chord_bars"], "of": v["of"], "all_bars": v["all_bars"]})
    return {"chain_coverage_hand": {label: {"bars": f"{b['hand_reading']['chain_coverage']['bars']}/"
                                                    f"{b['hand_reading']['chain_coverage']['of']}",
                                            "share": b["hand_reading"]["chain_coverage"]["share"],
                                            "alternative_reading_share": b["hand_alternative_reading"]["chain_coverage"]["share"],
                                            "chains": [f"{c['class']} {c['bars'][0]}-{c['bars'][1]} ({c['chords']} chords)"
                                                       for c in b["hand_reading"]["chains"]]}
                                    for label, b in hand_roots.items()},
            "hand_two_chord_bar_contexts": {k: dict(v) | {"baseline_share": round(v["all_bars"] / bars, _ROUND)}
                                            for k, v in contexts.items()}}


def _part_block_coverage(part: Part, chains: list[dict]) -> dict:
    cov = stat_coverage(part, chains)
    return {"bars": f"{cov['bars']}/{cov['of']}", "share": cov["share"],
            "by_class": {k: f"{v['bars']}/{cov['of']} bars, {v['chains']} chains" for k, v in cov["by_class"].items()
                         if v["chains"]}}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", type=Path, required=True)
    args = ap.parse_args(argv)
    assert args.db.is_file(), f"corpus DB not found: {args.db} (it lives in the main checkout's corpus/)"
    conn = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
    require_current_interpret(conn, str(args.db))
    stamp = to_json(stamp_of(conn, str(args.db)))
    ids = {n: _select(conn, n) for n in _FAMILY + _READ}
    docs = {name: _load_yaml(name) for name in _INPUTS}
    _check_inputs(docs, stamp, ids)
    measured = {n: measure_part(_part(n, ids[n], docs["implied_harmony"]), docs) for n in ids}
    notes = {n: load_movement(conn, ids[n]).rows for n in _FAMILY}
    conn.close()
    hand_roots = validate_hand_roots(measured)
    read_roots = validate_read_roots(measured)
    doc = {"meta": {"measure": "S2 harmonic chains, two-chord bars and the chord-to-chord grammar",
                    "tool": "tools/research/mine_cello_prelude_chains.py",
                    "slice": {"catalog": _CATALOG, "numbers": list(_FAMILY + _READ), "family": list(_FAMILY),
                              "reported_apart": list(_READ), "machine_read": list(_READ),
                              "ordinal": _ORDINAL, "preferred": 1,
                              "query": _SELECT_SQL},
                    "movement_ids": {f"BWV {n}": i for n, i in ids.items()},
                    "part_labels": {f"BWV {n}": _part_label_of(n) for n in ids}, "corpus": stamp,
                    "interpret_version": INTERPRET_VERSION,
                    "inputs": {name: {"path": path.relative_to(_REPO).as_posix(), "sha256": _sha256(path),
                                      "stamp": "asserted equal"} for name, path in _INPUTS.items()},
                    "parameters": {"min_links": _MIN_LINKS, "context_reach_bars": _CONTEXT_REACH_BARS,
                                   "step_max_semitones": PIECE_STEP_MAX_SEMITONES, "apex_block_min_bars": _BLOCK_MIN_BARS}},
           "validation": {"hand_roots": hand_roots,
                          "read_roots": read_roots,
                          "hand_chain_links": validate_links(measured, notes),
                          "hand_two_chord_bars": validate_two_chord(measured, notes),
                          "m1_harmonic_sequences": validate_harmonic_sequences(measured)},
           "family": _family_block(measured) | _family_hand(hand_roots),
           "parts": {measured[n]["part"].label: _part_block(measured[n]) for n in ids}}
    _OUT.write_text(_HEADER + yaml.safe_dump(doc, sort_keys=False, default_flow_style=None, width=140,
                                             allow_unicode=False), encoding="utf-8")
    for n in ids:
        cov = stat_coverage(measured[n]["part"], measured[n]["chains"])
        sys.stdout.write(f"BWV {n}: chains {cov['chains']} covering {cov['bars']}/{cov['of']} bars; two-chord bars "
                         f"{measured[n]['two_chord']['two_chord_bars']}/{measured[n]['two_chord']['clock_bars']}\n")
    sys.stdout.write(f"wrote {_OUT}\n")
    return 0


_HEADER: str = (
    "# HARMONIC CHAINS, TWO-CHORD BARS and the CHORD-TO-CHORD GRAMMAR of Bach's solo-cello preludes (S2).\n"
    "# Measured by tools/research/mine_cello_prelude_chains.py from implied_harmony.yaml (M2 chord grid), arc.yaml (M1 key\n"
    "# regions, cadences, phases), strands.yaml (M3 window bass) and figures.yaml (M4 tiles); method in the tool\n"
    "# docstring. Family = BWV 1007, 1008, 1009; BWV 1010, 1011 intro and 1012 are reported apart, never\n"
    "# pooled. A part is a METRE SEGMENT, so BWV 1011 is its 4/4 intro, bars 1-26. Bars 1-based;\n"
    "# at = (bar - 1) / bars. Chord labels are degrees in the M1 LOCAL key. `parts` and the `_m2` family blocks rest\n"
    "# on the M2 chord reader [READER]; `validation.hand_roots` (a hand root for every chord change of the family)\n"
    "# and the `_hand` family blocks rest on hand reading [HAND]; the two are scored against each other.\n"
    "# `validation.read_roots` holds the same grid for BWV 1010, 1011 intro and 1012, MACHINE-READ [READ]: the\n"
    "# same convention, no musician has checked it, every position flagged `firm` or `open`.\n"
    "# Regenerate: .venv\\Scripts\\python.exe tools\\research\\mine_cello_prelude_chains.py --db <main>\\corpus\\canonical.db\n")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
