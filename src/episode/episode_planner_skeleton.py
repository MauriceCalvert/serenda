"""Paired-skeleton EXTRACTION, and whether a voice exchange fits.

Assembles the two-voice structural skeleton (subject zone + concurrent CS) for each subject zone
and decides whether voice exchange is feasible for a skeleton against a register. The zone
indexing/CS extraction lives in episode_planner_zone and the rhythmic-offset choice in
episode_planner_offset. Split out of episode_planner for M008 size.

WHICH of the extracted skeletons an episode spins is no longer here: `_SKELETON_CYCLE` rotated the
source by episode index, and fingerprints W1 replaced that clock with a choice conditioned on the
gap's walked DEVICE (`episode_planner_material.skeleton_for`). The tuple below survives as the
extraction ORDER -- the zones to try, not a rotation -- and the dict it fills is a CAPABILITY set:
a one-bar subject has no tail zone, so the preference lists fall through to what exists.
"""
from __future__ import annotations

from fractions import Fraction

from common.constants_formation import SIDE_ABOVE
from common.domain import GeneratedSubjectPair, PairedSkeleton
from common.domain_formation import Formation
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
    *,
    skeleton: PairedSkeleton,
    register: dict[int, tuple[int, int]],
    formation: Formation,
    lead: int,
    follower: int,
) -> bool:
    """Check whether voice exchange is feasible for this skeleton and register.

    The exchange swaps the episode's PLANNED pair (*lead* and its *follower*, nvoice_parts.md S10.6 item 123):
    after it the KM material goes to the pair's LOWER member and the CS material to its UPPER one, the pair
    ordered by `Formation.partner_side` (a body's declared order within a body, part order across bodies).
    Both must fit their member's register band.
    """
    upper: int = lead if formation.partner_side(runner=follower, partner=lead) == SIDE_ABOVE else follower
    lower: int = follower if upper == lead else lead
    km_ambitus: int = max(skeleton.upper_pitch_levels) - min(skeleton.upper_pitch_levels)
    cs_ambitus: int = max(skeleton.lower_pitch_levels) - min(skeleton.lower_pitch_levels)
    upper_width: int = (register[upper][1] - register[upper][0]) * 7 // 12
    lower_width: int = (register[lower][1] - register[lower][0]) * 7 // 12
    return km_ambitus <= lower_width and cs_ambitus <= upper_width


# ---------------------------------------------------------------------------
# The zones extraction tries
# ---------------------------------------------------------------------------

_SKELETON_ZONES: tuple[str, ...] = (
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

    The concurrent CS is the CS notes sounding in the subject zone's time
    span, clipped to it. BOTH lines keep their OWN pitch levels, rebased so
    each line's first note is 0 (`_extract_zone_cs`): a level rebuilt from
    degrees turns every leap of a fifth or wider round.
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
    always present; episode selection picks from whatever is available by the gap's device
    (episode_planner_material.skeleton_for), so no single source is required.

    #0033: kopfmotiv is NOT guaranteed viable. A fast gesture head can fill
    the kopfmotiv zone with < 2 CS notes (e.g. a single sustained CS note
    spans the head), making only that zone's skeleton unviable while
    fortspinnung stays viable. Requiring kopfmotiv specifically aborted the
    whole compose for such pairs; requiring >= 1 viable skeleton does not.
    """
    skeletons: dict[str, PairedSkeleton] = {}

    for source in _SKELETON_ZONES:
        if _zone_viable(pair=pair, source=source):
            skeletons[source] = extract_paired_skeleton(pair=pair, source=source)

    assert skeletons, (
        "no viable skeleton in any subject zone (need >= 2 notes per voice "
        "in at least one of kopfmotiv/fortspinnung/kadenz); check subject "
        "zones and CS"
    )
    return skeletons


