"""The CellVocab port + trait derivation from a mined gesture (doc SS3, SS7.3).

``derive_traits`` maps a mined gesture (its interval shape + minor habitat) to the
CONJUNCTION clauses it satisfies. These derivations are PROVISIONAL (the
mining-honesty gap, doc SS7.3) and deliberately conservative:

  * spinnable / swap_complementary -- a running figure of >= 3 notes can be spun
    and traded hand-to-hand (the prelude's carrier-swap idiom).
  * minor_third -- minor-congruence: the gesture is mode-agnostic (no mined
    habitat) or sat mostly in minor sources; a major-only head lacks it, so it is
    excluded from a Minor leaf's pool.

The port itself carries only ``cells()``; the adapter over the mined vocab lives
in cell_vocab_mined (the one module that reaches the figuration layer).
"""
import typing

from baroque_grammar.mined_cell import MinedCell
from baroque_grammar.prelude_ids import (
    TRAIT_MINOR_THIRD, TRAIT_SPINNABLE, TRAIT_SWAP_COMPLEMENTARY,
)

_MIN_SPIN_INTERVALS = 2       # >= 3 notes to spin and to carrier-swap
_MINOR_AFFINITY_FLOOR = 0.5


class CellVocab(typing.Protocol):
    def cells(self) -> list[MinedCell]: ...


def derive_traits(*, intervals: tuple[int, ...], minor_affinity: "float | None") -> frozenset[str]:
    """The trait clauses a mined gesture satisfies (provisional; doc SS7.3)."""
    traits: set[str] = set()
    if len(intervals) >= _MIN_SPIN_INTERVALS:
        traits.add(TRAIT_SPINNABLE)
        traits.add(TRAIT_SWAP_COMPLEMENTARY)
    if minor_affinity is None or minor_affinity >= _MINOR_AFFINITY_FLOOR:
        traits.add(TRAIT_MINOR_THIRD)
    return frozenset(traits)
