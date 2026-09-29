"""realizer.seam_carry: the ONE voice-keyed seam carry (prelude_voices.md S4.7 "One seam carry", S10 S1.5b R0).

What it owns, each pinned so breaking it fails here (E005):

- the carry is a companion semantic, not runner elaboration (S10 S1.1b): every spun span's close reaches the next spun
  span through `spun_prior`, `elaborate` or not. Must-reject (E007, both kept from S1.1b's spun_carry_companion_test):
  a span with no spun cell (a pedal block) hands a spun span NOTHING, and a non-elaborate spun span's close is never
  the empty one;
- where production applies that rule: `realize_span` hands the spun engine a pedal close as EMPTY and a spun close
  whole, and the spun engine (`spun_span_notes`) REFUSES a pedal close handed on raw (must-reject), so a caller that
  skips `spun_prior` fails loudly rather than moving notes;
- the pedal seam LOG (`seam_faults`) reads only a pedal close: nothing for the piece's start or a spun close, the
  parallel for a pedal close;
- a tail is the last notes in ATTACK order, never list order (must-reject: the list-order reading);
- the carry spans the piece's voices (N=3 answers voice 2, refuses voice 3), and a window close carries the spun pair
  only, wherever the layout seats it;
- the refusals: a span whose spun cell and family disagree, a spun pair sharing a voice, a note outside the voices;
- the pure seam check finds similar motion into an octave across the seam and not oblique motion;
- L031: no family renderer, no `render_spun_span`, no `spun_span_notes` and no `realize_span` defaults its `carry`
  (a structural read, with a must-reject for a defaulted signature).
"""
import inspect
from dataclasses import replace
from fractions import Fraction
from typing import Callable

import pytest

import realizer.realize_span as realize_span_module
from common.constants import FIGURE_FAMILY_PEDAL
from common.domain import FigurationSpec, GestureCell, Note
from common.testing.dto_builders import a_figuration_spec, a_grid, a_note, a_scoring
from realizer import realize_spun_delegate
from realizer.companion_state import EMPTY_COMPANION_STATE, NO_SEED, CompanionState
from realizer.realize_plan import build_resolved_plan
from realizer.realize_span import realize_span
from realizer.realize_spun_delegate import spun_span_notes
from realizer.seam_carry import (
    SeamCarry,
    empty_carry,
    seam_faults,
    seam_parallels,
    span_close,
    spun_prior,
    window_close,
)
from realizer.spun_gesture import render_spun_span

_Q: Fraction = Fraction(1, 4)
_CELL = GestureCell(intervals=(2, 2), durations=(Fraction(1, 16),) * 3)
_NOTES = [a_note(pitch=p, onset=Fraction(i, 16), voice=v)
          for i, (p, v) in enumerate(((72, 0), (48, 1), (74, 0), (50, 1)))]
_PEDAL = replace(a_figuration_spec(), figure_family=FIGURE_FAMILY_PEDAL)


def _spun(*, elaborate: bool = False) -> FigurationSpec:
    return replace(a_figuration_spec(), figure_family="spun_dialogue", spun_cell=_CELL, elaborate=elaborate)


# ---- the spun read (S1.1b's two must-rejects) ----------------------------------------------------------------------

@pytest.mark.parametrize("elaborate", [True, False], ids=["elaborate", "not elaborate"])
def check_every_spun_span_hands_its_close_to_the_next_spun_span(elaborate: bool) -> None:
    carry = spun_prior(carry=span_close(notes=_NOTES, spec=_spun(elaborate=elaborate), voice_count=2))
    assert carry.spun
    assert [n.pitch for n in carry.tail(voice=0)] == [72, 74]
    assert [n.pitch for n in carry.tail(voice=1)] == [48, 50]


def check_a_span_with_no_spun_cell_hands_a_spun_span_nothing() -> None:
    close = span_close(notes=_NOTES, spec=_PEDAL, voice_count=2)
    assert close.tail(voice=0), "the pedal span closes like every span -- only the spun read discards it"
    assert spun_prior(carry=close) == empty_carry(voice_count=2)


def check_realize_span_hands_the_spun_engine_its_carry_through_the_spun_read(monkeypatch) -> None:
    """The rule where production applies it (the loop hands `realize_span` every close raw): the spun engine is
    handed a pedal close as EMPTY and a spun close whole. The engine is a recorder, so this is the wiring alone."""
    handed: list[SeamCarry] = []

    def engine(*, carry: SeamCarry, **_kwargs: object) -> tuple[list[Note], CompanionState]:
        handed.append(carry)
        return [], EMPTY_COMPANION_STATE

    monkeypatch.setattr(realize_span_module, "spun_span_notes", engine)
    spec = _spun()
    resolved = build_resolved_plan(figurations=(spec,), recipes={}, base_subdivision=16)
    spun = span_close(notes=_NOTES, spec=_spun(), voice_count=2)
    for carry in (span_close(notes=_NOTES, spec=_PEDAL, voice_count=2), spun):
        realize_span(spec=spec, resolved=resolved, scoring=a_scoring(), bar_length=Fraction(1), metre=(4, 4),
                     harmonic_grid=a_grid(), carry=carry, seed=NO_SEED)
    assert handed == [empty_carry(voice_count=2), spun]


def check_the_spun_engine_refuses_a_close_handed_on_raw() -> None:
    """Must-reject: a pedal close reaching the spun engine without the spun read."""
    pedal = span_close(notes=_NOTES, spec=_PEDAL, voice_count=2)
    with pytest.raises(AssertionError, match="read the carry through realizer.seam_carry.spun_prior"):
        spun_span_notes(spec=_spun(), scoring=a_scoring(), bar_length=Fraction(1), metre=(4, 4),
                        harmonic_grid=a_grid(), carry=pedal, seed=NO_SEED)


# ---- the pedal seam log --------------------------------------------------------------------------------------------

def _octave_pair(*, start: Fraction, runner: int, holder: int) -> list[Note]:
    return [a_note(pitch=runner, onset=start, voice=0), a_note(pitch=holder, onset=start, voice=1)]


# The previous span's close sounds C5 over C4, an octave; the next span opens on D5 over D4, up in both voices.
_CLOSE_NOTES = _octave_pair(start=Fraction(0), runner=72, holder=60)
_OPENING = _octave_pair(start=_Q, runner=74, holder=62)


def check_the_pedal_seam_log_reads_only_a_pedal_close() -> None:
    pedal = span_close(notes=_CLOSE_NOTES, spec=_PEDAL, voice_count=2)
    spun = span_close(notes=_CLOSE_NOTES, spec=_spun(), voice_count=2)
    faults = seam_faults(notes=_OPENING, carry=pedal, runner_voice=0, holder_voice=1)
    assert [(f.kind, f.onset, f.voices) for f in faults] == [("parallel_perfect", _Q, (0, 1))]
    assert seam_faults(notes=_OPENING, carry=spun, runner_voice=0, holder_voice=1) == [], (
        "a spun close is the spun families' seam, never a pedal holder's")
    assert seam_faults(notes=_OPENING, carry=empty_carry(voice_count=2), runner_voice=0, holder_voice=1) == []


def check_the_seam_check_finds_similar_motion_into_an_octave_and_not_oblique_motion() -> None:
    close = span_close(notes=_CLOSE_NOTES, spec=_PEDAL, voice_count=2)
    similar = seam_parallels(close=close, notes=_OPENING, runner_voice=0, holder_voice=1)
    assert [f.detail.startswith("parallel octaves") for f in similar] == [True]
    oblique = _octave_pair(start=_Q, runner=84, holder=60)       # the holder re-strikes C4 under a C6
    assert seam_parallels(close=close, notes=oblique, runner_voice=0, holder_voice=1) == []


# ---- the tail ------------------------------------------------------------------------------------------------------

def check_a_tail_is_the_last_notes_in_attack_order_not_list_order() -> None:
    """Must-reject: out-of-order notes. The list's last four are the EARLIEST attacks; the tail is the latest four,
    onset-sorted."""
    late = [a_note(pitch=60 + i, onset=Fraction(4 + i, 16)) for i in range(4)]
    early = [a_note(pitch=50 + i, onset=Fraction(i, 16)) for i in range(4)]
    tail = span_close(notes=late + early, spec=_PEDAL, voice_count=1).tail(voice=0)
    assert [n.pitch for n in tail] == [60, 61, 62, 63]


# ---- the voices ----------------------------------------------------------------------------------------------------

def check_a_three_voice_carry_answers_voice_two_and_refuses_voice_three() -> None:
    notes = [*_NOTES, a_note(pitch=36, onset=Fraction(0), voice=2)]
    close = span_close(notes=notes, spec=_PEDAL, voice_count=3)
    assert [n.pitch for n in close.tail(voice=2)] == [36]
    assert empty_carry(voice_count=3).tail(voice=2) == ()
    with pytest.raises(AssertionError, match="has no voice 3: it carries 3 tails"):
        close.tail(voice=3)


def check_a_window_close_carries_the_spun_pair_wherever_the_layout_seats_it() -> None:
    """At N=3 the spun pair is the outer voices (0 over 2, the planned texture's runner and principal): each carries
    its window's last notes in natural MIDI, the inner voice nothing, and the close is a spun one."""
    raw = [(Fraction(0), _Q, 72, 1), (_Q, _Q, 74, 2)]
    close = window_close(fig_notes=raw, fig_voice=0, sup_notes=raw[:1], sup_voice=2, voice_count=3)
    assert close.spun
    assert [n.pitch for n in close.tail(voice=0)] == [72, 74]
    assert (close.tail(voice=1), [n.voice for n in close.tail(voice=2)]) == ((), [2])


# ---- the refusals --------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("spec", [
    replace(a_figuration_spec(), figure_family="spun_dialogue"),                     # a spun family, no cell
    replace(a_figuration_spec(), figure_family=FIGURE_FAMILY_PEDAL, spun_cell=_CELL),  # a cell on a pedal span
], ids=["spun family without a cell", "pedal span with a cell"])
def check_a_span_whose_cell_and_family_disagree_is_refused(spec: FigurationSpec) -> None:
    with pytest.raises(AssertionError, match="so a disagreement is a plan defect"):
        span_close(notes=_NOTES, spec=spec, voice_count=2)


def check_a_note_outside_the_voices_is_refused() -> None:
    with pytest.raises(AssertionError, match="rendered a note outside the piece's 2 voices"):
        span_close(notes=[*_NOTES, a_note(voice=2)], spec=_PEDAL, voice_count=2)


def check_a_spun_pair_sharing_a_voice_is_refused() -> None:
    raw = [(Fraction(0), _Q, 72, 1)]
    with pytest.raises(AssertionError, match="share voice index 1"):
        window_close(fig_notes=raw, fig_voice=1, sup_notes=raw, sup_voice=1, voice_count=2)
    with pytest.raises(AssertionError, match="lies outside the piece's 2 voices"):
        window_close(fig_notes=raw, fig_voice=0, sup_notes=raw, sup_voice=2, voice_count=2)


# ---- L031: the carry is never defaulted ----------------------------------------------------------------------------

_CARRY_TAKERS: tuple[Callable, ...] = (
    realize_span, spun_span_notes, render_spun_span, *realize_spun_delegate._SPUN_FAMILIES.values())


def _defaulted_carry(fn: Callable) -> bool:
    """Whether *fn* takes a `carry` with a default (a missing one fails the structural read itself)."""
    param = inspect.signature(fn).parameters.get("carry")
    assert param is not None, f"{fn.__qualname__} takes no `carry`: the seam carry reaches every span renderer"
    return param.default is not inspect.Parameter.empty


def check_no_span_renderer_defaults_its_carry() -> None:
    """L031: an EMPTY carry is the disabling value (the seam veto sees no predecessor), so no caller may get it by
    silence. Must-reject: the read refuses a signature that defaults it."""
    assert [fn.__qualname__ for fn in _CARRY_TAKERS if _defaulted_carry(fn)] == []

    def defaulted(*, carry: SeamCarry = empty_carry(voice_count=2)) -> None:
        return None

    assert _defaulted_carry(defaulted)
