"""The CELL vocabulary of the toccata Adagios (docs/Tier3_Design/toccata.md S6i.3): Bach's half bars taken WHOLE -- the
top line and the bass line (each's onsets inside the half bar and its semitone steps from its head through every note
it attacks) and the INNER LINE (an inner attack an onset, chained by pitch, and its steps: S6j.5) -- mined by `tools/research/mine_toccata_adagios.py` (`cells`) into the
genre slice's `t2.yaml`.

An IDEA of the Adagio body takes one cell whole (`planner.idea_plan`). Absolutely defensive: each row by exact key-set
equality, every value by type and range, refused naming the file, the row and the key.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction

from common.artefact_gates import count, exact_keys

_KEYS: frozenset[str] = frozenset({"top_onsets", "top_steps", "bass_onsets", "bass_steps", "inner_onsets",
                                   "inner_steps", "count", "works"})
HALF: Fraction = Fraction(1, 2)             # a cell fills a half bar of 4/4 (the slice it was read in)
_FRAGMENT: int = 2                          # a fragmented line keeps its first notes
_BASS_LEAP: int = 8                         # a leap of a minor sixth or more marks a line the bass's own


@dataclass(frozen=True)
class Line:
    """One outer line of a cell: its attacks' onsets inside the half bar and its steps from its head (one an attack);
    none where the part holds its head through the half bar."""
    onsets: tuple[Fraction, ...]
    steps: tuple[int, ...]

    @property
    def lengths(self) -> tuple[Fraction, ...]:
        """Each attack's length: to the next onset, the last to the half bar's end."""
        return tuple(b - a for a, b in zip(self.onsets, self.onsets[1:] + (HALF,)))


@dataclass(frozen=True)
class CellRow:
    top: Line
    bass: Line
    inner: Line                             # the INNER LINE: an inner attack an onset, its steps (S6j.5, M2)
    count: int
    works: tuple[str, ...]
    detached: Fraction | None = None        # the upper parts' every note cut to this, then silent (S6k.6); None: held

    @property
    def rhythm(self) -> tuple[tuple[Fraction, ...], tuple[Fraction, ...]]:
        """The cell's rhythm, its two lines' onsets (S6i.2)."""
        return self.top.onsets, self.bass.onsets

    @property
    def figured(self) -> str:
        """The line that carries the figure: the busier of the two, the top on a tie."""
        return "bass" if len(self.bass.onsets) > len(self.top.onsets) else "top"

    @property
    def figure_onsets(self) -> tuple[Fraction, ...]:
        """The figured line's onsets, whichever line carries it: the rhythm an ANSWER keeps (S6j.2, a new idea)."""
        return self.bass.onsets if self.figured == "bass" else self.top.onsets

    @property
    def speed(self) -> Fraction:
        """The SPEED the ear hears (S6k.5): the figured line's commonest gap between attacks, the faster on a tie."""
        line = self.bass if self.figured == "bass" else self.top
        gaps = [b - a for a, b in zip(line.onsets, line.onsets[1:] + (HALF,))]
        return min(gaps, key=lambda g: (-gaps.count(g), g)) if gaps else HALF

    @property
    def rate(self) -> Fraction:
        """The cell's SURFACE RATE: the fastest inter-onset value over ALL its onsets, top, bass and inner (S6j.5, M4)."""
        ons = sorted(set(self.top.onsets) | set(self.bass.onsets) | set(self.inner.onsets))
        return min(b - a for a, b in zip(ons, ons[1:] + [HALF]))

    @property
    def exchanges(self) -> bool:
        """Whether its ANSWER exchanges the outer lines: not where the bass leaps a sixth or more (`answered`)."""
        return not any(abs(s) >= _BASS_LEAP for s in self.bass.steps)

    def mirrored(self) -> "CellRow":
        """The cell INVERTED in place: every line's steps negated, each line in its own part (toccata.md S6s.2)."""
        return replace(self, top=Line(self.top.onsets, tuple(-s for s in self.top.steps)),
                       bass=Line(self.bass.onsets, tuple(-s for s in self.bass.steps)),
                       inner=Line(self.inner.onsets, tuple(-s for s in self.inner.steps)))

    def answered(self, *, inverted: bool) -> "CellRow":
        """The ANSWER: the top's line in the bass and the bass's in the top, its steps negated where *inverted*; the
        inner line stays in place, negated where inverted (S6j.5, M2). A bass line that leaps a sixth or more is a BASS
        idiom (913's octave leaps), not a figure the top imitates: then each line stays in its part, inverted (S6i.4:
        handed to the top it left the hands no playable head, Dm/1003)."""
        flip = -1 if inverted else 1
        if not self.exchanges:
            return self.mirrored()
        return replace(self, top=Line(self.bass.onsets, tuple(flip * s for s in self.bass.steps)),
                       bass=Line(self.top.onsets, tuple(flip * s for s in self.top.steps)),
                       inner=Line(self.inner.onsets, tuple(flip * s for s in self.inner.steps)))

    def fragment(self) -> "CellRow":
        """Each line cut to its first notes, the last held to the half bar's end."""
        return replace(self, top=Line(self.top.onsets[:_FRAGMENT], self.top.steps[:_FRAGMENT]),
                       bass=Line(self.bass.onsets[:_FRAGMENT], self.bass.steps[:_FRAGMENT]),
                       inner=Line(self.inner.onsets[:_FRAGMENT], self.inner.steps[:_FRAGMENT]))


def _onsets(raw: object, *, source: str, empty: bool) -> tuple[Fraction, ...]:
    assert isinstance(raw, list) and (raw or empty) and all(isinstance(o, str) for o in raw), (
        f"{source}: onsets must be a list of 'n/d' strings, got {raw!r}")
    out: tuple[Fraction, ...] = tuple(Fraction(o) for o in raw)
    assert list(out) == sorted(set(out)) and all(0 <= o < HALF for o in out), (
        f"{source}: onsets {raw} must ascend strictly inside a half bar")
    return out


def _line(raw_onsets: object, raw_steps: object, *, source: str) -> Line:
    onsets = _onsets(raw_onsets, source=f"{source}.onsets", empty=True)
    assert isinstance(raw_steps, list) and len(raw_steps) == len(onsets) and all(type(s) is int for s in raw_steps), (
        f"{source}: steps must be one int of semitones an attack, got {raw_steps!r}")
    return Line(onsets=onsets, steps=tuple(raw_steps))


def cell_row(raw: object, *, source: str) -> CellRow:
    row = exact_keys(raw=raw, keys=_KEYS, source=source)
    top = _line(row["top_onsets"], row["top_steps"], source=f"{source}.top")
    bass = _line(row["bass_onsets"], row["bass_steps"], source=f"{source}.bass")
    inner = _line(row["inner_onsets"], row["inner_steps"], source=f"{source}.inner")
    assert Fraction(0) in top.onsets + bass.onsets + inner.onsets, f"{source}: no part strikes at the half bar's start"
    works = row["works"]
    assert isinstance(works, list) and works and all(isinstance(w, str) for w in works), (
        f"{source}: works must name the works the cell is read from, got {works!r}")
    n: int = count(raw=row["count"], source=f"{source}.count")
    assert n >= 1, f"{source}: a cell is written at least once, got {n}"
    return CellRow(top=top, bass=bass, inner=inner, count=n, works=tuple(works))
