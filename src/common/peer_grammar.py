"""The per-piece PEER RHYTHM grammar, resolved in the planner and carried to the executor.

The spun_dialogue peer's rhythm is drawn from a corpus measurement, not authored (ruling
2026-08-14, peer_rhythm_grammar.md). The planner draws, PER BAR, which bar-relative 16th slots
the peer attacks -- an independent stochastic draw weighted by the metre's mined per-slot rates
and tilted by the piece's drawn density -- so every bar's rhythm differs (the corpus's bar-to-bar
variance, section 2.2) and the peer runs at the corpus's ABSOLUTE rate (sparser than a dense running
figure, so it CONTRASTS rather than doubles it). The draw is the planner's (A005); the executor
reads the result off the `FigurationSpec` as plain domain data, never importing the planner (A009).

`patterns[b]` is bar b's (1-based) drawn slot list; `rates[i]` is the corpus attack rate of slot
i, kept for the executor's cap-priority (which slots to keep when a sparse figure bounds the peer).
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PeerBarGrammar:
    """One piece's peer rhythm: a stochastic per-bar slot draw + the metre's slot rates."""

    patterns: tuple[tuple[int, ...], ...]   # bar (1-based) -> drawn 16th slots; index b-1
    rates: tuple[float, ...]                 # per-slot corpus attack rate (cap priority)
