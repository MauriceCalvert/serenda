"""Demo event assembly for the subject writer -- the MIDI/note serialisers' input.

``_build_events`` is the per-subject DEMONSTRATION event list. It now delegates to
``midi.subject_demo.build_demo`` -- the default subject renderer (subject / CS /
upright / the certified double-counterpoint EXCHANGES / direct + mirror stretto /
inverted subject, every section auto-seated for tessitura). The old hand-rolled
section family (subject+CS, cell parade, fragment sequence) is retired in favour of
that one source, which the score writer (``output.subject_demo_pdf``) shares.

``_emit_inversion`` -- the standalone melodic-inversion voice emitter -- is kept for
its contract test (``tests/inversion_stretto_test``); the demonstration realises the
mirror voice through ``build_demo`` instead.
"""
from fractions import Fraction

from common.domain import GeneratedSubjectPair, ResolvedBrief
from midi.subject_demo import build_demo
from midi.subject_writer_shared import _Event, _add_voice, VOICE_VELOCITIES
from theory.harmony import melodic_inversion


def _emit_inversion(
    *,
    events: list[_Event], pair: GeneratedSubjectPair, key: str,
    subj_deg: int, subj_oct: int, pos: Fraction, gap: Fraction,
) -> Fraction:
    """The subject melodically inverted around its head, as a solo voice (the classic
    "subject upside down"). The inversion opens on the same note as the subject (the
    head is the pivot), so it is heard at the same register. Kept as a standalone
    utility with a contract test; the demonstration renders the mirror voice via
    build_demo."""
    inv_degrees, inv_pls = melodic_inversion(
        degrees=pair.subject_degrees, pitch_levels=pair.subject_pitch_levels,
        opening_degree=subj_deg,
    )
    pos = _add_voice(
        events=events, degrees=inv_degrees, durations=list(pair.subject_durations),
        pitch_levels=inv_pls, home_key=key,
        opening_degree=subj_deg, opening_octave=subj_oct,
        start=pos, channel=0, velocity=VOICE_VELOCITIES[0],
    )
    return pos + gap


def _build_events(pair: GeneratedSubjectPair, brief: ResolvedBrief) -> list[_Event]:
    """The full demonstration event list -- the default subject renderer
    (midi.subject_demo.build_demo). The MIDI and .note writers serialise these events."""
    return build_demo(pair=pair, brief=brief).events
