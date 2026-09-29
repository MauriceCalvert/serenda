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


def string_index(pitch: int, geometry: StringGeometry) -> int:
    """Which string *pitch* is stopped on: the HIGHEST string it lies at or above, indexed
    low->high. That is the default hand -- the lowest position on the highest string that
    reaches -- and it is exact in the low register, where the strings are a fifth apart and
    the choice is forced. High up a player may take the same note on a lower string in a
    higher position; nothing in the data can settle that, and the one caller (the render's
    ring, `string_left_ringing`) asks only about the low register, where it is decided.
    A pitch below the bottom string is not playable at all and answers the bottom string."""
    reachable: list[int] = [
        index for index, (_name, open_midi) in enumerate(geometry.strings) if pitch >= open_midi]
    if not reachable:
        return 0
    return max(reachable)


def string_left_ringing(first: int, second: int, geometry: StringGeometry) -> bool:
    """Does the note at *first* go on sounding UNDER the note at *second*?

    True when the bow crosses UP -- *first* is stopped on a lower string than *second* -- so
    the string it leaves vibrates beneath the line that moves on. This is the ring that makes
    a broken chord on a cello read as two voices: a bass note held under the figure above it.

    Three cases answer False, and the last two are the operator's ear (2026-09-18, on a render
    that rang across EVERY crossing: *"mushy... the other strings sound like an electronic
    synthesiser"*).
      - SAME string: the finger simply stops the string the bow is already sounding, and a
        string cannot ring under itself.
      - Crossing DOWN. The higher string does go on vibrating on a real instrument, but that
        ring sits ON TOP of the line rather than under it, it is the shortest and most quickly
        damped (the finger lifts as the hand moves), and on a sampled instrument two sustained
        upper notes a few cents apart beat against each other -- the chorus the operator heard
        as electronic. Measured on the solo prelude of the deleted weave engine (2026-09-18):
        ringing every crossing put 307 of 440 rings on the top two strings; ringing only
        upward leaves 197, none above G3. On the passage engine's C3 preludes (2026-09-28)
        every upward ring starts on the C, G or D string.
      - A leap along ONE string (a hand shift): the bow never left it."""
    return string_index(first, geometry) < string_index(second, geometry)


def on_open_string(pitch: int, geometry: StringGeometry) -> bool:
    """Is *pitch* one of the open strings -- sounded by the bow alone, no finger on it?"""
    return any(pitch == open_midi for _name, open_midi in geometry.strings)


def string_left_ringing_either_way(first: int, second: int, geometry: StringGeometry, *,
                                   every_note: bool) -> bool:
    """Does the note at *first* go on sounding under the note at *second* whichever way the bow
    crosses? Only when the string it leaves is one NOTHING DAMPS (bowed_string_dynamics.md 8.2,
    the operator's queue of 2026-09-28): on an unfretted fingerboard an OPEN string -- a stopped
    one is damped by the fingertip, and keeps `string_left_ringing`'s upward-only rule -- and, on
    a fretted instrument (*every_note*), any note, the fret terminating the string as the nut does.
    Measured on the Philharmonia cello: open strings decay at 63 dB/s where stopped notes decay at
    104. A pair on one string rings nothing: the finger stops the string the bow is sounding."""
    if string_index(first, geometry) == string_index(second, geometry):
        return False
    return every_note or on_open_string(first, geometry)
