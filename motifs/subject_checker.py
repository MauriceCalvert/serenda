"""subject_checker.py -- registration-time parallel perfect interval detector."""

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Optional
import yaml

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

CHECKER_LEAD_REGISTER: tuple[int, int] = (60, 74)   # C4 to D5
CHECKER_CS_REGISTER:   tuple[int, int] = (43, 57)   # G2 to A3

PERFECT_INTERVALS_MOD12: frozenset[int] = frozenset({0, 7})

CANONICAL_KEYS: list[str] = [
    "C", "G", "D", "A", "E", "F",
    "Am", "Em", "Bm", "Dm", "Gm",
]

DEGREE_MIN: int = 1
DEGREE_MAX: int = 7
MIDI_OCTAVE_MIN: int = -1
MIDI_OCTAVE_MAX: int = 9

MAJOR_STEPS: list[int] = [0, 2, 4, 5, 7, 9, 11]
MINOR_STEPS: list[int] = [0, 2, 3, 5, 7, 8, 10]

NOTE_NAME_TO_PC: dict[str, int] = {
    "C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11,
    "C#": 1, "D#": 3, "F#": 6, "G#": 8, "A#": 10,
    "Cb": 11, "Db": 1, "Eb": 3, "Gb": 6, "Ab": 8, "Bb": 10,
}

# ---------------------------------------------------------------------------
# Music math (self-contained subset)
# ---------------------------------------------------------------------------

def parse_key(key: str) -> tuple[int, str]:
    if key.endswith("m"):
        root_str, mode = key[:-1], "minor"
    else:
        root_str, mode = key, "major"
    assert root_str in NOTE_NAME_TO_PC, f"Unknown key root: {root_str!r}"
    return NOTE_NAME_TO_PC[root_str], mode


def degree_to_pitch_class(
    degree: int,
    key: str,
    raise_degree_7: bool,
) -> int:
    assert DEGREE_MIN <= degree <= DEGREE_MAX
    root_pc, mode = parse_key(key)
    steps = MAJOR_STEPS if mode == "major" else MINOR_STEPS
    pc = (root_pc + steps[degree - 1]) % 12
    if raise_degree_7 and mode == "minor" and degree == 7:
        pc = (pc + 1) % 12
    return pc


def degree_and_octave_to_midi(
    degree: int,
    octave: int,
    key: str,
    raise_degree_7: bool,
) -> int:
    assert DEGREE_MIN <= degree <= DEGREE_MAX
    assert MIDI_OCTAVE_MIN <= octave <= MIDI_OCTAVE_MAX
    pc = degree_to_pitch_class(degree=degree, key=key, raise_degree_7=raise_degree_7)
    midi = (octave + 1) * 12 + pc
    assert 0 <= midi <= 127
    return midi


def assign_octaves(
    degrees: list[int],
    key: str,
    register: tuple[int, int],
) -> list[int]:
    lo, hi = register
    centre = (lo + hi) // 2
    octaves: list[int] = []
    for i, d in enumerate(degrees):
        if i == 0:
            best_oct: Optional[int] = None
            best_dist = float("inf")
            for o in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1):
                pc = degree_to_pitch_class(degree=d, key=key, raise_degree_7=False)
                midi = (o + 1) * 12 + pc
                if midi < 0 or midi > 127:
                    continue
                if lo <= midi <= hi:
                    dist = abs(midi - centre)
                    if dist < best_dist or (dist == best_dist and best_oct is not None and o < best_oct):
                        best_dist = dist
                        best_oct = o
            if best_oct is None:
                for o in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1):
                    pc = degree_to_pitch_class(degree=d, key=key, raise_degree_7=False)
                    midi = (o + 1) * 12 + pc
                    if midi < 0 or midi > 127:
                        continue
                    dist = abs(midi - centre)
                    if dist < best_dist or (dist == best_dist and best_oct is not None and o < best_oct):
                        best_dist = dist
                        best_oct = o
            assert best_oct is not None
        else:
            prev_midi = degree_and_octave_to_midi(
                degree=degrees[i - 1], octave=octaves[i - 1],
                key=key, raise_degree_7=False,
            )
            best_oct = None
            best_dist = float("inf")
            for o in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1):
                pc = degree_to_pitch_class(degree=d, key=key, raise_degree_7=False)
                midi = (o + 1) * 12 + pc
                if midi < 0 or midi > 127:
                    continue
                if lo <= midi <= hi:
                    dist = abs(midi - prev_midi)
                    if dist < best_dist or (dist == best_dist and best_oct is not None and o < best_oct):
                        best_dist = dist
                        best_oct = o
            if best_oct is None:
                for o in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1):
                    pc = degree_to_pitch_class(degree=d, key=key, raise_degree_7=False)
                    midi = (o + 1) * 12 + pc
                    if midi < 0 or midi > 127:
                        continue
                    dist = abs(midi - prev_midi)
                    if dist < best_dist or (dist == best_dist and best_oct is not None and o < best_oct):
                        best_dist = dist
                        best_oct = o
            assert best_oct is not None
        octaves.append(best_oct)
    return octaves

# ---------------------------------------------------------------------------
# Data types
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class VoiceEvent:
    onset:  Fraction
    end:    Fraction
    degree: int
    midi:   int


@dataclass(frozen=True)
class IntervalPoint:
    onset:       Fraction
    interval_st: int
    dir_a:       int
    dir_b:       int


@dataclass(frozen=True)
class ParallelFault:
    onset_from:     Fraction
    onset_to:       Fraction
    interval_st:    int
    treatment:      str
    key:            str
    stretto_offset: Optional[Fraction]


@dataclass(frozen=True)
class EntryValidityMap:
    faults: tuple[ParallelFault, ...]

# ---------------------------------------------------------------------------
# Core functions
# ---------------------------------------------------------------------------

def build_voice_events(
    degrees:       list[int],
    durations:     list[Fraction],
    onset_offset:  Fraction,
    key:           str,
    reference_reg: tuple[int, int],
) -> list[VoiceEvent]:
    assert len(degrees) == len(durations)
    assert all(DEGREE_MIN <= d <= DEGREE_MAX for d in degrees)
    assert all(dur > Fraction(0) for dur in durations)
    assert onset_offset >= Fraction(0)
    octaves = assign_octaves(degrees=degrees, key=key, register=reference_reg)
    events: list[VoiceEvent] = []
    t = onset_offset
    for i, (d, dur) in enumerate(zip(degrees, durations)):
        midi = degree_and_octave_to_midi(
            degree=d, octave=octaves[i], key=key, raise_degree_7=False,
        )
        events.append(VoiceEvent(onset=t, end=t + dur, degree=d, midi=midi))
        t += dur
    return events


def find_common_offsets(
    events_a: list[VoiceEvent],
    events_b: list[VoiceEvent],
) -> list[Fraction]:
    candidates: set[Fraction] = set()
    for e in events_a:
        candidates.add(e.onset)
    for e in events_b:
        candidates.add(e.onset)
    def sounds_at(events: list[VoiceEvent], t: Fraction) -> bool:
        return any(e.onset <= t < e.end for e in events)
    return sorted(
        t for t in candidates
        if sounds_at(events_a, t) and sounds_at(events_b, t)
    )


def compute_interval_sequence(
    events_a:       list[VoiceEvent],
    events_b:       list[VoiceEvent],
    common_offsets: list[Fraction],
) -> list[IntervalPoint]:
    def midi_at(events: list[VoiceEvent], t: Fraction) -> int:
        for e in events:
            if e.onset <= t < e.end:
                return e.midi
        raise AssertionError(f"No event covering offset {t}")
    points: list[IntervalPoint] = []
    for i, t in enumerate(common_offsets):
        midi_a = midi_at(events_a, t)
        midi_b = midi_at(events_b, t)
        interval_st = abs(midi_a - midi_b)
        if i == 0:
            dir_a = dir_b = 0
        else:
            prev_a = midi_at(events_a, common_offsets[i - 1])
            prev_b = midi_at(events_b, common_offsets[i - 1])
            dir_a = 1 if midi_a > prev_a else (-1 if midi_a < prev_a else 0)
            dir_b = 1 if midi_b > prev_b else (-1 if midi_b < prev_b else 0)
        points.append(IntervalPoint(
            onset=t,
            interval_st=interval_st,
            dir_a=dir_a,
            dir_b=dir_b,
        ))
    return points


def detect_parallel_faults(
    points:         list[IntervalPoint],
    treatment:      str,
    key:            str,
    stretto_offset: Optional[Fraction],
) -> list[ParallelFault]:
    faults: list[ParallelFault] = []
    for i in range(1, len(points)):
        p = points[i]
        if (
            p.interval_st % 12 in PERFECT_INTERVALS_MOD12
            and p.dir_a == p.dir_b
            and p.dir_a != 0
        ):
            faults.append(ParallelFault(
                onset_from=points[i - 1].onset,
                onset_to=p.onset,
                interval_st=p.interval_st,
                treatment=treatment,
                key=key,
                stretto_offset=stretto_offset,
            ))
    return faults


def check_treatment(
    subject_degrees:   list[int],
    subject_durations: list[Fraction],
    cs_degrees:        list[int],
    cs_durations:      list[Fraction],
    stretto_offsets:   list[tuple[Fraction, float]],
    treatment:         str,
    key:               str,
    stretto_offset:    Optional[Fraction],
) -> list[ParallelFault]:
    if treatment == "statement":
        assert stretto_offset is None
        ev_a = build_voice_events(
            degrees=subject_degrees, durations=subject_durations,
            onset_offset=Fraction(0), key=key,
            reference_reg=CHECKER_LEAD_REGISTER,
        )
        ev_b = build_voice_events(
            degrees=cs_degrees, durations=cs_durations,
            onset_offset=Fraction(0), key=key,
            reference_reg=CHECKER_CS_REGISTER,
        )
    elif treatment == "inversion":
        assert stretto_offset is None
        anchor = subject_degrees[0]
        inv_degs = [((2 * anchor - d - 1) % 7) + 1 for d in subject_degrees]
        ev_a = build_voice_events(
            degrees=inv_degs, durations=subject_durations,
            onset_offset=Fraction(0), key=key,
            reference_reg=CHECKER_LEAD_REGISTER,
        )
        ev_b = build_voice_events(
            degrees=cs_degrees, durations=cs_durations,
            onset_offset=Fraction(0), key=key,
            reference_reg=CHECKER_CS_REGISTER,
        )
    elif treatment == "stretto":
        assert stretto_offset is not None
        ev_a = build_voice_events(
            degrees=subject_degrees, durations=subject_durations,
            onset_offset=Fraction(0), key=key,
            reference_reg=CHECKER_LEAD_REGISTER,
        )
        ev_b = build_voice_events(
            degrees=subject_degrees, durations=subject_durations,
            onset_offset=stretto_offset, key=key,
            reference_reg=CHECKER_CS_REGISTER,
        )
    else:
        return []
    common = find_common_offsets(events_a=ev_a, events_b=ev_b)
    if not common:
        return []
    points = compute_interval_sequence(
        events_a=ev_a, events_b=ev_b, common_offsets=common,
    )
    return detect_parallel_faults(
        points=points, treatment=treatment, key=key,
        stretto_offset=stretto_offset,
    )


def check_pair(
    subject_degrees:   list[int],
    subject_durations: list[Fraction],
    cs_degrees:        list[int],
    cs_durations:      list[Fraction],
    stretto_offsets:   list[tuple[Fraction, float]],
    keys:              list[str],
) -> EntryValidityMap:
    all_faults: list[ParallelFault] = []
    for key in keys:
        for treatment in ("statement", "inversion"):
            all_faults.extend(check_treatment(
                subject_degrees=subject_degrees,
                subject_durations=subject_durations,
                cs_degrees=cs_degrees,
                cs_durations=cs_durations,
                stretto_offsets=stretto_offsets,
                treatment=treatment,
                key=key,
                stretto_offset=None,
            ))
        for offset, _quality in stretto_offsets:
            all_faults.extend(check_treatment(
                subject_degrees=subject_degrees,
                subject_durations=subject_durations,
                cs_degrees=cs_degrees,
                cs_durations=cs_durations,
                stretto_offsets=stretto_offsets,
                treatment="stretto",
                key=key,
                stretto_offset=offset,
            ))
    sorted_faults = sorted(
        all_faults,
        key=lambda f: (f.onset_from, f.treatment, f.key),
    )
    return EntryValidityMap(faults=tuple(sorted_faults))

# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def interval_name(interval_st: int) -> str:
    mod = interval_st % 12
    base = {0: "octave/unison", 7: "fifth"}[mod]
    if interval_st >= 12:
        return f"compound {base} ({interval_st}st)"
    return f"{base} ({interval_st}st)"


def load_and_check(path: Path) -> None:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    subject_degrees   = data["subject_degrees"]
    subject_durations = [Fraction(d) for d in data["subject_durations"]]
    cs_degrees        = data["cs_degrees"]
    cs_durations      = [Fraction(d) for d in data["cs_durations"]]
    stretto_offsets   = [
        (Fraction(o[0]), float(o[1]))
        for o in data.get("stretto_offsets", [])
    ]
    name = path.stem
    validity = check_pair(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        cs_degrees=cs_degrees,
        cs_durations=cs_durations,
        stretto_offsets=stretto_offsets,
        keys=CANONICAL_KEYS,
    )
    print(f"\n{'='*64}")
    print(f"  {name}")
    print(f"  stretto offsets: {[str(o) for o, _ in stretto_offsets]}")
    print(f"{'='*64}")
    # Group by (treatment, key, stretto_offset)
    seen: dict[tuple, list[ParallelFault]] = {}
    for f in validity.faults:
        k = (f.treatment, f.key, f.stretto_offset)
        seen.setdefault(k, []).append(f)
    # Print all combinations checked, showing clean or faults
    all_combos: list[tuple] = []
    for key in CANONICAL_KEYS:
        for treatment in ("statement", "inversion"):
            all_combos.append((treatment, key, None))
        for offset, _ in stretto_offsets:
            all_combos.append(("stretto", key, offset))
    for combo in all_combos:
        treatment, key, offset = combo
        faults = seen.get(combo, [])
        offset_str = f" offset={offset}" if offset is not None else ""
        label = f"  {treatment:<12} {key:<5}{offset_str}"
        if not faults:
            print(f"{label:<38}  clean")
        else:
            for f in faults:
                beat = float(f.onset_to) * 4 + 1
                print(
                    f"{label:<38}  FAULT at beat {beat:.2f}  {interval_name(f.interval_st)}"
                    f"  parallel {'+' if True else ''}"
                )
            label = " " * 38
    total = len(validity.faults)
    print(f"\n  Total faults: {total}")


if __name__ == "__main__":
    for fname in ("subject09.yaml", "subject17.yaml", "subject19.yaml"):
        load_and_check(Path(f"{fname}"))
