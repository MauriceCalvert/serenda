"""Load the TWO-TUNE table (`data/mined/<slice>/two_tunes.yaml`, `tools/research/mine_two_tunes.py`; scarlatti_two_tunes.md
S5.1): the 3/8 sonatas' bars, their qualifying topics and the bars those sound in (the rates a piece reaches), the sample of a topic's statements
(1: one run; 2+: a figure restated) and of the shifts between statements (signed scale steps), an unrestated topic's
length (bars), and per plan rule the measured rows (upper_first, fixed_upper, cell, move, degree, count). Absolutely
defensive: external data, every level checked by exact key set, the samples integers in ascending order (non-negative
but the shifts), every rule holding at least one row.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from common.artefact_gates import count, exact_keys, unique_yaml
from common.constants import MINED_DIR
from common.domain_two_tune import (TWO_TUNE_ARPEGGIO, TWO_TUNE_CHORD_STEPPING, TWO_TUNE_PAIR_SEQUENCE,
                                    TWO_TUNE_PEDAL)

TWO_TUNES_FILE: str = "two_tunes.yaml"
PLAN_RULES: tuple[str, ...] = (TWO_TUNE_PAIR_SEQUENCE, TWO_TUNE_ARPEGGIO, TWO_TUNE_PEDAL, TWO_TUNE_CHORD_STEPPING)
Row = tuple[bool, bool, int, int, int]
_ROW_FIELDS: int = 6


@dataclass(frozen=True)
class TwoTuneTable:
    bars_total: int
    starts: int
    topic_bars: int
    bars: tuple[int, ...]
    statements: tuple[int, ...]
    shifts: tuple[int, ...]
    rules: Mapping[str, tuple[tuple[Row, int], ...]]


def _sample(*, raw: object, source: str, signed: bool = False) -> tuple[int, ...]:
    assert isinstance(raw, list) and raw, f"{source}: expected a non-empty sample, got {raw!r}"
    assert all(isinstance(v, int) and not isinstance(v, bool) for v in raw), f"{source}: expected integers, got {raw!r}"
    values = tuple(v if signed else count(raw=v, source=f"{source}[{i}]") for i, v in enumerate(raw))
    assert list(values) == sorted(values), f"{source}: the sample must ascend"
    return values


def _row(*, raw: object, source: str) -> tuple[Row, int]:
    assert isinstance(raw, list) and len(raw) == _ROW_FIELDS, f"{source}: expected {_ROW_FIELDS} fields, got {raw!r}"
    up, fixed, cell, move, degree, n = raw
    assert isinstance(up, bool) and isinstance(fixed, bool), f"{source}: the first two fields are booleans"
    assert all(isinstance(x, int) and not isinstance(x, bool) for x in (cell, move, degree)), (
        f"{source}: cell, move and degree are integers")
    assert 0 <= degree <= 7 and count(raw=n, source=f"{source}.count") > 0, f"{source}: degree 0-7, a positive count"
    return (up, fixed, cell, move, degree), n


def parse_two_tunes(*, raw: object, source: str) -> TwoTuneTable:
    top = exact_keys(raw=raw, keys=frozenset({"corpus_stamp", "bars_total", "starts", "topic_bars", "bars", "statements", "shifts",
                                              "rules"}), source=source)
    rules = exact_keys(raw=top["rules"], keys=frozenset(PLAN_RULES), source=f"{source}.rules")
    parsed = {r: tuple(_row(raw=x, source=f"{source}.rules.{r}[{i}]") for i, x in enumerate(rules[r]))
              for r in PLAN_RULES}
    assert all(parsed.values()), f"{source}: every plan rule needs at least one measured row"
    total, starts = count(raw=top["bars_total"], source=f"{source}.bars_total"), count(
        raw=top["starts"], source=f"{source}.starts")
    assert 0 < starts <= total, f"{source}: starts {starts} must lie in (0, bars_total {total}]"
    topic_bars = count(raw=top["topic_bars"], source=f"{source}.topic_bars")
    assert starts <= topic_bars <= total, (
        f"{source}: topic_bars {topic_bars} must lie in [starts {starts}, bars_total {total}]")
    statements = _sample(raw=top["statements"], source=f"{source}.statements")
    assert statements[0] >= 1, f"{source}: a topic holds at least one statement"
    return TwoTuneTable(bars_total=total, starts=starts, topic_bars=topic_bars, bars=_sample(raw=top["bars"], source=f"{source}.bars"),
                        statements=statements, shifts=_sample(raw=top["shifts"], source=f"{source}.shifts", signed=True),
                        rules=parsed)


def load_two_tunes(*, slice_name: str) -> TwoTuneTable:
    """Load and validate data/mined/<slice_name>/two_tunes.yaml."""
    assert slice_name and not any(c in slice_name for c in "/\\") and slice_name not in (".", ".."), (
        f"the two-tune table must name one slice folder under data/mined, got {slice_name!r}; fix the genre file")
    path = MINED_DIR / slice_name / TWO_TUNES_FILE
    assert path.exists(), (f"no two-tune table at {path}; mine it: .venv\\Scripts\\python.exe tools\\research\\mine_two_tunes.py "
                           f"--db <main checkout>\\corpus\\scarlatti.db")
    return parse_two_tunes(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=str(path)), source=str(path))
