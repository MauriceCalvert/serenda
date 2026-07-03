"""Resolver + check_layout REJECT fixtures (notation_output.md S11.1-11.3)."""

import dataclasses
from fractions import Fraction

import pytest

from common.testing.dto_builders import a_brief, a_grid, a_instrument, a_note, a_scoring, a_slot
from output.layout_check import check_layout as _check_layout
from output.layout_types import BeamLevel, LayoutConfig
from output.score_source import build_score_source
from output.staff_layout import config_for, resolve_layout

_f = Fraction


def _grid():
    return a_grid(slots=(a_slot(start=_f(0), end=_f(64)),))


def _resolve(notes, *, total_bars=2, metre=(4, 4), scoring=None, validate=True):
    scoring = scoring if scoring is not None else a_scoring()
    stream, header = build_score_source(
        notes=notes, grid=_grid(), brief=a_brief(metre=metre), scoring=scoring,
        total_bars=total_bars, tempo_bpm=96,
    )
    config = config_for(scoring)
    tags = resolve_layout(notes=stream, header=header, config=config)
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

    def check_occupied_destination_is_shared_with_opposed_stems(self) -> None:
        # The LH climbs into the RH's territory while the RH plays: both
        # voices SHARE the treble staff (invertible counterpoint, S3.3) --
        # never a clef dance on the bass staff (operator, 2026-07-03).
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
        assert climbing and all(t.staff_index == 1 for _, t in climbing), (
            "a committed excursion always MOVES; sharing is the design"
        )
        assert all(t.clef_here is None for _, t in climbing), (
            "no clef events on a migration (the bar-16 REJECT)"
        )
        assert all(t.voice_number == 2 for _, t in climbing), (
            "the migrant takes the staff's second engraving voice"
        )
        assert {t.stem for _, t in climbing} <= {"up", "down"}, (
            "shared-staff stems stay directional (opposition rules cover "
            "the exact directions)"
        )
