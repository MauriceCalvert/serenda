"""The owner planner (planner.device_schedule_owner, prelude_voices.md S4.4, S10 S1.0 C3): WHO carries
the running figure in every body bar, planned before any span exists, by two tenure laws.

`period_pair` (the device walk): one per-piece swap period P from the clock population; per trade
block the soprano takes P and the bass `bass_led_bars(P)`, halving once at the piece's press bar,
each block restarting on the soprano; the break plan's migration sinks the figure into the bass
inside swap blocks only; a D.solo block takes the per-piece solo register; a develop rosalia, a
plain spin and a pedal keep the soprano. `even_split` (the phase bank): the SPIN cut into near-equal
turns alternating from the soprano, drawing nothing.

Since K2 (docs/Tier3_Design/nvoice_parts.md S4.1) the owners are PARTS of the formation, named by the
texture preset's selectors (`planner.owner_clock.owner_parts`): at N=2 on any two-part formation the
soprano is part 0 (the first part) and the bass part 1 (the foundation), so the maps below spell S / B
for parts 0 / 1 and plan with `OwnerParts(rotation=(0, 1), pedal=0, develop=0, spin=0, migration=1)`.
A few checks move a part to show the planner reads the parts it is handed, not the soprano literal.

Every owner map below is WORKED BY HAND from those rules and written out bar by bar -- none is
derived through the code under test. They read the real device vocabulary (base_recipes.yaml:
D.trade swaps every 2 bars and halves at 0.65 of the piece) and the real clock constants (the corpus
upper : lower ratio 2.27, the coprimality key 7); `_vocabulary_as_worked` refuses a vocabulary
the maps were not worked against, so a retuned recipe fails there, by name, rather than as eight
wrong maps. Device names (`D.trade`) are the device vocabulary, not genres (M010).

The planner-level SAME-TREE check (tests/owner_schedule_same_tree_test.py) builds real plans (no render) and
holds every figuration span's `lead_part` to the schedule the plan carries.
"""
import dataclasses
import inspect

import pytest

from close.close_length import inverse_cdf
from common.constants_phase_bank_arch import SPIN_SWAP_BARS
from common.constants_two_voice_contract import CONTRACT_FIXED_LEAPING_BASS, CONTRACT_SWAP_DIALOGUE
from common.constants_two_voice_texture import CARRIER_SWAP_COPRIME_BARS, TWO_VOICE_UPPER_LOWER_RATIO
from common.domain_owner_schedule import OwnerSchedule, OwnerTurn
from common.testing.dto_builders import a_scoring
from common.testing.scoring_builders import a_consort_scoring, a_keyboard_scoring
from composition_model.device_schedule_geometry import recipes
from planner.device_schedule_owner import (
    bass_led_bars,
    even_split,
    migrated,
    plan_owner_schedule,
    press_bar,
    swap_roles,
)
from planner.owner_clock import OwnerParts, PeriodClock, owner_parts, two_voice_clock

_S: int = 0   # the first part (formation part order): the soprano-led upper part at N=2
_B: int = 1   # the foundation: the bass-led part at N=2
_ROTATION: tuple[int, int] = (_S, _B)
# The N=2 owner parts every shipped preset resolves to on a two-part formation (K2).
_N2_PARTS: OwnerParts = OwnerParts(rotation=_ROTATION, pedal=_S, develop=_S, spin=_S, migration=_B)
_SWAP: str = "swap_turn"
_MIGRATION: str = "migration"
_SOLO: str = "solo"
_DEVELOP: str = "develop"
_SPIN: str = "spin"
_PEDAL: str = "pedal"
_PHASE: str = "phase"
_LETTER: dict[int, str] = {_S: "S", _B: "B"}

_TRADE: str = "D.trade"
_IMITATE: str = "D.imitate"
_SOLO_DEVICE: str = "D.solo"
_SEQUENCE_DOWN: str = "D.sequence.down"
_PEDAL_DEVICE: str = "D.pedal"
_CLOSE: str = "D.close"

# A piece long enough that the press (round(40 * 0.65) = b26) falls past every block below that
# does not test it, so those maps are the plain period.
_FAR_PRESS_TOTAL: int = 40


def _vocabulary_as_worked() -> None:
    """The precondition every hand-worked map rests on: the vocabulary the maps were worked against."""
    trade = recipes().device(_TRADE)
    assert (trade.swap_period_bars, trade.swap_halves_at) == (2, 0.65), (
        f"the owner maps in this file were worked by hand for D.trade swapping every 2 bars and "
        f"halving at 0.65; base_recipes.yaml now says {trade.swap_period_bars} / {trade.swap_halves_at} "
        f"-- re-work the maps")
    assert (TWO_VOICE_UPPER_LOWER_RATIO, CARRIER_SWAP_COPRIME_BARS) == (2.27, 7), (
        "the bass turns in this file were worked for ratio 2.27 and coprimality key 7")
    assert {recipes().device(d).develop for d in (_TRADE, _IMITATE, _SOLO_DEVICE)} == {"state"}
    assert recipes().device(_SEQUENCE_DOWN).develop != "state"


def _plan(
    blocks: list[tuple[int, int, str]], *, total_bars: int = _FAR_PRESS_TOTAL,
    contract: str = CONTRACT_SWAP_DIALOGUE, migration: tuple[int, int] | None = None,
    solo_part: int = _S, seed: int = 1, parts: OwnerParts = _N2_PARTS,
) -> OwnerSchedule:
    _vocabulary_as_worked()
    return plan_owner_schedule(blocks=blocks, devices=recipes().devices, contract=contract,
                               total_bars=total_bars, migration=migration, solo_part=solo_part,
                               parts=parts, seed=seed)


def _owners(schedule: OwnerSchedule) -> str:
    """The per-bar owners as the hand maps spell them: `S S B S`."""
    return " ".join(_LETTER[t.owner] for t in schedule.turns for _bar in range(t.bars))


def _causes(schedule: OwnerSchedule) -> list[str]:
    return [t.cause for t in schedule.turns for _bar in range(t.bars)]


def _roles(**kwargs: object) -> str:
    """`swap_roles` on the real clock's ratio and key and the N=2 rotation, spelled as the hand maps are."""
    return " ".join(_LETTER[r] for r in swap_roles(ratio=TWO_VOICE_UPPER_LOWER_RATIO,
                                                   coprime=CARRIER_SWAP_COPRIME_BARS, rotation=_ROTATION,
                                                   **kwargs))


# ---- period_pair: hand-worked owner maps ------------------------------------------------------

def check_P2_on_a_four_bar_trade_is_S_S_B_S() -> None:
    """P = 2: a soprano turn of 2, a bass turn of bass_led_bars(2) = 1 (2 / 2.27 rounds to 1, role
    period 3 coprime to 7), then the soprano again, clipped by the block."""
    s = _plan([(1, 4, _TRADE)])
    assert _owners(s) == "S S B S", _owners(s)
    assert s.turns == (OwnerTurn(start=1, bars=2, owner=_S, cause=_SWAP),
                       OwnerTurn(start=3, bars=1, owner=_B, cause=_SWAP),
                       OwnerTurn(start=4, bars=1, owner=_S, cause=_SWAP)), s.turns
    assert (s.first_bar, s.end_bar) == (1, 5)


def check_P4_gives_a_bass_turn_of_2() -> None:
    """P = 4: wanted 4 / 2.27 = 1.76, so b = 2 (role period 6) is both the nearest turn and coprime
    to the key (b = 3's role period 7 would LOCK with it); the coprimality preference itself is
    exercised at P = 5 (`check_bass_led_bars_hand_values`). The docstring this law carried in the ISA
    said 4 gives 1; it gives 2. Halved from bar 7 the soprano turn becomes 2 and the bass turn 1."""
    assert _roles(bars=12, swap=4, start_bar=1, halve_from=None) == "S S S S B B S S S S B B"
    assert _roles(bars=12, swap=4, start_bar=1, halve_from=7) == "S S S S B B S S B S S B"


def check_a_turn_straddling_the_press_keeps_the_old_period() -> None:
    """The press is the PIECE's (round(18 * 0.65) = b12), found by whichever trade block holds it:
    the first trade (b1-6) never halves, the second (b11-16) opens a soprano turn at b11 that
    STRADDLES b12 and so runs its full 2 bars, and only the next exchange runs at the halved period
    1. Clamping at the press would sound b12 as a bass bar -- an early swap, an artefact of the
    arithmetic. The imitate between keeps the soprano (a plain spin), and its cause keeps its
    soprano bars out of the neighbouring swap turns."""
    s = _plan([(1, 6, _TRADE), (7, 4, _IMITATE), (11, 6, _TRADE)], total_bars=18)
    assert _owners(s) == "S S B S S B S S S S S S B S B S", _owners(s)
    assert _causes(s) == [_SWAP] * 6 + [_SPIN] * 4 + [_SWAP] * 6
    # The law alone, P = 4 halved from b3: the b1 soprano turn straddles b3 and keeps all four bars.
    assert _roles(bars=12, swap=4, start_bar=1, halve_from=3) == "S S S S B S S B S S B S"


def check_a_migration_sinks_the_figure_into_the_bass_over_its_run() -> None:
    """Migration (5, 4) over a 12-bar trade: the swap reads S S B | S S B | S S B | S S B and bars
    5-8 go to the bass whatever it said. b9 is a swap bass turn that ABUTS the migration run: same
    owner, different cause, so it is its own turn."""
    s = _plan([(1, 12, _TRADE)], migration=(5, 4))
    assert _owners(s) == "S S B S B B B B B S S B", _owners(s)
    assert _causes(s) == [_SWAP] * 4 + [_MIGRATION] * 4 + [_SWAP] * 4
    assert s.turns[3:5] == (OwnerTurn(start=5, bars=4, owner=_B, cause=_MIGRATION),
                            OwnerTurn(start=9, bars=1, owner=_B, cause=_SWAP)), s.turns
    assert [migrated(bar=b, migration=(5, 4)) for b in (4, 5, 8, 9)] == [False, True, True, False]
    assert not migrated(bar=5, migration=None)


def check_a_migration_is_clipped_at_the_swap_block_edge() -> None:
    """The run applies only INSIDE a swap block. Past the trade's right edge (run b9-12, trade
    b5-10) the imitate keeps the soprano; before its left edge (run b3-6) likewise. Inside, the swap
    from b5 reads S S B S S B."""
    blocks = [(1, 4, _IMITATE), (5, 6, _TRADE), (11, 4, _IMITATE)]
    right = _plan(blocks, migration=(9, 4))
    assert _owners(right) == "S S S S S S B S B B S S S S", _owners(right)
    assert _causes(right) == [_SPIN] * 4 + [_SWAP] * 4 + [_MIGRATION] * 2 + [_SPIN] * 4
    left = _plan(blocks, migration=(3, 4))
    assert _owners(left) == "S S S S B B B S S B S S S S", _owners(left)
    assert _causes(left) == [_SPIN] * 4 + [_MIGRATION] * 2 + [_SWAP] * 4 + [_SPIN] * 4


def check_fixed_leaping_bass_never_swaps_and_refuses_a_migration() -> None:
    """The fixed-division contract zeroes the swap: a trade is one plain soprano run, cause `spin`. Until M2
    the migration run still applied there and sank the figure into the bass; the contract admits none since
    (ruled 2026-09-28), so a run handed in under it is REFUSED by name -- the break plan drops it at the draw
    and production never hands one. The swap dialogue's run (checks above) is unchanged."""
    plain = _plan([(1, 12, _TRADE)], contract=CONTRACT_FIXED_LEAPING_BASS)
    assert plain.turns == (OwnerTurn(start=1, bars=12, owner=_S, cause=_SPIN),), plain.turns
    with pytest.raises(AssertionError, match="admits no migration.*ruled 2026-09-28"):
        _plan([(1, 12, _TRADE)], contract=CONTRACT_FIXED_LEAPING_BASS, migration=(5, 4))


def check_a_solo_block_takes_the_drawn_solo_register_for_every_bar() -> None:
    """D.solo on a bass-drawn piece is bass in EVERY bar, cause `solo`; a migration run over it is
    not a swap block's and changes nothing. The trade after it restarts on the soprano."""
    alone = _plan([(1, 6, _SOLO_DEVICE)], solo_part=_B)
    assert alone.turns == (OwnerTurn(start=1, bars=6, owner=_B, cause=_SOLO),), alone.turns
    s = _plan([(1, 4, _IMITATE), (5, 6, _SOLO_DEVICE), (11, 4, _TRADE)], solo_part=_B, migration=(5, 4))
    assert _owners(s) == "S S S S B B B B B B S S B S", _owners(s)
    assert _causes(s) == [_SPIN] * 4 + [_SOLO] * 6 + [_SWAP] * 4
    soprano = _plan([(1, 4, _IMITATE), (5, 6, _SOLO_DEVICE)], solo_part=_S)
    assert soprano.turns == (OwnerTurn(start=1, bars=4, owner=_S, cause=_SPIN),
                             OwnerTurn(start=5, bars=6, owner=_S, cause=_SOLO)), soprano.turns


def check_develop_pedal_and_imitate_keep_the_soprano() -> None:
    """A develop rosalia, a pedal and a plain spin seat the parts the N=2 presets name for them -- the
    first part, soprano-led -- each under its own cause; a migration run over all of them, and a bass
    solo part, move none of them (no swap block, no solo block)."""
    blocks = [(1, 6, _SEQUENCE_DOWN), (7, 3, _PEDAL_DEVICE), (10, 4, _IMITATE)]
    expected = (OwnerTurn(start=1, bars=6, owner=_S, cause=_DEVELOP),
                OwnerTurn(start=7, bars=3, owner=_S, cause=_PEDAL),
                OwnerTurn(start=10, bars=4, owner=_S, cause=_SPIN))
    assert _plan(blocks).turns == expected
    assert _plan(blocks, migration=(1, 13), solo_part=_B).turns == expected


def check_each_device_seats_the_part_its_preset_selector_names() -> None:
    """The planner reads the parts it is handed (K2), never a soprano literal: with the develop, pedal and spin
    parts moved to the foundation and the rotation led by it, the same blocks as above are all bass-owned, the
    trade opens on the bass, and the migration run sinks the figure into part 0. Falsifiable against a planner
    that still wrote `soprano` for any of the four."""
    moved = OwnerParts(rotation=(_B, _S), pedal=_B, develop=_B, spin=_B, migration=_S)
    blocks = [(1, 6, _SEQUENCE_DOWN), (7, 3, _PEDAL_DEVICE), (10, 4, _IMITATE)]
    assert _plan(blocks, parts=moved).turns == (OwnerTurn(start=1, bars=6, owner=_B, cause=_DEVELOP),
                                                OwnerTurn(start=7, bars=3, owner=_B, cause=_PEDAL),
                                                OwnerTurn(start=10, bars=4, owner=_B, cause=_SPIN))
    # The rotation led by the foundation: B B S B on four trade bars (the first part's turn is P = 2, the
    # second's bass_led_bars(2) = 1 whichever part leads).
    assert _owners(_plan([(1, 4, _TRADE)], parts=moved)) == "B B S B"
    # The migration run over a 12-bar trade lands on the migration part (here part 0).
    s = _plan([(1, 12, _TRADE)], migration=(5, 4), parts=moved)
    assert _owners(s) == "B B S B S S S S S B B S", _owners(s)
    assert _causes(s) == [_SWAP] * 4 + [_MIGRATION] * 4 + [_SWAP] * 4


def check_two_abutting_trade_blocks_each_restart_on_the_soprano() -> None:
    """Roles restart per SUB-block (plan_break's output blocks): b5 opens a fresh 2-bar soprano turn
    rather than finishing the first block's clipped one, so b6 is soprano -- a continuing swap
    would have made it bass (S S B S S B S S)."""
    s = _plan([(1, 4, _TRADE), (5, 4, _TRADE)])
    assert _owners(s) == "S S B S S S B S", _owners(s)
    assert s.turns == (OwnerTurn(start=1, bars=2, owner=_S, cause=_SWAP),
                       OwnerTurn(start=3, bars=1, owner=_B, cause=_SWAP),
                       OwnerTurn(start=4, bars=3, owner=_S, cause=_SWAP),
                       OwnerTurn(start=7, bars=1, owner=_B, cause=_SWAP),
                       OwnerTurn(start=8, bars=1, owner=_S, cause=_SWAP)), s.turns


def check_the_planner_refuses_blocks_it_cannot_own() -> None:
    """MUST-REJECT: blocks that leave a gap (b5 unowned), and a cadence device, whose bars are the
    close's and never the body's."""
    with pytest.raises(AssertionError, match="contiguous body blocks"):
        _plan([(1, 4, _TRADE), (6, 4, _IMITATE)])
    with pytest.raises(AssertionError, match="only a spin or a pedal"):
        _plan([(1, 4, _TRADE), (5, 2, _CLOSE)])
    with pytest.raises(AssertionError, match="contiguous body blocks"):
        _plan([])
    with pytest.raises(AssertionError, match="contiguous body blocks"):
        _plan([(1, 4, _TRADE), (3, 4, _TRADE)])        # overlapping: b3-4 would have two owners


def check_the_planner_reads_P_the_ratio_and_the_key_from_its_clock(monkeypatch: pytest.MonkeyPatch) -> None:
    """At N=2 the clock's three values equal their constant homes, so a planner that bypassed the clock
    -- the recipe's own swap period in place of the drawn P, the ratio or the key written in, the draw
    skipped -- would pass every other check here. A clock whose P is 4, ratio 4.0 and key 1 (a key that
    is coprime to everything) must drive the map: the soprano turn is P = 4 and the bass turn is
    bass_led_bars(4, 4.0, 1) = 1, so on 12 bars far from the press: S S S S B S S S S B S S. The real
    clock (P 2, ratio 2.27, key 7) would give S S B S S B ..., and P 4 on the real ratio S S S S B B ..."""
    import planner.device_schedule_owner as owner_law
    monkeypatch.setattr(owner_law, "two_voice_clock",
                        lambda devices: PeriodClock(periods=((4, 1.0),), ratio=4.0, coprime=1))
    s = plan_owner_schedule(blocks=[(1, 12, _TRADE)], devices=recipes().devices, contract=CONTRACT_SWAP_DIALOGUE,
                            total_bars=_FAR_PRESS_TOTAL, migration=None, solo_part=_S, parts=_N2_PARTS, seed=1)
    assert _owners(s) == "S S S S B S S S S B S S", _owners(s)


def check_swap_roles_alternates_the_rotation_it_is_handed() -> None:
    """The law alternates rotation[0] and rotation[1] from the first: parts 2 and 0 of a three-part formation
    alternate exactly as the soprano and the bass do (P = 2, the second turn 1)."""
    parts = swap_roles(bars=4, swap=2, start_bar=1, halve_from=None, ratio=TWO_VOICE_UPPER_LOWER_RATIO,
                       coprime=CARRIER_SWAP_COPRIME_BARS, rotation=(2, 0))
    assert parts == [2, 2, 0, 2], parts


@pytest.mark.parametrize("rotation", [(0,), (0, 1, 2), ()])
def check_swap_roles_refuses_a_rotation_that_is_not_a_pair(rotation: tuple[int, ...]) -> None:
    """MUST-REJECT: `period_pair` is a two-part law; one part cannot trade and a third has no turn length."""
    with pytest.raises(AssertionError, match="period_pair alternates a rotation of two parts"):
        swap_roles(bars=4, swap=2, start_bar=1, halve_from=None, ratio=TWO_VOICE_UPPER_LOWER_RATIO,
                   coprime=CARRIER_SWAP_COPRIME_BARS, rotation=rotation)


# ---- bass_led_bars, press_bar ------------------------------------------------------------------

def check_bass_led_bars_hand_values() -> None:
    """1 -> 1 (the escalated period still hands over); 2 -> 1 (the corpus 2:1, role period 3);
    4 -> 2 (role period 6); 5 -> 3, NOT the ratio's own 2, whose role period 7 locks with the key."""
    kw = {"ratio": TWO_VOICE_UPPER_LOWER_RATIO, "coprime": CARRIER_SWAP_COPRIME_BARS}
    assert bass_led_bars(period=1, **kw) == 1
    assert bass_led_bars(period=2, **kw) == 1
    assert bass_led_bars(period=4, **kw) == 2
    assert bass_led_bars(period=5, **kw) != 2
    assert bass_led_bars(period=5, **kw) == 3


def check_bass_led_bars_key_order_is_coprime_then_ratio_then_shorter() -> None:
    """The ranking key: coprimality with the key FIRST (period 5 under key 7 gives 3, under key 1 --
    where every period is coprime -- the ratio's own 2), then nearness to the ratio, then the
    shorter turn (period 3 at ratio 2 wants 1.5; 1 and 2 tie, 1 wins). The ratio and the key are
    PARAMETERS of the law, and each moves the answer."""
    assert bass_led_bars(period=5, ratio=TWO_VOICE_UPPER_LOWER_RATIO, coprime=7) == 3
    assert bass_led_bars(period=5, ratio=TWO_VOICE_UPPER_LOWER_RATIO, coprime=1) == 2
    assert bass_led_bars(period=3, ratio=2.0, coprime=7) == 1


def check_bass_led_bars_never_empties_and_prefers_a_role_period_that_cannot_lock() -> None:
    """For every period 1-32: a real turn, never longer than the soprano's, whose role period is
    coprime to the key wherever such a turn exists. It RANKS rather than gates, so it never aborts."""
    from math import gcd
    for period in range(1, 33):
        b = bass_led_bars(period=period, ratio=TWO_VOICE_UPPER_LOWER_RATIO, coprime=CARRIER_SWAP_COPRIME_BARS)
        assert 1 <= b <= period, f"swap {period}: a bass turn of {b} is no swap, or outruns the soprano's"
        exists = any(gcd(period + c, CARRIER_SWAP_COPRIME_BARS) == 1 for c in range(1, period + 1))
        assert gcd(period + b, CARRIER_SWAP_COPRIME_BARS) == 1 or not exists, (
            f"swap {period}: role period {period + b} locks with the {CARRIER_SWAP_COPRIME_BARS}-bar key")


def check_press_bar_hand_values() -> None:
    """None: no escalation. Otherwise round(total * fraction), half-EVEN on the same double
    (10 * 0.65 is exactly 6.5, which rounds to 6), and never before bar 1."""
    assert press_bar(halves_at=None, total_bars=40) is None
    assert press_bar(halves_at=0.65, total_bars=40) == 26
    assert press_bar(halves_at=0.65, total_bars=18) == 12
    assert press_bar(halves_at=0.65, total_bars=10) == 6
    assert press_bar(halves_at=0.01, total_bars=10) == 1


def check_press_bar_refuses_a_fraction_outside_the_open_unit_interval() -> None:
    """MUST-REJECT: a press at the piece's start or end, or past it, is no press."""
    for halves_at in (0.0, 1.0, 1.5):
        with pytest.raises(AssertionError, match="strictly inside"):
            press_bar(halves_at=halves_at, total_bars=40)


# ---- even_split --------------------------------------------------------------------------------

def check_even_split_hand_values() -> None:
    """The phase bank's SPIN at the arch's turn length 3: max(2, round(total / 3)) turns, the LATER
    turns taking the remainder, alternating from the soprano, every cause `phase`."""
    assert SPIN_SWAP_BARS == 3, f"these splits were worked for turns of 3, the arch now says {SPIN_SWAP_BARS}"
    assert even_split(start_bar=5, total=13, turn_bars=SPIN_SWAP_BARS, rotation=_ROTATION) == (
        OwnerTurn(start=5, bars=3, owner=_S, cause=_PHASE),
        OwnerTurn(start=8, bars=3, owner=_B, cause=_PHASE),
        OwnerTurn(start=11, bars=3, owner=_S, cause=_PHASE),
        OwnerTurn(start=14, bars=4, owner=_B, cause=_PHASE))
    assert even_split(start_bar=1, total=4, turn_bars=SPIN_SWAP_BARS, rotation=_ROTATION) == (
        OwnerTurn(start=1, bars=2, owner=_S, cause=_PHASE),
        OwnerTurn(start=3, bars=2, owner=_B, cause=_PHASE))
    assert even_split(start_bar=1, total=8, turn_bars=SPIN_SWAP_BARS, rotation=_ROTATION) == (
        OwnerTurn(start=1, bars=2, owner=_S, cause=_PHASE),
        OwnerTurn(start=3, bars=3, owner=_B, cause=_PHASE),
        OwnerTurn(start=6, bars=3, owner=_S, cause=_PHASE))
    # Alternating owners, contiguous: the turns are a valid schedule as they stand.
    OwnerSchedule(turns=even_split(start_bar=5, total=13, turn_bars=SPIN_SWAP_BARS, rotation=_ROTATION))


def check_even_split_cycles_the_rotation_it_is_handed() -> None:
    """The turns cycle the rotation's parts by index from its first (K2): led by the foundation the same 13 bars
    open on part 1, and a three-part rotation (2, 0, 1) cycles all three, wrapping on the fourth turn."""
    assert [t.owner for t in even_split(start_bar=5, total=13, turn_bars=SPIN_SWAP_BARS, rotation=(_B, _S))] == [
        _B, _S, _B, _S]
    assert [t.owner for t in even_split(start_bar=5, total=13, turn_bars=SPIN_SWAP_BARS, rotation=(2, 0, 1))] == [
        2, 0, 1, 2]


def check_even_split_draws_nothing() -> None:
    """It is a pure function of the bar count and the rotation: its signature takes no rng and no seed."""
    assert set(inspect.signature(even_split).parameters) == {"start_bar", "total", "turn_bars", "rotation"}


def check_even_split_refuses_a_spin_that_cannot_trade_hands() -> None:
    """MUST-REJECT: one bar cannot be cut into two turns, and a turn length of 0 is no turn."""
    with pytest.raises(AssertionError, match="cannot trade hands"):
        even_split(start_bar=1, total=1, turn_bars=SPIN_SWAP_BARS, rotation=_ROTATION)
    with pytest.raises(AssertionError, match="cannot trade hands"):
        even_split(start_bar=1, total=8, turn_bars=0, rotation=_ROTATION)


# ---- owner_parts: a preset's selectors resolved on the piece's formation -------------------------------

_SHIPPED_PRESETS: tuple[str, ...] = ("arch_2v", "leaping_bass_2v", "runner_companions_2v")


@pytest.mark.parametrize("texture", _SHIPPED_PRESETS)
@pytest.mark.parametrize("consort", ["harpsichord", "violin_cello"])
def check_owner_parts_at_N2_are_the_first_part_and_the_foundation(texture: str, consort: str) -> None:
    """On a keyboard (keyboard_2) and a duo (duo_2) every shipped preset resolves to the N=2 parts the maps above
    are worked with -- so K2 moved no owner (byte-identical output)."""
    scoring = a_keyboard_scoring() if consort == "harpsichord" else a_consort_scoring(consort=consort)
    assert scoring.formation is not None, consort
    assert owner_parts(texture=texture, scoring=scoring) == _N2_PARTS, (texture, consort)


def check_owner_parts_refuses_a_scoring_that_carries_no_formation() -> None:
    """MUST-REJECT: a hand-built scoring with no formation cannot resolve a selector, and says how to fix it."""
    with pytest.raises(AssertionError, match="this scoring carries none"):
        owner_parts(texture="runner_companions_2v", scoring=a_scoring())


# ---- the one-point clock -----------------------------------------------------------------------

def check_the_N2_clock_is_one_point_on_the_vocabulary_period() -> None:
    """The N=2 population is the vocabulary's own swap period, alone; its ratio and key are the
    constants' homes."""
    _vocabulary_as_worked()
    clock = two_voice_clock(devices=recipes().devices)
    assert clock.periods == ((2, 1.0),), clock.periods
    assert (clock.ratio, clock.coprime) == (TWO_VOICE_UPPER_LOWER_RATIO, CARRIER_SWAP_COPRIME_BARS)


def check_P_is_2_for_every_draw() -> None:
    """A one-point population returns its point for ANY u -- the endpoints and a grid -- so the
    schedule is the same at every seed (the D018 debt S2's N=3 rows retire)."""
    clock = two_voice_clock(devices=recipes().devices)
    for u in (0.0, 1.0 - 1e-12, *(i / 50 for i in range(50))):
        assert inverse_cdf(cdf=clock.periods, u=u) == 2, u
    # The press at round(22 * 0.65) = b14 lands inside the trade (b5-16), so the map carries both
    # periods: S S B | S S B | S S B at 2, then S B S at 1. The solo block is soprano-drawn.
    blocks = [(1, 4, _IMITATE), (5, 12, _TRADE), (17, 4, _SOLO_DEVICE)]
    first = _plan(blocks, total_bars=22, seed=1)
    assert _owners(first) == "S S S S S S B S S B S S B S B S S S S S", _owners(first)
    assert _causes(first) == [_SPIN] * 4 + [_SWAP] * 12 + [_SOLO] * 4
    for seed in (*range(1, 25), *range(1000, 1025)):
        assert _plan(blocks, total_bars=22, seed=seed) == first, seed


def check_a_second_swap_period_in_the_vocabulary_is_refused() -> None:
    """MUST-REJECT: two periods would be a population, which N=2 does not have (an N=3 TexturePreset).
    The same period restated by a second device is still one point."""
    devices = dict(recipes().devices)
    devices[_IMITATE] = dataclasses.replace(devices[_IMITATE], swap_period_bars=4)
    with pytest.raises(AssertionError, match="ONE swap period"):
        two_voice_clock(devices=devices)
    devices[_IMITATE] = dataclasses.replace(devices[_IMITATE], swap_period_bars=2)
    assert two_voice_clock(devices=devices).periods == ((2, 1.0),)


def check_a_two_point_population_would_give_two_periods() -> None:
    """Why N=2 has ONE point: any two-point CDF returns a different P either side of its break, so
    the owner schedule would move with the seed."""
    two = ((2, 0.5), (4, 1.0))
    assert inverse_cdf(cdf=two, u=0.5 - 1e-12) == 2
    assert inverse_cdf(cdf=two, u=0.5) == 4
