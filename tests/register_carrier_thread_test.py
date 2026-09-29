"""S2 carrier-thread STAMP-side AND READ-side coverage (register_authority_specs.md S13.7,
#0338 item 2), on the LANE DOOR since prelude_voices.md S1.0 C14.

The campaign's sole render seam -- the planner stamps the WALK/support voice's seat per chord window
onto each figuration spec's DEDICATED `GaitVariant.lanes` (`attach_register_plan`: `plan_lanes`
reads the solved script, `stamp_lanes` writes the door; before C14 the per-bar `walk_targets` /
`walk_window` pair), and the spun seat (`register.support_seat.pair_seats`) reads it -- was verified
only by the unrepeatable manual Bb battery, which E008 bars as a golden replay. These pin BOTH halves
as deterministic units:

- STAMP: `plan_lanes` lifts the solved script's walk window per SPUN bar into a first-window lane
  and gives a non-spun or TACET bar NO lane (the spun seat never reads one there); `stamp_lanes`
  writes the door and leaves the figure trajectory (`register_targets`) and the gait `bass_targets`
  UNTOUCHED -- the exact overload the Chaz S2 review vetoed -- and refuses a spec with no
  gait_variant (L021).
- READ: `pair_seats` seats the SUPPORT off its window's lane (a higher walk seat lifts the support
  octave; the FIGURE base is independent -- it keeps its own trajectory), and a scripted window with
  no lane is refused rather than seated at 0.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import FigurationSpec, GestureCell, HarmonicSlot
from common.domain_lane import WindowLane
from common.domain_plan import GaitVariant
from common.domain_register import BarWindow, RegisterScript
from common.testing.dto_builders import a_scoring, a_seat_targets, a_textured
from common.voice_layout import from_scoring
from planner.register_lanes import plan_lanes, stamp_lanes
from register.support_seat import pair_seats
from register.seat_window import cell_reach
from register.span_frame import seat_target, span_roles

_BL = Fraction(1)
_Q = Fraction(1, 8)
_CELL = GestureCell(intervals=(2, 2, 2, -2), durations=(_Q,) * 5)
_TOTAL_BARS = 8


def _spun_fig(start_bar: int) -> FigurationSpec:
    return FigurationSpec(start_bar=start_bar, bars=4, from_key="C", lead_voice=0,
                          progression=(1, 4, 5, 1), spun_cell=_CELL)


def check_plan_lanes_reads_the_script_per_spun_bar_and_lanes_nothing_else() -> None:
    """The solved script hands `plan_lanes` a per-bar walk seat; it lifts (target, lo, hi) into a
    first-window lane for every SPUN bar and gives no lane elsewhere. A TACET bar (script window None)
    inside the span gets none either -- the spun seat must never read a seat for a bar the DP declined.
    Falsifiable: a reader that forward-fills the last window, or that seats a TACET bar, lanes bar 3;
    one that ignores the span lanes bars 5..8."""
    scoring = a_scoring()
    # a lone spun span over bars 1..4, seated as the texture planner stamps it: the walk is its principal
    fig = a_textured(spec=_spun_fig(1), scoring=scoring)
    walk = fig.texture.principal
    seated = {1: BarWindow(target=55, lo=50, hi=70),
              2: BarWindow(target=56, lo=51, hi=71),
              4: BarWindow(target=58, lo=53, hi=73)}
    script = RegisterScript(bars={walk: tuple(seated.get(b) for b in range(1, _TOTAL_BARS + 1))}, events=())

    lanes = plan_lanes(script=script, figurations=[fig], scoring=scoring, total_bars=_TOTAL_BARS, bar_length=_BL)

    assert lanes == {walk: {(b, 0): WindowLane(target=w.target, lo=w.lo, hi=w.hi, derived=False)
                            for b, w in seated.items()}}


def check_plan_lanes_skips_a_non_spun_span_entirely() -> None:
    """A figuration spec with no `spun_cell` (the ground re-barred, a pedal span) gets no lane even
    though the script windows its bars -- the same `spun_cell is None` skip the read side uses.
    Falsifiable: dropping the skip lanes them."""
    scoring = a_scoring()
    layout = from_scoring(scoring=scoring)
    non_spun = FigurationSpec(start_bar=1, bars=4, from_key="C", lead_voice=0,
                              progression=(1, 4, 5, 1))          # spun_cell defaults None
    walk = span_roles(spec=non_spun, layout=layout).walk_voice
    script = RegisterScript(bars={walk: (BarWindow(target=55, lo=50, hi=70),) * _TOTAL_BARS}, events=())
    assert plan_lanes(script=script, figurations=[non_spun], scoring=scoring, total_bars=_TOTAL_BARS,
                      bar_length=_BL) == {}


def _a_gait_variant() -> GaitVariant:
    """A carrier already bearing a FIGURE trajectory (`register_targets`) and a gait `bass_targets`
    -- the two neighbours the lane door must not overload."""
    return GaitVariant(motif_rank=0, secondary_rank=0, rhythm_plan_rank=0, cadence_rank=0,
                       peak_fraction=Fraction(1, 2), peak_steps=1,
                       register_targets=(60, 62, 64), bass_targets=(48, 50, 52))


def check_stamp_lanes_writes_the_dedicated_door_and_preserves_its_neighbours() -> None:
    """`stamp_lanes` writes `lanes` and touches nothing else -- the figure trajectory and the gait bass
    trajectory survive byte-identical (the Chaz S2 review's dedicated field, NOT `bass_targets`).
    Falsifiable: an implementation that reused `bass_targets` for the walk seat would move it off
    (48, 50, 52)."""
    gv = _a_gait_variant()
    lanes = {1: {(1, 0): WindowLane(target=55, lo=50, hi=70, derived=False),
                 (3, 0): WindowLane(target=57, lo=52, hi=72, derived=False)}}
    out = stamp_lanes(gv=gv, lanes=lanes)
    assert out.lanes == lanes
    assert out.register_targets == gv.register_targets    # figure trajectory untouched
    assert out.bass_targets == gv.bass_targets            # gait bass untouched -- a DEDICATED field


def check_stamp_lanes_refuses_a_spec_with_no_gait_variant() -> None:
    """L021: a figuration spec reaching the lane stamp with no gait_variant is a planner-order bug
    (stamp_figure_register must run first in build_spans), never a render fallback."""
    with pytest.raises(AssertionError, match="no gait_variant"):
        stamp_lanes(gv=None, lanes={})


# ---- READ side (`pair_seats` seats the support off its window's lane) -------------------------

def _slot_C_tonic() -> HarmonicSlot:
    return HarmonicSlot(start=Fraction(0), end=_BL, local_key="C", function="T", numeral="I",
                        root_pc=0, chord_pcs=frozenset({0, 4, 7}),
                        raised_natural_pcs=frozenset(), is_dominant_prep=False)


def _pair_seats_with_walk_seat(walk_seat: int | None) -> tuple[int, int]:
    """Call `pair_seats` for a single scripted spun bar whose walk voice's only lane is *walk_seat*
    (None: the door holds a lane for ANOTHER bar only, so the rendered window has none).
    The figure's trajectory is stamped flat at its runner's seat target (K4: the planner owns the
    figure's octave, so a span with none is refused), so the figure keeps its planned target and only
    the SUPPORT can respond to the walk seat -- the point under test."""
    scoring = a_scoring()
    layout = from_scoring(scoring=scoring)
    bare = FigurationSpec(start_bar=1, bars=1, from_key="C", lead_voice=0, progression=(1,), spun_cell=_CELL,
                          gait_variant=GaitVariant(motif_rank=0, secondary_rank=0, rhythm_plan_rank=0,
                                                   cadence_rank=0, peak_fraction=Fraction(1, 2), peak_steps=1))
    roles = span_roles(spec=bare, layout=layout)
    key = (1, 0) if walk_seat is not None else (2, 0)
    lanes = {roles.walk_voice: {key: WindowLane(target=48 if walk_seat is None else walk_seat, lo=0, hi=127,
                                                derived=False)}}
    fig_target = seat_target(seats=a_seat_targets(), part=roles.fig_voice, runner=roles.fig_voice)
    spec = replace(bare, gait_variant=replace(stamp_lanes(gv=bare.gait_variant, lanes=lanes),
                                              register_targets=(fig_target,)))
    up, down = cell_reach(_CELL.intervals)
    return pair_seats(slot=_slot_C_tonic(), spec=spec, bar=1, w=0, roles=roles, frame_key="C",
                      fig_inst=scoring.assignments[roles.fig_voice],
                      sup_inst=scoring.assignments[roles.walk_voice], up=up, down=down)


def check_pair_seats_seats_the_support_from_its_lane_and_leaves_the_figure() -> None:
    """The scripted read: `pair_seats` seats the SUPPORT off its window's lane -- a walk seat an
    octave lower drops the support to a lower octave -- while the FIGURE base is unchanged (the
    figure keeps its own trajectory; only the walk/support voice is scripted at S2, S13.7). Each lane is a C
    root seat clearing the figure, as the walk DP's lanes are since S1.3 (the support seats on it).
    Falsifiable: a seat that ignored the lane (the legacy role target plus the lift) would
    return the SAME support base for both walk seats."""
    fig_low, sup_low = _pair_seats_with_walk_seat(36)
    fig_high, sup_high = _pair_seats_with_walk_seat(48)
    assert sup_low < sup_high, (sup_low, sup_high)      # the support octave tracks the walk seat
    assert fig_low == fig_high                          # the figure base is independent of the walk


def check_pair_seats_refuses_a_scripted_window_with_no_lane() -> None:
    """Chaz S2 review must-reject: on the scripted path (lanes stamped) a rendered window with no lane
    means the DP declined to seat this spun bar -- `pair_seats` throws rather than seating at MIDI 0.
    The fault is in attach_register_plan / build_dp_spans / register_lanes, never a render fallback."""
    with pytest.raises(AssertionError, match="bar 1 window 0: .* no lane .*never seat at 0"):
        _pair_seats_with_walk_seat(None)
