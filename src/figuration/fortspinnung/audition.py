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

from figuration.fortspinnung.engine_library import head_selector, load_engine, load_register
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.heads import select_heads
from figuration.fortspinnung.period import render_period

# The audition key set: (tonic pitch class, mode). Five minors then two majors,
# the spread the S1 batch auditioned. A fixture of the shell, not the generator;
# shared with the planner batch (planner_audition.py).
AUDITION_KEYS: tuple[tuple[int, str], ...] = (
    (4, "minor"), (7, "minor"), (11, "minor"), (2, "minor"), (9, "minor"),
    (0, "major"), (5, "major"),
)
BATCH_GAP: Fraction = Fraction(1)     # whole-note rest between preludes in the batch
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
    engine_name: str = _ENGINE, solo_chords: int = 0, repeats: int = 1,
) -> list[PeriodEvent]:
    """The concatenated event stream for one prelude per audition key.
    ``bass_intensity`` selects the static second-voice density (``held`` is
    byte-identical to S1); ``chords_per_lead``/``follower`` engage the carrier-swap
    dialogue instead. ``engine_name`` picks the harmonic engine (engines.yaml);
    ``solo_chords`` delays the second voice's entry (the Bach solo opening);
    ``repeats`` spins the engine circle N times per prelude before its close
    (fewer cadences)."""
    engine = load_engine(engine_name)
    reg = load_register(_REGISTER)
    heads = select_heads(count=len(AUDITION_KEYS), allowed_notes=allowed_notes)
    events: list[PeriodEvent] = []
    t: Fraction = Fraction(0)
    for (key_pc, mode), head in zip(AUDITION_KEYS, heads):
        period, end = render_period(
            engine=engine, key_pc=key_pc, mode=mode, head=head, reg=reg, base=t,
            bass_intensity=bass_intensity, chords_per_lead=chords_per_lead, follower=follower,
            solo_chords=solo_chords, repeats=repeats,
        )
        events.extend(period)
        t = end + BATCH_GAP
    return events


def batch_midi_bytes(
    *, allowed_notes: frozenset[int], bass_intensity: str = "held",
    chords_per_lead: int | None = None, follower: str = "held",
    engine_name: str = _ENGINE, solo_chords: int = 0, repeats: int = 1,
) -> bytes:
    """Serialise the batch to MIDI bytes (harpsichord, two channels)."""
    events = batch_events(
        allowed_notes=allowed_notes, bass_intensity=bass_intensity,
        chords_per_lead=chords_per_lead, follower=follower,
        engine_name=engine_name, solo_chords=solo_chords, repeats=repeats,
    )
    return events_to_midi_bytes(events)


def events_to_midi_bytes(events: list[PeriodEvent]) -> bytes:
    """Serialise an event stream to the audition MIDI bytes (harpsichord, two
    channels) -- the one serialisation both the S1/S2 batch and the planner
    batch share, so the repro golden pins it for both."""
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


# ---------------------------------------------------------------------------
# The shipped PRODUCTION recipe (the "pure Bach" batch the operator auditions).
#
# The opening is the INVENTION subject-and-answer (operator ear-ruling
# 2026-07-02, grounded in the samples/bach .note openings -- see the opening
# ruling in docs/Tier3_Design/bach_prelude_grammar.md): the soprano states the
# running head ALONE for PRODUCTION_SOLO_CHORDS chords, then the low voice
# enters as the voice-led answer (the carrier-swap dialogue) and the running
# role trades every PRODUCTION_CHORDS_PER_LEAD chords. In the 26 dissected
# inventions/preludes EVERY substantial (>= half-bar) solo is answered
# imitatively, so a real solo opening rides the dialogue, not a held/broken bass.
#
# These are the CLI's production defaults (overridable) and the single source
# the opens-solo guard renders. The library defaults on batch_* stay held/static
# (byte-identical to the s1_low repro golden); the production recipe is the layer
# on top, exactly as PRODUCTION_BASS = "broken" already sits over the held default.
PRODUCTION_ENGINE: str = _ENGINE
PRODUCTION_BASS: str = "broken"          # static-texture bass when the dialogue is off
PRODUCTION_FOLLOWER: str = "held"        # the clearest dialogue follower
PRODUCTION_CHORDS_PER_LEAD: int = 4      # ~a bar of lead before each carrier swap
PRODUCTION_SOLO_CHORDS: int = 3          # ~a bar of soprano-alone opening
PRODUCTION_REPEATS: int = 2              # spin the circle twice per close (halve the cadences)


def _production_recipe(solo_chords: int = PRODUCTION_SOLO_CHORDS) -> dict[str, object]:
    """The shipped production render's arguments (single source of truth for the
    CLI default and the opens-solo guard)."""
    return {
        "allowed_notes": production_allowed(),
        "chords_per_lead": PRODUCTION_CHORDS_PER_LEAD,
        "follower": PRODUCTION_FOLLOWER,
        "engine_name": PRODUCTION_ENGINE,
        "solo_chords": solo_chords,
        "repeats": PRODUCTION_REPEATS,
    }


def production_batch_events(*, solo_chords: int = PRODUCTION_SOLO_CHORDS) -> list[PeriodEvent]:
    """The production batch as an event stream (the opens-solo guard reads this;
    ``solo_chords=0`` is the no-solo fixture that guard must reject)."""
    return batch_events(**_production_recipe(solo_chords))  # type: ignore[arg-type]


def production_batch_bytes(*, solo_chords: int = PRODUCTION_SOLO_CHORDS) -> bytes:
    """The shipped production batch: the invention solo-and-answer opening over
    the carrier-swap dialogue (operator ruling 2026-07-02)."""
    return batch_midi_bytes(**_production_recipe(solo_chords))  # type: ignore[arg-type]
