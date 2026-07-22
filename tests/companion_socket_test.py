"""The line-engine socket's falsifiable acceptance -- the spike's five checks + E004 (S8/S9).

The carrier-swap follower's proof obligations, promoted from the standalone spike to fixtures:
1. Determinism -- two independent runs are identical (A005/V001).
2. Hard veto -- find_pair_parallels(runner, companion) == [] in every window AND across the swap seam.
3. Hold-exemption -- the companion is NEVER passed to assert_run_realizes; a literal hold-check on a
   5/16 follower RAISES (the negative-technical fixture proving the exemption is mandatory).
4. Reset -- swap() nulls the dialogue answer + figure seat, keeps the low seat + physical seam.
5. No soft fallback -- the filter widens to a clean tone and THROWS when none exists (an over-constrained
   register raises, never a silent parallel). Plus an E004 musical POS: the follower stays own-side.
"""
from fractions import Fraction

import pytest

from checker.piece_checker_parallels import find_pair_parallels
from common.domain import HarmonicSlot, Note
from realizer.realize_carrier import CarrierToken
from realizer.realize_companion_ctx import CompanionCtx
from realizer.realize_contract import assert_run_realizes
from realizer.realize_dialogue import run_dialogue
from realizer.realize_follower import echo_follower
from realizer.realize_roles import LineRoles

from tests.socket_fixtures import dialogue_stretch, simple_runner


def _notes(raw: dict, voice: int) -> list[Note]:
    return [Note(pitch=m, onset=o, duration=d, voice=voice, degree=g) for o, d, m, g in raw[voice]]


# ---- 1. determinism ---------------------------------------------------------------------

def check_dialogue_is_byte_reproducible() -> None:
    raw_a, _ = run_dialogue(windows=dialogue_stretch(), lead_of=simple_runner)
    raw_b, _ = run_dialogue(windows=dialogue_stretch(), lead_of=simple_runner)
    assert raw_a == raw_b, "the dialogue must be deterministic -- two runs identical (A005/V001)"


# ---- 2. hard veto (every window AND the swap seam) --------------------------------------

def check_dialogue_has_no_parallels_across_windows_and_the_swap() -> None:
    raw, _ = run_dialogue(windows=dialogue_stretch(), lead_of=simple_runner)
    faults = find_pair_parallels(_notes(raw, 0), _notes(raw, 1), 0, 1)
    assert faults == [], (
        f"the follower is a selection among find_pair_parallels-clean notes; the emitted dialogue must "
        f"carry NO parallel perfect, including across the carrier swap; got {faults}"
    )


# ---- 3. hold-exemption (negative-technical) --------------------------------------------

def check_follower_hold_is_exempt_from_the_runner_contract() -> None:
    # A held follower on a 5/16 chord has a denominator-16 duration the frame-hold contract rejects;
    # a literal runner hold-check RAISES, proving the companion exemption is mandatory, not optional.
    g_slot = HarmonicSlot(
        start=Fraction(0), end=Fraction(1, 2), local_key="C", function="D", numeral="V", root_pc=7,
        chord_pcs=frozenset({7, 11, 2}), raised_natural_pcs=frozenset(), is_dominant_prep=False,
    )
    with pytest.raises(AssertionError):
        assert_run_realizes(
            figure="hold", bar_notes=[(Fraction(0), Fraction(5, 16), 67, 5)], slot=g_slot, metre=(4, 4),
        )


# ---- 4. reset (differential carrier swap / boundary) ------------------------------------

def check_swap_resets_the_dialogue_and_figure_seat_but_keeps_low_and_seam() -> None:
    token = CarrierToken(prev_foll=60, prev_lead=64, lead_seat=64, low_seat=48, seam_lead=64, seam_foll=48)
    swapped = token.swap()
    assert (swapped.prev_foll, swapped.prev_lead, swapped.lead_seat) == (None, None, None)
    assert (swapped.low_seat, swapped.seam_lead, swapped.seam_foll) == (48, 64, 48)


def check_boundary_resets_only_the_dialogue_answer() -> None:
    token = CarrierToken(prev_foll=60, prev_lead=64, lead_seat=64, low_seat=48, seam_lead=64, seam_foll=48)
    bounded = token.boundary()
    assert (bounded.prev_foll, bounded.prev_lead) == (None, None)
    assert bounded.lead_seat == 64 and bounded.low_seat == 48   # the figure seat survives a boundary


# ---- 5. no soft fallback (negative-musical: an over-constrained register throws) --------

def check_over_constrained_register_throws_not_falls_back() -> None:
    # A G-unison chord with the lead leaping up an octave: every own-side G the follower could seat
    # forms a parallel octave. The filter must widen, exhaust, and THROW -- never emit a parallel.
    g_unison = HarmonicSlot(
        start=Fraction(0), end=Fraction(1, 2), local_key="C", function="D", numeral="V", root_pc=7,
        chord_pcs=frozenset({7}), raised_natural_pcs=frozenset(), is_dominant_prep=False,
    )
    roles = LineRoles(voice=0, is_upper=True, partner_voices=(1,), tradeable=True, yields_on_parallel=True)
    carry = CarrierToken(prev_foll=55, prev_lead=43, lead_seat=43, low_seat=43, seam_lead=55, seam_foll=43)
    ctx = CompanionCtx(
        slot=g_unison, win_start=Fraction(0), win_end=Fraction(1, 2), roles=roles,
        placed={1: ((Fraction(0), Fraction(1, 2), 55, 5),)}, carry=carry, intensity="held",
    )
    with pytest.raises(AssertionError, match="ParallelUnavoidable"):
        echo_follower(ctx)


# ---- E004 musical positive: the follower stays own-side (no crossing) -------------------

def check_follower_stays_on_its_own_side_of_the_lead() -> None:
    raw, _ = run_dialogue(windows=dialogue_stretch(), lead_of=simple_runner)
    for window in dialogue_stretch():
        lead_voice, foll_voice = (0, 1) if window.lead_high else (1, 0)
        lead = [m for o, _d, m, _g in raw[lead_voice] if window.window.win_start <= o < window.window.win_end]
        foll = [m for o, _d, m, _g in raw[foll_voice] if window.window.win_start <= o < window.window.win_end]
        if not lead or not foll:
            continue
        high_is_lead: bool = window.lead_high
        # the high voice's notes must all sit above the low voice's -- no crossing (L004)
        assert (min(lead) > max(foll)) if high_is_lead else (min(foll) > max(lead)), (
            f"lead/follower crossed in window [{window.window.win_start}, {window.window.win_end}): "
            f"lead {sorted(lead)} vs follower {sorted(foll)}"
        )
