# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The weave executor's record of its VARIED statements (``weaver_search``; toccata_implement.md S4b's next step, S4c
item 0).

A varied statement's seats (``weaver_station.VARIED_TAG``) are tallied by the entry's onset: each hard-fault kind that
refused one, and ``CLEAN`` for one that gated clean (the one the executor committed, or one it passed over for the
block after it). ``variation_report`` states them per varied entry beside the variant that sounded, so a plain
statement says WHY no variant did. (The search's node budget that lived here went with the search, plan_execute.md
S7.3: the executor commits, it never spends.)
"""
from collections import Counter
from dataclasses import dataclass, field
from fractions import Fraction

from common.domain import EntrySpec
from common.domain_realisation_entry import EntryRealisation
from weave.weave_note import Placed

CLEAN: str = "clean"


@dataclass  # L022-exempt: the executor records into it as it draws
class VariedTally:
    """The varied seats' tally by the entry's onset (module docstring)."""
    varied: dict[Fraction, Counter] = field(default_factory=dict)

    def seat(self, block: list[Placed], added: frozenset[tuple]) -> None:
        """Tally one VARIED seat: the kinds of the faults it adds (*added*, keyed kind first), or ``CLEAN``."""
        onset: Fraction = min((p.onset for p in block), default=Fraction(0))
        self.varied.setdefault(onset, Counter()).update([fault[0] for fault in added] or [CLEAN])


def variation_report(tally: VariedTally, entries: list[EntrySpec], rows: tuple[EntryRealisation, ...],
                     metre: tuple[int, int]) -> tuple[str, ...]:
    """One trace line per VARIED entry: the variant that sounded (or the plain complex) and its varied seats' tally."""
    bar: Fraction = Fraction(metre[0], metre[1])
    sounded: dict[int, int | None] = {r.bar: r.variant for r in rows}
    out: list[str] = []
    for entry in (e for e in entries if e.varied):
        k: int | None = sounded.get(entry.bar)
        what: str = "the plain complex" if k is None else f"variant {k + 1} of {len(entry.varied)}"
        count: Counter = tally.varied.get((entry.bar - 1) * bar, Counter())
        out.append(f"L2w Variation bar {entry.bar}: sounded {what}; varied seats {dict(count.most_common())}")
    return tuple(out)
