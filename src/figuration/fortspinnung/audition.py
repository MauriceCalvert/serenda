"""Audition serialisation for the Fortspinnung prelude generator (interim, S1/S2).

Serialises a demo batch of periods -- one per key of a fixed audition set -- to
harpsichord MIDI bytes the operator judges by ear. This is the IMPERATIVE shell
(the only module in the package that touches mido); the pure core stays MIDI-
free. The CLI that writes the bytes to a file lives in ``tools/prelude_audition.py``
(L016: no IO/print in library code). Step-5 wiring routes preludes through the
real compose() writer and this scaffold retires.

Two selection modes share one code path (they differ only in the note-count
filter, so the fidelity test can reproduce the original probe exactly):
  * ``production`` -- odd-note heads (engines.yaml head_selector): the shipped
    "pure Bach" flow.
  * ``repro``      -- the original probe's 4-6 note range, which reproduces
    ``s1_low.mid`` byte-for-byte (the port-fidelity anchor).
"""

import io
from fractions import Fraction

import mido

from figuration.fortspinnung.engine import head_selector, load_engine, load_register
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.heads import select_heads
from figuration.fortspinnung.period import render_period

# The audition key set: (tonic pitch class, mode). Five minors then two majors,
# the spread the S1 batch auditioned. A fixture of the shell, not the generator.
_KEYS: tuple[tuple[int, str], ...] = (
    (4, "minor"), (7, "minor"), (11, "minor"), (2, "minor"), (9, "minor"),
    (0, "major"), (5, "major"),
)
_GAP: Fraction = Fraction(1)          # whole-note rest between preludes in the batch
_TPQ: int = 480                       # MIDI ticks per quarter
_WHOLE: int = _TPQ * 4                # ticks per whole note (the onset unit)
_QUARTER_BPM: int = 112
_HARPSICHORD: int = 6                 # General MIDI program
_VELOCITY: int = 76
_ENGINE: str = "descending_fifths"
_REGISTER: str = "low"

REPRO_ALLOWED: frozenset[int] = frozenset({4, 5, 6})


def production_allowed() -> frozenset[int]:
    return frozenset(head_selector()["notes"])  # head_selector validates notes: list[int]


def batch_events(
    *, allowed_notes: frozenset[int], bass_intensity: str = "held",
    chords_per_lead: int | None = None, follower: str = "held",
    engine_name: str = _ENGINE, solo_chords: int = 0,
) -> list[PeriodEvent]:
    """The concatenated event stream for one prelude per audition key.
    ``bass_intensity`` selects the static second-voice density (``held`` is
    byte-identical to S1); ``chords_per_lead``/``follower`` engage the carrier-swap
    dialogue instead. ``engine_name`` picks the harmonic engine (engines.yaml);
    ``solo_chords`` delays the second voice's entry (the Bach solo opening)."""
    engine = load_engine(engine_name)
    reg = load_register(_REGISTER)
    heads = select_heads(count=len(_KEYS), allowed_notes=allowed_notes)
    events: list[PeriodEvent] = []
    t: Fraction = Fraction(0)
    for (key_pc, mode), head in zip(_KEYS, heads):
        period, end = render_period(
            engine=engine, key_pc=key_pc, mode=mode, head=head, reg=reg, base=t,
            bass_intensity=bass_intensity, chords_per_lead=chords_per_lead, follower=follower,
            solo_chords=solo_chords,
        )
        events.extend(period)
        t = end + _GAP
    return events


def batch_midi_bytes(
    *, allowed_notes: frozenset[int], bass_intensity: str = "held",
    chords_per_lead: int | None = None, follower: str = "held",
    engine_name: str = _ENGINE, solo_chords: int = 0,
) -> bytes:
    """Serialise the batch to MIDI bytes (harpsichord, two channels)."""
    events = batch_events(
        allowed_notes=allowed_notes, bass_intensity=bass_intensity,
        chords_per_lead=chords_per_lead, follower=follower,
        engine_name=engine_name, solo_chords=solo_chords,
    )
    mid = mido.MidiFile(type=1, ticks_per_beat=_TPQ)
    meta = mido.MidiTrack()
    mid.tracks.append(meta)
    meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(_QUARTER_BPM), time=0))
    for ch in (0, 1):
        tr = mido.MidiTrack()
        mid.tracks.append(tr)
        tr.append(mido.Message("program_change", channel=ch, program=_HARPSICHORD, time=0))
        toggles: list[tuple[int, int, int]] = []
        for onset, dur, m, voice in events:
            if voice != ch:
                continue
            toggles.append((round(onset * _WHOLE), 1, m))
            toggles.append((round((onset + dur) * _WHOLE), 0, m))
        toggles.sort(key=lambda e: (e[0], e[1]))
        prev: int = 0
        for tick, on, m in toggles:
            tr.append(mido.Message(
                "note_on" if on else "note_off", channel=ch, note=m,
                velocity=_VELOCITY if on else 0, time=tick - prev,
            ))
            prev = tick
    buf = io.BytesIO()
    mid.save(file=buf)
    return buf.getvalue()
