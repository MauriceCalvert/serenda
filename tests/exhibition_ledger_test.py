"""The exhibition ledger: build order, stations, and the must-rejects (fingerprints W2).

The ruling is "every certified combination, each offset, exactly once, in build order"
(bicinium_genre.md S2.1-S2.2, 2026-08-23/24). These fixtures are hand-authored against that
sentence, never extracted from a composed piece (E008).
"""
from __future__ import annotations

import dataclasses
from fractions import Fraction

import pytest

from common.domain import DeviceSchedule, ExhibitionLedger
from common.testing.dto_builders import a_pair
from planner.exhibition_ledger import build_ledger, mark_exchanges
from tests.genre_fixture import pile_entries_max


def _grail():
    """A pair certifying all four grail capabilities: invertible at 8/10/12, self- and
    mirror-strettable."""
    return dataclasses.replace(
        a_pair(),
        stretto_offset=None,
        invertible_at=(8, 10, 12),
        stretto_offsets=((Fraction(1, 4), 0.60, 0.70), (Fraction(3, 16), 0.81, 0.91)),
        inversion_stretto_offsets=((Fraction(1, 4), 0.70, 0.88),),
    )


def _duetto_schedule() -> DeviceSchedule:
    return DeviceSchedule(
        deploy_exchange=(8, 10, 12), deploy_mirror_stretto=True,
        pseudo_third_voice=True, implied_polyphony=True)


def check_build_order_is_exchanges_then_inversion_then_pile_then_peroration() -> None:
    """bicinium S2.2 rows 2-8 compressed: the display rises to the pile and closes at the recap."""
    ledger = build_ledger(pair=_grail(), schedule=_duetto_schedule(), stretto="required",
        pile_entries_max=pile_entries_max())
    assert [(c.kind, c.station) for c in ledger.combinations] == [
        ("exchange", "panel"),
        ("exchange", "panel"),
        ("exchange", "panel"),
        ("inversion", "first_arrival"),
        ("mirror_stretto", "far_point_pile"),
        ("stretto", "far_point_pile"),
        ("stretto", "peroration"),
    ]
    assert [c.interval for c in ledger.exchanges()] == [8, 10, 12]


def check_the_best_on_beat_self_offset_is_reserved_for_the_peroration() -> None:
    """Ranked by (quality, overlap) 3/16 comes first, but its overhang ends off the beat (a one-bar subject in
    4/4 overhangs by its delay), so the dominant preparation would wait for the beat: the peroration takes 1/4,
    the best offset that lands on one (ruling 2026-10-02), and 3/16 stacks in the pile. MUST REJECT the old rule."""
    ledger = build_ledger(pair=_grail(), schedule=_duetto_schedule(), stretto="required",
        pile_entries_max=pile_entries_max())
    peroration = ledger.next_for(station="peroration")
    assert peroration is not None and peroration.offset == Fraction(1, 4)
    pile = [c for c in ledger.combinations
            if c.station == "far_point_pile" and c.kind == "stretto"]
    assert [c.offset for c in pile] == [Fraction(3, 16)]


def check_the_best_offset_closes_when_none_lands_on_a_beat() -> None:
    """Every certified offset off the beat: the peroration keeps the best-ranked one, as before the ruling."""
    pair = dataclasses.replace(
        _grail(), stretto_offsets=((Fraction(5, 16), 0.60, 0.70), (Fraction(3, 16), 0.81, 0.91)))
    ledger = build_ledger(pair=pair, schedule=_duetto_schedule(), stretto="required",
        pile_entries_max=pile_entries_max())
    peroration = ledger.next_for(station="peroration")
    assert peroration is not None and peroration.offset == Fraction(3, 16)


def check_an_uncertified_scheduled_interval_is_excluded() -> None:
    """The schedule DEPLOYS; the pair CERTIFIES. An interval the pair does not invert at is not
    exhibited, however loudly the genre asks for it."""
    pair = dataclasses.replace(_grail(), invertible_at=(8, 12))
    ledger = build_ledger(pair=pair, schedule=_duetto_schedule(), stretto="required",
        pile_entries_max=pile_entries_max())
    assert [c.interval for c in ledger.exchanges()] == [8, 12]


def check_a_pair_certifying_nothing_yields_an_empty_ledger() -> None:
    """Lawful for the invention's line frame: every entry is then a statement."""
    pair = dataclasses.replace(
        a_pair(), stretto_offset=None, stretto_offsets=(), inversion_stretto_offsets=(),
        invertible_at=())
    ledger = build_ledger(pair=pair, schedule=None, stretto="none",
        pile_entries_max=pile_entries_max())
    assert all(c.kind != "stretto" for c in ledger.combinations)
    assert ledger.pile_floor() == 1, "an empty pile owes only the arrival statement"


def check_pile_floor_counts_the_arrival_statement() -> None:
    ledger = build_ledger(pair=_grail(), schedule=_duetto_schedule(), stretto="required",
        pile_entries_max=pile_entries_max())
    assert ledger.pile_floor() == 3, "one mirror stretto + one self stretto + the arrival"


def check_no_schedule_deploys_no_exchange_or_mirror() -> None:
    """Off the device schedule, only what the PAIR carries reaches the ledger."""
    ledger = build_ledger(pair=_grail(), schedule=None, stretto="required",
        pile_entries_max=pile_entries_max())
    assert ledger.exchanges() == ()
    assert all(c.kind != "mirror_stretto" for c in ledger.combinations)


def check_marking_twice_is_refused() -> None:
    """MUST REJECT: the exhibition shows each combination ONCE."""
    ledger = build_ledger(pair=_grail(), schedule=_duetto_schedule(), stretto="required",
        pile_entries_max=pile_entries_max())
    once = ledger.mark(ordinal=0)
    with pytest.raises(AssertionError, match="placed twice"):
        once.mark(ordinal=0)


def check_an_unknown_kind_is_refused() -> None:
    """MUST REJECT: a combination whose kind is not a certified device."""
    from common.domain import Combination
    with pytest.raises(AssertionError, match="is not one of"):
        Combination(kind="augmentation", offset=None, interval=None,
                    station="panel", ordinal=0)


def check_a_stretto_without_an_offset_is_refused() -> None:
    """MUST REJECT: a stretto owes its certified delay, and nothing else may carry one."""
    from common.domain import Combination
    with pytest.raises(AssertionError, match="certified delay"):
        Combination(kind="stretto", offset=None, interval=None,
                    station="peroration", ordinal=0)
    with pytest.raises(AssertionError, match="certified delay"):
        Combination(kind="inversion", offset=Fraction(1, 4), interval=None,
                    station="first_arrival", ordinal=0)


def check_exchange_for_panel_never_cycles() -> None:
    """Past the certified list a panel is a plain sequence -- it does not wrap round to the
    first interval, which is how a combination used to sound twice."""
    ledger = build_ledger(pair=_grail(), schedule=_duetto_schedule(), stretto="required",
        pile_entries_max=pile_entries_max())
    assert ledger.exchange_for_panel(panel_ordinal=2) == 12
    assert ledger.exchange_for_panel(panel_ordinal=3) is None


def check_mark_exchanges_refuses_an_uncertified_interval() -> None:
    """MUST REJECT: an episode exhibiting an interval the exhibition never held."""
    from common.testing.dto_builders import a_episode_spec
    ledger = build_ledger(pair=_grail(), schedule=_duetto_schedule(), stretto="required",
        pile_entries_max=pile_entries_max())
    episode = dataclasses.replace(a_episode_spec(), exchange_interval=9, device="D.sequence.up")
    with pytest.raises(AssertionError, match="never certified"):
        mark_exchanges(ledger=ledger, episodes=[episode])


def check_an_empty_ledger_owes_nothing() -> None:
    assert ExhibitionLedger().unplaced() == ()
    assert ExhibitionLedger().pile_floor() == 1
    assert ExhibitionLedger().next_for(station="peroration") is None
