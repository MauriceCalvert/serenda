# Degree convention: 1-based (tonic=1, leading tone=7)
# Positions are ABSOLUTE diatonic in the statement gate's seat; time is in 16th CELLS.

"""The constructed line countersubject UNDER CONSTRUCTION (sg_engaging_subjects_solution.md 4.7 item 3): its fixed
note lengths and span bound, the positions the walk has placed, and each placed note's departure (what its successor
must do). Split from cs_build_walk (M008) so the walk reads as the order it tries candidates in, and this as the one
place a candidate is seated, spelled and admitted: kept within the draft's span bound (the countersubject span law,
counterpoint.span_draw, counterpoint_solver_legal_set.md sec 20) and, in the library sweep, within the re-strike cap
(R1, operator ruling 2026-09-29), then admitted by the envelope.

The re-strike cap counts with the one counter (counterpoint.line_restrikes.restrikes) over the placed POSITIONS,
recomputed at every placement and never carried as a running count, so `undo` needs no bookkeeping. Positions are
the exact count: the envelope admits an equal position only as a real repeat (cs_build_envelope._melodic, equal
MIDI) and `verify_line` replays that with the line's final spelling, so in every line the composer returns an equal
position is a re-struck MIDI note, and a new position never is (degrees plus the raised sixth and seventh hold no
enharmonic pair) -- the count the sweep gate makes of the exported levels and alteration. The final placement
counts the whole line, which is therefore within the cap. `restrike_max` is REQUIRED (L031): the library sweep passes
common.constants.LIBRARY_LINE_RESTRIKE_MAX; an imported subject's countersubjects and the compose-time inversion
counter-line pass None, which caps nothing.
"""
from fractions import Fraction

from counterpoint.cs_build_clash import FREE, Departure
from counterpoint.cs_build_rhythm import CELL
from counterpoint.span_windows import SpanWindow
from counterpoint.cs_build_envelope import admit
from counterpoint.cs_build_line import line_tones
from counterpoint.cs_build_tone import Tone
from counterpoint.line_restrikes import restrikes


class LineState:
    """A countersubject being walked against a frozen subject."""

    def __init__(self, *, subject: list[Tone], attacks: list[int], cells: list[int], key: str, metre: tuple[int, int],
                 span_windows: tuple[SpanWindow, ...], restrike_max: int | None) -> None:
        assert span_windows and all(w.bound >= 0 for w in span_windows), (
            f"a line keeps at least one span window of non-negative bound, got {span_windows}")
        assert len(attacks) == len(cells), f"{len(attacks)} attacks for {len(cells)} note lengths"
        assert restrike_max is None or restrike_max >= 0, (
            f"a re-strike cap is a non-negative note count or None, got {restrike_max}")
        self.subject, self.cells, self.key, self.metre = subject, cells, key, metre
        # Each window as [lo, hi) 16th cells and its bound; a note belongs to every window it sounds in.
        self.windows: list[tuple[Fraction, Fraction, int]] = [
            (w.start / CELL, w.end / CELL, w.bound) for w in span_windows]  # lawcheck: L028 time over the 16th cell, a same-unit coordinate conversion
        self.onsets: list[int] = attacks
        self.restrike_max: int | None = restrike_max
        self.positions: list[int] = []
        self.departures: list[Departure] = []

    def remaining(self) -> int:
        return len(self.cells) - len(self.positions)

    def _within_bounds(self, placed: list[int]) -> bool:
        """The placed line keeps every span window's bound (a whole-line draft has one window) and, when capped,
        re-strikes at most `restrike_max` notes."""
        for lo, hi, bound in self.windows:
            inside: list[int] = [p for p, on, length in zip(placed, self.onsets, self.cells)
                                 if on < hi and on + length > lo]
            if inside and max(inside) - min(inside) > bound:
                return False
        return self.restrike_max is None or restrikes(placed, None) <= self.restrike_max

    def place(self, pos: int) -> bool:
        """Seat and spell *pos* as the next note and keep it when it stays within the draft's bounds and the envelope
        admits it after the placed notes, which are re-spelled with it (a leading tone's spelling waits on its
        successor)."""
        placed: list[int] = self.positions + [pos]
        if not self._within_bounds(placed):
            return False
        tones: list[Tone] = line_tones(placed, self.cells[:len(placed)], self.key)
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
