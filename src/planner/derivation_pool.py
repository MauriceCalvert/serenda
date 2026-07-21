"""The material pool -- the derivation prelude's growing tree of ideas.

An idea is a ledger index plus its GENERATION (roots = 0, a transform of a gen-g idea
= g+1). The scheduler draws a PARENT for each new idea from the pool, weighted toward
the most-recently-added (deepest) idea so the tree DEEPENS -- E<-C, F<-D, not everything
hung off the two roots (operator ruling 2026-07-21). ``perturb`` guarantees no NEW
development idea is an exact repeat of one already emitted (accidental repetition is a
defect; a deliberate recall is a different verb and does not pass through here).

Pure/deterministic given the rng (A005). Mutable state (the idea list, the seen set) is
LOCAL to one ledger build -- a fresh Pool per piece, never shared across call boundaries.
"""
from common.domain import GestureCell
from planner.cell_transforms import drop_anchor, invert_cell, lift_rest
from rng import RngSource

# Draw weighting: deepen the current branch, sometimes branch off an interior idea,
# occasionally restart from a root (breadth). Cumulative thresholds on a [0,1) draw.
_DEEPEN_P: float = 0.6      # continue the deepest branch (the last-added idea)
_INTERIOR_P: float = 0.85   # up to here: a random non-root idea


class Pool:
    def __init__(self) -> None:
        self._ideas: list[int] = []          # idea ledger indices, in add order
        self._gen: dict[int, int] = {}       # idx -> generation
        self._seen: set[tuple[int, ...]] = set()   # emitted cell interval-signatures

    def add(self, idx: int, *, gen: int) -> int:
        self._ideas.append(idx)
        self._gen[idx] = gen
        return idx

    def gen_of(self, idx: int) -> int:
        return self._gen[idx]

    def max_gen(self) -> int:
        return max(self._gen.values()) if self._gen else 0

    def draw_parent(self, *, rng: "RngSource") -> int:
        """Draw the parent for a NEW idea, biased to deepen the tree."""
        non_root: list[int] = [i for i in self._ideas if self._gen[i] >= 1]
        r: float = rng.choice(_DRAW_TICKS) / _TICK_SCALE
        if r < _DEEPEN_P:
            return self._ideas[-1]                         # the deepest branch
        if r < _INTERIOR_P and non_root:
            return non_root[rng.randrange(len(non_root))]  # an interior idea
        return self._ideas[rng.randrange(len(self._ideas))]

    def draw_any(self, *, rng: "RngSource") -> int:
        """Draw any pool idea (for a recall -- roots included)."""
        return self._ideas[rng.randrange(len(self._ideas))]

    def perturb(self, *, cell: GestureCell, rng: "RngSource") -> GestureCell:
        """Return *cell*, or a transformed variant if its signature was already emitted
        -- so no two NEW development ideas are the exact same cell (no accidental repeat).
        Records the (possibly perturbed) signature."""
        candidate: GestureCell = cell
        for transform in (invert_cell, lift_rest, drop_anchor):
            if candidate.intervals not in self._seen:
                break
            candidate = transform(cell=candidate)
        self._seen.add(candidate.intervals)
        return candidate


# Body texture menu: ONLY the MOVING textures. The plain melody+held-support gesture is
# EXCLUDED from the body entirely -- in any common metre its strong-beat drone is a run of
# minims, and the operator's ruling (2026-07-21) is "not a minim anywhere" (BWV 926). The
# dialogue peer (an 8th-note counter-line) and the parallel-6th shadow (an 8th-grid
# companion) both keep the follower in constant motion.
_MOVING: tuple[str, ...] = ("spun_dialogue", "spun_parallel")


def churn_family(*, prev: str, rng: "RngSource") -> str:
    """The next pair's moving texture -- always dialogue or parallel, never the same twice
    running (so the follower's manner shifts), never the held-drone gesture (no minims)."""
    alt: tuple[str, ...] = tuple(f for f in _MOVING if f != prev) or _MOVING
    return alt[rng.randrange(len(alt))]


# rng.choice needs a concrete sequence; a fixed tick table gives a uniform [0,1) draw
# deterministically (no Math.random -- A005) without a float RNG method.
_TICK_SCALE: int = 100
_DRAW_TICKS: tuple[int, ...] = tuple(range(_TICK_SCALE))
