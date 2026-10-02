"""The METRIC CLASS a library pair sounds in its own lines (M3c.1, output/nvoice_parts/m3/m3c/design_m3c.md S2).

His 2026-09-28 YES (`docs/Tier4_Specs/metric_parallels.md` question 5): the subject seats price the class too. Bach's
invention statements carry none (M3.0, `data/mined/nvoice/metric_regions/regions.yaml`), and a row's own member
recurs at EVERY statement of the row. So among the countersubjects a sweep drew for one subject, the library keeps the
one sounding the fewest members (`subject_dcp_result_rank`): priced, never vetoed (decisions 1 and 5).

The count is the class (`piece_metric_members`, its one home) over the realisations the piece SOUNDS, all on the
pair's one rhythm from onset 0:
- the canonical statement (subject above, CS below) in every journey-mode key the pair gate reads, WITH the stored
  alterations (the exposition) and WITHOUT them (a development entry sounds bare degrees, `entry_renderer.py:99`);
- the octave derivative (the CS lifted above the subject, `certify.derived_notes`), the other seat a formation gives;
- the second entry as the exposition sounds it (`certify.second_entry_notes`).
A member is counted ONCE per arrival point (its grid and second grid point) however many realisations sound it, so an
octave -- which sounds in every seat -- weighs no more than a fifth, which sounds in one (decision 14: the class, not
a ratio inside it).
"""
from fractions import Fraction

from checker.piece_checker_beat_octaves import piece_metric_members
from common.domain import GeneratedSubjectPair, Note, ResolvedBrief
from counterpoint.certify import DCP_DISTANCES, derived_notes, exchange_shift, second_entry_notes
from subject_generator.subject_dcp_statement_gate import pair_gate_keys, realise_statement_notes


def _arrivals(notes: list[Note], metre: tuple[int, int]) -> set[tuple[str, Fraction]]:
    by_voice: dict[int, list[Note]] = {}
    for n in sorted(notes, key=lambda n: n.onset):
        by_voice.setdefault(n.voice, []).append(n)
    return {(m.grid, m.t2) for m in piece_metric_members(by_voice, metre=metre)}


def pair_class_count(*, pair: GeneratedSubjectPair, brief: ResolvedBrief) -> int:
    """How many metric-class arrivals *pair*'s subject and first countersubject sound (module docstring)."""
    found: set[tuple[str, Fraction]] = set()
    for key in pair_gate_keys(brief=brief):
        for s_alt, c_alt in ((pair.subject_alteration, pair.cs1_alteration), (None, None)):
            found |= _arrivals(realise_statement_notes(
                subject_degrees=pair.subject_degrees, subject_durations=pair.subject_durations,
                subject_pitch_levels=pair.subject_pitch_levels, cs_degrees=pair.cs1_degrees,
                cs_durations=pair.cs1_durations, cs_pitch_levels=pair.cs1_pitch_levels, key=key, metre=pair.metre,
                subject_alteration=s_alt, cs_alteration=c_alt), pair.metre)
    octave: int = exchange_shift(subject_degrees=list(pair.subject_degrees),
                                 subject_pitch_levels=list(pair.subject_pitch_levels),
                                 cs_degrees=list(pair.cs1_degrees), cs_pitch_levels=list(pair.cs1_pitch_levels),
                                 distance=DCP_DISTANCES[0])
    found |= _arrivals(derived_notes(pair=pair, shift=octave), pair.metre)
    return len(found | _arrivals(second_entry_notes(pair), pair.metre))
