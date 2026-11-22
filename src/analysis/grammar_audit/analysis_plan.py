"""Propose a fitted movement and separately attest its clock and attack partition."""
from collections import Counter, defaultdict
from fractions import Fraction
from typing import NamedTuple

from analysis.grammar_audit.analysis_arpeggio_resolutions import arpeggio_resolutions
from analysis.grammar_audit.analysis_articulations import articulations
from analysis.grammar_audit.analysis_chord_rolls import chord_rolls
from analysis.grammar_audit.analysis_chord_strands import chord_strands
from analysis.grammar_audit.analysis_connectors import bridges
from analysis.grammar_audit.analysis_grips import grips
from analysis.grammar_audit.analysis_harmonic_anchors import harmonic_connectors
from analysis.grammar_audit.analysis_inner_connections import internal_connections
from analysis.grammar_audit.analysis_melodic_paths import melodic_paths
from analysis.grammar_audit.analysis_metre import MetreMap, bind_metre
from analysis.grammar_audit.analysis_open_fifths import open_fifths
from analysis.grammar_audit.analysis_ornament_shapes import ornaments
from analysis.grammar_audit.analysis_periodic_figures import periodic_figures
from analysis.grammar_audit.analysis_register_echoes import octave_echoes
from analysis.grammar_audit.analysis_shared_anchors import shared_anchors
from analysis.grammar_audit.analysis_transformed_reuse import transformed_reuse
from analysis.grammar_audit.analysis_variable_runs import variable_runs
from analysis.grammar_audit.analysis_verticals import verticals
from analysis.grammar_audit.analysis_voice_doubling import voice_doublings
from analysis.grammar_audit.audit_derivation import Derivation, derive_from
from analysis.grammar_audit.audit_manifest import Plan
from analysis.grammar_audit.audit_recurrent_figures import recurrent_figures
from analysis.grammar_audit.audit_types import Attack, Score, Verdict


class AutomaticPlan(NamedTuple):
    metre: MetreMap | None
    derivation: Derivation

    def attest(self, score: Score) -> bool:
        if self.metre is None or self.metre.at(Fraction(0)) is None or self.metre != bind_metre(score):
            return False
        if self.derivation.first_residual is not None:
            return False
        observed = Counter(note.attack for note in score.notes)
        operations = tuple(operation for part in self.derivation.parts for operation in part.proof)
        predicted = Counter(attack for operation in operations for attack in operation.attacks)
        support = {attack for operation in operations for attack in operation.dependencies}
        return observed == predicted and bool(observed) and support <= predicted.keys()


def streams(score: Score) -> tuple[tuple[Attack, ...], ...]:
    by_part: dict[int, list[Attack]] = defaultdict(list)
    for note in score.notes:
        by_part[note.attack.part].append(note.attack)
    return tuple(tuple(line) for line in by_part.values())


def propose(score: Score, plan: Plan | None, witnesses: tuple[Verdict, ...]) -> AutomaticPlan:
    lines = streams(score)
    figures = tuple(proof for line in lines
                    for proof in variable_runs(line) + melodic_paths(line) + ornaments(line) + open_fifths(line)
                    + arpeggio_resolutions(line))
    metre = bind_metre(score)
    periodic = periodic_figures(lines, metre) if metre is not None else ()
    motifs = recurrent_figures(score) + transformed_reuse(lines) + periodic
    candidates = motifs + figures + grips(score) + verticals(score) + chord_rolls(score)
    chosen = derive_from(score, plan, witnesses, candidates)
    while chosen.first_residual is not None:
        joined = (bridges(score, chosen.parts) + internal_connections(lines, chosen.parts)
                  + octave_echoes(score, chosen.parts) + harmonic_connectors(lines, chosen.parts, score.harmony)
                  + shared_anchors(figures + motifs, chosen.parts) + voice_doublings(score, chosen.parts)
                  + chord_strands(score, chosen.parts) + articulations(score, chosen.parts, metre))
        if not joined:
            break
        candidates += joined
        improved = derive_from(score, plan, witnesses, candidates)
        if improved.covered <= chosen.covered:
            break
        chosen = improved
    return AutomaticPlan(metre, chosen)
