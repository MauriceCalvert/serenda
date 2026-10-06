"""Per-part HOME against its instrument's compass, and REST rates (`docs/Tier4_Specs/nvoice_parts_census.md` S6).

A part's home is its time-weighted median pitch; its band the time-weighted 10th-90th percentile. Its
compass position is (home - compass low) / (compass high - compass low), the compass read from
`data/instruments/<stem>.yaml` through the production loader, for the instrument the FORMATION names
(`stem` or `stem:actuator`; a bare stem takes the union of its actuators' ranges). No instrument named:
no compass figure. A legacy DB may sit at a transposed concert pitch; its compass figures carry that.

A part rests in a bar that it sounds nothing in; a REST SPAN is a run of >= 2 such bars.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from common.constants_cadence import INSTRUMENTS_DIR
from common.time_weighted import weighted_quantile
from nvoice_parts_piece import PartsPiece
from playability.playability_schema_loader import load_instrument_data

PERCENTILE_LOW, PERCENTILE_HIGH = 0.10, 0.90
REST_SPAN_BARS = 2


@dataclass(frozen=True)
class PartHome:
    name: str
    instrument: str
    home: float
    band: tuple[float, float]
    compass: tuple[int, int] | None
    position: float | None           # home inside the compass, 0 = its floor, 1 = its ceiling
    outside_share: float | None      # share of sounding time outside the compass
    silent_bar_share: float
    silent_time_share: float
    rest_spans: int


def compass_of(spec: str) -> tuple[int, int] | None:
    if not spec:
        return None
    stem, _, actuator = spec.partition(":")
    ranges = [a["range"] for a in load_instrument_data(Path(INSTRUMENTS_DIR) / f"{stem}.yaml")["actuators"]
              if not actuator or a["name"] == actuator]
    assert ranges, f"compass_of: {spec!r} names no actuator of {stem}"
    return min(int(r[0]) for r in ranges), max(int(r[1]) for r in ranges)


def _quantile(pairs: list[tuple[int, float]], q: float) -> float:
    """The census's time-weighted quantile -- ONE definition with the engine that holds a drawn part to its home
    (`common.time_weighted`, his R16; L017)."""
    return weighted_quantile(pairs, q)


def part_home(piece: PartsPiece, i: int) -> PartHome:
    part = piece.parts[i]
    sounding = [(row[i], piece.weights[k]) for k, row in enumerate(piece.pitch) if row[i] is not None]
    assert sounding, f"{piece.label}: part {part.name} never sounds"
    home = _quantile(sounding, 0.5)
    compass = compass_of(part.instrument)
    position = outside = None
    if compass is not None:
        position = (home - compass[0]) / (compass[1] - compass[0])
        outside = sum(w for p, w in sounding if not compass[0] <= p <= compass[1]) / sum(w for _, w in sounding)
    heard = {piece.bars[k] for k, row in enumerate(piece.pitch) if row[i] is not None}
    silent = [b not in heard for b in range(piece.n_bars)]
    spans, run = 0, 0
    for is_silent in silent + [False]:
        spans += (not is_silent) and run >= REST_SPAN_BARS
        run = run + 1 if is_silent else 0
    total = sum(piece.weights)
    return PartHome(part.name, part.instrument, home, (_quantile(sounding, PERCENTILE_LOW), _quantile(sounding, PERCENTILE_HIGH)),
                    compass, position, outside, sum(silent) / piece.n_bars,
                    1 - sum(w for _, w in sounding) / total, spans)
