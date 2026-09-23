"""The LANE DOOR (prelude_voices.md S4.5, S10 C14): the register plan's per-voice, per-window seat, stamped on
every figuration spec's `GaitVariant.lanes`, where the render reads it.

It took over `register_driver_step`'s `_walk_targets` / `_stamp_walk` (the per-bar walk seat and window of
register_authority_specs.md S13.7). The walk/support voice of every SPUN bar gets a w=0 lane from the solved
script's first window -- the DP seat and its bounds, exactly what `walk_targets`/`walk_window` carried -- and
at a split bar a DERIVED lane per later window (`RegisterScript.later`, S1.0 C12). A TACET or non-spun bar
gets no lane, and the spun seat refuses to render a scripted window without one: it never seats at 0. The
door is keyed by voice, so across a carrier swap each span reads its own walk voice's lanes. No renderer
imports this module (register_wiring_test): the render reads what the plan stamped.
"""
from dataclasses import replace
from fractions import Fraction
from types import MappingProxyType

from common.domain import FigurationSpec, Scoring
from common.domain_lane import LaneDoor, WindowLane
from common.domain_plan import GaitVariant
from common.domain_register import RegisterScript
from common.voice_layout import from_scoring
from register.span_frame import span_roles


def plan_lanes(*, script: RegisterScript, figurations: list[FigurationSpec], scoring: Scoring,
               total_bars: int, bar_length: Fraction) -> dict[int, dict[tuple[int, int], WindowLane]]:
    """The lane door off the solved script: each spun bar's walk voice, its first window then its later ones."""
    layout = from_scoring(scoring=scoring)
    lanes: dict[int, dict[tuple[int, int], WindowLane]] = {}
    for fg in figurations:
        if fg.spun_cell is None:
            continue
        walk = span_roles(spec=fg, layout=layout).walk_voice
        for bar in range(max(fg.start_bar, 1), min(fg.start_bar + fg.bars, total_bars + 1)):
            lanes.setdefault(walk, {}).update(_bar_lanes(script=script, voice=walk, bar=bar, bar_length=bar_length))
    return lanes


def _bar_lanes(*, script: RegisterScript, voice: int, bar: int,
               bar_length: Fraction) -> dict[tuple[int, int], WindowLane]:
    """One bar's lanes for *voice*: none where the script leaves it TACET."""
    first = script.window(voice=voice, bar=bar, bar_length=bar_length, onset=(bar - 1) * bar_length)
    if first is None:
        return {}
    out = {(bar, 0): WindowLane(target=first.target, lo=first.lo, hi=first.hi, derived=False)}
    w = 1
    while (voice, bar, w) in script.later:
        later = script.later[(voice, bar, w)]
        out[(bar, w)] = WindowLane(target=later.target, lo=later.lo, hi=later.hi, derived=True)
        w += 1
    return out


def stamp_lanes(*, gv: GaitVariant | None, lanes: LaneDoor) -> GaitVariant:
    """Stamp the lane door on a figuration spec's GaitVariant, read-only (every spec shares the one door),
    keeping the figure trajectory (`register_targets`) and the gait `bass_targets` untouched -- a DEDICATED
    field (Chaz S2 review). A stamped door, even an empty one, marks the scripted path. The gait_variant is
    present -- stamp_figure_register runs first in build_spans -- so a missing one is a planner-order bug,
    not a render fallback (L021)."""
    assert gv is not None, (
        "a figuration spec reached attach_register_plan with no gait_variant; the figure register "
        "trajectory (stamp_figure_register) must run in build_spans before the register plan.")
    return replace(gv, lanes=MappingProxyType({v: MappingProxyType(dict(door)) for v, door in lanes.items()}))
