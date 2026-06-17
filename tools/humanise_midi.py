"""Humanise a standalone MIDI file with the src/humanisation layer.

Unlike driver.compose (which has a FormalPlan to derive phrasing from),
this works on any two-/few-voice .mid: it reads tempo, metre and key from
the file, treats each MIDI channel as a voice, groups the bars into fixed
phrases, and writes a humanised .mid through the project's own writer.

Usage:
    python tools/humanise_midi.py IN.mid OUT.mid
        [--profile harpsichord/baroque] [--bars-per-phrase 4]

Deterministic: same input + profile -> identical output (A005).
"""
import argparse
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import mido

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from common.constants import HUMANISATION_DEFAULT_INTENSITY  # noqa: E402
from common.domain import Note  # noqa: E402
from exordium.exordium_writer import _Event, _write_mid  # noqa: E402
from humanisation import humanise, load_profile  # noqa: E402
from humanisation.analysis import phrases_by_bar  # noqa: E402

_DEFAULT_KEY: str = "C"
_DEFAULT_TEMPO_US: int = 500_000  # 120 bpm
_DEFAULT_METRE: tuple[int, int] = (4, 4)


class _Read(argparse.Namespace):
    notes: list[Note]
    metre: tuple[int, int]
    tempo_bpm: int
    home_key: str
    base_velocity: dict[int, int]


def _read_midi(path: Path) -> _Read:
    """Extract notes (whole-note Fraction timing, channel as voice) plus
    the tempo / metre / key / per-voice nominal velocity from a .mid."""
    mid = mido.MidiFile(str(path))
    ticks_per_whole: int = mid.ticks_per_beat * 4
    tempo_us: int = _DEFAULT_TEMPO_US
    metre: tuple[int, int] = _DEFAULT_METRE
    home_key: str = _DEFAULT_KEY

    notes: list[Note] = []
    velocities: dict[int, list[int]] = {}
    for track in mid.tracks:
        clock: int = 0
        open_notes: dict[tuple[int, int], tuple[int, int]] = {}
        for msg in track:
            clock += msg.time
            if msg.type == "set_tempo":
                tempo_us = msg.tempo
            elif msg.type == "time_signature":
                metre = (msg.numerator, msg.denominator)
            elif msg.type == "key_signature":
                home_key = msg.key
            elif msg.type == "note_on" and msg.velocity > 0:
                open_notes[(msg.channel, msg.note)] = (clock, msg.velocity)
                velocities.setdefault(msg.channel, []).append(msg.velocity)
            elif msg.type == "note_off" or (
                msg.type == "note_on" and msg.velocity == 0
            ):
                started: tuple[int, int] | None = open_notes.pop(
                    (msg.channel, msg.note), None)
                if started is None:
                    continue
                onset_tick, _ = started
                notes.append(Note(
                    pitch=msg.note,
                    onset=Fraction(onset_tick, ticks_per_whole),
                    duration=Fraction(max(1, clock - onset_tick), ticks_per_whole),
                    voice=msg.channel,
                    degree=1,
                ))
    assert notes, f"no notes found in {path}"
    base_velocity: dict[int, int] = {
        channel: Counter(vels).most_common(1)[0][0]
        for channel, vels in velocities.items()
    }
    result = _Read()
    result.notes = notes
    result.metre = metre
    result.tempo_bpm = round(60_000_000 / tempo_us)
    result.home_key = home_key
    result.base_velocity = base_velocity
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Humanise a standalone .mid")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--profile", type=str, default="harpsichord/baroque",
                        metavar="INSTRUMENT/STYLE")
    parser.add_argument("--bars-per-phrase", type=int, default=4)
    parser.add_argument(
        "--intensity", type=float, default=HUMANISATION_DEFAULT_INTENSITY,
        help="expressive intensity in [0, 1]; lower is more restrained "
             f"(default {HUMANISATION_DEFAULT_INTENSITY})",
    )
    args = parser.parse_args()

    assert args.input.exists(), f"input not found: {args.input}"
    instrument, _, style = args.profile.partition("/")
    assert instrument and style, (
        f"--profile must be 'instrument/style', got {args.profile!r}")

    read: _Read = _read_midi(args.input)
    profile = load_profile(instrument=instrument, style=style)
    bar_whole: Fraction = Fraction(read.metre[0], read.metre[1])
    total_whole: float = float(
        max(n.onset + n.duration for n in read.notes))
    phrases = phrases_by_bar(
        total_whole=total_whole,
        bar_whole=float(bar_whole),
        bars_per_phrase=args.bars_per_phrase,
    )
    performed = humanise(
        notes=read.notes,
        base_velocity=read.base_velocity,
        profile=profile,
        metre=read.metre,
        tempo_bpm=read.tempo_bpm,
        bar_length=bar_whole,
        phrases=phrases,
        intensity=args.intensity,
    )
    events: list[_Event] = [
        _Event(onset=p.onset, duration=p.duration, pitch=p.pitch,
               channel=p.voice, velocity=p.velocity)
        for p in performed
    ]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    _write_mid(
        events=events,
        metre=read.metre,
        home_key=read.home_key,
        path=args.output,
        tempo_bpm=read.tempo_bpm,
    )
    print(
        f"humanised {len(read.notes)} notes "
        f"({read.tempo_bpm} bpm, {read.metre[0]}/{read.metre[1]}, "
        f"{args.profile}, intensity {args.intensity}) -> {args.output}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
