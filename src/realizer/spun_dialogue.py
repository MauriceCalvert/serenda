"""The spun_dialogue figuration family: the spun cell as a lead figure over a MOVING
peer counter-line -- genuine two-voice dialogue, not a soloist over a held drone.

The two-voice dialogue texture used by the device-schedule spin policy (operator 2026-07-13),
grounded in the real Bach 2-part inventions (docs/Tier3_Design/dialogue_texture_grounding.md):
the LEAD voice tiles the drawn cell per chord exactly as spun_gesture does, but the second
voice is no longer one held chord tone per strong beat -- it MOVES at 8th-note currency as
a consonant, non-crossing, contrary-motion counter-line, so the two voices run at near-equal
density and interlock (~50%) instead of a 16-vs-2 figure-over-drone. The carrier-swap
(``spec.lead_role``) still trades which voice leads, so across the piece BOTH voices take
turns running the figure -- the invention's dialogue of peers.

Everything except the second voice is shared with spun_gesture via ``render_spun_span``
(A007): the seating, the cell tiling, the rotation arch, the carrier-swap register frame,
the spelling and the range guard. Only the counter-line differs, so the shipped prelude_arch
(spun_gesture) is byte-unchanged; only the grammar figures route here. Determinism (A005):
every pitch is a pure function of the drawn cell and the grid; no render-time RNG.
"""
from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Note, Scoring
from realizer.spun_carry import EMPTY_SPUN_CARRY, SpunCarry
from realizer.spun_cell import RawNote
from realizer.spun_gesture import render_spun_span
from realizer.spun_peer import peer_onsets_in_bar, spin_bar_peer
from realizer.spun_request import SecondVoiceRequest
from tracer import NULL_TRACER, Tracer


def _moving_peer(req: SecondVoiceRequest) -> tuple[list[RawNote], int]:
    """The spun_dialogue second voice: a moving 8th-note peer counter-line; the metre marks
    which peer onsets are strong beats (chord-tone-consonant) vs weak (passing tones).

    The peer's density is BOUNDED BY THE FIGURE'S (campaign section 5.17, 2026-08-05): the bar's
    figure-note count sets the counter-line's grid, so the accompaniment can never out-move the
    melody it accompanies. ``req.fig_notes`` is this bar's figure, already seated -- the count is
    read from it rather than passed separately, because the two must be the same bar's.

    ``raised_pcs`` (a chromaticised chord's leading tone) IS now read and EXCLUDED, like the
    sustained drone's (operator ear 2026-08-13, planner_authority.md S12.7): the earlier "a moving
    peer may pass through the leading tone" was refuted when the peer sustained its contrary-motion
    PEAK on one (bar 10's C#6) -- an arrival, not a pass-through, and a sustained peer note is
    exposed exactly as the drone is. ``prev_fig`` / ``prev_sup`` (the seam carry) are unread: every live
    parallel_perfect of finding 0177 sits in a HELD-support span, and seeding the peer's veto would
    change the dialogue texture with no measured fault to answer for (an ear-gated change,
    unauditioned). ``max_leap`` is unread because the peer's candidate window is already bounded to
    a 6th from its previous note (``_PEER_MAX_STEP``), so it cannot reach an unplayable interval
    the way the held support can."""
    return spin_bar_peer(
        fig_notes=req.fig_notes, peer_base_pos=req.base_pos, fig_is_upper=req.fig_is_upper,
        peer_onsets=peer_onsets_in_bar(
            bar_start=req.bar_start, bar_end=req.bar_end, metre=req.metre,
            fig_notes=req.fig_notes),
        bar_end=req.bar_end, metre=req.metre, inst_low=req.inst_low, inst_high=req.inst_high,
        prev_pos=req.prev_pos, pos_midi=req.pos_midi, raised_pcs=req.raised_pcs)


def _render_spun_dialogue_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
    spun_carry: SpunCarry = EMPTY_SPUN_CARRY,
) -> list[Note]:
    """Render one dialogue span: the cell-tiled lead over a moving peer counter-line."""
    return render_spun_span(
        spec, scoring, bar_length, metre, harmonic_grid,
        second_voice=_moving_peer, label="SpunDialogue", tracer=tracer,
        carry=spun_carry)
