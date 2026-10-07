"""The WALK each close line-source row names (prelude_voices.md S4.9; S10 C15, split from
`cadence_line_sources` at C16 so the rows can be read below the walks).

The landing frame is `cadence_retrieval.draw_outer_frame` over `outer_frame_finals`; the actuator voices
`cadence_retrieval_voices.draw_voices` over `voice_finals` (its `require_third=False` tier -- the full set,
`final_drawable`'s own). The registry names exactly `common.constants.CLOSE_ROWS`, refused at import
otherwise, and each walk stamps its row on the finals it yields (`RetrievedFinal.line_source`).

Every request carries the Form's `authentic_frame` (`CompositionModel.final_frame_authentic`). Only the
landing frame reads it: the actuator voices keep Bach's inner voices, and the frame's gate guards
against exactly their loss (`finals_clausula`).
"""
from collections.abc import Callable, Iterator
from fractions import Fraction
from functools import partial
from itertools import islice

from common.constants import (CADENCE_NATIVE_VARIETY_MIN, CLOSE_ROW_ACTUATOR_VOICES, CLOSE_ROW_KEYBOARD_VOICES,
                              CLOSE_ROW_LANDING_FRAME, CLOSE_ROWS)
from common.domain import RetrievedFinal
from cadence.cadence_line_sources import LineSource
from playability.playability_reach_model import InstrumentReach
from cadence.cadence_retrieval import draw_outer_frame, outer_frame_finals, seatable_in
from cadence.cadence_retrieval_voices import draw_voices, voice_finals


def _frame_draw(*, voice_count: int, reach: object, **request: object) -> RetrievedFinal:
    return draw_outer_frame(**request)


def _frame_finals(*, voice_count: int, **request: object) -> Iterator[RetrievedFinal]:
    return outer_frame_finals(**request)


def _voice_draw(*, row: str, authentic_frame: bool, **request: object) -> RetrievedFinal:
    return draw_voices(**request, row=row)


def _voice_finals(*, row: str, authentic_frame: bool, **request: object) -> Iterator[RetrievedFinal]:
    return voice_finals(**request, require_third=False, row=row)   # the full set: final_drawable's own tier


# row id -> (its draw, its finals walk from a seeded index). The keyboard voices are the actuator voices' walk,
# stamped with their own row so the seat and the floor walk read it (toccata.md S6g).
_WALKS: dict[str, tuple[Callable[..., RetrievedFinal], Callable[..., Iterator[RetrievedFinal]]]] = {
    CLOSE_ROW_LANDING_FRAME: (_frame_draw, _frame_finals),
    CLOSE_ROW_ACTUATOR_VOICES: (partial(_voice_draw, row=CLOSE_ROW_ACTUATOR_VOICES),
                                partial(_voice_finals, row=CLOSE_ROW_ACTUATOR_VOICES)),
    CLOSE_ROW_KEYBOARD_VOICES: (partial(_voice_draw, row=CLOSE_ROW_KEYBOARD_VOICES),
                                partial(_voice_finals, row=CLOSE_ROW_KEYBOARD_VOICES)),
}
assert set(_WALKS) == set(CLOSE_ROWS), f"the walk registry names {sorted(_WALKS)}, the close rows are {CLOSE_ROWS}"


def widens(*, source: LineSource, mode: str, metre: tuple[int, int], subdivision: Fraction, voice_count: int,
           tonic_pc: int, compasses: tuple[tuple[int, int], ...], authentic_frame: bool,
           reach: InstrumentReach | None = None) -> bool:
    """Whether this request's walk reads the WIDENED vocabulary (his ruling (a1), narrowed 2026-10-02 night): its walk
    over the natives admits fewer than CADENCE_NATIVE_VARIETY_MIN finals seatable for this key and compass, so it
    cannot vary its close across seeds. A request whose natives can vary draws exactly as before the widening -- the
    re-barred closes never displace a native that seats (Bob refused that displacement on praeludium G/3 and prelude
    Bb/15). The draw and every later re-walk of the same draw (`planner.cadence_final_draw`'s floor walk) ask this
    once, so they walk the same vocabulary."""
    natives = walk_finals(source=source, mode=mode, metre=metre, subdivision=subdivision, variant=0,
                          voice_count=voice_count, authentic_frame=authentic_frame, widened=False)
    seatable = (f for f in natives if seatable_in(final=f, tonic_pc=tonic_pc, compasses=compasses, reach=reach))
    return sum(1 for _f in islice(seatable, CADENCE_NATIVE_VARIETY_MIN)) < CADENCE_NATIVE_VARIETY_MIN


def draw_row_final(*, source: LineSource, mode: str, metre: tuple[int, int], subdivision: Fraction, variant: int,
                   voice_count: int, tonic_pc: int, compasses: tuple[tuple[int, int], ...],
                   authentic_frame: bool, reach: InstrumentReach | None = None) -> RetrievedFinal:
    """The row's draw: the first seatable final of its seeded walk -- for a one-body row also holdable by its hands
    (*reach*, toccata.md S6g.1) -- over the vocabulary `widens` chooses."""
    draw = _WALKS[source.row][0]
    request: dict = dict(mode=mode, metre=metre, subdivision=subdivision, voice_count=voice_count,
                         tonic_pc=tonic_pc, compasses=compasses, authentic_frame=authentic_frame, reach=reach)
    return draw(**request, variant=variant, widened=widens(source=source, **request))


def walk_finals(*, source: LineSource, mode: str, metre: tuple[int, int], subdivision: Fraction, variant: int,
                voice_count: int, authentic_frame: bool, widened: bool) -> Iterator[RetrievedFinal]:
    """The row's finals walk from the seeded index (every appropriate, stampable, fit, landing final), over the natives
    or the *widened* vocabulary."""
    walk = _WALKS[source.row][1]
    return walk(mode=mode, metre=metre, subdivision=subdivision, variant=variant, voice_count=voice_count,
                authentic_frame=authentic_frame, widened=widened)
