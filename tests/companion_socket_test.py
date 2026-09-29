"""The line-engine socket's falsifiable acceptance -- the follower's surviving checks (S8/S9).

The carrier-swap follower's proof obligations, promoted from the standalone spike to fixtures:
1. Hold-exemption -- the companion is NEVER passed to assert_run_realizes; a literal hold-check on a
   5/16 follower RAISES (the negative-technical fixture proving the exemption is mandatory).
2. No soft fallback -- the filter widens to a clean tone and THROWS when none exists (an over-constrained
   register raises, never a silent parallel).
The dialogue-driver checks (determinism, the hard veto across the swap, the carrier swap/boundary reset,
the own-side E004 positive) went with `realize_dialogue`, `advance_carrier` and
`CarrierToken.swap`/`.boundary`, deleted at the parts core's K3 (test-only, address-or-delete).
"""
from fractions import Fraction

import pytest

from common.domain import HarmonicSlot
from realizer.realize_carrier import CarrierToken
from realizer.realize_companion_ctx import CompanionCtx
from realizer.realize_contract import assert_run_realizes
from realizer.realize_follower import echo_follower
from realizer.realize_roles import LineRoles


# ---- 1. hold-exemption (negative-technical) --------------------------------------------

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


# ---- 2. no soft fallback (negative-musical: an over-constrained register throws) --------

def check_over_constrained_register_throws_not_falls_back() -> None:
    # A G-unison chord with the lead leaping up an octave: every own-side G the follower could seat
    # forms a parallel octave. The filter must widen, exhaust, and THROW -- never emit a parallel.
    g_unison = HarmonicSlot(
        start=Fraction(0), end=Fraction(1, 2), local_key="C", function="D", numeral="V", root_pc=7,
        chord_pcs=frozenset({7}), raised_natural_pcs=frozenset(), is_dominant_prep=False,
    )
    roles = LineRoles(voice=0, is_upper=True, partner_voices=(1,))
    carry = CarrierToken(prev_foll=55, prev_lead=43, low_seat=43, seam_lead=55, seam_foll=43)
    ctx = CompanionCtx(
        slot=g_unison, win_start=Fraction(0), win_end=Fraction(1, 2), roles=roles,
        placed={1: ((Fraction(0), Fraction(1, 2), 55, 5),)}, carry=carry, intensity="held",
    )
    with pytest.raises(AssertionError, match="ParallelUnavoidable"):
        echo_follower(ctx)
