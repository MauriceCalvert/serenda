"""The JOINT SECONDARY NODES (`planner.register_secondary_nodes` and its rows, alloc and edges; stage KB3.8a.2,
`output/nvoice_parts/kb3/design_kb38a_rev.md` revision c): the harvested S2.12 node shape, re-keyed by part.

The fixture is the keyboard three-voice prelude's (consort harpsichord3_free, formation keyboard_3): the runner on the
upper part, the principal on the foundation, the companion secondary on the middle, its member band and the pair
floors stated on the frame as KB3.8a.1 draws them. Must-rejects (E007): each row on a violating seat (apex,
companion_runner, a2, a3, a4), an empty member set, each edge (pin, approach, parallels), two secondaries, a pedal
span's secondary, a node joined twice, and `assemble_script` writing a carried voice.
"""
from dataclasses import replace
from fractions import Fraction
from types import MappingProxyType

import pytest

from common.constants import FIGURATION_SUPPORT_CLEARANCE
from common.domain import FigurationSpec, GestureCell, HarmonicGrid, Scoring
from common.domain_register import ApexSpan, GatherSpec, HomeBand, RegisterFrame
from common.domain_span_texture import SeatRole, seated_texture
from common.testing.dto_builders import a_figuration_spec, a_scoring, a_slot, a_textured, a_variant
from common.testing.scoring_builders import a_consort_scoring
from planner.register_companion_alloc import allocated, holdability_row, span_reach
from planner.register_companion_edges import as_admissible, companion_edge_rows
from planner.register_ladder import apply_ladder
from planner.register_later_windows import derived_principal_seat, with_later_windows
from planner.register_script_costs import DPSpan
from planner.register_script_costs_spans import figuration_bars
from planner.register_script_solve import solve_placements, solve_register_script
from planner.register_secondary_nodes import expand_secondaries, member_seats
from register.chord_window import bar_windows
from register.support_seat import planned_runner_lane, planned_runner_root
from tests.runner_door_fixture import runner_window, with_runner_door

CELL = GestureCell(intervals=(1, 1), durations=(Fraction(1, 4),) * 3)
BL = Fraction(1)
TONIC = a_slot(start=Fraction(0), end=Fraction(2))
WHOLE = HarmonicGrid(slots=(TONIC,))                                                 # bars 1-2: C throughout
SPLIT = HarmonicGrid(slots=(replace(TONIC, end=Fraction(1, 2)), a_slot(
    start=Fraction(1, 2), end=Fraction(2), function="D", numeral="V", root_pc=7, chord_pcs=frozenset({7, 11, 2}))))
RUNNER, SECONDARY, PRINCIPAL = 0, 1, 2
FLOORS = {(0, 1): 0.0, (1, 0): 2.0, (1, 2): 1.1, (2, 1): 2.0}
BANDS = {0: (62.0, 86.0), 1: (52.0, 76.0), 2: (36.0, 60.0)}


def _trio() -> Scoring:
    return a_consort_scoring(consort="harpsichord3_free")


def _frame(*, bands: dict | None = None, apex: dict | None = None) -> RegisterFrame:
    parts = range(3)
    return RegisterFrame(home={0: HomeBand(74.0, 3), 1: HomeBand(64.0, 3), 2: HomeBand(52.0, 3)},
                         shape={v: "flat" for v in parts}, opening={v: 0 for v in parts},
                         apex=ApexSpan(1, 1, apex or {v: 127 for v in parts}),
                         gather=GatherSpec(1, {v: 60 for v in parts}), home_shift=None, pair_floors=FLOORS,
                         companion_floor={0: 3.0, 2: 3.0}, member_band=bands or BANDS)


def _secondary(part: int = SECONDARY, target: int = 64) -> SeatRole:
    return SeatRole(part=part, role="C", klass="secondary", material="line", cause="spin", target=target)


def _span(*, scoring: Scoring, grid: HarmonicGrid = WHOLE, secondaries: tuple[SeatRole, ...] = (_secondary(),),
          bars: int = 2) -> FigurationSpec:
    """A spun span led by the upper part (trajectory 76), the foundation its principal (target 48)."""
    texture = seated_texture(runner=RUNNER, principal=PRINCIPAL, family="spun_gesture", cause="spin",
                             principal_tacet=False, runner_target=76, principal_target=48, runner_above=True,
                             secondaries=secondaries)
    spec = replace(a_figuration_spec(start_bar=1, bars=bars, gait_variant=a_variant(register_targets=(76,) * bars),
                                     lead_part=RUNNER), spun_cell=CELL, figure_family="spun_gesture", texture=texture)
    (stamped,) = with_runner_door(figurations=[spec], grid=grid, bar_length=BL, scoring=scoring)
    return stamped


def _nodes(spec: FigurationSpec, scoring: Scoring, *, grid: HarmonicGrid = WHOLE,
           frame: RegisterFrame | None = None) -> list[DPSpan]:
    frame = frame or _frame()
    spans = figuration_bars(fg=spec, frame=frame, scoring=scoring, grid=grid, bar_length=BL)
    return expand_secondaries(spans=spans, figurations=[spec], frame=frame, scoring=scoring, grid=grid,
                              bar_length=BL)


def _rows(node: DPSpan, seats: dict[int, int]) -> tuple[str, ...]:
    assert node.admissible is not None
    return node.admissible(MappingProxyType(seats))


# ---- the shape -----------------------------------------------------------------------------------------------

def check_a_two_part_plan_comes_back_unchanged() -> None:
    """No sounding secondary, no change: every node is the one `figuration_bars` built (N=2 byte-identical)."""
    scoring = a_scoring()
    (spec,) = with_runner_door(figurations=[a_textured(spec=replace(
        a_figuration_spec(start_bar=1, bars=2, gait_variant=a_variant(register_targets=(72, 72))), spun_cell=CELL,
        figure_family="spun_gesture"), scoring=scoring)], grid=WHOLE, bar_length=BL, scoring=scoring)
    frame = RegisterFrame(home={0: HomeBand(64.0, 3), 1: HomeBand(52.0, 3)}, shape={0: "flat", 1: "flat"},
                          opening={0: 0, 1: 0}, apex=ApexSpan(1, 1, {0: 127, 1: 127}),
                          gather=GatherSpec(1, {0: 60, 1: 48}), home_shift=None)
    spans = figuration_bars(fg=spec, frame=frame, scoring=scoring, grid=WHOLE, bar_length=BL)
    out = expand_secondaries(spans=spans, figurations=[spec], frame=frame, scoring=scoring, grid=WHOLE, bar_length=BL)
    assert all(a is b for a, b in zip(out, spans, strict=True))


def check_each_chord_window_is_a_joint_node_and_the_later_ones_carry_the_principal() -> None:
    scoring = _trio()
    nodes = _nodes(_span(scoring=scoring, grid=SPLIT), scoring, grid=SPLIT)
    shape = [(n.bars[0], n.chord_window, n.voices, n.free_voices, n.secondaries) for n in nodes]
    windows = [len(bar_windows(bar=b, bar_length=BL, grid=SPLIT)) for b in (1, 2)]
    assert windows == [2, 1]
    assert shape == [(1, 0, (1, 2), None, (1,)), (1, 1, (1, 2), (1,), (1,)), (2, 0, (1, 2), None, (1,))]
    assert nodes[1].candidates[PRINCIPAL] == nodes[0].candidates[PRINCIPAL]


def check_the_members_are_the_windows_chord_tones_inside_the_band() -> None:
    scoring = _trio()
    w0, w1, _bar2 = _nodes(_span(scoring=scoring, grid=SPLIT), scoring, grid=SPLIT)
    assert w0.candidates[SECONDARY] == (52, 55, 60, 64, 67, 72, 76)       # C E G in [52, 76]
    assert {m % 12 for m in w1.candidates[SECONDARY]} == {7, 11, 2}         # G major in C: B is diatonic
    assert all(w0.window[SECONDARY][m] == (m, m) for m in w0.candidates[SECONDARY])


def check_a_raised_pitch_class_is_never_a_member() -> None:
    """MUST REJECT: E major under A minor raises G to G# (the leading tone); the middle never doubles it."""
    dominant = a_slot(local_key="Am", function="D", numeral="V", root_pc=4, chord_pcs=frozenset({4, 8, 11}),
                      raised_natural_pcs=frozenset({7}))
    members = member_seats(part=SECONDARY, frame=_frame(), scoring=_trio(), slot=dominant, bar=1, w=0)
    assert {m % 12 for m in members} == {4, 11}


def check_an_empty_member_set_is_a_named_refusal() -> None:
    """MUST REJECT: a band holding no chord tone (C# to D#: no C, E or G) refuses naming the band."""
    scoring = _trio()
    frame = _frame(bands={**BANDS, 1: (61.0, 63.0)})
    with pytest.raises(AssertionError, match="NO member seat.*61.0, 63.0"):
        _nodes(_span(scoring=scoring), scoring, frame=frame)


def check_two_secondaries_and_a_pedal_secondary_are_refused() -> None:
    """MUST REJECT: one secondary per spun span is KB3's; a pedal span's waits for S2.10."""
    four = a_consort_scoring(consort="harpsichord4")
    spec = _span(scoring=four, secondaries=(_secondary(1), _secondary(3, target=40)))
    frame = RegisterFrame(home={v: HomeBand(60.0, 3) for v in range(4)}, shape={v: "flat" for v in range(4)},
                          opening={v: 0 for v in range(4)}, apex=ApexSpan(1, 1, {v: 127 for v in range(4)}),
                          gather=GatherSpec(1, {v: 60 for v in range(4)}), home_shift=None)
    spans = figuration_bars(fg=spec, frame=frame, scoring=four, grid=WHOLE, bar_length=BL)
    with pytest.raises(AssertionError, match="two are KB4's"):
        expand_secondaries(spans=spans, figurations=[spec], frame=frame, scoring=four, grid=WHOLE, bar_length=BL)
    scoring = _trio()
    pedal = replace(_span(scoring=scoring), spun_cell=None)
    with pytest.raises(AssertionError, match="PEDAL span"):
        expand_secondaries(spans=[], figurations=[pedal], frame=_frame(), scoring=scoring, grid=WHOLE, bar_length=BL)


def check_a_node_is_joined_once() -> None:
    """MUST REJECT: expanding an already-joint node."""
    scoring = _trio()
    spec = _span(scoring=scoring)
    with pytest.raises(AssertionError, match="joins the node"):
        expand_secondaries(spans=_nodes(spec, scoring), figurations=[spec], frame=_frame(), scoring=scoring,
                           grid=WHOLE, bar_length=BL)


# ---- the rows ------------------------------------------------------------------------------------------------

def _w0(scoring: Scoring, frame: RegisterFrame | None = None) -> tuple[DPSpan, int]:
    spec = _span(scoring=scoring)
    node = _nodes(spec, scoring, frame=frame)[0]
    return node, planned_runner_lane(spec=spec, bar=1, w=0)[0]


def check_companion_runner_holds_the_middle_under_the_runners_lane() -> None:
    """MUST REJECT: top -> middle floor 0.0, so every member above the lane's low note fails, every other passes."""
    scoring = _trio()
    node, lane_lo = _w0(scoring)
    p = node.candidates[PRINCIPAL][0]
    verdicts = {m: "companion_runner v1 bar 1 w0" in _rows(node, {PRINCIPAL: p, SECONDARY: m})
                for m in node.candidates[SECONDARY]}
    assert verdicts == {m: lane_lo - m < 0.0 for m in verdicts}
    assert any(verdicts.values()) and not all(verdicts.values()), verdicts


def check_a2_holds_the_middle_above_the_foundation() -> None:
    """MUST REJECT: A2 3.0 under the outer runner -- a member under or within 3 of the principal fails, every other
    passes (both outcomes occur on the fixture)."""
    scoring = _trio()
    node, _lane = _w0(scoring, frame=_frame(bands={**BANDS, 1: (40.0, 76.0)}))
    verdicts = {(p, m): "a2 v1 bar 1 w0" in _rows(node, {PRINCIPAL: p, SECONDARY: m})
                for p in node.candidates[PRINCIPAL] for m in node.candidates[SECONDARY]}
    assert verdicts == {(p, m): m - p < 3.0 for p, m in verdicts}
    assert any(verdicts.values()) and not all(verdicts.values()), verdicts


def check_the_secondarys_apex_is_the_frames() -> None:
    """MUST REJECT: an apex of 60 for the middle refuses every member above it."""
    scoring = _trio()
    node, _lane = _w0(scoring, frame=_frame(apex={0: 127, 1: 60, 2: 127}))
    p = node.candidates[PRINCIPAL][0]
    for m in node.candidates[SECONDARY]:
        assert ("apex_supremacy v1 bar 1 w0" in _rows(node, {PRINCIPAL: p, SECONDARY: m})) == (m > 60), m


def check_a3_refuses_doubling_the_principal_unless_nothing_else_passes() -> None:
    """MUST REJECT: the middle on the foundation's pc when E or G would pass; ALLOWED where the band holds only C (the
    register bass's pc may be doubled when no distinct pc can sit)."""
    scoring = _trio()
    node, _lane = _w0(scoring)
    p = next(c for c in node.candidates[PRINCIPAL] if c % 12 == 0)
    doubled = next(m for m in node.candidates[SECONDARY] if m % 12 == 0 and m - p >= 3)
    assert "a3 v1 bar 1 w0" in _rows(node, {PRINCIPAL: p, SECONDARY: doubled})
    only_c, _lane = _w0(scoring, frame=_frame(bands={**BANDS, 1: (doubled - 1.0, doubled + 1.0)}))
    assert only_c.candidates[SECONDARY] == (doubled,)
    assert "a3 v1 bar 1 w0" not in _rows(only_c, {PRINCIPAL: p, SECONDARY: doubled})


def check_a3_reads_a_bass_runners_lane_low_as_the_register_bass() -> None:
    """MUST REJECT: with the RUNNER the foundation (bass-led), doubling the principal's pc is allowed only when it is
    the runner's lane-low pc -- the figure's lowest note, not its root anchor. A planned bass lane rooted on C but
    sounding E-G (its low an E) makes a doubled C a fault even where no distinct member passes."""
    scoring = _trio()
    texture = seated_texture(runner=PRINCIPAL, principal=RUNNER, family="spun_gesture", cause="spin",
                             principal_tacet=False, runner_target=48, principal_target=72, runner_above=False,
                             secondaries=(_secondary(),))
    spec = replace(a_figuration_spec(start_bar=1, bars=1, gait_variant=a_variant(register_targets=(48,)),
                                     lead_part=PRINCIPAL), spun_cell=CELL, figure_family="spun_gesture",
                   texture=texture)
    half = Fraction(1, 2)
    window = replace(runner_window(start=Fraction(0), end=BL, root=48),       # rooted on C, sounding E then G
                     notes=((Fraction(0), half, 52, 3), (half, half, 55, 5)))
    stamped = replace(spec, gait_variant=replace(spec.gait_variant, line_plan={PRINCIPAL: {(1, 0): window}}))
    assert planned_runner_lane(spec=stamped, bar=1, w=0) == (52, 55) and planned_runner_root(
        spec=stamped, bar=1, w=0) == 48
    hook = allocated(others=lambda seats: (), spec=stamped, part=SECONDARY, bar=1, w=0, members=(60,),
                     scoring=scoring, sounding=lambda s: s)
    assert hook({RUNNER: 72, SECONDARY: 60}) == ("a3 v1 bar 1 w0",)     # read off the anchor C, it would pass


def check_a4_refuses_a_chord_no_two_hands_can_hold() -> None:
    """MUST REJECT: runner 72, middle 52, foundation 36 -- no split of three notes over two 12-semitone hands."""
    scoring = _trio()
    spec = _span(scoring=scoring)
    reach = span_reach(spec=spec, scoring=scoring)
    assert reach is not None
    hook = holdability_row(spec=spec, part=SECONDARY, bar=1, w=0, reach=reach, sounding=lambda s: s)
    lane = planned_runner_lane(spec=spec, bar=1, w=0)
    assert hook({PRINCIPAL: lane[0] - 36, SECONDARY: lane[0] - 20}) == ("a4 v1 bar 1 w0",)
    assert hook({PRINCIPAL: lane[0] - 12, SECONDARY: lane[0] - 5}) == ()


# ---- the edges -----------------------------------------------------------------------------------------------

def _edge(carried: bool):
    sound = (lambda seats: dict(seats))
    return companion_edge_rows(principal=PRINCIPAL, part=SECONDARY, carried=carried, sound=sound, prev_sound=sound,
                               tag="t")


def check_the_carried_principal_is_pinned() -> None:
    """MUST REJECT: at w>=1 the principal's seat differs from the window before's."""
    assert _edge(True)({PRINCIPAL: 48, SECONDARY: 64}, {PRINCIPAL: 48, SECONDARY: 67}) == ()
    assert _edge(True)({PRINCIPAL: 48, SECONDARY: 64}, {PRINCIPAL: 36, SECONDARY: 67}) == ("pin t",)


def check_the_secondary_approaches_within_an_octave() -> None:
    """MUST REJECT: a member move of 13 semitones."""
    assert _edge(False)({PRINCIPAL: 48, SECONDARY: 64}, {PRINCIPAL: 48, SECONDARY: 76}) == ()
    assert _edge(False)({PRINCIPAL: 48, SECONDARY: 64}, {PRINCIPAL: 48, SECONDARY: 77}) == ("approach t",)


def check_parallel_octaves_across_the_edge_are_refused() -> None:
    """MUST REJECT: octave to octave in similar motion; contrary motion into a fifth is allowed (not D013)."""
    assert _edge(False)({PRINCIPAL: 48, SECONDARY: 60}, {PRINCIPAL: 50, SECONDARY: 62}) == ("parallels t",)
    assert _edge(False)({PRINCIPAL: 48, SECONDARY: 60}, {PRINCIPAL: 50, SECONDARY: 57}) == ()


def check_a_transition_lacking_the_voices_is_allowed() -> None:
    edge = companion_edge_rows(principal=PRINCIPAL, part=SECONDARY, carried=False, sound=lambda seats: dict(seats),
                               prev_sound=None, tag="t")
    assert edge({PRINCIPAL: 48}, {PRINCIPAL: 60, SECONDARY: 77}) == ()


def check_the_expanded_chain_judges_parallels_on_sounding_seats_across_the_bar_line() -> None:
    """MUST REJECT, at expansion level: bar 2's w=0 node judges its edge from bar 1's LAST window, where the principal
    sounds its DERIVED later seat (SPLIT bar 1: C, then G) -- not its w=0 node seat. An octave over that sounding seat
    moving up into an octave is refused; read off the node seat it would be no octave at all."""
    scoring = _trio()
    spec = _span(scoring=scoring, grid=SPLIT)
    nodes = _nodes(spec, scoring, grid=SPLIT)
    bar2 = nodes[2]
    assert (bar2.bars, bar2.chord_window) == ((2,), 0) and bar2.edge_rows is not None
    windows = bar_windows(bar=1, bar_length=BL, grid=SPLIT)
    p = nodes[1].candidates[PRINCIPAL][0]
    derived = derived_principal_seat(spec=spec, bar=1, w=1, slot=windows[1].slot, scoring=scoring, w0_seat=p)
    assert derived % 12 != p % 12, (p, derived)                 # G under C: the two readings differ
    rows = bar2.edge_rows({PRINCIPAL: p, SECONDARY: derived + 12}, {PRINCIPAL: derived + 2, SECONDARY: derived + 14})
    assert any(r.startswith("parallels") for r in rows), rows


# ---- the solve, the script, the solver and the ladder --------------------------------------------------------

def check_the_solve_scripts_the_secondary_in_every_window() -> None:
    """Presence at every window: w=0 in `bars`, w>=1 in `later` (a point window), the principal's later window
    still the derivation (`assemble_script` writes a w>=1 node's FREE voices only)."""
    scoring = _trio()
    spec = _span(scoring=scoring, grid=SPLIT)
    script = solve_register_script(frame=_frame(), events=(), figurations=[spec], entries=[], episodes=[],
                                   grid=SPLIT, scoring=scoring, total_bars=2, bar_length=BL)
    assert script.bars[SECONDARY][0] is not None and script.bars[SECONDARY][1] is not None
    later = script.later[(SECONDARY, 1, 1)]
    assert later.lo == later.target == later.hi
    first = script.bars[PRINCIPAL][0]
    assert first is not None
    windows = bar_windows(bar=1, bar_length=BL, grid=SPLIT)
    assert script.later[(PRINCIPAL, 1, 1)].target == derived_principal_seat(
        spec=spec, bar=1, w=1, slot=windows[1].slot, scoring=scoring, w0_seat=first.target)


def check_the_derived_principal_seat_is_the_later_chords_root_clear_of_the_runner() -> None:
    """The extracted seat's PROPERTY (fill 2's support seat): the later window's chord root, clearing that window's
    planned runner root by the house clearance on the principal's side."""
    scoring = _trio()
    spec = _span(scoring=scoring, grid=SPLIT)
    windows = bar_windows(bar=1, bar_length=BL, grid=SPLIT)
    for w0_seat in _nodes(spec, scoring, grid=SPLIT)[0].candidates[PRINCIPAL]:
        seat = derived_principal_seat(spec=spec, bar=1, w=1, slot=windows[1].slot, scoring=scoring, w0_seat=w0_seat)
        assert seat % 12 == windows[1].slot.root_pc
        assert planned_runner_root(spec=spec, bar=1, w=1) - seat >= FIGURATION_SUPPORT_CLEARANCE


def check_a_later_window_the_solve_scripted_is_never_derived_again() -> None:
    """MUST REJECT: a principal's later window is the derivation's alone."""
    scoring = _trio()
    spec = _span(scoring=scoring, grid=SPLIT)
    script = solve_register_script(frame=_frame(), events=(), figurations=[spec], entries=[], episodes=[],
                                   grid=SPLIT, scoring=scoring, total_bars=2, bar_length=BL)
    with pytest.raises(AssertionError, match="the derivation's alone"):
        with_later_windows(script=script, figurations=[spec], grid=SPLIT, scoring=scoring, bar_length=BL)


def check_a_later_window_node_must_be_a_one_bar_joint_node() -> None:
    """MUST REJECT: a chord window >= 1 with no secondaries, or whose free voices are not its secondaries."""
    base = dict(bars=(1,), voices=(1, 2), candidates={1: (60,), 2: (48,)}, home_seat={1: 60, 2: 48},
                window={1: {60: (60, 60)}, 2: {48: (45, 52)}})
    for bad in ({"chord_window": 1}, {"chord_window": 1, "secondaries": (1,), "free_voices": (2,)}):
        with pytest.raises(AssertionError, match="one-bar joint node"):
            DPSpan(**base, **bad)
    DPSpan(**base, chord_window=1, secondaries=(1,), free_voices=(1,))


def check_the_solver_names_the_edge_rows_no_transition_passes() -> None:
    """MUST REJECT, named: a chain whose only transition fails the approach edge refuses with that row."""
    rows = companion_edge_rows(principal=2, part=1, carried=False, sound=lambda s: dict(s), prev_sound=None,
                               tag="v1 bar 2 w0")
    first = DPSpan(bars=(1,), voices=(1, 2), candidates={1: (52,), 2: (48,)}, home_seat={1: 52, 2: 48},
                   window={1: {52: (52, 52)}, 2: {48: (45, 52)}})
    second = DPSpan(bars=(2,), voices=(1, 2), candidates={1: (76,), 2: (48,)}, home_seat={1: 76, 2: 48},
                    window={1: {76: (76, 76)}, 2: {48: (45, 52)}}, edge_admissible=as_admissible(rows),
                    edge_rows=rows, secondaries=(1,))
    with pytest.raises(AssertionError, match=r"windows 0 -> 0.*failing edge rows \['approach v1 bar 2 w0'\]"):
        solve_placements((first, second))


def check_the_ladder_refuses_a_joint_chain_naming_its_violations() -> None:
    """MUST REJECT, named: a joint chain is not laddered (KB3.8b) -- the refusal states the violations the ladder was
    called for, so the plan's real fault reaches the reader, never a rung's side effect."""
    scoring = _trio()
    spec = _span(scoring=scoring, grid=SPLIT)
    zero = {v: {"continuation": 0, "entry": 0, "sequence_walk": 0, "exchange": 0, "gather": 0} for v in range(3)}
    with pytest.raises(AssertionError, match=r"violates \['reach v2 bar 2: 19 > 12 \(sequence_walk\)'\].*JOINT"):
        apply_ladder(frame=_frame(), events=(), figurations=[spec], entries=[], episodes=[], grid=SPLIT,
                     scoring=scoring, total_bars=2, bar_length=BL, m4_bounds=zero,
                     violations=("reach v2 bar 2: 19 > 12 (sequence_walk)",))
