"""Deploy a CERTIFIED voice exchange at an episode's exchange rep (design S15 step 2).

At the exchange rep the engine already swaps the lead voice (the subject moves to
the other register -- a double-counterpoint attempt) and re-seats it with the
APPROXIMATE joint solve. This seats it with CERTIFIED double counterpoint instead:
the per-rep fragment is DIMINISHED (design S16) into figured lines that fill the whole
rep span -- structural pitches on their onsets, gaps and tail filled by stepwise
passing/neighbour motion, so the trade FLOWS like the surround rather than dropping a
sparse skeleton and a rest -- then seated in its OWN registers (S16.1): the subject in
the leader voice and the CS in the follower voice, EACH at its own opening octave (the
joint-solve register contract), never an abstract lift. counterpoint.episode_exchange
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
from episode.render_certified_chord import _slot_stated, _states_grid_chords  # noqa: F401
from episode.render_certified_context import (
    clears_compass, clears_cross_rep, clears_crossing, clears_unison, cross_rep_fault_count,
)
from episode.render_certified_rank import Missed, Priced, priced_faults, seat_or_miss
from episode.render_entry_seam import hands_over_lawfully
from episode.render_refusal import EXCHANGE_DECLINED
from episode.render_repetition_boundary import _cross_rep_boundary
from episode.render_repetition_frame import _RepFrame, _RepSlice
from episode.render_types import RepetitionResult, _EpisodeContext, _RepetitionOutput
from theory.harmony import diatonic_pos_to_midi


_Vertical = dict[int, int]   # voice -> concert MIDI
_PERFECT: frozenset[int] = frozenset({0, 7})   # unison/octave and fifth classes
# Full diminutions per line, beyond the minimal tail-fill; the objective picks the flow.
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


def _end_midis(
    *, open_oct: int, open_deg: int, pls: tuple[int, ...], ctx: _EpisodeContext,
) -> tuple[int, int]:
    """The (first, last) realised natural-scale MIDI of a placed line."""
    base: int = open_oct * 7 + (open_deg - 1)
    first: int = diatonic_pos_to_midi(pos=base + pls[0], root_pc=ctx.root_pc, scale=ctx.scale)
    last: int = diatonic_pos_to_midi(pos=base + pls[-1], root_pc=ctx.root_pc, scale=ctx.scale)
    return first, last


def _seam_parallel(a: _Vertical, b: _Vertical, u: int, v: int) -> bool:
    """True when the vertical a -> b of voices *u* and *v* (in either order: the predicate
    is symmetric) is a parallel perfect: both verticals the same perfect class
    (unison/octave or fifth) reached in similar motion."""
    if not all(w in a and w in b for w in (u, v)):
        return False
    iv_a: int = abs(a[u] - a[v]) % 12
    iv_b: int = abs(b[u] - b[v]) % 12
    if iv_a != iv_b or iv_a not in _PERFECT:
        return False
    d_u: int = b[u] - a[u]
    d_v: int = b[v] - a[v]
    return d_u != 0 and d_v != 0 and (d_u > 0) == (d_v > 0)


def closing_vertical(
    *, result: RepetitionResult, leader_voice: int, ctx: _EpisodeContext,
) -> _Vertical:
    """The (voice -> last-note MIDI) vertical that closes a rendered rep."""
    _, lead_last = _end_midis(
        open_oct=result.upper_opening_octave, open_deg=result.upper_opening_degree,
        pls=result.upper_pitch_levels, ctx=ctx)
    _, foll_last = _end_midis(
        open_oct=result.lower_opening_octave, open_deg=result.lower_opening_degree,
        pls=result.lower_pitch_levels, ctx=ctx)
    return {leader_voice: lead_last, ctx.pair_other(leader_voice): foll_last}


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


def _clears_seams(
    *, result: RepetitionResult, ctx: _EpisodeContext, frame: _RepFrame,
    sl: _RepSlice, prev_close: _Vertical | None,
) -> bool:
    """The placed rep completes no parallel into either rep seam, read on the rep's PLANNED pair (its
    leader and follower: the predicate is symmetric in the two; nvoice_parts.md S10.6 item 127, A31),
    and, where it abuts the next stamp, hands over into it as the entry-seam law admits
    (`render_entry_seam.hands_over_lawfully`, fingerprints W1 S4.7c)."""
    lead_v, foll_v = frame.leader_voice, frame.follower_voice
    lead_first, _ = _end_midis(
        open_oct=result.upper_opening_octave, open_deg=result.upper_opening_degree,
        pls=result.upper_pitch_levels, ctx=ctx)
    foll_first, _ = _end_midis(
        open_oct=result.lower_opening_octave, open_deg=result.lower_opening_degree,
        pls=result.lower_pitch_levels, ctx=ctx)
    opening: _Vertical = {frame.leader_voice: lead_first, frame.follower_voice: foll_first}
    if prev_close is not None and _seam_parallel(prev_close, opening, lead_v, foll_v):
        return False
    boundary = _cross_rep_boundary(ctx=ctx, frame=frame, sl=sl)
    if boundary is not None:
        closing = closing_vertical(result=result, leader_voice=frame.leader_voice, ctx=ctx)
        forward = {frame.leader_voice: boundary.next_leader_midi,
                   frame.follower_voice: boundary.next_follower_midi}
        if _seam_parallel(closing, forward, lead_v, foll_v):
            return False
    # At a rep abutting the next stamp, the entry-seam law chooses (fingerprints W1 S4.7c).
    return hands_over_lawfully(ctx=ctx, frame=frame, result=result, closing=closing_vertical(
        result=result, leader_voice=frame.leader_voice, ctx=ctx))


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
    standard -- S18). The best ranked candidate is seated that ALSO (a) is not IDENTICAL to the
    previous exchange rep, (b) clears both rep seams (parallels), (c) introduces NO new
    cross-rep masked_resolution or literal_repeat against the reps already placed and the forward
    seam (design S18b) -- the two hard faults the isolated seat gate is blind to (a leap-resolution
    undercut across the boundary; a support cell looped across a dense non-modulating bar) -- and
    (d) STATES every covered half-bar slot's chord (`_states_grid_chords`): `rank_seated` is blind
    to the episode grid, so without this a clean development can leave a moving slot's root or third
    silent (chord_not_stated; finding 0314 / thin-two-part), and (e) SOUNDS inside each voice's
    compass as the grid will spell it (`clears_compass`, L003): the seat gate judges the one-key
    spelling, so a ceiling degree a slot raises passed at 89 and sounded 90. The context check reorders the SAME
    candidate set, so it selects a carrier-role / diminution variant that breaks the loop or states
    the harmony rather than degrading the seat; when none qualifies the caller falls through to the
    joint solve (no fabrication, L030)."""
    window = default_window()
    span: Fraction = ctx.statement_span
    token: str = _slice_token(frame=frame, sl=sl, key=ctx.key)
    # Each line at its voice's own opening octave, carried by the octave its transposed opening
    # degree wraps into, so a sequence steps on instead of falling back (W6 section 3.3).
    lead_oct: int = ctx.spec.opening_octave[frame.leader_voice] + octave_carry(
        degree=sl.upper_deg[0], steps=sl.trans)
    foll_oct: int = ctx.spec.opening_octave[frame.follower_voice] + octave_carry(
        degree=sl.lower_deg[0], steps=sl.trans)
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
                # One acceptance gate, short-circuit in cost order: not the previous exchange rep, sounds
                # inside the compass as the grid will spell it (L003; the seat judged the one-key spelling),
                # clears both rep seams, introduces no cross-rep masked_resolution / literal_repeat, states
                # every covered slot's chord, AND never crosses the two voices (L004/#0318).
                if sig == prev_exchange_sig or not (
                    clears_compass(result=result, frame=frame, ctx=ctx)
                    and _clears_seams(result=result, ctx=ctx, frame=frame, sl=sl, prev_close=prev_close)
                    and clears_cross_rep(
                        result=result, frame=frame, ctx=ctx, boundary=boundary,
                        prior_notes=prior_notes, base_count=base_cross_rep)
                    and _states_grid_chords(
                        result=result, ctx=ctx, frame=frame, prior_notes=prior_notes)
                    and clears_crossing(result=result, frame=frame, ctx=ctx)
                    and clears_unison(result=result, frame=frame, ctx=ctx)
                ):
                    continue
                # The warning faults it adds are a RANK, never a gate (`render_certified_rank`).
                faults: tuple[str, ...] | None = priced_faults(
                    result=result, frame=frame, ctx=ctx, prior_notes=prior_notes)
                if faults is not None:
                    yield Priced(output=_RepetitionOutput(
                        result=result, leader_voice=frame.leader_voice, advance=ctx.statement_span,
                        exchange_sig=sig), path="certified exchange", faults=faults)

    return seat_or_miss(_candidates(), decline=lambda: EXCHANGE_DECLINED)
