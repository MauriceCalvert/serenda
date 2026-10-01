"""The CANDIDATE FILTERS of a phrase breath's roles (stage BR, the BR design's S5.3): what a principal onset with a
role (`realizer.spun_breath.BreathRole`) may sound, applied AT SOURCE to its family's own candidates and order -- the
same filter on both, a stable selection keeping the family's order, so L's order invariant holds.

- a HOLD: the dominant's root;
- a LANDING: its member -- the lower part the root; the upper the tonic at a full comma, W's third at the thinning
  comma's settle (S5.1; its root only where the part's candidates keep no third), else the third first and the root
  second (the root alone where the third is excluded, `PhraseBreath.upper_landing_pc`) -- never the pitch the part
  just played and, where it moves into its landing as the upper part (`Segment.step_in`: a held family's own strike
  too), a step from it (*prev_midi*, where the caller threads one -- the suspension; the adapters' veto reads G's
  picks instead, `realizer.spun_breath_veto`);
- a CARRY: never the held root where the segment avoids it; the thinning comma's first carried note the tonic; a
  comma's last the leading tone (the dominant's third); the last before an upper landing a step from a landing tone
  the part can sound in its compass; the note before the leading tone a position within `LEADING_TONE_APPROACH` of a
  leading tone in compass (2 -> 7 -> 1); a carried principal's on-beat note a chord tone of its window, never the
  runner's pitch class sounding there, the landing's own tone ranked last.

An empty filter is a REFUSAL naming the role, the window and the fix (L030, critique 2 build m9), never the
unfiltered set. `admitting` lets the leading tone into a family's own candidates at a comma's last carried onset
(critique 2 build m7): an applied dominant's leading tone is a raised natural the families exclude
(`WindowChord.raised_pcs`) so it never drones in the slow voice, and here it resolves up by step at once into the
landing -- so the onset the family's own candidates and ranker read lifts that one exclusion, and the leading tone is
ranked by the family's own ranker among the rest (S5.3), never appended after them.
"""
from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import replace
from fractions import Fraction

from common.constants_breath import (
    BREATH_LAST_LEADING_TONE,
    BREATH_LAST_STEP,
    BREATH_MEMBER_FIFTH,
    BREATH_MEMBER_ROOT,
    BREATH_MEMBER_THIRD,
    BREATH_ROLE_CARRY,
    BREATH_ROLE_HOLD,
    BREATH_ROLE_LAND,
    BREATH_TIER_THINNING,
    LEADING_TONE_APPROACH,
)
from common.constants_figuration import DIATONIC_DEGREE_COUNT
from common.constants_piece import PIECE_OCTAVE_SEMITONES, PIECE_STEP_MAX_SEMITONES
from common.domain_breath import PhraseBreath
from realizer.spun_breath import BreathRole
from realizer.spun_request import SpunOnset, SpunWindow

# The leading tones the note before it may reach from: every dominant third within two octaves and a third of the
# seat, the compass bounding them.
_LEADING_TONE_SPAN: int = 2 * DIATONIC_DEGREE_COUNT + BREATH_MEMBER_THIRD
_CHORD_TONES: frozenset[int] = frozenset({BREATH_MEMBER_ROOT, BREATH_MEMBER_THIRD, BREATH_MEMBER_FIFTH})


def _offset(*, window: SpunWindow, pos: int) -> int:
    """*pos*'s chord member over the window's seated root, a diatonic offset."""
    return (pos - window.seat.base_pos) % DIATONIC_DEGREE_COUNT  # lawcheck: L028 diatonic-octave residue


def filtered(*, window: SpunWindow, onset: Fraction, role: BreathRole, positions: Sequence[int],
             prev_midi: int | None) -> list[int]:
    """*positions* (a family's candidates or its order) kept to *role*'s at *onset* (module docstring)."""
    b: PhraseBreath = window.breath.breath
    keep: list[int] = _FILTERS[role.kind](window=window, onset=onset, role=role, positions=positions,
                                          prev_midi=prev_midi)
    assert keep, (
        f"window {window.key} onset {onset}: the phrase breath of bar {b.bar} ({b.tier}) asks the principal v"
        f"{window.part}'s {role.kind} onset (first {role.first}, last {role.last}, segment {role.segment}) for a note "
        f"none of its {len(positions)} candidates is: the family's band, compass and side hold no such note here "
        f"(a landing: its member, never the pitch just played ({prev_midi}), a step from it where the part steps in). "
        f"Widen the family's candidates or re-seat the window (the support seat); never sound the unfiltered set "
        f"(BR design S5.3, L030)")
    return keep


def _hold(*, window: SpunWindow, onset: Fraction, role: BreathRole, positions: Sequence[int],
          prev_midi: int | None) -> list[int]:
    return [p for p in positions if _offset(window=window, pos=p) == BREATH_MEMBER_ROOT]


def _land(*, window: SpunWindow, onset: Fraction, role: BreathRole, positions: Sequence[int],
          prev_midi: int | None) -> list[int]:
    b: PhraseBreath = window.breath.breath
    settle: bool = b.tier == BREATH_TIER_THINNING and any(
        _offset(window=window, pos=p) == BREATH_MEMBER_THIRD for p in positions)
    members = (BREATH_MEMBER_ROOT,) if window.runner_above or b.upper_landing_pc == b.root_pc else (
        (BREATH_MEMBER_THIRD,) if settle else (BREATH_MEMBER_THIRD, BREATH_MEMBER_ROOT))
    pm = window.seat.pos_midi
    return [p for m in members for p in positions if _offset(window=window, pos=p) == m and (
        prev_midi is None or (_step(a=pm(p), b=prev_midi) if role.segment.step_in else pm(p) != prev_midi))]


def _step(*, a: int, b: int) -> bool:
    return 1 <= abs(a - b) <= PIECE_STEP_MAX_SEMITONES


def _carry(*, window: SpunWindow, onset: Fraction, role: BreathRole, positions: Sequence[int],
           prev_midi: int | None) -> list[int]:
    seg = role.segment
    tonic: bool = role.first and seg.opens_on_tonic
    keep = [p for p in positions
            if tonic or not seg.avoid_root or _offset(window=window, pos=p) != BREATH_MEMBER_ROOT]
    if tonic:
        return [p for p in keep if _offset(window=window, pos=p) == BREATH_MEMBER_ROOT]
    if role.last and seg.last == BREATH_LAST_LEADING_TONE:
        return [p for p in keep if _offset(window=window, pos=p) == BREATH_MEMBER_THIRD]
    if role.last and seg.last == BREATH_LAST_STEP:
        return _steps_into_landing(window=window, positions=keep)
    if role.penult and seg.last == BREATH_LAST_LEADING_TONE:
        lts: list[int] = _leading_tones(window=window)
        return [p for p in keep if any(p - q in LEADING_TONE_APPROACH for q in lts)]
    return _chord_tones(window=window, onset=onset, positions=keep) if role.chord else keep


def _steps_into_landing(*, window: SpunWindow, positions: Sequence[int]) -> list[int]:
    """The positions a step from an upper landing tone the part can sound in its compass."""
    seat, b = window.seat, window.breath.breath
    lands: list[int] = [m for m in range(seat.compass[0], seat.compass[1] + 1)
                        if m % PIECE_OCTAVE_SEMITONES == b.upper_landing_pc]  # lawcheck: L028 midi -> pitch class
    return [p for p in positions if any(1 <= abs(seat.pos_midi(p) - m) <= PIECE_STEP_MAX_SEMITONES for m in lands)]


def _chord_tones(*, window: SpunWindow, onset: Fraction, positions: Sequence[int]) -> list[int]:
    """A carried principal's on-beat note: a chord tone, never the runner's pitch class sounding at *onset* (no
    octave on the beat: W4), the landing's own tone ranked last (a stable sort: the family's order within each)."""
    seat, b = window.seat, window.breath.breath
    under: set[int] = {m % PIECE_OCTAVE_SEMITONES for o, d, m, _g in window.runner_notes  # lawcheck: L028 pitch class
                       if o <= onset < o + d}
    keep = [p for p in positions if _offset(window=window, pos=p) in _CHORD_TONES
            and seat.pos_midi(p) % PIECE_OCTAVE_SEMITONES not in under]  # lawcheck: L028 midi -> pitch class
    landing: int = b.upper_landing_pc
    return sorted(keep, key=lambda p: seat.pos_midi(p) % PIECE_OCTAVE_SEMITONES == landing)  # lawcheck: L028 pc


def _leading_tones(*, window: SpunWindow) -> list[int]:
    """The dominant's thirds (the leading tone) within `_LEADING_TONE_SPAN` positions of the seat, in compass."""
    seat = window.seat
    return [p for p in range(seat.base_pos - _LEADING_TONE_SPAN, seat.base_pos + _LEADING_TONE_SPAN + 1)
            if _offset(window=window, pos=p) == BREATH_MEMBER_THIRD
            and seat.compass[0] <= seat.pos_midi(p) <= seat.compass[1]]


def just_played(*, window: SpunWindow, prev_pos: int | None) -> int | None:
    """The pitch a fixed family's part just played before an onset of *window*: its threaded position *prev_pos*,
    else (a span's first window) its seed, the part's last planned note before the window; None where it has none."""
    if prev_pos is not None:
        return window.seat.pos_midi(prev_pos)
    return window.prev_second[-1].pitch if window.prev_second else None


def admitting(*, onset: SpunOnset, role: BreathRole | None) -> SpunOnset:
    """*onset* as the family's own candidates and ranker read it (module docstring): at a comma's last carried onset
    its window's chord no longer excludes the leading tone's natural pitch class, so the family's own rules admit it
    on the part's side, in its band and compass, and its own ranker ranks it; any other onset unchanged."""
    if role is None or not role.reaches_leading_tone:
        return onset
    window, seat = onset.window, onset.window.seat
    lt: int = seat.pos_midi(seat.base_pos + BREATH_MEMBER_THIRD) % PIECE_OCTAVE_SEMITONES  # lawcheck: L028 pitch class
    chord = replace(window.chord, raised_pcs=window.chord.raised_pcs - {lt})
    return replace(onset, window=replace(window, chord=chord))


_FILTERS: dict[str, Callable[..., list[int]]] = {BREATH_ROLE_HOLD: _hold, BREATH_ROLE_LAND: _land,
                                                 BREATH_ROLE_CARRY: _carry}
