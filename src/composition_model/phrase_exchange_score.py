"""The executor's running SCORE (`docs/Tier3_Design/intrada/_readme.md` S6.1): every part's notes so far, which part
may still tie its last note on, and the per-part registers the window writer reads. Mutable by design -- the
executor is the imperative shell over the pure plan (A008) -- and private to one piece's write."""
from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction

from common.domain import Scoring
from common.section_parts import SectionParts

Note = tuple[Fraction, Fraction, int]


@dataclass  # L022-exempt: the executor's running score, appended and tied on window by window, private to one write
class Score:
    roles: dict[str, int]                           # role -> part
    compass: dict[int, tuple[int, int]]             # part -> sounding low, high
    pitch_sets: dict[int, frozenset[int]] = field(default_factory=dict)
    lines: dict[int, list[list]] = field(default_factory=dict)     # part -> [[onset, duration, pitch], ...]
    open: dict[int, bool] = field(default_factory=dict)            # part -> its last note may be tied on

    def last(self, part: int) -> int | None:
        line = self.lines.get(part)
        return line[-1][2] if line else None

    def centre(self, part: int) -> int:
        """The part's home register: the middle of its compass, the foundation's lower third (it is the bass)."""
        low, high = self.compass[part]
        return low + (high - low) // 3 if part == self.roles["foundation"] else (low + high) // 2

    def band(self, part: int) -> tuple[int, int]:
        """Where the part writes: its compass, the foundation's lower two thirds (it stays under the upper parts)."""
        low, high = self.compass[part]
        return (low, low + (high - low) * 2 // 3) if part == self.roles["foundation"] else (low, high)

    def sounding(self, part: int, t: Fraction) -> int | None:
        for onset, length, pitch in reversed(self.lines.get(part, [])):
            if onset <= t < onset + length:
                return pitch
        return None

    def extend(self, part: int, *, at: Fraction, length: Fraction, pitch: int) -> bool:
        """Tie the part's last note on through [at, at + length) if it is *pitch* and ends at *at*."""
        line = self.lines.get(part)
        if not (line and self.open.get(part) and line[-1][2] == pitch and line[-1][0] + line[-1][1] == at):
            return False
        line[-1][1] += length
        return True

    def add(self, part: int, note: Note) -> None:
        line = self.lines.setdefault(part, [])
        assert not line or line[-1][0] + line[-1][1] <= note[0], f"part {part}: a note at {note[0]} overlaps its last"
        line.append(list(note))
        self.open[part] = True

    def silence(self, part: int) -> None:
        self.open[part] = False

    def cut(self, *, at: Fraction) -> None:
        """Every part breaks off at *at* (the pause departure): a sounding note ends there and nothing ties over."""
        for part, line in self.lines.items():
            line[:] = [n for n in line if n[0] < at]
            if line and line[-1][0] + line[-1][1] > at:
                line[-1][1] = at - line[-1][0]
            self.open[part] = False

    def frozen(self) -> dict[int, tuple[Note, ...]]:
        return {part: tuple((o, d, p) for o, d, p in line) for part, line in self.lines.items() if line}


def new_score(*, scoring: Scoring, parts: SectionParts) -> Score:
    inner_roles = ("middle", "lower")
    assert len(parts.inner) <= len(inner_roles), "phrase exchange supports up to two inner parts"
    roles = {"upper": parts.lead, "foundation": parts.foundation, **dict(zip(inner_roles, parts.inner))}
    compass = {p: (i.sounding_low, i.sounding_high) for p, i in scoring.assignments.items()}
    pitch_sets = {p: allowed for p, i in scoring.assignments.items() if (allowed := i.playable_pitches()) is not None}
    return Score(roles=roles, compass=compass, pitch_sets=pitch_sets)
