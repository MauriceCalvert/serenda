# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The weave search's node budget, and the record its refusal reports (``weaver_search``).

A refused itinerary names how far a clean prefix reached and the hard-fault kinds that refused the candidates at that
point -- the measurement the four-voice fugue's row admission was diagnosed on (fugue4 step 5, 2026-10-03: most
refused grail rows died in the exposition, bars 2-4, on two kinds).

A VARIED statement's seats (``weaver_station.VARIED_TAG``; toccata_implement.md S4b's next step, S4c item 0) are
tallied apart, by the entry's onset: each hard-fault kind that refused one, and ``CLEAN`` for one that gated clean
(the one that sounded, or one the search later backtracked out of). ``variation_report`` states them per varied
entry beside the variant that sounded, so a plain statement says WHY no variant did.
"""
from collections import Counter
from dataclasses import dataclass, field
from fractions import Fraction

from common.domain import EntrySpec
from common.domain_realisation_entry import EntryRealisation
from weave.weave_note import Placed

CLEAN: str = "clean"


@dataclass  # L022-exempt: the search spends and records into it as it backtracks
class SearchBudget:
    """The nodes left to spend, the furthest end a clean prefix reached, the fault kinds refusing candidates by the
    refused block's onset, and the varied seats' tally by the entry's onset (module docstring)."""
    nodes: int
    furthest: Fraction = Fraction(0)
    kinds: dict[Fraction, Counter] = field(default_factory=dict)
    varied: dict[Fraction, Counter] = field(default_factory=dict)

    def spent(self) -> bool:
        """Spend one node; True once the budget is exhausted."""
        self.nodes -= 1
        return self.nodes < 0

    def refuses(self, prefix: list[Placed], block: list[Placed], added: frozenset[tuple], *,
                varied: bool = False) -> bool:
        """True iff *block* ADDS a fault (*added*, keyed kind first) to *prefix*, recording its kinds at the block's
        onset; else records how far the clean prefix now reaches. A *varied* statement's seat is tallied too."""
        onset: Fraction = min((p.onset for p in block), default=Fraction(0))
        if varied:
            self.varied.setdefault(onset, Counter()).update([fault[0] for fault in added] or [CLEAN])
        if added:
            self.kinds.setdefault(onset, Counter()).update(fault[0] for fault in added)
            return True
        self.furthest = max([self.furthest] + [p.onset + p.duration for p in prefix + block])
        return False

    def report(self, metre: tuple[int, int]) -> str:
        """The refusal's report: the 1-based bar the furthest clean prefix ended in and the kinds refused there."""
        bar: int = int(self.furthest / Fraction(metre[0], metre[1])) + 1
        return f"the furthest clean prefix ended in bar {bar}; refused there by " \
               f"{dict(self.kinds.get(self.furthest, Counter()).most_common(4))}"


def variation_report(budget: SearchBudget, entries: list[EntrySpec], rows: tuple[EntryRealisation, ...],
                     metre: tuple[int, int]) -> tuple[str, ...]:
    """One trace line per VARIED entry: the variant that sounded (or the plain complex) and its varied seats' tally."""
    bar: Fraction = Fraction(metre[0], metre[1])
    sounded: dict[int, int | None] = {r.bar: r.variant for r in rows}
    out: list[str] = []
    for entry in (e for e in entries if e.varied):
        k: int | None = sounded.get(entry.bar)
        what: str = "the plain complex" if k is None else f"variant {k + 1} of {len(entry.varied)}"
        tally: Counter = budget.varied.get((entry.bar - 1) * bar, Counter())
        out.append(f"L2w Variation bar {entry.bar}: sounded {what}; varied seats {dict(tally.most_common())}")
    return tuple(out)
