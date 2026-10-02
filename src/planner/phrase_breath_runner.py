"""FILL 1 builds a phrase breath at source (stage BR, the BR design's S4, S6): the runner's part of the breath, from P
to the release, and its resolution `BreathTouch`, which every window the breath touches carries.

`runner_breath` reads one `PhraseBreath` (stamped before fill 1, `planner.phrase_breath_plan`) against the runner's
windows: its runner part (the one sounding W), the window P lies in and W, each at its bar's planned shift. Then, per
tier (S4.3's collision table):

- the full comma: `phrase_breath_comma.full_comma` -- a runner below HOLDS the dominant root and lands on the tonic
  root; a runner above walks 2 -> 7 -> 1 into the tonic;
- the thinning comma: `phrase_breath_thinning.thinning_comma` -- the comma into the arrival, then the settle;
- plain: `plain` below -- the approach from the window's opening, built toward the landing on W's own chord (an upper
  runner on the third, else the root; a lower one on the root), the landing at the planned seat;
- the RESIDUAL (session item 7, critique 2 build m5 / music m7): a runner whose approach is ONE note on its landing
  pitch lands at P and holds to the release while the principal carries the motion over P -- confined to ONE window
  and to a principal that can carry; otherwise refused (L030) with the fix named.

The runner carries the approach rhythm over P where it walks it, else the principal does (`BreathTouch.carrier`).
The windows themselves are written by the runner plan (`planner.spun_runner_plan`): today's builder with its limit at
P, the breath's notes from P on, the hold continued.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass

from common.constants_breath import (
    BREATH_CARRIER_PRINCIPAL,
    BREATH_CARRIER_RUNNER,
    BREATH_MEMBER_ROOT,
    BREATH_MEMBER_THIRD,
    BREATH_MODE_APPROACH,
    BREATH_MODE_LANDS_AT_P,
    BREATH_TIER_COMMA,
    BREATH_TIER_PLAIN,
    BREATH_TIER_THINNING,
)
from common.constants_figuration import (
    DIATONIC_DEGREE_COUNT,
    FIGURE_FAMILY_CORUN,
    FIGURE_FAMILY_GESTURE,
    FIGURE_FAMILY_PARALLEL,
    FIGURE_FAMILY_SUSPENSION,
)
from common.domain_breath import BreathTouch, PhraseBreath
from common.domain_figure_entry import FigureEntry
from common.domain_line_plan import RawNote
from planner.phrase_breath_approach import ApproachFrame, approach_rhythm, approach_walk, window_opening
from planner.phrase_breath_clausula import land_upper, lower_clausula, put_last
from planner.phrase_breath_comma import full_comma
from planner.phrase_breath_seat import anchor, raw_note, same_position
from planner.phrase_breath_thinning import thinning_comma
from planner.spun_runner_geometry import RunnerWindow, seat

# The principal families that cannot carry the approach over P for a runner landing at P: the held support and the
# suspension hold, the parallel shadow has no figure to shadow over a held note (S4.3), and the co-runner has no
# ranking to carry it (A3b, output/nvoice_parts/a3b/design.md S4.1).
_CANNOT_CARRY: frozenset[str] = frozenset({FIGURE_FAMILY_GESTURE, FIGURE_FAMILY_SUSPENSION, FIGURE_FAMILY_PARALLEL,
                                         FIGURE_FAMILY_CORUN})


@dataclass(frozen=True)
class RunnerBreath:
    """The runner's part of one breath: its *part*, its notes from P to the release (each in its own window's span
    coordinates, onset-ordered) and the resolution every touched window carries."""
    part: int
    notes: tuple[RawNote, ...]
    touch: BreathTouch


def runner_breath(*, breath: PhraseBreath, parts: Mapping[int, list[RunnerWindow]],
                  entries: Mapping[int, FigureEntry]) -> RunnerBreath:
    """The runner's part of *breath* over its windows (*parts*: each runner part's windows in time order) at the
    planned voice-led *entries* (keyed by bar; none where the texture rotates)."""
    frame = approach_frame(breath=breath, parts=parts, entries=entries)
    notes, mode, member = _TIERS[breath.tier](frame)
    thinning = breath.tier == BREATH_TIER_THINNING
    return RunnerBreath(part=frame.part, notes=tuple(notes), touch=BreathTouch(
        breath=breath, runner_mode=mode, runner_member=member, approach_rhythm=frame.rhythm,
        carrier=BREATH_CARRIER_RUNNER if mode == BREATH_MODE_APPROACH else BREATH_CARRIER_PRINCIPAL,
        continuation_rhythm=approach_rhythm(cell=frame.landing.frame.cell, felt=breath.felt) if thinning else None,
        slowed=frame.rhythm != frame.approach.frame.cell.durations, opening=opening_member(frame, notes[0])))


def opening_member(frame: ApproachFrame, first: RawNote) -> int:
    """The member, over the approach window's planned seat, the runner's *first* note from P sounds (the trace's)."""
    pos = same_position(frame.approach, first[2])
    assert first[0] == frame.breath.approach and pos is not None, (
        f"bar {frame.breath.bar}: the runner's breath opens with {first}, not a note of its approach window's key at P "
        f"{frame.breath.approach} -- fill 1 builds the breath from P (BR S4.2)")
    return (pos - seat(frame.approach, frame.approach_shift)) % DIATONIC_DEGREE_COUNT


def touches(breath: PhraseBreath, rw: RunnerWindow) -> bool:
    """Whether *breath* touches the window: it overlaps [P, barline)."""
    return rw.bounds[1] > breath.approach and rw.bounds[0] < breath.barline


def landing_window(*, breath: PhraseBreath, parts: Mapping[int, list[RunnerWindow]]) -> tuple[int, RunnerWindow]:
    """The breath's runner part and the one runner window holding its landing (fill 1's carry reads the part)."""
    held = [(part, rw) for part, rws in parts.items() for rw in rws
            if rw.bar == breath.bar and rw.bounds[0] <= breath.landing < rw.bounds[1]]
    assert len(held) == 1, (
        f"bar {breath.bar}: {len(held)} runner windows hold the breath's landing {breath.landing}: a phrase end "
        f"breathes only in a spun, accompanied span with one runner (phrase_breath_suit)")
    return held[0]


def approach_frame(*, breath: PhraseBreath, parts: Mapping[int, list[RunnerWindow]],
                   entries: Mapping[int, FigureEntry]) -> ApproachFrame:
    """The breath as its runner reads it: the one runner window holding the landing, and its part's window holding P."""
    part, landing = landing_window(breath=breath, parts=parts)
    into = [rw for rw in parts[part] if rw.bounds[0] <= breath.approach < rw.bounds[1]]
    assert len(into) == 1, (
        f"bar {breath.bar}: the approach at {breath.approach} lies in no window of the runner v{part}: the window "
        f"before the landing is another part's turn, which phrase_breath_suit refuses (BR S3.3)")
    return ApproachFrame(breath=breath, part=part, approach=into[0], landing=landing,
                         approach_shift=window_shift(into[0], entries), landing_shift=window_shift(landing, entries),
                         opening=window_opening(into[0], entries.get(into[0].bar)),
                         rhythm=approach_rhythm(cell=into[0].frame.cell, felt=breath.felt))


def window_shift(rw: RunnerWindow, entries: Mapping[int, FigureEntry]) -> int:
    """The octaves *rw*'s bar's planned voice-led entry moves its seat (0 where the bar has none)."""
    return 0 if rw.bar not in entries else entries[rw.bar].shift


def plain(frame: ApproachFrame) -> tuple[list[RawNote], str, int]:
    """The runner's notes from P, its mode and its landing member at a plain breath."""
    b, rw_a, rw_w = frame.breath, frame.approach, frame.landing
    upper = rw_w.frame.texture.runner_above
    member = BREATH_MEMBER_THIRD if upper else BREATH_MEMBER_ROOT
    land = anchor(rw_w, frame.landing_shift, member)
    if land is None and upper:
        member, land = BREATH_MEMBER_ROOT, anchor(rw_w, frame.landing_shift, BREATH_MEMBER_ROOT)
    assert land is not None, (
        f"bar {b.bar}: the planned seat keeps no landing tone in compass -- re-seat the bar's register (BR S4.2)")
    walk = approach_walk(frame=frame, end=b.landing, comma=False)
    if len(walk) == 1 and rw_a.frame.pos_midi(walk[0][2]) == rw_w.frame.pos_midi(land):
        return residual(frame, land=land), BREATH_MODE_LANDS_AT_P, member
    if upper:
        member, land, last = land_upper(rw=rw_w, shift=frame.landing_shift, last_midi=rw_a.frame.pos_midi(walk[-1][2]),
                                        prev_midi=rw_a.frame.pos_midi(walk[-2][2]) if len(walk) > 1 else None,
                                        settle=False)
        walk = walk if last is None else put_last(walk, rw_from=rw_a, rw_to=rw_w, pos=last, landing=land, felt=b.felt)
    else:
        walk = lower_clausula(walk, rw_from=rw_a, rw_to=rw_w, land=land, felt=b.felt)
    notes = [raw_note(rw_a, o, o + d, p) for o, d, p in walk]
    return notes + [raw_note(rw_w, b.landing, b.release, land)], BREATH_MODE_APPROACH, member


def residual(frame: ApproachFrame, *, land: int) -> list[RawNote]:
    """The runner landing at P on *land*, held to the release, where its one approach note IS its landing."""
    b, rw = frame.breath, frame.landing
    assert (frame.approach.bar, frame.approach.w) == (rw.bar, rw.w), (
        f"bar {b.bar}: the runner's one approach note is its landing, but P ({b.approach}) and the landing "
        f"({b.landing}) lie in different windows: the approach window is shorter than a felt beat -- the phrase end's "
        f"approach needs its own window, or the phrase end is unsuitable (BR S4.3)")
    assert rw.frame.spec.figure_family not in _CANNOT_CARRY, (
        f"bar {b.bar}: the runner lands at P and its principal ({rw.frame.spec.figure_family}) cannot carry the "
        f"approach over P -- the phrase end's approach needs its own window, or the phrase end is unsuitable (BR S4.3)")
    return [raw_note(rw, b.approach, b.release, land)]


_TIERS: dict[str, Callable[[ApproachFrame], tuple[list[RawNote], str, int]]] = {
    BREATH_TIER_COMMA: full_comma, BREATH_TIER_THINNING: thinning_comma, BREATH_TIER_PLAIN: plain}
