"""Realise a static two-voice episode rep by DIVISION OF LABOUR (finding 0314).

A static (non-modulating) two-voice invention episode over a moving half-bar harmony cannot
STATE that harmony from a single running scale subject -- one running voice moving by seconds
never sounds a triad, so the tiling cell leaves each slot's third silent (chord_not_stated).
Bach's device (BWV 779 b12-14) is division of labour: one voice ARPEGGIATES the local chord
(spelling root/third/fifth as a broken figure) while the other runs the SUBJECT as a scale, the
two roles trading hand-to-hand each bar.

This realises exactly that. The CARRIER is a chord-outlining arpeggio re-rooted onto every
half-bar slot of `ctx.harmonic_grid` (`diminish._arpeggio_line`), so it states each slot's chord
BY CONSTRUCTION -- the piece checker's `check_chord_stated` reads the same grid, so the fault
clears at the source (note/grid agreement), with NO change to the checker or the grid-blind seat
gate. The SUPPORT keeps the subject present. Which voice carries alternates by BAR PARITY (the
deterministic per-bar exchange). Candidates are seat-certified and seam-cleared by the SAME
machinery the certified-exchange path uses (`rank_seated` + `_clears_seams` + `clears_cross_rep`);
the first that survives is seated. None when none survives -- the caller falls through to the
existing joint path (the additive net), never a degrade (L030).
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicGrid, Note
from counterpoint.arpeggiate import (
    _ARPEGGIO_PATTERNS,
    _COMPOUND_PATTERNS,
    arpeggio_dovetail_candidates,
)
from counterpoint.certify_slice import SliceVoice
from counterpoint.duration_window import CORPUS_NOTE_VALUE_SHARE, default_window
from counterpoint.episode_exchange import rank_seated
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
from episode.render_repetition_boundary import _cross_rep_boundary
from episode.render_repetition_frame import _RepFrame, _RepSlice
from episode.render_types import _EpisodeContext, _RepetitionOutput
from theory.grid_harmony import natural_scale_pcs, slot_at
from theory.harmony import realise_statement_voices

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


def _fit_octave(
    voice: SliceVoice, rng: tuple[int, int], key: str, metre: tuple[int, int],
) -> SliceVoice:
    """*voice* with its anchor octave shifted by whole octaves so its realised MIDI best fits the
    voice compass *rng*, PREFERRING the built anchor when it already fits (so a static episode whose
    arpeggio already sits in range is byte-identical -- no shift). A whole-octave anchor shift moves
    every note by exactly 12 semitones (a diatonic octave), preserving the figure's contour and pitch
    classes: this is register PLACEMENT of the figure (which octave the arpeggio sits in for the
    carrying voice -- the choice a modulating descending sequence forces, where the fixed opening
    octave overshoots the compass), not a repair. A candidate that still does not fit is left as
    built and rejected downstream by `seat_faults`/`rank_seated` -- no degrade (L030)."""
    degrees, durs, pls, anchor = voice
    lo, hi = rng
    notes = realise_statement_voices(voices=[voice], key=key, metre=metre)
    midis: list[int] = [n.pitch for n in notes]
    vmin, vmax = min(midis), max(midis)
    shift: int = 0
    while vmax + shift * 12 > hi and vmin + (shift - 1) * 12 >= lo:  # too high: drop an octave
        shift -= 1
    while vmin + shift * 12 < lo and vmax + (shift + 1) * 12 <= hi:  # too low: raise an octave
        shift += 1
    return (degrees, durs, pls, anchor + shift)


def _arpeggio_candidate_pairs(
    *, ctx: _EpisodeContext, frame: _RepFrame, sl: _RepSlice, r: int, compound: bool = False,
) -> tuple[list[tuple[SliceVoice, SliceVoice]], list[tuple[SliceVoice, SliceVoice]]] | None:
    """The two candidate tiers (primary sequenced-support, fallback root-support) for this rep, or
    None when the rep's grid span carries a non-diatonic (borrowed) root the arpeggio cannot spell --
    then the caller falls through to the existing paths (decided, not defaulted). EVERY candidate
    voice is octave-fitted to its carrying voice's compass (`_fit_octave`): a rep already in range is
    fitted to a no-op, while one whose chords overshoot the fixed opening octave -- a modulating
    descending rep, OR a wide static subject (#0314) -- is placed in the octave that seats, so the
    whole episode arpeggiates consistently instead of half-seating and half-falling-through to the
    non-chord-stating exchange (the patchy character-switch, finding 0314)."""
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

    lead_oct: int = ctx.spec.opening_octave[frame.leader_voice]
    foll_oct: int = ctx.spec.opening_octave[frame.follower_voice]
    # Per-bar role exchange (BWV 779 b13-14): the leader carries the arpeggio on even bars, the
    # follower on odd (start // bar_length is a same-unit coordinate conversion, a bar index). A
    # dominant-PREP rep is the b12 case -- the bass has already been swapped to the follower to
    # hold its pedal, so the arpeggio always rides the LEADER (top) there, never the pedal voice.
    # A MODULATING episode is a single DESCENDING line, not a hand-to-hand antiphon: swapping the
    # carrier mid-descent reads as a character-break and vaults the follower an octave to grab the
    # next chord (the bar-24 pinch, finding 0314). So the leader carries the arpeggio throughout a
    # modulating episode -- one continuous descending arc, the smooth support always below it.
    arpeggiate_leader: bool = (
        frame.is_prep_rep
        or ctx.spec.transposition_interval != 0
        or int(start // ctx.bar_length) % 2 == 0
    )
    subject: SliceVoice = (list(sl.upper_deg_t), list(sl.upper_dur), list(sl.upper_pls_t), lead_oct)
    primary, fallback = arpeggio_dovetail_candidates(
        subject, span, default_window(), CORPUS_NOTE_VALUE_SHARE,
        _slice_token(frame=frame, sl=sl, key=ctx.key), _ARPEGGIO_VARIANTS,
        chord_at=_chord_at, start_onset=start, lead_oct=lead_oct, foll_oct=foll_oct,
        arpeggiate_leader=arpeggiate_leader, rep_index=r,
        # Device E (S3.3b): a compound episode swaps the compact broken-triad carrier for the wide
        # two-band compound-melody shapes; the seat machinery below is identical (both are chord-tone
        # carriers). Off compound -> the arpeggio patterns, byte-identical.
        carrier_patterns=_COMPOUND_PATTERNS if compound else _ARPEGGIO_PATTERNS,
    )
    # Octave-fit EVERY rep's candidate pool to its carrying voice's compass. This was formerly
    # MODULATING-only (`transposition_interval != 0`): a static rep was assumed already in range,
    # and fitting it was avoided because a re-placed variant could outscore the built one AND CROSS.
    # Crossing is now forbidden by construction (the pair-solve veto + clears_crossing, L004/#0318),
    # so that fear is void -- and the assumption is FALSE for a WIDE static subject (an ambitus of a
    # 7th, e.g. prize_Am_985_00): its arpeggio overshoots the fixed opening octave, seating every
    # candidate OUT of `range` so `rank_seated` rejects them all and the chord goes unstated, the
    # non-chord-stating exchange path taking over (#0314). Fitting seats a static rep's arpeggio in
    # range too, so the chord-stating path fires; a rep already in range is fitted to a no-op.
    # `_voice_ranges` is keyed by ROLE POSITION (0 = leader line, 1 = follower line), the same
    # convention `rank_seated`/`seat_faults` realise the pair under (subject -> voice 0, cs -> voice
    # 1). A pair here is (leader_line, follower_line), so index [0]/[1] -- NOT frame.leader_voice,
    # the physical voice number, which would swap the compasses on an exchanged rep.
    ranges: dict[int, tuple[int, int]] = _voice_ranges(ctx=ctx, frame=frame)

    def _fit_pair(pair: tuple[SliceVoice, SliceVoice]) -> tuple[SliceVoice, SliceVoice]:
        lead_line, foll_line = pair
        return (
            _fit_octave(lead_line, ranges[0], ctx.key, ctx.metre),
            _fit_octave(foll_line, ranges[1], ctx.key, ctx.metre),
        )

    return [_fit_pair(p) for p in primary], [_fit_pair(p) for p in fallback]


def _certified_arpeggio_output(
    *, ctx: _EpisodeContext, frame: _RepFrame, sl: _RepSlice, r: int,
    prev_close: _Vertical | None, prev_exchange_sig: tuple | None,
    prior_notes: list[Note], compound: bool = False,
) -> _RepetitionOutput | None:
    """Seat the best chord-outlining arpeggio/held-support pair for this rep, clean at its seated
    register and in context, or None to fall through. The carrier states the moving grid chord by
    construction; which voice carries is fixed by bar parity (the per-bar exchange). *compound*
    (Device E, S3.3b) swaps the compact arpeggio carrier for the wide two-band compound-melody
    carrier -- same seat machinery, so a compound rep that cannot seat recedes to the plain arpeggio
    (a clean chord-stating texture, not a degrade -- L030)."""
    tiers: tuple[list[tuple[SliceVoice, SliceVoice]], list[tuple[SliceVoice, SliceVoice]]] | None = (
        _arpeggio_candidate_pairs(ctx=ctx, frame=frame, sl=sl, r=r, compound=compound)
    )
    if tiers is None:
        return None
    ranges: dict[int, tuple[int, int]] = _voice_ranges(ctx=ctx, frame=frame)
    boundary = _cross_rep_boundary(ctx=ctx, frame=frame, sl=sl)
    base_cross_rep: int = cross_rep_fault_count(notes=prior_notes, metre=ctx.metre)
    # Seat the developing PRIMARY tier if it survives; else the chord-stating FALLBACK tier (which
    # keeps the carrier's chord statement); else None -> the joint path. Each tier is ranked on its
    # own so the objective never picks the fallback over a clean sequence.
    for tier in tiers:
        for seated in rank_seated(tier, ctx.key, ctx.metre, ranges):
            sig: tuple = _sig(seated.subject, seated.cs)
            if sig == prev_exchange_sig:
                continue
            result = _seat(subject=seated.subject, cs=seated.cs, frame=frame)
            if not _clears_seams(result=result, ctx=ctx, frame=frame, sl=sl, prev_close=prev_close):
                continue
            if not (
                clears_cross_rep(
                    result=result, frame=frame, ctx=ctx, boundary=boundary,
                    prior_notes=prior_notes, base_count=base_cross_rep)
                and clears_crossing(result=result, frame=frame, ctx=ctx)
                and clears_unison(result=result, frame=frame, ctx=ctx)
            ):
                continue
            return _RepetitionOutput(
                result=result, leader_voice=frame.leader_voice, advance=ctx.statement_span,
                exchange_sig=sig,
            )
    return None
