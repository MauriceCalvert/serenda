"""Humanise a standalone MIDI file with the src/humanisation layer.

Unlike driver.compose (which has a FormalPlan to derive phrasing from),
this works on any two-/few-voice .mid: it reads tempo, metre and key from
the file, treats each MIDI channel as a voice, groups the bars into fixed
phrases, and writes a humanised .mid through the project's own writer.

Usage:
    python tools/humanise_midi.py IN.mid OUT.mid
        [--profile harpsichord/baroque] [--bars-per-phrase 4] [--target vpo_ks]

`--target` writes the render target's dialect exactly as a compose does (the dynamic CC
curve for a cc-mode target, the articulation labels a keyswitch target arms): a sustained
sampler such as VPO renders dead-flat without it, and `reaper_render` refuses that render.

Deterministic: same input + profile -> identical output (A005).
"""
import argparse
import sys
from collections import Counter
from dataclasses import dataclass, replace
from fractions import Fraction
from pathlib import Path
from typing import Callable

import mido
from mido.messages import BaseMessage

from common.constants import HUMANISATION_DEFAULT_INTENSITY
from common.domain import Note
from driver_sidecar import _build_render_curves
from exordium.exordium_writer import _Event, _write_mid
from humanisation import load_profile
from humanisation.engine import humanise_with_labels
from humanisation.target import load_target
from humanisation.analysis import phrases_by_bar

_DEFAULT_KEY: str = "C"
_DEFAULT_TEMPO_US: int = 500_000  # 120 bpm
_DEFAULT_METRE: tuple[int, int] = (4, 4)
# A MIDI beat is a quarter note, so a whole note is four of them.
_BEATS_PER_WHOLE: int = 4
_US_PER_MINUTE: int = 60_000_000


@dataclass(frozen=True)
class _Header:
    """What the file's meta messages declare about the piece as a whole. Each
    field defaults to what is assumed when the file declares nothing."""

    tempo_us: int = _DEFAULT_TEMPO_US
    metre: tuple[int, int] = _DEFAULT_METRE
    home_key: str = _DEFAULT_KEY


# The meta dispatch as a rule table rather than an if/elif chain (A001):
# message type -> the _Header field it sets, and how to read its payload.
_HEADER_FIELDS: dict[str, tuple[str, Callable[[BaseMessage], object]]] = {
    "set_tempo": ("tempo_us", lambda m: m.tempo),
    "time_signature": ("metre", lambda m: (m.numerator, m.denominator)),
    "key_signature": ("home_key", lambda m: m.key),
}


class _Read(argparse.Namespace):
    notes: list[Note]
    metre: tuple[int, int]
    tempo_bpm: int
    home_key: str
    base_velocity: dict[int, int]


def _absorb_header(*, msg: BaseMessage, header: _Header) -> _Header:
    """*header* with the field *msg* declares replaced, or *header* itself when
    the message declares none. A later declaration wins, as playback does."""
    field: tuple[str, Callable[[BaseMessage], object]] | None = (
        _HEADER_FIELDS.get(msg.type))
    if field is None:
        return header
    name, read = field
    return replace(header, **{name: read(msg)})


def _is_note_off(*, msg: BaseMessage) -> bool:
    """True for a note_off, and for the zero-velocity note_on MIDI permits
    in its place."""
    return msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0)


def _scan_track(
    *, track: mido.MidiTrack, ticks_per_whole: int, header: _Header,
    notes: list[Note], velocities: dict[int, list[int]],
) -> _Header:
    """Walk one track: append its sounding notes to *notes*, its note-on
    velocities to *velocities*, and return the header as this track leaves it.
    The header threads across tracks because a .mid declares tempo, metre and key
    once, in whichever track carries the meta events."""
    clock: int = 0
    open_notes: dict[tuple[int, int], tuple[int, int]] = {}
    for msg in track:
        clock += msg.time
        header = _absorb_header(msg=msg, header=header)
        if msg.type == "note_on" and msg.velocity > 0:
            open_notes[(msg.channel, msg.note)] = (clock, msg.velocity)
            velocities.setdefault(msg.channel, []).append(msg.velocity)
            continue
        if not _is_note_off(msg=msg):
            continue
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
    return header


def _read_midi(path: Path) -> _Read:
    """Extract notes (whole-note Fraction timing, channel as voice) plus
    the tempo / metre / key / per-voice nominal velocity from a .mid."""
    mid = mido.MidiFile(str(path))
    ticks_per_whole: int = mid.ticks_per_beat * _BEATS_PER_WHOLE
    header: _Header = _Header()

    notes: list[Note] = []
    velocities: dict[int, list[int]] = {}
    for track in mid.tracks:
        header = _scan_track(
            track=track, ticks_per_whole=ticks_per_whole, header=header,
            notes=notes, velocities=velocities,
        )
    assert notes, f"no notes found in {path}"
    base_velocity: dict[int, int] = {
        channel: Counter(vels).most_common(1)[0][0]
        for channel, vels in velocities.items()
    }
    result = _Read()
    result.notes = notes
    result.metre = header.metre
    result.tempo_bpm = round(_US_PER_MINUTE / header.tempo_us)
    result.home_key = header.home_key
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
    parser.add_argument(
        "--target", type=str, default=None, metavar="NAME",
        help="render-engine target (data/humanisation/targets/<name>.yaml), as compose's "
             "--target: writes its dynamic CC / keyswitch dialect")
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
    performed, labels = humanise_with_labels(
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
    target = load_target(args.target) if args.target else None
    curves = _build_render_curves(target=target, events=events, labels_by_voice=labels)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    _write_mid(
        events=events,
        metre=read.metre,
        home_key=read.home_key,
        path=args.output,
        tempo_bpm=read.tempo_bpm,
        target=target,
        curves=curves,
    )
    print(
        f"humanised {len(read.notes)} notes "
        f"({read.tempo_bpm} bpm, {read.metre[0]}/{read.metre[1]}, "
        f"{args.profile}, intensity {args.intensity}) -> {args.output}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
