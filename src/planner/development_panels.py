"""THE PANEL SPAN: how long a walked panel runs past the statement it departs from (W1 layout
settle, LS2.1).

A panel is its departing statement plus a DRAWN span. The span is not the grammar's median: fact 4
says the mined span is the SEQUENCE ALONE -- an exact entry starts in a run's first bar in only 3 of
30 of the inventions' runs, and none sounds anywhere in the run in 16 -- so "a panel is its mined
span" put the departing statement INSIDE the span and cut every sequence to 2 bars, one under the
corpus's floor of 3. So a panel is `entry_bars + s`, `s` drawn from the slice's mined run-length
histogram for that device, restricted to the lengths the renderer can play (`>= floor`):
conditioned, never clamped. `D.solo` {1: 6, 2: 3} therefore always draws 2, and a sequence 3/4/5
at 17:2:2.

The histogram is `data/mined/<slice>/panel_layout.yaml`'s `span_runs`
(`tools/research/mine_panel_layout.py`). Its `median_low` IS the grammar's `span_bars` -- the two artefacts
describe one population, so the loader refuses any device where they disagree, and neither is then
trusted. The same file carries the two caps the spread reads (`development_spread`): `area_max`,
the most sequences Bach puts in one interior held key area (fact 2: 0 of 174 hold three), and
`home_max`, the most transitions one work puts in its opening home area (fact 3). `home_only` must
be 0 -- that no run STAYS in the home key after the exposition is the premise of the home rule.

`ScheduleGrammar.bars_of` stays the MEDIAN: it prices the walk's length (`walk_schedule`), which the
prelude shares. Only the panel's own bars are drawn here.
"""
from __future__ import annotations

import random
import statistics
from collections import Counter
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import yaml

from common.constants_root import _ROOT
from common.domain import GROUND_DEVICES, PANEL_DEVICES
from device_schedule.device_schedule_grammar_load import ScheduleGrammar

_MINED: Path = _ROOT / "data" / "mined"
_TABLE: str = "panel_layout.yaml"

# The SEQUENCE panels: the spread's home-area transition (fact 3) and the panel the journey reserves
# one area's room for (`shortest_sequence_panel`, S4g.2).
SEQUENCE_DEVICES: frozenset[str] = frozenset({"D.sequence.down", "D.sequence.up"})


@dataclass(frozen=True)
class PanelCorpus:
    """The layout facts of one slice. `span_runs` is device -> {run length in bars: count}."""
    span_runs: dict[str, dict[int, int]]
    area_max: int
    home_max: int


def _histogram(*, device: object, raw: object, where: str) -> dict[int, int]:
    assert device in PANEL_DEVICES, (
        f"{where}: span_runs names {device!r}, not a panel device {sorted(PANEL_DEVICES)} -- "
        f"re-mine the slice")
    assert isinstance(raw, dict) and raw, f"{where}: span_runs[{device}] is not a non-empty map"
    assert all(type(n) is int and n >= 1 and type(c) is int and c >= 1 for n, c in raw.items()), (
        f"{where}: span_runs[{device}] = {raw!r} must map a positive bar count to a positive count")
    return dict(raw)


@cache
def _read(*, slice_name: str, path: Path | None) -> PanelCorpus:
    where: Path = path if path is not None else _MINED / slice_name / _TABLE
    assert where.is_file(), (
        f"missing {where}: the development draws its panel spans and its key-area caps from it -- "
        f"run `tools/research/mine_panel_layout.py --db <canonical.db> --slice {slice_name}`")
    doc: object = yaml.safe_load(where.read_text(encoding="utf-8"))
    assert isinstance(doc, dict) and isinstance(doc.get("span_runs"), dict), (
        f"{where} must carry a `span_runs:` mapping -- re-mine the slice")
    held: dict = doc.get("held_areas") or {}
    per_area: object = (held.get("interior") or {}).get("sequences_per_area")
    home: dict = held.get("opening_home") or {}
    assert isinstance(per_area, dict) and per_area, (
        f"{where}: `held_areas.interior.sequences_per_area` is missing -- re-mine the slice")
    assert home.get("home_only") == 0, (
        f"{where}: `held_areas.opening_home.home_only` is {home.get('home_only')!r}; the home "
        f"rule rests on no run staying in the home key after the exposition (fact 3) -- if Bach "
        f"does, the rule is wrong, and the design must be re-read before this file is trusted")
    home_max: object = home.get("transitions_per_work_max")
    assert type(home_max) is int and home_max >= 0, (
        f"{where}: `held_areas.opening_home.transitions_per_work_max` is {home_max!r}")
    return PanelCorpus(
        span_runs={str(d): _histogram(device=d, raw=h, where=str(where))
                   for d, h in doc["span_runs"].items()},
        area_max=max(int(n) for n in per_area), home_max=home_max)


def load_panel_corpus(
    *, slice_name: str, grammar: ScheduleGrammar, path: Path | None = None,
) -> PanelCorpus:
    """The slice's layout facts, refused unless they are the grammar's own population: every
    panel device the grammar can walk has a histogram, and every histogram's `median_low` is the
    grammar's `span_bars` for that device."""
    corpus: PanelCorpus = _read(slice_name=slice_name, path=path)
    walked: set[str] = (
        set(grammar.start) | {d for row in grammar.transitions.values() for d in row}
    ) & PANEL_DEVICES
    absent: set[str] = walked - set(corpus.span_runs)
    assert not absent, (
        f"the {grammar.type_name} grammar walks {sorted(absent)} and the {slice_name} panel "
        f"layout carries no span histogram for them -- re-mine with `tools/research/mine_panel_layout.py "
        f"--slice {slice_name}`; a panel never borrows another device's span")
    for device, runs in sorted(corpus.span_runs.items()):
        median: int = statistics.median_low(Counter(runs).elements())
        assert grammar.span_bars.get(device) == median, (
            f"{device}: the {slice_name} panel layout's span histogram {runs} has median_low "
            f"{median} and the {grammar.type_name} grammar's span_bars is "
            f"{grammar.span_bars.get(device)} -- the two artefacts describe one population, so "
            f"re-mine both from the same corpus build; never override either")
    return corpus


def shortest_sequence_panel(*, corpus: PanelCorpus, entry_bars: int, floor: int) -> int:
    """The bars of the SHORTEST sequence panel `draw_panel_bars` can draw: its departing statement
    plus the shortest mined sequence run at or above *floor* -- 0 when the slice mines no
    sequence (a walk that never sequences reserves no room for one). The inventions: 1 + 3."""
    runs: list[int] = [
        n for device in sorted(SEQUENCE_DEVICES & set(corpus.span_runs))
        for n in corpus.span_runs[device] if n >= floor]
    return entry_bars + min(runs) if runs else 0


def draw_panel_bars(
    *, devices: tuple[str, ...], corpus: PanelCorpus, rng: random.Random, entry_bars: int,
    floor: int,
) -> tuple[int, ...]:
    """Each walked device's bars, in walk order: 0 for a ground (the ground is sized by its cells),
    otherwise `entry_bars` plus ONE span drawn from the device's histogram at or above *floor*
    (`rng.choices`, lengths ascending, weighted by count). *rng* is the piece's span stream."""
    out: list[int] = []
    for device in devices:
        if device in GROUND_DEVICES:
            out.append(0)
            continue
        playable: dict[int, int] = {
            n: c for n, c in corpus.span_runs[device].items() if n >= floor}
        assert playable, (
            f"{device}: every mined run {corpus.span_runs[device]} is under the {floor}-bar "
            f"renderable floor, so no span of it can be played -- never a span raised to the floor "
            f"(L021); the grammar should not walk it, or the floor is wrong")
        lengths: list[int] = sorted(playable)
        out.append(entry_bars + rng.choices(lengths, weights=[playable[n] for n in lengths])[0])
    return tuple(out)
