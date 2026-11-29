# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The countersubject SPAN law's data: Bach's countersubject spans, read and drawn from
(counterpoint_solver_legal_set.md sec 20).

The span of a line is its diatonic compass over the statement, `max(pitch level) - min(pitch level)`.
Measured over the imitative expositions of the inventions, sinfonias and WTC fugues
(`tools/research/mine_countersubject_span.py` -> `data/mined/_corpus/countersubject_span.yaml`, its
`span_draw` section: one `[notes, span]` pair per countersubject line, grouped in classes by subject
length), a countersubject spans at most the widest line of its length class, and most span far less.
Two readers take it:

 * every maker of a countersubject DRAWS the bound its line must keep (`draw_span_bound`) -- the solved
   CS1 and CS2 (`solve_complex`, `solve_layered`) and the constructed line countersubject
   (`cs_build_compose`). Drawn per line, as the countersubject's rhythm is (`rhythm_draw`), because a
   maximised objective drives a line to whatever bound it is given: one fixed bound would pile every line
   at it, where the draw gives the library Bach's spread. The draw is CONDITIONED on the line's note
   count, because Bach's spans are: his one- and two-step countersubjects are sparse three-to-five-note
   lines, and an unconditioned draw would hand a busy eight-note line a two-step compass -- a drone. The
   class's lines are split by rank into note-count terciles; the line draws the span of a Bach line from
   the tercile its own note count falls in (the nearest tercile when it falls between or beyond them);
 * the sweep gates refuse a countersubject wider than the class CEILING (`span_ceiling`), the widest line
   of the class -- the same data, so the gate and the draw cannot disagree.

A class holds the windows whose subject length L lies in (previous class, `length_bars`]; a frame of n bars
reads the smallest class with `length_bars >= n`. Defensive throughout, because this is external data: a
missing file or section, a class out of order, a line that is not a pair of a positive note count and a
non-negative span, a class too small to split in three, or a count that disagrees with its lines REFUSES
with the fix named. There is no fallback bound.
"""
import random
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import yaml

from common.constants import MINED_DIR

SPAN_TABLE_PATH: Path = MINED_DIR / "_corpus" / "countersubject_span.yaml"
_SECTION: str = "span_draw"
# The note-count groups a class is split into by rank: sparse, middling, busy.
_TERCILES: int = 3
_REGENERATE: str = ("regenerate it with `python tools/research/mine_countersubject_span.py --db <main checkout>/corpus/"
                    "canonical.db` (the corpus is gitignored and lives in the main checkout only)")


@dataclass(frozen=True)
class SpanLine:
    """One Bach countersubject line: its attack count and diatonic span over the subject's length."""

    notes: int
    span: int


@dataclass(frozen=True)
class SpanClass:
    """Bach's countersubject lines for subjects up to *length_bars* long, ascending by (notes, span)."""

    length_bars: int
    lines: tuple[SpanLine, ...]


def _count(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _class(raw: object, *, path: Path, index: int) -> SpanClass:
    where: str = f"{path} `{_SECTION}.classes[{index}]`"
    assert isinstance(raw, dict) and {"length_bars", "n", "lines"} <= set(raw), (
        f"{where} must hold `length_bars`, `n` and `lines`, got {raw!r}; {_REGENERATE}")
    length: object = raw["length_bars"]
    assert _count(length) and length > 0, f"{where}.length_bars must be a positive integer, got {length!r}"
    rows: object = raw["lines"]
    assert isinstance(rows, list) and len(rows) >= _TERCILES, (
        f"{where}.lines must list at least {_TERCILES} [notes, span] lines to split in terciles, got {rows!r}; "
        f"{_REGENERATE}")
    for row in rows:
        assert (isinstance(row, list) and len(row) == 2 and _count(row[0]) and row[0] > 0
                and _count(row[1]) and row[1] >= 0), (
            f"{where}.lines holds {row!r}: a line is [notes, span], a positive note count and a non-negative "
            f"diatonic span; {_REGENERATE}")
    assert raw["n"] == len(rows), f"{where} states n = {raw['n']!r} but lists {len(rows)} lines; {_REGENERATE}"
    lines: tuple[SpanLine, ...] = tuple(SpanLine(notes=r[0], span=r[1]) for r in rows)
    assert list(lines) == sorted(lines, key=lambda line: (line.notes, line.span)), (
        f"{where}.lines must ascend by (notes, span); {_REGENERATE}")
    return SpanClass(length_bars=length, lines=lines)


@lru_cache(maxsize=4)
def span_classes(path: Path = SPAN_TABLE_PATH) -> tuple[SpanClass, ...]:
    """The mined span classes in ascending `length_bars`, validated once per path, or a refusal naming the mine."""
    assert path.is_file(), f"missing {path}; the countersubject span law draws from it -- {_REGENERATE}"
    doc: object = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
    assert isinstance(doc, dict) and isinstance(doc.get(_SECTION), dict), (
        f"{path} has no `{_SECTION}` mapping; {_REGENERATE}")
    raw_classes: object = doc[_SECTION].get("classes")
    assert isinstance(raw_classes, list) and raw_classes, (
        f"{path} `{_SECTION}.classes` must be a non-empty list, got {raw_classes!r}; {_REGENERATE}")
    classes: tuple[SpanClass, ...] = tuple(
        _class(raw, path=path, index=i) for i, raw in enumerate(raw_classes))
    lengths: list[int] = [c.length_bars for c in classes]
    assert lengths == sorted(set(lengths)), (
        f"{path} `{_SECTION}.classes` must ascend strictly by length_bars, got {lengths}; {_REGENERATE}")
    return classes


def span_class(n_bars: int, path: Path = SPAN_TABLE_PATH) -> SpanClass:
    """The class a subject of *n_bars* reads: the shortest whose `length_bars` reaches it."""
    assert _count(n_bars) and n_bars > 0, f"a subject spans a positive whole number of bars, got {n_bars!r}"
    fitting: list[SpanClass] = [c for c in span_classes(path) if c.length_bars >= n_bars]
    assert fitting, (
        f"no countersubject span class reaches a {n_bars}-bar subject in {path} (longest: "
        f"{span_classes(path)[-1].length_bars} bars); mine a longer class before sweeping this frame")
    return fitting[0]


def span_ceiling(n_bars: int, path: Path = SPAN_TABLE_PATH) -> int:
    """The widest countersubject span Bach wrote over a subject of this length: the gates' hard bound."""
    return max(line.span for line in span_class(n_bars, path).lines)


def _terciles(lines: tuple[SpanLine, ...]) -> list[tuple[SpanLine, ...]]:
    """The class's lines in three rank groups of (near) equal size, sparse to busy."""
    size: int = len(lines)
    return [lines[g * size // _TERCILES:(g + 1) * size // _TERCILES] for g in range(_TERCILES)]


def span_pool(*, n_bars: int, notes: int, path: Path = SPAN_TABLE_PATH) -> tuple[SpanLine, ...]:
    """The Bach lines a countersubject of *notes* attacks draws its span from: the tercile(s) of its length class
    whose note-count range holds *notes*, or, when none does, the tercile(s) nearest it."""
    assert _count(notes) and notes > 0, f"a countersubject has a positive attack count, got {notes!r}"
    groups: list[tuple[SpanLine, ...]] = _terciles(span_class(n_bars, path).lines)
    distance: list[int] = [max(group[0].notes - notes, notes - group[-1].notes, 0) for group in groups]
    nearest: int = min(distance)
    return tuple(line for group, d in zip(groups, distance) if d == nearest for line in group)


def draw_span_bound(*, rng: random.Random, n_bars: int, notes: int, path: Path = SPAN_TABLE_PATH) -> int:
    """One countersubject's span bound: the span of a Bach countersubject of like density, over a subject of this
    length. Deterministic in *rng*."""
    return rng.choice(span_pool(n_bars=n_bars, notes=notes, path=path)).span
