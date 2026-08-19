"""Per-event note materialisation for the exordium span renderer.

event_notes turns one resolved exordium event (at a chosen octave) into its
raw note tuples and its collision-bookkeeping NoteEvents, applying the R016
exposition-window drop. Lifted verbatim out of render_exordium (M008): the
pitch spelling and per-note loop are unchanged; the two accumulators are
RETURNED rather than mutated in place so the caller appends them (no
cross-boundary mutation).
"""

from fractions import Fraction

from common.domain import ExordiumEvent
from common.note_event import NoteEvent as _Event
from theory.harmony import degrees_to_midi_with_octave
from subject_generator.subject_writer import VOICE_VELOCITIES

RawNote = tuple[Fraction, Fraction, int, int]


def event_notes(
    *,
    rev: ExordiumEvent,
    octave: int,
    key: str,
    exposition_end: Fraction,
) -> tuple[list[RawNote], list[_Event]]:
    """The raw notes and NoteEvents for *rev* seated at *octave*, R016-bounded
    to [0, exposition_end)."""
    pitches: list[int] = degrees_to_midi_with_octave(
        degrees=rev.degrees,
        pitch_levels=rev.pitch_levels,
        home_key=key,
        opening_degree=rev.degrees[0],
        opening_octave=octave,
    )
    # Per-note chromatic colour (mined real subjects): a degree names the
    # diatonic step, the alteration sharps/flats the realised pitch. Applied
    # here, after the diatonic realisation and before the octave bookkeeping.
    if rev.alteration is not None:
        assert len(rev.alteration) == len(pitches), (
            f"alteration length {len(rev.alteration)} != {len(pitches)} notes "
            f"for {rev.material!r}"
        )
        pitches = [p + a for p, a in zip(pitches, rev.alteration)]
    raw: list[RawNote] = []
    events: list[_Event] = []
    onset: Fraction = rev.onset
    for degree, dur, pitch in zip(rev.degrees, rev.durations, pitches):
        if onset >= exposition_end:
            break  # R016: drop
        actual: Fraction = min(dur, exposition_end - onset)
        raw.append((onset, actual, degree, pitch))
        # Octave bookkeeping uses natural pitches; the +/-1 of a
        # later raise cannot change a collision-avoidance octave.
        events.append(_Event(
            onset=onset, duration=actual, pitch=pitch,
            channel=rev.voice, velocity=VOICE_VELOCITIES[rev.voice],
        ))
        onset += dur
    return raw, events
