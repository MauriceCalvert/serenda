"""CS realised-pitch gate: the selection-time predicate the pair gate would accept
(M008 split of countersubject).

``_cs_realised_clean`` extracted verbatim from ``countersubject.py`` (A007 pure
size split). It judges a solved CS against the SAME authority the pair gate uses
(generate.statement_pair_faults / checker.piece_checker), so the gate predicate and
the predicate the CS solver optimises toward cannot drift. Re-imported by the parent
module (tests import it from the original path).
"""

from fractions import Fraction

from common.domain import ResolvedBrief
from subject_generator.solver import FixedVoice


def _cs_realised_clean(
    brief: ResolvedBrief,
    fixed_voices: list[FixedVoice],
    cs_degrees: list[int],
    cs_durations: list[Fraction],
    cs_pitch_levels: list[int],
) -> bool:
    """True iff the solved CS, realised in the canonical statement alignment,
    is one the pair gate would accept.

    The realised-pitch authority (#0028): the subject (fixed_voices[0]) vs CS
    pairing is judged by the SAME function the gate uses
    (generate.statement_pair_faults) -- D013 parallels and unprepared
    dissonances in every gate-key mode PLUS the home-key crossed minor 2nd --
    at the gate's own anchor (subject oct 5, CS oct 4). Sharing the one
    authority is what keeps the gate predicate and the predicate the CS solver
    optimises toward from drifting: an earlier copy here both omitted the
    crossing kind and realised the CS an extra octave lower (oct 5 - n_fixed),
    where crossing -- octave-sensitive, unlike parallels -- can never appear,
    so a gesture head's crossing CS looked clean here and was then dropped by
    the gate, losing the gesture.

    Applied at SELECTION time, never as a solver veto -- a declined CS removes
    nothing from the feasible set, so the clean CS for the same subject stay
    reachable (unlike the reverted hard Step 8c, which over-constrained to
    infeasibility).

    The remaining fixed voices (the answer, in double counterpoint, #0056) are
    checked PAIRWISE for parallels/dissonances only -- the gate judges solely
    subject-vs-cs1, so the crossing is not applied there, and parallels are
    octave-invariant so the answer anchor is immaterial. Pairwise (not one
    combined 3-voice texture) avoids a spurious subject-vs-answer clash that no
    candidate CS could clear, which would drop the whole subject."""
    from checker.piece_checker import check_piece
    from subject_generator.generate import _pair_gate_keys, statement_pair_faults
    from theory.harmony import realise_statement_voices
    # Subject (fixed_voices[0]) vs cs: the EXACT pair-gate predicate via the
    # single authority -- parallels/dissonances in every journey-mode key AND
    # the home-key crossed minor 2nd, realised at the gate's own anchor
    # (subject oct 5, cs oct 4). Sharing the authority is what keeps the gate
    # and this selection check from drifting (#0028): the pre-fix copy here
    # both omitted the crossing kind AND realised at a wider anchor (cs oct
    # 5 - n_fixed) where crossing -- octave-sensitive, unlike parallels -- can
    # never appear, so a gesture's crossing CS looked clean here and was then
    # dropped by the gate.
    subject = fixed_voices[0]
    if statement_pair_faults(
        subject_degrees=subject.degrees,
        subject_durations=subject.durations,
        subject_pitch_levels=subject.pitch_levels,
        cs_degrees=cs_degrees,
        cs_durations=cs_durations,
        cs_pitch_levels=cs_pitch_levels,
        brief=brief,
        metre=brief.metre,
    ):
        return False
    # Remaining fixed voices (the answer, in double counterpoint, #0056): the
    # cs must also be parallel/dissonance-clean against them, since it
    # accompanies the answer when the pair inverts. The gate does NOT judge
    # these pairings, so only parallels/dissonances apply (octave-invariant --
    # the anchor here is immaterial), never the crossing.
    for i, fv in enumerate(fixed_voices[1:], start=1):
        for key in _pair_gate_keys(brief=brief):
            notes = realise_statement_voices(
                voices=[
                    (list(fv.degrees), list(fv.durations), list(fv.pitch_levels), 5 - i),
                    (list(cs_degrees), list(cs_durations), list(cs_pitch_levels),
                     5 - len(fixed_voices)),
                ],
                key=key, metre=brief.metre,
            )
            if any(
                f.kind in ("parallel_perfect", "unprepared_dissonance")
                for f in check_piece(notes=notes, metre=brief.metre)
            ):
                return False
    return True
