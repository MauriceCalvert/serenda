"""Marker survival: a grip tone's `Note.grip` lives through the scarlatti tail, and the one pass that could fold a grip
into a line refuses it (G3d `docs/Tier3_Design/scarlatti_grips/design.md` S0.1 item C, S9 "Marker survival").

The line rule refuses a PARTIAL loss (a marked group with two unmarked members), but a group that lost EVERY marker
would read its lowest member -- an RH grip silently turned into the line. So every step between emission and the
writers is pinned here to keep the field: `render_surface`'s key stamp (`replace`), the driver's `(onset, voice)`
sort, and `apply_breaths`. And `tie_suspensions`, which merges a re-struck note into its held twin, refuses to touch
a grip or a gripped note: the merge would lengthen one member of a lockstep group.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import Note
from playability.breath import apply_breaths
from surface import surface_render
from theory.harmony_realise import tie_suspensions
from theory.voice_line import voice_lines, voice_members

from tests.surface_fixtures import (
    SICILIANO_BL, SICILIANO_METRE, SICILIANO_RECIPE, am_grid, harpsichord4_scoring, melisma_plan,
    melody_led_spec,
)

_E: Fraction = Fraction(1, 8)
_BARS: int = 8
_METRE: tuple[int, int] = (4, 4)
_HALF: Fraction = Fraction(1, 2)
_QUARTER: Fraction = Fraction(1, 4)
_BEAT_2: Fraction = Fraction(1, 4)
_BEAT_3: Fraction = Fraction(1, 2)
_BEAT_4: Fraction = Fraction(3, 4)
_C5: int = 72
_B4: int = 71
_A4: int = 69
_E3: int = 52
_D3: int = 50


def _n(pitch: int, onset: Fraction, *, voice: int = 0, grip: bool = False, dur: Fraction = _E,
       degree: int = 1) -> Note:
    return Note(pitch=pitch, onset=onset, duration=dur, voice=voice, degree=degree, grip=grip)


def _gripped_piece() -> list[Note]:
    """An RH line on top of marked thirds, an LH bass under a marked octave, in the order emission leaves them
    (each grip tone listed BEFORE its line note, so a positional reading would be wrong)."""
    return [
        _n(72, 0 * _E, grip=True), _n(76, 0 * _E), _n(74, _E), _n(69, 2 * _E, grip=True), _n(72, 2 * _E),
        _n(60, 0 * _E, voice=3, grip=True), _n(48, 0 * _E, voice=3), _n(47, _E, voice=3), _n(45, 2 * _E, voice=3),
    ]


def _readings(notes: list[Note]) -> tuple[dict, dict]:
    return voice_lines(notes=notes), voice_members(notes=notes)


def check_render_surface_stamp_keeps_the_marker(monkeypatch: pytest.MonkeyPatch) -> None:
    """`render_surface` re-stamps every emitted Note with its span's key (`replace`): a grip tone the tail emits comes
    back marked, its key stamped like its line note's. The tail's grip channel is not built yet (B2), so the emission
    is wrapped to add one grip tone a third under the first note of voice 0."""
    original = surface_render.spell_and_emit

    def emit_with_grip(**kwargs: object) -> list[Note]:
        notes: list[Note] = original(**kwargs)
        first: Note = min((n for n in notes if n.voice == 0), key=lambda n: (n.onset.ticks, n.pitch))
        return [*notes, replace(first, pitch=first.pitch - 3, grip=True)]

    monkeypatch.setattr(surface_render, "spell_and_emit", emit_with_grip)
    spec = melody_led_spec(bars=_BARS, plan=melisma_plan(bars=_BARS))
    notes: list[Note] = surface_render.render_surface(
        recipe=SICILIANO_RECIPE, spec=spec, scoring=harpsichord4_scoring(), bar_length=SICILIANO_BL,
        metre=SICILIANO_METRE, harmonic_grid=am_grid(bars=_BARS, bl=SICILIANO_BL),
    )
    grips: list[Note] = [n for n in notes if n.grip]
    assert len(grips) == 1, f"the stamp lost or multiplied the grip marker: {grips}"
    assert grips[0].local_key == spec.from_key, "the grip tone was not stamped with its span's key"
    line_note: Note = voice_lines(notes=notes)[0][0]
    assert line_note.onset == grips[0].onset and line_note.pitch == grips[0].pitch + 3 and not line_note.grip


def check_the_driver_sort_keeps_the_marker_and_the_line() -> None:
    """The driver sorts the whole piece by `(onset, voice)` (`driver.compose`'s `all_notes.sort`), which reorders a
    group's members freely: the marker survives and the line is read from it, not from the order."""
    notes: list[Note] = _gripped_piece()
    resorted: list[Note] = sorted(reversed(notes), key=lambda n: (n.onset, n.voice))
    assert sum(n.grip for n in resorted) == sum(n.grip for n in notes) == 3
    assert _readings(resorted) == _readings(notes)
    assert [n.pitch for n in voice_lines(notes=resorted)[0]] == [76, 74, 72]


def check_apply_breaths_keeps_the_marker_on_a_keyboard() -> None:
    """A keyboard voice does not breathe, so `apply_breaths` returns its notes verbatim -- grip tones included."""
    notes: list[Note] = _gripped_piece()
    breathed: list[Note] = apply_breaths(notes, harpsichord4_scoring())
    assert sorted(breathed, key=lambda n: (n.onset, n.voice, n.pitch)) == sorted(
        notes, key=lambda n: (n.onset, n.voice, n.pitch))
    assert sum(n.grip for n in breathed) == 3
    assert _readings(breathed) == _readings(notes)


def _suspension(*extra: Note, extra_first: bool = True) -> list[Note]:
    """C5 prepared on beat 2 over a consonant E3, re-struck on beat 3 over a dissonant D3, resolving down by step to
    B4 -- a 7-6 suspension `tie_suspensions` merges. *extra* notes join voice 0, listed before the prep
    (*extra_first*) or after the re-strike: the merge compares each note with the LAST one kept, so a co-onset member
    listed between the pair would end the pair before any merge."""
    prep: Note = _n(_C5, _BEAT_2, dur=_QUARTER)
    restruck: Note = _n(_C5, _BEAT_3, dur=_QUARTER)
    resolution: Note = _n(_B4, _BEAT_4, dur=_QUARTER, degree=7)
    bass: list[Note] = [_n(_E3, _BEAT_2, voice=1, dur=_QUARTER, degree=3),
                        _n(_D3, _BEAT_3, voice=1, dur=_HALF, degree=2)]
    upper: list[Note] = [*extra, prep, restruck, resolution] if extra_first else [prep, restruck, *extra, resolution]
    return [*upper, *bass]


def check_the_twin_without_a_grip_is_tied() -> None:
    """The fixture reaches the merge: without a grip the suspension is tied into one held half note."""
    tied: list[Note] = [n for n in tie_suspensions(notes=_suspension(), metre=_METRE) if n.voice == 0]
    assert [(n.pitch, n.onset, n.duration) for n in tied] == [(_C5, _BEAT_2, _HALF), (_B4, _BEAT_4, _QUARTER)]


def check_tie_suspensions_refuses_a_gripped_held_note() -> None:
    """Must-reject: the HELD note (the prep) carries a grip tone; lengthening it would leave its grip a quarter."""
    notes: list[Note] = _suspension(_n(_A4, _BEAT_2, dur=_QUARTER, grip=True))
    with pytest.raises(AssertionError, match="a grip is struck"):
        tie_suspensions(notes=notes, metre=_METRE)


def check_tie_suspensions_refuses_a_gripped_restruck_note() -> None:
    """Must-reject: the RE-STRUCK note carries a grip tone; tying it away would leave its grip orphaned."""
    notes: list[Note] = _suspension(_n(_A4, _BEAT_3, dur=_QUARTER, grip=True), extra_first=False)
    with pytest.raises(AssertionError, match="a grip is struck"):
        tie_suspensions(notes=notes, metre=_METRE)


def check_tie_suspensions_refuses_to_tie_a_grip_tone() -> None:
    """Must-reject: a GRIP TONE (C5 under an E5 line note on beat 2) re-struck as the next line note: the merge would
    tie a grip tone into the line."""
    line_note: Note = _n(76, _BEAT_2, dur=_QUARTER)
    grip: Note = _n(_C5, _BEAT_2, dur=_QUARTER, grip=True)
    restruck: Note = _n(_C5, _BEAT_3, dur=_QUARTER)
    resolution: Note = _n(_B4, _BEAT_4, dur=_QUARTER, degree=7)
    bass: list[Note] = [_n(_E3, _BEAT_2, voice=1, dur=_QUARTER, degree=3),
                        _n(_D3, _BEAT_3, voice=1, dur=_HALF, degree=2)]
    with pytest.raises(AssertionError, match="a grip is struck"):
        tie_suspensions(notes=[line_note, grip, restruck, resolution, *bass], metre=_METRE)
