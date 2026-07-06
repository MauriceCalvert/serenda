"""#0121 Engine 3 -- the suspension chain (opportunistic). Technical: on a
suspended fifths leg the inner tone forms descending PAIRS -- the anchor's
third held over the next chord as its PREPARED seventh, falling by step to
the next anchor's third (the chained 7ths of Corelli/846) -- wherever the
zigzagging bass window leaves room; a hold is otherwise geometrically
impossible (the previous tone at or under the new bass) and the chain
re-anchors, never fakes. Hold chords carry the seventh flag (the held tone
is a chord member -- R015-clean by construction). Negative technical
(reject fixtures): suspend on a non-dyad floor throws; the unsuspended leg
forms no prepared sevenths (the falsifying contrast). Deterministic."""

from fractions import Fraction

import pytest

from figuration.fortspinnung.engine_library import load_engine, load_register
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.period import step_chord
from figuration.fortspinnung.plan import compile_prelude
from figuration.fortspinnung.plan_data import load_ending_lock
from figuration.fortspinnung.textures import LegTexture
from figuration.fortspinnung.voicing import voice_spreads

_ENGINE = load_engine("descending_fifths")
_REG = load_register("low")
_LOCK = load_ending_lock()
_C, _G = Key(0, "major"), Key(7, "major")
_MID_FLOOR = 54   # the arch-raised figure floor a mid-piece leg enjoys


def _leg(suspend: bool):
    tx = (LegTexture(intensity="held", chords_per_lead=4),
          LegTexture(intensity="held", suspend=suspend),
          LegTexture(intensity="held"))
    plan = compile_prelude(journey=(_G, _C), engine=_ENGINE, lock=_LOCK,
                           repeats=2, textures=tx)
    chords = tuple((pcs, root if pin is None else pin) for pcs, root, pin in
                   (step_chord(ps.step, key_pc=ps.key_pc, mode=ps.mode) for ps in plan))
    spreads = voice_spreads(chords=chords, reg=_REG, spans=(Fraction(7, 16),) * len(plan),
                            suspends=tuple(ps.suspend for ps in plan),
                            floors=(_MID_FLOOR,) * len(plan))
    leg2 = [i for i, ps in enumerate(plan) if 8 <= i < 22]   # the C-major final leg
    return plan, chords, spreads, leg2


def check_suspended_leg_chains_prepared_sevenths() -> None:
    """Every hold is either a TRUE suspension (prepared, a 7th over the new
    root, a chord member via the seventh flag, resolving down by step) or
    geometrically impossible (the chain tone at/under the new bass) -- and
    at least four true ones survive on this leg (the first wheel lap)."""
    plan, chords, spreads, leg2 = _leg(True)
    marks = [plan[i].suspend for i in leg2]
    assert "anchor" in marks and "hold" in marks and marks[-1] is None
    prepared = 0
    for i in leg2:
        if plan[i].suspend != "hold":
            continue
        held, prev = spreads[i].p1, spreads[i - 1].p1
        p0 = chords[i][1] + _REG.bass_base
        if held == prev:
            prepared += 1
            assert plan[i].step.seventh and held % 12 in chords[i][0], (
                f"step {i}: the held tone must be a chord member via the seventh flag"
            )
            assert (held - chords[i][1]) % 12 in (10, 11), (
                f"step {i}: the held tone must sound a 7th over the root"
            )
            if plan[i + 1].suspend == "anchor":
                fall = held - spreads[i + 1].p1
                assert fall in (1, 2), f"step {i}: must resolve DOWN by step, fell {fall}"
        else:
            assert prev <= p0, (
                f"step {i}: hold abandoned though geometrically possible "
                f"(prev {prev} > bass {p0})"
            )
    assert prepared >= 4, f"only {prepared} true suspensions survived the leg"


def check_unsuspended_leg_does_not_chain() -> None:
    """The falsifying contrast: without suspend the leg gains no seventh
    flags and forms no prepared sevenths."""
    plan, chords, spreads, leg2 = _leg(False)
    assert not [i for i in leg2 if plan[i].step.seventh], "unsuspended leg gained 7ths"
    holds = [i for i in leg2[1:]
             if spreads[i].p1 == spreads[i - 1].p1
             and (spreads[i].p1 - chords[i][1]) % 12 in (10, 11)]
    assert not holds, f"unsuspended leg formed prepared sevenths at {holds}"


def check_suspend_requires_a_dyad_floor() -> None:
    """Reject fixtures: suspensions ride the sustained inner tone, so a
    walking floor or a dialogue leg cannot suspend."""
    with pytest.raises(AssertionError, match="dyad-bearing floor"):
        LegTexture(intensity="walking", suspend=True)
    with pytest.raises(AssertionError, match="dyad-bearing floor"):
        LegTexture(intensity="sparse", chords_per_lead=3, suspend=True)