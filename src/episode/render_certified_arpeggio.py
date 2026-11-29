"""Realise a static two-voice episode rep by DIVISION OF LABOUR (finding 0314).

A static (non-modulating) two-voice invention episode over a moving half-bar harmony cannot
STATE that harmony from a single running scale subject -- one running voice moving by seconds
never sounds a triad, so the tiling cell leaves each slot's third silent (chord_not_stated).
Bach's device (BWV 779 b12-14) is division of labour: one voice ARPEGGIATES the local chord
(spelling root/third/fifth as a broken figure) while the other runs the SUBJECT as a scale, the
two roles trading hand-to-hand each bar.

This realises exactly that. The CARRIER is a chord-outlining arpeggio voicing every half-bar slot
of `ctx.harmonic_grid` inside the voice's register band (`counterpoint.arpeggiate._arpeggio_line`;
the band's frame is `render_carrier_frame.register_frame`), so it states each slot's chord BY CONSTRUCTION -- the piece checker's `check_chord_stated` reads the same grid, so the fault
clears at the source (note/grid agreement), with NO change to the checker or the grid-blind seat
gate. The SUPPORT keeps the subject present. Which voice carries alternates by BAR PARITY (the
deterministic per-bar exchange). Candidates are seat-certified and ranked by the SAME machinery
the certified-exchange path uses (`rank_seated`, the hard `clears_cross_rep`, and the warning
faults of `render_certified_rank.priced_faults`, among them the rep seams); the first adding no
fault is seated. When none is clean the caller falls through to the existing joint path (the
additive net), and the fewest-fault candidate seats only where that path would refuse the piece.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction

from common.domain import HarmonicGrid, Note
from counterpoint.arpeggiate import (
    _ARPEGGIO_PATTERNS,
    _COMPOUND_PATTERNS,
    arpeggio_dovetail_candidates,
)
from counterpoint.arpeggio_alteration import raise_stating_first, slot_alteration_at
from counterpoint.certify_slice import SliceVoice
from counterpoint.duration_window import CORPUS_NOTE_VALUE_SHARE, default_window
from counterpoint.episode_exchange import SeatedExchange, rank_seated_refusing
from episode.render_carrier_frame import carrier_is_leader, register_frame
from episode.render_certified_context import (
    clears_cross_rep, cross_rep_fault_count,
)
from episode.render_certified_rank import Missed, Priced, better, priced_faults
from episode.render_certified_seams import _Vertical
from episode.render_certified_exchange import (
    _seat,
    _sig,
    _slice_token,
    _voice_ranges,
)
from episode.render_grids_pitch import octave_carry
from episode.render_refusal import CarrierDecline
from episode.render_repetition_boundary import _cross_rep_boundary
from episode.render_repetition_frame import _RepFrame, _RepSlice
from episode.render_root_pin import carrier_root_owed
from episode.render_types import _EpisodeContext, _RepetitionOutput
from theory.grid_harmony import natural_scale_pcs, slot_at
from theory.harmony import nearest_diatonic_pos

# Arpeggio candidate count per rep: the broken-triad shapes rank_seated + the cross-rep boundary
# check choose among. All four start on the ROOT so a short rep always states it; adding shapes
# that open on the third/fifth regressed chord-statement (rank_seated is grid-blind, cannot prefer
# a root-stating figure), so the set stays root-anchored.
_ARPEGGIO_VARIANTS: int = 4

def _all_slots_diatonic(
    grid: HarmonicGrid, scale: tuple[int, ...], start: Fraction, end: Fraction,
    *, whole_chord: bool,
) -> bool:
    """Every grid slot the window [start, end) touches is spellable in the frame scale. A
    borrowed/secondary root has no plain scale degree to arpeggiate from, so the arpeggio path does
    not apply there (the caller falls through) -- decided, not defaulted.

    *whole_chord* gates the STRICTNESS. The carrier spells each slot's triad in ONE frame key
    (`ctx.key`); when the episode does not modulate that key IS every slot's key, so the root being
    diatonic suffices (a diatonic root's frame-scale third/fifth is the chord). A MODULATING episode
    spells its TO-key slots in the FROM key: harmless when the two share a scale (Am/C), but a Dm->C
    episode would spell the C-major V (G-B-D) as G-Bb-D and fabricate an unwarranted_chromatic (the
    seat gate is single-key-blind, TWO_VOICE_NON_ERROR_KINDS). So a modulating rep requires the whole
    `chord_pcs` to lie in the frame scale -- a slot the frame key cannot spell falls through."""
    scale_set: frozenset[int] = frozenset(scale)
    onset: Fraction = start
    while onset < end:
        slot = slot_at(grid=grid, onset=onset)
        if not (slot.chord_pcs <= scale_set if whole_chord else slot.root_pc in scale_set):
            return False
        onset = slot.end
    return True


def _voice_near(
    *, ctx: _EpisodeContext, voice: int, voice_frame: tuple[int, int], r: int,
    prev_close: _Vertical | None,
) -> int | None:
    """*voice*'s previous close as a pitch level in *voice_frame*: the previous rep's closing pitch
    in the voice (its own last note, `closing_vertical`) after the first rep, the voice's own arrival
    pitch at the first rep -- the same endpoint the frame reads, never the episode's planned pair's
    (lead and follower) common seam vertical that `prev_close` holds at r == 0. None when the voice has sounded nothing yet. The
    continuity the carrier's member voicing and the support cell's octave choice read."""
    midi: int | None = (
        prev_close[voice] if r > 0 and prev_close is not None and voice in prev_close
        else ctx.arrival.get(voice)
    )
    if midi is None:
        return None
    base: int = voice_frame[0] * 7 + (voice_frame[1] - 1)
    return nearest_diatonic_pos(target_midi=midi, root_pc=ctx.root_pc, scale=ctx.scale) - base


def _arpeggio_candidate_pairs(
    *, ctx: _EpisodeContext, frame: _RepFrame, sl: _RepSlice, r: int, compound: bool = False,
    prev_close: _Vertical | None = None,
) -> tuple[list[tuple[SliceVoice, SliceVoice]], list[tuple[SliceVoice, SliceVoice]]] | None:
    """The two candidate tiers (primary sequenced-support, fallback root-support) for this rep, or
    None when the rep's grid span carries a non-diatonic (borrowed) root the arpeggio cannot spell --
    then the caller falls through to the existing paths (decided, not defaulted). Each voice's lines are
    built in its REGISTER FRAME (`register_frame`: the one-octave band around the voice's seam-
    interpolated register, held inside its compass), so the whole episode arpeggiates consistently
    instead of half-seating and half-falling-through to the non-chord-stating exchange (the patchy
    character-switch, finding 0314); `_voice_ranges` still gates `range` at the seat."""
    grid: HarmonicGrid = ctx.harmonic_grid
    span: Fraction = ctx.statement_span
    start: Fraction = frame.rep_onset
    scale: tuple[int, ...] = natural_scale_pcs(key=ctx.key)
    # A modulating episode spells its to-key slots in the from key, so it needs the whole chord (not
    # just the root) to be frame-diatonic or it fabricates a chromatic (seed 1007 Dm->C: G-B-D -> G-Bb-D).
    if not _all_slots_diatonic(
        grid=grid, scale=scale, start=start, end=start + span,
        whole_chord=ctx.spec.transposition_interval != 0,
    ):
        return None

    def _chord_at(onset: Fraction) -> tuple[int, Fraction]:
        slot = slot_at(grid=grid, onset=onset)
        return scale.index(slot.root_pc) + 1, slot.start

    lead_frame: tuple[int, int] = register_frame(ctx=ctx, voice=frame.leader_voice, frame=frame)
    foll_frame: tuple[int, int] = register_frame(ctx=ctx, voice=frame.follower_voice, frame=frame)
    arpeggiate_leader: bool = carrier_is_leader(ctx=ctx, frame=frame)
    subject: SliceVoice = (
        list(sl.upper_deg_t), list(sl.upper_dur), list(sl.upper_pls_t),
        ctx.spec.opening_octave[frame.leader_voice]
        + octave_carry(degree=sl.upper_deg[0], steps=sl.trans),
    )
    arp_voice, arp_frame = (
        (frame.leader_voice, lead_frame) if arpeggiate_leader else (frame.follower_voice, foll_frame))
    supp_voice, supp_frame = (
        (frame.follower_voice, foll_frame) if arpeggiate_leader else (frame.leader_voice, lead_frame))
    primary, fallback = arpeggio_dovetail_candidates(
        subject, span, default_window(), CORPUS_NOTE_VALUE_SHARE,
        _slice_token(frame=frame, sl=sl, key=ctx.key), _ARPEGGIO_VARIANTS,
        chord_at=_chord_at, start_onset=start, lead_frame=lead_frame, foll_frame=foll_frame,
        # #0504: the candidates are built in degrees, so a slot raising a natural (a secondary
        # dominant) would be seated as a MINOR chord and certified on notes the renderer never
        # writes. This gives the gate the same delta `counterpoint_spelling.realised_midi` applies.
        alteration_at=slot_alteration_at(grid=grid, scale=scale),
        # The plan's home-chord root rule (2026-09-28): the carrier opens a pinned slot on its root.
        carrier_root_owed=carrier_root_owed(
            rule=ctx.spec.root_pin, grid=grid, voice=arp_voice, metre=ctx.metre),
        arpeggiate_leader=arpeggiate_leader, rep_index=r,
        carrier_near=_voice_near(
            ctx=ctx, voice=arp_voice, voice_frame=arp_frame, r=r, prev_close=prev_close),
        support_near=_voice_near(
            ctx=ctx, voice=supp_voice, voice_frame=supp_frame, r=r, prev_close=prev_close),
        # Device E (S3.3b): a compound episode swaps the compact broken-triad carrier for the wide
        # two-band compound-melody shapes; the seat machinery below is identical (both are chord-tone
        # carriers). Off compound -> the arpeggio patterns, byte-identical.
        carrier_patterns=_COMPOUND_PATTERNS if compound else _ARPEGGIO_PATTERNS,
    )
    return primary, fallback


def _certified_arpeggio_output(
    *, ctx: _EpisodeContext, frame: _RepFrame, sl: _RepSlice, r: int,
    prev_close: _Vertical | None, prev_exchange_sig: tuple | None,
    prior_notes: list[Note], compound: bool = False,
) -> _RepetitionOutput | Missed:
    """Seat the best chord-outlining arpeggio/held-support pair for this rep, clean at its seated
    register and in context, or say why none seated clean, with its fewest-warning candidate
    (`render_certified_rank`), so the caller falls through. The carrier states
    the moving grid chord by construction; which voice carries is fixed by bar parity (the per-bar
    exchange). *compound* (Device E, S3.3b) swaps the compact arpeggio carrier for the wide two-band
    compound-melody carrier -- same seat machinery, so a compound rep that cannot seat recedes to the
    plain arpeggio (a clean chord-stating texture, not a degrade -- L030). The decline counts the
    candidates built and every gate that refused one (D003, #0377); counting selects nothing."""
    tiers: tuple[list[tuple[SliceVoice, SliceVoice]], list[tuple[SliceVoice, SliceVoice]]] | None = (
        _arpeggio_candidate_pairs(
            ctx=ctx, frame=frame, sl=sl, r=r, compound=compound, prev_close=prev_close)
    )
    if tiers is None:
        return Missed(decline=CarrierDecline(path=_path_name(compound=compound), candidates=0, unspellable=True),
                      best=None)
    ranges: dict[int, tuple[int, int]] = _voice_ranges(ctx=ctx, frame=frame)
    boundary = _cross_rep_boundary(ctx=ctx, frame=frame, sl=sl)
    base_cross_rep: int = cross_rep_fault_count(notes=prior_notes, metre=ctx.metre)
    refused: Counter[str] = Counter()
    best: Priced | None = None
    # Seat the developing PRIMARY tier if it survives; else the chord-stating FALLBACK tier (which
    # keeps the carrier's chord statement); else decline -> the joint path. Each tier is ranked on
    # its own so the objective never picks the fallback over a clean sequence.
    # Within each tier, the pairs that sound the slot's raised third (the leading tone over a minor key's
    # dominant) seat before the rest, so a figure too short to state it does not win on rank alone.
    for tier in (sub for whole in tiers for sub in raise_stating_first(whole)):
        seats, seat_refusals = rank_seated_refusing(
            tier, ctx.key, ctx.metre, ranges, interval=None, onset=frame.rep_onset)
        refused.update({f"seat {kind}": count for kind, count in seat_refusals.items()})
        for seated in seats:
            gate: str | None = _refusing_gate(
                seated=seated, ctx=ctx, frame=frame,
                prev_exchange_sig=prev_exchange_sig, boundary=boundary, prior_notes=prior_notes,
                base_cross_rep=base_cross_rep)
            if gate is not None:
                refused[gate] += 1
                continue
            output = _RepetitionOutput(
                result=_seat(subject=seated.subject, cs=seated.cs, frame=frame),
                leader_voice=frame.leader_voice, advance=ctx.statement_span,
                exchange_sig=_sig(seated.subject, seated.cs),
            )
            # The warning faults it adds are a RANK, never a gate (`render_certified_rank`).
            # The carrier states every slot's chord by construction, so the chord is not re-counted.
            faults: tuple[str, ...] | None = priced_faults(
                result=output.result, frame=frame, sl=sl, ctx=ctx, prev_close=prev_close,
                prior_notes=prior_notes, chords=False)
            if faults == ():
                return output
            refused["hard kind" if faults is None else faults[0]] += 1
            if faults is not None:
                best = better(best, Priced(output=output, path=_path_name(compound=compound), faults=faults))
    return Missed(decline=CarrierDecline(
        path=_path_name(compound=compound), candidates=sum(len(tier) for tier in tiers),
        refusals=tuple(refused.most_common())), best=best)


def _path_name(*, compound: bool) -> str:
    """The path's name in a refusal: the Device E compound carrier, or the plain arpeggio."""
    return "compound carrier" if compound else "plain certified arpeggio"


def _refusing_gate(
    *, seated: SeatedExchange, ctx: _EpisodeContext, frame: _RepFrame,
    prev_exchange_sig: tuple | None, boundary: object, prior_notes: list[Note], base_cross_rep: int,
) -> str | None:
    """The first HARD gate a seat-clean candidate fails, or None when it clears them all, short-
    circuit in the selection's order: not a repeat of the previous rep (literal_repeat), no new
    cross-rep masked_resolution / literal_repeat. A parallel into a rep seam, an unlawful hand-over,
    a crossing or unison between one player's hands, a collision or fusion between two players is
    no gate: each is a WARNING kind, ranked (operator ruling 2026-10-07; L004 as amended;
    `render_certified_rank.priced_faults`)."""
    if _sig(seated.subject, seated.cs) == prev_exchange_sig:
        return "repeats the previous rep"
    result = _seat(subject=seated.subject, cs=seated.cs, frame=frame)
    if not clears_cross_rep(
        result=result, frame=frame, ctx=ctx, boundary=boundary, prior_notes=prior_notes,
        base_count=base_cross_rep,
    ):
        return "new cross-rep fault"
    return None
