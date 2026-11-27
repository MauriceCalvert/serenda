# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units

"""A LINE frame's complex pairs: one composed subject, frozen, against constructed countersubjects
(sg_engaging_subjects_solution.md 4.7 item 5).

Each constructed countersubject becomes a `GeneratedSubjectPair` through the same export a solved pair takes
(`pair_export.to_generated_pair`: the subject asserted unaltered, its truthful zones and gesture carried, the
invertibility profile, the answer and the answer-clean verdict stamped), marked `cs1_transform: cs_constructed`.
Both voices are handed over as they sound in the gate's seat, so the export reads real MIDI. Duplicates (the same
countersubject drawn twice) are kept once. The sweep's gates judge every pair that comes out.
"""
import random
from fractions import Fraction

from common.domain import GeneratedSubjectPair, Subject
from counterpoint.cs_build_compose import compose_countersubject
from counterpoint.law_close import closing_chords
from counterpoint.cs_build_line import subject_tones
from counterpoint.cs_build_table import CsFigureTable
from counterpoint.extract import SolvedPair, VoiceLine
from counterpoint.frame import SolveFrame
from counterpoint.pair_export import to_generated_pair

CS_CONSTRUCTED: str = "cs_constructed"
# Drafts per countersubject before the composer gives up on one draw -- the subject composer's own budget.
_ATTEMPTS: int = 16


def _voice(*, degrees: tuple[int, ...], pitch_levels: tuple[int, ...], durations: tuple[Fraction, ...],
           midis: list[int] | tuple[int, ...], alteration: tuple[int, ...] | None) -> VoiceLine:
    onsets: list[Fraction] = [sum(durations[:i], Fraction(0)) for i in range(len(durations))]
    return VoiceLine(onsets=onsets, durations=list(durations), midis=list(midis), degrees=list(degrees),
                     pitch_levels=list(pitch_levels),
                     alterations=list(alteration) if alteration is not None else [0] * len(degrees))


def constructed_pairs(*, subject: Subject, frame: SolveFrame, draws: int, arrival_degrees: frozenset[int],
                      table: CsFigureTable, rng: random.Random, restrike_max: int | None) -> list[GeneratedSubjectPair]:
    """Up to *draws* distinct constructed countersubjects against *subject*, each exported as a pair over
    *frame* (its key, metre and slots). A draw that constructs nothing contributes no pair. Each countersubject
    re-strikes at most *restrike_max* notes (R1: the library sweep's cap; None from an imported subject's fill)."""
    assert frame.n_voices == 2, "a constructed countersubject pairs with a whole frozen subject on a 2-voice frame"
    subject_line: VoiceLine = _voice(degrees=subject.degrees, pitch_levels=subject.pitch_levels,
                                     durations=subject.durations, midis=[t.midi for t in subject_tones(subject)],
                                     alteration=subject.alteration)
    final = frame.slots[-1]
    close: frozenset[frozenset[int]] = closing_chords(key=final.local_key, home=final.chord_pcs,
                                                      subject_pc=subject_line.midis[-1] % 12)  # lawcheck: L028 pitch-class fold
    pairs: dict[tuple, GeneratedSubjectPair] = {}
    for _ in range(draws):
        line = compose_countersubject(subject=subject, arrival_degrees=arrival_degrees, table=table, rng=rng,
                                      attempts=_ATTEMPTS, restrike_max=restrike_max, close_chords=close,
                                      echo_cells=frame.develop_countersubject)
        if line is None or (line.degrees, line.pitch_levels, line.durations) in pairs:
            continue
        cs_line: VoiceLine = _voice(degrees=line.degrees, pitch_levels=line.pitch_levels, durations=line.durations,
                                    midis=line.midis, alteration=line.alteration)
        pairs[(line.degrees, line.pitch_levels, line.durations)] = to_generated_pair(
            solved=SolvedPair(frame=frame, voices=[subject_line, cs_line]), subject=subject,
            cs1_transform=CS_CONSTRUCTED)
    return list(pairs.values())
