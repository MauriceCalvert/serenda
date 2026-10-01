"""The COMMA as the runner builds it (stage BR, the BR design's S4.2, S4.3): his exemplar's 2 -> 7 -> 1 over a held
dominant root (`invention_C_1008` bars 17 and 26: the bass holds D3 while the upper part runs C5 B4 A4 F#4 -> G4).

- `runner_hold`: a runner BELOW its principal holds the dominant root at V's planned seat
  (`rotation(rw_V, shift, root)[0]`) from P to the comma's landing -- the thinning comma's arrival -- then lands on
  the tonic root at W's planned seat (5 -> 1), held to the release. The hold that continues its part's own earlier
  strike is `planner.phrase_breath_held.continue_hold`, applied where the window is written.
- `upper_into`: a runner ABOVE its principal walks the approach into the LEADING TONE: never opening on the held root
  (`approach_walk`), never sounding it (`avoid_root`), its last note the planned tonic's step below (`tonic - 1` at
  W's planned seat, restated in V's coordinates), reached as `leading_tone_approach` says -- the whole walk on ONE
  seat: the plan admits the comma only where V's planned third IS W's planned leading tone
  (`planner.phrase_breath_one_seat`, BR.1b), and this asserts it (L030), never searching an octave.
- `leading_tone_approach` (critique 2 MAJOR 2, music m3): the note before the leading tone is a step from it or the
  tonic's upper step a third above it (`LEADING_TONE_APPROACH`, his exemplar's 2 -> 7 -> 1); any other (a repeat, a
  tritone, an octave) becomes the tonic's upper step at the leading tone's octave -- the dominant's fifth, never its
  held root.
- `full_comma`: the runner's part of a full comma -- held below, or the walk into the leading tone above and the
  tonic at the landing (both parts land on the tonic, hold, and release together).
"""
from __future__ import annotations

from common.constants_breath import (
    BREATH_MEMBER_ROOT,
    BREATH_MODE_APPROACH,
    BREATH_MODE_HOLD,
    LEADING_TONE_APPROACH,
)
from common.domain_line_plan import RawNote
from planner.phrase_breath_approach import ApproachFrame, approach_walk, avoid_root
from planner.phrase_breath_clausula import put_last
from planner.phrase_breath_one_seat import seats_agree
from planner.phrase_breath_seat import Placed, anchor, raw_note, same_position


def tonic_of(frame: ApproachFrame) -> int:
    """The tonic root at W's planned seat."""
    tonic = anchor(frame.landing, frame.landing_shift, BREATH_MEMBER_ROOT)
    assert tonic is not None, (
        f"bar {frame.breath.bar}: the tonic's planned seat keeps no root in compass, so the comma has no tonic to land "
        f"on -- re-seat the bar's register or leave the phrase end plain (BR S4.2)")
    return tonic


def runner_hold(frame: ApproachFrame) -> list[RawNote]:
    """A lower runner's comma: the dominant root held over P into the arrival (the landing at a full comma), the
    tonic root from there to the release."""
    b, into = frame.breath, frame.breath.landing if frame.breath.arrival is None else frame.breath.arrival
    hold = anchor(frame.approach, frame.approach_shift, BREATH_MEMBER_ROOT)
    assert hold is not None, (
        f"bar {b.bar}: the dominant's planned seat keeps no root in compass, so the lower runner has no dominant to "
        f"hold -- re-seat the bar's register or leave the phrase end plain (BR S4.2)")
    return [raw_note(frame.approach, b.approach, into, hold), raw_note(frame.landing, into, b.release, tonic_of(frame))]


def upper_into(frame: ApproachFrame) -> list[Placed]:
    """An upper runner's approach into the leading tone (into the landing at a full comma, the arrival at a
    thinning comma), in the approach window's coordinates, on ONE seat: V's planned third IS W's leading tone."""
    b = frame.breath
    assert seats_agree(approach=frame.approach, landing=frame.landing, approach_shift=frame.approach_shift,
                       landing_shift=frame.landing_shift), (
        f"bar {b.bar}: the comma's dominant is seated with its third away from the leading tone at the tonic's "
        f"planned seat, so its approach would leap inside one harmony -- the breath plan admits an upper runner's "
        f"comma only where the two seats agree (`planner.phrase_breath_one_seat.comma_seat_refusal_at`, BR.1b, L030)")
    walk = approach_walk(frame=frame, end=b.landing if b.arrival is None else b.arrival, comma=True)
    walk = avoid_root(walk, rw=frame.approach, shift=frame.approach_shift, keep_last=True)
    tonic = tonic_of(frame)
    walk = put_last(walk, rw_from=frame.approach, rw_to=frame.landing, pos=tonic - 1, landing=None, felt=b.felt)
    return leading_tone_approach(walk, frame=frame, tonic=tonic)


def leading_tone_approach(walk: list[Placed], *, frame: ApproachFrame, tonic: int) -> list[Placed]:
    """*walk* (ending on the leading tone) whose previous note is a step from it or the tonic's upper step above it."""
    if len(walk) < 2:
        return walk
    prev = same_position(frame.landing, frame.approach.frame.pos_midi(walk[-2][2]))
    if prev is not None and prev - (tonic - 1) in LEADING_TONE_APPROACH:
        return walk
    midi = frame.landing.frame.pos_midi(tonic + 1)
    up = same_position(frame.approach, midi)
    assert up is not None, (
        f"bar {frame.breath.bar}: the tonic's upper step {midi} is off the approach window's key, so the leading tone "
        f"cannot be reached 2 -> 7 -> 1 -- the comma cannot be built across these two keys (BR S4.2)")
    return walk[:-2] + [(walk[-2][0], walk[-2][1], up), walk[-1]]


def full_comma(frame: ApproachFrame) -> tuple[list[RawNote], str, int]:
    """The runner's notes from P, its mode and its landing member at a full comma."""
    if not frame.landing.frame.texture.runner_above:
        return runner_hold(frame), BREATH_MODE_HOLD, BREATH_MEMBER_ROOT
    b = frame.breath
    walk = [raw_note(frame.approach, o, o + d, p) for o, d, p in upper_into(frame)]
    return walk + [raw_note(frame.landing, b.landing, b.release, tonic_of(frame))], BREATH_MODE_APPROACH, \
        BREATH_MEMBER_ROOT
