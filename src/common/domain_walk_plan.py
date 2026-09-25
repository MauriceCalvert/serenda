"""The PLAN the solo line's harmonic walk reads (see common.domain facade): exactly the fields the walk chain
reads, as a structural type, so more than one plan type can carry a walk.

The walk chain is `solo_line_walk_anchors` (the roots each bar admits), `solo_line_walk_rules` (the
bar-line rules), `solo_line_walk` (the draw), `solo_line_quality` (the applied dominants) and
`solo_line_walk_grid.plan_spans` / `walk_grid` (the grid the walk builds). Between them they read these
ten fields and no other (`tests/solo_line_walk_inputs_test.py` holds the chain to that). The passage engine's
frame satisfies it, `FrameWalkView` (`common.domain_frame`, `docs/Tier3_Design/violin_prelude.md` S11.6); the
weave's model plans did, and their harmonic DEVICES, an eleventh field, left with them
(`docs/Tier3_Design/cello_prelude_passage.md` S5.5). Every member is read-only, so a frozen plan satisfies it;
a field the chain starts reading is added here in the same change.
"""
from typing import Protocol

from common.domain_model_parts import PlanBars, PlanPedal, PlanPhase, PlanRegion


class WalkPlan(Protocol):
    """A piece's architecture as the walk reads it: bars 1-based and inclusive, as every plan part states them."""

    @property
    def model(self) -> str: ...

    @property
    def metre(self) -> tuple[int, int]: ...

    @property
    def bars(self) -> int: ...

    @property
    def home_key(self) -> str: ...

    @property
    def arch(self) -> tuple[PlanBars, ...]: ...

    @property
    def phases(self) -> tuple[PlanPhase, ...]: ...

    @property
    def regions(self) -> tuple[PlanRegion, ...]: ...

    @property
    def pedals(self) -> tuple[PlanPedal, ...]: ...

    @property
    def block(self) -> int: ...

    @property
    def phase_degrees(self) -> tuple[tuple[str, tuple[str, ...]], ...]: ...
