"""MIDI + .note writers for the exordium: assemble the ``mido.MidiFile`` from a raw
event list and serialise the ``.note`` CSV. Split out of ``exordium_writer`` (M008
size); the ``MidiWriter`` / ``NoteWriter`` ports and their singletons, plus
``_build_mid`` / ``_write_mid`` / ``_write_note``, are re-imported back so the driver,
the fakes, and the writer-port tests resolve them unchanged.

This port sits PAST the engraving byte-guard (the ``.mid`` is downstream of the
engraved ``.note``); the corpus keyboard path supplies no target/curves/mix, so the
performance-channel branches are skipped and the bytes are identical to today."""
import typing
from fractions import Fraction
from pathlib import Path

import mido

from common.constants import MIDI_PROGRAM_HARPSICHORD
from common.note_event import NoteEvent as _Event, midi_name as _midi_name, note_decimal
from humanisation.target import RenderTarget, VoiceCurves
from mix.resolve import MixPlan
from theory.metre import bar_length as _bar_length
from subject_generator.subject_writer import _to_ticks, TICKS_PER_QUARTER
from exordium.exordium_perf import _apply_chord_roll, _apply_played_length
from exordium.exordium_ccrender import (
    _append_dynamic_cc,
    _append_keyswitch,
    _append_level_cc,
)


def _build_channel_track(
    ch: int,
    events: list[_Event],
    programs: dict[int, int] | None,
    target: RenderTarget | None,
    curves: dict[int, VoiceCurves] | None,
    mix: MixPlan | None,
    piece_end: Fraction,
) -> "mido.MidiTrack":
    """Assemble one voice's `mido.MidiTrack` from the shared event list: the
    program change, the note_on/note_off pairs, and -- only when a target asks
    for them -- the keyswitch arming, dynamic CC, and mix-level (CC7) streams,
    sorted by (tick, kind) then delta-encoded. The kind order (program=-1,
    cc/ks/note_off=0, note_on=1) reproduces today's ordering exactly, so the
    keyboard corpus path (no target) is byte-identical."""
    raw: list[tuple[int, int, mido.Message]] = []
    raw.append((0, -1, mido.Message(
        "program_change", channel=ch,
        program=(
            programs.get(ch, MIDI_PROGRAM_HARPSICHORD)
            if programs is not None else MIDI_PROGRAM_HARPSICHORD
        ),
        time=0,
    )))
    chan_events: list[_Event] = [e for e in events if e.channel == ch]
    voice_curves: VoiceCurves | None = (
        curves.get(ch) if curves is not None else None
    )
    # The effective keyswitch map for THIS voice: its instrument's own map when an
    # consort mix is present (each VPO instrument's `-KS` patch places its switch
    # keys at a different octave, so a mixed consort needs per-voice maps, and a
    # non-KS voice's empty map simply arms nothing), else the target's map (the
    # single-instrument / no-mix audition path).
    voice_instrument = mix.instrument_for(ch) if mix is not None else None
    ks_map: dict[str, int] = (
        voice_instrument.keyswitch if voice_instrument is not None
        else (target.keyswitch if target is not None else {})
    )
    emit_cc: bool = (
        target is not None
        and target.dynamic_mode == "cc"
        and voice_curves is not None
        and voice_curves.dynamic is not None
    )
    emit_ks: bool = (
        target is not None
        and target.artic_mode == "keyswitch"
        and bool(ks_map)
        and voice_curves is not None
        and bool(voice_curves.articulation)
    )
    # A cc-mode target whose loudness rides the dynamic CC pins the note-on
    # velocity to a fixed attack weight: the CC owns loudness, so a varying
    # velocity would double-count it through the engine's amp_veltrack (spec 3.1,
    # operator ear 2026-07-12). `None` (or a velocity-mode target) keeps the
    # composed per-note velocity.
    pin_velocity: int | None = (
        target.attack_velocity
        if target is not None and target.dynamic_mode == "cc"
        else None
    )
    for ev in chan_events:
        abs_on: int = _to_ticks(ev.onset)
        abs_off: int = _to_ticks(ev.onset + ev.duration)
        raw.append((abs_on, 1, mido.Message(
            "note_on", channel=ch, note=ev.pitch,
            velocity=pin_velocity if pin_velocity is not None else ev.velocity,
            time=0,
        )))
        raw.append((abs_off, 0, mido.Message(
            "note_off", channel=ch, note=ev.pitch, velocity=0, time=0,
        )))
        if emit_ks:
            assert voice_curves is not None  # narrowed by emit_ks
            _append_keyswitch(
                raw=raw, ch=ch, onset_tick=abs_on,
                label=voice_curves.articulation.get(abs_on),
                keyswitch=ks_map,
            )
    if emit_cc:
        assert voice_curves is not None and voice_curves.dynamic is not None
        _append_dynamic_cc(
            raw=raw, ch=ch, chan_events=chan_events,
            curve=voice_curves.dynamic, target=target,
        )
    # The mix-level ride (the duck) as CC7, when the resolver built one for
    # this voice (M3). Empty at M1/M2 -- no ride -> no CC7 -> byte-identical.
    if target is not None and mix is not None and ch in mix.level_rides:
        _append_level_cc(
            raw=raw, ch=ch, ride=mix.level_rides[ch],
            total=piece_end, resolution=target.cc_resolution_per_whole,
        )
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
    programs: dict[int, int] | None = None,
    target: RenderTarget | None = None,
    curves: dict[int, VoiceCurves] | None = None,
    mix: MixPlan | None = None,
) -> "mido.MidiFile":
    """Build the MIDI file object from a raw event list -- the `.mid` render
    minus the disk write, split out (byte-neutral) so a test can capture the
    object in memory without disk I/O.

    `programs` maps a channel (= voice) to its General MIDI program, so a
    consort renders with each voice's own timbre (TV-3). A channel absent from
    the map -- and the whole map when None (the keyboard genres and the exordium
    demos) -- keeps the harpsichord, so those renders are unchanged.

    `target` + `curves` add the target-agnostic performance channel
    (perf-render spec 3). When a `cc`-mode target is supplied with a per-voice
    `dynamic` ControlCurve, the curve is densified to the target's dynamic CC;
    when a `keyswitch`-mode target is supplied with per-voice articulation
    labels, each labelled note arms its keyswitch a tick before onset. `mix` (a
    render-mix `MixPlan`) sets each CONSORT note's played LENGTH and velocity
    from its voice's instrument articulation and its lead/duck role (render_mix
    spec section 5.1) -- for any target, the Sforzando velocity/duration audition
    path included, since played-length is a note-length change, not a keyswitch
    (operator 2026-07-09); absent a `mix` or the labels, the note lengths are left
    as composed. **With no consort `mix` and no target the bytes are identical to
    today**: the keyboard corpus path supplies neither, so the emit and
    played-length branches are skipped and the note ordering is unchanged (kind_order
    program=-1, cc/ks/note_off=0, note_on=1; the cc/ks kind 0 only ever appears
    when a target asks for it). Chord roll (perf-render P4) likewise only fires
    for a target whose chord_roll_ms is positive and only on block chords, so the
    corpus and every contrapuntal genre keep their onsets."""
    events = _apply_chord_roll(events=events, target=target, tempo_bpm=tempo_bpm)
    events = _apply_played_length(events=events, curves=curves, mix=mix)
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
            ch=ch, events=events, programs=programs, target=target,
            curves=curves, mix=mix, piece_end=piece_end,
        )
        mid.tracks.append(track)
    return mid


def _write_mid(
    events: list[_Event],
    metre: tuple[int, int],
    home_key: str,
    path: Path,
    tempo_bpm: int,
    programs: dict[int, int] | None = None,
    target: RenderTarget | None = None,
    curves: dict[int, VoiceCurves] | None = None,
    mix: MixPlan | None = None,
) -> None:
    """Write the `.mid` render to disk: build the MidiFile (`_build_mid`) then
    save it. The build/save split lets a test capture the MidiFile in memory
    (`BufferMidiWriter`) without disk I/O; the assembled object and the saved
    bytes are unchanged (byte-neutral)."""
    mid = _build_mid(
        events=events, metre=metre, home_key=home_key, tempo_bpm=tempo_bpm,
        programs=programs, target=target, curves=curves, mix=mix,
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
    mirrors `_write_mid` exactly (the optional performance-channel args are
    plain keyword defaults, no `*` separator)."""

    def write_mid(
        self,
        events: list[_Event],
        metre: tuple[int, int],
        home_key: str,
        path: Path,
        tempo_bpm: int,
        programs: dict[int, int] | None = None,
        target: RenderTarget | None = None,
        curves: dict[int, VoiceCurves] | None = None,
        mix: MixPlan | None = None,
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
        programs: dict[int, int] | None = None,
        target: RenderTarget | None = None,
        curves: dict[int, VoiceCurves] | None = None,
        mix: MixPlan | None = None,
    ) -> None:
        _write_mid(
            events=events, metre=metre, home_key=home_key, path=path,
            tempo_bpm=tempo_bpm, programs=programs, target=target,
            curves=curves, mix=mix,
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
