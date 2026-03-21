"""Write exordium listening demos: invention (octave answer) and fugue_2 (5th answer).

Run from the brava root:
    python tools/exordium_writer.py [--seed N] [--key C] [--tempo 100]

Produces 4 files in output/exordium/:
    invention_<key>_<seed>.mid
    invention_<key>_<seed>.note
    fugue_2_<key>_<seed>.mid
    fugue_2_<key>_<seed>.note
"""
import argparse
import logging
import random
import sys
from fractions import Fraction
from pathlib import Path

_ROOT: Path = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.brief_resolver import resolve
from src.domain import GeneratedSubjectPair, ResolvedBrief
from src.subject_generator.generate import generate_n

from tools.subject_writer import (
    _Event,
    _add_voice,
    _bar_length,
    _degree_to_opening_midi,
    _degrees_to_midi,
    _midi_name,
    _parse_key,
    _to_ticks,
    GENRES_DIR,
    AFFECTS_DIR,
    LEFT_HAND_RANGE,
    RIGHT_HAND_RANGE,
    TICKS_PER_QUARTER,
    TICKS_PER_WHOLE,
    VOICE_VELOCITIES,
    write_mid as _sw_write_mid,
    write_note as _sw_write_note,
)

logger: logging.Logger = logging.getLogger(__name__)

OUTPUT_DIR: Path = _ROOT / "output" / "exordium"

GENRES: tuple[str, ...] = ("invention", "fugue_2")


def _build_exordium_events(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> list[_Event]:
    """Build event list for one exordium demo (subject solo + answer entry with CS)."""
    bar: Fraction = _bar_length(metre=pair.metre)
    key: str = pair.home_key
    events: list[_Event] = []

    opening_octave: int = brief.opening_octave

    # Subject opening pitch (voice 0, right hand register)
    subj_open: int = _degree_to_opening_midi(
        degree=brief.opening_degree,
        home_key=key,
        octave=opening_octave,
    )

    pos: Fraction = Fraction(0)

    # Section 1: Subject solo (voice 0)
    pos = _add_voice(
        events=events,
        degrees=pair.subject_degrees,
        durations=pair.subject_durations,
        home_key=key,
        opening_midi=subj_open,
        start=pos,
        channel=0,
        velocity=VOICE_VELOCITIES[0],
        register=RIGHT_HAND_RANGE,
    )

    # Codetta bar for fugue: one bar of soprano solo bridging subject to answer.
    # This makes the fugue demo structurally distinct (3 bars solo vs 2).
    if brief.answer_interval == 5:
        # Bridge: hold the last subject degree for one bar.
        last_deg: int = pair.subject_degrees[-1]
        bridge_open: int = _degree_to_opening_midi(
            degree=last_deg,
            home_key=key,
            octave=opening_octave,
        )
        pos = _add_voice(
            events=events,
            degrees=[last_deg],
            durations=[bar],
            home_key=key,
            opening_midi=bridge_open,
            start=pos,
            channel=0,
            velocity=VOICE_VELOCITIES[0],
            register=RIGHT_HAND_RANGE,
        )

    # Section 2: Answer entry (voice 1) + CS (voice 0) simultaneously
    answer_start: Fraction = pos

    if brief.answer_interval == 8:
        # Invention: answer is subject at the octave below, same key
        answer_open: int = _degree_to_opening_midi(
            degree=pair.answer_degrees[0],
            home_key=key,
            octave=opening_octave - 1,
        )
        answer_end: Fraction = _add_voice(
            events=events,
            degrees=pair.answer_degrees,
            durations=pair.answer_durations,
            home_key=key,
            opening_midi=answer_open,
            start=answer_start,
            channel=1,
            velocity=VOICE_VELOCITIES[1],
            register=LEFT_HAND_RANGE,
        )
    else:
        # Fugue: answer in the dominant key
        answer_key: str = _resolve_answer_key(
            home_key=key,
        )
        answer_open = _degree_to_opening_midi(
            degree=pair.answer_degrees[0],
            home_key=answer_key,
            octave=opening_octave - 1,
        )
        answer_end = _add_voice(
            events=events,
            degrees=pair.answer_degrees,
            durations=pair.answer_durations,
            home_key=answer_key,
            opening_midi=answer_open,
            start=answer_start,
            channel=1,
            velocity=VOICE_VELOCITIES[1],
            register=LEFT_HAND_RANGE,
        )

    # CS1 plays simultaneously with the answer in voice 0
    cs_open: int = _degree_to_opening_midi(
        degree=pair.cs1_degrees[0],
        home_key=key,
        octave=opening_octave,
    )
    cs_end: Fraction = _add_voice(
        events=events,
        degrees=pair.cs1_degrees,
        durations=pair.cs1_durations,
        home_key=key,
        opening_midi=cs_open,
        start=answer_start,
        channel=0,
        velocity=VOICE_VELOCITIES[0],
        register=RIGHT_HAND_RANGE,
    )

    return events


def _resolve_answer_key(home_key: str) -> str:
    """Return the dominant key string for a given home key."""
    from src.key_journey_resolver import resolve_journey
    keys: list[str] = resolve_journey(
        home_key=home_key,
        journey=["V"],
    )
    return keys[0]


def _write_mid(
    events: list[_Event],
    metre: tuple[int, int],
    home_key: str,
    path: Path,
    tempo_bpm: int,
) -> None:
    """Write MIDI file from a raw event list."""
    import mido

    mid = mido.MidiFile(type=1, ticks_per_beat=TICKS_PER_QUARTER)
    tempo_track = mido.MidiTrack()
    tempo_track.append(mido.MetaMessage(
        "set_tempo", tempo=60_000_000 // tempo_bpm, time=0,
    ))
    tempo_track.append(mido.MetaMessage(
        "time_signature",
        numerator=metre[0],
        denominator=metre[1],
        time=0,
    ))
    tempo_track.append(mido.MetaMessage(
        "key_signature",
        key=home_key,
        time=0,
    ))
    mid.tracks.append(tempo_track)
    channels: list[int] = sorted({e.channel for e in events})
    for ch in channels:
        raw: list[tuple[int, int, mido.Message]] = []
        for ev in events:
            if ev.channel != ch:
                continue
            abs_on: int = _to_ticks(ev.onset)
            abs_off: int = _to_ticks(ev.onset + ev.duration)
            raw.append((abs_on, 1, mido.Message(
                "note_on", channel=ch, note=ev.pitch, velocity=ev.velocity, time=0,
            )))
            raw.append((abs_off, 0, mido.Message(
                "note_off", channel=ch, note=ev.pitch, velocity=0, time=0,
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
    metre: tuple[int, int],
    path: Path,
) -> None:
    """Write .note CSV file from a raw event list."""
    bar: Fraction = _bar_length(metre=metre)
    beat_dur: Fraction = Fraction(1, metre[1])
    rows: list[_Event] = sorted(events, key=lambda e: (e.onset, -e.pitch))
    lines: list[str] = ["offset,midi,duration,track,bar,beat,pitch"]
    for ev in rows:
        bar_num: int = int(ev.onset / bar) + 1
        beat_in_bar: float = float((ev.onset % bar) / beat_dur) + 1.0
        lines.append(
            f"{float(ev.onset):.4f},{ev.pitch},{float(ev.duration):.4f},{ev.channel},"
            f"{bar_num},{beat_in_bar:.2f},{_midi_name(ev.pitch)}"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="ascii")


def main() -> None:
    """Generate exordium demos for invention and fugue_2 using the same seed."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Exordium listening demo writer",
    )
    parser.add_argument("--seed", type=int, default=None, help="Seed (default: random)")
    parser.add_argument("--key", type=str, default="C", help="Home key (default: C)")
    parser.add_argument("--tempo", type=int, default=100, help="Tempo BPM (default: 100)")
    parser.add_argument("--out", type=Path, default=OUTPUT_DIR, help="Output directory")
    args: argparse.Namespace = parser.parse_args()

    logging.basicConfig(level=logging.DEBUG, format="%(levelname)s %(message)s")

    seed: int = args.seed if args.seed is not None else random.randint(0, 2**31 - 1)
    print(f"Seed: {seed}")

    args.out.mkdir(parents=True, exist_ok=True)

    # Generate the subject once using invention parameters, then reuse
    # it for both genres. Only answer_interval differs.
    SHARED_OVERRIDES: dict = {
        "affect": "Freude",
        "subject_length_bars": [2, 2],
        "scope": "medium",
        "stretto": "expected",
        "harmonic_rhythm": "bar",
        "codetta": "optional",
        "opening_degree": 1,
        "opening_octave": 5,
    }

    # Step 1: generate the subject pair once (using invention).
    base_brief_dict: dict = {
        "genre": "invention",
        "seed": seed,
        "home_key": args.key,
        **SHARED_OVERRIDES,
    }
    base_brief: ResolvedBrief = resolve(
        genres_dir=GENRES_DIR,
        affects_dir=AFFECTS_DIR,
        brief=base_brief_dict,
    )
    base_pairs: list[GeneratedSubjectPair] = generate_n(
        brief=base_brief,
        top_n=1,
    )
    assert len(base_pairs) > 0, f"No subjects generated with seed {seed}"
    base_pair: GeneratedSubjectPair = base_pairs[0]

    # Step 2: for each genre, rebuild the answer from the shared subject.
    for genre in GENRES:
        logger.info("=== Genre: %s ===", genre)

        brief_dict: dict = {
            "genre": genre,
            "seed": seed,
            "home_key": args.key,
            **SHARED_OVERRIDES,
        }
        brief: ResolvedBrief = resolve(
            genres_dir=GENRES_DIR,
            affects_dir=AFFECTS_DIR,
            brief=brief_dict,
        )

        # Regenerate only the answer for this genre's answer_interval.
        from src.answer_generator import generate_answer
        if brief.answer_interval == 8:
            answer_type: str = "octave"
        else:
            answer_type = base_pair.answer_type if base_pair.answer_type != "octave" else "tonal"
            # Re-detect for interval=5
            from src.subject_generator.generate import _detect_answer_type
            answer_type = _detect_answer_type(
                degrees=base_pair.subject_degrees,
                opening_degree=brief.opening_degree,
            )
        answer_degrees, answer_durations = generate_answer(
            subject_degrees=base_pair.subject_degrees,
            subject_durations=base_pair.subject_durations,
            answer_type=answer_type,
            opening_degree=brief.opening_degree,
            subject_modulates=brief.subject_modulates,
            answer_key_path=brief.answer_key_path,
            home_key=brief.home_key,
        )
        pair: GeneratedSubjectPair = GeneratedSubjectPair(
            subject_degrees=base_pair.subject_degrees,
            subject_durations=base_pair.subject_durations,
            answer_degrees=answer_degrees,
            answer_durations=answer_durations,
            answer_type=answer_type,
            cs1_degrees=base_pair.cs1_degrees,
            cs1_durations=base_pair.cs1_durations,
            cs2_degrees=base_pair.cs2_degrees,
            cs2_durations=base_pair.cs2_durations,
            zones=base_pair.zones,
            home_key=base_pair.home_key,
            metre=base_pair.metre,
            cs1_transform=base_pair.cs1_transform,
            cs2_transform=base_pair.cs2_transform,
            cell_catalogue=base_pair.cell_catalogue,
            cell_tables=base_pair.cell_tables,
        )

        events: list[_Event] = _build_exordium_events(
            pair=pair,
            brief=brief,
        )

        stem: str = f"{genre}_{args.key}_{seed}"
        mid_path: Path = args.out / f"{stem}.mid"
        note_path: Path = args.out / f"{stem}.note"

        _write_mid(
            events=events,
            metre=pair.metre,
            home_key=pair.home_key,
            path=mid_path,
            tempo_bpm=args.tempo,
        )
        _write_note(
            events=events,
            metre=pair.metre,
            path=note_path,
        )

        logger.info(
            "Written: %s, %s (subject=%s, answer=%s, answer_type=%s)",
            mid_path.name,
            note_path.name,
            pair.subject_degrees,
            pair.answer_degrees,
            pair.answer_type,
        )

    logger.info("Done. 4 files in %s", args.out)


if __name__ == "__main__":
    main()
