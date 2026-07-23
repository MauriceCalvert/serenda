"""Thematic / imitation detection (spec T5 tTheme). Pure + deterministic.

The head is the opening interval string of the earliest-onset voice; a subject entry is a
restatement of that head elsewhere -- EXACT (same directed intervals, high confidence) or
CONTOUR (same up/down signs, lower confidence). Contour matching is allowed only for a
SHAPELY head (one with both an up and a down move); a bare scale/arpeggio run would
otherwise contour-match half the corpus. Detection reads the Tier-1 mel_interval streams;
role assembly (head / subject / answer) is the driver's job.
"""
from __future__ import annotations

from dataclasses import dataclass

HEAD = 5        # head = 5 intervals (6 notes)


@dataclass(frozen=True)
class Match:
    voice: str | None
    off_lo: float
    off_hi: float
    quality: str        # 'exact' | 'contour'


def head_ivs(stream: list[int | None]) -> list[int] | None:
    """The first HEAD non-None intervals of a voice, or None if the line is too short."""
    ivs = [int(v) for v in stream[:HEAD] if v is not None]
    return ivs if len(ivs) == HEAD else None


def is_shapely(head: list[int]) -> bool:
    """True if the head turns direction (both an up and a down move) -- only then is a
    contour (sign-only) match discriminating rather than matching any run."""
    signs = {_sign(v) for v in head if v != 0}
    return 1 in signs and -1 in signs


def restatements(head: list[int], voice: str | None, ivs: list[int | None],
                 offs: list[float], allow_contour: bool) -> list[Match]:
    """Every restatement of ``head`` in one voice stream (exact always; contour only when
    ``allow_contour``)."""
    out: list[Match] = []
    for i in range(len(ivs) - HEAD):
        window = ivs[i:i + HEAD]
        if any(v is None for v in window):
            continue
        q = _match(head, [int(v) for v in window])
        if q == "exact" or (q == "contour" and allow_contour):
            out.append(Match(voice, offs[i], offs[i + HEAD], q))
    return out


def _sign(x: int) -> int:
    return (x > 0) - (x < 0)


def _match(head: list[int], window: list[int]) -> str | None:
    if window == head:
        return "exact"
    if all(_sign(a) == _sign(b) for a, b in zip(head, window)):
        return "contour"
    return None
