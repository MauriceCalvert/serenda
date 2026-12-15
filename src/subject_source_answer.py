# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""The pair a committed row PLAYS under a brief: the row's pair answering at the brief's interval.

One home for the three readers that must hear the same answer (operator ruling 2026-12-15, "octave, bind it"):
the source that hands the piece its pair (`subject_source_dcp`), the answer-clean gate and the consort seat gate
that admit a row to the draw (`subject_source_dcp_select`). A genre answering at the octave
(`answer_interval: 8`) is judged and played on the octave answer, in the home key; one answering at the fifth on
the row's derived tonal or real answer, in the dominant (`counterpoint.answer_interval`).
"""
from common.constants import ANSWER_INTERVAL_OCTAVE
from common.domain import GeneratedSubjectPair, ResolvedBrief
from counterpoint.answer_interval import answered_at
from planner.key_planner import dominant


def played_pair(row: dict, frame: dict, *, brief: ResolvedBrief) -> GeneratedSubjectPair:
    """The row's pair as the brief's exposition answers it."""
    from subject_generator.subject_dcp_render import pair_from_survivor  # lazy: the bridge import cycle
    return answered_at(pair_from_survivor(row, frame)[0], answer_interval=brief.answer_interval)


def answer_key(brief: ResolvedBrief) -> str:
    """The key the exposition's answer sounds in: the home key at the octave, the dominant at the fifth."""
    return brief.home_key if brief.answer_interval == ANSWER_INTERVAL_OCTAVE else dominant(brief.home_key)
