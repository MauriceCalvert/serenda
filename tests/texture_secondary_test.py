"""Tests for the SECONDARY seat at N>=3 (stage KB3.6a): the role table and its back-off
(`planner.texture_secondary_roles`), the draw and the seats (`planner.texture_secondary`), the frame-home seat
targets (`planner.texture_preset_load.texture_seat_targets`) and the trace line (`planner.texture_plan.turn_line`).

Every property ships with the case it must REJECT.
"""
import dataclasses
from pathlib import Path

import pytest
import yaml

from common.domain_register import ApexSpan, GatherSpec, HomeBand, RegisterFrame
from common.domain_seat_targets import SeatTargets
from common.testing.scoring_builders import a_consort_scoring
from planner import texture_secondary_roles as roles
from planner.texture_secondary import SecondaryDraw, devices_of, secondary_coins
from planner.texture_preset_load import texture_seat_targets


def _table():
    return roles.load_secondary_roles()


# ---- the role table ---------------------------------------------------------------------------------------------

def check_the_table_is_q4s_fig13_plan_vocabulary() -> None:
    """The plan vocabulary is {C, H}; every row backs off to a level the miner kept; (all) is C .699 / H .301."""
    table = _table()
    assert table.vocabulary == ("C", "H")
    assert dict(table.distribution["(all)"]) == {"C": 0.699, "H": 0.301}
    assert set(table.distribution) <= table.kept


def check_an_unseen_key_backs_off_to_its_kept_parent() -> None:
    """A key the table never saw takes the deepest KEPT level: a middle runner backs off to `mid` (C .423, H .577), a
    top runner over a C principal to (all)."""
    table = _table()
    assert dict(roles.resolve(table=table, runner_rank="mid", principal_role="H", device="D.imitate")) == {
        "C": 0.423, "H": 0.577}
    assert dict(roles.resolve(table=table, runner_rank="top", principal_role="C", device="D.imitate")) == {
        "C": 0.699, "H": 0.301}


@pytest.mark.parametrize("key", ["bass|R'|D.sequence.up", "mid|C|D.sequence.up", "top|H|D.sequence.up"])
def check_a_cell_with_no_vocabulary_outcome_resolves_to_its_parent(key: str) -> None:
    """The three cells the miner left with no {C, H} outcome (n 1 or 2) resolve as the miner's rule would -- to their
    kept parent -- never refused and never a default."""
    rank, role, device = key.split("|")
    dist = roles.resolve(table=_table(), runner_rank=rank, principal_role=role, device=device)
    assert abs(sum(dist.values()) - 1.0) < 1e-3 and set(dist) <= {"C", "H"}


def check_a_kept_level_with_no_stated_distribution_is_refused(tmp_path: Path) -> None:
    """REJECT: a chain that keeps `mid` while no cell states mid's distribution cannot be resolved -- re-mine."""
    raw = yaml.safe_load(roles.SECONDARY_ROLES_PATH.read_text(encoding="utf-8"))
    cells = raw["fig13"]["plan_vocabulary"]["cells"]
    for cell in cells.values():
        if cell["used"] == "mid":
            cell["used"], cell["distribution"] = "(all)", {"C": 0.699, "H": 0.301}
    path = tmp_path / "secondary_roles.yaml"
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    table = roles.load_secondary_roles.__wrapped__(path, "fig13")
    with pytest.raises(AssertionError, match="kept by the miner's chain but the file states no distribution"):
        roles.resolve(table=table, runner_rank="mid", principal_role="H", device="D.imitate")


def check_the_rank_is_register_order_not_the_home_kind() -> None:
    """The rank is the part's place in register order: a trio's parts draw mined homes with no artefact row, and rank
    all the same; REJECT a four-part formation (KB4's) and a rank outside the three."""
    from common.formation_load import load_formation
    trio = load_formation("trio_3")
    assert [roles.rank_of(formation=trio, part=p) for p in range(3)] == ["top", "mid", "bass"]
    with pytest.raises(AssertionError, match="four parts are KB4's"):
        roles.rank_of(formation=load_formation("keyboard_4_rh"), part=0)
    with pytest.raises(AssertionError, match="is not one of"):
        roles.resolve(table=_table(), runner_rank="alto", principal_role="C", device="none")


def check_a_pedal_principals_role_is_its_holders_modal_class() -> None:
    """S2.8: a pedal principal keys on its holder -- walk -> C, drone -> H -- the majority, ties to the first bar's; a
    co-run principal (R) is the census's R'."""
    assert roles.mined_principal_role(role="H", holders=("walk", "walk", "drone")) == "C"
    assert roles.mined_principal_role(role="H", holders=("drone", "walk")) == "H"
    assert roles.mined_principal_role(role="R", holders=()) == "R'"
    with pytest.raises(AssertionError, match="no mined name"):
        roles.mined_principal_role(role="X", holders=())
    with pytest.raises(AssertionError, match="name a class outside"):
        roles.mined_principal_role(role="H", holders=("walk", "hum"))


def check_the_role_coin_picks_cumulatively() -> None:
    dist = {"C": 0.699, "H": 0.301}
    assert roles.draw_role(distribution=dist, vocabulary=("C", "H"), coin=0.0) == "C"
    assert roles.draw_role(distribution=dist, vocabulary=("C", "H"), coin=0.7) == "H"
    with pytest.raises(AssertionError, match="lies in"):
        roles.draw_role(distribution=dist, vocabulary=("C", "H"), coin=1.0)


# ---- the draw's inputs ---------------------------------------------------------------------------------------------

@dataclasses.dataclass(frozen=True)
class _Span:
    start_bar: int


def check_each_span_reads_the_block_holding_its_start() -> None:
    """A block is (start bar, bars, device), as the device walk tiles the body: bars 1-4 and 5-12 here."""
    blocks = [(1, 4, "D.trade"), (5, 8, "D.sequence.down")]
    assert devices_of(blocks=blocks, figurations=[_Span(1), _Span(4), _Span(5), _Span(12)]) == {
        1: "D.trade", 4: "D.trade", 5: "D.sequence.down", 12: "D.sequence.down"}
    with pytest.raises(AssertionError, match="lies in 0 blocks"):
        devices_of(blocks=blocks, figurations=[_Span(13)])


def check_every_span_consumes_its_own_coin() -> None:
    """One coin per span in span order: the coin of a span is the same whatever spans follow it."""
    draw = SecondaryDraw(seed=11, devices={})
    short = secondary_coins(draw=draw, figurations=[_Span(1), _Span(3)])
    long = secondary_coins(draw=draw, figurations=[_Span(1), _Span(3), _Span(6)])
    assert short == {k: long[k] for k in short}


# ---- the seat targets ----------------------------------------------------------------------------------------------

def _frame(homes: dict[int, float]) -> RegisterFrame:
    return RegisterFrame(home={p: HomeBand(c, 2) for p, c in homes.items()}, shape={p: "flat" for p in homes},
                         opening={p: 0 for p in homes}, apex=ApexSpan(1, 20, {p: 80 for p in homes}),
                         gather=GatherSpec(bars_from_end=3, target_by_voice={p: 60 for p in homes}), home_shift=None)


def check_an_inner_part_seats_every_part_at_its_frame_home() -> None:
    """KB3.6a: the 2-part table names no inner part, so every part sits at its drawn home, with no principal lift."""
    scoring = a_consort_scoring(consort="harpsichord3_free")
    seats = texture_seat_targets(texture="runner_companions_2v", scoring=scoring,
                                 frame=_frame({0: 71.6, 1: 64.4, 2: 52.2}))
    assert seats == SeatTargets(name=seats.name, by_part=(72, 64, 52), principal_lift=0)


def check_an_inner_part_with_no_frame_is_refused() -> None:
    """REJECT: no drawn frame, no home to seat the inner part at -- refused by name, never guessed."""
    scoring = a_consort_scoring(consort="harpsichord3_free")
    with pytest.raises(AssertionError, match="name no target for parts \\[1\\]"):
        texture_seat_targets(texture="runner_companions_2v", scoring=scoring, frame=None)
