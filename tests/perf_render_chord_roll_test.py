"""Checks for chord roll + voicing (perf-render P4).

A block chord (>= 3 notes attacking at one tick) is spread by the target's
chord_roll_ms per note and the top note is lifted. A 2-note contrapuntal
vertical is NOT rolled, so a non-chordal keyboard render stays byte-identical
(the falsifiable keyboard guard). A target with no chord_roll (the consort) never
staggers. The roll is the dialect every voice shares (`exordium_dialect.roll_dialect`); voices
whose dialects disagree on it are refused. No shipped mix names a rolling target, so since
2026-09-29 the roll lives in these tests alone.

Since phase A (2026-09-29) the roll keeps each note's END -- a rolled member starts later and
releases with its chord -- and runs AFTER the consort played-length pass, whose records are keyed
by the humanised onsets the roll moves (before, a rolled member missed its record and a chord inside
one voice was phrased against its own 9-tick roll gap)."""
from fractions import Fraction
from pathlib import Path

import mido
import pytest

from exordium.exordium_writer import _Event, _write_mid
from humanisation.target import NoteArticulation, RenderTarget, VoiceCurves
from humanisation.target_loader import build_target, load_target
from mix.consort import load_consort
from mix.instrument_mix import InstrumentMix
from mix.resolve import static_mix_plan

# Every channel's General MIDI program (the harpsichord's): the writer takes no default (S9.3).
_PROGRAMS: dict[int, int] = {ch: 6 for ch in range(16)}


def _dialects(target: RenderTarget, voices: int, keyswitch: dict[str, int] | None = None) -> tuple[InstrumentMix, ...]:
    """*voices* voices on one patch speaking *target*."""
    return (InstrumentMix(name=f"probe_{target.name}", target=target, keyswitch=keyswitch or {}),) * voices


_PIANOTEQ: RenderTarget = load_target("pianoteq_harpsichord")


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
               dialects=_dialects(_PIANOTEQ, 2))
    assert none_path.read_bytes() == kbd_path.read_bytes(), (
        "a 2-note contrapuntal vertical must NOT be rolled (keyboard byte-identity)"
    )


def check_block_chord_is_staggered_ascending(tmp_path: Path) -> None:
    path: Path = tmp_path / "chord.mid"
    _write_mid(events=_block_chord(), metre=(4, 4), home_key="C", path=path,
               tempo_bpm=96, programs=_PROGRAMS, dialects=_dialects(_PIANOTEQ, 1))
    by_note: dict[int, int] = {note: tick for tick, note, _v in _note_ons(path, channel=0)}
    assert by_note[60] == 0, f"lowest note should be on the beat, got {by_note[60]}"
    assert by_note[64] == _ROLL_TICKS, f"middle note delayed by {_ROLL_TICKS}, got {by_note[64]}"
    assert by_note[67] == 2 * _ROLL_TICKS, f"top note delayed by {2 * _ROLL_TICKS}, got {by_note[67]}"


def check_top_of_chord_velocity_is_lifted(tmp_path: Path) -> None:
    path: Path = tmp_path / "chord.mid"
    _write_mid(events=_block_chord(), metre=(4, 4), home_key="C", path=path,
               tempo_bpm=96, programs=_PROGRAMS, dialects=_dialects(_PIANOTEQ, 1))
    vel: dict[int, int] = {note: v for _t, note, v in _note_ons(path, channel=0)}
    assert vel[67] == 80 + _LIFT, f"top note lifted to {80 + _LIFT}, got {vel[67]}"
    assert vel[60] == 80 and vel[64] == 80, "inner/low notes keep their velocity"


def check_consort_target_does_not_roll(tmp_path: Path) -> None:
    # sine_baroque has no chord_roll, so a block chord is left untouched.
    path: Path = tmp_path / "consort.mid"
    _write_mid(events=_block_chord(), metre=(4, 4), home_key="C", path=path,
               tempo_bpm=96, programs=_PROGRAMS,
               dialects=_dialects(load_target("sine_baroque"), 1,
                                  {"legato": 24, "tenuto": 24, "non_legato": 24, "staccato": 26}),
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
               tempo_bpm=96, programs=_PROGRAMS, dialects=_dialects(down, 1))
    by_note: dict[int, int] = {note: tick for tick, note, _v in _note_ons(path, channel=0)}
    assert by_note[67] == 0, "direction down rolls from the top note"
    assert by_note[64] == _ROLL_TICKS
    assert by_note[60] == 2 * _ROLL_TICKS


def check_a_mixed_dialect_consort_is_refused_a_roll(tmp_path: Path) -> None:
    """MUST-REJECT: a roll spreads one vertical across every voice, so voices whose dialects disagree
    on it (a rolling keyboard beside a VCSL patch) are refused -- never silently left unrolled."""
    mixed = (_dialects(_PIANOTEQ, 1)[0], _dialects(load_target("vcsl"), 1)[0])
    with pytest.raises(AssertionError, match="disagree on the chord roll"):
        _write_mid(events=_two_note_vertical(), metre=(4, 4), home_key="C", path=tmp_path / "mixed.mid",
                   tempo_bpm=96, programs=_PROGRAMS, dialects=mixed)


def _note_offs(path: Path, channel: int) -> dict[int, int]:
    return {m.note: t for t, m in _abs_messages(path, channel)
            if m.type == "note_off" or (m.type == "note_on" and m.velocity == 0)}


def check_a_rolled_chord_releases_together(tmp_path: Path) -> None:
    """MUST-REJECT the old end-shifting roll, whose note_offs were staggered by the roll (960, 969, 978):
    a rolled member starts later and plays that much shorter, so the chord releases on one tick."""
    path: Path = tmp_path / "together.mid"
    _write_mid(events=_block_chord(), metre=(4, 4), home_key="C", path=path,
               tempo_bpm=96, programs=_PROGRAMS, dialects=_dialects(_PIANOTEQ, 1))
    assert set(_note_offs(path, channel=0).values()) == {960}


def check_a_rolled_chord_in_a_consort_voice_is_phrased_before_the_roll(tmp_path: Path) -> None:
    """MUST-REJECT roll-then-length: a triad inside one voice, then a note, under a consort mix. Phrased
    AFTER the roll, the bass was phrased against the 9-tick gap to the rolled middle note (a blip), and the
    rolled members missed their records. Phrased first, every member of the chord takes the GROUP's phrased
    length -- the lead's fill against the next strictly later onset -- so the chord releases together, each
    member ending where it ended before the roll (G3d design S7.4 item 4, `exordium_played_length.
    _performed_note`; before G3d the lower members kept their whole event, ending at 960, while the one
    member the voice's next onset met was phrased: a chord released in two pieces)."""
    events = _block_chord() + [
        _Event(onset=Fraction(1, 2), duration=Fraction(1, 2), pitch=72, channel=0, velocity=80)]
    curves = {0: VoiceCurves(articulation={
        0: NoteArticulation(label="non_legato", shaping=Fraction(1), rest_follows=False),
        960: NoteArticulation(label="non_legato", shaping=Fraction(1), rest_follows=True)})}
    _, consort = load_consort("harpsichord", voice_count=2)
    fill: Fraction = consort.mixes[0].fill_for("non_legato")
    path: Path = tmp_path / "consort_roll.mid"
    _write_mid(events=events, metre=(4, 4), home_key="C", path=path, tempo_bpm=96, programs=_PROGRAMS,
               curves=curves, mix=static_mix_plan(consort, lead_voice=0, total=Fraction(4)),
               dialects=_dialects(_PIANOTEQ, 1))
    offs: dict[int, int] = _note_offs(path, channel=0)
    phrased: int = int(Fraction(1, 2) * fill * 1920)
    assert phrased > _ROLL_TICKS * 10, "the fill phrases against the next onset, never against the roll's gap"
    assert offs[60] == offs[64] == offs[67] == phrased, offs


def check_a_roll_longer_than_its_note_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT: a chord member shorter than its roll delay would, end-preserved, sound nothing."""
    short = [_Event(onset=Fraction(0), duration=Fraction(1, 256), pitch=p, channel=0, velocity=80)
             for p in (60, 64, 67)]
    with pytest.raises(AssertionError, match="rolled it would sound nothing"):
        _write_mid(events=short, metre=(4, 4), home_key="C", path=tmp_path / "short.mid",
                   tempo_bpm=96, programs=_PROGRAMS, dialects=_dialects(_PIANOTEQ, 1))
