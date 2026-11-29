# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The step each COUNTERSUBJECT note takes against a TONAL answer (duetto D/37 bar 2, 2026-09-29).

The countersubject is composed against the subject; the exposition sounds it against the answer, so it is
transposed there. A tonal answer states the head's dominant at the FOURTH and the rest at the fifth, and a
countersubject note takes the step of the answer note it sounds against, which keeps its certified vertical.

**Read at the note's onset alone, that carried a held note mechanically.** D/37 (`prize_C_42_09`, home D): the
countersubject B G F# D F# B falls a third and steps down at every subject statement, and sounded against the answer
as F#5 C5 C#5 A4 C#5 F#5. Its G is attacked on the half-beat under the answer's mutated note but sounds on through
beat 2, where the answer is back at the fifth; taking the fourth from its onset, it sounded C natural -- in neither D
nor A -- reached by the tritone F#-C and left by the chromatic C-C#. Blind Bob: *"the countersubject is carried onto
the tonal answer mechanically."* So a note takes the fourth only where the mutation holds it: attacked under a
note answered at the fourth AND heard there, its METRICALLY STRONGEST sounding point (the onset on a tie) under the
fourth too. Every other note takes the fifth, the answer's prevailing step. D/37's G is heard against beat 2's F#3 and
takes the fifth: F#5 D5 C#5 A4 C#5 F#5, the line whole. Bach's nearest case is the same (BWV 847, a mid-subject run
one eighth long: the countersubject stays at the fifth in both later statements, paying a sixteenth's dissonance), and
his one regular note held across a run's edge takes the prevailing step (BWV 863).

The rule only ever moves a note OUT of the fourth, never into it. A first build let a note attacked at the fifth take
the fourth where a stronger point fell under the mutation, and invention A/1013 sounded D natural in an E-major slot:
the planner keys each note's harmony at its onset (`planner.entry_planner_answer`, #0436). So a note attacked at the
fifth keeps it, and a note attacked at the fourth that takes the fifth sounds a dominant-key pitch in a home-key slot,
diatonic there for every degree but the dominant's leading tone.

How a note that takes the fourth is SPELLED is `counterpoint.answer_transposition.countersubject_alterations`'s
(operator ruling 2026-09-29, *"Stay in the home key"*): the home key's own scale step, not the exact fourth (#0436),
which above a major subdominant is the lowered seventh (in minor, above the sixth or raised seventh, the lowered
second or raised third) -- outside the home key the run is answered in. Over the 24 tonal answers of Bach's
inventions, sinfonias and WTC fugues (`tools/research/mine_tonal_answer.py`'s population, read 2026-09-29), the line against
the answer sounds none of its 68 notes under a fourth run outside both keys, and it crosses the 35 changes of the
answer's step by no chromatic semitone and no tritone. A transport-made augmented or diminished interval at a run's
edge is not addressed (`docs/Tier4_Specs/fingerprints_w1_form.md` 4.7c records the count).

Onsets are measured from the answer's entry, which every exposition places on a bar line.
"""
from fractions import Fraction

from common.constants import ANSWER_FIFTH_STEP, ANSWER_FOURTH_STEP
from counterpoint.answer import shift_at
from theory.metre import bar_length, is_strong_beat_onset
from theory.metre_beats import is_beat_onset, subdivision_length

# Metric weight, strongest first: the bar line, a strong beat, a beat, the beat's first subdivision, anything finer.
_DOWNBEAT, _STRONG_BEAT, _BEAT, _SUBDIVISION, _FINER = 4, 3, 2, 1, 0


def metric_weight(onset: Fraction, metre: tuple[int, int]) -> int:
    """How strongly *metre* stresses *onset* (whole notes from a bar line)."""
    if onset % bar_length(metre=metre) == 0:
        return _DOWNBEAT
    if is_strong_beat_onset(onset, metre):
        return _STRONG_BEAT
    if is_beat_onset(onset=onset, metre=metre):
        return _BEAT
    return _SUBDIVISION if onset % subdivision_length(metre=metre) == 0 else _FINER


def countersubject_steps(
    *, durations: list[Fraction], shift_map: list[tuple[Fraction, Fraction, int]], metre: tuple[int, int],
) -> list[int]:
    """Each countersubject note's diatonic step against the answer whose per-window steps are *shift_map*
    (`counterpoint.answer.answer_shift_map`): the fourth where the note is attacked under a fourth run and its
    metrically strongest sounding point -- its onset, or a change of the answer's step while it sounds, the earlier
    on a tie -- lies under one too; the fifth everywhere else."""
    changes: list[Fraction] = [lo for (lo, _hi, step), (_lo, _hi2, before) in zip(shift_map[1:], shift_map)
                               if step != before]
    steps: list[int] = []
    onset: Fraction = Fraction(0)
    for duration in durations:
        points: list[Fraction] = [onset] + [t for t in changes if onset < t < onset + duration]
        strongest: Fraction = max(points, key=lambda t: (metric_weight(t, metre), -t))
        attacked: int = shift_at(onset=onset, shift_map=shift_map)
        stressed: int = shift_at(onset=strongest, shift_map=shift_map)
        steps.append(ANSWER_FOURTH_STEP if attacked == stressed == ANSWER_FOURTH_STEP else ANSWER_FIFTH_STEP)
        onset += duration
    return steps
