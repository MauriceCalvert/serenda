# Degree convention: 1-based. Duration convention: whole-note units.

"""The growing generator line (design section 4): the composed dux material the solver
extends cell by cell. A mutable builder (it grows and backtracks during the DFS); its
`line()` is the immutable `WeaveLine` the images are minted from. Appending a cell places
its first note a diatonic `step` from the generator's last, then follows the cell's own
contour (Fortspinnung of a subject slice). Pure of I/O.
"""

from dataclasses import dataclass, field
from fractions import Fraction

from weave.weave_line import WeaveLine


# The generator is a MUTABLE builder by design -- it grows by `append_cell` and undoes by `pop`
# as the DFS explores and backtracks; freezing it would force a full copy per node. Its
# immutable snapshot for minting is `line()` (a frozen WeaveLine).
# L022-exempt
@dataclass
class Generator:
    """The dux material under construction. `pitch_levels` is the absolute octave-unwrapped
    contour (opens on 0); degrees follow it mod 7 from the opening degree."""

    degrees: list[int]
    durations: list[Fraction]
    pitch_levels: list[int]

    @classmethod
    def opening(cls, subject: WeaveLine) -> "Generator":
        return cls(list(subject.degrees), list(subject.durations), list(subject.pitch_levels))

    def line(self, name: str = "G") -> WeaveLine:
        return WeaveLine(tuple(self.degrees), tuple(self.durations), tuple(self.pitch_levels), name)

    def total(self) -> Fraction:
        return sum(self.durations, Fraction(0))

    def append_cell(self, *, cell: WeaveLine, step: int) -> int:
        """Append `cell` with its first note `step` diatonic steps from the last; return the
        number of notes added (for backtracking via `pop`)."""
        off: int = self.pitch_levels[-1] + step
        for degree_pl, dur in zip(cell.pitch_levels, cell.durations):
            abs_pl: int = off + degree_pl
            self.pitch_levels.append(abs_pl)
            self.durations.append(dur)
            self.degrees.append(((self.degrees[0] - 1 + abs_pl) % 7) + 1)
        return len(cell.pitch_levels)

    def pop(self, count: int) -> None:
        """Undo the last `count` appended notes (the DFS backtrack)."""
        assert count <= len(self.degrees) - 1, "cannot pop the opening"
        del self.degrees[-count:]
        del self.durations[-count:]
        del self.pitch_levels[-count:]
