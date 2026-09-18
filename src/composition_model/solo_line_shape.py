"""A cell SHAPE: the rhythm and the contour a line draws, free of pitch, chord and key.

`docs/Tier3_Design/cello_prelude.md` section 11, ruling R8. A shape is what the family's cell
vocabulary holds and what a new shape draws: the ONSETS of a cell in the part's currency from the
cell's start, and the PROFILE TOKEN of each interior interval -- the sign times (0 repeat, 1 step of
at most two semitones, 2 leap), exactly the figure mine's own reading. It names no pitch, no chord and
no key, which is why two preludes in different keys state the same shape and a new piece may draw one
without copying anyone's notes.

The promoted grammar writes a shape as one token, `<onset grid>|<profile>` -- `0.1.2.3|+2 +2 -2`, four
sixteenths leaping up, up, then down. This module is the only place that token is read.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

_TOKENS: tuple[int, ...] = (-2, -1, 0, 1, 2)   # the figure mine's profile alphabet
_SEPARATOR: str = "|"
_ONSET_SEPARATOR: str = "."


@dataclass(frozen=True)
class Shape:
    """One cell as the vocabulary holds it: its onsets in currency units, and its profile tokens."""
    onsets:  tuple[Fraction, ...]
    profile: tuple[int, ...]

    def __post_init__(self) -> None:
        assert self.onsets, "a shape sounds at least one note"
        assert len(self.profile) == len(self.onsets) - 1, (
            f"a shape of {len(self.onsets)} onsets has {len(self.onsets) - 1} intervals, "
            f"got {len(self.profile)}")
        assert self.onsets[0] >= 0 and all(a < b for a, b in zip(self.onsets, self.onsets[1:])), (
            f"a shape's onsets must rise from the cell's start, got {self.onsets}")
        assert all(t in _TOKENS for t in self.profile), (
            f"a shape's profile tokens must be among {_TOKENS}, got {self.profile}")

    @property
    def slots(self) -> int:
        return len(self.onsets)


def parse_shape(token: str, where: str) -> Shape:
    """One `<onset grid>|<profile>` token of the promoted vocabulary."""
    assert isinstance(token, str) and token.count(_SEPARATOR) == 1, (
        f"{where}: a shape is written '<onsets>{_SEPARATOR}<profile>', got {token!r}")
    grid, profile = token.split(_SEPARATOR)
    assert grid, f"{where}: the shape {token!r} names no onset"
    return Shape(onsets=tuple(_fraction(part, where=where, token=token)
                              for part in grid.split(_ONSET_SEPARATOR)),
                 profile=tuple(_token(part, where=where, token=token) for part in profile.split()))


def _fraction(text: str, *, where: str, token: str) -> Fraction:
    assert text and all(c.isdigit() or c == "/" for c in text), (
        f"{where}: the shape {token!r} has an onset {text!r} that is not a fraction like '5/2'")
    return Fraction(text)


def _token(text: str, *, where: str, token: str) -> int:
    assert text.lstrip("+-").isdigit(), (
        f"{where}: the shape {token!r} has a profile token {text!r} that is not a signed integer")
    found = int(text)
    assert found in _TOKENS, f"{where}: the shape {token!r} has a profile token {found} outside {_TOKENS}"
    return found
