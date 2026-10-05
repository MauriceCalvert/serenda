# Degree convention: 1-based (tonic=1, leading tone=7)
# Positions are ABSOLUTE diatonic in the statement gate's seat; time is in 16th CELLS.

"""The WALK that places the constructed line countersubject's pitches (sg_engaging_subjects_solution.md 4.7 item
3), beat by beat, left to right, over a rhythm already drawn.

Every move is a NOTE move. The move into a beat's first note is drawn from the previous note by the mine's note
motion (`note_moves`: repeat / step / leap, a leap's size from `leap_sizes`), its direction continuing or turning
the line's last move by `note_turns`, all candidates tried in one drawn order. Bach's moves into a beat and inside a
beat share one motion mix (P1: 75% steps either way), so no separate beat-line draw is made: the beat line is what
the notes make, and the mine's `skeleton_moves` / `skeleton_turns` are what it is CHECKED against. (A first design
drew the beat line independently of the figures between its tones; the moves into a beat then had to close whatever
gap the figure left, and came out 30% steps and 57% leaps -- the hard stop recorded in 4.7.) The beat's further notes
follow its figure operation (cs_build_figure), the drawn direction first, its mirror second. The line's last note is a
note move like any other, its targets limited to the chord tones of the final slot. The first note of the line lies
in the gate's countersubject octave, ordered by the mine's strong-beat attack verticals. Every candidate keeps the
draft's span bound and, in the library sweep, the re-strike cap (R1, operator ruling 2026-09-29; *restrike_max*,
None elsewhere), and passes the envelope (cs_build_state.LineState.place) or the next is tried; a beat with no
admissible candidate fails the draft, and the composer draws again. A refused candidate is passed over in the order
already drawn, so the cap adds no draw of its own.
"""
import random

from counterpoint.cs_build_draw import ranked
from counterpoint.cs_build_tone import Tone
from counterpoint.cs_build_figure import figure_moves
from counterpoint.cs_build_line import CS_SEAT, degree_of, line_tones
from counterpoint.cs_build_rhythm import CsBeat
from counterpoint.cs_build_state import LineState
from counterpoint.cs_build_table import BEAT_SLOTS, CsFigureTable
from counterpoint.span_windows import SpanWindow

_VERTICAL_GROUP: dict[int, str] = {0: "unison-octave", 3: "third", 4: "third", 8: "sixth", 9: "sixth", 7: "fifth",
                                   5: "fourth", 6: "tritone", 1: "second-seventh", 2: "second-seventh",
                                   10: "second-seventh", 11: "second-seventh"}


def _sign(x: int) -> int:
    return (x > 0) - (x < 0)


def _move_weights(*, prev: int, direction: int, table: CsFigureTable) -> dict[int, float]:
    """Every position one note move from *prev* can reach, weighted by the mine's note motion and turns."""
    moves: dict[str, int] = table.note_moves
    total: int = sum(moves.values())
    leap_total: int = sum(table.leap_sizes.values())
    turn_total: int = sum(table.note_turns.values())
    sizes: dict[int, float] = {1: moves["step"] / total} | {
        size: moves["leap"] / total * n / leap_total for size, n in table.leap_sizes.items()}
    weights: dict[int, float] = {prev: moves["repeat"] / total}
    for size, weight in sizes.items():
        for sign in (1, -1):
            bias: float = 0.5 if direction == 0 else table.note_turns[
                "continue" if sign == direction else "turn"] / turn_total
            weights[prev + sign * size] = weights.get(prev + sign * size, 0.0) + weight * bias
    return weights


def _next_candidates(*, line: LineState, arrival_degrees: frozenset[int], table: CsFigureTable,
                     rng: random.Random) -> list[int]:
    """The next note's positions in a drawn order. The line's last note ARRIVES: it moves onto a chord tone of the
    final slot, never re-strikes the note before it (from a chord tone every step leaves the chord, so the arrival
    filter alone handed the mine's small repeat weight half the close -- 4.7's third hard stop)."""
    prev: int = line.positions[-1]
    weights: dict[int, float] = _move_weights(prev=prev, direction=line.direction(), table=table)
    if line.remaining() == 1:
        weights = {pos: w for pos, w in weights.items() if degree_of(pos) in arrival_degrees and pos != prev}
    return ranked(rng, weights)


def _first_candidates(*, line: LineState, arrival_degrees: frozenset[int], table: CsFigureTable,
                      rng: random.Random) -> list[int]:
    if line.positions:
        return _next_candidates(line=line, arrival_degrees=arrival_degrees, table=table, rng=rng)
    opening: Tone = line.subject[0]
    weights: dict[int, float] = {pos: table.strong_attack_verticals[_VERTICAL_GROUP[
        (opening.midi - line_tones([pos], line.cells[:1], line.key)[0].midi) % 12]]  # lawcheck: L028 pitch interval class (an identity)
        for pos in CS_SEAT}
    order: list[int] = ranked(rng, weights)
    return [p for p in order if degree_of(p) in arrival_degrees] if line.remaining() == 1 else order


def _place_figure(*, line: LineState, moves: tuple[int, ...], arrival_degrees: frozenset[int],
                  table: CsFigureTable, rng: random.Random) -> bool:
    for placed, move in enumerate(moves):
        options: list[int] = (_next_candidates(line=line, arrival_degrees=arrival_degrees, table=table, rng=rng)
                              if line.remaining() == 1 else [line.positions[-1] + move])
        if not line.place_any(options):
            line.undo(placed)
            return False
    return True


def _place_beat(*, line: LineState, struck: CsBeat, arrival_degrees: frozenset[int], table: CsFigureTable,
                rng: random.Random) -> bool:
    for first in _first_candidates(line=line, arrival_degrees=arrival_degrees, table=table, rng=rng):
        if not line.place(first):
            continue
        incoming: int = _sign(first - line.positions[-2]) if len(line.positions) > 1 else 0
        for moves in figure_moves(figure=struck.figure, attacks=len(struck.onsets), incoming=incoming,
                                  table=table, rng=rng):
            if _place_figure(line=line, moves=moves, arrival_degrees=arrival_degrees, table=table, rng=rng):
                return True
        line.undo(1)
    return False


def walk(*, subject: list[Tone], beats: list[CsBeat], key: str, metre: tuple[int, int],
         arrival_degrees: frozenset[int], table: CsFigureTable, span_windows: tuple[SpanWindow, ...],
         restrike_max: int | None,
         rng: random.Random) -> tuple[list[int], list[int]] | None:
    """The countersubject's positions and note lengths (cells) over *beats*, keeping every one of *span_windows*
    (`counterpoint.span_windows`) and at most *restrike_max* re-strikes (None: uncapped), or None when a beat admits
    nothing."""
    attacks: list[int] = [onset for beat in beats for onset in beat.onsets]
    total: int = len(beats) * BEAT_SLOTS
    cells: list[int] = [b - a for a, b in zip(attacks, attacks[1:])] + [total - attacks[-1]]
    line: LineState = LineState(subject=subject, attacks=attacks, cells=cells, key=key, metre=metre,
                                span_windows=span_windows, restrike_max=restrike_max)
    for beat in beats:
        if beat.onsets and not _place_beat(line=line, struck=beat, arrival_degrees=arrival_degrees, table=table,
                                           rng=rng):
            return None
    return line.positions, cells
