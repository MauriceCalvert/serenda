# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Single-line legality for a constructed subject (sg_engaging_subjects_solution.md 4.2 step 6).

The composed line is REALISED (spelled, leading-tone raise applied) and CHECKED -- never solved.
A line failing any check is refused and the composer draws again (D008/L021); nothing is patched.
Checks: at least six notes, rhythmic variety (the notes before the held close use at least two values),
compass, ambitus (a subject spans no more than a twelfth), the stylistic leap ceiling, no
augmented second, D006 asymmetry (no four-note oscillation, no palindrome across the line). `arrives`
is the close's check (4.2 step 4): the line ends on one of the frame's arrival degrees. These re-enter
only the composer's own accept/reject -- the DCP legal set is untouched (design commitment 3).
"""
from fractions import Fraction

from common.constants import MIN_ZONE_SKELETON_NOTES
from theory.harmony_realise import realise_statement_voices
from theory.leading_tone import leading_tone_alterations

_ANCHOR_OCT: int = 3          # SUBJECT_ANCHOR_OCT (midi.subject_demo_seat)
_COMPASS_LO: int = 45
_COMPASS_HI: int = 90
AMBITUS_CAP_ST: int = 19      # a perfect twelfth (probe ear-tuned: bounds the arpeggio wander); the solver's neutral domain reads it
_LEAP_CEILING_ST: int = 12    # the stylistic octave leap ceiling (subject_dcp_brief _MAX_LEAP_SEMITONES)
_AUG2_ST: int = 3             # a diatonic second (|Delta pitch-level| == 1) stretched to 3 semitones
# Operator ruling 2026-09-15, on hearing subject_C_43_117 (four crotchets, degrees 1-4-6-3): "unacceptable,
# shouldn't even be generated". A subject has at least six notes -- in his blind rankings of 1-bar
# subjects five-note ones won 1 of 10, six-note 1 of 7, seven-note 5 of 11 -- and rhythmic variety: the
# notes before its last one (the held close) use at least two note values, so four crotchets, or six 8ths
# running into a crotchet close, is refused.
_MIN_NOTES: int = 6
_MIN_VALUES_BEFORE_CLOSE: int = 2


def realise(degrees: tuple[int, ...], pitch_levels: tuple[int, ...],
            durations: tuple[Fraction, ...], key: str,
            metre: tuple[int, int]) -> tuple[list[int], list[int]]:
    """Spelled MIDI and per-note alteration for one subject line (leading-tone raise applied)."""
    alt = leading_tone_alterations(list(degrees), list(pitch_levels), key)
    notes = realise_statement_voices(
        voices=[(list(degrees), list(durations), list(pitch_levels), _ANCHOR_OCT, alt)],
        key=key, metre=metre)
    return [n.pitch for n in notes], alt


# The check names legality_faults reports, in the order it applies them. Named so a caller can say
# WHICH rule a line breaks: the composer only needs the bool, but the .mid import path
# (subject_generator.subject_import_build) reports every broken rule to the operator, whose own subject is
# held only to the structural ones. One list, so the names and the checks cannot drift apart.
FAULT_NOTE_COUNT: str = "note_count"
FAULT_NOTE_VALUES: str = "note_values"
FAULT_COMPASS: str = "compass"
FAULT_AMBITUS: str = "ambitus"
FAULT_LEAP: str = "leap"
FAULT_AUGMENTED_SECOND: str = "augmented_second"
FAULT_ASYMMETRY: str = "asymmetry"


def legality_faults(degrees: tuple[int, ...], pitch_levels: tuple[int, ...],
                    durations: tuple[Fraction, ...], key: str,
                    metre: tuple[int, int], *, min_notes: int = _MIN_NOTES) -> tuple[str, ...]:
    """The names of the subject-legality checks the realised single line FAILS, empty when it is
    legal. The composer reads only whether this is empty (is_legal); the import path reports the
    names."""
    faults: list[str] = []
    if len(pitch_levels) < min_notes:
        faults.append(FAULT_NOTE_COUNT)
    if len(set(durations[:-1])) < _MIN_VALUES_BEFORE_CLOSE:
        faults.append(FAULT_NOTE_VALUES)
    midi, _alt = realise(degrees, pitch_levels, durations, key, metre)
    if any(m < _COMPASS_LO or m > _COMPASS_HI for m in midi):
        faults.append(FAULT_COMPASS)
    if max(midi) - min(midi) > AMBITUS_CAP_ST:
        faults.append(FAULT_AMBITUS)
    if any(abs(midi[i + 1] - midi[i]) > _LEAP_CEILING_ST for i in range(len(midi) - 1)):
        faults.append(FAULT_LEAP)
    if any(abs(pitch_levels[i + 1] - pitch_levels[i]) == 1 and abs(midi[i + 1] - midi[i]) == _AUG2_ST
           for i in range(len(midi) - 1)):
        faults.append(FAULT_AUGMENTED_SECOND)
    iv = [pitch_levels[i + 1] - pitch_levels[i] for i in range(len(pitch_levels) - 1)]
    oscillation = any(iv[i] == iv[i + 2] == -iv[i + 1] and iv[i] != 0 for i in range(len(iv) - 2))
    palindrome = list(pitch_levels) == list(pitch_levels)[::-1] and len(set(pitch_levels)) > 1
    if oscillation or palindrome:
        faults.append(FAULT_ASYMMETRY)
    return tuple(faults)


def is_legal(degrees: tuple[int, ...], pitch_levels: tuple[int, ...],
             durations: tuple[Fraction, ...], key: str,
             metre: tuple[int, int]) -> bool:
    """True iff the realised single line passes every subject-legality check above."""
    return not legality_faults(degrees, pitch_levels, durations, key, metre)


def arrives(degrees: tuple[int, ...], arrival_degrees: frozenset[int]) -> bool:
    """True iff the line's last note is one of *arrival_degrees* -- the chord tones of the frame's
    final slot. A close that lands anywhere else is refused, never patched (D008)."""
    return bool(degrees) and degrees[-1] in arrival_degrees


def zones_developable(*, kopfmotiv_end: int, fortspinnung_end: int, note_count: int) -> bool:
    """True iff this subject gives the episode planner MORE THAN ONE material (#0496 axis 2).

    An episode is transposed repetitions of a paired skeleton cut from one of the subject's zones,
    and the planner folds `inverted_kopfmotiv` into `kopfmotiv` -- the head read upside down is the
    head. So the materials are HEAD / SPIN / CLOSE, and a row is condemned when NEITHER spun zone
    is viable, leaving the head and its inversion as the only sources: every episode of every piece
    drawn on that row then spins the same head and differs from its neighbours by transposition
    alone.

    **It is `fortspinnung` OR `kadenz`, never both.** #0496 section 6 says "fortspinnung or kadenz
    ... under two notes", which reads as requiring both, and that is wrong -- measured over 120
    drafts per frame length, the KADENZ zone is one note in almost every subject the composer
    builds ((4,1,1), (3,7,1), (3,15,1) ...), so demanding two there refuses about half of every
    batch. The probe that produced the finding's numbers states the real condition: a row whose
    "spin and close zones hold fewer than two notes EACH". One viable spun zone is enough.

    The KOPFMOTIV is deliberately not checked. A one-note head is a legitimate head MOTIF, and its
    boundary drives `derive_answer_type` (`subject_import_zones`), so policing it would change the
    ANSWER every piece sounds -- refused by name in the same section.

    This is the SUBJECT half of `episode.episode_planner_zone._zone_viable`, which is the authority
    and is stronger: it also requires enough CS notes overlapping the zone's time span. It needs a
    realised subject+CS PAIR, and subject construction has none -- the CS is paired later by the
    DCP search -- so this refuses only what could never be viable whatever CS arrives, and shares
    the planner's constant rather than re-implementing its logic (A007).

    A REFUSAL at construction, beside `is_legal` and `arrives` in the same retry loop, so the draw
    gets another attempt rather than the batch silently shrinking."""
    assert 0 <= kopfmotiv_end <= fortspinnung_end <= note_count, (
        f"zone boundaries out of order: kopf {kopfmotiv_end}, fort {fortspinnung_end}, "
        f"notes {note_count}"
    )
    return (fortspinnung_end - kopfmotiv_end >= MIN_ZONE_SKELETON_NOTES
            or note_count - fortspinnung_end >= MIN_ZONE_SKELETON_NOTES)
