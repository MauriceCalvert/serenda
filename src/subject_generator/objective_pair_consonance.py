"""Strong-beat consonance scan for subject + countersubject pairs.

Split out of ``objective`` (M008 module-size). ``scan_strong_beats`` walks the
countersubject's strong-beat onsets, tallying consonances (against the safe-set)
and the hard-rule violations checkable per beat: PR-020 (no fifths at Jv=-7),
PR-022 (variable intervals on strong beats), and PR-011/PR-012 (parallel
fifths/octaves in similar motion). The result feeds ``score_pair_quality``.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.domain import ResolvedBrief
from theory.harmony import (
    degree_distance,
)
from theory.metre import (
    build_onset_list,
    degree_sounding_at,
    is_strong_beat_onset,
)


@dataclass(frozen=True)
class StrongBeatTally:
    """Strong-beat scan result: counts of strong beats, consonant strong beats,
    and hard-rule violations found during the scan."""
    n_strong: int
    n_consonant: int
    hard_violations: int


def scan_strong_beats(
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    cs_degrees: list[int],
    cs_durations: list[Fraction],
    brief: ResolvedBrief,
    safe_set: frozenset[int],
    var_intervals: frozenset[int],
) -> StrongBeatTally:
    """Scan the CS strong-beat onsets, tallying consonances and hard violations.

    Mirrors the original inline loop exactly: PR-020 (no fifths at Jv=-7),
    PR-022 (variable intervals), and PR-011/PR-012 (parallel fifths/octaves in
    similar motion).  Returns the accumulated counts; the ``prev_*`` state is
    loop-internal and does not escape.
    """
    subj_onsets: list[Fraction] = build_onset_list(durations=subject_durations)
    cs_onsets: list[Fraction] = build_onset_list(durations=cs_durations)
    n_strong: int = 0
    n_consonant: int = 0
    hard_violations: int = 0
    prev_interval: int | None = None
    prev_subj_deg: int | None = None
    prev_cs_deg: int | None = None
    for i, onset in enumerate(cs_onsets):
        if not is_strong_beat_onset(onset=onset, metre=brief.metre):
            continue
        n_strong += 1
        subj_deg: int = degree_sounding_at(
            position=onset,
            onsets=subj_onsets,
            degrees=subject_degrees,
        )
        interval: int = (subj_deg - cs_degrees[i]) % 7
        if interval in safe_set:
            n_consonant += 1
        hard_violations += _beat_hard_count(
            interval=interval,
            subj_deg=subj_deg,
            cs_deg=cs_degrees[i],
            inversion_distances=brief.inversion_distances,
            var_intervals=var_intervals,
            prev_interval=prev_interval,
            prev_subj_deg=prev_subj_deg,
            prev_cs_deg=prev_cs_deg,
        )
        prev_interval = interval
        prev_subj_deg = subj_deg
        prev_cs_deg = cs_degrees[i]
    return StrongBeatTally(
        n_strong=n_strong,
        n_consonant=n_consonant,
        hard_violations=hard_violations,
    )


def _beat_hard_count(
    interval: int,
    subj_deg: int,
    cs_deg: int,
    inversion_distances: tuple[int, ...],
    var_intervals: frozenset[int],
    prev_interval: int | None,
    prev_subj_deg: int | None,
    prev_cs_deg: int | None,
) -> int:
    """Hard-rule violations charged to one strong beat (mirrors the inline block).

    PR-020 (no fifths at Jv=-7), PR-022 (variable intervals), and PR-011/PR-012
    (parallel fifths/octaves in similar motion).  Conditions are evaluated in the
    original order with short-circuiting preserved.
    """
    count: int = 0
    # PR-020: at Jv=-7, no fifths on strong beats
    if any(d == 7 for d in inversion_distances) and interval == 4:
        count += 1  # PR-020
    # PR-022: variable intervals on strong beats are hard violations
    if interval in var_intervals:
        count += 1  # PR-022
    # PR-011/PR-012: no parallel fifths/octaves in similar motion
    if prev_interval is None or prev_subj_deg is None or prev_cs_deg is None:
        return count
    if not (interval == prev_interval and interval in (0, 4)):
        return count
    subj_dir: int = degree_distance(d1=prev_subj_deg, d2=subj_deg)
    cs_dir: int = degree_distance(d1=prev_cs_deg, d2=cs_deg)
    if subj_dir != 0 and cs_dir != 0 and (subj_dir > 0) == (cs_dir > 0):
        count += 1  # PR-011 or PR-012
    return count
