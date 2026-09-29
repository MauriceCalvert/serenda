"""check_layout REJECT fixtures (S11.1; split from notation_layout_test
for M008)."""

import dataclasses

from fractions import Fraction

import pytest

from common.testing.dto_builders import a_brief, a_grid, a_instrument, a_note, a_scoring, a_slot
from tests.formed_scoring import formed
from tests.notation_layout_test import (
    _HIGH,
    _HIGH_DEG,
    _LOW,
    _LOW_DEG,
    _resolve,
    _sixteenths,
    _two_voice_bar,
)

_f = Fraction


from output.layout_check import check_layout as _check_layout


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
        high_scoring = formed(a_scoring(assignments={
            0: a_instrument(name="rh", body="harpsichord"),
            1: a_instrument(name="rh2", body="harpsichord"),
        }), formation="keyboard_2")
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

    def check_rejects_beamed_shared_staff_same_direction(self) -> None:
        # finding 0154 relaxes the higher-stems-up assert for a beamed crossing,
        # but OPPOSITION stays mandatory even with a beam present: two shared-
        # staff voices at one onset must never carry the same stem, beam or not.
        # Same run-crosses-inner-voice geometry as the passing fixture, stems
        # forced all-up -> the beamed run and the inner voice collide at 1/4.
        high_scoring = formed(a_scoring(assignments={
            0: a_instrument(name="rh", body="harpsichord"),
            1: a_instrument(name="rh2", body="harpsichord"),
        }), formation="keyboard_2")
        notes = _sixteenths(0, _f(0), 8, [60, 64, 69, 76, 69, 65, 62, 65],
                            [1, 3, 6, 3, 6, 4, 2, 4])
        notes += [
            a_note(pitch=64, onset=_f(0), duration=_f(1, 4), voice=1, degree=3),
            a_note(pitch=57, onset=_f(1, 4), duration=_f(1, 4), voice=1, degree=6),
        ]
        stream, header, tags, config = _resolve(
            notes, scoring=high_scoring, total_bars=1, validate=False)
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
