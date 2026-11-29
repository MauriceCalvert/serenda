# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The LIBRARY's head source: J.S. Bach's opening heads read voice-faithfully (subject_quality_first.md P3;
operator rulings R2, R3 and Q1, 2026-09-29).

Loads data/mined/_corpus/subject_heads.yaml (tools/research/mine_subject_openings.py), whose `heads[n]` rows are the
JOINT distribution of the heads of n = 3..6 notes: one row per (shape, rhythm, selection, start,
chromatic_unison) -- `start` is where Bach's opening began in its bar (downbeat / beat / half_beat / finer) --
so a shape and the rhythm it was played on stay one gesture, and every filter below is one line over rows.
Two populations are read from it, and they differ on purpose:

- THE POPULATION (Q1): rows whose `selection` is in LIBRARY_HEAD_SELECTIONS -- the imitative and one-part
  openings. The melody rows (dance, aria and chorale incipits) stay in the table as labelled provenance and
  are never read. R3: `library_prior` is Bach's class shares over EVERY head of this population, counted
  before the repeat cap (the correction of 2026-09-29 to the design's decision 9), by corpus_prior's own
  pooled formula (gesture_class.prior_of).
- THE DRAWABLE HEADS (R2): the population's rows with at most LIBRARY_LINE_RESTRIKE_MAX pitch-level repeats
  and no same-letter chromatic pair (a semitone Bach wrote that the diatonic composer would sound as a
  re-strike). The cap chooses which SHAPES a class may draw, never the class's share: hammer keeps Bach's
  share and draws only its one-repeat shapes. Shapes and rhythms are both served from these rows, so a head
  rhythm is one Bach played on an admitted head; a rhythm with an irregular value is dropped at the draw.
- THE DRAWABLE RHYTHMS: of the drawable heads, only those Bach STARTED ON A BEAT (`start` in
  LIBRARY_RHYTHM_STARTS: the downbeat or a later beat) lend their rhythm. The library seats every head on
  its frame's downbeat, and a rhythm Bach played from a pickup, seated there, displaces the metre: measured
  2026-09-29, Bach's own heads seated at 0 keep their notes on the grid 97-98% of the time, while library
  heads drawn with pickup rhythms, seated at 0, put an 8th-or-longer note on an odd 16th in 20.8% of heads
  under the distinctive policy (2-bar) and 4.7% under the corpus policy (1-bar), and in 6.5% / 2.2% once
  drawn from on-beat heads only (6,000 draws each, the default window). ONLY the rhythms are filtered: the
  SHAPE vocabulary and `library_prior` stay R2's full vocabulary (no ruling cuts shapes by where they
  started).

Every row is checked on load: its class must be `classify(shape)` and its repeats the shape's own count, or
the load throws naming the regenerate command. The canons never read this module: their head source is
subject_geometry.yaml's head_source (gesture_source), unchanged.
"""
from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

import yaml

from common.constants import (
    HEAD_SELECTIONS, HEAD_START_BEAT, HEAD_START_DOWNBEAT, HEAD_STARTS, LIBRARY_HEAD_SELECTIONS,
    LIBRARY_LINE_RESTRIKE_MAX, MINED_DIR, NOTE_VALUE_IRREGULAR)
from counterpoint.gesture_class import class_weights_over, prior_of, schedule_over
from counterpoint.gesture_source import classify
from counterpoint.head import HEAD_MAX_NOTES
from counterpoint.line_restrikes import restrikes
from theory.sg_constants import KM_MIN_NOTES

# The head note counts the table holds and the library draws: the kopfmotiv floor to the head ceiling.
HEAD_LENGTHS: range = range(KM_MIN_NOTES, HEAD_MAX_NOTES + 1)
_TABLE: Path = MINED_DIR / "_corpus" / "subject_heads.yaml"
_REGENERATE: str = (
    r"regenerate it: .venv\Scripts\python.exe tools\research\mine_subject_openings.py "
    r"--db <main checkout>\corpus\canonical.db")

# The head starts whose rhythms the library draws: ON A BEAT, because it seats every head on the downbeat.
LIBRARY_RHYTHM_STARTS: tuple[str, ...] = (HEAD_START_DOWNBEAT, HEAD_START_BEAT)

_FIELDS: frozenset[str] = frozenset(
    {"shape", "rhythm", "selection", "class", "repeats", "chromatic_unison", "start", "count"})
_Shape = tuple[int, ...]
_Rhythm = tuple[Fraction, ...]


@dataclass(frozen=True)
class HeadRow:
    """One row of the joint head table: this many heads of this shape, rhythm and selection."""
    shape: _Shape
    rhythm: tuple[str, ...]     # note-value class names (analysis.device.note_value_class)
    selection: str
    cls: str
    repeats: int                # pitch-level zeros: what the diatonic composer sounds as a re-strike
    chromatic_unison: bool      # a same-letter chromatic pair (one of those zeros is a semitone)
    start: str                  # where Bach's opening started in its bar: one of HEAD_STARTS
    count: int


def in_population(row: HeadRow) -> bool:
    """Q1: the row is an imitative or a one-part opening's head."""
    return row.selection in LIBRARY_HEAD_SELECTIONS


def drawable(row: HeadRow) -> bool:
    """R2: a population head with at most LIBRARY_LINE_RESTRIKE_MAX repeats and no chromatic pair."""
    return in_population(row) and row.repeats <= LIBRARY_LINE_RESTRIKE_MAX and not row.chromatic_unison


def lends_rhythm(row: HeadRow) -> bool:
    """A drawable head Bach started on a beat: its rhythm may be drawn (its shape is drawn either way)."""
    return drawable(row) and row.start in LIBRARY_RHYTHM_STARTS


def _row(raw: Mapping, n: int, where: Path) -> HeadRow:
    """One raw row, checked against the rules the miner wrote it by."""
    assert isinstance(raw, Mapping) and set(raw) == _FIELDS and isinstance(raw["chromatic_unison"], bool), (
        f"{where}: heads[{n}] row {raw!r} is not a mapping of exactly {sorted(_FIELDS)} with a boolean "
        f"chromatic_unison; {_REGENERATE}")
    row = HeadRow(shape=tuple(int(x) for x in raw["shape"]), rhythm=tuple(str(x) for x in raw["rhythm"]),
                  selection=str(raw["selection"]), cls=str(raw["class"]), repeats=int(raw["repeats"]),
                  chromatic_unison=bool(raw["chromatic_unison"]), start=str(raw["start"]), count=int(raw["count"]))
    assert len(row.shape) == n == len(row.rhythm) and row.shape[0] == 0 and row.count > 0, (
        f"{where}: heads[{n}] row {dict(raw)} is not an {n}-note head from level 0 with a positive count; "
        f"{_REGENERATE}")
    assert row.selection in HEAD_SELECTIONS and row.cls == classify(row.shape) and row.start in HEAD_STARTS, (
        f"{where}: heads[{n}] row {dict(raw)} has selection {row.selection!r}, class {row.cls!r} or start "
        f"{row.start!r}, not one of {list(HEAD_SELECTIONS)}, classify(shape) = {classify(row.shape)!r} and one "
        f"of {list(HEAD_STARTS)}; {_REGENERATE}")
    assert row.repeats == restrikes(row.shape, None) and (row.repeats > 0 or not row.chromatic_unison), (
        f"{where}: heads[{n}] row {dict(raw)} counts {row.repeats} repeats, its shape "
        f"{restrikes(row.shape, None)}, and a chromatic pair is one of them; {_REGENERATE}")
    return row


def read_table(path: Path) -> dict[int, tuple[HeadRow, ...]]:
    """The checked joint head table at *path*, by head note count."""
    assert path.is_file(), f"missing {path}; {_REGENERATE}"
    heads = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader).get("heads")   # libyaml: same YAML, far faster
    assert heads and all(n in heads for n in HEAD_LENGTHS), (
        f"{path} has no heads table for every n in {list(HEAD_LENGTHS)}; {_REGENERATE}")
    return {n: tuple(_row(raw, n, path) for raw in heads[n]) for n in HEAD_LENGTHS}


def _tally(pairs: Iterable[tuple[tuple, int]]) -> tuple[tuple[tuple, int], ...]:
    """Counts summed per key, ordered by count descending, then key."""
    counts: Counter = Counter()
    for key, count in pairs:
        counts[key] += count
    return tuple(sorted(counts.items(), key=lambda kc: (-kc[1], kc[0])))


def shapes_over(table: Mapping[int, tuple[HeadRow, ...]], *,
                admitted: bool) -> dict[int, tuple[tuple[_Shape, int], ...]]:
    """Per n, (shape, count) over the drawable heads (*admitted*) or over the whole population."""
    keep = drawable if admitted else in_population
    return {n: _tally((row.shape, row.count) for row in rows if keep(row)) for n, rows in table.items()}


def rhythms_over(table: Mapping[int, tuple[HeadRow, ...]]) -> dict[int, tuple[tuple[_Rhythm, int], ...]]:
    """Per n, every regular rhythm of the drawable heads Bach started on a beat, with its count (an irregular
    value dropped; a head started off the beat keeps its shape in the draw and lends no rhythm)."""
    return {n: _tally((tuple(Fraction(v) for v in row.rhythm), row.count) for row in rows
                      if lends_rhythm(row) and NOTE_VALUE_IRREGULAR not in row.rhythm)
            for n, rows in table.items()}


@lru_cache(maxsize=1)
def _committed() -> dict[int, tuple[HeadRow, ...]]:
    return read_table(_TABLE)


@lru_cache(maxsize=1)
def library_shapes_by_count() -> dict[int, tuple[tuple[_Shape, int], ...]]:
    """Per n, the drawable (shape, Bach count) pairs, count descending."""
    return shapes_over(_committed(), admitted=True)


@lru_cache(maxsize=1)
def library_weighted_rhythms_by_count() -> dict[int, tuple[tuple[_Rhythm, int], ...]]:
    """Per n, every regular rhythm of the drawable heads Bach started on a beat, with its Bach count, uniform
    ones included."""
    return rhythms_over(_committed())


@lru_cache(maxsize=1)
def library_rhythms_by_count() -> dict[int, tuple[_Rhythm, ...]]:
    """Per n, the DISTINCTIVE (non-uniform) rhythms of the drawable heads Bach started on a beat, count
    descending."""
    return {n: tuple(r for r, _ in pairs if len(set(r)) > 1)
            for n, pairs in library_weighted_rhythms_by_count().items()}


@lru_cache(maxsize=1)
def library_prior() -> dict[str, float]:
    """R3: Bach's head-class shares over every head of the population, before the repeat cap."""
    return prior_of(shapes_over(_committed(), admitted=False))


def library_schedule(n: int, archetype: str) -> list[str]:
    """The library's class schedule of length *n*: the Hamilton quota of `library_prior` under
    *archetype*'s bias, spread evenly (gesture_class.schedule_over)."""
    return schedule_over(n, class_weights_over(library_prior(), archetype))
