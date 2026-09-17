# lawcheck: M008 measurement tool, one function per statistic
r"""Measure the DISSONANCE PICTURE of Bach's solo-cello preludes on the HAND-READ roots (M-E, M-F).

    .venv\Scripts\python.exe tools\mine_cello_prelude_dissonance.py --db D:\projects\serenda\corpus\canonical.db

WHAT IS MEASURED. Every note of BWV 1007, 1008 and 1009 classed against the chord of its HAND-READ
span -- chord tone, passing, neighbour, appoggiatura, escape, anticipation, leapt-to-and-from
dissonance, pedal tone -- by metric level and by figure slot (M-F); and every seventh and leading
tone the M2 reader leaves UNRESOLVED, re-read under the hand roots and classed (M-E). Writes
`data/mined/cello_preludes/dissonance.yaml`. A measurement, never a gate: exit code 0.

WHY NOT THE READER. The reader's legality rules force "every non-chord tone has a stepwise
neighbour" to 1.00 and require a chord window to OPEN on a chord tone, so `cello_prelude.md` S2.6's
slot and dissonance figures are partly the reader's own rules read back (S5 M-F). The harmonic
authority here is the hand root grid `_HAND_ROOTS` in `tools/mine_cello_prelude_chains.py`, imported
through the census, never copied. The reader is read for ONE purpose: to locate the 9 unresolved
sevenths and 3 unresolved leading tones the doc reports, so each can be re-read on the hand roots.

POPULATION. The family ruled 2026-09-17 (S6 R1): preferred movement 1 of BWV 1007, 1008 and 1009,
selected by catalogue query (strands' `_select`), never by a hard-coded id. n = 3 PRELUDES, and
several devices below occur once or twice: the rows name them.

INPUTS -- REUSED, never re-derived (A007); each asserted to carry this DB's corpus stamp and ids:
  * SPANS, WEIGHTS, MEMBERS: the census (`tools/mine_cello_prelude_census.py`) -- its `build` gives
    the hand spans with the harmony tool's metric weights on every tone, and its `stat_intervals` /
    `stat_sounding` / `stat_chosen` decide which interval is the span's third, fifth and seventh.
  * NOTES and their onset GROUPS: strands' `_tones` (the merged line, same-pitch duplicates dropped,
    sequencer trills reduced to their first onset). Asserted to be the same line the census spans
    tile: every tone falls in exactly one hand span.
  * METRIC LEVEL: strands' `_level` (bar / half_bar / beat / sub_beat / sub_sub_beat / finer).
  * MELODIC CONTEXT: strands' `_approach_type` and `_strand_steps` over the onset groups, and
    `PIECE_STEP_MAX_SEMITONES` for what a step is.
  * FIGURE WINDOW: strands' `Part.figure_len` -- the half bar in duple metres, the beat in simple
    triple ones. A figure SLOT counts the part's currency (its modal IOI, a sixteenth in all three)
    from the figure window's start.
  * THE READER: `implied_harmony.yaml` through strands' `_chord_windows` and `_strands`, with
    strands' own `_leading_pc` rule; `strands.yaml` is read to ASSERT this tool reproduces its
    published unresolved counts.

1. THE CHORD OF A SPAN. The hand root is FUNCTIONAL. Its members are decided from the notes exactly
   as the census decides them. The THIRD and the FIFTH take the WEIGHTED reading (a member whose
   weight share reaches the census's floor) and, where that leaves them undecided, the ALL-SOUNDING
   reading, so a single light fifth still counts as the chord's fifth and only a SECOND third (a
   chromatic passer) falls out. The SEVENTH takes the weighted reading ONLY, with no fallback:
   interval 10 or 11 above a root is where a passing note most often lands (BWV 1008 bar 49's F#3
   is the leading tone of the G minor region, not a chord seventh), so a light seventh is read as
   the dissonance it sounds like. The chord is root + third + fifth + that seventh; the TRIAD is
   the same without it, and both readings are reported, because whether the seventh is a chord
   member or a dissonance is exactly the question a single-line checker has to answer.
2. THE CLASS OF A NOTE (M-F). Chord tone, else a non-chord tone classed in this order, one class per
   note: PEDAL TONE (the span's lowest pitch, struck at that same pitch in the previous and the next
   span -- BWV 1009's G2 under the bars 47-56 chain); ANTICIPATION (the next onset strikes the same
   pitch, in the NEXT span, where it is a chord tone); APPOGGIATURA (leapt to, left by step, and
   ACCENTED) or INCOMPLETE NEIGHBOUR (the same, unaccented); PASSING and NEIGHBOUR (step in, step
   out, same or opposite direction); ESCAPE (step in, leapt from); LEAPT TO AND FROM; REPEATED; EDGE
   (the line's first or last onset). ACCENTED is the metric level, not the class: bar, half bar or
   beat. Every accented dissonance is listed with its bar, because a checker that forbids them
   refuses Bach.
3. WHERE THE DISSONANCE SITS. Counts and shares by metric level and by figure slot, per prelude;
   the chord-tone share of the figure window's slot 0 and of a hand span's FIRST onset (the reader
   requires both; this measures them); the share of non-chord tones with a stepwise neighbour within
   two onset groups (the reader forces 1.00); the longest run of consecutive non-chord tones; and
   the per-bar accented-dissonance count, whose maximum is a bound a checker can carry.
4. THE UNRESOLVED CASES (M-E). The reader's own unresolved sevenths (a seventh-quality window whose
   next window has a different root and strikes no pitch a step below the sounding seventh) and
   unresolved leading tones (strands' functional frame) are listed one by one -- the doc's 9 and 3 --
   with the published counts asserted. Each is then re-read on the hand roots: does the hand root
   agree, does the hand census hear a seventh there at all, does the resolution sound an OCTAVE away
   in the next span, in another register anywhere, in a LATER span, or does the seventh sit over a
   pedal. The same is measured over the HAND spans themselves: every span whose census sounds a
   seventh, and every span whose root falls a fifth with its major third sounding (its leading
   tone). The class ladder is `_UNRESOLVED_CLASSES`, and the share that survives as GENUINELY ABSENT
   is the number a design can carry.
5. BOUNDS. From 2-4, the falsifiable bounds a single-line checker could use without refusing Bach:
   the maximum accented dissonance in one bar, the slots whose chord-tone share is 1.00, the longest
   unresolved wait, the run length. Bounds only -- no design.

VALIDATION. `_HAND_DISSONANCES` holds notes read by hand with their class, scored against the tool with
the whole BAR printed beside each, and `_HAND_UNRESOLVED` holds a hand class for every unresolved case,
scored with its notes printed. A hand row names a PITCH IN A BAR, so where that pitch is struck more
than once the hand reading is every class it carries, in name order (BWV 1007 bar 26's A#3). The reader reproduction is asserted against `strands.yaml`'s published
counts, and the hand grid against `chains.yaml`'s published positions (the census's own check).

Deterministic: no RNG, sorted iteration, exact Fractions for time.
"""
from __future__ import annotations

import argparse
import hashlib
import sqlite3
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

import mine_cello_prelude_census as CEN
import mine_cello_prelude_strands as STR
from analysis.io.corpus_provenance import require_current_interpret, stamp_of, to_json
from analysis.io.corpus_reader import open_ro, pitch_name
from common.constants import PIECE_STEP_MAX_SEMITONES
from corpus.tools.canonical.canonical_interpret import INTERPRET_VERSION
from theory.chord_spelling import QUALITY_OFFSETS, SEVENTH_QUALITIES

_REPO: Path = Path(__file__).resolve().parents[1]
_DATA: Path = _REPO / "data" / "mined" / "cello_preludes"
_OUT: Path = _DATA / "dissonance.yaml"
_STRANDS: Path = _DATA / "strands.yaml"
_INPUTS: dict[str, Path] = dict(CEN._INPUTS) | {"strands": _STRANDS}
_FAMILY: tuple[str, ...] = CEN._FAMILY
_OCTAVE: int = 12
_ROUND: int = 3
_STEP: int = PIECE_STEP_MAX_SEMITONES
_RESOLUTION_STEPS: tuple[int, ...] = CEN._RESOLUTION_STEPS
_DELAY_SPANS: int = 2                      # spans searched BEYOND the next one for a late resolution
_MAJOR_THIRD: int = 4
_FIFTH_DOWN: int = 5                       # a root falling a fifth, folded up: a fourth
_SEMITONE: int = 1
_ACCENTED_LEVELS: tuple[str, ...] = ("bar", "half_bar", "beat")
_LEVELS: tuple[str, ...] = STR._LEVELS
_CHORD_TONE: str = "chord_tone"
_PEDAL: str = "pedal_tone"
_ANTICIPATION: str = "anticipation"
_APPOGGIATURA: str = "appoggiatura"
_INCOMPLETE: str = "incomplete_neighbour"
_ESCAPE: str = "escape"
_LEAPT: str = "leapt_to_and_from"
_CLASSES: tuple[str, ...] = (_CHORD_TONE, "passing", "neighbour", _APPOGGIATURA, _INCOMPLETE,
                             _ESCAPE, _LEAPT, _ANTICIPATION, _PEDAL, "repeated", "edge")
# strands' approach names mapped onto this vocabulary; the appoggiatura splits on the metric level.
_OF_CONTOUR: dict[str, str] = {"passing": "passing", "neighbour": "neighbour", "escape": _ESCAPE,
                               "leap_both": _LEAPT, "repeated": "repeated", "edge": "edge"}
_CONTOUR_APPOGGIATURA: str = "appoggiatura"
_TRIAD: tuple[str, ...] = ("third", "fifth")
_UNRESOLVED_CLASSES: tuple[str, ...] = ("reader_error_the_hand_root_disagrees",
                                        "reader_error_no_seventh_on_the_hand_root",
                                        "resolved_in_the_next_hand_span",
                                        "next_root_is_the_same_so_none_is_due",
                                        "retained_as_a_chord_tone_of_the_next_chord",
                                        "resolved_an_octave_away",
                                        "resolved_in_another_register",
                                        "delayed_past_the_next_span",
                                        "held_over_a_pedal",
                                        "genuinely_absent")
_ABSENT: str = "genuinely_absent"
_TOP_BARS: int = 8


# ----------------------------------------------------------------------------------------------
# HAND READINGS (read from the note dumps this tool prints; scored in `validation`).
# ----------------------------------------------------------------------------------------------

# (work, bar, pitch, hand class, remark). One row per hand-read note; the row prints the whole bar.
_HAND_DISSONANCES: tuple[tuple[str, int, str, str, str], ...] = (
    ("1007", 3, "G2", "pedal_tone", "the G2 under the rootless V7 of bars 1-5, struck in every span around it"),
    ("1007", 14, "A3", "escape", "G3 A3 F#3 inside the descending scale bar, over E. FIRST READING WRONG: I called A3-F#3 a step. It is a minor THIRD, so the note is stepped into and left by leap"),
    ("1007", 14, "D3", "passing", "E3 D3 C3, the scale down; D is the seventh over E but too light to be a member"),
    ("1007", 14, "C3", "passing", "D3 C3 B2"),
    ("1007", 14, "A2", "passing", "B2 A2 G2, the scale reaching the bar's lowest note"),
    ("1007", 24, "D#4", "neighbour", "D4 D#4 D4 on the DOWNBEAT over the long D span: an accented chromatic neighbour"),
    ("1007", 24, "C#4", "neighbour", "D4 C#4 D4, the lower chromatic neighbour, a sixteenth later"),
    ("1007", 24, "B3", "neighbour", "C4 B3 C4, under the same D root"),
    ("1007", 24, "B2", "passing", "A2 B2 C3 at the end of the bar"),
    ("1007", 26, "A#3", "incomplete_neighbour repeated", "FIRST READING WRONG: A#3 is struck THREE times in bar 26, not twice -- C#4 A#3 A3 A#3 A#3 A3 G#3 A3. The first is leapt to from C#4 and left by step; the other two repeat it. One pitch, two classes in one bar"),
    ("1007", 38, "D#4", "leapt_to_and_from", "the chromatic climb alternates with the D3 pedal: D3 D#4 D3"),
    ("1007", 38, "C4", "leapt_to_and_from", "the same alternation one step earlier, D3 C4 D3"),
    ("1007", 40, "G4", "leapt_to_and_from", "the 4-3 suspension G4 over D3/A3, alternating: struck four times, "
                                            "each time leapt to and left by leap"),
    ("1008", 3, "F3", "passing", "G3 F3 E3 closing the bar over the A7b9 of bars 2-3"),
    ("1008", 4, "A#2", "passing", "the pivot bar's descent, over D"),
    ("1008", 49, "D#3", "leapt_to_and_from", "G3 D#3 G3 twice on the beat: the minor sixth of the G minor region "
                                             "alternating with its root"),
    ("1008", 51, "G3", "incomplete_neighbour", "leapt to from A#3 and from E3, left by step both times: a weak-slot "
                                               "leaning note, never accented"),
    ("1008", 51, "C#3", "escape", "D3 C#3 E3: stepped into, left by leap"),
    ("1008", 61, "D4", "repeated", "the 4-3 suspension inside the A span of bars 61-62: D4 repeated over A2 E3, "
                                   "resolving to C#4 in bar 62"),
    ("1009", 7, "A3", "escape", "the accented sixth over C on beat 3, stepped into and left by leap"),
    ("1009", 12, "C3", "chord_tone", "FIRST READING WRONG: I called it too light to be the seventh. C3 is struck twice in the bar and IS the span's weighted seventh -- the very C3 whose resolution M-E tracks at 12.1. A chord member, not a passing note"),
    ("1009", 47, "G2", "pedal_tone", "the re-struck G2 under the bars 47-56 chain, the eleventh of D7"),
    ("1009", 51, "G2", "pedal_tone", "the same pedal under B, where it is the minor sixth"),
    ("1009", 71, "F2", "passing", "the accented dissonance of the rising-step chain, over C"),
)

# (work, frame, case key, hand class, remark). One row per unresolved case: every one is hand-read.
_HAND_UNRESOLVED: tuple[tuple[str, str, str, str, str], ...] = (
    ("1007", "reader_seventh", "14.1", "reader_error_the_hand_root_disagrees",
     "the reader calls bar 14 G:major7 on F#3, which is the scale's own neighbour note; the hand root is E "
     "(chains offers G as the ALTERNATIVE, so the reader took the alternative and then heard a major seventh)"),
    ("1007", "reader_seventh", "23.1", "resolved_in_the_next_hand_span",
     "bars 21-25.2 are ONE hand span on D; its C4 resolves to B3 in the next hand span (25.3 G). The reader "
     "compared bar 23 with bar 24, which is still the same chord"),
    ("1007", "reader_seventh", "38.1", "reader_error_the_hand_root_disagrees",
     "the reader roots bar 38 on E and calls the D3/D4 its seventh; the D is the PEDAL and the hand root"),
    ("1007", "reader_leading", "20.1", "resolved_an_octave_away",
     "C#2 is the third of A7 in the bass; the bass moves C#2 to C2 (the next seventh) and the D sounds as D3, "
     "an octave up, in the same window. A register transfer, not an absence"),
    ("1008", "reader_seventh", "3.1", "reader_error_the_hand_root_disagrees",
     "the reader roots the rootless dominant literally (E:dim7) and calls C#4 a diminished seventh; under the "
     "functional hand root A it is the THIRD, and it rises"),
    ("1008", "reader_seventh", "51.1", "reader_error_the_hand_root_disagrees",
     "A#:major7 on A3, again the hand grid's own alternative root; under D the A3 is the fifth"),
    ("1008", "reader_leading", "12.1", "resolved_an_octave_away",
     "E3 is the third of C7 going to F; F3 never sounds, the line leaps down to F2 at the cadence"),
    ("1009", "reader_seventh", "20.1", "delayed_past_the_next_span",
     "E7's seventh sounds as D3 AND D4; the D4 reaches C4 at bar 22, one span past the interpolated B7"),
    ("1009", "reader_seventh", "21.1", "retained_as_a_chord_tone_of_the_next_chord",
     "B7's A3 needs no resolution: A is the ROOT of the A minor that follows"),
    ("1009", "reader_seventh", "59.1", "next_root_is_the_same_so_none_is_due",
     "the hand grid holds D over bars 59 and 60 (the reader splits it), so nothing is due yet; C4 resolves at 61"),
    ("1009", "reader_seventh", "85.1", "resolved_in_the_next_hand_span",
     "the E7 over the closing C2 pedal: D3 falls to C in the closing scale, inside the next hand span"),
    ("1009", "reader_leading", "42.1", "resolved_an_octave_away",
     "E4 is the third of the C7 going to F; F4 never sounds, F3 and F2 do"),
    ("1007", "hand_seventh", "21.1", "resolved_an_octave_away",
     "C2 is the seventh IN THE BASS; its step down is B1, BELOW the cello's lowest string, so the resolution "
     "can only sound as B2. The instrument decides the register here"),
    ("1008", "hand_seventh", "48.1", "retained_as_a_chord_tone_of_the_next_chord",
     "the rolled A7 chord G2 E3 C#4 at bar 48 goes to G minor: its seventh G is the next chord's ROOT"),
    ("1009", "hand_seventh", "10.1", "resolved_an_octave_away",
     "D3 over E7 at bar 10; the line rises, so the C sounds as C4 in bar 11"),
    ("1009", "hand_seventh", "12.1", "resolved_an_octave_away",
     "C3 over D at bar 12; B sounds as B3 in bar 13, an octave up"),
    ("1009", "hand_seventh", "20.1", "genuinely_absent",
     "the LOWER octave D3 of E7's seventh is simply left: no C#3 or C3 follows it anywhere near. The D4 above "
     "it does resolve, two spans later. This is the one genuinely unresolved seventh in the family"),
    ("1009", "hand_seventh", "21.1", "retained_as_a_chord_tone_of_the_next_chord",
     "A3 over B7 becomes the root of A minor"),
    ("1009", "hand_seventh", "24.1", "delayed_past_the_next_span",
     "G#3 over A minor is the raised seventh (a lower neighbour of A3, not a chord seventh); the G natural "
     "arrives at bar 26"),
    ("1009", "hand_seventh", "53.1", "resolved_an_octave_away",
     "the span's heaviest seventh IS the G2 pedal; the G3 an octave above it falls to F3 in bar 54"),
    ("1009", "hand_seventh", "59.1", "next_root_is_the_same_so_none_is_due",
     "bars 59 and 60 are both D in the hand grid, over the G2 pedal"),
    ("1009", "hand_seventh", "75.1", "resolved_an_octave_away",
     "E4 over F at the top of the rising-step chain; the D sounds as D3 in bar 76"),
    ("1009", "hand_seventh", "79.1", "retained_as_a_chord_tone_of_the_next_chord",
     "the chord D#2 G2 G3 A3 at bar 79 goes to a G chord: its G is the next chord's root"),
    ("1008", "hand_leading", "12.1", "resolved_an_octave_away", "the same case as the reader's: F2, not F3"),
    ("1008", "hand_leading", "42.1", "resolved_an_octave_away",
     "G#2 under E7 at bar 42; the A sounds as A3, an octave and more above"),
    ("1008", "hand_leading", "47.1", "genuinely_absent",
     "G#3 over E7 at bar 47 goes to the rolled chord G2 E3 C#4 of bar 48, which sounds NO A at all: the chord "
     "is rootless, so the leading tone has nothing to rise to"),
    ("1009", "hand_leading", "42.1", "resolved_an_octave_away", "E4 over C7; F3 and F2 sound, F4 does not"),
)


# ----------------------------------------------------------------------------------------------
# Inputs
# ----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Note:
    """One struck pitch, placed in its hand span and classed against that span's chord."""
    midi: int
    onset: Fraction
    group: int
    bar: int
    span: int
    interval: int
    level: str
    slot: int | str
    window: int
    chord_tone: bool
    triad_tone: bool
    contour: str
    kind: str
    neighbours: tuple[str, ...]

    @property
    def accented(self) -> bool:
        return self.level in _ACCENTED_LEVELS


@dataclass(frozen=True)
class Piece:
    """One prelude: the census's hand spans, every note classed, and the reader's strands."""
    census: CEN.Prelude
    notes: tuple[Note, ...]
    chords: tuple[frozenset[int], ...]
    triads: tuple[frozenset[int], ...]
    strands: tuple[STR.Strand, ...]

    @property
    def label(self) -> str:
        return self.census.label

    @property
    def part(self) -> STR.Part:
        return self.census.part

    @property
    def spans(self) -> tuple[CEN.Span, ...]:
        return self.census.spans


def _load_yaml(path: Path) -> dict:
    assert path.is_file(), f"{path} is missing: run the tool that writes it first"
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(doc, dict) and "meta" in doc, f"{path}: not a cello-prelude measurement (no meta block)"
    return doc


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _check_strands(doc: dict, stamp: dict, ids: dict[str, int]) -> None:
    """strands.yaml measured on THIS corpus generation, naming THESE movements."""
    assert doc["meta"]["corpus"] == stamp, (
        f"{_STRANDS} was measured on another corpus generation ({doc['meta']['corpus']}) than this DB "
        f"({stamp}); re-run tools/mine_cello_prelude_strands.py on this DB first")
    assert doc["meta"]["interpret_version"] == INTERPRET_VERSION, (
        f"{_STRANDS}: interpret {doc['meta']['interpret_version']} but the code is {INTERPRET_VERSION}")
    for number, movement in ids.items():
        assert doc["meta"]["movements"].get(f"BWV {number}") == movement, (
            f"{_STRANDS}: BWV {number} is movement {doc['meta']['movements'].get(f'BWV {number}')} there, "
            f"{movement} here")


def stat_chord_intervals(span: CEN.Span) -> tuple[frozenset[int], frozenset[int]]:
    """The span's chord as interval classes above the hand root: with the seventh, and the triad.

    The census's WEIGHTED reading decides a member where it can; where it cannot, the all-sounding
    reading settles it, so a single light fifth is still the chord's fifth and only a SECOND third
    (a chromatic passer) falls out of the chord."""
    intervals = CEN.stat_intervals(span)
    total = sum(row["weight"] for row in intervals.values())
    weighted = CEN.stat_chosen(intervals, CEN.stat_sounding(intervals, total, CEN._MEMBER_MIN_WEIGHT_SHARE))
    light = CEN.stat_chosen(intervals, CEN.stat_sounding(intervals, total, 0.0))
    decided = {m: weighted[m] if weighted[m] is not None else light[m] for m in _TRIAD}
    triad = {0} | {decided[m] for m in _TRIAD if decided[m] is not None}
    seventh = set() if weighted["seventh"] is None else {weighted["seventh"]}
    return frozenset(triad | seventh), frozenset(triad)


def _span_of(starts: list[Fraction], onset: Fraction) -> int:
    i = bisect_right(starts, onset) - 1
    assert i >= 0, f"a note at {onset} sounds before the first hand span"
    return i


def _figure(part: STR.Part, tone: STR.Tone) -> tuple[int, int | str]:
    """The figure window's index in the bar and the slot inside it, in currency units."""
    size = part.figure_len if part.figure_len is not None else part.bar_len
    into = tone.onset - part.bar_start(tone.bar)
    index = int(into / size)  # lawcheck: L028 time over window length, a coordinate conversion inside the bar
    return index, STR._slot_out((into - index * size) / part.currency)  # lawcheck: L028 time over time, a conversion to currency units


def stat_kind(span: int, interval: int, contour: str, level: str,
              chords: tuple[frozenset[int], ...], pedal: bool, anticipates: bool) -> str:
    """One class per note, in the order the docstring names (2)."""
    if interval in chords[span]:
        return _CHORD_TONE
    if pedal:
        return _PEDAL
    if anticipates:
        return _ANTICIPATION
    if contour == _CONTOUR_APPOGGIATURA:
        return _APPOGGIATURA if level in _ACCENTED_LEVELS else _INCOMPLETE
    return _OF_CONTOUR[contour]


def stat_pedal(struck: tuple[frozenset[int], ...], lowest: tuple[int, ...], span: int, midi: int) -> bool:
    """A pedal tone: the span's lowest pitch, struck at that same pitch on both sides of it."""
    if span == 0 or span + 1 >= len(struck) or midi != lowest[span]:
        return False
    return midi in struck[span - 1] and midi in struck[span + 1]


def stat_anticipation(frame: Frame, i: int) -> bool:
    """The next onset strikes this same pitch, in the NEXT span, where it is a chord tone."""
    tone = frame.raw[i]
    if tone.midi not in frame.by_group.get(tone.group + 1, []):
        return False
    j = frame.first_of_group.get(tone.group + 1)
    assert j is not None, f"onset group {tone.group + 1} sounds but no note opens it"
    nxt = frame.spans[j]
    return nxt != frame.spans[i] and _interval(tone.midi, frame.roots[nxt]) in frame.chords[nxt]


def _interval(midi: int, root: int) -> int:
    return (midi - root) % _OCTAVE  # lawcheck: L028 pitch-class interval fold


@dataclass(frozen=True)
class Frame:
    """Everything one note's class is read from: the line, its spans, and each span's chord."""
    raw: tuple[STR.Tone, ...]
    part: STR.Part
    spans: tuple[int, ...]
    roots: tuple[int, ...]
    chords: tuple[frozenset[int], ...]
    triads: tuple[frozenset[int], ...]
    struck: tuple[frozenset[int], ...]
    lowest: tuple[int, ...]
    by_group: dict[int, list[int]]
    first_of_group: dict[int, int]


def _frame(census: CEN.Prelude, raw: list[STR.Tone]) -> Frame:
    """The reading frame: each hand span's chord, and each tone's span and onset-group neighbours."""
    decided = [stat_chord_intervals(s) for s in census.spans]
    starts = [s.start for s in census.spans]
    by_group: dict[int, list[int]] = defaultdict(list)
    first: dict[int, int] = {}
    for i, t in enumerate(raw):
        by_group[t.group].append(t.midi)
        first.setdefault(t.group, i)
    return Frame(raw=tuple(raw), part=census.part, spans=tuple(_span_of(starts, t.onset) for t in raw),
                 roots=tuple(s.root for s in census.spans), chords=tuple(d[0] for d in decided),
                 triads=tuple(d[1] for d in decided),
                 struck=tuple(frozenset(t.midi for t in s.tones) for s in census.spans),
                 lowest=tuple(min(t.midi for t in s.tones) for s in census.spans),
                 by_group=by_group, first_of_group=first)


def _note(frame: Frame, i: int) -> Note:
    """One classed note: its span, its interval above the hand root, its metre and its class."""
    tone, span = frame.raw[i], frame.spans[i]
    interval = _interval(tone.midi, frame.roots[span])
    contour, level = STR._approach_type(tone, frame.by_group), STR._level(frame.part, tone)
    window, slot = _figure(frame.part, tone)
    pedal = stat_pedal(frame.struck, frame.lowest, span, tone.midi)
    return Note(midi=tone.midi, onset=tone.onset, group=tone.group, bar=tone.bar, span=span,
                interval=interval, level=level, slot=slot, window=window,
                chord_tone=interval in frame.chords[span], triad_tone=interval in frame.triads[span],
                contour=contour, neighbours=tuple(STR._strand_steps(tone, frame.by_group)),
                kind=stat_kind(span, interval, contour, level, frame.chords, pedal,
                               stat_anticipation(frame, i)))


def build(conn: sqlite3.Connection, number: str, movement: int, docs: dict[str, dict]) -> Piece:
    """The census's hand spans, every tone classed against its span's chord, and the reader's strands."""
    census = CEN.build(conn, number, movement, docs)
    raw, _grid, _counts = STR._tones(conn, movement)
    assert sum(len(s.tones) for s in census.spans) == len(raw), (
        f"BWV {number}: the hand spans hold {sum(len(s.tones) for s in census.spans)} tones but the line "
        f"has {len(raw)}; the spans must tile the part")
    frame = _frame(census, raw)
    return Piece(census=census, notes=tuple(_note(frame, i) for i in range(len(raw))),
                 chords=frame.chords, triads=frame.triads,
                 strands=tuple(STR._strands(list(census.windows), raw)))


# ----------------------------------------------------------------------------------------------
# M-F. The non-chord-tone census
# ----------------------------------------------------------------------------------------------

def _share(part: int, whole: int) -> float | None:
    return round(part / whole, _ROUND) if whole else None


def _where(p: Piece, note: Note) -> str:
    return (f"b{note.bar} w{note.window + 1} s{note.slot} {pitch_name(note.midi)} "
            f"over {p.spans[note.span].root_name} (interval {note.interval}, {note.level})")


def stat_census(notes: tuple[Note, ...]) -> dict:
    """How many notes are chord tones of their hand span's chord, and what the rest are."""
    kinds = Counter(x.kind for x in notes)
    nct = [x for x in notes if not x.chord_tone]
    accented = [x for x in nct if x.accented]
    seventh_only = [x for x in notes if x.chord_tone and not x.triad_tone]
    triad_nct = sum(1 for x in notes if not x.triad_tone)
    return {"notes": len(notes), "chord_tones": kinds[_CHORD_TONE], "non_chord_tones": len(nct),
            "non_chord_tone_share": _share(len(nct), len(notes)),
            "class_counts": {k: kinds[k] for k in _CLASSES},
            "class_share_of_non_chord_tones": {k: _share(kinds[k], len(nct)) for k in _CLASSES[1:]},
            "accented_non_chord_tones": len(accented),
            "accented_share_of_non_chord_tones": _share(len(accented), len(nct)),
            "accented_share_of_all_notes": _share(len(accented), len(notes)),
            "left_by_leap": kinds[_ESCAPE] + kinds[_LEAPT],
            "left_by_leap_share_of_non_chord_tones": _share(kinds[_ESCAPE] + kinds[_LEAPT], len(nct)),
            "the_seventh_is_the_only_chord_membership": len(seventh_only),
            "triad_reading_non_chord_tones": triad_nct,
            "triad_reading_non_chord_tone_share": _share(triad_nct, len(notes))}


def stat_by_level(notes: tuple[Note, ...]) -> dict:
    """Chord tones and dissonance by metric level: the downbeat, the beat, and below it."""
    out: dict[str, dict] = {}
    for level in _LEVELS:
        here = [x for x in notes if x.level == level]
        nct = [x for x in here if not x.chord_tone]
        if not here:
            continue
        out[level] = {"notes": len(here), "chord_tones": len(here) - len(nct), "non_chord_tones": len(nct),
                      "chord_tone_share": _share(len(here) - len(nct), len(here)),
                      "classes": dict(sorted(Counter(x.kind for x in nct).items()))}
    return out


def stat_by_slot(notes: tuple[Note, ...]) -> dict:
    """Chord tones and dissonance by FIGURE SLOT: slot 0 opens the figure window."""
    rows: list[dict] = []
    for slot in sorted({str(x.slot) for x in notes}, key=lambda s: (len(s), s)):
        here = [x for x in notes if str(x.slot) == slot]
        nct = [x for x in here if not x.chord_tone]
        rows.append({"slot": slot, "notes": len(here), "non_chord_tones": len(nct),
                     "chord_tone_share": _share(len(here) - len(nct), len(here)),
                     "accented": sum(1 for x in nct if x.accented),
                     "classes": dict(sorted(Counter(x.kind for x in nct).items()))})
    return {"rows": rows, "slots_always_a_chord_tone": [r["slot"] for r in rows if r["non_chord_tones"] == 0],
            "slot_0_chord_tone_share": next((r["chord_tone_share"] for r in rows if r["slot"] == "0"), None)}


def stat_by_window(notes: tuple[Note, ...]) -> dict:
    """The same by figure window inside the bar (1007's two half bars, 1008/1009's three beats)."""
    out: dict[str, dict] = {}
    for window in sorted({x.window for x in notes}):
        here = [x for x in notes if x.window == window]
        nct = [x for x in here if not x.chord_tone]
        out[f"window_{window + 1}"] = {"notes": len(here), "non_chord_tones": len(nct),
                                       "chord_tone_share": _share(len(here) - len(nct), len(here)),
                                       "accented": sum(1 for x in nct if x.accented)}
    return out


def stat_accented(p: Piece, notes: tuple[Note, ...]) -> dict:
    """Every ACCENTED dissonance named with its bar: a checker forbidding them would refuse Bach."""
    accented = [x for x in notes if not x.chord_tone and x.accented]
    return {"count": len(accented), "by_level": dict(sorted(Counter(x.level for x in accented).items())),
            "by_class": dict(sorted(Counter(x.kind for x in accented).items())),
            "downbeats": [f"{_where(p, x)} {x.kind}" for x in accented if x.level == "bar"],
            "rows": [f"{_where(p, x)} {x.kind}" for x in accented]}


def stat_per_bar(notes: tuple[Note, ...]) -> dict:
    """Accented dissonance per bar: the maximum is a bound a single-line checker can carry."""
    per: dict[int, list[Note]] = defaultdict(list)
    for x in notes:
        per[x.bar].append(x)
    rows = [{"bar": bar, "notes": len(here), "non_chord_tones": sum(1 for x in here if not x.chord_tone),
             "accented": sum(1 for x in here if not x.chord_tone and x.accented)}
            for bar, here in sorted(per.items())]
    worst = sorted(rows, key=lambda r: (-r["accented"], r["bar"]))[:_TOP_BARS]
    share = max(r["non_chord_tones"] / r["notes"] for r in rows)
    return {"bars": len(rows), "max_accented_in_one_bar": max(r["accented"] for r in rows),
            "max_non_chord_tone_share_in_one_bar": round(share, _ROUND),
            "accented_histogram": dict(sorted(Counter(r["accented"] for r in rows).items())),
            "non_chord_tone_histogram": dict(sorted(Counter(r["non_chord_tones"] for r in rows).items())),
            "worst_bars": [f"bar {r['bar']}: {r['accented']} accented of {r['non_chord_tones']} "
                           f"dissonances in {r['notes']} notes" for r in worst]}


def stat_runs(p: Piece, notes: tuple[Note, ...]) -> dict:
    """The longest run of consecutive ONSET GROUPS carrying no chord tone at all."""
    groups = sorted({x.group for x in notes})
    bar_of = {x.group: x.bar for x in notes}
    dissonant = {g: all(not x.chord_tone for x in notes if x.group == g) for g in groups}
    best, run, start, rows = 0, 0, groups[0], []
    for g in groups:
        run = run + 1 if dissonant[g] else 0
        start = start if run > 1 else g
        if run > best:
            best, rows = run, [f"onset groups {start}-{g}, bar {bar_of[start]}: "
                               f"{_run_notes(p, notes, start, g)}"]
    return {"onset_groups": len(groups), "groups_with_no_chord_tone": sum(dissonant.values()),
            "longest_run_of_dissonant_groups": best, "longest_run_at": rows}


def _run_notes(p: Piece, notes: tuple[Note, ...], start: int, end: int) -> str:
    """The pitches of one run of dissonant onset groups, with the class of each."""
    here = [x for x in notes if start <= x.group <= end]
    return " ".join(f"{pitch_name(x.midi)}({x.kind} over {p.spans[x.span].root_name})"
                    for x in sorted(here, key=lambda x: (x.onset, x.midi)))


def stat_neighbours(notes: tuple[Note, ...]) -> dict:
    """The share of dissonances with a stepwise neighbour within two onset groups (reader: 1.00)."""
    nct = [x for x in notes if not x.chord_tone]
    chord = [x for x in notes if x.chord_tone]
    return {"non_chord_tones": len(nct),
            "with_a_step_before": _share(sum(1 for x in nct if "before" in x.neighbours), len(nct)),
            "with_a_step_after": _share(sum(1 for x in nct if "after" in x.neighbours), len(nct)),
            "with_either": _share(sum(1 for x in nct if "either" in x.neighbours), len(nct)),
            "with_neither": sum(1 for x in nct if "either" not in x.neighbours),
            "chord_tone_baseline_either": _share(sum(1 for x in chord if "either" in x.neighbours), len(chord))}


def stat_first_onsets(p: Piece, notes: tuple[Note, ...]) -> dict:
    """Does a hand span OPEN on a chord tone, and does the figure window? (the reader requires both)."""
    by_span: dict[int, list[Note]] = defaultdict(list)
    for x in notes:
        by_span[x.span].append(x)
    first = [min(here, key=lambda x: (x.onset, x.midi)) for _s, here in sorted(by_span.items())]
    misses = [x for x in first if not x.chord_tone]
    slot0 = [x for x in notes if x.slot == 0]
    opens = sum(1 for x in slot0 if x.chord_tone)
    return {"hand_spans": len(first), "opens_on_a_chord_tone": len(first) - len(misses),
            "share": _share(len(first) - len(misses), len(first)),
            "spans_opening_on_a_dissonance": [f"{p.spans[x.span].where} {_where(p, x)} {x.kind}" for x in misses],
            "figure_windows": len(slot0), "figure_window_opens_on_a_chord_tone": opens,
            "figure_window_share": _share(opens, len(slot0))}


# ----------------------------------------------------------------------------------------------
# M-E. The unresolved cases
# ----------------------------------------------------------------------------------------------

def stat_evidence(p: Piece, span: int, midi: int, others: tuple[int, ...] = ()) -> dict:
    """Where a pitch's downward step resolution sounds, if anywhere: register, octave, later, pedal."""
    targets = {midi - step for step in _RESOLUTION_STEPS}
    octaves = {t + _OCTAVE for t in targets} | {t - _OCTAVE for t in targets}
    spans = p.spans
    last = span + 1 >= len(spans)
    nxt: set[int] = set() if last else {t.midi for t in spans[span + 1].tones}
    classes = {m % _OCTAVE for m in nxt}  # lawcheck: L028 pitch-class fold of a MIDI number
    later = [j for j in range(span + 2, min(span + 2 + _DELAY_SPANS, len(spans)))
             if targets & {t.midi for t in spans[j].tones}]
    lowest = min(t.midi for t in spans[span].tones)
    struck = tuple(frozenset(t.midi for t in s.tones) for s in spans)
    lows = tuple(min(t.midi for t in s.tones) for s in spans)
    kin = {m - step for m in others if m != midi for step in _RESOLUTION_STEPS}
    return {"is_last_span": last, "next_root": None if last else spans[span + 1].root_name,
            "next_root_differs": not last and spans[span + 1].root != spans[span].root,
            "retained_as_a_chord_tone_of_the_next_chord": not last and _interval(
                midi, spans[span + 1].root) in p.chords[span + 1],
            "another_octave_of_the_same_seventh_resolves": bool(kin & nxt),
            "resolves_in_register": bool(targets & nxt), "resolves_an_octave_away": bool(octaves & nxt),
            "resolves_in_another_register": bool({t % _OCTAVE for t in targets} & classes),  # lawcheck: L028 pitch-class fold of a MIDI number
            "delayed_to_span": None if not later else spans[later[0]].where,
            "over_a_pedal": not last and lowest in nxt and lowest == lows[span + 1],
            "pitch_is_the_pedal": stat_pedal(struck, lows, span, midi)}


def stat_unresolved_class(evidence: dict, hand_root_agrees: bool | None, hand_hears_it: bool | None) -> str:
    """The class ladder of `_UNRESOLVED_CLASSES`: reader error, another register, later, pedal, absent."""
    if hand_root_agrees is False:
        return _UNRESOLVED_CLASSES[0]
    if hand_hears_it is False:
        return _UNRESOLVED_CLASSES[1]
    if evidence["resolves_in_register"]:
        return _UNRESOLVED_CLASSES[2]
    if not evidence["next_root_differs"] and not evidence["is_last_span"]:
        return _UNRESOLVED_CLASSES[3]
    if evidence["retained_as_a_chord_tone_of_the_next_chord"]:
        return _UNRESOLVED_CLASSES[4]
    if evidence["resolves_an_octave_away"]:
        return _UNRESOLVED_CLASSES[5]
    if evidence["resolves_in_another_register"]:
        return _UNRESOLVED_CLASSES[6]
    if evidence["delayed_to_span"] is not None:
        return _UNRESOLVED_CLASSES[7]
    if evidence["over_a_pedal"] or evidence["pitch_is_the_pedal"]:
        return _UNRESOLVED_CLASSES[8]
    return _ABSENT


def stat_leading_class(octave: bool, another_register: bool) -> str:
    """A leading tone that does not rise a semitone in register: where the resolution sounds."""
    if octave:
        return _UNRESOLVED_CLASSES[5]
    if another_register:
        return _UNRESOLVED_CLASSES[6]
    return _ABSENT


def _span_at(p: Piece, at: Fraction) -> int:
    return _span_of([s.start for s in p.spans], at)


def _window_notes(p: Piece, s: STR.Strand) -> str:
    return " ".join(f"{pitch_name(t.midi)}@{STR._slot_out(STR._slot(p.part, s.window, t))}" for t in s.struck)


def _hand_leading_case(p: Piece, span: CEN.Span, nxt: CEN.Span, tones: list[int],
                       after: set[int]) -> dict:
    """One hand-root leading tone that does not rise a semitone in register in the next span."""
    octave = any({m + _SEMITONE + _OCTAVE, m + _SEMITONE - _OCTAVE} & after for m in tones)
    another = any((m + _SEMITONE) % _OCTAVE in {x % _OCTAVE for x in after} for m in tones)  # lawcheck: L028 pitch-class fold of a MIDI number
    return {"case": span.where, "bars": _bars(p, span), "hand_root": span.root_name,
            "next_root": nxt.root_name, "leading_tones": [pitch_name(m) for m in tones],
            "notes": CEN.span_notes(p.census, span), "next_span_notes": CEN.span_notes(p.census, nxt),
            "resolves_an_octave_away": octave, "resolves_in_another_register": another,
            "tool_class": stat_leading_class(octave, another)}


def _bars(p: Piece, span: CEN.Span) -> str:
    return CEN._bar_text(p.census, span)


def stat_reader_sevenths(p: Piece) -> dict:
    """Strands' own seventh test, walked case by case so each unresolved window can be named."""
    by_lo = {s.window.lo: s for s in p.strands}
    cases: list[dict] = []
    tested = resolved = 0
    for s in p.strands:
        chord = s.window.chord
        nxt = by_lo.get(s.window.hi)
        if chord is None or chord.quality not in SEVENTH_QUALITIES or nxt is None or nxt.window.chord is None:
            continue
        pc = (chord.root + max(QUALITY_OFFSETS[chord.quality] & STR._SEVENTH_INTERVALS)) % _OCTAVE  # lawcheck: L028 pitch-class fold
        sevenths = sorted(m for m in s.sounding if m % _OCTAVE == pc)  # lawcheck: L028 pitch-class fold of a MIDI number
        if not sevenths or nxt.window.chord.root == chord.root:
            continue
        tested += 1
        below = [m for m in sevenths if {m - step for step in _RESOLUTION_STEPS} & nxt.sounding]
        resolved += bool(below)
        if not below:
            cases.append(_reader_case(p, s, nxt, sevenths))
    return {"windows_tested": tested, "resolved": resolved, "unresolved": len(cases), "cases": cases}


def _reader_case(p: Piece, s: STR.Strand, nxt: STR.Strand, sevenths: list[int]) -> dict:
    """One unresolved reader seventh, re-read on the hand roots."""
    span = _span_at(p, s.window.lo)
    midi = max(sevenths)
    hand = p.spans[span]
    others = tuple(sevenths)
    hears = any(_interval(t.midi, hand.root) in CEN._SEVENTHS for t in hand.tones)
    agrees = s.window.chord.root == hand.root
    evidence = stat_evidence(p, span, midi, others)
    return {"case": f"{s.window.bar}.{s.window.index}", "bar": s.window.bar,
            "reader_chord": s.window.chord.name, "reader_seventh": [pitch_name(m) for m in sevenths],
            "reader_next": nxt.window.chord.name, "hand_span": hand.where, "hand_root": hand.root_name,
            "hand_root_agrees": agrees, "hand_span_hears_a_seventh": hears,
            "window_notes": _window_notes(p, s), "next_window_notes": _window_notes(p, nxt),
            "hand_span_notes": CEN.span_notes(p.census, hand), "evidence": evidence,
            "tool_class": stat_unresolved_class(evidence, agrees, hears)}


def stat_reader_leading(p: Piece) -> dict:
    """Strands' functional leading-tone test, walked case by case."""
    by_lo = {s.window.lo: s for s in p.strands}
    cases: list[dict] = []
    tested = resolved = 0
    for s in p.strands:
        nxt = by_lo.get(s.window.hi)
        pc = STR._leading_pc("functional", s, nxt)
        if pc is None or nxt is None:
            continue
        tones = sorted(m for m in s.sounding if m % _OCTAVE == pc)  # lawcheck: L028 pitch-class fold of a MIDI number
        if not tones:
            continue
        tested += 1
        up = [m for m in tones if m + _SEMITONE in nxt.sounding]
        resolved += bool(up)
        if not up:
            cases.append(_leading_case(p, s, nxt, tones))
    return {"windows_tested": tested, "resolved": resolved, "unresolved": len(cases), "cases": cases}


def _leading_case(p: Piece, s: STR.Strand, nxt: STR.Strand, tones: list[int]) -> dict:
    """One unresolved reader leading tone, re-read on the hand roots."""
    span = _span_at(p, s.window.lo)
    hand = p.spans[span]
    after: set[int] = set() if span + 1 >= len(p.spans) else {t.midi for t in p.spans[span + 1].tones}
    octave = any({m + _SEMITONE + _OCTAVE, m + _SEMITONE - _OCTAVE} & nxt.sounding for m in tones)
    another = any((m + _SEMITONE) % _OCTAVE in {x % _OCTAVE for x in nxt.sounding} for m in tones)  # lawcheck: L028 pitch-class fold of a MIDI number
    return {"case": f"{s.window.bar}.{s.window.index}", "bar": s.window.bar,
            "reader_chord": s.window.chord.name, "leading_tones": [pitch_name(m) for m in tones],
            "hand_span": hand.where, "hand_root": hand.root_name,
            "hand_root_agrees": s.window.chord.root == hand.root,
            "window_notes": _window_notes(p, s), "next_window_notes": _window_notes(p, nxt),
            "resolves_an_octave_away_in_the_next_window": octave,
            "resolves_in_another_register_in_the_next_window": another,
            "next_hand_span_strikes_it": any(m + _SEMITONE in after for m in tones),
            "next_hand_span_notes": "" if span + 1 >= len(p.spans) else CEN.span_notes(p.census, p.spans[span + 1]),
            "tool_class": stat_leading_class(octave, another)}


def stat_hand_sevenths(p: Piece) -> dict:
    """Every hand span whose census sounds a seventh: does it resolve, and if not, why not."""
    cases: list[dict] = []
    tested = resolved = 0
    for i, span in enumerate(p.spans):
        intervals = CEN.stat_intervals(span)
        total = sum(row["weight"] for row in intervals.values())
        chosen = CEN.stat_chosen(intervals, CEN.stat_sounding(intervals, total, CEN._MEMBER_MIN_WEIGHT_SHARE))
        seventh = CEN.stat_seventh(span, p.spans[i - 1] if i else None,
                                   p.spans[i + 1] if i + 1 < len(p.spans) else None, intervals, chosen)
        if seventh is None:
            continue
        tested += 1
        resolved += seventh["resolves_down_in_register"]
        if not seventh["resolves_down_in_register"]:
            cases.append(_hand_seventh_case(p, i, seventh))
    absent = sum(1 for c in cases if c["tool_class"] == _ABSENT)
    return {"spans_with_a_seventh": tested, "resolved": resolved, "unresolved": len(cases),
            "unresolved_share": _share(len(cases), tested), "genuinely_absent": absent,
            "genuinely_absent_share": _share(absent, tested),
            "classes": dict(sorted(Counter(c["tool_class"] for c in cases).items())), "cases": cases}


def _hand_seventh_case(p: Piece, i: int, seventh: dict) -> dict:
    """One hand-root seventh that does not resolve down in register in the next span."""
    span = p.spans[i]
    names = set(seventh["pitches"])
    others = tuple(sorted({t.midi for t in span.tones if pitch_name(t.midi) in names}))
    midi = next(t.midi for t in span.tones if pitch_name(t.midi) == seventh["principal"])
    evidence = stat_evidence(p, i, midi, others)
    return {"case": span.where, "bars": _bars(p, span), "hand_root": span.root_name,
            "seventh": seventh["principal"], "all_seventh_pitches": seventh["pitches"],
            "prepared": seventh["prepared"],
            "notes": CEN.span_notes(p.census, span), "evidence": evidence,
            "next_span_notes": "" if i + 1 >= len(p.spans) else CEN.span_notes(p.census, p.spans[i + 1]),
            "tool_class": stat_unresolved_class(evidence, None, None)}


def stat_hand_leading(p: Piece) -> dict:
    """Every hand span whose root falls a fifth with its major third sounding: the leading tone."""
    cases: list[dict] = []
    tested = resolved = 0
    for i, span in enumerate(p.spans[:-1]):
        nxt = p.spans[i + 1]
        tones = sorted({t.midi for t in span.tones if _interval(t.midi, span.root) == _MAJOR_THIRD})
        if (nxt.root - span.root) % _OCTAVE != _FIFTH_DOWN or not tones:  # lawcheck: L028 root interval fold
            continue
        tested += 1
        after = {t.midi for t in nxt.tones}
        up = [m for m in tones if m + _SEMITONE in after]
        resolved += bool(up)
        if not up:
            cases.append(_hand_leading_case(p, span, nxt, tones, after))
    return {"spans_tested": tested, "resolved": resolved, "unresolved": len(cases),
            "unresolved_share": _share(len(cases), tested), "cases": cases}


# ----------------------------------------------------------------------------------------------
# Validation
# ----------------------------------------------------------------------------------------------

def validate_reader_reproduction(p: Piece, doc: dict, sevenths: dict, leading: dict) -> dict:
    """This tool's case-by-case walk against strands.yaml's published pooled counts."""
    proofs = doc["parts"][p.label]["proofs"]
    block = proofs["sevenths"]["windows"]["next_root_differs"]
    n, share = int(block["n"]), float(block["resolved_below_in_next_share"])
    published = round(n * share)
    lt = proofs["leading_tone"]["functional"]
    lt_n, lt_share = int(lt["n"]), float(lt["resolved_up_in_next_share"])
    lt_published = round(lt_n * lt_share)
    assert sevenths["windows_tested"] == n and sevenths["resolved"] == published, (
        f"{p.label}: strands.yaml publishes {published}/{n} sevenths resolved, this walk finds "
        f"{sevenths['resolved']}/{sevenths['windows_tested']}; the reproduction is not the same test")
    assert leading["windows_tested"] == lt_n and leading["resolved"] == lt_published, (
        f"{p.label}: strands.yaml publishes {lt_published}/{lt_n} leading tones resolved, this walk finds "
        f"{leading['resolved']}/{leading['windows_tested']}")
    return {"sevenths_published": f"{published}/{n}",
            "sevenths_reproduced": f"{sevenths['resolved']}/{sevenths['windows_tested']}",
            "leading_tones_published": f"{lt_published}/{lt_n}",
            "leading_tones_reproduced": f"{leading['resolved']}/{leading['windows_tested']}", "agree": True}


def bar_notes(p: Piece, bar: int) -> str:
    """Every note of one bar as pitch@slot, so a hand class can be checked against the page."""
    here = [x for x in p.notes if x.bar == bar]
    assert here, f"{p.label} bar {bar}: no note sounds there"
    lo = p.part.bar_start(bar)
    return " ".join(f"{pitch_name(x.midi)}@{STR._slot_out((x.onset - lo) / p.part.currency)}"  # lawcheck: L028 time over time, a conversion to currency units
                    for x in sorted(here, key=lambda x: (x.onset, x.midi)))


def validate_hand_dissonances(pieces: dict[str, Piece]) -> dict:
    """Every `_HAND_DISSONANCES` reading scored against the tool, with the note's context printed."""
    rows: list[dict] = []
    agree = 0
    for number, bar, pitch, hand, remark in _HAND_DISSONANCES:
        p = pieces[number]
        found = [x for x in p.notes if x.bar == bar and pitch_name(x.midi) == pitch]
        assert found, f"hand dissonance BWV {number} bar {bar} {pitch}: no such note is struck there"
        classes = " ".join(sorted({x.kind for x in found}))
        agree += classes == hand
        rows.append({"note": f"BWV {number} bar {bar} {pitch}", "read": remark, "hand": hand,
                     "tool": classes, "strikes_in_the_bar": len(found),
                     "context": "; ".join(f"{_where(p, x)} {x.kind} (contour {x.contour})" for x in found),
                     "bar_notes": bar_notes(p, bar)})
    return {"notes": len(rows), "agree": f"{agree}/{len(rows)}",
            "disagreements": [r for r in rows if r["hand"] != r["tool"]], "rows": rows}


def validate_hand_unresolved(cases: dict[str, dict]) -> dict:
    """Every `_HAND_UNRESOLVED` class scored against the tool's ladder, with the case printed."""
    rows: list[dict] = []
    agree = 0
    for number, frame, key, hand, remark in _HAND_UNRESOLVED:
        found = [c for c in cases[f"{number}:{frame}"]["cases"] if c["case"] == key]
        assert len(found) == 1, f"hand class BWV {number} {frame} {key}: {len(found)} such cases"
        tool = found[0].get("tool_class", "not_classed_by_the_tool")
        agree += tool == hand
        rows.append({"case": f"BWV {number} {frame} {key}", "hand": hand, "tool": tool, "read": remark,
                     "notes": found[0].get("notes", found[0].get("window_notes", ""))})
    return {"cases": len(rows), "agree": f"{agree}/{len(rows)}",
            "disagreements": [r for r in rows if r["hand"] != r["tool"]], "rows": rows}


# ----------------------------------------------------------------------------------------------
# Report
# ----------------------------------------------------------------------------------------------

def measure(p: Piece, doc: dict) -> dict:
    """Every statistic for one prelude: the census (M-F) and the unresolved cases (M-E)."""
    notes = p.notes
    reader_sevenths, reader_leading = stat_reader_sevenths(p), stat_reader_leading(p)
    return {"movement": p.census.movement, "metre": p.part.metre,
            "bars": [p.part.bar_lo, p.part.bar_hi], "hand_spans": len(p.spans),
            "currency_whole_notes": str(p.part.currency),
            "figure_window_whole_notes": None if p.part.figure_len is None else str(p.part.figure_len),
            "census": stat_census(notes), "by_metric_level": stat_by_level(notes),
            "by_figure_slot": stat_by_slot(notes), "by_figure_window": stat_by_window(notes),
            "accented_dissonance": stat_accented(p, notes), "per_bar": stat_per_bar(notes),
            "dissonant_runs": stat_runs(p, notes), "stepwise_neighbours": stat_neighbours(notes),
            "first_onsets": stat_first_onsets(p, notes),
            "reader_unresolved_sevenths": reader_sevenths, "reader_unresolved_leading_tones": reader_leading,
            "hand_sevenths": stat_hand_sevenths(p), "hand_leading_tones": stat_hand_leading(p),
            "reader_reproduction": validate_reader_reproduction(p, doc, reader_sevenths, reader_leading)}


def family(measured: dict[str, dict]) -> dict:
    """The three preludes pooled: n = 3 pieces, so every count is printed beside its share."""
    blocks = [measured[n] for n in _FAMILY]
    notes = sum(b["census"]["notes"] for b in blocks)
    nct = sum(b["census"]["non_chord_tones"] for b in blocks)
    classes = Counter()
    for b in blocks:
        classes.update(b["census"]["class_counts"])
    accented = sum(b["census"]["accented_non_chord_tones"] for b in blocks)
    sevenths = sum(b["hand_sevenths"]["spans_with_a_seventh"] for b in blocks)
    unresolved = sum(b["hand_sevenths"]["unresolved"] for b in blocks)
    absent = sum(b["hand_sevenths"]["genuinely_absent"] for b in blocks)
    return {"preludes": len(blocks), "notes": notes, "non_chord_tones": nct,
            "non_chord_tone_share": _share(nct, notes),
            "class_counts": {k: classes[k] for k in _CLASSES},
            "class_share_of_non_chord_tones": {k: _share(classes[k], nct) for k in _CLASSES[1:]},
            "accented_non_chord_tones": accented, "accented_share_of_all_notes": _share(accented, notes),
            "accented_share_of_non_chord_tones": _share(accented, nct),
            "triad_reading_non_chord_tones": sum(b["census"]["triad_reading_non_chord_tones"] for b in blocks),
            "hand_spans_opening_on_a_chord_tone": sum(b["first_onsets"]["opens_on_a_chord_tone"] for b in blocks),
            "hand_spans": sum(b["first_onsets"]["hand_spans"] for b in blocks),
            "figure_windows_opening_on_a_chord_tone": sum(
                b["first_onsets"]["figure_window_opens_on_a_chord_tone"] for b in blocks),
            "figure_windows": sum(b["first_onsets"]["figure_windows"] for b in blocks),
            "reader_unresolved_sevenths": sum(b["reader_unresolved_sevenths"]["unresolved"] for b in blocks),
            "reader_unresolved_leading_tones": sum(
                b["reader_unresolved_leading_tones"]["unresolved"] for b in blocks),
            "hand_sevenths": sevenths, "hand_sevenths_unresolved": unresolved,
            "hand_sevenths_genuinely_absent": absent,
            "hand_sevenths_genuinely_absent_share": _share(absent, sevenths),
            "hand_leading_tones": sum(b["hand_leading_tones"]["spans_tested"] for b in blocks),
            "hand_leading_tones_unresolved": sum(b["hand_leading_tones"]["unresolved"] for b in blocks)}


def bounds(measured: dict[str, dict], pooled: dict) -> dict:
    """The falsifiable bounds a single-line checker could carry without refusing Bach. Bounds only."""
    blocks = {n: measured[n] for n in _FAMILY}
    delays = [f"BWV {n} {c['case']} waits until {c['evidence']['delayed_to_span']}"
              for n, b in blocks.items() for c in b["hand_sevenths"]["cases"]
              if c["evidence"]["delayed_to_span"] is not None]
    return {
        "accented_dissonance_per_bar": {
            "max_in_one_bar": max(b["per_bar"]["max_accented_in_one_bar"] for b in blocks.values()),
            "per_prelude": {n: b["per_bar"]["max_accented_in_one_bar"] for n, b in blocks.items()},
            "family_share_of_all_notes": pooled["accented_share_of_all_notes"],
            "bound": "a bar may carry this many accented dissonances; the family share is the average, "
                     "never the ceiling"},
        "dissonance_per_bar": {
            "max_share_in_one_bar": max(b["per_bar"]["max_non_chord_tone_share_in_one_bar"]
                                        for b in blocks.values()),
            "per_prelude": {n: b["per_bar"]["max_non_chord_tone_share_in_one_bar"] for n, b in blocks.items()},
            "family_share": pooled["non_chord_tone_share"]},
        "slots_that_must_carry_a_chord_tone": {
            "per_prelude": {n: b["by_figure_slot"]["slots_always_a_chord_tone"] for n, b in blocks.items()},
            "slot_0_chord_tone_share": {n: b["by_figure_slot"]["slot_0_chord_tone_share"]
                                        for n, b in blocks.items()},
            "hand_span_opens_on_a_chord_tone": {n: b["first_onsets"]["share"] for n, b in blocks.items()},
            "bound": "no slot is a chord tone in every prelude unless the list above says so"},
        "downbeat": {"chord_tone_share": {n: b["by_metric_level"]["bar"]["chord_tone_share"]
                                          for n, b in blocks.items()},
                     "dissonant_downbeats": {n: len(b["accented_dissonance"]["downbeats"])
                                             for n, b in blocks.items()}},
        "consecutive_dissonance": {
            "longest_run_of_onset_groups_with_no_chord_tone": {
                n: b["dissonant_runs"]["longest_run_of_dissonant_groups"] for n, b in blocks.items()}},
        "a_seventh_may_wait": {
            "resolves_in_the_next_span": {n: f"{b['hand_sevenths']['resolved']}/"
                                             f"{b['hand_sevenths']['spans_with_a_seventh']}"
                                          for n, b in blocks.items()},
            "delayed_cases": delays, "delay_spans_searched": _DELAY_SPANS,
            "genuinely_absent_share": pooled["hand_sevenths_genuinely_absent_share"]},
        "stepwise_neighbour": {
            "share_with_either": {n: b["stepwise_neighbours"]["with_either"] for n, b in blocks.items()},
            "dissonances_with_neither": {n: b["stepwise_neighbours"]["with_neither"]
                                         for n, b in blocks.items()},
            "chord_tone_baseline": {n: b["stepwise_neighbours"]["chord_tone_baseline_either"]
                                    for n, b in blocks.items()},
            "bound": "the reader FORCES this to 1.00; the measured value is the real one"},
        "left_by_leap": {"share_of_non_chord_tones": {n: b["census"]["left_by_leap_share_of_non_chord_tones"]
                                                      for n, b in blocks.items()},
                         "counts": {n: b["census"]["left_by_leap"] for n, b in blocks.items()}},
        "the_seventh_alone_makes_it_a_chord_tone": {
            n: b["census"]["the_seventh_is_the_only_chord_membership"] for n, b in blocks.items()},
        "accented_classes": {n: b["accented_dissonance"]["by_class"] for n, b in blocks.items()},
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
    ids = STR._select(conn, _FAMILY)
    docs = {"implied_harmony": STR._harmony_doc(conn, args.db, ids), "arc": _load_yaml(_INPUTS["arc"]),
            "chains": _load_yaml(_INPUTS["chains"])}
    CEN._check_inputs(docs, stamp, ids)
    strands_doc = _load_yaml(_STRANDS)
    _check_strands(strands_doc, stamp, ids)
    pieces = {number: build(conn, number, movement, docs) for number, movement in sorted(ids.items())}
    measured = {number: measure(p, strands_doc) for number, p in pieces.items()}
    pooled = family(measured)
    cases = {f"{n}:{frame}": measured[n][key] for n in _FAMILY for frame, key in _CASE_KEYS.items()}
    doc = {
        "meta": {"measure": "M-F the non-chord-tone census and M-E the unresolved cases, on the HAND-READ roots",
                 "tool": "tools/mine_cello_prelude_dissonance.py",
                 "slice": {"catalog": "BWV", "catalog_numbers": list(_FAMILY), "ordinal": 1, "preferred": True,
                           "query": " ".join(STR._SELECT_SQL.split())},
                 "movement_ids": dict(sorted(ids.items())), "corpus": stamp,
                 "interpret_version": INTERPRET_VERSION,
                 "inputs": {name: {"path": f"data/mined/cello_preludes/{path.name}",
                                   "sha256": _sha256(path), "stamp": "asserted equal"}
                            for name, path in sorted(_INPUTS.items())},
                 "harmonic_authority": "the hand root grid _HAND_ROOTS in tools/mine_cello_prelude_chains.py, "
                                       "imported through the census; the reader is located, never trusted",
                 "parameters": {"member_min_weight_share": CEN._MEMBER_MIN_WEIGHT_SHARE,
                                "resolution_steps_semitones": list(_RESOLUTION_STEPS),
                                "step_max_semitones": _STEP, "delay_spans_searched": _DELAY_SPANS,
                                "accented_levels": list(_ACCENTED_LEVELS)},
                 "notes": ["Bars are 1-based; a hand span's `case` key is bar.beat, a reader case is bar.window.",
                           "A figure slot counts the part's currency from the FIGURE WINDOW's start.",
                           "A chord tone is a member of its hand span's chord, the census's own decision.",
                           "n = 3 preludes: several devices occur once, and the rows name them."]},
        "validation": {"hand_grid": CEN.validate_hand_grid(docs["chains"]),
                       "reader_reproduction": {p.label: measured[n]["reader_reproduction"]
                                               for n, p in pieces.items()},
                       "hand_dissonances": validate_hand_dissonances(pieces),
                       "hand_unresolved": validate_hand_unresolved(cases)},
        "family": pooled,
        "bounds": bounds(measured, pooled),
        "preludes": {p.label: measured[number] for number, p in pieces.items()},
    }
    conn.close()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(_HEADER + yaml.safe_dump(doc, sort_keys=False, default_flow_style=None, width=160,
                                                 allow_unicode=False), encoding="utf-8")
    print("hand dissonances:", doc["validation"]["hand_dissonances"]["agree"],
          "hand unresolved:", doc["validation"]["hand_unresolved"]["agree"])
    for label, block in doc["preludes"].items():
        print(label, block["census"]["notes"], "notes,", block["census"]["non_chord_tones"], "dissonances,",
              block["census"]["accented_non_chord_tones"], "accented; reader unresolved",
              block["reader_unresolved_sevenths"]["unresolved"], "sevenths",
              block["reader_unresolved_leading_tones"]["unresolved"], "leading tones; hand sevenths",
              f"{block['hand_sevenths']['unresolved']}/{block['hand_sevenths']['spans_with_a_seventh']}",
              "unresolved,", block["hand_sevenths"]["genuinely_absent"], "genuinely absent")
    print(f"wrote {args.out}")
    return 0


_CASE_KEYS: dict[str, str] = {"reader_seventh": "reader_unresolved_sevenths",
                              "reader_leading": "reader_unresolved_leading_tones",
                              "hand_seventh": "hand_sevenths", "hand_leading": "hand_leading_tones"}

_HEADER: str = (
    "# THE DISSONANCE PICTURE of Bach's solo-cello preludes on the HAND-READ roots (M-F and M-E).\n"
    "# Measured by tools/mine_cello_prelude_dissonance.py. Family = BWV 1007, 1008, 1009. Every note is\n"
    "# classed against the chord of its HAND span (the grid in tools/mine_cello_prelude_chains.py, whose\n"
    "# members the census decides from the notes), so nothing here rests on the M2 chord reader's legality\n"
    "# rules -- which force 'every non-chord tone has a stepwise neighbour' to 1.00 and make a window open on\n"
    "# a chord tone by construction (cello_prelude.md S2.6, S5 M-F). The reader appears ONLY as the thing\n"
    "# being located: its 9 unresolved sevenths and 3 unresolved leading tones, each re-read here.\n"
    "# The class of a note is [MEAS] on the notes and [HAND] on the roots; `bounds` is arithmetic over them.\n"
    "# Regenerate: .venv\\Scripts\\python.exe tools\\mine_cello_prelude_dissonance.py --db <main>\\corpus\\canonical.db\n"
)

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
