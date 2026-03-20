"""Write MIDI and .note listening demo files from GeneratedSubjectPair output.

Run from the brava root:
    python tools/subject_writer.py [--affect Freude] [--genre invention]
                                   [--n 10] [--tempo 80] [--seed 0]
                                   [--out output/subjects]

Each subject is written as:
    <out>/<affect>_<key>_<seed:04d>.mid
    <out>/<affect>_<key>_<seed:04d>.note

Demo sections per file (one gap bar between each):
    1  Subject solo
    2  Answer solo
    3  CS1 solo
    4  Subject + CS1
    5  CS2 solo              (if voice_count == 3)
    6  Subject + CS1 + CS2   (if voice_count == 3)
    7  Stretto: subject vs itself at stretto_offset, follower one octave below
    8  Fragments: Kopfmotiv played three times in descending diatonic sequence
"""
import argparse
import logging
import random
import sys
from fractions import Fraction
from pathlib import Path
from typing import NamedTuple

import mido
import yaml

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.brief_resolver import resolve
from src.domain import CellCompatibilityTable, EpisodeBlock, GeneratedSubjectPair, ResolvedBrief
from src.subject_generator.cells import Cell
from src.subject_generator.generate import generate, generate_n

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

TICKS_PER_QUARTER: int = 480
TICKS_PER_WHOLE: int = 4 * TICKS_PER_QUARTER   # 1920

GAP_BARS: int = 1

VOICE_VELOCITIES: tuple[int, ...] = (84, 72, 64)   # subject, CS1, CS2
CS1_OCTAVE_OFFSET: int = -1    # relative to subject opening octave
CS2_OCTAVE_OFFSET: int = -2    # relative to subject opening octave

# Instrument register bounds (from harpsichord.yaml actuator ranges).
# Used to clamp proximity-based pitch assignment to playable range.
RIGHT_HAND_RANGE: tuple[int, int] = (53, 89)   # F3 to F6
LEFT_HAND_RANGE:  tuple[int, int] = (29, 65)   # F1 to F4

MAJOR_SCALE_ST: tuple[int, ...] = (0, 2, 4, 5, 7, 9, 11)
MINOR_SCALE_ST: tuple[int, ...] = (0, 2, 3, 5, 7, 8, 10)

KEY_PC: dict[str, int] = {
    "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3,
    "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7,
    "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11,
}

NOTE_NAMES: tuple[str, ...] = (
    "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B",
)

FRAGMENT_SHIFTS: tuple[int, ...] = (0, -2, -4)   # diatonic step shifts; simulates episode sequence

GENRES_DIR: Path = _ROOT / "data" / "genres"
AFFECTS_DIR: Path = _ROOT / "data" / "rhetoric" / "affects"
OUTPUT_DIR:  Path = _ROOT / "output" / "subjects"

MIDI_OCTAVE_MIN: int = -1
MIDI_OCTAVE_MAX: int = 9
MIDI_CANDIDATE_RANGE: range = range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1)

# ---------------------------------------------------------------------------
# Internal event type
# ---------------------------------------------------------------------------

class _Event(NamedTuple):
    onset:    Fraction
    duration: Fraction
    pitch:    int
    channel:  int
    velocity: int

# ---------------------------------------------------------------------------
# Pitch helpers  (alphabetical)
# ---------------------------------------------------------------------------

def _bar_length(metre: tuple[int, int]) -> Fraction:
    """Bar length in whole-note units. Fraction(4,4)=1; Fraction(3,4)=3/4; Fraction(6,8)=3/4."""
    return Fraction(metre[0], metre[1])


def _degree_to_opening_midi(degree: int, home_key: str, octave: int) -> int:
    """Exact MIDI for the first note of a voice given an explicit octave."""
    root_pc, mode = _parse_key(home_key=home_key)
    scale = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    idx = degree - 1
    oct_adj, step = divmod(idx, 7)
    pc = (root_pc + scale[step]) % 12
    return (octave + oct_adj + 1) * 12 + pc


def _degrees_to_midi(
    degrees: list[int],
    home_key: str,
    opening_midi: int,
    register: tuple[int, int] | None = None,
) -> list[int]:
    """Convert a degree sequence to MIDI pitches using proximity. Tool use only.

    Proximity is explicitly forbidden in src/ (L025) but is correct here:
    the tool renders for listening, not for structural planning.
    When register is supplied, pitches are clamped to the given (low, high) range.
    """
    root_pc, mode = _parse_key(home_key=home_key)
    scale = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    result: list[int] = []
    prev = opening_midi
    for deg in degrees:
        idx = deg - 1
        _, step = divmod(idx, 7)
        pc = (root_pc + scale[step]) % 12
        candidates = [
            pc + 12 * o
            for o in MIDI_CANDIDATE_RANGE
            if 0 <= pc + 12 * o <= 127
        ]
        assert candidates, f"No valid MIDI candidate for degree {deg} in {home_key}"
        if register is not None:
            in_range = [m for m in candidates if register[0] <= m <= register[1]]
            if in_range:
                candidates = in_range
        midi = min(candidates, key=lambda m: abs(m - prev))
        result.append(midi)
        prev = midi
    return result


def _midi_name(midi: int) -> str:
    """Note name string e.g. 'C4' for MIDI 60."""
    return f"{NOTE_NAMES[midi % 12]}{midi // 12 - 1}"


def _parse_key(home_key: str) -> tuple[int, str]:
    """Return (root_pitch_class, mode) from a brava key string."""
    if home_key.endswith("m") and len(home_key) > 1:
        root, mode = home_key[:-1], "minor"
    else:
        root, mode = home_key, "major"
    assert root in KEY_PC, f"Unknown key root: {root!r}"
    return KEY_PC[root], mode


def _to_ticks(frac: Fraction) -> int:
    """Whole-note Fraction to integer MIDI ticks."""
    return int(frac * TICKS_PER_WHOLE)

# ---------------------------------------------------------------------------
# Section builder  (alphabetical)
# ---------------------------------------------------------------------------

def _add_voice(
    events:       list[_Event],
    degrees:      list[int],
    durations:    list[Fraction],
    home_key:     str,
    opening_midi: int,
    start:        Fraction,
    channel:      int,
    velocity:     int,
    register:     tuple[int, int] | None = None,
) -> Fraction:
    """Append note events for one voice; return onset of first bar after last note."""
    assert len(degrees) == len(durations), "degrees/durations length mismatch"
    pitches = _degrees_to_midi(
        degrees=degrees,
        home_key=home_key,
        opening_midi=opening_midi,
        register=register,
    )
    pos = start
    for pitch, dur in zip(pitches, durations):
        events.append(_Event(onset=pos, duration=dur, pitch=pitch, channel=channel, velocity=velocity))
        pos += dur
    return pos


def _build_events(pair: GeneratedSubjectPair, brief: ResolvedBrief) -> list[_Event]:
    """Assemble the full event list for all demo sections."""
    bar = _bar_length(metre=pair.metre)
    gap = bar * GAP_BARS
    events: list[_Event] = []
    key = pair.home_key

    subj_open = _degree_to_opening_midi(
        degree=brief.opening_degree,
        home_key=key,
        octave=brief.opening_octave,
    )
    cs1_open = _degree_to_opening_midi(
        degree=pair.cs1_degrees[0],
        home_key=key,
        octave=brief.opening_octave + CS1_OCTAVE_OFFSET,
    )

    pos = Fraction(0)

    # Section 1: Subject solo
    pos = _add_voice(
        events=events, degrees=pair.subject_degrees, durations=pair.subject_durations,
        home_key=key, opening_midi=subj_open, start=pos, channel=0, velocity=VOICE_VELOCITIES[0],
        register=RIGHT_HAND_RANGE,
    )
    pos += gap

    # Section 2: Answer solo
    # pos = _add_voice(
    #     events=events, degrees=pair.answer_degrees, durations=pair.answer_durations,
    #     home_key=key, opening_midi=subj_open, start=pos, channel=0, velocity=VOICE_VELOCITIES[0],
    #     register=RIGHT_HAND_RANGE,
    # )
    # pos += gap

    # Section 3: CS1 solo
    pos = _add_voice(
        events=events, degrees=pair.cs1_degrees, durations=pair.cs1_durations,
        home_key=key, opening_midi=cs1_open, start=pos, channel=1, velocity=VOICE_VELOCITIES[1],
        register=LEFT_HAND_RANGE,
    )
    pos += gap

    # Section 4: Subject + CS1
    e0 = _add_voice(
        events=events, degrees=pair.subject_degrees, durations=pair.subject_durations,
        home_key=key, opening_midi=subj_open, start=pos, channel=0, velocity=VOICE_VELOCITIES[0],
        register=RIGHT_HAND_RANGE,
    )
    e1 = _add_voice(
        events=events, degrees=pair.cs1_degrees, durations=pair.cs1_durations,
        home_key=key, opening_midi=cs1_open, start=pos, channel=1, velocity=VOICE_VELOCITIES[1],
        register=LEFT_HAND_RANGE,
    )
    pos = max(e0, e1) + gap

    # Sections 5-6: CS2 (3-voice only)
    if pair.cs2_degrees:
        assert pair.cs2_durations is not None
        cs2_open = _degree_to_opening_midi(
            degree=pair.cs2_degrees[0],
            home_key=key,
            octave=brief.opening_octave + CS2_OCTAVE_OFFSET,
        )
        # Section 5: CS2 solo
        pos = _add_voice(
            events=events, degrees=pair.cs2_degrees, durations=pair.cs2_durations,
            home_key=key, opening_midi=cs2_open, start=pos, channel=2, velocity=VOICE_VELOCITIES[2],
            register=LEFT_HAND_RANGE,
        )
        pos += gap
        # Section 6: all three
        e0 = _add_voice(
            events=events, degrees=pair.subject_degrees, durations=pair.subject_durations,
            home_key=key, opening_midi=subj_open, start=pos, channel=0, velocity=VOICE_VELOCITIES[0],
            register=RIGHT_HAND_RANGE,
        )
        e1 = _add_voice(
            events=events, degrees=pair.cs1_degrees, durations=pair.cs1_durations,
            home_key=key, opening_midi=cs1_open, start=pos, channel=1, velocity=VOICE_VELOCITIES[1],
            register=LEFT_HAND_RANGE,
        )
        e2 = _add_voice(
            events=events, degrees=pair.cs2_degrees, durations=pair.cs2_durations,
            home_key=key, opening_midi=cs2_open, start=pos, channel=2, velocity=VOICE_VELOCITIES[2],
            register=LEFT_HAND_RANGE,
        )
        pos = max(e0, e1, e2) + gap

    # Section 7: Stretto — subject vs itself, follower one octave below
    if brief.stretto in ("required", "expected", "optional"):
        leader_end = _add_voice(
            events=events, degrees=pair.subject_degrees, durations=pair.subject_durations,
            home_key=key, opening_midi=subj_open, start=pos, channel=0, velocity=VOICE_VELOCITIES[0],
            register=RIGHT_HAND_RANGE,
        )
        follower_end = _add_voice(
            events=events, degrees=pair.subject_degrees, durations=pair.subject_durations,
            home_key=key, opening_midi=subj_open - 12,
            start=pos + sum(pair.subject_durations[:pair.zones.kopfmotiv_end], Fraction(0)),
            channel=1, velocity=VOICE_VELOCITIES[1],
            register=LEFT_HAND_RANGE,
        )
        pos = max(leader_end, follower_end) + gap

    # Section 8: Fragments — Kopfmotiv in descending diatonic sequence.
    # Each entry anchors the proximity search for the next so the pitch
    # descends correctly rather than snapping back toward subj_open.
    kp_end = pair.zones.kopfmotiv_end
    kopf_deg = pair.subject_degrees[:kp_end]
    kopf_dur = pair.subject_durations[:kp_end]
    frag_anchor = subj_open
    for shift in FRAGMENT_SHIFTS:
        shifted = [d + shift for d in kopf_deg]
        pitches = _degrees_to_midi(degrees=shifted, home_key=key, opening_midi=frag_anchor,
                                   register=RIGHT_HAND_RANGE)
        frag_anchor = pitches[0]   # anchor next fragment from this opening pitch
        for pitch, dur in zip(pitches, kopf_dur):
            events.append(_Event(onset=pos, duration=dur, pitch=pitch,
                                 channel=0, velocity=VOICE_VELOCITIES[0]))
            pos += dur
    pos += gap

    # Section 9: Best compatible block pair — episode sequence demo
    if (pair.compatibility_table is not None
            and hasattr(pair.compatibility_table, 'best_pair_clean_count')
            and pair.compatibility_table.best_pair_clean_count > 0):
        table: CellCompatibilityTable = pair.compatibility_table  # type: ignore[assignment]
        bp: tuple[int, int] = table.best_pair
        if len(table.blocks) > max(bp[0], bp[1]):
            block_a: EpisodeBlock = table.blocks[bp[0]]
            block_b: EpisodeBlock = table.blocks[bp[1]]

            # Find best clean offset at transposition 0 (or first available)
            best_offset: Fraction = Fraction(1, 4)
            if (bp[0], bp[1]) in table.entries:
                for entry in table.entries[(bp[0], bp[1])]:
                    if entry.transposition == 0 and entry.clean_offsets:
                        best_offset = min(entry.clean_offsets)
                        break
                else:
                    first_entry = table.entries[(bp[0], bp[1])][0]
                    if first_entry.clean_offsets:
                        best_offset = min(first_entry.clean_offsets)

            # Render 3 repetitions at transposition 0, -1, -2
            for rep, t_shift in enumerate((0, -1, -2)):
                shifted_a_deg: list[int] = [d + t_shift for d in block_a.degrees]
                shifted_b_deg: list[int] = [d + t_shift for d in block_b.degrees]
                a_open: int = _degree_to_opening_midi(
                    degree=shifted_a_deg[0],
                    home_key=key,
                    octave=brief.opening_octave,
                )
                b_open: int = _degree_to_opening_midi(
                    degree=shifted_b_deg[0],
                    home_key=key,
                    octave=brief.opening_octave + CS1_OCTAVE_OFFSET,
                )
                _add_voice(
                    events=events,
                    degrees=shifted_a_deg,
                    durations=list(block_a.durations),
                    home_key=key,
                    opening_midi=a_open,
                    start=pos,
                    channel=0,
                    velocity=84,
                    register=RIGHT_HAND_RANGE,
                )
                _add_voice(
                    events=events,
                    degrees=shifted_b_deg,
                    durations=list(block_b.durations),
                    home_key=key,
                    opening_midi=b_open,
                    start=pos + best_offset,
                    channel=1,
                    velocity=72,
                    register=LEFT_HAND_RANGE,
                )
                block_dur: Fraction = max(
                    block_a.total_duration,
                    block_b.total_duration + best_offset,
                )
                pos += block_dur
                if rep < 2:
                    pos += gap

    return events

# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def write_mid(
    pair:      GeneratedSubjectPair,
    brief:     ResolvedBrief,
    path:      Path,
    tempo_bpm: int,
) -> None:
    """Write MIDI demo file from a GeneratedSubjectPair."""
    events = _build_events(pair=pair, brief=brief)
    mid = mido.MidiFile(type=1, ticks_per_beat=TICKS_PER_QUARTER)
    tempo_track = mido.MidiTrack()
    tempo_track.append(mido.MetaMessage(
        "set_tempo", tempo=60_000_000 // tempo_bpm, time=0,
    ))
    tempo_track.append(mido.MetaMessage(
        "time_signature",
        numerator=pair.metre[0],
        denominator=pair.metre[1],
        time=0,
    ))
    tempo_track.append(mido.MetaMessage(
        "key_signature",
        key=pair.home_key,
        time=0,
    ))
    mid.tracks.append(tempo_track)
    channels = sorted({e.channel for e in events})
    for ch in channels:
        raw: list[tuple[int, int, mido.Message]] = []
        for ev in events:
            if ev.channel != ch:
                continue
            abs_on = _to_ticks(ev.onset)
            abs_off = _to_ticks(ev.onset + ev.duration)
            raw.append((abs_on, 1, mido.Message(
                "note_on", channel=ch, note=ev.pitch, velocity=ev.velocity, time=0,
            )))
            raw.append((abs_off, 0, mido.Message(
                "note_off", channel=ch, note=ev.pitch, velocity=0, time=0,
            )))
        # sort key: (tick, 0=off before 1=on) avoids hanging notes at same tick
        raw.sort(key=lambda x: (x[0], x[1]))
        track = mido.MidiTrack()
        prev = 0
        for abs_tick, _, msg in raw:
            delta = abs_tick - prev
            track.append(msg.copy(time=delta))
            prev = abs_tick
        mid.tracks.append(track)
    path.parent.mkdir(parents=True, exist_ok=True)
    mid.save(str(path))


def write_note(
    pair:  GeneratedSubjectPair,
    brief: ResolvedBrief,
    path:  Path,
) -> None:
    """Write .note CSV file from a GeneratedSubjectPair."""
    events = _build_events(pair=pair, brief=brief)
    bar = _bar_length(metre=pair.metre)
    beat_dur = Fraction(1, pair.metre[1])
    rows = sorted(events, key=lambda e: (e.onset, -e.pitch))
    lines = ["offset,midi,duration,track,bar,beat,pitch"]
    for ev in rows:
        bar_num = int(ev.onset / bar) + 1
        beat_in_bar = float((ev.onset % bar) / beat_dur) + 1.0
        lines.append(
            f"{float(ev.onset):.4f},{ev.pitch},{float(ev.duration):.4f},{ev.channel},"
            f"{bar_num},{beat_in_bar:.2f},{_midi_name(ev.pitch)}"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="ascii")

def _build_harmonic_annotation(
    pair: GeneratedSubjectPair,
) -> list[str]:
    """Build per-bar harmonic annotation for YAML output."""
    bar = _bar_length(metre=pair.metre)
    total_dur: Fraction = sum(pair.subject_durations, Fraction(0))
    bar_count: int = int(total_dur / bar)
    # Simple heuristic: first half bars = "I", second half = "V"
    annotation: list[str] = []
    for i in range(bar_count):
        annotation.append("I" if i < bar_count // 2 else "V")
    if not annotation:
        annotation = ["I"]
    return annotation


def _build_skeleton(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> list[list]:
    """Build skeleton entries as [beat_offset_str, interval] for YAML."""
    from src.subject_generator.metre import build_onset_list, degree_sounding_at, is_strong_beat_onset
    from src.subject_generator.harmony import combined_safe_intervals

    subj_onsets: list[Fraction] = build_onset_list(durations=pair.subject_durations)
    cs_onsets: list[Fraction] = build_onset_list(durations=pair.cs1_durations)
    safe_set: frozenset[int] = combined_safe_intervals(distances=brief.inversion_distances)

    bar: Fraction = _bar_length(metre=pair.metre)
    total_dur: Fraction = sum(pair.subject_durations, Fraction(0))

    skeleton: list[list] = []
    beat: Fraction = Fraction(1, pair.metre[1])
    pos: Fraction = Fraction(0)
    while pos < total_dur:
        if is_strong_beat_onset(onset=pos, metre=pair.metre):
            subj_deg: int = degree_sounding_at(
                position=pos, onsets=subj_onsets, degrees=pair.subject_degrees,
            )
            cs_deg: int = degree_sounding_at(
                position=pos, onsets=cs_onsets, degrees=pair.cs1_degrees,
            )
            interval: int = (subj_deg - cs_deg) % 7
            if interval in safe_set:
                skeleton.append([str(pos), interval])
        pos += beat

    if not skeleton:
        skeleton.append(["0/1", 2])

    return skeleton


def _build_tonal_answer_mutations(
    pair: GeneratedSubjectPair,
) -> list[list[int]]:
    """Derive tonal answer mutations by comparing subject and answer degrees."""
    mutations: list[list[int]] = []
    n: int = min(len(pair.subject_degrees), len(pair.answer_degrees))
    for i in range(n):
        delta: int = pair.answer_degrees[i] - pair.subject_degrees[i]
        if delta != 0:
            mutations.append([i, delta])
    return mutations


def write_yaml(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
    table: CellCompatibilityTable,
    path: Path,
) -> None:
    """Write generated subject pair as compact YAML loadable by subject_library."""
    skeleton: list[list] = _build_skeleton(pair=pair, brief=brief)
    mutations: list[list[int]] = _build_tonal_answer_mutations(pair=pair)
    annotation: list[str] = _build_harmonic_annotation(pair=pair)

    lines: list[str] = []
    _w = lines.append

    _w(f"# Generated by subject_writer.py -- seed {brief.seed}")
    _w("")

    # Subject
    _w("subject:")
    _w(f"  degrees: {list(pair.subject_degrees)}")
    _w(f"  durations: {[str(d) for d in pair.subject_durations]}")
    _w("")

    # Counter-subject (written as cs for loader compatibility)
    _w("counter_subject:")
    _w(f"  degrees: {list(pair.cs1_degrees)}")
    _w(f"  durations: {[str(d) for d in pair.cs1_durations]}")
    _w("")

    # Pair metadata (flat keys for loader compatibility)
    _w(f"subject_degrees: {list(pair.subject_degrees)}")
    _w(f"subject_durations: {[str(d) for d in pair.subject_durations]}")
    _w(f"cs_degrees: {list(pair.cs1_degrees)}")
    _w(f"cs_durations: {[str(d) for d in pair.cs1_durations]}")
    _w(f"metre: {list(pair.metre)}")
    _w(f"inversion_interval: {brief.inversion_distances[0]}")
    _w(f"answer_type: {pair.answer_type}")
    _w(f"harmonic_annotation: {annotation}")
    _w(f"tonal_answer_mutations: {mutations}")
    _w("stretto_offsets: []")
    _w("skeleton:")
    for sk in skeleton:
        _w(f"  - {sk}")
    _w("")

    # Metadata
    _w(f"home_key: {pair.home_key}")
    _w(f"affect: {brief.affect}")
    _w(f"genre: {brief.genre}")
    _w(f"seed: {brief.seed}")
    _w(f"cs1_transform: {pair.cs1_transform}")
    _w(f"zones: {{kopfmotiv_end: {pair.zones.kopfmotiv_end}, fortspinnung_end: {pair.zones.fortspinnung_end}, kadenz_end: {pair.zones.kadenz_end}}}")
    _w("")

    # Episode blocks
    _w("episode_blocks:")
    for idx, block in enumerate(table.blocks):
        sources: list[str] = [c.source for c in block.cells]
        _w(f"  - id: {idx}")
        _w(f"    degrees: {list(block.degrees)}")
        _w(f"    durations: {[str(d) for d in block.durations]}")
        _w(f"    cell_count: {len(block.cells)}")
        _w(f"    sources: {sources}")
        _w(f"    boundary_smoothness: {block.boundary_smoothness:.2f}")
    _w("")

    # Compatibility pairs
    _w("pairs:")
    for (ci, cj), entries in sorted(table.entries.items()):
        for entry in entries:
            offsets: list[str] = [str(o) for o in sorted(entry.clean_offsets)]
            _w(f"  - cells: [{ci}, {cj}]")
            _w(f"    transpose: {entry.transposition}")
            _w(f"    offsets: {offsets}")
    _w("")

    # Summary
    _w(f"episode_fit_block_count: {len(table.episode_fit_blocks)}")
    _w(f"max_clique_size: {table.max_clique_size}")
    _w(f"best_pair: {list(table.best_pair)}")
    _w(f"best_pair_clean_count: {table.best_pair_clean_count}")

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="ascii")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    """Generate top-N subjects from a single seed and write demo MIDI and .note files."""
    parser = argparse.ArgumentParser(description="Subject generator listening demo")
    parser.add_argument("--affect", default="Freude", help="Affect name (default: Freude)")
    parser.add_argument("--genre",  default="invention", help="Genre name (default: invention)")
    parser.add_argument("--n",      type=int, default=5, help="Number of best subjects (default: 5)")
    parser.add_argument("--tempo",  type=int, default=110, help="Tempo BPM (default: 110)")
    parser.add_argument("--seed",   type=int, default=None,  help="Seed (default: random)")
    parser.add_argument("--key",    type=str, default="C",  help="Home key override (e.g. C, Am)")
    parser.add_argument("--out",    type=Path, default=OUTPUT_DIR, help="Output directory")
    args = parser.parse_args()
    logging.basicConfig(level=logging.DEBUG, format="%(levelname)s %(message)s")
    args.out.mkdir(parents=True, exist_ok=True)

    if args.seed is not None:
        # Explicit seed: generate top_n from one pipeline run.
        seeds: list[int] = [args.seed]
        top_n: int = args.n
    else:
        # No seed: each subject gets its own random seed.
        seeds = [random.randint(0, 2**31 - 1) for _ in range(args.n)]
        top_n = 1

    pairs_with_seeds: list[tuple[GeneratedSubjectPair, ResolvedBrief, int]] = []
    for seed in seeds:
        brief_dict: dict = {"genre": args.genre, "affect": args.affect, "seed": seed}
        if args.key is not None:
            brief_dict["home_key"] = args.key
        brief: ResolvedBrief = resolve(
            genres_dir=GENRES_DIR,
            affects_dir=AFFECTS_DIR,
            brief=brief_dict,
        )
        for pair in generate_n(brief=brief, top_n=top_n):
            pairs_with_seeds.append((pair, brief, seed))

    for i, (pair, brief, seed) in enumerate(pairs_with_seeds):
        stem: str = f"{args.affect.lower()}_{brief.home_key}_{seed}_{i:02d}"
        write_mid(pair=pair, brief=brief, path=args.out / f"{stem}.mid", tempo_bpm=args.tempo)
        write_note(pair=pair, brief=brief, path=args.out / f"{stem}.note")
        if pair.compatibility_table is not None:
            write_yaml(
                pair=pair,
                brief=brief,
                table=pair.compatibility_table,  # type: ignore[arg-type]
                path=args.out / f"{stem}.yaml",
            )
        logger.info(
            "[%02d] seed=%d deg=%s dur=%s",
            i, seed, pair.subject_degrees,
            [float(d) for d in pair.subject_durations],
        )
    logger.info("Done. %d subjects written to %s", len(pairs_with_seeds), args.out)


if __name__ == "__main__":
    main()
