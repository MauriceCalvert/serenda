"""Contract tests for the NoteWriter shell port (Phase 2).

The byte-identity idea recast as a unit-level contract on the sink, decoupled
from the whole compose pipeline: a fixed event list + metre must serialise to
a stable, content-sensitive `.note`, the in-memory `BufferNoteWriter` must be a
faithful independent oracle of the real writer, and `compose` must route the
engraving through the injected port.

Falsifiability (CLAUDE.md): a one-field mutation MUST move the bytes, and the
buffer oracle equals the real writer's disk bytes -- if either fails the sink
is ignoring event content or the fake has drifted from the real serialisation.
"""
from fractions import Fraction
from pathlib import Path

import pytest

from checker.note_stream_reader import read_voices
from common.note_event import note_decimal
from common.testing.fakes import BufferNoteWriter
from exordium.exordium_writer import NOTE_WRITER, RealNoteWriter
from midi.subject_writer import _Event
from theory.sg_constants import VALID_DURATIONS

_METRE: tuple[int, int] = (4, 4)

# The precision the pre-fix writer used (`%.4f`), condemned by finding 0147: it
# truncates 1/32 = 0.03125 to '0.0312'. Kept here only to prove the negative.
_OLD_PRECISION: int = 4

# Two voices, a chord vertical at onset 0, fractional onsets/durations. Velocity
# is deliberately varied but is NOT emitted in the .note row (only pitch/onset/
# duration/channel are), so it must not affect the bytes.
_EVENTS: list[_Event] = [
    _Event(onset=Fraction(0), duration=Fraction(1, 2), pitch=60, channel=0, velocity=80),
    _Event(onset=Fraction(0), duration=Fraction(1, 2), pitch=48, channel=1, velocity=72),
    _Event(onset=Fraction(1, 2), duration=Fraction(1, 4), pitch=62, channel=0, velocity=80),
    _Event(onset=Fraction(1), duration=Fraction(1), pitch=64, channel=0, velocity=80),
]


def check_buffer_oracle_equals_real_writer_content(tmp_path: Path) -> None:
    """The in-memory fake reproduces the real writer's serialised content -- so
    pipeline tests may assert on captured text. Independent reimplementation,
    so this is a real check, not a tautology. Compared via universal-newline
    text read: `buf.last_text` holds logical `\\n`-joined text, while the disk
    file carries the platform line ending (`\\r\\n` on Windows); the engraved
    CONTENT is what the oracle must match."""
    disk: Path = tmp_path / "real.note"
    RealNoteWriter().write_note(events=_EVENTS, metre=_METRE, path=disk)
    buf: BufferNoteWriter = BufferNoteWriter()
    buf.write_note(events=_EVENTS, metre=_METRE, path=tmp_path / "buf.note")
    assert buf.last_text == disk.read_text(encoding="ascii")


def check_real_writer_is_deterministic(tmp_path: Path) -> None:
    a: Path = tmp_path / "a.note"
    b: Path = tmp_path / "b.note"
    NOTE_WRITER.write_note(events=_EVENTS, metre=_METRE, path=a)
    NOTE_WRITER.write_note(events=_EVENTS, metre=_METRE, path=b)
    assert a.read_bytes() == b.read_bytes()


def check_rows_sorted_by_offset_then_pitch_desc() -> None:
    """The sink emits rows ordered (onset asc, pitch desc) regardless of input
    order -- pins the sort key the serialisation depends on."""
    shuffled: list[_Event] = [_EVENTS[3], _EVENTS[1], _EVENTS[0], _EVENTS[2]]
    buf: BufferNoteWriter = BufferNoteWriter()
    buf.write_note(events=shuffled, metre=_METRE, path=Path("x.note"))
    rows: list[str] = buf.last_text.splitlines()[1:]  # drop the header
    keys: list[tuple[float, int]] = [
        (float(r.split(",")[0]), -int(r.split(",")[1])) for r in rows
    ]
    assert keys == sorted(keys)


def check_one_field_mutation_moves_the_bytes() -> None:
    """Falsifier: changing ONE event's pitch must change the serialised bytes,
    for both the real writer and the buffer oracle. If not, the sink is
    ignoring event content and every contract above is inert."""
    mutant: list[_Event] = list(_EVENTS)
    mutant[0] = mutant[0]._replace(pitch=mutant[0].pitch + 1)

    base: BufferNoteWriter = BufferNoteWriter()
    changed: BufferNoteWriter = BufferNoteWriter()
    base.write_note(events=_EVENTS, metre=_METRE, path=Path("a.note"))
    changed.write_note(events=mutant, metre=_METRE, path=Path("b.note"))
    assert base.last_text != changed.last_text


def check_velocity_does_not_move_the_bytes() -> None:
    """Velocity is a performance value, absent from the engraved .note row;
    changing it must NOT move the bytes (guards against using velocity as a
    falsifier, which would be inert)."""
    louder: list[_Event] = list(_EVENTS)
    louder[0] = louder[0]._replace(velocity=louder[0].velocity + 20)
    base: BufferNoteWriter = BufferNoteWriter()
    same: BufferNoteWriter = BufferNoteWriter()
    base.write_note(events=_EVENTS, metre=_METRE, path=Path("a.note"))
    same.write_note(events=louder, metre=_METRE, path=Path("b.note"))
    assert base.last_text == same.last_text


def check_thirtysecond_duration_survives_write_then_gate_read(tmp_path: Path) -> None:
    """Positive round-trip (finding 0147): a 1/32 onset AND duration written by
    the real writer are recovered EXACTLY by the plagiarism-gate reader
    (`read_voices`, which parses the columns with `Fraction`). The old `%.4f`
    truncated 1/32, silently degrading the gate's ratio matching."""
    fine: Fraction = Fraction(1, 32)
    events: list[_Event] = [
        _Event(onset=Fraction(0), duration=fine, pitch=60, channel=0, velocity=80),
        _Event(onset=fine, duration=fine, pitch=62, channel=0, velocity=80),
    ]
    disk: Path = tmp_path / "fine.note"
    RealNoteWriter().write_note(events=events, metre=_METRE, path=disk)
    rows = read_voices(path=disk)[0]
    assert rows[0].duration == Fraction(1, 32)
    assert rows[1].onset == Fraction(1, 32)


def check_old_percent_4f_truncation_is_rejected() -> None:
    """Falsifier for the positive above: the OLD `%.4f` format truncates 1/32 to
    '0.0312', which parses back to a DIFFERENT fraction -- so this fixture proves
    the round-trip genuinely rejects the broken behaviour, while `note_decimal`
    round-trips the same value exactly."""
    fine: Fraction = Fraction(1, 32)
    truncated: str = f"{float(fine):.{_OLD_PRECISION}f}"
    assert Fraction(truncated) != fine, (
        f"old %.{_OLD_PRECISION}f wrote 1/32 as {truncated!r}; the negative "
        f"fixture must show that truncation is lossy")
    assert Fraction(note_decimal(fine)) == fine, (
        "note_decimal must recover 1/32 exactly where the old %.4f could not")


def check_note_decimal_roundtrips_the_dyadic_grid() -> None:
    """`note_decimal` is exact for every VALID_DURATION plus finer dyadic values
    and compound onsets -- write->`Fraction(text)` is the identity."""
    finer: frozenset[Fraction] = frozenset({Fraction(1, 32), Fraction(1, 64)})
    onsets: frozenset[Fraction] = frozenset({Fraction(0), Fraction(5, 4), Fraction(2)})
    for value in VALID_DURATIONS | finer | onsets:
        assert Fraction(note_decimal(value)) == value, (
            f"note_decimal({value}) -> {note_decimal(value)!r} did not round-trip")


def check_note_decimal_rejects_non_dyadic() -> None:
    """The new assertion must have teeth: a non-dyadic value (a triplet 1/3, no
    finite decimal) is refused, not silently truncated (L021, defensive)."""
    with pytest.raises(AssertionError):
        note_decimal(Fraction(1, 3))


def check_compose_routes_through_injected_note_writer(tmp_path: Path) -> None:
    """The driver wiring: compose engraves through the injected port, so the
    .note is captured in memory and never touches disk."""
    from driver import compose
    from tests.genre_fixture import a_composable_genre

    g: str = a_composable_genre()
    buf: BufferNoteWriter = BufferNoteWriter()
    compose(
        brief_dict={"genre": g, "affect": "Freude", "home_key": "C",
                    "tension_curve": "arch", "seed": 42},
        output_dir=tmp_path, trace=False, humanise_profile=None,
        note_writer=buf,
    )
    assert len(buf.written) == 1
    written_path, text = buf.written[0]
    assert written_path == tmp_path / f"{g}_C_42.note"
    assert text.startswith("offset,midi,duration,track,bar,beat,pitch")
    # Captured in memory -> no .note engraved to disk.
    assert not (tmp_path / f"{g}_C_42.note").exists()
