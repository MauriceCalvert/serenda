"""Can a running piece's final be drawn? The predicate that PREVENTS the no-final crash (D010).

The running-final draw (`cadence_retrieval.draw_retrieved_final`) throws when no Bach final fits
its request -- no fallback, L030. A request is the piece's mode, metre, running note value and
voice count, and every one of them is settled before the brief resolver draws the metre. So the
resolver asks this predicate for each metre it could draw and offers only the metres whose close
exists: a minor prelude never draws a metre Bach left no minor close in (the Em seed-34 crash: a
minor 2/4 prelude, whose metre palette had been ruled on major closes only).

It reads the draw's OWN walk -- the close's line-source row's (`cadence_line_sources`, S1.0 C15:
`outer_frame_finals` for the landing frame, `voice_finals` for the actuator voices) -- never a restatement
of its filters, so the two cannot disagree: a request is drawable exactly when that walk yields a final.
The walk visits the whole pool from any start, so the answer holds for every seed. The throw in the
draw stays, as the guard for a caller that bypasses the resolver. `authentic_frame` is the Form's
(`CompositionModel.final_frame_authentic`), so a Form whose two-voice close must be a V-I in its own
two lines is offered only the metres such a close exists in. It walks the WIDENED vocabulary (his ruling (a1)):
a request whose natives admit fewer than two seatable finals draws from it (`cadence_line_walks.widens`), so a
slice whose only closes are re-barred compound closes is drawable; where two or more natives seat, the draw reads
the natives, which the widened walk contains, so the answer is the same.
"""
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache

from cadence.cadence_line_sources import line_source
from cadence.cadence_line_walks import seatable_in, walk_finals
from common.close_order import close_body_reach, close_compasses, close_one_body
from common.domain import Scoring
from playability.playability_reach_model import InstrumentReach
from theory.harmony_scale import parse_key
from common.constants import CLOSE_MIN_LINES

_MODES: frozenset[str] = frozenset({"major", "minor"})


@dataclass(frozen=True)
class FinalCoverageSeat:
    """The home tonic and the same seating constraints the close draw reads."""
    tonic_pc: int
    compasses: tuple[tuple[int, int], ...]
    one_body: bool
    reach: InstrumentReach | None


def final_coverage_seat(*, key: str, scoring: Scoring) -> FinalCoverageSeat:
    return FinalCoverageSeat(tonic_pc=parse_key(key)[0], compasses=close_compasses(scoring=scoring),
                             one_body=close_one_body(scoring=scoring), reach=close_body_reach(scoring=scoring))


@lru_cache(maxsize=None)
def final_drawable(
    *, mode: str, metre: tuple[int, int], subdivision: Fraction, voice_count: int, authentic_frame: bool,
    seat: FinalCoverageSeat | None = None,
) -> bool:
    """True when a running final can be drawn for this request, for every seed."""
    assert mode in _MODES, f"final_drawable: mode must be one of {sorted(_MODES)}, got {mode!r}"
    assert voice_count >= CLOSE_MIN_LINES, (
        f"final_drawable: a close needs at least {CLOSE_MIN_LINES} lines, got {voice_count}")
    assert subdivision > 0, f"final_drawable: the running note value must be positive, got {subdivision}"
    source = line_source(voice_count=voice_count, one_body=seat.one_body if seat else False)
    finals = walk_finals(source=source, mode=mode, metre=metre, subdivision=subdivision,
                         variant=0, voice_count=voice_count, authentic_frame=authentic_frame, widened=True)
    if seat is None:
        return next(finals, None) is not None
    return any(seatable_in(final=final, tonic_pc=seat.tonic_pc, compasses=seat.compasses, reach=seat.reach)
               for final in finals)
