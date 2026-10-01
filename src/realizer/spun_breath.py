"""The ROLE TABLE of a phrase breath in one principal window (stage BR, the BR design's S5): which onsets the
principal sounds there under the breath and what each one does -- the one table the adapter wrapper
(`planner.phrase_breath_line`), the suspension (`realizer.spun_suspension_breath`) and the shadow
(`realizer.spun_parallel_breath`) all read, each as its CALLING family.

`role_table(window, base, family)`: *base* is the family's own onsets in the window. The onsets before the breath's
first segment are kept; then each segment (`realizer.spun_breath_segments`) contributes its onsets inside the window:

- a HOLD or a LANDING: one onset at its start (the landing sounding to the release);
- a CARRY: the breath's approach rhythm tiled from P (the thinning comma's continuation rhythm from the arrival);
- a held family's STRIKE LANDING: its own strikes in W up to the landing, the last (else W's start) the landing;
- the BASE: the family's own onsets over P, no role; the BASE STEP the same, its last a carried step into the
  landing -- or, where that step would be a whole felt beat on a felt beat, the approach rhythm carried instead, its
  on-beat onsets chord tones (`BreathRole.chord`).

Each role records its place in its segment's onsets (first, last, the one before last: the segment spans windows, so
these are the segment's, not the window's). `breath_onset` sets a role onset's context: it sounds to its role's end,
the #0333 approach lean void (the breath wins the bar); a hold or a landing is strong and states the root below.
`BreathRole.fixed` names the breath's fixed points L may not move (`planner.phrase_breath_held.held_layers`).
"""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from fractions import Fraction

from common.constants_breath import (
    BREATH_LAST_LEADING_TONE,
    BREATH_ROLE_CARRY,
    BREATH_ROLE_HOLD,
    BREATH_ROLE_LAND,
    BREATH_SEGMENT_BASE,
    BREATH_SEGMENT_BASE_STEP,
    BREATH_SEGMENT_STRIKE_LAND,
)
from common.domain_breath import PhraseBreath
from realizer.spun_breath_segments import Segment, carries, on_felt_beat, onsets_from, segments
from realizer.spun_request import SpunOnset, SpunWindow


@dataclass(frozen=True)
class BreathRole:
    """One principal onset's part in its window's breath: its *kind* (`BREATH_ROLE_HOLD`, `BREATH_ROLE_CARRY`,
    `BREATH_ROLE_LAND`), its *segment* (the filters it reads), the *end* it sounds to, its place among the segment's onsets, and whether it
    is a carried principal's on-beat note (*chord*: a chord tone, never the runner's pitch class, the landing's own
    tone ranked last)."""
    kind: str
    segment: Segment
    end: Fraction
    first: bool
    last: bool
    penult: bool
    chord: bool

    @property
    def fixed(self) -> bool:
        """A breath's fixed point, held for L: a landing, a hold, the thinning comma's resolution, a carry's last
        onset where it must be the leading tone or a step into the landing, and the note before the leading tone."""
        seg: Segment = self.segment
        return self.kind != BREATH_ROLE_CARRY or (self.first and seg.opens_on_tonic) or (
            self.last and seg.last is not None) or (self.penult and seg.last == BREATH_LAST_LEADING_TONE)

    @property
    def reaches_leading_tone(self) -> bool:
        """The comma's last carried onset: the leading tone."""
        return self.kind == BREATH_ROLE_CARRY and self.last and self.segment.last == BREATH_LAST_LEADING_TONE


@dataclass(frozen=True)
class RoleTable:
    """A window's onsets under its breath, and the role of each breath onset among them."""
    onsets: tuple[Fraction, ...]
    roles: Mapping[Fraction, BreathRole]


# What a segment of each kind sounds, given (window=, base= the family's own onsets, seg=): its onsets in the window and
# their roles.
_Sounds = Callable[..., tuple[list[Fraction], dict[Fraction, BreathRole]]]


def role_table(*, window: SpunWindow, base: Sequence[Fraction], family: str) -> RoleTable:
    """*window*'s onsets and roles under its breath, *base* being *family*'s own onsets there (module docstring)."""
    if window.breath is None:
        return RoleTable(onsets=tuple(base), roles={})
    segs: tuple[Segment, ...] = segments(touch=window.breath, runner_above=window.runner_above, family=family)
    onsets: list[Fraction] = [o for o in base if o < segs[0].start]
    roles: dict[Fraction, BreathRole] = {}
    for seg in segs:
        here, more = _SOUNDS[seg.kind](window=window, base=base, seg=seg)
        onsets.extend(here)
        roles.update(more)
    return RoleTable(onsets=tuple(sorted(set(onsets))), roles=roles)


def _roles(*, window: SpunWindow, here: Sequence[Fraction], seg: Segment, kind: str,
           carried: bool) -> tuple[list[Fraction], dict[Fraction, BreathRole]]:
    """*here*, a segment's onsets (across windows), as *kind* roles inside *window*; *carried*: a moving upper
    principal carrying the approach rhythm, its on-beat onsets but the last chord tones."""
    b: PhraseBreath = window.breath.breath
    lo, hi = window.bounds
    roles: dict[Fraction, BreathRole] = {o: BreathRole(
        kind=kind, segment=seg, end=b.release if kind == BREATH_ROLE_LAND else ([*here[i + 1:], seg.end])[0],
        first=i == 0, last=i == len(here) - 1, penult=i == len(here) - 2,
        chord=carried and i < len(here) - 1 and on_felt_beat(onset=o, felt=b.felt, bar_start=window.bar_span[0]))
        for i, o in enumerate(here) if lo <= o < hi}
    return list(roles), roles


def _generic(*, window: SpunWindow, base: Sequence[Fraction],
             seg: Segment) -> tuple[list[Fraction], dict[Fraction, BreathRole]]:
    """A hold, a landing (one onset at the segment's start) or a carry (the breath's rhythm tiled over it)."""
    touch = window.breath
    rhythm = touch.continuation_rhythm if seg.opens_on_tonic else touch.approach_rhythm
    here = onsets_from(start=seg.start, end=seg.end, rhythm=rhythm) if seg.kind == BREATH_ROLE_CARRY else [seg.start]
    return _roles(window=window, here=here, seg=seg, kind=seg.kind, carried=False)


def _base(*, window: SpunWindow, base: Sequence[Fraction],
          seg: Segment) -> tuple[list[Fraction], dict[Fraction, BreathRole]]:
    """The family's own onsets over P, no role."""
    return [o for o in base if seg.start <= o < seg.end], {}


def _base_step(*, window: SpunWindow, base: Sequence[Fraction],
               seg: Segment) -> tuple[list[Fraction], dict[Fraction, BreathRole]]:
    """A moving upper principal's own onsets, its last a carried step into the landing -- or the approach rhythm
    carried instead where that step would be a whole felt beat on a felt beat (`carries`)."""
    own: list[Fraction] = [o for o in base if seg.start <= o < seg.end]
    b: PhraseBreath = window.breath.breath
    if carries(own=own, end=seg.end, felt=b.felt, bar_start=window.bar_span[0]):
        rhythm = window.breath.approach_rhythm
        return _roles(window=window, here=onsets_from(start=seg.start, end=seg.end, rhythm=rhythm), seg=seg,
                      kind=BREATH_ROLE_CARRY, carried=True)
    here, roles = _roles(window=window, here=own or [seg.start], seg=seg, kind=BREATH_ROLE_CARRY, carried=False)
    return here, {o: role for o, role in roles.items() if role.last}


def _strike_land(*, window: SpunWindow, base: Sequence[Fraction],
                 seg: Segment) -> tuple[list[Fraction], dict[Fraction, BreathRole]]:
    """A held family lands on its OWN last strike in W at or before the landing (W's start where it has none) and
    holds it to the release: it never re-strikes, and as the upper part it steps into it (the segment's `step_in`,
    read by the filter and the veto); its strikes after the landing are dropped."""
    landing: Fraction = window.breath.breath.landing
    mine: list[Fraction] = [o for o in base if seg.start <= o <= landing] or [seg.start]
    here, roles = _roles(window=window, here=mine, seg=seg, kind=BREATH_ROLE_LAND, carried=False)
    return here, {o: role for o, role in roles.items() if role.last}


_SOUNDS: dict[str, _Sounds] = {BREATH_ROLE_HOLD: _generic, BREATH_ROLE_CARRY: _generic, BREATH_ROLE_LAND: _generic,
                               BREATH_SEGMENT_BASE: _base, BREATH_SEGMENT_BASE_STEP: _base_step,
                               BREATH_SEGMENT_STRIKE_LAND: _strike_land}


def breath_onset(*, onset: SpunOnset, role: BreathRole | None) -> SpunOnset:
    """*onset*'s context under its *role* (module docstring); unchanged where it has none."""
    if role is None:
        return onset
    if role.kind == BREATH_ROLE_CARRY:
        return replace(onset, end=role.end, approach=None)
    return replace(onset, end=role.end, strong=True, states_root=onset.window.runner_above, approach=None)
