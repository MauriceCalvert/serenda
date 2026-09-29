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

from common.constants import CLOSE_ROW_ACTUATOR_VOICES, CLOSE_ROW_LANDING_FRAME, CLOSE_ROWS
from common.domain import RetrievedFinal
from cadence.cadence_line_sources import LineSource
from cadence.cadence_retrieval import draw_outer_frame, outer_frame_finals
from cadence.cadence_retrieval_voices import draw_voices, voice_finals


def _frame_draw(*, voice_count: int, **request: object) -> RetrievedFinal:
    return draw_outer_frame(**request)


def _frame_finals(*, voice_count: int, **request: object) -> Iterator[RetrievedFinal]:
    return outer_frame_finals(**request)


def _voice_draw(*, authentic_frame: bool, **request: object) -> RetrievedFinal:
    return draw_voices(**request)


def _voice_finals(*, authentic_frame: bool, **request: object) -> Iterator[RetrievedFinal]:
    return voice_finals(**request, require_third=False)   # the full set: final_drawable's own tier


# row id -> (its draw, its finals walk from a seeded index)
_WALKS: dict[str, tuple[Callable[..., RetrievedFinal], Callable[..., Iterator[RetrievedFinal]]]] = {
    CLOSE_ROW_LANDING_FRAME: (_frame_draw, _frame_finals),
    CLOSE_ROW_ACTUATOR_VOICES: (_voice_draw, _voice_finals),
}
assert set(_WALKS) == set(CLOSE_ROWS), f"the walk registry names {sorted(_WALKS)}, the close rows are {CLOSE_ROWS}"


def draw_row_final(*, source: LineSource, mode: str, metre: tuple[int, int], subdivision: Fraction, variant: int,
                   voice_count: int, tonic_pc: int, compasses: tuple[tuple[int, int], ...],
                   authentic_frame: bool) -> RetrievedFinal:
    """The row's draw: the first seatable final of its seeded walk."""
    draw = _WALKS[source.row][0]
    return draw(mode=mode, metre=metre, subdivision=subdivision, variant=variant, voice_count=voice_count,
                tonic_pc=tonic_pc, compasses=compasses, authentic_frame=authentic_frame)


def walk_finals(*, source: LineSource, mode: str, metre: tuple[int, int], subdivision: Fraction, variant: int,
                voice_count: int, authentic_frame: bool) -> Iterator[RetrievedFinal]:
    """The row's finals walk from the seeded index (every appropriate, stampable, fit, landing final)."""
    walk = _WALKS[source.row][1]
    return walk(mode=mode, metre=metre, subdivision=subdivision, variant=variant, voice_count=voice_count,
                authentic_frame=authentic_frame)
