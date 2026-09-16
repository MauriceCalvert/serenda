# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The tonal / real / octave answer transform (design S5/S8).

COPIED and adapted from subject_generator.answer_generator (operator ruling: no import
from the doomed SG). Operates purely on 1-based scale degrees; durations pass through.
The real answer transposes every degree up a diatonic fifth; the tonal answer switches to
the complementary interval once the line crosses the tonic<->dominant boundary.
"""

from fractions import Fraction

from common.constants import ANSWER_FIFTH_STEP as _TONIC_STEP
from common.constants import ANSWER_FOURTH_STEP as _DOMINANT_STEP

_TONIC_REGION: frozenset[int] = frozenset({1, 2, 3, 4})
_DOMINANT_REGION: frozenset[int] = frozenset({5, 6, 7})
ANSWER_TYPES: frozenset[str] = frozenset({"tonal", "real", "octave"})
# The opening gesture is the first two notes: a dominant note reached later, in the
# body of the subject, does NOT call for a tonal answer (mirror of the SG's
# subject_dcp_answer._HEAD_LEN).
_HEAD_LEN: int = 2


def derive_answer_type(
    subject_degrees: list[int], opening_degree: int, head_len: int = _HEAD_LEN,
) -> str:
    """The answer a subject calls for: "tonal" when its HEAD emphasises the dominant, else
    "real". A dominant OPENING (degree 5) is always tonal; a tonic-opening subject is tonal
    only when the actual DOMINANT (degree 5) sounds in its head (the kopfmotiv, or the first
    two notes when the head is unknown) -- operator ruling 2026-09-02, classical practice: a
    1-7-1 neighbour head (degrees 6/7 but no 5) is answered REAL, not tonal.

    *head_len* is the head length (zones.kopfmotiv_end, or 2). Mirrors
    subject_generator.subject_dcp_answer; counterpoint never imports the doomed SG."""
    assert opening_degree in (1, 5), f"opening_degree {opening_degree} must be 1 or 5"
    if opening_degree == 5:
        return "tonal"
    return "tonal" if 5 in subject_degrees[:head_len] else "real"


def generate_answer(
    subject_degrees: list[int], subject_durations: list[Fraction],
    answer_type: str, opening_degree: int, head_len: int = _HEAD_LEN,
) -> tuple[list[int], list[Fraction]]:
    """(answer_degrees, answer_durations) for a subject. Durations are unchanged. *head_len*
    bounds the tonal mutation to the head (see _tonal_answer)."""
    assert answer_type in ANSWER_TYPES, f"answer_type {answer_type!r} not in {sorted(ANSWER_TYPES)}"
    assert opening_degree in (1, 5), f"opening_degree {opening_degree} must be 1 or 5"
    assert len(subject_degrees) == len(subject_durations), "degree/duration length mismatch"
    if answer_type == "octave":
        return list(subject_degrees), list(subject_durations)
    if answer_type == "real":
        degrees = [((deg - 1 + _TONIC_STEP) % 7) + 1 for deg in subject_degrees]
    else:
        degrees = _tonal_answer(
            subject_degrees=subject_degrees, opening_degree=opening_degree, head_len=head_len)
    assert all(1 <= d <= 7 for d in degrees), "answer degree out of [1,7] -- wrapping bug"
    return degrees, list(subject_durations)


def answer_steps(
    subject_degrees: list[int], opening_degree: int, answer_type: str, head_len: int = _HEAD_LEN,
) -> list[int]:
    """The per-note diatonic transposition the answer applies to each subject note. Real: a
    uniform fifth (_TONIC_STEP) on every note. Tonal: the boundary step inside the head, the
    real fifth after it -- the exact shift a co-sounding countersubject must be transported by
    to keep its verticals against the answer (answer_shift_map / transport_line)."""
    if answer_type == "real":
        return [_TONIC_STEP] * len(subject_degrees)
    assert answer_type == "tonal", f"answer_steps needs real|tonal, got {answer_type!r}"
    return [
        _step_for(degree=deg, opening_degree=opening_degree) if i < head_len else _TONIC_STEP
        for i, deg in enumerate(subject_degrees)
    ]


def _tonal_answer(
    subject_degrees: list[int], opening_degree: int, head_len: int,
) -> list[int]:
    """The tonal answer: the tonic<->dominant boundary step is taken ONLY inside the head
    (a dominant-region head note answers at the complementary interval); every note AFTER
    the head takes the REAL step (the uniform fifth). This confines the mutation to the
    opening gesture -- the old code let the boundary step run to the whole tail, over-
    tonicising every subsequent note (the report's loudest defect)."""
    steps: list[int] = answer_steps(
        subject_degrees=subject_degrees, opening_degree=opening_degree,
        answer_type="tonal", head_len=head_len)
    return [((deg - 1 + step) % 7) + 1  # lawcheck: L028 diatonic transposition wrap, one unit (scale steps)
            for deg, step in zip(subject_degrees, steps)]


def _step_for(degree: int, opening_degree: int) -> int:
    opening_region = _TONIC_REGION if opening_degree == 1 else _DOMINANT_REGION
    in_opening: bool = degree in opening_region
    if opening_degree == 1:
        return _TONIC_STEP if in_opening else _DOMINANT_STEP
    return _DOMINANT_STEP if in_opening else _TONIC_STEP


def answer_shift_map(
    subject_durations: list[Fraction], shifts_per_note: list[int],
) -> list[tuple[Fraction, Fraction, int]]:
    """The per-onset-window diatonic shift that forms the answer: the subject note sounding in
    [onset_lo, onset_hi) is transposed by `shift`. A co-sounding countersubject note is
    transported by the shift of the window its onset falls in (transport_line), so its
    verticals against the ANSWER match its certified verticals against the subject."""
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
    degrees: list[int], durations: list[Fraction], pitch_levels: list[int],
    shift_map: list[tuple[Fraction, Fraction, int]],
) -> tuple[list[int], list[Fraction], list[int]]:
    """Transport a line (the countersubject) so it sounds against the ANSWER instead of the
    subject: each note is transposed by the diatonic shift of the subject-note window its onset
    falls in. The transposition is carried in the PITCH LEVELS (the absolute contour the
    renderers add to the opening anchor, theory.degrees_to_midi_with_octave: pos = anchor +
    pl) -- NOT in the degrees, whose wrap to 1-7 would lose the octave and desync the line from
    the answer. The OPENING degree is therefore left as the anchor and the degrees pass through
    unchanged (the renderer reads only degrees[0] for the anchor and the pitch levels for the
    contour); durations pass through. Under a REAL answer (a uniform fifth) this is a uniform
    transposition that reproduces the certified verticals; a TONAL answer's head takes the
    boundary shift, the rest the fifth.

    Represented the way answer_pitch_levels represents the answer (each note's upward step in
    [0, 6], normalised to the first; #0436 made the two agree), so the two are consistent:
    the degrees WRAP 1-7 to the transposed degree (the renderer's opening anchor), and the
    pitch levels stay RELATIVE to the first note (pl[0] = 0) but carry each note's shift MINUS
    the first note's shift -- the octave rides in the wrapped opening degree + the renderer's
    opening octave, and degrees_to_midi_with_octave stays self-consistent (degree == position
    mod 7). For a uniform shift the pitch-level contour is unchanged (== the original)."""
    shift0: int = shift_at(onset=Fraction(0), shift_map=shift_map)
    out_degrees: list[int] = []
    out_levels: list[int] = []
    t: Fraction = Fraction(0)
    for deg, dur, pl in zip(degrees, durations, pitch_levels):
        shift: int = shift_at(onset=t, shift_map=shift_map)
        out_degrees.append(((deg - 1 + shift) % 7) + 1)
        out_levels.append(pl + shift - shift0)
        t += dur
    return out_degrees, list(durations), out_levels
