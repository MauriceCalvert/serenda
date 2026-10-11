"""The phrase table's HEADS (`data/mined/<slice>/binary_phrases.yaml` `heads`, H1; scarlatti_phrase_design.md S11).

Over the experts' NEW phrases with a head: how many there were, how many open on an earlier phrase's head exactly,
and how many of those on the piece's first phrase's; and over every phrase's head, the bounds a head keeps within --
its reach up and down (diatonic steps from its first note) and the share of its intervals that repeat a note
(`analysis.phrase_heads.head_table`). Absolutely defensive: external data, the key set exact, the counts consistent.
"""
from __future__ import annotations

from dataclasses import dataclass

from common.artefact_gates import count, exact_keys, number

_COUNTS: tuple[str, ...] = ("new", "reuse", "reuse_first", "reach_up", "reach_down")


@dataclass(frozen=True)
class HeadBounds:
    new: int
    reuse: int
    reuse_first: int
    reach_up: int
    reach_down: int
    unison: float


def parse_heads(*, raw: object, source: str) -> HeadBounds:
    """The `heads` block validated; refuses anything off-schema with a message naming the field."""
    fields: dict = exact_keys(raw=raw, keys=frozenset((*_COUNTS, "unison")), source=source)
    hd = {k: count(raw=fields[k], source=f"{source}.{k}") for k in _COUNTS}
    unison: float = number(raw=fields["unison"], source=f"{source}.unison")
    assert 1 <= hd["new"] and hd["reuse_first"] <= hd["reuse"] <= hd["new"] and hd["reach_up"] >= 1, (
        f"{source}: needs 1 <= new, reuse_first <= reuse <= new and reach_up >= 1, got {hd}; re-mine the table")
    assert 0.0 <= unison < 1.0, f"{source}.unison: a share in [0, 1), got {unison}; re-mine the table"
    return HeadBounds(unison=unison, **hd)
