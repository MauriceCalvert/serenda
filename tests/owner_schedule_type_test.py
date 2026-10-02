"""OwnerSchedule: the ONE statement of who carries the running figure in every body bar, and why
(prelude_voices.md S4.3-S4.4; docs/Tier3_Design/nvoice_parts.md S4.1). A per-bar owner is only a law if the
type refuses every way two bars can disagree about it -- so each refusal `__post_init__` states has a fixture
here it must REJECT (E007), beside the valid schedule it must round-trip.

The owners are PART indices in the formation's part order (K2): 0 is the first part (the soprano-led upper
part at N=2), 1 the foundation (bass-led). The causes are the closed set `constants_texture.OWNER_CAUSES`,
the hand-off marks the closed set `constants_texture.HANDOFF_MARKS`. A span names its owner as the same part
(`FigurationSpec.lead_part`, K3), which the texture plan seats as the span's RUNNER beside the formation's principal
of it, on the side the formation gives (`planner.texture_plan.span_texture`; nvoice_parts.md S4.5, K5).
"""
from dataclasses import replace

import pytest

from common.constants_texture import HANDOFF_MARKS, OWNER_CAUSES
from common.domain_owner_schedule import OwnerSchedule, OwnerTurn, of_bars
from common.domain_span_texture import SpanTexture
from common.formation_load import load_formation
from common.seat_targets_load import load_seat_target_table
from common.testing.dto_builders import a_figuration_spec
from planner.texture_plan import span_texture

_S: int = 0   # the first part (formation part order)
_B: int = 1   # the foundation at N=2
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
    """The ten causes with a producer (S4.3; `entry`/`episode` since T1a, `swell` since A3b, the co-run).
    `gather` and `opening` were in the design's first list and have none, so they are OUT until a planner that
    needs one adds it with its producer."""
    assert OWNER_CAUSES == frozenset(
        {"swap_turn", "migration", "solo", "develop", "spin", "pedal", "phase", "entry", "episode", "swell"}), (
        sorted(OWNER_CAUSES))


def check_the_mark_vocabulary_is_the_closed_set_the_design_names() -> None:
    """The three hand-off marks of nvoice_parts.md S4.3."""
    assert HANDOFF_MARKS == frozenset({"entry", "yield", "echo"}), sorted(HANDOFF_MARKS)


def check_a_valid_schedule_round_trips_bar_by_bar() -> None:
    """Every bar reads back its one owner, the span bounds are the turns' own, and any sub-range
    reads the same bars as the whole."""
    s = _schedule()
    assert (s.first_bar, s.end_bar) == (3, 11), (s.first_bar, s.end_bar)
    assert s.owners(start=3, bars=8) == (_S, _S, _B, _B, _B, _B, _S, _S)
    assert s.owners(start=5, bars=2) == (_B, _B), "a slice straddling a cause change is still bass"
    assert s.owners(start=10, bars=1) == (_S,), "the last owned bar"
    assert s.owners(start=3, bars=1) == (_S,), "the first owned bar"


def check_lead_by_bar_reads_every_owned_bar_first_bar_first() -> None:
    """The one accessor of who leads: every body bar's owner part, in order, exactly `owners` over the whole
    schedule -- and its length is the schedule's bar count, so no bar is dropped or doubled."""
    s = _schedule()
    assert s.lead_by_bar() == (_S, _S, _B, _B, _B, _B, _S, _S), s.lead_by_bar()
    assert len(s.lead_by_bar()) == s.end_bar - s.first_bar
    single = OwnerSchedule(turns=(OwnerTurn(start=7, bars=1, owner=_B, cause=_SPIN),))
    assert single.lead_by_bar() == (_B,), single.lead_by_bar()


def check_a_turn_carries_no_co_owner_and_no_mark_by_default() -> None:
    """The two K2 fields default empty: a turn built without them is a single-runner turn with no planned
    hand-off marks, and its repr names both."""
    t = OwnerTurn(start=5, bars=2, owner=_S, cause=_SPIN)
    assert (t.co_owner, t.mark) == (None, frozenset()), (t.co_owner, t.mark)
    assert repr(t) == "OwnerTurn(start=5, bars=2, owner=0, cause='spin', co_owner=None, mark=frozenset())", repr(t)


def check_a_co_owner_and_marks_on_a_handing_over_turn_are_accepted() -> None:
    """A co-run turn (cause `swell`, A3b) names a second part, and a turn that takes over from another owner may
    carry any of the marks: the must-pass beside the refusals below. MUST REJECT (A3b design S5): a swell turn with
    no co-owner, and a co-owner under a cause that runs no co-run."""
    s = OwnerSchedule(turns=(
        OwnerTurn(start=1, bars=2, owner=_S, cause=_SWAP),
        OwnerTurn(start=3, bars=2, owner=_B, cause="swell", co_owner=_S, mark=HANDOFF_MARKS),
    ))
    assert s.turns[1].co_owner == _S and s.turns[1].mark == HANDOFF_MARKS, s.turns[1]
    with pytest.raises(AssertionError, match="a turn has a co-owner exactly under a co-run cause"):
        OwnerSchedule(turns=(OwnerTurn(start=1, bars=2, owner=_B, cause="swell"),))
    with pytest.raises(AssertionError, match="a turn has a co-owner exactly under a co-run cause"):
        OwnerSchedule(turns=(OwnerTurn(start=1, bars=2, owner=_B, cause=_SWAP, co_owner=_S),))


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


# ---- the owner part runs its span, beside the formation's principal, on the formation's side (K3, K5) ----------

def _texture(*, formation: str, part: int) -> SpanTexture:
    """The texture the texture plan seats on a two-bar dialogue span owned by *part* on *formation* (a spin turn)."""
    f = load_formation(formation)
    return span_texture(
        spec=replace(a_figuration_spec(lead_part=part), figure_family="spun_dialogue"),
        owners=of_bars(first_bar=1, owners=[part, part], causes=[_SPIN, _SPIN]), phrase_index=0, base_subdivision=4,
        formation=f, seat_targets=load_seat_target_table(name="ear_approved_2v").on(f),
        secondary_coin=0.5 if len(f.parts) > 2 else None, device="none" if len(f.parts) > 2 else None)


@pytest.mark.parametrize("formation", ["keyboard_2", "duo_2"])
def check_the_first_part_runs_above_its_principal_and_the_foundation_below(formation: str) -> None:
    """On a two-part formation the first part's span runs its figure ABOVE its principal (the foundation) and the
    foundation's BELOW its principal (the first part) -- the parts read off the formation (`first_in_order`,
    `foundation`), never off the index alone -- and the formation's words for them are the soprano and the bass a
    trace prints."""
    f = load_formation(formation)
    assert (f.first_in_order(), f.foundation()) == (0, 1), (f.first_in_order(), f.foundation())
    top = _texture(formation=formation, part=f.first_in_order())
    bass = _texture(formation=formation, part=f.foundation())
    assert (top.runner, top.principal, top.runner_above) == (0, 1, True)
    assert (bass.runner, bass.principal, bass.runner_above) == (1, 0, False)
    assert (f.label_of(f.first_in_order()), f.label_of(f.foundation())) == ("soprano", "bass")


def check_a_part_that_is_neither_first_nor_foundation_is_seated_by_no_target_yet() -> None:
    """keyboard_3_rh's middle part (1) is neither its first part (0) nor its foundation (2). The formation gives it a
    principal and a side (the foundation, below it), but no owner selector names its seat target -- it derives from
    its drawn HOME (KB3.6a: `texture_seat_targets` seats every part at its frame home where the table names an inner
    part none) -- so on the bare 2-part table every span of three parts is refused by name where its texture is
    seated (the middle runs, or sits as the secondary), rather than guessed. The formation names no part past its
    last."""
    f = load_formation("keyboard_3_rh")
    assert (f.first_in_order(), f.foundation()) == (0, 2), (f.first_in_order(), f.foundation())
    for part in (f.foundation(), 1):
        with pytest.raises(AssertionError, match="name no target for part 1 .*an inner part"):
            _texture(formation="keyboard_3_rh", part=part)
    with pytest.raises(AssertionError, match="there is no part 3"):
        f.label_of(3)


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


@pytest.mark.parametrize("owner", ["soprano", "tenor", -1, True, 1.0, None])
def check_an_owner_that_is_not_a_part_index_is_refused(owner: object) -> None:
    """An owner is a non-negative int part index: a role name (the pre-K2 spelling), a negative index, a bool
    (an int subclass), a float and None are all refused."""
    with pytest.raises(AssertionError, match="an owner is a part index"):
        OwnerSchedule(turns=(OwnerTurn(start=1, bars=2, owner=owner, cause=_SPIN),))  # type: ignore[arg-type]


def check_a_cause_outside_the_closed_set_is_refused() -> None:
    """`gather` was named in the design's first list and has no producer (see the vocabulary check
    above), so a schedule claiming it is refused."""
    with pytest.raises(AssertionError, match="cause outside"):
        OwnerSchedule(turns=(OwnerTurn(start=1, bars=2, owner=_S, cause="gather"),))


def check_a_co_owner_equal_to_its_owner_is_refused() -> None:
    """A co-owner is a SECOND running part: the owner running beside itself is one part named twice."""
    with pytest.raises(AssertionError, match="a co-owner is a second part"):
        OwnerSchedule(turns=(OwnerTurn(start=1, bars=2, owner=_S, cause=_SPIN, co_owner=_S),))


def check_a_mark_outside_the_closed_set_is_refused() -> None:
    """`cadence` is no hand-off mark (S4.3)."""
    with pytest.raises(AssertionError, match="a mark is one of"):
        OwnerSchedule(turns=(OwnerTurn(start=1, bars=2, owner=_S, cause=_SWAP),
                             OwnerTurn(start=3, bars=2, owner=_B, cause=_SWAP, mark=frozenset({"cadence"}))))


def check_a_mark_on_a_turn_that_hands_nothing_over_is_refused() -> None:
    """A soprano swap turn after a soprano spin changes the cause but not the owner: there is no hand-off for
    an `entry` mark to describe."""
    with pytest.raises(AssertionError, match="hands nothing over"):
        OwnerSchedule(turns=(OwnerTurn(start=1, bars=2, owner=_S, cause=_SPIN),
                             OwnerTurn(start=3, bars=2, owner=_S, cause=_SWAP, mark=frozenset({"entry"}))))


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
    with pytest.raises(AssertionError, match="one owner, one cause and one co-owner per bar"):
        of_bars(first_bar=1, owners=[_S, _S, _B], causes=[_SWAP, _SWAP])
    with pytest.raises(AssertionError, match="one owner, one cause and one co-owner per bar"):
        of_bars(first_bar=1, owners=[], causes=[])
    with pytest.raises(AssertionError, match="one owner, one cause and one co-owner per bar"):
        of_bars(first_bar=1, owners=[_S, _S], causes=[_SWAP, _SWAP], co_owners=[None])


def check_of_bars_refuses_a_role_name_for_an_owner() -> None:
    """The pre-K2 spelling (`soprano`) is refused on the per-bar path too."""
    with pytest.raises(AssertionError, match="an owner is a part index"):
        of_bars(first_bar=1, owners=["soprano", "soprano"], causes=[_SPIN, _SPIN])  # type: ignore[list-item]
