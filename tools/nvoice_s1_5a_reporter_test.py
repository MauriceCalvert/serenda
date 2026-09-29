"""tools/nvoice_s1_5a_{render,rows,reporter}: S1.5a's dark reporter -- its landed precondition, the render layer's body
equality and lean reading, the rows layer's tables and R-data's stops, the census (vii) set equality, the staged listed
sets, and one real plan composed unthreaded and threaded.

Hand-built inputs throughout, except the engine lean reading and the smoke test. The fixture piece is a two-bar spun
span on bars 1-2 (dialogue, or a suspension for the lean fixtures) over C major tonic bars, soprano-led (the figure v0
over the walk v1), and a two-bar close on bars 3-4; the JOINED piece is three spans, the third bass-led, so its swap
join (hand-over bar 4, entry bar 5) and its seeded start (bar 3) are read through `measure` itself. The engine lean
reading renders spun_seed_test's suspension span through the family itself, seeded and unseeded, and asks `leans`
to find what the engine struck. The smoke test composes ONE plan of the census population, of the genre whose Form is
`PreludeArchModel`'s (read off the genre files and the staged population, never named: M010), unthreaded and threaded
in process: both bodies are reproduced by the loop (the render layer asserts it), A is production (every start
unseeded), and B decides at exactly the plan's tenure starts less its solo starts (census (vii)'s own rule,
`plan_census_candidates.tenure_starts`) -- the rule, never a measured number (E008).

Falsifiers (E007), each REFUSED or firing its stop: `render_spans` without the `thread_companions` gate ("S1.5a has
landed"); a census (vii) set that differs from the starts B decided at; a direct render that is not the composed body,
and a composed note no span or cadence covers; an engine refusal (recorded at its src/ line, where any other exception
propagates); two pieces of different plans; a span that moved with neither its seed nor its incoming carry changed
(the determinism stop); a moved note at a swap join, hand-over or entry; a lean B alone strikes -- another pitch
where A leans is B's alone -- whose preparation is dissonant, no chord tone or re-spelled, or that respells the runner
(and `prep` reading each of those off hand-built notes); a new parallel_perfect instance that keeps the count equal
(one removed, one added); a new E010 error; a seeded start whose pinned root changes octave where B did not lean, or
whose first note leaves a lane A's stayed inside, lean or not; a move in the close; a listed set `load_listed`
refuses; a B refusal; and a folder name that is not a plain name (a path separator, a drive colon, `.` or `..`).
"""
from __future__ import annotations

import inspect
import sys
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_s1_5a_render as render_layer  # noqa: E402
import nvoice_s1_5a_reporter as reporter  # noqa: E402
import nvoice_s1_5a_rows as rows_layer  # noqa: E402
import plan_census_candidates as candidates  # noqa: E402
from checker.piece_checker_faults import PieceFault  # noqa: E402
from common.domain import GestureCell, Note  # noqa: E402
from common.domain_lane import WindowLane  # noqa: E402
from common.testing.dto_builders import (a_cadence_spec, a_figuration_spec, a_grid, a_note, a_plan,  # noqa: E402
                                         a_slot, a_textured, a_variant)
from common.testing.scoring_builders import a_keyboard_scoring  # noqa: E402
from composition_model.prelude_arch import PreludeArchModel  # noqa: E402
from nvoice_plan_population_load import load_plan_population  # noqa: E402
from nvoice_plan_read import brief_dict  # noqa: E402
from nvoice_reporter_shell import spun_models  # noqa: E402
from realizer.companion_state import NO_SEED, NONE, SEEDED, CompanionSeed  # noqa: E402
from realizer.seam_carry import empty_carry  # noqa: E402
from realizer.span_render_loop import SpanTally  # noqa: E402
from realizer.spun_suspension import _render_spun_suspension_span  # noqa: E402
from register.skeleton import key_midi_pos  # noqa: E402
from tests.spun_seed_test import _D3, _WALK, _GRID as _SEED_GRID, _span as _seed_span  # noqa: E402

_Q, _H = Fraction(1, 4), Fraction(1, 2)
_CELL = GestureCell(intervals=(1, 1, -1), durations=(Fraction(1, 8),) * 4)
_GRID = a_grid(slots=tuple(a_slot(start=Fraction(bar), end=Fraction(bar + 1)) for bar in range(4)))
_REFUSED = {"type": "AssertionError", "message_first_line": "x", "raised_at": "src/x.py:1"}
# The two-part keyboard (the default binding): a composed piece is scored from its formation, whose words the rows
# name a span's lead part by, and a rendered spun span names its figure's part by it.
_SCORING = a_keyboard_scoring()


def _piece(*, notes: list[Note], faults: tuple[PieceFault, ...] = (), family: str = "spun_dialogue",
           refusal: dict[str, str] | None = None) -> render_layer.Piece:
    """The fixture piece: *notes* on a two-bar spun span of *family* (bars 1-2) and a close on bars 3-4."""
    spec = a_textured(spec=replace(a_figuration_spec(start_bar=1, bars=2), figure_family=family, spun_cell=_CELL),
                      scoring=_SCORING)
    plan = a_plan(genre="fixture_genre", figurations=[spec], cadences=[a_cadence_spec(bar=4, bars=2)], total_bars=4,
                  harmonic_grid=_GRID)
    return render_layer.Piece(notes=tuple(notes), faults=faults, trace="", plan=plan, scoring=_SCORING,
                              metre=(4, 4), stem="fixture_genre_C_1",
                              tally={1: SpanTally(voices=(1, 1), seed=NO_SEED, companion_label="")},
                              spans={1: tuple(n for n in notes if n.onset < 2)}, refusal=refusal)


_BODY = [a_note(pitch=76, onset=Fraction(0), duration=_H, voice=0), a_note(pitch=48, onset=Fraction(0), voice=1)]


def _plan_row(**overrides: object) -> dict[str, object]:
    """A plan row that fires no stop, with *overrides*."""
    return {"a_refusal": None, "b_refusal": None, "b_only_leans": [], "errors_added": [], "watched_added": [],
            "body_floor": 40, "outside_spun_changed": 0, **overrides}


def _span_row(**overrides: object) -> dict[str, object]:
    return {"notes_changed": 0, "seed_changed": False, "carry_changed": [], "swap_join": {}, **overrides}


def _start_row(**overrides: object) -> dict[str, object]:
    return {"decision": "seeded", "pinned_root_octave_before": 3, "pinned_root_octave_after": 3,
            "first_in_lane_before": True, "first_in_lane_after": True, "lean_fired": False, **overrides}


# ---- the landed precondition ----------------------------------------------------------------------------------

def check_the_reporter_refuses_once_the_thread_gate_is_gone(monkeypatch: pytest.MonkeyPatch) -> None:
    reporter.assert_not_landed()   # the accept half: at R the gate exists

    def landed(*, plan, resolved, scoring, bar_length, metre, tracer):   # render_spans as B leaves it
        return [], {}

    monkeypatch.setattr(reporter, "render_spans", landed)
    assert "thread_companions" not in inspect.signature(reporter.render_spans).parameters
    with pytest.raises(AssertionError, match="S1.5a has landed"):
        reporter.assert_not_landed()


# ---- the render layer ---------------------------------------------------------------------------------------------

def check_the_body_equality_refuses_a_direct_render_that_is_not_the_composed_body() -> None:
    plan = _piece(notes=_BODY).plan
    close = a_note(pitch=48, onset=Fraction(2), voice=1)
    render_layer.assert_body(notes=[*_BODY, close], body=list(_BODY), plan=plan)   # the accept half
    with pytest.raises(AssertionError, match="differs from the composed body"):
        render_layer.assert_body(notes=[*_BODY, close], body=[_BODY[0]], plan=plan)
    with pytest.raises(AssertionError, match=r"composed notes in bars \[5\]"):
        render_layer.assert_body(notes=[*_BODY, a_note(onset=Fraction(4))], body=list(_BODY), plan=plan)


def check_an_engine_refusal_is_recorded_at_its_line_and_any_other_exception_propagates(
        monkeypatch: pytest.MonkeyPatch) -> None:
    """A compose that refuses (an AssertionError raised in src/: here the companion seed's own type refusing a
    decision it does not know) is a recorded Piece, never raised; a ValueError is no refusal and propagates."""
    def refusing(**_kwargs: object) -> None:
        CompanionSeed(decision="no_such_decision", pos=None)

    monkeypatch.setattr(render_layer, "compose", refusing)
    got = render_layer.render(request={"genre": "g", "seed": 1}, model=PreludeArchModel())
    assert (got.plan, got.notes, got.tally) == (None, (), {})
    assert got.refusal is not None and got.refusal["type"] == "AssertionError"
    assert got.refusal["message_first_line"].startswith("companion seed decision 'no_such_decision'"), got.refusal
    assert got.refusal["raised_at"].startswith("src/realizer/companion_state.py:"), got.refusal

    def failing(**_kwargs: object) -> None:
        raise ValueError("not an engine refusal")

    monkeypatch.setattr(render_layer, "compose", failing)
    with pytest.raises(ValueError, match="not an engine refusal"):
        render_layer.render(request={"genre": "g", "seed": 1}, model=PreludeArchModel())


def _suspension(*, prep_pitch: int = 48, lean_pitch: int = 48, figure_at_prep: int = 79,
                runner_bar_two: int = 76) -> render_layer.Piece:
    """A suspension span leaning at bar 2: the walk strikes C3 on bar 1's strong beats (its second the preparation,
    *prep_pitch*), re-strikes *lean_pitch* at bar 2's downbeat and resolves to B2 at the first strike's midpoint;
    the figure sounds *figure_at_prep* at the preparation's onset and *runner_bar_two* through bar 2."""
    return _piece(family="spun_suspension", notes=[
        a_note(pitch=76, onset=Fraction(0), duration=_H, voice=0), a_note(pitch=figure_at_prep, onset=_H, duration=_H),
        a_note(pitch=runner_bar_two, onset=Fraction(1), duration=Fraction(1), voice=0),
        a_note(pitch=48, onset=Fraction(0), duration=_H, voice=1), a_note(pitch=prep_pitch, onset=_H, duration=_H,
                                                                          voice=1),
        a_note(pitch=lean_pitch, onset=Fraction(1), voice=1), a_note(pitch=47, onset=1 + _Q, voice=1),
        a_note(pitch=48, onset=1 + _H, duration=_H, voice=1)])


def check_a_lean_is_read_off_its_shape_and_its_preparation_judged() -> None:
    """The lean at bar 2 (a note following the downbeat strike before the next strong beat) and no other; its
    preparation C3 is consonant against G5, a tonic chord tone and the lean's own pitch; nothing respelled."""
    piece = _suspension()
    got = render_layer.leans(piece=piece)
    assert list(got) == [(Fraction(1), 1)] and got[(Fraction(1), 1)][1] == 0, got
    lean, runner = got[(Fraction(1), 1)]
    assert render_layer.prep(piece=piece, other=piece, lean=lean, runner=runner) == {
        "prep_consonant": True, "prep_chord_tone": True, "prep_same_pitch": True, "runner_respelled": 0}
    assert render_layer.leans(piece=_piece(notes=_BODY)) == {}, "a dialogue span never leans"


@pytest.mark.parametrize("variant, column", [
    (dict(figure_at_prep=77), "prep_consonant"),                  # F5 over C3: a fourth, dissonant
    (dict(prep_pitch=50, lean_pitch=50, figure_at_prep=77), "prep_chord_tone"),   # D3 under F5: no tonic tone
    (dict(lean_pitch=49), "prep_same_pitch"),                     # the re-strike spelled otherwise
])
def check_an_unprepared_lean_is_read_as_such(variant: dict[str, int], column: str) -> None:
    piece = _suspension(**variant)
    (lean, runner), = render_layer.leans(piece=piece).values()
    got = render_layer.prep(piece=piece, other=piece, lean=lean, runner=runner)
    assert got[column] is False and all(got[c] for c in rows_layer.PREP_COLUMNS[:3] if c != column), got


def check_a_runner_respelled_in_the_leans_slot_is_counted() -> None:
    b, a = _suspension(), _suspension(runner_bar_two=77)
    (lean, runner), = render_layer.leans(piece=b).values()
    assert render_layer.prep(piece=b, other=a, lean=lean, runner=runner)["runner_respelled"] == 1


def check_a_lean_b_strikes_on_another_pitch_where_a_leans_is_bs_alone() -> None:
    """A lean is the note it strikes: B leaning on D3 where A leans on C3 is a lean A never made, so its preparation
    is judged; B against itself has none of its own."""
    a, b = _suspension(), _suspension(prep_pitch=50, lean_pitch=50, figure_at_prep=77)
    assert list(rows_layer.plan_row(a=a, b=b, moved={})[1]) == [(Fraction(1), 1)]
    assert rows_layer.plan_row(a=b, b=b, moved={})[1] == {}


def check_the_lean_reading_finds_the_lean_the_engine_renders() -> None:
    """The lean shape read off a REAL suspension render (spun_seed_test's span, the engine's own render): seeded on
    D3, the first window re-strikes D3 and resolves, and `leans` finds it there; unseeded, it finds none there."""
    spec = _seed_span(family="spun_suspension")
    plan = a_plan(genre="fixture_genre", figurations=[spec], total_bars=2, harmonic_grid=_SEED_GRID)

    def lean_of(seed_pos: int | None) -> dict[render_layer.LeanKey, tuple[Note, int]]:
        notes = tuple(_render_spun_suspension_span(spec=spec, scoring=_SCORING, bar_length=Fraction(1),
                                                   metre=(4, 4), harmonic_grid=_SEED_GRID, seed_pos=seed_pos,
                                                   carry=empty_carry(voice_count=2)).notes)
        return render_layer.leans(piece=render_layer.Piece(
            notes=notes, faults=(), trace="", plan=plan, scoring=_SCORING, metre=(4, 4), stem=None, tally={},
            spans={1: notes}, refusal=None))

    seeded, unseeded = lean_of(seed_pos=key_midi_pos(key="C")(_D3)), lean_of(seed_pos=None)
    assert seeded[(Fraction(0), _WALK)][0].pitch == _D3, seeded
    assert (Fraction(0), _WALK) not in unseeded, unseeded


# ---- the rows layer and the stops ---------------------------------------------------------------------------------

def check_a_plan_that_did_not_move_fires_no_stop() -> None:
    got = rows_layer.measure(a=_piece(notes=_BODY), b=_piece(notes=_BODY))
    assert (got["cells"], got["stops"], got["starts"]) == ([], [], [])
    assert got["spans"] == [{"bar": 1, "family": "spun_dialogue", "decision": NONE, "seed_changed": False,
                             "carry_changed": [], "notes_changed": 0, "swap_join": {}}]


def check_a_span_that_moved_with_seed_and_carry_unchanged_fires_the_determinism_stop() -> None:
    moved = [_BODY[0], replace(_BODY[1], pitch=52)]
    got = rows_layer.measure(a=_piece(notes=_BODY), b=_piece(notes=moved))
    assert got["cells"] == [[1, 1, 1]] and got["spans"][0]["notes_changed"] == 1
    assert got["stops"] == [rows_layer.STOP_DETERMINISM]
    assert rows_layer.stops(plan=_plan_row(), spans=[_span_row(notes_changed=1, seed_changed=True)], starts=[]) == []


def check_a_move_at_a_swap_join_fires_its_stop() -> None:
    for join in ("handover", "entry"):
        spans = [_span_row(notes_changed=2, seed_changed=True, swap_join={join: 1})]
        assert rows_layer.stops(plan=_plan_row(), spans=spans, starts=[]) == [rows_layer.STOP_SWAP_JOIN]
    unmoved = [_span_row(notes_changed=2, seed_changed=True, swap_join={"handover": 0, "entry": 0})]
    assert rows_layer.stops(plan=_plan_row(), spans=unmoved, starts=[]) == []


def _joined(*, moves: dict[tuple[int, int], int]) -> render_layer.Piece:
    """Three two-bar dialogue spans -- soprano-led on bars 1-2 and 3-4, bass-led on bars 5-6, a carrier swap whose
    hand-over bar is 4 and whose entry is bar 5 -- and a close on bars 7-8; one crotchet per voice per bar (v0 C5, v1
    C3), each (bar, voice) of *moves* re-pitched. The walk v1 is laned 43-55 at bar 3's first window. The start at
    bar 3 is SEEDED where *moves* is non-empty (the threaded piece), else unseeded."""
    lanes = {1: {(3, 0): WindowLane(target=48, lo=43, hi=55, derived=False)}}
    specs = [a_textured(spec=replace(a_figuration_spec(start_bar=start, bars=2, lead_part=lead,
                                                       gait_variant=replace(a_variant(), lanes=lanes)),
                                     figure_family="spun_dialogue", spun_cell=_CELL), scoring=_SCORING)
             for start, lead in ((1, 0), (3, 0), (5, 1))]
    grid = a_grid(slots=tuple(a_slot(start=Fraction(bar), end=Fraction(bar + 1)) for bar in range(8)))
    plan = a_plan(genre="fixture_genre", figurations=specs, cadences=[a_cadence_spec(bar=8, bars=2)], total_bars=8,
                  harmonic_grid=grid)
    notes = [a_note(pitch=moves.get((bar, voice), 72 if voice == 0 else 48), onset=Fraction(bar - 1), voice=voice)
             for bar in range(1, 9) for voice in (0, 1)]
    seed = CompanionSeed(decision=SEEDED, pos=21) if moves else NO_SEED
    return render_layer.Piece(
        notes=tuple(notes), faults=(), trace="", plan=plan, scoring=_SCORING, metre=(4, 4), stem="fixture_genre_C_1",
        tally={start: SpanTally(voices=(2, 2), seed=seed if start == 3 else NO_SEED, companion_label="")
               for start in (1, 3, 5)},
        spans={start: tuple(n for n in notes if start - 1 <= n.onset < start + 1) for start in (1, 3, 5)}, refusal=None)


def check_a_swap_join_move_and_a_seeded_start_are_read_off_the_pieces() -> None:
    """The seeded start moves its span's first walk note (bar 3) and its hand-over bar (4); the carry it hands on
    moves the entry (bar 5): each join bar counted apart, the entry span's move attributed to its carry."""
    got = rows_layer.measure(a=_joined(moves={}), b=_joined(moves={(3, 1): 50, (4, 1): 52, (5, 0): 74}))
    assert got["cells"] == [[3, 1, 1], [4, 1, 1], [5, 0, 1]]
    assert [(s["bar"], s["decision"], s["seed_changed"], s["carry_changed"], s["notes_changed"], s["swap_join"])
            for s in got["spans"]] == [(1, NONE, False, [], 0, {}), (3, SEEDED, True, [], 2, {"handover": 1}),
                                       (5, NONE, False, [1], 1, {"entry": 1})]
    (start,) = got["starts"]
    assert {k: start[k] for k in ("bar", "prev_span_start", "decision", "span_notes_changed", "first_note_moved",
                                  "first_in_lane_before", "first_in_lane_after", "pinned_root_octave_before",
                                  "pinned_root_octave_after", "lean_fired")} == {
        "bar": 3, "prev_span_start": 1, "decision": SEEDED, "span_notes_changed": 2, "first_note_moved": True,
        "first_in_lane_before": True, "first_in_lane_after": True, "pinned_root_octave_before": None,
        "pinned_root_octave_after": None, "lean_fired": False}
    assert got["stops"] == [rows_layer.STOP_SWAP_JOIN]
    out_of_lane = rows_layer.measure(a=_joined(moves={}), b=_joined(moves={(3, 1): 57}))
    assert out_of_lane["starts"][0]["first_in_lane_after"] is False and out_of_lane["stops"] == [
        rows_layer.STOP_SEAT]


@pytest.mark.parametrize("flaw", [dict(prep_consonant=False), dict(prep_chord_tone=False),
                                  dict(prep_same_pitch=False), dict(runner_respelled=1)])
def check_a_lean_b_alone_strikes_unprepared_or_respelling_fires_its_stop(flaw: dict[str, object]) -> None:
    lean = {"onset": "1", "voice": 1, "prep_consonant": True, "prep_chord_tone": True, "prep_same_pitch": True,
            "runner_respelled": 0}
    assert rows_layer.stops(plan=_plan_row(b_only_leans=[lean]), spans=[], starts=[]) == []
    assert rows_layer.stops(plan=_plan_row(b_only_leans=[{**lean, **flaw}]), spans=[], starts=[]) == [
        rows_layer.STOP_LEAN]


def _fault(*, kind: str, onset: Fraction, severity: str = "warning") -> PieceFault:
    return PieceFault(kind=kind, onset=onset, voices=(0, 1), detail="", severity=severity)


def check_a_new_parallel_perfect_instance_fires_its_stop_though_the_count_is_equal() -> None:
    a = _piece(notes=_BODY, faults=(_fault(kind="parallel_perfect", onset=Fraction(0)),))
    b = _piece(notes=_BODY, faults=(_fault(kind="parallel_perfect", onset=_H),))
    got = rows_layer.measure(a=a, b=b)
    assert got["plan"]["faults"] == {"parallel_perfect": {"removed": 1, "added": 1}}
    assert got["plan"]["watched_added"] == [["parallel_perfect", "1/2", [0, 1]]]
    assert got["stops"] == [rows_layer.STOP_FAULT]
    assert rows_layer.measure(a=a, b=a)["stops"] == []


def check_a_new_e010_error_fires_its_stop() -> None:
    error = _fault(kind="voice_crossing", onset=_H, severity="error")
    got = rows_layer.measure(a=_piece(notes=_BODY), b=_piece(notes=_BODY, faults=(error,)))
    assert got["plan"]["errors_added"] == [["voice_crossing", "1/2", [0, 1]]]
    assert got["stops"] == [rows_layer.STOP_FAULT]
    warning = replace(error, severity="warning")
    warned = rows_layer.measure(a=_piece(notes=_BODY), b=_piece(notes=_BODY, faults=(warning,)))
    assert warned["stops"] == [] and warned["plan"]["errors_added"] == []


@pytest.mark.parametrize("flaw", [dict(pinned_root_octave_after=4), dict(pinned_root_octave_after=None),
                                  dict(first_in_lane_after=False)])
def check_a_seeded_start_that_chooses_another_seat_fires_its_stop(flaw: dict[str, object]) -> None:
    assert rows_layer.stops(plan=_plan_row(), spans=[], starts=[_start_row()]) == []
    assert rows_layer.stops(plan=_plan_row(), spans=[], starts=[_start_row(**flaw)]) == [rows_layer.STOP_SEAT]
    declined = _start_row(decision="out_of_lane", **flaw)
    assert rows_layer.stops(plan=_plan_row(), spans=[], starts=[declined]) == [], "a declined start is HEAD's own"


def check_a_seeded_start_where_b_leans_is_judged_by_its_lean_not_by_the_roots_octave() -> None:
    """The suspension owns the pinned onset when it fires, so the root is not stated there (octave None after): that
    alone is no seat choice -- but the lane half still stops a lean start whose first note left A's lane."""
    leaned = _start_row(lean_fired=True, pinned_root_octave_after=None)
    assert rows_layer.stops(plan=_plan_row(), spans=[], starts=[leaned]) == []
    assert rows_layer.stops(plan=_plan_row(), spans=[], starts=[{**leaned, "first_in_lane_after": False}]) == [
        rows_layer.STOP_SEAT]


def check_a_move_outside_the_spun_spans_fires_its_stop() -> None:
    assert rows_layer.stops(plan=_plan_row(outside_spun_changed=2), spans=[], starts=[]) == [rows_layer.STOP_OUTSIDE]
    moved_close = rows_layer.measure(a=_piece(notes=_BODY), b=_piece(notes=[*_BODY, a_note(onset=Fraction(2))]))
    assert moved_close["plan"]["outside_spun_changed"] == 1 and rows_layer.STOP_OUTSIDE in moved_close["stops"]
    assert moved_close["plan"]["body_floor"] is None, "the fixture's close is planned with no body floor"


def check_two_pieces_of_different_plans_are_refused() -> None:
    a = _piece(notes=_BODY)
    assert a.plan is not None
    with pytest.raises(AssertionError, match="different plans or scorings"):
        rows_layer.measure(a=a, b=replace(a, plan=replace(a.plan, total_bars=5)))


def check_a_b_refusal_fires_the_refusal_stop_alone() -> None:
    got = rows_layer.measure(a=_piece(notes=_BODY), b=_piece(notes=[], refusal=_REFUSED))
    assert got == {"plan": {"a_refusal": None, "b_refusal": _REFUSED}, "spans": [], "starts": [], "cells": [],
                   "stops": [rows_layer.STOP_REFUSAL]}


# ---- the census (vii) set equality ------------------------------------------------------------------------------

def check_the_decided_starts_must_equal_census_vii_less_the_solo_starts() -> None:
    per_plan = [{"genre": "g", "seed": 1, "solo_starts": [9],
                 "spans": [{"bar": 5, "decision": "seeded"}, {"bar": 7, "decision": NONE}]}]
    rows = [{"kind": candidates.KIND_A, "genre": "g", "seed": 1, "bar": 5},
            {"kind": candidates.KIND_A, "genre": "g", "seed": 1, "bar": 9},     # the solo start: excluded
            {"kind": candidates.KIND_A, "genre": "g", "seed": 2, "bar": 5},     # an unmeasured plan: ignored
            {"kind": candidates.KIND_B, "genre": "g", "seed": 1, "pedal_start": 12}]
    got = reporter.cross_check(per_plan=per_plan, census_rows=rows)
    assert (got["verdict"], got["solo_excluded"]) == (reporter.MATCH, [["g", 1, 9]])
    missing = reporter.cross_check(per_plan=per_plan, census_rows=[*rows, {**rows[0], "bar": 7}])
    assert (missing["verdict"], missing["missing"]) == (reporter.MISMATCH, [["g", 1, 7]])
    extra = reporter.cross_check(per_plan=per_plan, census_rows=rows[1:])
    assert (extra["verdict"], extra["extra"]) == (reporter.MISMATCH, [["g", 1, 5]])
    with pytest.raises(AssertionError, match="census \\(vii\\) row lacks"):
        reporter.cross_check(per_plan=per_plan, census_rows=[{"kind": candidates.KIND_A, "genre": "g", "seed": 1}])


# ---- the staged listed sets ----------------------------------------------------------------------------------------

def _measured(*, cells: list[list[int]]) -> dict[str, object]:
    return {"genre": "g", "seed": 1, "stem": "g_C_1", "cells": cells, "plan": {"trace": {"R3": {"removed": 1,
                                                                                               "added": 1}}}}


def check_a_folders_listed_set_is_staged_and_read_back(tmp_path: Path) -> None:
    reporter.stage_listed(topic=tmp_path, name="P_g_drawn", per_plan=[_measured(cells=[[3, 1, 2]])],
                          plans=("g", (1,)))
    listed = yaml.safe_load((tmp_path / "P_g_drawn.listed.yaml").read_text(encoding="utf-8"))
    assert listed == {"schema": "note_delta_listed", "version": 1, "pieces": {"g_C_1": [[3, 1]]}}
    predicted = yaml.safe_load((tmp_path / "P_g_drawn.predicted.yaml").read_text(encoding="utf-8"))
    assert predicted == {"g_C_1": {"cells": [[3, 1, 2]], "trace": {"R3": {"removed": 1, "added": 1}}}}


def check_a_listed_set_load_listed_refuses_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="not \\[\\[bar, track\\], ...\\] integers"):
        reporter.stage_listed(topic=tmp_path, name="P_g_drawn", per_plan=[_measured(cells=[[-1, 0, 2]])],
                              plans=("g", (1,)))
    with pytest.raises(AssertionError, match="the run did not measure"):
        reporter.stage_listed(topic=tmp_path, name="P_g_drawn", per_plan=[_measured(cells=[])], plans=("g", (2,)))


@pytest.mark.parametrize("text", ["P/g=g:1", "P\\g=g:1", "..=g:1", ".=g:1", "=g:1", "P_g", "C:x=g:1", "P g=g:1"])
def check_a_folder_name_that_is_not_a_plain_name_is_refused(text: str) -> None:
    with pytest.raises(AssertionError, match="plain folder name"):
        reporter.folder_arg(text)


def check_a_folder_argument_reads_its_name_and_plans() -> None:
    assert reporter.folder_arg("P_g_drawn=g:1,2") == ("P_g_drawn", ("g", (1, 2)))


# ---- one real plan ---------------------------------------------------------------------------------------------

def check_one_real_plan_composes_unthreaded_and_threaded() -> None:
    """The smoke test (module docstring): the arch genre's first census plan, composed through the render layer --
    whose `assert_body` proves both bodies reproduced by the loop. A is production: every start unseeded. Where B
    composes, it decides at exactly the plan's tenure starts less its solo starts, and the rows layer reads the
    pair; a B refusal is a measurement (R-data's stop), recorded, and then only A is read."""
    models = spun_models()
    genre = next(name for name, model in models.items() if isinstance(model, PreludeArchModel))
    seed = next(s for g, s, _key in load_plan_population(directory=reporter.CENSUS_TOPIC) if g == genre)
    request = brief_dict(genre=genre, seed=seed, home_key=None, overlay=None)
    a = render_layer.render(request=request, model=models[genre])
    b = render_layer.render(request=request, model=render_layer.threaded(model=models[genre]))
    assert a.refusal is None and a.plan is not None and a.scoring is not None, a.refusal
    assert a.tally and all(tally.seed == NO_SEED for tally in a.tally.values()), "A composes as production does"
    if b.refusal is not None:   # a refusal is R-data's measured stop: recorded at its engine line, and read as such
        assert str(b.refusal["raised_at"]).startswith("src/"), b.refusal
        assert rows_layer.measure(a=a, b=b)["stops"] == [rows_layer.STOP_REFUSAL]
        return
    tenure = {row["bar"] for row in candidates.tenure_starts(figurations=a.plan.figurations, scoring=a.scoring)}
    solo = {f.start_bar for f in a.plan.figurations if f.texture is not None and f.texture.runner_alone}
    assert {start for start, tally in b.tally.items() if tally.seed.decision != NONE} == tenure - solo
    assert set(rows_layer.measure(a=a, b=b)) == {"plan", "spans", "starts", "cells", "stops"}
