"""Subject-zone indexing and concurrent-CS extraction.

Maps a skeleton source name to the subject note-index span of its zone,
extracts the CS notes overlapping that zone's time span (clipping partial
notes), counts them for viability, and reports whether a zone can produce a
viable skeleton.  Split out of episode_planner for M008 size.
"""
from __future__ import annotations

from fractions import Fraction

from common.constants import MIN_ZONE_SKELETON_NOTES
from common.domain import GeneratedSubjectPair
from theory.harmony import compute_pitch_levels
from theory.metre import build_onset_list


def _zone_indices(
    pair: GeneratedSubjectPair,
    source: str,
) -> tuple[int, int]:
    """Return (start, end) note indices for a subject zone."""
    zones = pair.zones
    if source in ("kopfmotiv", "inverted_kopfmotiv"):
        return 0, zones.kopfmotiv_end
    if source == "kadenz":
        return zones.fortspinnung_end, zones.kadenz_end
    if source == "fortspinnung":
        return zones.kopfmotiv_end, zones.fortspinnung_end
    assert False, f"Unknown source: {source!r}"


def _extract_zone_cs(
    pair: GeneratedSubjectPair,
    zone_start: Fraction,
    zone_duration: Fraction,
) -> tuple[tuple[int, ...], tuple[Fraction, ...], tuple[int, ...]]:
    """Extract concurrent CS material for a subject zone.

    Returns (degrees, durations, pitch_levels) for CS notes overlapping
    [zone_start, zone_start + zone_duration).  Notes partially outside
    the zone are clipped.
    """
    cs_onsets: list[Fraction] = build_onset_list(durations=list(pair.cs1_durations))
    zone_end: Fraction = zone_start + zone_duration

    degrees: list[int] = []
    durations: list[Fraction] = []

    for i in range(len(pair.cs1_degrees)):
        note_onset: Fraction = cs_onsets[i]
        note_end: Fraction = note_onset + pair.cs1_durations[i]

        # Skip notes that end before the zone
        if note_end <= zone_start:
            continue
        # Stop at notes that start at or after zone end
        if note_onset >= zone_end:
            break

        clipped_start: Fraction = max(note_onset, zone_start)
        clipped_end: Fraction = min(note_end, zone_end)
        dur: Fraction = clipped_end - clipped_start

        if dur > Fraction(0):
            degrees.append(pair.cs1_degrees[i])
            durations.append(dur)

    assert len(degrees) >= 1, (
        f"No CS notes in zone [{zone_start}, {zone_end}); "
        f"CS onsets: {cs_onsets}"
    )

    pls: list[int] = compute_pitch_levels(degrees=degrees)
    return tuple(degrees), tuple(durations), tuple(pls)


def _zone_cs_note_count(
    pair: GeneratedSubjectPair,
    zone_start: Fraction,
    zone_duration: Fraction,
) -> int:
    """Count CS notes overlapping with a subject zone (for viability check)."""
    cs_onsets: list[Fraction] = build_onset_list(durations=list(pair.cs1_durations))
    zone_end: Fraction = zone_start + zone_duration
    count: int = 0
    for i in range(len(pair.cs1_degrees)):
        note_onset: Fraction = cs_onsets[i]
        note_end: Fraction = note_onset + pair.cs1_durations[i]
        if note_end <= zone_start:
            continue
        if note_onset >= zone_end:
            break
        clipped_dur: Fraction = min(note_end, zone_end) - max(note_onset, zone_start)
        if clipped_dur > Fraction(0):
            count += 1
    return count


def _zone_viable(
    pair: GeneratedSubjectPair,
    source: str,
) -> bool:
    """Check whether a zone can produce a viable skeleton (MIN_ZONE_SKELETON_NOTES each voice).

    The SUBJECT half of this test is also applied at subject CONSTRUCTION, where no CS exists yet
    (`counterpoint.gesture_legal.zones_developable`, #0496). The two share the constant rather
    than the code, because this one needs a realised pair and that one runs before there is a
    pair to have -- so construction can only refuse what could never be viable, and this remains
    the authority on what is."""
    start, end = _zone_indices(pair=pair, source=source)
    n_subject: int = end - start
    if n_subject < MIN_ZONE_SKELETON_NOTES:
        return False

    zone_onset: Fraction = sum(pair.subject_durations[:start], Fraction(0))
    zone_dur: Fraction = sum(pair.subject_durations[start:end], Fraction(0))
    if zone_dur <= Fraction(0):
        return False

    n_cs: int = _zone_cs_note_count(
        pair=pair, zone_start=zone_onset, zone_duration=zone_dur,
    )
    return n_cs >= MIN_ZONE_SKELETON_NOTES
