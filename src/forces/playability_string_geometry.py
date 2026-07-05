"""String-reach geometry (#0075 residual): the bowed/plucked string-set
stopping model and the multi-stop reachability test.

Given a double / multi-stop on a bowed string, decide whether the bow can
physically reach it: every sounding pitch must be stoppable on a distinct
string within max_position / finger_reach, the chosen strings must be
combinable within max_gap, and the count must not exceed max_simultaneous.
This is what distinguishes a viol from a violin (playability.md section 4.3).
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass


@dataclass(frozen=True)
class StringGeometry:
    """The stopping geometry of a bowed/plucked string set (method ==
    "strings"). The single field that most distinguishes a viol from a
    violin (playability.md section 4.3): the open-string map, how far the hand
    shifts up a string, the finger-frame offsets a hand position covers,
    which string pairs the bridge lets the bow sound together, and how far
    apart combined strings may sit."""
    strings:      tuple[tuple[str, int], ...]   # (string name, open-string MIDI), ordered low->high
    max_position: int                            # max semitone shift up a string above open
    finger_reach: tuple[int, ...]                # semitone offsets a hand position covers from its base
    combinable:   tuple[frozenset[str], ...]     # string pairs the bow sounds together
    max_gap:      int                            # max string-index gap allowed in a combination

    def _string_index(self) -> dict[str, int]:
        """String name -> its position in the low->high order (for max_gap)."""
        return {name: idx for idx, (name, _open) in enumerate(self.strings)}

    def stoppable_on(self, pitch: int, open_midi: int) -> bool:
        """Can `pitch` be stopped on a string whose open pitch is `open_midi`?
        A stopped pitch is `open + position_shift + finger_offset`, with `0 <=
        position_shift <= max_position` and `finger_offset in finger_reach`
        (playability.md section 4.3). An open string (offset 0) is reachable when 0
        is in finger_reach, which every authored set includes."""
        offset: int = pitch - open_midi
        if offset < 0 or offset > self.max_position + max(self.finger_reach):
            return False
        return any(
            0 <= offset - finger <= self.max_position
            for finger in self.finger_reach
        )


def _string_assignments_combinable(
    chosen: tuple[str, ...], geometry: StringGeometry
) -> bool:
    """Is the set of strings `chosen` a legal combination? The bow sounds a
    chord by rolling across a *contiguous run* of strings, so -- ordered by
    string index (low->high) -- each consecutive chosen pair must be a
    `combinable` pair (the bridge lets the bow cross them) AND sit within
    `max_gap` string indices. The viol's three-string chord (D2 G2 C3) is
    legal because its consecutive pairs (D2,G2) and (G2,C3) are each
    combinable and adjacent, even though the outer D2/C3 pair is neither.
    A single string is trivially combinable."""
    if len(chosen) <= 1:
        return True
    index: dict[str, int] = geometry._string_index()
    combinable_pairs: frozenset[frozenset[str]] = frozenset(geometry.combinable)
    ordered: tuple[str, ...] = tuple(sorted(chosen, key=lambda s: index[s]))
    for a, b in zip(ordered, ordered[1:]):
        if frozenset({a, b}) not in combinable_pairs:
            return False
        if index[b] - index[a] > geometry.max_gap:
            return False
    return True


def multistop_reachable(pitches: tuple[int, ...], geometry: StringGeometry) -> bool:
    """Can the bow physically reach the multi-stop `pitches` together?

    Each sounding pitch must be stoppable on a *distinct* string within the
    instrument's `max_position` / `finger_reach`, and the chosen strings must
    form a legal `combinable` combination within `max_gap` (playability.md
    section 4.3). A single pitch (or none) is trivially reachable -- one string, one
    finger. Brute-force over the assignment of pitches to distinct strings;
    a multi-stop is at most `max_simultaneous` (2-3) notes over a handful of
    strings, so the search is tiny.

    The `max_simultaneous` cap is owned by `ActuatorReach.can_hold` (it is a
    per-actuator property, not a geometry one); this evaluates the geometry
    reachability of whatever count it is handed."""
    if len(pitches) <= 1:
        return True
    string_items: tuple[tuple[str, int], ...] = geometry.strings
    # For each pitch, the strings it can be stopped on.
    per_pitch_strings: list[list[str]] = [
        [name for name, open_midi in string_items
         if geometry.stoppable_on(pitch=p, open_midi=open_midi)]
        for p in pitches
    ]
    if any(not options for options in per_pitch_strings):
        return False
    for assignment in itertools.product(*per_pitch_strings):
        if len(set(assignment)) != len(assignment):
            continue  # two pitches on one string -- the bow cannot sound both
        if _string_assignments_combinable(chosen=assignment, geometry=geometry):
            return True
    return False
