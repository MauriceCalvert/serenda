"""device_isa: the develop rosalia is UNCAPPED, and a carrier-swap ground develops per a per-bar
schedule (operator ruling 2026-08-13; planner_authority.md S12). The `_MAX_DEVELOP_RUN = 3` cap is
RETIRED -- it chopped a rosalia into <=3-bar develop/state runs, forbidding the very fortspinnung
it was meant to serve. A marching line has no length at which it is wrong; the one real rule (no
three IDENTICAL bars) now lives in the develop-schedule draw, not here.

A carrier-swap ground develops per the planner's per-bar schedule: a spec is emitted per maximal
run of constant (lead role, develop mode) -- the swap says WHICH voice carries, the develop says
HOW the figure moves, and they are orthogonal. A FLAT schedule (every bar one mode) reproduces the
per-role swap turns byte for byte, which is what keeps the un-planned ground and every non-develop
caller unchanged.

The swap arithmetic itself -- the per-turn roles, the escalation, the migration run -- is the
planner's owner schedule (planner.device_schedule_owner, prelude_voices.md S4.4); the ISA runs the
roles it is handed. Its laws are checked here at their new home, with the N=2 ratio and coprimality
key passed from theirs.
"""
from fractions import Fraction
from itertools import groupby

from common.constants_two_voice_texture import CARRIER_SWAP_COPRIME_BARS, TWO_VOICE_UPPER_LOWER_RATIO
from common.domain import GestureCell
from device_schedule.device_schedule_device_isa import (
    _SPUN,
    _develop_specs,
    _trade_specs,
)
from planner.device_schedule_owner import swap_roles

_CELL = GestureCell(intervals=(2, -3), durations=(Fraction(1, 16),) * 3)
# A planned slice standing in for whatever the piece-level grammar produced. Deliberately NOT a
# fifths cycle: the ISA is indifferent to what the harmony says, it only SPENDS its slice.
_WALK: tuple[int, ...] = (1, 2, 6, 4, 5, 1)
# The owner planner swaps PARTS (K2); the ISA still reads lead ROLES. At N=2 the rotation is (0, 1), the first
# part soprano-led and the foundation bass-led, written by hand (the model maps them with `lead_role_of`).
_ROTATION: tuple[int, int] = (0, 1)
_ROLE_OF_PART: dict[int, str] = {0: "soprano", 1: "bass"}


def _two_voice_roles(*, bars: int, swap: int, halve_from: int | None) -> list[str]:
    """The owner planner's swap parts for a block from bar 1, under the N=2 ratio and key, as the lead roles
    the ISA reads."""
    return [_ROLE_OF_PART[p] for p in swap_roles(bars=bars, swap=swap, start_bar=1, halve_from=halve_from,
                                                 ratio=TWO_VOICE_UPPER_LOWER_RATIO,
                                                 coprime=CARRIER_SWAP_COPRIME_BARS, rotation=_ROTATION)]


def check_a_develop_span_is_ONE_unbroken_run() -> None:
    """THE REJECT FIXTURE for the retired cap. A 6-bar descend is one spec marching all 6 bars --
    the capped code split it into descend(3) then state(3); this must not, and travel is free to
    run the whole span."""
    specs = _develop_specs(start_bar=1, bars=6, key="C", cell=_CELL, progression=_WALK,
                           develop="descend", family=_SPUN, role="soprano")
    assert len(specs) == 1, f"a develop span must be one unbroken run, got {len(specs)} specs"
    assert specs[0].spun_develop == "descend" and specs[0].bars == 6
    assert specs[0].progression == _WALK, "the whole planned slice runs through the one span"
    assert specs[0].lead_role == "soprano"


def check_a_FLAT_trade_is_exactly_the_per_role_swap_turns() -> None:
    """A trade with a flat develop schedule (every bar state -> develop None) coalesces to exactly
    the per-role swap turns: the byte-identity that keeps the un-planned ground and every caller not
    passing a plan unchanged."""
    bars = 8
    develops: tuple[None, ...] = (None,) * bars
    roles = _two_voice_roles(bars=bars, swap=2, halve_from=None)
    specs = _trade_specs(start_bar=1, bars=bars, key="C", cell=_CELL,
                         progression=tuple(range(bars)), develops=develops, roles=roles,
                         family=_SPUN)
    role_runs = [(k, len(list(g))) for k, g in groupby(roles)]
    assert [(s.lead_role, s.bars) for s in specs] == role_runs, (
        f"a flat trade must emit exactly the per-role turns {role_runs}, got "
        f"{[(s.lead_role, s.bars) for s in specs]}")
    assert all(s.spun_develop is None for s in specs), "a flat state trade develops nowhere"


def check_a_VARIED_trade_splits_a_role_turn_at_a_develop_change() -> None:
    """A varied develop schedule cuts a spec at every (role, develop) boundary -- within one
    soprano turn the figure may change mode -- while still tiling the span once and honouring the
    schedule bar by bar."""
    bars = 6
    develops = ("descend", "descend", None, None, "ascend", "ascend")   # varies inside each turn
    roles = _two_voice_roles(bars=bars, swap=3, halve_from=None)
    specs = _trade_specs(start_bar=1, bars=bars, key="C", cell=_CELL,
                         progression=tuple(range(bars)), develops=develops, roles=roles,
                         family=_SPUN)
    covered = [b for s in specs for b in range(s.start_bar, s.start_bar + s.bars)]
    assert covered == list(range(1, bars + 1)), f"specs must tile the span once, got {covered}"
    per_bar = [s.spun_develop for s in specs for _ in range(s.bars)]
    assert per_bar == list(develops), (
        f"the develop schedule must be honoured bar by bar; got {per_bar}")


def check_the_trade_progression_runs_continuously_across_the_splits() -> None:
    """However the (role, develop) splits fall, the specs take consecutive abutting slices of the
    device's progression -- the harmony walks straight through, losing no bar and restarting
    nowhere. Falsifiable against a split that drops a bar or re-slices from zero."""
    bars = 6
    develops = ("descend", None, "ascend", "ascend", None, "descend")
    prog = (1, 4, 5, 6, 2, 3)
    roles = _two_voice_roles(bars=bars, swap=2, halve_from=None)
    specs = _trade_specs(start_bar=1, bars=bars, key="C", cell=_CELL,
                         progression=prog, develops=develops, roles=roles,
                         family=_SPUN)
    stitched: tuple[int, ...] = tuple(d for s in specs for d in s.progression)
    assert stitched == prog, f"the slices must stitch back to the whole progression, got {stitched}"


# The break plan's MIGRATION no longer passes through the ISA: the owner planner applies it
# (planner.device_schedule_owner), and its hand-worked maps -- the (5, 4) run over 12 bars, the run
# clipped at a block edge, the fixed contract's migration -- are in tests/device_schedule_owner_test.py.


def check_the_swap_period_halves_at_the_escalation() -> None:
    """`swap_roles` still escalates: from `halve_from` on, the soprano turn halves (the piece's
    one structural press). Before the boundary the turn is the mined period; after, half of it."""
    roles = _two_voice_roles(bars=12, swap=2, halve_from=7)
    runs_before = [len(list(g)) for k, g in groupby(roles[:6]) if k == "soprano"]
    runs_after = [len(list(g)) for k, g in groupby(roles[6:]) if k == "soprano"]
    assert max(runs_before) == 2, f"before the escalation the soprano turn is the period 2, got {runs_before}"
    assert max(runs_after) == 1, f"after it the turn has halved to 1, got {runs_after}"
