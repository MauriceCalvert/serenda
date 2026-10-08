"""The sounding notes of one DCML score movement, from its `notes.tsv` (beside `dcml_movement_read`).

A DCML notes table holds every NOTE HEAD: a tied note is several rows (`tied` 1 starts a chain, 0
continues it, -1 ends it) and a grace note is a row of zero duration. What sounds is fewer: a tie
chain is ONE note whose duration is the chain's, and a grace note is an ornament, not a written
note. This module is the one place that reading is made, for the agreement tool (onsets) and the
transcription to MIDI (onsets and durations) alike.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

_TIE_START = "1"
_TIE_END = "-1"
_UNTIED = ""


@dataclass(frozen=True)
class DcmlEvent:
    mc: int
    onset: Fraction             # whole notes from the measure's start
    midi: int                   # a note's pitch; -1 on a label
    staff: int = 0              # the score staff (1 = the top one); 0 on a label
    duration: Fraction = Fraction(0)  # whole notes SOUNDING: a tie chain is one note


def onset_notes(rows: list[dict[str, str]]) -> tuple[DcmlEvent, ...]:
    """Every sounding onset, in score order. A tie chain on the same staff, voice and pitch is one
    note; a continuation whose start the table does not hold is dropped."""
    notes: list[DcmlEvent] = []
    open_ties: dict[tuple[str, str, int], int] = {}
    for row in rows:
        if row.get("gracenote"):
            continue
        voice = (row["staff"], row["voice"], int(row["midi"]))
        if row["tied"] in (_UNTIED, _TIE_START):
            open_ties.pop(voice, None)
            notes.append(_note(row))
            if row["tied"] == _TIE_START:
                open_ties[voice] = len(notes) - 1
            continue
        held = open_ties.get(voice)
        if held is not None:
            notes[held] = _extend(notes[held], Fraction(row["duration"]))
        if row["tied"] == _TIE_END:
            open_ties.pop(voice, None)
    return tuple(notes)


def _extend(note: DcmlEvent, more: Fraction) -> DcmlEvent:
    return DcmlEvent(mc=note.mc, onset=note.onset, midi=note.midi, staff=note.staff,
                     duration=note.duration + more)


def _note(row: dict[str, str]) -> DcmlEvent:
    return DcmlEvent(mc=int(row["mc"]), onset=Fraction(row["mc_onset"]), midi=int(row["midi"]),
                     staff=int(row["staff"]), duration=Fraction(row["duration"]))
