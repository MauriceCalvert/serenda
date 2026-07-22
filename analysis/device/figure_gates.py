"""Falsifiability gates + thresholds for the figure miner (E007/E004).

Thresholds are fixed a priori (before seeing results). `self_keep` = the fraction of a figure's own
voice-specified cells the partition actually claims for it (the model and the classifier agreeing);
`partition_ok` is the direct check that no note is double-claimed (v1's bug) -- its reject fixture
is a hand-built classify output with an overlapping note. Pure.
"""
from __future__ import annotations

import collections

MIN_SELF_KEEP: float = 0.60      # a figure's partition must claim >= 60% of its own labelled notes
MIN_CELLS: int = 8               # below this a recipe is withheld (false precision otherwise)


def self_keep(kept: int, total: int) -> float:
    """Cell-level recall: the fraction of a figure's own voice-specified CELLS in which the partition
    finds that figure (the model and the classifier agreeing at cell granularity). NB not a note
    fraction -- the model's bar-labels are coarse (a whole bar 'F.trill'), so a per-note density
    would be spuriously low; cell-recall is the fair agreement metric."""
    return kept / total if total else 0.0


def partition_ok(classify_out: dict, n_notes: int) -> bool:
    """Every note is in exactly one bucket (incl. 'unclaimed') -- no double-claim, no drop."""
    return sum(len(r) for runs in classify_out.values() for r in runs) == n_notes


def confusion(counter: "collections.Counter") -> dict:
    """A labelled figure's predicted-figure distribution as integer percents (all keys)."""
    total = sum(counter.values())
    return {k: round(100 * v / total) for k, v in counter.most_common()} if total else {}
