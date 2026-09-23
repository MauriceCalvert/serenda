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
    DevelopmentPlan,
    DeviceSchedule,
    DramaturgicArc,
    EntrySpec,
    EpisodeSpec,
    EXCHANGE_DEVICES,
    ExhibitionLedger,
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
from episode.episode_planner_material import (  # noqa: F401
    lead_for_gap,
    next_entry_after,
    preference_for,
    previous_entry_before,
    seams_of,
    skeleton_for,
)
from episode.episode_planner_skeleton import (  # noqa: F401
    extract_all_skeletons,
    extract_paired_skeleton,
    voice_exchange_viable,
)
from episode.episode_planner_schedule import (  # noqa: F401
    FRAGMENTATION_TENSION_THRESHOLD,
    _compute_fragmentation_schedule,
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
    development: DevelopmentPlan,
    recap_bar: int,
    ledger: ExhibitionLedger | None = None,
    schedule: DeviceSchedule | None = None,
) -> list[EpisodeSpec]:
    """Return EpisodeSpecs filling every gap between entries and cadences.

    A gap is a contiguous bar range not covered by any EntrySpec or CadenceSpec. Zero-bar gaps
    produce no episode.

    ONE GAP IS ONE BLOCK (fingerprints W1): the development's walk gave every panel its own
    `panel_start` entry, so a ground block's trailing link and the panel after it are always two
    gaps, each realising one walked device. `split_gaps_at_journeys` stays as a GUARD -- with
    every arrival on a block boundary it never cuts -- rather than as the mechanism.
    `development` names each gap's device, `ledger` which certified exchange each exchange-capable
    panel exhibits, and `schedule` carries the duetto's device knobs (bicinium_genre.md Device
    B/E); None for every other genre.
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
    panels_seen: int = 0

    for gap_idx, (gap_start, gap_bars) in enumerate(gaps):
        device: str = development.device_at_gap(
            gap_start=gap_start, recap_bar=recap_bar)
        panel_ordinal: int | None = None
        if device in EXCHANGE_DEVICES:
            panel_ordinal = panels_seen
            panels_seen += 1
        episode: EpisodeSpec | None = _plan_one_episode(
            gap_idx=gap_idx, gap_start=gap_start, gap_bars=gap_bars,
            key_journey=key_journey, skeletons=skeletons, pair=pair,
            voice_count=voice_count, total_bars=total_bars, arc=arc,
            scoring=scoring, scope=scope, bl=bl, transforms=transforms,
            device=device,
            previous_entry=previous_entry_before(entries=entries, bar=gap_start),
            next_entry=next_entry_after(entries=entries, bar=gap_start + gap_bars),
            panel_ordinal=panel_ordinal, ledger=ledger,
            schedule=schedule,
        )
        if episode is not None:
            episodes.append(episode)

    _assert_exhibition_fits(ledger=ledger, panels=panels_seen)
    return episodes


def _assert_exhibition_fits(*, ledger: ExhibitionLedger | None, panels: int) -> None:
    """A walk that gave fewer exchange-capable panels than the exhibition owes is a REFUSAL.

    `development_draw.draw_development` conditions the draw on exactly this count, and the layout
    keeps every walked panel as ONE block, so reaching here means a panel the walk had never
    reached an episode gap -- a defect, not an unlucky seed. Never a dropped combination (L021)."""
    owed: int = 0 if ledger is None else len(ledger.exchanges())
    assert panels >= owed, (
        f"the exhibition owes {owed} voice exchange(s) and the walk's tiling gave {panels} "
        f"exchange-capable panel(s): the conditioned walk should have made this impossible "
        f"(development_draw.draw_development draws until the count is met), so this is a layout "
        f"defect -- never a dropped combination")
