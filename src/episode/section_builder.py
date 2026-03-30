"""Build a sequence of EpisodeSpecs from a tonal plan.

The section builder converts a high-level tonal plan (list of
transposition intervals and bar counts) into fully specified
EpisodeSpecs ready for the renderer.  Transform schedules,
fragmentation, voice exchange, and register allocation are
all resolved here.

Designed to be called by both the demo CLI and the planner.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain import EpisodeSpec, PairedSkeleton
from episode.episode_planner import (
    _compute_fragmentation_schedule,
    _statement_span,
    voice_exchange_viable,
)
from subject_generator.metre import bar_length as compute_bar_length


# ---------------------------------------------------------------------------
# Tonal plan
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class EpisodePlan:
    """One episode in a tonal plan.

    *transposition*: diatonic interval per sequential repetition.
    *bridge_steps*: diatonic distance the free tail must traverse to
    reach the next episode's register.  0 = no free tail.
    """
    bars: int
    transposition: int
    bridge_steps: int = 0


# Standard density arc: original → diminish_one → diminish_two → aggressive.
DENSITY_ARC: tuple[str, ...] = (
    "original",
    "diminish_one",
    "diminish_two",
    "diminish_aggressive",
)


# ---------------------------------------------------------------------------
# Transform schedules
# ---------------------------------------------------------------------------


def build_transform_schedules(
    n_reps: int,
    arc: tuple[str, ...] = DENSITY_ARC,
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Build leader and follower transform schedules for *n_reps*.

    Both voices walk up the density arc but use different transforms
    at each rep so their subdivisions interlock.  Rep 0: both original
    (establishment).  Later reps: leader takes even-indexed arc levels,
    follower takes odd-indexed.
    """
    last: int = len(arc) - 1
    leader: list[str] = []
    follower: list[str] = []
    for r in range(n_reps):
        if r == 0:
            leader.append(arc[0])
            follower.append(arc[0])
        else:
            level: int = min(r, last)
            # Leader and follower pick different transforms from the arc.
            # Leader: current level.  Follower: adjacent level (never same).
            leader.append(arc[level])
            alt: int = level - 1 if level > 1 else min(level + 1, last)
            follower.append(arc[alt])
    return tuple(leader), tuple(follower)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def build_episode_specs(
    plan: list[EpisodePlan],
    skeleton: PairedSkeleton,
    home_key: str,
    metre: tuple[int, int],
    scope: str,
    register: dict[int, tuple[int, int]],
    upper_octave: int,
    lower_octave: int,
    lead_voice: int = 0,
    start_bar: int = 1,
    gap_bars: int = 1,
) -> list[EpisodeSpec]:
    """Convert a tonal plan into a list of EpisodeSpecs.

    Each EpisodePlan entry becomes one EpisodeSpec.  If *bridge_steps*
    is nonzero, the sequential content is shortened to leave a free
    tail that bridges the register gap to the next episode.
    """
    bar_len: Fraction = compute_bar_length(metre=metre)
    span: Fraction = _statement_span(skeleton=skeleton, metre=metre)
    beat: Fraction = Fraction(1, metre[1])

    # Running PL offset across episodes.
    pl_offset: int = 0

    specs: list[EpisodeSpec] = []
    current_bar: int = start_bar

    for ep in plan:
        total_time: Fraction = ep.bars * bar_len

        # Reserve time for free tail: 1 beat per diatonic step to bridge.
        free_tail_beats: int = abs(ep.bridge_steps)
        free_tail_time: Fraction = beat * free_tail_beats
        sequential_time: Fraction = total_time - free_tail_time
        assert sequential_time > Fraction(0), (
            f"bridge_steps {ep.bridge_steps} requires {free_tail_time} "
            f"but episode is only {total_time}"
        )

        n_reps: int = max(1, int(sequential_time / span))

        frag_schedule: tuple[int, ...] = _compute_fragmentation_schedule(
            skeleton=skeleton, repetition_count=n_reps, scope=scope,
        )

        leader_names, follower_names = build_transform_schedules(
            n_reps=n_reps,
        )

        exchange: int | None = (
            n_reps // 2
            if n_reps >= 3 and voice_exchange_viable(skeleton=skeleton, register=register)
            else None
        )

        # Target PL for the free tail.  The tail connects the sequential
        # content's ending register to the next episode's starting register.
        target_pl: tuple[int, int] | None = None
        if ep.bridge_steps != 0:
            target_pl = (ep.bridge_steps, ep.bridge_steps)

        specs.append(EpisodeSpec(
            start_bar=current_bar,
            bars=ep.bars,
            from_key=home_key,
            to_key=home_key,
            lead_voice=lead_voice,
            skeleton=skeleton,
            transposition_interval=ep.transposition,
            repetition_count=n_reps,
            fragmentation_schedule=frag_schedule,
            transform_schedule=leader_names,
            follower_transform_schedule=follower_names,
            register=register,
            opening_octave={0: upper_octave, 1: lower_octave},
            pl_offset=pl_offset,
            exchange_at=exchange,
            target_pitch_level=target_pl,
        ))

        # Advance PL offset: sequential drift + bridge.
        ep_drift: int = ep.transposition * (n_reps - 1)
        pl_offset += ep_drift + ep.bridge_steps

        current_bar += ep.bars + gap_bars

    return specs
