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

    def check_occupied_destination_takes_clef_change(self) -> None:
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
            "an occupied destination staff forces a clef change, not a pile-up"
        )
        assert climbing[0][1].clef_here == "treble"


class CheckStems:
    def check_solo_stems_by_middle_line(self) -> None:
        notes = [
            a_note(pitch=79, onset=_f(0), duration=_f(1, 4), voice=0, degree=5),
            a_note(pitch=67, onset=_f(1, 4), duration=_f(1, 4), voice=0, degree=5),
        ]
        stream, _, tags, _ = _resolve(notes)
        sounding = [t.stem for n, t in zip(stream, tags) if not n.is_rest and n.voice == 0]
        assert sounding == ["down", "up"]

    def check_crossing_opposes_by_physical_position(self) -> None:
        # Two voices native to ONE staff; the 'lower' voice crosses above.
        high_scoring = a_scoring(assignments={
            0: a_instrument(name="rh", body="harpsichord"),
            1: a_instrument(name="rh2", body="harpsichord"),
        }, preferences={0: "high", 1: "high"})
        notes = [
            a_note(pitch=72, onset=_f(0), duration=_f(1, 4), voice=0, degree=1),
            a_note(pitch=67, onset=_f(0), duration=_f(1, 4), voice=1, degree=5),
            a_note(pitch=72, onset=_f(1, 4), duration=_f(1, 4), voice=0, degree=1),
            a_note(pitch=76, onset=_f(1, 4), duration=_f(1, 4), voice=1, degree=3),
        ]
        stream, _, tags, _ = _resolve(notes, scoring=high_scoring, total_bars=1)
        by_key = {
            (n.voice, n.onset): t.stem
            for n, t in zip(stream, tags) if not n.is_rest
        }
        assert by_key[(0, _f(0))] == "up" and by_key[(1, _f(0))] == "down"
        assert by_key[(0, _f(1, 4))] == "down" and by_key[(1, _f(1, 4))] == "up", (
            "the crossing voice is physically higher: stems read register, "
            "not identity"
        )

    def check_whole_note_has_no_stem(self) -> None:
        notes = [a_note(pitch=72, duration=_f(1), voice=0, degree=1)]
        stream, _, tags, _ = _resolve(notes, total_bars=1)
        [t] = [t for n, t in zip(stream, tags) if not n.is_rest]
        assert t.stem == "none"


class CheckBeams:
    def check_half_bar_primary_with_per_beat_secondary(self) -> None:
        stream, _, tags, _ = _resolve(_two_voice_bar())
        v0 = [(n, t) for n, t in zip(stream, tags) if n.voice == 0 and not n.is_rest]
        groups = {t.beam_group for _, t in v0}
        assert len(groups) == 2, f"4/4 sixteenths beam in TWO half-bar groups, got {len(groups)}"
        first = [t for n, t in v0 if n.onset < _f(1, 2)]
        roles1 = [next(bl.role for bl in t.beam_levels if bl.level == 1) for t in first]
        assert roles1 == ["begin"] + ["continue"] * 6 + ["end"]
        roles2 = [next(bl.role for bl in t.beam_levels if bl.level == 2) for t in first]
        assert roles2 == ["begin", "continue", "continue", "end"] * 2, (
            "the sixteenth beam must break at each beat inside the half-bar"
        )

    def check_lone_beamable_note_is_unbeamed(self) -> None:
        notes = [
            a_note(pitch=72, onset=_f(0), duration=_f(1, 4), voice=0, degree=1),
            a_note(pitch=74, onset=_f(1, 4), duration=_f(1, 8), voice=0, degree=2),
            a_note(pitch=76, onset=_f(1, 2), duration=_f(1, 4), voice=0, degree=3),
        ]
        stream, _, tags, _ = _resolve(notes, total_bars=1)
        eighth = [t for n, t in zip(stream, tags) if not n.is_rest and n.duration == _f(1, 8)]
        assert eighth[0].beam_group is None and eighth[0].beam_levels == ()

    def check_beamlet_hooks_point_into_their_beat(self) -> None:
        notes = [
            a_note(pitch=72, onset=_f(0), duration=_f(3, 16), voice=0, degree=1),
            a_note(pitch=74, onset=_f(3, 16), duration=_f(1, 16), voice=0, degree=2),
            a_note(pitch=76, onset=_f(1, 4), duration=_f(1, 16), voice=0, degree=3),
            a_note(pitch=77, onset=_f(5, 16), duration=_f(3, 16), voice=0, degree=4),
        ]
        stream, _, tags, _ = _resolve(notes, total_bars=1)
        v0 = [(n, t) for n, t in zip(stream, tags) if not n.is_rest]
        hooks = {
            n.onset: next((bl.role for bl in t.beam_levels if bl.level == 2), None)
            for n, t in v0
        }
        assert hooks[_f(3, 16)] == "backward-hook"
        assert hooks[_f(1, 4)] == "forward-hook"

    def check_rest_within_beat_does_not_break_the_beam(self) -> None:
        notes = [
            a_note(pitch=72, onset=_f(0), duration=_f(1, 16), voice=0, degree=1),
            a_note(pitch=74, onset=_f(1, 8), duration=_f(1, 16), voice=0, degree=2),
            a_note(pitch=76, onset=_f(3, 16), duration=_f(1, 16), voice=0, degree=3),
        ]
        stream, _, tags, _ = _resolve(notes, total_bars=1)
        groups = {
            t.beam_group for n, t in zip(stream, tags)
            if not n.is_rest and n.voice == 0
        }
        assert len(groups) == 1 and None not in groups

    def check_cross_staff_group_flagged_with_quantised_positions(self) -> None:
        # A half-bar group whose tail has migrated: staves differ inside one beam.
        notes = _sixteenths(1, _f(0), 4, _LOW, _LOW_DEG)
        notes += _sixteenths(1, _f(1, 4), 12, [64, 65, 67, 69, 71, 69, 67, 65],
                             [3, 4, 5, 6, 7, 6, 5, 4])
        stream, header, tags, config = _resolve(notes)
        crossed = [t for n, t in zip(stream, tags)
                   if not n.is_rest and n.onset < _f(1, 2) and t.beam_group is not None]
        staves = {t.staff_index for t in crossed}
        if len(staves) > 1:
            assert all(t.cross_staff for t in crossed)
            assert all(t.beam_positions is not None for t in crossed)


class CheckAccidentals:
    def check_printed_once_then_suppressed_within_bar(self) -> None:
        notes = [
            a_note(pitch=66, onset=_f(0), duration=_f(1, 4), voice=0, degree=4),
            a_note(pitch=66, onset=_f(1, 4), duration=_f(1, 4), voice=0, degree=4),
        ]
        stream, _, tags, _ = _resolve(notes, total_bars=1)
        glyphs = [t.accidental for n, t in zip(stream, tags) if not n.is_rest]
        assert glyphs == ["sharp", None]

    def check_barline_resets_state(self) -> None:
        notes = [
            a_note(pitch=66, onset=_f(0), duration=_f(1, 4), voice=0, degree=4),
            a_note(pitch=66, onset=_f(1), duration=_f(1, 4), voice=0, degree=4),
        ]
        stream, _, tags, _ = _resolve(notes)
        glyphs = [t.accidental for n, t in zip(stream, tags) if not n.is_rest]
        assert glyphs == ["sharp", "sharp"]

    def check_cross_barline_tie_carries_the_accidental(self) -> None:
        notes = [a_note(pitch=66, onset=_f(3, 4), duration=_f(1, 2), voice=0, degree=4)]
        stream, _, tags, _ = _resolve(notes)
        pieces = [(n, t) for n, t in zip(stream, tags) if not n.is_rest]
        assert pieces[0][1].accidental == "sharp"
        assert pieces[1][1].accidental is None, "the tie carries the glyph"

    def check_natural_cancellation_prints(self) -> None:
        notes = [
            a_note(pitch=66, onset=_f(0), duration=_f(1, 4), voice=0, degree=4),
            a_note(pitch=65, onset=_f(1, 4), duration=_f(1, 4), voice=0, degree=4),
        ]
        stream, _, tags, _ = _resolve(notes, total_bars=1)
        glyphs = [t.accidental for n, t in zip(stream, tags) if not n.is_rest]
        assert glyphs == ["sharp", "natural"]

    def check_other_octave_gets_courtesy(self) -> None:
        notes = [
            a_note(pitch=66, onset=_f(0), duration=_f(1, 4), voice=0, degree=4),
            a_note(pitch=77, onset=_f(1, 4), duration=_f(1, 4), voice=0, degree=4),
        ]
        stream, _, tags, _ = _resolve(notes, total_bars=1)
        sounding = [(n, t) for n, t in zip(stream, tags) if not n.is_rest]
        assert sounding[1][1].accidental == "natural" and sounding[1][1].courtesy

    def check_cross_relation_preserved_with_courtesy(self) -> None:
        notes = [
            a_note(pitch=66, onset=_f(0), duration=_f(1, 4), voice=0, degree=4),
            a_note(pitch=53, onset=_f(1, 4), duration=_f(1, 4), voice=1, degree=4),
        ]
        stream, _, tags, _ = _resolve(notes, total_bars=1)
        v1 = [(n, t) for n, t in zip(stream, tags) if not n.is_rest and n.voice == 1]
        assert v1[0][1].accidental == "natural" and v1[0][1].courtesy, (
            "a deliberate cross-relation reads as intended, never suppressed"
        )

    def check_virgin_notes_carry_no_courtesy(self) -> None:
        stream, _, tags, _ = _resolve(_two_voice_bar())
        assert not any(t.courtesy for t in tags), "carpet-bombing is the other REJECT"


class CheckRejectFixtures:
    def _good(self):
        return _resolve(_two_voice_bar())

    def check_rejects_one_note_beam(self) -> None:
        stream, header, tags, config = self._good()
        i = next(k for k, t in enumerate(tags) if t.beam_group is not None)
        bad = list(tags)
        bad[i] = dataclasses.replace(tags[i], beam_group=999)
        with pytest.raises(AssertionError, match="one-note beam"):
            _check_layout(notes=stream, tags=tuple(bad), header=header, config=config)

    def check_rejects_beat_straddling_beam(self) -> None:
        stream, header, tags, config = self._good()
        v0 = [k for k, (n, t) in enumerate(zip(stream, tags))
              if n.voice == 0 and not n.is_rest]
        bad = list(tags)
        for k in v0:
            bad[k] = dataclasses.replace(tags[k], beam_group=1000)
        with pytest.raises(AssertionError, match="straddling"):
            _check_layout(notes=stream, tags=tuple(bad), header=header, config=config)

    def check_rejects_per_beat_overbeaming(self) -> None:
        stream, header, tags, config = self._good()
        bad = list(tags)
        gid = 2000
        for k, (n, t) in enumerate(zip(stream, tags)):
            if n.voice == 0 and not n.is_rest:
                gid = 2000 + int(n.onset // _f(1, 4))
                bad[k] = dataclasses.replace(t, beam_group=gid)
        with pytest.raises(AssertionError, match="over-beaming"):
            _check_layout(notes=stream, tags=tuple(bad), header=header, config=config)

    def check_rejects_shared_staff_stems_same_direction(self) -> None:
        high_scoring = a_scoring(assignments={
            0: a_instrument(name="rh", body="harpsichord"),
            1: a_instrument(name="rh2", body="harpsichord"),
        }, preferences={0: "high", 1: "high"})
        notes = [
            a_note(pitch=72, onset=_f(0), duration=_f(1, 4), voice=0, degree=1),
            a_note(pitch=67, onset=_f(0), duration=_f(1, 4), voice=1, degree=5),
        ]
        stream, header, tags, config = _resolve(notes, scoring=high_scoring, total_bars=1)
        bad = [
            dataclasses.replace(t, stem="up") if not n.is_rest else t
            for n, t in zip(stream, tags)
        ]
        with pytest.raises(AssertionError, match="both stem"):
            _check_layout(notes=stream, tags=tuple(bad), header=header, config=config)

    def check_rejects_suppressed_cross_relation_glyph(self) -> None:
        notes = [
            a_note(pitch=66, onset=_f(0), duration=_f(1, 4), voice=0, degree=4),
            a_note(pitch=66, onset=_f(1, 4), duration=_f(1, 4), voice=1, degree=4),
        ]
        stream, header, tags, config = _resolve(notes, total_bars=1)
        bad = [
            dataclasses.replace(t, accidental=None, courtesy=False)
            if n.voice == 1 and not n.is_rest else t
            for n, t in zip(stream, tags)
        ]
        with pytest.raises(AssertionError, match="cross-relation|suppressed"):
            _check_layout(notes=stream, tags=tuple(bad), header=header, config=config)

    def check_rejects_twice_printed_accidental(self) -> None:
        notes = [
            a_note(pitch=66, onset=_f(0), duration=_f(1, 4), voice=0, degree=4),
            a_note(pitch=66, onset=_f(1, 4), duration=_f(1, 4), voice=0, degree=4),
        ]
        stream, header, tags, config = _resolve(notes, total_bars=1)
        bad = [
            dataclasses.replace(t, accidental="sharp")
            if not n.is_rest and n.voice == 0 else t
            for n, t in zip(stream, tags)
        ]
        with pytest.raises(AssertionError, match="twice-printed"):
            _check_layout(notes=stream, tags=tuple(bad), header=header, config=config)

    def check_rejects_carpet_bombed_courtesy(self) -> None:
        stream, header, tags, config = self._good()
        i = next(k for k, (n, t) in enumerate(zip(stream, tags))
                 if not n.is_rest and t.accidental is None and not n.tie_stop)
        bad = list(tags)
        bad[i] = dataclasses.replace(tags[i], accidental="natural", courtesy=True)
        with pytest.raises(AssertionError, match="carpet"):
            _check_layout(notes=stream, tags=tuple(bad), header=header, config=config)

    def check_rejects_ungrouped_chord(self) -> None:
        notes = [
            a_note(pitch=60, onset=_f(0), duration=_f(1, 4), voice=0, degree=1),
            a_note(pitch=64, onset=_f(0), duration=_f(1, 4), voice=0, degree=3),
        ]
        stream, header, tags, config = _resolve(notes, total_bars=1)
        bad = [dataclasses.replace(t, chord_head=False, chord_member=False) for t in tags]
        with pytest.raises(AssertionError, match="ungrouped same-voice chord"):
            _check_layout(notes=stream, tags=tuple(bad), header=header, config=config)

    def check_rejects_flicker_staff(self) -> None:
        notes = [
            a_note(pitch=48, onset=_f(0), duration=_f(1, 4), voice=1, degree=1),
            a_note(pitch=64, onset=_f(1, 4), duration=_f(1, 4), voice=1, degree=3),
            a_note(pitch=48, onset=_f(1, 2), duration=_f(1, 4), voice=1, degree=1),
        ]
        stream, header, tags, config = _resolve(notes)
        bad = [
            dataclasses.replace(t, staff_index=1)
            if not n.is_rest and n.midi == 64 else t
            for n, t in zip(stream, tags)
        ]
        with pytest.raises(AssertionError, match="flicker"):
            _check_layout(notes=stream, tags=tuple(bad), header=header, config=config)

    def check_rejects_length_mismatch(self) -> None:
        stream, header, tags, config = self._good()
        with pytest.raises(AssertionError, match="length mismatch"):
            _check_layout(notes=stream, tags=tags[:-1], header=header, config=config)


class CheckDeterminism:
    def check_same_input_same_tags_twice(self) -> None:
        a = _resolve(_two_voice_bar())
        b = _resolve(_two_voice_bar())
        assert a[2] == b[2]

    def check_inputs_not_mutated(self) -> None:
        notes = _two_voice_bar()
        snapshot = list(notes)
        _resolve(list(notes))
        assert notes == snapshot
