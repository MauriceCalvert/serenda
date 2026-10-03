# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The weave search's node budget, and the record its refusal reports (``weaver_search``).

A refused itinerary names how far a clean prefix reached and the hard-fault kinds that refused the candidates at that
point -- the measurement the four-voice fugue's row admission was diagnosed on (fugue4 step 5, 2026-10-03: most
refused grail rows died in the exposition, bars 2-4, on two kinds).
"""
from collections import Counter
from dataclasses import dataclass, field
from fractions import Fraction

from weave.weave_note import Placed


@dataclass  # L022-exempt: the search spends and records into it as it backtracks
class SearchBudget:
    """The nodes left to spend, the furthest end a clean prefix reached, and the fault kinds refusing candidates by
    the refused block's onset."""
    nodes: int
    furthest: Fraction = Fraction(0)
    kinds: dict[Fraction, Counter] = field(default_factory=dict)

    def spent(self) -> bool:
        """Spend one node; True once the budget is exhausted."""
        self.nodes -= 1
        return self.nodes < 0

    def refuses(self, prefix: list[Placed], block: list[Placed], added: frozenset[tuple]) -> bool:
        """True iff *block* ADDS a fault (*added*, keyed kind first) to *prefix*, recording its kinds at the block's
        onset; else records how far the clean prefix now reaches."""
        if added:
            self.kinds.setdefault(min(p.onset for p in block), Counter()).update(fault[0] for fault in added)
            return True
        self.furthest = max([self.furthest] + [p.onset + p.duration for p in prefix + block])
        return False

    def report(self, metre: tuple[int, int]) -> str:
        """The refusal's report: the 1-based bar the furthest clean prefix ended in and the kinds refused there."""
        bar: int = int(self.furthest / Fraction(metre[0], metre[1])) + 1
        return f"the furthest clean prefix ended in bar {bar}; refused there by " \
               f"{dict(self.kinds.get(self.furthest, Counter()).most_common(4))}"
