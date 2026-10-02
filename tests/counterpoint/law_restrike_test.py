# Degree convention: 1-based (tonic=1, leading tone=7). Duration convention: whole-note units.

"""The countersubject RE-STRIKE cap as a CP-SAT law (counterpoint.law_restrike; R1, operator ruling 2026-09-29;
subject_quality_first.md P7): it counts exactly the re-struck MIDI notes the sweep gates count on the exported line
(counterpoint.line_restrikes.restrikes), a same-letter chromatic step included as a move, and a None cap adds nothing.
Each contour is FROZEN as the one voice of a 1-bar frame, so feasibility is the law's verdict on that line alone.
"""
import random
from fractions import Fraction

from ortools.sat.python import cp_model

from counterpoint.duration_window import default_window
from counterpoint.frame import MODE_PLAIN, SolveFrame
from counterpoint.law_freeze import add_frozen_voice, seat_top
from counterpoint.law_restrike import add_restrike_cap
from counterpoint.line_restrikes import restrikes
from counterpoint.melodic import build_melodic
from counterpoint.model_grid import GridModel, build_grid
from counterpoint.solve_complex import solve_frozen_subject
from counterpoint.solve_layered import FrozenVoice
from subject_generator.subject_dcp_bridge import _solver_ranges, resolve_slots
from tests.counterpoint.support import make_frame

_DOMAIN: tuple[int, int] = (24, 108)
_CROTCHETS: list[Fraction] = [Fraction(1, 4)] * 4
# C D | re-struck twice: C C D D; once: C C D E; never: C D E F.
_TWICE: dict = {"degrees": [1, 1, 2, 2], "pitch_levels": [0, 0, 1, 1], "durations": _CROTCHETS}
_ONCE: dict = {"degrees": [1, 1, 2, 3], "pitch_levels": [0, 0, 1, 2], "durations": _CROTCHETS}
# A minor, the leading tone at one staff position: G then G-sharp moves; G-sharp then G-sharp re-strikes.
_G_THEN_G_SHARP: dict = {"degrees": [7, 7, 1, 2], "pitch_levels": [0, 0, 1, 2], "durations": _CROTCHETS,
                         "alteration": [0, 1, 0, 0]}
_G_SHARP_TWICE: dict = {**_G_THEN_G_SHARP, "alteration": [1, 1, 0, 0]}


def _frozen(line: dict, key: str) -> GridModel:
    """*line* frozen as voice 0 of a 1-bar frame in *key* (voice 1 free and unconstrained)."""
    gm = build_grid(frame=make_frame(key=key, n_bars=1, ranges={0: _DOMAIN, 1: _DOMAIN}))
    seat = seat_top(degrees=line["degrees"], durations=line["durations"], pitch_levels=line["pitch_levels"],
                    alteration=line.get("alteration"), key=key, domain=_DOMAIN, unit=gm.frame.window.unit)
    add_frozen_voice(gm, 0, durations=line["durations"], seat=seat)
    return gm


def _feasible_under(line: dict, key: str, cap: int | None) -> bool:
    gm = _frozen(line, key)
    add_restrike_cap(gm=gm, md=build_melodic(gm=gm), v=0, cap=cap)
    return cp_model.CpSolver().solve(gm.model) in (cp_model.OPTIMAL, cp_model.FEASIBLE)


def check_a_twice_restruck_contour_is_refused_at_one_and_admitted_at_two() -> None:
    """FALSIFIABLE: C C D D re-strikes twice -- infeasible under the library's cap of 1, feasible at 2 and uncapped."""
    assert restrikes(_TWICE["pitch_levels"], None) == 2
    assert not _feasible_under(_TWICE, "C", 1)
    assert _feasible_under(_TWICE, "C", 2)
    assert _feasible_under(_TWICE, "C", None)


def check_a_once_restruck_contour_is_admitted_at_one_and_refused_at_zero() -> None:
    assert restrikes(_ONCE["pitch_levels"], None) == 1
    assert _feasible_under(_ONCE, "C", 1)
    assert not _feasible_under(_ONCE, "C", 0)


def check_g_to_g_sharp_is_a_move_in_the_law_and_the_counter_alike() -> None:
    """The agreement doubted in design review: G then G-sharp at one staff position sounds two MIDI pitches, so the
    law and restrikes() both count 0 (feasible at a cap of 0); G-sharp twice is one re-strike to both (refused)."""
    assert restrikes(_G_THEN_G_SHARP["pitch_levels"], _G_THEN_G_SHARP["alteration"]) == 0
    assert _feasible_under(_G_THEN_G_SHARP, "Am", 0)
    assert restrikes(_G_SHARP_TWICE["pitch_levels"], _G_SHARP_TWICE["alteration"]) == 1
    assert not _feasible_under(_G_SHARP_TWICE, "Am", 0)


def check_a_none_cap_adds_no_variable_and_no_constraint() -> None:
    """None is 'not the library sweep': the model is untouched, not merely loosened."""
    gm = _frozen(_TWICE, "C")
    md = build_melodic(gm=gm)
    before: tuple[int, int] = (len(gm.model.proto.variables), len(gm.model.proto.constraints))
    add_restrike_cap(gm=gm, md=md, v=0, cap=None)
    assert (len(gm.model.proto.variables), len(gm.model.proto.constraints)) == before
    add_restrike_cap(gm=gm, md=md, v=0, cap=1)
    assert len(gm.model.proto.constraints) > before[1], "a capped law must add its constraint"


# ---- the solve: every solved countersubject keeps the cap ----------------------------------------------------

# A 1-bar C major subject with no re-strike of its own, frozen as the complex solve freezes a composed one.
_SUBJECT = FrozenVoice(degrees=[1, 3, 5, 4, 3, 2, 1], pitch_levels=[0, 2, 4, 3, 2, 1, 0],
                       durations=[Fraction(1, 8)] * 6 + [Fraction(1, 4)])


class _Brief:
    """The minimum surface _solver_ranges reads."""
    voice_count = 2
    subject_length_bars = 1


def check_every_solved_countersubject_keeps_the_cap() -> None:
    """The law's reach through the complex solve: at a cap of 0 no solved CS1 re-strikes a note, counted on the
    exported line by the gates' own counter."""
    frame = SolveFrame(metre=(4, 4), window=default_window(),
                       slots=resolve_slots(home_key="C", skeleton=["I"], n_bars=1, metre=(4, 4)),
                       voice_ranges=_solver_ranges(brief=_Brief()), n_bars=1, invertibility=MODE_PLAIN)
    solved = solve_frozen_subject(frame=frame, subject=_SUBJECT, rng=random.Random(7), limit=6, restrike_max=0,
                                  price_class=False)
    assert solved, "no draw solved under a cap of 0: the fixture proves nothing"
    for pair in solved:
        cs1 = pair.voices[1]
        assert restrikes(cs1.pitch_levels, cs1.alterations) == 0, cs1.pitch_levels
