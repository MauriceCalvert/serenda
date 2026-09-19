"""How long a movement's SUBJECT is: the time from voice A's first attack to voice B's entry.

The one length that is measurable without a theme detector, and the one the subject library
is framed in (`brief_resolver_subject_length` reads the `bars:` map this feeds). It is
measurable only where the second voice ENTERS after the first: an accompanied opening, both
hands from the downbeat, states no length at all, and is SKIPPED and counted rather than
given a number -- six of the fifteen inventions are the measured population and nine are
that skip.

The three other skips are the guards that keep a coincidence out of the population. `short`:
an entry less than one beat after the first attack is the second hand joining a texture, not
an imitation. `a_silent`: voice A must still be sounding under the entry, or what looks like
an answer is a solo handover. `thin_cs`: voice A must attack at least three times under the
entry -- the countersubject window -- or there is no counterpoint to have a length.

Pure: it takes the two voices' rows and the metre, and knows nothing about the DB or a work.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import ceil

from analysis.form.beat_grid import beat_grid, sounding_at
from theory.metre import bar_length

# The closed set of reasons a movement states no subject length. Written into the artefact,
# so a reader can count the population it was excluded from rather than guess at a silence.
SKIP_REASONS: tuple[str, ...] = ("one_voice", "short", "a_silent", "thin_cs")

# Voice A must sound for more than this share of the entry window, and attack at least this
# many times in it. Both are the P1 census's own window tests, not tuned thresholds: half a
# window of silence is a handover, and two attacks are not a line.
_MIN_A_SOUNDING_SHARE: Fraction = Fraction(1, 2)
_MIN_A_ATTACKS: int = 3
# The subject library frames a subject in whole bars of 4/4, whatever metre the movement is
# in, so a subject up to one 4/4 bar long needs one frame bar and anything longer needs two
# (`bars:` counts these). Stated as the METRE rather than as its length, so the division
# below is time by time.
_FRAME_METRE: tuple[int, int] = (4, 4)


@dataclass(frozen=True)
class SubjectSpan:
    """One movement's subject length, in three units the readers ask for."""
    whole_notes: Fraction
    bars_own_metre: Fraction
    frame_bars_4_4: int


def _entry_order(voices: dict[str, list[tuple[Fraction, Fraction, int]]],
                 ordinal_of: dict[str, int]) -> list[str]:
    """The voices by first attack, ties broken by the actuator's own ordinal."""
    assert voices, "subject_span needs at least one voice"
    for label, rows in voices.items():
        assert rows, f"voice {label} has no notes; a silent actuator is not a voice"
        assert all(a[0] <= b[0] for a, b in zip(rows, rows[1:])), (
            f"voice {label}: rows must be sorted by offset")
        assert label in ordinal_of, f"voice {label} has no actuator ordinal"
    return sorted(voices, key=lambda label: (voices[label][0][0], ordinal_of[label]))


def _a_holds_window(rows: list[tuple[Fraction, Fraction, int]], *, start: Fraction,
                    end: Fraction, grid: tuple[Fraction, ...]) -> bool:
    """Whether voice A is still sounding under the entry, sampled on the beat grid."""
    inside: list[Fraction] = [t for t in grid if start <= t < end]
    assert inside, f"entry window [{start}, {end}) holds no beat of the metre"
    live: int = sum(1 for t in inside if sounding_at(rows=rows, t=t) is not None)
    return Fraction(live, len(inside)) > _MIN_A_SOUNDING_SHARE


def subject_span(*, voices: dict[str, list[tuple[Fraction, Fraction, int]]],
                 metre: tuple[int, int],
                 ordinal_of: dict[str, int]) -> "SubjectSpan | str":
    """The subject length, or one of `SKIP_REASONS` naming why the movement states none."""
    assert metre[0] > 1, f"metre {metre} has a numerator of 1: an anacrusis marker, not a metre"
    order: list[str] = _entry_order(voices, ordinal_of)
    if len(order) < 2:
        return "one_voice"
    a_rows, b_rows = voices[order[0]], voices[order[1]]
    start, entry = a_rows[0][0], b_rows[0][0]
    span: Fraction = entry - start
    bar: Fraction = bar_length(metre=metre)
    grid: tuple[Fraction, ...] = beat_grid(metre=metre, end=entry + span + bar)
    if span < grid[1] - grid[0]:
        return "short"
    if not _a_holds_window(a_rows, start=entry, end=entry + span, grid=grid):
        return "a_silent"
    if sum(1 for offset, _d, _m in a_rows if entry <= offset < entry + span) < _MIN_A_ATTACKS:
        return "thin_cs"
    return SubjectSpan(whole_notes=span, bars_own_metre=span / bar,
                       frame_bars_4_4=ceil(span / bar_length(metre=_FRAME_METRE)))


@dataclass(frozen=True)
class AnswerSpan:
    """The distance from the movement's stated head to its stated ANSWER.

    The corpus's own claim about the subject's length, and a different instrument from
    `subject_span`: that one reads the NOTES (which actuator sounds when), this one reads
    the Tier-2 THEME labels. Where both apply they agree -- on all six inventions the onset
    method can measure, the two give the same Fraction -- and this one also speaks for the
    movements whose first voice rests under the answer, or whose encoding sounds more than
    one actuator from the downbeat, which the onset method must skip.

    `overlaps_head` is the guard that keeps it honest: an answer whose onset falls INSIDE
    the head's own span is not an exposition answer at that distance (it is a stretto, or a
    mislabelled accompanied opening), and the distance it states is not a subject length.
    """
    whole_notes: Fraction
    bars_own_metre: Fraction
    overlaps_head: bool


def answer_span(*, head: tuple[Fraction, Fraction], answer_off_lo: Fraction,
                metre: tuple[int, int]) -> AnswerSpan:
    """The head-to-answer distance, in whole notes and in bars of the movement's own metre."""
    assert metre[0] > 1, f"metre {metre} has a numerator of 1: an anacrusis marker, not a metre"
    assert head[1] > head[0], f"head span [{head[0]}, {head[1]}) runs backwards or is empty"
    span: Fraction = answer_off_lo - head[0]
    return AnswerSpan(whole_notes=span, bars_own_metre=span / bar_length(metre=metre),
                      overlaps_head=answer_off_lo < head[1])
