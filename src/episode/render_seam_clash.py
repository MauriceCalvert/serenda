"""The SEAM CLASH: a struck 2nd across an episode's seam that neither voice treats (plan_execute.md S7.4.1 (B)/(D)).

`unresolved_struck_second` is a checker ERROR (Bach: 0 in the inventions and sinfonias), so it is hard in every
generator (CLAUDE.md, *Out of the rut*), and an episode's two seams are where no other planner can see it:
- (D) the START: the stamp before may end on a struck 2nd with a voice sounding up to the episode. The entry grid left
  it OPEN (`planner.entry_planner_seam.decided_faults`), so the episode's first attack in that voice must step on.
  Duetto A/12241 bar 24: the mirror stretto's leader holds A3 to the seam against the follower's last B3, and the link
  episode opened on A3 again.
- (B) the END: a repetition abutting the next stamp must not strike a 2nd that the stamp's opening leaves untreated.
  Duetto A/12241 bar 35: the episode closed on E4/D4, and the entry opened E4 (a repeat) over A3 (a leap). The
  entry-seam law (`counterpoint.entry_seam_law`) reads each voice's move alone and admitted both.

The test is the checker's own, read on real notes (L017): the candidate's notes with the episode's sounding
neighbours (`_EpisodeContext.neighbours`), and `unresolved_struck_second`'s *decided_from* at the seam, so only a
clash whose resolution the seam decides is read -- one the stamp already decided is the stamp's, one inside the
candidate its own gate's. A candidate is in natural-scale MIDI (`result_notes`) and its neighbours as spelled: a
raise never turns a 2nd into anything but a 2nd or an augmented 2nd, and the final checker remains the authority.
"""
from __future__ import annotations

from fractions import Fraction

from checker.piece_checker_faults import PieceFault
from checker.piece_checker_struck_second import KIND, unresolved_struck_second
from common.domain import Note
from episode.render_certified_context import result_notes
from episode.render_entry_seam import abuts_next_stamp
from episode.render_repetition_frame import _RepFrame
from episode.render_types import RepetitionResult, _EpisodeContext

SEAM_CLASH_KIND: str = KIND   # the checker's kind: a candidate carrying it is refused (`fault_cost.is_hard_kind`)


def seam_neighbours(*, notes: list[Note], onset: Fraction, end: Fraction, bar_length: Fraction) -> tuple[Note, ...]:
    """The sounding notes an episode's two seams are judged with (plan_execute.md S7.4.1 (B)/(D)): every note before
    *onset* still sounding within the bar before it, and every note of the next bar from *end* -- in (onset, voice,
    pitch) order, so the plan-time read and the emitter's tripwire compare equal."""
    near: list[Note] = [n for n in notes if (n.onset < onset and n.onset + n.duration > onset - bar_length)
                        or end <= n.onset < end + bar_length]
    return tuple(sorted(near, key=lambda n: (n.onset, n.voice, n.pitch)))


def seam_clashes(
    *, notes: list[Note], neighbours: tuple[Note, ...], onset: Fraction, end: Fraction, starts: bool, ends: bool,
) -> list[PieceFault]:
    """The struck 2nds across the seams that *notes* (an episode's, or the part of it given) decide untreated: at
    the start (*starts*), a clash struck before *onset* whose resolution falls in the episode; at the end (*ends*),
    a clash struck before *end* whose resolution falls in the next stamp."""
    faults: list[PieceFault] = []
    if starts:
        before: list[Note] = [n for n in neighbours if n.onset < onset]
        faults += [f for f in unresolved_struck_second(notes=_ordered(before + notes), decided_from=onset)
                   if f.onset < onset]
    if ends:
        after: list[Note] = [n for n in neighbours if n.onset >= end]
        faults += [f for f in unresolved_struck_second(notes=_ordered(notes + after), decided_from=end)
                   if f.onset < end]
    return faults


def rep_seam_clash(*, result: RepetitionResult, frame: _RepFrame, ctx: _EpisodeContext) -> bool:
    """Whether seating *result* leaves a seam clash: the first repetition at the start seam, a repetition abutting
    the next stamp (`abuts_next_stamp`) at the end seam. False where neither seam is this repetition's, or the
    episode was handed no neighbours (the bare test call)."""
    starts: bool = frame.r == 0
    ends: bool = abuts_next_stamp(ctx=ctx, frame=frame)
    if not ctx.neighbours or not (starts or ends):
        return False
    cand: list[Note] = result_notes(result=result, leader_voice=frame.leader_voice, ctx=ctx)
    return bool(seam_clashes(notes=cand, neighbours=ctx.neighbours, onset=ctx.episode_onset, end=ctx.episode_end,
                             starts=starts, ends=ends))


def _ordered(notes: list[Note]) -> list[Note]:
    return sorted(notes, key=lambda n: (n.onset, n.voice, n.pitch))
