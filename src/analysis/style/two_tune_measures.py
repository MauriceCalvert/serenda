"""The STYLE SCORECARD's two-tune measures (docs/Tier3_Design/scarlatti_two_tunes.md S7, T1): how much of a piece's
upper staff the ear hears as two interleaved tunes, by one definition for a Scarlatti sonata and for one of ours
(`two_tune_runs` + `two_tune_topics`, read from the notes alone like `style_metrics`).

- `two-tune topics`: the qualifying topics in the upper staff;
- `two-tune bar share`: the share of the piece's bars holding a note of one;
- `longest two-tune topic`: the most notes one holds (0 when none qualifies).
"""
from __future__ import annotations

from analysis.pattern.pattern_points import UPPER, Onset
from analysis.style.two_tune_runs import WHOLE, zigzag_runs
from analysis.style.two_tune_topics import Topic, pieces, topics


def upper_topics(found: tuple[Onset, ...], *, num: int, den: int) -> tuple[Topic, ...]:
    """The upper staff's two-tune topics, qualifying or not."""
    line: list[Onset] = [o for o in found if o.staff == UPPER]
    return topics(pieces(line, zigzag_runs(line)), bar_ticks=WHOLE * num // den)


def two_tune_measures(found: tuple[Onset, ...], *, num: int, den: int) -> dict[str, float]:
    good: list[Topic] = [t for t in upper_topics(found, num=num, den=den) if t.qualifies]
    bars: set[int] = {o.bar for t in good for p in t.pieces for o in p.notes}
    total: int = max(o.bar for o in found) - min(o.bar for o in found) + 1
    return {"two-tune topics": float(len(good)), "two-tune bar share": len(bars) / total,
            "longest two-tune topic": float(max((t.notes for t in good), default=0))}
