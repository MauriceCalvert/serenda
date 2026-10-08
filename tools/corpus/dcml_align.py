"""Place a DCML score movement's measures on one of our MIDI movements' time axis, one at a time.

Neither bar numbers nor one global shift can do this, and the measured reasons (2026-10-08,
`bach_en_fr_suites`) are four:

  * our MIDI often PLAYS the repeats (BWV 806 Sarabande: 64 bars in `canonical.db`, 32 in the
    score) and sometimes plays only some of them;
  * a repeat returns to a PICKUP measure the MIDI lays out differently (BWV 806 Courante I: the
    second pass starts 15.125 whole notes in, where no unfolding of the score's measures lands),
    so a single shift fits the first pass and misses the second;
  * one of our movements may hold two of the score's (BWV 812 `Menuet I and II`, one file);
  * our onsets are HUMANISED (BWV 812 Sarabande sits 1/96 of a whole note off the grid), so an
    exact (time, pitch) match undercounts.

So the score is walked in PLAYED order (`dcml_movement_read.played_order`, repeats taken) and each
measure occurrence is placed on its own: its notes vote for where on our axis it starts, a
candidate counts when enough of the measure's onsets sound there (`dcml_align_fit`, which also
holds the humanisation slack), and of those the one NEAREST the end of the previous placed measure
wins (inside a window of half a bar back and one bar on). A repeat our MIDI does not play finds no
candidate there and is left unplaced, so the walk carries on with the next section, which does. Material our MIDI plays
and the score does not mark (a repeat with no sign) is crossed by a forward LEAP, taken only when
no later occurrence places at the cursor (`_resumes`: if one does, the miss is a repeat our MIDI
skips) and confirmed by the next measure placing right behind it (`_leap`). The first anchor is
searched across the whole movement and needs `_ANCHOR_NOTES` notes, since a lone pickup note fits
anywhere.

Downstream reads only the placed occurrences, so our extra material (a second dance, a realised
ornament) is never scored.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from dcml_align_fit import KEY_GRID, ByPitch, fitting_starts, index, key
from dcml_movement_read import DcmlEvent, DcmlMovement, played_order

_ANCHOR_NOTES = 4              # least notes a measure needs to be the first one placed
_CANDIDATES = 6                 # proposed starts tried per measure occurrence
_LEAP_CANDIDATES = 12           # ... when searching the rest of the movement for a leap


@dataclass(frozen=True)
class Placement:
    mc: int                     # the score measure
    our_start: Fraction         # where this occurrence of it starts on our axis (whole notes)


@dataclass(frozen=True)
class Alignment:
    placements: tuple[Placement, ...]
    placed_share: float         # share of the score's sounding measures placed at least once
    recall: float               # share of the placed occurrences' onsets our movement sounds
    unplaced: int               # sounding occurrences of the played order left unplaced


def align(dcml: DcmlMovement, ours: tuple[tuple[Fraction, int], ...]) -> Alignment:
    by_pitch, notes = index(dcml, ours)
    placements: list[Placement] = []
    hits = tried = unplaced = 0
    cursor: int | None = None
    order = played_order(dcml.measures)
    for i, mc in enumerate(order):
        measure = dcml.measures[mc]
        if mc not in notes:                     # a silent measure goes where the music is
            if cursor is not None:
                placements.append(Placement(mc, Fraction(cursor, KEY_GRID)))
                cursor += key(measure.act_dur)
            continue
        place = _place(notes[mc], by_pitch, cursor, key(measure.bar_len))
        if place is None and cursor is not None and not _resumes(dcml, notes, order[i + 1:],
                                                                 by_pitch, cursor):
            follower = next((m for m in order[i + 1:] if m in notes), None)
            place = _leap(dcml, notes, mc, follower, by_pitch, cursor)
        if place is None:
            unplaced += 1
            continue
        start, found = place
        placements.append(Placement(mc, Fraction(start, KEY_GRID)))
        hits, tried = hits + found, tried + len(notes[mc])
        cursor = start + key(measure.act_dur)
    placed = {p.mc for p in placements if p.mc in notes}
    return Alignment(placements=tuple(placements), placed_share=len(placed) / len(notes),
                     recall=hits / tried if tried else 0.0, unplaced=unplaced)


def _place(notes: list[DcmlEvent], by_pitch: ByPitch, cursor: int | None,
           window: int) -> tuple[int, int] | None:
    """(our start, onsets found) for one measure occurrence, or None if it sounds nowhere near."""
    if cursor is None and len(notes) < _ANCHOR_NOTES:
        return None
    # Half a bar back at most: a full bar back would re-place the measure just placed (a second pass
    # of a repeat our MIDI skips landing on the first), and nothing starts that far before the cursor.
    bounds = (None, None) if cursor is None else (cursor - window // 2, cursor + window)
    found = fitting_starts(notes, by_pitch, bounds, _CANDIDATES)
    if not found:
        return None
    if cursor is None:
        return min(found, key=lambda fit: (-fit[1], fit[0]))
    return min(found, key=lambda fit: (abs(fit[0] - cursor), -fit[1]))


def _resumes(dcml: DcmlMovement, notes: dict[int, list[DcmlEvent]], rest: list[int],
             by_pitch: ByPitch, cursor: int) -> bool:
    """Does a LATER occurrence place at the cursor? Then the miss is score material our MIDI does
    not play (a repeat it skips), the walk must skip it, and a leap would strand that occurrence's
    section behind the cursor (measured: five suites movements lost when a leap took a reprise)."""
    return any(_place(notes[m], by_pitch, cursor, key(dcml.measures[m].bar_len)) is not None
               for m in rest if m in notes)


def _leap(dcml: DcmlMovement, notes: dict[int, list[DcmlEvent]], mc: int, follower: int | None,
          by_pitch: ByPitch, cursor: int) -> tuple[int, int] | None:
    """The earliest place AFTER the cursor this occurrence sounds, kept only if the next sounding
    occurrence then places right behind it: our MIDI plays material the score's repeat structure
    does not (BWV 809 Courante repeats sections whose score marks no repeat), and a lone measure
    matching later by coincidence must not drag the walk there."""
    if len(notes[mc]) < _ANCHOR_NOTES:
        return None
    for start, found in sorted(fitting_starts(notes[mc], by_pitch, (cursor, None),
                                              _LEAP_CANDIDATES)):
        end = start + key(dcml.measures[mc].act_dur)
        if follower is None or _place(notes[follower], by_pitch, end,
                                      key(dcml.measures[follower].bar_len)) is not None:
            return start, found
    return None
