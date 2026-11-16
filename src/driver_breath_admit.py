"""The wind breaths' ADMISSION (``playability.breath``'s *admits* predicate; L030 certify what you deploy,
plan_execute.md S7.3.3): a breath's early release is taken only where it adds no checker ERROR.

Read on the clip's WINDOW (``weave.weave_rest_window.clip_window``, the rest pass's: every part's notes within two
bars of the clipped note's span, and each one's contiguous neighbours), the standing window against the clipped one,
by the piece checker with the final gate's own pair input, compass, spans and open strings (``driver_pipeline.
_gate_and_score``), hard by the checker's own verdict (``checker.fault_cost.hard``). A breath moves no pitch, so the
grid's chord kinds cannot change and the grid is not read; a window is no span-rendered piece, so the span-boundary
check is off. Measured: sinfonia D/1016 bar 7, where both flutes' breaths parted a struck 2nd from its stepwise
resolution, an ERROR the final gate then reported though every weave gate had kept it out.
"""
from collections.abc import Callable
from fractions import Fraction

from checker.fault_cost import hard
from checker.pair_scope import formation_scope
from checker.piece_checker import check_piece
from checker.piece_checker_faults import PieceSpan
from common.domain import Note, Scoring
from weave.weave_rest_window import clip_window


def breath_admits(*, scoring: Scoring, metre: tuple[int, int], spans: list[PieceSpan],
                  retrieved: tuple[tuple[Fraction, Fraction], ...]) -> Callable[[list[Note], Note, Note], bool]:
    """The predicate ``apply_breaths`` reads (module docstring): (the stream, a note, its release) -> admitted."""
    bar: Fraction = Fraction(metre[0], metre[1])
    pairs = formation_scope(scoring.formation)
    compass = scoring.voice_compass()
    strings = scoring.voice_open_strings()

    def errors(notes: list[Note]) -> frozenset[tuple]:
        found = check_piece(notes=sorted(notes, key=lambda n: (n.onset, n.voice, n.pitch)), metre=metre, spans=spans,
                            voice_ranges=compass, retrieved_spans=retrieved, check_span_boundary=False,
                            open_strings=strings, pairs=pairs)
        return frozenset((f.kind, f.onset, tuple(f.voices)) for f in hard(found))

    def admits(stream: list[Note], old: Note, new: Note) -> bool:
        assert any(n is old for n in stream), f"the breath releases a note the stream does not hold: {old}"
        window: list[Note] = clip_window(stream, (old.onset, old.onset + old.duration), bar)
        return not errors([new if n is old else n for n in window]) - errors(window)

    return admits
