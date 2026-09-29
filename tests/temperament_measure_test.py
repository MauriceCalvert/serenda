"""Tests for the temperament falsifier (publisher.temperament_measure, findings #0366, #0409).

A measurement is only evidence if it can lose. Each check synthesises a recording whose tuning
is KNOWN by construction and asserts the measurement reads it back -- including the must-reject
case, where a signal built in equal temperament must NOT be read as the declared temperament,
and a reference pitch other than 415 must be found rather than assumed.

#0409 adds the two ways the falsifier certified what it had not shown: reading the MIX, where a
tempered voice carries an untempered one through the gate, and deciding on a bare comparison,
where a reading with no power to tell the hypotheses apart still returns a verdict. The must-
reject fixtures for both are here -- a two-voice recording whose MIX reads in temperament while
its second voice carries no bend at all, and a recording detuned by more than the hypotheses are
apart, which must read UNDECIDED rather than pick a side.
"""
from pathlib import Path

import mido
import numpy as np
import pytest

from publisher.temperament import Temperament, load_temperament
from publisher.temperament_measure import (
    TemperamentReading, measure_render, measure_voices, sounding_notes, voice_notes,
)

_RATE: int = 44100
_NOTE_S: float = 0.45
_WERCK3: Path = Path(__file__).resolve().parent.parent / "data" / "tuning" / "werck3.scl"
# The seven pitch classes of C major across two octaves; the melody plays the run eight times.
_PITCHES: tuple[int, ...] = (60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81, 83)


def _werckmeister() -> Temperament:
    return load_temperament(scale=_WERCK3, tonic="C")


def _separation(offsets: tuple[float, ...]) -> float:
    """How far this melody's pitch classes sit from equal temperament once the best common
    shift is removed: the residual a reading of the WRONG hypothesis must show. Derived from
    the temperament, not guessed -- for Werckmeister on the C-major set it is 3.97 cents."""
    values = np.array([offsets[pc] for pc in sorted({p % 12 for p in _PITCHES})])
    return float(np.sqrt(np.mean((values - values.mean()) ** 2)))


# Two octaves below the melody -- the bass register in which a real harpsichord's hand-tuned
# samples defeated the reading on a rendered stem (#0409). The notes are pure sines, so a bass
# note's search band carries only its own fundamental and the two voices never contaminate each
# other: the question under test is attribution, not separation.
_BASS_PITCHES: tuple[int, ...] = tuple(p - 24 for p in _PITCHES)
_TICKS: int = 480                              # one beat = one slot of the test melody
_TEMPO_US: int = int(_NOTE_S * 1_000_000)


def _add_notes(signal: np.ndarray, notes: list[tuple[float, int]],
               offsets: tuple[float, ...], a4_hz: float) -> None:
    """Sum a decaying-sine performance of *notes* into *signal*, each note moved by its pitch
    class's offset."""
    t = np.arange(int(_NOTE_S * _RATE)) / _RATE
    for onset, note in notes:
        hz = a4_hz * 2.0 ** ((note - 69) / 12.0 + offsets[note % 12] / 1200.0)
        start = int(onset * _RATE)
        signal[start:start + len(t)] += np.exp(-3.0 * t) * np.sin(2 * np.pi * hz * t)


def _recording(*, offsets: tuple[float, ...], a4_hz: float,
               pitches: tuple[int, ...] = _PITCHES) -> tuple[np.ndarray, list]:
    """A decaying-sine performance of the test melody at *a4_hz*, each note moved by its
    pitch class's offset. Returns the signal and its (onset seconds, note) list."""
    notes = [(i * _NOTE_S, pitches[i % len(pitches)]) for i in range(8 * len(pitches))]
    signal = np.zeros(int((len(notes) + 1) * _NOTE_S * _RATE))
    _add_notes(signal, notes, offsets, a4_hz)
    return signal, notes


def _sample_tuning(rms_cents: float) -> tuple[float, ...]:
    """A fixed per-pitch-class tuning bias of *rms_cents* RMS, alternating in sign so neither
    hypothesis can absorb it as a common shift. This is what a real instrument's samples carry:
    a harpsichord's bass is tuned by hand and that tuning is baked into the recording, which is
    why no measurement of those notes can separate the hypotheses (#0409)."""
    return tuple(rms_cents * (1.0 if pc % 2 == 0 else -1.0) for pc in range(12))


def _voice_track(notes: list[tuple[float, int]]) -> mido.MidiTrack:
    """One voice's track: each note sounds for one slot, placed at its own onset."""
    track = mido.MidiTrack()
    tick = 0
    for onset, note in notes:
        on = int(round(onset / _NOTE_S)) * _TICKS
        track.append(mido.Message("note_on", note=note, velocity=80, time=on - tick))
        track.append(mido.Message("note_off", note=note, velocity=0, time=_TICKS))
        tick = on + _TICKS
    return track


def _two_voice(*, lead_offsets: tuple[float, ...], bass_offsets: tuple[float, ...],
               a4_hz: float = 415.0) -> tuple[np.ndarray, mido.MidiFile]:
    """A two-voice recording and the multitrack MIDI that played it: the melody on every slot at
    *lead_offsets*, and the same run two octaves down on every second slot at *bass_offsets*.

    The lead carries twice the bass's notes, so a MIX reading -- a per-pitch-class median over
    both voices at once -- lands on the lead's tuning and passes whatever the bass is doing.
    That is the #0409 defect in one fixture."""
    slots: int = 12 * len(_PITCHES)
    lead = [(i * _NOTE_S, _PITCHES[i % len(_PITCHES)]) for i in range(slots)]
    bass = [(i * _NOTE_S, _BASS_PITCHES[(i // 2) % len(_BASS_PITCHES)])
            for i in range(0, slots, 2)]
    signal = np.zeros(int((slots + 1) * _NOTE_S * _RATE))
    _add_notes(signal, lead, lead_offsets, a4_hz)
    _add_notes(signal, bass, bass_offsets, a4_hz)
    mid = mido.MidiFile(type=1, ticks_per_beat=_TICKS)
    mid.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=_TEMPO_US)]))
    mid.tracks.append(_voice_track(lead))
    mid.tracks.append(_voice_track(bass))
    return signal, mid


def check_a_werckmeister_recording_reads_werckmeister() -> None:
    offsets = _werckmeister().offsets_cents
    signal, notes = _recording(offsets=offsets, a4_hz=415.0)
    reading = measure_render(signal=signal, rate=_RATE, notes=notes, temperament=_werckmeister())
    assert _separation(offsets) > 1.0   # the two hypotheses are distinguishable on this melody
    assert reading.is_decisive          # HOLD (#0409): the margin does not refuse a clean read
    assert reading.verdict == "IN TEMPERAMENT"
    assert reading.is_tempered
    assert reading.rms_vs_temperament < 0.1
    assert reading.rms_vs_equal == pytest.approx(_separation(offsets), abs=0.1)
    assert reading.a4_hz == pytest.approx(415.0, abs=0.5)


def check_an_equal_tempered_recording_is_not_read_as_tempered() -> None:
    """FALSIFIABLE: the case that went unnoticed for six weeks must read EQUAL."""
    signal, notes = _recording(offsets=(0.0,) * 12, a4_hz=415.0)
    reading = measure_render(signal=signal, rate=_RATE, notes=notes, temperament=_werckmeister())
    assert reading.is_decisive          # a real EQUAL verdict, not a reading with no power
    assert not reading.is_tempered
    assert reading.rms_vs_equal < 0.1
    assert reading.rms_vs_temperament == pytest.approx(
        _separation(_werckmeister().offsets_cents), abs=0.1)


def check_the_reference_pitch_is_found_not_assumed() -> None:
    signal, notes = _recording(offsets=_werckmeister().offsets_cents, a4_hz=440.0)
    reading = measure_render(signal=signal, rate=_RATE, notes=notes, temperament=_werckmeister())
    assert reading.is_tempered
    assert reading.a4_hz == pytest.approx(440.0, abs=0.5)


def check_silence_is_refused() -> None:
    """FALSIFIABLE: a silent render has no pitch to read and must not produce a verdict."""
    _signal, notes = _recording(offsets=(0.0,) * 12, a4_hz=415.0)
    silence = np.zeros(int((len(notes) + 1) * _NOTE_S * _RATE))
    with pytest.raises(AssertionError, match="silent"):
        measure_render(signal=silence, rate=_RATE, notes=notes, temperament=_werckmeister())


def check_sounding_notes_follow_the_tempo_map() -> None:
    """FALSIFIABLE: at 60 bpm a beat is one second, so a note 480 ticks in starts at 1.0 s --
    read at mido's default 120 bpm it would start at 0.5 s. A velocity-0 note_on is a release,
    not a note."""
    mid = mido.MidiFile(type=1, ticks_per_beat=480)
    mid.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=1_000_000)]))
    mid.tracks.append(mido.MidiTrack([
        mido.Message("note_on", note=60, velocity=80, time=0),
        mido.Message("note_on", note=60, velocity=0, time=480),
        mido.Message("note_on", note=67, velocity=80, time=0),
        mido.Message("note_off", note=67, velocity=0, time=480),
    ]))
    assert sounding_notes(mid) == [(0.0, 60), (1.0, 67)]


def check_a_switch_arm_is_not_a_sounding_note() -> None:
    """MUST-REJECT: a keyswitch arm -- velocity 1, a tick before the note it conditions, as the
    writer arms it -- selects a sample and never sounds, so a recording is not measured against it.
    `velocity > 0` read every arm as a note. The HOLD half: velocity 2, the softest note the writer
    may play, IS one."""
    mid = mido.MidiFile(type=1, ticks_per_beat=480)
    mid.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=1_000_000)]))
    mid.tracks.append(mido.MidiTrack([
        mido.Message("note_on", note=24, velocity=1, time=0),
        mido.Message("note_off", note=24, velocity=0, time=1),
        mido.Message("note_on", note=60, velocity=80, time=0),
        mido.Message("note_off", note=60, velocity=0, time=479),
        mido.Message("note_on", note=25, velocity=1, time=0),
        mido.Message("note_off", note=25, velocity=0, time=1),
        mido.Message("note_on", note=67, velocity=2, time=0),
        mido.Message("note_off", note=67, velocity=0, time=480),
    ]))
    for notes in (sounding_notes(mid), voice_notes(mid)[0]):
        assert [note for _, note in notes] == [60, 67]
        assert [seconds for seconds, _ in notes] == pytest.approx([1 / 480, 481 / 480])


def _writer_track(events: list[tuple[int, int, mido.Message]]) -> mido.MidiTrack:
    """A track from absolute (tick, kind, message) triples, ordered as the writer orders them:
    by tick, then kind (a release or an arm 0 before a note_on 1), else as appended."""
    track = mido.MidiTrack()
    before: int = 0
    for tick, _kind, msg in sorted(events, key=lambda e: (e[0], e[1])):
        track.append(msg.copy(time=tick - before))
        before = tick
    return track


def check_arms_on_another_voices_pitch_are_not_read_as_this_voice() -> None:
    """MUST-REJECT: in a mixed consort one voice's switch keys can sit on another voice's sounding
    pitch -- a violin's or a flute's arms at C2/E2 over a cello, a bassoon's at C6/E6 under a
    flute. Read as notes, every arm would measure the OTHER voice's fundamental into this voice's
    reading. Here the lead is armed on each of the bass's onsets at that bass note's own pitch; its
    notes must be exactly the notes of the same lead unarmed."""
    lead: list[tuple[int, int, mido.Message]] = []
    arms: list[tuple[int, int, mido.Message]] = []
    bass: list[tuple[int, int, mido.Message]] = []
    for slot in range(2 * len(_PITCHES)):
        on: int = slot * _TICKS
        pitch: int = _PITCHES[slot % len(_PITCHES)]
        lead += [(on, 1, mido.Message("note_on", note=pitch, velocity=80)),
                 (on + _TICKS, 0, mido.Message("note_off", note=pitch, velocity=0))]
        if slot % 2:
            continue
        low: int = _BASS_PITCHES[(slot // 2) % len(_BASS_PITCHES)]
        bass += [(on, 1, mido.Message("note_on", note=low, velocity=80)),
                 (on + _TICKS, 0, mido.Message("note_off", note=low, velocity=0))]
        arms += [(max(0, on - 1), 0, mido.Message("note_on", note=low, velocity=1)),
                 (on, 0, mido.Message("note_off", note=low, velocity=0))]

    def _file(lead_events: list[tuple[int, int, mido.Message]]) -> mido.MidiFile:
        mid = mido.MidiFile(type=1, ticks_per_beat=_TICKS)
        mid.tracks += [mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=_TEMPO_US)]),
                       _writer_track(lead_events), _writer_track(bass)]
        return mid

    armed: list[list[tuple[float, int]]] = voice_notes(_file(lead + arms))
    plain: list[tuple[float, int]] = voice_notes(_file(lead))[0]
    assert len(armed) == 2
    assert [note for _, note in armed[0]] == [note for _, note in plain]
    assert [seconds for seconds, _ in armed[0]] == pytest.approx([s for s, _ in plain])
    assert not set(_BASS_PITCHES) & {note for _, note in armed[0]}


def check_a_truncated_recording_is_refused() -> None:
    _signal, notes = _recording(offsets=(0.0,) * 12, a4_hz=415.0)
    with pytest.raises(AssertionError, match="truncated"):
        measure_render(signal=np.zeros(1000), rate=_RATE, notes=notes, temperament=_werckmeister())


# --------------------------------------------------------------------------------------------
# #0409: the reading must be per VOICE, and must be able to say "I cannot tell".
# --------------------------------------------------------------------------------------------


def check_the_bass_register_is_read_as_well_as_the_treble() -> None:
    """The control that rules the MEASUREMENT out before the render is blamed: two octaves down,
    a recording built at Werckmeister still reads Werckmeister. So a rendered bass voice that
    reads badly is its samples' own tuning, not the arithmetic (#0409)."""
    offsets = _werckmeister().offsets_cents
    signal, notes = _recording(offsets=offsets, a4_hz=415.0, pitches=_BASS_PITCHES)
    reading = measure_render(signal=signal, rate=_RATE, notes=notes, temperament=_werckmeister())
    assert reading.is_decisive
    assert reading.is_tempered
    assert reading.rms_vs_temperament < 0.1


def check_a_reading_noisier_than_the_hypotheses_are_apart_decides_nothing() -> None:
    """MUST-REJECT: a recording whose samples carry their own per-note tuning, twice as large as
    the gap between the two hypotheses, must read UNDECIDED.

    The tempered hypothesis still fits BETTER here -- which is exactly the trap: a bare
    `rms_vs_temperament < rms_vs_equal` would call this a verdict, and that is how a rendered
    harpsichord bass was reported EQUAL on a 0.49-cent difference between two five-cent
    residuals (#0409)."""
    werck = _werckmeister()
    separation = _separation(werck.offsets_cents)
    bias = _sample_tuning(2.0 * separation)
    detuned = tuple(o + b for o, b in zip(werck.offsets_cents, bias))
    signal, notes = _recording(offsets=detuned, a4_hz=415.0)
    reading = measure_render(signal=signal, rate=_RATE, notes=notes, temperament=werck)
    assert reading.separation_cents == pytest.approx(separation, abs=0.01)
    assert reading.rms_vs_temperament > reading.separation_cents   # the premise of the fixture
    assert reading.is_tempered          # the bare comparison still picks a side ...
    assert not reading.is_decisive      # ... and the reading refuses to call that a verdict
    assert reading.verdict.startswith("UNDECIDED")


def check_voice_notes_splits_a_multitrack_midi_by_voice() -> None:
    """Each voice's onsets come back separately, through the file's own tempo map."""
    werck = _werckmeister()
    _signal, mid = _two_voice(lead_offsets=werck.offsets_cents, bass_offsets=werck.offsets_cents)
    voices = voice_notes(mid)
    assert len(voices) == 2
    assert [note for _, note in voices[0][:3]] == list(_PITCHES[:3])
    assert [note for _, note in voices[1][:3]] == list(_BASS_PITCHES[:3])
    # Every second slot, one slot long: the bass's second note starts two slots in.
    assert voices[1][1][0] == pytest.approx(2.0 * _NOTE_S, abs=1e-6)


def check_an_untempered_voice_is_caught_though_the_mix_reads_tempered() -> None:
    """MUST-REJECT, the #0409 defect itself: a recording whose SECOND voice carries no bend at
    all. The mix reads IN TEMPERAMENT -- the lead's notes carry the median -- and only the
    per-voice reading refuses it."""
    werck = _werckmeister()
    signal, mid = _two_voice(lead_offsets=werck.offsets_cents, bass_offsets=(0.0,) * 12)
    mix: TemperamentReading = measure_render(
        signal=signal, rate=_RATE, notes=sounding_notes(mid), temperament=werck)
    assert mix.is_decisive and mix.is_tempered      # the gate that let this through

    lead, bass = measure_voices(signal=signal, rate=_RATE, mid=mid, temperament=werck)
    assert lead.is_decisive and lead.is_tempered
    assert bass.is_decisive and not bass.is_tempered
    assert bass.verdict == "EQUAL TEMPERAMENT"


def check_every_tempered_voice_is_held() -> None:
    """HOLD: with both voices bent, every per-voice reading passes -- the per-voice gate does
    not refuse a render that is genuinely in temperament."""
    werck = _werckmeister()
    signal, mid = _two_voice(lead_offsets=werck.offsets_cents, bass_offsets=werck.offsets_cents)
    readings = measure_voices(signal=signal, rate=_RATE, mid=mid, temperament=werck)
    assert len(readings) == 2
    assert all(r.is_decisive and r.is_tempered for r in readings)


def check_voice_numbers_name_the_voice_a_stem_render_played() -> None:
    """A --voice 3 stem holds one voice; its refusal must say voice 3, not voice 1."""
    werck = _werckmeister()
    signal, mid = _two_voice(lead_offsets=werck.offsets_cents, bass_offsets=(0.0,) * 12)
    with pytest.raises(AssertionError, match="one to one"):
        measure_voices(signal=signal, rate=_RATE, mid=mid, temperament=werck,
                       voice_numbers=(3,))
