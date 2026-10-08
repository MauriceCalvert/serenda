"""Loader for the SEQUENCE witness rows (docs/Tier3_Design/toccata.md S6q.2): one `sequence` row per Bach section
that sequences a one-bar model bar for bar, mined by `tools/mine_toccata_sequences.py` into a `data/mined/<slice>/`
file. The sectional Form draws one row whole (`planner.sequence_draw`).

Absolutely defensive (CLAUDE.md): every level by exact key-set equality, every value by type and range, refused naming
the file, the row and the key. An onset lies inside the bar on the `_GRID`; a note is `[position, raise]` with the
raise 0 or 1 and only on the sixth or seventh degree (the ascending melodic minor's, the one raise the model means:
`planner.sequence_pitch`); every group's layout has a model.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from axis_draw.axis_artefact import CorpusStampFields, parse_corpus_stamp
from common.artefact_gates import count, exact_keys, unique_yaml
from common.domain_sequence import SequenceLine, SequenceModel, SequenceRow, Stack
from common.constants import VALID_DURATIONS
from planner.opening_witness_fields import parse_metre

_SCHEMA: str = "witnesses"
_TOP_KEYS: frozenset[str] = frozenset({"corpus_stamp", "schema", "slice", "tool", "sequence"})
_ROW_KEYS: frozenset[str] = frozenset({"work", "metre", "key", "bars", "start_degree", "steps", "groups", "models"})
_MODEL_KEYS: frozenset[str] = frozenset({"bar", "key", "lines", "join"})
_LINE_KEYS: frozenset[str] = frozenset({"onsets", "values", "notes"})
LAYOUTS: frozenset[str] = frozenset({"plain", "exchanged"})
_GRID: int = 32
_DEGREES: int = 7
_RAISED: frozenset[int] = frozenset({5, 6})     # the 0-based degrees a raise may sit on: the melodic minor's 6 and 7


@dataclass(frozen=True)
class SequenceWitnesses:
    corpus: CorpusStampFields
    slice_name: str
    sequence: tuple[SequenceRow, ...]


def _onset(raw: object, *, source: str) -> Fraction:
    assert isinstance(raw, str) and raw.count("/") == 1 and all(x.isdigit() for x in raw.split("/")), (
        f"{source}: an onset reads 'n/d', got {raw!r}")
    n, d = (int(x) for x in raw.split("/"))
    v = Fraction(n, d)
    assert 0 <= v < 1 and (v * _GRID).denominator == 1, f"{source}: onset {raw} is off the {_GRID}nd grid of the bar"
    return v


def _value(raw: object, *, source: str) -> Fraction:
    """A written note value 'n/d', one of the legal durations (L006; a dotted value included)."""
    assert isinstance(raw, str) and raw.count("/") == 1 and all(x.isdigit() for x in raw.split("/")), (
        f"{source}: a note value reads 'n/d', got {raw!r}")
    n, d = (int(x) for x in raw.split("/"))
    assert d > 0 and Fraction(n, d) in VALID_DURATIONS, (
        f"{source}: {raw} is no legal duration ({sorted(str(v) for v in VALID_DURATIONS)})")
    return Fraction(n, d)


def _stack(raw: object, *, source: str) -> Stack:
    assert isinstance(raw, list) and raw, f"{source}: a stack is a non-empty list of [position, raise]"
    out: list[tuple[int, int]] = []
    for i, note in enumerate(raw):
        assert isinstance(note, list) and len(note) == 2 and all(type(v) is int for v in note) and note[1] in (0, 1), (
            f"{source}[{i}]: a note is [position, raise 0|1], got {note!r}")
        pos: int = count(raw=note[0], source=f"{source}[{i}].position")
        assert note[1] == 0 or pos % _DEGREES in _RAISED, (
            f"{source}[{i}]: a raise sits on the sixth or seventh degree only (the melodic minor's), got position {pos}")
        out.append((pos, note[1]))
    return tuple(out)


def _line(raw: object, *, source: str) -> SequenceLine:
    row = exact_keys(raw=raw, keys=_LINE_KEYS, source=source)
    assert all(isinstance(row[k], list) for k in _LINE_KEYS), f"{source}: onsets, values and notes are lists"
    return SequenceLine(onsets=tuple(_onset(o, source=f"{source}.onsets[{i}]") for i, o in enumerate(row["onsets"])),
                        values=tuple(_value(v, source=f"{source}.values[{i}]") for i, v in enumerate(row["values"])),
                        stacks=tuple(_stack(s, source=f"{source}.notes[{i}]") for i, s in enumerate(row["notes"])))


def _model(raw: object, *, source: str) -> SequenceModel:
    row = exact_keys(raw=raw, keys=_MODEL_KEYS, source=source)
    assert isinstance(row["lines"], list) and row["lines"], f"{source}: a model has lines"
    return SequenceModel(bar=count(raw=row["bar"], source=f"{source}.bar"), key=str(row["key"]),
                         lines=tuple(_line(ln, source=f"{source}.lines[{i}]") for i, ln in enumerate(row["lines"])),
                         join=count(raw=row["join"], source=f"{source}.join"))


def sequence_row(raw: object, *, source: str) -> SequenceRow:
    row = exact_keys(raw=raw, keys=_ROW_KEYS, source=source)
    bars = row["bars"]
    assert isinstance(bars, list) and len(bars) == 2 and all(type(b) is int for b in bars) and 1 <= bars[0] < bars[1], (
        f"{source}.bars: [first, last] 1-based with first < last, got {bars!r}")
    degree: int = count(raw=row["start_degree"], source=f"{source}.start_degree")
    assert 1 <= degree <= _DEGREES, f"{source}.start_degree: a degree 1-{_DEGREES}, got {degree}"
    steps = row["steps"]
    assert isinstance(steps, list) and steps and all(type(s) is int and abs(s) < _DEGREES for s in steps), (
        f"{source}.steps: a non-empty list of degree moves under an octave, got {steps!r}")
    groups = row["groups"]
    assert isinstance(groups, list) and groups and all(
        isinstance(g, list) and len(g) == 2 and g[0] in LAYOUTS and type(g[1]) is int and g[1] >= 1 for g in groups), (
        f"{source}.groups: [layout, links] each, layouts {sorted(LAYOUTS)}, got {groups!r}")
    assert isinstance(row["models"], dict) and set(row["models"]) <= LAYOUTS, (
        f"{source}.models: keyed by layout among {sorted(LAYOUTS)}")
    models = {lay: _model(m, source=f"{source}.models.{lay}") for lay, m in row["models"].items()}
    assert {g[0] for g in groups} <= set(models), f"{source}: every group's layout has a model, got {sorted(models)}"
    return SequenceRow(work=str(row["work"]), metre=parse_metre(row["metre"], source=f"{source}.metre"),
                       key=str(row["key"]), bars=(bars[0], bars[1]), start_degree=degree, steps=tuple(steps),
                       groups=tuple((g[0], g[1]) for g in groups), models=models)


def load_sequence_witnesses(path: Path) -> SequenceWitnesses:
    """The witness rows of *path*, validated; refused naming the file, the row and the key."""
    source: str = str(path)
    raw = exact_keys(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=source), keys=_TOP_KEYS,
                     source=source)
    assert raw["schema"] == _SCHEMA, f"{source}: schema {raw['schema']!r} is not {_SCHEMA!r}"
    assert isinstance(raw["sequence"], list) and raw["sequence"], f"{source}: sequence must be a non-empty list of rows"
    return SequenceWitnesses(
        corpus=parse_corpus_stamp(raw=raw["corpus_stamp"], source=f"{source}.corpus_stamp"),
        slice_name=str(raw["slice"]),
        sequence=tuple(sequence_row(r, source=f"{source}.sequence[{i}]") for i, r in enumerate(raw["sequence"])))
