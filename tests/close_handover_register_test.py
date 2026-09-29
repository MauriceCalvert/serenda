"""S5 close handover (Phase 1) -- the retrieved final is seated toward the frame's gather
target (register_authority.md S4.5), not the compass floor.

Falsifiable pins for the two moving parts:
- `cadence_gesture_render._octave_shift`: with a handover target it centres the resolving
  sonority on the target (an idiomatic drop from the body); without one it is byte-identical
  to the former compass-floor rule; both keep the bass-floor + 0316 safeties.
- `register_driver_step._stamp_close_handover`: stamps the gather target onto a RETRIEVED
  final only -- a template final and an off-frame voice are left untouched.
- S1.0 C17 (prelude_voices.md S4.9): the handover centres the MEAN over every line (in line order,
  HEAD's two-term average at two lines), and the targets exist only where the gather covers every
  seated voice -- the render passes none otherwise, and the stamp refuses to hand over.
- The parts core's K6 (nvoice_parts.md S9.1 S39, S48): the close floor is the formation's FOUNDATION's, and
  the render maps the lines onto the parts in close order, so both refuse a scoring with no formation. The
  scorings here carry the matching shipped keyboard formation (`tests.formed_scoring`), ranges untouched.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from cadence import cadence_gesture_render
from cadence.cadence_gesture_render import _octave_shift, render_retrieved
from common.constants import CLOSE_ROW_ACTUATOR_VOICES, CLOSE_ROW_LANDING_FRAME
from common.domain import CadenceSpec, RetrievedFinal
from common.domain_register import (ApexSpan, BarWindow, GatherSpec, HomeBand, RegisterFrame,
                                    RegisterScript)
from common.testing.dto_builders import a_cadence_spec, a_instrument, a_plan, a_scoring
from common.formation_load import load_formation
from planner.register_driver_step import _stamp_close_handover
from tests.formed_scoring import formed, with_foundation
from tracer import NULL_TRACER

_Q: Fraction = Fraction(1, 4)


def _retrieved(*, hi_midi: int, lo_midi: int) -> RetrievedFinal:
    """A one-note-per-voice retrieved final in C (source tonic pc 0): the two outer lines."""
    return RetrievedFinal(
        bwv="test", source_tonic_pc=0, bars=1, line_source=CLOSE_ROW_LANDING_FRAME,
        lines=(((Fraction(0), _Q, hi_midi),), ((Fraction(0), _Q, lo_midi),)))


# a_scoring on the two-part keyboard formation: rh sounding_low 53 (top floor), lh sounding_low 29 (the
# foundation's floor).
_KEYBOARD = formed(a_scoring(), formation="keyboard_2")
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
                             targets=(67, 47))
    assert handover == -12, handover                  # round(((67-79)+(47-60))/2 / 12)*12
    assert handover > legacy                           # the final rises from the floor to the body
    assert abs((79 + handover) - 67) <= 6              # top resolving note near its target
    assert abs((60 + handover) - 47) <= 6              # bass resolving note near its target


def check_octave_shift_bass_floor_safety_wins() -> None:
    """A gather target below the bass floor is raised by whole octaves back into compass."""
    r = _retrieved(hi_midi=79, lo_midi=60)
    shift = _octave_shift(retrieved=r, delta_pc=0, bass_floor=_BASS_FLOOR, top_floor=_TOP_FLOOR,
                          targets=(40, 20))
    assert 60 + shift >= _BASS_FLOOR                   # bass never below its floor
    assert 79 + shift >= _TOP_FLOOR


def check_octave_shift_top_floor_safety_wins_0316() -> None:
    """A gather target that would sink the soprano into the bass is raised (finding 0316)."""
    r = _retrieved(hi_midi=55, lo_midi=53)
    shift = _octave_shift(retrieved=r, delta_pc=0, bass_floor=_BASS_FLOOR, top_floor=_TOP_FLOOR,
                          targets=(40, 38))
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
                                script=_script(lo=48), scoring=_KEYBOARD,
                                request=None, tracer=NULL_TRACER)
    final = max(out.cadences, key=lambda c: c.bar)
    assert final.gather_target == {0: 67, 1: 47}, final.gather_target


def check_stamp_close_handover_is_a_noop_on_a_template_final() -> None:
    """A template (non-retrieved) final is untouched -- its gather_target stays None."""
    plan = a_plan(genre="prelude", cadences=[a_cadence_spec(bar=8)])
    out = _stamp_close_handover(plan=plan, frame=_frame(gather={0: 67, 1: 47}),
                                script=_script(lo=48), scoring=_KEYBOARD,
                                request=None, tracer=NULL_TRACER)
    assert max(out.cadences, key=lambda c: c.bar).gather_target is None
    assert out is plan                                 # nothing rebuilt


def check_stamp_close_handover_is_a_noop_when_the_frame_omits_a_voice() -> None:
    """A frame that does not cover both outer voices leaves the final unstamped (defensive)."""
    plan = a_plan(genre="prelude", cadences=[_retrieved_cadence()])
    out = _stamp_close_handover(plan=plan, frame=_frame(gather={0: 67}),
                                script=_script(lo=48), scoring=_KEYBOARD,
                                request=None, tracer=NULL_TRACER)
    assert max(out.cadences, key=lambda c: c.bar).gather_target is None


def check_render_retrieved_honours_the_gather_target() -> None:
    """End to end: the bass of the rendered final lands nearer the gather target than the
    compass-floor seat it would otherwise take."""
    scoring = _KEYBOARD
    floored = render_retrieved(
        spec=_retrieved_cadence(gather_target=None), metre=(4, 4), scoring=scoring)
    handed = render_retrieved(
        spec=_retrieved_cadence(gather_target={0: 67, 1: 47}), metre=(4, 4), scoring=scoring)
    bass_floored = min(n.pitch for n in floored)       # the lo line = the foundation's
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
        targets=(79, 60), top_ceiling=_TOP_CEILING)
    assert 91 + seated <= _TOP_CEILING, seated
    assert 60 + seated >= _BASS_FLOOR, seated


def check_the_ceiling_safety_does_not_fire_when_the_final_already_fits() -> None:
    """The must-reject: a gesture inside the compass is seated exactly as before, so the safety
    cannot quietly pull every close down an octave."""
    r = _peaking(peak=79, resolve_hi=72, lo_midi=55)
    without = _octave_shift(retrieved=r, delta_pc=0, bass_floor=_BASS_FLOOR, top_floor=_TOP_FLOOR,
                            targets=(72, 52))
    with_ceiling = _octave_shift(retrieved=r, delta_pc=0, bass_floor=_BASS_FLOOR,
                                 top_floor=_TOP_FLOOR, targets=(72, 52),
                                 top_ceiling=_TOP_CEILING)
    assert with_ceiling == without, (with_ceiling, without)


def check_the_ceiling_never_pushes_the_bass_under_its_floor() -> None:
    """A gesture too wide for the compass to hold is LEFT where it is for the checker to report
    (D015), never squeezed by breaking the bass floor to satisfy the ceiling."""
    r = _peaking(peak=91, resolve_hi=88, lo_midi=33)   # dropping an octave would put the bass at 21
    seated = _octave_shift(
        retrieved=r, delta_pc=0, bass_floor=_BASS_FLOOR, top_floor=_TOP_FLOOR,
        targets=(88, 33), top_ceiling=_TOP_CEILING)
    assert 33 + seated >= _BASS_FLOOR, seated          # the floor holds


# ---- #0417: the close is seated inside the register the BODY held ---------------------------------

def check_stamp_close_handover_stamps_the_bodys_floor() -> None:
    """The final gains the lowest per-bar window low the script gives the lower voice over the
    BODY's bars -- the bound `gather` (a centre-relative marginal) cannot express."""
    plan = a_plan(genre="prelude", cadences=[_retrieved_cadence()])
    out = _stamp_close_handover(plan=plan, frame=_frame(gather={0: 67, 1: 47}),
                                script=_script(lo=48), scoring=_KEYBOARD,
                                request=None, tracer=NULL_TRACER)
    assert max(out.cadences, key=lambda c: c.bar).body_floor == 48


def check_the_close_floor_is_the_foundation_s() -> None:
    """S39 (K6): the floor is READ off the formation's foundation. With the foundation moved onto part 0 (a unit
    fixture the loader refuses: its foundation is not the last part) the floor is part 0's window low (60), where
    the register bass, the last part and a fixed index all read part 1's (48)."""
    moved = replace(_KEYBOARD, formation=with_foundation(load_formation("keyboard_2"), part=0))
    plan = a_plan(genre="prelude", cadences=[_retrieved_cadence()])
    out = _stamp_close_handover(plan=plan, frame=_frame(gather={0: 67, 1: 47}), script=_script(lo=48),
                                scoring=moved, request=None, tracer=NULL_TRACER)
    assert max(out.cadences, key=lambda c: c.bar).body_floor == 60


def check_the_close_floor_refuses_a_scoring_with_no_formation() -> None:
    """MUST-REJECT: the floor is the foundation's, so a handover on a formation-less scoring is refused by name
    rather than floored at the lowest seat."""
    plan = a_plan(genre="prelude", cadences=[_retrieved_cadence()])
    with pytest.raises(AssertionError, match="the close floor is the foundation's"):
        _stamp_close_handover(plan=plan, frame=_frame(gather={0: 67, 1: 47}), script=_script(lo=48),
                              scoring=a_scoring(), request=None, tracer=NULL_TRACER)


def check_the_floored_window_lifts_a_close_that_speaks_under_the_body() -> None:
    """The defect: the gesture is seated against the INSTRUMENT floor, so the close speaks far
    below a register the body never broke. Floored at the body's own, it takes the next legal
    seat up -- one whole octave, Bach's own spacing intact."""
    scoring = _KEYBOARD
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
    scoring = _KEYBOARD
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
        render_retrieved(spec=spec, metre=(4, 4), scoring=_KEYBOARD)


def check_a_body_floor_above_the_foundations_ceiling_is_refused() -> None:
    """The second fixture it MUST reject: a floor so high that the foundation's window itself inverts. That is
    a register-plan fault, named as one, rather than a silently clamped window."""
    spec = replace(_retrieved_cadence(gather_target={0: 67, 1: 47}), body_floor=120)
    with pytest.raises(AssertionError, match="above the foundation's own ceiling"):
        render_retrieved(spec=spec, metre=(4, 4), scoring=_KEYBOARD)


# ---- S1.0 C17: the mean over every line, and the gate over every seated voice --------------------------------

def _one_note_lines(*pitches: int) -> tuple:
    return tuple(((Fraction(0), _Q, m),) for m in pitches)


def check_octave_shift_centres_the_mean_over_every_line() -> None:
    """Three lines resolving on 79, 72, 60 toward targets 67, 24, 48: the terms are -12, -48, -12, the mean -24,
    so the shift is -24 -- where the outer two alone would give -12, and every line summed but halved as at two
    lines (-72 / 2 = -36) -36. Falsifies both slips."""
    three = RetrievedFinal(bwv="t", source_tonic_pc=0, bars=1, line_source=CLOSE_ROW_ACTUATOR_VOICES,
                           lines=_one_note_lines(79, 72, 60))
    assert _octave_shift(retrieved=three, delta_pc=0, bass_floor=0, top_floor=0, targets=(67, 24, 48)) == -24
    with pytest.raises(AssertionError, match="one target per line"):
        _octave_shift(retrieved=three, delta_pc=0, bass_floor=_BASS_FLOOR, top_floor=_TOP_FLOOR, targets=(67, 48))


@pytest.mark.parametrize("targets, shift", [((66, 54), 0), ((78, 66), 24)], ids=["0.5 -> 0", "1.5 -> 2"])
def check_a_half_octave_tie_rounds_to_even(targets: tuple[int, int], shift: int) -> None:
    """An ideal of exactly half an octave (and one and a half) rounds half to EVEN, as HEAD's did."""
    frame = RetrievedFinal(bwv="t", source_tonic_pc=0, bars=1, line_source=CLOSE_ROW_LANDING_FRAME,
                           lines=_one_note_lines(60, 48))
    assert _octave_shift(retrieved=frame, delta_pc=0, bass_floor=0, top_floor=0, targets=targets) == shift


_THREE_VOICES = {0: a_instrument(name="rh", sounding_low=53, sounding_high=89),
                 1: a_instrument(name="mid", sounding_low=41, sounding_high=77),
                 2: a_instrument(name="lh", sounding_low=29, sounding_high=65)}
# The three hands on the three-part keyboard formation (foundation last, on the left hand).
_THREE = formed(a_scoring(assignments=_THREE_VOICES, preferences={0: "high", 1: "mid", 2: "low"}),
                formation="keyboard_3_rh")


def _render_three(*, monkeypatch: pytest.MonkeyPatch, gather: dict[int, int] | None) -> list[object]:
    seen: list[object] = []
    monkeypatch.setattr(cadence_gesture_render, "_octave_shift", lambda **kw: (seen.append(kw["targets"]), 0)[1])
    three = RetrievedFinal(bwv="t", source_tonic_pc=0, bars=1, line_source=CLOSE_ROW_ACTUATOR_VOICES,
                           lines=_one_note_lines(72, 60, 48))
    spec = replace(a_cadence_spec(bar=8), retrieved=three, gather_target=gather)
    render_retrieved(spec=spec, metre=(4, 4), scoring=_THREE)
    return seen


@pytest.mark.parametrize("gather, targets", [({2: 47, 0: 67, 1: 55}, (67, 55, 47)), (None, None)],
                         ids=["every voice", "no gather"])
def check_the_render_passes_one_target_per_line_in_line_order(
        monkeypatch: pytest.MonkeyPatch, gather: dict[int, int] | None, targets: tuple[int, ...] | None) -> None:
    """The render hands `_octave_shift` one target per line in LINE order (the gather is written out of order,
    so a reader of its insertion order fails), or none where no gather was stamped."""
    assert _render_three(monkeypatch=monkeypatch, gather=gather) == [targets]


def check_a_gather_missing_a_seated_voice_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """Must-reject (S1.0 C22): the handover stamps a gather only when it covers every present voice (C17), so a
    partial one is a planner fault -- never the old quiet fall back to no targets."""
    with pytest.raises(AssertionError, match=r"misses seated voice\(s\) \[1\]"):
        _render_three(monkeypatch=monkeypatch, gather={0: 67, 2: 47})


def _frame3(*, gather: dict[int, int]) -> RegisterFrame:
    voices = (0, 1, 2)
    return RegisterFrame(
        home={v: HomeBand(centre=70.0 - 8 * v, half_width=3) for v in voices},
        shape={v: "flat" for v in voices}, opening={v: 0 for v in voices},
        apex=ApexSpan(bar_lo=1, bar_hi=8, midi_by_voice={0: 80, 1: 70, 2: 60}),
        gather=GatherSpec(bars_from_end=3, target_by_voice=gather), home_shift=None)


@pytest.mark.parametrize("gather, stamped", [({0: 67, 1: 55, 2: 47}, True), ({0: 67, 2: 47}, False)],
                         ids=["every voice", "the inner voice missing"])
def check_the_handover_needs_a_gather_for_every_seated_voice(gather: dict[int, int], stamped: bool) -> None:
    """MUST-REJECT: a three-voice frame whose gather lacks the inner voice leaves the final unstamped -- HEAD's
    gate asked for the outer two only and would have handed over."""
    scoring = _THREE
    script = RegisterScript(bars={v: tuple(BarWindow(target=60 - 6 * v, lo=48 - 6 * v, hi=72 - 6 * v)
                                           for _ in range(8)) for v in (0, 1, 2)}, events=())
    plan = a_plan(genre="prelude", cadences=[_retrieved_cadence()])
    out = _stamp_close_handover(plan=plan, frame=_frame3(gather=gather), script=script, scoring=scoring,
                                request=None, tracer=NULL_TRACER)
    final = max(out.cadences, key=lambda c: c.bar)
    assert (final.gather_target == gather) if stamped else (final.gather_target is None and out is plan)

