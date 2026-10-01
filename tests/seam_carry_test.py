"""realizer.seam_carry: the ONE voice-keyed seam carry (prelude_voices.md S4.7 "One seam carry", S10 S1.5b R0), as
the pedal seam LOG reads it (docs/Tier3_Design/figure_memory.md S6 "Kept, outside M1").

What it owns, each pinned so breaking it fails here (E005):

- every span closes (`span_close`), and the close records whether its span carries a spun cell: a spun span's close,
  `elaborate` or not, is a spun one and a pedal span's is not;
- the pedal seam LOG (`seam_faults`) reads only a pedal close: nothing for the piece's start or a spun close, the
  parallel for a pedal close;
- a spun span reads no carry: `realize_span` emits it from its line plan whatever close it is handed, and the
  delegate and the render take none (a structural read);
- a tail is the last notes in ATTACK order, never list order (must-reject: the list-order reading);
- the carry spans the piece's voices (N=3 answers voice 2, refuses voice 3);
- the refusals: a span whose spun cell and family disagree, a note outside the voices;
- the pure seam check finds similar motion into an octave across the seam and not oblique motion;
- L031: `realize_span`, the one carry taker, does not default its `carry` (a structural read, with a must-reject
  for a defaulted signature).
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
from realizer.realize_plan import build_resolved_plan
from realizer.realize_span import realize_span
from realizer.realize_spun_delegate import spun_span_notes
from realizer.seam_carry import SeamCarry, empty_carry, seam_faults, seam_parallels, span_close
from realizer.spun_gesture import render_spun_span
from realizer.spun_request import SpunEmit

_Q: Fraction = Fraction(1, 4)
_CELL = GestureCell(intervals=(2, 2), durations=(Fraction(1, 16),) * 3)
_NOTES = [a_note(pitch=p, onset=Fraction(i, 16), voice=v)
          for i, (p, v) in enumerate(((72, 0), (48, 1), (74, 0), (50, 1)))]
_PEDAL = replace(a_figuration_spec(), figure_family=FIGURE_FAMILY_PEDAL)


def _spun(*, elaborate: bool = False) -> FigurationSpec:
    return replace(a_figuration_spec(), figure_family="spun_dialogue", spun_cell=_CELL, elaborate=elaborate)


# ---- the close ---------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("elaborate", [True, False], ids=["elaborate", "not elaborate"])
def check_a_spun_spans_close_is_a_spun_one_with_each_voices_tail(elaborate: bool) -> None:
    carry = span_close(notes=_NOTES, spec=_spun(elaborate=elaborate), voice_count=2)
    assert carry.spun
    assert [n.pitch for n in carry.tail(voice=0)] == [72, 74]
    assert [n.pitch for n in carry.tail(voice=1)] == [48, 50]


def check_a_pedal_spans_close_is_no_spun_one() -> None:
    close = span_close(notes=_NOTES, spec=_PEDAL, voice_count=2)
    assert not close.spun and close.tail(voice=0), "the pedal span closes like every span"


def check_a_spun_span_reads_no_carry(monkeypatch) -> None:
    """`realize_span` emits a spun span from its line plan whatever close it is handed: the delegate is called with
    no carry at all (it takes none), so a pedal close and a spun close reach the same call. The delegate is a
    recorder, so this is the wiring alone."""
    handed: list[dict[str, object]] = []

    def delegate(**kwargs: object) -> SpunEmit:
        handed.append(kwargs)
        return SpunEmit(notes=(), lines=())

    monkeypatch.setattr(realize_span_module, "spun_span_notes", delegate)
    spec = _spun()
    resolved = build_resolved_plan(figurations=(spec,), recipes={}, base_subdivision=16)
    for carry in (span_close(notes=_NOTES, spec=_PEDAL, voice_count=2), span_close(notes=_NOTES, spec=spec,
                                                                                   voice_count=2)):
        realize_span(spec=spec, resolved=resolved, scoring=a_scoring(), bar_length=Fraction(1), metre=(4, 4),
                     harmonic_grid=a_grid(), carry=carry)
    assert len(handed) == 2 and handed[0] == handed[1] and "carry" not in handed[0]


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


# ---- L031: the carry is never defaulted, and only realize_span takes one -------------------------------------------

_CARRY_TAKERS: tuple[Callable, ...] = (realize_span,)
_NO_CARRY: tuple[Callable, ...] = (spun_span_notes, render_spun_span)


def _defaulted_carry(fn: Callable) -> bool:
    """Whether *fn* takes a `carry` with a default (a missing one fails the structural read itself)."""
    param = inspect.signature(fn).parameters.get("carry")
    assert param is not None, f"{fn.__qualname__} takes no `carry`: the pedal seam log reads it through realize_span"
    return param.default is not inspect.Parameter.empty


def check_no_span_renderer_defaults_its_carry() -> None:
    """L031: an EMPTY carry is the disabling value (the seam log sees no predecessor), so no caller may get it by
    silence. Must-reject: the read refuses a signature that defaults it. The spun delegate and the render read the
    plan and take no carry at all."""
    assert [fn.__qualname__ for fn in _CARRY_TAKERS if _defaulted_carry(fn)] == []
    assert [fn.__qualname__ for fn in _NO_CARRY if "carry" in inspect.signature(fn).parameters] == []

    def defaulted(*, carry: SeamCarry = empty_carry(voice_count=2)) -> None:
        return None

    assert _defaulted_carry(defaulted)
