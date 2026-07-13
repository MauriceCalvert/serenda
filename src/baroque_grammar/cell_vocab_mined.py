"""The mined-vocab adapter: mined head gestures -> MinedCells (doc SS10, build step 8).

The ONE engine module that reaches the figuration layer, isolating the coupling
(A006/A009). It reuses the proven ``GestureVocab`` pool reader (A007 -- the same
``gestures/vocab/*.yaml`` loader ``choose_head`` draws from) and derives each
gesture's trait profile via ``cell_vocab.derive_traits``. The pool order is the
loader's name-sorted order, so downstream draws are deterministic (A005).
"""
from baroque_grammar.cell_vocab import derive_traits
from baroque_grammar.mined_cell import MinedCell
from common.constants_form import MELODY_HEAD_COMPOSERS
from figuration.melody_core.melody_head import DEFAULT_GESTURE_VOCAB, GestureVocab


def mined_cells(
    *, vocab: GestureVocab = DEFAULT_GESTURE_VOCAB,
    composers: tuple[str, ...] = MELODY_HEAD_COMPOSERS,
) -> list[MinedCell]:
    """The mined head pool as MinedCells with derived traits (name-sorted order)."""
    return [
        MinedCell(
            id=seed.name, intervals=seed.intervals, durations=seed.durations,
            traits=derive_traits(
                intervals=seed.intervals, minor_affinity=seed.minor_affinity))
        for seed in vocab.head_seeds(composers)
    ]
