"""Checks for chord roll + voicing (perf-render P4).

A block chord (>= 3 notes attacking at one tick) is spread by the target's
chord_roll_ms per note and the top note is lifted. A 2-note contrapuntal
vertical is NOT rolled, so a non-chordal keyboard render stays byte-identical
(the falsifiable keyboard guard). A target with no chord_roll (the consort) never
staggers."""
from fractions import Fraction
from pathlib import Path

import mido

from exordium.exordium_writer import _Event, _write_mid
from humanisation.target import build_target, load_target

# Every channel's General MIDI program (the harpsichord's): the writer takes no default (S9.3).
_PROGRAMS: dict[int, int] = {ch: 6 for ch in range(16)}


def _abs_messages(path: Path, channel: int) -> list[tuple[int, mido.Message]]:
    mid = mido.MidiFile(str(path))
    out: list[tuple[int, mido.Message]] = []
    for track in mid.tracks:
        tick: int = 0
        for m in track:
            tick += m.time
            if not m.is_meta and getattr(m, "channel", None) == channel:
                out.append((tick, m))
    return out


def _note_ons(path: Path, channel: int) -> list[tuple[int, int, int]]:
    return [(t, m.note, m.velocity) for t, m in _abs_messages(path, channel)
            if m.type == "note_on"]


def _block_chord() -> list[_Event]:
    # C major triad, three notes attacking together on one hand (channel 0).
    return [
        _Event(onset=Fraction(0), duration=Fraction(1, 2), pitch=60, channel=0, velocity=80),
        _Event(onset=Fraction(0), duration=Fraction(1, 2), pitch=64, channel=0, velocity=80),
        _Event(onset=Fraction(0), duration=Fraction(1, 2), pitch=67, channel=0, velocity=80),
    ]


def _two_note_vertical() -> list[_Event]:
    return [
        _Event(onset=Fraction(0), duration=Fraction(1, 4), pitch=60, channel=0, velocity=80),
        _Event(onset=Fraction(0), duration=Fraction(1, 2), pitch=48, channel=1, velocity=72),
        _Event(onset=Fraction(1, 4), duration=Fraction(1, 4), pitch=64, channel=0, velocity=76),
    ]


# Expected per-note roll for chord_roll_ms 12 at 96 bpm:
# round(12 * 480 * 96 / 60000) = round(9.216) = 9 ticks per note.
_ROLL_TICKS: int = 9
_LIFT: int = 6


def check_two_note_vertical_is_byte_identical(tmp_path: Path) -> None:
    events: list[_Event] = _two_note_vertical()
    none_path: Path = tmp_path / "none.mid"
    kbd_path: Path = tmp_path / "kbd.mid"
    _write_mid(events=events, metre=(4, 4), home_key="C", path=none_path, tempo_bpm=96, programs=_PROGRAMS)
    _write_mid(events=events, metre=(4, 4), home_key="C", path=kbd_path, tempo_bpm=96, programs=_PROGRAMS,
               target=load_target("pianoteq_harpsichord"))
    assert none_path.read_bytes() == kbd_path.read_bytes(), (
        "a 2-note contrapuntal vertical must NOT be rolled (keyboard byte-identity)"
    )


def check_block_chord_is_staggered_ascending(tmp_path: Path) -> None:
    path: Path = tmp_path / "chord.mid"
    _write_mid(events=_block_chord(), metre=(4, 4), home_key="C", path=path,
               tempo_bpm=96, programs=_PROGRAMS, target=load_target("pianoteq_harpsichord"))
    by_note: dict[int, int] = {note: tick for tick, note, _v in _note_ons(path, channel=0)}
    assert by_note[60] == 0, f"lowest note should be on the beat, got {by_note[60]}"
    assert by_note[64] == _ROLL_TICKS, f"middle note delayed by {_ROLL_TICKS}, got {by_note[64]}"
    assert by_note[67] == 2 * _ROLL_TICKS, f"top note delayed by {2 * _ROLL_TICKS}, got {by_note[67]}"


def check_top_of_chord_velocity_is_lifted(tmp_path: Path) -> None:
    path: Path = tmp_path / "chord.mid"
    _write_mid(events=_block_chord(), metre=(4, 4), home_key="C", path=path,
               tempo_bpm=96, programs=_PROGRAMS, target=load_target("pianoteq_harpsichord"))
    vel: dict[int, int] = {note: v for _t, note, v in _note_ons(path, channel=0)}
    assert vel[67] == 80 + _LIFT, f"top note lifted to {80 + _LIFT}, got {vel[67]}"
    assert vel[60] == 80 and vel[64] == 80, "inner/low notes keep their velocity"


def check_consort_target_does_not_roll(tmp_path: Path) -> None:
    # sine_baroque has no chord_roll, so a block chord is left untouched.
    path: Path = tmp_path / "consort.mid"
    _write_mid(events=_block_chord(), metre=(4, 4), home_key="C", path=path,
               tempo_bpm=96, programs=_PROGRAMS, target=load_target("sine_baroque"),
               curves=None)
    ticks: set[int] = {t for t, _n, _v in _note_ons(path, channel=0)}
    assert ticks == {0}, f"a target with no chord_roll must not stagger; got {ticks}"


def check_roll_direction_down_starts_from_top(tmp_path: Path) -> None:
    down = build_target(
        data={"dynamic": {"mode": "velocity"},
              "chord_roll": {"ms_per_note": 12, "direction": "down"}},
        name="kbd_down")
    path: Path = tmp_path / "down.mid"
    _write_mid(events=_block_chord(), metre=(4, 4), home_key="C", path=path,
               tempo_bpm=96, programs=_PROGRAMS, target=down)
    by_note: dict[int, int] = {note: tick for tick, note, _v in _note_ons(path, channel=0)}
    assert by_note[67] == 0, "direction down rolls from the top note"
    assert by_note[64] == _ROLL_TICKS
    assert by_note[60] == 2 * _ROLL_TICKS
