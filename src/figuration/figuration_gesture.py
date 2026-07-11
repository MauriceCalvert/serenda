"""The gesture-stream figuration family (finding #118, P3).

Render the deployed per-bar gesture stream (a GestureStreamPlan on the spec) into a
clean 2-voice surface over the shared harmonic grid: per bar, each voice's TONAL verb
gives a diatonic contour and its RHYTHM verb the onset pattern (figuration_gesture_
figures), seated near the bar's arc-derived register TARGET (DIRECTION) by
``voice_base_pos`` and spelled against the grid slot. Voice 0 (melody) rides the high
register target, voice 1 (bass) the low one, so voice 0 stays above voice 1 (L004).
Consonant by construction (chord-root base + even-index chord tones, L010) and
RNG-free (A005): the plan is drawn in the model's planner and only replayed here.
"""

from fractions import Fraction

from common.domain import (
    FigurationSpec,
    GestureStreamPlan,
    HarmonicGrid,
    HarmonicSlot,
    Note,
    Scoring,
)
from common.domain_instrument import Instrument
from figuration._skeleton import PosMidi, key_pos_midi, voice_base_pos
from figuration.figuration_chromatic import _spell_chord_tone
from figuration.figuration_gesture_figures import contour_offsets, rhythm_slots
from theory.grid_harmony import slot_at
from tracer import NULL_TRACER, Tracer

# Diatonic positions each voice's contour may reach above its chord-root base: the
# melody ranges an octave, the bass stays tight (a supporting line, not a runner).
_MELODY_SPAN: int = 7
_BASS_SPAN: int = 4
# The melody figure sits on the chord THIRD (a diatonic third above the root base), so
# on downbeats it is a TENTH above the held-root bass (a parallel imperfect, legal) and
# never doubles the bass root in parallel octaves (L004/counterpoint). A third is still
# a chord tone, so the even-index consonance guarantee holds.
_FIGURE_BASE: int = 2


def _voice_bar(
    *,
    voice: int, tonal: str, rhythm: str, target: int, span: int, figure: bool,
    slot: HarmonicSlot, frame_key: str, inst: Instrument,
    bar_start: Fraction, bar_length: Fraction, pos_midi: PosMidi,
) -> list[Note]:
    """One voice's notes for one bar: the rhythm's onset slots, each carrying a
    diatonic offset above the register-seated chord-root base. The FIGURE voice
    (melody) traces the tonal contour; the SUPPORT voice (bass) holds the chord root
    (offset 0) so it moves OBLIQUELY under the figure -- never a parallel arpeggio
    (P3: the active/answering bass is CONVERSATION, P4). Its rhythm verb still sets
    its density (a held pedal on sustain, a pulse otherwise)."""
    # Reserve the figure's FULL upward reach (baseline third + contour span) so the top
    # note stays on the instrument; the bass is a single root (no span).
    reserve: int = (_FIGURE_BASE + span) if figure else 0
    base_pos: int = voice_base_pos(
        slot=slot, frame_key=frame_key, target_midi=target, max_offset=reserve,
        inst_low=inst.sounding_low, inst_high=inst.sounding_high)
    # The FIGURE voice traces its rhythm + tonal contour; the SUPPORT voice (bass) is a
    # single HELD root per bar -- one attack at the harmonic rhythm, so it never machine-
    # guns a repeated note and moves obliquely under the figure (P3; the active/answering
    # bass is CONVERSATION, P4). Its own rhythm/tonal verbs feed P4, not the P3 surface.
    if not figure:
        return [Note(
            pitch=_spell_chord_tone(natural_midi=pos_midi(base_pos), slot=slot),
            onset=bar_start, duration=bar_length, voice=voice, degree=(base_pos % 7) + 1)]
    slots: list[tuple[Fraction, Fraction]] = rhythm_slots(rhythm, bar_length)
    offsets: list[int] = [_FIGURE_BASE + o for o in contour_offsets(tonal, len(slots))]
    notes: list[Note] = []
    for (onset_in_bar, dur), offset in zip(slots, offsets):
        pos: int = base_pos + offset
        midi: int = _spell_chord_tone(natural_midi=pos_midi(pos), slot=slot)
        notes.append(Note(
            pitch=midi, onset=bar_start + onset_in_bar, duration=dur,
            voice=voice, degree=(pos % 7) + 1))
    return notes


def render_gesture(
    spec: FigurationSpec, scoring: Scoring, bar_length: Fraction,
    harmonic_grid: HarmonicGrid, tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """The span's 2-voice gesture surface, from its stamped GestureStreamPlan."""
    plan: GestureStreamPlan | None = spec.gesture_stream
    assert plan is not None, (
        "render_gesture needs a GestureStreamPlan on the spec; the gesture_stream "
        "model's build_sections must stamp one. Fix the model, not the renderer.")
    frame_key: str = spec.from_key
    pos_midi: PosMidi = key_pos_midi(key=frame_key)
    melody_voice: int = spec.lead_voice
    bass_voice: int = 1 - melody_voice
    notes: list[Note] = []
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        idx: int = bar - 1
        bar_start: Fraction = (bar - 1) * bar_length
        slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=bar_start)
        # Turns-taking (CONVERSATION): the FIGURE voice traces its own tonal contour at
        # the active (melody-plane) rhythm; the other voice HOLDS a root -> oblique motion,
        # never a parallel arpeggio. The figure trades hands per plan.bass_leads.
        lead_bass: bool = plan.bass_leads[idx]
        fig_voice: int = bass_voice if lead_bass else melody_voice
        hold_voice: int = melody_voice if lead_bass else bass_voice
        fig_tonal: str = plan.bass_tonal[idx] if lead_bass else plan.melody_tonal[idx]
        fig_target: int = plan.bass_targets[idx] if lead_bass else plan.melody_targets[idx]
        hold_target: int = plan.melody_targets[idx] if lead_bass else plan.bass_targets[idx]
        notes.extend(_voice_bar(
            voice=fig_voice, tonal=fig_tonal, rhythm=plan.melody_rhythm[idx],
            target=fig_target, span=_MELODY_SPAN, figure=True, slot=slot,
            frame_key=frame_key, inst=scoring.assignments[fig_voice], bar_start=bar_start,
            bar_length=bar_length, pos_midi=pos_midi))
        notes.extend(_voice_bar(
            voice=hold_voice, tonal=plan.melody_tonal[idx], rhythm=plan.melody_rhythm[idx],
            target=hold_target, span=_BASS_SPAN, figure=False, slot=slot,
            frame_key=frame_key, inst=scoring.assignments[hold_voice], bar_start=bar_start,
            bar_length=bar_length, pos_midi=pos_midi))
    tracer.trace_decision(
        f"L2g Gesture bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} in "
        f"{frame_key}: 2-voice gesture conversation (figure trades v{melody_voice}<->v{bass_voice})")
    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes
