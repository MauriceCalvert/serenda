"""Listening demo: generate a subject pair then build episode sections.

Run from the serenda root:
    python tools/section_demo.py [--seed N] [--key C] [--affect Freude]
                                 [--tempo 100] [--out output/episodes]
                                 [--scope medium]
"""
from __future__ import annotations

import argparse
import logging
import random
import sys
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import mido

# Ensure src/ is importable
_TOOLS_DIR = Path(__file__).resolve().parent
_ROOT = _TOOLS_DIR.parent
_SRC = _ROOT / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from brief.brief_resolver import resolve
from common.domain import (
    EpisodeSpec,
    GeneratedSubjectPair,
    Instrument,
    Note,
    PairedSkeleton,
    ResolvedBrief,
    Scoring,
)
from episode.episode_planner import extract_paired_skeleton
from episode.episode_renderer import render_episode
from episode.section_builder import EpisodePlan, build_episode_specs
from subject_generator.generate import generate
from subject_generator.harmony import wrap_degree
from subject_generator.metre import bar_length as compute_bar_length
from subject_generator.subject_writer import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    TICKS_PER_QUARTER,
    _Event,
    _midi_name,
    _parse_key,
    _to_ticks,
    degrees_to_midi_with_octave,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

GAP_BARS: int = 0
UPPER_VELOCITY: int = 84
LOWER_VELOCITY: int = 68
GATE_FACTOR: Fraction = Fraction(19, 20)

GENRES_DIR: Path = _ROOT / "data" / "genres"
AFFECTS_DIR: Path = _ROOT / "data" / "rhetoric" / "affects"
DEFAULT_OUT: Path = _ROOT / "output" / "episodes"

HARPSICHORD_RH: tuple[int, int] = (53, 89)
HARPSICHORD_LH: tuple[int, int] = (36, 72)

# Typical invention development: I → V → vi → IV → I
# bridge_steps: diatonic distance the free tail traverses to reach
# the next episode's starting register.
TONAL_PLAN: list[EpisodePlan] = [
    EpisodePlan(bars=4, transposition=-1, bridge_steps=4),   # I→V: descend, bridge up to G
    EpisodePlan(bars=4, transposition=-1, bridge_steps=-2),  # V→vi: descend, bridge down to A
    EpisodePlan(bars=4, transposition=-2, bridge_steps=3),   # vi→IV: descend by thirds, bridge up to F
    EpisodePlan(bars=4, transposition=1,  bridge_steps=-3),  # IV→I: ascend, bridge down to C
]


# ---------------------------------------------------------------------------
# Return type
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class DemoResult:
    midi_path: Path
    note_path: Path
    seed: int
    total_bars: int


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------



def _render_reference(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
    start_onset: Fraction,
    bar_len: Fraction,
) -> tuple[list[_Event], Fraction]:
    """Render Subject + CS as events.  Returns (events, end_onset)."""
    key: str = pair.home_key
    events: list[_Event] = []
    pos: Fraction = start_onset

    subj_pitches: list[int] = degrees_to_midi_with_octave(
        degrees=pair.subject_degrees,
        pitch_levels=pair.subject_pitch_levels,
        home_key=key,
        opening_degree=brief.opening_degree,
        opening_octave=brief.opening_octave,
    )
    for pitch, dur in zip(subj_pitches, pair.subject_durations):
        events.append(_Event(
            onset=pos, duration=dur, pitch=pitch,
            channel=0, velocity=UPPER_VELOCITY,
        ))
        pos += dur
    subj_end: Fraction = pos

    pos = start_onset
    cs_pitches: list[int] = degrees_to_midi_with_octave(
        degrees=pair.cs1_degrees,
        pitch_levels=pair.cs1_pitch_levels,
        home_key=key,
        opening_degree=pair.cs1_degrees[0],
        opening_octave=brief.opening_octave - 1,
    )
    for pitch, dur in zip(cs_pitches, pair.cs1_durations):
        events.append(_Event(
            onset=pos, duration=dur, pitch=pitch,
            channel=1, velocity=LOWER_VELOCITY,
        ))
        pos += dur

    return events, max(subj_end, pos)


def _episode_notes_to_events(notes: list[Note]) -> list[_Event]:
    """Convert Note objects to _Event tuples."""
    return [
        _Event(
            onset=n.onset, duration=n.duration, pitch=n.pitch,
            channel=n.voice,
            velocity=UPPER_VELOCITY if n.voice == 0 else LOWER_VELOCITY,
        )
        for n in notes
    ]


def _diatonic_steps(midi_a: int, midi_b: int, home_key: str) -> int:
    """Signed diatonic step count from *midi_a* to *midi_b*."""
    root_pc, mode = _parse_key(home_key=home_key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST

    def _to_diatonic(midi: int) -> int:
        k: int = (midi - root_pc) // 12
        semis: int = midi - (root_pc + 12 * k)
        idx: int = 0
        for i, st in enumerate(scale):
            if st <= semis:
                idx = i
        return k * 7 + idx

    return _to_diatonic(midi_b) - _to_diatonic(midi_a)


def _print_section_range(events: list[_Event], home_key: str) -> None:
    """Print first note, last note and diatonic step distance."""
    assert events, "section has no events"
    first: _Event = min(events, key=lambda e: (e.onset, -e.pitch))
    last: _Event = max(events, key=lambda e: (e.onset, -e.pitch))
    steps: int = _diatonic_steps(
        midi_a=first.pitch, midi_b=last.pitch, home_key=home_key,
    )
    print(
        f"  Start {_midi_name(midi=first.pitch)} "
        f"finish {_midi_name(midi=last.pitch)} "
        f"diatonic steps {steps}"
    )
    print()


def _print_spec_summary(
    idx: int,
    spec: EpisodeSpec,
    skeleton: PairedSkeleton,
) -> None:
    """Print a human-readable summary of one episode spec."""
    end_bar: int = spec.start_bar + spec.bars - 1
    print(
        f"Section {idx}: "
        f"(bars {spec.start_bar}-{end_bar}) -- "
        f"transposition {spec.transposition_interval}"
    )
    print(
        f"  Repetitions: {spec.repetition_count}, "
        f"fragmentation: {list(spec.fragmentation_schedule)}, "
        f"leader: {list(spec.transform_schedule)}, "
        f"follower: {list(spec.follower_transform_schedule)}"
    )
    print(
        f"  Skeleton: KM {list(skeleton.upper_degrees)} "
        f"+ CS {list(skeleton.lower_degrees)}"
    )
    for r in range(spec.repetition_count):
        t: int = spec.transposition_interval * r
        n_notes: int = spec.fragmentation_schedule[r]
        transposed: list[int] = [
            wrap_degree(d=d + t) for d in skeleton.upper_degrees[:n_notes]
        ]
        print(
            f"  Rep {r + 1}: degrees {transposed}, "
            f"leader={spec.transform_schedule[r]}, "
            f"follower={spec.follower_transform_schedule[r]}"
        )
    if spec.exchange_at is not None:
        print(f"  Voice exchange at rep {spec.exchange_at + 1}.")


# ---------------------------------------------------------------------------
# MIDI and .note writing
# ---------------------------------------------------------------------------


def _write_midi(
    events: list[_Event],
    path: Path,
    tempo_bpm: int,
    metre: tuple[int, int],
    home_key: str,
) -> None:
    """Write a Type 1 MIDI file from event list."""
    mid = mido.MidiFile(type=1, ticks_per_beat=TICKS_PER_QUARTER)

    tempo_track = mido.MidiTrack()
    tempo_track.append(mido.MetaMessage(
        "set_tempo", tempo=60_000_000 // tempo_bpm, time=0,
    ))
    tempo_track.append(mido.MetaMessage(
        "time_signature",
        numerator=metre[0], denominator=metre[1], time=0,
    ))
    tempo_track.append(mido.MetaMessage(
        "key_signature", key=home_key, time=0,
    ))
    mid.tracks.append(tempo_track)

    channels: list[int] = sorted({e.channel for e in events})
    for ch in channels:
        raw: list[tuple[int, int, mido.Message]] = []
        for ev in events:
            if ev.channel != ch:
                continue
            gated_dur: Fraction = ev.duration * GATE_FACTOR
            abs_on: int = _to_ticks(frac=ev.onset)
            abs_off: int = _to_ticks(frac=ev.onset + gated_dur)
            raw.append((abs_on, 1, mido.Message(
                "note_on", channel=ch, note=ev.pitch,
                velocity=ev.velocity, time=0,
            )))
            raw.append((abs_off, 0, mido.Message(
                "note_off", channel=ch, note=ev.pitch,
                velocity=0, time=0,
            )))
        raw.sort(key=lambda x: (x[0], x[1]))
        track = mido.MidiTrack()
        prev: int = 0
        for abs_tick, _, msg in raw:
            delta: int = abs_tick - prev
            track.append(msg.copy(time=delta))
            prev = abs_tick
        mid.tracks.append(track)

    path.parent.mkdir(parents=True, exist_ok=True)
    mid.save(str(path))


def _write_note(
    events: list[_Event],
    path: Path,
    metre: tuple[int, int],
) -> None:
    """Write .note CSV file from event list."""
    bar_len: Fraction = compute_bar_length(metre=metre)
    beat_dur: Fraction = Fraction(1, metre[1])
    rows = sorted(events, key=lambda e: (e.onset, -e.pitch))
    lines: list[str] = ["offset,midi,duration,track,bar,beat,pitch"]
    for ev in rows:
        bar_num: int = int(ev.onset / bar_len) + 1
        beat_in_bar: float = float((ev.onset % bar_len) / beat_dur) + 1.0
        lines.append(
            f"{float(ev.onset):.4f},{ev.pitch},{float(ev.duration):.4f},"
            f"{ev.channel},{bar_num},{beat_in_bar:.2f},{_midi_name(midi=ev.pitch)}"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="ascii")


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def run_demo(
    seed: int,
    key: str,
    affect: str,
    tempo: int,
    out_dir: Path,
    scope: str,
) -> DemoResult:
    """Generate subject pair and render a section of episodes."""
    # 1. Resolve brief and generate pair
    brief: ResolvedBrief = resolve(
        genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
        brief={
            "genre": "invention",
            "affect": affect,
            "home_key": key,
            "seed": seed,
            "scope": scope,
            "subject_length_bars": [3, 3],
        },
    )
    pair: GeneratedSubjectPair = generate(brief=brief)
    skeleton: PairedSkeleton = extract_paired_skeleton(
        pair=pair, source="kopfmotiv",
    )

    bar_len: Fraction = compute_bar_length(metre=pair.metre)
    register: dict[int, tuple[int, int]] = {0: HARPSICHORD_RH, 1: HARPSICHORD_LH}

    # Scoring for renderer
    harp_hi = Instrument(
        name="harpsichord_rh",
        sounding_low=HARPSICHORD_RH[0], sounding_high=HARPSICHORD_RH[1],
        written_low=HARPSICHORD_RH[0], written_high=HARPSICHORD_RH[1],
        transposition=0, monophonic=True,
    )
    harp_lo = Instrument(
        name="harpsichord_lh",
        sounding_low=HARPSICHORD_LH[0], sounding_high=HARPSICHORD_LH[1],
        written_low=HARPSICHORD_LH[0], written_high=HARPSICHORD_LH[1],
        transposition=0, monophonic=True,
    )
    scoring = Scoring(
        assignments={0: harp_hi, 1: harp_lo},
        preferences={0: "high", 1: "low"},
    )

    # 2. Header
    print("=" * 70)
    print(f"SECTION DEMO -- seed {seed}, key {key}, affect {affect}")
    print("=" * 70)
    print()
    km_end: int = pair.zones.kopfmotiv_end
    print(f"Subject: degrees {pair.subject_degrees}")
    print(
        f"Kopfmotiv: degrees {pair.subject_degrees[:km_end]}, "
        f"durations {pair.subject_durations[:km_end]}"
    )
    print(
        f"CS concurrent: degrees {list(skeleton.lower_degrees)}, "
        f"durations {list(skeleton.lower_durations)}"
    )
    print()

    # 3. Reference: subject + CS
    all_events: list[_Event] = []
    current_bar: int = 1
    onset: Fraction = Fraction(0)
    ref_events, end_onset = _render_reference(
        pair=pair, brief=brief, start_onset=onset, bar_len=bar_len,
    )
    all_events.extend(ref_events)
    ref_bars: int = max(1, int((end_onset - onset + bar_len - Fraction(1, 10000)) / bar_len))
    print(f"Section 0: Subject + CS (reference) (bar {current_bar}+)")
    _print_section_range(events=ref_events, home_key=pair.home_key)
    current_bar += ref_bars + GAP_BARS

    # 4. Build episode specs via section builder
    specs: list[EpisodeSpec] = build_episode_specs(
        plan=TONAL_PLAN,
        skeleton=skeleton,
        home_key=pair.home_key,
        metre=pair.metre,
        scope=scope,
        register=register,
        upper_octave=brief.opening_octave,
        lower_octave=brief.opening_octave - 1,
        start_bar=current_bar,
        gap_bars=GAP_BARS,
    )

    # 5. Render each episode
    for i, spec in enumerate(specs):
        _print_spec_summary(idx=i + 1, spec=spec, skeleton=skeleton)

        notes: list[Note] = render_episode(
            spec=spec, pair=pair, scoring=scoring,
            bar_length=bar_len, mode=brief.mode, metre=pair.metre,
        )
        ep_events: list[_Event] = _episode_notes_to_events(notes=notes)
        _print_section_range(events=ep_events, home_key=pair.home_key)
        all_events.extend(ep_events)

    total_bars: int = specs[-1].start_bar + specs[-1].bars if specs else current_bar

    # 6. Write output
    stem: str = f"{affect}_{key}_{seed}"
    midi_path: Path = out_dir / f"{stem}.mid"
    note_path: Path = out_dir / f"{stem}.note"

    _write_midi(
        events=all_events, path=midi_path,
        tempo_bpm=tempo, metre=pair.metre, home_key=pair.home_key,
    )
    _write_note(events=all_events, path=note_path, metre=pair.metre)

    print(f"MIDI: {midi_path}")
    print(f"Note: {note_path}")
    print("=" * 70)

    return DemoResult(
        midi_path=midi_path, note_path=note_path,
        seed=seed, total_bars=total_bars,
    )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main() -> None:
    parser = argparse.ArgumentParser(description="Section demo generator")
    parser.add_argument("--seed", type=int, default=None, help="RNG seed")
    parser.add_argument("--key", type=str, default="C", help="Home key")
    parser.add_argument("--affect", type=str, default="Freude", help="Affect")
    parser.add_argument("--tempo", type=int, default=100, help="BPM")
    parser.add_argument("--out", type=str, default=str(DEFAULT_OUT), help="Output dir")
    parser.add_argument("--scope", type=str, default="medium",
                        choices=["short", "medium", "extended"])
    args = parser.parse_args()

    seed: int = args.seed if args.seed is not None else random.randint(0, 99999)
    logging.basicConfig(level=logging.WARNING)

    run_demo(
        seed=seed, key=args.key, affect=args.affect,
        tempo=args.tempo, out_dir=Path(args.out), scope=args.scope,
    )


if __name__ == "__main__":
    main()
