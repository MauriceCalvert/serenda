"""Parse the grammar for certified prize blocks and closing phrases."""

from dataclasses import dataclass
from functools import cache
from fractions import Fraction
from pathlib import Path

from common.artefact_gates import exact_keys, unique_yaml
from composition_model.manual_development_rules import development_groups
from composition_model.manual_handoff_rules import BodyEntry, EntryOperation, parse_body_entry

_PATH = Path(__file__).resolve().parents[2] / "data" / "grammars" / "organ_prize_toccata.yaml"
_DEVICES = ("exchange", "answer", "direct_stretto", "mirror_stretto")
_VOICES = {"subject": 0, "cs1": 1, "cs2": 2}
_INTERVALS = (8, 10, 12)


@dataclass(frozen=True)
class PrizeBlock:
    name: str
    device: str
    bars: int
    statements: int
    pair: tuple[int, int] | None
    interval: int | None

    @property
    def span(self) -> int:
        return self.bars * self.statements


def _block(name: str, raw: object) -> PrizeBlock:
    row = exact_keys(raw=raw, keys=frozenset({"device", "bars", "statements"}), optional=frozenset({"pair", "interval"}), source=name)
    device, bars, statements = row["device"], row["bars"], row["statements"]
    assert device in _DEVICES and type(bars) is int and bars > 0, f"{name}: invalid device or duration"
    assert type(statements) is int and statements > 0, f"{name}: invalid statement count"
    if device != "exchange":
        assert "pair" not in row and "interval" not in row, f"{name}: only exchanges take a pair and interval"
        return PrizeBlock(name, device, bars, statements, None, None)
    voices, interval = row.get("pair"), row.get("interval")
    assert isinstance(voices, list) and len(voices) == 2 and all(v in _VOICES for v in voices), f"{name}: invalid pair"
    assert _VOICES[voices[0]] < _VOICES[voices[1]] and interval in _INTERVALS, f"{name}: invalid exchange"
    return PrizeBlock(name, device, bars, statements, (_VOICES[voices[0]], _VOICES[voices[1]]), interval)


@dataclass(frozen=True)
class Placement:
    group: str
    after: int
    area: str | None


@dataclass(frozen=True)
class PrizeForm:
    routes: tuple[tuple[PrizeBlock, ...], ...]
    placements: tuple[Placement, ...]
    closings: tuple[tuple[BodyEntry, ...], ...]
    final_subdivision: Fraction
    dominant_values: tuple[Fraction, ...]
    restatement_keys: tuple[str, ...]


def _placement(raw: object) -> Placement:
    row = exact_keys(raw=raw, keys=frozenset({"group", "after"}), optional=frozenset({"area"}), source=str(_PATH))
    group, after, area = row["group"], row["after"], row.get("area")
    assert group in development_groups() and type(after) is int and after >= 0, f"{_PATH}: invalid placement"
    assert area in (None, "home"), f"{_PATH}: unsupported key override"
    return Placement(group, after, area)


@cache
def prize_form() -> PrizeForm:
    raw = exact_keys(raw=unique_yaml(text=_PATH.read_text(encoding="utf-8"), source=str(_PATH)),
                     keys=frozenset({"blocks", "routes", "placements", "closing", "final_subdivision", "dominant_values", "restatement_keys"}),
                     source=str(_PATH))
    blocks, routes = raw["blocks"], raw["routes"]
    assert isinstance(blocks, dict) and blocks and isinstance(routes, list) and routes, f"{_PATH}: missing routes"
    assert all(isinstance(route, list) and len(route) == len(blocks) and set(route) == set(blocks)
               for route in routes), f"{_PATH}: each route must visit every block once"
    table = {name: _block(name, row) for name, row in blocks.items()}
    placements = raw["placements"]
    assert isinstance(placements, list) and len(placements) == len(blocks), f"{_PATH}: every block needs a placement"
    closing = raw["closing"]
    assert isinstance(closing, list) and closing and all(isinstance(route, list) and route for route in closing), (
        f"{_PATH}: closing routes need entries")
    endings = tuple(tuple(parse_body_entry(event, f"{_PATH} closing") for event in route) for route in closing)
    assert isinstance(raw["final_subdivision"], str), f"{_PATH}: final subdivision must be a fraction"
    pulse = Fraction(raw["final_subdivision"])
    assert pulse > 0, f"{_PATH}: final subdivision must be positive"
    values = raw["dominant_values"]
    assert isinstance(values, list) and values and all(isinstance(v, str) for v in values), (
        f"{_PATH}: dominant_values must contain fractions")
    durations = tuple(Fraction(v) for v in values)
    assert all(v > 0 and 1 % v == 0 for v in durations), f"{_PATH}: dominant values must tile a bar"
    assert all(sum(e.operation is EntryOperation.DOMINANT_RUN for e in route) == len(durations) for route in endings), (
        f"{_PATH}: give every dominant bar a running value")
    keys = raw["restatement_keys"]
    assert isinstance(keys, list) and keys and all(key in ("dominant", "subdominant") for key in keys), (
        f"{_PATH}: restatement keys must preserve the statement's mode")
    return PrizeForm(tuple(tuple(table[name] for name in route) for route in routes),
                     tuple(_placement(row) for row in placements), endings, pulse, durations, tuple(keys))
