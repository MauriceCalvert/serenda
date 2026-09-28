"""MIDI writer checks — harpsichord program stamp (v1_2_plan OD-2)."""

from fractions import Fraction
from pathlib import Path

import mido
import pytest

from common.constants import MIDI_PROGRAM_HARPSICHORD
from exordium.exordium_writer import _Event, _write_mid


def _two_voice_events() -> list[_Event]:
    return [
        _Event(onset=Fraction(0), duration=Fraction(1, 4), pitch=60,
               channel=0, velocity=80),
        _Event(onset=Fraction(0), duration=Fraction(1, 4), pitch=48,
               channel=1, velocity=72),
        _Event(onset=Fraction(1, 4), duration=Fraction(1, 4), pitch=62,
               channel=0, velocity=80),
    ]


def check_every_channel_track_opens_with_its_program(
    tmp_path: Path,
) -> None:
    path: Path = tmp_path / "stamp.mid"
    _write_mid(
        events=_two_voice_events(),
        metre=(4, 4),
        home_key="C",
        path=path,
        tempo_bpm=96,
        programs={0: MIDI_PROGRAM_HARPSICHORD, 1: MIDI_PROGRAM_HARPSICHORD},
    )
    mid = mido.MidiFile(str(path))
    note_tracks: list = [
        t for t in mid.tracks
        if any(m.type in ("note_on", "note_off") for m in t)
    ]
    assert len(note_tracks) == 2, (
        f"expected 2 channel tracks, got {len(note_tracks)}"
    )
    for track in note_tracks:
        non_meta = [m for m in track if not m.is_meta]
        assert non_meta[0].type == "program_change", (
            f"first channel message is {non_meta[0].type}, "
            f"not program_change"
        )
        assert non_meta[0].program == MIDI_PROGRAM_HARPSICHORD, (
            f"program {non_meta[0].program} != harpsichord "
            f"{MIDI_PROGRAM_HARPSICHORD}"
        )
        assert non_meta[0].time == 0, "program_change must sit at tick 0"


def check_program_change_precedes_tick_zero_notes(tmp_path: Path) -> None:
    path: Path = tmp_path / "order.mid"
    _write_mid(
        events=_two_voice_events(),
        metre=(4, 4),
        home_key="C",
        path=path,
        tempo_bpm=96,
        programs={0: MIDI_PROGRAM_HARPSICHORD, 1: MIDI_PROGRAM_HARPSICHORD},
    )
    mid = mido.MidiFile(str(path))
    for track in mid.tracks:
        seen_note: bool = False
        for m in track:
            if m.type in ("note_on", "note_off"):
                seen_note = True
            if m.type == "program_change":
                assert not seen_note, (
                    "program_change appears after note events"
                )


def _programs_in(path: Path) -> dict[int, int]:
    mid = mido.MidiFile(str(path))
    return {
        m.channel: m.program
        for t in mid.tracks for m in t if m.type == "program_change"
    }


def check_per_channel_programs_are_stamped(tmp_path: Path) -> None:
    # A consort passes a voice -> GM program map; each channel gets its own
    # timbre (TV-3, so the recorder consort no longer plays as a harpsichord).
    path: Path = tmp_path / "consort.mid"
    _write_mid(
        events=_two_voice_events(), metre=(4, 4), home_key="C",
        path=path, tempo_bpm=96, programs={0: 74, 1: 74},
    )
    assert _programs_in(path) == {0: 74, 1: 74}


def check_a_channel_without_a_program_is_refused(tmp_path: Path) -> None:
    # REJECT: a channel absent from the map has no program; there is no default (nvoice_parts.md S9.3),
    # so a partial map is refused rather than silently dropping a voice to the harpsichord.
    path: Path = tmp_path / "partial.mid"
    with pytest.raises(AssertionError, match="no General MIDI program"):
        _write_mid(
            events=_two_voice_events(), metre=(4, 4), home_key="C",
            path=path, tempo_bpm=96, programs={0: 74},
        )
