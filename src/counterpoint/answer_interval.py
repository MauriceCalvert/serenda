# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""The answer a pair SOUNDS at the brief's answer interval (operator ruling 2026-12-15: "octave, bind it").

Two decisions meet here and stay two (common.constants_form): the answer KIND is a property of the subject's
notes (`counterpoint.answer.derive_answer_type`: tonal or real, an answer at the fifth), while the answer
INTERVAL is a genre declaration made before any subject exists (`answer_interval`: 5 or 8). A library row stores
the kind its sweep derived, so a genre declaring the octave was never heard: the four-voice harpsichord invention
(publish 025, bar 2) answered at the dominant, sounding the dominant's raised fourth (B natural in F) before the
home key's fourth had sounded once -- a listener's fault (2026-12-15).

At the fifth the pair is returned as derived. At the octave the answer IS the subject's own line -- its degrees,
rhythm and accidentals -- of kind "octave", the kind every reader already honours (the exposition keyed in the home
key, `planner.entry_planner_answer`; the countersubject carried unshifted, `counterpoint.answer_transposition`), and
the second entry is re-judged as it now sounds (`counterpoint.certify.answer_profile`).
"""
import dataclasses

from common.constants import ANSWER_INTERVAL_OCTAVE, VALID_ANSWER_INTERVALS
from common.domain import GeneratedSubjectPair


def answered_at(pair: GeneratedSubjectPair, *, answer_interval: int) -> GeneratedSubjectPair:
    """*pair* answering at *answer_interval*: unchanged at the fifth, the octave answer at the octave."""
    assert answer_interval in VALID_ANSWER_INTERVALS, (
        f"answer_interval {answer_interval} is not one of {sorted(VALID_ANSWER_INTERVALS)}; fix the genre or brief")
    if answer_interval != ANSWER_INTERVAL_OCTAVE:
        return pair
    octave: GeneratedSubjectPair = dataclasses.replace(
        pair, answer_degrees=list(pair.subject_degrees), answer_durations=list(pair.subject_durations),
        answer_type="octave",
        answer_alteration=list(pair.subject_alteration) if pair.subject_alteration is not None else None)
    from counterpoint.certify import answer_profile  # lazy: certify reaches the piece checker
    return dataclasses.replace(octave, answer_clean=answer_profile(octave))
