"""CS double-counterpoint dud-beat screen and tessitura compass (M008 split of countersubject).

Two self-contained geometry helpers extracted from ``countersubject.py`` verbatim
(A007 pure size split): ``double_counterpoint_dud_beats`` (the public cheap
degree-class screen the pool runs before the expensive CS solve) and
``_cs_tessitura_compass`` (the CS span/register frame). Neither touches CP-SAT, so
they carry no solver import and the parent module re-imports the public name back.
"""

from fractions import Fraction

from common.domain import ResolvedBrief
from theory.harmony import consonant_cs_degrees
from theory.metre import degree_sounding_at, strong_beat_onsets_in_range
from theory.sg_constants import HARPSICHORD_RH_HIGH, HARPSICHORD_RH_LOW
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


def _cs_tessitura_compass(brief: ResolvedBrief) -> tuple[int, int]:
    """The (lo, hi) compass the CS tessitura is budgeted against (#0111 Stage 1).

    The keyboard CS rides the harpsichord right hand (byte-identical no-op,
    `instrumentation is None`); a SCORED consort binds the CS to the TIGHTEST scored
    voice's compass -- the #0098 subject-span principle lifted to the
    countersubject (A006: reach the instrument through its data). #0098 re-spans
    the SUBJECT to fit the recorder but left the CS deriving its tessitura from
    `HARPSICHORD_RH_LOW/HIGH` unconditionally -- a 36-semitone keyboard hand a
    23-semitone recorder cannot play. The CS, like the subject, is stated against
    entries in more than one voice, so the narrowest scored compass is the
    binding one; ties break to the lowest floor (deterministic, A005). The
    realiser's per-voice register selection (#0079) seats it into its actual
    voice; this only sizes its span/register frame."""
    if brief.instrumentation is None:
        return (HARPSICHORD_RH_LOW, HARPSICHORD_RH_HIGH)
    from playability.playability import voice_compasses
    compasses: list[tuple[int, int]] = voice_compasses(instrumentation=brief.instrumentation)
    return min(compasses, key=lambda c: (c[1] - c[0], c[0]))
