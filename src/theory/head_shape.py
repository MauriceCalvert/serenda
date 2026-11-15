"""The SHAPE of a head (a phrase's or a subject's opening figure), read from its signed diatonic intervals alone.

Pure interval arithmetic, shared by the melody core's register frame (`register.melody_skeleton`), the several-heads
planner (`composition_model.periodic_heads`) and the harness that measures Scarlatti's heads
(`analysis.phrase_heads`). It lives here because the harness may import no engine package (A009): one definition, so
the bound the corpus sets and the bound the planner holds cannot drift apart (L017).
"""
from __future__ import annotations


def head_reach(*, intervals: tuple[int, ...]) -> tuple[int, int]:
    """The head's (up, down) diatonic reach from its anchor -- the headroom the realised line needs around each bar's
    planned register base. The register trajectory lives in the planned base (register_targets); only the head
    sequences off it, so the per-bar reserve is the head's reach alone."""
    prefix: int = 0
    up: int = 0
    down: int = 0
    for iv in intervals:
        prefix += iv
        up = max(up, prefix)
        down = min(down, prefix)
    return up, -down


def unison_share(intervals: tuple[int, ...]) -> float:
    """The share of a head's intervals that repeat a note (a diatonic unison)."""
    assert intervals, "a head is a shape of two notes or more"
    return sum(i == 0 for i in intervals) / len(intervals)
