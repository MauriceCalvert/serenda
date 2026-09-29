"""A2 stem and A3 beam fixtures (S11.1-11.2; split from
notation_layout_test for M008)."""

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
        high_scoring = formed(a_scoring(assignments={
            0: a_instrument(name="rh", body="harpsichord"),
            1: a_instrument(name="rh2", body="harpsichord"),
        }), formation="keyboard_2")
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

    def check_beamed_run_crossing_inner_voice_opposes_by_number(self) -> None:
        # finding 0154: a beamed sixteenth run (v0) and a sustained inner voice
        # (v1) share ONE staff and the run CROSSES it -- v0 starts at C4 BELOW
        # v1's E4, then rises to E5 ABOVE v1's A3. A beam is one stem direction,
        # so per-onset physical position is self-contradictory (v1 higher at
        # onset 0, v0 higher at onset 1/4). The run and the voice it crosses must
        # oppose by engraving voice number instead: the run (voice 1) stems up
        # throughout, the inner voice (voice 2) down -- and check_layout accepts
        # it (it rejected the old 'both stem down' at onset 1/4).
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
        stream, _, tags, _ = _resolve(notes, scoring=high_scoring, total_bars=1)
        by_key = {
            (n.voice, n.onset): t.stem
            for n, t in zip(stream, tags) if not n.is_rest
        }
        assert by_key[(0, _f(0))] == "up" and by_key[(0, _f(1, 4))] == "up", (
            "the beamed run is engraving voice 1: it stems up across the crossing"
        )
        assert by_key[(1, _f(0))] == "down" and by_key[(1, _f(1, 4))] == "down", (
            "the inner voice it crosses (engraving voice 2) stems down throughout"
        )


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


class Check38BeamsAsSimpleTriple:
    """#0476, settled 2026-09-21: 3/8 is SIMPLE TRIPLE, so the notation beat is the EIGHTH.
    The beam tables are untouched by that (one primary group from the barline, no within-bar
    sixteenth break), but group construction reads the beat from `rhythm_split`, so the rest
    a beam may bridge shrinks from the whole bar to one eighth -- 3/4's behaviour halved."""

    def check_a_contiguous_run_still_beams_across_the_whole_bar(self) -> None:
        """POSITIVE: the primary span is still the bar, so six contiguous sixteenths are ONE
        group. A beat that narrowed the GROUPS as well as the rest-bridge would split this."""
        notes = _sixteenths(0, _f(0), 6, _HIGH, _HIGH_DEG)
        stream, _, tags, _ = _resolve(notes, total_bars=1, metre=(3, 8))
        groups = {t.beam_group for n, t in zip(stream, tags) if not n.is_rest}
        assert groups == {0}, f"3/8 beams one group from the barline, got {groups}"

    def check_a_rest_crossing_the_eighth_breaks_the_beam(self) -> None:
        """THE REJECT FIXTURE. Two sixteenths separated by a rest that crosses the eighth
        boundary must NOT beam together. Under the retired compound reading the 3/8 bar was
        ONE beat, so the bridge spanned the whole bar and these two were beamed."""
        notes = [
            a_note(pitch=72, onset=_f(0), duration=_f(1, 16), voice=0, degree=1),
            a_note(pitch=74, onset=_f(1, 8), duration=_f(1, 16), voice=0, degree=2),
        ]
        stream, _, tags, _ = _resolve(notes, total_bars=1, metre=(3, 8))
        groups = [t.beam_group for n, t in zip(stream, tags) if not n.is_rest]
        assert groups == [None, None], (
            f"a beam bridged the eighth over a rest in 3/8: {groups}")
