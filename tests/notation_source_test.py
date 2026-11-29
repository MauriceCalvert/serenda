"""build_score_source fixtures (notation_output.md S2, S11.5; rung 1)."""

from fractions import Fraction

import pytest

from output.score_source import _GRID as ENGRAVING_GRID
from common.testing.dto_builders import a_brief, a_grid, a_note, a_scoring, a_slot
from output.score_source import build_score_source
from output.score_types import NotatedNote

_f = Fraction


def _wide_grid():
    return a_grid(slots=(a_slot(start=_f(0), end=_f(64)),))


def _build(notes, *, total_bars=4, metre=(4, 4), anacrusis=_f(0), span_marks=()):
    return build_score_source(
        notes=notes, grid=_wide_grid(),
        brief=a_brief(metre=metre), scoring=a_scoring(),
        total_bars=total_bars, tempo_bpm=96,
        span_marks=span_marks, anacrusis=anacrusis,
    )


def _sounding(stream):
    return [n for n in stream if not n.is_rest]


class CheckUnits:
    def check_whole_note_units_pass_through_unconverted(self) -> None:
        # Units are ALREADY whole notes tree-wide; a metre-factor conversion
        # here would shrink a quarter to 1/16 of a whole (the off-by-metre
        # REJECT this replaces).
        stream, header = _build([a_note(onset=_f(0), duration=_f(1, 4))])
        [note] = _sounding(stream)
        assert (note.onset, note.duration, note.bar) == (_f(0), _f(1, 4), 1)
        assert header.metre == (4, 4)

    def check_off_grid_duration_asserts(self) -> None:
        # The grid is the ENGRAVING grid (`output.score_source._GRID`, 1/64 for written-out 64th ornaments), read
        # here rather than spelled: this test asserted "1/16", then `LEGAL_GRID` (1/32), and went stale silently
        # each time the engraving grid moved. 1/24 is off every one of them, so the fixture it rejects is unchanged.
        with pytest.raises(AssertionError, match=f"off the {ENGRAVING_GRID} composition"):
            _build([a_note(duration=_f(1, 24))])

    def check_note_past_piece_end_asserts(self) -> None:
        with pytest.raises(AssertionError, match="runs past the piece end"):
            _build([a_note(onset=_f(4) - _f(1, 8), duration=_f(1, 4))])


class CheckTieSplitting:
    def check_cross_barline_tie(self) -> None:
        stream, _ = _build([a_note(onset=_f(3, 4), duration=_f(1, 2))])
        pieces = _sounding(stream)
        assert [(p.onset, p.duration, p.bar) for p in pieces] == [
            (_f(3, 4), _f(1, 4), 1), (_f(1), _f(1, 4), 2),
        ]
        assert (pieces[0].tie_start, pieces[0].tie_stop) == (True, False)
        assert (pieces[1].tie_start, pieces[1].tie_stop) == (False, True)

    def check_beat_revealing_split_inside_bar(self) -> None:
        # The S7 worked example, end to end: and-of-1 through beat 3.
        stream, _ = _build([a_note(onset=_f(1, 8), duration=_f(5, 8))])
        pieces = _sounding(stream)
        assert [p.duration for p in pieces] == [_f(1, 8), _f(1, 4), _f(1, 4)]
        assert [p.tie_start for p in pieces] == [True, True, False]
        assert [p.tie_stop for p in pieces] == [False, True, True]
        assert all(p.midi == pieces[0].midi for p in pieces)

    def check_attacked_syncopated_half_survives(self) -> None:
        stream, _ = _build([a_note(onset=_f(1, 4), duration=_f(1, 2))])
        [piece] = _sounding(stream)
        assert not piece.tie_start and not piece.tie_stop


class CheckRestFill:
    def check_bar_coverage_is_exact_per_voice(self) -> None:
        stream, header = _build([
            a_note(onset=_f(0), duration=_f(1, 4)),
            a_note(onset=_f(1, 2), duration=_f(1, 4), pitch=64, degree=3),
        ])
        for voice in (0, 1):
            for bar in range(1, header.total_bars + 1):
                covered = sum(
                    n.duration for n in stream if n.voice == voice and n.bar == bar
                )
                assert covered == _f(1), (
                    f"voice {voice} bar {bar} covers {covered}, not a full bar"
                )

    def check_silent_voice_gets_one_whole_bar_rest_per_bar(self) -> None:
        stream, header = _build([a_note(onset=_f(0), duration=_f(1, 4))])
        v1 = [n for n in stream if n.voice == 1]
        assert len(v1) == header.total_bars
        assert all(n.is_rest and n.duration == _f(1) for n in v1)

    def check_partial_gap_is_beat_revealing(self) -> None:
        stream, _ = _build([a_note(onset=_f(0), duration=_f(1, 4))], total_bars=1)
        v0_rests = [n for n in stream if n.voice == 0 and n.is_rest]
        assert [r.duration for r in v0_rests] == [_f(1, 4), _f(1, 2)]


class CheckChordsAndOverlaps:
    def check_same_voice_chord_members_stay_aligned(self) -> None:
        stream, _ = _build([
            a_note(pitch=60, degree=1), a_note(pitch=64, degree=3),
        ])
        chord = _sounding(stream)
        assert [(n.onset, n.duration) for n in chord] == [(_f(0), _f(1, 4))] * 2
        assert [n.midi for n in chord] == [60, 64]

    def check_partial_same_voice_overlap_asserts(self) -> None:
        with pytest.raises(AssertionError, match="overlap"):
            _build([
                a_note(onset=_f(0), duration=_f(1, 2)),
                a_note(onset=_f(1, 4), duration=_f(1, 2), pitch=64, degree=3),
            ])


class CheckHeaderAndDeterminism:
    def check_header_key_region_covers_piece(self) -> None:
        _, header = _build([a_note()])
        assert header.key_at_bar(1) == "C"
        assert header.key_at_bar(header.total_bars) == "C"

    def check_deterministic_and_input_unmutated(self) -> None:
        notes = [a_note(onset=_f(1, 8), duration=_f(5, 8))]
        snapshot = list(notes)
        first = _build(list(notes))
        second = _build(list(notes))
        assert first == second
        assert notes == snapshot

    def check_rest_sentinel_is_enforced(self) -> None:
        with pytest.raises(AssertionError, match="sentinel"):
            NotatedNote(
                onset=_f(0), duration=_f(1, 4), bar=1, voice=0, is_rest=True,
                midi=60, letter="C", alter=0, octave=4,
                tie_start=False, tie_stop=False,
            )

    def check_pitch_invariant_is_enforced(self) -> None:
        with pytest.raises(AssertionError, match="never changes the pitch"):
            NotatedNote(
                onset=_f(0), duration=_f(1, 4), bar=1, voice=0, is_rest=False,
                midi=61, letter="C", alter=0, octave=4,
                tie_start=False, tie_stop=False, degree=1,
            )
