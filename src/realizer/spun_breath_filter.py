"""The CANDIDATE FILTERS of a phrase breath's roles (stage BR, the BR design's S5.3): what a principal onset with a
role (`realizer.spun_breath.BreathRole`) may sound, applied AT SOURCE to its family's own candidates and order -- the
same filter on both, a stable selection keeping the family's order, so L's order invariant holds.

- a HOLD: the dominant's root;
- a LANDING: its member -- the lower part the root; the upper the tonic at a full comma, else the third first and the
  root second (the root alone where the third is excluded, `PhraseBreath.upper_landing_pc`) -- never the pitch the
  part just played (*prev_pos*, where the caller threads one; the adapters' veto reads it instead);
- a CARRY: never the held root where the segment avoids it; the thinning comma's first carried note the tonic; a
  comma's last the leading tone (the dominant's third); the last before an upper landing a step from a landing tone
  the part can sound in its compass; the note before the leading tone a position within `LEADING_TONE_APPROACH` of a
  leading tone in compass (2 -> 7 -> 1); a carried principal's on-beat note a chord tone of its window, never the
  runner's pitch class sounding there, the landing's own tone ranked last.

An empty filter is a REFUSAL naming the role, the window and the fix (L030, critique 2 build m9), never the
unfiltered set. `admitted` adds the leading tone to the candidates of a comma's last carried onset (critique 2 build
m7): an applied dominant's leading tone is a raised natural the families exclude so it never drones in the slow
voice, and here it resolves up by step at once into the landing.
"""
from __future__ import annotations

from collections.abc import Callable, Sequence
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
    LEADING_TONE_APPROACH,
)
from common.constants_figuration import DIATONIC_DEGREE_COUNT
from common.constants_piece import PIECE_OCTAVE_SEMITONES, PIECE_STEP_MAX_SEMITONES
from common.domain_breath import PhraseBreath
from realizer.spun_breath import BreathRole
from realizer.spun_request import SpunOnset, SpunWindow
from realizer.spun_vertical import on_own_side

# The leading tones the note before it may reach from: every dominant third within two octaves and a third of the
# seat, the compass bounding them.
_LEADING_TONE_SPAN: int = 2 * DIATONIC_DEGREE_COUNT + BREATH_MEMBER_THIRD
# The leading tones admitted into a family's candidates: the dominant thirds within an octave and a third of the seat.
_ADMITTED_SPAN: int = DIATONIC_DEGREE_COUNT + BREATH_MEMBER_THIRD
_CHORD_TONES: frozenset[int] = frozenset({BREATH_MEMBER_ROOT, BREATH_MEMBER_THIRD, BREATH_MEMBER_FIFTH})


def _offset(*, window: SpunWindow, pos: int) -> int:
    """*pos*'s chord member over the window's seated root, a diatonic offset."""
    return (pos - window.seat.base_pos) % DIATONIC_DEGREE_COUNT  # lawcheck: L028 diatonic-octave residue


def filtered(*, window: SpunWindow, onset: Fraction, role: BreathRole, positions: Sequence[int],
             prev_pos: int | None) -> list[int]:
    """*positions* (a family's candidates or its order) kept to *role*'s at *onset* (module docstring)."""
    b: PhraseBreath = window.breath.breath
    keep: list[int] = _FILTERS[role.kind](window=window, onset=onset, role=role, positions=positions, prev_pos=prev_pos)
    assert keep, (
        f"window {window.key} onset {onset}: the phrase breath of bar {b.bar} ({b.tier}) asks the principal v"
        f"{window.part}'s {role.kind} onset (first {role.first}, last {role.last}, segment {role.segment}) for a note "
        f"none of its {len(positions)} candidates is: the family's band, compass and side hold no such note here. "
        f"Widen the family's candidates or re-seat the window (the support seat); never sound the unfiltered set "
        f"(BR design S5.3, L030)")
    return keep


def _hold(*, window: SpunWindow, onset: Fraction, role: BreathRole, positions: Sequence[int],
          prev_pos: int | None) -> list[int]:
    return [p for p in positions if _offset(window=window, pos=p) == BREATH_MEMBER_ROOT]


def _land(*, window: SpunWindow, onset: Fraction, role: BreathRole, positions: Sequence[int],
          prev_pos: int | None) -> list[int]:
    b: PhraseBreath = window.breath.breath
    members = (BREATH_MEMBER_ROOT,) if window.runner_above or b.upper_landing_pc == b.root_pc else (
        BREATH_MEMBER_THIRD, BREATH_MEMBER_ROOT)
    played: int | None = None if prev_pos is None else window.seat.pos_midi(prev_pos)
    return [p for m in members for p in positions
            if _offset(window=window, pos=p) == m and window.seat.pos_midi(p) != played]


def _carry(*, window: SpunWindow, onset: Fraction, role: BreathRole, positions: Sequence[int],
           prev_pos: int | None) -> list[int]:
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
        lts: list[int] = _leading_tones(window=window, span=_LEADING_TONE_SPAN, own_side=False)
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


def _leading_tones(*, window: SpunWindow, span: int, own_side: bool) -> list[int]:
    """The dominant's thirds (the leading tone) within *span* positions of the seat, in compass, and -- *own_side* --
    on the part's own side of the figure."""
    seat = window.seat
    return [p for p in range(seat.base_pos - span, seat.base_pos + span + 1)
            if _offset(window=window, pos=p) == BREATH_MEMBER_THIRD
            and seat.compass[0] <= seat.pos_midi(p) <= seat.compass[1]
            and (not own_side or on_own_side(midi=seat.pos_midi(p), clear_midi=window.clear_midi,
                                             fig_is_upper=window.runner_above))]


def admitted(*, onset: SpunOnset, role: BreathRole | None, positions: Sequence[int], ranked: bool) -> list[int]:
    """*positions* with the leading tone admitted at a comma's last carried onset (module docstring): appended after
    the family's own order where *ranked*, else merged into its candidates in position order."""
    if role is None or not role.reaches_leading_tone:
        return list(positions)
    lts: list[int] = _leading_tones(window=onset.window, span=_ADMITTED_SPAN, own_side=True)
    return [*positions, *(p for p in lts if p not in positions)] if ranked else sorted({*positions, *lts})


_FILTERS: dict[str, Callable[..., list[int]]] = {BREATH_ROLE_HOLD: _hold, BREATH_ROLE_LAND: _land,
                                                 BREATH_ROLE_CARRY: _carry}
