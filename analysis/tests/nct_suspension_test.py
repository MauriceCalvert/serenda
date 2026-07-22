"""Falsifiable tests for tVertical-based suspension detection (spec T3, R015, E007).

A soprano C5 held from beat 1-and across the half-bar strong beat, where the bass moves
and the pair sounds a dissonance, resolving DOWN a step to B4 -- a textbook suspension.
Each reject fixture removes exactly one requirement (resolves up / consonant / weak beat /
unprepared) and the note must then NOT be a suspension.
"""
from __future__ import annotations

from analysis.decoration.rows import NoteRow
from analysis.interpret.nct_suspension import suspensions

# S: C5 held 0.25->0.75 across the strong half-bar (0.5), resolving to B4. B: the mover.
_S_SUS = NoteRow(1, "S", 72, 0.25, 0.5, 1, 0.0)
_S_RES = NoteRow(2, "S", 71, 0.75, 0.25, 1, 0.0)
_B_PREP = NoteRow(3, "B", 50, 0.0, 0.5, 1, 0.0)
_B_MOVE = NoteRow(4, "B", 52, 0.5, 0.5, 1, 0.0)
_NOTES = [_S_SUS, _S_RES, _B_PREP, _B_MOVE]
_DEP = {1: -1, 2: None, 3: 2, 4: None}                 # S suspension resolves down a step
_DISS = [(0.5, "S", "B", "dissonant")]                 # dissonant on the strong half-bar


def check_held_suspension_detected() -> None:
    assert suspensions(_NOTES, _DISS, _DEP, 4, 4) == {1}


def check_reject_resolves_up() -> None:
    assert suspensions(_NOTES, _DISS, {**_DEP, 1: 1}, 4, 4) == set()


def check_reject_consonant() -> None:
    assert suspensions(_NOTES, [(0.5, "S", "B", "imperfect")], _DEP, 4, 4) == set()


def check_reject_weak_beat() -> None:
    # the same dissonance one sixteenth earlier (0.375) is an off-beat -> not a suspension.
    assert suspensions(_NOTES, [(0.375, "S", "B", "dissonant")], _DEP, 4, 4) == set()


def check_reject_unprepared_attack() -> None:
    # S attacks ON the strong beat with a different pitch from its predecessor -> no
    # preparation, so a leaned-on dissonance (appoggiatura), not a suspension.
    attack = NoteRow(1, "S", 72, 0.5, 0.25, 1, 0.0)
    prev = NoteRow(5, "S", 60, 0.0, 0.5, 1, 0.0)       # different pitch before it
    notes = [prev, attack, _S_RES, _B_PREP, _B_MOVE]
    assert suspensions(notes, _DISS, {**_DEP, 5: 12}, 4, 4) == set()
