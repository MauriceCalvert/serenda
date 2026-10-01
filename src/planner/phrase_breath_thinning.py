"""The THINNING COMMA as the runner builds it (stage BR, the BR design's S3.3, S4.2): V -> I into a tonic window
longer than two felt beats -- one arrival with a settle. The bass lands on the tonic at the arrival `a` (W's start)
and holds; the upper part resolves the leading tone there and settles into its own landing a felt beat later, at `t`;
both release together.

- A runner BELOW its principal: the comma's hold into `a`, the tonic root from `a` (`phrase_breath_comma.runner_hold`).
- A runner ABOVE: the comma's approach into the leading tone at `a` (`upper_into`), the tonic at `a` at W's planned seat
  (LT -> T), then the continuation over [a, t): W's span cell in the slowed rhythm tiled from `a` on W's rotation from
  its root, never sounding the held tonic root after the resolution, built toward its landing at `t` as a plain upper
  approach (the clausula, no repeat into it), landing on W's third (its root where the seat keeps none).
"""
from __future__ import annotations

from common.constants_breath import BREATH_MEMBER_ROOT, BREATH_MODE_APPROACH, BREATH_MODE_HOLD
from common.domain_line_plan import RawNote
from planner.phrase_breath_approach import ApproachFrame, approach_rhythm, avoid_root, tiled
from planner.phrase_breath_clausula import land_upper, no_repeat
from planner.phrase_breath_comma import runner_hold, tonic_of, upper_into
from planner.phrase_breath_seat import Placed, raw_note
from planner.spun_runner_geometry import rotation


def thinning_comma(frame: ApproachFrame) -> tuple[list[RawNote], str, int]:
    """The runner's notes from P, its mode and its landing member at a thinning comma."""
    if not frame.landing.frame.texture.runner_above:
        return runner_hold(frame), BREATH_MODE_HOLD, BREATH_MEMBER_ROOT
    b, rw = frame.breath, frame.landing
    member, land, cont = continuation(frame)
    notes = [raw_note(frame.approach, o, o + d, p) for o, d, p in upper_into(frame)]
    notes += [raw_note(rw, o, o + d, p) for o, d, p in cont]
    return notes + [raw_note(rw, b.landing, b.release, land)], BREATH_MODE_APPROACH, member


def continuation(frame: ApproachFrame) -> tuple[int, int, list[Placed]]:
    """(the upper landing member, its anchor, the continuation over [arrival, landing) in W's coordinates: the
    resolution first, the clausula last)."""
    b, rw, shift = frame.breath, frame.landing, frame.landing_shift
    assert b.arrival is not None, f"bar {b.bar}: a thinning comma arrives at W's start (BR S4.1)"
    cont = tiled(rw=rw, shift=shift, rhythm=approach_rhythm(cell=rw.frame.cell, felt=b.felt),
                 anchors=rotation(rw, shift, BREATH_MEMBER_ROOT), start=b.arrival, end=b.landing)
    assert len(cont) > 1, (
        f"bar {b.bar}: the thinning comma's continuation [{b.arrival}, {b.landing}) holds the resolution alone, so "
        f"its landing cannot be reached by step -- the span's cell is too slow for its continuation (BR S4.2)")
    cont = [(cont[0][0], cont[0][1], tonic_of(frame))] + avoid_root(cont[1:], rw=rw, shift=shift, keep_last=False)
    pm = rw.frame.pos_midi
    member, land, last = land_upper(rw=rw, shift=shift, last_midi=pm(cont[-1][2]), prev_midi=pm(cont[-2][2]),
                                    settle=True)
    if last is None:
        return member, land, cont
    cont = cont[:-1] + [(cont[-1][0], cont[-1][1], last)]
    return member, land, cont[:1] + no_repeat(cont[1:], rw_from=rw, rw_to=rw, pos=last, landing=land, felt=b.felt)
