"""The spun_dialogue figuration family: the spun cell as a lead figure over a MOVING
peer counter-line -- genuine two-voice dialogue, not a soloist over a held drone.

The two-voice dialogue texture used by the device-schedule spin policy (operator 2026-07-13),
grounded in the real Bach 2-part inventions (docs/Tier3_Design/dialogue_texture_grounding.md):
the LEAD voice tiles the drawn cell per chord exactly as spun_gesture does, but the second
voice is no longer one held chord tone per strong beat -- it MOVES at a DRAWN density (the
per-piece peer:figure onset ratio mined from Bach's two-voice bars, peer_rhythm_grammar.md) as
a consonant, non-crossing, contrary-motion counter-line, so the two voices run near the
corpus's own density relationship instead of a 16-vs-2 figure-over-drone. The carrier-swap
(``spec.lead_role``) still trades which voice leads, so across the piece BOTH voices take
turns running the figure -- the invention's dialogue of peers.

Everything except the second voice is shared with spun_gesture via ``render_spun_span``
(A007): the seating, the cell tiling, the rotation arch, the carrier-swap register frame,
the spelling and the range guard. Only the counter-line differs. The peer is the span's WALK voice,
so it reads the walk voice's planned lane for each chord window it renders (S1.0 C14) -- required
since S1.1a, when prelude_arch, the last lane-less spinner of this family, joined the register plan
(prelude_voices.md S10). Determinism (A005): every pitch is a pure function of the drawn cell, the
grid and the plan; no render-time RNG.
"""
from collections.abc import Mapping
from fractions import Fraction

from common import voice_layout
from common.domain import FigurationSpec, HarmonicGrid, Scoring
from common.domain_lane import WindowLane
from realizer.spun_carry import EMPTY_SPUN_CARRY, SpunCarry
from realizer.spun_cell import RawNote
from realizer.spun_gesture import render_spun_span
from realizer.spun_peer import peer_onsets_in_bar, spin_bar_peer
from realizer.spun_request import SecondVoice, SecondVoiceRequest, SpunSpanRender
from register.span_frame import span_roles
from tracer import NULL_TRACER, Tracer


def _make_moving_peer(
    *, patterns: tuple[tuple[int, ...], ...], rates: tuple[float, ...],
    lanes: Mapping[tuple[int, int], WindowLane],
    handover_bars: frozenset[int] = frozenset(), targets: tuple[int, ...] = (),
) -> SecondVoice:
    """Bind this piece's DRAWN peer grammar into the moving-peer callback: the per-bar stochastic
    slot draw, the metre's slot rates, the hand-over bars, and the piece-wide figure register
    targets -- all resolved in the planner and read off the FigurationSpec (A009). The grammar is
    the same for every bar of the piece, so it is captured once here rather than threaded through
    the per-window `SecondVoiceRequest` (shared with the three held-support families); the bar
    arrives per-call in the request's `bar_span` and indexes `patterns`.

    *lanes* is REQUIRED: the walk voice's lanes, (bar, window index) -> lane, which the peer (the walk
    voice) reads per chord window. Every spun span carries them since S1.1a (prelude_voices.md S10), so
    there is no lane-less peer to build."""

    def _moving_peer(req: SecondVoiceRequest) -> tuple[list[RawNote], int]:
        """One chord window's moving peer -- the whole bar, or one half of a half-bar-clock bar
        (`_window_onsets`). ``req.fig_notes`` is this window's figure, already seated; the
        peer's onset count is bounded by it (`peer_onsets_in_bar`), so the accompaniment can
        never out-move the melody, and the metre marks which peer onsets are strong beats
        (chord-tone-consonant) vs weak (passing tones).

        ``raised_pcs`` (a chromaticised chord's leading tone) IS read and EXCLUDED, like the
        sustained drone's (operator ear 2026-08-13, planner_authority.md S12.7): "a moving peer
        may pass through the leading tone" was refuted when the peer sustained its
        contrary-motion PEAK on one (bar 10's C#6) -- an arrival, not a pass-through. ``prev_fig``
        is unread: every live parallel_perfect of finding 0177 sits in a HELD-support span."""
        # The bar is 1-based; bar_start = (bar-1)*bar_length, so bar-1 indexes the draw. A bar
        # past the drawn schedule (never in a well-formed piece) falls back to an empty pattern
        # -- the peer then sounds only the mandatory strong-beat accents. The rhythm is drawn
        # per BAR, so it is read off `bar_span`; the request's own bounds are the chord WINDOW.
        bar_start, bar_end = req.bar_span
        bar_index: int = int(bar_start / (bar_end - bar_start))
        pattern: tuple[int, ...] = patterns[bar_index] if bar_index < len(patterns) else ()
        # #0333 Part 2: on a HAND-OVER bar the peer (which BECOMES the figure next bar) leads its
        # final onset toward that bar's PLANNED figure entry -- the register it will itself take.
        # The target is read from `register_targets` where it already lives (never copied, A007);
        # `handover_bars` (stamped on the peer grammar, register.span_frame.handover_bars) says
        # WHERE. Off a hand-over bar `approach_midi` stays None and the peer is byte-identical.
        entry_bar: int = bar_index + 2  # the 1-based bar AFTER this one
        approach_midi: int | None = None
        if (bar_index + 1) in handover_bars and req.bar_end == bar_end:
            assert entry_bar - 1 < len(targets), (
                f"hand-over bar {bar_index + 1}'s entry bar {entry_bar} has no planned figure "
                f"target: register_targets spans {len(targets)} bars. handover_bars only marks a "
                f"bar whose adjacent successor spun span exists, so its entry IS planned -- fix the "
                f"stamp (span_frame.handover_bars / stamp_figure_register), never default here.")
            approach_midi = targets[entry_bar - 1]
        # The SCRIPTED walk window (register_authority_specs.md S13.7): the peer prefers the bounds of
        # its window's LANE (S1.0 C14: the bar's window, at a split bar's later window too) -- a ranked
        # key, not a hard bound, the parallel veto still escapes it -- so the moving line stays in the
        # planned register. Every rendered window has one since S1.1a (the seat refuses one without).
        lane: WindowLane | None = lanes.get((bar_index + 1, req.window_index))
        assert lane is not None, (
            f"bar {bar_index + 1} window {req.window_index}: the moving peer (the walk voice) has no lane for "
            f"the chord window it renders. Every spun window is laned since S1.1a -- fix the lane stamp "
            f"(attach_register_plan) and the genre's `register_slice:`, never rank the peer without its window.")
        return spin_bar_peer(
            fig_notes=req.fig_notes, peer_base_pos=req.base_pos, fig_is_upper=req.fig_is_upper,
            peer_onsets=_window_onsets(req=req, pattern=pattern, rates=rates),
            bar_end=req.bar_end, metre=req.metre, inst_low=req.inst_low, inst_high=req.inst_high,
            prev_pos=req.prev_pos, pos_midi=req.pos_midi, root_pin=req.root_pin,
            raised_pcs=req.raised_pcs, quality_pcs=req.quality_pcs,
            approach_midi=approach_midi, window=(lane.lo, lane.hi),
            # A window opening INSIDE the bar: its first onset is a line onset onto the new chord, not a
            # second downbeat (prelude_break_plan.md S5.3 B3 refit (f)).
            change_pcs=req.chord_pcs if req.bar_start != bar_start else frozenset())

    return _moving_peer


def _window_onsets(
    *, req: SecondVoiceRequest, pattern: tuple[int, ...], rates: tuple[float, ...],
) -> list[Fraction]:
    """The peer's onsets in the request's chord window. A whole bar is `peer_onsets_in_bar`
    exactly. A window of a split bar (prelude_break_plan.md S5.3 B3) keeps the bar's drawn slots
    that fall inside it, bounds them by the window's own figure, and always attacks the window's
    start: the new chord is struck where it begins, by a line onset onto one of its tones (the B3
    refit: no root obligation there, never a tritone into it)."""
    bar_start, bar_end = req.bar_span
    if (req.bar_start, req.bar_end) == (bar_start, bar_end):
        return peer_onsets_in_bar(
            bar_start=bar_start, bar_end=bar_end, metre=req.metre,
            fig_notes=req.fig_notes, pattern=pattern, rates=rates)
    slot_length: Fraction = (bar_end - bar_start) / len(rates)   # the profile's grid spans the bar
    inside: tuple[int, ...] = tuple(
        slot for slot in pattern if req.bar_start <= bar_start + slot * slot_length < req.bar_end)
    drawn: list[Fraction] = peer_onsets_in_bar(
        bar_start=bar_start, bar_end=bar_end, metre=req.metre,
        fig_notes=req.fig_notes, pattern=inside, rates=rates)
    return sorted({o for o in drawn if req.bar_start <= o < req.bar_end} | {req.bar_start})


def _render_spun_dialogue_span(
    *,
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    seed_pos: int | None,
    tracer: Tracer = NULL_TRACER,
    spun_carry: SpunCarry = EMPTY_SPUN_CARRY,
) -> SpunSpanRender:
    """Render one dialogue span: the cell-tiled lead over a moving peer counter-line whose
    rhythm is the piece's DRAWN peer grammar (stamped by the planner, A005)."""
    assert spec.peer_grammar is not None, (
        f"a spun_dialogue span at bar {spec.start_bar} carries no peer grammar; the planner must "
        f"draw and stamp it (peer_rhythm_source.stamp_peer_grammar). An unstamped dialogue span "
        f"means the executor ran without its planner draw -- fix the planner, never default here.")
    return render_spun_span(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre, harmonic_grid=harmonic_grid,
        second_voice=_make_moving_peer(
            patterns=spec.peer_grammar.patterns, rates=spec.peer_grammar.rates,
            handover_bars=spec.peer_grammar.handover_bars,
            targets=spec.gait_variant.register_targets if spec.gait_variant is not None else (),
            lanes=_walk_lanes(spec=spec, scoring=scoring)),
        seed_pos=seed_pos, label="SpunDialogue", tracer=tracer, carry=spun_carry)


def _walk_lanes(*, spec: FigurationSpec, scoring: Scoring) -> Mapping[tuple[int, int], WindowLane]:
    """The span's walk voice's lanes -- the peer IS the walk voice. Every spun span is stamped since S1.1a
    (prelude_voices.md S10), so a span with no lane door, or none for its walk voice, is refused."""
    gv = spec.gait_variant
    assert gv is not None and gv.lanes is not None, (
        f"the spun_dialogue span at bar {spec.start_bar} carries "
        f"{'no gait variant' if gv is None else 'no lane door (lanes None)'}: its moving peer has no planned "
        f"window. The genre declares `register_slice:` so the planner draws its frame, and attach_register_plan "
        f"stamps the lanes -- never render the peer lane-less.")
    walk = span_roles(spec=spec, layout=voice_layout.from_scoring(scoring=scoring)).walk_voice
    assert walk in gv.lanes, (
        f"the spun_dialogue span at bar {spec.start_bar}: the lane door holds voices {sorted(gv.lanes)} but not "
        f"its walk voice v{walk} -- the lane stamp (attach_register_plan) covers every spun bar's walk voice; "
        f"fix the stamp.")
    return gv.lanes[walk]
