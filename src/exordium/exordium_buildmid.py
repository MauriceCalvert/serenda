"""MIDI + .note writers for the exordium: assemble the ``mido.MidiFile`` from a raw
event list and serialise the ``.note`` CSV. Split out of ``exordium_writer`` (M008
size); the ``MidiWriter`` / ``NoteWriter`` ports and their singletons, plus
``_build_mid`` / ``_write_mid`` / ``_write_note``, are re-imported back so the driver,
the fakes, and the writer-port tests resolve them unchanged.

This port sits PAST the engraving byte-guard (the ``.mid`` is downstream of the
engraved ``.note``); the corpus keyboard path supplies no dialects/curves/mix, so the
performance-channel branches are skipped and the bytes are identical to today."""
import typing
from fractions import Fraction
from pathlib import Path

import mido

from common.note_event import NoteEvent as _Event, midi_name as _midi_name, note_decimal
from humanisation.target import VoiceCurves
from mix.duo_trades import SeatRouting
from mix.instrument_mix import InstrumentMix
from mix.resolve import MixPlan
from theory.metre import bar_length as _bar_length
from midi.subject_writer import _to_ticks, TICKS_PER_QUARTER
from exordium.exordium_dialect import VoiceDialect, voice_dialect
from exordium.exordium_seats import route_seats as _route_seats
from exordium.exordium_shape import shape_for_render
from exordium.exordium_ccrender import (
    _append_dynamic_cc,
    _append_keyswitch,
    _append_ride,
)


def _build_channel_track(
    ch: int,
    events: list[_Event],
    programs: dict[int, int],
    curves: dict[int, VoiceCurves] | None,
    mix: MixPlan | None,
    dialects: tuple[InstrumentMix, ...] | None,
    piece_end: Fraction,
) -> "mido.MidiTrack":
    """Assemble one voice's `mido.MidiTrack` from the shared event list: the
    program change, the note_on/note_off pairs, and -- only where the voice's
    dialect asks for them -- the keyswitch arming and dynamic CC streams, plus the
    mix-level (CC7) ride, sorted by (tick, kind) then delta-encoded. The kind order
    (program=-1, cc/ks/note_off=0, note_on=1) reproduces today's ordering exactly, so
    the keyboard corpus path (no dialects) is byte-identical."""
    assert ch in programs, (
        f"channel {ch} has no General MIDI program (programs names {sorted(programs)}); every voice's "
        f"program is its instrument's `gm_program` -- pass it, never a default (nvoice_parts.md S9.3)")
    raw: list[tuple[int, int, mido.Message]] = [
        (0, -1, mido.Message("program_change", channel=ch, program=programs[ch], time=0))]
    chan_events: list[_Event] = [e for e in events if e.channel == ch]
    voice_curves: VoiceCurves | None = (
        curves.get(ch) if curves is not None else None
    )
    # This voice's dialect is its PATCH's, read from its instrument mix (exordium_dialect): a
    # mixed consort speaks one per voice. A cc dialect whose loudness rides the dynamic CC pins
    # the note-on velocity to a fixed attack weight (spec 3.1, operator ear 2026-07-12).
    dialect: VoiceDialect = voice_dialect(ch=ch, dialects=dialects, curves=voice_curves)
    for ev in chan_events:
        abs_on: int = _to_ticks(ev.onset)
        abs_off: int = _to_ticks(ev.onset + ev.duration)
        raw.append((abs_on, 1, mido.Message(
            "note_on", channel=ch, note=ev.pitch,
            velocity=dialect.pin_velocity if dialect.pin_velocity is not None else ev.velocity,
            time=0,
        )))
        raw.append((abs_off, 0, mido.Message(
            "note_off", channel=ch, note=ev.pitch, velocity=0, time=0,
        )))
        if dialect.emit_ks:
            assert voice_curves is not None  # narrowed by emit_ks
            _append_keyswitch(
                raw=raw, ch=ch, onset_tick=abs_on,
                label=voice_curves.note_at(abs_on).label,
                keyswitch=dialect.keyswitch,
            )
    if dialect.emit_cc:
        assert voice_curves is not None and voice_curves.dynamic is not None
        assert dialect.target is not None  # narrowed by emit_cc
        _append_dynamic_cc(
            raw=raw, ch=ch, chan_events=chan_events,
            curve=voice_curves.dynamic, target=dialect.target,
        )
    _append_ride(raw=raw, ch=ch, mix=mix, target=dialect.target, piece_end=piece_end)
    raw.sort(key=lambda x: (x[0], x[1]))
    track = mido.MidiTrack()
    prev: int = 0
    for abs_tick, _, msg in raw:
        delta: int = abs_tick - prev
        track.append(msg.copy(time=delta))
        prev = abs_tick
    return track


def _build_mid(
    events: list[_Event],
    metre: tuple[int, int],
    home_key: str,
    tempo_bpm: int,
    programs: dict[int, int],
    curves: dict[int, VoiceCurves] | None = None,
    mix: MixPlan | None = None,
    dialects: tuple[InstrumentMix, ...] | None = None,
    routing: SeatRouting | None = None,
) -> "mido.MidiFile":
    """Build the MIDI file object from a raw event list -- the `.mid` render
    minus the disk write, split out (byte-neutral) so a test can capture the
    object in memory without disk I/O.

    `programs` maps EVERY channel (= voice) to its General MIDI program -- its
    instrument file's `gm_program` -- so each voice renders with its own timbre
    (TV-3). A channel absent from the map is refused: there is no default program
    (nvoice_parts.md S9.3).

    `dialects` + `curves` add the performance channel (perf-render spec 3). `dialects` is
    one instrument mix per voice, index-ordered -- the consort's `mixes` -- and each voice
    writes the MIDI dialect ITS patch speaks (`exordium_dialect`): a `cc`-mode target with a
    `dynamic` ControlCurve densifies the curve to that target's dynamic CC (and pins the
    attack velocity it names); a `keyswitch`-mode target with articulation records arms each
    note's switch key (its record's label, from the mix) a tick before onset. A mixed consort
    therefore speaks one dialect per voice. `mix` (a render-mix `MixPlan`) is the PHRASING: it
    sets each consort note's played LENGTH and velocity from its instrument's articulation, the
    player's shaping, the written rest and its lead/duck role (render_mix spec section 5.1) and
    carries the level ride; absent a `mix` or the records, the note lengths are left as
    performed. The two are independent -- a
    standalone .mid humanised through a consort passes dialects and no phrasing -- except
    that a `mix` needs `dialects`: a consort's voices play patches, and a patch always
    speaks one. **With no `mix` and no `dialects` the bytes are identical to today**: the
    keyboard corpus path supplies neither, so the emit and played-length branches are
    skipped and the note ordering is unchanged (kind_order program=-1, cc/ks/note_off=0,
    note_on=1; the cc/ks kind 0 only ever appears where a dialect asks for it). Chord roll
    (perf-render P4) only fires for dialects whose chord_roll_ms is positive
    (`exordium_dialect.roll_dialect`: every voice must agree) and only on block chords; no
    shipped mix names a rolling target, so it is exercised by tests alone.

    `routing` (a formation's trade pairs, `mix.duo_trades`) sends each line's notes to the (player, hand) seat it
    holds, AFTER the per-line phrasing (which reads each line's lead/duck role), and gives each seat the level
    ride of the line it carries; each seat is then held to the one-key rule a voice is. None (every formation
    without `trades`): the bytes are unchanged."""
    assert mix is None or dialects is not None, (
        "a consort render (a MixPlan) was handed no dialects: every consort voice plays a patch, "
        "and a patch speaks a dialect -- pass the consort's instrument mixes as `dialects`")
    events = shape_for_render(events=events, curves=curves, mix=mix, dialects=dialects,
                              tempo_bpm=tempo_bpm, metre=metre)
    if routing is not None:
        events, mix = _route_seats(events=events, routing=routing, curves=curves, mix=mix, dialects=dialects,
                                   programs=programs, metre=metre)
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
    # The piece end (whole notes) -- the span the mix-level ride densifies over.
    piece_end: Fraction = (
        max((e.onset + e.duration for e in events), default=Fraction(0)))
    for ch in channels:
        track = _build_channel_track(
            ch=ch, events=events, programs=programs,
            curves=curves, mix=mix, dialects=dialects, piece_end=piece_end,
        )
        mid.tracks.append(track)
    return mid


def _write_mid(
    events: list[_Event],
    metre: tuple[int, int],
    home_key: str,
    path: Path,
    tempo_bpm: int,
    programs: dict[int, int],
    curves: dict[int, VoiceCurves] | None = None,
    mix: MixPlan | None = None,
    dialects: tuple[InstrumentMix, ...] | None = None,
    routing: SeatRouting | None = None,
) -> None:
    """Write the `.mid` render to disk: build the MidiFile (`_build_mid`) then
    save it. The build/save split lets a test capture the MidiFile in memory
    (`BufferMidiWriter`) without disk I/O; the assembled object and the saved
    bytes are unchanged (byte-neutral)."""
    mid = _build_mid(
        events=events, metre=metre, home_key=home_key, tempo_bpm=tempo_bpm,
        programs=programs, curves=curves, mix=mix, dialects=dialects, routing=routing,
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    mid.save(str(path))


class MidiWriter(typing.Protocol):
    """The `.mid` render sink (Phase 2 shell port, kind 4 / A008). Injected as a
    parameter defaulting to `REAL_MID_WRITER`; the driver wires it at the edge,
    a test passes a `BufferMidiWriter`. This port sits PAST the engraving
    byte-guard -- the engraved `.note` is the separate `NoteWriter` sink and is
    not touched here -- so humanisation's sanctioned render-time non-determinism
    (the A005 exception) lives downstream of this boundary. The signature
    mirrors `_write_mid` exactly (the programs are required; the optional
    performance-channel args are plain keyword defaults, no `*` separator)."""

    def write_mid(
        self,
        events: list[_Event],
        metre: tuple[int, int],
        home_key: str,
        path: Path,
        tempo_bpm: int,
        programs: dict[int, int],
        curves: dict[int, VoiceCurves] | None = None,
        mix: MixPlan | None = None,
        dialects: tuple[InstrumentMix, ...] | None = None,
        routing: SeatRouting | None = None,
    ) -> None: ...


class _RealMidiWriter:
    """The production `MidiWriter`: delegates to `_write_mid` (build + save), so
    the produced `.mid` bytes are unchanged. A stateless singleton
    (`REAL_MID_WRITER`), mirroring `NULL_TRACER` / `NOTE_WRITER`."""

    def write_mid(
        self,
        events: list[_Event],
        metre: tuple[int, int],
        home_key: str,
        path: Path,
        tempo_bpm: int,
        programs: dict[int, int],
        curves: dict[int, VoiceCurves] | None = None,
        mix: MixPlan | None = None,
        dialects: tuple[InstrumentMix, ...] | None = None,
        routing: SeatRouting | None = None,
    ) -> None:
        _write_mid(
            events=events, metre=metre, home_key=home_key, path=path,
            tempo_bpm=tempo_bpm, programs=programs,
            curves=curves, mix=mix, dialects=dialects, routing=routing,
        )


# The shared real writer the driver defaults to (stateless: safe to share).
REAL_MID_WRITER: _RealMidiWriter = _RealMidiWriter()


def _assert_dyadic(*, ev: _Event, bar_num: int, beat_in_bar: float) -> None:
    """Refuse a non-dyadic onset or duration HERE, where the event is still in hand.

    `note_decimal` enforces the same rule and is right to, but its signature is
    `(value: Fraction) -> str`: it never sees an event, so it can only name the rule it
    broke -- "1/6 has non-power-of-two denominator 6" -- and not the note that broke it.
    Which voice, which bar, and even whether the offending value was an ONSET or a
    DURATION all have to be guessed from a traceback. Measured 2026-08-08: that message
    cost a session's diagnosis and told it nothing it could act on (L021 -- an assert
    names the fix, not the rule).

    So the check moves to the caller, which has the whole event, and `note_decimal` stays
    a pure value function. Two siblings pass a bare Fraction the same way
    (`common/testing/fakes.py`, `subject_generator/subject_writer_midi.py`); they are NOT
    touched here -- this is the failing path, and widening the change would bury it."""
    for field, value in (("onset", ev.onset), ("duration", ev.duration)):
        if (value.denominator & (value.denominator - 1)) == 0:
            continue
        assert False, (
            f".note {field} {value} is not on the dyadic grid (denominator "
            f"{value.denominator}): voice {ev.channel}, pitch {ev.pitch} "
            f"({_midi_name(ev.pitch)}), bar {bar_num} beat {beat_in_bar:.2f}, "
            f"onset {ev.onset}, duration {ev.duration}. The engraving grid is n/2**k, so "
            f"this value has no finite decimal and cannot be written. Fix whatever produced "
            f"it -- a duration divided by 3 is the usual cause -- never round it here."
        )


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
        _assert_dyadic(ev=ev, bar_num=bar_num, beat_in_bar=beat_in_bar)
        lines.append(
            f"{note_decimal(ev.onset)},{ev.pitch},{note_decimal(ev.duration)},"
            f"{ev.channel},{bar_num},{beat_in_bar:.2f},{_midi_name(ev.pitch)}"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="ascii")


class NoteWriter(typing.Protocol):
    """The .note engraving sink (Phase 2 shell port, kind 4 / A008). Injected as
    a parameter defaulting to `NOTE_WRITER` (the real writer); `driver.compose`
    wires it at the edge, a test passes a `BufferNoteWriter`. Drawn ON the
    pure-core / shell line: serialising events to a `.note` file is a
    process-edge effect. The byte-identity guard becomes a CONTRACT test on the
    real impl -- same events + metre -> the same `.note` bytes."""

    def write_note(
        self, events: list[_Event], metre: tuple[int, int], path: Path,
    ) -> None: ...


class RealNoteWriter:
    """The production `NoteWriter`: delegates to the module-level `_write_note`,
    so the emitted bytes are byte-identical to today. A stateless singleton
    (`NOTE_WRITER`), mirroring the `NULL_TRACER` pattern in tracer.py."""

    def write_note(
        self, events: list[_Event], metre: tuple[int, int], path: Path,
    ) -> None:
        _write_note(events=events, metre=metre, path=path)


# The shared real writer the driver defaults to (stateless: safe to share).
NOTE_WRITER: RealNoteWriter = RealNoteWriter()
