"""The SWEEP's per-piece draw and plan (docs/Tier3_Design/toccata.md S6c.3, S6d): the free line a capriccio opens on,
decided at plan time from the seed so the render stays deterministic (CLAUDE.md: no RNG through the engraved music).

One draw is ONE witness row of the mined free lines (`data/mined/manualiter_toccata/t1.yaml` `free_line`), taken
whole, so the
gesture a piece plays is one Bach passage's measurements rather than a mixture of fields from several, plus ONE
hand-over row (`handover`) for the landing. The span's length is the witness's own length: the per-piece length
draw and the gesture draw are one decision.

The PLAN (`SweepPlan`) adds what the section plan decides around the draw: the held harmonies' bar groups and the
landing TARGET, the next section's first support note (S6d.2 item 6), so the realizer reads it and never looks
ahead itself.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

SWEEP_FAMILY_SCALE: str = "scale"
SWEEP_FAMILY_BROKEN_CHORD: str = "broken_chord"
SWEEP_FAMILIES: frozenset[str] = frozenset({SWEEP_FAMILY_SCALE, SWEEP_FAMILY_BROKEN_CHORD})
LANDING_BASS: str = "bass"      # the line's last note steps into the next section's first BASS note
LANDING_TOP: str = "top"        # ... or into the TOP of what the next section strikes first
LANDINGS: frozenset[str] = frozenset({LANDING_BASS, LANDING_TOP})


@dataclass(frozen=True)
class SweepDraw:
    """The free line's drawn gesture and its landing, read by the section plan and `realizer.realize_sweep`."""

    witness: str                    # the free-line row drawn, e.g. "BWV 913/1"
    family: str                     # SWEEP_FAMILY_SCALE | SWEEP_FAMILY_BROKEN_CHORD
    currency: Fraction              # the line's note value, whole notes
    bars: int                       # the span's length: the witness's own
    compass: int                    # semitones from the line's lowest to its highest note
    apex_at: float                  # where the highest note falls, as a share of the line
    nadir_at: float                 # where the lowest falls
    start_height: float             # where the first note sits in the compass (0 the nadir, 1 the apex)
    end_height: float               # where the last note sits
    scale_runs: tuple[int, ...]     # the witness's scale-run lengths, notes (empty: the family's own unit)
    harmony_spans: int              # the witness's tHarmony span count over the passage
    landing_witness: str            # the hand-over row drawn
    landing: str                    # LANDING_BASS | LANDING_TOP
    landing_step: int               # signed semitones from the line's last note to the target (+1 from below)
    next_root_degree: int           # the next section's first harmony's root degree (the hand-over row's)
    next_applied: bool              # ... sounded as the applied dominant of the key a fifth below that root
    #                                 (910: degree 2 with dominant function, V/V)

    def __post_init__(self) -> None:
        assert self.family in SWEEP_FAMILIES, f"sweep family {self.family!r} is none of {sorted(SWEEP_FAMILIES)}"
        assert self.currency > 0 and self.bars >= 1 and self.compass > 0, (
            f"sweep {self.witness}: currency {self.currency}, bars {self.bars} and compass {self.compass} must be positive")
        assert 0.0 <= self.apex_at <= 1.0 and 0.0 <= self.nadir_at <= 1.0 and self.apex_at != self.nadir_at, (
            f"sweep {self.witness}: apex_at {self.apex_at} and nadir_at {self.nadir_at} are distinct shares in [0, 1]")
        assert 0.0 <= self.start_height <= 1.0 and 0.0 <= self.end_height <= 1.0, (
            f"sweep {self.witness}: start_height {self.start_height} and end_height {self.end_height} are shares")
        assert self.landing in LANDINGS and self.landing_step in (-1, 1), (
            f"sweep landing {self.landing!r} step {self.landing_step} must be one of {sorted(LANDINGS)}, a semitone")
        assert all(n > 0 for n in self.scale_runs), f"sweep {self.witness}: scale runs {self.scale_runs} must be positive"
        assert 1 <= self.next_root_degree <= 7, f"sweep {self.witness}: next root degree {self.next_root_degree}"


@dataclass(frozen=True)
class SweepPlan:
    """The sweep span's plan: its draw, the held harmonies' bar groups, and the landing target."""

    draw: SweepDraw
    groups: tuple[int, ...]         # bars per held harmony, in order; sums to the span's bars
    target: int                     # MIDI of the next section's first support note the line lands on (natural)

    def __post_init__(self) -> None:
        assert sum(self.groups) == self.draw.bars and all(g >= 1 for g in self.groups) and len(self.groups) >= 2, (
            f"sweep {self.draw.witness}: groups {self.groups} must be 2+ positive bar counts summing to {self.draw.bars}")
