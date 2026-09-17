# Degree convention: 1-based (tonic=1, leading tone=7)
# Positions are ABSOLUTE diatonic in the statement gate's seat; time is in 16th CELLS.

"""The constructed line countersubject UNDER CONSTRUCTION (sg_engaging_subjects_solution.md 4.7 item 3): its fixed
note lengths and span bound, the positions the walk has placed, and each placed note's departure (what its successor
must do). Split from cs_build_walk (M008) so the walk reads as the order it tries candidates in, and this as the one
place a candidate is seated, spelled and admitted: kept within the draft's span bound (the countersubject span law,
counterpoint.span_draw, counterpoint_solver_legal_set.md sec 20), then admitted by the envelope."""
from counterpoint.cs_build_clash import FREE, Departure
from counterpoint.cs_build_envelope import admit
from counterpoint.cs_build_line import line_tones
from counterpoint.cs_build_tone import Tone


class LineState:
    """A countersubject being walked against a frozen subject."""

    def __init__(self, *, subject: list[Tone], cells: list[int], key: str, metre: tuple[int, int],
                 span_bound: int) -> None:
        assert span_bound >= 0, f"a span bound is a non-negative step count, got {span_bound}"
        self.subject, self.cells, self.key, self.metre, self.span_bound = subject, cells, key, metre, span_bound
        self.positions: list[int] = []
        self.departures: list[Departure] = []

    def remaining(self) -> int:
        return len(self.cells) - len(self.positions)

    def place(self, pos: int) -> bool:
        """Seat and spell *pos* as the next note and keep it when it stays within the span bound and the envelope
        admits it after the placed notes, which are re-spelled with it (a leading tone's spelling waits on its
        successor)."""
        placed: list[int] = self.positions + [pos]
        if max(placed) - min(placed) > self.span_bound:
            return False
        tones: list[Tone] = line_tones(self.positions + [pos], self.cells[:len(self.positions) + 1], self.key)
        verdict: Departure | None = admit(subject=self.subject, prefix=tones[:-1], cand=tones[-1],
                                          departure=self.departures[-1] if self.departures else FREE,
                                          metre=self.metre)
        if verdict is None:
            return False
        self.positions.append(pos)
        self.departures.append(verdict)
        return True

    def place_any(self, options: list[int]) -> bool:
        """Place the first of *options* the envelope admits."""
        for pos in options:
            if self.place(pos):
                return True
        return False

    def undo(self, count: int) -> None:
        del self.positions[len(self.positions) - count:], self.departures[len(self.departures) - count:]

    def direction(self) -> int:
        """The sign of the line's last move that went somewhere (0 before any): what the next move continues or
        turns."""
        moves: list[int] = [b - a for a, b in zip(self.positions, self.positions[1:]) if b != a]
        return (moves[-1] > 0) - (moves[-1] < 0) if moves else 0
