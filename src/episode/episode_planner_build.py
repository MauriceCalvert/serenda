"""Build one EpisodeSpec for a single gap.

Holds the per-gap planning body factored out of plan_episodes: key
resolution, skeleton selection, transposition, repetition count with drift
cap, fragmentation and transform schedules, register/octaves, and the
EpisodeSpec assembly.  Split out of episode_planner for M008 size.
"""
from __future__ import annotations

import logging
from fractions import Fraction

from common.constants import EPISODE_DRIFT_CAP_DIATONIC
from common.domain import (
    DramaturgicArc,
    EpisodeSpec,
    GeneratedSubjectPair,
    PairedSkeleton,
    Scoring,
)
from episode.episode_planner_gaps import _key_at_bar
from episode.episode_planner_octaves import _compute_octaves
from episode.episode_planner_register import _compute_register
from episode.episode_planner_schedule import (
    _compute_fragmentation_schedule,
    _compute_total_planned,
)
from episode.episode_planner_skeleton import (
    _select_skeleton,
    voice_exchange_viable,
)
from episode.episode_planner_transposition import transposition_for
from episode.rhythm_transform import TransformSpec, select_transform

logger: logging.Logger = logging.getLogger(__name__)

# Bound on the repetition-reduction loop that trims a plan to fit its gap.
_MAX_REDUCTION_ITERATIONS: int = 10


def _build_transform_schedule(
    skeleton: PairedSkeleton,
    frag_schedule: tuple[int, ...],
    n_reps: int,
    scope: str,
    episode_tension: float,
    transforms: list[TransformSpec],
) -> tuple[str, ...]:
    """Per-repetition leader transform names, never repeating the previous."""
    transform_names: list[str] = []
    prev_name: str | None = None
    for r in range(n_reps):
        t = select_transform(
            repetition_index=r,
            total_repetitions=n_reps,
            base_durations=skeleton.upper_durations[:frag_schedule[r]],
            scope=scope,
            previous_transform=prev_name,
            transforms=transforms,
            tension=episode_tension,
        )
        transform_names.append(t.name)
        prev_name = t.name
    return tuple(transform_names)


def _reduce_to_fit(
    skeleton: PairedSkeleton,
    n_reps: int,
    frag_schedule: tuple[int, ...],
    transform_schedule: tuple[str, ...],
    total_planned: Fraction,
    available: Fraction,
    scope: str,
    episode_tension: float,
    transforms: list[TransformSpec],
    metre: tuple[int, int],
) -> tuple[int, tuple[int, ...], tuple[str, ...], Fraction]:
    """Drop repetitions until the plan fits *available* (or the floor of 1).

    Returns the reduced (n_reps, frag_schedule, transform_schedule,
    total_planned).  Bounded by _MAX_REDUCTION_ITERATIONS.
    """
    iteration: int = 0
    while total_planned > available and n_reps > 1 and iteration < _MAX_REDUCTION_ITERATIONS:
        n_reps -= 1
        frag_schedule = _compute_fragmentation_schedule(
            skeleton=skeleton, repetition_count=n_reps, scope=scope,
            tension=episode_tension,
        )
        transform_schedule = _build_transform_schedule(
            skeleton=skeleton, frag_schedule=frag_schedule, n_reps=n_reps,
            scope=scope, episode_tension=episode_tension, transforms=transforms,
        )
        total_planned = _compute_total_planned(
            skeleton=skeleton,
            frag_schedule=frag_schedule,
            transform_schedule=transform_schedule,
            metre=metre,
        )
        iteration += 1
    return n_reps, frag_schedule, transform_schedule, total_planned


def _plan_one_episode(
    gap_idx: int,
    gap_start: int,
    gap_bars: int,
    key_journey: list[tuple[int, str]],
    skeletons: dict[str, PairedSkeleton],
    pair: GeneratedSubjectPair,
    voice_count: int,
    total_bars: int,
    arc: DramaturgicArc,
    scoring: Scoring,
    scope: str,
    bl: Fraction,
    transforms: list[TransformSpec],
) -> EpisodeSpec | None:
    """Plan one gap into an EpisodeSpec, or None for a zero-bar gap."""
    if gap_bars <= 0:
        return None

    # 1. Determine keys
    from_key: str = _key_at_bar(key_journey=key_journey, bar=gap_start)
    to_key: str = _key_at_bar(
        key_journey=key_journey, bar=gap_start + gap_bars - 1,
    )

    # 2. Select skeleton
    skeleton: PairedSkeleton = _select_skeleton(
        skeletons=skeletons, episode_index=gap_idx,
    )

    # 3. Transposition interval
    trans_interval: int = transposition_for(
        from_key=from_key, to_key=to_key, bars=gap_bars,
    )

    # 4. Repetition count
    available: Fraction = gap_bars * bl
    # floor: guarantees total_planned <= available.  The renderer
    # extends the last repetition's grid to fill any remainder --
    # the solver stretches the final statement naturally.
    n_reps: int = max(1, int(available / skeleton.total_duration))

    # Sequential drift cap (v1_5 N4): every repetition transposes
    # by trans_interval, so the cumulative drift is
    # |trans| * (n_reps - 1) -- unbounded on the long gaps the
    # OD-B cadence demotion creates, and a long sequence dove a
    # fifth below the instrument (knots widen the solver's range).
    # Bach sequences run 2-4 statements and then change fabric:
    # cap the drift and hand the remaining bars to the directed
    # free tail, which recenters on the last statement's frame.
    max_drift_reps: int = (
        EPISODE_DRIFT_CAP_DIATONIC // abs(trans_interval) + 1
        if trans_interval != 0
        else n_reps
    )
    drift_capped: bool = n_reps > max_drift_reps
    n_reps = min(n_reps, max_drift_reps)

    # Episode tension (v1.1 item 3): the arc value at the gap's
    # first bar drives fragmentation acceleration and rhythm
    # transform density.
    tension_idx: int = min(max(gap_start - 1, 0), len(arc.tension_curve) - 1)
    episode_tension: float = arc.tension_curve[tension_idx]

    # 5. Fragmentation schedule
    frag_schedule: tuple[int, ...] = _compute_fragmentation_schedule(
        skeleton=skeleton, repetition_count=n_reps, scope=scope,
        tension=episode_tension,
    )

    # 6. Transform schedule
    transform_schedule: tuple[str, ...] = _build_transform_schedule(
        skeleton=skeleton, frag_schedule=frag_schedule, n_reps=n_reps,
        scope=scope, episode_tension=episode_tension, transforms=transforms,
    )

    # Duration accounting (spec section 4)
    total_planned: Fraction = _compute_total_planned(
        skeleton=skeleton,
        frag_schedule=frag_schedule,
        transform_schedule=transform_schedule,
        metre=pair.metre,
    )

    # Reduce repetitions if plan exceeds available bars
    n_reps, frag_schedule, transform_schedule, total_planned = _reduce_to_fit(
        skeleton=skeleton, n_reps=n_reps, frag_schedule=frag_schedule,
        transform_schedule=transform_schedule, total_planned=total_planned,
        available=available, scope=scope, episode_tension=episode_tension,
        transforms=transforms, metre=pair.metre,
    )

    # A gap shorter than a single statement span arises when a longer
    # subject grows entry_bars and the tiling leaves a 1-bar connective
    # between an entry and a cadence. One statement is the floor (the
    # span is fixed and n_reps cannot drop below 1), so it cannot be
    # reduced further; the renderer clips the statement to the episode
    # boundary via R016 truncation (rep_end = min(episode_end, ...)),
    # exactly as it clips episode tails. D015: a short gap is a
    # fillable connective, not an instability -- emit the single
    # statement and let the boundary truncate it.
    if total_planned > available:
        logger.info(
            "episode at bar %d: gap %s shorter than one statement span "
            "%s; the single statement is truncated to the gap boundary "
            "(R016)",
            gap_start, available, total_planned,
        )

    # 7. Lead of the skeleton's outer pair alternates between the two
    # outer voices, starting at the bottom voice. For two voices that is
    # {1, 0}; for a three-voice consort {2, 0} (the middle voice is
    # layered, not a skeleton line -- three_voice_texture.md T1b).
    lead_voice: int = (voice_count - 1) if gap_idx % 2 == 0 else 0

    # 8. Register and octaves
    register: dict[int, tuple[int, int]] = _compute_register(
        arc=arc, scoring=scoring, total_bars=total_bars,
        voice_count=voice_count, bar=gap_start,
    )
    octaves: dict[int, list[int]] = _compute_octaves(
        skeleton=skeleton, key=from_key, register=register,
        voice_count=voice_count, lead_voice=lead_voice,
    )

    # Follower schedule: placeholder -- mirrors leader for now.
    # The planner should eventually choose complementary transforms.
    follower_schedule: tuple[str, ...] = transform_schedule

    exchange: int | None = (
        n_reps // 2
        if n_reps >= 3 and voice_exchange_viable(skeleton=skeleton, register=register)
        else None
    )

    opening_oct: dict[int, int] = {
        v: octaves[v][0] for v in octaves
    }

    return EpisodeSpec(
        start_bar=gap_start,
        bars=gap_bars,
        from_key=from_key,
        to_key=to_key,
        lead_voice=lead_voice,
        skeleton=skeleton,
        transposition_interval=trans_interval,
        repetition_count=n_reps,
        fragmentation_schedule=frag_schedule,
        transform_schedule=transform_schedule,
        follower_transform_schedule=follower_schedule,
        register=register,
        opening_octave=opening_oct,
        exchange_at=exchange,
        # Drift-capped episodes end in a directed free tail that
        # settles near the final statement's own anchor (the next
        # section re-anchors independently).
        target_pitch_level=(0, 0) if drift_capped else None,
    )
