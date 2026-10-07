"""The ENTRY-SEAM law at an episode's abutting repetition (fingerprints W1 S4.7c, *The entry seam*).

When an episode's last repetition reaches its end (`abuts_next_stamp`, read by TIME), it hands both
voices straight to the next stamp, and `counterpoint.entry_seam_law` judges that hand-over: each
voice's move into the stamp and the pair's parallels there, together -- the #0008 end-side parallel
veto folded in. ONE rule, read at each path's own choice: the certified carriers' seam faults
(`render_certified_seams.seam_faults`) RANK a candidate the law refuses below every other fault
(`hands_over_lawfully`; operator ruling 2026-10-07, never a gate), and the joint solve's termination prefers a lawful final vertical
(`entry_seam_boundary`, the `PairBoundary` the #0008 contract used).

The candidates are built in natural-scale MIDI of the episode's key; the law judges what SOUNDS,
so a line-final note is read through the speller's own raise (`spell_line`: a note with no
successor is raised exactly where its slot raises its pitch class).
"""
from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction

from counterpoint.entry_seam_law import StampOpening, seam_lawful
from episode.episode_solver import PairBoundary
from episode.render_repetition_frame import _RepFrame, _RepSlice
from episode.render_types import RepetitionResult, _EpisodeContext
from theory.grid_harmony import spell_line

# A voice's last note in the episode: its natural-scale MIDI and its onset.
LastNote = tuple[int, Fraction]
SeamRule = Callable[[LastNote, LastNote], bool]


def abuts_next_stamp(*, ctx: _EpisodeContext, frame: _RepFrame) -> bool:
    """The entry seam's TIMING: this is the last repetition and its SCHEDULED span reaches the
    episode's end, so no free tail follows it and it hands its voices straight to the next stamp.
    Read by time, never by the plan's free-tail flag (`EpisodeSpec.target_pitch_level`, set on
    every planned episode since #0499). An augment statement is scheduled over two spans (the underfill
    guard's own reading, `render_repetition._render_repetition`)."""
    span: Fraction = ctx.statement_span * (
        2 if ctx.spec.transform_schedule[frame.r].startswith("augment") else 1)
    return frame.is_last_rep and frame.rep_onset + span >= ctx.episode_end


def entry_seam_rule(*, ctx: _EpisodeContext, frame: _RepFrame) -> SeamRule | None:
    """The law as a predicate on the (leader, follower) last notes of this rep, or None where it has
    nothing to judge: the rep does not abut the stamp, or no stamp's opening was handed to the
    episode (`ctx.entry_seam` empty)."""
    if not ctx.entry_seam or not abuts_next_stamp(ctx=ctx, frame=frame):
        return None
    voices: tuple[int, int] = (frame.leader_voice, frame.follower_voice)
    openings: tuple[StampOpening | None, StampOpening | None] = (
        ctx.entry_seam.get(voices[0]), ctx.entry_seam.get(voices[1]))
    seam = ctx.next_seam
    vertical: tuple[int, int] | None = (
        (seam[voices[0]], seam[voices[1]])
        if seam is not None and voices[0] in seam and voices[1] in seam else None)

    def lawful(leader: LastNote, follower: LastNote) -> bool:
        closing: tuple[int, int] = (
            spell_line(midis=[leader[0]], onsets=[leader[1]], grid=ctx.harmonic_grid)[0],
            spell_line(midis=[follower[0]], onsets=[follower[1]], grid=ctx.harmonic_grid)[0])
        return seam_lawful(closing=closing, openings=openings, opening_vertical=vertical)
    return lawful


def hands_over_lawfully(
    *, ctx: _EpisodeContext, frame: _RepFrame, result: RepetitionResult, closing: dict[int, int],
) -> bool:
    """Whether a seated candidate *result* -- *closing* its (voice -> natural MIDI) last vertical --
    hands over lawfully; True wherever the law has nothing to judge."""
    rule: SeamRule | None = entry_seam_rule(ctx=ctx, frame=frame)
    return rule is None or rule(
        (closing[frame.leader_voice], result.upper_grid[-1][0]),
        (closing[frame.follower_voice], result.lower_grid[-1][0]))


def entry_seam_boundary(
    *, ctx: _EpisodeContext, frame: _RepFrame, sl: _RepSlice,
) -> PairBoundary | None:
    """The joint solve's boundary at an abutting rep: its termination prefers a final vertical the
    law admits (`solver_pair`'s `_boundary_ok`). None where the law has nothing to judge, and on a
    dominant-prep rep, whose pedal path solves the leader alone (as the #0008 boundary it replaces)."""
    rule: SeamRule | None = entry_seam_rule(ctx=ctx, frame=frame)
    if rule is None or frame.is_prep_rep:
        return None
    return PairBoundary(
        leader_base_pos=sl.leader_base_pos, follower_base_pos=sl.follower_base_pos,
        root_pc=ctx.root_pc, scale=ctx.scale, seam=rule,
    )
