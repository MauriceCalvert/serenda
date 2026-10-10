"""A chord member performs as its line note (G3d design S7.4; docs/Tier5_Guides/humanisation.md).

The expressive models read a voice as a melody: the melodic walk, notes inegales, the timing offsets, the phrase
peak and the articulation gate all take the next note of the voice for a melodic neighbour. A co-onset chord
member (a grip tone, or a legacy producer's unmarked member) is not one: fed to them, it swung apart from its
partner under inegales and left every member but one unphrased. So the caller humanises the LINES only (each
voice read by the line rule, `theory.voice_line`, at the replay seam `driver_sidecar`) and every member is then
performed here as its line note: that note's performed onset, duration and velocity, its own pitch. Struck, not
rolled; released together.

This layer never imports domain types (A006): it pairs by position. Within a voice, the k-th line note by
COMPOSED onset is the k-th performed note of that voice by PERFORMED onset -- a humaniser does not promise index
order (`engine` re-sorts) -- and the pitches are asserted equal, so a pairing that slipped is refused, never
guessed.
"""
from dataclasses import replace
from typing import Sequence, TypeVar

from humanisation.engine import HumanisedNote, SourceNote

_N = TypeVar("_N", SourceNote, HumanisedNote)


def _by_voice(notes: Sequence[_N]) -> dict[int, list[_N]]:
    """*notes* per voice in onset order."""
    out: dict[int, list[_N]] = {}
    for n in sorted(notes, key=lambda n: n.onset):
        out.setdefault(n.voice, []).append(n)
    return out


def member_events(
    *,
    performed: Sequence[HumanisedNote],
    lines: Sequence[SourceNote],
    members: Sequence[tuple[SourceNote, SourceNote]],
) -> list[HumanisedNote]:
    """One performed note per (member, its line note) of *members*: the line note's performance (*performed* is
    the humaniser's output for exactly *lines*) at the member's pitch. No member, no event."""
    if not members:
        return []
    composed: dict[int, list[SourceNote]] = _by_voice(lines)
    played: dict[int, list[HumanisedNote]] = _by_voice(performed)
    assert {v: len(ns) for v, ns in composed.items()} == {v: len(ps) for v, ps in played.items()}, (
        f"the humaniser performed {len(performed)} notes for {len(lines)} line notes: a chord member is performed "
        f"as its line note, so every line note must be performed exactly once, in its own voice")
    of_line: dict[int, HumanisedNote] = {
        id(n): p for v, ns in composed.items() for n, p in zip(ns, played[v])}
    assert all(of_line[id(n)].pitch == n.pitch for n in lines), (
        "a performed note's pitch differs from its line note's: the humaniser re-ordered a voice's notes, so the "
        "k-th line note by composed onset is no longer the k-th performed note -- fix the timing model")
    assert all(id(line) in of_line for _member, line in members), (
        "a chord member's line note is not among the humanised lines: split the voice by the line rule "
        "(theory.voice_line) and humanise exactly its line notes")
    return [replace(of_line[id(line)], pitch=member.pitch) for member, line in members]
