"""Select independently gainable note groups from the measured patch surface."""

from collections import defaultdict, deque
from hashlib import sha256
from math import isfinite
from pathlib import Path

import mido
import numpy as np
import yaml

from common.constants import KEYSWITCH_VELOCITY, _ROOT
from mix.instrument_mix import InstrumentMix

_GRID = _ROOT / "data" / "tuning" / "raw_note_loudness.yaml"
_GAIN_STEP_DB = 0.5
_UNMEASURED = 0.0


def _surface(row: dict, grid: dict, key: int, duration: float, dynamic: int) -> float:
    """Interpolate within the measured grid, using direct measurements at the anchors."""
    if key not in row["keys"] or not (
        grid["gates_ms"][0] <= duration <= grid["gates_ms"][-1]
        and grid["dynamics"][0] <= dynamic <= grid["dynamics"][-1]
    ):
        return _UNMEASURED
    key_index = row["keys"].index(key)
    gates = grid["gates_ms"]
    columns = []
    for index, control in enumerate(grid["dynamics"]):
        start = index * len(gates)
        measured = dict(zip(gates, row["gain_db"][start:start + len(gates)], strict=True))
        measured.update({point["gate_ms"]: values for point, values in
                         zip(grid["extra_conditions"], row["extra_gain_db"], strict=True)
                         if point["dynamic"] == control})
        times = sorted(measured)
        columns.append(np.interp(duration, times, [measured[t][key_index] for t in times]))
    gain = float(np.interp(dynamic, grid["dynamics"], columns))
    assert isfinite(gain), "raw note calibration contains a non-finite gain"
    return round(gain / _GAIN_STEP_DB) * _GAIN_STEP_DB


def _note_gains(
    events: list[tuple[int, mido.Message]], mix: InstrumentMix, row: dict, grid: dict,
    milliseconds_per_tick: float,
) -> dict[int, float]:
    active: dict[tuple[int, int], deque[tuple[int, int, int | None, int | None]]] = defaultdict(deque)
    controller: dict[int, int] = {}
    switches: dict[int, int] = {}
    gains: dict[int, float] = {}
    default_switch = mix.keyswitch.get("non_legato")
    for index, (tick, message) in enumerate(events):
        if message.type == "control_change" and message.control == mix.target.dynamic_cc:
            controller[message.channel] = message.value
        if message.type not in ("note_on", "note_off"):
            continue
        channel = message.channel
        if message.type == "note_on" and message.velocity == KEYSWITCH_VELOCITY and mix.keyswitch:
            switches[channel] = message.note
        if mix.keyswitch and message.note in mix.keyswitch.values():
            continue
        key = (channel, message.note)
        if message.type == "note_on" and message.velocity:
            dynamic = message.velocity if mix.target.dynamic_cc is None else controller.get(channel)
            active[key].append((index, tick, dynamic, switches.get(channel)))
            continue
        if not active[key]:
            continue
        onset_index, onset, dynamic, switch = active[key].popleft()
        if dynamic is None or (switch is not None and switch != default_switch):
            continue
        gain = _surface(row, grid, message.note, (tick - onset) * milliseconds_per_tick, dynamic)  # lawcheck: L028 ticks-to-milliseconds conversion
        gains[onset_index] = gain
        gains[index] = gain
    return gains


def calibrated_lanes(
    track: mido.MidiTrack, mix: InstrumentMix, patch: Path, milliseconds_per_tick: float,
) -> tuple[tuple[mido.MidiTrack, float], ...]:
    """Keep performance controls on every lane, with each note and release on one gain."""
    grid = yaml.safe_load(_GRID.read_text(encoding="utf-8"))
    row = grid["patches"].get(mix.name)
    if row is None or patch.name != row["patch"]:
        return ()
    assert sha256(patch.read_bytes()).hexdigest() == row["sha256"], (
        f"{patch}: raw note calibration is stale; remeasure the current tuned patch")
    events: list[tuple[int, mido.Message]] = []
    tick = 0
    for message in track:
        tick += message.time
        events.append((tick, message))
    assignments = _note_gains(events, mix, row, grid, milliseconds_per_tick)
    if not any(assignments.values()):
        return ()
    result = []
    for gain in sorted({_UNMEASURED, *assignments.values()}):
        lane = mido.MidiTrack()
        last = 0
        has_note = False
        for index, (when, message) in enumerate(events):
            is_note = message.type in ("note_on", "note_off") and message.note not in mix.keyswitch.values()
            if is_note and assignments.get(index, _UNMEASURED) != gain:
                continue
            has_note |= is_note and message.type == "note_on" and message.velocity > 0
            lane.append(message.copy(time=when - last))
            last = when
        if has_note:
            result.append((lane, gain))
    return tuple(result)
