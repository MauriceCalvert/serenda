"""Optional gesture controls shared by resolved briefs."""

from dataclasses import dataclass


@dataclass(frozen=True, kw_only=True)
class BriefGestures:
    metric_feint: bool = False
    ornamentation: str = "plain"
