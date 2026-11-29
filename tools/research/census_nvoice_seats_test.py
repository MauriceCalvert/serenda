"""tools/research/census_nvoice_seats: the N=3 feasibility census rows.

Falsifiers first (E007): every admissibility row is shown REJECTING the middle seat it exists to refuse,
the engine seat functions are read the way the census claims, and the pre-stated prediction test is shown
to flip on its threshold. No corpus: the rows are pure, and the engine functions need only data/ (the frame
the census reads is the promoted preludes_3v artefact, through production's loader).
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import census_nvoice_seats as cs  # noqa: E402
from axis_draw.axis_artefact import CorpusStampFields  # noqa: E402
from common.constants import INSTRUMENTS_DIR  # noqa: E402
from common.seat_targets_load import load_seat_target_table  # noqa: E402
from playability.playability_schema_loader import load_instrument_reach  # noqa: E402

ALL_PCS = frozenset(range(12))


def _rows(r7: str = "a", *, upper: bool = True, floor: float = -1.0, a2: float = 3.0,
          compass: tuple[int, int] = (29, 89)) -> cs.Rows:
    return cs.Rows(fig_is_upper=upper, r7=r7, r7_floor=floor, a2_floor=a2, compass=compass)


REACH = cs.body_reach(instrument=cs.INSTRUMENT, hand_span=cs.R8_HAND_SPAN)
TOP_RUNNER = cs.RunnerSeat(seat=72, lane_low=68, lane_high=79)


def check_r7a_refuses_a_middle_seven_below_the_runner_seat() -> None:
    seats = cs.admissible_middles(TOP_RUNNER, 60, ALL_PCS, _rows(), REACH)
    assert 64 in seats and 65 not in seats            # 72 - 64 = 8 clears; 72 - 65 = 7 does not


def check_a2_refuses_a_middle_too_near_the_principal() -> None:
    seats = cs.admissible_middles(TOP_RUNNER, 60, ALL_PCS, _rows(a2=3.0), REACH)
    assert 63 in seats and 62 not in seats


def check_the_order_row_keeps_the_middle_strictly_between() -> None:
    seats = cs.admissible_middles(TOP_RUNNER, 60, ALL_PCS, _rows(a2=-24.0), REACH)
    assert min(seats) == 61 and 60 not in seats and max(seats) == 64


def check_a3_excludes_a_pitch_class_outside_the_members() -> None:
    seats = cs.admissible_middles(TOP_RUNNER, 60, frozenset({0, 4, 7}), _rows(), REACH)
    assert seats == (64,)                              # E only: C 60 is the principal, G 67 fails R7(a)


def check_r7b_reads_the_lane_extreme_against_the_mined_floor() -> None:
    seats = cs.admissible_middles(TOP_RUNNER, 48, ALL_PCS, _rows("b", floor=2.0), REACH)
    assert 66 in seats and 67 not in seats            # lane 68: 68 - 66 = 2 meets the floor, 68 - 67 = 1 does not


def check_the_lane_diagnostic_needs_eight_from_the_lane() -> None:
    seats = cs.admissible_middles(TOP_RUNNER, 48, ALL_PCS, _rows(cs.R7_LANE_DIAGNOSTIC), REACH)
    assert 60 in seats and 61 not in seats


def check_a4_refuses_an_unholdable_vertical() -> None:
    wide = cs.RunnerSeat(seat=80, lane_low=76, lane_high=90)
    seats = cs.admissible_middles(wide, 30, ALL_PCS, _rows(), REACH)
    assert 60 not in seats and 68 in seats            # 30/60/80 fits no two-hand assignment at span 12


def check_the_compass_bounds_the_middle() -> None:
    assert min(cs.admissible_middles(TOP_RUNNER, 48, ALL_PCS, _rows(compass=(29, 89)), REACH)) == 51
    assert min(cs.admissible_middles(TOP_RUNNER, 48, ALL_PCS, _rows(compass=(53, 89)), REACH)) == 53


def check_a_bass_runner_mirrors_every_row() -> None:
    bass = cs.RunnerSeat(seat=48, lane_low=44, lane_high=52)
    seats = cs.admissible_middles(bass, 72, ALL_PCS, _rows(upper=False), REACH)
    assert 56 in seats and 55 not in seats and 69 in seats and 70 not in seats


def check_the_minor_dominant_hides_its_raised_leading_tone() -> None:
    dominant = [c for c in cs.chords("Am") if c.slot.root_pc == 4 and c.label == "major"]
    assert len(dominant) == 1 and 8 in dominant[0].slot.chord_pcs and 8 not in dominant[0].members


def check_a_major_key_lists_seven_triads_and_its_seventh_chord() -> None:
    labels = [c.label for c in cs.chords("C")]
    assert len(labels) == 8 and labels.count(cs.DOM7) == 1 and labels.count("diminished") == 1


def check_the_principal_candidates_start_at_head_s_pick() -> None:
    ctx_scoring = cs.census_scoring()
    roles = cs.roles_for(cs.LEAD_TOP, ctx_scoring)
    tonic = cs.chords("C")[0]
    principal = cs.principal_candidates(tonic, roles, ctx_scoring, runner=72, home=52)
    assert principal.head == 48 and not principal.relaxed and principal.candidates == (48, 60, 36)


def check_a_relaxed_pick_is_not_a_candidate() -> None:
    ctx_scoring = cs.census_scoring()
    roles = cs.roles_for(cs.LEAD_TOP, ctx_scoring)
    principal = cs.principal_candidates(cs.chords("C")[0], roles, ctx_scoring, runner=36, home=52)
    assert principal.relaxed and principal.head not in principal.candidates


def check_weighted_quantiles_take_the_weight_not_the_count() -> None:
    assert cs.weighted_quantiles([(12, 3.0), (24, 1.0)], (0.5,)) == [12]
    assert cs.weighted_quantiles([(12, 1.0), (24, 3.0)], (0.5,)) == [24]
    assert cs.weighted_quantiles([], (0.5,)) is None


def _outcome(span: int, weight: float = 1.0) -> cs.Outcome:
    return cs.Outcome(cell=(cs.DEVICE_SPUN, "top", 2, "state", "a", "a"), quality="major", weight=weight,
                      head_relaxed=False, head_span=12, k1_design=span == 12, admissible_design=True,
                      admissible_geometry=True, admissible_rh_seat=True, admissible_at_head=span == 12, span=span, lane_gap=3)


def check_the_prediction_holds_only_at_a_median_span_of_24() -> None:
    assert cs.prediction([_outcome(24), _outcome(24), _outcome(12)])["holds"] is True
    assert cs.prediction([_outcome(12), _outcome(12), _outcome(24)])["holds"] is False


def check_the_prediction_ignores_other_cells() -> None:
    other = cs.Outcome(**{**_outcome(24).__dict__, "cell": (cs.DEVICE_SPUN, "bass", 2, "state", "a", "a")})
    assert cs.prediction([_outcome(12), other, other])["holds"] is False


def check_the_prediction_names_its_own_seat_geometry_when_it_fails() -> None:
    failed = cs.prediction([_outcome(12), _outcome(12), _outcome(24)])
    assert failed["holds"] is False and "seat" in str(failed["geometry"])
    assert "FAILED IN ITS OWN GEOMETRY" in str(failed["hard_stop"])
    assert cs.R7_LANE_DIAGNOSTIC in str(failed["hard_stop"])              # revision 2's reading, named as diagnostic
    assert f"diagnostic_cell_{cs.R7_LANE_DIAGNOSTIC}" in failed          # ... and kept beside the ruled cell
    held = cs.prediction([_outcome(24), _outcome(24), _outcome(12)])
    assert "hard_stop" not in held and f"diagnostic_cell_{cs.R7_LANE_DIAGNOSTIC}" not in held


def check_an_unknown_r7_row_is_refused() -> None:
    with pytest.raises(AssertionError, match="R7 row"):
        _rows("c")


def check_an_empty_compass_is_refused() -> None:
    """The other guard on Rows, with the inputs it exists to reject. An inverted or empty compass would make
    `admissible_middles` return no seat and the census would read that as an infeasible window, not as a
    malformed row -- so the row refuses it at construction. A one-seat compass is legal and admits that seat."""
    for compass in ((89, 29), (60, 59)):
        with pytest.raises(AssertionError, match="is empty"):
            _rows(compass=compass)
    assert cs.admissible_middles(TOP_RUNNER, 48, ALL_PCS, _rows(compass=(64, 64)), REACH) == (64,)


def check_the_census_reach_is_the_body_reach_at_r8() -> None:
    """A007 / L017: R8(b) was held twice, here and in nvoice_finals_census, then once in the S0 tools; since S2.2
    it has its production home, and since the parts core's K8 the census judges A4 on production's body reach at
    that span (`playability_body_reach.body_reach`) -- the reach `build_context` hands every window, read off the
    context itself, never rebuilt here. The operator's ruling of 2026-10-09 (G3d, "hand span 12";
    docs/Tier3_Design/scarlatti_grips/design.md S5.2) made R8's span the harpsichord's own general span, so the
    instrument file now states it too: the census still reads it through `body_reach`, and the two must agree."""
    ctx_reach = cs.build_context(cs.load_frame()).reach
    assert ctx_reach == cs.body_reach(instrument=cs.INSTRUMENT, hand_span=cs.R8_HAND_SPAN)
    assert {a.span for a in ctx_reach.actuators} == {cs.R8_HAND_SPAN}
    assert {a.span for a in load_instrument_reach(INSTRUMENTS_DIR / f"{cs.INSTRUMENT}.yaml").actuators} == {
        cs.R8_HAND_SPAN}, "the 2026-10-09 ruling: the harpsichord's general hand span is R8's 12"


def check_the_ear_homes_are_the_prelude_forms_seat_targets() -> None:
    """R6(a) (nvoice_parts.md S3.3, K4): the runner's home is its seat target plus the develop lift, the principal's
    its seat target lifted above a bass runner -- 64 / 52 under a top runner, 52 / 76 under a bass runner, read here
    off the prelude preset's seat-target file (never restated) on the census formation, whose inner part has none.
    Falsifiable against a home that dropped the lift (bass runner: 64) or read the rank the wrong way round."""
    ctx = cs.build_context(cs.load_frame())
    table = load_seat_target_table(name="ear_approved_2v")
    first, foundation = dict(table.targets)["first_in_order"], dict(table.targets)["foundation"]
    assert ctx.seats.by_part == (first, None, foundation)
    movement, chord = ctx.ranks.movements[0], cs.chords("C")[0]
    homes = {}
    for lead in (cs.LEAD_TOP, cs.LEAD_BASS):
        roles = cs.roles_for(lead, ctx.scoring)
        homes[lead] = (cs.runner_home(cs.R6_EAR, roles, movement, chord, ctx.scoring, 0, 0, "state", ctx.seats),
                       cs.principal_home(cs.R6_EAR, roles, movement, ctx.seats))
    assert homes == {cs.LEAD_TOP: (first, float(foundation)),
                     cs.LEAD_BASS: (foundation, float(first + table.principal_lift))}


def check_the_frame_homes_are_read_under_each_ranks_row() -> None:
    """R6(c) reads the principal's state home off the frame's staged rank fields (K8), keyed by ROW since K7: under a
    top runner the lower row's home in the `upper` state, under a bass runner the upper row's home in the `lower`
    state. Falsifiable against a rank-keyed read (KeyError) or the principal and runner rows swapped (the other two
    values)."""
    ctx = cs.build_context(cs.load_frame())

    class _Movement:
        state_homes = {"upper": {"upper": 74.0, "lower": 71.0}, "lower": {"upper": 50.0, "lower": 47.0}}
    homes = {lead: cs.principal_home(cs.R6_FRAME, cs.roles_for(lead, ctx.scoring), _Movement(), ctx.seats)  # type: ignore[arg-type]
             for lead in (cs.LEAD_TOP, cs.LEAD_BASS)}
    assert homes == {cs.LEAD_TOP: 50.0, cs.LEAD_BASS: 71.0}


def check_the_roles_are_the_formations_principal_and_side() -> None:
    """The census reads a window's roles as `planner.texture_plan` stamps a texture (K5): the runner the lead part,
    its principal `Formation.principal_of`, the side `Formation.partner_side` -- on keyboard_3_rh the top runner's
    principal the foundation below it, the bass runner's the first part above it, never the inner part. Falsifiable
    against a principal read as the adjacent part (1) or a side read the wrong way round."""
    scoring = cs.census_scoring()
    formation = scoring.formation
    assert formation is not None
    top, bass = formation.first_in_order(), formation.foundation()
    assert cs.roles_for(cs.LEAD_TOP, scoring) == cs.CensusRoles(runner=top, principal=bass, runner_above=True)
    assert cs.roles_for(cs.LEAD_BASS, scoring) == cs.CensusRoles(runner=bass, principal=top, runner_above=False)
    with pytest.raises(AssertionError, match="census leads"):
        cs.roles_for("alto", scoring)


def check_every_r7_option_is_censused_once() -> None:
    assert cs.R7_CENSUSED == ("a", "b", "b_all_sounding", "a_lane")
    assert set(cs.R7_FLOOR_BAR_SET) == {cs.R7_LANE_FLOOR, cs.R7_LANE_FLOOR_ALL_SOUNDING}
    assert list(cs.R7_FLOOR_BAR_SET.values()) == list(cs.FLOOR_BAR_SETS)


def _floors(top_mid: float, a2: float = 3.0) -> cs.RankFloors:
    """A frame's floors as the staged reader returns them (K8), keyed by ROW since K7 (top -> upper, mid -> middle,
    bass -> lower), which the census reads its rank words through."""
    return cs.RankFloors(companion_companion={"upper": a2, "lower": a2},
                         companion_runner={"upper": {"middle": top_mid}, "middle": {"upper": 2.0, "lower": 1.1},
                                           "lower": {"middle": 2.0}})


def check_the_census_reads_its_ranks_under_their_frame_rows() -> None:
    """The census keeps its rank words; the frame is keyed by row (K7), read through ROW_OF_RANK in register order."""
    assert cs.FRAME_ROWS == ("upper", "middle", "lower") and cs.MID_ROW == "middle"
    assert dict(cs.RANK_OF_FRAME_ROW) == {"upper": cs.RANK_TOP, "middle": cs.MID, "lower": cs.RANK_BASS}
    assert cs._by_rank({"upper": 3.0, "lower": 2.0}) == {cs.RANK_TOP: 3.0, cs.RANK_BASS: 2.0}


def _frame_floors(top_mid_own: float = -1.0, top_mid_shared: float = 0.0, a2_shared: float = 3.0) -> dict:
    return {cs.FLOOR_BAR_SETS[0]: _floors(top_mid_own), cs.FLOOR_BAR_SETS[1]: _floors(top_mid_shared, a2_shared)}


def check_each_lane_floor_option_reads_its_own_bar_set() -> None:
    class _Ctx:
        ranks = type("F", (), {"floors": _frame_floors()})()
    ctx = _Ctx()
    assert cs.r7_floor(ctx, cs.RANK_TOP, cs.R7_LANE_FLOOR) == -1.0                 # type: ignore[arg-type]
    assert cs.r7_floor(ctx, cs.RANK_TOP, cs.R7_LANE_FLOOR_ALL_SOUNDING) == 0.0     # type: ignore[arg-type]
    assert cs.r7_floor(ctx, cs.RANK_TOP, cs.R7_CLEAR) == -1.0                      # type: ignore[arg-type]


def check_a_frame_whose_a2_floor_moved_with_the_bar_set_is_refused() -> None:
    cs.require_one_a2_floor(_frame_floors(), source="fixture")
    with pytest.raises(AssertionError, match="ONE A2 floor"):
        cs.require_one_a2_floor(_frame_floors(a2_shared=4.0), source="fixture")


STAMP = {"schema": "canonical", "db_label": "canonical.db", "derivations": ["load@2.0.0@2026-09-17T15:23:02"]}


def check_a_frame_from_another_corpus_generation_is_refused() -> None:
    frame = type("F", (), {"corpus": CorpusStampFields(schema=STAMP["schema"], db_label=STAMP["db_label"],
                                                       derivations=tuple(STAMP["derivations"]))})()
    cs.require_frame_corpus(frame, dict(STAMP), source="fixture")   # type: ignore[arg-type]
    for live in ({**STAMP, "derivations": ["load@2.0.0@2026-09-16T09:00:00"]}, {**STAMP, "db_label": "bach.db"}):
        with pytest.raises(AssertionError, match="Re-mine the frame"):
            cs.require_frame_corpus(frame, live, source="fixture")  # type: ignore[arg-type]


def check_a_stale_interpret_layer_is_refused() -> None:
    """The other gate main runs: a canonical DB whose Tier-2 layer predates the interpret code."""
    from corpus.tools.canonical.canonical_interpret import INTERPRET_PASS, INTERPRET_VERSION
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE tMovement (ID INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE tDerivation (ID INTEGER PRIMARY KEY, pass TEXT, version TEXT, ran_at TEXT)")
    conn.execute("INSERT INTO tDerivation (pass, version, ran_at) VALUES (?, 'stale', 'x')", (INTERPRET_PASS,))
    with pytest.raises(AssertionError, match="no longer mean"):
        cs.require_current_interpret(conn, "fixture.db")
    conn.execute("INSERT INTO tDerivation (pass, version, ran_at) VALUES (?, ?, 'x')",
                 (INTERPRET_PASS, INTERPRET_VERSION))
    cs.require_current_interpret(conn, "fixture.db")


def check_the_unleashed_pass_keeps_the_seats_the_leash_cuts() -> None:
    scoring = cs.census_scoring()
    roles = cs.roles_for(cs.LEAD_TOP, scoring)
    tonic = cs.chords("C")[0]
    leashed = cs.spun_runner_seats(tonic, roles, scoring, 5, 0, 64)
    free = cs.spun_runner_seats(tonic, roles, scoring, 5, 0, 64, leash=False)
    assert {s.seat for s in leashed} < {s.seat for s in free}
    assert all(abs(s.seat - 64) <= cs.REGISTER_LEASH for s in leashed)
    assert any(abs(s.seat - 64) > cs.REGISTER_LEASH for s in free)


def check_the_middle_window_needs_a_measured_phi() -> None:
    scoring = cs.census_scoring()
    roles = cs.roles_for(cs.LEAD_TOP, scoring)

    class _Movement:                            # a staged rank-fields movement (K8)
        movement = ("BWV", "861", 1)
        phi = {"middle": {"upper": None}}       # keyed by row (K7): the middle row under a lone upper runner
    assert not cs.has_phi(_Movement(), roles)  # type: ignore[arg-type]
    with pytest.raises(AssertionError, match="phi"):
        cs.middle_window(_Movement(), roles, TOP_RUNNER, 52.0)  # type: ignore[arg-type]


def check_leashed_seats_keep_the_seats_within_the_leash_else_the_nearest() -> None:
    """The census's +-7 rule, stated once (`leashed_seats`): every seat within the leash, or -- when none is --
    the one nearest the home, the lower on a tie. Falsifiable: a rule that kept only the nearest seat, or dropped
    the fallback, fails the first or the second case."""
    seats = [(3, 57), (4, 69), (5, 81)]
    assert cs.leashed_seats(seats, 64) == [(3, 57), (4, 69)]                     # both within 7 of 64
    assert cs.leashed_seats([(3, 50), (5, 90)], 70) == [(3, 50)]                 # 20 each way: the lower
    assert cs.leashed_seats([(3, 50), (5, 90)], 71) == [(5, 90)]                 # nearer above
    assert cs.leashed_seats([], 64) == []


def check_a_frame_row_named_by_id_is_refused() -> None:
    """The census keys a movement by its catalogue triple (#0484); a row the loader admits by `id` (the 2-rank
    re-keyed artefacts' provenance) cannot be keyed, and is refused rather than guessed."""
    class _ById:
        movement = None
        movement_id = 1889
        work = "BWV 846"
    with pytest.raises(AssertionError, match="catalogue triple"):
        cs.movement_key(_ById())  # type: ignore[arg-type]

    class _ByTriple:
        movement = ("BWV", "861", 1)
        movement_id = None
        work = "BWV 861"
    assert cs.movement_key(_ByTriple()).label == "BWV 861.1"  # type: ignore[arg-type]


@pytest.mark.parametrize("rows", [("upper", "lower"), ("lower", "middle", "upper"), ("top", "mid", "bass")],
                         ids=["two rows", "three rows bottom up", "the pre-K7 rank names"])
def check_a_frame_whose_rows_are_not_the_census_ranks_is_refused(monkeypatch: pytest.MonkeyPatch, rows) -> None:
    """The census is N=3 and reads its ranks top down: a frame the loader admits with any other rows -- another
    count, the same rows in another order (order is data to the loader), or rank names -- is refused by name."""
    other = type("F", (), {"rows": rows})()
    monkeypatch.setattr(cs, "load_register_frame", lambda *, slice_name: other)
    with pytest.raises(AssertionError, match="under their rows, top down"):
        cs.load_frame()


def check_the_census_reads_the_promoted_frame_through_production() -> None:
    """The promoted artefact loads through production's loader at the census's three ranks under their rows, every
    entry keys by its catalogue triple, and its staged rank fields (K8) join it one to one -- the census context
    carries both (structure only: no mined value is compared, E008)."""
    frame = cs.load_frame()
    assert frame.rows == cs.FRAME_ROWS and len(frame.movements) == frame.population
    assert len({cs.movement_key(m) for m in frame.movements}) == frame.population
    ctx = cs.build_context(frame)
    assert ctx.frame is frame and [m.movement for m in ctx.ranks.movements] == [m.movement for m in frame.movements]
    cs.require_one_a2_floor(ctx.ranks.floors, source="promoted frame")
