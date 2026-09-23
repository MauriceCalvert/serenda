"""S2 carrier-thread STAMP-side AND READ-side coverage (register_authority_specs.md S13.7,
#0338 item 2).

The campaign's sole render seam -- the planner stamps the WALK/support voice's per-bar seat onto
each figuration spec's DEDICATED `walk_targets`/`walk_window` pair (`attach_register_plan` =
`_walk_targets` reads the solved script, `_stamp_walk` writes the pair), and the spun seat
(`register.support_seat.pair_seats`) reads it -- was verified only by the unrepeatable manual Bb
battery, which E008 bars as a golden replay. These pin BOTH halves as deterministic units:

- STAMP: `_walk_targets` reads the solved script's walk window per SPUN bar and leaves every
  non-spun or TACET bar at the `(0, FULL_MIDI_RANGE)` sentinel the spun seat never reads;
  `_stamp_walk` writes the dedicated pair and leaves the figure trajectory (`register_targets`) and
  the gait `bass_targets` UNTOUCHED -- the exact overload the Chaz S2 review vetoed -- and refuses a
  spec with no gait_variant (L021).
- READ: `pair_seats` seats the SUPPORT off `walk_targets[bar-1]` (a higher walk seat lifts the
  support octave; the FIGURE base is independent -- it keeps its own trajectory), and the
  never-seat-at-0 assert fires on an uncovered (0) walk seat on the scripted path.
"""
from fractions import Fraction

import pytest

from common.constants import FULL_MIDI_RANGE
from common.domain import FigurationSpec, GestureCell, HarmonicSlot
from common.domain_plan import GaitVariant
from common.domain_register import BarWindow, RegisterScript
from common.testing.dto_builders import a_scoring
from common.voice_layout import from_scoring
from planner.register_driver_step import _stamp_walk, _walk_targets
from register.support_seat import pair_seats
from register.seat_window import cell_reach
from register.span_frame import span_roles

_BL = Fraction(1)
_Q = Fraction(1, 8)
_CELL = GestureCell(intervals=(2, 2, 2, -2), durations=(_Q,) * 5)
_TOTAL_BARS = 8
_SENTINEL_WINDOW = FULL_MIDI_RANGE  # `_walk_targets`' "pedal/cadence/off-span, never read by the spun seat"


def _spun_fig(start_bar: int) -> FigurationSpec:
    return FigurationSpec(start_bar=start_bar, bars=4, from_key="C", lead_voice=0,
                          progression=(1, 4, 5, 1), spun_cell=_CELL)


def check_walk_targets_reads_the_script_per_spun_bar_and_leaves_the_rest_at_the_sentinel() -> None:
    """The solved script hands `_walk_targets` a per-bar walk seat; it lifts (target, (lo, hi)) for
    every SPUN bar and leaves the sentinel elsewhere. A TACET bar (script window None) inside the
    span stays sentinel too -- the spun seat must never read a seat for a bar the DP declined.
    Falsifiable: a reader that forward-fills the last window, or that seats a TACET bar, breaks the
    bar-3 / bars-5..8 assertions."""
    scoring = a_scoring()
    layout = from_scoring(scoring=scoring)
    fig = _spun_fig(1)                                   # a lone spun span over bars 1..4
    walk = span_roles(spec=fig, layout=layout).walk_voice

    # a script for the walk voice: bars 1,2,4 seated; bar 3 TACET (None); bars 5..8 outside the span
    seated = {1: BarWindow(target=55, lo=50, hi=70),
              2: BarWindow(target=56, lo=51, hi=71),
              4: BarWindow(target=58, lo=53, hi=73)}
    windows = tuple(seated.get(b) for b in range(1, _TOTAL_BARS + 1))
    script = RegisterScript(bars={walk: windows}, events=())

    targets, wins = _walk_targets(script=script, figurations=[fig], scoring=scoring,
                                  total_bars=_TOTAL_BARS, bar_length=_BL)

    assert (targets[0], targets[1], targets[3]) == (55, 56, 58)          # spun bars seated
    assert (wins[0], wins[1], wins[3]) == ((50, 70), (51, 71), (53, 73))
    assert targets[2] == 0 and wins[2] == _SENTINEL_WINDOW               # bar 3 TACET -> sentinel
    assert all(t == 0 for t in targets[4:])                             # bars 5..8 off-span
    assert all(w == _SENTINEL_WINDOW for w in wins[4:])


def check_walk_targets_skips_a_non_spun_span_entirely() -> None:
    """A figuration spec with no `spun_cell` (the ground re-barred, a pedal span) contributes no
    walk seat: its bars stay at the sentinel even though the script would window them. Mirrors the
    same `spun_cell is None` skip the read side uses. Falsifiable: dropping the skip seats them."""
    scoring = a_scoring()
    layout = from_scoring(scoring=scoring)
    non_spun = FigurationSpec(start_bar=1, bars=4, from_key="C", lead_voice=0,
                              progression=(1, 4, 5, 1))          # spun_cell defaults None
    walk = span_roles(spec=non_spun, layout=layout).walk_voice
    windows = (BarWindow(target=55, lo=50, hi=70),) * _TOTAL_BARS
    script = RegisterScript(bars={walk: windows}, events=())

    targets, wins = _walk_targets(script=script, figurations=[non_spun], scoring=scoring,
                                  total_bars=_TOTAL_BARS, bar_length=_BL)

    assert all(t == 0 for t in targets)
    assert all(w == _SENTINEL_WINDOW for w in wins)


def _a_gait_variant() -> GaitVariant:
    """A carrier already bearing a FIGURE trajectory (`register_targets`) and a gait `bass_targets`
    -- the two neighbours the walk pair must not overload."""
    return GaitVariant(motif_rank=0, secondary_rank=0, rhythm_plan_rank=0, cadence_rank=0,
                       peak_fraction=Fraction(1, 2), peak_steps=1,
                       register_targets=(60, 62, 64), bass_targets=(48, 50, 52))


def check_stamp_walk_writes_the_dedicated_pair_and_preserves_its_neighbours() -> None:
    """`_stamp_walk` adds `walk_targets`/`walk_window` and touches nothing else -- the figure
    trajectory and the gait bass trajectory survive byte-identical (the Chaz S2 review's dedicated
    pair, NOT `bass_targets`). Falsifiable: an implementation that reused `bass_targets` for the walk
    seat would move it off (48, 50, 52)."""
    gv = _a_gait_variant()
    targets = (55, 0, 57)
    wins = ((50, 70), _SENTINEL_WINDOW, (52, 72))
    out = _stamp_walk(gv=gv, targets=targets, windows=wins)

    assert out.walk_targets == targets and out.walk_window == wins
    assert out.register_targets == gv.register_targets    # figure trajectory untouched
    assert out.bass_targets == gv.bass_targets            # gait bass untouched -- a DEDICATED pair


def check_stamp_walk_refuses_a_spec_with_no_gait_variant() -> None:
    """L021: a figuration spec reaching the walk-stamp with no gait_variant is a planner-order bug
    (stamp_figure_register must run first in build_spans), never a render fallback -- `_stamp_walk`
    throws rather than fabricating one."""
    with pytest.raises(AssertionError, match="no gait_variant"):
        _stamp_walk(gv=None, targets=(55,), windows=((50, 70),))


# ---- READ side (`pair_seats` seats the support off `walk_targets`) -----------

def _slot_C_tonic() -> HarmonicSlot:
    return HarmonicSlot(start=Fraction(0), end=_BL, local_key="C", function="T", numeral="I",
                        root_pc=0, chord_pcs=frozenset({0, 4, 7}),
                        raised_natural_pcs=frozenset(), is_dominant_prep=False)


def _pair_seats_with_walk_seat(walk_seat: int) -> tuple[int, int]:
    """Call `pair_seats` for a single scripted spun bar whose gait_variant carries `walk_seat` as
    its only walk target. register_targets stays EMPTY, so the figure keeps its fixed trajectory
    target and only the SUPPORT can respond to the walk seat -- the point under test."""
    scoring = a_scoring()
    layout = from_scoring(scoring=scoring)
    gv = GaitVariant(motif_rank=0, secondary_rank=0, rhythm_plan_rank=0, cadence_rank=0,
                     peak_fraction=Fraction(1, 2), peak_steps=1,
                     walk_targets=(walk_seat,), walk_window=(FULL_MIDI_RANGE,))
    spec = FigurationSpec(start_bar=1, bars=1, from_key="C", lead_voice=0,
                          progression=(1,), spun_cell=_CELL, gait_variant=gv)
    roles = span_roles(spec=spec, layout=layout)
    up, down = cell_reach(_CELL.intervals)
    return pair_seats(slot=_slot_C_tonic(), spec=spec, bar=1, roles=roles, frame_key="C",
                      fig_inst=scoring.assignments[roles.fig_voice],
                      sup_inst=scoring.assignments[roles.walk_voice], up=up, down=down)


def check_pair_seats_seats_the_support_from_walk_targets_and_leaves_the_figure() -> None:
    """The scripted read: `pair_seats` seats the SUPPORT off `walk_targets[bar-1]` -- a walk seat an
    octave lower drops the support to a lower octave -- while the FIGURE base is unchanged (the
    figure keeps its own trajectory; only the walk/support voice is scripted at S2, S13.7).
    Falsifiable: a seat that ignored `walk_targets` (the legacy `roles.walk_target + lift`) would
    return the SAME support base for both walk seats."""
    fig_low, sup_low = _pair_seats_with_walk_seat(40)
    fig_high, sup_high = _pair_seats_with_walk_seat(52)
    assert sup_low < sup_high, (sup_low, sup_high)      # the support octave tracks the walk seat
    assert fig_low == fig_high                          # the figure base is independent of the walk


def check_pair_seats_refuses_a_zero_walk_seat_on_the_scripted_path() -> None:
    """Chaz S2 review must-reject: on the scripted path (`walk_targets` non-empty) a 0 entry means
    the DP declined to seat this spun bar -- `pair_seats` throws rather than seating at MIDI 0. The
    fault is in attach_register_plan / build_dp_spans, never a render fallback."""
    with pytest.raises(AssertionError, match="never seat at 0"):
        _pair_seats_with_walk_seat(0)
