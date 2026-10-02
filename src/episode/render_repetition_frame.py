"""Per-repetition frame + slice for the episode renderer (M008 split).

The `_render_repetition` facade builds these two frozen bundles first: a
`_RepFrame` (leader/follower roles, onsets, the dominant-prep swap) and a
`_RepSlice` (the fragmented / transposed / range-bounded skeleton with the seat
defaults, base anchors and the two transform pairs the back-off chooses among).
Both are pure value transforms moved verbatim from the original single function,
so the realised music stays byte-identical.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.episode_transposition import rep_transposition
from episode.render_grids import (
    _pl_range_and_octave,
    _get_transform,
    _slice_lower_to_span,
    _transpose_voice,
)
from episode.render_seams import _span_is_dominant_prep
from episode.render_types import _EpisodeContext
from episode.rhythm_transform import TransformSpec


@dataclass(frozen=True)
class _RepFrame:
    """Per-rep roles and the span they render over. `leader_voice` /
    `follower_voice` already reflect the dominant-prep swap (the pedal rides the
    bass, so the lower voice leads when a prep rep would otherwise put the pedal
    on top)."""
    r: int
    leader_voice: int
    follower_voice: int
    rep_onset: Fraction
    is_last_rep: bool
    rep_end: Fraction
    n_notes: int
    is_prep_rep: bool


@dataclass(frozen=True)
class _RepSlice:
    """The fragmented / transposed / range-bounded skeleton for one rep, plus
    the register seat defaults and base anchors the solve cascade reads. Every
    field is fixed for the rep; the transform loop only picks among the two
    transform pairs carried on `transform_pairs`."""
    upper_dur: tuple[Fraction, ...]
    lower_dur: tuple[Fraction, ...]
    upper_deg: tuple[int, ...]
    upper_pls: tuple[int, ...]
    lower_deg: tuple[int, ...]
    lower_pls: tuple[int, ...]
    upper_deg_t: tuple[int, ...]
    upper_pls_t: tuple[int, ...]
    lower_deg_t: tuple[int, ...]
    lower_pls_t: tuple[int, ...]
    upper_opening: int
    lower_opening: int
    pl_low_upper: int
    pl_high_upper: int
    pl_low_lower: int
    pl_high_lower: int
    phrase_start: float
    phrase_end: float
    leader_base_pos: int
    follower_base_pos: int
    leader_anchor_oct: int
    follower_anchor_oct: int
    leader_cap: object
    follower_cap: object
    is_consort: bool
    leader_transform: TransformSpec
    follower_transform: TransformSpec
    transform_pairs: tuple[tuple[TransformSpec, TransformSpec], ...]
    # The rep's diatonic transposition (common.episode_transposition): a carrier that seats at an
    # opening octave adds the octave its transposed opening degree wraps into (`octave_carry`).
    trans: int = 0


def _build_rep_frame(
    *,
    ctx: _EpisodeContext,
    r: int,
    cumulative_offset: Fraction,
) -> _RepFrame:
    """Resolve this rep's leader/follower roles and render span, applying the
    dominant-prep swap so a pedal rep rides the bass."""
    spec = ctx.spec
    leader_voice: int = (
        spec.lead_voice if r < ctx.exchange_at
        else ctx.pair_other(spec.lead_voice)
    )
    follower_voice: int = ctx.pair_other(leader_voice)
    rep_onset: Fraction = ctx.episode_onset + cumulative_offset
    is_last_rep: bool = (r == spec.repetition_count - 1)
    rep_end: Fraction = min(
        ctx.episode_end if is_last_rep and spec.target_pitch_level is None
        else rep_onset + ctx.statement_span,
        ctx.episode_end,
    )
    n_notes: int = spec.fragmentation_schedule[r]
    # Illegal-overrun guard, the twin of _render_repetition's UNDERFILL assert (fix-at-source, no
    # fallback): a rep that OPENS at or past the episode's end has no span to render at all, and
    # every reader downstream of here -- the prep-span test first -- is handed an empty window.
    # Before #0505 this was a message-less `assert start < end` two calls down, so the operator
    # got `FAILED: AssertionError` and nothing else.
    assert rep_onset < ctx.episode_end, (
        f"episode fill OVERRUNS its gap: rep {r} of {spec.repetition_count} opens at "
        f"{rep_onset}, at or past the episode's end {ctx.episode_end} (the episode opens at "
        f"{ctx.episode_onset}, one statement spans {ctx.statement_span}, transforms "
        f"{list(spec.transform_schedule)}, fragmentation {list(spec.fragmentation_schedule)}). "
        f"The count is the PLANNER's, sized against `episode_planner_schedule._max_planned` "
        f"(episode_planner_build._fill_schedule), while the offset is the RENDERER's and each rep "
        f"advances by what its PATH realised -- a certified exchange or arpeggio by one span "
        f"whatever its transform, the generic path by two under an augment. A rep advancing MORE "
        f"than `_max_planned` charged it is the only way a gap fills before its last statement "
        f"opens. That disagreement is #0499's, measured there; do not repair it here by trimming "
        f"the count, which drops statements the plan owes.")

    is_prep_rep: bool = _span_is_dominant_prep(
        harmonic_grid=ctx.harmonic_grid, start=rep_onset, end=rep_end,
    )
    if is_prep_rep and follower_voice != ctx.bottom_voice:
        leader_voice, follower_voice = follower_voice, leader_voice
    return _RepFrame(
        r=r,
        leader_voice=leader_voice, follower_voice=follower_voice,
        rep_onset=rep_onset, is_last_rep=is_last_rep,
        rep_end=rep_end,
        n_notes=n_notes, is_prep_rep=is_prep_rep,
    )


def _build_rep_slice(
    *,
    ctx: _EpisodeContext,
    r: int,
    frame: _RepFrame,
) -> _RepSlice:
    """Fragment + transpose the skeleton, compute the per-voice pitch-level
    ranges and base anchors, and pick the transform pairs for the back-off."""
    spec = ctx.spec
    scoring = ctx.scoring
    leader_voice = frame.leader_voice
    follower_voice = frame.follower_voice
    upper_deg: tuple[int, ...] = spec.skeleton.upper_degrees[:frame.n_notes]
    upper_dur: tuple[Fraction, ...] = spec.skeleton.upper_durations[:frame.n_notes]
    upper_pls: tuple[int, ...] = spec.skeleton.upper_pitch_levels[:frame.n_notes]
    upper_span: Fraction = sum(upper_dur, Fraction(0))
    lower_deg, lower_dur, lower_pls = _slice_lower_to_span(
        skeleton=spec.skeleton, target_span=upper_span,
    )
    trans: int = rep_transposition(
        spec=spec, rep=r, onset=frame.rep_onset, statement_span=ctx.statement_span,
        bar_length=ctx.bar_length)
    upper_deg_t, upper_pls_t = _transpose_voice(
        degrees=upper_deg, pitch_levels=upper_pls, diatonic_steps=trans,
    )
    lower_deg_t, lower_pls_t = _transpose_voice(
        degrees=lower_deg, pitch_levels=lower_pls, diatonic_steps=trans,
    )
    # The (leader, follower) rhythm transforms scheduled for this rep.
    leader_transform: TransformSpec = _get_transform(
        name=ctx.spec.transform_schedule[r], transforms=ctx.transforms)
    follower_transform: TransformSpec = _get_transform(
        name=ctx.spec.follower_transform_schedule[r], transforms=ctx.transforms)
    upper_opening = upper_deg_t[0]
    lower_opening = lower_deg_t[0]
    # The bounds AND the octave they are measured in (#0426). The planner assigned
    # opening_octave for the voice's UNTRANSPOSED line; a rep that hands a line to the other
    # voice -- an exchange rep, or a dominant-prep rep whose roles swap so the pedal rides the
    # bass -- gives this voice the OTHER line's opening degree, and `_pl_range_and_octave`
    # re-anchors to an octave that lands inside the band. Discarding that octave and realising
    # from the planner's applies the bounds a whole octave from the frame they were measured in,
    # and the line leaves its band -- the wrapper that did exactly that is deleted (#0435, which
    # found the free tail making the same mistake). Carried here once so the solve,
    # the store, the pedal crossing test and the cross-rep boundary all read the same anchor.
    pl_low_upper, pl_high_upper, leader_anchor_oct = _pl_range_and_octave(
        spec=spec, voice=leader_voice,
        opening_degree=upper_opening, key=ctx.key,
        instrument_range=(
            scoring.assignments[leader_voice].sounding_low,
            scoring.assignments[leader_voice].sounding_high,
        ),
    )
    pl_low_lower, pl_high_lower, follower_anchor_oct = _pl_range_and_octave(
        spec=spec, voice=follower_voice,
        opening_degree=lower_opening, key=ctx.key,
        instrument_range=(
            scoring.assignments[follower_voice].sounding_low,
            scoring.assignments[follower_voice].sounding_high,
        ),
    )
    phrase_start = r / max(spec.repetition_count, 1)
    phrase_end = (r + 1) / max(spec.repetition_count, 1)
    leader_base_pos: int = leader_anchor_oct * 7 + (upper_opening - 1)
    follower_base_pos: int = follower_anchor_oct * 7 + (lower_opening - 1)
    # The PAIR's body test (stage M4: S64 per pair, never scoring-wide): two players.
    is_consort: bool = scoring.voice_bodies()[leader_voice] != scoring.voice_bodies()[follower_voice]
    return _RepSlice(
        upper_dur=upper_dur, lower_dur=lower_dur,
        upper_deg=upper_deg, upper_pls=upper_pls,
        lower_deg=lower_deg, lower_pls=lower_pls,
        upper_deg_t=upper_deg_t, upper_pls_t=upper_pls_t,
        lower_deg_t=lower_deg_t, lower_pls_t=lower_pls_t,
        upper_opening=upper_opening, lower_opening=lower_opening,
        pl_low_upper=pl_low_upper, pl_high_upper=pl_high_upper,
        pl_low_lower=pl_low_lower, pl_high_lower=pl_high_lower,
        phrase_start=phrase_start, phrase_end=phrase_end,
        leader_base_pos=leader_base_pos, follower_base_pos=follower_base_pos,
        leader_anchor_oct=leader_anchor_oct, follower_anchor_oct=follower_anchor_oct,
        leader_cap=scoring.voice_capability(leader_voice),
        follower_cap=scoring.voice_capability(follower_voice),
        is_consort=is_consort,
        leader_transform=leader_transform,
        follower_transform=follower_transform,
        trans=trans,
        transform_pairs=(
            (leader_transform, follower_transform),
            (_get_transform(name="original", transforms=ctx.transforms),
             _get_transform(name="original", transforms=ctx.transforms)),
        ),
    )
