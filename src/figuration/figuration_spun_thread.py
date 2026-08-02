"""The spun_thread figuration family: the fortspinnung WHEEL's threaded circle-of-fifths
rosalia (design 4).

The fort-zone spin model (``spec.spin_model``) rides a chord-tone ladder in uniform running
semiquavers, THREADED unbroken across the barline (``step_below`` + the band refold), over an
active descending-fifths bass -- the spinning line the poor per-bar-re-anchored
``spun_gesture`` could not produce. The carrier-swap is owned by ``spec.lead_role`` via the
shared register-role frame: the figure runs HIGH over the bass (soprano-led) or LOW under the
root line (bass-led), so voice 0 stays above voice 1 (L004) whichever leads; the bass-led span
also INVERTS the contour (the seam de-correlation, design 6/7).

This module is the span orchestrator: the per-bar figure lives in spun_thread_figure, the
active bass in spun_thread_bass, the register controller in spun_thread_seat. The figure
rides absolute chord-tone MIDI, so each Note's degree is derived at the emit boundary
(``local_degree``) like the tower's events_to_notes; the born-in-compass guard is the net.
Determinism (A005): every pitch is a function of the model, the grid and the seat thread.
"""

from fractions import Fraction

from common.constants import BASS_IDIOM_PEDAL_LEAP
from common.domain import FigurationSpec, GestureCell, HarmonicGrid, Note, Scoring
from common.range_guard import assert_in_range
from common import voice_layout
from figuration.figuration_span_frame import SpanRoles, span_roles
from figuration.figuration_spun_carry import EMPTY_SPUN_CARRY, SpunCarry
from figuration.spun_thread_bass import render_thread_bass
from figuration.spun_thread_figure import RawMidi, leap_arch, thread_bar_figure
from theory.grid_harmony import slot_at
from theory.harmony_scale import local_degree, parse_key
from tracer import NULL_TRACER, Tracer


def _emit(raw: list[RawMidi], voice: int, grid: HarmonicGrid) -> list[Note]:
    """Raw ``(onset, duration, midi)`` triples as Notes, each carrying its LOCAL-key degree
    (the MIDI->degree bridge, harmonic minor). The figure rides absolute chord-tone MIDI, so
    the degree -- what the .note engraving, the checker and the scorer consume -- is derived
    here at the boundary, exactly as the tower's events_to_notes does."""
    notes: list[Note] = []
    for onset, dur, midi in raw:
        kp, md = parse_key(slot_at(grid=grid, onset=onset).local_key)
        notes.append(Note(
            pitch=midi, onset=onset, duration=dur, voice=voice,
            degree=local_degree(midi % 12, kp, md)))
    return notes


def _render_spun_thread_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
    spun_carry: SpunCarry = EMPTY_SPUN_CARRY,
) -> list[Note]:
    """Render one WHEEL span: the threaded figure over the active harmonic walk,
    carrier-swapped by ``spec.lead_role``.

    ``spun_carry`` is the previous SPAN's closing notes per voice. The thread is unbroken WITHIN
    a span -- each bar opens one diatonic step out of the last note -- but it used to open every
    span at its role target, blind to where the previous one ended, and `refold_anchor` then
    folded that target into the ladder band by whole octaves. Measured: `fortspinnung` G/1001 left
    a 26-semitone leap at bar 26, past the harpsichord's physical ceiling of 24.

    `fortspinnung_reseat.reseat_span_seam` exists for exactly this and could not close it -- both
    its stages were blocked by compass, which is the no-op its own docstring reserves for "a
    genuine conflict the checker still reports". A reseat can only move what it is given; the seam
    has to be born reachable (D008), and the family already knows how -- it just needed the
    predecessor. So the carry seeds the thread and the span opens a step out of the previous
    span's close, exactly as every bar inside a span already does."""
    assert spec.spin_model is not None, (
        "spun_thread span carries no spin_model -- the fortspinnung planner must draw the "
        "fort-zone spin model (spin_model_from_subject_pair) and carry it on the spec (A005); "
        "an empty model means the executor ran without its planner draw. Fix the planner."
    )
    roles: SpanRoles = span_roles(
        spec=spec, layout=voice_layout.from_scoring(scoring=scoring))
    key_pc, mode = parse_key(spec.from_key)
    fig_inst = scoring.assignments[roles.fig_voice]
    bass_inst = scoring.assignments[roles.walk_voice]
    invert: bool = spec.lead_role == "bass"   # de-correlate the second carrier span
    # The Rameau pedal_leap idiom rewrites the LOW-register line only (rameau_moto): when the
    # LOW voice carries the figure (bass-led swap) it rides a WIDE-LEAP arch (leap_arch); when
    # the HIGH voice carries (soprano-led) the low walk holds a SUSTAINED PEDAL (render_thread_
    # bass pedal=). "none" (default) leaves both byte-identical.
    pedal_leap: bool = spec.bass_idiom == BASS_IDIOM_PEDAL_LEAP
    model: GestureCell = spec.spin_model
    if pedal_leap and invert:
        model = leap_arch(model)   # the bass-led low figure leaps wide
    fig_raw: list[RawMidi] = []
    # Seed the thread from the previous span's close on THIS span's figure voice (the carry is
    # voice-keyed, so a carrier swap seeds from the line the new figure voice was actually
    # playing). Empty at the piece's first wheel span, where there is nothing to continue.
    seam_tail: tuple[Note, ...] = spun_carry.tail(voice=roles.fig_voice)
    prev: int | None = seam_tail[-1].pitch if seam_tail else None
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        pcs: frozenset[int] = slot_at(grid=harmonic_grid, onset=bar_start).chord_pcs
        bar_notes, prev = thread_bar_figure(
            model=model, pcs=pcs, key_pc=key_pc, mode=mode,
            bar_start=bar_start, bar_end=bar_end, fig_low=fig_inst.sounding_low,
            fig_high=fig_inst.sounding_high, open_target=roles.fig_target,
            prev_last=prev, invert=invert)
        fig_raw.extend(bar_notes)
    span_start: Fraction = (spec.start_bar - 1) * bar_length
    span_end: Fraction = (spec.start_bar + spec.bars - 1) * bar_length
    bass_raw: list[RawMidi] = render_thread_bass(
        fig_raw=fig_raw, span_start=span_start, span_end=span_end,
        harmonic_grid=harmonic_grid, bar_length=bar_length, metre=metre,
        walk_target=roles.walk_target, fig_is_upper=roles.fig_is_upper, inst=bass_inst,
        pedal=(pedal_leap and not invert))   # soprano-led: the low walk holds the pedal
    notes: list[Note] = (
        _emit(fig_raw, roles.fig_voice, harmonic_grid)
        + _emit(bass_raw, roles.walk_voice, harmonic_grid)
    )
    notes.sort(key=lambda n: (n.onset, n.voice))
    bass_desc: str = (
        "a sustained pedal (pedal_leap)" if pedal_leap and not invert
        else "a wide-leap low figure (pedal_leap)" if pedal_leap
        else "an active descending-fifths bass"
    )
    tracer.trace_decision(
        f"L2t SpunThread bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} in "
        f"{spec.from_key}: model {model.intervals} ({spec.lead_role}-led, invert={invert}) "
        f"over {bass_desc}"
    )
    assert_in_range(
        notes=notes, scoring=scoring,
        where=f"spun_thread bars {spec.start_bar}-{spec.start_bar + spec.bars - 1}",
    )
    return notes
