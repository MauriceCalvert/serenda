"""The suite-split table (`cello_suite_split.yaml`): read, validated, and named (#0461).

A whole-suite source file is cut into one corpus source per movement. The table is external
data that decides which notes enter the corpus, so it is read defensively: every field is
typed, the ordinals run 1..n, and a suite's segments plus its removed ranges must cover its
file from tick 0 exactly once -- a gap or an overlap would drop or duplicate notes silently.
A movement may also carry the two repairs of `suite_split_repair` (seams, dropped metres),
which edit what the source SAYS and so oblige it to carry a `repair` text.

The output name follows the source folder's convention (`<Work> No.N in <Key>_BWVnnnn - M.Title`)
with a `(split)` tag before the separator: the filename parser strips a parenthetical there,
and the tag keeps a split file from sharing a path with an older source of the same movement.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

import yaml

from corpus.tools.suite_split_repair import Seam, parse_dropped_metres, parse_seams

_TITLE = re.compile(r"^[A-Za-z][A-Za-z ]*[A-Za-z0-9]$")
_KEY_TOKEN = re.compile(r"^[A-G](b|#)?$")
_SOURCE = re.compile(r"^bwv\d{4}\.mid$")
_PATH_PARTS = ("/", "\\")
_RELATIVE_PARTS = (".", "..")


@dataclass(frozen=True)
class SplitMovement:
    ordinal: int
    title: str
    pickup: int                              # source ticks of upbeat before bar 1's downbeat
    segments: tuple[tuple[int, int], ...]    # source ticks [start, end), in playback order
    repair: str                              # '' for a movement copied as one range
    seams: tuple[Seam, ...] = ()             # (entry tick, shift) per off-grid section entry
    dropped_metres: tuple[int, ...] = ()     # source ticks of time signatures the movement drops


@dataclass(frozen=True)
class SplitSuite:
    source: str                              # basename in the source folder
    work: str                                # the folder's work label, e.g. 'Cello Suite'
    bwv: int
    number: int
    key_token: str
    removed: tuple[tuple[int, int], ...]
    movements: tuple[SplitMovement, ...]


def _component(value: object, pattern: re.Pattern[str], field: str) -> str:
    """A string that becomes part of a filename: separators and '.'/'..' refused explicitly."""
    assert isinstance(value, str), f"{field} must be a string, got {value!r}"
    assert not any(p in value for p in _PATH_PARTS), f"{field} {value!r} holds a path separator"
    assert value not in _RELATIVE_PARTS, f"{field} {value!r} is a relative path component"
    assert pattern.match(value), f"{field} {value!r} does not match {pattern.pattern}"
    return value


def _ranges(raw: object, field: str) -> tuple[tuple[int, int], ...]:
    assert isinstance(raw, list), f"{field} must be a list of [start, end] pairs, got {raw!r}"
    pairs = tuple(tuple(r) for r in raw if isinstance(r, list) and len(r) == 2)
    assert len(pairs) == len(raw), f"{field}: every entry must be a [start, end] pair: {raw!r}"
    for lo, hi in pairs:
        assert isinstance(lo, int) and isinstance(hi, int) and 0 <= lo < hi, (
            f"{field}: [{lo}, {hi}] is not a non-empty tick range")
    return pairs


def _movement(raw: dict, where: str) -> SplitMovement:
    assert isinstance(raw, dict), f"{where} must be a mapping, got {raw!r}"
    segments = _ranges(raw.get("segments"), f"{where} segments")
    seams = parse_seams(raw.get("seams", []), segments, where)
    dropped = parse_dropped_metres(raw.get("dropped_metres", []), segments, where)
    repair = raw.get("repair", "")
    assert isinstance(repair, str), f"{where}: repair must be text, got {repair!r}"
    assert bool(repair) == (len(segments) > 1 or bool(seams) or bool(dropped)), (
        f"{where}: a movement cut from several ranges, or carrying a seam or a dropped metre, "
        f"must say why in `repair`, and only such a movement may carry one ({len(segments)} "
        f"segment(s), {len(seams)} seam(s), {len(dropped)} dropped metre(s), repair {repair!r})")
    pickup = raw.get("pickup")
    assert isinstance(pickup, int) and pickup >= 0, f"{where}: pickup must be ticks >= 0"
    title = _component(raw.get("title"), _TITLE, f"{where} title")
    return SplitMovement(raw.get("ordinal"), title, pickup, segments, repair, seams, dropped)


def _assert_covers(suite: SplitSuite) -> None:
    ranges = sorted([s for m in suite.movements for s in m.segments] + list(suite.removed))
    cursor = 0
    for lo, hi in ranges:
        assert lo == cursor, (
            f"{suite.source}: ticks {cursor}-{lo} are {'missing' if lo > cursor else 'claimed twice'}"
            f" -- the segments and removed ranges must cover the file from 0 exactly once")
        cursor = hi


def _suite(raw: dict) -> SplitSuite:
    assert isinstance(raw, dict), f"a suite must be a mapping, got {raw!r}"
    source = _component(raw.get("source"), _SOURCE, "source")
    movements = tuple(_movement(m, f"{source} movement {i + 1}")
                      for i, m in enumerate(raw.get("movements") or []))
    assert [m.ordinal for m in movements] == list(range(1, len(movements) + 1)), (
        f"{source}: ordinals must run 1..n in order, got {[m.ordinal for m in movements]}")
    bwv, number = raw.get("bwv"), raw.get("number")
    assert isinstance(bwv, int) and isinstance(number, int) and number >= 1, (
        f"{source}: bwv and number must be integers, got {bwv!r}, {number!r}")
    work = _component(raw.get("work"), _TITLE, f"{source} work")
    suite = SplitSuite(source, work, bwv, number, _component(raw.get("key_token"), _KEY_TOKEN,
                       f"{source} key_token"), _ranges(raw.get("removed"), f"{source} removed"),
                       movements)
    _assert_covers(suite)
    return suite


def load_split_table(path: str) -> tuple[SplitSuite, ...]:
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict) and isinstance(raw.get("suites"), list) and raw["suites"], (
        f"{path}: expected a mapping with a non-empty 'suites' list")
    return tuple(_suite(s) for s in raw["suites"])


def output_name(suite: SplitSuite, movement: SplitMovement) -> str:
    return (f"{suite.work} No.{suite.number} in {suite.key_token}_BWV{suite.bwv} (split) - "
            f"{movement.ordinal}.{movement.title}.mid")
