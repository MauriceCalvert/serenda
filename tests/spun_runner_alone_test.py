"""A D.solo span renders its RUNNER ALONE (prelude_voices.md S10 S1.4 B1): `realize_spun_delegate` reads the
span's planned texture and, where the principal is seated T, calls `render_spun_span(second_voice=None)` before
the family table -- no second voice is built, no walk lane is read, nothing is rendered and then dropped.

Pinned here on hand-built two-bar spans in C major (dto_builders; no compose), every expected value by hand:

- a T span sounds only its runner, soprano- and bass-led dialogue and the leaping bass alike;
- the runner's notes ARE the paired render's runner notes on the same span with its lanes stamped: the figure
  reads nothing of its second voice (raw pitch), and the empty walk line changes no SPELLING -- pinned on two
  tonic bars, and on the one grid where the joint spelling could couple them: V/V -> V (D major raising F to
  F#, then G), where `spell_lines` would suppress the figure's F# had the second voice sounded an F natural in
  the slot. None of these families' second voices does (the peer, the drone and the leaping bass exclude
  the slot's raised pitch class), so the pair's F# stands and the runner alone is note-identical;
- a T dialogue span renders with no lane for its walk voice (an empty lane door, or none) -- the eager lane read
  (`spun_dialogue._walk_lanes`) is never reached -- while the SAME span sounding is refused by that read
  (must-reject);
- refusals (E007): a span with no planned texture; a develop span with no register trajectory at `figure_seat`
  (the seat's own subject, moved there from `pair_seats_at`), and since the parts core's K4 ANY span with none,
  at `figure_seat` and at `span_frame.fig_register_target` (the seat-target fallback it once took is gone: the
  planner owns the figure's octave); a T `spun_parallel` span, whose figure opens on
  the root for its shadow's sake, which the runner-alone render does not reproduce; and a companion seed into a T
  span (prelude_voices.md S10 S1.5a: nothing threads into a T span), at `render_spun_span` and at the delegate --
  while the same span unseeded renders, closing its runner alone.
"""
import re
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import FigurationSpec, GestureCell, Note, Scoring
from common.domain_lane import WindowLane
from common.peer_grammar import PeerBarGrammar
from common.testing.dto_builders import a_figuration_spec, a_grid, a_slot, a_textured, a_variant
from common.testing.scoring_builders import a_keyboard_scoring
from common.voice_layout import from_scoring
from planner.root_pin import stamp_root_pins
from realizer.companion_state import NO_SEED, SEEDED, CompanionSeed
from realizer.realize_spun_delegate import spun_span_notes
from realizer.seam_carry import empty_carry
from realizer.spun_gesture import render_spun_span
from register.seat_window import cell_reach
from register.skeleton import key_pos_midi
from register.span_frame import fig_register_target, span_roles
from register.support_seat import figure_seat

_BAR: Fraction = Fraction(1)
# The two-part keyboard (the default binding; a rendered spun span names its figure's part by the formation):
# part 0 the soprano on v0 (RH 53-89), part 1 the bass on v1 (LH 29-65). A part index IS its voice, so a
# span's runner is its lead part's voice: the soprano runs v0 over a v1 walk, the bass v1 under a v0 walk.
_SCORING: Scoring = a_keyboard_scoring()
_S, _B = 0, 1
_CELL: GestureCell = GestureCell(intervals=(1, 1, -1), durations=(Fraction(1, 8),) * 4)
# Two bars of C major, one chord window each: the tonic twice; and V/V (D major, F raised to F#: the raised
# natural pc 5) into V (G major), the grid on which the joint spelling could couple the runner to its walk.
_TONIC, _VV_V = "tonic", "vv_v"
_F_NATURAL, _F_SHARP = 5, 6
_GRIDS = {
    _TONIC: a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(1)), a_slot(start=Fraction(1), end=Fraction(2)))),
    _VV_V: a_grid(slots=(
        a_slot(start=Fraction(0), end=Fraction(1), function="PD", numeral="V/V", root_pc=2,
               chord_pcs=frozenset({2, _F_SHARP, 9}), raised_natural_pcs=frozenset({_F_NATURAL})),
        a_slot(start=Fraction(1), end=Fraction(2), function="D", numeral="V", root_pc=7,
               chord_pcs=frozenset({7, 11, 2})))),
}
# A 4/4 slot-rate profile and a peer attacking every beat: the dialogue peer's drawn grammar.
_RATES_44: tuple[float, ...] = (
    0.87, 0.13, 0.43, 0.19, 0.71, 0.13, 0.47, 0.16,
    0.75, 0.13, 0.42, 0.17, 0.71, 0.14, 0.45, 0.17)
_PEER = PeerBarGrammar(patterns=((0, 4, 8, 12), (0, 4, 8, 12)), rates=_RATES_44)
# Per grid and lead part, bar by bar: the figure's planned root (register_targets) and the walk's lane -- a root
# seat of the bar's chord clearing the figure's root by an octave or more on its own side (RH 53-89, LH 29-65),
# on which the render's pick is idempotent, as the walk DP lays it down (S1.3). Tonic: C5 over C3
# soprano-led, C3 under C5 bass-led. V/V -> V soprano-led: D5 over D3, then G4 over G3 (the clearing seats
# nearest the lane, 50 and 55); bass-led: D3 under D4, then G2 under G3 (the only clearing seats at or below the
# lane, 62 and 55).
_SEATS: dict[tuple[str, int], tuple[tuple[int, int], tuple[int, int]]] = {
    (_TONIC, _S): ((72, 72), (48, 48)),
    (_TONIC, _B): ((48, 48), (72, 72)),
    (_VV_V, _S): ((74, 67), (50, 55)),
    (_VV_V, _B): ((50, 43), (62, 55)),
}
# The span's lane door: its walk voice's lanes (as attach_register_plan stamps them), a door holding no lane for
# the walk voice, or no door at all.
_WALK_DOOR, _EMPTY_DOOR, _NO_DOOR = "walk", "empty", "none"


def _span(*, family: str, lead_part: int = _S, tacet: bool, door: str = _WALK_DOOR,
          grid: str = _TONIC) -> FigurationSpec:
    """A two-bar spun span of *family* over *grid*, root-pinned as the planner stamps it, its lane *door* stamped --
    its walk's lanes, an empty door (no lane for the walk voice) or none at all -- and its principal seated T on a
    solo (*tacet*): the texture `plan_texture` stamps."""
    fig_roots, lanes_by_bar = _SEATS[(grid, lead_part)]
    variant = a_variant(register_targets=fig_roots)
    spec = replace(a_figuration_spec(bars=2, lead_part=lead_part, gait_variant=variant), figure_family=family,
                   spun_cell=_CELL, peer_grammar=_PEER)
    roles = span_roles(spec=spec, layout=from_scoring(scoring=_SCORING))
    lanes = {_WALK_DOOR: {roles.walk_voice: {(bar, 0): WindowLane(target=lane, lo=29, hi=89, derived=False)
                                             for bar, lane in zip((1, 2), lanes_by_bar)}},
             _EMPTY_DOOR: {}, _NO_DOOR: None}[door]
    (pinned,) = stamp_root_pins(figurations=[replace(spec, gait_variant=replace(variant, lanes=lanes))],
                                scoring=_SCORING)
    return a_textured(spec=pinned, scoring=_SCORING, tacet=tacet)


def _notes(spec: FigurationSpec, *, grid: str = _TONIC, seed: CompanionSeed = NO_SEED) -> list[Note]:
    notes, _state = spun_span_notes(spec=spec, scoring=_SCORING, bar_length=_BAR, metre=(4, 4),
                                    harmonic_grid=_GRIDS[grid], carry=empty_carry(voice_count=2), seed=seed)
    return notes


@pytest.mark.parametrize("family, lead_part", [
    ("spun_dialogue", _S), ("spun_dialogue", _B), ("spun_leapbass", _S)])
def check_a_tacet_span_sounds_only_its_runner(family: str, lead_part: int) -> None:
    notes = _notes(_span(family=family, lead_part=lead_part, tacet=True))
    assert notes, f"a {family} solo led by part {lead_part} sounds its figure"
    assert {n.voice for n in notes} == {lead_part}, (
        f"a {family} solo led by part {lead_part} sounds its runner v{lead_part} alone")


_PAIRED_CASES = [("spun_dialogue", _S), ("spun_dialogue", _B), ("spun_gesture", _S), ("spun_leapbass", _S)]


@pytest.mark.parametrize("grid", [_TONIC, _VV_V])
@pytest.mark.parametrize("family, lead_part", _PAIRED_CASES)
def check_the_runner_alone_is_the_paired_renders_runner(family: str, lead_part: int, grid: str) -> None:
    """The same span, laned, rendered sounding (its family's pair) and tacet (the runner alone): the runner's notes
    -- pitch, onset, duration, degree and key -- are equal, and the pair sounds its walk too."""
    runner = lead_part
    paired = _notes(_span(family=family, lead_part=lead_part, tacet=False, grid=grid), grid=grid)
    alone = _notes(_span(family=family, lead_part=lead_part, tacet=True, grid=grid), grid=grid)
    assert {n.voice for n in paired} == {0, 1}, "the sounding span renders its pair"
    assert alone == [n for n in paired if n.voice == runner]


@pytest.mark.parametrize("family, lead_part", _PAIRED_CASES)
def check_the_v_of_v_raise_stands_in_the_pair_and_alone(family: str, lead_part: int) -> None:
    """The V/V fixture exercises the raise the joint spelling could suppress: the runner sounds F# in the V/V bar,
    alone and paired, and no voice of the pair sounds an F natural there -- the natural `spell_lines` would read to
    suppress it (the second voice excludes the slot's raised pitch class)."""
    runner = lead_part
    paired = _notes(_span(family=family, lead_part=lead_part, tacet=False, grid=_VV_V), grid=_VV_V)
    alone = _notes(_span(family=family, lead_part=lead_part, tacet=True, grid=_VV_V), grid=_VV_V)
    vv = [n for n in paired if n.onset < _BAR]
    assert any(n.pitch % 12 == _F_SHARP for n in alone if n.onset < _BAR), (
        f"the {family} runner led by part {lead_part} sounds no F# in its V/V bar: the fixture exercises no raise")
    assert not [n for n in vv if n.pitch % 12 == _F_NATURAL], (
        f"the {family} pair led by part {lead_part} sounds an F natural in its V/V bar, which suppresses the "
        f"runner's F#")
    assert {n.voice for n in vv} == {runner, 1 - runner}


@pytest.mark.parametrize("door", [_EMPTY_DOOR, _NO_DOOR])
def check_a_tacet_dialogue_span_renders_with_no_lane_for_its_walk(door: str) -> None:
    """No lane is read on a T span: the runner-alone branch precedes the family, whose peer reads its lanes
    eagerly."""
    notes = _notes(_span(family="spun_dialogue", tacet=True, door=door))
    assert notes and {n.voice for n in notes} == {0}


@pytest.mark.parametrize("door, match", [
    (_EMPTY_DOOR, re.escape("the lane door holds voices [] but not its walk voice v1")),
    (_NO_DOOR, "its moving peer has no planned window")])
def check_the_same_span_sounding_with_no_lane_for_its_walk_is_refused(door: str, match: str) -> None:
    """Must-reject: sounding, the dialogue's peer needs its walk lanes, and `_walk_lanes` refuses the span."""
    with pytest.raises(AssertionError, match=match):
        _notes(_span(family="spun_dialogue", tacet=False, door=door))


def check_a_span_with_no_planned_texture_is_refused() -> None:
    """Must-reject: the render reads the texture to know whether the walk sounds (L021)."""
    with pytest.raises(AssertionError, match="span at bar 1 carries no planned texture"):
        _notes(replace(_span(family="spun_dialogue", tacet=False), texture=None))


def check_figure_seat_refuses_a_develop_span_with_no_trajectory() -> None:
    """Must-reject: the develop lift is planned (`DEVELOP_HOME_LIFT`), so `figure_seat` -- the runner-alone
    window's seat, as it is the pair's figure half -- refuses a develop span carrying no register trajectory; the
    same span with its trajectory seats (the accept half)."""
    spec = _span(family="spun_dialogue", tacet=True)
    assert key_pos_midi("C")(figure_seat(spec=replace(spec, spun_develop="descend"), **_seat_args())) == 72, (
        "a develop span with its trajectory seats the figure's root at the planned 72")
    bare = replace(spec, spun_develop="descend", gait_variant=replace(spec.gait_variant, register_targets=()))
    with pytest.raises(AssertionError, match="sets spun_develop='descend' but carries no register trajectory"):
        figure_seat(spec=bare, **_seat_args())


def _seat_args() -> dict[str, object]:
    """`figure_seat`'s window arguments for the tonic bar 1 of a soprano-led span on the keyboard."""
    up, down = cell_reach(_CELL.intervals)
    return dict(slot=a_slot(), bar=1, frame_key="C", fig_inst=_SCORING.assignments[0], up=up, down=down)


_NO_TRAJECTORY: str = re.escape(
    "the span at bar 1 carries no figure register trajectory: every span of a spun Form is stamped by "
    "planner.figure_register_trajectory.stamp_figure_register before it is seated")


@pytest.mark.parametrize("variant", ["empty", "none"])
def check_figure_seat_refuses_any_span_with_no_trajectory(variant: str) -> None:
    """Must-reject (K4): a span with no develop mode and no register trajectory -- an empty one, or no gait variant
    at all -- is refused at the seat, where it once fell back to its rank's fixed target and seated off the plan.
    The accept half: the same span with its trajectory seats at the planned 72 (the check above)."""
    spec = _span(family="spun_dialogue", tacet=True)
    bare = replace(spec, gait_variant=None if variant == "none" else replace(spec.gait_variant, register_targets=()))
    with pytest.raises(AssertionError, match=_NO_TRAJECTORY):
        figure_seat(spec=bare, **_seat_args())


def check_fig_register_target_reads_the_plan_and_refuses_a_span_without_one() -> None:
    """The figure's per-bar target is the trajectory's own entry for the absolute bar (bar 2 reads the second);
    a span with none is refused by name, and a bar past the trajectory is a planner bug, refused too."""
    spec = replace(_span(family="spun_dialogue", tacet=True), gait_variant=a_variant(register_targets=(70, 65)))
    assert [fig_register_target(spec=spec, bar=bar) for bar in (1, 2)] == [70, 65]
    with pytest.raises(AssertionError, match=_NO_TRAJECTORY):
        fig_register_target(spec=replace(spec, gait_variant=a_variant()), bar=1)
    with pytest.raises(AssertionError, match=_NO_TRAJECTORY):
        fig_register_target(spec=replace(spec, gait_variant=None), bar=1)
    with pytest.raises(AssertionError, match="bar 3 has no figure register target"):
        fig_register_target(spec=spec, bar=3)


def check_a_seed_into_a_tacet_span_is_refused() -> None:
    """Must-reject (S1.5a): nothing threads into a T span. `render_spun_span` refuses a seed position where it builds
    no second voice, and the delegate refuses a seeded decision on a runner-alone span; the same span unseeded
    renders, and closes its runner alone (the accept half)."""
    spec = _span(family="spun_dialogue", tacet=True)
    render = dict(spec=spec, scoring=_SCORING, bar_length=_BAR, metre=(4, 4), harmonic_grid=_GRIDS[_TONIC],
                  second_voice=None, label="SpunRunnerAlone", carry=empty_carry(voice_count=2))
    with pytest.raises(AssertionError, match="nothing threads into a T span"):
        render_spun_span(**render, seed_pos=40)
    with pytest.raises(AssertionError, match="span at bar 1 was handed a companion seed"):
        _notes(spec, seed=CompanionSeed(decision=SEEDED, pos=40))
    alone = render_spun_span(**render, seed_pos=None)
    assert alone.notes and set(alone.closes) == {_S}


def check_a_tacet_parallel_span_is_refused() -> None:
    """Must-reject: a `spun_parallel` span opens its figure on the root for its shadow's sake, and the runner-alone
    render opens it ordinarily -- a D.solo may not draw the family until that figure option is stated."""
    with pytest.raises(AssertionError, match="a spun_parallel span opens its figure on the root"):
        _notes(_span(family="spun_parallel", tacet=True))
