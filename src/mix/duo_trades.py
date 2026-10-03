"""DUO TRADES: two keyboard players exchange lines between their like hands at subject entries (two harpsichords,
step 2; design output/two_harpsichords/design_trading.md, operator by ear 2026-10-03: *"they should both have normal
tessitura and swap between instruments and hands"*).

A formation's TRADE PAIR (`Formation.trades`) is two parts on different two-part bodies at the same place in their
bodies' order -- both right hands, or both left -- so an exchange keeps every player one right-hand line over one
left-hand line and moves a line only between the two instruments' like hands. A SEAT is a (player, hand): the part
index of the part whose home it is (= the consort row, = the rendered track). Every line starts on its own seat.

The plan (`mix.duo_trades_plan.plan_trades`) reads the development's subject entries (`hand_offs`): the exposition keeps its seating,
as J. S. Bach's BWV 1061 Fuga (canonical.db) keeps its exposition on one instrument. At each later entry whose lead
line sits on the SAME instrument as the previous entry's lead, the entering line's pair exchanges -- the entry is
answered from the other side, the dialogue of the concertos for two harpsichords, where the top line changes
instrument at an entry because the other player's voice crosses above -- at the bar line between the two entries
where the two hands move least (the latest on a tie: by the entry itself, where it can), among those where the
exchange is
- CLEAN: no note of either line sounds across the bar line (no note split, no seat ever holds two), and no subject
  statement is mid-way there (the bar line is a statement boundary: the woven complex enters at bar lines, and no
  stretto window spans it);
- SPACED: the pair's previous exchange is at least `_MIN_RUN_BARS` back (Bach's median run of the top line on one
  instrument, so no line hops instruments bar by bar);
- PLAYABLE: each seat's own move across the bar line -- its outgoing line's last note to its incoming line's first --
  is a real move within the hand's span (`_SEAT_MOVE_MAX`; J. S. Bach's hands in BWV 1061 move more than an octave
  between consecutive notes under 1% of the time), never a repeated key (a legato release and the next
  strike of one key on one hand would clip).
A stretto entry (its sounding parts are the weave's) triggers nothing and blocks its window; the dialogue restarts
after it.

The routing (`seat_routing`, `route_events`, `route_rides`) sends every note to the seat its line holds at the note's
onset, and gives each seat the CC7 level ride of the line it carries, piecewise -- the lead/duck ride follows the
LINE. It is applied in the MIDI build after the per-line phrasing (`exordium.exordium_buildmid`); the `.note` and the
engraving stay per line.
"""
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction

from common.note_event import NoteEvent
from mix.mix_resolve_types import LevelRide

# How long before an exchange a seat's ride holds its outgoing line's level (whole notes): the ride steps between the
# two lines' levels inside this sliver, so the step lands on the exchange (LevelRide onsets strictly increase).
_RIDE_STEP: Fraction = Fraction(1, 1024)

@dataclass(frozen=True)
class Exchange:
    """The two parts of a trade pair swap seats at `at` (whole notes)."""
    pair: tuple[int, int]
    at: Fraction


@dataclass(frozen=True)
class TradeRoute:
    """The exchanges of a piece, in time order, and each seat's body (its instrument)."""
    pairs: tuple[tuple[int, int], ...]
    exchanges: tuple[Exchange, ...]
    seat_bodies: tuple[str, ...]

    def seat_of(self, part: int, at: Fraction) -> int:
        """The seat *part*'s line occupies at *at*: its own, or its partner's after an odd number of exchanges."""
        pair: tuple[int, int] | None = next((p for p in self.pairs if part in p), None)
        if pair is None:
            return part
        swaps: int = sum(1 for e in self.exchanges if e.pair == pair and e.at <= at)
        partner: int = pair[1] if part == pair[0] else pair[0]
        return partner if swaps % 2 else part   # lawcheck: L028 parity of an exchange count

    def carrier_spans(self, seat: int, total: Fraction) -> tuple[tuple[Fraction, Fraction, int], ...]:
        """(start, end, line) for every stretch of [0, total) over which *seat* carries one line."""
        pair: tuple[int, int] | None = next((p for p in self.pairs if seat in p), None)
        times: list[Fraction] = sorted(e.at for e in self.exchanges if e.pair == pair) if pair is not None else []
        bounds: list[Fraction] = [Fraction(0), *times, total]
        out: list[tuple[Fraction, Fraction, int]] = []
        for k, (lo, hi) in enumerate(zip(bounds, bounds[1:])):
            line: int = (seat if k % 2 == 0 or pair is None   # lawcheck: L028 parity of an exchange count
                         else (pair[1] if seat == pair[0] else pair[0]))
            out.append((lo, hi, line))
        return tuple(out)


@dataclass(frozen=True)
class SeatRouting:
    """What the MIDI build applies: the exchanges (for the rides) and each line's notes' seats in the line's note
    order, read on the SCORE's sounding events -- so a performance whose onsets humanisation moved (a final
    ritardando shifts them cumulatively) routes every note exactly as its score note."""
    route: TradeRoute
    line_seats: tuple[tuple[int, tuple[int, ...]], ...]


def seat_routing(events: Sequence[NoteEvent], route: TradeRoute) -> SeatRouting:
    """The routing of the score's sounding *events*: each note to the seat its line holds at the note's onset."""
    lines: dict[int, list[NoteEvent]] = {}
    for e in events:
        lines.setdefault(e.channel, []).append(e)
    return SeatRouting(route=route, line_seats=tuple(
        (line, tuple(route.seat_of(line, e.onset) for e in _in_order(notes)))
        for line, notes in sorted(lines.items())))


def _in_order(notes: Sequence[NoteEvent]) -> list[NoteEvent]:
    return sorted(notes, key=lambda e: (e.onset, e.pitch))


def route_events(events: Sequence[NoteEvent], routing: SeatRouting) -> list[NoteEvent]:
    """*events* (the score's, or their humanised performance: one event per score note) with each line's k-th note
    on the seat its k-th score note takes (channel = part = seat)."""
    seats: dict[int, tuple[int, ...]] = dict(routing.line_seats)
    lines: dict[int, list[NoteEvent]] = {}
    for e in events:
        lines.setdefault(e.channel, []).append(e)
    assert sorted(lines) == sorted(seats) and all(len(lines[k]) == len(seats[k]) for k in lines), (
        f"the routed events carry lines {[(k, len(v)) for k, v in sorted(lines.items())]} but the score routing "
        f"{[(k, len(v)) for k, v in sorted(seats.items())]}: a performance must sound one event per score note, per line")
    out: list[NoteEvent] = []
    for line, notes in lines.items():
        out.extend(e._replace(channel=seat) for e, seat in zip(_in_order(notes), seats[line]))
    return sorted(out, key=lambda e: (e.onset, e.channel, e.pitch))


def route_rides(rides: dict[int, LevelRide], route: TradeRoute, total: Fraction) -> dict[int, LevelRide]:
    """Each seat's CC7 level ride: the ride of the line it carries, stretch by stretch over [0, *total*), stepping
    `_RIDE_STEP` before each exchange. A seat that never exchanges keeps its line's ride object unchanged."""
    for a, b in route.pairs:
        assert (a in rides) == (b in rides), (
            f"trade pair ({a}, {b}): one line has a level ride and the other none -- both lines of a pair are the same "
            f"instrument's hands, so the resolver rides both or neither")
    out: dict[int, LevelRide] = {}
    for seat, ride in rides.items():
        spans = route.carrier_spans(seat, total)
        if len(spans) == 1:
            out[seat] = ride
            continue
        points: list[tuple[Fraction, float]] = []
        for k, (lo, hi, line) in enumerate(spans):
            own: LevelRide = rides[line]
            inner: list[Fraction] = [o for o, _ in own.points if lo < o < hi - _RIDE_STEP]
            last: bool = k == len(spans) - 1
            stops: list[Fraction] = [lo, *inner] + ([] if last else [hi - _RIDE_STEP])
            points.extend((t, own.sample_db(t)) for t in stops if not points or t > points[-1][0])
        out[seat] = LevelRide(points=tuple(points))
    return out
