"""Post-sampler ducking for the held body of an accompanying MIDI note."""

from collections import defaultdict, deque
from collections.abc import Sequence

import mido
import numpy as np

from common.constants import KEYSWITCH_VELOCITY

_POINT_STEP_S = 0.005
_HOLD_MIN_S = 0.080
_ATTACK_KEEP_S = 0.020
_RAMP_S = 0.040
_CC_FULL = 127
_DB_PER_AMPLITUDE_DECADE = 20.0


def _gates(track: mido.MidiTrack, seconds_per_tick: float) -> list[tuple[float, float]]:
    starts: dict[tuple[int, int], deque[int]] = defaultdict(deque)
    gates: list[tuple[float, float]] = []
    tick = 0
    for message in track:
        tick += message.time
        if message.type not in ("note_on", "note_off"):
            continue
        key = (message.channel, message.note)
        if message.type == "note_on" and message.velocity:
            if message.velocity != KEYSWITCH_VELOCITY:
                starts[key].append(tick)
            continue
        if starts[key]:
            onset = starts[key].popleft()
            gates.append((onset * seconds_per_tick, tick * seconds_per_tick))
    return gates


def held_duck_points(
    track: mido.MidiTrack, *, own: Sequence[tuple[int, int]],
    partner: Sequence[tuple[int, int]], seconds_per_tick: float, depth_db: float,
) -> list[tuple[float, float]]:
    """Multiply the existing gain ride by a role-weighted attenuation of held notes."""
    if not own or not partner:
        return []
    contrasts = sorted({value for _, value in own} | {value for _, value in partner})
    if len(contrasts) < 2:
        return []
    gates = [(start, end) for start, end in _gates(track, seconds_per_tick)
             if end - start >= _HOLD_MIN_S]
    end_time = max([own[-1][0] * seconds_per_tick, *(end + _RAMP_S for _, end in gates)])
    times = np.union1d(np.arange(0, end_time, _POINT_STEP_S),
                       [*(tick * seconds_per_tick for tick, _ in own), end_time])
    own_ticks, own_values = zip(*own)
    other_ticks, other_values = zip(*partner)
    own_gain = np.interp(times, np.asarray(own_ticks) * seconds_per_tick, own_values)
    other_gain = np.interp(times, np.asarray(other_ticks) * seconds_per_tick, other_values)
    role = np.clip((other_gain - own_gain) / (contrasts[-1] - contrasts[0]), 0.0, 1.0)
    held = np.zeros_like(times)
    for start, end in gates:
        first = start + _ATTACK_KEEP_S
        last = end + _RAMP_S
        span = slice(times.searchsorted(first), times.searchsorted(last, side="right"))
        part = times[span]
        ramps = np.minimum((part - first) / _RAMP_S, (last - part) / _RAMP_S)
        np.maximum(held[span], np.minimum(ramps, 1.0), out=held[span])
    gains = own_gain / _CC_FULL * 10.0 ** (-depth_db * role * held / _DB_PER_AMPLITUDE_DECADE)
    return list(zip(times.tolist(), gains.tolist()))
