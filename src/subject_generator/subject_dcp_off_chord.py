"""The off-chord beats of a library pair's countersubjects, read from its stored lines (operator ruling 2026-12-15).

An off-chord beat is a beat on which a countersubject SOUNDS, struck or held, a degree outside the diatonic triad of the
skeleton slot it falls in, a suspension excused -- the diatonic reading of `counterpoint.law_off_chord`, which the
solve prices on the realised grid. Read here on a pair or a committed row, it is what the LIBRARY'S CHOICES rank
first: which countersubject a subject keeps (`subject_dcp_result_rank`), which combinations a receipt keeps
(`subject_dcp_combinations`) and which one the catalogue auditions and the composer plays
(`subject_dcp_audition_choice`). The operator's word, 2026-12-15, after the only fully invertible countersubject of
publish 025's subject sounded off the chord on beats its rivals kept clean: "harmony first".
"""
from collections.abc import Sequence
from fractions import Fraction

from common.domain import GeneratedSubjectPair
from subject_generator.subject_dcp_bridge import arrival_degrees_for
from theory.metre import slots_per_bar
from theory.metre_beats import beat_onsets_in_range


def line_off_chord(*, degrees: Sequence[int], durations: Sequence[Fraction], skeleton: Sequence[str],
                   metre: tuple[int, int], harmonic_rhythm: str) -> int:
    """The beats on which the line SOUNDS a degree outside its skeleton slot's triad, struck there or held into it.
    A suspension is excused: a note held, not struck, into the first beat of a new slot, that was a tone of the slot
    it came from."""
    slot: Fraction = Fraction(*metre) / slots_per_bar(harmonic_rhythm=harmonic_rhythm, metre=metre)
    chords: list[frozenset[int]] = [arrival_degrees_for(numeral) for numeral in skeleton]
    assert chords, "a pair carries a non-empty harmonic skeleton"
    starts: list[Fraction] = [sum((Fraction(d) for d in durations[:i]), Fraction(0)) for i in range(len(durations))]
    end: Fraction = sum((Fraction(d) for d in durations), Fraction(0))
    assert len(degrees) == len(durations) and end <= slot * len(chords), (
        f"a line of {len(degrees)} degrees and {len(durations)} durations lasting {end} does not fit the "
        f"{len(chords)}-slot skeleton {list(skeleton)}")
    count: int = 0
    for tick in beat_onsets_in_range(start=Fraction(0), end=end, metre=metre):
        beat: Fraction = Fraction(str(tick))
        ix: int = max(i for i, start in enumerate(starts) if start <= beat)
        index: int = int(beat // slot)
        if degrees[ix] in chords[index]:
            continue
        held_across: bool = starts[ix] < beat and beat % slot == 0 and index > 0
        count += int(not (held_across and degrees[ix] in chords[index - 1]))
    return count


def pair_off_chord(*, pair: GeneratedSubjectPair, skeleton: Sequence[str], metre: tuple[int, int],
                   harmonic_rhythm: str) -> int:
    """CS1's off-chord beats plus CS2's when the pair carries a third line."""
    lines: list[tuple[Sequence[int], Sequence[Fraction]]] = [(pair.cs1_degrees, pair.cs1_durations)]
    if pair.cs2_degrees is not None:
        lines.append((pair.cs2_degrees, pair.cs2_durations))
    return sum(line_off_chord(degrees=d, durations=r, skeleton=skeleton, metre=metre, harmonic_rhythm=harmonic_rhythm)
               for d, r in lines)


def row_off_chord(row: dict, *, frame: dict) -> int:
    """A row's off-chord beats (CS1, and CS2 when present) over its own recorded skeleton; a row that carries no
    countersubject line sounds none (the same reading as `subject_dcp_audition_quality.biting_overlap`)."""
    voices: list[str] = [v for v in ("cs", "cs2") if row.get(f"{v}_degrees")]
    if not voices:
        return 0
    metre: tuple[int, int] = (int(frame["metre"][0]), int(frame["metre"][1]))
    skeleton: list[str] = [str(numeral) for numeral in row["harmonic_skeleton"]]
    return sum(line_off_chord(degrees=[int(d) for d in row[f"{v}_degrees"]],
                              durations=[Fraction(d) for d in row[f"{v}_durations"]],
                              skeleton=skeleton, metre=metre, harmonic_rhythm=frame["harmonic_rhythm"])
               for v in voices)


