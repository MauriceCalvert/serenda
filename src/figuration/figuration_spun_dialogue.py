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
from figuration.figuration_spun_carry import EMPTY_SPUN_CARRY, SpunCarry
from figuration.figuration_spun_cell import RawNote
from figuration.figuration_spun_gesture import render_spun_span
from figuration.figuration_spun_peer import peer_onsets_in_bar, spin_bar_peer
from tracer import NULL_TRACER, Tracer


def _moving_peer(
    *, fig_notes: list[RawNote], base_pos: int, fig_is_upper: bool, bar_start: Fraction,
    bar_end: Fraction, metre: tuple[int, int], inst_low: int, inst_high: int,
    prev_pos: int | None, pos_midi, raised_pcs: frozenset[int] = frozenset(),
    prev_fig: tuple[Note, ...] = (), prev_sup: tuple[Note, ...] = (),
    max_leap: int | None = None,
) -> tuple[list[RawNote], int]:
    """The spun_dialogue second voice: a moving 8th-note peer counter-line; the metre marks
    which peer onsets are strong beats (chord-tone-consonant) vs weak (passing tones). ``raised_pcs``
    (the applied-dominant leading tone) is accepted for the shared second-voice contract but not
    consumed here -- a moving peer may pass through the leading tone (the speller raises it in step),
    unlike the sustained drone which must not hold it. ``prev_fig`` / ``prev_sup`` (the seam carry)
    are likewise accepted for the shared contract and not consumed: every live parallel_perfect of
    finding 0177 sits in a HELD-support span, and seeding the peer's veto would change the dialogue
    texture with no measured fault to answer for (an ear-gated change, unauditioned).

    ``max_leap`` is accepted for the shared contract and not consumed: the peer's candidate window
    is already bounded to a 6th from its previous note (``_PEER_MAX_STEP``), so it cannot reach an
    unplayable interval the way the held support can."""
    return spin_bar_peer(
        fig_notes=fig_notes, peer_base_pos=base_pos, fig_is_upper=fig_is_upper,
        peer_onsets=peer_onsets_in_bar(bar_start=bar_start, bar_end=bar_end),
        bar_end=bar_end, metre=metre, inst_low=inst_low, inst_high=inst_high,
        prev_pos=prev_pos, pos_midi=pos_midi)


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
