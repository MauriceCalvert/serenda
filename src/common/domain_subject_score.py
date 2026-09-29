"""The subject scorer's report (see common.domain facade): split from `domain_subject` (M008) by responsibility --
that module holds the subject MATERIAL (the gesture cell, the zones, the pair, the product-A subject), this one a
score over it (docs/Tier4_Specs/subject_scorer.md)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SubjectScore:
    inversion_consonance:       float  # [0, 1]; fraction of strong beats consonant at all distances
    tonal_answer_compat:        float  # [0, 1]; 1 = stretto also passes against tonal answer
    cell_independence:          float  # [0, 1]; 0 = cells identical, 1 = fully independent
    melodic_quality:            float  # [0, 1]; heuristic: no augmented leaps, step recovery etc.
    cell_sequenceability:       float  # [0, 1]; nothing weights it -- the affect's
    #                                  sequenceability_weight was retired (#0440)
    overall:                    float  # weighted sum using per-genre priority table
    genre_type:                 str    # "fugue" | "invention"
    cs_rhythmic_complementarity: float = 0.0  # fraction of CS onsets between subject onsets
    cs_melodic_quality:          float = 0.0  # solo melodic quality of CS voice
    pair_sequenceability:        float = 0.0  # clean transposition levels for full pair
    fragment_yield:              float = 0.0  # validated two-voice fragment count
    cs_stretto_compatibility:    float = 0.0  # CS vs incoming subject at stretto offsets
