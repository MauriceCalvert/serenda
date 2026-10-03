"""The TRADE PLAN of two keyboard players (`mix.duo_trades`, whose docstring states the rule): the development's
subject entries as hand-offs, and the exchanges -- each entry answered from the other instrument at the clean,
spaced, playable bar line where the two hands move least. Split from `mix.duo_trades` (M008).
"""
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction

from common.domain_development import ENTRY_CAUSES
from common.domain_plan import TREATMENT_VOCABULARY, EntrySpec
from common.entry_window import entry_window
from mix.duo_trades import _RIDE_STEP, Exchange, TradeRoute

# The fewest bars a trade pair keeps one seating: J. S. Bach's median run of the top line on one instrument in the
# BWV 1061 Fuga (canonical.db movement 468: 25 runs over 140 bars, median 4, mean 5.6).
_MIN_RUN_BARS: int = 4

# The largest move (semitones) an exchange may ask of one hand across its bar line: the hand span the two-player
# keyboard formations rule (keyboard_3, keyboard_4_hands: 12).
_SEAT_MOVE_MAX: int = 12

# The entries whose lead line is the plan's own `lead_voice` (a stretto's sounding parts are the weave's), and the
# cause of the exposition, which keeps its seating.
_LEAD_TREATMENTS: frozenset[str] = frozenset({"statement", "inversion"})
_EXPOSITION: str = "exposition"
assert _LEAD_TREATMENTS <= TREATMENT_VOCABULARY and _EXPOSITION in ENTRY_CAUSES


@dataclass(frozen=True)
class HandOff:
    """One subject entry as the trades read it: its bar line `at`, its sounding window's `end`, its lead line (None for
    a stretto: the weave decides its parts), and whether it belongs to the exposition."""
    at: Fraction
    end: Fraction
    line: int | None
    exposition: bool


def hand_offs(*, entries: Sequence[EntrySpec], bar_length: Fraction) -> tuple[HandOff, ...]:
    """The plan's subject entries as hand-offs, in time order: each at its claimed bar line, until its sounding
    window's end (`common.entry_window`); a statement or inversion names its lead line, a stretto none."""
    out: list[HandOff] = []
    for entry in entries:
        start, end = entry_window(entry, bar_length)
        lead: int | None = entry.lead_voice if entry.treatment in _LEAD_TREATMENTS and entry.sounding_parts is None \
            else None
        out.append(HandOff(at=(entry.bar - 1) * bar_length, end=end, line=lead, exposition=entry.cause == _EXPOSITION))
    return tuple(sorted(out, key=lambda h: h.at))


def plan_trades(*, pairs: tuple[tuple[int, int], ...], seat_bodies: tuple[str, ...],
                lines: dict[int, Sequence[tuple[Fraction, Fraction, int]]],
                handoffs: Sequence[HandOff], bar_length: Fraction) -> TradeRoute:
    """The exchanges (module docstring) for the lines *lines* (part -> (onset, duration, pitch) notes) and the
    *handoffs*; *seat_bodies* names each seat's body, seat = part index."""
    assert pairs, "plan_trades needs at least one trade pair; a formation without `trades` routes nothing"
    paired: list[int] = [p for pair in pairs for p in pair]
    assert len(paired) == len(set(paired)), f"trade pairs {pairs} share a part: each part trades with one partner"
    assert all(seat_bodies[a] != seat_bodies[b] for a, b in pairs), (
        f"trade pairs {pairs} must join two DIFFERENT players (seat bodies {seat_bodies})")
    notes: dict[int, tuple[tuple[Fraction, Fraction, int], ...]] = {
        p: tuple(sorted(lines.get(p, ()))) for p in paired}
    exchanges: list[Exchange] = []
    previous: HandOff | None = None
    for handoff in handoffs:
        route = TradeRoute(pairs=pairs, exchanges=tuple(exchanges), seat_bodies=seat_bodies)
        pair: tuple[int, int] | None = next((p for p in pairs if handoff.line in p), None)
        wanted: bool = (pair is not None and previous is not None and previous.line is not None
                        and not handoff.exposition
                        and seat_bodies[route.seat_of(handoff.line, handoff.at)]
                        == seat_bodies[route.seat_of(previous.line, previous.at)])
        best: tuple[int, Fraction] | None = None
        bar_line: Fraction = handoff.at
        while wanted and bar_line > previous.at:
            move: int | None = _admissible(pair=pair, at=bar_line, notes=notes, handoffs=handoffs, exchanges=exchanges,
                                           route=route, bar_length=bar_length)
            if move is not None and (best is None or move < best[0]):
                best = (move, bar_line)
            bar_line -= bar_length
        if best is not None:
            exchanges.append(Exchange(pair=pair, at=best[1]))
        previous = handoff
    return TradeRoute(pairs=pairs, exchanges=tuple(exchanges), seat_bodies=seat_bodies)


def _admissible(*, pair: tuple[int, int], at: Fraction, notes: dict[int, tuple[tuple[Fraction, Fraction, int], ...]],
                handoffs: Sequence[HandOff], exchanges: Sequence[Exchange], route: TradeRoute,
                bar_length: Fraction) -> int | None:
    """The larger of the two hands' moves if *pair* exchanges at the bar line *at*, or None where it may not: unclean,
    unspaced or unplayable (module docstring)."""
    last: Fraction | None = max((e.at for e in exchanges if e.pair == pair), default=None)
    if last is not None and at - last < _MIN_RUN_BARS * bar_length:
        return None
    if any(on < at < on + d for part in pair for on, d, _ in notes[part]):
        return None
    if any(h.at < at < h.end and (h.line is None or h.line in pair) for h in handoffs):
        return None
    moves: list[int] = [_seat_move(seat=seat, at=at, pair=pair, notes=notes, route=route) for seat in pair]
    return max(moves) if all(0 < m <= _SEAT_MOVE_MAX for m in moves) else None


def _seat_move(*, seat: int, at: Fraction, pair: tuple[int, int],
               notes: dict[int, tuple[tuple[Fraction, Fraction, int], ...]], route: TradeRoute) -> int:
    """How far *seat*'s hand moves if the pair exchanges at *at*: from the last note its current line struck before
    *at* to the first note the other line strikes at or after it (`_SEAT_MOVE_MAX` + 1 -- refused -- where either is
    absent: an exchange is made only where both lines play across it)."""
    current: int = next(p for p in pair if route.seat_of(p, at - _RIDE_STEP) == seat)
    incoming: int = pair[1] if current == pair[0] else pair[0]
    before: list[int] = [pitch for onset, _, pitch in notes[current] if onset < at]
    after: list[int] = [pitch for onset, _, pitch in notes[incoming] if onset >= at]
    return abs(before[-1] - after[0]) if before and after else _SEAT_MOVE_MAX + 1
