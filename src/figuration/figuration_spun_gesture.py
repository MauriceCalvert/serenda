"""The spun_gesture figuration family: the prelude-arch's invariant cell spun through
travelling harmony (the WTC 846-family SPIN / HEAD, wtc_prelude_analysis form_dossier S3).

A mined head gesture, drawn once per seed in the planner (A005, choose_head) and carried
on the FigurationSpec as a ``GestureCell``, is TILED -- shape AND coupled rhythm -- to fill
each bar from that bar's chord anchor, and the descending-fifths grid transposes it bar to
bar: one invariant cell over travelling harmony. A supporting chord-tone voice sounds one
imperfect consonance per strong beat below (or above) the figure. The carrier-swap is owned
by ``spec.lead_role`` via the shared register-role frame (finding #0072): the figure runs
HIGH over a slow support (soprano-led) or LOW under one (bass-led), so voice 0 stays above
voice 1 (L004) whichever leads.

This module is the SPAN ORCHESTRATOR every spun family shares (A007) -- it walks the bars,
and each family hands it only its own second voice. The pieces it drives live next door:
the seat (figuration_spun_seat), one bar's figure (figuration_spun_bar), the per-bar figure
note-making (figuration_spun_cell / figuration_spun_rosalia) and the held support
(figuration_spun_support). Determinism (A005): every pitch is a function of the drawn cell
and the grid -- no RNG; the born-in-compass seat reserves the cell's reach both ways and the
single-exit range guard is the net.
"""

from fractions import Fraction
from typing import Callable

from common.domain import (
    FigurationSpec,
    HarmonicGrid,
    Note,
    Scoring,
)
from common.range_guard import assert_in_range
from figuration._emit import spell_and_emit
from figuration._skeleton import key_pos_midi
from common import voice_layout
from figuration.figuration_span_frame import SpanRoles, span_roles
from figuration.figuration_spun_bar import _bar_fig_notes, _thread_bar_octave
from figuration.figuration_spun_carry import (
    EMPTY_SPUN_CARRY,
    SpunCarry,
    bar_spun_carry,
)
from figuration.figuration_spun_cell import RawNote
from figuration.figuration_spun_seat import _bar_bases, _cell_reach
from figuration.figuration_spun_support import spin_bar_support
from theory.grid_harmony import slot_at
from theory.metre import strong_beat_onsets_in_range
from tracer import NULL_TRACER, Tracer

# A second-voice builder: given the bar's figure notes + the support seat + the bar frame +
# the previous boundary's closing pair (``prev_fig`` / ``prev_sup``, the seam carry), produce
# the second voice's notes and its last position (threaded for voice-leading). The
# spun_gesture family passes the strong-beat HELD support; the spun_dialogue family passes a
# MOVING peer -- the one axis the two textures differ on (the rest of the span is shared).
SecondVoice = Callable[..., tuple[list[RawNote], int]]


def render_spun_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    *,
    second_voice: SecondVoice,
    label: str,
    tracer: Tracer = NULL_TRACER,
    carry: SpunCarry = EMPTY_SPUN_CARRY,
) -> list[Note]:
    """Render one spun span: the drawn cell tiled per chord in the figure voice, over a
    SECOND voice the caller supplies -- the held strong-beat support (spun_gesture) or the
    moving peer counter-line (spun_dialogue). Everything except the second voice (seating,
    rotation, carrier-swap by ``spec.lead_role``, spelling, range guard) is shared here.

    An ``elaborate`` span (the device_schedule Form) threads the figure register BAR TO BAR within the
    span so no bar-to-bar seam leaps more than an octave (finding 0175): a bar that swept low is not
    followed by one re-opening high. A non-elaborate span (wtc_prelude / prelude_arch) is byte-unchanged
    (the thread is gated off).

    ``carry`` is the PREVIOUS span's closing notes per voice (finding 0177). An elaborate span threads
    it bar to bar, handing each bar's second voice the previous BAR's closing pair -- the previous
    SPAN's at the first bar -- so the shared D013 authority sees the vertical pair that straddles the
    boundary. A non-elaborate span passes the empty carry throughout and is byte-unchanged."""
    assert spec.spun_cell is not None, (
        f"{label} span carries no cell -- the planner must draw the mined gesture and "
        "carry it on the FigurationSpec (A005); an empty cell means the executor ran "
        "without its planner draw. Fix the planner."
    )
    cell = spec.spun_cell
    roles: SpanRoles = span_roles(
        spec=spec, layout=voice_layout.from_scoring(scoring=scoring))
    frame_key: str = spec.from_key
    pos_midi = key_pos_midi(frame_key)
    up, down = _cell_reach(cell.intervals)
    fig_inst = scoring.assignments[roles.fig_voice]
    sup_inst = scoring.assignments[roles.walk_voice]
    raw: dict[int, list[RawNote]] = {roles.fig_voice: [], roles.walk_voice: []}
    prev_sup_pos: int | None = None
    prev_fig_last: int | None = None                 # the previous bar's last figure MIDI (0175 thread)
    # The seam context handed to each bar's second voice: the previous SPAN's close at the first
    # bar, then this span's own previous BAR (finding 0177). Empty off the elaborate path.
    seam: SpunCarry = carry if spec.elaborate else EMPTY_SPUN_CARRY
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        slot = slot_at(grid=harmonic_grid, onset=bar_start)
        fig_base, sup_base = _bar_bases(
            slot=slot, spec=spec, bar=bar, roles=roles, frame_key=frame_key, fig_inst=fig_inst,
            sup_inst=sup_inst, up=up, down=down, develop=spec.spun_develop,
        )
        fig_notes = _bar_fig_notes(
            spec=spec, cell=cell, fig_base=fig_base, up=up, down=down, fig_inst=fig_inst,
            bar=bar, bar_start=bar_start, bar_end=bar_end, metre=metre, pos_midi=pos_midi,
        )
        if spec.elaborate:                           # gate: device_schedule only (wtc byte-unchanged)
            fig_notes = _thread_bar_octave(
                fig_notes=fig_notes, prev_last_midi=prev_fig_last,
                inst_low=fig_inst.sounding_low, inst_high=fig_inst.sounding_high,
            )
        raw[roles.fig_voice].extend(fig_notes)
        # The support seats against the (possibly re-octaved) figure, so it clears the shifted
        # range correctly (L004) and its imperfect-consonance/parallel checks are against the
        # notes that actually sound.
        # The applied-dominant leading-tone exclusion is device_schedule-only (elaborate), so a
        # non-elaborate span (wtc_prelude / prelude_arch) keeps its byte-identical support.
        sup_notes, prev_sup_pos = second_voice(
            fig_notes=fig_notes, base_pos=sup_base, fig_is_upper=roles.fig_is_upper,
            bar_start=bar_start, bar_end=bar_end, metre=metre,
            inst_low=sup_inst.sounding_low, inst_high=sup_inst.sounding_high,
            prev_pos=prev_sup_pos, pos_midi=pos_midi,
            raised_pcs=slot.raised_natural_pcs if spec.elaborate else frozenset(),
            prev_fig=seam.tail(voice=roles.fig_voice),
            prev_sup=seam.tail(voice=roles.walk_voice),
        )
        raw[roles.walk_voice].extend(sup_notes)
        # An empty bar (a degenerate cell) leaves the thread's reference where it was.
        prev_fig_last = fig_notes[-1][2] if fig_notes else prev_fig_last
        seam = bar_spun_carry(
            fig_notes=fig_notes, fig_voice=roles.fig_voice,
            sup_notes=sup_notes, sup_voice=roles.walk_voice,
        ) if spec.elaborate else EMPTY_SPUN_CARRY
    tracer.trace_decision(
        f"L2s {label} bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} in "
        f"{frame_key}: cell {cell.intervals} ({spec.lead_role}-led figure "
        f"v{roles.fig_voice} over v{roles.walk_voice})"
    )
    notes: list[Note] = spell_and_emit(raw=raw, harmonic_grid=harmonic_grid)
    assert_in_range(
        notes=notes, scoring=scoring,
        where=f"{label} bars {spec.start_bar}-{spec.start_bar + spec.bars - 1}",
    )
    return notes


def _strong_beat_support(
    *, fig_notes: list[RawNote], base_pos: int, fig_is_upper: bool, bar_start: Fraction,
    bar_end: Fraction, metre: tuple[int, int], inst_low: int, inst_high: int,
    prev_pos: int | None, pos_midi, raised_pcs: frozenset[int] = frozenset(),
    prev_fig: tuple[Note, ...] = (), prev_sup: tuple[Note, ...] = (),
) -> tuple[list[RawNote], int]:
    """The spun_gesture second voice: a held chord tone per strong beat (the drone)."""
    return spin_bar_support(
        fig_notes=fig_notes, sup_base_pos=base_pos, fig_is_upper=fig_is_upper,
        strong_onsets=strong_beat_onsets_in_range(start=bar_start, end=bar_end, metre=metre),
        bar_end=bar_end, inst_low=inst_low, inst_high=inst_high, prev_pos=prev_pos,
        pos_midi=pos_midi, raised_pcs=raised_pcs, prev_fig=prev_fig, prev_sup=prev_sup)


def _render_spun_gesture_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
    spun_carry: SpunCarry = EMPTY_SPUN_CARRY,
) -> list[Note]:
    """Render one HEAD/SPIN span: the drawn cell tiled per chord over an imperfect
    strong-beat support, carrier-swapped by ``spec.lead_role`` (the shipped prelude_arch
    texture; byte-unchanged)."""
    return render_spun_span(
        spec, scoring, bar_length, metre, harmonic_grid,
        second_voice=_strong_beat_support, label="SpunGesture", tracer=tracer,
        carry=spun_carry)
