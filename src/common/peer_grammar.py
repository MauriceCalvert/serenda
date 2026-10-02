"""The per-piece PEER grammar (the rhythm draw and the seam-approach bars), resolved in the
planner and carried to the executor.

The spun_dialogue peer's rhythm is drawn from a corpus measurement, not authored (ruling
2026-08-14, peer_rhythm_grammar.md). The planner draws, PER BAR, which bar-relative 16th slots
the peer attacks -- an independent stochastic draw weighted by the metre's mined per-slot rates
and tilted by the piece's drawn density -- the corpus's bar-to-bar variance (section 2.2) -- so the
peer runs at the corpus's ABSOLUTE rate (sparser than a dense running figure, so it CONTRASTS rather
than doubles it). Since his Q2 ruling (2026-10-02) a dialogue span's later bars restate its first
bar's draw at the piece's drawn restatement rate (section 7): a rhythmic unit per span. The draw is the planner's (A005); the executor
reads the result off the `FigurationSpec` as plain domain data, never importing the planner (A009).

`patterns[b]` is bar b's (1-based) drawn slot list; `rates[i]` is the corpus attack rate of slot
i, kept for the executor's cap-priority (which slots to keep when a sparse figure bounds the peer).
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class PeerBarGrammar:
    """One piece's peer grammar: a stochastic per-bar slot draw, the metre's slot rates, and the
    handover bars where the peer leads its close into its own next figure entry (#0333 Part 2)."""

    patterns: tuple[tuple[int, ...], ...]   # bar (1-based) -> drawn 16th slots; index b-1
    rates: tuple[float, ...]                 # per-slot corpus attack rate (cap priority)
    # 1-based bars whose NEXT bar is a same-voice figure ENTRY after a carrier swap: the peer
    # (which becomes that figure) leans its final onset toward the planned entry register there
    # (#0333 Part 2, register.span_frame.handover_bars). Empty (the default) leaves every peer
    # byte-identical -- the seam gesture never fires.
    handover_bars: frozenset[int] = field(default_factory=frozenset)
