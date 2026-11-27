"""Price the strong beats of certified combinations in their realised registers."""
from common.domain import GeneratedSubjectPair, Note
from counterpoint.certify import clean_orders, derived_notes, triple_alterations, triple_lines
from counterpoint.subject_accent_preference import AccentCost, accent_cost
from subject_generator.subject_dcp_statement_gate import realise_statement_notes
from theory.stack_seat import seat_triple


def pair_accent_cost(pair: GeneratedSubjectPair) -> AccentCost:
    costs = [accent_cost([(n.onset, n.onset + n.duration, n.pitch) for n in notes], metre=pair.metre)
             for notes in _arrangements(pair)]
    return sum(c[0] for c in costs), sum(c[1] for c in costs)


def _arrangements(pair: GeneratedSubjectPair) -> list[list[Note]]:
    if pair.cs2_degrees is not None:
        return [seat_triple(lines=triple_lines(pair), order=order, key=pair.home_key, metre=pair.metre,
                            alterations=triple_alterations(pair))
                for order in clean_orders(pair, pair.home_key, pair.metre)]
    upright = realise_statement_notes(
        subject_degrees=pair.subject_degrees, subject_durations=pair.subject_durations,
        subject_pitch_levels=pair.subject_pitch_levels, subject_alteration=pair.subject_alteration,
        cs_degrees=pair.cs1_degrees, cs_durations=pair.cs1_durations, cs_pitch_levels=pair.cs1_pitch_levels,
        cs_alteration=pair.cs1_alteration, key=pair.home_key, metre=pair.metre)
    return [upright, *(derived_notes(pair=pair, shift=shift) for _, shift in pair.inversion_shifts)]
