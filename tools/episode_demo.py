"""Listening demo: generate a subject pair then build four episode examples.

Run from the brava root:
    python tools/episode_demo.py [--seed N] [--key C] [--affect Freude]
                                  [--tempo 100] [--out output/episodes]
                                  [--scope medium]

See docs/Tier4_Specs/episode_demo.md.
"""
from __future__ import annotations

import argparse
import logging
import random
import sys
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import NamedTuple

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
from episode.episode_planner import (
    _compute_fragmentation_schedule,
    _statement_span,
    extract_paired_skeleton,
)
from episode.episode_renderer import render_episode
from episode.rhythm_transform import load_transforms, select_transform
from subject_generator.generate import generate
from subject_generator.harmony import compute_pitch_levels, wrap_degree
from subject_generator.metre import bar_length as compute_bar_length
from subject_generator.subject_writer import (
    TICKS_PER_QUARTER,
    TICKS_PER_WHOLE,
    _Event,
    _midi_name,
    _parse_key,
    _to_ticks,
    degrees_to_midi_with_octave,
)

logger: logging.Logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

GAP_BARS: int = 1
UPPER_VELOCITY: int = 84
LOWER_VELOCITY: int = 68
GATE_FACTOR: Fraction = Fraction(19, 20)

GENRES_DIR: Path = _ROOT / "data" / "genres"
AFFECTS_DIR: Path = _ROOT / "data" / "rhetoric" / "affects"
DEFAULT_OUT: Path = _ROOT / "output" / "episodes"

HARPSICHORD_RH: tuple[int, int] = (53, 89)
HARPSICHORD_LH: tuple[int, int] = (36, 72)

SECTIONS: list[dict] = [
    {
        "label": "Subject + CS (reference)",
        "type": "reference",
    },
    {
        "label": "1-bar episode, descending step",
        "type": "episode",
        "bars": 1,
        "transposition": -1,
    },
    {
        "label": "2-bar episode, ascending step",
        "type": "episode",
        "bars": 2,
        "transposition": 1,
    },
    {
        "label": "3-bar episode, descending fifth",
        "type": "episode",
        "bars": 3,
        "transposition": -4,
    },
    {
        "label": "4-bar episode, descending step + voice exchange",
        "type": "episode",
        "bars": 4,
        "transposition": -1,
    },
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


def _compute_demo_octaves(
    skeleton: PairedSkeleton,
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> dict[int, list[int]]:
    """Assign octaves for both voices.  Upper = opening_octave, lower = opening_octave - 1."""
    upper_oct: int = brief.opening_octave
    lower_oct: int = brief.opening_octave - 1
    return {
        0: [upper_oct] * len(skeleton.upper_degrees),
        1: [lower_oct] * len(skeleton.lower_degrees),
    }


def _render_reference(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
    start_onset: Fraction,
    bar_len: Fraction,
) -> tuple[list[_Event], Fraction]:
    """Render Subject + CS as events.  Returns (events, end_onset)."""
    key: str = pair.home_key
    subj_deg: int = brief.opening_degree
    subj_oct: int = brief.opening_octave
    cs1_deg: int = pair.cs1_degrees[0]
    cs1_oct: int = brief.opening_octave - 1

    events: list[_Event] = []
    pos: Fraction = start_onset

    # Subject
    subj_pitches: list[int] = degrees_to_midi_with_octave(
        degrees=pair.subject_degrees,
        pitch_levels=pair.subject_pitch_levels,
        home_key=key,
        opening_degree=subj_deg,
        opening_octave=subj_oct,
    )
    for pitch, dur in zip(subj_pitches, pair.subject_durations):
        events.append(_Event(
            onset=pos, duration=dur, pitch=pitch,
            channel=0, velocity=UPPER_VELOCITY,
        ))
        pos += dur
    subj_end: Fraction = pos

    # CS1
    pos = start_onset
    cs_pitches: list[int] = degrees_to_midi_with_octave(
        degrees=pair.cs1_degrees,
        pitch_levels=pair.cs1_pitch_levels,
        home_key=key,
        opening_degree=cs1_deg,
        opening_octave=cs1_oct,
    )
    for pitch, dur in zip(cs_pitches, pair.cs1_durations):
        events.append(_Event(
            onset=pos, duration=dur, pitch=pitch,
            channel=1, velocity=LOWER_VELOCITY,
        ))
        pos += dur
    cs_end: Fraction = pos

    end: Fraction = max(subj_end, cs_end)
    return events, end


def _episode_notes_to_events(notes: list[Note]) -> list[_Event]:
    """Convert Note objects from render_episode to _Event tuples."""
    events: list[_Event] = []
    for n in notes:
        vel: int = UPPER_VELOCITY if n.voice == 0 else LOWER_VELOCITY
        events.append(_Event(
            onset=n.onset, duration=n.duration, pitch=n.pitch,
            channel=n.voice, velocity=vel,
        ))
    return events


def _print_header(seed: int, key: str, affect: str) -> None:
    print("=" * 70)
    print(f"EPISODE DEMO -- seed {seed}, key {key}, affect {affect}")
    print("=" * 70)
    print()


def _print_section_summary(
    section_num: int,
    section: dict,
    spec: EpisodeSpec | None,
    skeleton: PairedSkeleton,
    current_bar: int,
) -> None:
    """Print a human-readable summary of one section."""
    label: str = section["label"]
    if section["type"] == "reference":
        print(f"Section {section_num}: {label} (bar {current_bar}+)")
        return

    assert spec is not None
    end_bar: int = current_bar + section["bars"] - 1
    trans: int = section["transposition"]
    print(
        f"Section {section_num}: {label} "
        f"(bars {current_bar}-{end_bar}) -- transposition {trans}"
    )
    print(
        f"  Repetitions: {spec.repetition_count}, "
        f"fragmentation: {list(spec.fragmentation_schedule)}, "
        f"transforms: {list(spec.transform_schedule)}"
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
            f"transform={spec.transform_schedule[r]}"
        )
    if spec.bars >= 4 and spec.repetition_count >= 2:
        mid_rep: int = spec.repetition_count // 2
        print(f"  Voice exchange at rep {mid_rep + 1}.")
    print()


# ---------------------------------------------------------------------------
# MIDI and .note writing (reuse patterns from subject_writer)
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

    # Tempo track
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

    # One track per channel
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
    """Generate subject pair and render episode demo sections.

    Returns DemoResult with paths to the output files.
    """
    # 1. Resolve brief and generate pair
    brief_dict: dict = {
        "genre": "invention",
        "affect": affect,
        "home_key": key,
        "seed": seed,
        "scope": scope,
    }
    brief: ResolvedBrief = resolve(
        genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR, brief=brief_dict,
    )
    pair: GeneratedSubjectPair = generate(brief=brief)

    # 2. Extract skeleton
    skeleton: PairedSkeleton = extract_paired_skeleton(
        pair=pair, source="kopfmotiv",
    )

    bar_len: Fraction = compute_bar_length(metre=pair.metre)
    mode: str = brief.mode
    transforms_list = load_transforms()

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

    # 3. Print header
    _print_header(seed=seed, key=key, affect=affect)
    print(
        f"Subject: degrees {pair.subject_degrees}"
    )
    km_end: int = pair.zones.kopfmotiv_end
    print(
        f"Kopfmotiv: degrees {pair.subject_degrees[:km_end]}, "
        f"durations {pair.subject_durations[:km_end]}"
    )
    print(
        f"CS concurrent: degrees {list(skeleton.lower_degrees)}, "
        f"durations {list(skeleton.lower_durations)}"
    )
    print()

    # 4. Build sections
    all_events: list[_Event] = []
    current_bar: int = 1
    gap: Fraction = bar_len * GAP_BARS

    for sec_idx, section in enumerate(SECTIONS):
        sec_num: int = sec_idx + 1

        if section["type"] == "reference":
            # Render subject + CS
            onset: Fraction = (current_bar - 1) * bar_len
            ref_events, end_onset = _render_reference(
                pair=pair, brief=brief,
                start_onset=onset, bar_len=bar_len,
            )
            all_events.extend(ref_events)
            ref_bars: int = max(1, int((end_onset - onset + bar_len - Fraction(1, 10000)) / bar_len))
            _print_section_summary(
                section_num=sec_num, section=section, spec=None,
                skeleton=skeleton, current_bar=current_bar,
            )
            current_bar += ref_bars + GAP_BARS
            continue

        # Episode section
        ep_bars: int = section["bars"]
        trans: int = section["transposition"]

        # Compute repetitions
        span: Fraction = _statement_span(skeleton=skeleton, metre=pair.metre)
        n_reps: int = max(1, int(ep_bars * bar_len / span))

        # Fragmentation schedule
        frag_schedule: tuple[int, ...] = _compute_fragmentation_schedule(
            skeleton=skeleton, repetition_count=n_reps, scope=scope,
        )

        # Transform schedule
        transform_names: list[str] = []
        prev_name: str | None = None
        for r in range(n_reps):
            t = select_transform(
                repetition_index=r,
                total_repetitions=n_reps,
                base_durations=skeleton.upper_durations[:frag_schedule[r]],
                scope=scope,
                previous_transform=prev_name,
                transforms=transforms_list,
            )
            transform_names.append(t.name)
            prev_name = t.name

        # Octaves
        octaves: dict[int, list[int]] = _compute_demo_octaves(
            skeleton=skeleton, pair=pair, brief=brief,
        )

        spec = EpisodeSpec(
            start_bar=current_bar,
            bars=ep_bars,
            from_key=pair.home_key,
            to_key=pair.home_key,
            lead_voice=0,
            skeleton=skeleton,
            transposition_interval=trans,
            repetition_count=n_reps,
            fragmentation_schedule=frag_schedule,
            transform_schedule=tuple(transform_names),
            register={0: HARPSICHORD_RH, 1: HARPSICHORD_LH},
            octaves=octaves,
        )

        _print_section_summary(
            section_num=sec_num, section=section, spec=spec,
            skeleton=skeleton, current_bar=current_bar,
        )

        # Render
        notes: list[Note] = render_episode(
            spec=spec, pair=pair, scoring=scoring,
            bar_length=bar_len, mode=mode, metre=pair.metre,
        )

        all_events.extend(_episode_notes_to_events(notes=notes))
        current_bar += ep_bars + GAP_BARS

    total_bars: int = current_bar - GAP_BARS

    # 5. Write output
    stem: str = f"{affect}_{key}_{seed}"
    midi_path: Path = out_dir / f"{stem}.mid"
    note_path: Path = out_dir / f"{stem}.note"

    _write_midi(
        events=all_events, path=midi_path,
        tempo_bpm=tempo, metre=pair.metre, home_key=pair.home_key,
    )
    _write_note(
        events=all_events, path=note_path, metre=pair.metre,
    )

    print(f"MIDI: {midi_path}")
    print(f"Note: {note_path}")
    print("=" * 70)

    return DemoResult(
        midi_path=midi_path,
        note_path=note_path,
        seed=seed,
        total_bars=total_bars,
    )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main() -> None:
    parser = argparse.ArgumentParser(description="Episode demo generator")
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
