# Degree convention: 1-based (tonic=1, leading tone=7)

"""Convert a solved pair to the engine's GeneratedSubjectPair (design S5/S8).

The library the compose path draws from is GeneratedSubjectPairs; this maps the solver's
realised two-voice material onto that contract. The answer is computed by the copied
transform for the pair's own output -- the answer CO-LEGALITY constraint (CS1 clean vs
the answer as well as the subject) is a separate, still-unbuilt layer (design S5); until
it lands the answer here is a derived line, not a co-constrained one.
"""

from common.domain import GeneratedSubjectPair, SubjectZones
from counterpoint.answer import generate_answer
from counterpoint.extract import SolvedPair, VoiceLine


def _zones(n: int) -> SubjectZones:
    """Heuristic head/spin/cadence boundaries for an n-note subject (as subject_mining)."""
    kopf: int = max(2, round(n * 0.25))
    fort: int = min(n - 1, max(kopf + 1, round(n * 0.7)))
    return SubjectZones(kopfmotiv_end=kopf, fortspinnung_end=fort, kadenz_end=n, codetta_end=None)


def _alteration(line: VoiceLine) -> list[int] | None:
    """The per-note alteration list, or None when the line is wholly diatonic (matching
    GeneratedSubjectPair's convention that None means no chromatic colour)."""
    return list(line.alterations) if any(line.alterations) else None


def to_generated_pair(solved: SolvedPair, answer_type: str = "real") -> GeneratedSubjectPair:
    subj: VoiceLine = solved.voices[0]
    cs: VoiceLine = solved.voices[1]
    opening_degree: int = 5 if subj.degrees[0] == 5 else 1
    answer_degrees, answer_durations = generate_answer(
        subject_degrees=subj.degrees, subject_durations=subj.durations,
        answer_type=answer_type, opening_degree=opening_degree,
    )
    return GeneratedSubjectPair(
        subject_degrees=subj.degrees, subject_durations=subj.durations,
        answer_degrees=answer_degrees, answer_durations=answer_durations, answer_type=answer_type,
        cs1_degrees=cs.degrees, cs1_durations=cs.durations,
        cs2_degrees=None, cs2_durations=None,
        subject_pitch_levels=subj.pitch_levels, cs1_pitch_levels=cs.pitch_levels,
        cs2_pitch_levels=None, zones=_zones(len(subj.degrees)),
        home_key=solved.frame.home_key, metre=solved.frame.metre,
        cs1_transform="counterpoint_solver",
        subject_alteration=_alteration(subj), cs1_alteration=_alteration(cs),
    )
