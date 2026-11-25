"""The pitch each TEXTURE gives one onset of a ground line (`docs/Tier3_Design/chaconne/_readme.md` S8.3-S8.4).

`Onset` is what the writer knows when it reaches a note: the window's bass, chord and scale, the band above the bass,
the note's place in its window and beat, and the contour token the beat's drawn contour hands it. Each texture answers
with the line pitch and, for a double stop, the grip pitch under it. The answer is local: nothing later is consulted.
"""
from __future__ import annotations

from dataclasses import dataclass

from composition_model.ground_line_moves import move, nearest_member

_PITCH_CLASSES = 12


@dataclass(frozen=True)
class Onset:
    bass: int                   # the window's bass pitch
    chord_pcs: frozenset[int]
    scale: frozenset[int]
    ceiling: int
    spacing: int                # the least span between two notes of one sonority: the smallest stop interval
    first_in_window: bool
    first_in_beat: bool
    index_in_beat: int
    token: str | None           # the drawn contour's move into this note, or None at a beat's head
    apex: bool                  # this note is the statement's high point


def chordal(*, at: Onset, previous: int, stop_intervals: tuple[int, ...]) -> tuple[int, int | None]:
    """A stop at each window's first onset (a chord member a stop interval over the bass), else the melody."""
    if at.first_in_window:
        tops = [at.bass + i for i in stop_intervals
                if (at.bass + i) % _PITCH_CLASSES in at.chord_pcs and at.bass + i <= at.ceiling]  # lawcheck: L028 pitch-class fold
        if tops:
            return min(tops, key=lambda p: (abs(p - previous), p)), at.bass
    return _melody(at=at, previous=previous), None


def running(*, at: Onset, previous: int) -> tuple[int, int | None]:
    """The bass on its window's first beat, then the drawn contour on the window's chord and scale."""
    if at.first_in_window and at.first_in_beat:
        return at.bass, None
    return _melody(at=at, previous=previous), None


def arpeggiation_top(*, at: Onset, previous_top: int) -> int:
    """A beat's highest note: the chord member nearest the beat before's, never that one while another fits, at
    least two spacings over the bass -- the top moves as a melody, so no beat repeats the one before."""
    return nearest_member(pitch=previous_top, chord_pcs=at.chord_pcs, low=at.bass + 2 * at.spacing, high=at.ceiling,
                          avoid=previous_top)


def arpeggiated(*, at: Onset, cycle: tuple[str, ...], top: int) -> tuple[int, int | None]:
    """The window's chord broken across the strings: its bass, the beat's top, and a chord member between them."""
    middle = nearest_member(pitch=(at.bass + top) // 2, chord_pcs=at.chord_pcs, low=at.bass + at.spacing,
                            high=top - at.spacing)
    voicing = {"low": at.bass, "middle": middle, "high": top}
    return voicing[cycle[at.index_in_beat % len(cycle)]], None  # lawcheck: L028 the cycle repeats every beat


def bariolage(*, at: Onset, previous_voice: int, rising: bool, pedal_every: int) -> tuple[int, int | None]:
    """The bass as a pedal on every `pedal_every`-th onset of a beat, a voice walking by step above it between."""
    if at.index_in_beat % pedal_every == 0:  # lawcheck: L028 the pedal returns on every other onset
        return at.bass, None
    return move(pitch=previous_voice, token="+s" if rising else "-s", chord_pcs=at.chord_pcs, scale=at.scale,
                low=at.bass + at.spacing, high=at.ceiling), None


def _melody(*, at: Onset, previous: int) -> int:
    """The apex, the drawn contour's move, or at a beat's head the nearest chord member to the note before."""
    if at.apex:
        return nearest_member(pitch=at.ceiling, chord_pcs=at.chord_pcs, low=at.bass + 1, high=at.ceiling)
    if at.token is not None:
        return move(pitch=previous, token=at.token, chord_pcs=at.chord_pcs, scale=at.scale,
                    low=at.bass + 1, high=at.ceiling)
    return nearest_member(pitch=previous, chord_pcs=at.chord_pcs, low=at.bass + 1, high=at.ceiling, avoid=previous)
