"""Realise a static two-voice episode rep by DIVISION OF LABOUR (finding 0314).

A static (non-modulating) two-voice invention episode over a moving half-bar harmony cannot
STATE that harmony from a single running scale subject -- one running voice moving by seconds
never sounds a triad, so the tiling cell leaves each slot's third silent (chord_not_stated).
Bach's device (BWV 779 b12-14) is division of labour: one voice ARPEGGIATES the local chord
(spelling root/third/fifth as a broken figure) while the other runs the SUBJECT as a scale, the
two roles trading hand-to-hand each bar.

This realises exactly that. The CARRIER is a chord-outlining arpeggio voicing every half-bar slot
of `ctx.harmonic_grid` inside the voice's register band (`counterpoint.arpeggiate._arpeggio_line`;
the band's frame is `_register_frame` below), so it states each slot's chord BY CONSTRUCTION -- the piece checker's `check_chord_stated` reads the same grid, so the fault
clears at the source (note/grid agreement), with NO change to the checker or the grid-blind seat
gate. The SUPPORT keeps the subject present. Which voice carries alternates by BAR PARITY (the
deterministic per-bar exchange). Candidates are seat-certified and seam-cleared by the SAME
machinery the certified-exchange path uses (`rank_seated` + `_clears_seams` + `clears_cross_rep`);
the first that survives is seated. None when none survives -- the caller falls through to the
existing joint path (the additive net), never a degrade (L030).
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
from counterpoint.arpeggio_alteration import slot_alteration_at
from counterpoint.certify_slice import SliceVoice
from counterpoint.duration_window import CORPUS_NOTE_VALUE_SHARE, default_window
from counterpoint.episode_exchange import SeatedExchange, rank_seated_refusing
from episode.render_certified_context import (
    clears_cross_rep, clears_crossing, clears_unison, cross_rep_fault_count,
)
from episode.render_certified_exchange import (
    _Vertical,
    _clears_seams,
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

# The band's reach in semitones either side of its centre: seven diatonic levels span at most an
# octave, so a centre held this far inside the compass keeps every band note playable.
_BAND_REACH_SEMITONES: int = 6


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


def _interpolated_centre(
    *, arrival: int | None, departure: int | None, planned: int,
    rep_mid: Fraction, episode_len: Fraction, compass: tuple[int, int],
) -> int:
    """The band centre (MIDI) for a rep whose midpoint lies *rep_mid* into an episode of
    *episode_len*: the voice's *arrival* pitch interpolated to its *departure* pitch by that
    fraction (rounded half up), a voice absent from one seam holding the other end, absent from
    both taking *planned*; then held inside *compass* by the band's half-octave reach so every
    note of the band is playable -- the ONE register decision for the carrier (no post-hoc fit)."""
    start: int = arrival if arrival is not None else (departure if departure is not None else planned)
    end: int = departure if departure is not None else start
    centre: int = int(start + (end - start) * rep_mid / episode_len + Fraction(1, 2))  # lawcheck: L028 a register target interpolated between two PLANNED seam pitches by the rep's position in the episode (the free tail's directed-target semantics), same unit both sides
    lo, hi = compass
    return min(max(centre, lo + _BAND_REACH_SEMITONES), hi - _BAND_REACH_SEMITONES)


def _register_frame(*, ctx: _EpisodeContext, voice: int, frame: _RepFrame) -> tuple[int, int]:
    """The (octave, degree) at pitch level 0 for *voice* in this rep -- the centre of the one-octave
    band `counterpoint.arpeggiate` voices every slot's chord in. It is the voice's register at the
    episode's boundaries, interpolated across the episode by the rep's position: from the ARRIVAL
    pitch (the voice's own last PLANNED note before the episode, `ctx.arrival`) to the DEPARTURE
    pitch (its own first planned note in the next stamp, `ctx.departure`). Both are stated by the
    adjacent stamps' own plans and never read back out of the rendered stream (#0518,
    `driver_spans.planned_stamp_pitches`): the plan owns the octave (L025), and a cadence-adjacent
    episode therefore has a departure at all. So the carrier continues in the register the ear
    just heard and lands in the register the next entry opens -- the free tail's directed-toward-
    the-target semantics for the whole episode, and the corpus's: BWV 784 b1-2 voices i then V
    inside one band, BWV 772 b3-4 walks the band with the sequence. A voice absent from one seam
    holds the other end (a static band); absent from both -- no adjacent material in that voice --
    the planned register centre (`spec.register`) is the authority. The endpoints are the voice's
    OWN notes, not the episode's planned pair's (lead and follower) common seam vertical
    (`prev_seam`/`next_seam`, the D013 walk's frame): at a stretto seam the bass's first note is a
    beat before the first common attack, an octave below it. Endpoint-pinned, so drift-free: nothing is threaded from the previous figure.
    The centre is held inside the voice's compass by the band's reach, so the band is playable by
    construction and no octave is re-decided after this (the former `_fit_octave` is gone).

    NOT `spec.opening_octave`: that is the octave the planner chose for the SKELETON's opening
    degree, an octave NUMBER bound to that one degree. Read against a different degree (each slot's
    chord root) it names a pitch anywhere within an octave of the intended register -- degree 5
    sits a fifth above degree 1 on the same ladder -- which was the bar-23 V -> i drop
    (F#5-A#5-C#6 then B4-D5-F#5; bar23_register, 2026-09-02); the same ladder put the bar-13 iii
    figure at G#3, below the bass, so the arpeggio was refused for a unison. And not the episode's
    own register centre alone: that is one number per episode, predecessor-blind (register_
    authority.md), and pinning every episode to it flattens the register's travel and opens cliffs
    where the surrounding entries sit high (Bob, 2026-09-02)."""
    lo, hi = ctx.spec.register[voice]
    inst = ctx.scoring.assignments[voice]
    centre: int = _interpolated_centre(
        arrival=ctx.arrival.get(voice), departure=ctx.departure.get(voice), planned=(lo + hi) // 2,
        rep_mid=(frame.rep_onset + frame.rep_end) / 2 - ctx.episode_onset,
        episode_len=ctx.episode_end - ctx.episode_onset,
        compass=(inst.sounding_low, inst.sounding_high),
    )
    pos: int = nearest_diatonic_pos(target_midi=centre, root_pc=ctx.root_pc, scale=ctx.scale)
    return pos // 7, pos % 7 + 1  # lawcheck: L028 diatonic position -> (octave, 1-based degree), a frame conversion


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
    built in its REGISTER FRAME (`_register_frame`: the one-octave band around the voice's seam-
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

    lead_frame: tuple[int, int] = _register_frame(ctx=ctx, voice=frame.leader_voice, frame=frame)
    foll_frame: tuple[int, int] = _register_frame(ctx=ctx, voice=frame.follower_voice, frame=frame)
    # Per-bar role exchange (BWV 779 b13-14): the leader carries the arpeggio on even bars, the
    # follower on odd (start // bar_length is a same-unit coordinate conversion, a bar index). A
    # dominant-PREP rep is the b12 case -- the bass has already been swapped to the follower to
    # hold its pedal, so the arpeggio always rides the LEADER (top) there, never the pedal voice.
    # A MODULATING episode is a single DESCENDING line, not a hand-to-hand antiphon: swapping the
    # carrier mid-descent reads as a character-break and vaults the follower an octave to grab the
    # next chord (the bar-24 pinch, finding 0314). So the leader carries the arpeggio throughout a
    # modulating episode -- one continuous descending arc, the smooth support always below it. A
    # same-key SEQUENCE panel keeps its roles too (W6 section 3.1): its unit repeats at a fixed
    # interval, and a role exchange every bar would make each voice's cell recur only every two.
    arpeggiate_leader: bool = (
        frame.is_prep_rep
        or ctx.spec.transposition_interval != 0 or ctx.spec.sequence_step != 0
        or int(start // ctx.bar_length) % 2 == 0
    )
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
) -> _RepetitionOutput | CarrierDecline:
    """Seat the best chord-outlining arpeggio/held-support pair for this rep, clean at its seated
    register and in context, or say why none seated so the caller falls through. The carrier states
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
        return CarrierDecline(path=_path_name(compound=compound), candidates=0, unspellable=True)
    ranges: dict[int, tuple[int, int]] = _voice_ranges(ctx=ctx, frame=frame)
    boundary = _cross_rep_boundary(ctx=ctx, frame=frame, sl=sl)
    base_cross_rep: int = cross_rep_fault_count(notes=prior_notes, metre=ctx.metre)
    refused: Counter[str] = Counter()
    # Seat the developing PRIMARY tier if it survives; else the chord-stating FALLBACK tier (which
    # keeps the carrier's chord statement); else decline -> the joint path. Each tier is ranked on
    # its own so the objective never picks the fallback over a clean sequence.
    for tier in tiers:
        seats, seat_refusals = rank_seated_refusing(
            tier, ctx.key, ctx.metre, ranges, interval=None, onset=frame.rep_onset)
        refused.update({f"seat {kind}": count for kind, count in seat_refusals.items()})
        for seated in seats:
            gate: str | None = _refusing_gate(
                seated=seated, ctx=ctx, frame=frame, sl=sl, prev_close=prev_close,
                prev_exchange_sig=prev_exchange_sig, boundary=boundary, prior_notes=prior_notes,
                base_cross_rep=base_cross_rep)
            if gate is not None:
                refused[gate] += 1
                continue
            return _RepetitionOutput(
                result=_seat(subject=seated.subject, cs=seated.cs, frame=frame),
                leader_voice=frame.leader_voice, advance=ctx.statement_span,
                exchange_sig=_sig(seated.subject, seated.cs),
            )
    return CarrierDecline(
        path=_path_name(compound=compound), candidates=sum(len(tier) for tier in tiers),
        refusals=tuple(refused.most_common()))


def _path_name(*, compound: bool) -> str:
    """The path's name in a refusal: the Device E compound carrier, or the plain arpeggio."""
    return "compound carrier" if compound else "plain certified arpeggio"


def _refusing_gate(
    *, seated: SeatedExchange, ctx: _EpisodeContext, frame: _RepFrame, sl: _RepSlice,
    prev_close: _Vertical | None, prev_exchange_sig: tuple | None, boundary: object,
    prior_notes: list[Note], base_cross_rep: int,
) -> str | None:
    """The first in-context gate a seat-clean candidate fails, or None when it clears them all. The
    gates run in the selection's order and short-circuit as it does: not a repeat of the previous
    rep, no parallel into either rep seam, no new cross-rep masked_resolution / literal_repeat, no
    voice crossing, no unison."""
    if _sig(seated.subject, seated.cs) == prev_exchange_sig:
        return "repeats the previous rep"
    result = _seat(subject=seated.subject, cs=seated.cs, frame=frame)
    if not _clears_seams(result=result, ctx=ctx, frame=frame, sl=sl, prev_close=prev_close):
        return "parallel into a rep seam"
    if not clears_cross_rep(
        result=result, frame=frame, ctx=ctx, boundary=boundary, prior_notes=prior_notes,
        base_count=base_cross_rep,
    ):
        return "new cross-rep fault"
    if not clears_crossing(result=result, frame=frame, ctx=ctx):
        return "voice crossing"
    if not clears_unison(result=result, frame=frame, ctx=ctx):
        return "voice unison"
    return None
