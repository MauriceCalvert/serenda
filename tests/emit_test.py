"""The spell-and-emit tail and its grip channel (G3d `docs/Tier3_Design/scarlatti_grips/design.md` S3.1, `emission.emit`,
`emission.grip_emit`).

The lines are spelled by `spelled_lines` from exactly the input they had before grips existed; `grips` None or empty
gives the lines' Notes and nothing else. A grip tone is minted MARKED on a line note of its voice at the same onset
and duration, at its window-mode pitch, and never at its line note's own natural MIDI.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from common.domain import HarmonicGrid, HarmonicSlot, Note
from emission.emit import RawVoices, spell_and_emit, spelled_lines
from theory.grid_harmony import spell_lines
from theory.voice_line import voice_lines, voice_members

_E: Fraction = Fraction(1, 8)


def _grid() -> HarmonicGrid:
    """Two bars of C major: I, then V (G B D, raising nothing: C major's leading tone is diatonic)."""
    return HarmonicGrid(slots=(
        HarmonicSlot(start=Fraction(0), end=3 * _E, local_key="C", function="T", numeral="I", root_pc=0,
                     chord_pcs=frozenset({0, 4, 7}), raised_natural_pcs=frozenset(), is_dominant_prep=False),
        HarmonicSlot(start=3 * _E, end=6 * _E, local_key="C", function="D", numeral="V", root_pc=7,
                     chord_pcs=frozenset({7, 11, 2}), raised_natural_pcs=frozenset(), is_dominant_prep=False),
    ))


def _raw() -> RawVoices:
    """An RH line E5 D5 C5 | B4 C5 D5 and an LH bass C3 . . | G2 . . (out of onset order, as a renderer may hand it)."""
    return {
        0: [(_E, _E, 74, 2), (0 * _E, _E, 76, 3), (2 * _E, _E, 72, 1),
            (3 * _E, _E, 71, 7), (4 * _E, _E, 72, 1), (5 * _E, _E, 74, 2)],
        1: [(0 * _E, 3 * _E, 48, 1), (3 * _E, 3 * _E, 43, 5)],
    }


def check_no_grips_emits_exactly_the_lines() -> None:
    plain: list[Note] = spell_and_emit(raw=_raw(), harmonic_grid=_grid())
    assert spell_and_emit(raw=_raw(), harmonic_grid=_grid(), grips=None) == plain
    assert spell_and_emit(raw=_raw(), harmonic_grid=_grid(), grips={}) == plain
    assert not any(n.grip for n in plain)
    assert [(n.onset, n.voice) for n in plain] == sorted((n.onset, n.voice) for n in plain)


def check_the_lines_are_spell_lines_on_the_onset_sorted_input() -> None:
    raw: RawVoices = _raw()
    lines = spelled_lines(raw=raw, harmonic_grid=_grid())
    assert [v for v, _i, _p in lines] == [0, 1]
    for voice, items, pitches in lines:
        assert items == sorted(_raw()[voice], key=lambda t: t[0]) and items is raw[voice], (
            "the raw lists are sorted in place (the tail's behaviour before G3d)")
    want: list[list[int]] = spell_lines(
        lines=[([m for _o, _d, m, _g in items], [o for o, _d, _m, _g in items]) for _v, items in sorted(raw.items())],
        grid=_grid())
    assert [p for _v, _i, p in lines] == want


def check_a_grip_is_minted_marked_on_its_line_note_and_the_lines_do_not_move() -> None:
    grips: RawVoices = {0: [(0 * _E, _E, 72, 1), (4 * _E, _E, 67, 5)], 1: [(0 * _E, 3 * _E, 55, 5)]}
    plain: list[Note] = spell_and_emit(raw=_raw(), harmonic_grid=_grid())
    gripped: list[Note] = spell_and_emit(raw=_raw(), harmonic_grid=_grid(), grips=grips)
    assert [n for n in gripped if not n.grip] == plain, "a grip never moves a line note"
    marked: list[Note] = [n for n in gripped if n.grip]
    assert [(n.pitch, n.onset, n.duration, n.voice, n.degree) for n in marked] == [
        (72, 0, _E, 0, 1), (55, 0, 3 * _E, 1, 5), (67, 4 * _E, _E, 0, 5)]
    assert [(n.onset, n.voice) for n in gripped] == sorted((n.onset, n.voice) for n in gripped)
    lines = voice_lines(notes=gripped)
    assert [n.pitch for n in lines[0]] == [76, 74, 72, 71, 72, 74], "the RH line reads its unmarked top"
    assert [n.pitch for n in lines[1]] == [48, 43]
    members = voice_members(notes=gripped)
    assert [n.pitch for n in members[0][0]] == [72] and [n.pitch for n in members[1][0]] == [55]


def check_must_reject_a_grip_with_no_line_note_at_its_onset() -> None:
    with pytest.raises(AssertionError, match="no line note"):
        spell_and_emit(raw=_raw(), harmonic_grid=_grid(), grips={1: [(_E, _E, 52, 3)]})


def check_must_reject_a_grip_whose_duration_is_not_its_line_notes() -> None:
    with pytest.raises(AssertionError, match="no line note"):
        spell_and_emit(raw=_raw(), harmonic_grid=_grid(), grips={0: [(0 * _E, 2 * _E, 72, 1)]})


def check_must_reject_a_grip_in_a_voice_with_no_line() -> None:
    with pytest.raises(AssertionError, match="no line note"):
        spell_and_emit(raw=_raw(), harmonic_grid=_grid(), grips={2: [(0 * _E, _E, 60, 1)]})


def check_must_reject_a_grip_at_its_line_notes_natural() -> None:
    with pytest.raises(AssertionError, match="unison is no grip tone"):
        spell_and_emit(raw=_raw(), harmonic_grid=_grid(), grips={0: [(0 * _E, _E, 76, 3)]})
