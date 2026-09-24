"""Subject-zone indexing and concurrent-CS extraction.

Maps a skeleton source name to the subject note-index span of its zone, clips the CS notes
overlapping that zone's time span (`_zone_cs_span`, the ONE clipping rule), extracts them with
the countersubject's own pitch levels, and reports whether a zone can produce a viable skeleton.
Split out of episode_planner for M008 size.
"""
from __future__ import annotations

from fractions import Fraction

from common.constants import MIN_ZONE_SKELETON_NOTES
from common.domain import GeneratedSubjectPair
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


def _zone_cs_span(
    pair: GeneratedSubjectPair,
    zone_start: Fraction,
    zone_duration: Fraction,
) -> tuple[tuple[int, ...], tuple[Fraction, ...]]:
    """The CS notes sounding in [zone_start, zone_start + zone_duration): their INDICES into the
    pair's CS1 line and their durations CLIPPED to the zone (a note partly outside it keeps only
    the part inside). The one clipping rule the extraction and the viability count both read, so
    the two can never disagree on which notes a zone holds."""
    n: int = len(pair.cs1_degrees)
    assert len(pair.cs1_durations) == n and len(pair.cs1_pitch_levels) == n, (
        f"CS1 line is ragged: {n} degrees, {len(pair.cs1_durations)} durations, "
        f"{len(pair.cs1_pitch_levels)} pitch levels -- the pair source must emit one of each "
        f"per note")
    cs_onsets: list[Fraction] = build_onset_list(durations=list(pair.cs1_durations))
    zone_end: Fraction = zone_start + zone_duration
    indices: list[int] = []
    durations: list[Fraction] = []
    for i in range(n):
        note_end: Fraction = cs_onsets[i] + pair.cs1_durations[i]
        clipped: Fraction = min(note_end, zone_end) - max(cs_onsets[i], zone_start)
        if clipped <= Fraction(0):
            continue
        indices.append(i)
        durations.append(clipped)
    return tuple(indices), tuple(durations)


def _extract_zone_cs(
    pair: GeneratedSubjectPair,
    zone_start: Fraction,
    zone_duration: Fraction,
) -> tuple[tuple[int, ...], tuple[Fraction, ...], tuple[int, ...]]:
    """Extract concurrent CS material for a subject zone.

    Returns (degrees, durations, pitch_levels) for the CS notes `_zone_cs_span` clips to
    [zone_start, zone_start + zone_duration). The pitch levels are the countersubject's OWN
    (`pair.cs1_pitch_levels`), rebased so the first clipped note is 0 -- exactly as the subject
    line keeps its own. They are never rebuilt from the degrees: `compute_pitch_levels` takes the
    shortest diatonic path, so a leap of a fifth or wider comes out turned round (a rising sixth
    as a falling third, an octave as a unison) and the episode would spin a countersubject whose
    contour -- and whose vertical against the subject -- is not the certified one.
    """
    indices, durations = _zone_cs_span(
        pair=pair, zone_start=zone_start, zone_duration=zone_duration)
    assert len(indices) >= 1, (
        f"No CS notes in zone [{zone_start}, {zone_start + zone_duration}); "
        f"CS durations: {list(pair.cs1_durations)}"
    )
    base_pl: int = pair.cs1_pitch_levels[indices[0]]
    degrees: tuple[int, ...] = tuple(pair.cs1_degrees[i] for i in indices)
    pls: tuple[int, ...] = tuple(pair.cs1_pitch_levels[i] - base_pl for i in indices)
    return degrees, durations, pls


def _zone_viable(
    pair: GeneratedSubjectPair,
    source: str,
) -> bool:
    """Check whether a zone can produce a viable skeleton (MIN_ZONE_SKELETON_NOTES each voice).

    The CS half counts exactly the notes `_extract_zone_cs` extracts (`_zone_cs_span`).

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

    indices, _ = _zone_cs_span(pair=pair, zone_start=zone_onset, zone_duration=zone_dur)
    return len(indices) >= MIN_ZONE_SKELETON_NOTES
