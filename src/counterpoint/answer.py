# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The tonal / real / octave answer transform (design S5/S8).

COPIED and adapted from subject_generator.answer_generator (operator ruling: no import
from the doomed SG). Operates on 1-based scale degrees and the subject's pitch levels;
durations pass through. The real answer transposes every degree up a diatonic fifth; the
tonal answer states the head's STRUCTURAL dominant a fourth up instead, as the tonic.

**Which notes a tonal answer mutates -- measured, not assumed** (2026-09-16). Over the
imitative expositions of Bach's inventions, sinfonias and fugues (canonical.db, the P1 windows
of #0436's countersubject mine; 29 windows with a mutation), a subject's degree 5 is answered at
the fourth on 12 of 14 opening notes, but on only 3 of 50 PASSING notes (reached and left by
step). The notes beside a mutated 5 keep the real fifth (BWV 866's 5 6 5, answered 1 3 1; BWV
867, 885, 889). The former rule mutated every head note of degree 5, 6 or 7, so a head that runs
up the scale through its dominant (1 2 3 4 5 6) was answered 5 6 7 1 1 #1: the step into the
passing 5 became a repeated note and its neighbour a chromatic slide, the bend blind Bob heard in
bar 2 of every seed-1000 minor invention. A passing dominant is a scale note, not a tonal event.

**And a mutation may never FLATTEN the subject's step into a repeated note** (2026-09-21, #0510;
`data/mined/_corpus/tonal_answer.yaml`, `tools/research/mine_tonal_answer.py`). The test above judges each
degree 5 alone, so the mutation could land in the middle of a conjunct move -- and where the
subject STEPS UP into a mutated note, the answer sounds the note it has just sung. Bach does not:
over the 24 tonal answers of that population, the fourth is a contiguous RUN (22 hold exactly
one), **no run begins on a rising step (0 of 26)**, and only one answered interval in 357 is
flattened to a repeat at all. So a run whose ENTRY would flatten a rising step is DROPPED, and it
cannot instead be reached back over the rise: extending it to the subject's first note would
state that note at the fourth, which Bach does when the note is the dominant (12 of 12) and never
otherwise (0 of 11 tonic openings). A head left with no mutation takes a REAL answer, and the
climb survives entire.

**The mirror clause is deliberately NOT written**, and this is the measurement's negative result.
A run's EXIT on a FALLING step flattens the same way, Bach repairs it by carrying the run forward
(BWV 870 answers 5 4 5 1 with 1 7 1 5) and does it unrepaired once (BWV 876, the 1 in 357). The
repair is refused here because blind Bob has already read our unrepaired form -- `prize_C_17_00`,
whose 5 4 3 2 1 head is answered 1 1 7 6 5 -- and called it *"a correct tonal answer ... Orthodox,
and right"* (2026-09-20, recorded in #0510). Carrying the run would change that approved cell, and
the ear outranks the count. A falling step is heard as an arrival; a rising one was a climb.

The same read REFUTED #0489, which asked for the head's opening INTERVAL to be protected: Bach
opens it from a step to a leap in 7 of his 24 tonal answers (BWV 847's G A-flat is answered C
E-flat), closes it in 6 and keeps it in 11. Changing the first interval's class is his practice,
not a defect, and no clause here guards it.
"""

from fractions import Fraction

from common.constants import ANSWER_TYPES as _ANSWER_TYPES
from common.constants import ANSWER_FIFTH_STEP as _TONIC_STEP
from common.constants import ANSWER_FOURTH_STEP as _DOMINANT_STEP

_DOMINANT_DEGREE: int = 5
# A move of at most one diatonic step (or a repeat) is a step; anything wider is a leap.
_MAX_STEP_LEVELS: int = 1
# Re-exported for the callers that have always read it from here; it is DEFINED in
# common.constants_form, beside ANSWER_FIFTH_STEP and ANSWER_FOURTH_STEP, because
# common.domain_subject validates against it and common must not import counterpoint.
ANSWER_TYPES = _ANSWER_TYPES
# The opening gesture is the first two notes: a dominant note reached later, in the
# body of the subject, does NOT call for a tonal answer (mirror of the SG's
# subject_dcp_answer._HEAD_LEN).
_HEAD_LEN: int = 2


def flattens(pitch_levels: list[int], fourths: frozenset[int], i: int) -> bool:
    """Does the transposition boundary before note *i* collapse the subject's own move into a
    REPEATED note? Entering the fourth narrows the interval by one diatonic step and leaving it
    widens it by one, so a rise INTO a fourth run and a fall OUT of one each flatten a step to a
    repeat. Notes on the same side of the boundary carry no boundary and never flatten."""
    entering: bool = i in fourths
    if entering == (i - 1 in fourths):
        return False
    shift: int = _DOMINANT_STEP - _TONIC_STEP if entering else _TONIC_STEP - _DOMINANT_STEP
    return pitch_levels[i] - pitch_levels[i - 1] + shift == 0


def _run_from(fourths: frozenset[int], start: int) -> frozenset[int]:
    """The contiguous run of fourths beginning at *start*."""
    end: int = start
    while end + 1 in fourths:
        end += 1
    return frozenset(range(start, end + 1))


def _without_flattened_entries(pitch_levels: list[int], fourths: frozenset[int]) -> frozenset[int]:
    """Every run whose ENTRY would flatten a rising step, dropped entire: the answer would repeat
    the note the subject has just stepped up from, and no legal run reaches back over the rise."""
    out: set[int] = set(fourths)
    starts: list[int] = [i for i in sorted(fourths) if i - 1 not in fourths and i > 0]
    for start in (i for i in starts if flattens(pitch_levels, fourths, i)):
        out -= set(_run_from(fourths, start))
    return frozenset(out)


def tonal_notes(subject_degrees: list[int], subject_pitch_levels: list[int], head_len: int) -> frozenset[int]:
    """The indices a tonal answer states at the fourth: every degree-5 note inside the head that
    is the subject's first note or is not PASSING (a passing note is reached and left by step),
    less any whose run would be ENTERED on a rising step and so flatten the climb into a repeated
    note (Bach: 0 of 26 runs; see the module docstring). Empty when the subject has no structural
    dominant in its head -- it then takes a real answer, and so does one whose only structural
    dominant is the crest of a stepwise climb."""
    assert len(subject_degrees) == len(subject_pitch_levels), (
        f"{len(subject_degrees)} degrees against {len(subject_pitch_levels)} pitch levels")
    assert head_len >= 1, f"a head of {head_len} notes"
    last: int = len(subject_degrees) - 1

    def passing(i: int) -> bool:
        return (0 < i < last
                and abs(subject_pitch_levels[i] - subject_pitch_levels[i - 1]) <= _MAX_STEP_LEVELS
                and abs(subject_pitch_levels[i + 1] - subject_pitch_levels[i]) <= _MAX_STEP_LEVELS)

    structural: frozenset[int] = frozenset(i for i, degree in enumerate(subject_degrees[:head_len])
                                           if degree == _DOMINANT_DEGREE and not passing(i))
    return _without_flattened_entries(subject_pitch_levels, structural)


def derive_answer_type(
    subject_degrees: list[int], subject_pitch_levels: list[int], head_len: int = _HEAD_LEN,
) -> str:
    """The answer a subject calls for: "tonal" when its HEAD holds a structural dominant
    (`tonal_notes`: a degree 5 that opens the subject or is touched by a leap), else "real".
    A dominant OPENING is therefore always tonal; a 1-7-1 neighbour head (no 5) is real
    (operator ruling 2026-09-02), and so is a head that only passes through its 5.

    *head_len* is the head length (zones.kopfmotiv_end, or 2). Mirrors
    subject_generator.subject_dcp_answer; counterpoint never imports the doomed SG."""
    return "tonal" if tonal_notes(subject_degrees, subject_pitch_levels, head_len) else "real"


def generate_answer(
    subject_degrees: list[int], subject_pitch_levels: list[int], subject_durations: list[Fraction],
    answer_type: str, head_len: int = _HEAD_LEN,
) -> tuple[list[int], list[Fraction]]:
    """(answer_degrees, answer_durations) for a subject. Durations are unchanged. *head_len*
    bounds the tonal mutation to the head (see `tonal_notes`)."""
    assert answer_type in ANSWER_TYPES, f"answer_type {answer_type!r} not in {sorted(ANSWER_TYPES)}"
    assert len(subject_degrees) == len(subject_durations), "degree/duration length mismatch"
    if answer_type == "octave":
        return list(subject_degrees), list(subject_durations)
    steps: list[int] = answer_steps(subject_degrees=subject_degrees, subject_pitch_levels=subject_pitch_levels,
                                    answer_type=answer_type, head_len=head_len)
    degrees: list[int] = [((deg - 1 + step) % 7) + 1  # lawcheck: L028 diatonic transposition wrap, one unit (scale steps)
                          for deg, step in zip(subject_degrees, steps)]
    assert all(1 <= d <= 7 for d in degrees), "answer degree out of [1,7] -- wrapping bug"
    return degrees, list(subject_durations)


def answer_steps(
    subject_degrees: list[int], subject_pitch_levels: list[int], answer_type: str, head_len: int = _HEAD_LEN,
) -> list[int]:
    """The per-note diatonic transposition the answer applies to each subject note. Real: a
    uniform fifth (_TONIC_STEP) on every note. Tonal: the fourth on the head's structural
    dominant (`tonal_notes`), the real fifth everywhere else -- the shift a co-sounding
    countersubject is transported by to keep its verticals against the answer, save where that
    breaks its line (answer_shift_map; counterpoint.answer_countersubject)."""
    if answer_type == "real":
        return [_TONIC_STEP] * len(subject_degrees)
    assert answer_type == "tonal", f"answer_steps needs real|tonal, got {answer_type!r}"
    fourths: frozenset[int] = tonal_notes(subject_degrees, subject_pitch_levels, head_len)
    assert fourths, f"a tonal answer to {subject_degrees} with no structural dominant in its {head_len}-note head"
    return [_DOMINANT_STEP if i in fourths else _TONIC_STEP for i in range(len(subject_degrees))]


def answer_shift_map(
    subject_durations: list[Fraction], shifts_per_note: list[int],
) -> list[tuple[Fraction, Fraction, int]]:
    """The per-onset-window diatonic shift that forms the answer: the subject note sounding in
    [onset_lo, onset_hi) is transposed by `shift`. A co-sounding countersubject note takes the
    shift of the window its onset falls in, keeping its certified vertical against the note it is
    attacked with, save where a fourth run's block would break its line
    (`counterpoint.answer_countersubject.countersubject_steps`)."""
    assert len(subject_durations) == len(shifts_per_note), (
        f"subject durations ({len(subject_durations)}) and shifts ({len(shifts_per_note)}) "
        f"must be parallel")
    windows: list[tuple[Fraction, Fraction, int]] = []
    t: Fraction = Fraction(0)
    for dur, shift in zip(subject_durations, shifts_per_note):
        windows.append((t, t + dur, shift))
        t += dur
    return windows


def shift_at(onset: Fraction, shift_map: list[tuple[Fraction, Fraction, int]]) -> int:
    """The shift of the subject-note window containing *onset*; the last window's shift for a
    CS note at or past the subject's end (the tail sounds against the answer's last note)."""
    for lo, hi, shift in shift_map:
        if lo <= onset < hi:
            return shift
    return shift_map[-1][2]


def transport_line(
    degrees: list[int], durations: list[Fraction], pitch_levels: list[int], steps: list[int],
) -> tuple[list[int], list[Fraction], list[int]]:
    """Transport a line (the countersubject) so it sounds against the ANSWER instead of the
    subject: each note is transposed by its own diatonic step (*steps*, one per note -- which
    step each note takes is `counterpoint.answer_countersubject.countersubject_steps`'). The
    transposition is carried in the PITCH LEVELS (the absolute contour the renderers add to the
    opening anchor, theory.degrees_to_midi_with_octave: pos = anchor + pl) -- NOT in the degrees,
    whose wrap to 1-7 would lose the octave and desync the line from the answer. Durations pass
    through. Under a REAL answer (a uniform fifth) this is a uniform transposition that
    reproduces the certified verticals.

    Represented the way answer_pitch_levels represents the answer (each note's upward step in
    [0, 6], normalised to the first; #0436 made the two agree), so the two are consistent:
    the degrees WRAP 1-7 to the transposed degree (the renderer's opening anchor), and the
    pitch levels stay RELATIVE to the first note (pl[0] = 0) but carry each note's step MINUS
    the first note's step -- the octave rides in the wrapped opening degree + the renderer's
    opening octave, and degrees_to_midi_with_octave stays self-consistent (degree == position
    mod 7). For a uniform step the pitch-level contour is unchanged (== the original)."""
    assert len(degrees) == len(durations) == len(pitch_levels) == len(steps), (
        f"a line of {len(degrees)} degrees, {len(durations)} durations, {len(pitch_levels)} levels "
        f"and {len(steps)} steps cannot be transported")
    out_degrees: list[int] = [((deg - 1 + step) % 7) + 1  # lawcheck: L028 diatonic-degree wrap (scale steps)
                              for deg, step in zip(degrees, steps)]
    out_levels: list[int] = [pl + step - steps[0] for pl, step in zip(pitch_levels, steps)]
    return out_degrees, list(durations), out_levels
