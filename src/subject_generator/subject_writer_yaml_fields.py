"""Derived-field builders for the subject-writer YAML output.

Split out of subject_writer_yaml.py under M008 (module-size). The harmonic
annotation, skeleton, and tonal-answer-mutation builders move here verbatim;
write_yaml calls them to assemble the document.
"""
from fractions import Fraction

from common.domain import GeneratedSubjectPair, ResolvedBrief
from theory.harmony import combined_safe_intervals
from theory.metre import (
    bar_length as _bar_length,
    build_onset_list,
    degree_sounding_at,
    is_strong_beat_onset,
)


def _build_harmonic_annotation(
    pair: GeneratedSubjectPair,
) -> list[str]:
    """Build per-bar harmonic annotation for YAML output."""
    bar = _bar_length(metre=pair.metre)
    total_dur: Fraction = sum(pair.subject_durations, Fraction(0))
    bar_count: int = int(total_dur / bar)
    # Simple heuristic: first half bars = "I", second half = "V"
    annotation: list[str] = []
    for i in range(bar_count):
        annotation.append("I" if i < bar_count // 2 else "V")
    if not annotation:
        annotation = ["I"]
    return annotation


def _build_skeleton(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> list[list]:
    """Build skeleton entries as [beat_offset_str, interval] for YAML."""
    subj_onsets: list[Fraction] = build_onset_list(durations=pair.subject_durations)
    cs_onsets: list[Fraction] = build_onset_list(durations=pair.cs1_durations)
    safe_set: frozenset[int] = combined_safe_intervals(distances=brief.inversion_distances)

    bar: Fraction = _bar_length(metre=pair.metre)
    total_dur: Fraction = sum(pair.subject_durations, Fraction(0))

    skeleton: list[list] = []
    beat: Fraction = Fraction(1, pair.metre[1])
    pos: Fraction = Fraction(0)
    while pos < total_dur:
        if is_strong_beat_onset(onset=pos, metre=pair.metre):
            subj_deg: int = degree_sounding_at(
                position=pos, onsets=subj_onsets, degrees=pair.subject_degrees,
            )
            cs_deg: int = degree_sounding_at(
                position=pos, onsets=cs_onsets, degrees=pair.cs1_degrees,
            )
            interval: int = (subj_deg - cs_deg) % 7
            if interval in safe_set:
                skeleton.append([str(pos), interval])
        pos += beat

    if not skeleton:
        skeleton.append(["0/1", 2])

    return skeleton


def _build_tonal_answer_mutations(
    pair: GeneratedSubjectPair,
) -> list[list[int]]:
    """Derive tonal answer mutations by comparing subject and answer degrees."""
    mutations: list[list[int]] = []
    n: int = min(len(pair.subject_degrees), len(pair.answer_degrees))
    for i in range(n):
        delta: int = pair.answer_degrees[i] - pair.subject_degrees[i]
        if delta != 0:
            mutations.append([i, delta])
    return mutations
