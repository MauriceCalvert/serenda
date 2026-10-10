"""`Note.grip` (G3d `docs/Tier3_Design/scarlatti_grips/design.md` S1.1): one trailing defaulted field marking a GRIP
TONE, a member struck with its part's line note that is not the line.

A trailing defaulted field keeps every existing Note as it was: built without it, a Note equals, replaces and pickles
exactly as before, so no writer's bytes move. The one invariant it brings is refused here: a grip tone carries no
ornament sign.
"""
from __future__ import annotations

import pickle
from dataclasses import replace
from fractions import Fraction

import pytest

from common.constants import ORNAMENT_TRILL
from common.domain import Note
from common.ticks import Ticks


def _note(**fields: object) -> Note:
    base: dict[str, object] = dict(pitch=72, onset=Fraction(1, 4), duration=Fraction(1, 8), voice=0, degree=1)
    base.update(fields)
    return Note(**base)


def check_a_grip_tone_with_an_ornament_is_refused() -> None:
    """Must-reject: a grip tone is struck and released with its line note and carries no sign."""
    with pytest.raises(AssertionError, match="grip tone"):
        _note(grip=True, ornament=ORNAMENT_TRILL)


def check_replace_cannot_sign_a_grip_tone() -> None:
    """Must-reject through `replace()`: the invariant is re-asserted on every rebuild, so a pass that signs a grip
    after it was minted is refused too."""
    with pytest.raises(AssertionError, match="grip tone"):
        replace(_note(grip=True), ornament=ORNAMENT_TRILL)


def check_the_default_is_unmarked() -> None:
    note: Note = _note()
    assert note.grip is False, "a Note built without `grip` must be an unmarked note (every producer before G3d)"


def check_the_default_keeps_equality_and_replace() -> None:
    """Built without the field, two Notes are equal exactly when their other fields are; `replace()` keeps the marker
    in both directions; the marker is part of equality, so a grip tone never equals its unmarked twin."""
    plain: Note = _note()
    assert plain == _note(), "two unmarked Notes with equal fields must stay equal"
    assert replace(plain, duration=Fraction(1, 4)) == _note(duration=Fraction(1, 4))
    marked: Note = replace(plain, grip=True)
    assert marked.grip is True and replace(marked, local_key="C").grip is True, (
        "replace() must keep the grip marker (the scarlatti tail stamps local_key with replace)")
    assert marked != plain, "a grip tone must not equal its unmarked twin"
    assert replace(marked, grip=False) == plain


def check_pickle_round_trips_the_marker() -> None:
    """Notes cross process pools pickled: both readings survive the round trip."""
    for note in (_note(), _note(grip=True)):
        back: Note = pickle.loads(pickle.dumps(note))
        assert back == note and back.grip is note.grip


def check_an_unsigned_grip_tone_is_accepted() -> None:
    note: Note = _note(grip=True, local_key="Am")
    assert note.grip is True and note.ornament is None and type(note.onset) is Ticks
