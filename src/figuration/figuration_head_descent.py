"""The head-descent figuration family: the piece's opening ANNOUNCEMENT.

A bare descending tetrachord in crotchets before the spin machinery engages (operator ear
2026-07-15: "diving in with the full descending sequence is too abrupt; how about 1 bar of
crotchets C5 B4 A4 G4"). One statement per bar: the soprano steps DOWN the diatonic scale from
the tonic octave -- degrees 1, 7, 6, 5 (natural, so a minor key descends through its natural 6/7,
L007) -- in plain crotchets (one per metre beat), over a held tonic in the bass. A curtain-up, not
a spin: it foreshadows the descending-fifths sequence the piece then elaborates. Determinism
(A005): every pitch is a function of the key and the grid; no RNG.
"""

from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Note, Scoring
from figuration._skeleton import PosMidi, key_pos_midi, voice_base_pos
from figuration.figuration_chromatic import _spell_chord_tone
from figuration.figuration_span_frame import _LineRoles, _line_roles
from theory.grid_harmony import slot_at
from tracer import NULL_TRACER, Tracer

# The soprano head opens on the tonic near this register (operator ear: "C5") and steps DOWN one
# diatonic degree per beat; the bass holds the tonic near a low register. TARGETS, not clamps: the
# octave is the nearest tonic to each (voice_base_pos), so the head transposes with the key.
_HEAD_SOPRANO_TARGET_MIDI: int = 72   # ~C5
_HEAD_BASS_TARGET_MIDI: int = 48      # ~C3
_HEAD_MAX_OFFSET: int = 0             # the head opens ON the tonic and only descends (no reach above)


def _render_head_descent_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """The head-descent family: crotchets stepping down the scale from the tonic octave (soprano)
    over a held tonic (bass). Held bass, so lead_role must be soprano."""
    assert spec.lead_role == "soprano", (
        f"the head-descent family has a held bass; lead_role must be 'soprano', got "
        f"{spec.lead_role!r}. Fix the intro spec, not the family."
    )
    roles: _LineRoles = _line_roles(spec=spec)
    upper: int = roles.fig_voice
    lower: int = roles.walk_voice
    frame_key: str = spec.from_key
    pos_midi: PosMidi = key_pos_midi(key=frame_key)
    fig_inst = scoring.assignments[upper]
    sup_inst = scoring.assignments[lower]
    beats: int = metre[0]
    beat_dur: Fraction = bar_length / beats

    notes: list[Note] = []
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bar_start: Fraction = (bar - 1) * bar_length
        slot = slot_at(grid=harmonic_grid, onset=bar_start)
        top: int = voice_base_pos(
            slot=slot, frame_key=frame_key, target_midi=_HEAD_SOPRANO_TARGET_MIDI,
            max_offset=_HEAD_MAX_OFFSET, inst_low=fig_inst.sounding_low,
            inst_high=fig_inst.sounding_high)
        low: int = voice_base_pos(
            slot=slot, frame_key=frame_key, target_midi=_HEAD_BASS_TARGET_MIDI,
            max_offset=0, inst_low=sup_inst.sounding_low, inst_high=sup_inst.sounding_high)
        for beat in range(beats):
            pos: int = top - beat                       # step DOWN one diatonic degree per beat
            notes.append(Note(
                pitch=_spell_chord_tone(natural_midi=pos_midi(pos), slot=slot),
                onset=bar_start + beat * beat_dur, duration=beat_dur,
                voice=upper, degree=(pos % 7) + 1))
        notes.append(Note(
            pitch=_spell_chord_tone(natural_midi=pos_midi(low), slot=slot),
            onset=bar_start, duration=bar_length, voice=lower, degree=(low % 7) + 1))
    tracer.trace_decision(
        f"L2f HeadDescent bar {spec.start_bar} in {frame_key}: descending crotchet head "
        f"(v{upper}) over held tonic (v{lower})")
    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes
