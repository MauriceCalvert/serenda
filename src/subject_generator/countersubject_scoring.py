"""CS selection scoring: harsh-contact and suspension counters plus the per-solution
score (M008 split of countersubject).

The selection-time scoring block extracted from ``countersubject.py``: it counts
harsh vertical contacts and true suspensions in a solved CS and rolls them into the
variety-minus-harsh-plus-suspension score the solver's accept loop ranks by. Pure
arithmetic over degrees/durations/pitch-levels -- no CP-SAT -- so the solve module
imports these back. ``_cs_onsets`` is the shared onset-walk both counters need
(hoisted here so the two do not each rebuild it).
"""

from fractions import Fraction

from common.domain import ResolvedBrief
from theory.metre import is_strong_beat_onset
from theory.sg_constants import MAJOR_SEMITONES, MINOR_SEMITONES
from subject_generator.solver import FixedVoice
from subject_generator.countersubject_rhythm_life import (
    DOVETAIL_WEIGHT,
    RHYTHM_VARIETY_WEIGHT,
    count_rhythm_changes,
    dovetail_score,
)

# Selection-time reward per true suspension a candidate CS carries (#0092).
# The CP-SAT objective makes EACH solve prefer a suspension for its own
# rhythm, but the cross-rhythm selection below scores by variety - harsh, and
# a held suspension repeat costs one variety point (its adjacent pair is a
# held equal pitch). Left unrewarded, the bland species-one candidate wins
# the selection even when a suspension-carrying candidate exists -- the exact
# "correct verticals, no pull" Bob ruled against. This bonus (per real,
# step-down-resolving suspension) sits above the 10-per-degree variety scale
# so a candidate that LEANS is preferred to one that does not, while still
# yielding to the harsh-contact penalty (a suspension is never worth a
# genuine clang). Module-private by reach: only _solution_score reads it.
SUSPENSION_SELECTION_BONUS: int = 25

_VARIETY_WEIGHT: int = 10
_HARSH_WEIGHT: int = 15

# How long a CS note must sound before a fixed-voice attack under it counts as a harsh
# contact (the "sustained note" of _count_harsh_contacts' Case B). A crotchet: a shorter
# note is gone before the clash can register, so a 7th or tritone struck against it is
# passing colour, not a clang the ear holds against the candidate.
_EXPOSED_NOTE_MIN: Fraction = Fraction(1, 4)


def _cs_onsets(
    cs_durations: list[Fraction],
    cs_onset: Fraction,
) -> list[Fraction]:
    """The onset of each CS note: a running prefix-sum of durations from cs_onset."""
    cs_onsets: list[Fraction] = []
    pos: Fraction = cs_onset
    for dur in cs_durations:
        cs_onsets.append(pos)
        pos += dur
    return cs_onsets


def _complementary_notes_per_bar(
    notes_per_bar: tuple[int, int],
) -> tuple[int, int]:
    """Return a shifted note-count range for rhythmic contrast in CS voices."""
    return (max(1, notes_per_bar[0] - 1), max(2, notes_per_bar[1] - 1))


def _count_harsh_contacts(
    cs_degrees: list[int],
    cs_durations: list[Fraction],
    cs_onset: Fraction,
    fixed_voices: list[FixedVoice],
    mode: str,
) -> int:
    """Count Case B harsh contacts: sustained CS note vs passing fv attacks.

    A harsh contact is a fv attack during a sustained CS note (>= crotchet)
    that forms a diatonic 7th (class 6) or tritone with the CS degree.
    """
    scale_st: dict[int, int] = MAJOR_SEMITONES if mode == "major" else MINOR_SEMITONES

    # Build CS onset/end arrays.
    cs_onsets: list[Fraction] = _cs_onsets(cs_durations=cs_durations, cs_onset=cs_onset)
    cs_ends: list[Fraction] = [onset + dur for onset, dur in zip(cs_onsets, cs_durations)]

    count: int = 0
    for fv in fixed_voices:
        if not fv.consonance_only:
            continue
        for fi, fv_onset in enumerate(fv.onsets):
            if fv_onset < cs_onsets[0] or fv_onset >= cs_ends[-1]:
                continue
            # Find which CS note is sounding.
            for k in range(len(cs_degrees)):
                if cs_onsets[k] <= fv_onset < cs_ends[k]:
                    if cs_onsets[k] == fv_onset:
                        break  # simultaneous attack, not a sustain clash
                    if cs_durations[k] < _EXPOSED_NOTE_MIN:
                        break  # short note, not exposed
                    cs_d: int = cs_degrees[k]
                    fv_d: int = fv.degrees[fi]
                    diatonic_iv: int = (fv_d - cs_d) % 7
                    if diatonic_iv == 6:
                        count += 1
                    elif diatonic_iv in (3, 4):
                        if (scale_st[fv_d] - scale_st[cs_d]) % 12 == 6:
                            count += 1
                    break
    return count


def _count_suspensions(
    cs_degrees: list[int],
    cs_pitch_levels: list[int],
    cs_durations: list[Fraction],
    cs_onset: Fraction,
    metre: tuple[int, int],
) -> int:
    """Count true suspensions in a solved CS: a note held (same degree AND
    same realised pitch level) from a weak onset into a STRONG-beat onset,
    resolving DOWN by step (pl[k+1] == pl[k] - 1).

    These are exactly the held repeats the solver's suspension reification
    emits (#0092): the reification only admits the held shape at a sanctioned
    suspension index, and the suspension-reward block hard-enforces the
    step-down resolution, so a held equal-pitch strong-beat pair that steps
    down is a genuine prepared+resolved suspension -- not a bare clash. The
    realiser (harmony.tie_suspensions) merges the held pair into the one
    sustained note R015 accepts. Selection rewards each so a leaning CS wins
    over a species-one one (the #0092 ear ruling)."""
    cs_onsets: list[Fraction] = _cs_onsets(cs_durations=cs_durations, cs_onset=cs_onset)
    count: int = 0
    for k in range(1, len(cs_degrees)):
        if cs_degrees[k] != cs_degrees[k - 1]:
            continue
        if cs_pitch_levels[k] != cs_pitch_levels[k - 1]:
            continue
        if not is_strong_beat_onset(onset=cs_onsets[k], metre=metre):
            continue
        if k + 1 >= len(cs_pitch_levels):
            continue
        if cs_pitch_levels[k + 1] != cs_pitch_levels[k] - 1:
            continue
        count += 1
    return count


def _solution_score(
    degrees_out: list[int],
    pls_out: list[int],
    cs_rhythm: list[Fraction],
    fixed_voices: list[FixedVoice],
    brief: ResolvedBrief,
    zone_onset: Fraction,
) -> int:
    """Rank a kept CS solution across melody, harmony AND rhythm:

        melodic_variety * 10
      - harsh_penalty * 15
      + suspensions * 25
      + rhythm_variety * 10          (as important as melodic, operator 2026-07-20)
      + dovetailing * 15             (one voice moves while the other sustains)

    The rhythm terms (countersubject_rhythm_life) are what lift an interlocking,
    rhythmically alive CS over the bland even-note stream a rhythm-blind score
    used to pick at equal pitch variety.
    """
    variety: int = sum(
        1 for a, b in zip(degrees_out, degrees_out[1:]) if a != b
    )
    harsh_penalty: int = _count_harsh_contacts(
        cs_degrees=degrees_out,
        cs_durations=cs_rhythm,
        cs_onset=zone_onset,
        fixed_voices=fixed_voices,
        mode=brief.mode,
    )
    # #0092: reward a CS that LEANS -- a prepared, step-down-resolving
    # suspension -- so a leaning candidate is preferred over a bland
    # species-one one. Counts only true suspensions (the held equal-
    # pitch strong-beat pair the reification emits, resolving down).
    suspension_bonus: int = _count_suspensions(
        cs_degrees=degrees_out,
        cs_pitch_levels=pls_out,
        cs_durations=cs_rhythm,
        cs_onset=zone_onset,
        metre=brief.metre,
    ) * SUSPENSION_SELECTION_BONUS
    cs_onsets: list[Fraction] = _cs_onsets(
        cs_durations=cs_rhythm, cs_onset=zone_onset,
    )
    rhythm_life: int = (
        count_rhythm_changes(cs_durations=cs_rhythm) * RHYTHM_VARIETY_WEIGHT
        + dovetail_score(
            cs_onsets=cs_onsets, cs_durations=cs_rhythm, fixed_voices=fixed_voices,
        ) * DOVETAIL_WEIGHT
    )
    return (
        variety * _VARIETY_WEIGHT
        - harsh_penalty * _HARSH_WEIGHT
        + suspension_bonus
        + rhythm_life
    )
