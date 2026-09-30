# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""A subject part's opening in TIME: where it STARTS in its bar and where its subject ENDS
(subject_quality_first.md P2 and P4, extended 2026-09-29). Pure; `extract_subject_openings` calls it.

THE BEAT (`beat_of`) is 3/den in a compound metre (numerator divisible by 3 and above 3), else 1/den: the
countersubject mine's beat, read without its one-metre-per-movement assertion.

THE HEAD START (`head_start`) is read in the metre the corpus has IN FORCE at the part's first note -- its own
metre map (corpus.tools.canonical.quantise_rebar.segment_at, the authority that stamped tNote.bar and beat),
never the movement's header metre alone, because a tMovementMetre row AT the origin overrides the header (the
header is the metre in force where the file's window starts, before a skipped leading bar: BWV 78's opening
chorus is headed 4/4 with a 3/4 row at its origin, and its bars are stamped in 3/4). The
offset is whole notes from the bar line of the bar the note sounds in, and the class is one of HEAD_STARTS:
the downbeat, a later beat, the beat's first division (a half in a simple metre, a third in a compound one),
or finer. The class is metric, so it needs no speed normalisation.

THE SUBJECT'S END (`subject_ending`) is the last note of the part's single line before the answer's first
onset (answer_onset), read UNCAPPED -- the ending of a subject longer than the head table's note cap is still
its own last note. It is read only when the single line REACHES the answer (a note of the line sounds at or
after answer_onset): a line cut earlier by a chord or by an attack under a held note has no known end, and
an opening no part imitates has no answer to end at. Both give None, counted by the census, never defaulted.
"""
from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from analysis.device.extract_countersubject_streams import _COMPOUND_GROUP
from common.constants import HEAD_START_BEAT, HEAD_START_DOWNBEAT, HEAD_START_FINER, HEAD_START_HALF_BEAT
from corpus.tools.canonical.quantise_rebar import MetreMap, segment_at

if TYPE_CHECKING:
    from analysis.device.extract_subject_openings import OpeningNote

# A simple beat's first division is its half.
_SIMPLE_DIVISION: int = 2


class HeadStart(NamedTuple):
    """Where an opening's first note sounds in its bar."""
    offset: Fraction            # whole notes from the bar line of the bar it sounds in
    metre: tuple[int, int]      # the metre in force there, (num, den)
    cls: str                    # one of HEAD_STARTS


def _compound(time_num: int) -> bool:
    return time_num % _COMPOUND_GROUP == 0 and time_num > _COMPOUND_GROUP


def beat_of(time_num: int, time_den: int) -> Fraction:
    """The beat of a *time_num*/*time_den* metre: 3/den in a compound metre, else 1/den."""
    return Fraction(_COMPOUND_GROUP if _compound(time_num) else 1, time_den)


def head_start(onset: Fraction, metre: MetreMap) -> HeadStart:
    """Where a note at *onset* (whole notes from the movement's notated origin) sounds in its bar, in the
    metre segment the corpus has in force there."""
    assert metre.usable, f"a head start needs a usable metre map, got one refused for: {metre.reason}"
    segment = segment_at(offset=onset, metre=metre)
    offset: Fraction = (onset - Fraction(segment.at_whole)) % Fraction(segment.num, segment.den)
    beat: Fraction = beat_of(segment.num, segment.den)
    division: Fraction = beat / (_COMPOUND_GROUP if _compound(segment.num) else _SIMPLE_DIVISION)
    cls: str = (HEAD_START_DOWNBEAT if offset == 0 else HEAD_START_BEAT if offset % beat == 0
                else HEAD_START_HALF_BEAT if offset % division == 0 else HEAD_START_FINER)
    return HeadStart(offset=offset, metre=(segment.num, segment.den), cls=cls)


def subject_ending(line: Sequence[OpeningNote], answer_onset: Fraction | None) -> OpeningNote | None:
    """The subject's last note: the last note of the part's single *line* before *answer_onset*, when the
    line reaches the answer; None when no part imitates it or the line stops before the answer."""
    if answer_onset is None or not line or line[-1].onset < answer_onset:
        return None
    subject: list[OpeningNote] = [note for note in line if note.onset < answer_onset]
    assert subject, f"an answer at {answer_onset} must follow the subject's first note at {line[0].onset}"
    return subject[-1]
