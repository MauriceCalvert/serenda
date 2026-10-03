"""DUO TRADES (`mix.duo_trades`, `Formation.trades`): two keyboard players exchanging lines between like hands at
subject entries (two harpsichords, step 2; output/two_harpsichords/design_trading.md).

Must-reject first (E007): a trade pair on one body, a pair at different hand positions, a part in two pairs, a pair
whose rides disagree. Then the plan: the dialogue (an entry answered from the other instrument), the clean rule (no
note split, no subject moved mid-statement), the leap bound, and the routing of notes and rides.
"""
from __future__ import annotations

import copy
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from common.constants_formation import FORMATIONS_DIR
from common.formation_load import load_formation
from common.note_event import NoteEvent
from common.domain_plan import EntrySpec
from mix.duo_trades import TradeRoute, route_events, route_rides, seat_routing
from mix.duo_trades_plan import HandOff, hand_offs, plan_trades
from mix.mix_resolve_types import LevelRide

F = Fraction
# Seats = parts of keyboard_duo_4: 0 soprano (I RH), 1 tenor (I LH), 2 alto (II RH), 3 bass (II LH).
_PAIRS: tuple[tuple[int, int], ...] = ((0, 2), (1, 3))
_BODIES: tuple[str, ...] = ("harpsichord_1", "harpsichord_1", "harpsichord_2", "harpsichord_2")


def _duo(tmp: Path, trades: list) -> Path:
    data: dict = yaml.safe_load((FORMATIONS_DIR / "keyboard_duo_4.yaml").read_text(encoding="utf-8"))
    data = copy.deepcopy(data)
    data["trades"] = trades
    (tmp / "keyboard_duo_4.yaml").write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return tmp


def check_shipped_duo_declares_its_trades() -> None:
    f = load_formation("keyboard_duo_4")
    assert f.trades == (("soprano", "alto"), ("tenor", "bass"))


@pytest.mark.parametrize("trades, fragment", [
    ([["soprano", "tenor"]], "DIFFERENT two-part bodies"),        # one player's two hands
    ([["soprano", "bass"]], "same place in their bodies' order"),  # a right hand with a left hand
    ([["soprano", "alto"], ["alto", "bass"]], "each in one pair at most"),
    ([["soprano", "viola"]], "each in one pair at most"),
    ([["soprano"]], "is a list of"),
])
def check_bad_trades_refused(tmp_path: Path, trades: list, fragment: str) -> None:
    with pytest.raises(AssertionError, match=fragment):
        load_formation("keyboard_duo_4", directory=_duo(tmp_path, trades))


def _line(*notes: tuple[int, int, int]) -> tuple[tuple[Fraction, Fraction, int], ...]:
    return tuple((F(o), F(d), p) for o, d, p in notes)


def _h(at: int, line: int | None, end: int | None = None, exposition: bool = False) -> HandOff:
    return HandOff(at=F(at), end=F(at + 1 if end is None else end), line=line, exposition=exposition)


# The exposition (S T A B, one bar each, bar = one whole note), then the development: S at 4, T at 8, A at 9, S at 10,
# T at 11. Every line plays a note in each of bars 8-12, so the bar lines 8-11 are clean.
_EXPO: list[HandOff] = [_h(0, 0, exposition=True), _h(1, 1, exposition=True), _h(2, 2, exposition=True),
                        _h(3, 3, exposition=True)]
_LINES: dict[int, tuple] = {
    0: _line((4, 4, 72), (8, 1, 72), (9, 1, 74), (10, 1, 76), (11, 1, 74)),
    2: _line((4, 4, 67), (8, 1, 67), (9, 1, 65), (10, 1, 64), (11, 1, 65)),
    1: _line((4, 3, 57), (7, 1, 60), (8, 1, 62), (9, 1, 60), (10, 1, 59), (11, 1, 57)),
    3: _line((4, 3, 45), (7, 1, 50), (8, 1, 48), (9, 1, 50), (10, 1, 52), (11, 1, 50)),
}


def _plan(handoffs: list[HandOff], lines: dict[int, tuple] = _LINES) -> TradeRoute:
    return plan_trades(pairs=_PAIRS, seat_bodies=_BODIES, lines=lines, handoffs=handoffs, bar_length=F(1))


def check_entry_answered_from_the_other_instrument() -> None:
    """S at 4 follows B (on II) from I: answered, nothing moves. T at 8 follows S, both on I: tenor and bass exchange
    at 8 (moves 60 -> 48 and 50 -> 62, an octave each). A at 9 follows T, now on II, and the alto is on II: the right
    hands exchange at 9 (72 -> 65, 67 -> 74). S at 10 follows A, now on I, from II: nothing. T at 11 follows S (II) and
    sits on II, but the left hands exchanged 3 bars ago, under the 4-bar run: nothing."""
    route = _plan([*_EXPO, _h(4, 0), _h(8, 1), _h(9, 2), _h(10, 0), _h(11, 1)])
    assert [(e.pair, e.at) for e in route.exchanges] == [((1, 3), F(8)), ((0, 2), F(9))]
    assert route.seat_of(1, F(8)) == 3 and route.seat_of(3, F(8)) == 1 and route.seat_of(1, F(7)) == 1
    assert route.seat_of(0, F(9)) == 2 and route.seat_of(2, F(9)) == 0


def check_exposition_keeps_its_seating() -> None:
    """T follows S on I inside the exposition: no exchange there."""
    assert _plan(_EXPO).exchanges == ()


def check_no_exchange_across_a_held_note() -> None:
    """The bass holds across bar line 8: the tenor's entry stays on I."""
    lines = {**_LINES, 3: _line((4, 3, 45), (7, 2, 50), (9, 1, 50))}
    assert _plan([*_EXPO, _h(4, 0), _h(8, 1)], lines).exchanges == ()


def check_no_exchange_inside_a_stretto() -> None:
    """A stretto (no lead line) sounding from 7 to 9 blocks bar line 8, and restarts the dialogue."""
    assert _plan([*_EXPO, _h(4, 0), _h(7, None, end=9), _h(8, 1)]).exchanges == ()


def check_move_beyond_the_span_or_onto_one_key_refused() -> None:
    """A hand asked to move beyond 12 semitones, or to strike again the key it just played, does not exchange."""
    far = {**_LINES, 3: _line((4, 3, 45), (7, 1, 47), (8, 1, 40), (9, 1, 50))}     # 60 -> 40: 20
    assert _plan([*_EXPO, _h(4, 0), _h(8, 1)], far).exchanges == ()
    same = {**_LINES, 3: _line((4, 3, 45), (7, 1, 50), (8, 1, 60), (9, 1, 50))}    # 60 -> 60: one key
    assert _plan([*_EXPO, _h(4, 0), _h(8, 1)], same).exchanges == ()


def check_hand_offs_read_the_plan() -> None:
    entries = [EntrySpec(bar=1, local_key="C", lead_voice=0, treatment="statement", register={}, delay=None,
                         entry_bars=1, octaves={}, cause="exposition"),
               EntrySpec(bar=5, local_key="G", lead_voice=1, treatment="inversion", register={}, delay=None,
                         entry_bars=1, octaves={}, cause="arrival"),
               EntrySpec(bar=7, local_key="C", lead_voice=3, treatment="stretto", register={}, delay=F(1, 4),
                         entry_bars=1, octaves={}, cause="peroration", overhang=F(1, 4))]
    assert hand_offs(entries=entries, bar_length=F(1)) == (
        HandOff(at=F(0), end=F(1), line=0, exposition=True), HandOff(at=F(4), end=F(5), line=1, exposition=False),
        HandOff(at=F(6), end=F(29, 4), line=None, exposition=False))


def check_route_events_and_rides() -> None:
    route = TradeRoute(pairs=_PAIRS, exchanges=(), seat_bodies=_BODIES)
    from mix.duo_trades import Exchange
    route = TradeRoute(pairs=_PAIRS, exchanges=(Exchange(pair=(0, 2), at=F(2)),), seat_bodies=_BODIES)
    events = [NoteEvent(F(1), F(1), 72, 0, 80), NoteEvent(F(2), F(1), 70, 0, 80), NoteEvent(F(2), F(1), 69, 2, 80),
              NoteEvent(F(2), F(1), 60, 1, 80)]
    routed = route_events(events, seat_routing(events, route))
    assert sorted((e.pitch, e.channel) for e in routed) == [(60, 1), (69, 0), (70, 2), (72, 0)]
    rides = {0: LevelRide(points=((F(0), 0.0),)), 2: LevelRide(points=((F(0), -6.0),)),
             1: LevelRide(points=((F(0), -3.0),)), 3: LevelRide(points=((F(0), -3.0),))}
    seat = route_rides(rides, route, total=F(4))
    assert seat[1] is rides[1]                                   # a seat that never exchanges keeps its ride
    assert seat[0].sample_db(F(1)) == 0.0 and seat[0].sample_db(F(3)) == -6.0     # seat 0 carries the alto after 2
    assert seat[2].sample_db(F(1)) == -6.0 and seat[2].sample_db(F(3)) == 0.0


def check_rides_must_agree_within_a_pair() -> None:
    from mix.duo_trades import Exchange
    route = TradeRoute(pairs=_PAIRS, exchanges=(Exchange(pair=(0, 2), at=F(2)),), seat_bodies=_BODIES)
    with pytest.raises(AssertionError, match="rides both or neither"):
        route_rides({0: LevelRide(points=((F(0), 0.0),))}, route, total=F(4))


def check_pair_on_one_player_refused() -> None:
    with pytest.raises(AssertionError, match="two DIFFERENT players"):
        plan_trades(pairs=((0, 1),), seat_bodies=_BODIES, lines={}, handoffs=[], bar_length=F(1))


def check_midi_build_routes_lines_onto_seats() -> None:
    """The MIDI build puts each line's notes on its seat's track (soprano and alto exchange at 2), and refuses a pair
    whose two parts play different programs."""
    from exordium.exordium_buildmid import _build_mid
    from mix.duo_trades import Exchange
    route = TradeRoute(pairs=_PAIRS, exchanges=(Exchange(pair=(0, 2), at=F(2)),), seat_bodies=_BODIES)
    events = [NoteEvent(F(o), F(1), p, ch, 80) for o, p, ch in
              ((0, 72, 0), (2, 74, 0), (0, 67, 2), (2, 65, 2), (0, 60, 1), (0, 48, 3))]
    programs = {0: 6, 1: 6, 2: 6, 3: 6}
    mid = _build_mid(events=events, metre=(4, 4), home_key="C", tempo_bpm=80, programs=programs,
                     routing=seat_routing(events, route))
    tracks = [[m.note for m in t if m.type == "note_on" and m.velocity > 0] for t in mid.tracks[1:]]
    assert tracks == [[72, 65], [60], [67, 74], [48]]
    with pytest.raises(AssertionError, match="different programs"):
        _build_mid(events=events, metre=(4, 4), home_key="C", tempo_bpm=80, programs={**programs, 2: 19},
                   routing=seat_routing(events, route))
