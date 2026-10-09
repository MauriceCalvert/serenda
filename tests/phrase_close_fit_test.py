"""The close draw conditioned on the roots stated around it (#0527, `planner.phrase_close_fit`).

A close is appended verbatim, so only the menu it is drawn from can keep it off a stated neighbour's
root. Every check pairs the rows it must DROP with the same phrase in a position where nothing may be
dropped (E007), so a filter that dropped everything, or nothing, fails.
"""
from __future__ import annotations

from common.constants_phrase_grammar import PHRASE_CLOSES
from planner.fixed_roots import FixedRoot, final_approach
from planner.phrase_close_fit import close_bars, closed_by_fixed, fitting_closes

_Menu = tuple[tuple[tuple[str, tuple[int, ...]], int], ...]

_MENU: _Menu = tuple(((name, degrees), weight) for name, degrees, weight in PHRASE_CLOSES)
_EVERY_CLOSE: frozenset[tuple[int, ...]] = frozenset(degrees for _n, degrees, _w in PHRASE_CLOSES)
_CAP_ONE: int = 1               # the device-schedule body's one-root-per-bar cap (operator 2026-08-16)
_TONIC, _SUPERTONIC, _DOMINANT = 1, 2, 5
_START: int = 10                # the phrase's first absolute bar; the bar before it is _START - 1
_ALL_CLOSE: int = 2             # a phrase exactly as long as a close: no free bar
_ONE_BAR: int = 1               # a phrase shorter than its close: truncated to the close's last degree
_WITH_FREE_BAR: int = 3         # one free bar before the close
_LONG: int = 5
_HOME: str = "C"
_PREP_BAR: int = 20             # the final prep's V/V; its V is the bar after


def _dropped(*, bars: int, key: str = _HOME, stated: dict[int, FixedRoot] | None = None,
             fixed: dict[int, FixedRoot] | None = None) -> frozenset[tuple[int, ...]]:
    """The close degrees the conditioning refuses a phrase of *bars* bars at `_START` in *key*."""
    kept: frozenset[tuple[int, ...]] = frozenset(degrees for (_name, degrees), _w in fitting_closes(
        closes=_MENU, start=_START, bars=bars, key=key, stated=stated or {}, fixed=fixed or {},
        max_root_run=_CAP_ONE))
    return _EVERY_CLOSE - kept


def _in_c(degree: int) -> FixedRoot:
    """A plain stated root on *degree* of C major."""
    return FixedRoot(key=_HOME, degree=degree)


def check_the_unconditioned_phrase_keeps_every_row() -> None:
    """The baseline every drop below is measured against: nothing stated around the phrase, every row."""
    for bars in (_ONE_BAR, _ALL_CLOSE, _WITH_FREE_BAR, _LONG):
        assert _dropped(bars=bars) == frozenset(), bars


def check_a_zero_free_close_may_not_repeat_the_stated_root_before_it() -> None:
    """A phrase with no free bar abuts the bar before it: after a stated V the close may not open on V
    (5, 1), and a one-bar phrase -- its close truncated to the last degree -- may not end on V."""
    before: dict[int, FixedRoot] = {_START - 1: _in_c(_DOMINANT)}
    assert _dropped(bars=_ALL_CLOSE, stated=before) == frozenset({(5, 1)})
    assert _dropped(bars=_ONE_BAR, stated=before) == frozenset({(4, 5), (1, 5), (2, 5)})


def check_a_zero_free_close_reads_the_stated_root_across_a_key_seam() -> None:
    """The bar before is G major's I and the phrase is in C: G sounds on both sides of the seam if the
    close opens on C's V, so (5, 1) is dropped although its degree differs from the stated one."""
    before: dict[int, FixedRoot] = {_START - 1: FixedRoot(key="G", degree=_TONIC)}
    assert _dropped(bars=_ALL_CLOSE, stated=before) == frozenset({(5, 1)})


def check_a_zero_free_close_may_not_turn_an_alternation_a_third_time() -> None:
    """After a stated I-V-I, a close (5, 1) turns I-V a third time and (1, 5) repeats I."""
    before: dict[int, FixedRoot] = {
        _START - 3: _in_c(_TONIC), _START - 2: _in_c(_DOMINANT), _START - 1: _in_c(_TONIC)}
    assert _dropped(bars=_ALL_CLOSE, stated=before) == frozenset({(5, 1), (1, 5)})


def check_a_phrase_with_free_bars_is_not_conditioned_backwards() -> None:
    """Where the phrase has a free bar the walk's lookahead owns the junction, so the stated root before
    it drops nothing -- the must-reject pair of the zero-free checks, whose same history drops rows."""
    before: dict[int, FixedRoot] = {_START - 1: _in_c(_DOMINANT)}
    assert _dropped(bars=_WITH_FREE_BAR, stated=before) == frozenset()
    assert _dropped(bars=_ALL_CLOSE, stated=before), "the same history must drop a row from a zero-free phrase"


def check_a_close_after_a_fixed_root_inside_its_phrase_is_conditioned() -> None:
    """toccata.md S6s.5 (C/1000): a phrase with free bars whose close follows a FIXED root on the bar before it
    (the opening's I) -- no walk can repair that junction, so a close opening on I (1, 5) is dropped, as it
    is after the same root abutting a zero-free phrase; the same root two bars earlier, a free bar between,
    drops nothing."""
    close_first: int = _START + _WITH_FREE_BAR - _ALL_CLOSE
    tight: dict[int, FixedRoot] = {close_first - 1: _in_c(_TONIC)}
    assert (1, 5) in _dropped(bars=_WITH_FREE_BAR, stated=tight)
    assert _dropped(bars=_WITH_FREE_BAR, stated={close_first - 2: _in_c(_TONIC)}) == frozenset()


def check_a_pivot_on_the_close_last_bar_drops_the_supertonic_openings() -> None:
    """A voiced seam's pivot sounds the outgoing supertonic on the close's last bar whatever the close
    states there, so a close opening on the supertonic -- (2, 1) and (2, 5) -- sounds it twice."""
    pivot: dict[int, FixedRoot] = {_START + _LONG - 1: _in_c(_SUPERTONIC)}
    assert _dropped(bars=_LONG, fixed=pivot) == frozenset({(2, 1), (2, 5)})


def check_a_close_may_not_break_the_fixed_run_after_it() -> None:
    """Before the approach-guarded final prep the close's last bar is judged by the approach (no V, no
    V/V root, no vii, no chord holding F): every row ending on V is refused, every row ending on I kept.
    The unconditioned baseline above keeps them all, so the drop is the fixed run's."""
    prep: dict[int, FixedRoot] = {
        _START + _LONG: FixedRoot(key=_HOME, degree=_SUPERTONIC, approach=final_approach(home=_HOME)),
        _START + _LONG + 1: _in_c(_DOMINANT)}
    dropped: frozenset[tuple[int, ...]] = _dropped(bars=_LONG, fixed=prep)
    assert dropped == frozenset(d for d in _EVERY_CLOSE if d[-1] == _DOMINANT), sorted(dropped)


def check_close_bars_states_the_close_as_it_sounds() -> None:
    """The stated bars a drawn close leaves: the close on the phrase's last bars, the pivot over its last
    one. REJECTS a reading that states the close's own degree under the pivot."""
    pivot: dict[int, FixedRoot] = {_START + _LONG - 1: _in_c(_SUPERTONIC)}
    got: dict[int, FixedRoot] = close_bars(degrees=(5, 1), start=_START, bars=_LONG, key=_HOME, fixed=pivot)
    assert got == {_START + _LONG - 2: _in_c(_DOMINANT), _START + _LONG - 1: _in_c(_SUPERTONIC)}, got
    assert close_bars(degrees=(5, 1), start=_START, bars=_LONG, key=_HOME, fixed={})[
        _START + _LONG - 1] == _in_c(_TONIC)


def _prep(*, approach: bool) -> dict[int, FixedRoot]:
    """The final prep in C on `_PREP_BAR` and the bar after: V/V (approach-guarded when *approach*), V."""
    return {_PREP_BAR: FixedRoot(key=_HOME, degree=_SUPERTONIC,
                                 approach=final_approach(home=_HOME) if approach else None),
            _PREP_BAR + 1: _in_c(_DOMINANT)}


def check_closed_by_fixed_fires_for_the_home_dominant_key() -> None:
    """The prep's V/V -> V is V -> I of G: a G phrase ending on the bar before it arrives there and draws
    no close of its own."""
    assert closed_by_fixed(start=_PREP_BAR - _ONE_BAR, bars=_ONE_BAR, key="G", fixed=_prep(approach=True))
    assert closed_by_fixed(start=_PREP_BAR - _LONG, bars=_LONG, key="G", fixed=_prep(approach=True))


def check_closed_by_fixed_refuses_another_key_or_an_unguarded_run() -> None:
    """The must-reject: the same prep does not close a C or D phrase, nor a G phrase that does not abut
    it, and an unguarded D -> G run (a V/V the approach law does not mark) closes nothing."""
    for key in (_HOME, "D", "Em"):
        assert not closed_by_fixed(start=_PREP_BAR - _ONE_BAR, bars=_ONE_BAR, key=key,
                                   fixed=_prep(approach=True)), key
    assert not closed_by_fixed(start=_PREP_BAR - _LONG - _ONE_BAR, bars=_LONG, key="G",
                               fixed=_prep(approach=True))
    assert not closed_by_fixed(start=_PREP_BAR - _ONE_BAR, bars=_ONE_BAR, key="G", fixed=_prep(approach=False))
