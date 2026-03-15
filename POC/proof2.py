"""
proof2.py -- POC-2: Second-generation proof of concept.

Generates a 24-bar 2-voice baroque invention from subject09 in C major.
Writes POC/freude2.note and POC/freude2.mid.

SIMPLIFIED: weak-beat filling uses inline passing-tone logic, not the
diminution vocabulary. See task brief for details.

Run: python POC/proof2.py
"""

import logging
import math
import yaml
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Optional
import mido

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Paths (relative to project root)
# ---------------------------------------------------------------------------
BRAVA          = Path(__file__).resolve().parent.parent
DATA           = BRAVA / "data"
SUBJECT_PATH   = DATA / "subjects" / "subject17.yaml"
TEMPLATES_PATH = DATA / "cadences" / "templates.yaml"
OUTPUT_PATH    = Path(__file__).resolve().parent

# ---------------------------------------------------------------------------
# Constants (L002: no magic numbers)
# ---------------------------------------------------------------------------
SOPRANO_CENTRE_START: int = 64
SOPRANO_CENTRE_PEAK: int = 74
SOPRANO_CENTRE_END: int = 67
BASS_CENTRE_START: int = 48
BASS_CENTRE_PEAK: int = 55
BASS_CENTRE_END: int = 50
REGISTER_WIDTH: int = 14
REGISTER_HALF_WIDTH: int = REGISTER_WIDTH // 2
PROXIMITY_GAP_MAX: int = 16
REGISTER_MIN_WIDTH: int = 7
CLIMAX_BAR: int = 18
TOTAL_BARS_CONST: int = 24
TICKS_PER_QUARTER: int = 480
MIDI_GATE_RATIO: float = 0.95

MIDI_OCTAVE_MIN: int = -1
MIDI_OCTAVE_MAX: int = 9
DEGREE_MIN: int = 1
DEGREE_MAX: int = 7

VALID_DURATIONS = frozenset({
    Fraction(1, 1), Fraction(3, 4), Fraction(1, 2), Fraction(3, 8),
    Fraction(1, 4), Fraction(3, 16), Fraction(1, 8), Fraction(3, 32),
    Fraction(1, 16), Fraction(1, 32),
})

# ---------------------------------------------------------------------------
# Domain types (domain.md)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Note:
    pitch:    int
    onset:    Fraction
    duration: Fraction
    voice:    int
    degree:   int


@dataclass(frozen=True)
class SubjectPair:
    subject_degrees:        list[int]
    subject_durations:      list[Fraction]
    cs_degrees:             list[int]
    cs_durations:           list[Fraction]
    bar_length:             Fraction
    inversion_interval:     int
    answer_type:            str
    stretto_offsets:        list[tuple[Fraction, float]]
    tonal_answer_mutations: list[tuple[int, int]]
    skeleton:               list[tuple[Fraction, int]]


@dataclass(frozen=True)
class SectionSlot:
    section_type: str
    start_bar:    int
    bars:         int
    local_key:    str
    treatment:    Optional[str]
    lead_voice:   int
    is_climax:    bool

# ---------------------------------------------------------------------------
# music_math.py
# ---------------------------------------------------------------------------

MAJOR_STEPS: list[int] = [0, 2, 4, 5, 7, 9, 11]
MINOR_STEPS: list[int] = [0, 2, 3, 5, 7, 8, 10]

NOTE_NAME_TO_PC: dict[str, int] = {
    "C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11,
    "C#": 1, "D#": 3, "F#": 6, "G#": 8, "A#": 10,
    "Cb": 11, "Db": 1, "Eb": 3, "Gb": 6, "Ab": 8, "Bb": 10,
}

NOTE_NAMES_SHARP: list[str] = [
    "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B",
]


def parse_key(key: str) -> tuple[int, str]:
    """music_math.parse_key -> (root_pitch_class, mode)"""
    if key.endswith("m"):
        root_str, mode = key[:-1], "minor"
    else:
        root_str, mode = key, "major"
    assert root_str in NOTE_NAME_TO_PC, f"Unknown key root: {root_str!r}"
    return NOTE_NAME_TO_PC[root_str], mode


def degree_to_pitch_class(
    degree: int, key: str, raise_degree_7: bool,
) -> int:
    """music_math.degree_to_pitch_class"""
    assert DEGREE_MIN <= degree <= DEGREE_MAX, f"degree {degree} outside [1,7]"
    root_pc, mode = parse_key(key)
    steps = MAJOR_STEPS if mode == "major" else MINOR_STEPS
    pc = (root_pc + steps[degree - 1]) % 12
    if raise_degree_7 and mode == "minor" and degree == 7:
        pc = (pc + 1) % 12
    return pc


def degree_and_octave_to_midi(
    degree: int, octave: int, key: str, raise_degree_7: bool,
) -> int:
    """music_math.degree_and_octave_to_midi -- all precondition asserts."""
    assert isinstance(degree, int), f"degree must be int, got {type(degree)}"
    assert degree != 0, (
        "degree is 0: degrees are 1-based (1=tonic, 7=leading tone); "
        "a 0-based degree is a programming error"
    )
    assert DEGREE_MIN <= degree <= DEGREE_MAX, f"degree {degree} outside [1,7]"
    assert isinstance(octave, int), f"octave must be int, got {type(octave)}"
    assert MIDI_OCTAVE_MIN <= octave <= MIDI_OCTAVE_MAX, (
        f"octave {octave} outside [{MIDI_OCTAVE_MIN},{MIDI_OCTAVE_MAX}]"
    )
    assert isinstance(key, str) and len(key) > 0, (
        f"key must be a non-empty str, got {key!r}"
    )
    assert isinstance(raise_degree_7, bool), (
        f"raise_degree_7 must be bool (True/False), not {type(raise_degree_7)}; "
        "int 0/1 is not accepted"
    )
    pc = degree_to_pitch_class(degree=degree, key=key, raise_degree_7=raise_degree_7)
    midi = (octave + 1) * 12 + pc
    assert 0 <= midi <= 127, (
        f"MIDI pitch {midi} out of range [0,127]: degree={degree}, octave={octave}, "
        f"key={key}, raise_degree_7={raise_degree_7}, pitch_class={pc}"
    )
    return midi


def bar_onset(bar: int, bar_length: Fraction) -> Fraction:
    """music_math.bar_onset -- 1-based."""
    assert bar >= 1, f"bar must be >= 1, got {bar}"
    return (bar - 1) * bar_length


def pitch_to_notename(pitch: int) -> str:
    return NOTE_NAMES_SHARP[pitch % 12] + str(pitch // 12 - 1)

# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def load_subject(path: Path) -> SubjectPair:
    raw = path.read_text(encoding="utf-8")
    data = yaml.safe_load(raw)
    assert data is not None, f"Empty YAML at {path}"
    assert "subject_degrees" in data, f"Missing subject_degrees in {path}"
    assert "subject_durations" in data, f"Missing subject_durations in {path}"
    assert "cs_degrees" in data, f"Missing cs_degrees in {path}"
    assert "cs_durations" in data, f"Missing cs_durations in {path}"
    return SubjectPair(
        subject_degrees=data["subject_degrees"],
        subject_durations=[Fraction(d) for d in data["subject_durations"]],
        cs_degrees=data["cs_degrees"],
        cs_durations=[Fraction(d) for d in data["cs_durations"]],
        bar_length=Fraction(1),
        inversion_interval=data["inversion_interval"],
        answer_type=data["answer_type"],
        stretto_offsets=[
            (Fraction(o[0]), float(o[1]))
            for o in data.get("stretto_offsets", [])
        ],
        tonal_answer_mutations=data.get("tonal_answer_mutations", []),
        skeleton=[
            (Fraction(s[0]), s[1]) for s in data.get("skeleton", [])
        ],
    )


def load_templates(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    data = yaml.safe_load(raw)
    assert data is not None, f"Empty YAML at {path}"
    return data

# ---------------------------------------------------------------------------
# register_target -- proper piecewise interpolation with S11
# ---------------------------------------------------------------------------

def _interpolate_centre(
    bar: int, total_bars: int,
    start_val: int, peak_val: int, end_val: int,
    climax_bar: int,
) -> int:
    """Piecewise linear interpolation: start -> peak at climax -> end."""
    if total_bars <= 1:
        return start_val
    if bar <= climax_bar:
        frac = (bar - 1) / max(climax_bar - 1, 1)
        return round(start_val + frac * (peak_val - start_val))
    frac = (bar - climax_bar) / max(total_bars - climax_bar, 1)
    return round(peak_val + frac * (end_val - peak_val))


def register_target(
    voice: int, bar: int, total_bars: int,
) -> tuple[int, int]:
    """Returns (lo, hi) MIDI register for voice at bar.

    Voice 0 (soprano): centre interpolates 64 -> 74 (climax) -> 67.
    Voice 1 (bass): centre interpolates 48 -> 55 (climax) -> 50.
    Width: 14 semitones throughout.
    """
    if voice == 0:
        centre = _interpolate_centre(
            bar=bar, total_bars=total_bars,
            start_val=SOPRANO_CENTRE_START,
            peak_val=SOPRANO_CENTRE_PEAK,
            end_val=SOPRANO_CENTRE_END,
            climax_bar=CLIMAX_BAR,
        )
    else:
        centre = _interpolate_centre(
            bar=bar, total_bars=total_bars,
            start_val=BASS_CENTRE_START,
            peak_val=BASS_CENTRE_PEAK,
            end_val=BASS_CENTRE_END,
            climax_bar=CLIMAX_BAR,
        )
    return (centre - REGISTER_HALF_WIDTH, centre + REGISTER_HALF_WIDTH)


def compute_registers(
    bar: int, total_bars: int, voices: set[int],
) -> dict[int, tuple[int, int]]:
    """Compute registers for active voices with S11 proximity enforcement."""
    regs: dict[int, tuple[int, int]] = {}
    for v in voices:
        regs[v] = register_target(voice=v, bar=bar, total_bars=total_bars)

    # S11: if voice 0 floor - voice 1 ceiling > PROXIMITY_GAP_MAX, compress
    if 0 in regs and 1 in regs:
        lo0, hi0 = regs[0]
        lo1, hi1 = regs[1]
        gap = lo0 - hi1
        while gap > PROXIMITY_GAP_MAX:
            width0 = hi0 - lo0
            width1 = hi1 - lo1
            if width0 <= REGISTER_MIN_WIDTH and width1 <= REGISTER_MIN_WIDTH:
                raise ValueError(
                    f"S11 compression failed: voice 0 ({lo0},{hi0}), "
                    f"voice 1 ({lo1},{hi1}), gap={gap}"
                )
            if width0 > REGISTER_MIN_WIDTH:
                lo0 -= 1
            if width1 > REGISTER_MIN_WIDTH:
                hi1 += 1
            gap = lo0 - hi1
        regs[0] = (lo0, hi0)
        regs[1] = (lo1, hi1)

    return regs

# ---------------------------------------------------------------------------
# assign_octaves -- with register preference for subsequent notes
# ---------------------------------------------------------------------------

def assign_octaves(
    degrees: list[int], key: str, register: tuple[int, int],
) -> list[int]:
    """entry_planner.assign_octaves -- greedy nearest-octave with register preference.

    Step 1: first note within [lo, hi], nearest to centre.
    Step 3 (subsequent): prefer in-register; then 1-octave tolerance; then global.
    Ties: prefer lower octave.
    """
    lo, hi = register
    centre = (lo + hi) // 2
    raise_lt = parse_key(key)[1] == "minor"
    octaves: list[int] = []

    for i, d in enumerate(degrees):
        if i == 0:
            best_oct: Optional[int] = None
            best_dist = float("inf")
            for o in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1):
                pc = degree_to_pitch_class(degree=d, key=key, raise_degree_7=raise_lt)
                midi = (o + 1) * 12 + pc
                if midi < 0 or midi > 127:
                    continue
                if lo <= midi <= hi:
                    dist = abs(midi - centre)
                    if dist < best_dist or (dist == best_dist and best_oct is not None and o < best_oct):
                        best_dist = dist
                        best_oct = o
            assert best_oct is not None, (
                f"assign_octaves: no octave for degree {d} key {key} in register ({lo},{hi})"
            )
        else:
            prev_midi = degree_and_octave_to_midi(
                degree=degrees[i - 1], octave=octaves[i - 1],
                key=key, raise_degree_7=raise_lt,
            )
            # Phase 1: in-register octaves
            best_oct = None
            best_dist = float("inf")
            for o in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1):
                pc = degree_to_pitch_class(degree=d, key=key, raise_degree_7=raise_lt)
                midi = (o + 1) * 12 + pc
                if midi < 0 or midi > 127:
                    continue
                if lo <= midi <= hi:
                    dist = abs(midi - prev_midi)
                    if dist < best_dist or (dist == best_dist and best_oct is not None and o < best_oct):
                        best_dist = dist
                        best_oct = o

            if best_oct is None:
                # Phase 2: one-octave tolerance
                for o in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1):
                    pc = degree_to_pitch_class(degree=d, key=key, raise_degree_7=raise_lt)
                    midi = (o + 1) * 12 + pc
                    if midi < 0 or midi > 127:
                        continue
                    if (lo - 12) <= midi <= (hi + 12):
                        dist = abs(midi - prev_midi)
                        if dist < best_dist or (dist == best_dist and best_oct is not None and o < best_oct):
                            best_dist = dist
                            best_oct = o

            if best_oct is None:
                # Phase 3: global nearest
                for o in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1):
                    pc = degree_to_pitch_class(degree=d, key=key, raise_degree_7=raise_lt)
                    midi = (o + 1) * 12 + pc
                    if midi < 0 or midi > 127:
                        continue
                    dist = abs(midi - prev_midi)
                    if dist < best_dist or (dist == best_dist and best_oct is not None and o < best_oct):
                        best_dist = dist
                        best_oct = o

            assert best_oct is not None, (
                f"assign_octaves: no octave for degree {d} key {key}"
            )

        octaves.append(best_oct)

    return octaves

# ---------------------------------------------------------------------------
# Key utilities
# ---------------------------------------------------------------------------

def key_at_bar(bar: int, key_journey: list[tuple[int, str]]) -> str:
    current = key_journey[0][1]
    for journey_bar, key in key_journey:
        if journey_bar <= bar:
            current = key
    return current

# ---------------------------------------------------------------------------
# skeleton -- hardcoded 24-bar 2-voice C-major invention (same as proof.py)
# ---------------------------------------------------------------------------

def build_skeleton(
    pair: SubjectPair,
) -> tuple[int, list[tuple[int, str]], list[SectionSlot]]:
    """Returns (total_bars, key_journey, slots). Hardcoded per task brief."""
    subject_beats = sum(pair.subject_durations)
    entry_bars = math.ceil(subject_beats / pair.bar_length)
    assert entry_bars == 2, f"Expected 2-bar entries for subject09, got {entry_bars}"

    key_journey: list[tuple[int, str]] = [
        (1, "C"), (5, "G"), (9, "Am"), (13, "C"),
    ]

    slots: list[SectionSlot] = [
        # Exposition
        SectionSlot(section_type="entry", start_bar=1, bars=2, local_key="C",
                    treatment="statement", lead_voice=0, is_climax=False),
        SectionSlot(section_type="entry", start_bar=3, bars=2, local_key="C",
                    treatment="statement", lead_voice=1, is_climax=False),
        # Development
        SectionSlot(section_type="episode", start_bar=5, bars=2, local_key="C",
                    treatment=None, lead_voice=0, is_climax=False),
        SectionSlot(section_type="entry", start_bar=7, bars=2, local_key="G",
                    treatment="inversion", lead_voice=0, is_climax=False),
        SectionSlot(section_type="episode", start_bar=9, bars=2, local_key="G",
                    treatment=None, lead_voice=0, is_climax=False),
        SectionSlot(section_type="entry", start_bar=11, bars=2, local_key="Am",
                    treatment="inversion", lead_voice=1, is_climax=False),
        SectionSlot(section_type="episode", start_bar=13, bars=2, local_key="Am",
                    treatment=None, lead_voice=0, is_climax=False),
        SectionSlot(section_type="entry", start_bar=15, bars=2, local_key="C",
                    treatment="stretto", lead_voice=0, is_climax=True),
        SectionSlot(section_type="episode", start_bar=17, bars=4, local_key="C",
                    treatment=None, lead_voice=0, is_climax=False),
        # Peroration
        SectionSlot(section_type="entry", start_bar=21, bars=2, local_key="C",
                    treatment="statement", lead_voice=1, is_climax=False),
        # Final cadence: bars 23-24
        SectionSlot(section_type="cadence", start_bar=23, bars=2, local_key="C",
                    treatment=None, lead_voice=0, is_climax=False),
    ]

    # Validate: no gaps, no overlaps
    covered: set[int] = set()
    for s in slots:
        for b in range(s.start_bar, s.start_bar + s.bars):
            assert b not in covered, f"Skeleton overlap at bar {b}"
            covered.add(b)
    missing = set(range(1, TOTAL_BARS_CONST + 1)) - covered
    assert not missing, f"Skeleton gap: bars {sorted(missing)}"

    return TOTAL_BARS_CONST, key_journey, slots

# ---------------------------------------------------------------------------
# apply_tonal_mutations (entry_renderer)
# ---------------------------------------------------------------------------

def apply_tonal_mutations(
    notes: list[Note],
    mutations: list[tuple[int, int]],
) -> list[Note]:
    """Apply tonal answer mutations. Updates both pitch and degree."""
    result = list(notes)
    for note_idx, delta_diatonic in mutations:
        if note_idx < len(result):
            n = result[note_idx]
            new_pitch = n.pitch + delta_diatonic * 2
            new_degree = ((n.degree + delta_diatonic - 1) % 7) + 1
            result[note_idx] = Note(
                pitch=new_pitch,
                onset=n.onset,
                duration=n.duration,
                voice=n.voice,
                degree=new_degree,
            )
    return result

# ---------------------------------------------------------------------------
# render_entry (entry_renderer)
# ---------------------------------------------------------------------------

def render_entry(
    slot: SectionSlot,
    pair: SubjectPair,
    total_bars: int,
    is_answer: bool,
) -> list[Note]:
    """Render entry: statement, inversion, stretto. No verify_consonance."""
    assert slot.section_type == "entry"
    key = slot.local_key
    raise_lt = parse_key(key)[1] == "minor"
    lead = slot.lead_voice

    # Derive CS voice from register keys, not arithmetic (D011)
    active_voices = {0, 1}
    cs_voices = active_voices - {lead}
    assert len(cs_voices) == 1, f"Expected 1 CS voice, got {cs_voices}"
    cs_voice = next(iter(cs_voices))

    regs = compute_registers(bar=slot.start_bar, total_bars=total_bars, voices=active_voices)

    entry_onset = bar_onset(bar=slot.start_bar, bar_length=pair.bar_length)
    end_offset = entry_onset + slot.bars * pair.bar_length
    notes: list[Note] = []

    if slot.treatment == "stretto":
        best_delay = max(pair.stretto_offsets, key=lambda t: t[1])[0]
        oct_lead = assign_octaves(degrees=pair.subject_degrees, key=key, register=regs[lead])
        oct_cs = assign_octaves(degrees=pair.subject_degrees, key=key, register=regs[cs_voice])

        # Lead voice
        t = entry_onset
        for i, (d, dur) in enumerate(zip(pair.subject_degrees, pair.subject_durations)):
            pitch = degree_and_octave_to_midi(degree=d, octave=oct_lead[i], key=key, raise_degree_7=raise_lt)
            notes.append(Note(pitch=pitch, onset=t, duration=dur, voice=lead, degree=d))
            t += dur

        # Imitating voice: subject degrees re-placed in CS register
        cs_onset = entry_onset + best_delay
        t_cs = Fraction(0)
        for i, (d, dur) in enumerate(zip(pair.subject_degrees, pair.subject_durations)):
            on = cs_onset + t_cs
            if on >= end_offset:
                break
            pitch = degree_and_octave_to_midi(degree=d, octave=oct_cs[i], key=key, raise_degree_7=raise_lt)
            eff_dur = min(dur, end_offset - on)
            notes.append(Note(pitch=pitch, onset=on, duration=eff_dur, voice=cs_voice, degree=d))
            t_cs += dur

    elif slot.treatment == "inversion":
        anchor = pair.subject_degrees[0]
        inv_degs = [((2 * anchor - d - 1) % 7) + 1 for d in pair.subject_degrees]
        oct_lead = assign_octaves(degrees=inv_degs, key=key, register=regs[lead])
        oct_cs = assign_octaves(degrees=pair.cs_degrees, key=key, register=regs[cs_voice])

        t = entry_onset
        for i, (d_inv, dur) in enumerate(zip(inv_degs, pair.subject_durations)):
            pitch = degree_and_octave_to_midi(degree=d_inv, octave=oct_lead[i], key=key, raise_degree_7=raise_lt)
            notes.append(Note(pitch=pitch, onset=t, duration=dur, voice=lead, degree=d_inv))
            t += dur

        t = entry_onset
        for i, (d, dur) in enumerate(zip(pair.cs_degrees, pair.cs_durations)):
            pitch = degree_and_octave_to_midi(degree=d, octave=oct_cs[i], key=key, raise_degree_7=raise_lt)
            notes.append(Note(pitch=pitch, onset=t, duration=dur, voice=cs_voice, degree=d))
            t += dur

    else:
        # statement
        oct_lead = assign_octaves(degrees=pair.subject_degrees, key=key, register=regs[lead])
        oct_cs = assign_octaves(degrees=pair.cs_degrees, key=key, register=regs[cs_voice])

        # Lead voice
        subj_notes: list[Note] = []
        t = entry_onset
        for i, (d, dur) in enumerate(zip(pair.subject_degrees, pair.subject_durations)):
            pitch = degree_and_octave_to_midi(degree=d, octave=oct_lead[i], key=key, raise_degree_7=raise_lt)
            subj_notes.append(Note(pitch=pitch, onset=t, duration=dur, voice=lead, degree=d))
            t += dur

        if is_answer:
            subj_notes = apply_tonal_mutations(
                notes=subj_notes,
                mutations=pair.tonal_answer_mutations,
            )

        notes.extend(subj_notes)

        # CS voice
        t = entry_onset
        for i, (d, dur) in enumerate(zip(pair.cs_degrees, pair.cs_durations)):
            pitch = degree_and_octave_to_midi(degree=d, octave=oct_cs[i], key=key, raise_degree_7=raise_lt)
            notes.append(Note(pitch=pitch, onset=t, duration=dur, voice=cs_voice, degree=d))
            t += dur

    # R016 time-window contract
    trimmed: list[Note] = []
    for n in notes:
        if n.onset >= end_offset:
            continue
        if n.onset + n.duration > end_offset:
            trimmed.append(Note(
                pitch=n.pitch, onset=n.onset,
                duration=end_offset - n.onset,
                voice=n.voice, degree=n.degree,
            ))
        else:
            trimmed.append(n)

    # Step 8a: voice-crossing check (log, don't abort per D015)
    onsets_map: dict[Fraction, dict[int, int]] = {}
    for n in trimmed:
        onsets_map.setdefault(n.onset, {})[n.voice] = n.pitch
    for onset_val, pitches in onsets_map.items():
        if 0 in pitches and 1 in pitches:
            if pitches[0] < pitches[1]:
                log.warning(
                    "Voice crossing at onset %s: voice 0 pitch %d < voice 1 pitch %d",
                    onset_val, pitches[0], pitches[1],
                )

    return trimmed

# ---------------------------------------------------------------------------
# episode_renderer helpers
# ---------------------------------------------------------------------------

def fragment_from(
    pair: SubjectPair, source: str,
) -> tuple[list[int], list[Fraction]]:
    """episode_planner.fragment_from -> (degrees, durations)"""
    assert source in {"subject_head", "cs_tail"}, f"Unknown source {source!r}"
    threshold = pair.bar_length / 2

    if source == "subject_head":
        degs: list[int] = []
        durs: list[Fraction] = []
        for d, dur in zip(pair.subject_degrees, pair.subject_durations):
            degs.append(d)
            durs.append(dur)
            if dur >= threshold or len(degs) >= 4:
                break
        return degs, durs

    # cs_tail
    beat_dur = pair.bar_length / 4
    total_cs = sum(pair.cs_durations)
    beat_start = total_cs - beat_dur
    degs = []
    durs = []
    acc = Fraction(0)
    for d, dur in zip(pair.cs_degrees, pair.cs_durations):
        if acc >= beat_start:
            degs.append(d)
            durs.append(dur)
        acc += dur
    degs, durs = degs[-4:], durs[-4:]
    if len(degs) < 2:
        degs = list(pair.cs_degrees[-2:])
        durs = list(pair.cs_durations[-2:])
    return degs, durs


def transpose_fragment(
    degrees: list[int], diatonic_steps: int,
) -> list[tuple[int, int]]:
    """episode_renderer.transpose_fragment -> [(degree, octave_offset)]"""
    result: list[tuple[int, int]] = []
    for d in degrees:
        shifted = d + diatonic_steps
        oct_offset = 0
        while shifted > 7:
            shifted -= 7
            oct_offset += 1
        while shifted < 1:
            shifted += 7
            oct_offset -= 1
        result.append((shifted, oct_offset))
    return result

# ---------------------------------------------------------------------------
# Simplified fill_weak_beats
# ---------------------------------------------------------------------------

def _find_passing_octave(
    passing_deg: int,
    key: str,
    raise_lt: bool,
    pitch_a: int,
    pitch_b: int,
) -> Optional[int]:
    """Find octave for a passing tone between two bounding pitches."""
    pt_pc = degree_to_pitch_class(degree=passing_deg, key=key, raise_degree_7=raise_lt)
    p_lo = min(pitch_a, pitch_b)
    p_hi = max(pitch_a, pitch_b)
    mid_point = (pitch_a + pitch_b) / 2

    # Phase 1: between bounding pitches
    best_oct: Optional[int] = None
    best_dist = float("inf")
    for o in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1):
        midi = (o + 1) * 12 + pt_pc
        if midi < 0 or midi > 127:
            continue
        if p_lo <= midi <= p_hi:
            dist = abs(midi - mid_point)
            if dist < best_dist or (dist == best_dist and best_oct is not None and o < best_oct):
                best_dist = dist
                best_oct = o

    if best_oct is not None:
        return best_oct

    # Phase 2: nearest to midpoint, but only within ±6 semitones of bounds
    # to avoid large leaps. If nothing fits, return None (sustain).
    max_dist_from_bounds = 6
    for o in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1):
        midi = (o + 1) * 12 + pt_pc
        if midi < 0 or midi > 127:
            continue
        if midi < p_lo - max_dist_from_bounds or midi > p_hi + max_dist_from_bounds:
            continue
        dist = abs(midi - mid_point)
        if dist < best_dist or (dist == best_dist and best_oct is not None and o < best_oct):
            best_dist = dist
            best_oct = o

    return best_oct


def fill_weak_beats_simplified(
    strong_notes: list[Note],
    bar_length: Fraction,
    key: str,
    voice: int,
    bar_start_onset: Fraction,
) -> list[Note]:
    """Simplified weak-beat filling per task brief.

    For each gap between consecutive strong-beat notes, compute delta.
    Insert a passing tone at degree current_degree + round(delta/2), clamped [1,7].
    Duration = one crotchet. Octave: between bounding pitches.
    """
    raise_lt = parse_key(key)[1] == "minor"
    result: list[Note] = list(strong_notes)

    # Weak beats in 4/4: offset 1/4 and 3/4 within the bar
    weak_offsets = [Fraction(1, 4), Fraction(3, 4)]

    for idx in range(len(strong_notes) - 1):
        a = strong_notes[idx]
        b = strong_notes[idx + 1]
        delta = b.degree - a.degree

        for w_off in weak_offsets:
            weak_onset = bar_start_onset + w_off
            if a.onset <= weak_onset < b.onset:
                if delta == 0:
                    continue
                # For abs(delta)==1, round(delta/2) is 0 (banker's rounding),
                # producing the same note. Use a neighbour tone in the
                # opposite direction (turn figure: e.g. 5->6->4 for delta=-1).
                if abs(delta) == 1:
                    passing_deg = a.degree - delta  # opposite direction neighbour
                else:
                    passing_deg = a.degree + (delta // 2 if delta > 0 else -(-delta // 2))
                passing_deg = max(1, min(7, passing_deg))
                best_oct = _find_passing_octave(
                    passing_deg=passing_deg, key=key, raise_lt=raise_lt,
                    pitch_a=a.pitch, pitch_b=b.pitch,
                )
                if best_oct is not None:
                    pt_pitch = degree_and_octave_to_midi(
                        degree=passing_deg, octave=best_oct,
                        key=key, raise_degree_7=raise_lt,
                    )
                    result.append(Note(
                        pitch=pt_pitch, onset=weak_onset,
                        duration=Fraction(1, 4), voice=voice,
                        degree=passing_deg,
                    ))

    # Beat 4 passing tone: from last strong note toward next bar's first expected degree
    if strong_notes:
        beat4_onset = bar_start_onset + Fraction(3, 4)
        last = strong_notes[-1]
        if last.onset + last.duration <= beat4_onset:
            # No note covers beat 4; insert a neighbour tone
            nb_deg = last.degree + 1 if last.degree < 7 else last.degree - 1
            nb_deg = max(1, min(7, nb_deg))
            best_oct = _find_passing_octave(
                passing_deg=nb_deg, key=key, raise_lt=raise_lt,
                pitch_a=last.pitch, pitch_b=last.pitch,
            )
            if best_oct is not None:
                nb_pitch = degree_and_octave_to_midi(
                    degree=nb_deg, octave=best_oct,
                    key=key, raise_degree_7=raise_lt,
                )
                result.append(Note(
                    pitch=nb_pitch, onset=beat4_onset,
                    duration=Fraction(1, 4), voice=voice,
                    degree=nb_deg,
                ))

    return result

# ---------------------------------------------------------------------------
# render_episode
# ---------------------------------------------------------------------------

KEY_DISTANCES: dict[str, int] = {
    "C->G": 4, "G->Am": -3, "Am->C": 3,
    "C->C": 1, "G->G": 1, "Am->Am": 1,
}


def transposition_per_bar(from_key: str, to_key: str, bars: int) -> int:
    """episode_planner.transposition_for -- SIMPLIFIED."""
    d = KEY_DISTANCES.get(f"{from_key}->{to_key}", 1)
    raw = round(d / bars) if bars > 0 else 1
    if raw == 0:
        return 1 if d >= 0 else -1
    if abs(raw) in {4, 5}:
        return -4
    return raw


def _place_on_strong_beats(
    frag_degs: list[int],
    oct_base: list[int],
    diatonic_steps: int,
    bar_start: Fraction,
    end_off: Fraction,
    key_bar: str,
    raise_lt: bool,
    voice: int,
    bar_length: Fraction,
    register: tuple[int, int],
) -> list[Note]:
    """Place first 2 fragment degrees on beats 1 and 3 with crotchet duration.

    If transposition pushes a note outside register, adjust octave to stay within bounds.
    """
    crotchet = Fraction(1, 4)
    strong_offsets = [Fraction(0), Fraction(1, 2)]
    tf = transpose_fragment(degrees=frag_degs, diatonic_steps=diatonic_steps)
    lo, hi = register

    strong_notes: list[Note] = []
    for beat_idx, s_off in enumerate(strong_offsets):
        if beat_idx >= len(tf):
            break
        on = bar_start + s_off
        if on >= end_off:
            break
        td, oct_off = tf[beat_idx]
        base_idx = beat_idx % len(oct_base)
        final_oct = max(MIDI_OCTAVE_MIN, min(MIDI_OCTAVE_MAX, oct_base[base_idx] + oct_off))
        pitch = degree_and_octave_to_midi(
            degree=td, octave=final_oct, key=key_bar, raise_degree_7=raise_lt,
        )
        # Clamp to register: adjust octave if outside bounds
        if pitch > hi:
            while pitch > hi and final_oct > MIDI_OCTAVE_MIN:
                final_oct -= 1
                pitch = degree_and_octave_to_midi(
                    degree=td, octave=final_oct, key=key_bar, raise_degree_7=raise_lt,
                )
        elif pitch < lo:
            while pitch < lo and final_oct < MIDI_OCTAVE_MAX:
                final_oct += 1
                pitch = degree_and_octave_to_midi(
                    degree=td, octave=final_oct, key=key_bar, raise_degree_7=raise_lt,
                )
        eff_dur = min(crotchet, end_off - on)
        strong_notes.append(Note(
            pitch=pitch, onset=on, duration=eff_dur,
            voice=voice, degree=td,
        ))

    return strong_notes


def render_episode(
    slot: SectionSlot,
    pair: SubjectPair,
    key_journey: list[tuple[int, str]],
    total_bars: int,
    frag_source: str,
) -> list[Note]:
    """Render episode with weak-beat filling.

    SIMPLIFIED: places first 2 fragment degrees on beats 1 and 3 of each bar
    (crotchet duration each), fills beats 2 and 4 with passing tones.
    """
    assert slot.section_type == "episode"

    frag_degs, _frag_durs = fragment_from(pair=pair, source=frag_source)
    from_key = key_at_bar(bar=slot.start_bar, key_journey=key_journey)
    to_key = key_at_bar(bar=slot.start_bar + slot.bars - 1, key_journey=key_journey)
    trans = transposition_per_bar(from_key=from_key, to_key=to_key, bars=slot.bars)

    lead = slot.lead_voice
    active_voices = {0, 1}
    cs_voices = active_voices - {lead}
    cs_voice = next(iter(cs_voices))

    ep_onset = bar_onset(bar=slot.start_bar, bar_length=pair.bar_length)
    end_off = ep_onset + slot.bars * pair.bar_length

    regs = compute_registers(bar=slot.start_bar, total_bars=total_bars, voices=active_voices)
    oct_lead_base = assign_octaves(degrees=frag_degs, key=from_key, register=regs[lead])
    oct_cs_base = assign_octaves(degrees=frag_degs, key=from_key, register=regs[cs_voice])

    notes: list[Note] = []

    for bar_idx in range(slot.bars):
        bar_start = ep_onset + bar_idx * pair.bar_length
        key_bar = key_at_bar(bar=slot.start_bar + bar_idx, key_journey=key_journey)
        raise_lt = parse_key(key_bar)[1] == "minor"

        # Lead voice: fragment degrees on strong beats
        lead_strong = _place_on_strong_beats(
            frag_degs=frag_degs, oct_base=oct_lead_base,
            diatonic_steps=bar_idx * trans,
            bar_start=bar_start, end_off=end_off,
            key_bar=key_bar, raise_lt=raise_lt,
            voice=lead, bar_length=pair.bar_length,
            register=regs[lead],
        )

        # Fill weak beats
        lead_filled = fill_weak_beats_simplified(
            strong_notes=lead_strong,
            bar_length=pair.bar_length,
            key=key_bar, voice=lead,
            bar_start_onset=bar_start,
        )
        notes.extend(lead_filled)

        # CS voice (imitating): 1 bar lag
        lag_idx = bar_idx - 1
        if lag_idx >= 0:
            cs_key = key_at_bar(bar=slot.start_bar + lag_idx, key_journey=key_journey)
            cs_raise_lt = parse_key(cs_key)[1] == "minor"

            cs_strong = _place_on_strong_beats(
                frag_degs=frag_degs, oct_base=oct_cs_base,
                diatonic_steps=lag_idx * trans,
                bar_start=bar_start, end_off=end_off,
                key_bar=cs_key, raise_lt=cs_raise_lt,
                voice=cs_voice, bar_length=pair.bar_length,
                register=regs[cs_voice],
            )

            cs_filled = fill_weak_beats_simplified(
                strong_notes=cs_strong,
                bar_length=pair.bar_length,
                key=cs_key, voice=cs_voice,
                bar_start_onset=bar_start,
            )
            notes.extend(cs_filled)

    # R016
    trimmed = [n for n in notes if n.onset < end_off and n.duration > Fraction(0)]

    # Assert beat-1 coverage
    for bar_idx in range(slot.bars):
        b1_onset = ep_onset + bar_idx * pair.bar_length
        has_note = any(
            n.onset <= b1_onset < n.onset + n.duration
            for n in trimmed
        )
        if not has_note:
            raise ValueError(
                f"Episode bar {slot.start_bar + bar_idx}: no voice sounding at beat 1"
            )

    return trimmed

# ---------------------------------------------------------------------------
# cadence_planner + cadence_renderer
# ---------------------------------------------------------------------------

CADENCE_TEMPLATE_MAP: dict[str, str] = {
    "PAC": "cadenza_composta",
    "HC":  "cadenza_semplice",
    "IAC": "cadenza_semplice",
    "DC":  "cadenza_semplice",
}


def render_cadence(
    slot: SectionSlot,
    pair: SubjectPair,
    templates: dict,
    total_bars: int,
) -> list[Note]:
    """Render cadence from templates."""
    assert slot.section_type == "cadence"
    cadence_type = "PAC"
    key = slot.local_key
    raise_lt = parse_key(key)[1] == "minor"

    cad_onset = bar_onset(bar=slot.start_bar, bar_length=pair.bar_length)

    template_name = CADENCE_TEMPLATE_MAP[cadence_type]
    tmpl = templates[template_name]["4/4"]

    voice_map: dict[str, int] = {"soprano": 0, "bass": 1}
    notes: list[Note] = []

    for part, v_idx in voice_map.items():
        if part not in tmpl:
            continue
        vdata = tmpl[part]
        degs: list[int] = vdata["degrees"]
        durs: list[Fraction] = [Fraction(d) * pair.bar_length for d in vdata["durations"]]
        reg = register_target(voice=v_idx, bar=slot.start_bar, total_bars=total_bars)
        octs = assign_octaves(degrees=degs, key=key, register=reg)
        t = cad_onset
        for i, (d, dur) in enumerate(zip(degs, durs)):
            pitch = degree_and_octave_to_midi(
                degree=d, octave=octs[i], key=key, raise_degree_7=raise_lt,
            )
            notes.append(Note(pitch=pitch, onset=t, duration=dur, voice=v_idx, degree=d))
            t += dur

    return notes

# ---------------------------------------------------------------------------
# note_writer
# ---------------------------------------------------------------------------

def write_note(
    notes: list[Note],
    total_bars: int,
    key_journey: list[tuple[int, str]],
    slots: list[SectionSlot],
    pair: SubjectPair,
    path: Path,
) -> None:
    """Write .note file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    sorted_notes = sorted(notes, key=lambda n: (n.onset, -n.pitch))

    section_onset_label: dict[Fraction, str] = {}
    for s in slots:
        on = bar_onset(bar=s.start_bar, bar_length=pair.bar_length)
        if s.section_type == "entry":
            lbl = f"entry [{s.local_key}]"
        elif s.section_type == "episode":
            fk = key_at_bar(bar=s.start_bar, key_journey=key_journey)
            tk = key_at_bar(bar=s.start_bar + s.bars - 1, key_journey=key_journey)
            lbl = f"episode [{fk} -> {tk}]"
        else:
            lbl = f"cadence [{s.local_key}]"
        section_onset_label[on] = lbl

    labelled: set[Fraction] = set()
    lines: list[str] = [
        "## key: C major",
        "## time: 4/4",
        "## genre: invention",
        "## voices: 2",
        "offset,midinote,duration,track,bar,beat,notename,degree,phrase",
    ]

    for n in sorted_notes:
        bar = int(n.onset // pair.bar_length) + 1
        beat = float(n.onset % pair.bar_length) * 4 + 1.0
        name = pitch_to_notename(n.pitch)
        dur_str = f"{n.duration.numerator}/{n.duration.denominator}"
        phrase = ""
        if n.onset in section_onset_label and n.onset not in labelled:
            phrase = section_onset_label[n.onset]
            labelled.add(n.onset)
        lines.append(
            f"{float(n.onset):.4f},{n.pitch},{dur_str},{n.voice},"
            f"{bar},{beat:.1f},{name},{n.degree},{phrase}"
        )

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    log.info("note file: %s  (%d notes)", path, len(sorted_notes))

# ---------------------------------------------------------------------------
# midi_writer
# ---------------------------------------------------------------------------

def beats_to_ticks(beats: Fraction) -> int:
    return round(float(beats) * 4 * TICKS_PER_QUARTER)


def write_midi(notes: list[Note], tempo_bpm: int, path: Path) -> None:
    """Write type-1 MIDI file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    assert notes, "write_midi: notes list is empty"

    mid = mido.MidiFile(type=1, ticks_per_beat=TICKS_PER_QUARTER)

    tempo_track = mido.MidiTrack()
    mid.tracks.append(tempo_track)
    tempo_track.append(mido.MetaMessage(
        "time_signature", numerator=4, denominator=4, time=0,
    ))
    tempo_track.append(mido.MetaMessage(
        "set_tempo", tempo=mido.bpm2tempo(tempo_bpm), time=0,
    ))

    voice_count = max(n.voice for n in notes) + 1
    for v in range(voice_count):
        track = mido.MidiTrack()
        mid.tracks.append(track)
        v_notes = sorted(
            [n for n in notes if n.voice == v], key=lambda n: n.onset,
        )

        events: list[tuple[int, str, int]] = []
        for n in v_notes:
            on_tick = beats_to_ticks(beats=n.onset)
            off_tick = beats_to_ticks(beats=n.onset + n.duration)
            events.append((on_tick, "on", n.pitch))
            events.append((off_tick, "off", n.pitch))

        events.sort(key=lambda e: (e[0], 0 if e[1] == "off" else 1))
        cur_tick = 0
        for tick, etype, pitch in events:
            delta = tick - cur_tick
            velocity = 64 if etype == "on" else 0
            track.append(mido.Message(
                "note_on", note=pitch, velocity=velocity,
                time=delta, channel=v,
            ))
            cur_tick = tick

    mid.save(str(path))
    log.info("MIDI file: %s", path)

# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main() -> None:
    log.info("Loading data...")
    pair = load_subject(path=SUBJECT_PATH)
    templates = load_templates(path=TEMPLATES_PATH)

    log.info("Building skeleton...")
    total_bars, key_journey, slots = build_skeleton(pair=pair)
    log.info("%d bars, %d slots", total_bars, len(slots))
    for s in slots:
        log.info(
            "  bar %2d-%2d  %-8s  key=%-4s  treatment=%-12s  lead=%d  climax=%s",
            s.start_bar, s.start_bar + s.bars - 1, s.section_type,
            s.local_key, s.treatment or "-", s.lead_voice, s.is_climax,
        )

    log.info("Rendering sections...")
    all_notes: list[Note] = []
    ep_idx = 0
    entry_idx = 0
    frag_sources = ["subject_head", "cs_tail"]

    for slot in slots:
        if slot.section_type == "entry":
            is_answer = entry_idx % 2 == 1
            rendered = render_entry(
                slot=slot, pair=pair, total_bars=total_bars, is_answer=is_answer,
            )
            entry_idx += 1
        elif slot.section_type == "episode":
            src = frag_sources[ep_idx % 2]
            rendered = render_episode(
                slot=slot, pair=pair, key_journey=key_journey,
                total_bars=total_bars, frag_source=src,
            )
            ep_idx += 1
        else:
            rendered = render_cadence(
                slot=slot, pair=pair, templates=templates, total_bars=total_bars,
            )

        all_notes.extend(rendered)
        log.info("  %-8s bar %2d  -> %3d notes", slot.section_type, slot.start_bar, len(rendered))

    # Validate
    for n in all_notes:
        assert 0 <= n.pitch <= 127, f"Pitch out of range: {n}"
        assert n.duration > Fraction(0), f"Non-positive duration: {n}"
        assert n.onset >= Fraction(0), f"Negative onset: {n}"

    log.info("Total notes: %d", len(all_notes))

    log.info("Writing output...")
    note_path = OUTPUT_PATH / "freude2.note"
    midi_path = OUTPUT_PATH / "freude2.mid"
    write_note(
        notes=all_notes, total_bars=total_bars, key_journey=key_journey,
        slots=slots, pair=pair, path=note_path,
    )
    write_midi(notes=all_notes, tempo_bpm=120, path=midi_path)
    log.info("Done.")


if __name__ == "__main__":
    main()
