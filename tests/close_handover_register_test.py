"""S5 close handover (Phase 1) -- the retrieved final is seated toward the frame's gather
target (register_authority.md S4.5), not the compass floor.

Falsifiable pins for the two moving parts:
- `cadence_gesture_render._octave_shift`: with a handover target it centres the resolving
  sonority on the target (an idiomatic drop from the body); without one it is byte-identical
  to the former compass-floor rule; both keep the bass-floor + 0316 safeties.
- `register_driver_step._stamp_close_handover`: stamps the gather target onto a RETRIEVED
  final only -- a template final and an off-frame voice are left untouched.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from cadence.cadence_gesture_render import _octave_shift, render_retrieved
from common.constants import CLOSE_ROW_LANDING_FRAME
from common.domain import CadenceSpec, RetrievedFinal
from common.domain_register import (ApexSpan, BarWindow, GatherSpec, HomeBand, RegisterFrame,
                                    RegisterScript)
from common.testing.dto_builders import a_cadence_spec, a_plan, a_scoring
from planner.register_driver_step import _stamp_close_handover
from tracer import NULL_TRACER

_Q: Fraction = Fraction(1, 4)


def _retrieved(*, hi_midi: int, lo_midi: int) -> RetrievedFinal:
    """A one-note-per-voice retrieved final in C (source tonic pc 0): the two outer lines."""
    return RetrievedFinal(
        bwv="test", source_tonic_pc=0, bars=1, line_source=CLOSE_ROW_LANDING_FRAME,
        lines=(((Fraction(0), _Q, hi_midi),), ((Fraction(0), _Q, lo_midi),)))


# a_scoring: rh sounding_low 53 (top floor), lh sounding_low 29 (bass floor).
_TOP_FLOOR: int = 53
_BASS_FLOOR: int = 29


def check_octave_shift_legacy_is_the_compass_floor() -> None:
    """No handover target -> the former rule: ceil the TOP line to the top voice's floor."""
    r = _retrieved(hi_midi=79, lo_midi=60)
    shift = _octave_shift(retrieved=r, delta_pc=0, bass_floor=_BASS_FLOOR, top_floor=_TOP_FLOOR)
    assert shift == -24, shift                       # ceil((53-79)/12)*12 = -24
    assert 79 + shift >= _TOP_FLOOR                   # soprano in its compass
    assert 60 + shift >= _BASS_FLOOR


def check_octave_shift_seats_toward_the_gather_target() -> None:
    """With a handover target the resolving sonority centres on it -- and lands HIGHER than the
    compass-floor seat when the gather register sits above the floor (the owed-ears fix)."""
    r = _retrieved(hi_midi=79, lo_midi=60)
    legacy = _octave_shift(retrieved=r, delta_pc=0, bass_floor=_BASS_FLOOR, top_floor=_TOP_FLOOR)
    handover = _octave_shift(retrieved=r, delta_pc=0, bass_floor=_BASS_FLOOR, top_floor=_TOP_FLOOR,
                             top_target=67, bass_target=47)
    assert handover == -12, handover                  # round(((67-79)+(47-60))/2 / 12)*12
    assert handover > legacy                           # the final rises from the floor to the body
    assert abs((79 + handover) - 67) <= 6              # top resolving note near its target
    assert abs((60 + handover) - 47) <= 6              # bass resolving note near its target


def check_octave_shift_bass_floor_safety_wins() -> None:
    """A gather target below the bass floor is raised by whole octaves back into compass."""
    r = _retrieved(hi_midi=79, lo_midi=60)
    shift = _octave_shift(retrieved=r, delta_pc=0, bass_floor=_BASS_FLOOR, top_floor=_TOP_FLOOR,
                          top_target=40, bass_target=20)
    assert 60 + shift >= _BASS_FLOOR                   # bass never below its floor
    assert 79 + shift >= _TOP_FLOOR


def check_octave_shift_top_floor_safety_wins_0316() -> None:
    """A gather target that would sink the soprano into the bass is raised (finding 0316)."""
    r = _retrieved(hi_midi=55, lo_midi=53)
    shift = _octave_shift(retrieved=r, delta_pc=0, bass_floor=_BASS_FLOOR, top_floor=_TOP_FLOOR,
                          top_target=40, bass_target=38)
    assert 55 + shift >= _TOP_FLOOR                    # soprano stays in the soprano compass
    assert 53 + shift >= _BASS_FLOOR


def _retrieved_cadence(*, bar: int = 8, gather_target: dict[int, int] | None = None) -> CadenceSpec:
    return replace(
        a_cadence_spec(bar=bar),
        retrieved=_retrieved(hi_midi=79, lo_midi=60), gather_target=gather_target)


def _frame(*, gather: dict[int, int]) -> RegisterFrame:
    return RegisterFrame(
        home={0: HomeBand(centre=70.0, half_width=3), 1: HomeBand(centre=53.0, half_width=3)},
        shape={0: "flat", 1: "flat"}, opening={0: 0, 1: 0},
        apex=ApexSpan(bar_lo=1, bar_hi=8, midi_by_voice={0: 80, 1: 60}),
        gather=GatherSpec(bars_from_end=3, target_by_voice=gather), home_shift=None)


def _script(*, lo: int, bars: int = 8) -> RegisterScript:
    """A flat script: every bar of both voices windowed, the lower voice floored at *lo*."""
    return RegisterScript(
        bars={0: tuple(BarWindow(target=70, lo=60, hi=84) for _ in range(bars)),
              1: tuple(BarWindow(target=lo + 6, lo=lo, hi=lo + 24) for _ in range(bars))},
        events=())


def check_stamp_close_handover_stamps_a_retrieved_final() -> None:
    """The final retrieved cadence gains the frame's per-voice gather target."""
    plan = a_plan(genre="prelude", cadences=[_retrieved_cadence()])
    out = _stamp_close_handover(plan=plan, frame=_frame(gather={0: 67, 1: 47}),
                                script=_script(lo=48), scoring=a_scoring(),
                                request=None, tracer=NULL_TRACER)
    final = max(out.cadences, key=lambda c: c.bar)
    assert final.gather_target == {0: 67, 1: 47}, final.gather_target


def check_stamp_close_handover_is_a_noop_on_a_template_final() -> None:
    """A template (non-retrieved) final is untouched -- its gather_target stays None."""
    plan = a_plan(genre="prelude", cadences=[a_cadence_spec(bar=8)])
    out = _stamp_close_handover(plan=plan, frame=_frame(gather={0: 67, 1: 47}),
                                script=_script(lo=48), scoring=a_scoring(),
                                request=None, tracer=NULL_TRACER)
    assert max(out.cadences, key=lambda c: c.bar).gather_target is None
    assert out is plan                                 # nothing rebuilt


def check_stamp_close_handover_is_a_noop_when_the_frame_omits_a_voice() -> None:
    """A frame that does not cover both outer voices leaves the final unstamped (defensive)."""
    plan = a_plan(genre="prelude", cadences=[_retrieved_cadence()])
    out = _stamp_close_handover(plan=plan, frame=_frame(gather={0: 67}),
                                script=_script(lo=48), scoring=a_scoring(),
                                request=None, tracer=NULL_TRACER)
    assert max(out.cadences, key=lambda c: c.bar).gather_target is None


def check_render_retrieved_honours_the_gather_target() -> None:
    """End to end: the bass of the rendered final lands nearer the gather target than the
    compass-floor seat it would otherwise take."""
    scoring = a_scoring()
    floored = render_retrieved(
        spec=_retrieved_cadence(gather_target=None), metre=(4, 4), scoring=scoring)
    handed = render_retrieved(
        spec=_retrieved_cadence(gather_target={0: 67, 1: 47}), metre=(4, 4), scoring=scoring)
    bass_floored = min(n.pitch for n in floored)       # the lo line = layout.bass
    bass_handed = min(n.pitch for n in handed)
    assert abs(bass_handed - 47) < abs(bass_floored - 47), (bass_handed, bass_floored)


# a_scoring: rh sounding_high 89 (top ceiling) -- the third safety, which LOWERS (#0347 follow-up).
_TOP_CEILING: int = 89


def _peaking(*, peak: int, resolve_hi: int, lo_midi: int) -> RetrievedFinal:
    """A retrieved final whose soprano CLIMBS above where it resolves -- the shape the gather
    centring cannot see, because it aims the resolving sonority and never looks at the peak."""
    return RetrievedFinal(
        bwv="test", source_tonic_pc=0, bars=1, line_source=CLOSE_ROW_LANDING_FRAME,
        lines=(((Fraction(0), _Q, peak), (_Q, _Q, resolve_hi)),
               ((Fraction(0), _Q, lo_midi), (_Q, _Q, lo_midi))))


def check_octave_shift_lowers_a_final_that_would_breach_the_ceiling() -> None:
    """`prelude Bb/22` closed on G6 against an F6 ceiling: the resolving note sat on its gather
    target while the gesture's PEAK went 2 semitones over the top voice's compass. The ceiling
    safety drops it by whole octaves until the peak fits."""
    r = _peaking(peak=91, resolve_hi=79, lo_midi=60)
    seated = _octave_shift(
        retrieved=r, delta_pc=0, bass_floor=_BASS_FLOOR, top_floor=_TOP_FLOOR,
        top_target=79, bass_target=60, top_ceiling=_TOP_CEILING)
    assert 91 + seated <= _TOP_CEILING, seated
    assert 60 + seated >= _BASS_FLOOR, seated


def check_the_ceiling_safety_does_not_fire_when_the_final_already_fits() -> None:
    """The must-reject: a gesture inside the compass is seated exactly as before, so the safety
    cannot quietly pull every close down an octave."""
    r = _peaking(peak=79, resolve_hi=72, lo_midi=55)
    without = _octave_shift(retrieved=r, delta_pc=0, bass_floor=_BASS_FLOOR, top_floor=_TOP_FLOOR,
                            top_target=72, bass_target=52)
    with_ceiling = _octave_shift(retrieved=r, delta_pc=0, bass_floor=_BASS_FLOOR,
                                 top_floor=_TOP_FLOOR, top_target=72, bass_target=52,
                                 top_ceiling=_TOP_CEILING)
    assert with_ceiling == without, (with_ceiling, without)


def check_the_ceiling_never_pushes_the_bass_under_its_floor() -> None:
    """A gesture too wide for the compass to hold is LEFT where it is for the checker to report
    (D015), never squeezed by breaking the bass floor to satisfy the ceiling."""
    r = _peaking(peak=91, resolve_hi=88, lo_midi=33)   # dropping an octave would put the bass at 21
    seated = _octave_shift(
        retrieved=r, delta_pc=0, bass_floor=_BASS_FLOOR, top_floor=_TOP_FLOOR,
        top_target=88, bass_target=33, top_ceiling=_TOP_CEILING)
    assert 33 + seated >= _BASS_FLOOR, seated          # the floor holds


# ---- #0417: the close is seated inside the register the BODY held ---------------------------------

def check_stamp_close_handover_stamps_the_bodys_floor() -> None:
    """The final gains the lowest per-bar window low the script gives the lower voice over the
    BODY's bars -- the bound `gather` (a centre-relative marginal) cannot express."""
    plan = a_plan(genre="prelude", cadences=[_retrieved_cadence()])
    out = _stamp_close_handover(plan=plan, frame=_frame(gather={0: 67, 1: 47}),
                                script=_script(lo=48), scoring=a_scoring(),
                                request=None, tracer=NULL_TRACER)
    assert max(out.cadences, key=lambda c: c.bar).body_floor == 48


def check_the_floored_window_lifts_a_close_that_speaks_under_the_body() -> None:
    """The defect: the gesture is seated against the INSTRUMENT floor, so the close speaks far
    below a register the body never broke. Floored at the body's own, it takes the next legal
    seat up -- one whole octave, Bach's own spacing intact."""
    scoring = a_scoring()
    unfloored = render_retrieved(
        spec=replace(_retrieved_cadence(gather_target={0: 67, 1: 47}), body_floor=None),
        metre=(4, 4), scoring=scoring)
    floored = render_retrieved(
        spec=replace(_retrieved_cadence(gather_target={0: 67, 1: 47}), body_floor=60),
        metre=(4, 4), scoring=scoring)
    assert min(n.pitch for n in floored) - min(n.pitch for n in unfloored) == 12
    assert min(n.pitch for n in floored) >= 60 - 7   # inside the corpus bound


def check_a_close_already_inside_the_bodys_floor_is_not_moved() -> None:
    """The must-reject: a floor the close already respects may not move it. This is what the
    reverted build got wrong -- its raise-only safety lifted eleven already-compliant pieces an
    octave and no offender."""
    scoring = a_scoring()
    spec = _retrieved_cadence(gather_target={0: 67, 1: 47})
    without = render_retrieved(spec=replace(spec, body_floor=None), metre=(4, 4), scoring=scoring)
    within = render_retrieved(spec=replace(spec, body_floor=40), metre=(4, 4), scoring=scoring)
    assert [n.pitch for n in within] == [n.pitch for n in without]


def check_a_final_with_no_seat_inside_the_bodys_floor_is_refused() -> None:
    """The fixture it MUST reject: a floor so high that no whole-octave seat puts the gesture
    under it and inside the compass. The draw could not have known the floor (it runs before the
    register plan, #0346), so the gesture is refused here rather than squeezed in (L030)."""
    spec = replace(_retrieved_cadence(gather_target={0: 67, 1: 47}), body_floor=80)
    with pytest.raises(AssertionError, match="inside the register the body held"):
        render_retrieved(spec=spec, metre=(4, 4), scoring=a_scoring())


def check_a_body_floor_above_the_lower_voices_ceiling_is_refused() -> None:
    """The second fixture it MUST reject: a floor so high that the window itself inverts. That is
    a register-plan fault, named as one, rather than a silently clamped window."""
    spec = replace(_retrieved_cadence(gather_target={0: 67, 1: 47}), body_floor=120)
    with pytest.raises(AssertionError, match="above the lower voice's own ceiling"):
        render_retrieved(spec=spec, metre=(4, 4), scoring=a_scoring())
