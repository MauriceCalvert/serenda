"""Guards for the weave search's proven refusal (finding #0376).

A FIXED station -- an exposition step or a development entry, whose candidates do not depend on the
blocks before it -- that has no candidate under any novelty set proves the itinerary has no assembly;
the search must stop at its FIRST arrival instead of re-enumerating every block in front of it (that
enumeration was a sinfonia compose's tens of minutes).

REJECT halves (E007): a march that yields nothing, a fixed station whose candidates exist but fail
the gate, and a fixed station that is empty only because the novelty set skipped its coordinates are
ordinary dead ends -- the search must keep backtracking through them.
"""
from fractions import Fraction

from common.domain import EntrySpec
from weave import weaver_search
from weave.weave_complex import example_a
from weave.weave_note import Placed
from weave.weaver_search import Unplaceable, _try, weave_itinerary

_CX = example_a()
_BLOCK: list[Placed] = [Placed(pitch=69, onset=Fraction(0), duration=Fraction(1, 4), voice=0,
                               degree=1, role="S", prov="fixture")]


def _entry(bar: int, lead_voice: int) -> EntrySpec:
    return EntrySpec(bar=bar, local_key="Am", lead_voice=lead_voice, treatment="statement",
                     register={}, delay=None, entry_bars=1, octaves={})


# The staggered exposition (bars 1-3), two development entries, marches between: Example A assembles it.
_ITINERARY: list[EntrySpec] = [_entry(1, 0), _entry(2, 1), _entry(3, 2), _entry(4, 0), _entry(7, 1)]
_BODY_BARS: int = 9
_EMPTY_BAR: int = 7


def _try_station(stream: list, fixed) -> list[Placed] | Unplaceable | None:
    return _try(_CX, _ITINERARY, _BODY_BARS, [], 3, frozenset(), [100], iter(stream), fixed, None)


def check_a_fixed_station_with_no_candidate_is_unplaceable() -> None:
    got = _try_station([], ("the station", lambda: iter(())))
    assert got == Unplaceable(station="the station"), got


def check_a_march_with_no_candidate_is_an_ordinary_dead_end() -> None:
    assert _try_station([], None) is None


def check_a_fixed_station_emptied_by_the_novelty_set_is_an_ordinary_dead_end() -> None:
    # nothing drawn under the novelty set, but the novelty-blind stream still yields a candidate
    assert _try_station([], ("the station", lambda: iter([(_BLOCK, ("coord",))]))) is None


def check_a_fixed_station_whose_candidates_fail_the_gate_is_an_ordinary_dead_end(monkeypatch) -> None:
    monkeypatch.setattr(weaver_search, "_clean_with", lambda cx, prefix, block: False)
    assert _try_station([(_BLOCK, ("coord",))], ("the station", lambda: iter(()))) is None


def check_an_unplaceable_from_deeper_returns_without_drawing_again(monkeypatch) -> None:
    drawn: list[int] = []

    def stream():
        for i in range(5):
            drawn.append(i)
            yield _BLOCK, ("coord", i)
    monkeypatch.setattr(weaver_search, "_clean_with", lambda cx, prefix, block: True)
    monkeypatch.setattr(weaver_search, "_assemble", lambda *args: Unplaceable(station="deeper"))
    got = _try(_CX, _ITINERARY, _BODY_BARS, [], 3, frozenset(), [100], stream(), None, None)
    assert got == Unplaceable(station="deeper"), got
    assert drawn == [0], drawn


def _count_gate(monkeypatch) -> list[int]:
    calls: list[int] = [0]
    real = weaver_search._clean_with

    def counted(cx, prefix, block):
        calls[0] += 1
        return real(cx, prefix, block)
    monkeypatch.setattr(weaver_search, "_clean_with", counted)
    return calls


def check_the_search_stops_at_the_first_arrival_at_an_empty_entry(monkeypatch) -> None:
    calls = _count_gate(monkeypatch)
    arrivals: list[int] = []
    real = weaver_search.entry_candidates

    def empty_at_bar(*, cx, entry, onset, used, last):
        if entry.bar != _EMPTY_BAR:
            return real(cx=cx, entry=entry, onset=onset, used=used, last=last)
        arrivals.append(calls[0])
        return iter(())
    monkeypatch.setattr(weaver_search, "entry_candidates", empty_at_bar)
    assert weave_itinerary(cx=_CX, entries=_ITINERARY, body_bars=_BODY_BARS) is None
    assert arrivals, "the fixture never reached the empty entry"
    assert calls[0] == arrivals[0], f"gated {calls[0]} blocks, but the entry was reached after {arrivals[0]}"


def check_an_entry_empty_only_under_the_novelty_set_keeps_the_search_going(monkeypatch) -> None:
    calls = _count_gate(monkeypatch)
    real = weaver_search.entry_candidates

    def empty_while_used(*, cx, entry, onset, used, last):
        if entry.bar == _EMPTY_BAR and used:
            return iter(())
        return real(cx=cx, entry=entry, onset=onset, used=used, last=last)
    monkeypatch.setattr(weaver_search, "entry_candidates", empty_while_used)
    monkeypatch.setattr(weaver_search, "_NODE_CAP", 60)
    assert weave_itinerary(cx=_CX, entries=_ITINERARY, body_bars=_BODY_BARS) is None
    assert calls[0] == 60, f"the node budget should end this search, not a proof: {calls[0]} gated"
