# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Abstract head (kopfmotiv) -- a catchy opening HANDFUL OF NOTES.

The head is measured in NOTES, not bars: a bar is a metre artefact (1/3 of a 4/4 is not
1/3 of a 6/8), so the head is a small note COUNT carried purely abstractly -- diatonic
degrees + a pitch-level SHAPE (the unwrapped contour) + relative durations. No metre, no
key. Its total duration is emergent, never a bar-fraction target.

A head is drawn from the corpus, never enumerated: product A draws a Bach head shape of a
class on one of his opening rhythms (counterpoint.gesture_head) and develops it into a
subject (counterpoint.subject_library_compose for the library, counterpoint.gesture_compose for the
canons). The enumerated, memorability-ranked head pool the
joint solve pinned was retired with it (sg_engaging_subjects_solution.md 6, Session 4).
"""

from dataclasses import dataclass
from fractions import Fraction

# The head note-count ceiling (operator ruling 2026-08-17, design S11.4: a catchy opening
# handful of notes is a small COUNT, ~3-6). The corpus head tables are measured over at most
# this many opening notes (tools/corpus/analyse_subject_geometry.py).
HEAD_MAX_NOTES: int = 6


@dataclass(frozen=True)
class Head:
    """An abstract head cell. `pitch_levels` is the unwrapped contour (cumulative signed
    diatonic steps, [0] == 0); `degrees` are its 1-based scale degrees; `durations` are
    whole-note fractions. Metre-free and key-free -- the shape and rhythm ARE the head."""
    degrees: tuple[int, ...]
    pitch_levels: tuple[int, ...]
    durations: tuple[Fraction, ...]
