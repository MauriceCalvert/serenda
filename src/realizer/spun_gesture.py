"""The spun_gesture figuration family: the prelude-arch's invariant cell spun through
travelling harmony (the WTC 846-family SPIN / HEAD, WTC 846 prelude family, authored; source dossier retired in the canonical.db rebuild, #0269).

A mined head gesture, drawn once per seed in the planner (A005) and carried on the
FigurationSpec as a ``GestureCell``, is TILED -- shape AND coupled rhythm -- to fill
each bar from that bar's chord anchor, and the descending-fifths grid transposes it bar to
bar: one invariant cell over travelling harmony. A supporting chord-tone voice sounds one
imperfect consonance per strong beat below (or above) the figure. The carrier-swap is owned
by ``spec.lead_part`` via the shared register-role frame (finding #0072): the figure runs
HIGH over a slow support (soprano-led) or LOW under one (bass-led), so voice 0 stays above
voice 1 (L004) whichever leads.

This module is the SPAN ORCHESTRATOR every spun family shares (A007) -- it walks the bars,
and each family hands it only its own second voice, called once per bar with the shared
``SecondVoiceRequest`` (spun_request, which owns that contract). The other pieces
it drives live next door: the seat (register.support_seat), one bar's figure
(spun_bar), the per-bar figure note-making (spun_cell /
spun_rosalia) and the held support
(spun_support). Determinism (A005): every pitch is a function of the drawn cell
and the grid -- no RNG; the born-in-compass seat reserves the cell's reach both ways and the
single-exit range guard is the net.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.domain import (
    FigurationSpec,
    GestureCell,
    HarmonicGrid,
    HarmonicSlot,
    Instrument,
    Note,
    Scoring,
)
from common.range_guard import assert_in_range
from emission.emit import spell_and_emit
from register.skeleton import key_pos_midi
from common import voice_layout
from register.span_frame import SpanRoles, texture_roles
from realizer.spun_bar import _bar_fig_notes
from realizer.seam_carry import SeamCarry, window_close
from register.chord_window import ChordWindow, bar_windows
from realizer.spun_cell import RawNote
from realizer.spun_request import (
    SecondVoice,
    SecondVoiceRequest,
    SpunSpanRender,
    window_root_pin,
    window_strikes,
)
from register.seat_window import cell_reach
from register.skeleton import PosMidi
from register.support_seat import figure_seat, pair_seats
from realizer.spun_support import spin_bar_support
from theory.chord_spelling import quality_tone_pcs
from tracer import NULL_TRACER, Tracer


@dataclass(frozen=True)
class _SpanFrame:
    """A spun span's per-span invariants, built once so the window loop stays small (M008)."""
    spec: FigurationSpec
    cell: GestureCell
    roles: SpanRoles
    pos_midi: PosMidi
    up: int
    down: int
    fig_inst: Instrument
    sup_inst: Instrument
    metre: tuple[int, int]
    opens_on_root: bool
    second_voice: SecondVoice | None     # None: the walk voice is TACET (a D.solo, S1.4 B1) -- the runner alone


def render_spun_span(
    *,
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    second_voice: SecondVoice | None,
    seed_pos: int | None,
    label: str,
    carry: SeamCarry,
    tracer: Tracer = NULL_TRACER,
    opens_on_root: bool = False,
) -> SpunSpanRender:
    """Render one spun span: the drawn cell tiled per chord in the figure voice, over a
    SECOND voice the caller supplies -- the held strong-beat support (spun_gesture) or the
    moving peer counter-line (spun_dialogue). Everything except the second voice (seating,
    rotation, carrier-swap by ``spec.lead_part``, spelling, range guard) is shared here.

    The figure's register comes from the PLAN: ``pair_seats`` seats each bar at the per-bar target
    the planner laid down (``planner.figure_register_trajectory``), absolute-bar indexed, so the
    register is continuous across bar AND span seams by construction. An ``elaborate`` span used to
    get that continuity from a post-hoc proximity re-octave instead (``_thread_bar_octave``, finding
    0175); that is deleted -- it broke L025 and, measured, manufactured seam leaps of its own.

    ``carry`` is REQUIRED (L031): the PREVIOUS span's closing notes per voice (finding 0177), as a spun
    span reads them (`realizer.seam_carry.spun_prior`: EMPTY at the piece's start and after a span with
    no spun cell). Every spun span threads it window to window (`seam_carry.window_close`), handing each
    window's second voice the previous WINDOW's closing pair -- the previous SPAN's at the first -- so the
    shared D013 authority sees the vertical pair that straddles the boundary. It is a companion semantic,
    not runner elaboration, so it reads no Form flag (prelude_voices.md S10 S1.1b); nor do the raised-pc
    exclusion and the quality want below.

    The loop walks each bar's CHORD WINDOWS (`register.chord_window.bar_windows`): one per bar wherever the
    harmony holds the bar -- every bar of a bar-clock piece, which therefore renders exactly as it
    did -- and two where the half-bar clock changes chord at the half (prelude_break_plan.md S5.3
    B3). Each window seats its own chord and calls the second voice on it; a statement that opens in a
    window opens on its chord, and the tail of one that began in an earlier window is re-fitted onto
    it strand by strand (`spun_bar`, the B3 refit), never the first chord run on.

    ``second_voice`` is REQUIRED, and None is a decision, not a default (L031): the span's walk voice is
    TACET -- a D.solo's non-runner, seated T by the texture plan (S1.4 B1; `realize_spun_delegate` decides
    it). The runner is then seated and spun ALONE: `_seat` takes the figure half of the pair seat
    (`figure_seat`) without reading a lane, and `_spin_window` builds no second voice. The figure reads
    nothing of the second voice, so its RAW notes are the paired render's runner; the empty walk line is
    inert in the joint spelling (`spell_lines` reads notes only), which therefore spells the runner as the
    pair did wherever the pair's second voice sounded no natural of a raised pitch class
    (`realize_spun_delegate` says where that holds).

    ``seed_pos`` is REQUIRED, and None is a decision, not a default (L031): the second voice's diatonic position,
    in this span's key, that its FIRST chord window reads as ``prev_pos`` -- the companion seed the span-render loop
    computed (`realizer.companion_state`, prelude_voices.md S10 S1.5a) -- or None at an unseeded span start, which
    HEAD's own start is and every start stays until S1.5a is wired (B). A span with no second voice takes none:
    nothing threads into a T span (S1.4). The span returns its notes and each sounding voice's CLOSE
    (`SpunSpanRender`): the figure's last raw pitch and the second voice's last threaded position read through the
    span's key -- natural pitches, never the spelled ones -- which the loop threads on (the runner alone closes its
    runner only)."""
    assert second_voice is not None or seed_pos is None, (
        f"{label} span at bar {spec.start_bar} renders no second voice (its walk is TACET, S1.4 B1) but was handed "
        f"a companion seed at position {seed_pos}: nothing threads into a T span (S1.4) -- the companion thread "
        f"declines a runner-alone span (realizer.companion_state), so a seed here is a caller defect")
    assert spec.spun_cell is not None, (
        f"{label} span carries no cell -- the planner must draw the mined gesture and "
        "carry it on the FigurationSpec (A005); an empty cell means the executor ran "
        "without its planner draw. Fix the planner."
    )
    assert spec.root_pin is not None, (
        f"{label} span at bar {spec.start_bar} carries no root-pin rule -- the planner must stamp "
        f"one on EVERY spun span (planner.root_pin.stamp_root_pins, whose family table must name "
        f"this family). An unstamped span would silently owe no root statement, which is a "
        f"degrade, not a default (#0381, L030). Fix the planner's table, never default here."
    )
    layout: voice_layout.VoiceLayout = voice_layout.from_scoring(scoring=scoring)
    assert len(carry.voices) == layout.voice_count, (
        f"{label} span at bar {spec.start_bar} was handed a seam carry of {len(carry.voices)} voices for a "
        f"{layout.voice_count}-voice scoring: build it for the piece's voices (realizer.seam_carry)")
    roles: SpanRoles = texture_roles(spec=spec)
    up, down = cell_reach(spec.spun_cell.intervals)
    frame: _SpanFrame = _SpanFrame(
        spec=spec, cell=spec.spun_cell, roles=roles, pos_midi=key_pos_midi(spec.from_key),
        up=up, down=down, fig_inst=scoring.assignments[roles.fig_voice],
        sup_inst=scoring.assignments[roles.walk_voice], metre=metre,
        opens_on_root=opens_on_root, second_voice=second_voice)
    # A key per SEATED part (nvoice_parts.md A9), the runner's and the principal's first; a part the render does
    # not yet voice (a secondary, from T1) keeps an empty line.
    raw: dict[int, list[RawNote]] = {part: [] for part in dict.fromkeys(
        (roles.fig_voice, roles.walk_voice, *(s.part for s in spec.texture.seats)))}
    prev_sup_pos: int | None = seed_pos
    # The seam context handed to each window's second voice: the previous SPAN's close at the first
    # window, then this span's own previous WINDOW (finding 0177).
    seam: SeamCarry = carry
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        windows: tuple[ChordWindow, ...] = bar_windows(
            bar=bar, bar_length=bar_length, grid=harmonic_grid)
        for w, window in enumerate(windows):
            fig_notes, sup_notes, prev_sup_pos = _spin_window(
                frame=frame, bar=bar, bar_length=bar_length, w=w, windows=windows,
                prev_sup_pos=prev_sup_pos, seam=seam)
            raw[roles.fig_voice].extend(fig_notes)
            raw[roles.walk_voice].extend(sup_notes)
            seam = window_close(
                fig_notes=fig_notes, fig_voice=roles.fig_voice,
                sup_notes=sup_notes, sup_voice=roles.walk_voice, voice_count=layout.voice_count)
    tracer.trace_decision(
        f"L2s {label} bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} in "
        f"{spec.from_key}: cell {spec.spun_cell.intervals} ({_part_word(scoring, roles.fig_voice)}-led figure "
        f"v{roles.fig_voice} " + (f"alone (v{roles.walk_voice} tacet))" if second_voice is None
                                  else f"over v{roles.walk_voice})")
    )
    notes: list[Note] = spell_and_emit(raw=raw, harmonic_grid=harmonic_grid)
    assert_in_range(
        notes=notes, scoring=scoring,
        where=f"{label} bars {spec.start_bar}-{spec.start_bar + spec.bars - 1}",
    )
    # The closes (SpunSpanRender): the figure's last raw pitch, and the second voice's last threaded position read
    # through the span's key -- none where the walk is TACET, whose position stays the (asserted None) seed.
    assert raw[roles.fig_voice], (
        f"{label} span at bar {spec.start_bar} spun no figure note: every chord window tiles its cell (`spun_bar`), "
        f"so an empty figure is a render defect -- and the span would have no close to hand on")
    fig_close: int = max(raw[roles.fig_voice], key=lambda n: n[0])[2]
    closes: dict[int, int] = ({roles.fig_voice: fig_close} if prev_sup_pos is None else
                              {roles.fig_voice: fig_close, roles.walk_voice: frame.pos_midi(prev_sup_pos)})
    return SpunSpanRender(notes=notes, closes=closes)


def _part_word(scoring: Scoring, voice: int) -> str:
    """The formation's word for the part on *voice* (a part index IS its voice): what the L2s line names the
    figure's part by."""
    assert scoring.formation is not None, (
        "a spun span names its figure's part by the piece's formation, but this scoring carries none; score the "
        "piece from its formation binding (driver_scoring.scoring_from_formation)")
    return scoring.formation.label_of(voice)


def _spin_window(
    *, frame: _SpanFrame, bar: int, bar_length: Fraction, w: int,
    windows: tuple[ChordWindow, ...], prev_sup_pos: "int | None", seam: SeamCarry,
) -> tuple[list[RawNote], list[RawNote], int | None]:
    """Chord window *w* of the bar: seat its chord, spin the figure over it, and call the second voice on it.
    A whole-bar window takes the bar-clock path exactly (the figure's ``window`` is then None). The
    bar's EARLIER windows go to the figure with their seats, where a statement crossing into this one
    began (the B3 refit). A span with no second voice (its walk TACET, S1.4 B1) returns the figure
    alone, right after it is spun, and the support position stays unthreaded."""
    window: ChordWindow = windows[w]
    spec, roles, slot = frame.spec, frame.roles, window.slot
    bar_start: Fraction = (bar - 1) * bar_length
    bar_end: Fraction = bar * bar_length
    whole: bool = (window.win_start, window.win_end) == (bar_start, bar_end)
    fig_base, sup_base = _seat(frame=frame, bar=bar, slot=slot, w=w)
    fig_notes: list[RawNote] = _bar_fig_notes(
        spec=spec, cell=frame.cell, fig_base=fig_base, up=frame.up, down=frame.down,
        fig_inst=frame.fig_inst, bar=bar, bar_start=bar_start, bar_end=bar_end,
        metre=frame.metre, pos_midi=frame.pos_midi, figure_is_bass=not roles.fig_is_upper,
        slot=slot, opens_on_root=frame.opens_on_root,
        window=None if whole else (window.win_start, window.win_end),
        earlier=tuple((win, _seat(frame=frame, bar=bar, slot=win.slot, w=i)[0])
                      for i, win in enumerate(windows) if win.win_end <= window.win_start),
    )
    if frame.second_voice is None:
        return fig_notes, [], prev_sup_pos
    # The support seats against the figure's PLANNED register, which is now the register that
    # actually sounds -- nothing re-octaves the bar after the fact -- so its imperfect-consonance/
    # parallel checks are against the emitted notes (L004). The applied-dominant leading-tone
    # exclusion and the quality want hold on every spun Form (S1.1b): `elaborate` is runner
    # elaboration only (the relief bars, the snap, the weave).
    sup_notes, sup_pos = frame.second_voice(SecondVoiceRequest(
        fig_notes=fig_notes, base_pos=sup_base, fig_is_upper=roles.fig_is_upper,
        bar_start=window.win_start, bar_end=window.win_end, bar_span=(bar_start, bar_end), window_index=w,
        metre=frame.metre, inst_low=frame.sup_inst.sounding_low,
        inst_high=frame.sup_inst.sounding_high, prev_pos=prev_sup_pos, pos_midi=frame.pos_midi,
        raised_pcs=slot.raised_natural_pcs,
        quality_pcs=quality_tone_pcs(chord_pcs=slot.chord_pcs, root_pc=slot.root_pc),
        chord_pcs=slot.chord_pcs,
        # The PLANNED root statement for this window's second voice (#0381): the planner stamped
        # the family's rule on the span, and this is the one place it becomes a pin. The families
        # read it; none of them re-derives which voice owes the root or on which onset.
        root_pin=window_root_pin(
            rule=spec.root_pin, slot=slot, second_voice=roles.walk_voice,
            win_start=window.win_start, bar_start=bar_start, metre=frame.metre),
        prev_fig=seam.tail(voice=roles.fig_voice),
        prev_sup=seam.tail(voice=roles.walk_voice),
    ))
    return fig_notes, sup_notes, sup_pos


def _seat(*, frame: _SpanFrame, bar: int, slot: HarmonicSlot, w: int) -> tuple[int, int | None]:
    """The (figure, support) diatonic seats of *slot*'s chord, chord window *w* of *bar*
    (`register.support_seat.pair_seats`). With no second voice (the walk TACET, S1.4 B1) the figure's
    seat alone -- `figure_seat`, the pair seat's figure half -- and no support: no lane is read."""
    if frame.second_voice is None:
        return figure_seat(slot=slot, spec=frame.spec, bar=bar, roles=frame.roles, frame_key=frame.spec.from_key,
                           fig_inst=frame.fig_inst, up=frame.up, down=frame.down), None
    return pair_seats(
        slot=slot, spec=frame.spec, bar=bar, w=w, roles=frame.roles, frame_key=frame.spec.from_key,
        fig_inst=frame.fig_inst, sup_inst=frame.sup_inst, up=frame.up, down=frame.down,
    )


def _strong_beat_support(req: SecondVoiceRequest) -> tuple[list[RawNote], int]:
    """The spun_gesture second voice: a held chord tone per strong beat (the drone), and at the
    start of a chord window that begins off one (`window_strikes`)."""
    return spin_bar_support(
        fig_notes=req.fig_notes, sup_base_pos=req.base_pos, fig_is_upper=req.fig_is_upper,
        strong_onsets=window_strikes(req),
        bar_end=req.bar_end, inst_low=req.inst_low, inst_high=req.inst_high,
        prev_pos=req.prev_pos, pos_midi=req.pos_midi, root_pin=req.root_pin,
        raised_pcs=req.raised_pcs, prev_fig=req.prev_fig, prev_sup=req.prev_sup)


def _render_spun_gesture_span(
    *,
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    seed_pos: int | None,
    carry: SeamCarry,
    tracer: Tracer = NULL_TRACER,
) -> SpunSpanRender:
    """Render one HEAD/SPIN span: the drawn cell tiled per chord over an imperfect
    strong-beat support, carrier-swapped by ``spec.lead_part`` (the shipped prelude_arch
    texture; byte-unchanged). ``seed_pos`` is the support's companion seed (`render_spun_span`)."""
    return render_spun_span(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre, harmonic_grid=harmonic_grid,
        second_voice=_strong_beat_support, seed_pos=seed_pos, label="SpunGesture", tracer=tracer,
        carry=carry)
