"""Register-continuity reseat of an episode's repetitions (#0159).

A voice that alternates leader (its UPPER line, high register) and follower (its
LOWER line, pushed low by the uncross shift) across repetitions -- the
voice-exchange device -- can jump more than the actuator's physical leap ceiling
at a repetition seam (L003, the piece checker's `physical_leap` fault). The
per-rep seating chooses each voice's octave from the arc register plus the
uncross shift with no continuity across the rep boundary, so a voice swinging
between the two roles strands its actuator.

This pass walks each voice across the completed reps and, wherever its first note
leaps past the ceiling from its last note in the previous rep, shifts that rep's
whole line by whole octaves to bring the seam within reach -- register continuity
(#0015), preserving the line's internal intervals (L025). It re-renders from the
shifted opening octave, never a patched pitch (D008). Gated by the SAME
`VoiceCapability.max_leap` the checker enforces (L017), so it fires ONLY on a
breach: an episode with no over-leaping rep seam is byte-identical. Sibling to
#0150 (the exposition and final-cadence seams).
"""
from __future__ import annotations

from dataclasses import replace

from common.domain import Scoring
from episode.render_types import RepetitionResult, _EpisodeContext
from theory.harmony import diatonic_pos_to_midi

# Whole-octave shifts a reseat may try either way; three octaves covers the
# widest keyboard register swing a voice exchange can open.
_MAX_REP_SHIFT_OCTAVES: int = 3


def _line_midis(
    *,
    result: RepetitionResult,
    is_leader: bool,
    root_pc: int,
    scale: tuple[int, ...],
) -> list[int]:
    """The realised natural-scale MIDI of a voice's line in one rep -- its leader
    UPPER line when *is_leader*, else its follower LOWER line."""
    if is_leader:
        deg, oct_, pls = (
            result.upper_opening_degree, result.upper_opening_octave,
            result.upper_pitch_levels,
        )
    else:
        deg, oct_, pls = (
            result.lower_opening_degree, result.lower_opening_octave,
            result.lower_pitch_levels,
        )
    base_pos: int = oct_ * 7 + (deg - 1)
    return [
        diatonic_pos_to_midi(pos=base_pos + pl, root_pc=root_pc, scale=scale)
        for pl in pls
    ]


def _continuity_shift(
    *,
    midis: list[int],
    prev_last: int,
    max_leap: int,
    compass: tuple[int, int],
) -> int:
    """The minimal whole-octave shift (signed) bringing `midis[0]` within
    *max_leap* of *prev_last* while keeping every note in *compass*; 0 when the
    seam is already within reach, or when no shift both fits the compass and
    closes it (a genuine conflict the checker still reports)."""
    if abs(midis[0] - prev_last) <= max_leap:
        return 0
    lo, hi = compass
    best: tuple[int, int, int] | None = None  # (|k|, gap, k)
    span: int = _MAX_REP_SHIFT_OCTAVES
    for k in range(-span, span + 1):
        if k == 0 or not all(lo <= m + 12 * k <= hi for m in midis):
            continue
        gap: int = abs(midis[0] + 12 * k - prev_last)
        if gap <= max_leap and (best is None or (abs(k), gap, k) < best):
            best = (abs(k), gap, k)
    return best[2] if best is not None else 0


def _shift_line(
    *, result: RepetitionResult, is_leader: bool, k: int,
) -> RepetitionResult:
    """A copy of *result* with the voice's opening octave shifted by *k* octaves
    (a whole-octave register move; the pitch levels are unchanged, so the line's
    internal shape is preserved, L025)."""
    if is_leader:
        return replace(
            result, upper_opening_octave=result.upper_opening_octave + k,
        )
    return replace(
        result, lower_opening_octave=result.lower_opening_octave + k,
    )


def reseat_rep_seams(
    *,
    results: list[RepetitionResult],
    leader_voices: list[int],
    ctx: _EpisodeContext,
) -> list[RepetitionResult]:
    """Return *results* with each voice's over-leaping repetition seams closed by
    a whole-octave register-continuity shift (#0159). Walks each structural voice
    left to right; the FIRST rep's OPENING seam is reseated against `ctx.prev_seam`
    -- the preceding section's (cadence/entry/episode) sounded vertical, the same
    #0008 seam authority the start-seam parallel veto reads -- so the between-section
    opening leap is closed too (#0160), not only the within-episode rep seams. Fires
    only on a breach of the actuator's physical leap ceiling, so a clean episode is
    byte-identical."""
    assert len(results) == len(leader_voices), (
        "reseat_rep_seams: one leader voice per repetition result"
    )
    scoring: Scoring = ctx.scoring
    compass: dict[int, tuple[int, int]] = scoring.voice_compass()
    out: list[RepetitionResult] = list(results)
    for voice in (ctx.top_voice, ctx.bottom_voice):
        ceiling: int | None = scoring.voice_capability(voice).max_leap
        if ceiling is None:
            continue
        # #0160: seed the continuity walk from the section boundary so the episode's
        # OPENING seam (against the preceding cadence/entry/episode) is reseated, not
        # just the interior rep seams. None when there is no preceding vertical (the
        # very first section) -> the opening rep is left alone, as before.
        prev_last: int | None = (
            ctx.prev_seam.get(voice) if ctx.prev_seam is not None else None
        )
        for i, leader in enumerate(leader_voices):
            is_leader: bool = voice == leader
            midis: list[int] = _line_midis(
                result=out[i], is_leader=is_leader,
                root_pc=ctx.root_pc, scale=ctx.scale,
            )
            if not midis:
                continue
            if prev_last is not None:
                k: int = _continuity_shift(
                    midis=midis, prev_last=prev_last,
                    max_leap=ceiling, compass=compass[voice],
                )
                if k != 0:
                    out[i] = _shift_line(result=out[i], is_leader=is_leader, k=k)
                    midis = [m + 12 * k for m in midis]
            prev_last = midis[-1]
    return out
