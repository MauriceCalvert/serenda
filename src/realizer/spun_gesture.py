"""The spun_gesture figuration family: the prelude-arch's invariant cell spun through
travelling harmony (the WTC 846-family SPIN / HEAD, WTC 846 prelude family, authored; source dossier retired in the canonical.db rebuild, #0269).

A mined head gesture, drawn once per seed in the planner (A005) and carried on the
FigurationSpec as a ``GestureCell``, is TILED -- shape AND coupled rhythm -- to fill
each bar from that bar's chord anchor, and the descending-fifths grid transposes it bar to
bar: one invariant cell over travelling harmony. A supporting chord-tone voice sounds one
imperfect consonance per strong beat below (or above) the figure. The carrier-swap is owned
by ``spec.lead_role`` via the shared register-role frame (finding #0072): the figure runs
HIGH over a slow support (soprano-led) or LOW under one (bass-led), so voice 0 stays above
voice 1 (L004) whichever leads.

This module is the SPAN ORCHESTRATOR every spun family shares (A007) -- it walks the bars,
and each family hands it only its own second voice, called once per bar with the shared
``SecondVoiceRequest`` (spun_request, which owns that contract). The other pieces
it drives live next door: the seat (spun_seat), one bar's figure
(spun_bar), the per-bar figure note-making (spun_cell /
spun_rosalia) and the held support
(spun_support). Determinism (A005): every pitch is a function of the drawn cell
and the grid -- no RNG; the born-in-compass seat reserves the cell's reach both ways and the
single-exit range guard is the net.
"""

from fractions import Fraction

from common.domain import (
    FigurationSpec,
    HarmonicGrid,
    Note,
    Scoring,
)
from common.range_guard import assert_in_range
from emission.emit import spell_and_emit
from register.skeleton import key_pos_midi
from common import voice_layout
from register.span_frame import SpanRoles, span_roles
from realizer.spun_bar import _bar_fig_notes
from realizer.spun_carry import (
    EMPTY_SPUN_CARRY,
    SpunCarry,
    bar_spun_carry,
)
from realizer.spun_cell import RawNote
from realizer.spun_request import SecondVoice, SecondVoiceRequest
from realizer.spun_seat import _bar_bases
from register.seat_window import cell_reach
from realizer.spun_support import spin_bar_support
from realizer.spun_vertical import quality_tone_pcs
from theory.grid_harmony import slot_at
from theory.metre import strong_beat_onsets_in_range
from tracer import NULL_TRACER, Tracer

def _bar_opens_on_root(
    *, span_opens_on_root: bool, fig_base: int, prior_fig_close: "int | None",
    pos_midi, max_leap: int,
) -> bool:
    """Whether THIS bar's figure opens on the root -- a locked parallel-6th span's root-opening
    (#0329), BOUNDED BY PLAYABILITY.

    A parallel span opens its figure on the root so the 6th-below shadow spells a first-inversion
    6th and the ROOT sounds. But the seated root is compass-forced (`octave_seats` may admit a
    single octave), so where it is forced LOW and the previous bar's figure closed HIGH, a
    root-opening first note can exceed the instrument's physical leap (seed 1 b24: the Dm root at
    D4 against a b23 close of E6 -- 26 semitones past the harpsichord's 24). There the figure keeps
    the ordinary THIRD-opening: it is playable, and the root being physically unreachable from the
    prior close, a first-inversion opening is the best the two voices can state -- the residual is
    the prior span's register reach, a separate finding, not this seam's to force. The seat already
    gates the whole cell by compass this same way; this gates the opening TONE by leap. With no
    predecessor (the piece's first spun bar) there is no leap to exceed, so the root-opening stands."""
    if not span_opens_on_root or prior_fig_close is None:
        return span_opens_on_root
    return abs(pos_midi(fig_base) - prior_fig_close) <= max_leap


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
    opens_on_root: bool = False,
) -> list[Note]:
    """Render one spun span: the drawn cell tiled per chord in the figure voice, over a
    SECOND voice the caller supplies -- the held strong-beat support (spun_gesture) or the
    moving peer counter-line (spun_dialogue). Everything except the second voice (seating,
    rotation, carrier-swap by ``spec.lead_role``, spelling, range guard) is shared here.

    The figure's register comes from the PLAN: ``_bar_bases`` seats each bar at the per-bar target
    the planner laid down (``planner.figure_register_trajectory``), absolute-bar indexed, so the
    register is continuous across bar AND span seams by construction. An ``elaborate`` span used to
    get that continuity from a post-hoc proximity re-octave instead (``_thread_bar_octave``, finding
    0175); that is deleted -- it broke L025 and, measured, manufactured seam leaps of its own.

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
    up, down = cell_reach(cell.intervals)
    fig_inst = scoring.assignments[roles.fig_voice]
    sup_inst = scoring.assignments[roles.walk_voice]
    raw: dict[int, list[RawNote]] = {roles.fig_voice: [], roles.walk_voice: []}
    prev_sup_pos: int | None = None
    # The seam context handed to each bar's second voice: the previous SPAN's close at the first
    # bar, then this span's own previous BAR (finding 0177). Empty off the elaborate path.
    seam: SpunCarry = carry if spec.elaborate else EMPTY_SPUN_CARRY
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        slot = slot_at(grid=harmonic_grid, onset=bar_start)
        fig_base, sup_base = _bar_bases(
            slot=slot, spec=spec, bar=bar, roles=roles, frame_key=frame_key, fig_inst=fig_inst,
            sup_inst=sup_inst, up=up, down=down,
        )
        prior_fig: tuple[Note, ...] = seam.tail(voice=roles.fig_voice)
        bar_open_root: bool = _bar_opens_on_root(
            span_opens_on_root=opens_on_root, fig_base=fig_base,
            prior_fig_close=prior_fig[-1].pitch if prior_fig else None,
            pos_midi=pos_midi, max_leap=fig_inst.physical_max_leap,
        )
        fig_notes = _bar_fig_notes(
            spec=spec, cell=cell, fig_base=fig_base, up=up, down=down, fig_inst=fig_inst,
            bar=bar, bar_start=bar_start, bar_end=bar_end, metre=metre, pos_midi=pos_midi,
            figure_is_bass=not roles.fig_is_upper, slot=slot, opens_on_root=bar_open_root,
        )
        raw[roles.fig_voice].extend(fig_notes)
        # The support seats against the figure's PLANNED register, which is now the register
        # that actually sounds -- nothing re-octaves the bar after the fact -- so its
        # imperfect-consonance/parallel checks are against the emitted notes (L004).
        # The applied-dominant leading-tone exclusion is device_schedule-only (elaborate), so a
        # non-elaborate span (wtc_prelude / prelude_arch) keeps its byte-identical support.
        sup_notes, prev_sup_pos = second_voice(SecondVoiceRequest(
            fig_notes=fig_notes, base_pos=sup_base, fig_is_upper=roles.fig_is_upper,
            bar_start=bar_start, bar_end=bar_end, metre=metre,
            inst_low=sup_inst.sounding_low, inst_high=sup_inst.sounding_high,
            prev_pos=prev_sup_pos, pos_midi=pos_midi,
            raised_pcs=slot.raised_natural_pcs if spec.elaborate else frozenset(),
            quality_pcs=(quality_tone_pcs(chord_pcs=slot.chord_pcs, root_pc=slot.root_pc)
                         if spec.elaborate else frozenset()),
            prev_fig=seam.tail(voice=roles.fig_voice),
            prev_sup=seam.tail(voice=roles.walk_voice),
            max_leap=sup_inst.physical_max_leap,
        ))
        raw[roles.walk_voice].extend(sup_notes)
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


def _strong_beat_support(req: SecondVoiceRequest) -> tuple[list[RawNote], int]:
    """The spun_gesture second voice: a held chord tone per strong beat (the drone)."""
    return spin_bar_support(
        fig_notes=req.fig_notes, sup_base_pos=req.base_pos, fig_is_upper=req.fig_is_upper,
        strong_onsets=strong_beat_onsets_in_range(
            start=req.bar_start, end=req.bar_end, metre=req.metre),
        bar_end=req.bar_end, inst_low=req.inst_low, inst_high=req.inst_high,
        prev_pos=req.prev_pos, pos_midi=req.pos_midi, raised_pcs=req.raised_pcs,
        prev_fig=req.prev_fig, prev_sup=req.prev_sup, max_leap=req.max_leap)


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
