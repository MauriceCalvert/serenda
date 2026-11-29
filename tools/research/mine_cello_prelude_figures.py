# lawcheck: M008 measurement tool, one function per statistic
"""Measure the solo-cello preludes' FIGURES, SEQUENCES and RETURNS (cello-prelude measurement M4).

    .venv\\Scripts\\python.exe tools\\research\\mine_cello_prelude_figures.py --db D:\\projects\\serenda\\corpus\\canonical.db

Writes data/mined/cello_preludes/figures.yaml (`--out` overrides) and prints one summary row per section.

WHAT IT MEASURES, per prelude (BWV 1007-1012, movement 1, selected by catalogue) and per METRE SECTION
(a tMovementMetre change opens a section, so BWV 1011's 4/4 introduction and 3/8 fugue are measured
apart and the fugue is flagged family=false), with BWV 1006/1 (solo-violin Preludio) as a comparator:

  1. the figure UNIT -- the period of the surface, found per bar from the data;
  2. every unit tile: rhythm, signed-semitone intervals, contour, EXACT / SHAPE / CONTOUR ids, and the
     engine's own figure-shape class (`composition_model.device_schedule_shape.cell_shape`);
  3. distinct figures, run lengths, figure-family change points and what sits at them, how a kept
     figure is RE-FITTED from one tile to the next, and pedals as context;
  4. sequences on three tiers, compared with tSequenceCand;
  5. returns: identical-bar classes, 2+ bar passage returns, bar-1 recurrences (pitch and rhythm), echo
     pairs, each restatement CLASSED literal / octave / transposed / near / partial and counted per class;
  6. rhythm: currency per section / 4-bar window / bar, density per bar, 32nd-note runs, scale runs,
     step oscillations, stream breaks, silences.

METHOD.
  * SURFACE. The movement is ONE instrument: every actuator merged (`load_movement`, junk excluded). An
    EVENT is one onset: its pitches (multi-stops keep every note, unisons included) and its IOI to the
    next event; the last event's IOI runs to its bar end. A melodic interval is TOP note to top note.
  * UNIT. For every bar and every METRICAL lag (a beat multiple dividing the bar; the beat halved once or
    twice; 1, 2 or 4 bars; never under two currency notes), each event is matched with the event exactly
    one lag earlier OR later. EXACT: same IOI, chord structure and successor interval (so a transposed
    restatement is exact). SHAPE: same IOI, chord size and successor PROFILE (sign x repeat / step
    <= 2 st / leap). A bar's exact (shape) period is the SMALLEST lag reaching `_UNIT_SHARE`. The SECTION
    UNIT is the sub-bar-or-bar exact period held by the most bars (ties to the shorter) when it covers
    `_UNIT_MIN_COVERAGE` of the bars; otherwise there is none and the section tiles by the bar.
  * TILES. The section is tiled from its first bar line by its unit. A tile's figure = in-tile onsets,
    IOIs (clipped at the tile end), chord structures and INTERIOR intervals (the seam into the next tile
    excluded, as the engine's cell excludes it). EXACT id = all of that; SHAPE id = profile tokens in
    place of intervals; CONTOUR id = interval signs only (the keyboard cell miner's bucket). ENGINE
    CLASS: interior intervals mapped to generic diatonic sizes FROM SEMITONES (0->0, 1-2->1, 3-4->2,
    5-6->3, 7->4, 8-9->5, 10-11->6, +7 per octave) and fed to `cell_shape`; semitones, not a key floor,
    because these lines are chromatic and a floor reads C-C# as a repeat.
  * BAR CLASS AND CHANGE POINTS. A bar's class is `cell_shape` over the whole bar's top line. Change
    points are read on a coarse FAMILY (arpeggio and alternation = leaping, scale = stepwise, mixed,
    held): between consecutive runs of >= `_STABLE_BARS` bars of different family, the zone between
    them is searched for tCadence rows, silences, stream breaks, pedal starts/ends, sequence starts/ends,
    a register leap (bar mean top pitch moving >= `_REGISTER_LEAP` st) and a bar-currency change.
  * PEDALS (context). BASS: consecutive bars whose lowest pitch is one pitch at a bar position shared
    with the previous bar, over >= two different bar contents. DRONE: one pitch on >= `_DRONE_SHARE` of a
    bar's onsets. Either for >= `_PEDAL_MIN_BARS` bars; the non-pedal line is summarised.
  * REFIT. Consecutive tiles with one shape id and different exact ids: each slot's top-note move.
    TRANSPOSED = all slots move by one semitone amount; DIATONIC-TRANSPOSED = by one generic step;
    PARTIAL = some slots hold (a pedal or common-tone slot); FREE = none hold and the moves differ.
  * SEQUENCES. Legs of each metrical length up to `_SEQ_MAX_LEG_BARS` bars start on multiples of the leg
    (every bar for legs of a bar or more). INTERVAL tier: identical in-leg onsets and >= 
    `_SEQ_INTERVAL_SHARE` of interior intervals of equal generic size and sign, transposed by the first
    top note (CHROMATIC when every interval matches in semitones). SHAPE tier (only where the interval
    tier fails): the same share of PROFILE tokens, transposed by the leg's LOWEST pitch -- a figure
    re-fitted over a moving bass. A chain of >= `_SEQ_MIN_LEGS` legs at one generic transposition
    (never an octave) is a sequence; one inside a same-or-better-tier sequence's span is dropped. PEDAL
    tier: >= `_SEQ_MIN_LEGS` adjacent equal-length bass pedals moving by one generic step. tSequenceCand
    (3-interval units repeated at a constant semitone shift, per actuator) is compared bar for bar.
  * RETURNS. Bar similarity at shift d = share of the union of both bars' onsets carrying the same chord
    after shifting by d (d = 0, else the modal top-note difference). RETURN: a diagonal run of >=
    `_RETURN_MIN_BARS` bar pairs at one d with similarity >= `_RETURN_SHARE`, not overlapping itself.
    ECHO: bar i+1 restating bar i at d in 0, +-12, +-24 (>= `_RETURN_SHARE`; `_PARTIAL_SHARE` up to
    `_RETURN_SHARE` is a PARTIAL echo, listed apart). BAR-1 RHYTHM: bars with bar 1's onset grid,
    reported only when bar 1's grid differs from bar 2's.
  * RESTATEMENT CLASS of bar j restating bar i at shift d. EXACT = similarity 1.0 at d (the same onsets,
    every chord moved by d) AND the same durations (each onset's IOI clipped at its bar end, the tile
    rhythm's rule). LITERAL = exact at d = 0 (the same pitches, the same octave); OCTAVE = exact at a
    whole-octave d != 0; TRANSPOSED = exact at any other d (only a passage return or a bar-1 recurrence
    can take one: an echo shifts by octaves only); NEAR = similarity >= `_RETURN_SHARE` but not exact;
    PARTIAL = similarity >= `_PARTIAL_SHARE` below `_RETURN_SHARE`; NONE below that. A passage return
    takes NEAR when any of its bar pairs is not exact, else the class its one shift gives. IDENTICAL-BAR
    CLASSES are chained LITERAL pairs.
  * RHYTHM. Currency = modal IOI (ties to the shorter). SILENCE = the gap from the latest release so far
    (tNote.release_tick, a MIDI gate) to the next onset, >= a sixteenth. STREAM BREAK = an IOI >=
    `_BREAK_FACTOR` x the section currency. FAST RUN = consecutive IOIs <= a 32nd (trill / scale /
    figure; under `_TRILL_MIN_NOTES` notes an ornament). STEP OSCILLATION = >= `_OSCILLATION_MIN_NOTES`
    notes alternating two pitches a step apart at ANY IOI.

Exit code 0 always: a measurement, not a gate. Deterministic: no RNG, sorted iteration.
"""
from __future__ import annotations

import argparse
import sqlite3
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from analysis.io.canonical_grid import MovementGrid, movement_grid
from analysis.io.canonical_reader import load_movement
from analysis.io.corpus_provenance import stamp_of, to_json
from analysis.io.corpus_reader import open_ro, pitch_name
from common.domain import GestureCell
from composition_model.device_schedule_shape import cell_shape
from corpus.tools.canonical.quantise_rebar import MetreSegment, bar_and_beat

_REPO: Path = Path(__file__).resolve().parents[2]
_OUT: Path = _REPO / "data" / "mined" / "cello_preludes" / "figures.yaml"

# The slice: the six cello-suite preludes, plus the solo-violin Preludio as a comparator.
_CATALOG: str = "BWV"
_ORDINAL: int = 1
_CELLO_NUMBERS: tuple[str, ...] = ("1007", "1008", "1009", "1010", "1011", "1012")
_COMPARATOR_NUMBERS: tuple[str, ...] = ("1006",)
_SLICE_SQL: str = """
    SELECT m.ID FROM tMovement m
    JOIN tFile f ON f.ID = m.file
    JOIN tWork w ON w.ID = f.work
    WHERE m.preferred = 1 AND w.catalog = ? AND w.catalog_number = ? AND m.ordinal = ?
"""
_TICK_SQL: str = """
    SELECT n.onset_tick, n.release_tick FROM tNote n
    JOIN tActuator a ON a.ID = n.actuator
    LEFT JOIN tNoteJunk j ON j.note = n.ID
    WHERE a.movement = ? AND j.note IS NULL
    ORDER BY n.onset_tick, n.release_tick
"""
_SEQCAND_SQL: str = """
    SELECT off_lo, off_hi, transposition, period FROM tSequenceCand
    WHERE movement = ? ORDER BY off_lo, actuator
"""
_CADENCE_SQL: str = "SELECT bar, type FROM tCadence WHERE movement = ? ORDER BY bar"

_UNIT_SHARE: float = 0.75          # match share a lag needs to be a bar's unit
_UNIT_MIN_COVERAGE: float = 0.2    # a section unit must be the period of this share of bars
_MIN_BAR_EVENTS: int = 3           # fewer onsets in a bar: no unit is measurable
_BAR_MULTIPLES: tuple[int, ...] = (1, 2, 4)
_SUBBEAT_HALVINGS: int = 2         # lags down to beat / 4
_STEP_MAX: int = 2                 # semitones: <= a whole tone is a step
_SEMITONE_TO_GENERIC: tuple[int, ...] = (0, 1, 1, 2, 2, 3, 3, 4, 5, 5, 6, 6)
_DIATONIC_OCTAVE: int = 7
_OCTAVE: int = 12
_COMPOUND_BEAT_NOTES: int = 3      # 6/8, 9/8, 12/8 beat = three denominator units
_SEQ_INTERVAL_SHARE: float = 0.85
_SEQ_MIN_LEGS: int = 3
_RETURN_SHARE: float = 0.9
_PARTIAL_SHARE: float = 0.75
_EXACT: float = 1.0                # similarity of an exact restatement
# Restatement classes, strongest first (module docstring); counts are reported in this order.
_RESTATEMENT_CLASSES: tuple[str, ...] = ("literal", "octave", "transposed", "near", "partial")
_RETURN_CLASSES: tuple[str, ...] = ("literal", "octave", "transposed", "near")   # >= _RETURN_SHARE, any shift
_ECHO_CLASSES: tuple[str, ...] = ("literal", "octave", "near")                   # >= _RETURN_SHARE, octave shifts
_RETURN_MIN_BARS: int = 2
_ECHO_SHIFTS: tuple[int, ...] = (0, 12, -12, 24, -24)
_WINDOW_BARS: int = 4
_FLOURISH_IOI: Fraction = Fraction(1, 32)
_SILENCE_MIN: Fraction = Fraction(1, 16)
_BREAK_FACTOR: int = 2
_SCALE_MIN_NOTES: int = 7          # a scale run: this many notes, all steps one way
_TRILL_MIN_NOTES: int = 4          # a 32nd run shorter than this is an ornament (mordent, turn, slide)
_OSCILLATION_MIN_NOTES: int = 6    # a step oscillation: this many notes alternating two pitches a step apart
_BEAT_DECIMALS: int = 4
_WHOLE_NOTE_DECIMALS: int = 3
_SIXTEENTHS_PER_WHOLE: int = 16
_REGISTER_LEAP: int = 7            # semitones between tile mean pitches read as a register leap
_PEDAL_MIN_BARS: int = 2           # a slot pedal must hold for this many bars
_EPSILON_BARS: Fraction = Fraction(1, 1 << 16)   # an exclusive span end reads in the bar before it
_SEQ_MAX_LEG_BARS: int = 2        # longer restatements are returns, not sequence legs
_STABLE_BARS: int = 2              # a figure-class passage: this many consecutive bars of one class
# Change points are read on a COARSE family: the engine's alternation/arpeggio boundary (0.8 sign
# alternation) cuts through the cello broken-chord figures bar by bar (BWV 1007 bars 1-4 read
# alternation per half bar and arpeggio per bar), so both count as one LEAPING family here.
_FAMILY_OF: dict[str, str] = {"arpeggio": "leaping", "alternation": "leaping", "scale": "stepwise",
                              "mixed": "mixed", "held": "held", "repeat": "held"}
_DRONE_SHARE: float = 0.375        # a drone pitch sounds on this share of a bar's onsets
# Claimed equal bars under test (the 2026-09-16 ad-hoc claims): (earlier bar, later bar).
_CLAIM_BAR_PAIRS: dict[str, tuple[tuple[int, int], ...]] = {
    "1007": ((3, 18),),
    "1010": tuple((b, b + 81) for b in range(1, 7)),
    "1012": ((12, 90), (13, 91), (1, 92), (2, 93)),
}
_OFFSET_DEN_PER_PPQ: int = 4       # whole notes -> ticks: ppq * 4


@dataclass(frozen=True)
class Event:
    """One onset of the merged surface."""
    onset: Fraction
    bar: int
    pitches: tuple[int, ...]       # ascending, unisons kept
    ioi: Fraction

    @property
    def top(self) -> int:
        return self.pitches[-1]

    @property
    def structure(self) -> tuple[int, ...]:
        return tuple(p - self.top for p in self.pitches)


@dataclass(frozen=True)
class Section:
    """One metre segment of a movement: its bars, metre and events."""
    index: int
    bar_lo: int
    bar_hi: int
    num: int
    den: int
    start: Fraction
    events: tuple[Event, ...]

    @property
    def bar_len(self) -> Fraction:
        return Fraction(self.num, self.den)

    def bar_start(self, bar: int) -> Fraction:
        assert self.bar_lo <= bar <= self.bar_hi + 1, f"bar {bar} outside section {self.bar_lo}-{self.bar_hi}"
        return self.start + (bar - self.bar_lo) * self.bar_len

    @property
    def label(self) -> str:
        return f"bars {self.bar_lo}-{self.bar_hi} ({self.num}/{self.den})"


@dataclass(frozen=True)
class Tile:
    """One unit tile: the events whose onsets fall in [start, start + length)."""
    start: Fraction
    length: Fraction
    bar: int
    events: tuple[Event, ...]
    exact: tuple
    shape: tuple
    engine: str
    contour: str
    rhythm: tuple[Fraction, ...]
    intervals: tuple[int, ...]


# ---------------------------------------------------------------------------------------- slice


def resolve_slice(conn: sqlite3.Connection, numbers: tuple[str, ...]) -> dict[str, int]:
    """catalog_number -> the preferred movement id of its movement 1."""
    out: dict[str, int] = {}
    for number in numbers:
        rows = conn.execute(_SLICE_SQL, (_CATALOG, number, _ORDINAL)).fetchall()
        assert len(rows) == 1, (
            f"{_CATALOG} {number} movement {_ORDINAL}: expected exactly one preferred movement, "
            f"found {len(rows)}. The canonical build or its catalogue changed; check vMovement.")
        out[number] = int(rows[0][0])
    return out


def load_sections(conn: sqlite3.Connection, movement: int) -> tuple[MovementGrid, tuple[Section, ...]]:
    """The movement's merged events, cut at its metre segments."""
    grid = movement_grid(conn, movement)
    piece = load_movement(conn, movement)
    den_limit = grid.ppq * _OFFSET_DEN_PER_PPQ
    by_onset: dict[Fraction, list] = defaultdict(list)
    for row in piece.rows:
        by_onset[Fraction(row.offset).limit_denominator(den_limit)].append(row)
    onsets = sorted(by_onset)
    segments = grid.metre.segments
    last_bar = max(row.bar for row in piece.rows)
    events: list[Event] = []
    for i, onset in enumerate(onsets):
        rows = by_onset[onset]
        bars = {row.bar for row in rows}
        assert len(bars) == 1, f"movement {movement}: onset {onset} spans bars {sorted(bars)}"
        bar = rows[0].bar
        if i + 1 < len(onsets):
            ioi = onsets[i + 1] - onset
        else:
            seg = _segment_of(segments, bar)
            bar_end = Fraction(seg.at_whole) + (bar - seg.bars_before) * Fraction(seg.num, seg.den)
            ioi = bar_end - onset
        assert ioi > 0, f"movement {movement}: non-positive IOI at {onset}"
        events.append(Event(onset=onset, bar=bar, pitches=tuple(sorted(r.midi for r in rows)), ioi=ioi))
    sections: list[Section] = []
    for index, seg in enumerate(segments):
        bar_lo = seg.bars_before + 1
        bar_hi = segments[index + 1].bars_before if index + 1 < len(segments) else last_bar
        sections.append(Section(index=index, bar_lo=bar_lo, bar_hi=bar_hi, num=seg.num, den=seg.den,
                                start=Fraction(seg.at_whole),  # the first segment's is a float 0.0
                                events=tuple(e for e in events if bar_lo <= e.bar <= bar_hi)))
    return grid, tuple(sections)


def _segment_of(segments: tuple[MetreSegment, ...], bar: int) -> MetreSegment:
    """The metre segment a 1-based bar belongs to."""
    found = [s for s in segments if s.bars_before < bar]
    assert found, f"bar {bar} precedes every metre segment"
    return found[-1]


# ----------------------------------------------------------------------------------- primitives


def currency(events: tuple[Event, ...] | list[Event]) -> Fraction:
    """The modal IOI; a tie goes to the shorter value."""
    counts = Counter(e.ioi for e in events)
    assert counts, "currency of no events"
    return min(counts, key=lambda d: (-counts[d], d))


def profile(interval: int) -> int:
    """sign x (0 repeat, 1 step, 2 leap)."""
    size = 0 if interval == 0 else 1 if abs(interval) <= _STEP_MAX else 2
    return size if interval >= 0 else -size


def generic(interval: int) -> int:
    """A signed semitone interval as a signed generic diatonic size (module docstring)."""
    octaves, rest = divmod(abs(interval), _OCTAVE)
    size = octaves * _DIATONIC_OCTAVE + _SEMITONE_TO_GENERIC[rest]
    return size if interval >= 0 else -size


def contour_of(intervals: tuple[int, ...]) -> str:
    """The sign string: U up, D down, R repeat."""
    return "".join("U" if i > 0 else "D" if i < 0 else "R" for i in intervals)


def beat_unit(section: Section) -> Fraction:
    """The notated beat: a dotted unit in the compound metres, the denominator unit otherwise."""
    compound = section.num % _COMPOUND_BEAT_NOTES == 0 and section.num > _COMPOUND_BEAT_NOTES
    return Fraction(_COMPOUND_BEAT_NOTES if compound else 1, section.den)


def candidate_lags(section: Section) -> tuple[Fraction, ...]:
    """The metrical lags a unit may take (module docstring), ascending."""
    beat = beat_unit(section)
    bar = section.bar_len
    floor = 2 * currency(section.events)
    lags: set[Fraction] = {bar * m for m in _BAR_MULTIPLES}
    lags |= {beat * k for k in range(1, section.num + 1) if bar % (beat * k) == 0}
    lags |= {beat / (2 ** h) for h in range(1, _SUBBEAT_HALVINGS + 1)}
    return tuple(sorted(lag for lag in lags if lag >= floor))


def index_by_onset(section: Section) -> dict[Fraction, int]:
    return {e.onset: i for i, e in enumerate(section.events)}


# ------------------------------------------------------------------------------------ 1. units


def _successor_interval(section: Section, i: int) -> int | None:
    """The top-to-top interval from event i to its successor in the section, None at the end."""
    if i + 1 >= len(section.events):
        return None
    return section.events[i + 1].top - section.events[i].top


def _events_match(section: Section, i: int, j: int, *, exact: bool) -> bool:
    """Event i against event j: exact (IOI, chord structure, successor interval) or shape
    (IOI, chord size, successor profile)."""
    a, b = section.events[i], section.events[j]
    ia, ib = _successor_interval(section, i), _successor_interval(section, j)
    if ia is None or ib is None or a.ioi != b.ioi:
        return False
    if exact:
        return a.structure == b.structure and ia == ib
    return len(a.pitches) == len(b.pitches) and profile(ia) == profile(ib)


def bar_match_share(section: Section, bar: int, lag: Fraction, *, exact: bool,
                    at: dict[Fraction, int]) -> float | None:
    """The share of the bar's events matched at +lag or -lag; None when the bar is too thin."""
    members = [i for i, e in enumerate(section.events) if e.bar == bar]
    if len(members) < _MIN_BAR_EVENTS:
        return None
    hits = 0
    for i in members:
        onset = section.events[i].onset
        partners = [at[o] for o in (onset + lag, onset - lag) if o in at]
        hits += any(_events_match(section, i, j, exact=exact) for j in partners)
    return hits / len(members)


@dataclass(frozen=True)
class BarUnit:
    bar: int
    exact_lag: Fraction | None
    shape_lag: Fraction | None
    events: int


def bar_units(section: Section) -> tuple[BarUnit, ...]:
    """Per bar: the smallest lag reaching `_UNIT_SHARE` exactly and by shape."""
    at = index_by_onset(section)
    lags = candidate_lags(section)
    out: list[BarUnit] = []
    for bar in range(section.bar_lo, section.bar_hi + 1):
        count = sum(1 for e in section.events if e.bar == bar)
        exact_lag: Fraction | None = None
        shape_lag: Fraction | None = None
        for lag in lags:
            share = bar_match_share(section, bar, lag, exact=False, at=at)
            if share is None:
                break
            if shape_lag is None and share >= _UNIT_SHARE:
                shape_lag = lag
            if exact_lag is None and (bar_match_share(section, bar, lag, exact=True, at=at) or 0.0) >= _UNIT_SHARE:
                exact_lag = lag
        out.append(BarUnit(bar=bar, exact_lag=exact_lag, shape_lag=shape_lag, events=count))
    return tuple(out)


@dataclass(frozen=True)
class Region:
    bar_lo: int
    bar_hi: int
    lag: Fraction | None


def regions_of(units: tuple[BarUnit, ...], *, exact: bool) -> tuple[Region, ...]:
    """Maximal runs of consecutive bars sharing an exact (or shape) period."""
    out: list[Region] = []
    for u in units:
        lag = u.exact_lag if exact else u.shape_lag
        if out and out[-1].lag == lag and out[-1].bar_hi + 1 == u.bar:
            out[-1] = Region(bar_lo=out[-1].bar_lo, bar_hi=u.bar, lag=lag)
            continue
        out.append(Region(bar_lo=u.bar, bar_hi=u.bar, lag=lag))
    return tuple(out)


def section_unit(units: tuple[BarUnit, ...], section: Section) -> tuple[Fraction | None, float]:
    """The section's figure unit: the sub-bar-or-bar exact period held by the most bars (ties to the
    shorter), and its bar coverage; None when no such period covers `_UNIT_MIN_COVERAGE`."""
    counts = Counter(u.exact_lag for u in units
                     if u.exact_lag is not None and u.exact_lag <= section.bar_len)
    if not counts:
        return None, 0.0
    lag = min(counts, key=lambda d: (-counts[d], d))
    coverage = counts[lag] / len(units)
    return (lag if coverage >= _UNIT_MIN_COVERAGE else None), coverage



# ------------------------------------------------------------------------------ 2. tiles and ids


def tile_length(section: Section, unit: Fraction | None) -> Fraction:
    """The tiling unit: the section unit when it divides the bar, else the bar."""
    if unit is None or section.bar_len % unit != 0:
        return section.bar_len
    return unit


def generic_intervals(intervals: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(generic(i) for i in intervals)


def engine_class(intervals: tuple[int, ...], rhythm: tuple[Fraction, ...]) -> str:
    """The engine's figure-shape class of a tile; 'held' with no interval, 'repeat' when all repeat."""
    if not intervals:
        return "held"
    if all(i == 0 for i in intervals):
        return "repeat"
    return cell_shape(GestureCell(intervals=generic_intervals(intervals), durations=rhythm))


def make_tiles(section: Section, length: Fraction) -> tuple[Tile, ...]:
    """The section tiled from its first bar line by `length`."""
    out: list[Tile] = []
    count = int((section.bar_hi - section.bar_lo + 1) * section.bar_len / length)
    for k in range(count):
        start = section.start + k * length
        end = start + length
        evs = tuple(e for e in section.events if start <= e.onset < end)
        rel = tuple(e.onset - start for e in evs)
        rhythm = tuple(min(e.ioi, end - e.onset) for e in evs)
        intervals = tuple(b.top - a.top for a, b in zip(evs, evs[1:]))
        exact = (length, rel, rhythm, tuple(e.structure for e in evs), intervals)
        shape = (length, rel, rhythm, tuple(len(e.pitches) for e in evs),
                 tuple(profile(i) for i in intervals))
        bar = section.bar_lo + int((start - section.start) / section.bar_len)
        out.append(Tile(start=start, length=length, bar=bar, events=evs, exact=exact, shape=shape,
                        engine=engine_class(intervals, rhythm),
                        contour=contour_of(intervals), rhythm=rhythm, intervals=intervals))
    return tuple(out)


def id_map(keys: list[tuple]) -> dict[tuple, int]:
    """First-appearance numbering, 1-based."""
    out: dict[tuple, int] = {}
    for key in keys:
        out.setdefault(key, len(out) + 1)
    return out


@dataclass(frozen=True)
class Run:
    first: int          # tile index
    last: int
    value: object


def runs_of(values: list) -> tuple[Run, ...]:
    out: list[Run] = []
    for i, v in enumerate(values):
        if out and out[-1].value == v:
            out[-1] = Run(first=out[-1].first, last=i, value=v)
            continue
        out.append(Run(first=i, last=i, value=v))
    return tuple(out)


def run_length_stats(runs: tuple[Run, ...]) -> dict[str, object]:
    lengths = [r.last - r.first + 1 for r in runs]
    hist = Counter(lengths)
    return {"runs": len(lengths), "max": max(lengths), "mean": round(sum(lengths) / len(lengths), 2),
            "histogram": {k: hist[k] for k in sorted(hist)}}


def tile_pos(section: Section, tiles: tuple[Tile, ...], index: int) -> str:
    """'bar.beat' of a tile start, 1-based, beat in denominator units."""
    return position(section, tiles[index].start)


def position(section: Section, offset: Fraction) -> str:
    """'bar:beat', 1-based, the beat in denominator units as a decimal."""
    bar, rest = divmod(offset - section.start, section.bar_len)
    return f"{section.bar_lo + int(bar)}:{_beat(1 + rest * section.den)}"


def _beat(beat: Fraction) -> str:
    return str(beat.numerator) if beat.denominator == 1 else f"{float(beat):.{_BEAT_DECIMALS}g}"


def _fmt(x: Fraction) -> str:
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


# --------------------------------------------------------------------------------- 3. refitting


def refit_census(section: Section, tiles: tuple[Tile, ...]) -> dict[str, object]:
    """How a kept shape is re-seated: per consecutive same-shape, different-exact tile pair, the
    top-note move of every slot (examples list them: 'from->to [slot moves]')."""
    kinds: Counter = Counter()
    held_slots: Counter = Counter()
    moved_slots: Counter = Counter()
    moves: Counter = Counter()
    examples: list[str] = []
    pairs = 0
    for index, (a, b) in enumerate(zip(tiles, tiles[1:])):
        if a.shape != b.shape or a.exact == b.exact or len(a.events) < 2:
            continue
        pairs += 1
        deltas = [eb.top - ea.top for ea, eb in zip(a.events, b.events)]
        examples.append(f"{tile_pos(section, tiles, index)}->{tile_pos(section, tiles, index + 1)} "
                        f"[{' '.join(f'{d:+d}' for d in deltas)}]")
        for slot, d in enumerate(deltas):
            (held_slots if d == 0 else moved_slots)[slot + 1] += 1
            if d != 0:
                moves[_move_name(d)] += 1
        if len(set(deltas)) == 1:
            kinds["transposed"] += 1
        elif 0 not in deltas and len({generic(d) for d in deltas}) == 1:
            kinds["diatonic-transposed"] += 1
        elif 0 in deltas:
            kinds["partial"] += 1
        else:
            kinds["free"] += 1
    same_exact = sum(1 for a, b in zip(tiles, tiles[1:]) if a.exact == b.exact)
    changed_shape = sum(1 for a, b in zip(tiles, tiles[1:]) if a.shape != b.shape)
    return {"tile_pairs": len(tiles) - 1, "exact_repeat": same_exact, "shape_kept_refit": pairs,
            "shape_changed": changed_shape, "refit_kinds": dict(sorted(kinds.items())),
            "held_by_slot": {k: held_slots[k] for k in sorted(held_slots)},
            "moved_by_slot": {k: moved_slots[k] for k in sorted(moved_slots)},
            "slot_moves": dict(sorted(moves.items())), "examples": examples}


def _move_name(d: int) -> str:
    size = abs(generic(d))
    name = {1: "step", 2: "third"}.get(size, "fourth-to-seventh" if size < _DIATONIC_OCTAVE else "octave+")
    return f"{name} {'up' if d > 0 else 'down'}"


# ------------------------------------------------------------------------------------- pedals



def contour_key(tile: Tile) -> tuple:
    """The CONTOUR id: rhythm + interval signs only (the keyboard cell miner's bucket)."""
    return (tile.length, tile.exact[1], tile.rhythm, tuple(len(e.pitches) for e in tile.events),
            tile.contour)


# ------------------------------------------------------------------------ figure classes by bar


def bar_classes(section: Section) -> dict[int, str]:
    """Each bar's engine class read over the WHOLE bar's top line (its own intervals and rhythm), so a
    bar has one class even where its tiles split; a bar of < `_MIN_BAR_EVENTS` onsets reads 'held'."""
    out: dict[int, str] = {}
    for bar in range(section.bar_lo, section.bar_hi + 1):
        evs = [e for e in section.events if e.bar == bar]
        if len(evs) < _MIN_BAR_EVENTS:
            out[bar] = "held"
            continue
        intervals = tuple(b.top - a.top for a, b in zip(evs, evs[1:]))
        out[bar] = engine_class(intervals, tuple(e.ioi for e in evs))
    return out


def texture_strip(classes: dict[int, str], pedals: list[dict[str, object]]) -> list[str]:
    """Runs of bars with one class and one pedal state, as 'lo-hi:class[+pedal PITCH kind]'."""
    labels: dict[int, str] = {}
    for bar, cls in classes.items():
        over = [f"{p['pitch']} {p['kind']}" for p in pedals if p["bars"][0] <= bar <= p["bars"][1]]
        labels[bar] = cls + (f" +pedal {', '.join(over)}" if over else "")
    runs: list[list] = []
    for bar in sorted(labels):
        if runs and runs[-1][2] == labels[bar] and runs[-1][1] + 1 == bar:
            runs[-1][1] = bar
            continue
        runs.append([bar, bar, labels[bar]])
    return [f"{lo}-{hi}:{label}" if hi > lo else f"{lo}:{label}" for lo, hi, label in runs]


def stable_passages(classes: dict[int, str]) -> list[tuple[int, int, str]]:
    """Maximal runs of bars with one class, >= `_STABLE_BARS` long ('held' bars never a passage)."""
    runs: list[list] = []
    for bar in sorted(classes):
        if runs and runs[-1][2] == classes[bar] and runs[-1][1] + 1 == bar:
            runs[-1][1] = bar
            continue
        runs.append([bar, bar, classes[bar]])
    return [(lo, hi, c) for lo, hi, c in runs if hi - lo + 1 >= _STABLE_BARS and c != "held"]


# --------------------------------------------------------------------------------- 4. sequences


@dataclass(frozen=True)
class Leg:
    start: Fraction
    rel: tuple[Fraction, ...]
    tops: tuple[int, ...]
    lowest: int | None


def _leg(section: Section, start: Fraction, length: Fraction) -> Leg:
    evs = [e for e in section.events if start <= e.onset < start + length]
    return Leg(start=start, rel=tuple(e.onset - start for e in evs), tops=tuple(e.top for e in evs),
               lowest=min((p for e in evs for p in e.pitches), default=None))


def _leg_match(a: Leg, b: Leg) -> tuple[int, int, bool] | None:
    """(transposition semitones, generic transposition, chromatic) when b restates a transposed."""
    if a.rel != b.rel or len(a.tops) < _MIN_BAR_EVENTS:
        return None
    ia = [y - x for x, y in zip(a.tops, a.tops[1:])]
    ib = [y - x for x, y in zip(b.tops, b.tops[1:])]
    if all(i == 0 for i in ia):
        return None
    same = sum(1 for x, y in zip(ia, ib) if generic(x) == generic(y)) / len(ia)
    shift = b.tops[0] - a.tops[0]
    if same < _SEQ_INTERVAL_SHARE or shift == 0:
        return None
    return shift, generic(shift), ia == ib


def _leg_shape_match(a: Leg, b: Leg) -> tuple[int, int, bool] | None:
    """The SHAPE tier: b keeps a's onsets and >= `_SEQ_INTERVAL_SHARE` of its profile tokens while the
    leg's LOWEST pitch moves (a figure re-fitted over a moving bass); None where the interval tier
    already matches, so the tiers never double-count."""
    if a.rel != b.rel or len(a.tops) < _MIN_BAR_EVENTS or a.lowest is None or b.lowest is None:
        return None
    if _leg_match(a, b) is not None:
        return None
    ia = [y - x for x, y in zip(a.tops, a.tops[1:])]
    ib = [y - x for x, y in zip(b.tops, b.tops[1:])]
    if all(i == 0 for i in ia):
        return None
    same = sum(1 for x, y in zip(ia, ib) if profile(x) == profile(y)) / len(ia)
    shift = b.lowest - a.lowest
    if same < _SEQ_INTERVAL_SHARE or shift == 0:
        return None
    return shift, generic(shift), False


def sequences(section: Section) -> list[dict[str, object]]:
    """Chains of >= `_SEQ_MIN_LEGS` legs at one generic transposition, on two tiers (module docstring)."""
    found: list[dict[str, object]] = []
    end = section.bar_start(section.bar_hi + 1)
    for length in candidate_lags(section):
        if length > _SEQ_MAX_LEG_BARS * section.bar_len:
            continue
        step = min(length, section.bar_len)
        starts: list[Fraction] = []
        pos = section.start
        while pos + 2 * length <= end:
            starts.append(pos)
            pos += step
        legs: dict[Fraction, Leg] = {}
        for p in starts:
            for q in (p, p + length):
                if q not in legs:
                    legs[q] = _leg(section, q, length)
        for tier, matcher in (("interval", _leg_match), ("shape", _leg_shape_match)):
            matches: dict[Fraction, tuple[int, int, bool]] = {}
            for p in starts:
                got = matcher(legs[p], legs[p + length])
                if got is not None and abs(got[1]) != _DIATONIC_OCTAVE:
                    matches[p] = got
            for p in sorted(matches):
                prev = matches.get(p - length)
                if prev is not None and prev[1] == matches[p][1]:
                    continue
                chain = [p]
                while chain[-1] + length in matches and matches[chain[-1] + length][1] == matches[p][1]:
                    chain.append(chain[-1] + length)
                _close_chain(section, [(q, *matches[q]) for q in chain], length, found, tier=tier)
    return _drop_nested(found)


def _close_chain(section: Section, chain: list[tuple[Fraction, int, int, bool]], length: Fraction,
                 found: list[dict[str, object]], *, tier: str) -> None:
    """Record a chain of matched leg pairs (leg start, semitone shift, generic shift, chromatic)."""
    if len(chain) + 1 < _SEQ_MIN_LEGS:
        return
    first, last = chain[0][0], chain[-1][0] + 2 * length
    bar_lo = section.bar_lo + int((first - section.start) / section.bar_len)
    bar_hi = section.bar_lo + int((last - section.start) / section.bar_len - _EPSILON_BARS)
    found.append({
        "tier": tier, "start": position(section, first), "bars": [bar_lo, bar_hi], "leg": _fmt(length),
        "leg_bars": _fmt(length / section.bar_len), "legs": len(chain) + 1,
        "transposition_semitones": [c[1] for c in chain],
        "generic_step": chain[0][2], "direction": "up" if chain[0][2] > 0 else "down",
        "chromatic": all(c[3] for c in chain) if tier == "interval" else None,
        "transposition_of": "first top note" if tier == "interval" else "lowest pitch",
        "_span": (first, last), "_length": length, "_tier": 0 if tier == "interval" else 1,
    })


def _drop_nested(found: list[dict[str, object]]) -> list[dict[str, object]]:
    kept: list[dict[str, object]] = []
    for seq in sorted(found, key=lambda s: (s["_tier"], s["_length"], s["_span"][0])):
        lo, hi = seq["_span"]
        if any(k["_span"][0] <= lo and hi <= k["_span"][1] for k in kept):
            continue
        kept.append(seq)
    kept.sort(key=lambda s: s["_span"][0])
    return [{k: v for k, v in s.items() if not k.startswith("_")} for s in kept]


def sequence_candidates(conn: sqlite3.Connection, movement: int, grid: MovementGrid,
                        section: Section) -> list[tuple[int, int, int]]:
    """tSequenceCand rows inside the section as (bar_lo, bar_hi, transposition)."""
    out: list[tuple[int, int, int]] = []
    for lo, hi, shift, _period in conn.execute(_SEQCAND_SQL, (movement,)):
        bar_lo, _ = bar_and_beat(offset=Fraction(lo).limit_denominator(4 * grid.ppq), metre=grid.metre)
        bar_hi, _ = bar_and_beat(offset=Fraction(hi).limit_denominator(4 * grid.ppq) - Fraction(1, 4 * grid.ppq),
                                 metre=grid.metre)
        if section.bar_lo <= bar_lo <= section.bar_hi:
            out.append((bar_lo, bar_hi, int(shift)))
    return out


def candidate_agreement(seqs: list[dict[str, object]],
                        cands: list[tuple[int, int, int]]) -> dict[str, object]:
    mine = {b for s in seqs for b in range(s["bars"][0], s["bars"][1] + 1)}
    theirs = {b for lo, hi, _ in cands for b in range(lo, hi + 1)}
    both = mine & theirs
    return {"candidates": len(cands), "candidate_bars": sorted(theirs), "sequence_bars": len(mine),
            "shared_bars": len(both),
            "share_of_sequence_bars_with_a_candidate": round(len(both) / len(mine), 2) if mine else None,
            "share_of_candidate_bars_inside_a_sequence": round(len(both) / len(theirs), 2) if theirs else None}


# ---------------------------------------------------------------------------------- 5. returns


def bar_maps(section: Section) -> dict[int, dict[Fraction, tuple[int, ...]]]:
    out: dict[int, dict[Fraction, tuple[int, ...]]] = {b: {} for b in range(section.bar_lo, section.bar_hi + 1)}
    for e in section.events:
        out[e.bar][e.onset - section.bar_start(e.bar)] = e.pitches
    return out


def bar_rhythms(section: Section) -> dict[int, dict[Fraction, Fraction]]:
    """Per bar: onset in the bar -> its IOI clipped at the bar end (the tile rhythm's rule)."""
    out: dict[int, dict[Fraction, Fraction]] = {b: {} for b in range(section.bar_lo, section.bar_hi + 1)}
    for e in section.events:
        start = section.bar_start(e.bar)
        out[e.bar][e.onset - start] = min(e.ioi, start + section.bar_len - e.onset)
    return out


def similarity(a: dict[Fraction, tuple[int, ...]], b: dict[Fraction, tuple[int, ...]], shift: int) -> float:
    union = set(a) | set(b)
    if not union:
        return 0.0
    same = sum(1 for o in union if o in a and o in b and tuple(p + shift for p in a[o]) == b[o])
    return same / len(union)


def restatement_class(maps: dict[int, dict], rhythms: dict[int, dict], i: int, j: int, shift: int) -> str:
    """The class of bar j restating bar i at `shift` (module docstring): literal / octave / transposed /
    near / partial, or none below `_PARTIAL_SHARE`."""
    score = similarity(maps[i], maps[j], shift)
    if score < _PARTIAL_SHARE:
        return "none"
    if score < _RETURN_SHARE:
        return "partial"
    if score < _EXACT or rhythms[i] != rhythms[j]:
        return "near"
    if shift == 0:
        return "literal"
    return "octave" if shift % _OCTAVE == 0 else "transposed"  # lawcheck: L028 pitch-class wrap, one unit


def run_class(maps: dict[int, dict], rhythms: dict[int, dict], i: int, j: int, length: int, shift: int) -> str:
    """A passage return's class: near when any bar pair is not exact, else the class of its one shift."""
    classes = {restatement_class(maps, rhythms, i + m, j + m, shift) for m in range(length)}
    assert classes <= set(_RETURN_CLASSES), (
        f"return {i}->{j} x{length} at {shift:+d} holds a pair below {_RETURN_SHARE}: {sorted(classes)}")
    if "near" in classes:
        return "near"
    assert len(classes) == 1, f"return {i}->{j} x{length} at {shift:+d}: one shift gave classes {sorted(classes)}"
    return classes.pop()


def class_counts(classes: list[str], possible: tuple[str, ...]) -> dict[str, int]:
    """Counts per restatement class the matcher can produce, each listed (a zero is a measured absence)."""
    counts = Counter(classes)
    assert set(counts) <= set(possible), f"restatement classes {sorted(set(counts))} outside {possible}"
    return {c: counts[c] for c in possible}


def best_shift(a: dict[Fraction, tuple[int, ...]], b: dict[Fraction, tuple[int, ...]]) -> int:
    """The modal top-note difference over shared onsets (ties to the smaller magnitude)."""
    diffs = Counter(b[o][-1] - a[o][-1] for o in set(a) & set(b))
    if not diffs:
        return 0
    return min(diffs, key=lambda d: (-diffs[d], abs(d), d))


def returns(section: Section) -> dict[str, object]:
    maps = bar_maps(section)
    rhythms = bar_rhythms(section)
    bars = [b for b in sorted(maps) if maps[b]]
    qual: dict[tuple[int, int], int] = {}
    identical: dict[int, int] = {}
    for x, i in enumerate(bars):
        for j in bars[x + 1:]:
            if restatement_class(maps, rhythms, i, j, 0) == "literal":
                identical.setdefault(j, identical.get(i, i))
            for shift in sorted({0, best_shift(maps[i], maps[j])}, key=abs):
                if similarity(maps[i], maps[j], shift) >= _RETURN_SHARE:
                    qual[(i, j)] = shift
                    break
    classes: dict[int, list[int]] = defaultdict(list)
    for j, root in identical.items():
        classes[root].append(j)
    identical_classes = [[root] + sorted(set(members)) for root, members in sorted(classes.items())]
    runs: list[dict[str, object]] = []
    for (i, j), shift in sorted(qual.items()):
        if qual.get((i - 1, j - 1)) == shift:
            continue
        k = 0
        while qual.get((i + k + 1, j + k + 1)) == shift:
            k += 1
        length = k + 1
        if length >= _RETURN_MIN_BARS and j - i >= length:
            runs.append({"bars": [i, i + k], "returns_at": [j, j + k], "shift": shift,
                         "immediate": j - i == length,
                         "class": run_class(maps, rhythms, i, j, length, shift),
                         "similarity_min": round(min(similarity(maps[i + m], maps[j + m], shift)
                                                     for m in range(length)), 2)})
    echoes, partial = _echoes(maps, rhythms, bars)
    head = [{"bar": j, "shift": s, "similarity": round(v, 2),
             "class": restatement_class(maps, rhythms, bars[0], j, s)}
            for j, s, v in _head_matches(maps, bars) if v >= _PARTIAL_SHARE]
    first = bars[0]
    head_rhythm = [b for b in bars[1:] if set(maps[b]) == set(maps[first])
                   and set(maps[b]) != set(maps[b - 1] if b - 1 in maps else {})]
    return {"identical_bar_classes": [c for c in identical_classes if len(set(c)) > 1],
            "bar1_rhythm_recurrences": head_rhythm if set(maps[first]) != set(maps[first + 1]) else
            "bar 1 shares its onset grid with bar 2 (a uniform running rhythm): not a head marker",
            "passage_returns": runs, "echo_pairs": echoes, "partial_echo_pairs": partial,
            "bar1_recurrences": head,
            "counts_by_class": {
                "passage_returns": class_counts([str(r["class"]) for r in runs], _RETURN_CLASSES),
                "echo_pairs": class_counts([str(e["class"]) for e in echoes], _ECHO_CLASSES),
                "bar1_recurrences": class_counts([str(h["class"]) for h in head], _RESTATEMENT_CLASSES)}}


def _echoes(maps: dict[int, dict], rhythms: dict[int, dict], bars: list[int]) -> tuple[list[dict], list[dict]]:
    """Adjacent-bar restatements at an octave-multiple shift: echoes (>= `_RETURN_SHARE`, classed) and
    partial echoes (>= `_PARTIAL_SHARE`)."""
    echoes: list[dict] = []
    partial: list[dict] = []
    for i in bars:
        if i + 1 not in maps or not maps[i + 1]:
            continue
        best = max(((similarity(maps[i], maps[i + 1], s), -abs(s), s) for s in _ECHO_SHIFTS))
        score, _neg, shift = best
        if score >= _RETURN_SHARE:
            echoes.append({"bars": [i, i + 1], "shift": shift, "similarity": round(score, 2),
                           "class": restatement_class(maps, rhythms, i, i + 1, shift)})
        elif score >= _PARTIAL_SHARE:
            partial.append({"bars": [i, i + 1], "shift": shift, "similarity": round(score, 2)})
    return echoes, partial


def _head_matches(maps: dict[int, dict], bars: list[int]) -> list[tuple[int, int, float]]:
    first = bars[0]
    out = []
    for j in bars[1:]:
        shift = best_shift(maps[first], maps[j])
        score = max(similarity(maps[first], maps[j], 0), similarity(maps[first], maps[j], shift))
        out.append((j, 0 if similarity(maps[first], maps[j], 0) >= score else shift, score))
    return out


# ----------------------------------------------------------------------------------- 6. rhythm


def rhythm_profile(section: Section) -> dict[str, object]:
    cur = currency(section.events)
    counts = Counter(e.ioi for e in section.events)
    total = sum(counts.values())
    windows: list[str] = []
    for lo in range(section.bar_lo, section.bar_hi + 1, _WINDOW_BARS):
        hi = min(section.bar_hi, lo + _WINDOW_BARS - 1)
        evs = [e for e in section.events if lo <= e.bar <= hi]
        windows.append(f"{lo}-{hi}:{_fmt(currency(evs))}" if evs else f"{lo}-{hi}:none")
    per_bar_events = {b: sum(1 for e in section.events if e.bar == b)
                      for b in range(section.bar_lo, section.bar_hi + 1)}
    per_bar_notes = {b: sum(len(e.pitches) for e in section.events if e.bar == b)
                     for b in range(section.bar_lo, section.bar_hi + 1)}
    bar_currency = {b: _fmt(currency([e for e in section.events if e.bar == b]))
                    for b in per_bar_events if per_bar_events[b]}
    currency_runs = []
    for b in sorted(bar_currency):
        if currency_runs and currency_runs[-1][2] == bar_currency[b] and currency_runs[-1][1] + 1 == b:
            currency_runs[-1][1] = b
            continue
        currency_runs.append([b, b, bar_currency[b]])
    breaks = [{"at": position(section, e.onset), "ioi": _fmt(e.ioi), "pitches": _names(e)}
              for e in section.events[:-1] if e.ioi >= _BREAK_FACTOR * cur]
    return {"currency": _fmt(cur),
            "ioi_shares": {_fmt(d): round(n / total, 3) for d, n in sorted(counts.items())},
            "currency_by_4_bars": " ".join(windows),
            "bar_currency_runs": [f"{lo}-{hi}:{c}" for lo, hi, c in currency_runs],
            "onsets_per_bar": " ".join(f"{b}:{n}" for b, n in per_bar_events.items()),
            "notes_per_bar": " ".join(f"{b}:{n}" for b, n in per_bar_notes.items()),
            "density_changes": _density_changes(per_bar_events),
            "stream_breaks": breaks,
            "fast_runs": _fast_runs(section),
            "scale_runs": _scale_runs(section),
            "step_oscillations": _step_oscillations(section)}


def _names(e: Event) -> str:
    return "+".join(pitch_name(p) for p in e.pitches)


def _density_changes(per_bar: dict[int, int]) -> list[str]:
    """Bars whose onset count differs from the previous bar's by half or more."""
    bars = sorted(per_bar)
    out = []
    for a, b in zip(bars, bars[1:]):
        lo, hi = sorted((per_bar[a], per_bar[b]))
        if hi and (hi - lo) * 2 >= hi:
            out.append(f"{b}:{per_bar[a]}->{per_bar[b]}")
    return out


def _fast_runs(section: Section) -> list[dict[str, object]]:
    """Maximal runs of >= 2 events at an IOI of a 32nd or less, typed trill / scale / figure."""
    out: list[dict[str, object]] = []
    run: list[Event] = []
    for e in list(section.events) + [None]:
        if e is not None and e.ioi <= _FLOURISH_IOI:
            run.append(e)
            continue
        if len(run) >= 2:
            tops = [x.top for x in run]
            ivs = [b - a for a, b in zip(tops, tops[1:])]
            kind = ("ornament" if len(run) < _TRILL_MIN_NOTES
                    else "trill" if len(set(tops)) == 2 and all(abs(i) <= _STEP_MAX and i != 0 for i in ivs)
                    and all(a * b < 0 for a, b in zip(ivs, ivs[1:]))
                    else "scale" if all(0 < abs(i) <= _STEP_MAX for i in ivs) and len({i > 0 for i in ivs}) == 1
                    else "figure")
            out.append({"at": position(section, run[0].onset), "bar": run[0].bar, "notes": len(run),
                        "kind": kind, "pitches": " ".join(pitch_name(t) for t in tops)})
        run = []
    return out


def _scale_runs(section: Section) -> list[dict[str, object]]:
    """Maximal stepwise one-direction runs of >= `_SCALE_MIN_NOTES` notes (top line)."""
    out: list[dict[str, object]] = []
    evs = section.events
    i = 0
    while i < len(evs) - 1:
        d = evs[i + 1].top - evs[i].top
        if not 0 < abs(d) <= _STEP_MAX:
            i += 1
            continue
        j = i + 1
        while j + 1 < len(evs) and 0 < abs(evs[j + 1].top - evs[j].top) <= _STEP_MAX \
                and (evs[j + 1].top - evs[j].top > 0) == (d > 0):
            j += 1
        if j - i + 1 >= _SCALE_MIN_NOTES:
            out.append({"at": position(section, evs[i].onset), "bars": [evs[i].bar, evs[j].bar],
                        "notes": j - i + 1, "direction": "up" if d > 0 else "down",
                        "from": pitch_name(evs[i].top), "to": pitch_name(evs[j].top),
                        "ioi": _fmt(currency(evs[i:j + 1]))})
        i = j
    return out


def _step_oscillations(section: Section) -> list[dict[str, object]]:
    """Maximal alternations of two pitches a step apart, >= `_OSCILLATION_MIN_NOTES` notes, at ANY IOI
    (a written-out shake at the currency as well as a 32nd trill; the IOI says which)."""
    out: list[dict[str, object]] = []
    evs = section.events
    i = 0
    while i < len(evs) - 1:
        a, b = evs[i].top, evs[i + 1].top
        if not 0 < abs(b - a) <= _STEP_MAX:
            i += 1
            continue
        j = i + 1
        while j + 1 < len(evs) and evs[j + 1].top == evs[j - 1].top:
            j += 1
        if j - i + 1 >= _OSCILLATION_MIN_NOTES:
            out.append({"at": position(section, evs[i].onset), "bars": [evs[i].bar, evs[j].bar],
                        "notes": j - i + 1, "pitches": f"{pitch_name(a)}/{pitch_name(b)}",
                        "ioi": _fmt(currency(evs[i:j + 1]))})
        i = j
    return out


def silences(conn: sqlite3.Connection, movement: int, grid: MovementGrid,
             section: Section) -> list[dict[str, object]]:
    """Gaps >= `_SILENCE_MIN` between the latest release so far and the next onset (MIDI gates)."""
    min_ticks = int(_SILENCE_MIN * _OFFSET_DEN_PER_PPQ * grid.ppq)
    out: list[dict[str, object]] = []
    latest: int | None = None
    for onset, release in conn.execute(_TICK_SQL, (movement,)):
        if latest is not None and onset - latest >= min_ticks:
            bar, beat = grid.bar_beat(onset_tick=onset)
            if section.bar_lo <= bar <= section.bar_hi:
                gap = Fraction(onset - latest, _OFFSET_DEN_PER_PPQ * grid.ppq)
                out.append({"before": f"{bar}:{_beat(Fraction(beat))}",
                            "whole_notes": round(float(gap), _WHOLE_NOTE_DECIMALS),
                            "sixteenths": round(float(gap * _SIXTEENTHS_PER_WHOLE), 1)})
        latest = release if latest is None else max(latest, release)
    return out


# ------------------------------------------------------------------------------------- pedals


def pedal_runs(section: Section) -> list[dict[str, object]]:
    """PEDALS, a context reading for the change points: a BASS pedal is a run of consecutive bars whose
    lowest pitch is one pitch sounding at a bar position shared with the previous bar, the run holding
    at least two different bar contents (an echoed bar alone is not a pedal); a DRONE is one pitch on
    >= `_DRONE_SHARE` of each bar's onsets. Runs of one pitch under either rule are merged, and a
    pedal lasts >= `_PEDAL_MIN_BARS` bars."""
    maps = bar_maps(section)
    marks: dict[int, dict[int, set[str]]] = defaultdict(lambda: defaultdict(set))
    bars = sorted(maps)
    run: list[int] = []
    for bar in bars + [bars[-1] + 1]:
        low = _lowest(maps[bar]) if maps.get(bar) else None
        prev = _lowest(maps[run[-1]]) if run else None
        if low is not None and prev is not None and low[0] == prev[0] and low[1] & prev[1]:
            run.append(bar)
            continue
        if len(run) >= _PEDAL_MIN_BARS and len({tuple(sorted(maps[b].items())) for b in run}) > 1:
            for b in run:
                marks[b][_lowest(maps[b])[0]].add("bass")
        run = [bar] if low is not None else []
    for bar in bars:
        onsets = len(maps[bar])
        counts = Counter(p for chord in maps[bar].values() for p in set(chord))
        for pitch, n in counts.items():
            if onsets >= _MIN_BAR_EVENTS and n / onsets >= _DRONE_SHARE:
                marks[bar][pitch].add("drone")
    out: list[dict[str, object]] = []
    open_runs: dict[int, list] = {}
    for bar in bars + [bars[-1] + 1]:
        now = marks.get(bar, {})
        for pitch in sorted(set(open_runs) - set(now)):
            lo, kinds = open_runs.pop(pitch)
            if bar - lo >= _PEDAL_MIN_BARS:
                out.append({"pitch": pitch_name(pitch), "midi": pitch, "bars": [lo, bar - 1],
                            "kind": "+".join(sorted(kinds)),
                            "moving_line": _moving_line(section, pitch, lo, bar - 1)})
        for pitch, kinds in now.items():
            if pitch in open_runs:
                open_runs[pitch][1] |= kinds
                continue
            open_runs[pitch] = [bar, set(kinds)]
    return sorted(out, key=lambda r: (r["bars"][0], r["pitch"]))


def _moving_line(section: Section, pedal: int, lo: int, hi: int) -> dict[str, object]:
    """The line of NON-pedal notes across a pedal run (each onset's highest non-pedal pitch): its step
    share, compass, and its longest one-way chromatic (semitone) run."""
    line: list[tuple[int, int]] = []
    for e in section.events:
        others = [p for p in e.pitches if p != pedal]
        if lo <= e.bar <= hi and others:
            line.append((others[-1], e.bar))
    moves = [b[0] - a[0] for a, b in zip(line, line[1:]) if b[0] != a[0]]
    steps = sum(1 for m in moves if abs(m) <= _STEP_MAX)
    best: tuple[int, int] = (0, 0)
    first = 0
    for i in range(1, len(line) + 1):
        continues = (i < len(line) and abs(line[i][0] - line[i - 1][0]) == 1
                     and (i - first < 2 or line[i][0] - line[i - 1][0] == line[i - 1][0] - line[i - 2][0]))
        if continues:
            continue
        if i - first > best[1] - best[0]:
            best = (first, i)
        first = i
    run = line[best[0]:best[1]]
    return {"notes": len(line), "step_share": round(steps / len(moves), 2) if moves else None,
            "low": pitch_name(min(p for p, _ in line)) if line else None,
            "high": pitch_name(max(p for p, _ in line)) if line else None,
            "longest_chromatic_run": ({"notes": len(run), "from": pitch_name(run[0][0]), "to": pitch_name(run[-1][0]),
                                       "bars": [run[0][1], run[-1][1]]} if len(run) >= _SEQ_MIN_LEGS else None)}


def pedal_chains(pedals: list[dict[str, object]]) -> list[dict[str, object]]:
    """The PEDAL tier of sequences: >= `_SEQ_MIN_LEGS` adjacent BASS pedal runs of equal length whose
    pedal pitch moves by one generic step (a figure held over a bass that climbs or falls by unit)."""
    bass = [p for p in pedals if "bass" in str(p["kind"])]
    out: list[dict[str, object]] = []
    consumed: set[int] = set()
    i = 0
    while i < len(bass):
        if i in consumed:
            i += 1
            continue
        chain = [bass[i]]
        while True:
            nxt = [p for p in bass if p["bars"][0] == chain[-1]["bars"][1] + 1
                   and p["bars"][1] - p["bars"][0] == chain[0]["bars"][1] - chain[0]["bars"][0]]
            if not nxt:
                break
            shift = nxt[0]["midi"] - chain[-1]["midi"]
            if shift == 0 or (len(chain) > 1 and generic(shift) != generic(chain[1]["midi"] - chain[0]["midi"])):
                break
            chain.append(nxt[0])
        if len(chain) >= _SEQ_MIN_LEGS:
            consumed |= {bass.index(c) for c in chain}
            shifts = [b["midi"] - a["midi"] for a, b in zip(chain, chain[1:])]
            out.append({"tier": "pedal", "start": f"{chain[0]['bars'][0]}:1",
                        "bars": [chain[0]["bars"][0], chain[-1]["bars"][1]],
                        "leg": None, "leg_bars": str(chain[0]["bars"][1] - chain[0]["bars"][0] + 1),
                        "legs": len(chain), "transposition_semitones": shifts,
                        "generic_step": generic(shifts[0]), "direction": "up" if shifts[0] > 0 else "down",
                        "chromatic": None, "transposition_of": "bass pedal pitch",
                        "pedals": [f"{c['pitch']} {c['bars'][0]}-{c['bars'][1]}" for c in chain]})
        i += 1
    return out


def _lowest(bar_map: dict[Fraction, tuple[int, ...]]) -> tuple[int, set[Fraction]]:
    low = min(chord[0] for chord in bar_map.values())
    return low, {o for o, chord in bar_map.items() if chord[0] == low}


# ------------------------------------------------------------------------------ change points


def change_points(section: Section, passages: list[tuple[int, int, str]],
                  context: dict[str, object]) -> list[dict[str, object]]:
    """Between consecutive stable passages of different class: what sits in the zone between them."""
    out: list[dict[str, object]] = []
    for (a_lo, a_hi, a_cls), (b_lo, b_hi, b_cls) in zip(passages, passages[1:]):
        if a_cls == b_cls:
            continue
        zone = range(a_hi, b_lo + 1)
        mean_a = _mean_top(section, a_hi)
        mean_b = _mean_top(section, b_lo)
        found: list[str] = []
        found += [f"cadence {t} bar {b}" for b, t in context["cadences"] if b in zone]
        found += [f"silence before {s['before']}" for s in context["silences"] if int(s["before"].split(":")[0]) in zone]
        found += [f"stream break {s['at']} ({s['pitches']} {s['ioi']})" for s in context["breaks"]
                  if int(s["at"].split(":")[0]) in zone]
        found += [f"pedal {p['pitch']} {p['bars'][0]}-{p['bars'][1]} starts" for p in context["pedals"]
                  if a_hi < p["bars"][0] <= b_lo]
        found += [f"pedal {p['pitch']} {p['bars'][0]}-{p['bars'][1]} ends" for p in context["pedals"]
                  if a_hi <= p["bars"][1] < b_lo]
        found += [f"sequence {s['bars'][0]}-{s['bars'][1]} starts" for s in context["sequences"]
                  if a_hi < s["bars"][0] <= b_lo]
        found += [f"sequence {s['bars'][0]}-{s['bars'][1]} ends" for s in context["sequences"]
                  if a_hi <= s["bars"][1] < b_lo]
        if abs(mean_b - mean_a) >= _REGISTER_LEAP:
            found.append(f"register leap {mean_b - mean_a:+.1f} st (bar mean top pitch)")
        cur_a = currency([e for e in section.events if e.bar == a_hi])
        cur_b = currency([e for e in section.events if e.bar == b_lo])
        if cur_a != cur_b:
            found.append(f"currency {_fmt(cur_a)} -> {_fmt(cur_b)}")
        out.append({"from": f"{a_cls} {a_lo}-{a_hi}", "to": f"{b_cls} {b_lo}-{b_hi}",
                    "at": found if found else ["nothing detected"]})
    return out


def _mean_top(section: Section, bar: int) -> float:
    tops = [e.top for e in section.events if e.bar == bar]
    return sum(tops) / len(tops)


# ---------------------------------------------------------------------------------- assembly


def measure_section(conn: sqlite3.Connection, number: str, movement: int, grid: MovementGrid,
                    section: Section) -> dict[str, object]:
    units = bar_units(section)
    unit, coverage = section_unit(units, section)
    length = tile_length(section, unit)
    tiles = make_tiles(section, length)
    exact_ids = id_map([t.exact for t in tiles])
    shape_ids = id_map([t.shape for t in tiles])
    contour_ids = id_map([contour_key(t) for t in tiles])
    cur = currency(section.events)
    classes = bar_classes(section)
    passages = stable_passages({b: _FAMILY_OF[c] for b, c in classes.items()})
    seqs = sequences(section)
    cands = sequence_candidates(conn, movement, grid, section)
    rhythm = rhythm_profile(section)
    pedals = pedal_runs(section)
    seqs = sorted(seqs + pedal_chains(pedals), key=lambda q: (q["bars"][0], q["tier"]))
    context = {
        "cadences": [(int(b), str(t)) for b, t in conn.execute(_CADENCE_SQL, (movement,))
                     if section.bar_lo <= int(b) <= section.bar_hi],
        "silences": silences(conn, movement, grid, section),
        "breaks": rhythm["stream_breaks"],
        "pedals": pedals,
        "sequences": seqs,
    }
    engine_counts = Counter(t.engine for t in tiles if t.engine != "held")
    figured = sum(engine_counts.values())
    modal_class = min(engine_counts, key=lambda c: (-engine_counts[c], c))
    return {
        "bars": [section.bar_lo, section.bar_hi], "metre": f"{section.num}/{section.den}",
        "family": number in _CELLO_NUMBERS and section.index == 0,
        "currency": _fmt(cur),
        "unit": {
            "lag_whole_notes": _fmt(unit) if unit is not None else None,
            "currency_notes": int(unit / cur) if unit is not None else None,
            "bars": _fmt(unit / section.bar_len) if unit is not None else None,
            "bar_coverage": round(coverage, 2),
            "none_reason": None if unit is not None else
            f"no sub-bar-or-bar exact period covers {_UNIT_MIN_COVERAGE} of the bars",
        },
        "tile_whole_notes": _fmt(length),
        "bar_periods": {
            "exact": " ".join(f"{u.bar}:{_fmt(u.exact_lag) if u.exact_lag is not None else '-'}" for u in units),
            "shape": " ".join(f"{u.bar}:{_fmt(u.shape_lag) if u.shape_lag is not None else '-'}" for u in units),
        },
        "exact_period_regions": [f"{r.bar_lo}-{r.bar_hi}:{_fmt(r.lag)}" for r in regions_of(units, exact=True)
                                 if r.lag is not None and r.bar_hi > r.bar_lo],
        "figures": {
            "tiles": len(tiles),
            "distinct": {"exact": len(exact_ids), "shape": len(shape_ids), "contour": len(contour_ids)},
            "engine_class_tiles": dict(sorted(engine_counts.items())),
            "held_tiles": sum(1 for t in tiles if t.engine == "held"),
            "modal_class": modal_class,
            "modal_class_share": round(engine_counts[modal_class] / figured, 2),
            "runs": {
                "exact": run_length_stats(runs_of([exact_ids[t.exact] for t in tiles])),
                "shape": run_length_stats(runs_of([shape_ids[t.shape] for t in tiles])),
                "contour": run_length_stats(runs_of([contour_ids[contour_key(t)] for t in tiles])),
                "engine_class": run_length_stats(runs_of([t.engine for t in tiles])),
            },
            "exact_runs_of_2_plus": [f"{tile_pos(section, tiles, r.first)}x{r.last - r.first + 1}:E{r.value}"
                                     for r in runs_of([exact_ids[t.exact] for t in tiles]) if r.last > r.first],
            "bar_class_strip": texture_strip(classes, context["pedals"]),
            "bar_family_shares": _shares(Counter(_FAMILY_OF[c] for c in classes.values())),
            "bars_under_a_pedal_share": round(len({b for q in pedals for b in range(q["bars"][0], q["bars"][1] + 1)})
                                              / len(classes), 2),
            "bars_in_a_sequence_share": {tier: round(len({b for q in seqs if q["tier"] == tier
                                                          for b in range(q["bars"][0], q["bars"][1] + 1)})
                                                     / len(classes), 2)
                                         for tier in ("interval", "shape", "pedal")},
            "stable_family_passages": [f"{lo}-{hi}:{c}" for lo, hi, c in passages],
            "change_points": change_points(section, passages, context),
            "refit": refit_census(section, tiles),
            "catalogue": _catalogue(section, tiles, exact_ids, shape_ids, contour_ids),
            "tiles_list": [f"{tile_pos(section, tiles, i)} E{exact_ids[t.exact]} S{shape_ids[t.shape]} "
                           f"C{contour_ids[contour_key(t)]} {t.engine} "
                           f"{pitch_name(t.events[0].top) if t.events else '-'}"
                           for i, t in enumerate(tiles)],
        },
        "pedals": context["pedals"],
        "sequences": seqs,
        "tsequencecand": candidate_agreement(seqs, cands),
        "returns": returns(section),
        "rhythm": rhythm,
        "silences": context["silences"],
        "cadence_rows": [f"{b}:{t}" for b, t in context["cadences"]],
    }


def _shares(counts: Counter) -> dict[str, float]:
    total = sum(counts.values())
    return {k: round(counts[k] / total, 2) for k in sorted(counts)}


def _catalogue(section: Section, tiles: tuple[Tile, ...], exact_ids: dict, shape_ids: dict,
               contour_ids: dict) -> list[dict[str, object]]:
    """One row per exact figure: count, where, rhythm, intervals, contour, class, its shape id."""
    rows: dict[int, dict[str, object]] = {}
    for i, t in enumerate(tiles):
        eid = exact_ids[t.exact]
        if eid not in rows:
            rows[eid] = {"id": f"E{eid}", "shape": f"S{shape_ids[t.shape]}",
                         "contour_id": f"C{contour_ids[contour_key(t)]}", "count": 0, "at": [],
                         "onsets": [_fmt(e.onset - t.start) for e in t.events],
                         "rhythm": [_fmt(d) for d in t.rhythm],
                         "chords": [len(e.pitches) for e in t.events],
                         "intervals": list(t.intervals), "contour": t.contour, "engine": t.engine,
                         "first_pitch": pitch_name(t.events[0].top) if t.events else None}
        rows[eid]["count"] += 1
        rows[eid]["at"].append(tile_pos(section, tiles, i))
    return [rows[k] for k in sorted(rows)]


def claim_pairs(section: Section, pairs: tuple[tuple[int, int], ...]) -> list[dict[str, object]]:
    """Unshifted and best-shift similarity of claimed equal bars, and the restatement class at the better
    of the two shifts (unshifted on a tie)."""
    maps = bar_maps(section)
    rhythms = bar_rhythms(section)
    out = []
    for i, j in pairs:
        if not (section.bar_lo <= i <= section.bar_hi and section.bar_lo <= j <= section.bar_hi):
            continue
        shift = best_shift(maps[i], maps[j])
        unshifted = similarity(maps[i], maps[j], 0)
        shifted = similarity(maps[i], maps[j], shift)
        out.append({"bars": [i, j], "similarity_at_shift_0": round(unshifted, 2),
                    "best_shift": shift, "at_best_shift": round(shifted, 2),
                    "class": restatement_class(maps, rhythms, i, j, 0 if unshifted >= shifted else shift)})
    return out


def measure_movement(conn: sqlite3.Connection, number: str, movement: int) -> dict[str, object]:
    grid, sections = load_sections(conn, movement)
    measured = [measure_section(conn, number, movement, grid, s) for s in sections]
    claims = [c for s in sections for c in claim_pairs(s, _CLAIM_BAR_PAIRS.get(number, ()))]
    return {"movement": movement, "comparator": number in _COMPARATOR_NUMBERS,
            "sections": measured, "claimed_equal_bars": claims}


def summary_rows(doc: dict[str, object]) -> list[dict[str, object]]:
    rows = []
    for number, mv in doc["movements"].items():
        for sec in mv["sections"]:
            fig = sec["figures"]
            ret = sec["returns"]
            rows.append({
                "work": f"BWV {number}", "bars": f"{sec['bars'][0]}-{sec['bars'][1]}", "metre": sec["metre"],
                "family": sec["family"], "currency": sec["currency"],
                "unit_currency_notes": sec["unit"]["currency_notes"], "unit_bars": sec["unit"]["bars"],
                "unit_bar_coverage": sec["unit"]["bar_coverage"],
                "tiles": fig["tiles"], "distinct_exact": fig["distinct"]["exact"],
                "distinct_shape": fig["distinct"]["shape"], "distinct_contour": fig["distinct"]["contour"],
                "exact_share_distinct": round(fig["distinct"]["exact"] / fig["tiles"], 2),
                "modal_class": fig["modal_class"], "modal_class_share": fig["modal_class_share"],
                "max_exact_run": fig["runs"]["exact"]["max"], "max_shape_run": fig["runs"]["shape"]["max"],
                "refit_kinds": fig["refit"]["refit_kinds"],
                "bar_family_shares": fig["bar_family_shares"], "bars_under_a_pedal_share": fig["bars_under_a_pedal_share"],
                "bars_in_a_sequence_share": fig["bars_in_a_sequence_share"],
                "sequences": len(sec["sequences"]), "passage_returns": len(ret["passage_returns"]),
                "passage_returns_by_class": dict(ret["counts_by_class"]["passage_returns"]),
                "echo_pairs": len(ret["echo_pairs"]), "echo_pairs_by_class": dict(ret["counts_by_class"]["echo_pairs"]),
                "partial_echo_pairs": len(ret["partial_echo_pairs"]),
                "silences": len(sec["silences"]), "fast_runs": len(sec["rhythm"]["fast_runs"]),
                "scale_runs": len(sec["rhythm"]["scale_runs"]), "step_oscillations": len(sec["rhythm"]["step_oscillations"]),
            })
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Mine the cello preludes' figures, sequences and returns.")
    parser.add_argument("--db", required=True, help="path to canonical.db (opened read-only)")
    parser.add_argument("--out", default=str(_OUT), help="output YAML path")
    args = parser.parse_args()
    conn = open_ro(args.db)
    ids = resolve_slice(conn, _CELLO_NUMBERS + _COMPARATOR_NUMBERS)
    doc: dict[str, object] = {
        "meta": {
            "measure": "M4 figures, sequences and returns of the solo-cello preludes",
            "tool": "tools/research/mine_cello_prelude_figures.py",
            "slice": {"catalog": _CATALOG, "catalog_numbers": list(_CELLO_NUMBERS),
                      "comparator_numbers": list(_COMPARATOR_NUMBERS), "ordinal": _ORDINAL,
                      "preferred": True, "query": " ".join(_SLICE_SQL.split())},
            "movement_ids": dict(ids),
            "corpus": to_json(stamp_of(conn, args.db)),
            "thresholds": {"unit_share": _UNIT_SHARE, "unit_min_coverage": _UNIT_MIN_COVERAGE,
                           "sequence_interval_share": _SEQ_INTERVAL_SHARE, "sequence_min_legs": _SEQ_MIN_LEGS,
                           "return_share": _RETURN_SHARE, "partial_share": _PARTIAL_SHARE,
                           "silence_min_whole_notes": _fmt(_SILENCE_MIN), "stream_break_factor": _BREAK_FACTOR,
                           "drone_share": _DRONE_SHARE, "stable_class_bars": _STABLE_BARS},
            "notes": [
                "Bars are 1-based; positions are bar.beat with beat in denominator units.",
                "family=false marks the comparator and every section after a metre change (BWV 1011's 3/8 fugue).",
                "Exact figure identity is transposition-invariant (intervals + rhythm), as the task defines it.",
                "tile_list rows: position, exact id, shape id, contour id, engine class, first top pitch.",
                "Restatements (returns, echoes, bar-1 recurrences, claimed pairs) carry a class: literal (same "
                "onsets, durations and pitches, same octave), octave (the same up to a whole-octave shift), "
                "transposed (the same up to another shift), near (similarity >= return_share, not exact), "
                "partial (>= partial_share). Only literal means the same notes.",
            ],
        },
        "movements": {number: measure_movement(conn, number, movement) for number, movement in ids.items()},
    }
    doc["summary"] = summary_rows(doc)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    header = ("# Cello-prelude measurement M4 -- figures, sequences, returns. Generated by\n"
              "# tools/research/mine_cello_prelude_figures.py; do not hand-edit. Method: the tool's docstring.\n")
    out.write_text(header + yaml.safe_dump(doc, sort_keys=False, width=100000, allow_unicode=False),
                   encoding="utf-8")
    for row in doc["summary"]:
        print(" | ".join(f"{k}={v}" for k, v in row.items()))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
