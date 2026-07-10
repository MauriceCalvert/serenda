"""A5 accidental/courtesy fixtures + resolver determinism (S11.1, S11.3;
split from notation_layout_test for M008)."""

from fractions import Fraction

import pytest

from common.testing.dto_builders import a_brief, a_grid, a_instrument, a_note, a_scoring, a_slot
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

    def check_other_octave_gets_no_courtesy_l027(self) -> None:
        """L027: the other-octave recurrence (T1, once a courtesy trigger) now
        prints NO cautionary glyph -- courtesy accidentals are forbidden."""
        notes = [
            a_note(pitch=66, onset=_f(0), duration=_f(1, 4), voice=0, degree=4),
            a_note(pitch=77, onset=_f(1, 4), duration=_f(1, 4), voice=0, degree=4),
        ]
        stream, _, tags, _ = _resolve(notes, total_bars=1)
        assert not any(t.courtesy for t in tags), "L027: no courtesy accidentals"

    def check_cross_relation_gets_no_courtesy_l027(self) -> None:
        """L027: a deliberate cross-relation (T3, once a courtesy trigger) reads
        without a cautionary glyph -- the operator ruled courtesies out (2026-07-10)."""
        notes = [
            a_note(pitch=66, onset=_f(0), duration=_f(1, 4), voice=0, degree=4),
            a_note(pitch=53, onset=_f(1, 4), duration=_f(1, 4), voice=1, degree=4),
        ]
        stream, _, tags, _ = _resolve(notes, total_bars=1)
        assert not any(t.courtesy for t in tags), (
            "L027: no courtesy even for a cross-relation"
        )

    def check_courtesy_tag_is_rejected_l027(self) -> None:
        """The reject fixture L027's checker must catch: a clean stream passes,
        one carrying a courtesy tag is rejected (a validator that never fails
        proves nothing)."""
        from dataclasses import replace

        from output.layout_check_rules import check_no_courtesy
        from output.layout_types import LayoutTag
        clean = LayoutTag(
            staff_index=1, stem="up", voice_number=1, beam_group=None,
            beam_levels=(), cross_staff=False, clef_here=None,
            accidental="natural", courtesy=False, chord_head=False, chord_member=False)
        check_no_courtesy(tags=(clean,))   # a required glyph, no cautionary -> passes
        with pytest.raises(AssertionError):
            check_no_courtesy(tags=(replace(clean, courtesy=True),))

    def check_virgin_notes_carry_no_courtesy(self) -> None:
        stream, _, tags, _ = _resolve(_two_voice_bar())
        assert not any(t.courtesy for t in tags), "carpet-bombing is the other REJECT"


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
