"""CS double-counterpoint dud-beat screen (M008 split of countersubject).

A self-contained geometry helper extracted from ``countersubject.py`` verbatim
(A007 pure size split): ``double_counterpoint_dud_beats``, the public cheap
degree-class screen the pool runs before the expensive CS solve. It does not
touch CP-SAT, so it carries no solver import and the parent module re-imports
the public name back.
"""

from fractions import Fraction

from theory.harmony import consonant_cs_degrees
from theory.metre import degree_sounding_at, strong_beat_onsets_in_range
from subject_generator.solver import FixedVoice


def double_counterpoint_dud_beats(
    fixed_voices: list[FixedVoice],
    inversion_distances: list[int],
    mode: str,
    metre: tuple[int, int],
    span: Fraction,
) -> list[tuple[Fraction, list[int]]]:
    """Metric strong-beat onsets in [0, span) where NO CS degree is
    consonant with all *fixed_voices* simultaneously (#0056).

    Such a beat forces a clang no CS rhythm or pitch can dodge, so the
    (subject, answer, ...) set is a DUD for double counterpoint. Returns
    (onset, [fv_degree per voice]) per dud beat; an empty list means a
    clean double-counterpoint CS is feasible at every strong beat. Cheap:
    degree-class set arithmetic over metric strong beats, no CP-SAT -- so
    the whole candidate pool can be screened before the expensive CS
    solve."""
    duds: list[tuple[Fraction, list[int]]] = []
    for onset in strong_beat_onsets_in_range(
        start=Fraction(0), end=span, metre=metre,
    ):
        fixed: list[tuple[int, int, bool]] = []
        fv_degs: list[int] = []
        for fv in fixed_voices:
            deg: int = degree_sounding_at(
                position=onset, onsets=fv.onsets, degrees=fv.degrees,
            )
            fixed.append((deg, fv.distance, fv.consonance_only))
            fv_degs.append(deg)
        allowed: frozenset[int] = consonant_cs_degrees(
            fixed=fixed, inversion_distances=inversion_distances, mode=mode,
        )
        if not allowed:
            duds.append((onset, fv_degs))
    return duds
