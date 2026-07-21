"""The material ledger -- the planner's whole-piece memory (operator ruling 2026-07-21).

A derivation-composed piece is a list of LedgerEntry: each bar's material is either a
ROOT idea (a subject-generator zone, stated) or DERIVED from an earlier entry by a named
transform verb -- so every bar knows where its idea came from, later bars can borrow and
re-transform earlier inventions (recall), and the trace shows the whole derivation tree
(D003). Mined ground (five little preludes, 2026-07-21): >=71% of bars derive from
earlier material, no new root idea appears after ~60% of the span, and the end returns
to opening material -- the SCHEDULER enforces those principles; this module is the pure
data spine it writes and the adapter that turns it into renderable 1-bar FigurationSpecs
over the shared spun engine.
"""
from dataclasses import dataclass

from common.domain import FigurationSpec, GestureCell
from tracer import Tracer


@dataclass(frozen=True)
class LedgerEntry:
    """One bar of the derivation ledger. ``source`` is the index of the earlier entry
    this bar's idea derives from (None only for a ROOT statement); ``verb`` names the
    transform that produced ``cell`` from the source (or 'state' for a root)."""
    bar:      int             # 1-based absolute bar
    verb:     str             # 'state' | a cell_transforms verb | 'echo' | 'seq' | 'recall' | 'trade'
    source:   int | None      # ledger index of the borrowed entry; None for a root idea
    cell:     GestureCell     # the bar's realised material (already transformed)
    family:   str             # spun figure family (gesture/dialogue/parallel/suspension)
    lead_role: str            # 'soprano' | 'bass' -- which hand carries the figure
    degree:   int             # the bar's harmony root degree (1..7) in the home key
    anchor:   int | None = None   # render-identity pin: key parity/rhythm off this SOURCE
                                  # bar so echo/seq/recall render audibly related


def ledger_to_specs(*, entries: list[LedgerEntry], home_key: str) -> list[FigurationSpec]:
    """One 1-bar FigurationSpec per entry, carrying its own derived cell -- the shape
    the shared spun render engine eats (machinery inventory 2026-07-21: per-bar specs
    are already legal; seating, tiling, support and spelling are all downstream)."""
    assert entries, "ledger_to_specs: an empty ledger renders nothing; fix the scheduler."
    return [
        FigurationSpec(
            start_bar=e.bar, bars=1, from_key=home_key, lead_voice=0,
            progression=(e.degree,), figure_family=e.family, lead_role=e.lead_role,
            spun_cell=e.cell, anchor_bar=e.anchor, elaborate=True,
        )
        for e in entries
    ]


def trace_ledger(*, entries: list[LedgerEntry], tracer: Tracer) -> None:
    """Emit the derivation tree so the trace debugs the piece without source (D003)."""
    for i, e in enumerate(entries):
        origin: str = "root idea" if e.source is None else f"<- bar {entries[e.source].bar}"
        tracer.trace_decision(
            f"L2d Derivation bar {e.bar}: {e.verb} {origin} "
            f"(deg {e.degree}, {e.family}/{e.lead_role}, cell {e.cell.intervals})"
        )


def derived_fraction(*, entries: list[LedgerEntry]) -> float:
    """Fraction of bars borrowing earlier material -- the economy stat the scheduler
    asserts against its mined floor (falsifiable: a scheduler drawing too many roots
    fails loudly rather than drifting into through-composed filler)."""
    assert entries, "derived_fraction: empty ledger."
    return sum(1 for e in entries if e.source is not None) / len(entries)
