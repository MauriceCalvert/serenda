"""Measure the temperament a rendered recording is actually in, against its MIDI (#0366).

The render path cannot hear pitch. For six weeks every render was reported as Werckmeister III
while its audio was equal temperament, because nothing ever measured the output -- an
equal-tempered render plays perfectly well. This reads ONE recording against TWO hypotheses,
equal temperament and the declared temperament, and reports which fits together with the
reference pitch it implies. It can lose: a signal built at equal temperament must read EQUAL
(tests/temperament_measure_test.py).

It is a per-piece DIAGNOSTIC (tools/measure_temperament.py), no longer the render gate (#0412).
A piece is too thin to read a voice whose samples tune themselves -- VPO's random detune, a
harpsichord's hand-tuned bass -- and on such a voice ``is_decisive`` can hand down a wrong
verdict as readily as none: #0409 read a flute decisively EQUAL on a render whose bends reach it.
A render is certified instead per consort, on a probe rendered through the tuned and the library
patches (``publisher.temperament_certificate``).

Where each note sounds is measured by ``publisher.recording_pitch`` (a Hann-windowed, zero-padded
FFT per note, the reference pitch FOUND rather than assumed). This module judges those pitches:
the per-pitch-class medians are scored against both hypotheses, and the reference is refined as
the least-squares shift under each.

Two things make a reading evidence about a RENDER rather than about an average (finding #0409).

It is read per VOICE, never on the mix alone: a mix reading is an average, and a consort passed
it at 2.22 cents while voices inside it read equal-tempered, the well-behaved voice carrying the
average. ``measure_voices`` reads the SAME recording once per voice, against only that voice's
notes, so no line can hide behind the others.

And a reading must be able to say "I CANNOT TELL". Which hypothesis fits better is meaningless
when the data sits further from the winner than the two hypotheses sit from each other:
``is_decisive`` demands that separation, and without it a 0.49-cent difference between two
five-cent residuals counted as a verdict -- which is how a harpsichord bass voice that does
follow the temperament was reported as equal-tempered.
"""
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import accumulate

import mido
import numpy as np

from midi.midi_played import is_played_note_on
from publisher.recording_pitch import NotePitches, a4_frequency, note_pitches
from publisher.temperament import Temperament

_MIN_NOTES_PER_PC: int = 8        # notes a pitch class needs for a stable median
_MIN_PITCH_CLASSES: int = 6       # pitch classes a verdict needs


@dataclass(frozen=True)
class TemperamentReading:
    """What the audio is in: the implied A4, the residual under each hypothesis, how far apart
    the two hypotheses sit on the pitch classes actually measured, and the per-pitch-class
    deviation from equal temperament at that reference."""
    a4_hz: float
    rms_vs_equal: float
    rms_vs_temperament: float
    separation_cents: float
    deviation_cents: dict[int, float]
    notes_measured: int

    @property
    def is_decisive(self) -> bool:
        """True when this reading is evidence at all: the data sits closer to the better
        hypothesis than the two hypotheses sit to each other.

        Without this test a reading has no way to say "I cannot tell", and a bare
        ``rms_vs_temperament < rms_vs_equal`` turns a coin flip into a verdict: a harpsichord
        bass voice that demonstrably DOES follow the bends was reported EQUAL on residuals of
        5.04 against 4.55 cents, a 0.49-cent difference between two readings whose own noise is
        five cents (#0409). A real harpsichord's bass is tuned by hand, so its samples carry
        per-note tuning of the same size as the temperament, and no measurement of that audio
        can separate the hypotheses. Such a voice reads UNDECIDED.

        The test is necessary, not sufficient: a residual under the separation can still be the
        samples' tuning rather than the render's -- it called the VPO flute decisively EQUAL on a
        render whose bends reach it at full size (#0412). It is a diagnostic's criterion, never a
        certificate's."""
        return min(self.rms_vs_temperament, self.rms_vs_equal) < self.separation_cents

    @property
    def is_tempered(self) -> bool:
        """Which hypothesis fits better. Only evidence when ``is_decisive``."""
        return self.rms_vs_temperament < self.rms_vs_equal

    @property
    def verdict(self) -> str:
        if not self.is_decisive:
            return "UNDECIDED (the measurement cannot separate the two hypotheses)"
        return "IN TEMPERAMENT" if self.is_tempered else "EQUAL TEMPERAMENT"


def sounding_notes(mid: mido.MidiFile) -> list[tuple[float, int]]:
    """(onset seconds, MIDI note) for every sounding note of *mid*, the tempo map applied by
    mido -- the notes a recording of *mid* is measured against.

    A keyswitch arm is not one: it selects a sample and never sounds, and in the MIDI Serenda
    writes it is told from a played note by its reserved velocity (`midi.midi_played`). Read
    as a note, an arm on another voice's sounding pitch would put that voice's fundamental into
    this voice's reading."""
    messages: list[mido.Message] = list(mid)
    return [(seconds, msg.note) for seconds, msg in zip(accumulate(m.time for m in messages),
                                                         messages)
            if is_played_note_on(msg)]


def _sounds(track: mido.MidiTrack) -> bool:
    return any(m.type == "note_on" for m in track)


def voice_notes(mid: mido.MidiFile) -> list[list[tuple[float, int]]]:
    """(onset seconds, MIDI note) per SOUNDING voice of *mid*, in file order = voice order.

    Each voice is read through the file's own tempo map (the meta tracks travel with every
    voice), so ONE recording can be measured against one voice's notes at a time -- the split a
    per-VOICE verdict needs. The mix average hides an untempered voice behind tempered ones
    (#0409)."""
    meta: list[mido.MidiTrack] = [t for t in mid.tracks if not _sounds(t)]
    out: list[list[tuple[float, int]]] = []
    for track in mid.tracks:
        if not _sounds(track):
            continue
        one: mido.MidiFile = mido.MidiFile(type=1, ticks_per_beat=mid.ticks_per_beat)
        one.tracks.extend(meta)
        one.tracks.append(track)
        out.append(sounding_notes(one))
    return out


def measure_render(*, signal: np.ndarray, rate: int, notes: Sequence[tuple[float, int]],
                   temperament: Temperament, label: str = "the recording") -> TemperamentReading:
    """Read the temperament of mono *signal* against the (onset seconds, MIDI note) it played.

    *label* names what is being read in the refusals, so a per-voice reading says WHICH voice
    could not be measured rather than leaving the caller to guess (#0409)."""
    pitches: NotePitches = note_pitches(signal=signal, rate=rate, notes=notes, label=label)
    by_pc: dict[int, list[float]] = pitches.by_pitch_class
    medians: dict[int, float] = {
        pc: float(np.median(v)) for pc, v in by_pc.items() if len(v) >= _MIN_NOTES_PER_PC}
    assert len(medians) >= _MIN_PITCH_CLASSES, (
        f"{label}: only {len(medians)} pitch classes carry {_MIN_NOTES_PER_PC}+ measurable "
        f"notes; a verdict needs {_MIN_PITCH_CLASSES}. The render is silent, too short, or not "
        f"this MIDI."
    )
    pcs: list[int] = sorted(medians)
    measured: np.ndarray = np.array([medians[pc] for pc in pcs])
    expected: np.ndarray = np.array([temperament.offsets_cents[pc] for pc in pcs])
    shift_equal: float = float(measured.mean())
    shift_tempered: float = float((measured - expected).mean())
    rms_equal: float = float(np.sqrt(np.mean((measured - shift_equal) ** 2)))
    rms_tempered: float = float(np.sqrt(np.mean((measured - expected - shift_tempered) ** 2)))
    shift: float = shift_tempered if rms_tempered < rms_equal else shift_equal
    # How far the two hypotheses sit APART on the pitch classes this reading actually measured,
    # once the common shift each of them absorbs is removed. It is the scale a residual has to
    # be judged against: a residual larger than this means the data is further from the winning
    # prediction than the predictions are from each other, so the reading decides nothing.
    separation: float = float(np.sqrt(np.mean((expected - expected.mean()) ** 2)))
    return TemperamentReading(
        a4_hz=a4_frequency(pitches.reference_cents + shift), rms_vs_equal=rms_equal,
        rms_vs_temperament=rms_tempered, separation_cents=separation,
        deviation_cents={pc: medians[pc] - shift for pc in pcs},
        notes_measured=sum(len(v) for v in by_pc.values()))


def measure_voices(*, signal: np.ndarray, rate: int, mid: mido.MidiFile,
                   temperament: Temperament,
                   voice_numbers: Sequence[int] | None = None) -> list[TemperamentReading]:
    """One reading per SOUNDING voice of *mid*, each read from the same mono *signal* against
    only that voice's notes (#0409).

    A mix-level reading is an average, and an average passes while a voice inside it sounds in
    equal temperament -- the tempered voices carry it. Reading voice by voice is what makes the
    claim "this render is in Werckmeister III" true of every line a listener hears.
    *voice_numbers* names the voices for the refusal messages (the 1-based numbers of the voices
    actually rendered); by default they are numbered from 1 in file order."""
    per_voice: list[list[tuple[float, int]]] = voice_notes(mid)
    assert per_voice, "this MIDI has no sounding voice, so there is no temperament to read"
    numbers: Sequence[int] = (tuple(range(1, len(per_voice) + 1)) if voice_numbers is None
                              else voice_numbers)
    assert len(numbers) == len(per_voice), (
        f"{len(numbers)} voice numbers were given for {len(per_voice)} sounding voices; they "
        f"must correspond one to one"
    )
    return [measure_render(signal=signal, rate=rate, notes=notes, temperament=temperament,
                           label=f"voice {number}")
            for number, notes in zip(numbers, per_voice)]
