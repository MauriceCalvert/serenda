"""Which movements the AGENT phase reads, and why it is not all of them (#0277).

The analysis engine has two halves with opposite cost curves, and treating them as one slice
is what made a big banalysis unaffordable. The deterministic mine is free per movement, so it
reads the whole slice. The per-movement agent phase is ONE AGENT PER MOVEMENT and its
profiles come back through the caller by value -- 70KB of the inventions' 154KB result, ~4.7KB
per movement, ~431KB projected at 92 -- so it reads a SAMPLE.

The default is 15 because that is where the mine itself says the return flattens. Against the
inventions' 15, the preludes' 92 -- 6.4x the movements, 8x the episode runs -- moved exactly
one span median (`D.pedal` 4 -> 2), and that one only because the inventions' estimate rested
on a single run; the other four were identical, and figure coverage was already 100% with zero
residue and could not improve. Past ~15 the per-movement spend buys precision the measurement
does not have. What DOES differ between those slices -- a denser transition graph, `D.trade`'s
ground at 32 bars against 20 -- is a genre fact about longer pieces, and it shows at 15 too.

The choice lives in PYTHON, deterministically, and that is load-bearing twice over: a
script-side pick would need the feature table handed back into the workflow by value (the
defect #0276 removed), and an agent-side pick would have a model choose the sample it is about
to analyse. `analysis.workflow_args` carries the sample into `args.json` and checks it on the
way back; this module only decides it.
"""
from __future__ import annotations

# How many movements the per-movement agent phase reads. A DEFAULT, not a law: `--sample 0`
# profiles the whole roster, and a family whose variety genuinely exceeds the sample is a
# reason to raise it. What is not negotiable is that the count reaches the result, so a
# taxonomy over 15 of 92 movements cannot be read as a taxonomy over 92.
SAMPLE_CAP = 15

# The feature fields the sample spans. All five are shares in [0, 1] -- already commensurate,
# so no scaling is applied and none is hidden.
#
# The other numeric fields are deliberately absent. `imit` is null wherever no imitation was
# measured (62 of the preludes' 92 rows), and "not measured" is not a coordinate: imputing 0
# would place every non-imitative movement at an extreme of an axis it does not lie on.
# `treb`/`bass`/`unnamed`/`ped` are counts over a 128-note window, so they measure the window
# rather than the texture. `mode` is excluded on purpose: it is real and it is nearly
# orthogonal to texture, so including it buys a sample split by major/minor instead of by
# manner -- the thing the sample exists to span.
SPAN_FIELDS: tuple[str, ...] = ("homo", "run", "axis", "bassstep", "bassleap")


def _vector(row: dict) -> tuple[float, ...]:
    """A movement's position in texture space -- the five spanning shares, in order."""
    missing = [f for f in SPAN_FIELDS if f not in row]
    assert not missing, (
        f"feature row {row.get('n')} carries no {missing} -- the spanning fields are part "
        f"of `workflow_args.PROJECT` and a row without them was written by a stale "
        f"projection. Re-run the payload leg rather than defaulting the field: a movement "
        f"seated at an invented coordinate is one the sample places wrongly.")
    return tuple(float(row[f]) for f in SPAN_FIELDS)


def _spread(chosen: list[tuple[float, ...]], point: tuple[float, ...]) -> float:
    """How far `point` lies from the nearest already-chosen movement (squared)."""
    return min(sum((a - b) ** 2 for a, b in zip(point, seat)) for seat in chosen)


def spanning_sample(feats: list[dict], cap: int) -> list[int]:
    """`cap` movements chosen to SPAN the slice's texture space, ascending.

    Greedy farthest-point traversal (Gonzalez): seed with the movement nearest the centroid
    -- the most typical piece, so the sample is anchored in the family rather than at its
    edge -- then repeatedly take whichever movement lies farthest from everything chosen so
    far. Deterministic to the last tie: the distances are exact arithmetic on the stated
    fields and every tie breaks on the movement id, so the same folder yields the same sample
    forever and no RNG reaches an analysis.

    Taking the first `cap` of the roster instead would sample CATALOGUE ORDER, which for a
    BWV slice is close to key order -- 15 preludes of one manner, reported as a taxonomy of
    the family. Spanning is the whole point: the sample is chosen so that the archetypes
    which exist have a member in it.

    `cap` of 0, or any cap the roster cannot fill, means no sampling: every movement is
    returned, and the caller reads that off the LENGTH rather than off a flag.
    """
    assert cap >= 0, f"sample cap must be >= 0 (0 = no sampling), got {cap}"
    nums = [int(row["n"]) for row in feats]
    if not cap or cap >= len(nums):
        return sorted(nums)
    points = {int(row["n"]): _vector(row) for row in feats}
    centre = tuple(sum(p[i] for p in points.values()) / len(points)
                   for i in range(len(SPAN_FIELDS)))
    chosen = [min(points, key=lambda n: (_spread([centre], points[n]), n))]
    while len(chosen) < cap:
        seats = [points[n] for n in chosen]
        rest = [n for n in nums if n not in chosen]
        chosen.append(max(rest, key=lambda n: (_spread(seats, points[n]), -n)))
    return sorted(chosen)
