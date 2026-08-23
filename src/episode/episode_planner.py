"""Plan episodes filling every gap between entries and cadences.

Extracts paired skeletons from the Kopfmotiv+CS, determines sequential
transposition, fragmentation schedule, rhythm transforms, and voice
assignment.  See docs/Tier4_Specs/episode_planner_v2.md.

Facade: the implementation lives in cohesive sibling modules; the public
names (and the private helpers other modules and tests import) are
re-exported here so every importer resolves unchanged.
"""
from __future__ import annotations

import logging
from fractions import Fraction

from common.domain import (
    CadenceSpec,
    DeviceSchedule,
    DramaturgicArc,
    EntrySpec,
    EpisodeSpec,
    GeneratedSubjectPair,
    PairedSkeleton,
    Scoring,
)
from theory.metre import bar_length as compute_bar_length

# Re-exported on the facade so every importer and white-box test resolves
# `from episode.episode_planner import X` unchanged after the M008 split.
from episode.episode_planner_transposition import (  # noqa: F401
    _FIFTHS_POS,
    _key_distance,
    transposition_for,
)
from episode.episode_planner_gaps import (  # noqa: F401
    _find_gaps,
    _key_at_bar,
    split_gaps_at_journeys,
)
from episode.episode_planner_zone import (  # noqa: F401
    _extract_zone_cs,
    _zone_cs_note_count,
    _zone_indices,
    _zone_viable,
)
from episode.episode_planner_offset import (  # noqa: F401
    _best_rhythmic_offset,
    _onset_list,
)
from episode.episode_planner_skeleton import (  # noqa: F401
    _select_skeleton,
    extract_all_skeletons,
    extract_paired_skeleton,
    voice_exchange_viable,
)
from episode.episode_planner_schedule import (  # noqa: F401
    FRAGMENTATION_TENSION_THRESHOLD,
    _compute_fragmentation_schedule,
    _compute_total_planned,
    _min_upper_for_lower_two,
    _statement_span,
)
from episode.episode_planner_register import (  # noqa: F401
    _MIN_REGISTER_WIDTH,
    _compute_register,
)
from episode.episode_planner_octaves import (  # noqa: F401
    _assign_octaves,
    _compute_octaves,
)
from episode.episode_planner_build import _plan_one_episode
from episode.rhythm_transform import load_transforms

logger: logging.Logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Public: plan_episodes
# ---------------------------------------------------------------------------


def plan_episodes(
    entries: list[EntrySpec],
    cadences: list[CadenceSpec],
    key_journey: list[tuple[int, str]],
    pair: GeneratedSubjectPair,
    voice_count: int,
    total_bars: int,
    arc: DramaturgicArc,
    scoring: Scoring,
    scope: str,
    schedule: DeviceSchedule | None = None,
) -> list[EpisodeSpec]:
    """Return EpisodeSpecs filling every gap between entries and cadences.

    A gap is a contiguous bar range not covered by any EntrySpec or
    CadenceSpec.  Zero-bar gaps produce no episode. `schedule` carries the duetto's
    device exhibition (bicinium_genre.md Device B); None for every other genre.
    """
    assert len(key_journey) >= 1, "key_journey must have at least one entry"
    assert total_bars >= 1, f"total_bars must be >= 1, got {total_bars}"
    assert voice_count >= 2, f"voice_count must be >= 2, got {voice_count}"

    gaps: list[tuple[int, int]] = _find_gaps(
        entries=entries, cadences=cadences, total_bars=total_bars,
    )

    gaps = split_gaps_at_journeys(gaps=gaps, key_journey=key_journey)

    if not gaps:
        return []

    skeletons: dict[str, PairedSkeleton] = extract_all_skeletons(pair=pair)
    bl: Fraction = compute_bar_length(metre=pair.metre)
    transforms = load_transforms()

    episodes: list[EpisodeSpec] = []

    for gap_idx, (gap_start, gap_bars) in enumerate(gaps):
        episode: EpisodeSpec | None = _plan_one_episode(
            gap_idx=gap_idx, gap_start=gap_start, gap_bars=gap_bars,
            key_journey=key_journey, skeletons=skeletons, pair=pair,
            voice_count=voice_count, total_bars=total_bars, arc=arc,
            scoring=scoring, scope=scope, bl=bl, transforms=transforms,
            schedule=schedule,
        )
        if episode is not None:
            episodes.append(episode)

    return episodes
