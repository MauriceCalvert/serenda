# Degree convention: 1-based (tonic=1, leading tone=7)

"""The answer's ACCIDENTALS: an exact transposition (#0436, option 1 of the operator's ruling 2026-09-16).

Measured over Bach's imitative expositions (P1 of the countersubject mine, 52 windows, 947 notes matched by offset):
99% of the answer's notes sound their subject note transposed by an exact perfect fifth or perfect fourth, and 44 of
45 major leading tones after the head are answered by the dominant's raised tone (F# for B in C). Answering inside the
home key's scale -- the former rule, which dropped every alteration -- appears on 0.5%. So a note transposed by a
diatonic FIFTH (counterpoint.answer's step 4) sounds 7 semitones higher, by a FOURTH (step 3) 5, at the octave 0, and
the alteration against the home scale is whatever makes that exact. The countersubject transported to sound against
it (counterpoint.answer.transport_line) takes the same exact FIFTH, so the two stay in one key there; under the
FOURTH it takes the home key's own scale step instead (`countersubject_alterations`, operator ruling 2026-09-29,
*"Stay in the home key"*, amending #0436 for the countersubject only): the exact fourth is the lowered seventh over a
major subdominant, a note Bach's countersubjects never sound under the fourth run. Which step each countersubject
note takes is `counterpoint.answer_countersubject`'s: the answer's step where the metre stresses the note (D/37,
2026-09-29).
"""
from fractions import Fraction

from common.constants import ANSWER_FIFTH_STEP, ANSWER_FOURTH_STEP, ANSWER_STEP_SEMITONES
from common.domain import GeneratedSubjectPair
from counterpoint.answer import answer_shift_map, answer_steps, transport_line
from counterpoint.answer_countersubject import countersubject_steps
from theory.harmony import answer_pitch_levels
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key

Line = tuple[list[int], list[Fraction], list[int], list[int] | None]

# Any fixed seat: a semitone difference between two diatonic positions is octave-invariant.
_SEAT: int = 35


def exact_alterations(*, degrees: list[int], pitch_levels: list[int], alterations: list[int] | None,
                      steps: list[int], key: str) -> list[int] | None:
    """The per-note alteration (against *key*'s scale) of the line (*degrees*, *pitch_levels*, *alterations*)
    transposed note by note by *steps* (diatonic, as answer_steps issues them), so that every note sounds exactly a
    perfect fifth or fourth above its original. None when every note is diatonic (the pair's convention)."""
    assert len(degrees) == len(pitch_levels) == len(steps), (
        f"a line of {len(degrees)} degrees, {len(pitch_levels)} levels and {len(steps)} steps cannot be transposed")
    assert set(steps) <= set(ANSWER_STEP_SEMITONES), (
        f"steps {sorted(set(steps))} are not a fifth ({ANSWER_FIFTH_STEP}) or a fourth ({ANSWER_FOURTH_STEP})")
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    original: list[int] = list(alterations) if alterations is not None else [0] * len(degrees)
    assert len(original) == len(degrees), f"{len(original)} alterations for {len(degrees)} notes"
    out: list[int] = []
    for pl, alteration, step in zip(pitch_levels, original, steps):
        pos: int = _SEAT + degrees[0] - 1 + pl - pitch_levels[0]
        diatonic: int = (diatonic_pos_to_midi(pos=pos + step, root_pc=root_pc, scale=scale)
                         - diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale))
        out.append(alteration + ANSWER_STEP_SEMITONES[step] - diatonic)
    return out if any(out) else None


def countersubject_alterations(*, degrees: list[int], pitch_levels: list[int], alterations: list[int] | None,
                               steps: list[int], key: str) -> list[int] | None:
    """The per-note alteration (against *key*'s scale) of the COUNTERSUBJECT transported by *steps* to sound against
    a tonal answer (operator ruling 2026-09-29, *"Stay in the home key"*, amending #0436 for the countersubject only).
    A note taking the FIFTH is the exact fifth above its original (`exact_alterations`: the dominant's own
    accidentals). A note taking the FOURTH moves a diatonic fourth and sounds the home key's own scale step there,
    unaltered: the exact fourth is the lowered seventh above a major subdominant, and in minor the lowered second
    above the sixth and the raised third above the raised seventh -- notes outside the home key the fourth run is
    answered in (Bach's countersubjects sound none of their 68 notes under a fourth run outside both keys,
    `answer_countersubject` records the reading). The answer's own notes keep the exact fourth
    (`answer_alterations`). None when every note is diatonic."""
    exact: list[int] | None = exact_alterations(degrees=degrees, pitch_levels=pitch_levels, alterations=alterations,
                                                steps=steps, key=key)
    per_note: list[int] = exact if exact is not None else [0] * len(steps)
    out: list[int] = [0 if step == ANSWER_FOURTH_STEP else alteration for alteration, step in zip(per_note, steps)]
    return out if any(out) else None


def answer_alterations(*, subject_degrees: list[int], subject_pitch_levels: list[int],
                       subject_alteration: list[int] | None, answer_type: str,
                       head_len: int, key: str) -> list[int] | None:
    """The answer's own alteration: an octave answer keeps the subject's; a real or tonal one is its exact
    transposition by the answer's steps."""
    if answer_type == "octave":
        return list(subject_alteration) if subject_alteration is not None else None
    steps: list[int] = answer_steps(subject_degrees=subject_degrees, subject_pitch_levels=subject_pitch_levels,
                                    answer_type=answer_type, head_len=head_len)
    return exact_alterations(degrees=subject_degrees, pitch_levels=subject_pitch_levels,
                             alterations=subject_alteration, steps=steps, key=key)


def _pair_steps(pair: GeneratedSubjectPair) -> list[int] | None:
    """The answer's per-note steps, or None for an octave answer (no transposition)."""
    if pair.answer_type == "octave":
        return None
    return answer_steps(subject_degrees=list(pair.subject_degrees), subject_pitch_levels=list(pair.subject_pitch_levels),
                        answer_type=pair.answer_type, head_len=pair.zones.kopfmotiv_end)


def second_entry(pair: GeneratedSubjectPair) -> tuple[Line, Line]:
    """The SECOND entry as it sounds: the answer, and the countersubject transported to sound against it, each as
    (degrees, durations, pitch_levels, alteration): the answer exact, the countersubject exact at the fifth and in the
    home key at the fourth (`countersubject_alterations`). The single source the exposition's
    counter_subject_with_answer and the answer-clean gate (counterpoint.certify.answer_profile) both read."""
    answer: Line = (list(pair.answer_degrees), list(pair.answer_durations),
                    answer_pitch_levels(pair.subject_degrees, pair.answer_degrees, pair.subject_pitch_levels),
                    list(pair.answer_alteration) if pair.answer_alteration is not None else None)
    steps: list[int] | None = _pair_steps(pair)
    if steps is None:
        return answer, (list(pair.cs1_degrees), list(pair.cs1_durations), list(pair.cs1_pitch_levels),
                        list(pair.cs1_alteration) if pair.cs1_alteration is not None else None)
    cs_steps: list[int] = countersubject_steps(durations=list(pair.cs1_durations),
                                               shift_map=answer_shift_map(list(pair.subject_durations), steps),
                                               metre=tuple(pair.metre))
    t_deg, t_dur, t_pl = transport_line(list(pair.cs1_degrees), list(pair.cs1_durations),
                                        list(pair.cs1_pitch_levels), cs_steps)
    alteration = countersubject_alterations(degrees=list(pair.cs1_degrees), pitch_levels=list(pair.cs1_pitch_levels),
                                            alterations=pair.cs1_alteration, steps=cs_steps, key=pair.home_key)
    return answer, (t_deg, t_dur, t_pl, alteration)


def answer_step_runs(pair: GeneratedSubjectPair) -> tuple[tuple[Fraction, int], ...]:
    """Where the answer's step changes: (onset from the answer's start, step) at 0 and at each change. A note
    answered at the FOURTH sounds in the home key, at the FIFTH in the dominant, and every note of the second entry
    (the answer's own, and the countersubject's, transported by the step at its onset) takes the key of its onset's
    run -- so the planner keys the exposition's answer entry run by run (#0436). Empty for an octave answer."""
    steps: list[int] | None = _pair_steps(pair)
    if steps is None:
        return ()
    runs: list[tuple[Fraction, int]] = []
    onset: Fraction = Fraction(0)
    for duration, step in zip(pair.subject_durations, steps):
        if not runs or runs[-1][1] != step:
            runs.append((onset, step))
        onset += duration
    return tuple(runs)
