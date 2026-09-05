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
    # Per-note SOUNDING length beside the inter-onset interval (Stage A2). A legato entry equals
    # its own duration, so the list is always full and `pop` needs no special case; `line()` emits
    # None when every entry is legato, which keeps a non-breathing canon byte-identical.
    sounding: list[Fraction]

    @classmethod
    def opening(cls, subject: WeaveLine) -> "Generator":
        return cls(list(subject.degrees), list(subject.durations), list(subject.pitch_levels),
                   list(subject.sounding if subject.sounding is not None else subject.durations))

    def line(self, name: str = "G") -> WeaveLine:
        breathes: bool = any(s != d for s, d in zip(self.sounding, self.durations))
        return WeaveLine(tuple(self.degrees), tuple(self.durations), tuple(self.pitch_levels), name,
                         tuple(self.sounding) if breathes else None)

    def total(self) -> Fraction:
        return sum(self.durations, Fraction(0))

    def append_cell(self, *, cell: WeaveLine, step: int) -> int:
        """Append `cell` with its first note `step` diatonic steps from the last; return the
        number of notes added (for backtracking via `pop`)."""
        off: int = self.pitch_levels[-1] + step
        held = cell.sounding if cell.sounding is not None else cell.durations
        for degree_pl, dur, snd in zip(cell.pitch_levels, cell.durations, held):
            abs_pl: int = off + degree_pl
            self.pitch_levels.append(abs_pl)
            self.durations.append(dur)
            self.sounding.append(snd)
            self.degrees.append(((self.degrees[0] - 1 + abs_pl) % 7) + 1)
        return len(cell.pitch_levels)

    def pop(self, count: int) -> None:
        """Undo the last `count` appended notes (the DFS backtrack)."""
        assert count <= len(self.degrees) - 1, "cannot pop the opening"
        del self.degrees[-count:]
        del self.durations[-count:]
        del self.pitch_levels[-count:]
        del self.sounding[-count:]
