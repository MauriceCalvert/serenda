"""The line rule and its sonority twin (G3d `docs/Tier3_Design/scarlatti_grips/design.md` S1.2, `theory.voice_line`).

ONE function names the line of a co-onset group: an UNMARKED group (no `Note.grip`) reads its lowest member -- today's
reading, which every producer before G3d and every committed corpus-chord test relies on -- and a MARKED group has
exactly one unmarked member, its line note. `voice_members` reads the same grouping: the group minus its line note,
in pitch order. A lost or doubled marker is refused, as is a partial overlap (D008).
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from common.domain import Note
from theory.voice_line import voice_lines, voice_members

_E: Fraction = Fraction(1, 8)       # an eighth: the 3/8 grip grid


def _n(pitch: int, k: int, *, voice: int = 0, grip: bool = False, dur: Fraction = _E) -> Note:
    """A note at the k-th eighth."""
    return Note(pitch=pitch, onset=k * _E, duration=dur, voice=voice, degree=1, grip=grip)


def _two_hands() -> list[Note]:
    """Three eighths of a 3/8 bar: the RH line E5 D5 C5 on TOP of marked thirds below at eighths 0 and 2; the LH bass
    C3 on the downbeat with a marked octave and fifth above, then plain B2 and A2."""
    return [
        _n(76, 0), _n(72, 0, grip=True), _n(74, 1), _n(72, 2), _n(69, 2, grip=True),
        _n(48, 0, voice=1), _n(55, 0, voice=1, grip=True), _n(60, 0, voice=1, grip=True),
        _n(47, 1, voice=1), _n(45, 2, voice=1),
    ]


def check_a_marked_rh_group_reads_its_unmarked_top() -> None:
    lines: dict[int, list[Note]] = voice_lines(notes=_two_hands())
    assert [n.pitch for n in lines[0]] == [76, 74, 72], (
        "the RH line note is the one UNMARKED member of each grip -- its top -- never the lowest")


def check_a_marked_lh_group_reads_its_unmarked_bass() -> None:
    lines: dict[int, list[Note]] = voice_lines(notes=_two_hands())
    assert [n.pitch for n in lines[1]] == [48, 47, 45], "the LH line note is its bass, under the grip tones"


def check_an_unmarked_group_reads_its_lowest() -> None:
    """Today's reading, unchanged: Device D's tenth, the struck support, the sequence stacks, the arioso octave and
    every corpus double stop are unmarked, and read their LOWEST member as the line."""
    notes: list[Note] = [_n(76, 0), _n(60, 0), _n(64, 0), _n(74, 1)]
    assert [n.pitch for n in voice_lines(notes=notes)[0]] == [60, 74]
    assert [n.pitch for n in voice_members(notes=notes)[0][0]] == [64, 76]


def check_the_line_does_not_depend_on_input_order() -> None:
    notes: list[Note] = _two_hands()
    assert voice_lines(notes=notes) == voice_lines(notes=list(reversed(notes)))
    assert voice_members(notes=notes) == voice_members(notes=list(reversed(notes)))


def check_a_marked_group_with_no_unmarked_member_is_refused() -> None:
    """Must-reject: the line note's marker was DOUBLED (the grip channel marked the line too)."""
    notes: list[Note] = [_n(76, 0, grip=True), _n(72, 0, grip=True), _n(74, 1)]
    with pytest.raises(AssertionError, match="0 unmarked members"):
        voice_lines(notes=notes)


def check_a_marked_group_with_two_unmarked_members_is_refused() -> None:
    """Must-reject: a grip tone LOST its marker (a pass rebuilt the Note without `grip`): two unmarked members beside
    a marked one is no line at all, and is never silently read as its lowest."""
    notes: list[Note] = [_n(76, 0), _n(72, 0), _n(69, 0, grip=True), _n(74, 1)]
    with pytest.raises(AssertionError, match="2 unmarked members"):
        voice_lines(notes=notes)


def check_unequal_durations_are_refused() -> None:
    """Must-reject (D008): a co-onset group of unequal lengths is a partial overlap, marked or not."""
    for grip in (False, True):
        notes: list[Note] = [_n(76, 0), _n(72, 0, grip=grip, dur=2 * _E), _n(74, 2)]
        with pytest.raises(AssertionError, match="unequal duration"):
            voice_lines(notes=notes)


def check_an_overlap_is_refused_by_both_readings() -> None:
    """Must-reject: a line note held into the next attack. `voice_members` reads the same line, so it refuses the same
    voice `voice_lines` refuses -- the two readings never disagree."""
    notes: list[Note] = [_n(76, 0, dur=2 * _E), _n(72, 0, grip=True, dur=2 * _E), _n(74, 1)]
    for reader in (voice_lines, voice_members):
        with pytest.raises(AssertionError, match="overlapping notes"):
            reader(notes=notes)


def check_a_lost_marker_is_refused_by_voice_members_too() -> None:
    """Must-reject through the sonority reading: it applies the one line rule."""
    notes: list[Note] = [_n(76, 0), _n(72, 0), _n(69, 0, grip=True)]
    with pytest.raises(AssertionError, match="2 unmarked members"):
        voice_members(notes=notes)


def check_members_are_the_group_minus_its_line_in_pitch_order() -> None:
    members: dict[int, dict[int, tuple[Note, ...]]] = voice_members(notes=_two_hands())
    first, third = _n(0, 0).onset.ticks, _n(0, 2).onset.ticks
    assert {o: [n.pitch for n in ms] for o, ms in members[0].items()} == {first: [72], third: [69]}
    assert {o: [n.pitch for n in ms] for o, ms in members[1].items()} == {first: [55, 60]}
    assert all(n.grip for ms in members[0].values() for n in ms)


def check_a_chordless_voice_has_no_members() -> None:
    notes: list[Note] = [_n(76, 0), _n(74, 1), _n(48, 0, voice=1)]
    assert voice_members(notes=notes) == {0: {}, 1: {}}


def check_line_plus_members_is_every_note_of_the_voice() -> None:
    """Built from ONE grouping: at each line note's onset, the line note and its members are exactly the voice's
    notes struck there, and every member is keyed by its own line note's onset tick."""
    notes: list[Note] = _two_hands()
    lines: dict[int, list[Note]] = voice_lines(notes=notes)
    members: dict[int, dict[int, tuple[Note, ...]]] = voice_members(notes=notes)
    assert lines.keys() == members.keys()
    for voice, line in lines.items():
        rebuilt: list[Note] = [m for ln in line for m in (ln, *members[voice].get(ln.onset.ticks, ()))]
        assert sorted(rebuilt, key=lambda n: (n.onset.ticks, n.pitch)) == sorted(
            (n for n in notes if n.voice == voice), key=lambda n: (n.onset.ticks, n.pitch))
        assert set(members[voice]) <= {ln.onset.ticks for ln in line}
