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
    DeviceSchedule,
    DramaturgicArc,
    EpisodeSpec,
    GeneratedSubjectPair,
    PairedSkeleton,
    Scoring,
)
from common import voice_layout
from common.voice_layout import VoiceLayout
from episode.episode_planner_gaps import _key_at_bar
from episode.episode_planner_octaves import _compute_octaves
from episode.episode_planner_register import _compute_register
from episode.episode_planner_schedule import (
    _compute_fragmentation_schedule,
    _compute_total_planned,
    _statement_span,
)
from episode.episode_planner_skeleton import (
    _select_skeleton,
    voice_exchange_viable,
)
from episode.episode_planner_transposition import transposition_for
from episode.rhythm_transform import TransformSpec, select_transform

logger: logging.Logger = logging.getLogger(__name__)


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


def _fill_schedule(
    *,
    skeleton: PairedSkeleton,
    available: Fraction,
    statement_span: Fraction,
    trans_interval: int,
    scope: str,
    episode_tension: float,
    transforms: list[TransformSpec],
    metre: tuple[int, int],
    gap_start: int,
    gap_bars: int,
) -> tuple[int, tuple[int, ...], tuple[str, ...], bool]:
    """Whole statements tiling the gap, plus whether a directed free tail is needed.

    n_reps is the number of whole statement-spans that fit (floor, >= 1), so a
    statement is never truncated below the joint-solver's 2-knot floor (the
    sliver-rep crash) -- the sub-span left over is the free tail's, not a padded
    last rep. A modulating sequence is additionally drift-capped: past the cap the
    free tail also takes over (a long one would dive off the instrument). The free
    tail is DIRECTED voice-leading (#0024), never the static grid-pad the
    illegal-stretch assert forbids. When the statements cover the gap exactly / over-
    run it (no tail), the final statement is forced FULL so it reaches or overruns
    the boundary and is R016-truncated (a clip), never grid-padded. Returns
    (n_reps, frag_schedule, transform_schedule, drift_capped)."""
    n_reps: int = max(1, int(available / statement_span))
    if trans_interval != 0:
        n_reps = min(n_reps, EPISODE_DRIFT_CAP_DIATONIC // abs(trans_interval) + 1)
    frag_schedule: tuple[int, ...] = _compute_fragmentation_schedule(
        skeleton=skeleton, repetition_count=n_reps, scope=scope,
        tension=episode_tension,
    )
    transform_schedule: tuple[str, ...] = _build_transform_schedule(
        skeleton=skeleton, frag_schedule=frag_schedule, n_reps=n_reps,
        scope=scope, episode_tension=episode_tension, transforms=transforms,
    )
    total_planned: Fraction = _compute_total_planned(
        skeleton=skeleton, frag_schedule=frag_schedule,
        transform_schedule=transform_schedule, metre=metre,
    )
    drift_capped: bool = total_planned < available
    if drift_capped:
        logger.info(
            "episode at bar %d: %d-bar gap leaves a remainder past %d whole "
            "statements; the directed free tail fills it",
            gap_start, gap_bars, n_reps,
        )
    elif frag_schedule:
        full_notes: int = len(skeleton.upper_degrees)
        frag_schedule = (*frag_schedule[:-1], full_notes)
        transform_schedule = _build_transform_schedule(
            skeleton=skeleton, frag_schedule=frag_schedule, n_reps=n_reps,
            scope=scope, episode_tension=episode_tension, transforms=transforms,
        )
    return n_reps, frag_schedule, transform_schedule, drift_capped


def _exchange_and_compound(
    *,
    schedule: DeviceSchedule | None,
    pair: GeneratedSubjectPair,
    gap_idx: int,
    n_reps: int,
    skeleton: PairedSkeleton,
    register: dict[int, tuple[int, int]],
) -> tuple[int | None, int | None, bool]:
    """(exchange_interval, exchange_at, compound_episode) for one gap.

    The duetto EXHIBITS a certified double-counterpoint interval (bicinium_genre.md Device B),
    cycling the scheduled 8/10/12 across the EXCHANGE episodes and FORCING the exchange (dropping the
    ambitus `voice_exchange_viable` gate -- the certified interval lift, not a register swap, makes it
    clean). Device E interleave (S3.3b): when implied polyphony is scheduled, ODD-index gaps carry the
    compound two-band texture (no exchange) and EVEN-index gaps exhibit an exchange -- so no episode is
    both, the near-3-voice texture interleaves with the exchange displays, and the exchange count thins
    toward "each roughly once" (operator 2026-08-24). Every non-duetto genre has no schedule, so it
    takes the generic ambitus-chosen exchange, byte-identical."""
    certified_intervals: tuple[int, ...] = (
        tuple(i for i in schedule.deploy_exchange if i in pair.invertible_at)
        if schedule is not None else ()
    )
    schedule_compound: bool = schedule is not None and schedule.implied_polyphony
    if schedule_compound and gap_idx % 2 == 1:  # lawcheck: L028 gap-index parity (odd/even), an identity, not cross-unit arithmetic
        return None, None, True
    if certified_intervals:
        # Two plain indices selecting an interval: exch_ord is the gap's position among the exchange
        # episodes (every 2nd gap when compound is interleaved), then a cyclic index into the list.
        exch_ord: int = gap_idx // 2 if schedule_compound else gap_idx  # lawcheck: L028 gap-index step, an identity like degree % 7, not cross-unit arithmetic
        return certified_intervals[exch_ord % len(certified_intervals)], n_reps // 2, False  # lawcheck: L028 cyclic index into the certified-interval list, not cross-unit arithmetic
    exchange: int | None = (
        n_reps // 2
        if n_reps >= 3 and voice_exchange_viable(skeleton=skeleton, register=register)
        else None
    )
    return None, exchange, False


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
    schedule: DeviceSchedule | None = None,
) -> EpisodeSpec | None:
    """Plan one gap into an EpisodeSpec, or None for a zero-bar gap. `schedule` carries the
    duetto's device exhibition (bicinium_genre.md Device B); None for every other genre."""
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

    # 4. Repetition count -- GROW real statements to cover the whole gap; never
    # floor-and-stretch (the former contract that produced the noodling).
    available: Fraction = gap_bars * bl
    statement_span: Fraction = _statement_span(skeleton=skeleton, metre=pair.metre)

    # Episode tension (v1.1 item 3): the arc value at the gap's first bar drives
    # fragmentation acceleration and rhythm-transform density. Computed before the
    # fill so the grow loop reads it.
    tension_idx: int = min(max(gap_start - 1, 0), len(arc.tension_curve) - 1)
    episode_tension: float = arc.tension_curve[tension_idx]

    # 5-6. Fill: whole statements tile the gap; a directed free tail takes any
    # remainder (never a static pad, never a sliver last rep). See _fill_schedule.
    n_reps, frag_schedule, transform_schedule, drift_capped = _fill_schedule(
        skeleton=skeleton, available=available, statement_span=statement_span,
        trans_interval=trans_interval, scope=scope, episode_tension=episode_tension,
        transforms=transforms, metre=pair.metre, gap_start=gap_start,
        gap_bars=gap_bars,
    )

    # 7. Lead of the skeleton's outer pair alternates between the two
    # outer voices, starting at the bottom voice. For two voices that is
    # {1, 0}; for a three-voice consort {2, 0} (the middle voice is
    # layered, not a skeleton line -- three_voice_texture.md T1b). Both are the
    # layout's OUTER seats, named rather than re-derived as `voice_count - 1` (#0156);
    # the lead may be the LOW voice, so it is never collapsed to the top.
    layout: VoiceLayout = voice_layout.dense(voice_count=voice_count)
    lead_voice: int = layout.bass if gap_idx % 2 == 0 else layout.top

    # 8. Register and octaves
    register: dict[int, tuple[int, int]] = _compute_register(
        arc=arc, scoring=scoring, total_bars=total_bars,
        voice_count=voice_count, bar=gap_start,
    )
    octaves: dict[int, list[int]] = _compute_octaves(
        skeleton=skeleton, key=from_key, register=register,
        voice_count=voice_count, lead_voice=lead_voice,
    )

    # Follower schedule: mirrors the leader. Kept deliberately (operator ruling 2026-09-15): revisit
    # only if an ear complaint names the episodes, and then measure Bach's follower transforms first.
    follower_schedule: tuple[str, ...] = transform_schedule

    exchange_interval, exchange, compound_episode = _exchange_and_compound(
        schedule=schedule, pair=pair, gap_idx=gap_idx, n_reps=n_reps,
        skeleton=skeleton, register=register,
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
        exchange_interval=exchange_interval,
        # Device D (bicinium_genre.md S3.3a): the pseudo-third-voice swell rides the 10th-exchange
        # episode -- double counterpoint at the tenth is what licenses the added third-in-thirds
        # (Fux). Gated to interval==10 (the 12th gives a different, non-3rd doubling) and to the
        # duetto's own knob, so it never fires for another genre or another interval.
        pseudo_third_voice=(
            schedule is not None
            and schedule.pseudo_third_voice
            and exchange_interval == 10
        ),
        implied_polyphony=compound_episode,
        # Drift-capped episodes end in a directed free tail that
        # settles near the final statement's own anchor (the next
        # span re-anchors independently).
        target_pitch_level=(0, 0) if drift_capped else None,
    )
