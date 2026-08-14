"""Falsifiability gates + thresholds for the figure miner (E007/E004).

The honest gate is the note-level `confusion` table -- a labelled figure's predicted-figure
distribution; `partition_ok` is the direct check that no note is double-claimed (v1's bug) -- its
reject fixture is a hand-built classify output with an overlapping note. Pure.

The former `self_keep` recall gate (and its `MIN_SELF_KEEP` floor) was REMOVED (#0293): the
discovery a mine is scored against is `figure_shapes.classify`'s OWN output re-run through
`classify`, so agreement is analytic -- recall is 1.0 by construction, `passes` always True. An
E007 gate that cannot fail is not a gate; reporting it stated evidence that was not gathered.
"""
from __future__ import annotations

import collections

MIN_CELLS: int = 8               # below this a recipe is withheld (false precision otherwise)


def partition_ok(classify_out: dict, n_notes: int) -> bool:
    """Every note is in exactly one bucket (incl. 'unclaimed') -- no double-claim, no drop."""
    return sum(len(r) for runs in classify_out.values() for r in runs) == n_notes


def confusion(counter: "collections.Counter") -> dict:
    """A labelled figure's predicted-figure distribution as integer percents (all keys)."""
    total = sum(counter.values())
    return {k: round(100 * v / total) for k, v in counter.most_common()} if total else {}
