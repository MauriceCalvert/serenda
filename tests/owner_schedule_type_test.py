"""OwnerSchedule: the ONE statement of who carries the running figure in every body bar, and why
(prelude_voices.md S4.3-S4.4). A per-bar owner is only a law if the type refuses every way two
bars can disagree about it -- so each refusal `__post_init__` states has a fixture here it must
REJECT (E007), beside the valid schedule it must round-trip.

The owners are spelled by lead role (`soprano` / `bass`) until S5 adds inner ranks (RQ4), and the
causes are the closed set `constants_texture.OWNER_CAUSES`.
"""
import pytest

from common.constants_texture import OWNER_CAUSES
from common.domain_span_texture import OwnerSchedule, OwnerTurn, of_bars

_S: str = "soprano"
_B: str = "bass"
_SWAP: str = "swap_turn"
_MIGRATION: str = "migration"
_SPIN: str = "spin"


def _schedule() -> OwnerSchedule:
    """Bars 3-10: a swap turn each way, a migration run that KEEPS the bass but changes the cause,
    then a plain spin back on the soprano."""
    return OwnerSchedule(turns=(
        OwnerTurn(start=3, bars=2, owner=_S, cause=_SWAP),
        OwnerTurn(start=5, bars=1, owner=_B, cause=_SWAP),
        OwnerTurn(start=6, bars=3, owner=_B, cause=_MIGRATION),
        OwnerTurn(start=9, bars=2, owner=_S, cause=_SPIN),
    ))


def check_the_cause_vocabulary_is_the_closed_set_the_design_names() -> None:
    """The seven causes with a producer (S4.3). `gather` and `opening` were in the design's first
    list and have none, so they are OUT until a planner that needs one adds it with its producer."""
    assert OWNER_CAUSES == frozenset(
        {"swap_turn", "migration", "solo", "develop", "spin", "pedal", "phase"}), sorted(OWNER_CAUSES)


def check_a_valid_schedule_round_trips_bar_by_bar() -> None:
    """Every bar reads back its one owner, the span bounds are the turns' own, and any sub-range
    reads the same bars as the whole."""
    s = _schedule()
    assert (s.first_bar, s.end_bar) == (3, 11), (s.first_bar, s.end_bar)
    assert s.owners(start=3, bars=8) == (_S, _S, _B, _B, _B, _B, _S, _S)
    assert s.owners(start=5, bars=2) == (_B, _B), "a slice straddling a cause change is still bass"
    assert s.owners(start=10, bars=1) == (_S,), "the last owned bar"
    assert s.owners(start=3, bars=1) == (_S,), "the first owned bar"


def check_of_bars_compresses_runs_into_maximal_turns() -> None:
    """Per-bar lists become the fewest turns: a run of one (owner, cause) is ONE turn, and the
    schedule it builds is the hand-written one exactly."""
    assert of_bars(first_bar=1, owners=[_S] * 5, causes=[_SPIN] * 5).turns == (
        OwnerTurn(start=1, bars=5, owner=_S, cause=_SPIN),)
    built = of_bars(first_bar=3, owners=[_S, _S, _B, _B, _B, _B, _S, _S],
                    causes=[_SWAP, _SWAP, _SWAP, _MIGRATION, _MIGRATION, _MIGRATION, _SPIN, _SPIN])
    assert built == _schedule(), built.turns


def check_of_bars_keeps_a_change_of_cause_as_a_new_turn_under_the_same_owner() -> None:
    """The cause is half the turn's identity: a bass swap turn running into a bass migration is TWO
    turns (the per-turn trace names why each bar has its owner), and so is a soprano spin running
    into a soprano swap turn. Falsifiable against a compressor keyed on the owner alone."""
    same_bass = of_bars(first_bar=1, owners=[_B, _B, _B], causes=[_SWAP, _MIGRATION, _MIGRATION])
    assert same_bass.turns == (OwnerTurn(start=1, bars=1, owner=_B, cause=_SWAP),
                               OwnerTurn(start=2, bars=2, owner=_B, cause=_MIGRATION)), same_bass.turns
    same_soprano = of_bars(first_bar=7, owners=[_S, _S, _S], causes=[_SPIN, _SPIN, _SWAP])
    assert same_soprano.turns == (OwnerTurn(start=7, bars=2, owner=_S, cause=_SPIN),
                                  OwnerTurn(start=9, bars=1, owner=_S, cause=_SWAP)), same_soprano.turns


# ---- the refusals (E007): each a schedule whose bars disagree about their owner -----------------

def check_an_empty_schedule_is_refused() -> None:
    with pytest.raises(AssertionError, match="at least one turn"):
        OwnerSchedule(turns=())


def check_a_turn_of_no_bars_is_refused() -> None:
    with pytest.raises(AssertionError, match="no bars"):
        OwnerSchedule(turns=(OwnerTurn(start=1, bars=0, owner=_S, cause=_SPIN),))


def check_a_gap_between_turns_is_refused() -> None:
    """Bar 3 would have no owner."""
    with pytest.raises(AssertionError, match="gap or overlap"):
        OwnerSchedule(turns=(OwnerTurn(start=1, bars=2, owner=_S, cause=_SWAP),
                             OwnerTurn(start=4, bars=2, owner=_B, cause=_SWAP)))


def check_an_overlap_giving_a_bar_two_owners_is_refused() -> None:
    """Bar 3 would be owned by the soprano AND the bass."""
    with pytest.raises(AssertionError, match="gap or overlap"):
        OwnerSchedule(turns=(OwnerTurn(start=1, bars=3, owner=_S, cause=_SWAP),
                             OwnerTurn(start=3, bars=2, owner=_B, cause=_SWAP)))


def check_an_owner_outside_the_lead_roles_is_refused() -> None:
    """`tenor` is an inner rank S5 has not added (RQ4): no lead role, no owner."""
    with pytest.raises(AssertionError, match="owner outside"):
        OwnerSchedule(turns=(OwnerTurn(start=1, bars=2, owner="tenor", cause=_SPIN),))


def check_a_cause_outside_the_closed_set_is_refused() -> None:
    """`gather` was named in the design's first list and has no producer (see the vocabulary check
    above), so a schedule claiming it is refused."""
    with pytest.raises(AssertionError, match="cause outside"):
        OwnerSchedule(turns=(OwnerTurn(start=1, bars=2, owner=_S, cause="gather"),))


def check_two_adjacent_turns_with_one_owner_and_cause_are_refused() -> None:
    """One turn written twice: turns are maximal, so the turn count is the number of changes."""
    with pytest.raises(AssertionError, match="written twice"):
        OwnerSchedule(turns=(OwnerTurn(start=1, bars=2, owner=_S, cause=_SWAP),
                             OwnerTurn(start=3, bars=1, owner=_S, cause=_SWAP)))


def check_reading_owners_outside_the_schedule_is_refused() -> None:
    """Before the first bar, past the last, and an empty read are all outside it."""
    s = _schedule()
    for start, bars in ((2, 2), (9, 3), (11, 1), (5, 0)):
        with pytest.raises(AssertionError, match="not inside the owner schedule"):
            s.owners(start=start, bars=bars)


def check_of_bars_refuses_lists_that_do_not_pair_bar_for_bar() -> None:
    """One owner and one cause per bar: a short cause list, and no bars at all."""
    with pytest.raises(AssertionError, match="one owner and one cause per bar"):
        of_bars(first_bar=1, owners=[_S, _S, _B], causes=[_SWAP, _SWAP])
    with pytest.raises(AssertionError, match="one owner and one cause per bar"):
        of_bars(first_bar=1, owners=[], causes=[])
