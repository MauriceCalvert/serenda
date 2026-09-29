"""Reject/accept fixtures for the REPEAT-RUN law of an unaccompanied bowed line (#0491).

E007: a checker that never fails proves nothing, so every clause here ships the surface it must
refuse beside the one it must pass. The law is `checker.piece_checker_repeat_runs`: a pitch sounds
three or more times running only on an OPEN STRING (6 of 6 in BWV 1007/1008/1009, 0 of 2283 onsets
on a stopped one), never more than three (0 of 2283), and a run of two is a SEAM event (11 of 13).

The discriminator the fixtures turn on is the STRING, not the length: `_OPEN` is the cello's own
open-string map as `data/instruments/cello.yaml` declares it, and the same three-run passes on 57
and fails on 55.

The law reads the NOTES, chords intact (V1 step 3, `violin_prelude.md` S11.8): BWV 1008/1 bars 59-62,
four chords over the stopped A2, is Bach's and passes; the same A2s sounded as single notes fail.
"""
from fractions import Fraction

import pytest

from functools import partial

from checker import piece_checker
from checker.pair_scope import PAIR_DEFAULT
# The checker on the scoring-free pair input (checker.pair_scope): these fixtures carry no scoring. Aliased:
# pytest collects check_* names.
_check_piece = partial(piece_checker.check_piece, pairs=PAIR_DEFAULT)
from checker.piece_checker_repeat_runs import check_repeat_runs as _repeat_law
from checker.piece_checker_repeat_runs import repeat_runs
from common.constants import PIECE_ERROR_KINDS, PIECE_FAULT_KINDS, PIECE_WARNING_KINDS
from common.domain import Note
from tests import repetition_pedal_fixtures as fx

_METRE: tuple[int, int] = (4, 4)      # beat_length 1/4; a beat holds four sixteenths
_SIXTEENTH: Fraction = Fraction(1, 16)
_OPEN: frozenset[int] = frozenset({36, 43, 50, 57})   # C2 G2 D3 A3, the cello's own
_A3, _G3 = 57, 55                     # an open string and a stopped pitch a minor third under it


def _line(*, pitches: list[int], start: Fraction = Fraction(0)) -> list[Note]:
    """One sixteenth per pitch from *start*, all in voice 0 -- an unaccompanied line."""
    return [Note(pitch=p, onset=start + i * _SIXTEENTH, duration=_SIXTEENTH, voice=0, degree=1,
                 local_key="C", ornament=None)
            for i, p in enumerate(pitches)]


def _faults(*, pitches: list[int], start: Fraction = Fraction(0),
            opens: frozenset[int] = _OPEN) -> list:
    return _repeat_law(notes=_line(pitches=pitches, start=start), metre=_METRE,
                       open_strings={0: opens})


def _kinds(faults: list) -> list[str]:
    return sorted(f.kind for f in faults)


def check_the_kinds_are_registered_at_the_tiers_the_evidence_supports() -> None:
    """The two clauses are tiered by how categorical they are: 0 of 2283 gates, 11 of 13 steers."""
    assert {"dead_repeat", "unseated_repeat"} <= PIECE_FAULT_KINDS
    assert "dead_repeat" in PIECE_ERROR_KINDS and "dead_repeat" not in PIECE_WARNING_KINDS
    assert "unseated_repeat" in PIECE_WARNING_KINDS and "unseated_repeat" not in PIECE_ERROR_KINDS


def check_a_stopped_three_run_is_refused() -> None:
    """MUST REJECT the SPINE: three onsets on a stopped pitch -- 0 of 2283 in the family."""
    faults = _faults(pitches=[60, _G3, _G3, _G3, 60])
    assert [f.kind for f in faults] == ["dead_repeat"], f"a stopped three-run must fail, got {faults}"
    assert "STOPPED" in faults[0].detail and str(_G3) in faults[0].detail


def check_the_same_three_run_on_an_open_string_is_admitted() -> None:
    """MUST NOT REJECT: the identical run on the open A is Bach's own bariolage, 6 of 6.

    This is the fixture that makes the law the finding's and not a length rule: only the string
    differs from the one above."""
    assert _faults(pitches=[60, _A3, _A3, _A3, 60]) == []


def check_a_four_run_on_an_open_string_is_refused() -> None:
    """MUST REJECT the second clause: the spec family sounds no pitch four times running, open or
    not (0 of 2283). The wider family's bariolage reaches five and is the envelope, not the rule."""
    faults = _faults(pitches=[60, _A3, _A3, _A3, _A3, 60])
    assert [f.kind for f in faults] == ["dead_repeat"], f"a four-run must fail, got {faults}"
    assert "an open string" in faults[0].detail


def check_a_run_of_two_inside_one_beat_warns() -> None:
    """MUST REJECT (warning): the SEAM clause -- only 2 of the family's 13 runs of two sit inside a
    beat. Sixteenths 2 and 3 of beat 1 are one beat apart from nothing."""
    faults = _faults(pitches=[60, _G3, _G3, 62])
    assert _kinds(faults) == ["unseated_repeat"], f"a within-beat repeat must warn, got {faults}"


def check_a_run_of_two_across_a_beat_is_clean() -> None:
    """MUST NOT REJECT: the same two onsets straddling the beat line -- 11 of 13 of Bach's do."""
    assert _faults(pitches=[60, 62, 64, _G3, _G3, 62]) == []


def check_the_links_inside_a_licit_bariolage_are_not_read_for_the_seam() -> None:
    """MUST NOT REJECT: an open-string three-run inside one beat. Its links are a figure, not seam
    events, and the 11 of 13 was measured over the runs of TWO alone."""
    assert _faults(pitches=[_A3, _A3, _A3, 62]) == []


def check_a_sonority_breaks_the_run_it_would_join() -> None:
    """MUST NOT REJECT: an onset sounding two pitches is a chord, not a restatement -- the solo
    line's final sonority must not read as a repeat of the note before it."""
    notes = _line(pitches=[_G3, _G3]) + [
        Note(pitch=_G3, onset=2 * _SIXTEENTH, duration=_SIXTEENTH, voice=0, degree=1,
             local_key="C", ornament=None),
        Note(pitch=64, onset=2 * _SIXTEENTH, duration=_SIXTEENTH, voice=0, degree=3,
             local_key="C", ornament=None)]
    found = repeat_runs(notes=notes, voice=0)
    assert [one.length for one in found] == [2], f"the chord must end the run, got {found}"


@pytest.mark.parametrize("opens", [frozenset(), None])
def check_a_body_with_no_open_strings_is_silent(opens) -> None:
    """MUST NOT REJECT: a keyboard or a wind has no open string, so the law does not reach it --
    silent, never exempt. `None` is the partial fixture that was told nothing at all."""
    strings = None if opens is None else {0: opens}
    assert _repeat_law(notes=_line(pitches=[_G3] * 5), metre=_METRE,
                       open_strings=strings) == []


def check_an_accompanied_bowed_line_is_out_of_scope() -> None:
    """MUST NOT REJECT: the law's population is the UNACCOMPANIED prelude. Continuo repeats a bass
    note freely and nothing has measured that, so a second voice puts the piece outside it."""
    other = [Note(pitch=48, onset=Fraction(0), duration=Fraction(1, 4), voice=1, degree=1,
                  local_key="C", ornament=None)]
    assert _repeat_law(notes=_line(pitches=[_G3] * 5) + other, metre=_METRE,
                       open_strings={0: _OPEN, 1: _OPEN}) == []


_CHORDS_OVER_A2 = fx.passage(text=fx.BWV1008_1_BARS_57_62, metre=fx.THREE_FOUR)


def _dead(notes: list[Note]) -> list[int]:
    """The 1-based bars `check_piece` reports a `dead_repeat` in, on the cello's own strings."""
    return [int(f.onset // Fraction(3, 4)) + 1
            for f in _check_piece(notes=notes, metre=fx.THREE_FOUR, voice_ranges={0: (36, 76)},
                                  open_strings={0: _OPEN})
            if f.kind == "dead_repeat"]


def check_chords_over_a_stopped_pitch_are_not_a_run() -> None:
    """MUST NOT REJECT: BWV 1008/1 bars 59-62 are four chords whose lowest member is the stopped A2. Each
    onset sounds a chord, so no run exists -- read as the voice's chord HEADS it was a stopped four-run."""
    assert _dead(_CHORDS_OVER_A2) == []


def check_the_same_a2s_as_single_notes_are_a_dead_repeat() -> None:
    """MUST REJECT, the twin above: three single stopped A2s, no chord over them, are the dead repeat."""
    singles = [note for note in _CHORDS_OVER_A2
               if note.onset < Fraction(3, 2) or note.pitch == min(
                   other.pitch for other in _CHORDS_OVER_A2 if other.onset == note.onset)]
    assert _dead(singles[:-1]) == [3], f"three single stopped A2s must fail, got {_dead(singles[:-1])}"


def check_the_driver_tiers_the_two_kinds_apart() -> None:
    """Through the driver: the dead repeat is an ERROR that gates E010, the unseated one a WARNING.

    Falsifiable both ways -- a surface with neither returns neither kind."""
    notes = _line(pitches=[60, _G3, _G3, _G3, 62, 64, 65, 67])
    found = [f for f in _check_piece(notes=notes, metre=_METRE, voice_ranges={0: (36, 74)},
                                    open_strings={0: _OPEN})
             if f.kind in ("dead_repeat", "unseated_repeat")]
    assert [(f.kind, f.severity) for f in found] == [("dead_repeat", "error")], f"got {found}"
    clean = _line(pitches=[60, 62, 64, 65, 67, 69, 71, 72])
    assert [f for f in _check_piece(notes=clean, metre=_METRE, voice_ranges={0: (36, 74)},
                                   open_strings={0: _OPEN})
            if f.kind in ("dead_repeat", "unseated_repeat")] == []
