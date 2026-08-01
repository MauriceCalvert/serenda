"""The chordal figuration family: homophonic block chords.

genre_taxonomy.md idiom `chordal` (S5.2 -- homophonic), the block-chord CONTRAST
texture the sectional Form alternates against its running figuration (a toccata's
chordal flourish, an overture's dotted-chordal opening). Both voices strike the
harmony together on each beat: the LOWER voice the chord ROOT in the low (walk)
register, the UPPER voice a chord THIRD in the HIGH (figure) register -- a wide
bass-to-treble block. The upper voice sharing the running families' HIGH register is
load-bearing: the sectional model alternates chordal with a running family, and if
the chordal block sat low its voice 0 would jump octaves against the running span's
high voice 0 at the seam (a >physical-ceiling melodic leap, the sectional seam bug).
Seating the upper voice at the same figure target keeps voice 0 continuous across
every span seam. Determinism (A005): a direct function of the grid, no RNG.

Parallel-clean by construction (D013): the only vertical is root+third (an
imperfect third/tenth), so no bar-seam can be a parallel PERFECT; within a bar the
chord is repeated on the beat (no voice motion, so no parallel arises at all).
"""

from fractions import Fraction

from common.domain import (
    FigurationSpec,
    HarmonicGrid,
    Note,
    Scoring,
)
from figuration.figuration_chromatic import _spell_chord_tone
from common import voice_layout
from figuration.figuration_span_frame import SpanRoles, _bar_base_positions, span_roles
from figuration._skeleton import PosMidi, key_pos_midi
from tracer import NULL_TRACER, Tracer

# The upper voice sits a chord THIRD above the HIGH (figure-register) root (diatonic
# offset 2): a consonant imperfect interval over the low bass root (a tenth+, never a
# perfect), and in the same register the running figure families use, so voice 0 stays
# continuous across a span seam.
_UPPER_CHORD_OFFSET: int = 2
# The chordal pulse: a struck chord every beat (a quarter note), held to the next.
_CHORD_BEAT: Fraction = Fraction(1, 4)


def _render_chordal_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """The chordal family: a struck root+third block chord on every beat. Held
    upper/lower, so no figure-trading: lead_role must be soprano."""
    assert spec.lead_role == "soprano", (
        f"the chordal family has no trading figure; lead_role must be 'soprano', "
        f"got {spec.lead_role!r}. Fix the model."
    )
    roles: SpanRoles = span_roles(
        spec=spec, layout=voice_layout.from_scoring(scoring=scoring))
    upper_voice: int = roles.fig_voice
    lower_voice: int = roles.walk_voice
    frame_key: str = spec.from_key
    pos_midi: PosMidi = key_pos_midi(key=frame_key)
    beats: int = max(1, int(bar_length / _CHORD_BEAT))

    notes: list[Note] = []
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        slot, fig_base_pos, lower_base_pos = _bar_base_positions(
            bar=bar, roles=roles, scoring=scoring, bar_length=bar_length,
            harmonic_grid=harmonic_grid, frame_key=frame_key,
            max_offset=_UPPER_CHORD_OFFSET,
        )
        # Lower voice: the chord root in the low (walk) register. Upper voice: a chord
        # third above the HIGH (figure) root, so voice 0 stays in the running families'
        # register and no span seam leaps (the tenth+ over the bass is still imperfect).
        upper_pos: int = fig_base_pos + _UPPER_CHORD_OFFSET
        root_midi: int = _spell_chord_tone(natural_midi=pos_midi(lower_base_pos), slot=slot)
        third_midi: int = _spell_chord_tone(natural_midi=pos_midi(upper_pos), slot=slot)
        for b in range(beats):
            onset: Fraction = bar_start + b * _CHORD_BEAT
            dur: Fraction = min(_CHORD_BEAT, bar_end - onset)
            notes.append(Note(
                pitch=third_midi, onset=onset, duration=dur, voice=upper_voice,
                degree=(upper_pos % 7) + 1,
            ))
            notes.append(Note(
                pitch=root_midi, onset=onset, duration=dur, voice=lower_voice,
                degree=(lower_base_pos % 7) + 1,
            ))

    tracer.trace_decision(
        f"L2f Figuration bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} "
        f"in {frame_key}: homophonic block chords (root v{lower_voice} + third "
        f"v{upper_voice})"
    )
    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes
