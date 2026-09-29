"""The close render reads its final's ROW flags, as the draw does (prelude_voices.md S4.9; S1.0 C16, C22).

`line_sources.yaml` may give a row either seat convention and either floor flag -- the gate accepts all four --
so the render must follow the flags, never the row's identity: a SHARED seat moves every line by the one
whole-gesture shift, a PER-LINE seat seats each line in its own compass, and a floor-walking row seats its lines
inside the floored window. Each fixture gives an actuator-voices final (three lines) a patched row and checks
the notes it renders; with the shipped per-line, unfloored row the lines seat independently. Falsifiable both
ways: a render keyed on the row id fails the shared and the floored cases.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from cadence import cadence_gesture_render
from cadence.cadence_gesture_render import render_retrieved
from cadence.cadence_line_sources import LineSource
from common.constants import CLOSE_ROW_ACTUATOR_VOICES, CLOSE_SEAT_PER_LINE, CLOSE_SEAT_SHARED
from common.domain import RetrievedFinal
from common.testing.dto_builders import a_cadence_spec, a_instrument, a_scoring
from tests.formed_scoring import formed

_W: Fraction = Fraction(1)
_THREE = {0: a_instrument(name="rh", sounding_low=53, sounding_high=89),
          1: a_instrument(name="mid", sounding_low=41, sounding_high=77),
          2: a_instrument(name="lh", sounding_low=29, sounding_high=65)}
# The three hands on the three-part keyboard formation: the render maps the lines onto its parts in close order
# (the foundation last, K6), which is part order here.
_SCORING = formed(a_scoring(assignments=_THREE, preferences={0: "high", 1: "mid", 2: "low"}),
                  formation="keyboard_3_rh")


def _final(*midis: int) -> RetrievedFinal:
    return RetrievedFinal(bwv="t", source_tonic_pc=0, bars=1, line_source=CLOSE_ROW_ACTUATOR_VOICES,
                          lines=tuple(((Fraction(0), _W, m),) for m in midis))


def _render(monkeypatch: pytest.MonkeyPatch, *, seat: str, floor_walk: bool, midis: tuple[int, ...],
            body_floor: int | None = None) -> list[int]:
    monkeypatch.setattr(cadence_gesture_render, "row_source",
                        lambda *, row: LineSource(row=row, seat=seat, floor_walk=floor_walk))
    spec = replace(a_cadence_spec(bar=8, local_key="C"), retrieved=_final(*midis), body_floor=body_floor)
    notes = render_retrieved(spec=spec, metre=(4, 4), scoring=_SCORING)
    return [n.pitch for n in sorted(notes, key=lambda n: n.voice)]


def check_a_shared_row_moves_every_line_by_one_shift(monkeypatch: pytest.MonkeyPatch) -> None:
    """Lines at 84, 67, 48 (one body, compass 29-89): seated per line each centres on its own hand -- 72, 55, 48,
    spacing 17/7 -- while under a SHARED seat every line moves by the one whole-octave shift, so the spacing is
    Bach's 17/19."""
    pitches = _render(monkeypatch, seat=CLOSE_SEAT_SHARED, floor_walk=False, midis=(84, 67, 48))
    assert (pitches[0] - pitches[1], pitches[1] - pitches[2]) == (84 - 67, 67 - 48), pitches


def check_a_per_line_row_seats_each_line_in_its_own_compass(monkeypatch: pytest.MonkeyPatch) -> None:
    """The same lines, per line: the top seats into the rh compass, the bottom into the lh, independently."""
    pitches = _render(monkeypatch, seat=CLOSE_SEAT_PER_LINE, floor_walk=False, midis=(96, 67, 24))
    assert all(_THREE[v].sounding_low <= p <= _THREE[v].sounding_high for v, p in enumerate(pitches)), pitches
    assert (pitches[0] - pitches[1], pitches[1] - pitches[2]) != (96 - 67, 67 - 24), pitches


def check_a_floor_walking_per_line_row_seats_inside_the_floored_window(monkeypatch: pytest.MonkeyPatch) -> None:
    """A per-line row that walks the body floor seats its bottom line inside the FLOORED window: with the body
    held at 55 the bass line (31) seats at 55, where the unfloored per-line seat puts it at 43."""
    unfloored = _render(monkeypatch, seat=CLOSE_SEAT_PER_LINE, floor_walk=False, midis=(72, 60, 31), body_floor=55)
    floored = _render(monkeypatch, seat=CLOSE_SEAT_PER_LINE, floor_walk=True, midis=(72, 60, 31), body_floor=55)
    assert floored[2] > unfloored[2], (unfloored, floored)
