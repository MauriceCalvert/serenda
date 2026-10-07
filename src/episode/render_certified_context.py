"""Cross-rep context realisation for the certified episode development (design S18b).

A certified seat is certified IN ISOLATION, so it is blind to the two hard faults that only
appear ACROSS reps: a `masked_resolution` where a candidate's last note leaps over the rep seam
undercut by a nearer voice, and a `literal_repeat` where a SUPPORT voice loops its structural cell
across a dense non-modulating bar (the varying carrier keeps the whole-rep dedup from firing). To
see them the selection judges each candidate against the reps ALREADY placed, so this leaf realises
a seated rep (and the forward-seam resolution target) to concrete Notes and counts those two
faults. Split out of `render_certified_exchange` (M008); it depends only on the checker leaves and
the shared types, so the render_* import graph stays a DAG.
"""
from __future__ import annotations

from fractions import Fraction

from checker.pair_scope import formation_scope
from checker.piece_checker_crossing import voice_crossing_faults, voice_unison_faults
from checker.piece_checker_faults import PieceFault
from checker.piece_checker_parts import part_faults
from checker.piece_checker_proximity import _check_masked_resolutions
from checker.piece_checker_repetition import _check_literal_repeats
from checker.piece_checker_timeline import _split_by_voice
from common.domain import Note
from counterpoint.arpeggio_alteration import slot_alteration_at
from episode.render_repetition_frame import _RepFrame
from episode.render_types import RepetitionResult, _EpisodeContext
from theory.grid_harmony import natural_scale_pcs
from theory.harmony import diatonic_pos_to_midi

# A nominal successor duration for the forward-seam resolution target: only its onset (contiguous
# with the candidate's last note) and pitch matter to the proximity rule.
_SEAM_PROBE_DUR: Fraction = Fraction(1, 16)


def _line_notes(
    *, grid: tuple[tuple[Fraction, Fraction], ...], pls: tuple[int, ...],
    open_oct: int, open_deg: int, voice: int, ctx: _EpisodeContext,
) -> list[Note]:
    """Every realised Note of one placed line, at its absolute grid onsets."""
    base: int = open_oct * 7 + (open_deg - 1)
    return [
        Note(
            pitch=diatonic_pos_to_midi(pos=base + pl, root_pc=ctx.root_pc, scale=ctx.scale),
            onset=onset, duration=dur, voice=voice, degree=1,
        )
        for (onset, dur), pl in zip(grid, pls)
    ]


def result_notes(
    *, result: RepetitionResult, leader_voice: int, ctx: _EpisodeContext,
) -> list[Note]:
    """Every realised Note of a seated rep (both voices), at absolute onsets -- the accumulating
    episode context the cross-rep certification reads. masked_resolution and literal_repeat are
    CROSS-REP faults the isolated seat gate cannot see (a leap-resolution undercut across the
    seam; a support cell looped across a dense bar), so the selection must judge each candidate
    against the reps already placed (design S18b). Natural-scale MIDI, as the seam-parallel and
    objective reads already use -- an enharmonic raise does not move the interval class."""
    return (
        _line_notes(
            grid=result.upper_grid, pls=result.upper_pitch_levels,
            open_oct=result.upper_opening_octave, open_deg=result.upper_opening_degree,
            voice=leader_voice, ctx=ctx)
        + _line_notes(
            grid=result.lower_grid, pls=result.lower_pitch_levels,
            open_oct=result.lower_opening_octave, open_deg=result.lower_opening_degree,
            voice=ctx.pair_other(leader_voice), ctx=ctx)
    )


def cross_rep_fault_count(*, notes: list[Note], metre: tuple[int, int]) -> int:
    """The number of CROSS-REP-capable hard faults (masked_resolution + literal_repeat) in a
    realised note set -- the two the isolated seat gate is blind to across reps (design S18b)."""
    by_voice: dict[int, list[Note]] = _split_by_voice(notes)
    return (
        len(_check_masked_resolutions(by_voice))
        + len(_check_literal_repeats(by_voice=by_voice, metre=metre, open_strings=None))
    )


def forward_seam_notes(
    *, boundary: object, frame: _RepFrame, after: Fraction,
) -> list[Note]:
    """The next rep's opening pitch in each voice, placed contiguously after the candidate's
    last note -- the resolution TARGET the proximity rule needs to judge the candidate's last
    note leaping across the seam. Empty when there is no next interior rep."""
    if boundary is None:
        return []
    return [
        Note(pitch=boundary.next_leader_midi, onset=after, duration=_SEAM_PROBE_DUR,
             voice=frame.leader_voice, degree=1),
        Note(pitch=boundary.next_follower_midi, onset=after, duration=_SEAM_PROBE_DUR,
             voice=frame.follower_voice, degree=1),
    ]


def clears_cross_rep(
    *, result: RepetitionResult, frame: _RepFrame, ctx: _EpisodeContext,
    boundary: object, prior_notes: list[Note], base_count: int,
) -> bool:
    """True iff seating this candidate introduces NO new cross-rep masked_resolution /
    literal_repeat vs the reps already placed plus the forward-seam target (design S18b) --
    the candidate is judged against the accumulated realised context, not in isolation."""
    cand: list[Note] = result_notes(result=result, leader_voice=frame.leader_voice, ctx=ctx)
    seam_after: Fraction = max(n.onset + n.duration for n in cand)
    context: list[Note] = (
        prior_notes + cand + forward_seam_notes(boundary=boundary, frame=frame, after=seam_after)
    )
    return cross_rep_fault_count(notes=context, metre=ctx.metre) <= base_count


def clears_crossing(
    *, result: RepetitionResult, frame: _RepFrame, ctx: _EpisodeContext,
) -> bool:
    """True iff this seated candidate has NO voice-crossing between its two physical voices at
    any simultaneity (the temporal invariant, L004/#0318): the upper voice of a same-body pair,
    by its body's declared order, never sounds below the lower. Judged on the realised,
    role-correct concert MIDI (`result_notes` -- actual seated octaves), scoped by the episode's
    formation (`ctx.pairs`, `pair_scope.episode_scope`) so a distinct-body consort pair -- whose
    register inversion is idiomatic -- is never gated. Selection, never repair: a crossed
    candidate is dropped so the ranker keeps a non-crossing seating (L030). `spans=None`: no
    episode simultaneity is crossing_exempt (planned/invertible crossings are entries, a
    separate render path)."""
    cand: list[Note] = result_notes(result=result, leader_voice=frame.leader_voice, ctx=ctx)
    by_voice: dict[int, list[Note]] = _split_by_voice(cand)
    return not voice_crossing_faults(by_voice=by_voice, metre=ctx.metre, spans=None, pairs=ctx.pairs)


def clears_compass(
    *, result: RepetitionResult, frame: _RepFrame, ctx: _EpisodeContext,
) -> bool:
    """True iff every note of this seated candidate SOUNDS inside the compass of the instrument
    playing it: the pitch the renderer writes, the natural plus the slot's raise
    (`counterpoint.arpeggio_alteration.slot_alteration_at`, the rule
    `counterpoint_spelling.realised_midi` applies) -- L003's hard bound at realisation.

    The seat gate (`rank_seated` -> `certify_slice.seat_faults`) judges the one-key spelling (the
    S15 deferral), so a line on the compass ceiling whose top degree a secondary dominant raises
    passed it at 89 and sounded 90: duetto C/1018 bar 34, and Dm/1009 bar 16 and Gm/1009 bar 36,
    F#6 over the harpsichord's F6 -- the failure #0504 repaired for the arpeggio carrier, whose
    candidates carry the raise. Selection, never repair: the candidate is dropped (L030)."""
    raise_at = slot_alteration_at(grid=ctx.harmonic_grid, scale=natural_scale_pcs(key=ctx.key))
    lines = (
        (result.upper_grid, result.upper_pitch_levels, result.upper_opening_octave,
         result.upper_opening_degree, frame.leader_voice),
        (result.lower_grid, result.lower_pitch_levels, result.lower_opening_octave,
         result.lower_opening_degree, frame.follower_voice),
    )
    for grid, pls, open_oct, open_deg, voice in lines:
        inst = ctx.scoring.assignments[voice]
        for (onset, _dur), pl in zip(grid, pls):
            pos: int = open_oct * 7 + (open_deg - 1) + pl
            midi: int = diatonic_pos_to_midi(pos=pos, root_pc=ctx.root_pc, scale=ctx.scale) + raise_at(
                onset, pos % 7 + 1)  # lawcheck: L028 diatonic position -> 1-based degree, a frame conversion
            if not inst.sounding_low <= midi <= inst.sounding_high:
                return False
    return True


def clears_unison(
    *, result: RepetitionResult, frame: _RepFrame, ctx: _EpisodeContext,
) -> bool:
    """True iff this seated candidate has NO voice UNISON between its two physical
    voices at any simultaneity (L004/#0325): the two lines never collapse onto the
    exact same pitch, folding the two-voice texture into one. The boundary sibling of
    clears_crossing (crossing reads `<`, unison reads `==`), judged on the same
    realised, role-correct concert MIDI and scoped by the same episode pairs
    (`ctx.pairs`), so a distinct-body consort pair is never gated. Selection, never
    repair: a unison-colliding candidate is dropped so the ranker keeps a separated
    seating (L030). `spans=None`: no episode simultaneity is exempt."""
    cand: list[Note] = result_notes(result=result, leader_voice=frame.leader_voice, ctx=ctx)
    by_voice: dict[int, list[Note]] = _split_by_voice(cand)
    return not voice_unison_faults(by_voice=by_voice, metre=ctx.metre, spans=None, pairs=ctx.pairs)


def added_part_faults(
    *, result: RepetitionResult, frame: _RepFrame, ctx: _EpisodeContext, prior_notes: list[Note],
) -> list[PieceFault]:
    """The `part_fusion` / `part_collision` faults between two PLAYERS that seating this candidate ADDS (the checker's
    `part_faults` over the formation's scope): the distinct-body sibling of crossing and unison, which a distinct pair
    never reaches (its register inversion is idiomatic, `ctx.pairs`). Judged against the reps already placed, so a
    unison run carried across a rep seam counts (a candidate alone cannot see it); as many as the count grew by. Both
    kinds are checker WARNINGS, so they are a rank cost (`render_certified_rank`), never a veto (operator ruling
    2026-10-07): a consort pair's carrier used to drop every colliding candidate, and the emit gate then refused the
    whole piece (two recorders a fourth apart: 13 of 16 trio_continuo seeds, 2026-10-03). On a same-body pair there is
    no distinct pair to judge."""
    scope = formation_scope(ctx.scoring.formation)
    cand: list[Note] = result_notes(result=result, leader_voice=frame.leader_voice, ctx=ctx)
    before: list[PieceFault] = (part_faults(notes=prior_notes, metre=ctx.metre, pairs=scope, spans=None)
                                if prior_notes else [])
    after: list[PieceFault] = part_faults(notes=prior_notes + cand, metre=ctx.metre, pairs=scope, spans=None)
    # Exactly as many as the count grew by, the faults new to the context first.
    return ([f for f in after if f not in before] + after)[:max(len(after) - len(before), 0)]

