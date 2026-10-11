"""Guards for the weave EXECUTOR (``weaver_search``; docs/Tier3_Design/plan_execute.md S2, S7.3).

The executor lays the itinerary left to right and COMMITS, at each block, the first candidate that adds no hard
fault and leaves the block after it a clean candidate (``weave_next_block.plays``); it never backtracks and keeps no
budget. A block with no passing candidate is a bug of the plan or of the facts that vouched for it, and ASSERTS,
naming the station, what it drew and the kinds that refused it.

REJECT halves (E007): a fixed station or a march with no candidate, a station whose every candidate fails the gate,
and a station whose every candidate leaves the block after it dead all assert -- none is answered by an earlier
block's next candidate. The mirror: a candidate the block after it cannot follow is passed over for the next one, and
once a candidate is committed no further candidate is drawn.

The executor returns a ``WovenBody`` and records, where ``_try`` commits it, every stretto it DEPLOYED (WS,
docs/Tier3_Design/nvoice_parts.md S10.6 item 150): a committed stretto is recorded exactly once, at its entry's bar;
one the gate refused is NOT (the reject half). The stretto station itself
(``weaver_station_stretto.planned_stretto_candidates``) yields the coordinate that record reads: the PLANNED lead and
delay (his R19, R2), a follower from ``stretto_followers`` stating the WHOLE subject (R3), and the novelty set it
checks is the coordinate it yields (the reject half: a used coordinate is yielded only after every novel one).
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import EntrySpec, HarmonicGrid, HarmonicSlot
from weave import weave_next_block, weaver_search
from weave.weave_varied_tally import VariedTally
from weave.weave_complex import example_a
from weave.weave_deployed import DeployedStretto, WovenBody
from weave.weave_note import Placed, surface_sorted
from weave.weave_station_key import station_key
from weave.weave_stretto import stretto_entries
from weave.weave_stretto_plan import stretto_followers
from weave.weaver_search import _try, weave_itinerary
from weave.weaver_station import StrettoCoord
from weave.weave_displace import displacements
from weave.weaver_station_stretto import StrettoRoom, planned_stretto_candidates

_CX = example_a()
_BLOCK: list[Placed] = [Placed(pitch=69, onset=Fraction(0), duration=Fraction(1, 4), voice=0,
                               degree=1, role="S", prov="fixture")]
_PARALLEL: frozenset = frozenset({("parallel_perfect", Fraction(0), (0, 1))})


def _entry(bar: int, lead_voice: int) -> EntrySpec:
    return EntrySpec(bar=bar, local_key="Am", lead_voice=lead_voice, treatment="statement",
                     register={}, delay=None, entry_bars=1, octaves={})


# The staggered exposition (bars 1-3), two development entries, marches between: Example A assembles it.
_ITINERARY: list[EntrySpec] = [_entry(1, 0), _entry(2, 1), _entry(3, 2), _entry(4, 0), _entry(7, 1)]
_BODY_BARS: int = 9
_EMPTY_BAR: int = 7


def _clean(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(weaver_search, "_added_faults", lambda cx, prefix, block, known, cadences, grid=None: frozenset())


def _deeper(monkeypatch: pytest.MonkeyPatch, *, record: bool = False) -> list[frozenset]:
    """``_assemble`` stubbed to complete the body at once (and, unless *record*, ``recorded`` to pass it through, so a
    fixture's coordinates need no entry's shape); returns the novelty set of every call (one per commit)."""
    calls: list[frozenset] = []

    def deeper(cx, entries, body_bars, prefix, k, used, tally, grid, stamps=(), home=None):
        calls.append(used)
        return WovenBody(surface=prefix)
    monkeypatch.setattr(weaver_search, "_assemble", deeper)
    if not record:
        monkeypatch.setattr(weaver_search, "recorded", lambda done, coord, **_kw: done)
    return calls


def _try_station(stream: list, fixed, plays=None) -> WovenBody:
    return _try(_CX, _ITINERARY, _BODY_BARS, [], 3, frozenset(), VariedTally(), iter(stream), fixed, None,
                plays=plays)


def check_a_fixed_station_with_no_candidate_asserts_naming_it() -> None:
    with pytest.raises(AssertionError, match=r"the station, entry 3/5\): drew 0 \(novelty-blind 0\)"):
        _try_station([], ("the station", lambda: iter(())))


def check_a_march_with_no_candidate_asserts() -> None:
    # MUST-REJECT: a march is no fixed station, but an empty one is no dead end to back out of either.
    with pytest.raises(AssertionError, match=r"march/stamp, entry 3/5\): drew 0"):
        _try_station([], None)


def check_a_station_whose_candidates_fail_the_gate_asserts_with_the_kinds(monkeypatch) -> None:
    monkeypatch.setattr(weaver_search, "_added_faults", lambda cx, prefix, block, known, cadences, grid=None: _PARALLEL)
    with pytest.raises(AssertionError, match=r"drew 2 \(novelty-blind 1\), refused by \{'parallel_perfect': 2\}"):
        _try_station([(_BLOCK, ("coord", 0)), (_BLOCK, ("coord", 1))],
                     ("the station", lambda: iter([(_BLOCK, ("coord", 0))])))


def check_the_first_passing_candidate_is_committed_and_no_more_drawn(monkeypatch) -> None:
    drawn: list[int] = []

    def stream():
        for i in range(5):
            drawn.append(i)
            yield _BLOCK, ("coord", i)
    _clean(monkeypatch)
    calls = _deeper(monkeypatch)
    got = _try(_CX, _ITINERARY, _BODY_BARS, [], 3, frozenset(), VariedTally(), stream(), None, None)
    assert isinstance(got, WovenBody), got
    assert drawn == [0], drawn
    assert calls == [frozenset({("coord", 0)})], calls


def check_a_candidate_the_block_after_it_cannot_follow_is_passed_over(monkeypatch) -> None:
    """The block-after-it fact (``weave_next_block.plays``, plan_execute.md S7.3.1: fugue4's march deaths): the first
    candidate leaves the next block nothing, so the second is committed -- read BEFORE committing, never by backing
    out."""
    _clean(monkeypatch)
    calls = _deeper(monkeypatch)
    asked: list[frozenset] = []

    def plays(prefix, used, why=None):
        asked.append(used)
        return ("coord", 1) in used
    _try_station([(_BLOCK, ("coord", 0)), (_BLOCK, ("coord", 1))], None, plays=plays)
    assert asked == [frozenset({("coord", 0)}), frozenset({("coord", 1)})], asked
    assert calls == [frozenset({("coord", 1)})], calls


def check_a_station_every_candidate_of_which_leaves_the_next_block_dead_asserts(monkeypatch) -> None:
    # MUST-REJECT: no candidate the next block can follow -- the executor asserts; it never commits one anyway.
    _clean(monkeypatch)
    calls = _deeper(monkeypatch)
    with pytest.raises(AssertionError, match=r"refused by \{'the block after it dead': 2\}"):
        _try_station([(_BLOCK, ("coord", 0)), (_BLOCK, ("coord", 1))], None, plays=lambda prefix, used, why=None: False)
    assert calls == [], calls


def check_an_entry_with_no_candidate_asserts_one_block_early(monkeypatch) -> None:
    """The bar-7 entry yields nothing: the block before it (the march into bar 7) reads it before committing, finds
    every candidate's successor dead and asserts there -- never committing a block it knows cannot be followed, and
    never re-placing a block before it (the old search re-enumerated every block in front of such a station, #0376)."""
    real = weave_next_block.entry_candidates

    def empty_at_bar(*, cx, entry, onset, used, last, room=None):
        if entry.bar != _EMPTY_BAR:
            return real(cx=cx, entry=entry, onset=onset, used=used, last=last, room=room)
        return iter(())
    monkeypatch.setattr(weave_next_block, "entry_candidates", empty_at_bar)
    with pytest.raises(AssertionError, match=r"march/stamp, entry 4/5\).*'after the bar-7 statement entry \(Am, subject in voice 1\): empty'"):
        weave_itinerary(cx=_CX, entries=_ITINERARY, body_bars=_BODY_BARS)


# --- The woven body and its record of the DEPLOYED strettos (WS) ------------------------

def check_the_executor_returns_a_woven_body_in_onset_order() -> None:
    """Example A's itinerary plans statements only: the executor returns a ``WovenBody`` whose
    surface is in onset order and which records no stretto."""
    body = weave_itinerary(cx=_CX, entries=_ITINERARY, body_bars=_BODY_BARS)
    assert isinstance(body, WovenBody), body
    assert body.surface and body.surface == surface_sorted(body.surface)
    assert body.strettos == (), body.strettos


# The bar-4 development entry planned as a stretto; `_try` places it with `next_k` = its index + 1.
_STRETTO_BAR: int = 4
_STRETTO_ITINERARY: list[EntrySpec] = [
    replace(e, treatment="stretto") if e.bar == _STRETTO_BAR else e for e in _ITINERARY]
_STRETTO_NEXT_K: int = 4
_STRETTO_DELAY: Fraction = Fraction(1, 2)
_STRETTO_COORD: StrettoCoord = StrettoCoord(kind="stretto", level=0, delay=_STRETTO_DELAY, lead=2,
                                            follower=0)
_STATEMENT_COORD: tuple = ("stmt", 0, (0, 1, 2), (), ())


def _stretto_then_statement(monkeypatch: pytest.MonkeyPatch, *, stretto_refused: bool
                            ) -> tuple[WovenBody, list[frozenset]]:
    """``_try`` at the bar-4 stretto station over a stream yielding a stretto candidate, then a statement,
    ``_assemble`` stubbed: the gate refuses the stretto when ``stretto_refused``, every other block is clean. Returns
    the result and the novelty set of each commit."""
    stretto_block: list[Placed] = [replace(_BLOCK[0], pitch=_BLOCK[0].pitch + 2)]

    def gate(cx, prefix, block, known, cadences, grid=None):
        return _PARALLEL if stretto_refused and block[0].pitch == stretto_block[0].pitch else frozenset()
    monkeypatch.setattr(weaver_search, "_added_faults", gate)
    calls = _deeper(monkeypatch, record=True)
    stream = iter([(stretto_block, _STRETTO_COORD), (_BLOCK, _STATEMENT_COORD)])
    got = _try(_CX, _STRETTO_ITINERARY, _BODY_BARS, [], _STRETTO_NEXT_K, frozenset(), VariedTally(), stream,
               None, None)
    return got, calls


def check_a_stretto_the_gate_refused_is_not_recorded(monkeypatch: pytest.MonkeyPatch) -> None:
    """REJECT half: the stretto was drawn, the gate refused it and the executor committed the statement -- the surface
    sounds no stretto at bar 4, so none may be recorded."""
    got, calls = _stretto_then_statement(monkeypatch, stretto_refused=True)
    assert calls == [frozenset({_STATEMENT_COORD})], calls
    assert got.strettos == (), got.strettos


def check_a_committed_stretto_is_recorded_once(monkeypatch: pytest.MonkeyPatch) -> None:
    """The mirror: the stretto passes, so it is the candidate the surface sounds -- recorded exactly once, at its
    entry's bar, with the parts and delay its coordinate carries, and the statement behind it is never committed."""
    got, calls = _stretto_then_statement(monkeypatch, stretto_refused=False)
    assert calls == [frozenset({_STRETTO_COORD})], calls
    assert got.strettos == (DeployedStretto(bar=_STRETTO_ITINERARY[_STRETTO_NEXT_K - 1].bar, lead=2,
                                            follower=0, delay=_STRETTO_DELAY),), got.strettos
    assert got.strettos[0].bar == _STRETTO_BAR


# The stretto STATION: Example A's bar-4 entry (onset 3 whole notes) planned as a stretto at a certified delay,
# drawn with no prefix (``last`` empty) and no next station in the way.
_STRETTO_ENTRY: EntrySpec = replace(_ITINERARY[3], treatment="stretto", delay=stretto_entries(_CX, 0)[0])
_STRETTO_ONSET: Fraction = Fraction(3)


def _stretto_station(used: frozenset) -> list[tuple[list[Placed], StrettoCoord]]:
    return list(planned_stretto_candidates(cx=_CX, entry=_STRETTO_ENTRY, onset=_STRETTO_ONSET, used=used,
                                           last={}, room=None))


def check_a_stretto_candidate_carries_the_planned_lead_and_delay_and_a_whole_follower() -> None:
    """Every candidate's coordinate is a ``StrettoCoord`` on the PLANNED lead (R19) at the PLANNED delay (R2), its
    follower one of ``stretto_followers``; and the block it rides with sounds exactly that: the subject's head in the
    lead at the onset, in the follower ``delay`` later, the follower stating every note of the subject (R3). A lead
    that is not the plan's, another delay, or a follower cut to a head fails here."""
    got = _stretto_station(frozenset())
    assert got, "Example A strettos at no feasible level from bar 4: the fixture proves nothing"
    n: int = len(_CX.lines[0].durations)
    for block, c in got:
        assert isinstance(c, StrettoCoord) and c.kind == "stretto", c
        assert (c.lead, c.delay) == (_STRETTO_ENTRY.lead_voice, _STRETTO_ENTRY.delay), c
        assert c.follower in stretto_followers(_CX.parts, c.lead), c
        heads = {v: min(p.onset for p in block if p.voice == v and p.role == "S")
                 for v in (c.lead, c.follower)}
        assert heads == {c.lead: _STRETTO_ONSET, c.follower: _STRETTO_ONSET + c.delay}, (c, heads)
        assert sum(1 for p in block if p.voice == c.follower and p.role == "S") == n, c


def check_a_stretto_with_no_room_before_the_next_station_is_not_yielded() -> None:
    """MUST-REJECT: a hard horizon at the lead's own end (an interior stamp, the body's end, a stretto next) leaves the
    whole follower no room -- nothing yields; a next STATEMENT there leaves it room only in a part the statement can
    start late by a certified dovetail and does not lead."""
    end: Fraction = _STRETTO_ONSET + _CX.lines[0].total
    got = _stretto_station(frozenset())
    assert got
    assert not list(planned_stretto_candidates(cx=_CX, entry=_STRETTO_ENTRY, onset=_STRETTO_ONSET, used=frozenset(),
                                               last={}, room=StrettoRoom(hard=end)))
    for block, c in got:
        led = StrettoRoom(hard=end + 1, soft=end, soft_lead=c.follower)
        assert not led.admits(_CX, block, c.follower), "the next entry's lead must be free at its onset"
        free = StrettoRoom(hard=end + 1, soft=end, soft_lead=c.lead)
        dovetail = any(v == c.follower and d >= c.delay for v, d in displacements(_CX))
        assert free.admits(_CX, block, c.follower) == dovetail, (c, dovetail)


def check_a_used_stretto_coordinate_comes_after_every_novel_one() -> None:
    """MUST-REJECT half: with the first coordinate in the novelty set, the station yields every other one first and
    the used one only as the repeat backstop -- the novelty check reads the very coordinate it yields."""
    got = [c for _b, c in _stretto_station(frozenset())]
    assert got, "Example A strettos at no feasible level from bar 4: the fixture proves nothing"
    again = [c for _b, c in _stretto_station(frozenset({got[0]}))]
    assert again == got[1:] + [got[0]], (got, again)


# --- The exposition entry's key is the ENTRY's, not the grid's ------------------------

def _slot(start: Fraction, end: Fraction, key: str) -> HarmonicSlot:
    return HarmonicSlot(
        start=start, end=end, local_key=key, function="T", numeral="I", root_pc=9,
        chord_pcs=frozenset({9, 0, 4}), raised_natural_pcs=frozenset(), is_dominant_prep=False)


_ONE: Fraction = Fraction(1)
# The grid a TONAL answer produces: bar 2 opens in the HOME key -- its head answers at the fourth --
# and turns to the dominant an eighth in. `station_key` reads the BLOCK's downbeat, so reading the
# grid under the bar-2 entry handed the answer the HOME key, and the exposition mints at level 0:
# an exact octave copy of the subject, no answer at all. The entry itself says Em.
_ANSWER_GRID: HarmonicGrid = HarmonicGrid(slots=(
    _slot(Fraction(0), _ONE, "Am"),
    _slot(_ONE, _ONE + Fraction(1, 8), "Am"),
    _slot(_ONE + Fraction(1, 8), 2 * _ONE, "Em"),
    _slot(2 * _ONE, _BODY_BARS * _ONE, "Am"),
))
_ANSWERED: list[EntrySpec] = [
    replace(e, local_key="Em", key_windows=((Fraction(0), "Am"), (Fraction(1, 8), "Em")))
    if i == 1 else e for i, e in enumerate(_ITINERARY)]


def _stations(monkeypatch, entries: list[EntrySpec]) -> dict[int, str]:
    """The key each exposition step is actually handed, recorded by delegating to the real
    candidate stream. Read at the CALL, so it gates the wiring and not Example A's seating -- a
    transposed step need not seat for the key to have been chosen."""
    seen: dict[int, str] = {}
    real = weave_next_block.exposition_candidates

    def spy(*, cx, entries, k, onset, used, last):
        seen[k] = cx.key
        return real(cx=cx, entries=entries, k=k, onset=onset, used=used, last=last)

    monkeypatch.setattr(weave_next_block, "exposition_candidates", spy)
    weave_itinerary(cx=_CX, entries=entries, body_bars=_BODY_BARS, grid=_ANSWER_GRID)
    return seen


def check_the_exposition_entry_is_woven_in_its_own_key_not_the_grids(monkeypatch) -> None:
    """The bar-2 answer is keyed Em while the grid slot at its very downbeat says Am. The step must
    be handed Em: the LINE's key is the entry's, the HARMONY's is the grid's, and at a tonal
    answer's downbeat they disagree by design."""
    assert _stations(monkeypatch, _ANSWERED).get(1) == "Em", _stations(monkeypatch, _ANSWERED)


def check_an_exposition_entry_at_home_is_woven_at_home(monkeypatch) -> None:
    """REJECT half: the channel moves ONLY the entry that names another key. Bar 1 is keyed Am like
    the grid, so it must be handed Am -- were the entry key ignored, the first check would fail;
    were some other key applied blindly, this one would."""
    assert _stations(monkeypatch, _ANSWERED).get(0) == "Am"


def check_reading_the_grid_there_would_have_given_the_home_key(monkeypatch) -> None:
    """The fixture that proves the other two can fail: the grid slot under the bar-2 entry really
    does say Am, so had the exposition kept reading `station_complex` it would have woven the
    answer at home -- level 0 in the home key, an exact octave copy of the subject."""
    assert station_key(grid=_ANSWER_GRID, onset=_ONE, home_key="Am") == "Am"
    assert _ANSWERED[1].local_key == "Em"
