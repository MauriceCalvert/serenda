"""#0401: the engraved score groups the staves of one physical body.

`one_per_voice` gives every voice its own staff, which is right for a consort of distinct
instruments and wrong for a KEYBOARD among them. `flute_harpsichord` is a flute over an obbligato
harpsichord whose two hands are one instrument (consort_hand_binding.md), and it engraved as three
unbraced staves in a flat StaffGroup -- the hands not braced as one instrument, the right hand's
staff not grouped with the left's.

`staff_layout.body_runs` is the one definition both writers read (A007): the LilyPond writer wraps a
run in a `PianoStaff`, the MusicXML writer in a braced `part-group`. Its reject fixture is a body
whose voices are not adjacent, which no brace can span.
"""
from __future__ import annotations

import pytest

from common.testing.dto_builders import a_instrument, a_scoring
from output.staff_layout import body_runs


def _scoring(*bodies: str):
    """A scoring of one voice per entry, each on the named body, in voice order."""
    return a_scoring(
        assignments={i: a_instrument(name=f"v{i}", body=b) for i, b in enumerate(bodies)},
        preferences={i: "mid" for i, _b in enumerate(bodies)},
    )


def check_a_keyboard_among_a_consort_groups_its_two_hands() -> None:
    """THE FIXTURE THAT FAILS ON THE FLAT GROUP: the flute stands alone and the harpsichord's two
    hands are one run, so the writers brace exactly those two."""
    runs = body_runs(_scoring("flute_concert", "harpsichord", "harpsichord"), [0, 1, 2])
    assert runs == [(None, [0]), ("harpsichord", [1, 2])]


def check_a_consort_of_distinct_instruments_groups_nothing() -> None:
    """CONTROL: three separate instruments brace not at all -- today's output, unchanged."""
    runs = body_runs(_scoring("flute_concert", "recorder_bass", "bassoon"), [0, 1, 2])
    assert runs == [(None, [0]), (None, [1]), (None, [2])]


def check_a_solo_line_groups_nothing() -> None:
    """CONTROL: one voice on one body is not braced to itself."""
    assert body_runs(_scoring("cello"), [0]) == [(None, [0])]


def check_both_hands_of_a_keyboard_are_one_run() -> None:
    """CONTROL: the keyboard pair is one body over both voices."""
    assert body_runs(_scoring("harpsichord", "harpsichord"), [0, 1]) == [("harpsichord", [0, 1])]


def check_a_body_whose_voices_are_not_adjacent_is_refused() -> None:
    """THE REJECT FIXTURE. A brace spans a contiguous run of staves, so a consort that puts one
    instrument's voices apart cannot be engraved -- refused naming the runs, never silently
    regrouped into an order the score does not have (L021)."""
    with pytest.raises(AssertionError, match="must be adjacent"):
        body_runs(_scoring("harpsichord", "flute_concert", "harpsichord"), [0, 1, 2])
