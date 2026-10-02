"""The CO-RUN's plan types (stage A3b, `output/nvoice_parts/a3b/design.md` S2.3, S3.2, S3.4): two parts running at
once over a realised swell panel, the formation's principal the CO-RUNNER.

- `CoRunMaterial`: what the texture stamp attaches to a co-run turn -- its swell member, the PACE (one bar class per
  turn bar: B both run, F the figure runs and the co-runner walks, C the co-runner runs and the figure walks), the
  co-run's DIRECTION (+1 / -1) and the member's second SHAPE (A3b.3: `line` | `outline`, `CORUN_DERIVATIONS`).
- `CoRunTurn`: what fill 2 plans over the turn -- the shape it solved and the co-run's notes per chord window.

The co-run's figure family is `common.constants_figuration.FIGURE_FAMILY_CORUN`, its principal row
`common.constants_texture.PRINCIPAL_BY_FAMILY`'s, its cause `OWNER_CAUSE_SWELL`.
"""
from __future__ import annotations

from dataclasses import dataclass

from common.domain_line_plan import RawNote

CORUN_BOTH: str = "B"
CORUN_FIGURE: str = "F"
CORUN_CORUNNER: str = "C"
CORUN_CLASSES: frozenset[str] = frozenset({CORUN_BOTH, CORUN_FIGURE, CORUN_CORUNNER})
# Bach's figure and second line both run for two bars at most (821 b9-10, 863 b22-23; design S0.2): a third B bar in a
# row is a parallel-rhythm ribbon no member writes (his "ghastly parallel rhythms", 2026-10-01).
CORUN_OVERLAP_BARS: int = 2
# The co-run's derivations ARE its member's second SHAPE (A3b.3, design revision 5 S1 item 2; Bach's four seconds are
# never a mirror): `line` a stepwise line solved free (821, 863, 868), `outline` the bar's chord tones only (860).
CORUN_LINE: str = "line"
CORUN_OUTLINE: str = "outline"
CORUN_DERIVATIONS: tuple[str, ...] = (CORUN_LINE, CORUN_OUTLINE)


@dataclass(frozen=True)
class CoRunMaterial:
    member: str
    pace: tuple[str, ...]           # per co-run TURN bar: CORUN_BOTH | CORUN_FIGURE | CORUN_CORUNNER
    direction: int                  # +1 / -1
    shape: str                      # the member's second shape, one of CORUN_DERIVATIONS (A3b.3)

    def __post_init__(self) -> None:
        tag: str = f"co-run material ({self.member}, pace {''.join(self.pace)})"
        assert self.pace and set(self.pace) <= CORUN_CLASSES, (
            f"{tag}: a pace is one class of {sorted(CORUN_CLASSES)} per turn bar (swell_corun_pace.pace_of)")
        assert CORUN_BOTH * (CORUN_OVERLAP_BARS + 1) not in "".join(self.pace), (
            f"{tag}: more than {CORUN_OVERLAP_BARS} B bars running -- no member runs both parts longer")
        assert self.direction in (1, -1), f"{tag}: the direction {self.direction} is not +1 or -1 (design S2.3)"
        assert self.shape in CORUN_DERIVATIONS, f"{tag}: the shape {self.shape!r} is not one of {CORUN_DERIVATIONS}"


@dataclass(frozen=True)
class CoRunTurn:
    derivation: str                          # the member's shape, solved (A3b.3)
    windows: tuple[tuple[tuple[int, int], tuple[RawNote, ...]], ...]   # ((bar, w), the co-run's notes there)

    def __post_init__(self) -> None:
        assert self.derivation in CORUN_DERIVATIONS, (
            f"co-run turn: the shape {self.derivation!r} is not one of {CORUN_DERIVATIONS}")
        assert self.windows and all(notes for _key, notes in self.windows), (
            f"co-run turn ({self.derivation}): every planned window holds notes")
