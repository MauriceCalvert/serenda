"""Thematic / imitation detection (Tier 2, T5 `tTheme`). Pure + deterministic.

Ported from the retired `analysis/interpret/theme.py`, re-keyed voice -> STREAM and given the
same doubt gate as `interpret_cells`: a head or a candidate window containing a doubtful
interval is not a melodic figure, so it is skipped rather than matched.

The head is the opening interval string of the earliest-onset stream; a subject entry is a
restatement of that head elsewhere -- EXACT (same directed intervals, high confidence) or
CONTOUR (same up/down signs, lower confidence). Contour matching is allowed only for a SHAPELY
head (one with both an up and a down move); a bare scale or arpeggio run would otherwise
contour-match half the corpus. Role assembly (head / subject / answer) is the build's job.
"""
from __future__ import annotations

from dataclasses import dataclass

HEAD = 5        # head = 5 intervals (6 notes)

# THE ROLE VOCABULARY, declared once and read by the writer, by T6 and by both certify gates.
# Spelling it out again in any of those is how a domain rule drifts from the code it gates.
#
# ENTRY_ROLES are the roles that ARE a restatement of the head, so they are what "the subject is
# stated here" counts. `ritornello` is a REFINEMENT of `subject` -- a restatement that also
# re-enters at a structural seam -- and never a second row over the same span, which is what
# keeps the roles a PARTITION of the labelled spans rather than overlapping claims.
ENTRY_ROLES = frozenset({"subject", "answer", "ritornello"})
# The stream-less role. An episode is the absence of the head from the WHOLE texture, so it is a
# fact about the movement and carries no actuator (see `interpret_schema`'s tTheme comment).
MOVEMENT_ROLES = frozenset({"episode"})
THEME_ROLES = ENTRY_ROLES | MOVEMENT_ROLES | {"head", "countersubject"}

# One stream as every T5 pass reads it: (actuator, intervals, offsets, doubts), the three lists
# sharing one axis by construction. Named here rather than in the pass that builds it so the pure
# matchers can state their operand without depending on the writer that assembles it.
Stream = tuple[int, list[int | None], list[float], list[int]]


@dataclass(frozen=True)
class Match:
    actuator: int
    off_lo: float
    off_hi: float
    quality: str        # 'exact' | 'contour'


def head_ivs(intervals: list[int | None], doubts: list[int]) -> list[int] | None:
    """The stream's opening HEAD intervals, or None if it does not supply that many cleanly.

    Unlike the retired version this does not SKIP a None to reach the length: a head is a
    contiguous figure, so a stream whose opening is interrupted (by a line end or by a chord
    partner) has no head rather than a head assembled across the interruption. The old
    `[v for v in stream[:HEAD] if v is not None]` silently spliced over it.
    """
    if len(intervals) < HEAD:
        return None
    window = intervals[:HEAD]
    if any(v is None for v in window) or any(doubts[:HEAD]):
        return None
    return [int(v) for v in window]


def is_shapely(head: list[int]) -> bool:
    """True if the head turns direction (both an up and a down move) -- only then is a contour
    (sign-only) match discriminating rather than matching any run."""
    signs = {_sign(v) for v in head if v != 0}
    return 1 in signs and -1 in signs


def restatements(head: list[int], actuator: int, intervals: list[int | None],
                 offsets: list[float], doubts: list[int],
                 allow_contour: bool) -> list[Match]:
    """Every restatement of ``head`` in one stream (exact always; contour only when
    ``allow_contour``). Windows containing a None or a doubtful interval are skipped."""
    out: list[Match] = []
    for i in range(len(intervals) - HEAD):
        window = intervals[i:i + HEAD]
        if any(v is None for v in window) or any(doubts[i:i + HEAD]):
            continue
        quality = _match(head, [int(v) for v in window])
        if quality == "exact" or (quality == "contour" and allow_contour):
            out.append(Match(actuator, offsets[i], offsets[i + HEAD], quality))
    return out


def _sign(x: int) -> int:
    return (x > 0) - (x < 0)


def _match(head: list[int], window: list[int]) -> str | None:
    if window == head:
        return "exact"
    if all(_sign(a) == _sign(b) for a, b in zip(head, window)):
        return "contour"
    return None
