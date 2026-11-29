"""The SOURCES a slice's line is gated against: every movement its rules cite, read by catalogue triple, with roots.

A slice's sources are every movement named in a `witnesses:` value of its rule files plus its population's
`form` and `idiom` lists (`docs/Tier3_Design/cello_prelude_passage.md` S7.8), so the gate is automatic: each
witness of each record the piece sounds is compared. They are loaded READ-ONLY from `canonical.db` by
catalogue triple, never by a stored id (a roster rebuild reassigns ids), every actuator merged into one line.

ROOTS are the hand (BWV 1007-1009) and machine-read (1010-1012, 1011's intro only) downbeat grid that
`data/mined/cello_preludes/chains.yaml` publishes. The grid itself lives in its miner,
`tools/research/mine_cello_prelude_chains.py`, and is imported, never copied: `root_grid` takes the miner's table and
the published file and asserts the two agree on every source's position count. `load_source` then asserts
that the bars the grid covers are, exactly, one metre segment of the movement in TODAY's corpus (Chaz fix 9):
a grid measured on another corpus generation addresses other bars, and no root is trusted until it is
re-mined. A source, or a bar, the grid does not read has no root (None), and the gate fails closed on it.
"""
from __future__ import annotations

import os
import re
import sqlite3
from collections.abc import Iterator, Mapping
from dataclasses import dataclass

import yaml

from analysis.anticopy.anticopy_line import Line, line_of
from analysis.io.canonical_grid import MovementGrid, movement_grid
from analysis.io.canonical_stream import raw_streams
from common.constants import _ROOT, KEY_PC
from corpus.tools.canonical.quantise_rebar import bar_and_beat

_MOVEMENT = re.compile(r"^(BWV) (\d+)/(\d+)\b")
_WITNESSES = "witnesses"
_POPULATION = "_population.yaml"
_LAYERS = ("form", "idiom")
_DOWNBEAT = 1
_SEPARATORS = ("/", "\\")


@dataclass(frozen=True)
class Source:
    """One source movement: its line and the downbeat root pitch class of each bar, None where no grid reads it."""
    name: str
    line: Line
    roots: tuple[int | None, ...]


@dataclass(frozen=True)
class RootGrid:
    """Per source name, its chord changes as ((bar, beat), root pitch class), and the (first, last) bars the grid
    covers, as chains.yaml publishes them. A bar's root is the latest change at or before its downbeat."""
    changes: Mapping[str, tuple[tuple[tuple[int, int], int], ...]]
    spans: Mapping[str, tuple[int, int]]


def movement_name(text: str) -> str:
    """`BWV 1006/1`, from a witness or population entry that begins with a movement (`BWV 1006/1 bars 3-7`)."""
    match = _MOVEMENT.match(text) if isinstance(text, str) else None
    assert match, f"{text!r} names no movement; a witness or population entry begins like 'BWV 1006/1'"
    return f"{match.group(1)} {int(match.group(2))}/{int(match.group(3))}"


def _witnesses(node: object) -> Iterator[str]:
    """Every entry of every `witnesses:` list, at any depth of a rule file."""
    if isinstance(node, list):
        for item in node:
            yield from _witnesses(item)
        return
    if not isinstance(node, dict):
        return
    for key, value in node.items():
        if key != _WITNESSES:
            yield from _witnesses(value)
            continue
        assert isinstance(value, list) and all(isinstance(v, str) for v in value), (
            f"a `witnesses:` value must be a list of movement strings, not {value!r}")
        yield from value


def _yaml(path: str) -> object:
    with open(path, encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def sources_in(root: str) -> tuple[str, ...]:
    """Every movement the rule files in `root` cite as a witness, plus its population's form and idiom, sorted."""
    found = {movement_name(w) for name in sorted(os.listdir(root)) if name.endswith(".yaml")
             for w in _witnesses(_yaml(os.path.join(root, name)))}
    population = _yaml(os.path.join(root, _POPULATION))
    layers = population.get("population") if isinstance(population, dict) else None
    assert isinstance(layers, dict) and all(isinstance(layers.get(k), list) for k in _LAYERS), (
        f"{os.path.join(root, _POPULATION)} must list the population's {_LAYERS}; the gate compares against both")
    found.update(movement_name(m) for layer in _LAYERS for m in layers[layer])
    return tuple(sorted(found))


def slice_sources(*, slice_name: str) -> tuple[str, ...]:
    """The sources of the slice a genre names, `data/grammars/<slice>/`: the name refused unless it is one plain path
    component (a separator of either kind, `.` or `..` would leave the grammars directory)."""
    assert slice_name and not any(sep in slice_name for sep in _SEPARATORS) and slice_name not in (".", ".."), (
        f"the slice {slice_name!r} (a genre's plan_models) must be a plain directory name")
    return sources_in(os.path.join(_ROOT, "data", "grammars", slice_name))


def _position(where: str) -> tuple[int, int]:
    bar, _dot, beat = where.partition(".")
    assert bar.isdigit() and beat.isdigit(), f"a root position is 'bar.beat', not {where!r}"
    return int(bar), int(beat)


def root_grid(*, tables: Mapping[str, tuple[tuple[str, str, str | None], ...]], chains: dict) -> RootGrid:
    """The grid chains.yaml publishes, from its miner's `tables` ({number: ((bar.beat, root, alternative), ...)}),
    each source's position count asserted equal to the one chains.yaml published."""
    meta, parts = chains["meta"], chains["parts"]
    catalog, ordinal = meta["slice"]["catalog"], meta["slice"]["ordinal"]
    published = {**chains["validation"]["hand_roots"], **chains["validation"]["read_roots"]}
    changes: dict[str, tuple[tuple[tuple[int, int], int], ...]] = {}
    spans: dict[str, tuple[int, int]] = {}
    for number in meta["slice"]["numbers"]:
        label = meta["part_labels"][f"{catalog} {number}"]
        rows = tables[number]
        assert len(rows) == published[label]["positions"], (
            f"{label}: chains.yaml publishes {published[label]['positions']} root positions but the miner's table "
            f"holds {len(rows)}; regenerate chains.yaml from that table before the gate reads a root")
        name = f"{catalog} {number}/{ordinal}"
        changes[name] = tuple((_position(where), KEY_PC[root]) for where, root, _alternative in rows)
        spans[name] = (int(parts[label]["bars"][0]), int(parts[label]["bars"][-1]))
    return RootGrid(changes=changes, spans=spans)


def _segments(grid: MovementGrid, last_bar: int) -> tuple[tuple[int, int], ...]:
    """(first, last) bar of each metre segment of the movement in today's corpus."""
    starts = [segment.bars_before + 1 for segment in grid.metre.segments]
    return tuple(zip(starts, [start - 1 for start in starts[1:]] + [last_bar]))


def _roots(*, name: str, grid: RootGrid, segments: tuple[tuple[int, int], ...]) -> tuple[int | None, ...]:
    bars = segments[-1][1]
    if name not in grid.spans:
        return (None,) * bars
    first, last = grid.spans[name]
    assert (first, last) in segments, (
        f"{name}: chains.yaml publishes its roots over bars {first}-{last}, but today's canonical.db bars the "
        f"movement {segments}; the grid addresses other bars now -- re-mine chains.yaml "
        f"(tools/research/mine_cello_prelude_chains.py) before the gate trusts a root")
    return tuple(max((c for c in grid.changes[name] if c[0] <= (bar, _DOWNBEAT)), default=(None, None))[1]
                 if first <= bar <= last else None for bar in range(1, bars + 1))


def load_source(conn: sqlite3.Connection, *, name: str, grid: RootGrid) -> Source:
    """One source, read-only by catalogue triple: its merged line and its downbeat roots."""
    match = _MOVEMENT.match(name)
    assert match and movement_name(name) == name, f"{name!r} is not a movement name like 'BWV 1006/1'"
    rows = conn.execute("SELECT ID FROM vMovement WHERE catalog = ? AND catalog_number = ? AND ordinal = ?",
                        (match.group(1), match.group(2), int(match.group(3)))).fetchall()
    assert len(rows) == 1, f"{name}: canonical.db holds {len(rows)} preferred movements for it, not one"
    movement = int(rows[0][0])
    metre_grid = movement_grid(conn, movement)
    line = line_of((bar_and_beat(offset=note.onset, metre=metre_grid.metre)[0], note.onset, note.pitch)
                   for stream in raw_streams(conn, movement, grid=metre_grid).values() for note in stream)
    return Source(name=name, line=line, roots=_roots(name=name, grid=grid,
                                                    segments=_segments(metre_grid, len(line.bars))))
