"""Turn a 12-note Scala scale into a FluidSynth key-based tuning at A4=415 Hz.

FluidSynth applies a temperament through its shell tuning commands, issued in a
``-f`` command file during fast-render (proven: A3 renders at 207.5 Hz, +0.5
cents). The command file creates one key-based tuning, sets the absolute pitch
(in cents) of all 128 keys, and selects that tuning on every channel.

Two facts drive the pitch maths:
  * FluidSynth pitch cents are ABSOLUTE MIDI-tuning cents where 6900 cents =
    A4 = 440 Hz (12-TET). freq = 440 * 2^((pitch-6900)/1200).
  * ``tune`` REJECTS a negative pitch. Once the whole scale is dropped to
    A4=415, the sub-audible bottom key (MIDI 0) falls below 0 and is clamped to
    0. It lies far below any harpsichord note, so the clamp is inaudible.

The scale is ``.scl`` "C-centred": degree 1/1 is C (the omitted first note), so
pitch class 0 is C at 0 cents and the listed degrees fill pitch classes 1..11.
Pure and deterministic (A005/A008).
"""

import math
from pathlib import Path

_MIDI_KEYS: int = 128
_PC_PER_OCTAVE: int = 12
_MIDI_CHANNELS: int = 16           # the tuning is selected on every channel
_A4_MIDI: int = 69                 # MIDI note of A4
_FLUID_A4_CENTS: float = 6900.0    # FluidSynth cents at A4 = 440 Hz
_REFERENCE_HZ: float = 440.0       # FluidSynth's built-in reference
DEFAULT_A4_HZ: float = 415.0       # baroque chamber pitch (the audition condition)


def pitch_class_cents(degree_cents: list[float]) -> list[float]:
    """The 12 pitch-class cents (C..B) from the scale's degree cents.

    Pitch class 0 (C) is the implicit 1/1 at 0 cents; classes 1..11 are the
    first 11 listed degrees; the 12th listed degree is the octave (dropped)."""
    assert len(degree_cents) == _PC_PER_OCTAVE, (
        f"a 12-key FluidSynth tuning needs a 12-note scale, got "
        f"{len(degree_cents)} degrees"
    )
    return [0.0] + degree_cents[: _PC_PER_OCTAVE - 1]


def _scale_value(key: int, pc_cents: list[float]) -> float:
    """Absolute cents of ``key`` in the scale's own space (C-anchored, octave
    repeating): 1200 per octave plus the pitch class's offset within it."""
    return _PC_PER_OCTAVE * 100.0 * (key // _PC_PER_OCTAVE) + pc_cents[key % _PC_PER_OCTAVE]


def fluid_pitches(degree_cents: list[float], a4_hz: float = DEFAULT_A4_HZ) -> list[float]:
    """The 128 FluidSynth pitch-cents realising the scale with A4 at ``a4_hz``.

    Anchored so MIDI 69 sounds ``a4_hz``; negatives clamped to 0 (see module
    docstring)."""
    assert a4_hz > 0.0, f"reference pitch must be positive, got {a4_hz}"
    pc_cents: list[float] = pitch_class_cents(degree_cents)
    shift: float = 1200.0 * math.log2(a4_hz / _REFERENCE_HZ)
    const: float = _FLUID_A4_CENTS + shift - _scale_value(_A4_MIDI, pc_cents)
    return [max(0.0, _scale_value(k, pc_cents) + const) for k in range(_MIDI_KEYS)]


def key_frequency(key: int, degree_cents: list[float], a4_hz: float = DEFAULT_A4_HZ) -> float:
    """The sounding frequency (Hz) of ``key`` under this tuning -- for FFT
    verification of a render."""
    pitch: float = fluid_pitches(degree_cents, a4_hz)[key]
    return _REFERENCE_HZ * 2.0 ** ((pitch - _FLUID_A4_CENTS) / 1200.0)


def tuning_commands(
    degree_cents: list[float],
    a4_hz: float = DEFAULT_A4_HZ,
    *,
    name: str = "werck3",
    bank: int = 0,
    prog: int = 0,
) -> str:
    """The FluidSynth shell command block: create the tuning, tune all 128
    keys, and select it on every one of the 16 MIDI channels."""
    pitches: list[float] = fluid_pitches(degree_cents, a4_hz)
    lines: list[str] = [f"tuning {name} {bank} {prog}"]
    lines += [f"tune {bank} {prog} {k} {pitches[k]:.5f}" for k in range(_MIDI_KEYS)]
    lines += [f"settuning {ch} {bank} {prog}" for ch in range(_MIDI_CHANNELS)]
    return "\n".join(lines) + "\n"


def write_tuning_file(
    path: Path,
    degree_cents: list[float],
    a4_hz: float = DEFAULT_A4_HZ,
) -> Path:
    """Write the tuning command block to ``path`` (ASCII) and return it."""
    path.write_text(tuning_commands(degree_cents, a4_hz), encoding="ascii")
    return path
