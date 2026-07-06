"""Parse a Scala ``.scl`` scale file into a list of cents (one per degree).

The Scala format (http://www.huygens-fokker.org/scala/scl_format.html): lines
beginning with ``!`` are comments; the first non-comment line is a free-text
description (which may be absent, as in ``werck3.scl`` where the description
sits in the comment block); the next non-comment line is the note count ``N``;
then ``N`` pitch lines follow. Each pitch is EITHER cents (the line contains a
``.``) OR a ratio (``a/b``, or a bare integer meaning ``n/1``). The implicit
first degree is ``1/1`` (0 cents) and is NOT listed; the listed degrees are the
intervals above it, the last being the octave ``2/1`` (1200 cents).

This module is pure and deterministic (A005/A008). It is defensive: a malformed
file throws with a message that names the offending line, never a silent
fallback (fallback-is-a-sin).
"""

import math
from pathlib import Path

# The listed octave degree, in cents. The last degree of a 12-note scale must
# equal this (2/1); a scale that does not close at the octave is malformed.
_OCTAVE_CENTS: float = 1200.0
_OCTAVE_TOLERANCE_CENTS: float = 0.5  # 888.26999-style rounding is well inside


def _is_int_token(token: str) -> bool:
    return token.lstrip("+-").isdigit()


def _degree_cents(token: str) -> float:
    """One Scala pitch line -> cents above 1/1. Cents iff the token holds a
    ``.``; otherwise a ratio (``a/b`` or a bare integer ``n`` = ``n/1``)."""
    if "." in token:
        return float(token)
    if "/" in token:
        parts: list[str] = token.split("/")
        assert len(parts) == 2 and all(_is_int_token(p) for p in parts), (
            f"malformed Scala ratio {token!r}: expected 'a/b' with integers"
        )
        num, den = int(parts[0]), int(parts[1])
        assert num > 0 and den > 0, f"Scala ratio {token!r} must be positive"
        return _OCTAVE_CENTS * math.log2(num / den)
    assert _is_int_token(token) and int(token) > 0, (
        f"malformed Scala pitch {token!r}: expected cents 'x.y', a ratio "
        f"'a/b', or a positive integer"
    )
    return _OCTAVE_CENTS * math.log2(int(token))


def parse_scala(path: Path) -> list[float]:
    """Return the scale's degree cents (length ``N``, the last being 1200).

    Degrees are the intervals above the implicit ``1/1``; the returned list
    excludes that 0-cent tonic and ends at the octave."""
    assert path.exists(), f"Scala file not found: {path}"
    raw: list[str] = path.read_text(encoding="utf-8").splitlines()
    # A Scala pitch line may carry a trailing comment / label after the value;
    # keep only the first whitespace-delimited token. Drop comment/blank lines.
    data: list[str] = []
    for line in raw:
        stripped: str = line.strip()
        if not stripped or stripped.startswith("!"):
            continue
        data.append(stripped.split()[0])
    assert data, f"Scala file {path} has no data lines"

    # Optional description line: present iff the first data token is not the
    # integer note-count (werck3.scl carries the description in comments, so its
    # first data token IS the count).
    idx: int = 0 if _is_int_token(data[0]) else 1
    assert idx < len(data) and _is_int_token(data[idx]), (
        f"Scala file {path}: expected an integer note count, got {data[idx]!r}"
    )
    count: int = int(data[idx])
    pitches: list[str] = data[idx + 1:]
    assert len(pitches) == count, (
        f"Scala file {path}: header declares {count} notes but {len(pitches)} "
        f"pitch lines follow"
    )
    cents: list[float] = [_degree_cents(tok) for tok in pitches]
    assert abs(cents[-1] - _OCTAVE_CENTS) <= _OCTAVE_TOLERANCE_CENTS, (
        f"Scala file {path}: the last degree is {cents[-1]:.3f} cents, not the "
        f"octave (1200); a non-octave-repeating scale is unsupported here"
    )
    return cents
