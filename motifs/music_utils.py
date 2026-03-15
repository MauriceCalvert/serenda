"""Self-contained music utility functions and classes for brava motifs."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from motifs.constants import (
    FLAT_KEYS_MAJOR,
    FLAT_KEYS_MINOR,
    HARMONIC_MINOR_SCALE,
    MAJOR_SCALE,
    MODULATION_TARGETS,
    NATURAL_MINOR_SCALE,
    NOTE_NAME_MAP,
    NOTE_NAMES_FLAT,
    NOTE_NAMES_SHARP,
    VALID_DURATIONS_SORTED,
    _MAX_MUSICAL_DENOM,
)

# ---------------------------------------------------------------------------
# Fraction utilities
# ---------------------------------------------------------------------------

def exact_fraction(value: float, label: str = "value") -> Fraction:
    """Convert a float to Fraction, asserting it is exactly representable."""
    f: Fraction = Fraction(value)
    assert f.denominator <= _MAX_MUSICAL_DENOM, (
        f"{label}: float {value} produces denominator {f.denominator} "
        f"(max {_MAX_MUSICAL_DENOM}). Source data contains a non-exact float."
    )
    return f


# ---------------------------------------------------------------------------
# Metre parsing
# ---------------------------------------------------------------------------

def parse_metre(metre: str) -> tuple[Fraction, Fraction]:
    """Parse '3/4' to (bar_length, beat_unit)."""
    num, denom = metre.split("/")
    beats_per_bar: int = int(num)
    beat_value: int = int(denom)
    beat_unit: Fraction = Fraction(1, beat_value)
    bar_length: Fraction = beat_unit * beats_per_bar
    return bar_length, beat_unit


# ---------------------------------------------------------------------------
# Pitch class set
# ---------------------------------------------------------------------------

def build_pitch_class_set(tonic_pc: int, mode: str) -> frozenset[int]:
    """Build diatonic pitch class set for a given tonic pitch class and mode."""
    assert mode in ("major", "minor"), (
        f"Unsupported mode {mode!r}: use 'major' or 'minor'"
    )
    intervals: tuple[int, ...] = MAJOR_SCALE if mode == "major" else NATURAL_MINOR_SCALE
    return frozenset((tonic_pc + interval) % 12 for interval in intervals)


# ---------------------------------------------------------------------------
# Degree / MIDI conversion
# ---------------------------------------------------------------------------

def degrees_to_midi(
    degrees: tuple[int, ...],
    tonic_midi: int,
    mode: str,
) -> tuple[int, ...]:
    """Convert absolute scale degrees to MIDI pitches.

    Degree encoding: value // 7 = octave offset from tonic_midi, value % 7 = scale index.
    Negative degrees extend below tonic (Python floor division yields correct index).
    """
    assert mode in ("major", "minor"), f"mode must be major or minor, got {mode!r}"
    scale: tuple[int, ...] = NATURAL_MINOR_SCALE if mode == "minor" else MAJOR_SCALE
    result: list[int] = []
    for deg in degrees:
        octave_offset: int = deg // 7
        scale_idx: int = deg % 7
        result.append(tonic_midi + octave_offset * 12 + scale[scale_idx])
    return tuple(result)


def midi_to_degrees(
    midi_pitches: tuple[int, ...],
    tonic_midi: int,
    mode: str,
) -> tuple[int, ...]:
    """Convert MIDI pitches to absolute scale degrees (inverse of degrees_to_midi)."""
    assert mode in ("major", "minor"), f"mode must be major or minor, got {mode!r}"
    scale: tuple[int, ...] = NATURAL_MINOR_SCALE if mode == "minor" else MAJOR_SCALE
    chroma_to_idx: dict[int, int] = {s: i for i, s in enumerate(scale)}
    result: list[int] = []
    for m in midi_pitches:
        semitones: int = m - tonic_midi
        octave_offset: int = semitones // 12
        chroma: int = semitones % 12
        assert chroma in chroma_to_idx, (
            f"MIDI {m} is not diatonic in {mode} from tonic_midi {tonic_midi}: "
            f"chroma={chroma}, scale={scale}"
        )
        result.append(octave_offset * 7 + chroma_to_idx[chroma])
    return tuple(result)


# ---------------------------------------------------------------------------
# Diatonic step counting
# ---------------------------------------------------------------------------

def diatonic_step_count(
    pitch_a: int,
    pitch_b: int,
    pitch_class_set: frozenset[int],
) -> int:
    """Count diatonic scale steps between two MIDI pitches (always non-negative).

    Returns 0 for unison, 1 for a step (2nd), 2 for a skip (3rd), etc.
    """
    if pitch_a == pitch_b:
        return 0
    low: int
    high: int
    low, high = min(pitch_a, pitch_b), max(pitch_a, pitch_b)
    count: int = 0
    for midi in range(low + 1, high + 1):
        if (midi % 12) in pitch_class_set:
            count += 1
    return count


# ---------------------------------------------------------------------------
# DiatonicPitch
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class DiatonicPitch:
    """Diatonic pitch as linear step count, key-relative."""
    step: int

    @property
    def degree(self) -> int:
        """Scale degree 1-7."""
        return (self.step % 7) + 1

    @property
    def octave(self) -> int:
        """Diatonic octave (number of complete scales above reference)."""
        return self.step // 7

    def interval_to(self, other: DiatonicPitch) -> int:
        """Signed diatonic interval. Positive = up, negative = down."""
        return other.step - self.step

    def transpose(self, steps: int) -> DiatonicPitch:
        """Move by diatonic steps."""
        return DiatonicPitch(step=self.step + steps)


# ---------------------------------------------------------------------------
# Key
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Key:
    """Immutable key representation with MIDI conversion."""
    tonic: str
    mode: str

    def __post_init__(self) -> None:
        assert self.tonic in NOTE_NAME_MAP, f"Invalid tonic: {self.tonic}"
        assert self.mode in ("major", "minor"), f"Invalid mode: {self.mode}"

    @property
    def tonic_pc(self) -> int:
        """Return pitch class of tonic (0-11)."""
        return NOTE_NAME_MAP[self.tonic]

    @property
    def scale(self) -> tuple[int, ...]:
        """Return scale intervals from tonic (natural minor for minor mode)."""
        return MAJOR_SCALE if self.mode == "major" else NATURAL_MINOR_SCALE

    @property
    def pitch_class_set(self) -> frozenset[int]:
        """Return pitch classes of the diatonic scale."""
        return frozenset((self.tonic_pc + interval) % 12 for interval in self.scale)

    @property
    def cadential_pitch_class_set(self) -> frozenset[int]:
        """Pitch classes with raised 7th for cadential context (minor keys only)."""
        if self.mode == "minor":
            return frozenset((self.tonic_pc + interval) % 12 for interval in HARMONIC_MINOR_SCALE)
        return self.pitch_class_set

    @property
    def bridge_pitch_set(self) -> frozenset[int]:
        """Return pentatonic subset for bridges (omits 4th and 7th degrees)."""
        pentatonic: tuple[int, ...] = (0, 2, 4, 7, 9) if self.mode == "major" else (0, 3, 5, 7, 10)
        return frozenset((self.tonic_pc + interval) % 12 for interval in pentatonic)

    def degree_to_pc(self, degree: int) -> int:
        """Return pitch class (0-11) for scale degree. No octave involved."""
        assert 1 <= degree <= 7, f"degree must be 1-7, got {degree}"
        return (self.tonic_pc + self.scale[degree - 1]) % 12

    def degree_to_midi(self, degree: int, octave: int, alter: int = 0) -> int:
        """Convert scale degree to MIDI pitch. alter adds semitones."""
        assert 1 <= degree <= 7, f"degree must be 1-7, got {degree}"
        semitones: int = self.scale[degree - 1]
        return self.tonic_pc + (octave + 1) * 12 + semitones + alter

    def diatonic_step(self, midi: int, steps: int) -> int:
        """Move MIDI pitch by diatonic steps within scale."""
        pc: int = (midi - self.tonic_pc) % 12
        octave: int = (midi - self.tonic_pc) // 12
        scale_idx: int = min(range(7), key=lambda i: abs(self.scale[i] - pc))
        new_idx: int = scale_idx + steps
        new_octave: int = octave + (new_idx // 7)
        new_idx = new_idx % 7
        return self.tonic_pc + new_octave * 12 + self.scale[new_idx]

    def diatonic_to_midi(self, dp: DiatonicPitch) -> int:
        """Convert DiatonicPitch to MIDI pitch number."""
        degree_idx: int = dp.step % 7
        diatonic_octave: int = dp.step // 7
        return self.tonic_pc + diatonic_octave * 12 + self.scale[degree_idx]

    def midi_to_diatonic(self, midi: int) -> DiatonicPitch:
        """Find nearest DiatonicPitch for a MIDI pitch."""
        adjusted: int = midi - self.tonic_pc
        diatonic_octave: int = adjusted // 12
        remainder: int = adjusted % 12
        best_idx: int = 0
        best_dist: int = 12
        for i, semitones in enumerate(self.scale):
            dist: int = abs(remainder - semitones)
            if dist < best_dist:
                best_dist = dist
                best_idx = i
        return DiatonicPitch(step=diatonic_octave * 7 + best_idx)

    def midi_to_degree(self, midi: int) -> int:
        """Convert MIDI pitch to scale degree (1-7), nearest diatonic."""
        pc: int = (midi - self.tonic_pc) % 12
        for i, semitones in enumerate(self.scale):
            if pc == semitones:
                return i + 1
        best_degree: int = 1
        best_dist: int = 12
        for i, semitones in enumerate(self.scale):
            dist: int = min(abs(pc - semitones), 12 - abs(pc - semitones))
            if dist < best_dist:
                best_dist = dist
                best_degree = i + 1
        return best_degree

    def modulate_to(self, target: str) -> Key:
        """Return new Key for modulation target (Roman numeral)."""
        targets: dict[str, tuple[int, str]] = MODULATION_TARGETS.get(self.mode, {})
        if target not in targets:
            raise ValueError(f"Unknown modulation target {target!r} for {self.mode}")
        semitones, new_mode = targets[target]
        new_pc: int = (self.tonic_pc + semitones) % 12
        names: tuple[str, ...] = NOTE_NAMES_FLAT if self.uses_flats() else NOTE_NAMES_SHARP
        return Key(tonic=names[new_pc], mode=new_mode)

    def uses_flats(self) -> bool:
        """Determine if this key uses flat spelling."""
        if self.mode == "minor":
            return self.tonic in FLAT_KEYS_MINOR
        return self.tonic in FLAT_KEYS_MAJOR


@dataclass(frozen=True)
class Range:
    """Pitch limits for a voice (MIDI pitch values)."""
    low: int
    high: int


def degrees_to_intervals(degrees: tuple[int, ...]) -> tuple[int, ...]:
    """Compute signed intervals between adjacent scale degrees."""
    return tuple(degrees[i + 1] - degrees[i] for i in range(len(degrees) - 1))
