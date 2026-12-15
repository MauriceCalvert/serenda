"""Which combinations of a subject a receipt keeps, and in what order.

A subject that passes a sweep usually has several countersubjects that each pass. The receipt keeps the best few,
best first: HARMONY first (operator 2026-12-15, the fewest countersubject notes struck on a beat outside the
skeleton's chord, `subject_dcp_off_chord`), then (operator ruling 2026-11-28) the most clean devices, then the fewest
bare strong-beat fifths, then the
most preferred strong-beat intervals, then the draw order. The audition ranks that short list again with its own
rules, so a change to those rules re-ranks it without a new sweep."""
from hashlib import sha256

from common.domain import GeneratedSubjectPair
from counterpoint.subject_accent_preference import AccentCost
from subject_generator.subject_dcp_accent import pair_accent_cost
from subject_generator.subject_dcp_result_rank import off_chord_of
from subject_generator.subject_dcp_search import DcpSubjectResult

COMBINATIONS_KEPT: int = 3


def combination_stem(stem: str, pair: GeneratedSubjectPair) -> str:
    counters = (pair.cs1_degrees, pair.cs1_pitch_levels, pair.cs1_durations, pair.cs1_alteration,
                pair.cs2_degrees, pair.cs2_pitch_levels, pair.cs2_durations, pair.cs2_alteration)
    digest = sha256(repr(counters).encode("ascii")).hexdigest()
    return f"{stem}_{digest}"


def best_combinations(stem: str, picked: list[DcpSubjectResult],
                      ) -> tuple[list[tuple[str, AccentCost, DcpSubjectResult]], int]:
    """The kept (combination stem, accent cost, result), best first, and how many distinct combinations passed."""
    ranked = sorted(((pair_accent_cost(r.pair), r.ordinal, r) for r in picked),
                    key=lambda item: (off_chord_of(item[2]), -item[2].devices, *item[:2]))
    distinct: dict[str, tuple[AccentCost, DcpSubjectResult]] = {}
    for cost, _, result in ranked:
        distinct.setdefault(combination_stem(stem, result.pair), (cost, result))
    kept = [(name, cost, result) for name, (cost, result) in distinct.items()][:COMBINATIONS_KEPT]
    return kept, len(distinct)
