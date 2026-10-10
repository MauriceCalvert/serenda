# Degree convention: 1-based. Duration convention: whole-note units.

"""The surface-algebra recipe -- a sub-genre's note-surface DECLARATION (surface_algebra.md S2).

A `SurfaceRecipe` names one primitive from each of the six surface families (register / rhythm /
deployment / accompaniment / voicing / grip). It is planner-level DATA (A003: rules are data), the analogue
of `GaitVariant` / `AriosoPlan` -- a declaration carried on the brief, read by the executor's
`render_surface`. It lives in the DOMAIN (not the executor `surface` package) so the brief and the
spec may carry it without a domain->executor edge (A009); `surface.surface_types` re-exports it. The
primitive NAMES are bound at dispatch (render_surface), so this type validates only structure.

The sixth family, `grip` (G3d, `docs/Tier3_Design/scarlatti_grips/design.md` S6.7), names how each part strikes
GRIP TONES with its line notes after the accompaniment: `none` (no grip, the chordless surface) or `lockstep`.
"""

from dataclasses import dataclass

_FAMILIES: tuple[str, ...] = ("register", "rhythm", "deployment", "accompaniment", "voicing", "grip")
# The grip family's chordless key: the planner draws no grip plan for it, the surface strikes no grip tone.
GRIP_NONE: str = "none"


@dataclass(frozen=True)
class SurfaceRecipe:
    """One key from each surface family (S4). Frozen (hashable) so it rides a frozen spec/brief."""
    register:      str
    rhythm:        str
    deployment:    str
    accompaniment: str
    voicing:       str
    grip:          str

    def __post_init__(self) -> None:
        for family in _FAMILIES:
            value: str = getattr(self, family)
            assert isinstance(value, str) and value, (
                f"SurfaceRecipe.{family} must be a non-empty family key; got {value!r} -- a sub-genre "
                f"picks one primitive from each family (surface_algebra.md S3)"
            )
