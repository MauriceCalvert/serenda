"""Contract tests for the MidiWriter shell port (Phase 2).

The `.mid` render is PAST the engraving byte-guard (humanisation may vary the
performed timing/dynamics), so this pins MIDI STRUCTURE, not raw bytes: a
well-formed file has one tempo/meta track plus one track per channel, each
opening with a program_change at tick 0. The in-memory `BufferMidiWriter`
captures the same MidiFile the real writer saves, and the driver routes the
render through the injected port.

Falsifiability (CLAUDE.md): the well-formedness guard MUST reject a writer that
drops the tempo/meta track -- else it proves nothing.
"""
from fractions import Fraction
from pathlib import Path

import mido
import pytest

from common.testing.fakes import BufferMidiWriter
from exordium.exordium_writer import REAL_MID_WRITER, _build_mid
from midi.subject_writer import _Event

# Every channel's General MIDI program (the harpsichord's): the writer takes no default (S9.3).
_PROGRAMS: dict[int, int] = {ch: 6 for ch in range(16)}

_METRE: tuple[int, int] = (4, 4)
_HOME_KEY: str = "C"
_TEMPO: int = 100

_EVENTS: list[_Event] = [
    _Event(onset=Fraction(0), duration=Fraction(1, 2), pitch=60, channel=0, velocity=80),
    _Event(onset=Fraction(0), duration=Fraction(1, 2), pitch=48, channel=1, velocity=72),
    _Event(onset=Fraction(1, 2), duration=Fraction(1, 2), pitch=62, channel=0, velocity=80),
]
_N_CHANNELS: int = 2


def _assert_wellformed(mid: mido.MidiFile, n_channels: int) -> None:
    """A faithful `.mid`: one tempo/meta track carrying set_tempo +
    time_signature + key_signature, then one track per channel each opening
    with a program_change at tick 0."""
    assert len(mid.tracks) == n_channels + 1, (
        f"expected {n_channels + 1} tracks (1 meta + {n_channels} channels), "
        f"got {len(mid.tracks)}"
    )
    meta_types: set[str] = {m.type for m in mid.tracks[0]}
    assert {"set_tempo", "time_signature", "key_signature"} <= meta_types, meta_types
    for track in mid.tracks[1:]:
        first: mido.Message = track[0]
        assert first.type == "program_change" and first.time == 0, first


def _msg_types(mid: mido.MidiFile) -> list[list[str]]:
    """Per-track message-type sequence, with the save-time `end_of_track`
    filtered so an in-memory build compares equal to a saved+reloaded file."""
    return [
        [m.type for m in track if m.type != "end_of_track"]
        for track in mid.tracks
    ]


def check_real_writer_emits_wellformed_mid() -> None:
    buf: BufferMidiWriter = BufferMidiWriter()
    buf.write_mid(
        events=_EVENTS, metre=_METRE, home_key=_HOME_KEY, path=Path("x.mid"),
        tempo_bpm=_TEMPO, programs=_PROGRAMS,
    )
    _assert_wellformed(buf.last, _N_CHANNELS)


def check_buffer_captures_the_saved_structure(tmp_path: Path) -> None:
    """The real writer saves to disk; the fake captures the object. The saved+
    reloaded structure equals the captured structure (end_of_track aside) --
    so the fake is a faithful stand-in and `save` round-trips the build."""
    disk: Path = tmp_path / "real.mid"
    REAL_MID_WRITER.write_mid(
        events=_EVENTS, metre=_METRE, home_key=_HOME_KEY, path=disk,
        tempo_bpm=_TEMPO, programs=_PROGRAMS,
    )
    reloaded: mido.MidiFile = mido.MidiFile(str(disk))
    buf: BufferMidiWriter = BufferMidiWriter()
    buf.write_mid(
        events=_EVENTS, metre=_METRE, home_key=_HOME_KEY, path=Path("mem.mid"),
        tempo_bpm=_TEMPO, programs=_PROGRAMS,
    )
    assert _msg_types(reloaded) == _msg_types(buf.last)


def check_driver_routes_through_injected_mid_writer(tmp_path: Path) -> None:
    from driver import compose
    from tests.genre_fixture import a_composable_genre

    g: str = a_composable_genre()
    buf: BufferMidiWriter = BufferMidiWriter()
    compose(
        brief_dict={"genre": g, "affect": "Freude", "home_key": "C",
                    "tension_curve": "arch", "seed": 42},
        output_dir=tmp_path, trace=False, humanise_profile=None,
        mid_writer=buf,
    )
    assert len(buf.files) == 1
    assert buf.written_paths[0] == tmp_path / f"{g}_C_42.mid"
    _assert_wellformed(buf.last, n_channels=len({e.channel for e in _events_of(buf)}))
    # Captured in memory -> no .mid rendered to disk; the .note still is.
    assert not (tmp_path / f"{g}_C_42.mid").exists()
    assert (tmp_path / f"{g}_C_42.note").exists()


def _events_of(buf: BufferMidiWriter) -> list[_Event]:
    """Recover the channels present in the captured MidiFile (its non-meta
    tracks) so the well-formedness check knows the channel count."""
    return [
        _Event(onset=Fraction(0), duration=Fraction(0), pitch=0, channel=i, velocity=0)
        for i in range(len(buf.last.tracks) - 1)
    ]


class _BadMidiWriter:
    """A deliberately non-faithful `MidiWriter`: builds the real MidiFile but
    DROPS the tempo/meta track. The well-formedness guard must reject it."""

    def write_mid(
        self, events: list[_Event], metre: tuple[int, int], home_key: str,
        path: Path, tempo_bpm: int, programs: dict[int, int],
        curves: object = None, mix: object = None, dialects: object = None,
    ) -> None:
        mid: mido.MidiFile = _build_mid(
            events=events, metre=metre, home_key=home_key, tempo_bpm=tempo_bpm, programs=programs,
        )
        mid.tracks = mid.tracks[1:]  # drop the meta track -- now malformed
        self.last: mido.MidiFile = mid


def check_wellformed_guard_rejects_a_bad_writer() -> None:
    bad: _BadMidiWriter = _BadMidiWriter()
    bad.write_mid(
        events=_EVENTS, metre=_METRE, home_key=_HOME_KEY, path=Path("x.mid"),
        tempo_bpm=_TEMPO, programs=_PROGRAMS,
    )
    with pytest.raises(AssertionError):
        _assert_wellformed(bad.last, _N_CHANNELS)
