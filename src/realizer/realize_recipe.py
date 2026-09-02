"""The enriched mined figure recipe (recipe_driven_realizer.md S4.2).

`MinedFigureRecipe` carries the figure's realise params ALONGSIDE the untouched
`device_schedule.device_schedule_recipe_types.FigureRecipe` (name, realize) -- one source of truth per path
(P4). The realizer-loader (`realize_recipe_load`) fills it from TWO sources after #0293: the
mined `currency` (+ restated `currency_censored`) and provenance `evidence` come from the per-slice
overlay; the SHAPE (notes_per_run, contour, direction, axis_interval) is AUTHORED in
base_recipes.yaml -- pinned by the classifier's constants, it carries no slice signal, so it is a
characteristic of the primitive, not a measurement. All frozen (L022); the primitive-binding check
is `realize_figure`'s job (A009: this module knows no dispatch table), so `__post_init__` validates
only structure.
"""
from __future__ import annotations

from dataclasses import dataclass

from realizer.realize_dist import Dist


@dataclass(frozen=True)
class RecipeEvidence:
    """Provenance counts (trace/honesty only -- NOT a free mined param, never a selector)."""
    cells: int
    pieces: int
    runs: int
    notes: int
    maj: int
    min: int
    chordtone_pct: int


@dataclass(frozen=True)
class MinedFigureRecipe:
    name: str
    realize: str                        # a figure-ISA primitive (bound in realize_table._REALIZERS)
    notes_per_run: tuple[int, int]      # [lo, hi]; (0, 0) for state_subject / suspend
    currency: "Dist | None"             # FREE mined note-value mix; None when censored-only
    currency_censored: "Dist | None"    # predicate-restated durations; None otherwise
    contour: "Dist | None"              # broken_chord only ('arch'/'up'/'down')
    direction: "Dist | None"            # scale only ('up'/'down')
    axis_interval: "Dist | None"        # oscillate family only (keys = SEMITONES)
    evidence: RecipeEvidence

    def __post_init__(self) -> None:
        assert self.realize, f"figure {self.name!r} has an empty realize primitive"
        lo, hi = self.notes_per_run
        assert 0 <= lo <= hi, (
            f"figure {self.name!r} notes_per_run must be 0 <= lo <= hi; got {self.notes_per_run!r}"
        )
        # A param-less recipe (a figure the mine omitted) is legitimate -- the loader must never
        # silently drop a scheduled figure (S4.3). A shape figure that reaches a note-maker without a
        # note-value source fails loud THERE (note_denoms below, L021 at use), not at construction:
        # state_subject never calls note_denoms (it delegates to render_spun_span), so a param-less
        # subject is fine, and a param-less shape figure only errors if it is actually asked to realize.

    def note_denoms(self) -> Dist:
        """The note-value distribution to resolve grains from: the FREE `currency` if mined,
        else the predicate-restated `currency_censored`. Asserts one is present (never call
        this on state_subject, which delegates its rhythm to the drawn cell)."""
        denoms = self.currency if self.currency is not None else self.currency_censored
        assert denoms is not None, (
            f"figure {self.name!r} ({self.realize}) has no note-value distribution; it should not "
            f"reach a note-making realizer (state_subject delegates to render_spun_span)"
        )
        return denoms
