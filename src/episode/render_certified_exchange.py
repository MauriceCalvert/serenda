"""Deploy a CERTIFIED voice exchange at an episode's exchange rep (design S15 step 2).

At the exchange rep the engine already swaps the lead voice (the subject moves to
the other register -- a double-counterpoint attempt) and re-seats it with the
APPROXIMATE joint solve. This seats it with CERTIFIED double counterpoint instead:
the per-rep fragment is DIMINISHED (design S16) into figured lines that fill the whole
rep span -- structural pitches on their onsets, gaps and tail filled by stepwise
passing/neighbour motion, so the trade FLOWS like the surround rather than dropping a
sparse skeleton and a rest -- then seated in its OWN registers (S16.1): the subject in
the leader voice and the CS in the follower voice, each at its own opening octave (the
joint-solve register contract). An octave trade uses the repetition frame's resolved anchors
for the swapped lines. counterpoint.episode_exchange
re-certifies every figured variant AT THAT SEATED REGISTER -- parallels / dissonance /
exposed second / masked resolution plus range / literal_repeat on the
concrete MIDI -- and ranks fewest beat octaves first (W4: counted on the pair it will seat,
at the rep's own beat phase), then by the realised objective; invertibility is what keeps
the swap clean at either voice's register.

S15 step 3 -- widening this to develop EVERY non-prep rep (the machinery is voice-agnostic
and already seats plain statements when the frame does not swap the lead) -- is HELD on a
measured finding: the certified OUTPUT is the same clean music the joint solve seats, but
certify_slice judges each fragment POSITION-BLIND (in isolation), so a boundary vertical that
is legal in the finished piece reads as an unprepared dissonance and the seat is refused. The
true fix is position-faithful certification, plus a subject-selection signal for the ~3 reps
genuinely undevelopable by both engines (counterpoint_solver_legal_set.md S18).

certify_slice certifies each fragment IN ISOLATION; the exchange changes the
follower's seam pitches, so a candidate is also vetoed against BOTH rep seams (the
previous rep's close, the next rep's open -- `_cross_rep_boundary`, the same forward
boundary the joint solve honours) so it never completes a parallel across a boundary.
Candidates are tried in that rank order; the first that certifies clean AND clears
both seams is seated (no solver, no organum). A gate whose fault the checker files as a
WARNING ranks instead of dropping (`render_certified_rank`, operator ruling 2026-10-07):
when no candidate is clean the path returns `Missed` with its fewest-fault candidate, so
the caller falls through to the existing joint-solve path and seats that candidate only
where the joint solve would refuse the piece.
"""
from __future__ import annotations

from collections.abc import Iterator
from fractions import Fraction

from common.domain import Note
from counterpoint.certify_slice import SliceVoice
from counterpoint.diminish import dovetail_candidates
from counterpoint.duration_window import (
    CORPUS_NOTE_VALUE_SHARE,
    CS_NOTE_VALUE_SHARE,
    default_window,
)
from counterpoint.episode_exchange import rank_seated
from episode.render_grids_pitch import octave_carry
from episode.render_exchange_interval import exchange_cs_options
from episode.render_certified_context import (
    clears_compass, clears_cross_rep, cross_rep_fault_count,
)
from episode.render_certified_rank import Missed, Priced, priced_faults, seat_or_miss
from episode.render_certified_seams import _Vertical
from episode.render_refusal import EXCHANGE_DECLINED
from episode.render_repetition_boundary import _cross_rep_boundary
from episode.render_repetition_frame import _RepFrame, _RepSlice
from episode.render_types import RepetitionResult, _EpisodeContext, _RepetitionOutput


# Full diminutions per line, beyond the minimal tail-fill; the objective picks the flow.
_OCTAVE_EXCHANGE: int = 8
_DIMINUTION_VARIANTS: int = 4


def _positions(
    durations: tuple[Fraction, ...], start: Fraction,
) -> tuple[tuple[Fraction, Fraction], ...]:
    """The (onset, duration) attack grid for a line's rhythm, in ABSOLUTE movement
    onsets from *start* (the finaliser reads the grid onset directly)."""
    onset: Fraction = start
    out: list[tuple[Fraction, Fraction]] = []
    for d in durations:
        out.append((onset, d))
        onset += d
    return tuple(out)


def _seat(*, subject: SliceVoice, cs: SliceVoice, frame: _RepFrame) -> RepetitionResult:
    """Seat the exchange at its OWN registers (design S16.1, matching the joint-solve
    contract `_finalise_repetition`): the subject in the leader voice, the CS in the
    follower voice, EACH at its own opening octave -- the anchor the variant already
    carries. No abstract lift, so neither voice leaves its compass (killing the D6-bass
    seam register jump the lift produced on leader-voice-0 exchanges)."""
    # Positional, not a 4-way unpack: a SliceVoice carries an OPTIONAL fifth element, its
    # per-note alterations (#0504, `theory.harmony_realise.realise_statement_voices`). That is a
    # fact the seat GATE needs; the rendered surface takes its raise from the slot downstream, so
    # RepetitionResult neither needs nor carries it.
    subj_deg, subj_dur, subj_pls, subj_oct = subject[0], subject[1], subject[2], subject[3]
    cs_deg, cs_dur, cs_pls, cs_oct = cs[0], cs[1], cs[2], cs[3]
    return RepetitionResult(
        upper_degrees=tuple(subj_deg), upper_pitch_levels=tuple(subj_pls),
        lower_degrees=tuple(cs_deg), lower_pitch_levels=tuple(cs_pls),
        upper_grid=_positions(tuple(subj_dur), frame.rep_onset),
        lower_grid=_positions(tuple(cs_dur), frame.rep_onset),
        onset_offset=frame.rep_onset, total_cost=0.0,
        upper_opening_degree=subj_deg[0], upper_opening_octave=subj_oct,
        lower_opening_degree=cs_deg[0], lower_opening_octave=cs_oct,
    )


def _slice_token(*, frame: _RepFrame, sl: _RepSlice, key: str) -> str:
    """A stable-hash token from the rep's own (seed-varying) coordinates -- the fragment
    degrees / pitch-levels / rung and its onset -- so the diminution draw is byte-reproducible
    per seed yet differs per rep and per seed (A005: determinism in the executor)."""
    return (
        f"{key}|{frame.rep_onset}|{sl.upper_deg_t}|{sl.upper_pls_t}"
        f"|{sl.lower_deg_t}|{sl.lower_pls_t}"
    )


def _voice_ranges(*, ctx: _EpisodeContext, frame: _RepFrame) -> dict[int, tuple[int, int]]:
    """The seated slice's per-index compass: index 0 = subject (leader voice), index 1 = CS
    (follower voice), each the actuator's sounding range -- so `seat_faults` gates `range`."""
    lead = ctx.scoring.assignments[frame.leader_voice]
    foll = ctx.scoring.assignments[frame.follower_voice]
    return {0: (lead.sounding_low, lead.sounding_high),
            1: (foll.sounding_low, foll.sounding_high)}


def _sig(subject: SliceVoice, cs: SliceVoice) -> tuple:
    """The seated pair's content signature (both lines' degrees / pitch-levels / durations, and
    their ALTERATIONS): two consecutive exchange reps with the same signature realise identical
    pitches -- the cross-rep literal_repeat the dedup refuses (design S16.1). A slot's raise
    changes the pitch a degree sounds (#0504), so two reps alike but for it are NOT a literal
    repeat and the alterations join the signature."""
    s_deg, s_dur, s_pls = subject[0], subject[1], subject[2]
    c_deg, c_dur, c_pls = cs[0], cs[1], cs[2]
    return (tuple(s_deg), tuple(s_pls), tuple(s_dur), tuple(c_deg), tuple(c_pls), tuple(c_dur),
            tuple(subject[4]) if len(subject) > 4 else (),
            tuple(cs[4]) if len(cs) > 4 else ())


def _certified_exchange_output(
    *, ctx: _EpisodeContext, frame: _RepFrame, sl: _RepSlice,
    prev_close: _Vertical | None, prev_exchange_sig: tuple | None,
    prior_notes: list[Note],
) -> _RepetitionOutput | Missed:
    """Seat the best certified development (plain statement or voice exchange) in its OWN
    registers, clean THERE and in CONTEXT, or say it seated nothing clean (`Missed`, carrying its
    fewest-warning candidate, `render_certified_rank`) so the caller falls through. The per-rep fragment
    (`sl.*_deg_t`, varying by rung) is figured into DOVETAILED pairs (design S16.3): one voice
    CARRIES a running diminution while the other SUPPORTS its structural line -- so the trade
    FLOWS AND the two figured lines never both attack a 16th at once. Each pair is seated with the
    subject in the leader voice and the CS in the follower voice, each at its own opening octave
    (S16.1), and certified at that seated register (`rank_seated`, by the PIECE's own error
    standard -- S18). A candidate is REFUSED only where it (a) is IDENTICAL to the previous
    exchange rep (a literal_repeat), (b) introduces a new cross-rep masked_resolution or
    literal_repeat against the reps already placed and the forward seam (design S18b) -- the two
    hard faults the isolated seat gate is blind to (a leap-resolution undercut across the boundary;
    a support cell looped across a dense non-modulating bar) -- (c) sounds outside a voice's compass
    as the grid will spell it (`clears_compass`, L003: the seat gate judges the one-key spelling, so
    a ceiling degree a slot raises passed at 89 and sounded 90), or (d) crosses the two voices. The
    rest are WARNING kinds, RANKED (operator ruling 2026-10-07, `render_certified_rank.priced_faults`):
    a parallel into either rep seam or an unlawful hand-over into the next stamp
    (`render_certified_seams`), a covered half-bar slot whose chord it leaves unstated
    (`unstated_slots`: `rank_seated` is blind to the episode grid, so a clean development can leave
    a moving slot's root or third silent; finding 0314 / thin-two-part), a unison, a part fault
    between two players. The first candidate adding none seats, so the ranking reorders the SAME
    candidate set to a carrier-role / diminution variant that breaks the loop or states the harmony
    rather than degrading the seat; when none adds none the caller falls through to the joint solve
    and seats the fewest-fault candidate only where that solve would refuse the piece."""
    window = default_window()
    span: Fraction = ctx.statement_span
    token: str = _slice_token(frame=frame, sl=sl, key=ctx.key)
    # Each line at its voice's own opening octave, carried by the octave its transposed opening
    # degree wraps into, so a sequence steps on instead of falling back (W6 section 3.3).
    lead_oct: int = ctx.spec.opening_octave[frame.leader_voice] + octave_carry(
        degree=sl.upper_deg[0], steps=sl.trans)
    foll_oct: int = ctx.spec.opening_octave[frame.follower_voice] + octave_carry(
        degree=sl.lower_deg[0], steps=sl.trans)
    # An octave trade uses the two swapped lines in the register frame
    # already resolved for this repetition by the episode planner.
    if ctx.spec.exchange_interval == _OCTAVE_EXCHANGE and frame.leader_voice != ctx.spec.lead_voice:
        lead_oct, foll_oct = sl.leader_anchor_oct, sl.follower_anchor_oct
    pairs: list[tuple[SliceVoice, SliceVoice]] = dovetail_candidates(
        (list(sl.upper_deg_t), list(sl.upper_dur), list(sl.upper_pls_t), lead_oct),
        (list(sl.lower_deg_t), list(sl.lower_dur), list(sl.lower_pls_t), foll_oct),
        span, window, CORPUS_NOTE_VALUE_SHARE, CS_NOTE_VALUE_SHARE, token, _DIMINUTION_VARIANTS,
    )
    ranges: dict[int, tuple[int, int]] = _voice_ranges(ctx=ctx, frame=frame)
    boundary = _cross_rep_boundary(ctx=ctx, frame=frame, sl=sl)
    base_cross_rep: int = cross_rep_fault_count(notes=prior_notes, metre=ctx.metre)
    # The duetto's scheduled CERTIFIED interval (8/10/12) this episode exhibits (duetto_genre.md
    # Device B); None for every other genre -> the generic swap alone, byte-identical.
    interval: int | None = ctx.spec.exchange_interval

    def _candidates() -> Iterator[Priced]:
        for seated in rank_seated(
            pairs, ctx.key, ctx.metre, ranges, interval=interval, onset=frame.rep_onset,
        ):
            for cs_voice in exchange_cs_options(lifted=seated.lifted, cs=seated.cs):
                sig: tuple = _sig(seated.subject, cs_voice)
                result = _seat(subject=seated.subject, cs=cs_voice, frame=frame)
                # The HARD gate, short-circuit in cost order: not the previous exchange rep (literal_repeat),
                # sounds inside the compass as the grid will spell it (range, L003; the seat judged the one-key
                # spelling), AND introduces no cross-rep masked_resolution / literal_repeat.
                if sig == prev_exchange_sig or not (
                    clears_compass(result=result, frame=frame, ctx=ctx)
                    and clears_cross_rep(
                        result=result, frame=frame, ctx=ctx, boundary=boundary,
                        prior_notes=prior_notes, base_count=base_cross_rep)
                ):
                    continue
                # Its warning faults -- the rep seams, every covered slot's chord, crossing and unison between
                # one player's hands (L004 as amended), part faults -- are a RANK, never a gate
                # (`render_certified_rank`).
                faults: tuple[str, ...] | None = priced_faults(
                    result=result, frame=frame, sl=sl, ctx=ctx, prev_close=prev_close, prior_notes=prior_notes,
                    chords=True)
                if faults is not None:
                    yield Priced(output=_RepetitionOutput(
                        result=result, leader_voice=frame.leader_voice, advance=ctx.statement_span,
                        exchange_sig=sig), path="certified exchange", faults=faults)

    return seat_or_miss(_candidates(), decline=lambda: EXCHANGE_DECLINED)
