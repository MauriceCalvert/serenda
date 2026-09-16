# Degree convention: 1-based. Duration convention: whole-note units.

"""The cantabile-arioso surface plan -- carried on FigurationSpec.

Written for the `arioso` idiom, which was retired from VALID_IDIOMS 2026-09-15 (#0375) because no
live Form admitted it; the plan and its surface modules remain, dormant (#0372).

Split out of domain_plan (M008 module cap): the arioso's per-piece rhythm-class
schedule + accompaniment voicing, drawn ONCE in the periodic planner (A005) and read
by render_arioso. See docs/Tier3_Design/arioso_prelude.md.
"""

from dataclasses import dataclass

# The cantabile-arioso surface's per-bar rhythm classes (arioso_prelude.md S4.1):
# SUSTAIN holds the singing value, MELISMA sprays a short decorative burst, SIGH
# carries a strong-beat appoggiatura resolving down. A closed set so an unknown class
# is a hard error at construction (AriosoPlan).
ARIOSO_BAR_CLASSES: frozenset[str] = frozenset({"sustain", "melisma", "sigh"})


@dataclass(frozen=True)
class AriosoPlan:
    """The per-piece cantabile-arioso surface schedule, drawn ONCE in the periodic
    planner (A005: RNG in the planner) and stamped on every FigurationSpec so the
    executor stays RNG-free. Like a minuet, the arioso keeps ONE identity, so the
    schedule is shared across the body's spans, not redrawn per span.

    ``bar_class`` is one class per WHOLE-PIECE bar (indexed by the absolute bar, the
    same convention as GaitVariant.register_targets), so a span reads bar_class at
    spec.start_bar-1+i. ``voicing_rank`` selects the accompaniment triad voicing (the
    renderer maps the rank onto whatever legal chord tones the slot admits, so every
    rank yields a valid voicing -- there is no illegal draw)."""
    bar_class:    tuple[str, ...]   # per piece-bar: "sustain" | "melisma" | "sigh"
    voicing_rank: int               # rank into the accompaniment triad-voicing candidates

    def __post_init__(self) -> None:
        assert self.bar_class, (
            "AriosoPlan.bar_class must be non-empty -- the planner draws one class per "
            "piece bar; an empty schedule means the arioso draw did not run (fix the "
            "planner, not the spec)"
        )
        bad: tuple[str, ...] = tuple(c for c in self.bar_class if c not in ARIOSO_BAR_CLASSES)
        assert not bad, (
            f"AriosoPlan.bar_class values must be in {sorted(ARIOSO_BAR_CLASSES)}, got "
            f"{bad!r}; extend the class vocabulary in the rhythm renderer first"
        )
