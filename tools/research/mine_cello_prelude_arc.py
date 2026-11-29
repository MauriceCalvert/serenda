# lawcheck: M008 measurement tool, one function per statistic
r"""Measure the FORM AND TONAL ARC of Bach's solo-cello preludes (cello-prelude measurement M1).

    .venv\Scripts\python.exe tools\research\mine_cello_prelude_arc.py --db D:\projects\serenda\corpus\canonical.db

Writes data/mined/cello_preludes/arc.yaml. A measurement, never a gate: exit code 0.

POPULATION. The PREFERRED movement 1 of BWV 1007-1012, selected by catalogue (tMovement -> tFile ->
tWork), never by id, measured per METRE SEGMENT, so BWV 1011 is two parts: its 4/4 introduction and its
3/8 fugue (flagged family=false, a possible out-of-family member). BWV 1006/1 (solo-violin Preludio) is
a comparator (family=false). Bars are 1-based everywhere. A POSITION is the start of a bar as a fraction
of its part, (bar - first bar) / bars, so bar 1 is 0.0 (the convention of implied_harmony.yaml and
register.yaml); an END fraction is (last bar - first bar + 1) / bars.

INPUTS, each asserted to carry this corpus's stamp and movement ids:
  * the notes (`load_movement`, both actuators MERGED into one line, junk excluded) and tNote gate
    times (release_tick) for silences;
  * M2's chord grid, data/mined/cello_preludes/implied_harmony.yaml (one row per explained span:
    root, quality, bass). Its known error classes are inherited, not repaired: a triad plus a leapt
    sixth read as the seventh chord a third below, two chords in a bar merged into one seventh
    (BWV 1007 bar 25), a diminished triad keeping a key-tie-broken root (BWV 1007 bar 18);
  * M4's per-bar figure class, stable figure-family passages, melodic sequences and passage returns,
    data/mined/cello_preludes/figures.yaml.

METHOD.
  * TONIC / DOMINANT / PREDOMINANT of a key K are read from pitch-class sets, so a diminished chord's
    root choice cannot hide its function. DOMINANT-TYPE: the chord holds K's leading tone and lies inside
    K's V7 plus its ninth(s) -- V, V7, viio, viio7, vii-half-dim7 and their subsets. TONIC: the chord holds
    K's tonic triad plus at most one tone from K's 7th or 6th (M2 reads a triad plus a leapt sixth as a
    seventh). PREDOMINANT: a root on K's 2nd or 4th degree, a diminished chord on the raised 4th, any
    dominant-type chord of K's V (an applied V/V), or K's tonic triad over K's 5th (cadential six-four).
  * RESOLUTION: a dominant-type span of K followed, with no unexplained span between, by K's tonic. It is
    a CADENCE when the tonic span starts on a bar line; the bass MOVES (both M2's span bass and the lowest
    note on each span's first beat differ -- a V-I over one held bass colours a pedal); the move is not
    interior to a sequence (a harmonic sequence's move other than its last, or an arrival after the first
    bar of one of M4's multi-bar melodic sequences); and either a predominant precedes the dominant group
    or the first-beat bass is CADENTIAL (the dominant on its 5th or leading tone, the tonic on its root).
    STRONG: a predominant precedes and the first-beat bass goes 5 -> 1. Every other resolution is a
    TONICISATION. The first-beat bass is used because M2's bass is the span's lowest note, which in a
    running bar is often the last note of a descending scale.
  * HALF CADENCE: a run on K's V (major or V7), K the home or the local key, starting on a bar line with
    its root as first-beat bass, after a predominant, that then opens a bass pedal on K's 5th, or is held
    >= 2 bars unresolved, or meets a silence, a stream break or the part's end unresolved. A run that is
    the local key's own tonic is an arrival in that key instead; a V/V -> V arrival while the local key is
    still home is kept both as a resolution into V and as a half cadence.
  * HARMONIC SEQUENCE: root runs (M2 spans merged by equal root) whose moves repeat with period 1 (>= 3
    equal moves) or 2 (>= 5 moves, non-zero transposition per leg), runs within a factor 2 in length.
  * LOCAL KEY: a Viterbi path over 24 keys per span weighing four kinds of evidence. CONTRADICTION: per
    bar of the span, 1.0 for every chord pitch class outside the key (major scale; HARMONIC minor, whose
    natural 7th costs 0.5 -- with both 7ths free a minor key would contain its relative major and absorb
    it for nothing). MELODY: the same test on every note of the span at its bar-share. CENTRALITY: 0.5 per
    bar off when the span is the key's tonic (fifteen bars of E minor over an E pedal are E minor, though
    every chord also fits D major). CONFIRMATION: 3.0 off at the tonic span of a graded cadence into the
    key, so one cadence pays for one change. Changing key costs 3.0; the path starts in the home key. The
    unit is the BAR (M2: one chord per bar in every part). A key RUN is CONFIRMED when a graded cadence
    into it falls inside it, ESTABLISHED at >= 3 bars, else PASSING (a tonicisation). The switch cost is
    re-run at 2 and 5; an ABLATION re-runs the reader without each kind of evidence, and every variant and
    tKeyArea itself are scored on the hand-read bars.
  * RELATION: the region's degree in the home key cased by its own mode (`journey_mine.roman`, the
    keyboard journey token). REMOTENESS three ways: SIGNATURE distance (accidentals; relative keys 0), the
    engine's mode-blind tonic FIFTHS distance (`climax_placement.fifths_distance`, the keyboard far point's
    measure) and WEBER-grid steps (fifths, relative, parallel). The FAR POINT per measure is the most remote
    established or confirmed region, ties to the longer, then the later.
  * ENTRY into a region: SEQUENCE when a harmonic or M4 melodic sequence spans the seam, APPLIED DOMINANT
    when a resolution into the region's tonic starts within one span of the seam, PIVOT when the last
    chord before the seam fits the new key, else DIRECT (all that apply are listed, in that order).
  * PEDALS: per bar the BASS ANCHORS are the lowest pitch and any pitch within 2 semitones above it
    struck at least twice as often (the lowest was its neighbour). A BASS pedal is a pitch anchoring >= 2
    consecutive bars: a PEDAL with >= 2 distinct roots above it, else STATIC harmony over its bass. A
    REITERATED pedal is a pitch struck on >= 1/3 of a bar's onsets (and twice) in >= 2 consecutive bars,
    not already a bass pedal over the same bars; UPPER when it is the bar's top note in at least half its
    bars, LOWER when an anchor in half, else INNER. Degrees are given in the home key and in the local key
    at the pedal's start. A pedal BLOCK is a bass pedal of >= 3 bars under changing harmony. Held (tied)
    pedals are invisible: the corpus Duration is an inter-onset interval.
  * REGISTER: the apex / nadir pitch, the bars sounding it, and the band bars whose extreme lies within 2
    semitones (as register.yaml). ARTICULATION at a bar: a SILENCE (a gap >= a sixteenth from the latest
    gate release to the next onset), a STREAM BREAK (an inter-onset interval >= 2x the part's modal one),
    an M4 figure-class change, a multi-stop, the register bands.
  * PHASES: boundary candidates by priority -- 5 a pedal block's start, a return of the opening passage
    (M4); 4 a strong cadence's arrival bar, a half cadence; 3 a plain cadence, a shorter pedal's start,
    the bar after a block ends; 2 the bar after a short pedal ends, a reiterated pedal of >= 3 bars, a
    silence; 1 the start of a new stable figure family (M4). Accepted greedily by priority, then bar, when
    at least max(3 whole notes, a sixteenth of the part) from every accepted boundary and from both ends,
    so parts 26 to 156 whole notes long are cut at one FORM level (re-run flat at 2 and 3 whole notes and
    at a twelfth). A phase is NAMED by the first rule that fires, counting only a pedal that starts within
    a bar of the phase: >= 0.6 of its bars over a bass pedal on the home V (dominant_pedal); on the home I
    as the first phase (tonic_pedal_head), or from 0.75 or as the last (tonic_pedal_close); on another
    degree (pedal_on_<degree>, or pedal_on_<local degree>_of_<local key> away from home); >= 0.6 over a
    reiterated pedal (<position>_reiterated_pedal_on_<degree>); >= 0.5 a return of the opening
    (opening_return, or opening_transposed when M4's return is shifted); the first phase
    (opening_statement); the last (close); >= 0.5 in a harmonic or multi-bar melodic sequence (sequence);
    two or more non-passing keys (modulating_spin); home key (home_spin); else spin_in_<relation>. The
    last phase gains `_to_close` when no rule named it a close.
  * CLOSE: the last 8 bars, bar by bar. EVENTS / SUMMARY / CLAIMS: per part, the opening tonic pedal, the
    first departure, the far points, home cadences (interior, final, any grade), home-region returns and
    the home share of bars, pedal blocks on the home and the local V and whether the apex lies inside,
    silences, returns of the opening, late tonic pedals, the final sonority and the phase names; the
    earlier ad-hoc claims are tested against them.
  * CROSS-CHECKS: tKeyArea per bar (exact, same tonic, same signature), tCadence rows against every
    arrival within one bar, tSection, M2's own bass-pedal list.
  * VALIDATION: hand-read key regions and arrivals, read from the notes and M2's per-bar labels before the
    reader first ran (ambiguous bars left out). They share M2's chord errors, so they test the key and
    cadence logic, not the chord reader. They are NOT a clean hold-out: the reader was revised after
    reading their misses (first run 287/343 key bars with a flat tonic bonus, every resolution rewarded
    and a minor collection holding both 7ths; second 284/343 with harmonic minor and cadence-only
    confirmation, which read BWV 1012's E minor as D major; centrality and melody were then added (310),
    and the cadence bass moved to the first beat with M4's sequences marked interior (312)).
  * KEYBOARD REFERENCE (read, not re-mined; a different population on the frozen 2026-08-03 corpus):
    break_grammar.yaml event crest fractions and far-point positions, prelude_interior_cadence.yaml
    (parsed block by block: its `per_piece_count` line is not valid YAML), prelude_journey.yaml. The
    cello far point is also computed by the keyboard's own rule (tKeyArea areas, mode-blind fifths
    distance, ties to the latest, the catalogue home key) for a like-for-like position.

Deterministic: no RNG, sorted iteration, exact Fractions for time.
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from collections import Counter, defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from analysis.harmony.journey_mine import roman
from analysis.io.canonical_grid import MovementGrid, movement_grid
from analysis.io.canonical_reader import load_movement
from analysis.io.corpus_provenance import require_current_interpret, stamp_of, to_json
from analysis.io.corpus_reader import pitch_name
from common.constants import PITCH_CLASS_NAMES
from corpus.tools.canonical.decorate_key import home_key
from corpus.tools.canonical.decorate_music import name_to_pc
from planner.climax_placement import fifths_distance
from theory.chord_spelling import QUALITY_OFFSETS

_REPO: Path = Path(__file__).resolve().parents[2]
_OUT_DIR: Path = _REPO / "data" / "mined" / "cello_preludes"
_OUT_YAML: Path = _OUT_DIR / "arc.yaml"
_HARMONY_YAML: Path = _OUT_DIR / "implied_harmony.yaml"
_FIGURES_YAML: Path = _OUT_DIR / "figures.yaml"
_KEYBOARD_BREAK: Path = _REPO / "data" / "mined" / "preludes" / "break_grammar.yaml"
# DELIBERATELY the FROZEN 2026-08-03 artefact, not the current `interior_cadence.yaml`.
# The 2026-09-17 rebuild split the cello suites, so the prelude slice now SELECTS BWV
# 1007-1012 -- and a keyboard reference that contains the cello preludes is no longer a
# comparator for them. It also changed what the degree-arrival detector states on the
# same 96 works (338 interior rows -> 462, the additions almost all PAC). Repointing
# this is an operator ruling on the prelude slice, not a rename
# (data/mined/_readme.md; docs/Tier3_Design/algorithmic_fingerprints.md S3).
_KEYBOARD_CADENCE: Path = _REPO / "data" / "mined" / "preludes" / "prelude_interior_cadence.yaml"
_KEYBOARD_JOURNEY: Path = _REPO / "data" / "mined" / "preludes" / "prelude_journey.yaml"

_CATALOG: str = "BWV"
_ORDINAL: int = 1
_CELLO: tuple[str, ...] = ("1007", "1008", "1009", "1010", "1011", "1012")
_COMPARATOR: tuple[str, ...] = ("1006",)
_SEGMENT_NAMES: dict[str, tuple[str, ...]] = {"1011": ("intro", "fugue")}
_OUT_OF_FAMILY: frozenset[str] = frozenset({"BWV 1011 fugue", "BWV 1006"})
_SELECT_SQL: str = (
    "SELECT m.ID, w.catalog_number FROM tMovement m JOIN tFile f ON f.ID = m.file "
    "JOIN tWork w ON w.ID = f.work WHERE m.preferred = 1 AND w.catalog = ? AND m.ordinal = ? "
    "AND w.catalog_number = ?")
_TICK_SQL: str = (
    "SELECT n.onset_tick, n.release_tick FROM tNote n JOIN tActuator a ON a.ID = n.actuator "
    "LEFT JOIN tNoteJunk j ON j.note = n.ID WHERE a.movement = ? AND j.note IS NULL "
    "ORDER BY n.onset_tick, n.release_tick")

_TIME_GRID: int = 7680                     # holds the corpus's ppq 384 and 480 grids exactly
_PC: int = 12
_MAJOR: str = "major"
_MINOR: str = "minor"
_MODES: tuple[str, str] = (_MAJOR, _MINOR)
# Collections above the tonic: the major scale; natural minor plus the raised 7th (a pivot's fit).
_COLLECTION: dict[str, frozenset[int]] = {_MAJOR: frozenset({0, 2, 4, 5, 7, 9, 11}),
                                          _MINOR: frozenset({0, 2, 3, 5, 7, 8, 10, 11})}
# The key reader's cost-free collections: the major scale; HARMONIC minor. The minor key's natural 7th
# costs a fraction, so a minor key's collection is not a superset of its relative major's (with both
# 7ths free the relative minor would absorb every major-key stretch at no cost).
_FREE: dict[str, frozenset[int]] = {_MAJOR: frozenset({0, 2, 4, 5, 7, 9, 11}),
                                    _MINOR: frozenset({0, 2, 3, 5, 7, 8, 11})}
_NATURAL_SEVENTH: int = 10
_NATURAL_SEVENTH_COST: float = 0.5
_TONIC_TRIAD: dict[str, frozenset[int]] = {_MAJOR: frozenset({0, 4, 7}), _MINOR: frozenset({0, 3, 7})}
# One extra tone a tonic may carry: its seventh or its sixth (M2 reads G + a leapt E as Em7).
_TONIC_EXTRA: dict[str, frozenset[int]] = {_MAJOR: frozenset({11, 9}), _MINOR: frozenset({10, 8})}
# Dominant-type: V7 plus ninth(s), relative to the tonic; must hold the leading tone.
_DOMINANT_SET: dict[str, frozenset[int]] = {_MAJOR: frozenset({7, 11, 2, 5, 8, 9}),
                                            _MINOR: frozenset({7, 11, 2, 5, 8})}
_LEADING_TONE: int = 11
_DOMINANT: int = 7
_SUPERTONIC: int = 2
_SUBDOMINANT: int = 5
_RAISED_FOURTH: int = 6
_DIMINISHED: frozenset[str] = frozenset({"diminished", "dim7", "halfdim7"})
_DOMINANT_QUALITIES: frozenset[str] = frozenset({"major", "dom7"})

# Key reader (docstring); costs per bar of span length.
_MISFIT: float = 1.0
_CADENCE_BONUS: float = 3.0            # one graded cadence pays for one key change
_TONIC_BONUS: float = 0.5              # per bar of the key's tonic chord: half one contradiction
_NOTE_MISFIT: float = 1.0              # per bar-share of notes outside the key: a bar of them = one chord misfit
_SWITCH: float = 3.0
_SWITCH_VARIANTS: tuple[float, ...] = (2.0, 3.0, 5.0)
_ESTABLISH_BARS: Fraction = Fraction(3)
_EPS: float = 1e-9

# Harmonic sequences.
_SEQ_MIN_MOVES: dict[int, int] = {1: 3, 2: 5}
_SEQ_LENGTH_RATIO: int = 2
# Half cadence: bars a V must be held.
_HC_HOLD_BARS: Fraction = Fraction(2)

# Articulation.
_SILENCE_MIN: Fraction = Fraction(1, 16)
_BREAK_FACTOR: int = 2
_EXTREME_BAND: int = 2

# Pedals.
_NEIGHBOUR_SPAN: int = 2
_NEIGHBOUR_RATIO: int = 2
_PEDAL_MIN_BARS: int = 2
_REITERATED_SHARE: Fraction = Fraction(1, 3)
_REITERATED_MIN_COUNT: int = 2
_REITERATED_PHASE_BARS: int = 3

# Phases.
# A phase lasts at least 3 whole notes AND a sixteenth of its part, so the six preludes (26 to 156 whole
# notes long) are segmented at one FORM level rather than at each one's bar length. Variants re-run it.
_MIN_PHASE_WHOLE: Fraction = Fraction(3)
_MIN_PHASE_SHARE: Fraction = Fraction(1, 16)
_PHASE_VARIANTS: dict[str, tuple[Fraction, Fraction]] = {
    "flat_2_whole_notes": (Fraction(2), Fraction(0)), "flat_3_whole_notes": (Fraction(3), Fraction(0)),
    "3_whole_or_a_12th_of_the_part": (Fraction(3), Fraction(1, 12))}
_COVER_PEDAL: float = 0.6
_COVER_RETURN: float = 0.5
_COVER_SEQUENCE: float = 0.5
_LATE_TONIC_PEDAL: float = 0.75
_PRI_BLOCK: int = 5          # a bass pedal of >= _PEDAL_BLOCK_BARS under changing harmony; a return of the opening
_PRI_CADENCE: int = 4        # a strong cadence; a half cadence
_PRI_PEDAL: int = 3          # a plain cadence; a shorter bass pedal
_PRI_MINOR: int = 2          # a reiterated pedal of >= _REITERATED_PHASE_BARS; a silence
_PRI_FIGURE: int = 1         # a new stable figure family
_PEDAL_BLOCK_BARS: int = 3
_CLOSE_BARS: int = 8

# Earlier-claim windows (the 2026-09-16 ad-hoc claims, tested here).
_CLAIM_INTERIOR: tuple[float, float] = (0.43, 0.62)
_CLAIM_DOMINANT_PEDAL: tuple[float, float] = (0.51, 0.74)
_CLAIM_TONIC_CLOSE: float = 0.85

# HAND-READ KEY REGIONS, written from the notes and M2's per-bar labels before this reader first ran,
# at REGION granularity (a 1-2 bar tonicisation belongs to its surrounding key). Bars not listed were
# ambiguous to the reader and are not scored.
_HAND_KEYS: tuple[tuple[str, int, int, str], ...] = (
    ("BWV 1007", 1, 5, "G major"), ("BWV 1007", 6, 10, "D major"), ("BWV 1007", 15, 26, "G major"),
    ("BWV 1007", 29, 30, "G major"), ("BWV 1007", 37, 42, "G major"),
    ("BWV 1008", 1, 3, "D minor"), ("BWV 1008", 4, 13, "F major"), ("BWV 1008", 16, 24, "A minor"),
    ("BWV 1008", 27, 36, "D minor"), ("BWV 1008", 39, 46, "D minor"), ("BWV 1008", 50, 54, "G minor"),
    ("BWV 1008", 55, 63, "D minor"),
    ("BWV 1009", 1, 6, "C major"), ("BWV 1009", 12, 14, "G major"), ("BWV 1009", 16, 28, "A minor"),
    ("BWV 1009", 29, 36, "C major"), ("BWV 1009", 45, 46, "C major"), ("BWV 1009", 49, 58, "C major"),
    ("BWV 1009", 62, 67, "C major"), ("BWV 1009", 70, 88, "C major"),
    ("BWV 1010", 1, 11, "D# major"), ("BWV 1010", 14, 16, "A# major"), ("BWV 1010", 17, 19, "D# major"),
    ("BWV 1010", 22, 25, "F minor"), ("BWV 1010", 26, 29, "C minor"), ("BWV 1010", 31, 37, "F minor"),
    ("BWV 1010", 38, 40, "D# major"), ("BWV 1010", 44, 64, "G minor"), ("BWV 1010", 65, 67, "F minor"),
    ("BWV 1010", 71, 80, "D# minor"), ("BWV 1010", 81, 91, "D# major"),
    ("BWV 1011 intro", 1, 9, "C minor"), ("BWV 1011 intro", 15, 17, "D# major"),
    ("BWV 1011 intro", 19, 26, "G minor"),
    ("BWV 1012", 1, 6, "D major"), ("BWV 1012", 7, 17, "A major"), ("BWV 1012", 19, 33, "E minor"),
    ("BWV 1012", 34, 47, "B minor"), ("BWV 1012", 52, 59, "G major"), ("BWV 1012", 62, 65, "D major"),
    ("BWV 1012", 68, 88, "D major"), ("BWV 1012", 92, 104, "D major"),
)
# HAND-READ ARRIVALS (authentic resolutions a listener hears as an arrival), same provenance: the
# arrival bar and its key. BWV 1007 bar 25 is a within-bar V7-I that M2 merges into one chord.
_HAND_ARRIVALS: tuple[tuple[str, int, str], ...] = (
    ("BWV 1007", 7, "D major"), ("BWV 1007", 10, "D major"), ("BWV 1007", 12, "A minor"),
    ("BWV 1007", 19, "G major"), ("BWV 1007", 25, "G major"), ("BWV 1007", 28, "D major"),
    ("BWV 1007", 42, "G major"),
    ("BWV 1008", 19, "A minor"), ("BWV 1008", 24, "A minor"), ("BWV 1008", 31, "D minor"),
    ("BWV 1008", 34, "D minor"), ("BWV 1008", 36, "D minor"), ("BWV 1008", 63, "D minor"),
    ("BWV 1009", 13, "G major"), ("BWV 1009", 18, "A minor"), ("BWV 1009", 88, "C major"),
    ("BWV 1010", 9, "D# major"), ("BWV 1010", 15, "A# major"), ("BWV 1010", 27, "C minor"),
    ("BWV 1010", 39, "D# major"), ("BWV 1010", 45, "G minor"), ("BWV 1010", 91, "D# major"),
    ("BWV 1012", 50, "D major"), ("BWV 1012", 64, "D major"), ("BWV 1012", 84, "D major"),
    ("BWV 1012", 92, "D major"),
)

Key = tuple[int, str]


# ----------------------------------------------------------------------------------------------
# Data
# ----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Part:
    label: str
    number: str
    name: str
    movement: int
    num: int
    den: int
    at_whole: Fraction
    bars_before: int
    bar_lo: int
    bar_hi: int
    home: Key

    @property
    def bar_len(self) -> Fraction:
        return Fraction(self.num, self.den)

    @property
    def bars(self) -> int:
        return self.bar_hi - self.bar_lo + 1

    @property
    def family(self) -> bool:
        return self.label not in _OUT_OF_FAMILY

    def bar_start(self, bar: int) -> Fraction:
        return self.at_whole + (bar - self.bars_before - 1) * self.bar_len

    def frac(self, bar: int) -> float:
        return round((bar - self.bar_lo) / self.bars, 3)

    def end_frac(self, bar: int) -> float:
        return round((bar - self.bar_lo + 1) / self.bars, 3)


@dataclass(frozen=True)
class Note:
    onset: Fraction
    midi: int
    bar: int


@dataclass(frozen=True)
class Span:
    index: int
    bar: int
    beat_lo: int
    onset: Fraction
    whole: Fraction
    root: int | None
    quality: str | None
    bass: int | None          # M2's bass pitch class: the span's lowest note, or its bass pedal
    label: str | None
    beat: Fraction
    beat_bass: int | None     # pitch class of the lowest note struck on the span's first beat

    @property
    def sounding(self) -> bool:
        return self.root is not None

    @property
    def pcs(self) -> frozenset[int]:
        assert self.root is not None and self.quality is not None, f"span {self.index} has no chord"
        return frozenset((self.root + o) % _PC for o in QUALITY_OFFSETS[self.quality])  # lawcheck: L028 pitch-class fold


@dataclass(frozen=True)
class Run:
    index: int
    root: int
    spans: tuple[int, ...]
    bar_lo: int
    bar_hi: int
    whole: Fraction


@dataclass(frozen=True)
class Resolution:
    key: Key
    dominant: int          # span index of the resolving dominant
    group_start: int       # span index of the first dominant of the group
    tonic: int             # span index of the tonic


@dataclass(frozen=True)
class Context:
    part: Part
    notes: list[Note]
    bar_notes: dict[int, list[Note]]
    spans: list[Span]
    runs: list[Run]
    run_of_span: dict[int, int]
    silences: list[tuple[Fraction, Fraction, int]]
    breaks: list[tuple[Fraction, Fraction, int]]
    classes: dict[int, str]
    family_passages: list[tuple[int, int, str]]
    melodic_sequences: list[tuple[int, int, str]]
    opening_returns: list[tuple[int, int, int]]     # (bar lo, bar hi, transposition in semitones)


# ----------------------------------------------------------------------------------------------
# Keys and chords
# ----------------------------------------------------------------------------------------------

def _rel(pcs: frozenset[int], tonic: int) -> frozenset[int]:
    return frozenset((p - tonic) % _PC for p in pcs)  # lawcheck: L028 pitch-class fold


def _key_name(key: Key) -> str:
    return f"{PITCH_CLASS_NAMES[key[0]]} {key[1]}"


def _parse_key(text: str) -> Key:
    root, _, mode = text.rpartition(" ")
    assert mode in _MODES, f"key {text!r}: mode must be major or minor"
    return (name_to_pc(root), mode)


def _engine_key(key: Key) -> str:
    return PITCH_CLASS_NAMES[key[0]] + ("m" if key[1] == _MINOR else "")


def _tonic_kind(span: Span, key: Key) -> str | None:
    """'triad' | 'extra' when the span is the key's tonic, else None."""
    if not span.sounding:
        return None
    rel = _rel(span.pcs, key[0])
    triad = _TONIC_TRIAD[key[1]]
    if not triad <= rel:
        return None
    extra = rel - triad
    if not extra:
        return "triad"
    if len(extra) == 1 and extra <= _TONIC_EXTRA[key[1]]:
        return "extra"
    return None


def _is_dominant(span: Span, key: Key) -> bool:
    if not span.sounding:
        return False
    rel = _rel(span.pcs, key[0])
    return _LEADING_TONE in rel and rel <= _DOMINANT_SET[key[1]]


def _is_predominant(span: Span, key: Key) -> bool:
    if not span.sounding:
        return False
    assert span.root is not None and span.quality is not None
    step = (span.root - key[0]) % _PC  # lawcheck: L028 pitch-class fold
    if step in (_SUPERTONIC, _SUBDOMINANT):
        return True
    if step == _RAISED_FOURTH and span.quality in _DIMINISHED:
        return True
    if _is_dominant(span, ((key[0] + _DOMINANT) % _PC, _MAJOR)):  # lawcheck: L028 the key's V as a key
        return True
    return _tonic_kind(span, key) is not None and span.bass is not None and (span.bass - key[0]) % _PC == _DOMINANT  # lawcheck: L028 pitch-class fold


def _fits(span: Span, key: Key) -> bool:
    return span.sounding and _rel(span.pcs, key[0]) <= _COLLECTION[key[1]]


def _signature_position(key: Key) -> int:
    major_tonic = key[0] if key[1] == _MAJOR else (key[0] + 3) % _PC  # lawcheck: L028 relative major a minor third up
    return (major_tonic * 7) % _PC  # lawcheck: L028 fifths index of a major tonic


def _signature_distance(key: Key, home: Key) -> int:
    d = abs(_signature_position(key) - _signature_position(home))
    return min(d, _PC - d)


def _weber_table(home: Key) -> dict[Key, int]:
    """Breadth-first steps from home over fifth up/down (same mode), relative and parallel."""
    dist: dict[Key, int] = {home: 0}
    frontier: list[Key] = [home]
    while frontier:
        nxt: list[Key] = []
        for t, m in frontier:
            relative: Key = ((t + 9) % _PC, _MINOR) if m == _MAJOR else ((t + 3) % _PC, _MAJOR)  # lawcheck: L028 relative key
            parallel: Key = (t, _MINOR if m == _MAJOR else _MAJOR)
            for k in (((t + 7) % _PC, m), ((t + 5) % _PC, m), relative, parallel):  # lawcheck: L028 fifth neighbours
                if k not in dist:
                    dist[k] = dist[(t, m)] + 1
                    nxt.append(k)
        frontier = sorted(nxt)
    return dist


def _distances(key: Key, home: Key) -> dict[str, int]:
    return {"signature": _signature_distance(key, home),
            "fifths_mode_blind": fifths_distance(key=_engine_key(key), home=_engine_key(home)),
            "weber": _weber_table(home)[key]}


def _relation(key: Key, home: Key) -> str:
    return roman(root_pc=key[0], tonic_pc=home[0], tonic_mode=home[1], token_mode=key[1])


def _pedal_degree(pc: int, key: Key) -> str:
    return roman(root_pc=pc, tonic_pc=key[0], tonic_mode=key[1], token_mode=_MAJOR)


# ----------------------------------------------------------------------------------------------
# Loading
# ----------------------------------------------------------------------------------------------

def _select(conn: sqlite3.Connection, numbers: tuple[str, ...]) -> dict[str, int]:
    out: dict[str, int] = {}
    for number in numbers:
        rows = conn.execute(_SELECT_SQL, (_CATALOG, _ORDINAL, number)).fetchall()
        assert len(rows) == 1, (
            f"{_CATALOG} {number} movement {_ORDINAL}: {len(rows)} preferred movements, expected exactly "
            f"one. Check tWork/tMovement for the catalogue entry.")
        out[number] = int(rows[0][0])
    return out


def _load_yaml(path: Path) -> dict:
    assert path.is_file(), (
        f"{path} is missing. It is an input of this measurement: regenerate it with its own tool "
        f"(tools/research/mine_cello_prelude_harmony.py or tools/research/mine_cello_prelude_figures.py) first.")
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(doc, dict), f"{path}: expected a YAML mapping at the top"
    return doc


def _check_inputs(harmony: dict, figures: dict, stamp: dict, ids: dict[str, int]) -> None:
    assert harmony["meta"]["corpus"] == stamp, (
        f"{_HARMONY_YAML} was measured on another corpus generation ({harmony['meta']['corpus']}); "
        f"re-run tools/research/mine_cello_prelude_harmony.py on this DB first.")
    assert figures["meta"]["corpus"] == stamp, (
        f"{_FIGURES_YAML} was measured on another corpus generation; re-run "
        f"tools/research/mine_cello_prelude_figures.py on this DB first.")
    for number, movement in ids.items():
        label = f"BWV {number}"
        found = harmony["meta"]["movements"].get(label) or harmony["meta"]["comparator"].get(label)
        assert found == movement, f"{_HARMONY_YAML}: {label} is movement {found}, the DB says {movement}"
        assert figures["meta"]["movement_ids"][number] == movement, (
            f"{_FIGURES_YAML}: BWV {number} is movement {figures['meta']['movement_ids'][number]}, "
            f"the DB says {movement}")


def _parts(conn: sqlite3.Connection, number: str, movement: int, last_bar: int) -> list[Part]:
    grid: MovementGrid = movement_grid(conn, movement)
    home = home_key(conn, movement)
    assert home is not None, f"BWV {number}: the catalogue states no home key"
    segs = grid.metre.segments
    names = _SEGMENT_NAMES.get(number, ())
    assert not names or len(names) == len(segs), (
        f"BWV {number}: {len(segs)} metre segments but {len(names)} names in _SEGMENT_NAMES")
    parts: list[Part] = []
    for index, seg in enumerate(segs):
        hi = segs[index + 1].bars_before if index + 1 < len(segs) else last_bar
        name = names[index] if names else "whole"
        label = f"BWV {number}" if name == "whole" else f"BWV {number} {name}"
        parts.append(Part(label=label, number=number, name=name, movement=movement, num=seg.num,
                          den=seg.den, at_whole=seg.at_whole, bars_before=seg.bars_before,
                          bar_lo=seg.bars_before + 1, bar_hi=hi, home=(int(home[0]), str(home[1]))))
    return parts


def _notes(conn: sqlite3.Connection, movement: int) -> list[Note]:
    piece = load_movement(conn, movement)
    return sorted((Note(onset=Fraction(r.offset).limit_denominator(_TIME_GRID), midi=r.midi, bar=r.bar)
                   for r in piece.rows), key=lambda n: (n.onset, n.midi))


def _silences(conn: sqlite3.Connection, movement: int) -> list[tuple[Fraction, Fraction, int]]:
    """(onset after the gap, gap in whole notes, bar of that onset) from the MIDI gates."""
    grid: MovementGrid = movement_grid(conn, movement)
    out: list[tuple[Fraction, Fraction, int]] = []
    latest: Fraction | None = None
    for onset_tick, release_tick in conn.execute(_TICK_SQL, (movement,)):
        onset = grid.offset(onset_tick=int(onset_tick))
        release = grid.offset(onset_tick=int(release_tick))
        if latest is not None and onset - latest >= _SILENCE_MIN:
            out.append((onset, onset - latest, grid.bar_beat(onset_tick=int(onset_tick))[0]))
        latest = release if latest is None else max(latest, release)
    return out


def _spans(part: Part, block: dict, notes: list[Note]) -> list[Span]:
    """M2's grid rows as spans. The first-beat bass is the accented bass an arrival is heard on: M2's own
    bass is the span's lowest note, which in a running bar is often the last note of a descending scale."""
    cols = block["grid_columns"]
    out: list[Span] = []
    for row in block["grid"]:
        d = dict(zip(cols, row))
        whole = Fraction(d["whole_notes"]).limit_denominator(_TIME_GRID)
        beat = whole / int(d["beats"])
        bar = int(d["bar"])
        assert part.bar_lo <= bar <= part.bar_hi, f"{part.label}: M2 grid row at bar {bar} is outside the part"
        onset = part.bar_start(bar) + (int(d["beat_lo"]) - 1) * beat
        first_beat = [n.midi for n in notes if onset <= n.onset < onset + beat]
        out.append(Span(index=len(out), bar=bar, beat_lo=int(d["beat_lo"]), onset=onset, whole=whole,
                        root=d["root_pc"], quality=d["quality"], bass=d["bass_pc"], label=d["degree_home"], beat=beat,
                        beat_bass=min(first_beat) % _PC if first_beat else None))  # lawcheck: L028 pitch-class fold
    return out


def _runs(spans: list[Span]) -> tuple[list[Run], dict[int, int]]:
    """Consecutive sounding spans sharing a root; an unexplained span breaks the chain."""
    runs: list[Run] = []
    of_span: dict[int, int] = {}
    open_run: list[Span] = []

    def close() -> None:
        if not open_run:
            return
        run = Run(index=len(runs), root=int(open_run[0].root), spans=tuple(s.index for s in open_run),  # type: ignore[arg-type]
                  bar_lo=open_run[0].bar, bar_hi=open_run[-1].bar, whole=sum((s.whole for s in open_run), Fraction(0)))
        for s in open_run:
            of_span[s.index] = run.index
        runs.append(run)
        open_run.clear()

    for s in spans:
        if not s.sounding:
            close()
            continue
        if open_run and open_run[-1].root != s.root:
            close()
        open_run.append(s)
    close()
    return runs, of_span


def _figure_section(figures: dict, part: Part) -> dict:
    sections = figures["movements"][part.number]["sections"]
    found = [s for s in sections if s["bars"] == [part.bar_lo, part.bar_hi]]
    assert len(found) == 1, f"{_FIGURES_YAML}: no single section with bars {part.bar_lo}-{part.bar_hi} for {part.label}"
    return found[0]


def _bar_range(text: str) -> tuple[int, int]:
    lo, _, hi = text.partition("-")
    return int(lo), int(hi or lo)


def _classes(section: dict) -> dict[int, str]:
    out: dict[int, str] = {}
    for item in section["figures"]["bar_class_strip"]:
        span, _, rest = str(item).partition(":")
        lo, hi = _bar_range(span)
        for bar in range(lo, hi + 1):
            out[bar] = rest.split()[0]
    return out


def _family_passages(section: dict) -> list[tuple[int, int, str]]:
    out: list[tuple[int, int, str]] = []
    for item in section["figures"]["stable_family_passages"]:
        span, _, family = str(item).partition(":")
        lo, hi = _bar_range(span)
        out.append((lo, hi, family))
    return out


def _melodic_sequences(section: dict) -> list[tuple[int, int, str]]:
    """M4's sequences whose legs are a bar or longer (the multi-bar ones a phase can be named by)."""
    out: list[tuple[int, int, str]] = []
    for seq in section["sequences"]:
        if Fraction(str(seq["leg_bars"])) < 1:
            continue
        out.append((int(seq["bars"][0]), int(seq["bars"][1]), str(seq["tier"])))
    return out


def _opening_returns(section: dict, part: Part) -> list[tuple[int, int, int]]:
    """Returns (M4) of a passage that begins in the part's first two bars, with their transposition."""
    return sorted((int(r["returns_at"][0]), int(r["returns_at"][1]), int(r["shift"]))
                  for r in section["returns"]["passage_returns"] if int(r["bars"][0]) <= part.bar_lo + 1)


def _stream_breaks(part: Part, notes: list[Note]) -> list[tuple[Fraction, Fraction, int]]:
    onsets = sorted({n.onset for n in notes})
    bar_of = {n.onset: n.bar for n in notes}
    iois = [(onsets[i], onsets[i + 1] - onsets[i]) for i in range(len(onsets) - 1)]
    counts = Counter(i for _o, i in iois)
    currency = min(counts, key=lambda d: (-counts[d], d))
    return [(o, i, bar_of[o]) for o, i in iois if i >= _BREAK_FACTOR * currency]


def _context(part: Part, notes: list[Note], silences: list, block: dict, section: dict) -> Context:
    mine = [n for n in notes if part.bar_lo <= n.bar <= part.bar_hi]
    bar_notes: dict[int, list[Note]] = defaultdict(list)
    for n in mine:
        bar_notes[n.bar].append(n)
    spans = _spans(part, block, mine)
    runs, of_span = _runs(spans)
    return Context(part=part, notes=mine, bar_notes=dict(bar_notes), spans=spans, runs=runs, run_of_span=of_span,
                   silences=[s for s in silences if part.bar_lo <= s[2] <= part.bar_hi],
                   breaks=_stream_breaks(part, mine), classes=_classes(section),
                   family_passages=_family_passages(section), melodic_sequences=_melodic_sequences(section),
                   opening_returns=_opening_returns(section, part))


# ----------------------------------------------------------------------------------------------
# Resolutions, sequences, the key path
# ----------------------------------------------------------------------------------------------

_ALL_KEYS: tuple[Key, ...] = tuple((t, m) for t in range(_PC) for m in _MODES)


def resolutions(ctx: Context) -> list[Resolution]:
    out: list[Resolution] = []
    spans = ctx.spans
    for i in range(len(spans) - 1):
        a, b = spans[i], spans[i + 1]
        if not (a.sounding and b.sounding) or a.pcs == b.pcs:
            continue
        for key in _ALL_KEYS:
            if _tonic_kind(b, key) is None or not _is_dominant(a, key):
                continue
            start = i
            while start > 0 and _is_dominant(spans[start - 1], key):
                start -= 1
            out.append(Resolution(key=key, dominant=i, group_start=start, tonic=i + 1))
    return out


def harmonic_sequences(ctx: Context) -> list[dict]:
    """Chains of root runs whose moves repeat with period 1 or 2 (docstring)."""
    runs = ctx.runs
    # move m joins run m to run m + 1; it is a harmonic move only when the two runs are contiguous.
    adjacent = [runs[i + 1].spans[0] == runs[i].spans[-1] + 1 for i in range(len(runs) - 1)]
    moves = [(runs[i + 1].root - runs[i].root) % _PC for i in range(len(runs) - 1)]  # lawcheck: L028 root motion
    found: list[tuple[int, int, int]] = []
    for period in (1, 2):
        i = 0
        while i < len(moves):
            if not adjacent[i]:
                i += 1
                continue
            j = i
            while j + 1 < len(moves) and adjacent[j + 1] and (j + 1 - i < period or moves[j + 1] == moves[j + 1 - period]):
                j += 1
            count = j - i + 1
            transposition = sum(moves[i:i + period]) % _PC  # lawcheck: L028 leg transposition
            lengths = [runs[k].whole for k in range(i, j + 2)]
            regular = max(lengths) <= _SEQ_LENGTH_RATIO * min(lengths)
            reducible = period == 2 and count >= 2 and moves[i] == moves[i + 1]
            if count >= _SEQ_MIN_MOVES[period] and transposition != 0 and regular and not reducible:
                found.append((i, j, period))
                i = j + 1
            else:
                i += 1
    kept = [f for f in found if not any(g != f and g[0] <= f[0] and f[1] <= g[1] for g in found)]
    out: list[dict] = []
    for i, j, period in sorted(kept):
        out.append({"move_lo": i, "move_hi": j, "period": period, "run_lo": i, "run_hi": j + 1,
                    "bars": [runs[i].bar_lo, runs[j + 1].bar_hi],
                    "roots": [PITCH_CLASS_NAMES[runs[k].root] for k in range(i, j + 2)],
                    "moves_semitones": moves[i:j + 1],
                    "transposition_per_leg": sum(moves[i:i + period]) % _PC})  # lawcheck: L028 leg transposition
    return out


def _misfit(span: Span, key: Key) -> float:
    rel = _rel(span.pcs, key[0])
    cost = _MISFIT * len(rel - _FREE[key[1]])
    if key[1] == _MINOR and _NATURAL_SEVENTH in rel:
        cost -= _MISFIT - _NATURAL_SEVENTH_COST
    return cost


def _note_mass(ctx: Context) -> list[dict[int, float]]:
    """Per span, bar-shares of sounding pitch classes: each note weighs its onset group's IOI clipped to the span."""
    part = ctx.part
    onsets = sorted({n.onset for n in ctx.notes})
    ioi = {o: (onsets[i + 1] if i + 1 < len(onsets) else part.bar_start(part.bar_hi + 1)) - o for i, o in enumerate(onsets)}
    out: list[dict[int, float]] = []
    for s in ctx.spans:
        end = s.onset + s.whole
        mass: dict[int, float] = defaultdict(float)
        for n in ctx.notes:
            if s.onset <= n.onset < end:
                mass[n.midi % _PC] += float(min(ioi[n.onset], end - n.onset) / part.bar_len)  # lawcheck: L028 pitch-class fold
        out.append(dict(mass))
    return out


def _note_misfit(mass: dict[int, float], key: Key) -> float:
    cost = 0.0
    for pc, weight in mass.items():
        rel = (pc - key[0]) % _PC  # lawcheck: L028 pitch-class fold
        if rel in _FREE[key[1]]:
            continue
        cost += weight * (_NATURAL_SEVENTH_COST if key[1] == _MINOR and rel == _NATURAL_SEVENTH else 1.0)
    return _NOTE_MISFIT * cost


@dataclass(frozen=True)
class Reader:
    """Which evidence the key reader weighs; the default uses all of it (docstring), the rest are the ablation."""
    tonic: bool = True
    notes: bool = True
    cadences: bool = True


_READERS: dict[str, Reader] = {
    "full": Reader(), "no_tonic_centrality": Reader(tonic=False), "no_note_evidence": Reader(notes=False),
    "chords_and_cadences_only": Reader(tonic=False, notes=False), "no_cadence_bonus": Reader(cadences=False)}


def key_path(ctx: Context, cads: list[dict], switch: float, reader: Reader = Reader()) -> list[Key]:
    """Viterbi over 24 keys per span (docstring): chord and note misfit, tonic centrality, graded-cadence bonus."""
    part = ctx.part
    bonus: set[tuple[int, Key]] = {(c["_tonic_span"], _parse_key(c["key"])) for c in cads if c["grade"] != "tonicisation"}
    masses = _note_mass(ctx) if reader.notes else [{} for _s in ctx.spans]
    emissions: list[list[float]] = []
    for s, mass in zip(ctx.spans, masses):
        bars = float(s.whole / part.bar_len)
        row: list[float] = []
        for key in _ALL_KEYS:
            cost = _note_misfit(mass, key)
            if not s.sounding:
                row.append(cost)
                continue
            cost += bars * _misfit(s, key)
            if reader.tonic and _tonic_kind(s, key) is not None:
                cost -= bars * _TONIC_BONUS
            if reader.cadences and (s.index, key) in bonus:
                cost -= _CADENCE_BONUS
            row.append(cost)
        emissions.append(row)
    home_i = _ALL_KEYS.index(part.home)
    cost = [e + (0.0 if k == home_i else switch) for k, e in enumerate(emissions[0])]
    back: list[list[int]] = []
    for row in emissions[1:]:
        best = min(range(len(cost)), key=lambda k: (cost[k], k != home_i, k))
        new: list[float] = []
        ptr: list[int] = []
        for k, e in enumerate(row):
            if cost[k] <= cost[best] + switch + _EPS:
                new.append(cost[k] + e)
                ptr.append(k)
            else:
                new.append(cost[best] + switch + e)
                ptr.append(best)
        back.append(ptr)
        cost = new
    k = min(range(len(cost)), key=lambda i: (cost[i], i != home_i, i))
    path = [k]
    for ptr in reversed(back):
        k = ptr[k]
        path.append(k)
    return [_ALL_KEYS[i] for i in reversed(path)]


def bar_keys(ctx: Context, path: list[Key]) -> dict[int, Key]:
    """The key holding the most chord time in each bar (ties to the key at the bar's first span)."""
    time: dict[int, Counter] = defaultdict(Counter)
    first: dict[int, Key] = {}
    for s, key in zip(ctx.spans, path):
        time[s.bar][key] += s.whole
        first.setdefault(s.bar, key)
    out: dict[int, Key] = {}
    last: Key = ctx.part.home
    for bar in range(ctx.part.bar_lo, ctx.part.bar_hi + 1):
        if bar in time:
            last = min(time[bar], key=lambda k: (-time[bar][k], k != first[bar], k))
        out[bar] = last
    return out


# ----------------------------------------------------------------------------------------------
# Articulation at a bar
# ----------------------------------------------------------------------------------------------

def register(ctx: Context) -> dict:
    his = {b: max(n.midi for n in ns) for b, ns in ctx.bar_notes.items()}
    los = {b: min(n.midi for n in ns) for b, ns in ctx.bar_notes.items()}
    apex, nadir = max(his.values()), min(los.values())
    part = ctx.part
    apex_bars = sorted(b for b, h in his.items() if h == apex)
    nadir_bars = sorted(b for b, lo in los.items() if lo == nadir)
    return {"apex": pitch_name(apex), "apex_midi": apex, "apex_bars": apex_bars,
            "apex_first_at": part.frac(apex_bars[0]),
            "apex_band_bars": sorted(b for b, h in his.items() if h >= apex - _EXTREME_BAND),
            "nadir": pitch_name(nadir), "nadir_midi": nadir, "nadir_bars": nadir_bars,
            "nadir_first_at": part.frac(nadir_bars[0]),
            "nadir_band_bars": sorted(b for b, lo in los.items() if lo <= nadir + _EXTREME_BAND)}


def _articulation(ctx: Context, reg: dict, bar: int) -> dict:
    part = ctx.part
    notes = ctx.bar_notes.get(bar, [])
    groups = Counter(n.onset for n in notes)
    first_onset = min(groups) if groups else None
    lo = min((n.midi for n in notes), default=None)
    hi = max((n.midi for n in notes), default=None)
    prev_class = ctx.classes.get(bar - 1)
    return {"silence_before_or_in_bar": [f"{s[2]}:{float(s[1]):.3f}" for s in ctx.silences if bar - 1 <= s[2] <= bar],
            "stream_break_in_bar_or_before": [f"{b[2]}" for b in ctx.breaks if bar - 1 <= b[2] <= bar],
            "figure_class": ctx.classes.get(bar), "figure_class_before": prev_class,
            "figure_change": prev_class is not None and ctx.classes.get(bar) != prev_class,
            "multistop_on_first_onset": first_onset is not None and groups[first_onset] >= 2,
            "bar_lo": pitch_name(lo) if lo is not None else None, "bar_hi": pitch_name(hi) if hi is not None else None,
            "in_apex_band": bar in reg["apex_band_bars"], "in_nadir_band": bar in reg["nadir_band_bars"],
            "part_end": bar == part.bar_hi}


# ----------------------------------------------------------------------------------------------
# Cadences
# ----------------------------------------------------------------------------------------------

def _interior_sequence_move(ctx: Context, seqs: list[dict], span_a: int, span_b: int) -> bool:
    """A harmonic sequence's move that is not its last, or an arrival inside a multi-bar melodic sequence (M4)
    after its first bar: a leg of a pattern, not a phrase's goal."""
    if any(lo < ctx.spans[span_b].bar <= hi for lo, hi, _t in ctx.melodic_sequences):
        return True
    ra, rb = ctx.run_of_span.get(span_a), ctx.run_of_span.get(span_b)
    if ra is None or rb is None or rb != ra + 1:
        return False
    return any(s["move_lo"] <= ra < s["move_hi"] for s in seqs)


def cadences(ctx: Context, found: list[Resolution], seqs: list[dict], reg: dict) -> list[dict]:
    """Every resolution, graded (docstring). When one arrival resolves into several keys, the key whose
    tonic is a plain triad wins, then the key named by M2's root, then the first in key order."""
    part, spans = ctx.part, ctx.spans
    by_pair: dict[tuple[int, int], list[Resolution]] = defaultdict(list)
    for r in found:
        by_pair[(r.dominant, r.tonic)].append(r)
    out: list[dict] = []
    for (dom_i, ton_i), options in sorted(by_pair.items()):
        tonic = spans[ton_i]
        triads = [r for r in options if _tonic_kind(tonic, r.key) == "triad"]
        rooted = [r for r in (triads or options) if r.key[0] == tonic.root]
        chosen = (rooted or triads or options)[0]
        key = chosen.key
        dom = spans[dom_i]
        before = spans[chosen.group_start - 1] if chosen.group_start > 0 else None
        predominant = before is not None and before.sounding and _is_predominant(before, key)
        dom_root_bass = dom.beat_bass is not None and (dom.beat_bass - key[0]) % _PC == _DOMINANT  # lawcheck: L028 bass degree
        dom_leading_bass = dom.beat_bass is not None and (dom.beat_bass - key[0]) % _PC == _LEADING_TONE  # lawcheck: L028 bass degree
        ton_root_bass = tonic.beat_bass == key[0]
        cadential_bass = (dom_root_bass or dom_leading_bass) and ton_root_bass
        # Over one held bass (a pedal) a V-I is a colour of the pedal, not an arrival: the bass must move.
        bass_moves = dom.beat_bass != tonic.beat_bass and dom.bass != tonic.bass
        downbeat = tonic.beat_lo == 1
        interior = _interior_sequence_move(ctx, seqs, dom_i, ton_i)
        cadence = downbeat and bass_moves and not interior and (predominant or cadential_bass)
        strong = cadence and predominant and dom_root_bass and ton_root_bass
        out.append({"bar": tonic.bar, "beat": tonic.beat_lo, "at": part.frac(tonic.bar), "key": _key_name(key),
                    "relation": _relation(key, part.home),
                    "grade": "strong" if strong else "cadence" if cadence else "tonicisation",
                    "dominant": f"{dom.bar}:{dom.beat_lo} {dom.label}", "tonic": f"{tonic.label}",
                    "tonic_extra_tone": _tonic_kind(tonic, key) == "extra",
                    "predominant_before": predominant, "dominant_root_in_bass": dom_root_bass,
                    "dominant_leading_tone_in_bass": dom_leading_bass,
                    "first_beat_bass": [PITCH_CLASS_NAMES[dom.beat_bass] if dom.beat_bass is not None else None,
                                        PITCH_CLASS_NAMES[tonic.beat_bass] if tonic.beat_bass is not None else None],
                    "tonic_root_in_bass": ton_root_bass, "bass_moves": bass_moves, "downbeat": downbeat,
                    "sequence_interior": interior, "_tonic_span": ton_i,
                    "context": _articulation(ctx, reg, tonic.bar)})
    return out


def half_cadences(ctx: Context, keys: list[Key], pedals: list[dict], cads: list[dict], reg: dict) -> list[dict]:
    """A V of the home or the local key, after a predominant, prolonged (docstring). A run that is the local
    key's own tonic is an arrival in that key, not a half close; a V-of-V resolution onto the home V while
    the local key is still home is both a resolution and a half cadence, and is kept as both."""
    part, spans, runs = ctx.part, ctx.spans, ctx.runs
    out: list[dict] = []
    for run in runs:
        first = spans[run.spans[0]]
        if first.quality not in _DOMINANT_QUALITIES or first.beat_lo != 1:
            continue
        if _tonic_kind(first, keys[first.index]) is not None:
            continue
        prev = runs[run.index - 1] if run.index > 0 and runs[run.index - 1].spans[-1] + 1 == run.spans[0] else None
        nxt = runs[run.index + 1] if run.index + 1 < len(runs) and runs[run.index + 1].spans[0] == run.spans[-1] + 1 else None
        for key in sorted({part.home, keys[first.index]}):
            if (run.root - key[0]) % _PC != _DOMINANT:  # lawcheck: L028 root degree
                continue
            if prev is None or not _is_predominant(spans[prev.spans[-1]], key):
                continue
            # A half close stands on the dominant's own bass: a V over a tonic pedal is the pedal's colour.
            if first.beat_bass != run.root:
                continue
            held = run.whole / part.bar_len
            pedal = [p for p in pedals if p["kind_bass"] and p["pc"] == run.root and abs(p["bars"][0] - run.bar_lo) <= 1]
            resolved = nxt is not None and _tonic_kind(spans[nxt.spans[0]], key) is not None
            art = _articulation(ctx, reg, run.bar_hi + 1 if run.bar_hi < part.bar_hi else run.bar_hi)
            broken = bool([s for s in ctx.silences if run.bar_lo <= s[2] <= run.bar_hi + 1]
                          or [b for b in ctx.breaks if run.bar_lo <= b[2] <= run.bar_hi] or run.bar_hi == part.bar_hi)
            why: list[str] = []
            if held >= _HC_HOLD_BARS and not resolved:
                why.append(f"held {float(held):.2f} bars, unresolved")
            if pedal:
                why.append(f"opens bass pedal {pedal[0]['pitch']} {pedal[0]['bars'][0]}-{pedal[0]['bars'][1]}")
            if broken and not resolved:
                why.append("silence, stream break or part end, unresolved")
            if not why:
                continue
            out.append({"bar": run.bar_lo, "at": part.frac(run.bar_lo), "key": _key_name(key),
                        "relation": _relation(key, part.home), "chord": first.label, "why": why,
                        "resolved_next": resolved, "context_after": art})
    return out


# ----------------------------------------------------------------------------------------------
# Pedals
# ----------------------------------------------------------------------------------------------

def _anchors(notes: list[Note]) -> set[int]:
    counts = Counter(n.midi for n in notes)
    low = min(counts)
    return {low} | {p for p, c in counts.items() if 0 < p - low <= _NEIGHBOUR_SPAN and c >= _NEIGHBOUR_RATIO * counts[low]}


def _bar_runs(part: Part, member: dict[int, set[int]]) -> list[tuple[int, int, int]]:
    out: list[tuple[int, int, int]] = []
    for pitch in sorted({p for ps in member.values() for p in ps}):
        bar = part.bar_lo
        while bar <= part.bar_hi:
            if pitch not in member.get(bar, set()):
                bar += 1
                continue
            lo = bar
            while bar <= part.bar_hi and pitch in member.get(bar, set()):
                bar += 1
            if bar - lo >= _PEDAL_MIN_BARS:
                out.append((pitch, lo, bar - 1))
    return out


def pedals(ctx: Context, bar_key: dict[int, Key]) -> list[dict]:
    part = ctx.part
    anchors = {b: _anchors(ns) for b, ns in ctx.bar_notes.items()}
    reiterated: dict[int, set[int]] = {}
    for b, ns in ctx.bar_notes.items():
        counts = Counter(n.midi for n in ns)
        reiterated[b] = {p for p, c in counts.items() if c >= _REITERATED_MIN_COUNT and c >= _REITERATED_SHARE * len(ns)}
    bass_runs = _bar_runs(part, anchors)
    bass_runs = [r for r in bass_runs if not any(
        o != r and o[1] <= r[1] and r[2] <= o[2] and (o[2] - o[1]) > (r[2] - r[1]) and abs(o[0] - r[0]) <= _NEIGHBOUR_SPAN
        for o in bass_runs)]
    # A reiterated pitch that is also the bass throughout a bass run of its own is that bass pedal, not a second one.
    reiterated_runs = [r for r in _bar_runs(part, reiterated)
                       if not any(o[0] == r[0] and o[1] <= r[1] and r[2] <= o[2] for o in bass_runs)]
    out: list[dict] = []
    for kind, runs in (("bass", bass_runs), ("reiterated", reiterated_runs)):
        for pitch, lo, hi in runs:
            covered = [s for s in ctx.spans if lo <= s.bar <= hi and s.sounding]
            roots = [s.root for s in covered]
            distinct = len(set(roots))
            labels: list[str] = []
            for s in covered:
                if not labels or labels[-1] != s.label:
                    labels.append(str(s.label))
            total = sum((s.whole for s in covered), Fraction(0))
            without = sum((s.whole for s in covered if pitch % _PC not in s.pcs), Fraction(0))  # lawcheck: L028 pitch-class fold
            top_bars = sum(1 for b in range(lo, hi + 1) if max(n.midi for n in ctx.bar_notes[b]) == pitch)
            low_bars = sum(1 for b in range(lo, hi + 1) if pitch in anchors[b])
            position = ("bass" if kind == "bass" else "upper" if 2 * top_bars >= hi - lo + 1
                        else "lower" if 2 * low_bars >= hi - lo + 1 else "inner")
            out.append({"pitch": pitch_name(pitch), "pc": pitch % _PC, "bars": [lo, hi], "length_bars": hi - lo + 1,  # lawcheck: L028 pitch-class fold
                        "at": part.frac(lo), "end_at": part.end_frac(hi), "position": position,
                        "kind_bass": kind == "bass",
                        "harmony": "pedal" if distinct >= 2 else "static",
                        "degree_home": _pedal_degree(pitch % _PC, part.home),  # lawcheck: L028 pitch-class fold
                        "local_key_at_start": _key_name(bar_key[lo]),
                        "degree_local": _pedal_degree(pitch % _PC, bar_key[lo]),  # lawcheck: L028 pitch-class fold
                        "chords_above": labels, "distinct_roots": distinct,
                        "chord_time_not_containing_pedal": round(float(without / total), 3) if total else None})
    return sorted(out, key=lambda p: (p["bars"][0], not p["kind_bass"], p["pitch"]))


def dominant_pedals(part: Part, found: list[dict], reg: dict) -> dict:
    """Bass pedals on the home 5th: all, the last, the longest, and whether the apex sits inside."""
    v = [p for p in found if p["kind_bass"] and p["pc"] == (part.home[0] + _DOMINANT) % _PC]  # lawcheck: L028 home dominant pc
    changing = [p for p in v if p["harmony"] == "pedal"]

    def summary(p: dict | None) -> dict | None:
        if p is None:
            return None
        lo, hi = p["bars"]
        inside = [b for b in reg["apex_bars"] if lo <= b <= hi]
        return {"pitch": p["pitch"], "bars": p["bars"], "length_bars": p["length_bars"], "at": p["at"],
                "end_at": p["end_at"], "harmony": p["harmony"], "chords_above": p["chords_above"],
                "apex_bars_inside": inside, "apex_first_bar_inside": lo <= reg["apex_bars"][0] <= hi,
                "apex_band_bars_inside": [b for b in reg["apex_band_bars"] if lo <= b <= hi]}

    last = max(v, key=lambda p: p["bars"][0]) if v else None
    longest = max(v, key=lambda p: (p["length_bars"], p["bars"][0])) if v else None
    return {"all": [f"{p['pitch']} {p['bars'][0]}-{p['bars'][1]} ({p['harmony']}, at {p['at']})" for p in v],
            "last": summary(last), "longest": summary(longest),
            "last_with_changing_harmony": summary(max(changing, key=lambda p: p["bars"][0]) if changing else None),
            "none_found": not v}


# ----------------------------------------------------------------------------------------------
# Regions and itinerary
# ----------------------------------------------------------------------------------------------

def regions(ctx: Context, path: list[Key], cads: list[dict], seqs: list[dict], found: list[Resolution]) -> list[dict]:
    part, spans = ctx.part, ctx.spans
    blocks: list[tuple[int, int]] = []
    for i, key in enumerate(path):
        if blocks and path[blocks[-1][0]] == key:
            blocks[-1] = (blocks[-1][0], i)
        else:
            blocks.append((i, i))
    out: list[dict] = []
    for index, (a, b) in enumerate(blocks):
        key = path[a]
        whole = sum((s.whole for s in spans[a:b + 1]), Fraction(0))
        bars = whole / part.bar_len
        bar_lo, bar_hi = spans[a].bar, spans[b].bar
        confirmed = [c for c in cads if c["grade"] != "tonicisation" and c["key"] == _key_name(key)
                     and bar_lo <= c["bar"] <= bar_hi]
        status = ("home" if key == part.home else "confirmed" if confirmed
                  else "established" if bars >= _ESTABLISH_BARS else "passing")
        entry: list[str] = []
        if index > 0:
            seam_a = blocks[index - 1][1]
            harmonic = any(ctx.runs[s["run_lo"]].spans[0] <= seam_a and a <= ctx.runs[s["run_hi"]].spans[-1] for s in seqs)
            melodic = any(lo <= spans[seam_a].bar and spans[a].bar <= hi for lo, hi, _t in ctx.melodic_sequences)
            if harmonic or melodic:
                entry.append("sequence")
            if any(r.key == key and a - 1 <= r.group_start <= a + 1 for r in found):
                entry.append("applied_dominant")
            if spans[seam_a].sounding and _fits(spans[seam_a], key) and not _is_dominant(spans[seam_a], key):
                entry.append("pivot")
            if not entry:
                entry.append("direct")
        out.append({"key": _key_name(key), "relation": _relation(key, part.home), "bars": [bar_lo, bar_hi],
                    "beat_lo": spans[a].beat_lo, "length_bars": round(float(bars), 3), "at": part.frac(bar_lo),
                    "end_at": part.end_frac(bar_hi), "status": status,
                    "cadences_inside": [f"{c['bar']} {c['grade']}" for c in confirmed],
                    "entry": entry, "distance": _distances(key, part.home)})
    return out


def far_points(part: Part, regs: list[dict]) -> dict:
    solid = [r for r in regs if r["status"] in ("confirmed", "established")]
    out: dict = {}
    for measure in ("signature", "fifths_mode_blind", "weber"):
        if not solid:
            out[measure] = None
            continue
        best = max(solid, key=lambda r: (r["distance"][measure], r["length_bars"], r["bars"][0]))
        if best["distance"][measure] == 0:
            out[measure] = {"none": "no established region leaves home on this measure"}
            continue
        out[measure] = {"key": best["key"], "relation": best["relation"], "bars": best["bars"], "at": best["at"],
                        "end_at": best["end_at"], "distance": best["distance"][measure], "status": best["status"]}
    passing = [r for r in regs if r["status"] == "passing"]
    out["tonicisation_far_point_signature"] = (
        None if not passing else
        (lambda r: {"key": r["key"], "relation": r["relation"], "bars": r["bars"], "at": r["at"],
                    "distance": r["distance"]["signature"]})(
            max(passing, key=lambda r: (r["distance"]["signature"], r["length_bars"], r["bars"][0]))))
    return out


def backbone(regs: list[dict]) -> str:
    tokens: list[str] = []
    for r in regs:
        if r["status"] == "passing":
            continue
        if not tokens or tokens[-1] != r["relation"]:
            tokens.append(r["relation"])
    return " -> ".join(tokens)


def sensitivity(ctx: Context, found: list[Resolution], cads: list[dict]) -> dict:
    out: dict = {}
    for switch in _SWITCH_VARIANTS:
        path = key_path(ctx, cads, switch)
        regs = regions(ctx, path, cads, [], found)
        far = far_points(ctx.part, regs)
        out[f"switch_{switch}"] = {
            "regions": sum(1 for r in regs if r["status"] != "passing"),
            "passing": sum(1 for r in regs if r["status"] == "passing"),
            "backbone": backbone(regs),
            "far_point_signature": None if not isinstance(far["signature"], dict) or "key" not in far["signature"]
            else f"{far['signature']['key']} {far['signature']['bars'][0]}-{far['signature']['bars'][1]} at {far['signature']['at']}"}
    return out


# ----------------------------------------------------------------------------------------------
# Phases and the close
# ----------------------------------------------------------------------------------------------

def _boundaries(ctx: Context, cads: list[dict], hcs: list[dict], peds: list[dict]) -> list[tuple[int, int, str]]:
    cands: list[tuple[int, int, str]] = []
    for c in cads:
        if c["grade"] != "tonicisation":
            pri = _PRI_CADENCE if c["grade"] == "strong" else _PRI_PEDAL
            cands.append((pri, c["bar"], f"cadence ({c['grade']}) into {c['key']} ({c['relation']})"))
    for h in hcs:
        cands.append((_PRI_CADENCE, h["bar"], f"half cadence in {h['key']}"))
    for p in peds:
        if p["kind_bass"] and p["harmony"] == "pedal":
            block = p["length_bars"] >= _PEDAL_BLOCK_BARS
            # A pedal's start is the joint; the bass moving on again is a weaker one.
            cands.append((_PRI_BLOCK if block else _PRI_PEDAL, p["bars"][0], f"bass pedal {p['pitch']} starts"))
            cands.append((_PRI_PEDAL if block else _PRI_MINOR, p["bars"][1] + 1, f"bass pedal {p['pitch']} ends"))
        if not p["kind_bass"] and p["length_bars"] >= _REITERATED_PHASE_BARS:
            cands.append((_PRI_MINOR, p["bars"][0], f"{p['position']} pedal {p['pitch']} starts"))
            cands.append((_PRI_MINOR, p["bars"][1] + 1, f"{p['position']} pedal {p['pitch']} ends"))
    for lo, _hi, shift in ctx.opening_returns:
        cands.append((_PRI_BLOCK, lo, f"return of the opening passage (shift {shift:+d})"))
    for _o, gap, bar in ctx.silences:
        cands.append((_PRI_MINOR, bar, f"silence {float(gap):.3f} whole notes"))
    for (lo_a, _hi_a, fam_a), (lo_b, _hi_b, fam_b) in zip(ctx.family_passages, ctx.family_passages[1:]):
        if fam_a != fam_b:
            cands.append((_PRI_FIGURE, lo_b, f"figure family {fam_a} -> {fam_b}"))
    return sorted(c for c in cands if ctx.part.bar_lo < c[1] <= ctx.part.bar_hi)


def phases(ctx: Context, cads: list[dict], hcs: list[dict], peds: list[dict], seqs: list[dict],
           bar_key: dict[int, Key], regs: list[dict], reg: dict, floor: tuple[Fraction, Fraction]) -> list[dict]:
    part = ctx.part
    min_whole = max(floor[0], floor[1] * part.bars * part.bar_len)
    cands = _boundaries(ctx, cads, hcs, peds)
    accepted: dict[int, list[str]] = {}
    for pri, bar, why in sorted(cands, key=lambda c: (-c[0], c[1], c[2])):
        if bar in accepted:
            accepted[bar].append(why)
            continue
        fences = list(accepted) + [part.bar_lo, part.bar_hi + 1]
        if all(abs(bar - f) * part.bar_len >= min_whole for f in fences):
            accepted[bar] = [why]
    starts = sorted(set(accepted) | {part.bar_lo})
    out: list[dict] = []
    for index, lo in enumerate(starts):
        hi = starts[index + 1] - 1 if index + 1 < len(starts) else part.bar_hi
        out.append(_phase(ctx, index, len(starts), lo, hi, accepted.get(lo, ["part start"]), peds, seqs, bar_key,
                          regs, reg, cads))
    return out


def _cover(lo: int, hi: int, spans: list[tuple[int, int]]) -> float:
    bars = {b for a, z in spans for b in range(max(a, lo), min(z, hi) + 1)}
    return len(bars) / (hi - lo + 1)


@dataclass(frozen=True)
class PhaseFacts:
    """What a phase's name is decided from (the rule table below)."""
    index: int
    count: int
    start_frac: float
    home: Key
    bass_cover: float
    bass_p: dict | None
    upper_cover: float
    upper_p: dict | None
    return_cover: float
    shifts: tuple[int, ...]
    seq_cover: float
    distinct_keys: tuple[str, ...]
    first_relation: str | None

    @property
    def last(self) -> bool:
        return self.index == self.count - 1


def _bass_pedal_on(f: PhaseFacts, pc: int) -> bool:
    return f.bass_cover >= _COVER_PEDAL and f.bass_p is not None and f.bass_p["pc"] == pc


def _bass_pedal_away(f: PhaseFacts) -> bool:
    return f.bass_cover >= _COVER_PEDAL and f.bass_p is not None and f.bass_p["local_key_at_start"] != _key_name(f.home)


def _local_pedal_name(f: PhaseFacts) -> str:
    assert f.bass_p is not None, "a local pedal name needs its pedal"
    local = _parse_key(f.bass_p["local_key_at_start"])
    return f"pedal_on_{f.bass_p['degree_local']}_of_{_relation(local, f.home)}"


# The phase-name rules, first match wins (docstring PHASES).
_PHASE_RULES: tuple[tuple[Callable[[PhaseFacts], bool], Callable[[PhaseFacts], str]], ...] = (
    (lambda f: _bass_pedal_on(f, (f.home[0] + _DOMINANT) % _PC), lambda f: "dominant_pedal"),  # lawcheck: L028 home dominant pc
    (lambda f: _bass_pedal_on(f, f.home[0]) and f.index == 0, lambda f: "tonic_pedal_head"),
    (lambda f: _bass_pedal_on(f, f.home[0]) and (f.last or f.start_frac >= _LATE_TONIC_PEDAL),
     lambda f: "tonic_pedal_close"),
    (_bass_pedal_away, _local_pedal_name),
    (lambda f: f.bass_cover >= _COVER_PEDAL and f.bass_p is not None, lambda f: f"pedal_on_{f.bass_p['degree_home']}"),
    (lambda f: f.upper_cover >= _COVER_PEDAL and f.upper_p is not None,
     lambda f: f"{f.upper_p['position']}_reiterated_pedal_on_{f.upper_p['degree_home']}"),
    (lambda f: f.return_cover >= _COVER_RETURN,
     lambda f: "opening_return" if 0 in f.shifts else "opening_transposed"),
    (lambda f: f.index == 0, lambda f: "opening_statement"),
    (lambda f: f.last, lambda f: "close"),
    (lambda f: f.seq_cover >= _COVER_SEQUENCE, lambda f: "sequence"),
    (lambda f: len(f.distinct_keys) >= 2, lambda f: "modulating_spin"),
    (lambda f: f.distinct_keys in ((_key_name(f.home),), ()), lambda f: "home_spin"),
    (lambda f: True, lambda f: f"spin_in_{f.first_relation}"),
)


def _phase(ctx: Context, index: int, count: int, lo: int, hi: int, why: list[str], peds: list[dict],
           seqs: list[dict], bar_key: dict[int, Key], regs: list[dict], reg: dict, cads: list[dict]) -> dict:
    part = ctx.part
    bass = [p for p in peds if p["kind_bass"] and p["harmony"] == "pedal"]
    upper = [p for p in peds if not p["kind_bass"]]

    def best_cover(group: list[dict]) -> tuple[float, dict | None]:
        # Only a pedal that begins with the phase (within a bar) can name it: a pedal's tail is not its phase.
        scored = [(_cover(lo, hi, [tuple(p["bars"])]), p) for p in group if lo - 1 <= p["bars"][0] <= lo + 1]
        return max(scored, key=lambda x: (x[0], -x[1]["bars"][0]), default=(0.0, None))

    bass_cover, bass_p = best_cover(bass)
    upper_cover, upper_p = best_cover(upper)
    seq_cover = _cover(lo, hi, [tuple(s["bars"]) for s in seqs] + [(a, z) for a, z, _t in ctx.melodic_sequences])
    return_cover = _cover(lo, hi, [(a, z) for a, z, _s in ctx.opening_returns])
    shifts = sorted({s for a, z, s in ctx.opening_returns if a <= hi and z >= lo})
    keys_in = [r for r in regs if r["status"] != "passing" and r["bars"][0] <= hi and r["bars"][1] >= lo]
    start_frac = part.frac(lo)
    facts = PhaseFacts(index=index, count=count, start_frac=start_frac, home=part.home, bass_cover=bass_cover,
                       bass_p=bass_p, upper_cover=upper_cover, upper_p=upper_p, return_cover=return_cover,
                       shifts=tuple(shifts), seq_cover=seq_cover,
                       distinct_keys=tuple(sorted({r["key"] for r in keys_in})),
                       first_relation=keys_in[0]["relation"] if keys_in else None)
    name = next(namer(facts) for test, namer in _PHASE_RULES if test(facts))
    if facts.last and "close" not in name:
        name += "_to_close"
    classes = Counter(ctx.classes.get(b) for b in range(lo, hi + 1) if ctx.classes.get(b))
    groups = Counter(n.onset for b in range(lo, hi + 1) for n in ctx.bar_notes.get(b, []))
    multistop = sum(1 for c in groups.values() if c >= 2)
    notes = [n.midi for b in range(lo, hi + 1) for n in ctx.bar_notes.get(b, [])]
    ends = [c for c in cads if c["grade"] != "tonicisation" and c["bar"] in (hi, hi + 1)]
    return {"phase": index + 1, "name": name, "bars": [lo, hi], "length_bars": hi - lo + 1, "at": start_frac,
            "end_at": part.end_frac(hi), "opened_by": why,
            "keys": [f"{r['key']} {r['bars'][0]}-{r['bars'][1]} ({r['status']})" for r in keys_in],
            "key_at_start": _key_name(bar_key[lo]), "key_at_end": _key_name(bar_key[hi]),
            "bass_pedal_cover": round(bass_cover, 2),
            "bass_pedal": None if bass_p is None or bass_cover == 0 else f"{bass_p['pitch']} {bass_p['bars'][0]}-{bass_p['bars'][1]} ({bass_p['degree_home']})",
            "upper_pedal_cover": round(upper_cover, 2), "sequence_cover": round(seq_cover, 2),
            "opening_return_cover": round(return_cover, 2),
            "figure_classes": dict(sorted(classes.items(), key=lambda kv: (-kv[1], kv[0]))),
            "multistop_onsets": multistop, "onsets": len(groups),
            "silences": [f"{s[2]}" for s in ctx.silences if lo <= s[2] <= hi],
            "lo": pitch_name(min(notes)), "hi": pitch_name(max(notes)),
            "holds_apex": any(lo <= b <= hi for b in reg["apex_bars"]),
            "holds_nadir": any(lo <= b <= hi for b in reg["nadir_bars"]),
            "ends_with_cadence": [f"{c['bar']} {c['key']} {c['grade']}" for c in ends]}


def close_bars(ctx: Context, peds: list[dict], bar_key: dict[int, Key]) -> list[dict]:
    part = ctx.part
    out: list[dict] = []
    for bar in range(max(part.bar_lo, part.bar_hi - _CLOSE_BARS + 1), part.bar_hi + 1):
        notes = ctx.bar_notes.get(bar, [])
        groups = Counter(n.onset for n in notes)
        onsets = sorted(groups)
        iois = Counter(onsets[i + 1] - onsets[i] for i in range(len(onsets) - 1))
        first = [n for n in notes if onsets and n.onset == onsets[0]]
        out.append({"bar": bar, "at": part.frac(bar),
                    "chords": [f"{s.label} ({PITCH_CLASS_NAMES[s.root]} {s.quality}, bass {PITCH_CLASS_NAMES[s.bass]})"
                               if s.sounding and s.bass is not None else "unexplained"
                               for s in ctx.spans if s.bar == bar],
                    "local_key": _key_name(bar_key[bar]),
                    "lowest": pitch_name(min(n.midi for n in notes)) if notes else None,
                    "first_onset": "+".join(pitch_name(n.midi) for n in sorted(first, key=lambda n: n.midi)),
                    "lo": pitch_name(min(n.midi for n in notes)) if notes else None,
                    "hi": pitch_name(max(n.midi for n in notes)) if notes else None,
                    "onsets": len(groups), "multistops": sum(1 for c in groups.values() if c >= 2),
                    "modal_ioi": str(min(iois, key=lambda d: (-iois[d], d))) if iois else None,
                    "figure_class": ctx.classes.get(bar),
                    "silence": [f"{float(s[1]):.3f}" for s in ctx.silences if s[2] == bar],
                    "pedals": [f"{p['pitch']} {p['position']}" for p in peds if p["bars"][0] <= bar <= p["bars"][1]]})
    return out


# ----------------------------------------------------------------------------------------------
# Cross-checks and validation
# ----------------------------------------------------------------------------------------------

def tkeyarea_bars(conn: sqlite3.Connection, part: Part) -> dict[int, Key]:
    rows = conn.execute("SELECT bar_lo, bar_hi, key, mode FROM tKeyArea WHERE movement = ? ORDER BY bar_lo",
                        (part.movement,)).fetchall()
    corpus: dict[int, Key] = {}
    for lo, hi, key, mode in rows:
        for bar in range(max(int(lo), part.bar_lo), min(int(hi), part.bar_hi) + 1):
            corpus[bar] = (name_to_pc(str(key).rpartition(" ")[0]), str(mode))
    missing = [b for b in range(part.bar_lo, part.bar_hi + 1) if b not in corpus]
    assert not missing, f"{part.label}: tKeyArea has no row for bars {missing[:5]}"
    return corpus


def check_tkeyarea(conn: sqlite3.Connection, part: Part, bar_key: dict[int, Key]) -> dict:
    corpus = tkeyarea_bars(conn, part)
    bars = [b for b in range(part.bar_lo, part.bar_hi + 1) if b in corpus]
    exact = sum(1 for b in bars if corpus[b] == bar_key[b])
    tonic = sum(1 for b in bars if corpus[b][0] == bar_key[b][0])
    signature = sum(1 for b in bars if _signature_position(corpus[b]) == _signature_position(bar_key[b]))
    return {"bars": len(bars), "exact": exact, "same_tonic": tonic, "same_signature": signature,
            "exact_share": round(exact / len(bars), 3), "same_signature_share": round(signature / len(bars), 3)}


def far_point_keyboard_rule(conn: sqlite3.Connection, part: Part) -> dict | None:
    """The keyboard break mine's far point on tKeyArea: farthest area by mode-blind fifths, ties to latest."""
    rows = conn.execute("SELECT bar_lo, bar_hi, key, mode FROM tKeyArea WHERE movement = ? ORDER BY bar_lo",
                        (part.movement,)).fetchall()
    best: dict | None = None
    for lo, hi, key, mode in rows:
        lo, hi = max(int(lo), part.bar_lo), min(int(hi), part.bar_hi)
        if lo > hi:
            continue
        k: Key = (name_to_pc(str(key).rpartition(" ")[0]), str(mode))
        d = fifths_distance(key=_engine_key(k), home=_engine_key(part.home))
        if d > 0 and (best is None or d >= best["distance"]):
            best = {"key": _key_name(k), "bars": [lo, hi], "at": part.frac(lo),
                    "centre_at": round(((lo + hi) / 2 - part.bar_lo + 1) / part.bars, 3), "distance": d}
    return best


def check_tcadence(conn: sqlite3.Connection, part: Part, cads: list[dict], hcs: list[dict]) -> dict:
    rows = conn.execute("SELECT bar, type, key, is_final, confidence FROM tCadence WHERE movement = ? ORDER BY onset",
                        (part.movement,)).fetchall()
    out: list[dict] = []
    for bar, kind, key, final, conf in rows:
        bar = int(bar)
        if not part.bar_lo <= bar <= part.bar_hi:
            continue
        tonic = name_to_pc(str(key).rpartition(" ")[0])
        near = [f"{c['bar']} {c['key']} {c['grade']}" for c in cads
                if abs(c["bar"] - bar) <= 1 and _parse_key(c["key"])[0] == tonic]
        near += [f"{h['bar']} {h['key']} half" for h in hcs if abs(h["bar"] - bar) <= 1]
        out.append({"bar": bar, "type": str(kind), "key": str(key), "is_final": bool(final),
                    "confidence": round(float(conf), 2), "matched_by": near})
    return {"rows": len(out), "matched": sum(1 for r in out if r["matched_by"]), "detail": out}


def check_tsection(conn: sqlite3.Connection, part: Part, phs: list[dict]) -> dict:
    rows = conn.execute("SELECT phase, bar_lo, bar_hi, kind FROM tSection WHERE movement = ? ORDER BY bar_lo",
                        (part.movement,)).fetchall()
    return {"tsection": [f"{p} {lo}-{hi} {k}" for p, lo, hi, k in rows],
            "first_phase": phs[0]["bars"], "last_phase": phs[-1]["bars"]}


def check_m2_pedals(block: dict, peds: list[dict]) -> dict:
    theirs = [p for p in block["pedals"]["stretches"] if p["kind"] == "bass"]
    covered = []
    missing = []
    for p in theirs:
        lo, hi = p["bars"]
        hit = [q for q in peds if q["kind_bass"] and q["pitch"] == p["pitch"] and q["bars"][0] <= hi and q["bars"][1] >= lo]
        (covered if hit else missing).append(f"{p['pitch']} {lo}-{hi}")
    mine_only = [f"{q['pitch']} {q['bars'][0]}-{q['bars'][1]}" for q in peds if q["kind_bass"] and not any(
        p["pitch"] == q["pitch"] and p["bars"][0] <= q["bars"][1] and p["bars"][1] >= q["bars"][0] for p in theirs)]
    return {"m2_bass_pedals": len(theirs), "covered": len(covered), "missing": missing, "found_here_only": mine_only}


def validate_keys(parts: dict[str, dict[int, Key]]) -> dict:
    """Bar-for-bar agreement with the hand-read regions (exact key)."""
    per: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    misses: list[str] = []
    for label, lo, hi, key in _HAND_KEYS:
        want = _parse_key(key)
        for bar in range(lo, hi + 1):
            per[label][1] += 1
            got = parts[label][bar]
            if got == want:
                per[label][0] += 1
            else:
                misses.append(f"{label} bar {bar}: hand {key}, reader {_key_name(got)}")
    agree = sum(v[0] for v in per.values())
    total = sum(v[1] for v in per.values())
    return {"bars": total, "agree": agree, "share": round(agree / total, 3),
            "per_part": {k: f"{v[0]}/{v[1]}" for k, v in sorted(per.items())}, "misses": misses}


def validate_arrivals(cads: dict[str, list[dict]]) -> dict:
    rows: list[dict] = []
    for label, bar, key in _HAND_ARRIVALS:
        hits = [c for c in cads[label] if c["bar"] == bar and c["key"] == key]
        rows.append({"work": label, "bar": bar, "key": key,
                     "found": hits[0]["grade"] if hits else None})
    found = sum(1 for r in rows if r["found"])
    graded = sum(1 for r in rows if r["found"] in ("cadence", "strong"))
    return {"arrivals": len(rows), "found_any_grade": found, "found_as_cadence": graded, "rows": rows}


# ----------------------------------------------------------------------------------------------
# Family, claims, keyboard
# ----------------------------------------------------------------------------------------------

def events(part: Part, cads: list[dict], hcs: list[dict], peds: list[dict], dps: dict, reg: dict,
           regs: list[dict], far: dict, phs: list[dict], ctx: Context, bar_key: dict[int, Key]) -> dict:
    home = _key_name(part.home)
    dom_pc = (part.home[0] + _DOMINANT) % _PC  # lawcheck: L028 home dominant pc
    solid = [r for r in regs if r["status"] != "passing"]
    away = [i for i, r in enumerate(solid) if r["key"] != home]
    returns = [r for i, r in enumerate(solid) if r["key"] == home and away and i > away[0]]
    final_return = None if not away or solid[-1]["key"] != home else solid[-1]
    home_arrivals = [c for c in cads if c["key"] == home and c["bar"] < part.bar_hi]
    block_v = [p for p in peds if p["kind_bass"] and p["harmony"] == "pedal" and p["pc"] == dom_pc
               and p["length_bars"] >= _PEDAL_BLOCK_BARS]
    local_v = [p for p in peds if p["kind_bass"] and p["harmony"] == "pedal" and p["length_bars"] >= _PEDAL_BLOCK_BARS
               and p["local_key_at_start"] != home and p["degree_local"] == "V"]
    home_cads = [c for c in cads if c["key"] == home and c["grade"] != "tonicisation"]
    final_bar = max((c["bar"] for c in home_cads), default=None)
    last_phase_lo = phs[-1]["bars"][0]
    interior = [c for c in home_cads if c["bar"] != final_bar and c["bar"] < last_phase_lo]
    tonic_pc = part.home[0]
    head = [p for p in peds if p["kind_bass"] and p["pc"] == tonic_pc and p["bars"][0] == part.bar_lo]
    late = [p for p in peds if p["kind_bass"] and p["pc"] == tonic_pc and p["at"] >= _LATE_TONIC_PEDAL]
    departures = [r for r in regs if r["status"] in ("confirmed", "established") and r["key"] != home]
    last_notes = ctx.bar_notes[part.bar_hi]
    last_group = [n for n in last_notes if n.onset == max(m.onset for m in last_notes)]
    return {
        "opening_tonic_pedal": None if not head else {"pitch": head[0]["pitch"], "bars": head[0]["bars"],
                                                      "end_at": head[0]["end_at"], "harmony": head[0]["harmony"],
                                                      "chords_above": head[0]["chords_above"]},
        "first_departure": None if not departures else {k: departures[0][k] for k in ("key", "relation", "bars", "at", "entry")},
        "far_point_signature": far["signature"], "far_point_fifths_mode_blind": far["fifths_mode_blind"],
        "far_point_weber": far["weber"],
        "interior_home_cadences": [f"{c['bar']} ({c['grade']}) at {c['at']}" for c in interior],
        "final_home_cadence": None if final_bar is None else {"bar": final_bar, "at": part.frac(final_bar)},
        "cadences_in_other_keys": [f"{c['bar']} {c['relation']} ({c['grade']}) at {c['at']}" for c in cads
                                   if c["key"] != home and c["grade"] != "tonicisation"],
        "half_cadences": [f"{h['bar']} {h['relation']} at {h['at']}" for h in hcs],
        "home_dominant_pedal_last": dps["last"], "home_dominant_pedal_longest": dps["longest"],
        "home_dominant_pedal_blocks": [{"pitch": p["pitch"], "bars": p["bars"], "at": p["at"], "end_at": p["end_at"],
                                        "apex_bars_inside": [b for b in reg["apex_bars"] if p["bars"][0] <= b <= p["bars"][1]]}
                                       for p in block_v],
        "local_dominant_pedal_blocks": [f"{p['pitch']} {p['bars'][0]}-{p['bars'][1]} V of {p['local_key_at_start']} at {p['at']}"
                                        for p in local_v],
        "home_returns_after_first_departure": [f"{r['bars'][0]} at {r['at']} ({r['length_bars']} bars)" for r in returns],
        "final_home_return": None if final_return is None else {"bar": final_return["bars"][0], "at": final_return["at"]},
        "home_share_of_bars": round(sum(1 for b in bar_key.values() if b == part.home) / part.bars, 3),
        "home_arrivals_any_grade": [f"{c['bar']} ({c['grade']}) at {c['at']}" for c in home_arrivals],
        "apex": {"pitch": reg["apex"], "bars": reg["apex_bars"], "first_at": reg["apex_first_at"]},
        "nadir": {"pitch": reg["nadir"], "bars": reg["nadir_bars"], "first_at": reg["nadir_first_at"]},
        "silences": [f"{s[2]} at {part.frac(s[2])}" for s in ctx.silences],
        "opening_returns": [f"{lo}-{hi} (shift {shift:+d}) at {part.frac(lo)}" for lo, hi, shift in ctx.opening_returns],
        "late_tonic_bass_pedals": [f"{p['pitch']} {p['bars'][0]}-{p['bars'][1]} ({p['harmony']}) at {p['at']}" for p in late],
        "final_sonority": "+".join(pitch_name(n.midi) for n in sorted(last_group, key=lambda n: n.midi)),
        "phase_names": [f"{p['name']} {p['bars'][0]}-{p['bars'][1]}" for p in phs],
    }


def claims(results: dict[str, dict]) -> list[dict]:
    fam = [k for k in results if results[k]["family"]]
    rows: list[dict] = []
    per = {}
    for label in fam:
        ev = results[label]["events"]
        part_at = [float(x.split(" at ")[1]) for x in ev["interior_home_cadences"]]
        per[label] = [a for a in part_at if _CLAIM_INTERIOR[0] <= a <= _CLAIM_INTERIOR[1]]
    loose = {}
    for label in fam:
        ev = results[label]["events"]
        at_any = [x for x in ev["home_arrivals_any_grade"]
                  if _CLAIM_INTERIOR[0] <= float(x.split(" at ")[1]) <= _CLAIM_INTERIOR[1]]
        at_ret = [x for x in ev["home_returns_after_first_departure"]
                  if _CLAIM_INTERIOR[0] <= float(x.split(" at ")[1].split(" ")[0]) <= _CLAIM_INTERIOR[1]]
        loose[label] = {"graded_cadences_inside": per[label], "any_grade_arrivals_inside": at_any,
                        "home_region_returns_inside": at_ret,
                        "interior_home_cadences": ev["interior_home_cadences"],
                        "home_returns_after_first_departure": ev["home_returns_after_first_departure"]}
    rows.append({"claim": "an interior tonic arrival between 0.43 and 0.62 of the length",
                 "per_part": loose,
                 "parts_with_graded_cadence_inside": sum(1 for k in fam if per[k]),
                 "parts_with_any_home_arrival_inside": sum(1 for k in fam if loose[k]["any_grade_arrivals_inside"]),
                 "parts_with_home_region_return_inside": sum(1 for k in fam if loose[k]["home_region_returns_inside"]),
                 "parts": len(fam)})
    dom = {}
    for label in fam:
        blocks = results[label]["events"]["home_dominant_pedal_blocks"]
        dom[label] = {"home_V_bass_pedals_of_3_bars_or_more": [f"{b['pitch']} {b['bars'][0]}-{b['bars'][1]} at {b['at']}"
                                                               for b in blocks],
                      "starting_inside_window": [f"{b['bars'][0]} at {b['at']}" for b in blocks
                                                 if _CLAIM_DOMINANT_PEDAL[0] <= b["at"] <= _CLAIM_DOMINANT_PEDAL[1]],
                      "local_V_pedal_blocks": results[label]["events"]["local_dominant_pedal_blocks"]}
    rows.append({"claim": "a dominant pedal starting at 0.51-0.74 (home-V bass pedals of >= 3 bars under changing harmony)",
                 "per_part": dom, "parts_inside": sum(1 for v in dom.values() if v["starting_inside_window"]),
                 "parts": len(fam),
                 "convention_note": "at = (bar - 1) / bars; BWV 1009's G2 pedal starts at bar 45 = 0.500 (0.511 as bar / bars)"})
    tonic = {k: [x for x in results[k]["events"]["late_tonic_bass_pedals"] if float(x.split(" at ")[1]) >= _CLAIM_TONIC_CLOSE]
             for k in fam}
    rows.append({"claim": "a tonic close from ~0.9 in five of six, BWV 1010 on a tonic pedal (home-I bass pedal from 0.85)",
                 "per_part": tonic, "parts_with_one": sum(1 for v in tonic.values() if v), "parts": len(fam)})
    apex = {}
    for label in results:
        blocks = results[label]["events"]["home_dominant_pedal_blocks"]
        apex[label] = {"apex_bars": results[label]["events"]["apex"]["bars"],
                       "inside_a_home_V_pedal_block": [f"{b['bars'][0]}-{b['bars'][1]}: {b['apex_bars_inside']}"
                                                       for b in blocks if b["apex_bars_inside"]]}
    rows.append({"claim": "the apex sits inside the dominant-pedal run in 5 of 7 sections (every part, comparator included)",
                 "per_part": apex,
                 "parts_inside": sum(1 for v in apex.values() if v["inside_a_home_V_pedal_block"]),
                 "family_parts_inside": sum(1 for k in fam if apex[k]["inside_a_home_V_pedal_block"]),
                 "parts": len(apex), "family_parts": len(fam)})
    r07 = results["BWV 1007"]
    c25 = [c for c in r07["cadences"] if c["bar"] in (25, 26) and c["key"] == "G major"]
    rows.append({"claim": "BWV 1007 interior V7-I at bars 25-26",
                 "found": [f"{c['bar']} {c['grade']}" for c in c25],
                 "note": "M2 reads bar 25 as one Bm7 (a merged D7|G): the within-bar V7-I is invisible to a bar-level grid"})
    s07 = r07["silences"]
    rows.append({"claim": "BWV 1007 the only rest at bar 22", "silences_from_gates": s07,
                 "stream_breaks": r07["stream_breaks"]})
    d07 = [p for p in r07["pedals"] if p["pitch"] == "D3"]
    rows.append({"claim": "BWV 1007 D pedal bars 37-38 then apex G4 at 39-41",
                 "d3_pedals": [f"{p['bars'][0]}-{p['bars'][1]} {p['position']} {p['harmony']}" for p in d07],
                 "apex_bars": r07["register"]["apex_bars"]})
    rows.append({"claim": "BWV 1007 falling 4-step sequence bars 29-31",
                 "harmonic_sequences": [s["bars"] for s in r07["harmonic_sequences"]],
                 "note": "a bar-level chord grid cannot see a half-bar-leg sequence; M4's melodic sequence list is the source"})
    r10 = results["BWV 1010"]
    rows.append({"claim": "BWV 1010 bars 82-87 = bars 1-6", "opening_returns_m4": r10["events"]["opening_returns"]})
    r12 = results["BWV 1012"]
    rows.append({"claim": "BWV 1012 bars 90-93 recall bars 12 and 1", "opening_returns_m4": r12["events"]["opening_returns"]})
    return rows


def _pctl(values: list[float], q: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, max(0, round(q * (len(ordered) - 1))))]


def _yaml_blocks(path: Path, keys: tuple[str, ...]) -> dict:
    """Named top-level blocks of a reference file that is not valid YAML as a whole.

    prelude_interior_cadence.yaml writes `per_piece_count` as one line of several `k: v` pairs, which
    no YAML parser accepts; that line is kept verbatim and every other block asked for is parsed alone.
    """
    assert path.is_file(), f"{path} is missing: the keyboard reference is read from the repo's data/mined"
    lines = path.read_text(encoding="utf-8").splitlines()
    out: dict = {}
    for key in keys:
        starts = [i for i, line in enumerate(lines) if line.startswith(f"{key}:")]
        assert len(starts) == 1, f"{path}: expected one top-level `{key}:` block, found {len(starts)}"
        body = [lines[starts[0]]]
        for line in lines[starts[0] + 1:]:
            if line and not line.startswith((" ", "#")):
                break
            body.append(line)
        if key == "per_piece_count":
            out[key] = " ".join(line.strip() for line in body[1:] if line.strip() and not line.startswith("#"))
            continue
        out.update(yaml.safe_load("\n".join(body)))
    return out


def keyboard_reference() -> dict:
    brk = _load_yaml(_KEYBOARD_BREAK)
    cad = _yaml_blocks(_KEYBOARD_CADENCE, ("per_piece_count", "type_distribution", "confirmed_area"))
    jny = _load_yaml(_KEYBOARD_JOURNEY)
    starts: list[float] = []
    centres: list[float] = []
    distances: list[int] = []
    for row in brk["preludes"].values():
        far = row.get("far_point")
        if not isinstance(far, dict):
            continue
        bars = int(row["bars"])
        lo, hi = far["bars"]
        starts.append((int(lo) - 1) / bars)
        centres.append(((int(lo) + int(hi)) / 2) / bars)
        distances.append(int(far["distance"]))
    return {
        "source": "data/mined/preludes/{break_grammar,prelude_interior_cadence,prelude_journey}.yaml "
                  "(keyboard + lute/violin prelude slice, frozen 2026-08-03 corpus; read, not re-mined)",
        "event_crest_fraction": brk["rates"]["all"]["crest_fraction"],
        "event_pieces": brk["rates"]["all"]["event_pieces"], "pieces": brk["rates"]["all"]["pieces"],
        "far_point": {"pieces_with_one": len(starts),
                      "start_at": {"p10": round(_pctl(starts, 0.1), 3), "median": round(_pctl(starts, 0.5), 3),
                                   "p90": round(_pctl(starts, 0.9), 3)},
                      "centre_at": {"p10": round(_pctl(centres, 0.1), 3), "median": round(_pctl(centres, 0.5), 3),
                                    "p90": round(_pctl(centres, 0.9), 3)},
                      "distance_counts": dict(sorted(Counter(distances).items())),
                      "crest_at_far_point": brk["rates"]["all"]["crest_at_far_point"]},
        "interior_cadence": {"per_piece_count": cad["per_piece_count"], "type_distribution": cad["type_distribution"],
                             "confirmed_area": cad["confirmed_area"]},
        "journey": {"itinerary_backbones_top": jny["itinerary_backbones"][:4],
                    "key_area_dwell_bars": dict(list(jny["key_area_dwell_bars"].items())[:10])},
    }


def summary(results: dict[str, dict], kb: dict) -> dict:
    fam = [k for k in results if results[k]["family"]]

    def col(getter: Callable[[dict], object]) -> dict:
        return {k: getter(results[k]) for k in results}

    return {
        "family_parts": fam,
        "out_of_family": sorted(k for k in results if not results[k]["family"]),
        "bars": col(lambda r: r["bars"]),
        "backbone": col(lambda r: r["backbone"]),
        "opening_tonic_pedal": col(lambda r: None if r["events"]["opening_tonic_pedal"] is None else
                                   f"{r['events']['opening_tonic_pedal']['bars'][0]}-{r['events']['opening_tonic_pedal']['bars'][1]} "
                                   f"({r['events']['opening_tonic_pedal']['harmony']}), ends {r['events']['opening_tonic_pedal']['end_at']}"),
        "first_departure": col(lambda r: None if r["events"]["first_departure"] is None else
                               f"{r['events']['first_departure']['relation']} at bar {r['events']['first_departure']['bars'][0]} "
                               f"({r['events']['first_departure']['at']})"),
        "far_point_signature": col(lambda r: _far_text(r["events"]["far_point_signature"])),
        "far_point_fifths_mode_blind": col(lambda r: _far_text(r["events"]["far_point_fifths_mode_blind"])),
        "far_point_weber": col(lambda r: _far_text(r["events"]["far_point_weber"])),
        "far_point_keyboard_rule_on_tkeyarea": col(lambda r: r["far_point_keyboard_rule"]),
        "interior_home_cadences": col(lambda r: r["events"]["interior_home_cadences"]),
        "cadences_in_other_keys": col(lambda r: r["events"]["cadences_in_other_keys"]),
        "half_cadences": col(lambda r: r["events"]["half_cadences"]),
        "home_dominant_pedal_longest": col(lambda r: None if r["events"]["home_dominant_pedal_longest"] is None else
                                           _pedal_text(r["events"]["home_dominant_pedal_longest"])),
        "home_dominant_pedal_last": col(lambda r: None if r["events"]["home_dominant_pedal_last"] is None else
                                        _pedal_text(r["events"]["home_dominant_pedal_last"])),
        "apex": col(lambda r: f"{r['events']['apex']['pitch']} bars {r['events']['apex']['bars']} first at {r['events']['apex']['first_at']}"),
        "nadir": col(lambda r: f"{r['events']['nadir']['pitch']} bars {r['events']['nadir']['bars']} first at {r['events']['nadir']['first_at']}"),
        "silences": col(lambda r: r["events"]["silences"]),
        "late_tonic_bass_pedals": col(lambda r: r["events"]["late_tonic_bass_pedals"]),
        "final_sonority": col(lambda r: r["events"]["final_sonority"]),
        "phases": col(lambda r: r["events"]["phase_names"]),
        "keyboard_far_point_start_median": kb["far_point"]["start_at"]["median"],
    }


def _far_text(far: dict | None) -> str | None:
    if far is None:
        return None
    if "key" not in far:
        return far.get("none")
    return f"{far['key']} ({far['relation']}) bars {far['bars'][0]}-{far['bars'][1]} at {far['at']}-{far['end_at']} d={far['distance']} {far['status']}"


def _pedal_text(p: dict) -> str:
    return (f"{p['pitch']} bars {p['bars'][0]}-{p['bars'][1]} ({p['length_bars']} bars, {p['harmony']}) at {p['at']}-{p['end_at']}; "
            f"apex inside: {p['apex_bars_inside'] or 'no'}")


# ----------------------------------------------------------------------------------------------
# Driver
# ----------------------------------------------------------------------------------------------

def measure_part(conn: sqlite3.Connection, ctx: Context, block: dict) -> tuple[dict, list[dict], dict[str, dict[int, Key]]]:
    part = ctx.part
    found = resolutions(ctx)
    seqs = harmonic_sequences(ctx)
    reg = register(ctx)
    cads = cadences(ctx, found, seqs, reg)
    path = key_path(ctx, cads, _SWITCH)
    for c in cads:
        c["local_key_at_arrival"] = _key_name(path[c["_tonic_span"]])
    readers: dict[str, dict[int, Key]] = {name: bar_keys(ctx, key_path(ctx, cads, _SWITCH, reader))
                                          for name, reader in _READERS.items()}
    readers["tkeyarea"] = tkeyarea_bars(conn, part)
    bkeys = bar_keys(ctx, path)
    peds = pedals(ctx, bkeys)
    hcs = half_cadences(ctx, path, peds, cads, reg)
    regs = regions(ctx, path, cads, seqs, found)
    far = far_points(part, regs)
    dps = dominant_pedals(part, peds, reg)
    phs = phases(ctx, cads, hcs, peds, seqs, bkeys, regs, reg, (_MIN_PHASE_WHOLE, _MIN_PHASE_SHARE))
    phase_variants = {name: [f"{p['name']} {p['bars'][0]}-{p['bars'][1]}"
                                                for p in phases(ctx, cads, hcs, peds, seqs, bkeys, regs, reg, v)]
                      for name, v in _PHASE_VARIANTS.items()}
    result = {
        "movement": part.movement, "family": part.family, "metre": f"{part.num}/{part.den}",
        "bars": [part.bar_lo, part.bar_hi], "length_bars": part.bars, "home_key": _key_name(part.home),
        "backbone": backbone(regs),
        "regions": regs, "far_points": far,
        "far_point_keyboard_rule": far_point_keyboard_rule(conn, part),
        "key_reader_sensitivity": sensitivity(ctx, found, cads),
        "cadences": [{k: v for k, v in c.items() if not k.startswith("_")} for c in cads if c["grade"] != "tonicisation"],
        "tonicisations": [f"{c['bar']}:{c['beat']} {c['relation']} ({c['key']}) from {c['dominant']}" for c in cads
                          if c["grade"] == "tonicisation"],
        "half_cadences": hcs,
        "harmonic_sequences": seqs,
        "melodic_sequences_m4_multibar": [f"{a}-{z} {t}" for a, z, t in ctx.melodic_sequences],
        "pedals": peds, "home_dominant_pedals": dps, "register": reg,
        "silences": [f"{s[2]}: {float(s[1]):.3f} whole notes" for s in ctx.silences],
        "stream_breaks": [f"{b[2]}: ioi {b[1]}" for b in ctx.breaks],
        "phases": phs, "phase_sensitivity": phase_variants,
        "close": close_bars(ctx, peds, bkeys),
        "crosscheck": {"tkeyarea": check_tkeyarea(conn, part, bkeys), "tcadence": check_tcadence(conn, part, cads, hcs),
                       "tsection": check_tsection(conn, part, phs), "m2_pedals": check_m2_pedals(block, peds)},
    }
    result["events"] = events(part, cads, hcs, peds, dps, reg, regs, far, phs, ctx, bkeys)
    return result, cads, readers


_HEADER: str = """\
# M1 FORM AND TONAL ARC of Bach's solo-cello preludes (BWV 1007-1012, movement 1), the plan a generator
# must draw. Generated by tools/research/mine_cello_prelude_arc.py from corpus/canonical.db plus M2's chord grid
# (implied_harmony.yaml) and M4's figure data (figures.yaml); do not hand-edit. Method: the tool docstring.
# Bars 1-based; `at` = (bar - first bar) / bars (bar 1 = 0.0), `end_at` = (last bar - first bar + 1) / bars.
# A part is one METRE SEGMENT: BWV 1011 = intro (4/4, 1-26) + fugue (3/8, 27-223, family: false).
# BWV 1006/1 (violin) is a comparator (family: false). n = 6 preludes: per-part values beside any summary.
# Keys use the corpus's sharp spelling (D# major = E-flat major). Negative results are data: null / [] /
# none_found mean measured and absent.
# Regenerate: .venv\\Scripts\\python.exe tools\\research\\mine_cello_prelude_arc.py --db D:\\projects\\serenda\\corpus\\canonical.db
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
    ids = _select(conn, _CELLO) | _select(conn, _COMPARATOR)
    harmony = _load_yaml(_HARMONY_YAML)
    figures = _load_yaml(_FIGURES_YAML)
    _check_inputs(harmony, figures, stamp, ids)
    results: dict[str, dict] = {}
    all_cads: dict[str, list[dict]] = {}
    all_readers: dict[str, dict[str, dict[int, Key]]] = defaultdict(dict)
    for number in _CELLO + _COMPARATOR:
        movement = ids[number]
        notes = _notes(conn, movement)
        silences = _silences(conn, movement)
        for part in _parts(conn, number, movement, max(n.bar for n in notes)):
            block = harmony["parts"].get(part.label) or harmony["comparator"].get(part.label)
            assert block is not None and block["bars"] == [part.bar_lo, part.bar_hi], (
                f"{_HARMONY_YAML}: no part {part.label} with bars {part.bar_lo}-{part.bar_hi}")
            ctx = _context(part, notes, silences, block, _figure_section(figures, part))
            result, cads, readers = measure_part(conn, ctx, block)
            results[part.label] = result
            all_cads[part.label] = cads
            for name, keys in readers.items():
                all_readers[name][part.label] = keys
    kb = keyboard_reference()
    doc = {
        "meta": {"measure": "M1 form and tonal arc of the solo-cello preludes",
                 "tool": "tools/research/mine_cello_prelude_arc.py",
                 "slice": {"catalog": _CATALOG, "numbers": list(_CELLO), "comparator_numbers": list(_COMPARATOR),
                           "ordinal": _ORDINAL, "preferred": 1, "query": _SELECT_SQL},
                 "movement_ids": {f"BWV {k}": v for k, v in ids.items()},
                 "corpus": stamp,
                 "inputs": {"implied_harmony": "data/mined/cello_preludes/implied_harmony.yaml (stamp asserted equal)",
                            "figures": "data/mined/cello_preludes/figures.yaml (stamp asserted equal)"},
                 "parameters": {"misfit_per_pc_per_bar": _MISFIT, "minor_natural_seventh_cost": _NATURAL_SEVENTH_COST,
                                "cadence_bonus": _CADENCE_BONUS, "switch": _SWITCH,
                                "switch_variants": list(_SWITCH_VARIANTS), "establish_bars": str(_ESTABLISH_BARS),
                                "min_phase_whole_notes": str(_MIN_PHASE_WHOLE),
                                "min_phase_share_of_part": str(_MIN_PHASE_SHARE),
                                "phase_variants": {k: [str(a), str(b)] for k, (a, b) in _PHASE_VARIANTS.items()},
                                "silence_min_whole_notes": str(_SILENCE_MIN), "stream_break_factor": _BREAK_FACTOR,
                                "extreme_band_semitones": _EXTREME_BAND, "pedal_min_bars": _PEDAL_MIN_BARS,
                                "reiterated_share": str(_REITERATED_SHARE), "close_bars": _CLOSE_BARS}},
        "validation": {"hand_read_key_regions": validate_keys(all_readers["full"]),
                       "key_reader_ablation": {name: {k: v for k, v in validate_keys(keys).items() if k != "misses"}
                                               | {"bars_differing_from_full_all_bars": {
                                                   label: sum(1 for b, key in bars.items() if all_readers["full"][label][b] != key)
                                                   for label, bars in keys.items()}}
                                               for name, keys in all_readers.items()},
                       "hand_read_arrivals": validate_arrivals(all_cads)},
        "claims": claims(results),
        "summary": summary(results, kb),
        "keyboard_reference": kb,
        "parts": results,
    }
    conn.close()
    _OUT_DIR.mkdir(parents=True, exist_ok=True)
    _OUT_YAML.write_text(_HEADER + yaml.dump(doc, Dumper=_NoAliasDumper, sort_keys=False, default_flow_style=None,
                                             width=150, allow_unicode=False), encoding="utf-8")
    v = doc["validation"]
    print(f"hand-read key bars {v['hand_read_key_regions']['agree']}/{v['hand_read_key_regions']['bars']}; "
          f"arrivals found {v['hand_read_arrivals']['found_any_grade']}/{v['hand_read_arrivals']['arrivals']} "
          f"(as cadence {v['hand_read_arrivals']['found_as_cadence']})")
    for label, r in results.items():
        print(f"{label:16s} {r['backbone']}")
    print(f"wrote {_OUT_YAML}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
