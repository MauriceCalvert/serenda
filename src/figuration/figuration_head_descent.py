"""The head-descent figuration family: the piece's opening ANNOUNCEMENT.

A minim REST then a bare descending tetrachord as an anacrusis before the spin machinery engages
(operator ear 2026-07-15: a minim-rest anacrusis, then the four descending notes as quavers ending
the bar). One statement per bar: the first half of the bar is SILENT (a minim rest), then the
soprano steps DOWN the diatonic scale from the tonic octave -- degrees 1, 7, 6, 5 (natural, so a
minor key descends through its natural 6/7, L007) -- as four QUAVERS filling the second half, an
unaccompanied pickup into the spin. A curtain-up, not a spin: it foreshadows the descending-fifths
sequence the piece then elaborates, and the empty first half makes the quaver descent an upbeat.
Determinism (A005): every pitch is a function of the key and the grid; no RNG.
"""

from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Note, Scoring
from figuration._skeleton import PosMidi, key_pos_midi, voice_base_pos
from figuration.figuration_chromatic import _spell_chord_tone
from common import voice_layout
from figuration.figuration_span_frame import SpanRoles, span_roles
from theory.grid_harmony import slot_at
from tracer import NULL_TRACER, Tracer

# The soprano head opens on the tonic near this register (operator ear: "C5") and steps DOWN one
# diatonic degree per quaver. TARGET, not a clamp: the octave is the nearest tonic (voice_base_pos),
# so the head transposes with the key.
_HEAD_SOPRANO_TARGET_MIDI: int = 72   # ~C5
_HEAD_MAX_OFFSET: int = 0             # the head opens ON the tonic and only descends (no reach above)
_HEAD_TETRACHORD: int = 4             # the descent is four notes (degrees 1, 7, 6, 5) -- a tetrachord


def _render_head_descent_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """The head-descent family: a minim rest, then a descending quaver tetrachord from the tonic
    octave (soprano), unaccompanied -- the anacrusis pickup into the spin. Soprano-led."""
    assert spec.lead_role == "soprano", (
        f"the head-descent anacrusis is soprano-led (unaccompanied); lead_role must be 'soprano', "
        f"got {spec.lead_role!r}. Fix the intro spec, not the family."
    )
    roles: SpanRoles = span_roles(
        spec=spec, layout=voice_layout.from_scoring(scoring=scoring))
    upper: int = roles.fig_voice
    frame_key: str = spec.from_key
    pos_midi: PosMidi = key_pos_midi(key=frame_key)
    fig_inst = scoring.assignments[upper]
    half: Fraction = bar_length / 2
    quaver: Fraction = half / _HEAD_TETRACHORD          # four quavers fill the second half

    notes: list[Note] = []
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bar_start: Fraction = (bar - 1) * bar_length
        slot = slot_at(grid=harmonic_grid, onset=bar_start)
        top: int = voice_base_pos(
            slot=slot, frame_key=frame_key, target_midi=_HEAD_SOPRANO_TARGET_MIDI,
            max_offset=_HEAD_MAX_OFFSET, inst_low=fig_inst.sounding_low,
            inst_high=fig_inst.sounding_high)
        # minim rest (beats 1-2, silent), then the descending tetrachord as four quavers (beats 3-4)
        for i in range(_HEAD_TETRACHORD):
            pos: int = top - i                          # step DOWN one diatonic degree per quaver
            notes.append(Note(
                pitch=_spell_chord_tone(natural_midi=pos_midi(pos), slot=slot),
                onset=bar_start + half + i * quaver, duration=quaver,
                voice=upper, degree=(pos % 7) + 1))
    tracer.trace_decision(
        f"L2f HeadDescent bar {spec.start_bar} in {frame_key}: minim-rest anacrusis then a "
        f"descending quaver tetrachord (v{upper}), unaccompanied")
    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes
