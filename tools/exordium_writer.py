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
from src.domain import ExordiumEvent, ExordiumRecipe, GeneratedSubjectPair, ResolvedBrief
from src.exordium_recipe import load_recipe, resolve_recipe
from src.subject_generator.generate import generate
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
# 3 = minor third; voices closer than a 3rd in the same register clash.
MIN_VOICE_SEPARATION_ST: int = 3

# Target MIDI range for the subject voice.
SUBJECT_MIDI_FLOOR: int = 53   # F3 — bottom of harpsichord RH
SUBJECT_MIDI_CEILING: int = 84  # C6 — comfortable RH upper bound


def _pick_voice_octave(
    degrees: list[int],
    pitch_levels: list[int],
    home_key: str,
    opening_degree: int,
    default_octave: int,
) -> int:
    """Choose an opening octave that keeps any voice within a sensible register.

    Tries the default octave first, then shifts up or down until the voice's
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


def _find_safe_octave(
    degrees: list[int],
    pitch_levels: list[int],
    durations: list[Fraction],
    other_events: list[_Event],
    home_key: str,
    default_octave: int,
    start: Fraction = Fraction(0),
) -> int:
    """Find an opening octave that avoids collisions with already-rendered events.

    Uses penalty-based search: collision is worst, then ceiling/floor violations.
    """
    my_onsets: list[Fraction] = [start + o for o in _build_onsets(durations)]

    best_oct: int = default_octave
    best_penalty: float = float("inf")

    for offset in range(0, 4):
        for direction in (0, 1, -1):
            oct: int = default_octave + direction * offset
            if oct < 1 or oct > 7:
                continue
            my_midi: list[int] = degrees_to_midi_with_octave(
                degrees=degrees,
                pitch_levels=pitch_levels,
                home_key=home_key,
                opening_degree=degrees[0],
                opening_octave=oct,
            )
            collision: bool = _has_collision_with_events(
                my_midi=my_midi,
                my_onsets=my_onsets,
                my_durations=durations,
                other_events=other_events,
            )
            ceiling_excess: int = max(0, max(my_midi) - SUBJECT_MIDI_CEILING)
            floor_deficit: int = max(0, SUBJECT_MIDI_FLOOR - min(my_midi))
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


def _has_collision_with_events(
    my_midi: list[int],
    my_onsets: list[Fraction],
    my_durations: list[Fraction],
    other_events: list[_Event],
) -> bool:
    """Return True if any note in my sequence is closer than MIN_VOICE_SEPARATION_ST
    to a simultaneously sounding note in other_events.

    Checks at each of my onset points what other notes are sounding.
    """
    for i, m_on in enumerate(my_onsets):
        for ev in other_events:
            ev_end: Fraction = ev.onset + ev.duration
            # Is the other event sounding at my onset?
            if ev.onset <= m_on < ev_end:
                if abs(my_midi[i] - ev.pitch) < MIN_VOICE_SEPARATION_ST:
                    return True
    return False


def _build_exordium_events(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> list[_Event]:
    """Build event list for one exordium demo using the recipe interpreter."""
    recipe: ExordiumRecipe = load_recipe(name=brief.exordium)
    resolved: list[ExordiumEvent] = resolve_recipe(
        recipe=recipe,
        pair=pair,
        brief=brief,
    )

    key: str = pair.home_key
    events: list[_Event] = []
    voice_octaves: dict[int, int] = {}
    voice_events: dict[int, list[_Event]] = {}

    for rev in resolved:
        if rev.material == "silent":
            continue

        if rev.voice not in voice_octaves:
            # First voice to enter the piece: tessitura-check the default.
            if not voice_octaves:
                default_oct: int = brief.opening_octave
                oct: int = _pick_voice_octave(
                    degrees=rev.degrees,
                    pitch_levels=rev.pitch_levels,
                    home_key=key,
                    opening_degree=rev.degrees[0],
                    default_octave=default_oct,
                )
            else:
                # Derive default from the first voice's resolved octave.
                first_voice: int = min(voice_octaves.keys())
                oct = voice_octaves[first_voice] - (rev.voice - first_voice)
        else:
            oct = voice_octaves[rev.voice]

        # Collision-avoidance against temporally overlapping events from other voices.
        other_events: list[_Event] = []
        for v, ev_list in voice_events.items():
            if v != rev.voice:
                other_events.extend(ev_list)

        rev_end: Fraction = rev.onset + sum(rev.durations, Fraction(0))
        overlapping: list[_Event] = [
            e for e in other_events
            if e.onset < rev_end and rev.onset < e.onset + e.duration
        ]
        if overlapping:
            oct = _find_safe_octave(
                degrees=rev.degrees,
                pitch_levels=rev.pitch_levels,
                durations=rev.durations,
                other_events=overlapping,
                home_key=key,
                default_octave=oct,
                start=rev.onset,
            )

        voice_octaves[rev.voice] = oct
        pre_len: int = len(events)
        _add_voice(
            events=events,
            degrees=rev.degrees,
            durations=rev.durations,
            pitch_levels=rev.pitch_levels,
            home_key=key,
            opening_degree=rev.degrees[0],
            opening_octave=oct,
            start=rev.onset,
            channel=rev.voice,
            velocity=VOICE_VELOCITIES[rev.voice],
        )
        voice_events.setdefault(rev.voice, []).extend(events[pre_len:])

    return events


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
        "exordium": "standard_exposition"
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
