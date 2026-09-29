"""Resolver + check_layout REJECT fixtures (notation_output.md S11.1-11.3)."""

import dataclasses
from fractions import Fraction

import pytest

from common.testing.dto_builders import a_brief, a_grid, a_instrument, a_note, a_scoring, a_slot
from tests.formed_scoring import formed
from output.layout_check import check_layout as _check_layout
from output.layout_types import BeamLevel, LayoutConfig
from output.ly_staves import shared_voice_slots
from output.score_source import build_score_source
from output.staff_layout import config_for, resolve_layout

_f = Fraction


def _grid():
    return a_grid(slots=(a_slot(start=_f(0), end=_f(64)),))


def _resolve(notes, *, total_bars=2, metre=(4, 4), scoring=None, validate=True):
    scoring = scoring if scoring is not None else formed(a_scoring(), formation="keyboard_2")
    stream, header = build_score_source(
        notes=notes, grid=_grid(), brief=a_brief(metre=metre), scoring=scoring,
        total_bars=total_bars, tempo_bpm=96,
    )
    config = config_for(scoring)
    tags = resolve_layout(notes=stream, header=header, config=config, planned_homes=None).tags
    if validate:
        _check_layout(notes=stream, tags=tags, header=header, config=config)
    return stream, header, tags, config


def _sixteenths(voice, start, count, pitches, degrees=None):
    return [
        a_note(
            pitch=pitches[k % len(pitches)], onset=start + _f(k, 16),
            duration=_f(1, 16), voice=voice,
            degree=(degrees[k % len(degrees)] if degrees else (k % 7) + 1),
        )
        for k in range(count)
    ]


_HIGH = [72, 74, 76, 77, 79, 77, 76, 74]   # C5-G5 region, degrees 1-5
_HIGH_DEG = [1, 2, 3, 4, 5, 4, 3, 2]
_LOW = [48, 50, 52, 53, 55, 53, 52, 50]    # C3-G3 region
_LOW_DEG = [1, 2, 3, 4, 5, 4, 3, 2]


def _two_voice_bar():
    """RH sixteenth run over an LH walking bass -- the canonical texture."""
    notes = _sixteenths(0, _f(0), 16, _HIGH, _HIGH_DEG)
    notes += [
        a_note(pitch=p, onset=_f(k, 4), duration=_f(1, 4), voice=1, degree=d)
        for k, (p, d) in enumerate(zip([48, 52, 55, 52], [1, 3, 5, 3]))
    ]
    return notes


class CheckPolicyBranch:
    def check_keyboard_is_grand_staff(self) -> None:
        assert config_for(a_scoring()).policy == "grand_staff"

    def check_distinct_bodies_are_one_per_voice(self) -> None:
        consort = a_scoring(assignments={
            0: a_instrument(name="rec_s", body="rec_s"),
            1: a_instrument(name="rec_a", body="rec_a"),
        })
        assert config_for(consort).policy == "one_per_voice"

    def check_one_per_voice_is_trivial(self) -> None:
        consort = a_scoring(assignments={
            0: a_instrument(name="rec_s", body="rec_s"),
            1: a_instrument(name="rec_a", body="rec_a", sounding_low=29,
                            sounding_high=65),
        })
        stream, _, tags, _ = _resolve(_two_voice_bar(), scoring=consort)
        assert all(t.staff_index == 1 for t in tags)
        assert all(
            t.voice_number == n.voice + 1 for t, n in zip(tags, stream)
        )


class CheckStaffAssignment:
    def check_home_staves_by_register(self) -> None:
        stream, _, tags, _ = _resolve(_two_voice_bar())
        for n, t in zip(stream, tags):
            if n.voice == 0 and not n.is_rest:
                assert t.staff_index == 1
            if n.voice == 1 and not n.is_rest:
                assert t.staff_index == 2

    def check_single_passing_note_stays_home(self) -> None:
        notes = [
            a_note(pitch=48, onset=_f(0), duration=_f(1, 4), voice=1, degree=1),
            a_note(pitch=64, onset=_f(1, 4), duration=_f(1, 16), voice=1, degree=3),
            a_note(pitch=48, onset=_f(5, 16), duration=_f(1, 16), voice=1, degree=1),
        ]
        stream, _, tags, _ = _resolve(notes)
        sounding = [t for n, t in zip(stream, tags) if not n.is_rest and n.voice == 1]
        assert all(t.staff_index == 2 for t in sounding), (
            "a passing note above the divide must not flicker across"
        )

    def check_sustained_excursion_migrates_when_destination_free(self) -> None:
        # The LH climbs firmly above the divide for a half-bar while the RH
        # is silent: the run commits and lands on the free upper staff.
        notes = _sixteenths(1, _f(0), 12, _LOW, _LOW_DEG)
        notes += _sixteenths(1, _f(3, 4), 8, [65, 67, 69, 71, 72, 71, 69, 67],
                             [4, 5, 6, 7, 1, 7, 6, 5])
        stream, _, tags, _ = _resolve(notes)
        moved = [
            t.staff_index for n, t in zip(stream, tags)
            if not n.is_rest and n.midi >= 65
        ]
        assert set(moved) == {1}, f"sustained excursion stayed on {set(moved)}"

    def check_occupied_destination_keeps_run_home(self) -> None:
        # finding 0143 (approach C): the LH climbs into the RH's register WHILE
        # the RH is playing, so the destination staff is OCCUPIED. Migrating
        # there would put two dense, crossing lines in one staff -- the "mangled"
        # case the operator rejected. `_destination_free` keeps the run HOME on
        # ledger lines instead; the shared-staff `\voiceXx` scheme is reserved
        # for voices NATIVELY on one staff (CheckSharedVoiceSlots).
        notes = _sixteenths(0, _f(0), 16, _HIGH, _HIGH_DEG)   # RH active bar 1
        notes += _sixteenths(0, _f(1), 16, _HIGH, _HIGH_DEG)  # ... and bar 2
        notes += _sixteenths(1, _f(0), 12, _LOW, _LOW_DEG)
        notes += _sixteenths(1, _f(3, 4), 8, [65, 67, 69, 71, 72, 71, 69, 67],
                             [4, 5, 6, 7, 1, 7, 6, 5])
        stream, _, tags, _ = _resolve(notes)
        climbing = [
            (n, t) for n, t in zip(stream, tags)
            if n.voice == 1 and not n.is_rest and n.midi >= 65
        ]
        assert climbing and all(t.staff_index == 2 for _, t in climbing), (
            "an occupied destination keeps the run HOME on ledger lines "
            "(_destination_free), never a crossed two-voice share"
        )
        assert all(t.clef_here is None for _, t in climbing), (
            "ledger lines on the home staff -- no clef event"
        )


class CheckSharedVoiceSlots:
    """finding 0143: the shared-staff voice_number, projected for the LilyPond
    backend as \\voiceOne/\\voiceTwo slots. With approach C a migrated run no
    longer shares an OCCUPIED staff (`_destination_free` keeps it home), so the
    shared case is NATIVE two-voice cohabitation -- both voices home to one
    staff. Falsifiable: voices alone on their own staves must carry NO slot."""

    _MID = [62, 64, 65, 67, 69, 67, 65, 64]   # D4-A4, above the split -> staff 1

    def _native_shared(self):
        # Two voices whose median register is the SAME (upper) staff: they
        # cohabit the treble natively, no migration involved.
        return (_sixteenths(0, _f(0), 16, _HIGH, _HIGH_DEG)
                + _sixteenths(1, _f(0), 16, self._MID, _HIGH_DEG))

    def check_native_cohabitants_take_opposed_slots(self) -> None:
        stream, _, tags, _ = _resolve(self._native_shared(), validate=False)
        slots = shared_voice_slots(stream, tags)
        v0 = [i for i, (n, _t) in enumerate(zip(stream, tags))
              if n.voice == 0 and not n.is_rest]
        v1 = [i for i, (n, _t) in enumerate(zip(stream, tags))
              if n.voice == 1 and not n.is_rest]
        assert all(tags[i].staff_index == 1 for i in v0 + v1), (
            "fixture must put BOTH voices natively on the upper staff"
        )
        assert v0 and all(slots.get(i) == 1 for i in v0), (
            "the higher-register native voice is slot 1 (\\voiceOne)"
        )
        assert v1 and all(slots.get(i) == 2 for i in v1), (
            "the lower-register native voice is slot 2 (\\voiceTwo)"
        )

    def check_voices_alone_on_their_staves_have_no_slot(self) -> None:
        # The normal invention texture: distinct registers -> distinct home
        # staves -> neither shares -> the slot map is empty (no over-fire).
        stream, _, tags, _ = _resolve(_two_voice_bar())
        assert not shared_voice_slots(stream, tags), (
            "voices alone on their own staves carry no slot (\\oneVoice)"
        )
