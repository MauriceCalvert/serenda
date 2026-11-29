"""The phrase plan's HEADS, H1 (scarlatti_phrase_design.md S11): which phrase's subject each phrase's head comes from.

Scarlatti's NEW phrases bring new heads (86% restate no earlier phrase's head; derivation by inversion or contour is at
chance -- `tools/research/scarlatti_phrase_heads.py`), so each new phrase OWNS a head: the Kopfmotiv of a subject of its own,
which `periodic.build_spans` composes from the subject source (D020). The first phrase's head is the piece's subject's.
A RETURN sings its source's head. A new phrase REUSES an earlier head at the measured rate (the table's `heads`), the
first phrase's at its measured share of the reuses, otherwise one of the other earlier owners' (drawn alike). Drawn on
its own stream (A005): the phrase plan's draws are untouched. Pure.
"""
from __future__ import annotations

import random

from planner.binary_phrases import PhrasePlan
from planner.binary_phrases_load import PhraseTable

# The heads' own seeded stream (A005), clear of the phrase plan's (953) and the figure and grip plans' (911-947).
_SALT: int = 967


def draw_heads(*, plan: PhrasePlan, table: PhraseTable, seed: int) -> tuple[int, ...]:
    """Per phrase, the index of the phrase whose own subject's head it sings (its OWNER; module docstring)."""
    assert plan.phrases and plan.phrases[0].source is None, "a phrase plan opens on a new phrase (binary_phrases)"
    rng: random.Random = random.Random(seed + _SALT)
    owners: list[int] = []
    for i, phrase in enumerate(plan.phrases):
        if phrase.source is not None:
            assert phrase.source < i, f"phrase {i} returns a later phrase {phrase.source} (binary_phrases)"
            owners.append(owners[phrase.source])
            continue
        if i == 0 or rng.random() * table.heads.new >= table.heads.reuse:
            owners.append(i)
            continue
        others: list[int] = sorted(set(owners) - {0})
        first: bool = not others or rng.random() * table.heads.reuse < table.heads.reuse_first
        owners.append(0 if first else rng.choice(others))
    return tuple(owners)
