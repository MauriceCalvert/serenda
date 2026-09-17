# lawcheck: M008 measurement tool, one function per statistic
r"""M5 THE INSTRUMENT: register, open strings, multi-stops and the second MIDI track of Bach's
six cello-suite preludes (BWV 1007-1012, movement 1), with the BWV 1006/1 violin Preludio as a
comparator.

    .venv\Scripts\python.exe tools\mine_cello_prelude_register.py --db D:\projects\serenda\corpus\canonical.db

Writes data/mined/cello_preludes/register.yaml. A measurement, never a gate: exit code 0.

THE SLICE is selected by catalogue, never by movement id (ids are corpus-generation-scoped):
the PREFERRED tMovement of each (BWV number, ordinal 1), joined tMovement -> tFile -> tWork.

THE UNIT is the METRE SEGMENT of the movement (`MetreMap.segments`), so BWV 1011's 4/4
introduction and 3/8 fugue are measured apart, while a single-metre prelude is one part.

READING. Notes come from tNote under the movement's actuators, junk excluded, placed on the
corpus's own bar grid (`analysis.io.canonical_grid`, the same authority `canonical_reader` uses;
the read is asserted note-for-note equal to `load_movement`). Both actuators are MERGED into one
line: every onset tick becomes one group holding one note per distinct pitch; a second note of the
same pitch at the same tick is a DUPLICATE and is dropped (listed in the data). A group of two or
more distinct pitches is a MULTI-STOP.

WHAT EACH SECTION MEASURES AND HOW:
  actuators -- per non-reference actuator (reference = ordinal 1), each note classified against
    the reference: same-onset unison / octave / other interval, interleaved (a reference onset
    within one metrical beat), interleaved against a reference that repeats one pitch there, or
    alone (no reference onset within a beat). Contiguous bar stretches carry the class counts.
  register -- compass; per bar lo/hi/median over note pitches (count-weighted, not
    duration-weighted); non-overlapping 4-bar windows; apex and nadir (first onset reaching the
    extreme, every bar reaching it, and runs of bars whose bar extreme lies within 2 semitones:
    the sustained region); pitch span per metrical beat and per half bar (duple) or bar (triple);
    the arc as four near-equal bar chunks, a bar-median trend and the highest/lowest window.
  open_strings -- share of notes whose MIDI pitch equals an open string of THIS work's instrument
    (standard C2 G2 D3 A3; 1011 scordatura C2 G2 D3 G3; 1012 five strings adding E4; violin
    G3 D4 A4 E5). MIDI cannot say whether such a pitch was played open or stopped.
  top_string_pitch_test -- whether the MIDI encodes SOUNDING pitch. Scordatura NOTATION of 1011
    writes top-string notes a tone high; a written-pitch encoding would put the notes at or above
    the top open string in the collection of the key a tone above. So the share of those notes
    OUTSIDE the key's collection (minor: natural minor + raised 6th and 7th) is set against the
    share outside the collection a tone above, once against the home key and once against each
    bar's tKeyArea key (a modulating piece defeats the home-key reading: 1010 is the case). The
    notes below the top string are the control, and the other works are controls too.
  pedals -- a pitch re-struck at a FIXED onset period k (2, 3, 4, 6, 8, 12 or 16 onsets) at least
    6 times in succession, strictly (one miss ends the run). A run whose hit lattice lies inside
    another run of the same pitch at a dividing period is dropped; runs of one pitch that overlap
    or lie within one period of each other merge into a REGION. A region whose first-to-last hit
    spans >= 1.5 bars is a `pedal`, a shorter one a `figure_pivot` (a cell's recurring note);
    `alternation` = some component run has k = 2 (bariolage); `position_in_span` says whether
    every other note in its span lies above (lowest), below (highest) or on both sides (inner).
    Onsets inside an ornament run (see intervals) offer no pedal pitch. A second detector,
    `downbeat_bass_pedals`, takes runs of >= 4 consecutive bars whose first onset has the same
    lowest pitch: a held or irregularly re-struck bass pedal the periodic detector misses.
    Degrees: in the catalogue home key and in the corpus tKeyArea local key (detected, low
    confidence -- a cross-check, not a source). The summary's `pedals_4_plus_bars` is computed
    from the part's OWN two tables: every `pedal` region and every downbeat bass pedal spanning
    >= 4 bars (first to last bar, inclusive), a row of one pitch in both tables whose bars
    overlap counted once; on / off an open string, and again for the BASS rows (a downbeat bass
    pedal, or a region whose position is lowest).
  intervals -- signed semitones between consecutive onsets that are both single notes (a
    multi-stop breaks the chain); again without ornament runs (>= 6 onsets at <= 1/32 whole note
    alternating two pitches <= 2 semitones apart: sequencer-realised trills); largest leaps;
    leaps across a beat / half-bar boundary (last onset of a unit to the first of the next)
    against leaps inside a unit.
  multistops -- every group of >= 2 distinct pitches with intervals from the lowest, role tags,
    and any note HELD over later onsets (release_tick is a MIDI gate: a note counts as held only
    when its release passes a later onset by more than 1/32 whole note).
  gates -- how the MIDI gate (release_tick - onset_tick) stands to the WRITTEN value, by duration
    class. Every note of the merged line with a later onset in the part is read against its
    inter-onset interval (IOI, to the next merged onset); the duration class is that IOI in whole
    notes. A note is FOLLOWED BY SILENCE when the next onset comes >= 1/16 whole note after the
    latest release so far (every note read, duplicates included: the figures and arc tools' rule).
    Only where no silence follows is the IOI the written value, so the ratio gate / IOI, the
    modal shortfall IOI - gate (whole notes) and the notes held past the next onset (by more than
    1/32) and the notes whose gate reaches the next onset exactly (shortfall 0) are taken over
    those notes; the silence-followed notes are counted and listed, and so is every note with no
    silence after it whose gate is under 0.9 of its IOI. The silence test itself reads gates, so a
    note encoded short by a whole value would sit in the silence list: that list is the place to
    look for one. A constant gate would show as a ratio falling as the class grows.
  final_bars -- exactly what sounds in the last two bars of the part, gates in quarters.
  engine_range -- against data/instruments/cello.yaml (read, not copied): notes outside its
    range, multi-stops over its max_simultaneous, widest double stop.

Fractions of length are the START of the bar (or the onset) as a share of the part's length:
bar 1 = 0.0. Bars are 1-based everywhere; beats are the corpus's denominator-unit beats (quarter
beats in 4/4 and 3/4, eighth beats in 12/8 and 3/8).
"""
from __future__ import annotations

import argparse
import bisect
import math
import sqlite3
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Callable

import yaml

from analysis.io.canonical_grid import MovementGrid, movement_grid
from analysis.io.canonical_reader import load_movement
from analysis.io.corpus_provenance import stamp_of, to_json
from analysis.io.corpus_reader import pitch_name

_REPO: Path = Path(__file__).resolve().parents[1]
_DEFAULT_OUT: Path = _REPO / "data" / "mined" / "cello_preludes" / "register.yaml"
_ENGINE_INSTRUMENT: Path = _REPO / "data" / "instruments" / "cello.yaml"

_CATALOG: str = "BWV"
_PRELUDES: tuple[str, ...] = ("1007", "1008", "1009", "1010", "1011", "1012")
_COMPARATORS: tuple[str, ...] = ("1006",)
_ORDINAL: int = 1
_SLICE_SQL: str = (
    "SELECT m.ID, m.title, m.key FROM tMovement m JOIN tFile f ON f.ID = m.file "
    "JOIN tWork w ON w.ID = f.work WHERE w.catalog = :catalog AND w.catalog_number = :number "
    "AND m.ordinal = :ordinal AND m.preferred = 1")
_NOTE_SQL: str = (
    "SELECT n.ID, a.ID, a.ordinal, n.midiNote, n.onset_tick, n.release_tick FROM tNote n "
    "JOIN tActuator a ON a.ID = n.actuator LEFT JOIN tNoteJunk j ON j.note = n.ID "
    "WHERE a.movement = :movement AND j.note IS NULL ORDER BY n.onset_tick, a.ordinal, n.midiNote")

_CELLO: tuple[int, ...] = (36, 43, 50, 57)
_OPEN_STRINGS: dict[str, tuple[tuple[int, ...], str]] = {
    "1007": (_CELLO, "cello, standard tuning C2 G2 D3 A3"),
    "1008": (_CELLO, "cello, standard tuning C2 G2 D3 A3"),
    "1009": (_CELLO, "cello, standard tuning C2 G2 D3 A3"),
    "1010": (_CELLO, "cello, standard tuning C2 G2 D3 A3"),
    "1011": ((36, 43, 50, 55), "cello in scordatura, A string tuned down to G3: C2 G2 D3 G3"),
    "1012": ((36, 43, 50, 57, 64), "five-string instrument C2 G2 D3 A3 E4"),
    "1006": ((55, 62, 69, 76), "violin G3 D4 A4 E5 (comparator)"),
}
_REFERENCE_ACTUATOR: int = 1
_COMPOUND_BEAT: int = 3                 # a compound metre's beat is three denominator units
_PEDAL_PERIODS: tuple[int, ...] = (2, 3, 4, 6, 8, 12, 16)
_PEDAL_MIN_HITS: int = 6
_ALTERNATION_PERIOD: int = 2
_PEDAL_MIN_BARS: Fraction = Fraction(3, 2)   # first-to-last hit; shorter = a figure's pivot note
_BASS_PEDAL_MIN_BARS: int = 4
_EXTREME_BAND: int = 2                  # semitones: the sustained apex / nadir region
_WINDOW_BARS: int = 4
_ARC_CHUNKS: int = 4
_TREND_BARS: int = 10
_TRILL_MAX_IOI: Fraction = Fraction(1, 32)
_TRILL_MAX_STEP: int = 2
_TRILL_MIN_NOTES: int = 6
_HOLD_TOLERANCE: Fraction = Fraction(1, 32)
_SILENCE_MIN: Fraction = Fraction(1, 16)    # the figures and arc tools' silence floor, whole notes
_P10: float = 0.1
_SHORT_GATE_RATIO: float = 0.9              # gate / IOI below this with no silence after: listed as short
_QUARTERS_PER_WHOLE: int = 4
_TOP_LEAPS: int = 8
_FINAL_BARS: int = 2
_OCTAVE: int = 12
_P90: float = 0.9
_ROUND: int = 3
_MIN_TEST_NOTES: int = 12
_TONE: int = 2
_YAML_WIDTH: int = 4096                 # one table row, one per-bar series, one line each
_LETTER_PC: dict[str, int] = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
_ACCIDENTAL: dict[str, int] = {"": 0, "#": 1, "\u266f": 1, "b": -1, "\u266d": -1}
_MODES: tuple[str, ...] = ("major", "minor")
_PC_NAMES: tuple[str, ...] = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
_DEGREES: tuple[str, ...] = ("1", "b2", "2", "b3", "3", "4", "#4", "5", "b6", "6", "b7", "7")
_COLLECTION: dict[str, frozenset[int]] = {
    "major": frozenset({0, 2, 4, 5, 7, 9, 11}),
    "minor": frozenset({0, 2, 3, 5, 7, 8, 9, 10, 11}),   # natural minor + raised 6th and 7th
}
# Earlier ad-hoc claims (2026-09-16, raw MIDI/.note) inside this tool's scope, tested on the DB.
_CLAIMS: tuple[dict[str, object], ...] = (
    {"claim": "BWV 1007 bars 1-4 sit over a G2 pedal", "work": "1007", "test": "pedal",
     "midi": 43, "bars": [1, 4]},
    {"claim": "BWV 1007 nadir C2 at bar 21", "work": "1007", "test": "nadir", "midi": 36,
     "bar": 21},
    {"claim": "BWV 1007 open-A pedal bariolage bars 31-36", "work": "1007", "test": "pedal",
     "midi": 57, "bars": [31, 36]},
    {"claim": "BWV 1007 D pedal at bars 37-38", "work": "1007", "test": "pedal", "midi": 50,
     "bars": [37, 38]},
    {"claim": "BWV 1007 apex G4 at bars 39-41", "work": "1007", "test": "apex", "midi": 67,
     "bars": [39, 41]},
    {"claim": "BWV 1007 final chord G2 B3 G4 at bar 42", "work": "1007", "test": "chord",
     "midis": [43, 59, 67], "bar": 42},
    {"claim": "BWV 1012 reaches G5, above the engine cello ceiling", "work": "1012",
     "test": "compass_hi", "midi": 79},
)


@dataclass(frozen=True)
class Note:
    note_id: int
    actuator_id: int
    actuator: int            # tActuator.ordinal: MIDI order, NOT register
    midi: int
    onset_tick: int
    release_tick: int
    bar: int
    beat: Fraction
    offset: Fraction         # whole notes from the movement's notated origin


@dataclass(frozen=True)
class Onset:
    tick: int
    bar: int
    beat: Fraction
    offset: Fraction
    notes: tuple[Note, ...]  # one per distinct pitch, ascending

    @property
    def pitches(self) -> tuple[int, ...]:
        return tuple(n.midi for n in self.notes)


@dataclass(frozen=True)
class Part:
    label: str
    bar_lo: int
    bar_hi: int
    num: int
    den: int
    start: Fraction
    length: Fraction
    beat: Fraction
    group: Fraction
    group_name: str
    notes: tuple[Note, ...]                    # every note read, duplicates included
    onsets: tuple[Onset, ...]                  # merged and deduplicated
    duplicates: tuple[tuple[Note, Note], ...]  # (kept, dropped)


@dataclass(frozen=True)
class Context:
    number: str
    ppq: int
    home: tuple[int, str]
    strings: tuple[int, ...]
    key_areas: tuple[tuple[int, int, str], ...]
    cadence_bars: frozenset[int]
    section_starts: frozenset[int]
    comparator: bool


@dataclass(frozen=True)
class PedalRun:
    midi: int
    period: int
    first: int               # onset index of the first hit
    hits: int

    @property
    def last(self) -> int:
        return self.first + (self.hits - 1) * self.period


class _FlowMap(dict):
    """A mapping the YAML writer puts on ONE line: a table row, not a section."""


# ---------------------------------------------------------------- reading

def _resolve(conn: sqlite3.Connection, number: str) -> tuple[int, str, str]:
    rows = conn.execute(_SLICE_SQL, {"catalog": _CATALOG, "number": number,
                                     "ordinal": _ORDINAL}).fetchall()
    assert len(rows) == 1, (
        f"{_CATALOG} {number} ordinal {_ORDINAL}: expected exactly one preferred movement, found "
        f"{len(rows)}. The catalogue split of the cello suites (#0461) must be in this corpus; "
        f"rebuild with tools\\corpus\\build_canonical.cmd.")
    mid, title, key = rows[0]
    return int(mid), str(title), str(key)


def _parse_key(text: str) -> tuple[int, str]:
    tonic, _, mode = text.strip().partition(" ")
    assert tonic and tonic[0] in _LETTER_PC and tonic[1:] in _ACCIDENTAL and mode in _MODES, (
        f"key {text!r} is not '<letter>[accidental] major|minor'; fix the catalogue key at source")
    return (_LETTER_PC[tonic[0]] + _ACCIDENTAL[tonic[1:]]) % _OCTAVE, mode


def _notes(conn: sqlite3.Connection, movement_id: int, grid: MovementGrid) -> list[Note]:
    notes: list[Note] = []
    for nid, aid, ordinal, midi, onset, release in conn.execute(
            _NOTE_SQL, {"movement": movement_id}):
        assert release >= onset, f"note {nid}: release_tick {release} precedes onset {onset}"
        bar, beat = grid.bar_beat(onset_tick=int(onset))
        notes.append(Note(note_id=int(nid), actuator_id=int(aid), actuator=int(ordinal),
                          midi=int(midi), onset_tick=int(onset), release_tick=int(release),
                          bar=bar, beat=beat, offset=grid.offset(onset_tick=int(onset))))
    assert notes, f"movement {movement_id}: no notes"
    return notes


def _assert_reader_agrees(conn: sqlite3.Connection, movement_id: int, notes: list[Note]) -> None:
    """The harness reader and this read must be the same notes on the same grid."""
    piece = load_movement(conn, movement_id)
    theirs = Counter((r.bar, r.beat, r.midi, r.track) for r in piece.rows)
    mine = Counter((n.bar, float(n.beat), n.midi, str(n.actuator_id)) for n in notes)
    assert theirs == mine, (
        f"movement {movement_id}: this tool's note read disagrees with load_movement "
        f"({sum((theirs - mine).values())} rows only there, {sum((mine - theirs).values())} "
        f"only here); fix the SQL here, not the reader")


def _merge(notes: list[Note]) -> tuple[list[Onset], list[tuple[Note, Note]]]:
    by_tick: dict[int, list[Note]] = defaultdict(list)
    for note in notes:
        by_tick[note.onset_tick].append(note)
    onsets: list[Onset] = []
    duplicates: list[tuple[Note, Note]] = []
    for tick in sorted(by_tick):
        kept: dict[int, Note] = {}
        for note in sorted(by_tick[tick], key=lambda n: (n.actuator, n.note_id)):
            if note.midi in kept:
                duplicates.append((kept[note.midi], note))
                continue
            kept[note.midi] = note
        first = by_tick[tick][0]
        onsets.append(Onset(tick=tick, bar=first.bar, beat=first.beat, offset=first.offset,
                            notes=tuple(kept[m] for m in sorted(kept))))
    return onsets, duplicates


def _units(num: int, den: int) -> tuple[Fraction, Fraction, str]:
    """(beat, group, group name) in whole notes: a compound metre beats in dotted units."""
    assert num > 0 and den > 0, f"metre {num}/{den} is not a metre"
    compound = num % _COMPOUND_BEAT == 0 and num > _COMPOUND_BEAT  # lawcheck: L028 metre numerator divisibility, one unit
    beat = Fraction(_COMPOUND_BEAT if compound else 1, den)
    bar = Fraction(num, den)
    beats = bar / beat
    assert beats.denominator == 1, f"metre {num}/{den}: {beats} beats per bar"
    if beats.numerator % 2 == 0:  # lawcheck: L028 beats per bar parity picks half bar vs bar
        return beat, bar / 2, "half_bar"
    return beat, bar, "bar"


def _parts(grid: MovementGrid, notes: list[Note], onsets: list[Onset],
           duplicates: list[tuple[Note, Note]]) -> list[Part]:
    segments = grid.metre.segments
    parts: list[Part] = []
    for index, seg in enumerate(segments):
        lo = seg.bars_before + 1
        hi = segments[index + 1].bars_before if index + 1 < len(segments) else onsets[-1].bar
        assert hi >= lo, f"metre segment {index + 1} holds no bar ({lo}..{hi})"
        beat, group, group_name = _units(seg.num, seg.den)
        label = "whole" if len(segments) == 1 else f"bars {lo}-{hi} in {seg.num}/{seg.den}"
        parts.append(Part(
            label=label, bar_lo=lo, bar_hi=hi, num=seg.num, den=seg.den, start=seg.at_whole,
            length=Fraction(seg.num, seg.den) * (hi - lo + 1),  # lawcheck: L028 bar length x bar count = part length, whole notes
            beat=beat, group=group, group_name=group_name,
            notes=tuple(n for n in notes if lo <= n.bar <= hi),
            onsets=tuple(o for o in onsets if lo <= o.bar <= hi),
            duplicates=tuple(d for d in duplicates if lo <= d[0].bar <= hi)))
    return parts


def _key_areas(conn: sqlite3.Connection, mid: int) -> tuple[tuple[int, int, str], ...]:
    return tuple((int(lo), int(hi), str(key)) for lo, hi, key in conn.execute(
        "SELECT bar_lo, bar_hi, key FROM tKeyArea WHERE movement = ? ORDER BY bar_lo", (mid,)))


def _bars_of(conn: sqlite3.Connection, sql: str, mid: int) -> frozenset[int]:
    return frozenset(int(b) for (b,) in conn.execute(sql, (mid,)) if b is not None)


def _engine_limits(path: Path) -> tuple[int, int, int]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(raw, dict) and isinstance(raw.get("actuators"), list) \
        and len(raw["actuators"]) == 1, f"{path}: expected one actuator"
    act = raw["actuators"][0]
    span, most = act.get("range"), act.get("max_simultaneous")
    assert isinstance(span, list) and len(span) == 2 and all(isinstance(v, int) for v in span) \
        and isinstance(most, int), f"{path}: actuator needs range [lo, hi] and max_simultaneous"
    return span[0], span[1], most


# ---------------------------------------------------------------- small helpers

def _beat_out(beat: Fraction) -> float | int:
    value = float(beat)
    return int(value) if value.is_integer() else round(value, _ROUND)


def _bar_frac(part: Part, bar: int) -> float:
    return round((bar - part.bar_lo) / (part.bar_hi - part.bar_lo + 1), _ROUND)  # lawcheck: L028 position fraction, bar index over bar count


def _frac(part: Part, offset: Fraction) -> float:
    return round(float((offset - part.start) / part.length), _ROUND)


def _where(part: Part, onset: Onset) -> dict[str, object]:
    return {"bar": onset.bar, "beat": _beat_out(onset.beat), "frac": _frac(part, onset.offset)}


def _unit_index(part: Part, offset: Fraction, unit: Fraction) -> int:
    return int((offset - part.start) / unit)


def _runs(values: list[int]) -> list[list[int]]:
    runs: list[list[int]] = []
    for v in sorted(set(values)):
        if runs and v == runs[-1][1] + 1:
            runs[-1][1] = v
            continue
        runs.append([v, v])
    return runs


def _median(values: list[int]) -> float | int | None:
    return statistics.median(values) if values else None


def _nearest_rank(values: list[int] | list[float], share: float) -> int | float:
    ordered = sorted(values)
    return ordered[max(0, math.ceil(len(ordered) * share) - 1)]  # lawcheck: L028 nearest-rank percentile index


def _p90(values: list[int]) -> int:
    return int(_nearest_rank(values, _P90))


def _degree(midi: int, tonic: int) -> str:
    return _DEGREES[(midi - tonic) % _OCTAVE]  # lawcheck: L028 pitch-class wrap


def _local_key(areas: tuple[tuple[int, int, str], ...], bar: int) -> str | None:
    return next((key for lo, hi, key in areas if lo <= bar <= hi), None)


def _pitches(part: Part) -> list[int]:
    return [p for o in part.onsets for p in o.pitches]


def _share(count: int, total: int) -> float | None:
    return round(count / total, _ROUND) if total else None


# ---------------------------------------------------------------- 1. actuators

def _classify(note: Note, ref_tick: dict[int, list[int]], ref_offsets: list[Fraction],
              ref_midis: list[int], beat: Fraction) -> str:
    here = ref_tick.get(note.onset_tick, [])
    if note.midi in here:
        return "unison_same_onset"
    if any((note.midi - p) % _OCTAVE == 0 for p in here):  # lawcheck: L028 pitch-class wrap
        return "octave_same_onset"
    if here:
        return "other_interval_same_onset"
    lo = bisect.bisect_left(ref_offsets, note.offset - beat)
    near = ref_midis[lo:bisect.bisect_right(ref_offsets, note.offset + beat)]
    if not near:
        return "alone_no_reference_within_a_beat"
    if len(near) >= 2 and len(set(near)) == 1:
        return "interleaved_reference_repeats_one_pitch"
    return "interleaved"


def _versus(part: Part, notes: list[Note], ref: list[Note]) -> dict[str, object]:
    ref_tick: dict[int, list[int]] = defaultdict(list)
    for r in ref:
        ref_tick[r.onset_tick].append(r.midi)
    ordered = sorted(ref, key=lambda r: (r.offset, r.midi))
    offsets, midis = [r.offset for r in ordered], [r.midi for r in ordered]
    labelled = [(n, _classify(n, ref_tick, offsets, midis, part.beat)) for n in notes]
    intervals: Counter[int] = Counter(
        n.midi - p for n, c in labelled if c.endswith("same_onset") and c != "unison_same_onset"
        for p in ref_tick[n.onset_tick])
    stretches = [_FlowMap({"bars": [lo, hi],
                  "notes": sum(1 for n, _ in labelled if lo <= n.bar <= hi),
                  "reference_notes": sum(1 for r in ref if lo <= r.bar <= hi),
                  "classes": dict(Counter(c for n, c in labelled if lo <= n.bar <= hi))})
                 for lo, hi in _runs([n.bar for n in notes])]
    return {"notes": len(notes), "classes": dict(Counter(c for _, c in labelled)),
            "same_onset_intervals_semitones_vs_reference": dict(sorted(intervals.items())),
            "stretches": stretches}


def _actuators(part: Part) -> dict[str, object]:
    by_act: dict[int, list[Note]] = defaultdict(list)
    for note in part.notes:
        by_act[note.actuator].append(note)
    out: dict[str, object] = {
        "reference_ordinal": _REFERENCE_ACTUATOR,
        "per_actuator": {str(a): {"notes": len(ns), "lo": pitch_name(min(n.midi for n in ns)),
                                  "hi": pitch_name(max(n.midi for n in ns))}
                         for a, ns in sorted(by_act.items())}}
    for actuator in sorted(a for a in by_act if a != _REFERENCE_ACTUATOR):
        out[f"actuator_{actuator}_vs_{_REFERENCE_ACTUATOR}"] = _versus(
            part, by_act[actuator], by_act.get(_REFERENCE_ACTUATOR, []))
    return out


def _duplicates(part: Part) -> dict[str, object]:
    return {"count": len(part.duplicates),
            "by_actuator_pair_kept_dropped": dict(Counter(
                f"{k.actuator}+{d.actuator}" for k, d in part.duplicates)),
            "dropped": [f"{d.bar}:{_beat_out(d.beat)} {pitch_name(d.midi)}"
                        for _, d in part.duplicates]}


# ---------------------------------------------------------------- 2. register

def _bar_pitches(part: Part) -> dict[int, list[int]]:
    out: dict[int, list[int]] = {b: [] for b in range(part.bar_lo, part.bar_hi + 1)}
    for onset in part.onsets:
        out[onset.bar].extend(onset.pitches)
    return out


def _windows(part: Part, per_bar: dict[int, list[int]]) -> list[dict[str, object]]:
    out: list[dict[str, object]] = []
    for a in range(part.bar_lo, part.bar_hi + 1, _WINDOW_BARS):
        b = min(a + _WINDOW_BARS - 1, part.bar_hi)
        ps = [p for bar in range(a, b + 1) for p in per_bar[bar]]
        out.append(_FlowMap({"bars": [a, b], "frac": _bar_frac(part, a), "lo": min(ps, default=None),
                    "hi": max(ps, default=None), "median": _median(ps)}))
    return out


def _extreme(part: Part, per_bar: dict[int, list[int]], *, top: bool) -> dict[str, object]:
    pick: Callable[[list[int]], int] = max if top else min
    value = pick(_pitches(part))
    first = next(o for o in part.onsets if value in o.pitches)
    near = [b for b, ps in per_bar.items()
            if ps and abs(pick(ps) - value) <= _EXTREME_BAND]
    band = _runs(near)
    longest = max(band, key=lambda r: (r[1] - r[0], -r[0]))
    return {"pitch": pitch_name(value), "midi": value, "first": _where(part, first),
            "notes_at_extreme": sum(o.pitches.count(value) for o in part.onsets),
            "bars_at_extreme": _runs([o.bar for o in part.onsets if value in o.pitches]),
            "band_semitones": _EXTREME_BAND, "band_bar_runs": band,
            "longest_band_run": {"bars": longest, "length": longest[1] - longest[0] + 1,
                                 "frac_start": _bar_frac(part, longest[0]),
                                 "frac_end": _bar_frac(part, longest[1] + 1)}}


def _unit_span(part: Part, unit: Fraction) -> dict[str, object]:
    groups: dict[int, list[int]] = defaultdict(list)
    firsts: dict[int, Onset] = {}
    for onset in part.onsets:
        index = _unit_index(part, onset.offset, unit)
        groups[index].extend(onset.pitches)
        firsts.setdefault(index, onset)
    spans = {i: max(ps) - min(ps) for i, ps in groups.items()}
    widest = min(spans, key=lambda i: (-spans[i], i))
    values = list(spans.values())
    return {"units_with_notes": len(values), "median": _median(values), "p90": _p90(values),
            "max": spans[widest], "max_at": _where(part, firsts[widest]),
            "share_ge_octave": _share(sum(1 for v in values if v >= _OCTAVE), len(values))}


def _arc(part: Part, per_bar: dict[int, list[int]],
         windows: list[dict[str, object]]) -> dict[str, object]:
    bars = list(range(part.bar_lo, part.bar_hi + 1))
    chunks: list[dict[str, object]] = []
    for i in range(_ARC_CHUNKS):
        a, b = bars[i * len(bars) // _ARC_CHUNKS], bars[(i + 1) * len(bars) // _ARC_CHUNKS - 1]  # lawcheck: L028 near-equal bar chunks by bar index
        ps = [p for bar in range(a, b + 1) for p in per_bar[bar]]
        highs = [max(per_bar[x]) for x in range(a, b + 1) if per_bar[x]]
        lows = [min(per_bar[x]) for x in range(a, b + 1) if per_bar[x]]
        chunks.append({"bars": [a, b], "median": _median(ps), "lo": min(ps), "hi": max(ps),
                       "mean_bar_hi": round(statistics.fmean(highs), 1),
                       "mean_bar_lo": round(statistics.fmean(lows), 1)})
    sounding = [b for b in bars if per_bar[b]]
    medians = [float(statistics.median(per_bar[b])) for b in sounding]
    fit = statistics.linear_regression([float(b) for b in sounding], medians)
    full = [w for w in windows if w["median"] is not None]
    return {"quarters": chunks,
            "bar_median_trend": {
                "pearson_r": round(statistics.correlation([float(b) for b in sounding], medians),
                                   _ROUND),
                "semitones_per_10_bars": round(fit.slope * _TREND_BARS, 2)},
            "highest_median_window": max(full, key=lambda w: (w["median"], -w["bars"][0])),
            "lowest_median_window": min(full, key=lambda w: (w["median"], w["bars"][0]))}


def _register(part: Part) -> dict[str, object]:
    per_bar = _bar_pitches(part)
    pitches = _pitches(part)
    windows = _windows(part, per_bar)
    return {
        "compass": {"lo": pitch_name(min(pitches)), "lo_midi": min(pitches),
                    "hi": pitch_name(max(pitches)), "hi_midi": max(pitches),
                    "span_semitones": max(pitches) - min(pitches)},
        "median_midi": _median(pitches),
        "per_bar": {"first_bar": part.bar_lo,
                    "lo": [min(per_bar[b], default=None) for b in per_bar],
                    "hi": [max(per_bar[b], default=None) for b in per_bar],
                    "median": [_median(per_bar[b]) for b in per_bar]},
        "windows_4_bar": windows,
        "apex": _extreme(part, per_bar, top=True),
        "nadir": _extreme(part, per_bar, top=False),
        "span_per_unit": {"beat": _unit_span(part, part.beat),
                          part.group_name: _unit_span(part, part.group)},
        "arc": _arc(part, per_bar, windows)}


# ---------------------------------------------------------------- 3. open strings, pedals

def _open_strings(part: Part, strings: tuple[int, ...]) -> dict[str, object]:
    """Exact open-string pitches, in total and bar by bar: the per-bar counts show a pedal the
    detectors miss because it recurs irregularly."""
    pitches = _pitches(part)
    per_bar = _bar_pitches(part)
    on = sum(1 for p in pitches if p in strings)
    return {"strings": [pitch_name(s) for s in strings], "notes": len(pitches),
            "on_open_string_pitch": on, "share": _share(on, len(pitches)),
            "per_string": {pitch_name(s): {
                "exact": pitches.count(s), "share": _share(pitches.count(s), len(pitches)),
                "same_pitch_class_other_octave": sum(
                    1 for p in pitches if p != s and (p - s) % _OCTAVE == 0)}  # lawcheck: L028 pitch-class wrap
                for s in strings},
            "per_bar_counts": {"first_bar": part.bar_lo, **{
                pitch_name(s): [per_bar[b].count(s) for b in per_bar] for s in strings}}}


def _outside_share(notes: list[tuple[int, tuple[int, str]]], shift: int) -> float | None:
    """Share of (pitch, key) notes outside their key's collection moved up `shift` semitones
    (minor collection: natural minor + raised 6th and 7th)."""
    if len(notes) < _MIN_TEST_NOTES:
        return None
    outside = sum(1 for p, (tonic, mode) in notes
                  if (p - tonic - shift) % _OCTAVE not in _COLLECTION[mode])  # lawcheck: L028 pitch-class wrap
    return _share(outside, len(notes))


def _encoding_test(notes: list[tuple[int, tuple[int, str]]]) -> dict[str, object]:
    sounding, written = _outside_share(notes, 0), _outside_share(notes, _TONE)
    fits = None if sounding is None or written is None else (
        "sounding" if sounding < written else "a_tone_high")
    return {"notes": len(notes), "outside_collection": sounding,
            "outside_collection_a_tone_above": written, "fits": fits}


def _top_string_test(part: Part, ctx: Context) -> dict[str, object]:
    top = max(ctx.strings)
    pairs = [(p, o.bar) for o in part.onsets for p in o.pitches]
    local = {b: _local_key(ctx.key_areas, b) for b in {bar for _, bar in pairs}}
    homed = [(p, b, ctx.home) for p, b in pairs]
    localised = [(p, b, _parse_key(local[b])) for p, b in pairs if local[b]]
    pcs = Counter(_PC_NAMES[p % _OCTAVE] for p, _ in pairs if p >= top)  # lawcheck: L028 pitch-class wrap
    return {"top_open_string": pitch_name(top),
            "pitch_classes_at_or_above": {name: pcs[name] for name in _PC_NAMES},
            "home_key": {
                "at_or_above_top_string": _encoding_test([(p, k) for p, _, k in homed if p >= top]),
                "control_below": _encoding_test([(p, k) for p, _, k in homed if p < top])},
            "local_key_area": {
                "at_or_above_top_string": _encoding_test(
                    [(p, k) for p, _, k in localised if p >= top]),
                "control_below": _encoding_test([(p, k) for p, _, k in localised if p < top])}}


def _pedal_candidates(onsets: tuple[Onset, ...], ornaments: set[int]) -> list[PedalRun]:
    """An onset inside an ornament run (a sequencer-realised trill) offers no pedal pitch."""
    sets = [set() if i in ornaments else set(o.pitches) for i, o in enumerate(onsets)]
    found: list[PedalRun] = []
    for period in _PEDAL_PERIODS:
        for i, pitches in enumerate(sets):
            for midi in sorted(p for p in pitches if not (i >= period and p in sets[i - period])):
                hits = 1
                while i + hits * period < len(sets) and midi in sets[i + hits * period]:
                    hits += 1
                if hits >= _PEDAL_MIN_HITS:
                    found.append(PedalRun(midi=midi, period=period, first=i, hits=hits))
    return found


def _subsumed(run: PedalRun, by: PedalRun) -> bool:
    return (run.midi == by.midi and run.period % by.period == 0  # lawcheck: L028 onset-index lattice containment, one unit
            and (run.first - by.first) % by.period == 0  # lawcheck: L028 onset-index lattice containment, one unit
            and by.first <= run.first and run.last <= by.last)


def _pedal_runs(onsets: tuple[Onset, ...], ornaments: set[int]) -> list[PedalRun]:
    kept: list[PedalRun] = []
    for run in sorted(_pedal_candidates(onsets, ornaments),
                      key=lambda r: (r.period, r.first, r.midi)):
        if not any(_subsumed(run, k) for k in kept):
            kept.append(run)
    return sorted(kept, key=lambda r: (r.first, r.period, r.midi))


def _regions(runs: list[PedalRun]) -> list[tuple[PedalRun, ...]]:
    """Runs of ONE pitch that overlap, or sit within one period of each other, are one region
    (a D3 alternation running into a D3 every-8th-onset pedal is one D pedal)."""
    regions: list[list[PedalRun]] = []
    for run in sorted(runs, key=lambda r: (r.midi, r.first)):
        last = regions[-1] if regions else []
        reach = max((r.last for r in last), default=-1) + max([run.period] + [r.period for r in last])
        if last and last[0].midi == run.midi and run.first <= reach:
            last.append(run)
            continue
        regions.append([run])
    return sorted((tuple(g) for g in regions), key=lambda g: (min(r.first for r in g), g[0].midi))


def _region_bounds(region: tuple[PedalRun, ...]) -> tuple[int, int]:
    return min(r.first for r in region), max(r.last for r in region)


def _region_out(part: Part, region: tuple[PedalRun, ...], ctx: Context) -> _FlowMap:
    lo, hi = _region_bounds(region)
    midi = region[0].midi
    first, last = part.onsets[lo], part.onsets[hi]
    span = part.onsets[lo:hi + 1]
    hits = len({r.first + m * r.period for r in region for m in range(r.hits)})
    span_bars = (last.offset - first.offset) / Fraction(part.num, part.den)
    beats = (_unit_index(part, last.offset, part.beat)
             - _unit_index(part, first.offset, part.beat) + 1)
    local = _local_key(ctx.key_areas, first.bar)
    others = [p for o in span for p in o.pitches if p != midi]
    position = ("lowest" if all(p > midi for p in others)
                else "highest" if all(p < midi for p in others) else "inner")
    return _FlowMap({
        "pitch": pitch_name(midi), "midi": midi, "open_string": midi in ctx.strings,
        "kind": "pedal" if span_bars >= _PEDAL_MIN_BARS else "figure_pivot",
        "position_in_span": position,
        "alternation": any(r.period == _ALTERNATION_PERIOD for r in region),
        "periods": sorted({r.period for r in region}), "hits": hits,
        "start": _where(part, first), "end": _where(part, last),
        "span_bars": round(float(span_bars), 2),
        "home_degree": _degree(midi, ctx.home[0]), "local_key": local,
        "local_degree": _degree(midi, _parse_key(local)[0]) if local else None,
        "span_share_sounding_pitch": _share(sum(1 for o in span if midi in o.pitches), len(span)),
        "hits_per_beat": round(hits / beats, 2)})


def _brief(region: _FlowMap) -> _FlowMap:
    return _FlowMap({"pitch": region["pitch"], "open_string": region["open_string"],
                     "bars": [region["start"]["bar"], region["end"]["bar"]],
                     "frac": [region["start"]["frac"], region["end"]["frac"]]})


def _bass_pedals(part: Part, ctx: Context, held: dict[int, int]) -> list[_FlowMap]:
    """Runs of >= 4 consecutive bars whose FIRST onset has the same lowest pitch: a pedal kept
    on the downbeat, which the onset-periodic detector misses when the figure's note count per
    bar changes or the pedal is held rather than re-struck."""
    firsts: dict[int, Onset] = {}
    for onset in part.onsets:
        firsts.setdefault(onset.bar, onset)
    runs: list[list[int]] = []
    for bar in sorted(firsts):
        low = firsts[bar].pitches[0]
        if runs and bar == runs[-1][-1] + 1 and firsts[runs[-1][0]].pitches[0] == low:
            runs[-1].append(bar)
            continue
        runs.append([bar])
    out: list[_FlowMap] = []
    for bars in (r for r in runs if len(r) >= _BASS_PEDAL_MIN_BARS):
        midi = firsts[bars[0]].pitches[0]
        local = _local_key(ctx.key_areas, bars[0])
        out.append(_FlowMap({
            "pitch": pitch_name(midi), "midi": midi, "open_string": midi in ctx.strings,
            "bars": [bars[0], bars[-1]], "n_bars": len(bars),
            "frac_span": [_bar_frac(part, bars[0]), _bar_frac(part, bars[-1] + 1)],
            "held_downbeats": sum(1 for b in bars if firsts[b].notes[0].note_id in held),
            "home_degree": _degree(midi, ctx.home[0]), "local_key": local,
            "local_degree": _degree(midi, _parse_key(local)[0]) if local else None}))
    return out


def _long_pedal_rows(pedals: list[_FlowMap], bass: list[_FlowMap]) -> list[dict[str, object]]:
    """The two pedal tables' rows of >= `_BASS_PEDAL_MIN_BARS` bars (first to last bar, inclusive),
    a row of one pitch in both tables whose bars overlap merged into one."""
    rows = [{"midi": r["midi"], "pitch": r["pitch"], "open_string": r["open_string"],
             "bars": [r["start"]["bar"], r["end"]["bar"]], "detectors": {"periodic"},
             "positions": {str(r["position_in_span"])}, "home_degree": r["home_degree"]}
            for r in pedals]
    rows += [{"midi": r["midi"], "pitch": r["pitch"], "open_string": r["open_string"],
              "bars": list(r["bars"]), "detectors": {"downbeat_bass"}, "positions": {"downbeat_lowest"},
              "home_degree": r["home_degree"]} for r in bass]
    long = [r for r in rows if r["bars"][1] - r["bars"][0] + 1 >= _BASS_PEDAL_MIN_BARS]
    merged: list[dict[str, object]] = []
    for row in sorted(long, key=lambda r: (r["midi"], r["bars"][0], r["bars"][1])):
        last = merged[-1] if merged else None
        if last is not None and last["midi"] == row["midi"] and row["bars"][0] <= last["bars"][1]:
            last["bars"][1] = max(last["bars"][1], row["bars"][1])
            last["detectors"] |= row["detectors"]
            last["positions"] |= row["positions"]
            continue
        merged.append(row)
    return sorted(merged, key=lambda r: (r["bars"][0], r["midi"]))


def _long_pedals(pedals: list[_FlowMap], bass: list[_FlowMap]) -> dict[str, object]:
    """Pedals of >= 4 bars from the part's own tables, on and off an open string (docstring)."""
    rows = _long_pedal_rows(pedals, bass)
    low = [r for r in rows if r["positions"] & {"downbeat_lowest", "lowest"}]
    return {"min_bars": _BASS_PEDAL_MIN_BARS, "count": len(rows),
            "on_open_string": sum(1 for r in rows if r["open_string"]),
            "off_open_string": sum(1 for r in rows if not r["open_string"]),
            "bass_count": len(low),
            "bass_on_open_string": sum(1 for r in low if r["open_string"]),
            "bass_off_open_string": sum(1 for r in low if not r["open_string"]),
            "items": [_FlowMap({"pitch": r["pitch"], "open_string": r["open_string"], "bars": r["bars"],
                                "n_bars": r["bars"][1] - r["bars"][0] + 1,
                                "detectors": sorted(r["detectors"]), "positions": sorted(r["positions"]),
                                "home_degree": r["home_degree"]}) for r in rows]}


def _pedals(part: Part, runs: list[PedalRun], ctx: Context, apex_index: int,
            held: dict[int, int]) -> dict[str, object]:
    regions = _regions(runs)
    out = [_region_out(part, g, ctx) for g in regions]
    pedals = [r for r in out if r["kind"] == "pedal"]
    bass = _bass_pedals(part, ctx, held)
    apex_bar = part.onsets[apex_index].bar
    covered = ({b for r in pedals for b in range(r["start"]["bar"], r["end"]["bar"] + 1)}
               | {b for r in bass for b in range(r["bars"][0], r["bars"][1] + 1)})
    return {
        "summary": {
            "regions": len(out), "pedals": len(pedals),
            "pedals_on_open_string": sum(1 for r in pedals if r["open_string"]),
            "figure_pivots": len(out) - len(pedals),
            "figure_pivots_on_open_string": sum(
                1 for r in out if r["kind"] == "figure_pivot" and r["open_string"]),
            "downbeat_bass_pedals": len(bass),
            "downbeat_bass_pedals_on_open_string": sum(1 for r in bass if r["open_string"]),
            "bars_under_either_pedal": len(covered),
            "bars_under_either_pedal_share": _share(len(covered), part.bar_hi - part.bar_lo + 1),
            "pedals_home_degree_5": [_brief(r) for r in pedals if r["home_degree"] == "5"],
            "pedals_home_degree_1": [_brief(r) for r in pedals if r["home_degree"] == "1"],
            "bass_pedals_home_degree_5": [_FlowMap({"pitch": r["pitch"], "bars": r["bars"],
                                                    "frac_span": r["frac_span"]})
                                          for r in bass if r["home_degree"] == "5"],
            "bass_pedals_home_degree_1": [_FlowMap({"pitch": r["pitch"], "bars": r["bars"],
                                                    "frac_span": r["frac_span"]})
                                          for r in bass if r["home_degree"] == "1"],
            "apex_first_onset_inside": [
                _FlowMap({"pitch": o["pitch"], "kind": o["kind"], "home_degree": o["home_degree"]})
                for g, o in zip(regions, out)
                if _region_bounds(g)[0] <= apex_index <= _region_bounds(g)[1]]
            + [_FlowMap({"pitch": r["pitch"], "kind": "downbeat_bass_pedal",
                         "home_degree": r["home_degree"]})
               for r in bass if r["bars"][0] <= apex_bar <= r["bars"][1]],
            "pedals_4_plus_bars": _long_pedals(pedals, bass)},
        "regions": out,
        "downbeat_bass_pedals": bass}


# ---------------------------------------------------------------- 4. intervals

def _trill_link(onsets: tuple[Onset, ...], j: int) -> bool:
    a, b, c = onsets[j], onsets[j + 1], onsets[j + 2]
    if any(len(o.notes) != 1 for o in (a, b, c)):
        return False
    if b.offset - a.offset > _TRILL_MAX_IOI or c.offset - b.offset > _TRILL_MAX_IOI:
        return False
    step = abs(a.pitches[0] - b.pitches[0])
    return a.pitches[0] == c.pitches[0] and 0 < step <= _TRILL_MAX_STEP


def _trill_runs(onsets: tuple[Onset, ...]) -> list[tuple[int, int]]:
    links = [_trill_link(onsets, j) for j in range(len(onsets) - 2)]
    runs: list[tuple[int, int]] = []
    j = 0
    while j < len(links):
        if not links[j]:
            j += 1
            continue
        k = j
        while k + 1 < len(links) and links[k + 1]:
            k += 1
        if k - j + 3 >= _TRILL_MIN_NOTES:
            runs.append((j, k + 2))
        j = k + 1
    return runs


def _abs_summary(values: list[int]) -> dict[str, object]:
    return {"n": len(values),
            "mean_abs": round(statistics.fmean(values), 2) if values else None,
            "median_abs": _median(values),
            "share_ge_5": _share(sum(1 for v in values if v >= 5), len(values)),
            "share_ge_7": _share(sum(1 for v in values if v >= 7), len(values))}


def _interval_table(part: Part, pairs: list[tuple[int, int]]) -> dict[str, object]:
    sizes = [part.onsets[j].pitches[0] - part.onsets[i].pitches[0] for i, j in pairs]
    mags = [abs(s) for s in sizes]
    moves = [s for s in sizes if s]
    bands = {"repeat_0": (0, 0), "step_1_2": (1, 2), "third_3_4": (3, 4), "fourth_5": (5, 5),
             "tritone_6": (6, 6), "fifth_or_more_ge_7": (7, 999), "octave_or_more_ge_12": (12, 999)}
    return {"n": len(sizes),
            "abs_histogram": {**{str(v): mags.count(v) for v in range(_OCTAVE + 1)},
                              "over_12": sum(1 for m in mags if m > _OCTAVE)},
            "share": {k: _share(sum(1 for m in mags if lo <= m <= hi), len(mags))
                      for k, (lo, hi) in bands.items()},
            "ascending_share_of_moves": _share(sum(1 for s in moves if s > 0), len(moves)),
            "mean_abs": round(statistics.fmean(mags), 2)}


def _boundary(part: Part, pairs: list[tuple[int, int]], unit: Fraction) -> dict[str, object]:
    across: list[int] = []
    within: list[int] = []
    for i, j in pairs:
        a, b = part.onsets[i], part.onsets[j]
        size = abs(b.pitches[0] - a.pitches[0])
        crossing = _unit_index(part, a.offset, unit) != _unit_index(part, b.offset, unit)
        (across if crossing else within).append(size)
    return {"across_boundary": _abs_summary(across), "within_unit": _abs_summary(within)}


def _intervals(part: Part) -> dict[str, object]:
    ons = part.onsets
    pairs = [(i, i + 1) for i in range(len(ons) - 1)
             if len(ons[i].notes) == 1 and len(ons[i + 1].notes) == 1]
    trills = _trill_runs(ons)
    plain = [(i, j) for i, j in pairs if not any(a <= i and j <= b for a, b in trills)]
    leaps = sorted(plain, key=lambda p: (-abs(ons[p[1]].pitches[0] - ons[p[0]].pitches[0]), p))
    return {
        "chain_breaks_at_multistops": sum(1 for o in ons if len(o.notes) > 1),
        "all": _interval_table(part, pairs),
        "ornament_runs": [_FlowMap({"start": _where(part, ons[a]), "notes": b - a + 1,
                           "pitches": sorted({pitch_name(o.pitches[0]) for o in ons[a:b + 1]})})
                          for a, b in trills],
        "without_ornament_runs": _interval_table(part, plain),
        "largest_leaps": [_FlowMap({"semitones": ons[j].pitches[0] - ons[i].pitches[0],
                           "from": pitch_name(ons[i].pitches[0]),
                           "to": pitch_name(ons[j].pitches[0]), "at": _where(part, ons[j])})
                          for i, j in leaps[:_TOP_LEAPS]],
        "unit_boundaries": {"beat": _boundary(part, plain, part.beat),
                            part.group_name: _boundary(part, plain, part.group)}}


# ---------------------------------------------------------------- 5. multi-stops, held notes

def _held(part: Part, ppq: int) -> dict[int, int]:
    """note id -> how many later onsets it still sounds over (release past onset + 1/32)."""
    tolerance = int(_HOLD_TOLERANCE * _QUARTERS_PER_WHOLE * ppq)
    ticks = [o.tick for o in part.onsets]
    out: dict[int, int] = {}
    for index, onset in enumerate(part.onsets):
        for note in onset.notes:
            over = bisect.bisect_left(ticks, note.release_tick - tolerance) - index - 1
            if over > 0:
                out[note.note_id] = over
    return out


def _gate(note: Note, ppq: int) -> float:
    return round((note.release_tick - note.onset_tick) / ppq, 2)


def _roles(part: Part, ctx: Context, index: int, runs: list[PedalRun],
           apex: int) -> list[str]:
    onset = part.onsets[index]
    checks = (
        ("final_bar", onset.bar == part.bar_hi),
        ("part_first_bar", onset.bar == part.bar_lo),
        ("downbeat", onset.beat == 1),
        ("corpus_section_start_bar", onset.bar in ctx.section_starts),
        ("corpus_cadence_bar", onset.bar in ctx.cadence_bars),
        ("pedal_pitch", any(r.first <= index <= r.last and r.midi in onset.pitches for r in runs)),
        ("apex_band", onset.pitches[-1] >= apex - _EXTREME_BAND),
        ("open_string_lowest", onset.pitches[0] in ctx.strings))
    return [name for name, hit in checks if hit]


def _multistops(part: Part, ctx: Context, held: dict[int, int], runs: list[PedalRun],
                apex: int) -> dict[str, object]:
    items = [_FlowMap({"at": _where(part, o), "pitches": [pitch_name(p) for p in o.pitches],
              "midis": list(o.pitches),
              "intervals_from_lowest": [p - o.pitches[0] for p in o.pitches[1:]],
              "actuators": [n.actuator for n in o.notes],
              "roles": _roles(part, ctx, i, runs, apex),
              "held_over_onsets": {pitch_name(n.midi): held[n.note_id]
                                   for n in o.notes if n.note_id in held}})
             for i, o in enumerate(part.onsets) if len(o.notes) > 1]
    return {"count": len(items), "share_of_onsets": _share(len(items), len(part.onsets)),
            "by_size": dict(sorted(Counter(len(it["pitches"]) for it in items).items())),
            "with_a_held_note": sum(1 for it in items if it["held_over_onsets"]),
            "items": items}


def _held_out(part: Part, held: dict[int, int], ppq: int) -> dict[str, object]:
    notes = [(o, n) for o in part.onsets for n in o.notes if n.note_id in held]
    return {"count": len(notes), "hold_tolerance_whole_notes": str(_HOLD_TOLERANCE),
            "items": [f"{o.bar}:{_beat_out(o.beat)} {pitch_name(n.midi)} gate {_gate(n, ppq)}q "
                      f"over {held[n.note_id]} onsets" for o, n in notes]}


@dataclass(frozen=True)
class GateRead:
    """One note of the merged line against its inter-onset interval (docstring: gates)."""
    ioi: Fraction            # whole notes to the next merged onset: the duration class
    ratio: float             # gate / IOI, both in ticks
    shortfall: Fraction      # IOI - gate, whole notes (negative: sounds past the next onset)
    silence: bool            # the next onset follows a silence >= `_SILENCE_MIN`
    label: str


def _latest_release(part: Part) -> list[int]:
    """Per merged onset: the latest release tick of every note read (duplicates included) so far."""
    by_tick: dict[int, int] = defaultdict(int)
    for note in part.notes:
        by_tick[note.onset_tick] = max(by_tick[note.onset_tick], note.release_tick)
    out: list[int] = []
    for onset in part.onsets:
        out.append(max(out[-1] if out else 0, by_tick[onset.tick]))
    return out


def _gate_reads(part: Part, ppq: int) -> list[GateRead]:
    whole = _QUARTERS_PER_WHOLE * ppq
    floor = int(_SILENCE_MIN * whole)
    latest = _latest_release(part)
    out: list[GateRead] = []
    for index, (onset, following) in enumerate(zip(part.onsets, part.onsets[1:])):
        ioi = following.tick - onset.tick
        silence = following.tick - latest[index] >= floor
        for note in onset.notes:
            gate = note.release_tick - note.onset_tick
            out.append(GateRead(
                ioi=Fraction(ioi, whole), ratio=gate / ioi, shortfall=Fraction(ioi - gate, whole),
                silence=silence,
                label=f"{onset.bar}:{_beat_out(onset.beat)} {pitch_name(note.midi)} ioi {Fraction(ioi, whole)} "
                      f"gate {_gate(note, ppq)}q ratio {round(gate / ioi, _ROUND)}"))
    return out


def _gate_class(reads: list[GateRead], ioi: Fraction) -> _FlowMap:
    """One duration class: counts, and the gate against the written value where no silence follows."""
    mine = [r for r in reads if r.ioi == ioi]
    clear = [r for r in mine if not r.silence]
    ratios = [r.ratio for r in clear]
    shortfalls = Counter(r.shortfall for r in clear)
    modal = min(shortfalls, key=lambda s: (-shortfalls[s], abs(s), s)) if shortfalls else None
    return _FlowMap({
        "ioi_whole_notes": str(ioi), "notes": len(mine), "followed_by_silence": len(mine) - len(clear),
        "without_silence": len(clear),
        "ratio_min": round(min(ratios), _ROUND) if ratios else None,
        "ratio_p10": round(_nearest_rank(ratios, _P10), _ROUND) if ratios else None,
        "ratio_median": round(statistics.median(ratios), _ROUND) if ratios else None,
        "ratio_p90": round(_nearest_rank(ratios, _P90), _ROUND) if ratios else None,
        "ratio_max": round(max(ratios), _ROUND) if ratios else None,
        "modal_shortfall_whole_notes": None if modal is None else str(modal),
        "modal_shortfall_notes": shortfalls[modal] if modal is not None else 0,
        "gate_reaches_next_onset": shortfalls[Fraction(0)],
        "held_past_next_onset": sum(1 for r in clear if -r.shortfall > _HOLD_TOLERANCE)})


def _gates(part: Part, ppq: int) -> dict[str, object]:
    reads = _gate_reads(part, ppq)
    clear = [r.ratio for r in reads if not r.silence]
    return {"interior_notes": len(reads), "followed_by_silence": sum(1 for r in reads if r.silence),
            "silence_min_whole_notes": str(_SILENCE_MIN),
            "ratio_median_without_silence": round(statistics.median(clear), _ROUND) if clear else None,
            "by_duration_class": [_gate_class(reads, ioi) for ioi in sorted({r.ioi for r in reads})],
            "silence_followed_notes": [r.label for r in reads if r.silence],
            "short_without_silence": [r.label for r in reads
                                      if not r.silence and r.ratio < _SHORT_GATE_RATIO]}


def _final_bars(part: Part, ppq: int) -> list[str]:
    lo = max(part.bar_lo, part.bar_hi - _FINAL_BARS + 1)
    return [f"{o.bar}:{_beat_out(o.beat)} "
            + "+".join(f"{pitch_name(n.midi)}({_gate(n, ppq)}q)" for n in o.notes)
            for o in part.onsets if o.bar >= lo]


# ---------------------------------------------------------------- 6. engine range

def _engine_range(part: Part, limits: tuple[int, int, int]) -> dict[str, object]:
    lo, hi, most = limits
    above = [(o.bar, p) for o in part.onsets for p in o.pitches if p > hi]
    below = [(o.bar, p) for o in part.onsets for p in o.pitches if p < lo]
    over = [o for o in part.onsets if len(o.notes) > most]
    doubles = [o.pitches[-1] - o.pitches[0] for o in part.onsets if len(o.notes) == 2]
    return {"engine_range": [lo, hi], "engine_max_simultaneous": most,
            "notes_above": len(above), "above_bar_runs": _runs([b for b, _ in above]),
            "above_pitches": sorted({pitch_name(p) for _, p in above}),
            "notes_below": len(below),
            "multistops_over_max": len(over), "over_max_bar_runs": _runs([o.bar for o in over]),
            "widest_double_stop_semitones": max(doubles, default=None)}


# ---------------------------------------------------------------- assembly

def _measure_part(part: Part, ctx: Context, limits: tuple[int, int, int]) -> dict[str, object]:
    ornaments = {i for a, b in _trill_runs(part.onsets) for i in range(a, b + 1)}
    runs = _pedal_runs(part.onsets, ornaments)
    register = _register(part)
    apex = int(register["apex"]["midi"])
    apex_index = next(i for i, o in enumerate(part.onsets) if apex in o.pitches)
    held = _held(part, ctx.ppq)
    return {
        "label": part.label, "bars": [part.bar_lo, part.bar_hi],
        "n_bars": part.bar_hi - part.bar_lo + 1, "metre": f"{part.num}/{part.den}",
        "units_whole_notes": {"beat": str(part.beat), part.group_name: str(part.group)},
        "notes_read": len(part.notes), "onsets": len(part.onsets),
        "notes_after_dropping_duplicates": sum(len(o.notes) for o in part.onsets),
        "actuators": _actuators(part), "duplicates": _duplicates(part),
        "register": register, "open_strings": _open_strings(part, ctx.strings),
        "top_string_pitch_test": _top_string_test(part, ctx),
        "pedals": _pedals(part, runs, ctx, apex_index, held), "intervals": _intervals(part),
        "multistops": _multistops(part, ctx, held, runs, apex),
        "held_notes": _held_out(part, held, ctx.ppq), "gates": _gates(part, ctx.ppq),
        "final_bars": _final_bars(part, ctx.ppq),
        "engine_range": "not applicable (violin comparator)" if ctx.comparator
        else _engine_range(part, limits)}


def _measure_movement(conn: sqlite3.Connection, number: str, limits: tuple[int, int, int],
                      comparator: bool) -> dict[str, object]:
    mid, title, key_text = _resolve(conn, number)
    grid = movement_grid(conn, mid)
    notes = _notes(conn, mid, grid)
    _assert_reader_agrees(conn, mid, notes)
    onsets, duplicates = _merge(notes)
    strings, instrument = _OPEN_STRINGS[number]
    home = _parse_key(key_text)
    ctx = Context(number=number, ppq=grid.ppq, home=home, strings=strings,
                  key_areas=_key_areas(conn, mid),
                  cadence_bars=_bars_of(conn, "SELECT bar FROM tCadence WHERE movement = ?", mid),
                  section_starts=_bars_of(conn, "SELECT bar_lo FROM tSection WHERE movement = ?",
                                          mid),
                  comparator=comparator)
    return {"catalog_number": number, "movement_id": mid, "title": title,
            "home_key": f"{_PC_NAMES[home[0]]} {home[1]}", "instrument": instrument,
            "ppq": grid.ppq, "metre_segments": len(grid.metre.segments),
            "parts": [_measure_part(p, ctx, limits)
                      for p in _parts(grid, notes, onsets, duplicates)]}


# ---------------------------------------------------------------- claims

def _claim_pedal(claim: dict[str, object], part: dict[str, object]) -> tuple[str, str]:
    lo, hi = claim["bars"]
    regions = [r for r in part["pedals"]["regions"] if r["midi"] == claim["midi"]]
    over = [r for r in regions if r["start"]["bar"] <= hi and r["end"]["bar"] >= lo]
    cover = [r for r in over if r["start"]["bar"] <= lo and r["end"]["bar"] >= hi]
    found = "; ".join(f"{r['pitch']} {r['kind']} periods {r['periods']} hits {r['hits']} "
                      f"{r['start']['bar']}:{r['start']['beat']}-{r['end']['bar']}:{r['end']['beat']}"
                      for r in over) or "no region of that pitch overlaps"
    verdict = "confirmed" if cover else ("partly" if over else "refuted")
    return verdict, found


def _claim_extreme(claim: dict[str, object], extreme: dict[str, object],
                   bars_ok: bool) -> tuple[str, str]:
    same = extreme["midi"] == claim["midi"]
    verdict = "confirmed" if same and bars_ok else ("partly" if same else "refuted")
    return (verdict,
            f"{extreme['pitch']} first at bar {extreme['first']['bar']} "
            f"(frac {extreme['first']['frac']}); bars at it {extreme['bars_at_extreme']}; "
            f"bars within {extreme['band_semitones']} semitones {extreme['band_bar_runs']}")


def _claim_nadir(claim: dict[str, object], part: dict[str, object]) -> tuple[str, str]:
    nadir = part["register"]["nadir"]
    return _claim_extreme(claim, nadir, nadir["first"]["bar"] == claim["bar"])


def _claim_apex(claim: dict[str, object], part: dict[str, object]) -> tuple[str, str]:
    apex = part["register"]["apex"]
    lo, hi = claim["bars"]
    inside = all(lo <= a and b <= hi for a, b in apex["bars_at_extreme"])
    return _claim_extreme(claim, apex, inside and apex["first"]["bar"] == lo)


def _claim_chord(claim: dict[str, object], part: dict[str, object]) -> tuple[str, str]:
    at = [m for m in part["multistops"]["items"] if m["at"]["bar"] == claim["bar"]]
    hit = any(m["midis"] == claim["midis"] for m in at)
    return ("confirmed" if hit else "refuted",
            "; ".join(f"{m['at']['bar']}:{m['at']['beat']} {'+'.join(m['pitches'])}" for m in at)
            or "no multi-stop in that bar")


def _claim_compass_hi(claim: dict[str, object], part: dict[str, object]) -> tuple[str, str]:
    compass = part["register"]["compass"]
    engine = part["engine_range"]
    ok = compass["hi_midi"] == claim["midi"] and compass["hi_midi"] > engine["engine_range"][1]
    return ("confirmed" if ok else "refuted",
            f"compass hi {compass['hi']} (MIDI {compass['hi_midi']}), {engine['notes_above']} notes "
            f"above {engine['engine_range'][1]} in bars {engine['above_bar_runs']}")


_CLAIM_TESTS: dict[str, Callable[[dict[str, object], dict[str, object]], tuple[str, str]]] = {
    "pedal": _claim_pedal, "nadir": _claim_nadir, "apex": _claim_apex, "chord": _claim_chord,
    "compass_hi": _claim_compass_hi}


def _claims(movements: list[dict[str, object]]) -> list[dict[str, object]]:
    by_number = {m["catalog_number"]: m for m in movements}
    out: list[dict[str, object]] = []
    for claim in _CLAIMS:
        parts = by_number[claim["work"]]["parts"]
        assert len(parts) == 1, f"claim {claim['claim']!r} names a multi-segment movement"
        verdict, evidence = _CLAIM_TESTS[str(claim["test"])](claim, parts[0])
        out.append({"claim": claim["claim"], "verdict": verdict, "evidence": evidence})
    return out


# ---------------------------------------------------------------- output

_HEADER: str = (
    "# M5 THE INSTRUMENT -- register, open strings, multi-stops and the second MIDI track of the\n"
    "# six cello-suite preludes (BWV 1007-1012 movement 1) + BWV 1006/1 violin comparator.\n"
    "# Regenerate: .venv\\Scripts\\python.exe tools\\mine_cello_prelude_register.py "
    "--db D:\\projects\\serenda\\corpus\\canonical.db\n"
    "# Method and every definition: that tool's docstring. Units: MIDI numbers, 1-based bars,\n"
    "# corpus denominator-unit beats, frac = start of bar/onset over the part's length (bar 1 = 0).\n"
    "# A part is one METRE SEGMENT: BWV 1011 has two (bars 1-26 4/4 introduction, 27-223 3/8 fugue).\n"
    "# Register/open-string/interval/multi-stop numbers read the MERGED line (both actuators, same-\n"
    "# onset same-pitch duplicates dropped). Negative results are data: an empty list means measured\n"
    "# and absent. Pedal detection is strict onset-periodic (see the docstring): it misses a pedal\n"
    "# recurring irregularly and a sustained (held) pedal -- held notes are listed separately.\n"
    "# tKeyArea local keys are the corpus's detected areas (low confidence): a cross-check only.\n")


def _gate_header(movements: list[dict[str, object]]) -> str:
    """The measured gate / written-value ratios, one comment line per part: the median ratio by
    duration class where no silence follows (n notes), and the silence-followed count."""
    lines = ["# GATES follow the written value (measured; `gates` per part, method in the docstring):\n",
             "# median gate / IOI where no silence follows, by duration class in whole notes (n notes).\n"]
    for m in movements:
        for p in m["parts"]:
            g = p["gates"]
            classes = ", ".join(f"{c['ioi_whole_notes']} {c['ratio_median']} ({c['without_silence']})"
                                for c in g["by_duration_class"] if c["without_silence"])
            lines.append(f"#   {m['catalog_number']} {p['label']}: {classes}; "
                         f"{g['followed_by_silence']} of {g['interior_notes']} notes followed by silence\n")
    return "".join(lines)


class _NoAliasDumper(yaml.SafeDumper):
    """Writes a repeated sub-object in full: the artefact is read by people, not only parsers."""

    def ignore_aliases(self, data: object) -> bool:
        return True


def _represent_flow(dumper: yaml.SafeDumper, data: _FlowMap) -> yaml.Node:
    return dumper.represent_mapping("tag:yaml.org,2002:map", dict(data), flow_style=True)


_NoAliasDumper.add_representer(_FlowMap, _represent_flow)


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=_DEFAULT_OUT)
    args = ap.parse_args(argv)
    assert args.db.is_file(), (
        f"corpus DB not found: {args.db}. canonical.db is gitignored and lives in the main "
        f"checkout's corpus\\ only (CLAUDE.md); pass --db pointing at it.")
    conn = sqlite3.connect(f"file:{args.db.resolve().as_posix()}?mode=ro", uri=True)
    limits = _engine_limits(_ENGINE_INSTRUMENT)
    movements = [_measure_movement(conn, n, limits, False) for n in _PRELUDES]
    comparators = [_measure_movement(conn, n, limits, True) for n in _COMPARATORS]
    body = {
        "meta": {"corpus_stamp": to_json(stamp_of(conn, str(args.db))),
                 "slice": {"catalog": _CATALOG, "catalog_numbers": list(_PRELUDES),
                           "ordinal": _ORDINAL, "preferred": 1, "query": _SLICE_SQL},
                 "comparator": {"catalog": _CATALOG, "catalog_numbers": list(_COMPARATORS),
                                "ordinal": _ORDINAL},
                 "movement_ids": {m["catalog_number"]: m["movement_id"] for m in movements},
                 "comparator_ids": {m["catalog_number"]: m["movement_id"] for m in comparators},
                 "engine_instrument": {"file": "data/instruments/cello.yaml",
                                       "range": list(limits[:2]),
                                       "max_simultaneous": limits[2]},
                 "constants": {"pedal_periods_onsets": list(_PEDAL_PERIODS),
                               "pedal_min_hits": _PEDAL_MIN_HITS,
                               "extreme_band_semitones": _EXTREME_BAND,
                               "window_bars": _WINDOW_BARS,
                               "ornament_run": {"max_ioi_whole_notes": str(_TRILL_MAX_IOI),
                                                "max_step_semitones": _TRILL_MAX_STEP,
                                                "min_notes": _TRILL_MIN_NOTES},
                               "hold_tolerance_whole_notes": str(_HOLD_TOLERANCE)}},
        "claims": _claims(movements),
        "preludes": movements,
        "comparators": comparators}
    conn.close()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(_HEADER + _gate_header(movements + comparators)
                        + yaml.dump(body, Dumper=_NoAliasDumper, sort_keys=False,
                                    default_flow_style=None, width=_YAML_WIDTH), encoding="utf-8")
    for m in movements + comparators:
        for p in m["parts"]:
            reg, ped = p["register"], p["pedals"]["summary"]
            long = ped["pedals_4_plus_bars"]
            print(f"{m['catalog_number']} {p['label']:<20} {reg['compass']['lo']}-"
                  f"{reg['compass']['hi']} apex {reg['apex']['first']['bar']} nadir "
                  f"{reg['nadir']['first']['bar']} open {p['open_strings']['share']} pedals "
                  f"{ped['pedals']}/{ped['pedals_on_open_string']} 4+bar on/off "
                  f"{long['on_open_string']}/{long['off_open_string']} stops {p['multistops']['count']} "
                  f"dups {p['duplicates']['count']}")
    for c in body["claims"]:
        print(f"  {c['verdict']:<9} {c['claim']}: {c['evidence']}")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
