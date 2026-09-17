"""The break-event CLASSIFIER of the prelude break-grammar mine (prelude_break_plan.md S3.3,
made rigorous for S5.2): which of the five FORM events a piece carries, and where.

Read over a piece's 4-bar windows with the CLOSING window dropped (every prelude collapses
into its cadence; the close is universal, not an event). The opening window is the baseline
every event is measured against, so a piece needs an opening window and at least one later
body window or it is too short to classify (returned as None, counted by the caller).

The five events and their crest window:
  swell       a later body window's density >= SWELL_RATIO x the opening's; crest = the peak
  migration   a treble-led opening and a later body window where the bass out-onsets the
              treble; crest = the first such window
  loosening   homorhythm falls by >= LOOSENING_DROP from the opening; crest = the minimum
  seam        the last body window's bass onsets >= SEAM_RATIO x the median bass onsets of
              the body windows before it (BWV 850's 16 -> 32)
  staircase   a SUSTAINED gear-up: the window's currency class is faster than the previous
              window's AND either the next window (body or closing) keeps it or the window
              overlaps the far-point key area; crest = the last such step
A piece with none of the five is FLAT. `at_far_point` is whether the crest window overlaps
the piece's far-point key area, the relation the S5.2 prediction is made on.
"""
from __future__ import annotations

from dataclasses import dataclass
from statistics import median

from analysis.form.break_windows import WindowNumbers
from common.currency import faster

SWELL_RATIO: float = 1.25
LOOSENING_DROP: float = 0.25
SEAM_RATIO: float = 1.6
MIN_BODY_WINDOWS: int = 2
EVENT_KINDS: tuple[str, ...] = ("swell", "migration", "loosening", "seam", "staircase")


@dataclass(frozen=True)
class BreakEvent:
    kind: str
    lo: int              # the crest window's bars
    hi: int
    at_far_point: bool


def overlaps(*, lo: int, hi: int, far: tuple[int, int] | None) -> bool:
    """Whether bars lo..hi share a bar with the far-point area `far` (None: no far point)."""
    return far is not None and lo <= far[1] and far[0] <= hi


def _event(kind: str, w: WindowNumbers, far: tuple[int, int] | None) -> BreakEvent:
    assert kind in EVENT_KINDS, f"_event: {kind!r} is not a break-event kind"
    return BreakEvent(kind=kind, lo=w.lo, hi=w.hi, at_far_point=overlaps(lo=w.lo, hi=w.hi, far=far))


def _staircase(windows: list[WindowNumbers], body: int, far: tuple[int, int] | None) -> BreakEvent | None:
    """The last sustained gear-up among the body windows 1..body-1, or None."""
    crest: WindowNumbers | None = None
    for i in range(1, body):
        w, prev = windows[i], windows[i - 1]
        if not faster(w.currency, prev.currency):
            continue
        held: bool = i + 1 < len(windows) and windows[i + 1].currency == w.currency
        if held or overlaps(lo=w.lo, hi=w.hi, far=far):
            crest = w
    return None if crest is None else _event("staircase", crest, far)


def classify(*, windows: list[WindowNumbers], far: tuple[int, int] | None) -> list[BreakEvent] | None:
    """The piece's break events in EVENT_KINDS order; [] for a flat piece; None when too short."""
    body: int = len(windows) - 1
    if body < MIN_BODY_WINDOWS:
        return None
    opening, later = windows[0], windows[1:body]
    events: list[BreakEvent] = []
    peak = max(later, key=lambda w: w.notes_per_bar)
    if peak.notes_per_bar >= SWELL_RATIO * opening.notes_per_bar:
        events.append(_event("swell", peak, far))
    if opening.treble > opening.bass:
        crossed = [w for w in later if w.bass > w.treble]
        if crossed:
            events.append(_event("migration", crossed[0], far))
    low = min(later, key=lambda w: w.homorhythm)
    if low.homorhythm <= opening.homorhythm - LOOSENING_DROP:
        events.append(_event("loosening", low, far))
    before_last = [w.bass for w in windows[:body - 1]]
    if median(before_last) > 0 and windows[body - 1].bass >= SEAM_RATIO * median(before_last):
        events.append(_event("seam", windows[body - 1], far))
    stair = _staircase(windows, body, far)
    if stair is not None:
        events.append(stair)
    return events
