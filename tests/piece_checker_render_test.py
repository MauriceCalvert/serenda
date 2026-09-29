"""The checker's musician-facing rendering (operator complaint 2026-08-15).

The reject fixtures are the units the operator could not read: a whole-note offset,
a pitch class, a MIDI integer, an empty `voices=()`. Each check below states the
music and refuses the arithmetic.
"""

from fractions import Fraction

import pytest

from annotation.vocab import voice_full
from checker import piece_checker_render as render
from functools import partial

from checker import piece_checker
from checker.pair_scope import PAIR_DEFAULT, VoiceNames
# The checker on the scoring-free pair input (checker.pair_scope): these fixtures carry no scoring. Aliased:
# pytest collects check_* names.
_check_piece = partial(piece_checker.check_piece, pairs=PAIR_DEFAULT)
from checker.piece_checker_faults import PieceFault
from driver_reprise import _faults_to_trace
from common.domain import Note
from common.voice_layout import dense, from_present

_f = Fraction
_4_4: tuple[int, int] = (4, 4)
_6_8: tuple[int, int] = (6, 8)


def _ranked(count: int) -> VoiceNames:
    """The rank words of *count* dense voices: the scoring-free pair input's names (PAIR_DEFAULT)."""
    return PAIR_DEFAULT.names(present=range(count))


# --- a moment -------------------------------------------------------------


def check_a_downbeat_is_named_by_its_bar_alone() -> None:
    """1-BASED: offset 12 in 4/4 is bar 13, and a downbeat names no beat."""
    assert render.at(onset=_f(12), metre=_4_4) == "bar 13"
    assert render.at(onset=_f(0), metre=_4_4) == "bar 1"


def check_an_off_beat_moment_keeps_its_fraction() -> None:
    """REJECT FIXTURE: the trace's `%.0f` rounds beat 4.75 to 5 -- a beat a 4/4 bar
    does not have. The renderer prints what the onset is."""
    assert render.at(onset=_f(367, 16), metre=_4_4) == "bar 23 beat 4.75"
    assert render.at(onset=_f(1, 2), metre=_4_4) == "bar 1 beat 3"


def check_the_metre_decides_the_beat_not_the_quarter() -> None:
    """A beat is the metre's own denominator unit: in 6/8 the eighth is the beat, so
    the same onset that is beat 3 of 4/4 is beat 5 of 6/8."""
    assert render.at(onset=_f(1, 2), metre=_6_8) == "bar 1 beat 5"


# --- a span ---------------------------------------------------------------


def check_one_whole_bar_is_named_by_its_bar() -> None:
    """REJECT FIXTURE: `[12, 13)` is bar 13 -- the half-open interval is arithmetic,
    not music."""
    assert render.window(start=_f(12), end=_f(13), metre=_4_4) == "bar 13"


def check_several_whole_bars_are_a_bar_range() -> None:
    assert render.window(start=_f(12), end=_f(15), metre=_4_4) == "bars 13-15"


def check_a_part_bar_is_named_by_the_beats_it_REACHES() -> None:
    """The end is EXCLUSIVE, so [23, 47/2) reaches beats 1 and 2 and stops before
    beat 3. Naming it 'beats 1-3' would claim a beat the span never sounds in."""
    assert render.window(start=_f(23), end=_f(47, 2), metre=_4_4) == "bar 24 beats 1-2"


def check_a_span_shorter_than_a_beat_is_named_by_its_start() -> None:
    """Nothing to range over: a sixteenth-long slot is a moment."""
    assert render.window(start=_f(23), end=_f(23, 1) + _f(1, 16), metre=_4_4) == "bar 24"


def check_a_span_across_bars_off_the_downbeat_names_both_ends() -> None:
    """Neither end is a whole bar, so both are named -- and the far end is the last
    beat REACHED (the span ends before bar 2 beat 2, so it reaches bar 2)."""
    assert render.window(start=_f(1, 2), end=_f(5, 4), metre=_4_4) == (
        "bar 1 beat 3 to bar 2")


# --- pitches and voices ---------------------------------------------------


def check_pitch_classes_are_letters() -> None:
    """REJECT FIXTURE: `[2, 7, 11]` is D G B."""
    assert render.pcs(frozenset({2, 7, 11})) == "D G B"
    assert render.pcs(frozenset({11})) == "B"


def check_midi_integers_are_named_pitches() -> None:
    """REJECT FIXTURE: `83/59` is B5/B3 -- and 83 vs 59 hides that they are two Bs."""
    assert render.midi(83, 59) == "B5/B3"
    assert render.midi(60) == "C4"


def check_voices_are_named_parts() -> None:
    assert render.voices((0,), _ranked(2)) == "soprano"
    assert render.voices((0, 1), _ranked(2)) == "soprano and bass"


def check_a_textureless_fault_names_the_texture() -> None:
    """REJECT FIXTURE: the two harmony rules read every voice at once and reported
    that as `voices=()`, which names nothing. The phrase follows the report's count (S1.0 C19)."""
    assert render.voices((), _ranked(2)) == "both voices"
    assert render.voices((), _ranked(1)) == "the voice"
    assert render.voices((), _ranked(3)) == "every voice"


# --- the names from the layout (S1.0 C19, RQ6) --------------------------------------------


@pytest.mark.parametrize("count, names", [
    (1, ("soprano",)), (2, ("soprano", "bass")), (3, ("soprano", "alto", "bass")),
    (4, ("soprano", "alto", "tenor", "bass")),
], ids=["one", "two (HEAD's)", "three", "four"])
def check_a_voice_is_named_by_its_rank_in_the_layout(count: int, names: tuple[str, ...]) -> None:
    layout = dense(voice_count=count)
    assert tuple(voice_full(v, layout) for v in layout.present) == names


def check_a_sparse_layout_names_by_rank_not_index() -> None:
    assert (voice_full(0, from_present(indices=(0, 2))), voice_full(2, from_present(indices=(0, 2)))) == (
        "soprano", "bass")


def check_a_voice_the_layout_does_not_seat_is_refused() -> None:
    """Must-reject: HEAD printed `voice N` for any index outside its two-voice table."""
    with pytest.raises(AssertionError, match="not seated in the layout"):
        voice_full(2, dense(voice_count=2))


def check_past_four_voices_a_voice_reads_by_index() -> None:
    """No part names past four: the corpus checker's five- to seventeen-actuator movements read `voice N`, as
    HEAD printed them, rather than refusing."""
    assert [voice_full(v, dense(voice_count=6)) for v in (0, 5)] == ["voice 0", "voice 5"]


def check_the_console_names_three_voices_by_rank() -> None:
    three = _ranked(3)
    assert (render.voices((0, 1), three), render.voices((1, 2), three), render.voices((0, 2), three)) == (
        "soprano and alto", "alto and bass", "soprano and bass")


def check_the_trace_names_the_voices_of_the_scoring_layout() -> None:
    fault = PieceFault(kind="parallel_perfect", onset=_f(0), voices=(1, 2), detail="d", severity="warning")
    [traced] = _faults_to_trace(faults=[fault], metre=_4_4, names=_ranked(3))
    assert traced.message == "alto and bass: d"


def check_a_three_voice_crossing_names_the_alto() -> None:
    """The crossing detail reads the layout of the voices it is given: the middle of three is the ALTO, where
    HEAD's two-voice table called it the bass."""
    q = Fraction(1, 4)
    notes = [Note(pitch=p, onset=Fraction(0), duration=q, voice=v, degree=1) for v, p in ((0, 72), (1, 50), (2, 55))]
    crossing = [f for f in _check_piece(notes=notes, metre=(4, 4)) if f.kind == "voice_crossing"]
    assert [f.detail.split(" from ")[0] for f in crossing] == ["the alto sounds below the bass"]


# --- the line -------------------------------------------------------------


def check_the_console_line_carries_place_rule_and_voices() -> None:
    """The whole line an operator reads, in order: where, which rule, who. No
    `[tier]` tag -- report_faults logs errors at ERROR and warnings at WARNING, so
    the log level carries the tier (operator ruling 2026-08-24)."""
    fault = PieceFault(
        kind="chord_not_stated", onset=_f(12), voices=(),
        detail="the V of C major plans D G B, but B never sounds in bar 13",
        severity="warning",   # chord_not_stated is a warning kind (ruling 2026-08-26)
    )
    assert render.line(fault=fault, metre=_4_4, names=_ranked(2)) == (
        "bar 13: chord_not_stated (both voices) -- "
        "the V of C major plans D G B, but B never sounds in bar 13"
    )
