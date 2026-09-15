"""The parameter-quote gate (S6.7).

The surface plagiarism gate (retired 2026-09-15) was a SURFACE check, and a parameter-copied
piece shares no window with its source. Its calibration gave the rule to extend one layer up: it
failed a window only when the match set covered exactly ONE witness group, because a string
recurring across independent pieces is lingua franca (`checker/interval_ngram.py`, calibrated
2026-07-09 and falsified on real output; deleted with the gate).

**A parameter value shared across the slice is generic; a parameter vector traceable to
one movement is a quote.** The mechanical form mirrors that calibration exactly.

A distance-radius test was considered and REJECTED: any radius is an uncalibrated number,
and the surface gate's own history shows a threshold invented rather than falsified is
worthless. The group-count rule needs no threshold.
"""
import random

from axis_draw.axis_artefact import MovementRow, PlannerAxes

# The L011 guard on this module's one loop. Exhaustion is made unreachable at LOAD time
# by HULL_MAX_WORK_SHARE, asserted in planner.register_frame_load, not argued away here:
# with the largest work at 0.90 of the population, P(all k=3 from it) <= 0.729 and
# P(64 consecutive failures) <= 0.729 ** 64, about 1e-9 -- so `assert False` guards a
# corrupt artefact, not a path a legal compose can take (D015).
_QUOTE_MAX_ATTEMPTS: int = 64


def quote_free_sample(*, rng: random.Random, axes: PlannerAxes,
                      k: int) -> tuple[MovementRow, ...]:
    """`k` DISTINCT movements spanning at least two witness groups.

    Grouped by WORK, not by movement: two movements of one work are one group, exactly as the
    retired surface gate's witness-group prefixes collapsed BWV 1042 and its BWV 1054
    transcription into one group.
    """
    for _attempt in range(_QUOTE_MAX_ATTEMPTS):
        rows = tuple(rng.sample(axes.movements, k))
        if len({r.work for r in rows}) >= 2:
            return rows
    counts: dict[str, int] = {}
    for row in axes.movements:
        counts[row.work] = counts.get(row.work, 0) + 1
    assert False, (
        f"{axes.slice_name}: no quote-free sample of k={k} in {_QUOTE_MAX_ATTEMPTS} "
        f"attempts; work histogram {sorted(counts.items(), key=lambda kv: -kv[1])}. "
        f"A valid artefact cannot reach here -- HULL_MAX_WORK_SHARE bounds it at load")
