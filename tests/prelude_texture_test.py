"""Per-section texture (finding #0120 Tier 1). Technical: the map compiles to
per-leg marks with a LEG-LOCAL swap phase (a piece-global schedule would hand
leg 2's opening lead LOW -- the falsifying fixture), and the texture-boundary
reset clears exactly the dialogue's memory. Negative technical (reject fixtures): a broken
follower / a running static bass / a solo tail swallowing a whole leg / a
mis-sized map / a map plus a global swap cadence all throw. Musical: the full
prelude's sections differ in low-voice density and the lock liquidates (pedal
on one rocked pitch class, last doorstep chord lead-alone); the REJECTED
fixture is #0120's cookie-cutter uniform map, which shows no such variety."""

from fractions import Fraction

import pytest

from figuration.fortspinnung.engine_library import load_engine
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.full_prelude import compose_full_prelude
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.period import PeriodThreads
from figuration.fortspinnung.plan import compile_prelude
from figuration.fortspinnung.plan_data import load_ending_lock
from figuration.fortspinnung.prelude import step_spans
from figuration.fortspinnung.textures import LegTexture, leg_marks

_ENGINE = load_engine("descending_fifths")
_LOCK = load_ending_lock()
_C, _G = Key(0, "major"), Key(7, "major")
# journey (C, G): leg lengths 6 (bent) / 7 (final, tonic dropped) / the lock
_LENS = (6, 7, len(_LOCK))


def check_texture_map_marks_each_leg() -> None:
    """Each segment carries its own kind/intensity; the solo tail marks only
    the lock's last chord."""
    tx = (LegTexture(intensity="held", chords_per_lead=4),
          LegTexture(intensity="broken"),
          LegTexture(intensity="held", solo_tail=1))
    plan = compile_prelude(journey=(_C, _G), engine=_ENGINE, lock=_LOCK, textures=tx)
    assert len(plan) == sum(_LENS)
    leg1, leg2, lock = plan[:6], plan[6:13], plan[13:]
    assert all(ps.lead_high is not None and ps.intensity == "held" for ps in leg1)
    assert all(ps.lead_high is None and ps.intensity == "broken" for ps in leg2)
    assert all(ps.lead_high is None and ps.intensity == "held" for ps in lock)
    assert [ps.solo for ps in plan] == [False] * (sum(_LENS) - 1) + [True]


def check_dialogue_swap_phase_is_leg_local() -> None:
    """A dialogue leg restarts its trade at its own first chord. Global index
    6 opens leg 2; a piece-global schedule (6 // 4 = 1) would hand that lead
    LOW -- the leg-local phase must open HIGH (statement first)."""
    tx = (LegTexture(intensity="held", chords_per_lead=4),
          LegTexture(intensity="sparse", chords_per_lead=4),
          LegTexture(intensity="held"))
    plan = compile_prelude(journey=(_C, _G), engine=_ENGINE, lock=_LOCK, textures=tx)
    assert [ps.lead_high for ps in plan[6:13]] == [True] * 4 + [False] * 3


def check_illegal_textures_throw() -> None:
    """The operator rulings are load-bearing: broken follower, running static
    bass, a whole-leg solo tail, a mis-sized map, a doubled swap cadence."""
    with pytest.raises(AssertionError, match="dialogue follower"):
        LegTexture(intensity="broken", chords_per_lead=4)
    with pytest.raises(AssertionError, match="static bass"):
        LegTexture(intensity="running")
    with pytest.raises(AssertionError, match="solo_tail"):
        leg_marks(LegTexture(intensity="held", solo_tail=3), 3)
    with pytest.raises(AssertionError, match="texture map"):
        compile_prelude(journey=(_C, _G), engine=_ENGINE, lock=_LOCK,
                        textures=(LegTexture(intensity="held"),))
    with pytest.raises(AssertionError, match="global chords_per_lead"):
        compile_prelude(journey=(_C, _G), engine=_ENGINE, lock=_LOCK, chords_per_lead=4,
                        textures=(LegTexture(intensity="held"),) * 3)


def _loaded_threads() -> PeriodThreads:
    """A PeriodThreads with every per-concern bundle carrying a distinct value."""
    st = PeriodThreads.fresh(Fraction(0))
    st.dialogue.prev_foll, st.dialogue.prev_lead, st.dialogue.prev_high = 60, 72, True
    st.lead.prev_seat, st.low.prev_low = 67, 48
    st.pedal.prev_bass_pc, st.pedal.octave, st.walk.prev_walk = 36, 12, 55
    return st


def check_texture_boundary_clears_only_dialogue_memory() -> None:
    """A static<->dialogue seam clears the answer threads and swap phase; the lead
    seat, low-register seat, pedal and walk belong to a register and survive.
    Falsifying fixture: a reset that also cleared the lead seat / pedal / walk."""
    st = _loaded_threads()
    st.texture_boundary()
    assert st.dialogue.prev_foll is None and st.dialogue.prev_lead is None
    assert st.dialogue.prev_high is None
    assert st.lead.prev_seat == 67 and st.low.prev_low == 48
    assert st.pedal.prev_bass_pc == 36 and st.pedal.octave == 12 and st.walk.prev_walk == 55


def check_carrier_swap_restarts_answer_and_lead_seat() -> None:
    """A carrier swap restarts the dialogue answer (foll/lead) AND the lead's
    figure seat -- the new lead restates -- but keeps ``prev_high`` (the caller
    sets it to the new lead) and every register thread. Falsifying fixture: a
    swap that spared the lead seat, or that also wiped the low seat / pedal."""
    st = _loaded_threads()
    st.carrier_swap()
    assert st.dialogue.prev_foll is None and st.dialogue.prev_lead is None
    assert st.lead.prev_seat is None
    assert st.dialogue.prev_high is True
    assert st.low.prev_low == 48 and st.pedal.octave == 12 and st.walk.prev_walk == 55


def _onsets(spans: tuple[Fraction, ...]) -> list[Fraction]:
    out: list[Fraction] = [Fraction(0)]
    for s in spans:
        out.append(out[-1] + s)
    return out


def _low_counts(events: list[PeriodEvent], spans: tuple[Fraction, ...]) -> list[int]:
    on = _onsets(spans)
    return [sum(1 for e in events if e.voice == 1 and on[i] <= e.onset < on[i + 1])
            for i in range(len(spans))]


def check_pedal_rock_direction_is_geometric() -> None:
    """Operator 2026-07-03: the G-home pedal's subcontra dip (D1) was "silly".
    The rock goes UP exactly when the upper octave stays strictly under the
    figure's floor (52 for this register), else DOWN: D pedal 38<->50 (up),
    G pedal 43<->31 (down, 846's low G). Falsifiable both ways: an
    unconditional -12 re-admits D1=26; an unconditional +12 re-admits G3=55
    above the figure's dives. Rendered UNVOICED: this check pins the pedal
    pitch pair itself (the voiced dyad adds the inner tone -- covered in
    prelude_voicing_test)."""
    for home, want in ((_G, {38, 50}), (_C, {43, 31})):
        events, plan, head, _ = compose_full_prelude(home=home, notes=5, repeats=2,
                                                     voiced=False)
        on = _onsets(step_spans(plan, head))
        pedal = {e.midi for e in events if e.voice == 1
                 and on[len(plan) - len(_LOCK)] <= e.onset < on[len(plan)]}
        assert pedal == want, f"home pc {home.pc}: lock pedal {sorted(pedal)}, want {sorted(want)}"


def check_full_prelude_sections_differ_and_lock_liquidates() -> None:
    """The approved map yields >= 3 distinct accompaniment densities across
    sections; the lock's pedal is ONE pitch class rocked over two octaves and
    the last doorstep chord is the lead utterly alone. The uniform map --
    #0120's cookie-cutter -- is the rejected fixture: one density everywhere.
    Rendered UNVOICED: this check pins the bare Tier-1 floor mechanics (the
    voiced dyad's depth is covered in prelude_voicing_test)."""
    events, plan, head, _ = compose_full_prelude(home=_C, notes=5, repeats=2, voiced=False)
    spans = step_spans(plan, head)
    on = _onsets(spans)
    counts = _low_counts(events, spans)
    assert plan[-1].solo and counts[-1] == 0, "the liquidation must bare the lead"
    pedal = [e.midi for e in events if e.voice == 1
             and on[len(plan) - len(_LOCK)] <= e.onset < on[len(plan)]]
    assert len({m % 12 for m in pedal}) == 1 and len(set(pedal)) == 2, (
        f"the lock must rock ONE pedal pitch class across two octaves, got {sorted(set(pedal))}"
    )
    uniform = (LegTexture(intensity="held", chords_per_lead=4),) * 5
    uni, uplan, uhead, _ = compose_full_prelude(home=_C, notes=5, repeats=2,
                                                textures=uniform, voiced=False)
    ucounts = _low_counts(uni, step_spans(uplan, uhead))
    # low-lead dialogue chords carry the running figure in the low voice, so
    # even the uniform map shows {solo, answer, figure}; the approved map must
    # STRICTLY out-vary it (sparse answers + broken drive add densities).
    assert len(set(counts)) > len(set(ucounts)) and len(set(counts)) >= 4, (
        f"textured densities {sorted(set(counts))} must out-vary the "
        f"cookie-cutter fixture {sorted(set(ucounts))}"
    )
