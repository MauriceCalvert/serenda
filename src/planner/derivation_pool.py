"""The material pool -- the derivation prelude's growing tree of ideas.

An idea is a ledger index plus its GENERATION (roots = 0, a transform of a gen-g idea
= g+1). The scheduler draws a PARENT for each new idea from the pool, weighted toward
the most-recently-added (deepest) idea so the tree DEEPENS -- E<-C, F<-D, not everything
hung off the two roots (operator ruling 2026-07-21). ``perturb`` guarantees no NEW
development idea is an exact repeat of one already emitted (accidental repetition is a
defect; a deliberate recall is a different figure and does not pass through here).

Pure/deterministic given the rng (A005). Mutable state (the idea list, the seen set) is
LOCAL to one ledger build -- a fresh Pool per piece, never shared across call boundaries.
"""
from common.constants import FIGURATION_LEAD_SOPRANO, FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_PARALLEL
from common.domain import GestureCell
from planner.cell_transforms import (
    can_subdivide,
    drop_anchor,
    invert_cell,
    lift_rest,
    ornament_cell,
    step_run,
    subdivide_cell,
)
from planner.material_ledger import LedgerEntry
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
_DIALOGUE: str = FIGURE_FAMILY_DIALOGUE
_PARALLEL: str = FIGURE_FAMILY_PARALLEL
_MOVING: tuple[str, ...] = (_DIALOGUE, _PARALLEL)

# The parallel-6th shadow is a HIGHLIGHT, not a co-default. The old strict dialogue/parallel
# alternation ran parallel ~half the piece -- a wall -- and the operator's ear (2026-07-21)
# is that "the parallel-fifth/sixth sequence is fine in short doses but very overused";
# its corpus role is a pre-cadential / sequence highlight, not a texture the body sits in.
# Drawing parallel with this probability while forbidding an immediate repeat settles the
# steady-state parallel share near ~20% (p / (1 + p)) with every parallel patch a brief
# highlight bordered by dialogue.
_PARALLEL_HIGHLIGHT_P: float = 0.25


def churn_family(*, prev: str, rng: "RngSource") -> str:
    """The next pair's moving texture. Dialogue is the default counter-line; the parallel-6th
    shadow is an OCCASIONAL highlight -- drawn ~1/4 of the time and NEVER twice running, so it
    punctuates rather than walls (operator 2026-07-21). Never the held-drone gesture (no
    minims)."""
    if prev == _PARALLEL:                                  # a highlight never repeats: no wall
        return _DIALOGUE
    draw: float = rng.choice(_DRAW_TICKS) / _TICK_SCALE
    return _PARALLEL if draw < _PARALLEL_HIGHLIGHT_P else _DIALOGUE


# rng.choice needs a concrete sequence; a fixed tick table gives a uniform [0,1) draw
# deterministically (no Math.random -- A005) without a float RNG method.
_TICK_SCALE: int = 100
_DRAW_TICKS: tuple[int, ...] = tuple(range(_TICK_SCALE))


def new_idea_cell(*, parent: GestureCell, rng: "RngSource") -> tuple[str, GestureCell]:
    """A NEW idea DERIVED from a pool parent -- a related-but-distinct transform (the figure names the
    relationship the trace reports). Rhythm-enriching subdivision when the parent supports it (mined: 16th
    passing motion, never dotted). Moved here from derivation_scheduler (M008, S1.0 C6b)."""
    figures: list[tuple[str, GestureCell]] = [
        ("invert", invert_cell(cell=parent)),
        ("lift", lift_rest(cell=parent)),
        ("drop", drop_anchor(cell=parent)),
        ("run", step_run(cell=parent, direction=-1)),
        ("ornament", ornament_cell(cell=parent)),
    ]
    if can_subdivide(cell=parent):
        figures.append(("subdivide", subdivide_cell(cell=parent, direction=rng.choice((-1, 1)))))
    return rng.choice(figures)


class LedgerDraft:
    """The derivation ledger under construction and its live material pool -- LOCAL to one build (A005),
    mutable like the Pool it carries, so a plain class and not a (frozen) dataclass."""

    def __init__(self) -> None:
        self.entries: list[LedgerEntry] = []
        self.pool: Pool = Pool()

    def put(self, *, figure: str, source: int | None, cell: GestureCell, degree: int,
            family: str = FIGURE_FAMILY_DIALOGUE, anchor: int | None = None) -> int:
        """Append the next bar's entry; its ledger index."""
        self.entries.append(LedgerEntry(
            bar=len(self.entries) + 1, figure=figure, source=source, cell=cell,
            family=family, lead_role=FIGURATION_LEAD_SOPRANO, degree=degree, anchor=anchor,
        ))
        return len(self.entries) - 1
