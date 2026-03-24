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

import mido

from src.brief_resolver import resolve
from src.domain import GeneratedSubjectPair, ResolvedBrief
from src.subject_generator.generate import generate
from src.subject_generator.harmony import compute_pitch_levels

from tools.subject_writer import (
    _Event,
    _add_voice,
    _bar_length,
    _midi_name,
    _to_ticks,
    degrees_to_midi_with_octave,
    GENRES_DIR,
    AFFECTS_DIR,
    TICKS_PER_QUARTER,
    TICKS_PER_WHOLE,
    VOICE_VELOCITIES,
    write_mid as _sw_write_mid,
    write_note as _sw_write_note,
)

logger: logging.Logger = logging.getLogger(__name__)

OUTPUT_DIR: Path = _ROOT / "output" / "exordium"

GENRES: tuple[str, ...] = ("invention", "fugue_2")

# Minimum vertical separation between simultaneous voices (semitones).
MIN_VOICE_SEPARATION_ST: int = 2

# Target MIDI range for the subject voice.
SUBJECT_MIDI_FLOOR: int = 53   # F3 — bottom of harpsichord RH
SUBJECT_MIDI_CEILING: int = 84  # C6 — comfortable RH upper bound


def _pick_subject_octave(
    degrees: list[int],
    pitch_levels: list[int],
    home_key: str,
    opening_degree: int,
    default_octave: int,
) -> int:
    """Choose an opening octave that keeps the subject within a sensible register.

    Tries the default octave first, then shifts up or down until the subject's
    lowest note is at or above SUBJECT_MIDI_FLOOR and the highest is at or
    below SUBJECT_MIDI_CEILING.
    """
    for offset in range(0, 4):
        for direction in (0, 1, -1):
            oct: int = default_octave + direction * offset
            if oct < 1 or oct > 7:
                continue
            midi: list[int] = degrees_to_midi_with_octave(
                degrees=degrees,
                pitch_levels=pitch_levels,
                home_key=home_key,
                opening_degree=opening_degree,
                opening_octave=oct,
            )
            if min(midi) >= SUBJECT_MIDI_FLOOR and max(midi) <= SUBJECT_MIDI_CEILING:
                return oct
    # Fallback: prefer floor compliance over ceiling.
    for offset in range(0, 4):
        oct = default_octave + offset
        if oct > 7:
            break
        midi = degrees_to_midi_with_octave(
            degrees=degrees,
            pitch_levels=pitch_levels,
            home_key=home_key,
            opening_degree=opening_degree,
            opening_octave=oct,
        )
        if min(midi) >= SUBJECT_MIDI_FLOOR:
            return oct
    return default_octave


def _build_onsets(durations: list[Fraction]) -> list[Fraction]:
    """Return cumulative onset positions from a list of durations."""
    onsets: list[Fraction] = []
    pos: Fraction = Fraction(0)
    for dur in durations:
        onsets.append(pos)
        pos += dur
    return onsets


def _cs_has_collision(
    cs_midi: list[int],
    ans_midi: list[int],
    cs_onsets: list[Fraction],
    ans_onsets: list[Fraction],
    answer_durations: list[Fraction],
) -> bool:
    """Return True if CS and answer are closer than MIN_VOICE_SEPARATION_ST anywhere."""
    # Check simultaneous onsets.
    ai: int = 0
    ci: int = 0
    while ai < len(ans_onsets) and ci < len(cs_onsets):
        if ans_onsets[ai] == cs_onsets[ci]:
            if abs(cs_midi[ci] - ans_midi[ai]) < MIN_VOICE_SEPARATION_ST:
                return True
            ai += 1
            ci += 1
        elif ans_onsets[ai] < cs_onsets[ci]:
            ai += 1
        else:
            ci += 1
    # Check sounding-against: at each CS onset, what answer note is sounding?
    ans_pos: Fraction = Fraction(0)
    for ci_idx in range(len(cs_onsets)):
        cs_on: Fraction = cs_onsets[ci_idx]
        ans_idx: int = -1
        ans_pos = Fraction(0)
        for a_i in range(len(answer_durations)):
            if ans_pos <= cs_on < ans_pos + answer_durations[a_i]:
                ans_idx = a_i
                break
            ans_pos += answer_durations[a_i]
        if ans_idx >= 0:
            if abs(cs_midi[ci_idx] - ans_midi[ans_idx]) < MIN_VOICE_SEPARATION_ST:
                return True
    return False


def _find_safe_cs_octave(
    cs_degrees: list[int],
    cs_pitch_levels: list[int],
    cs_durations: list[Fraction],
    answer_degrees: list[int],
    answer_pitch_levels: list[int],
    answer_durations: list[Fraction],
    home_key: str,
    cs_opening_octave: int,
    answer_opening_octave: int,
) -> int:
    """Find a CS opening octave within the target tessitura that avoids voice collisions.

    Tries the default octave first, then shifts up or down (preferring the
    direction that stays within SUBJECT_MIDI_FLOOR..SUBJECT_MIDI_CEILING).
    """
    cs_onsets: list[Fraction] = _build_onsets(cs_durations)
    ans_onsets: list[Fraction] = _build_onsets(answer_durations)
    ans_midi: list[int] = degrees_to_midi_with_octave(
        degrees=answer_degrees,
        pitch_levels=answer_pitch_levels,
        home_key=home_key,
        opening_degree=answer_degrees[0],
        opening_octave=answer_opening_octave,
    )

    best_oct: int = cs_opening_octave
    best_penalty: float = float("inf")

    for offset in range(0, 4):
        for direction in (0, 1, -1):
            oct: int = cs_opening_octave + direction * offset
            if oct < 1 or oct > 7:
                continue
            cs_midi: list[int] = degrees_to_midi_with_octave(
                degrees=cs_degrees,
                pitch_levels=cs_pitch_levels,
                home_key=home_key,
                opening_degree=cs_degrees[0],
                opening_octave=oct,
            )
            collision: bool = _cs_has_collision(
                cs_midi=cs_midi,
                ans_midi=ans_midi,
                cs_onsets=cs_onsets,
                ans_onsets=ans_onsets,
                answer_durations=answer_durations,
            )
            # Penalty: collision is worst, then ceiling/floor violations.
            ceiling_excess: int = max(0, max(cs_midi) - SUBJECT_MIDI_CEILING)
            floor_deficit: int = max(0, SUBJECT_MIDI_FLOOR - min(cs_midi))
            penalty: float = (
                1000.0 * int(collision)
                + 10.0 * ceiling_excess
                + 5.0 * floor_deficit
            )
            if penalty < best_penalty:
                best_penalty = penalty
                best_oct = oct
            if penalty == 0.0:
                return oct

    return best_oct


def _build_exordium_events(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> list[_Event]:
    """Build event list for one exordium demo (subject solo + answer entry with CS)."""
    key: str = pair.home_key
    events: list[_Event] = []
    subj_deg: int = brief.opening_degree
    answer_pls: list[int] = compute_pitch_levels(degrees=pair.answer_degrees)

    # Pick a subject octave that keeps the melody in a sensible register.
    opening_octave: int = _pick_subject_octave(
        degrees=pair.subject_degrees,
        pitch_levels=pair.subject_pitch_levels,
        home_key=key,
        opening_degree=subj_deg,
        default_octave=brief.opening_octave,
    )

    pos: Fraction = Fraction(0)

    # Section 1: Subject solo (voice 0)
    pos = _add_voice(
        events=events,
        degrees=pair.subject_degrees,
        durations=pair.subject_durations,
        pitch_levels=pair.subject_pitch_levels,
        home_key=key,
        opening_degree=subj_deg,
        opening_octave=opening_octave,
        start=pos,
        channel=0,
        velocity=VOICE_VELOCITIES[0],
    )

    # Section 2: Answer entry (voice 1) + CS (voice 0) simultaneously
    answer_start: Fraction = pos
    answer_oct: int = opening_octave - 1

    # Find a CS octave that avoids voice collisions with the answer.
    cs_oct: int = _find_safe_cs_octave(
        cs_degrees=pair.cs1_degrees,
        cs_pitch_levels=pair.cs1_pitch_levels,
        cs_durations=pair.cs1_durations,
        answer_degrees=pair.answer_degrees,
        answer_pitch_levels=answer_pls,
        answer_durations=pair.answer_durations,
        home_key=key,
        cs_opening_octave=opening_octave,
        answer_opening_octave=answer_oct,
    )

    # All degree sequences (answer, CS) are in home-key degree space.
    # The answer_degrees already encode dominant-key pitches as home-key
    # degree numbers (e.g. degree 5 = dominant).  Rendering in the home
    # key produces the correct pitches; rendering in the answer key would
    # double-transpose.
    answer_end: Fraction = _add_voice(
        events=events,
        degrees=pair.answer_degrees,
        durations=pair.answer_durations,
        pitch_levels=answer_pls,
        home_key=key,
        opening_degree=pair.answer_degrees[0],
        opening_octave=answer_oct,
        start=answer_start,
        channel=1,
        velocity=VOICE_VELOCITIES[1],
    )

    cs_end: Fraction = _add_voice(
        events=events,
        degrees=pair.cs1_degrees,
        durations=pair.cs1_durations,
        pitch_levels=pair.cs1_pitch_levels,
        home_key=key,
        opening_degree=pair.cs1_degrees[0],
        opening_octave=cs_oct,
        start=answer_start,
        channel=0,
        velocity=VOICE_VELOCITIES[0],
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
        "opening_octave": 4,
    }

    # Generate a full subject pair per genre so each CS is validated
    # against its own answer (invention octave vs fugue fifth).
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
        pair: GeneratedSubjectPair = generate(brief=brief)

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
