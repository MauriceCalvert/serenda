"""Pure pitch operations. Every operation preserves the source attack onsets."""
from collections.abc import Callable, Sequence
from itertools import repeat
from typing import cast

from common.constants_piece import PIECE_OCTAVE_SEMITONES

_OCTAVE = PIECE_OCTAVE_SEMITONES
PitchRule = Callable[[tuple[int, ...], dict[str, object]], tuple[int, ...]]


def _integer(value: object) -> int:
    assert type(value) is int, f"expected an integer, got {value!r}"
    return value


def _integers(value: object) -> tuple[int, ...]:
    assert isinstance(value, list), f"expected a list of integers, got {value!r}"
    return tuple(_integer(item) for item in value)


def _transpose(pitches: tuple[int, ...], data: dict[str, object]) -> tuple[int, ...]:
    shift = _integer(data["shift"])
    return tuple(pitch + shift for pitch in pitches)


def _segments(pitches: tuple[int, ...], data: dict[str, object]) -> tuple[int, ...]:
    assert isinstance(data["segments"], list), "segments must be a list of [count, shift]"
    rows = tuple(_integers(row) for row in cast(list[object], data["segments"]))
    assert all(len(row) == 2 and row[0] > 0 for row in rows), f"invalid segments: {rows}"
    shifts = tuple(shift for length, shift in rows for shift in repeat(shift, length))
    assert len(shifts) == len(pitches), "segments must partition the entire source"
    return tuple(pitch + shift for pitch, shift in zip(pitches, shifts, strict=True))


def _tonal_answer(pitches: tuple[int, ...], data: dict[str, object]) -> tuple[int, ...]:
    tonic = _integer(data["tonic"])
    dominant = _integer(data["dominant"])
    structural = _integers(data["structural_dominants"])
    assert structural and len(set(structural)) == len(structural), "supply distinct dominant attack indices"
    assert all(0 <= i < len(pitches) and pitches[i] % _OCTAVE == dominant for i in structural), (
        "a structural-dominant index must name a source attack on the dominant")
    fifth = (dominant - tonic) % _OCTAVE
    fourth = (tonic - dominant) % _OCTAVE
    return tuple(pitch + (fourth if i in structural else fifth) for i, pitch in enumerate(pitches))


def _scale(value: object) -> tuple[int, ...]:
    scale = _integers(value)
    assert len(scale) == 7 and tuple(sorted(set(scale))) == scale and 0 <= scale[0] < scale[-1] < _OCTAVE, (
        f"expected seven distinct ascending pitch classes, got {scale}")
    return scale


def _level(pitch: int, scale: Sequence[int]) -> int:
    octave, pc = divmod(pitch, _OCTAVE)
    assert pc in scale, f"pitch {pitch} is outside the declared scale {scale}"
    return octave * len(scale) + scale.index(pc)


def _pitch(level: int, scale: Sequence[int]) -> int:
    octave, degree = divmod(level, len(scale))
    return octave * _OCTAVE + scale[degree]


def _scale_transform(pitches: tuple[int, ...], data: dict[str, object], *, direction: int) -> tuple[int, ...]:
    source, target = _scale(data["source_scale"]), _scale(data["target_scale"])
    origin = _level(pitches[0], source)
    anchor = _level(_integer(data["anchor"]), target)
    return tuple(_pitch(anchor + direction * (_level(pitch, source) - origin), target) for pitch in pitches)


def _invert(pitches: tuple[int, ...], data: dict[str, object]) -> tuple[int, ...]:
    return _scale_transform(pitches, data, direction=-1)


def _diatonic_transpose(pitches: tuple[int, ...], data: dict[str, object]) -> tuple[int, ...]:
    return _scale_transform(pitches, data, direction=1)


PITCH_RULES: dict[str, PitchRule] = {
    "transpose": _transpose,
    "segmented_transpose": _segments,
    "tonal_answer": _tonal_answer,
    "scale_inversion": _invert,
    "diatonic_transpose": _diatonic_transpose,
}
