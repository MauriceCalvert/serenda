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
from counterpoint.arpeggiate import arpeggio_dovetail_candidates
from counterpoint.certify_slice import SliceVoice
from counterpoint.duration_window import CORPUS_NOTE_VALUE_SHARE, default_window
from counterpoint.episode_exchange import rank_seated
from episode.render_certified_context import clears_cross_rep, cross_rep_fault_count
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

# Arpeggio candidate count per rep: the broken-triad shapes rank_seated + the cross-rep boundary
# check choose among. All four start on the ROOT so a short rep always states it; adding shapes
# that open on the third/fifth regressed chord-statement (rank_seated is grid-blind, cannot prefer
# a root-stating figure), so the set stays root-anchored.
_ARPEGGIO_VARIANTS: int = 4


def _all_slots_diatonic(
    grid: HarmonicGrid, scale: tuple[int, ...], start: Fraction, end: Fraction,
) -> bool:
    """Every grid slot the window [start, end) touches is rooted on a diatonic degree of the
    frame. A borrowed/secondary root has no plain scale degree to arpeggiate from, so the
    arpeggio path does not apply there (the caller falls through) -- decided, not defaulted."""
    onset: Fraction = start
    while onset < end:
        slot = slot_at(grid=grid, onset=onset)
        if slot.root_pc not in scale:
            return False
        onset = slot.end
    return True


def _arpeggio_candidate_pairs(
    *, ctx: _EpisodeContext, frame: _RepFrame, sl: _RepSlice, r: int,
) -> tuple[list[tuple[SliceVoice, SliceVoice]], list[tuple[SliceVoice, SliceVoice]]] | None:
    """The two candidate tiers (primary sequenced-support, fallback root-support) for this rep, or
    None when the rep's grid span carries a non-diatonic (borrowed) root the arpeggio cannot spell --
    then the caller falls through to the existing paths (decided, not defaulted)."""
    grid: HarmonicGrid = ctx.harmonic_grid
    span: Fraction = ctx.statement_span
    start: Fraction = frame.rep_onset
    scale: tuple[int, ...] = natural_scale_pcs(key=ctx.key)
    if not _all_slots_diatonic(grid=grid, scale=scale, start=start, end=start + span):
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
    arpeggiate_leader: bool = frame.is_prep_rep or int(start // ctx.bar_length) % 2 == 0
    subject: SliceVoice = (list(sl.upper_deg_t), list(sl.upper_dur), list(sl.upper_pls_t), lead_oct)
    return arpeggio_dovetail_candidates(
        subject, span, default_window(), CORPUS_NOTE_VALUE_SHARE,
        _slice_token(frame=frame, sl=sl, key=ctx.key), _ARPEGGIO_VARIANTS,
        chord_at=_chord_at, start_onset=start, lead_oct=lead_oct, foll_oct=foll_oct,
        arpeggiate_leader=arpeggiate_leader, rep_index=r,
    )


def _certified_arpeggio_output(
    *, ctx: _EpisodeContext, frame: _RepFrame, sl: _RepSlice, r: int,
    prev_close: _Vertical | None, prev_exchange_sig: tuple | None,
    prior_notes: list[Note],
) -> _RepetitionOutput | None:
    """Seat the best chord-outlining arpeggio/held-support pair for this rep, clean at its seated
    register and in context, or None to fall through. The carrier states the moving grid chord by
    construction; which voice carries is fixed by bar parity (the per-bar exchange)."""
    tiers: tuple[list[tuple[SliceVoice, SliceVoice]], list[tuple[SliceVoice, SliceVoice]]] | None = (
        _arpeggio_candidate_pairs(ctx=ctx, frame=frame, sl=sl, r=r)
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
            if not clears_cross_rep(
                result=result, frame=frame, ctx=ctx, boundary=boundary,
                prior_notes=prior_notes, base_count=base_cross_rep,
            ):
                continue
            return _RepetitionOutput(
                result=result, leader_voice=frame.leader_voice, advance=ctx.statement_span,
                exchange_sig=sig,
            )
    return None
