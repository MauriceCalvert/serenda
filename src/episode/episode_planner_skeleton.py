"""Paired-skeleton extraction and per-episode selection.

Assembles the two-voice structural skeleton (subject zone + concurrent CS)
for each subject zone, cycles skeleton sources across episodes, and decides
whether voice exchange is feasible for a skeleton against a register.  The
zone indexing/CS extraction lives in episode_planner_zone and the
rhythmic-offset choice in episode_planner_offset.  Split out of
episode_planner for M008 size.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import GeneratedSubjectPair, PairedSkeleton
from episode.episode_planner_offset import _best_rhythmic_offset
from episode.episode_planner_zone import (
    _extract_zone_cs,
    _zone_indices,
    _zone_viable,
)


# ---------------------------------------------------------------------------
# Voice exchange viability
# ---------------------------------------------------------------------------


def voice_exchange_viable(
    skeleton: PairedSkeleton,
    register: dict[int, tuple[int, int]],
) -> bool:
    """Check whether voice exchange is feasible for this skeleton and register.

    After exchange KM material goes to voice 1 (lower register) and CS
    material goes to voice 0 (upper register).  Both must fit.
    """
    km_ambitus: int = max(skeleton.upper_pitch_levels) - min(skeleton.upper_pitch_levels)
    cs_ambitus: int = max(skeleton.lower_pitch_levels) - min(skeleton.lower_pitch_levels)
    upper_width: int = (register[0][1] - register[0][0]) * 7 // 12
    lower_width: int = (register[1][1] - register[1][0]) * 7 // 12
    return km_ambitus <= lower_width and cs_ambitus <= upper_width


# ---------------------------------------------------------------------------
# Skeleton source cycle for cross-episode variety
# ---------------------------------------------------------------------------

_SKELETON_CYCLE: tuple[str, ...] = (
    "kopfmotiv", "kadenz", "inverted_kopfmotiv", "fortspinnung",
)

_VALID_SKELETON_SOURCES: frozenset[str] = frozenset({
    "kopfmotiv", "kadenz", "fortspinnung", "inverted_kopfmotiv",
})


# ---------------------------------------------------------------------------
# Public: skeleton extraction
# ---------------------------------------------------------------------------


def extract_paired_skeleton(
    pair: GeneratedSubjectPair,
    source: str,
) -> PairedSkeleton:
    """Extract a paired skeleton from the subject+CS at a zone boundary.

    source: "kopfmotiv" | "kadenz" | "fortspinnung" | "inverted_kopfmotiv"

    The concurrent CS is the CS notes whose onset overlaps with the
    subject zone's time span.
    """
    assert source in _VALID_SKELETON_SOURCES, (
        f"source must be one of {sorted(_VALID_SKELETON_SOURCES)}, got {source!r}"
    )

    start, end = _zone_indices(pair=pair, source=source)

    # --- upper voice (subject) ---
    upper_degrees: tuple[int, ...] = tuple(pair.subject_degrees[start:end])
    upper_durations: tuple[Fraction, ...] = tuple(pair.subject_durations[start:end])

    # Rebase pitch levels so first note = 0
    raw_pls: list[int] = pair.subject_pitch_levels[start:end]
    base_pl: int = raw_pls[0]
    upper_pitch_levels: tuple[int, ...] = tuple(pl - base_pl for pl in raw_pls)

    # Zone onset and duration
    zone_start: Fraction = sum(pair.subject_durations[:start], Fraction(0))
    total_duration: Fraction = sum(upper_durations, Fraction(0))

    # --- lower voice (concurrent CS) ---
    lower_degrees, lower_durations, lower_pitch_levels = _extract_zone_cs(
        pair=pair, zone_start=zone_start, zone_duration=total_duration,
    )

    # Invert pitch levels for inverted_kopfmotiv
    if source == "inverted_kopfmotiv":
        upper_pitch_levels = tuple(-pl for pl in upper_pitch_levels)
        lower_pitch_levels = tuple(-pl for pl in lower_pitch_levels)

    assert len(upper_degrees) >= 2, (
        f"Need >= 2 upper degrees for {source}, got {len(upper_degrees)}"
    )
    assert len(lower_degrees) >= 2, (
        f"Need >= 2 lower degrees for {source}, got {len(lower_degrees)}"
    )
    assert total_duration > Fraction(0), (
        f"total_duration must be > 0 for {source}"
    )

    lower_onset_offset: Fraction = _best_rhythmic_offset(
        upper_durations=upper_durations,
        lower_durations=lower_durations,
        metre=pair.metre,
    )

    return PairedSkeleton(
        upper_degrees=upper_degrees,
        upper_durations=upper_durations,
        upper_pitch_levels=upper_pitch_levels,
        lower_degrees=lower_degrees,
        lower_durations=lower_durations,
        lower_pitch_levels=lower_pitch_levels,
        total_duration=total_duration,
        source=source,
        lower_onset_offset=lower_onset_offset,
    )


def extract_all_skeletons(
    pair: GeneratedSubjectPair,
) -> dict[str, PairedSkeleton]:
    """Extract all available skeletons from the pair.

    Returns a dict keyed by source name, including each of "kopfmotiv",
    "kadenz", "fortspinnung", "inverted_kopfmotiv" whose zone boundaries
    produce a viable skeleton (>= 2 notes in each voice). At least one is
    always present; episode selection cycles over whatever is available
    (see _select_skeleton), so no single source is required.

    #0033: kopfmotiv is NOT guaranteed viable. A fast gesture head can fill
    the kopfmotiv zone with < 2 CS notes (e.g. a single sustained CS note
    spans the head), making only that zone's skeleton unviable while
    fortspinnung stays viable. Requiring kopfmotiv specifically aborted the
    whole compose for such pairs; requiring >= 1 viable skeleton does not.
    """
    skeletons: dict[str, PairedSkeleton] = {}

    for source in _SKELETON_CYCLE:
        if _zone_viable(pair=pair, source=source):
            skeletons[source] = extract_paired_skeleton(pair=pair, source=source)

    assert skeletons, (
        "no viable skeleton in any subject zone (need >= 2 notes per voice "
        "in at least one of kopfmotiv/fortspinnung/kadenz); check subject "
        "zones and CS"
    )
    return skeletons


# ---------------------------------------------------------------------------
# Skeleton selection (per episode)
# ---------------------------------------------------------------------------


def _select_skeleton(
    skeletons: dict[str, PairedSkeleton],
    episode_index: int,
) -> PairedSkeleton:
    """Cycle through skeleton sources in priority order from episode_index,
    returning the first one available.

    Falls back to whatever viable skeleton exists when the preferred source
    is absent (#0033: kopfmotiv is not guaranteed -- a fast gesture head can
    leave only fortspinnung viable). extract_all_skeletons guarantees the
    dict is non-empty, so the cycle below always returns.
    """
    for offset in range(len(_SKELETON_CYCLE)):
        source: str = _SKELETON_CYCLE[(episode_index + offset) % len(_SKELETON_CYCLE)]
        if source in skeletons:
            return skeletons[source]
    # Unreachable: the cycle covers every source and skeletons is non-empty.
    return next(iter(skeletons.values()))
