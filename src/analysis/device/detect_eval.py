"""LAYER 2: precision and recall against the prescription, behind a harmony pre-gate (T5a).

`recipe_driven_realizer.md` S10.4. **The pre-gate is the primary failure mode, not a
footnote.** `decorate` re-infers harmony from the surface under a single GLOBAL `guess_key`,
which is a lossier authority than the `plan_harmonic_grid` the realizer built against. Where
the re-inferred chord disagrees -- a first-inversion bar, a secondary dominant, a modulated
region -- the realizer's intended chord tones get flagged non-chord and a correct arpeggio
re-labels `F.scale` or unclaimed **despite** passing `assert_run_realizes`.

So figure P/R is meaningful **only once harmony agrees**. Below the floors this module reports
`unchecked` and NO scores. It must never report a low score that reads as a bad surface: that
is the difference between "the surface is wrong" and "the instrument could not see it", and
S3.1 makes it a refusal rather than a number.

**Two things this is not**, both load-bearing:

  * It does not judge musical value. It answers *did the renderer do what the plan said*.
  * **A perfect loop scores 1.0 on everything.** Sixteen identical bars recover every label
    at precision and recall 1.0. These tables look like a quality score and are not one.
    Boredom is `analysis/piece/piece_boredom.py`'s instrument; a green round-trip beside a
    dead dashboard means the piece is dead.
"""
from __future__ import annotations

from dataclasses import dataclass

# S10.4's floors. Structural devices are 1.00 RECALL because a miss is a realizer defect --
# the realizer was told to emit it and did not. Precision is 0.85 at bar granularity because
# a re-DETECT may legitimately fire in unprescribed bars (a tonic-drone gather re-detecting
# D.pedal), and false-positive bars are REPORTED (E007) rather than silently tolerated.
STRUCTURAL_RECALL_FLOOR: float = 1.00
STRUCTURAL_PRECISION_FLOOR: float = 0.85
ARPEGGIO_RECALL_FLOOR: float = 0.85
ARPEGGIO_PRECISION_FLOOR: float = 0.80
SCALE_RECALL_FLOOR: float = 0.80
SCALE_PRECISION_FLOOR: float = 0.80

# The pre-gate. Below EITHER floor the whole scoring refuses.
ROOT_AGREEMENT_FLOOR: float = 0.90
CHORDTONE_AGREEMENT_FLOOR: float = 0.85

# Reported, never gated. The narrow oscillations are confusable at the model's granularity
# (corpus recall turn ~0.43, neighbour ~0.48) and are collapsed to one class before scoring;
# D.trade is ill-posed on a single-voice, coarse DETECT.
COLLAPSED: frozenset[str] = frozenset({"F.trill", "V.turn", "V.neighbour"})
COLLAPSED_AS: str = "V.narrow_osc"
UNGATED: frozenset[str] = frozenset({COLLAPSED_AS, "D.trade"})


@dataclass(frozen=True)
class Agreement:
    """The harmony pre-gate's measurement."""
    root: float
    chordtone: float

    @property
    def holds(self) -> bool:
        return (self.root >= ROOT_AGREEMENT_FLOOR
                and self.chordtone >= CHORDTONE_AGREEMENT_FLOOR)

    @property
    def why(self) -> str:
        return (f"re-inferred bass root agrees on {self.root:.0%} of bars "
                f"(floor {ROOT_AGREEMENT_FLOOR:.0%}); strong-beat chord-tone flags agree on "
                f"{self.chordtone:.0%} (floor {CHORDTONE_AGREEMENT_FLOOR:.0%})")


@dataclass(frozen=True)
class Score:
    """One label's precision/recall, and whether it is gated at all."""
    name: str
    recall: float
    precision: float
    prescribed: int
    detected: int
    hits: int
    gated: bool
    recall_floor: float = 0.0
    precision_floor: float = 0.0

    @property
    def holds(self) -> bool:
        if not self.gated:
            return True
        return self.recall >= self.recall_floor and self.precision >= self.precision_floor


@dataclass(frozen=True)
class Evaluation:
    """The LAYER-2 verdict. `checked=False` is a REFUSAL and carries no scores."""
    agreement: Agreement
    scores: tuple[Score, ...]
    false_positive_bars: dict[str, tuple[int, ...]]
    excluded: dict[int, str]
    checked: bool

    @property
    def holds(self) -> bool:
        return self.checked and all(s.holds for s in self.scores)

    @property
    def broken(self) -> tuple[str, ...]:
        return tuple(s.name for s in self.scores if s.gated and not s.holds)


def canonical(name: str) -> str:
    """Collapse the narrow-oscillation family to one class before scoring (figure_mine.BIND)."""
    return COLLAPSED_AS if name in COLLAPSED else name


def _floors(name: str) -> "tuple[float, float] | None":
    """(recall floor, precision floor), or None when the label is reported and not gated."""
    if name in UNGATED:
        return None
    if name == "F.arpeggio":
        return ARPEGGIO_RECALL_FLOOR, ARPEGGIO_PRECISION_FLOOR
    if name == "F.scale":
        return SCALE_RECALL_FLOOR, SCALE_PRECISION_FLOOR
    return STRUCTURAL_RECALL_FLOOR, STRUCTURAL_PRECISION_FLOOR


def evaluate(*, prescribed: dict[int, str], detected: dict[int, str],
             agreement: Agreement, excluded: "dict[int, str] | None" = None) -> Evaluation:
    """Score the detected labels against the prescribed ones, behind the harmony pre-gate.

    Both maps are `{bar: label}`. Returns a REFUSAL -- `checked=False`, no scores -- when
    harmony agreement is below either floor, because figure P/R is not meaningful there and a
    low number would be read as a bad surface rather than as an unusable measurement.
    """
    if not agreement.holds:
        return Evaluation(agreement=agreement, scores=(), false_positive_bars={},
                          excluded=dict(excluded or {}), checked=False)
    want = {b: canonical(f) for b, f in prescribed.items()}
    got = {b: canonical(f) for b, f in detected.items()}
    names = sorted(set(want.values()) | set(got.values()))
    scores: list[Score] = []
    false_positives: dict[str, tuple[int, ...]] = {}
    for name in names:
        want_bars = {b for b, f in want.items() if f == name}
        got_bars = {b for b, f in got.items() if f == name}
        hits = want_bars & got_bars
        recall = len(hits) / len(want_bars) if want_bars else 1.0
        precision = len(hits) / len(got_bars) if got_bars else 1.0
        floors = _floors(name)
        fp = tuple(sorted(got_bars - want_bars))
        if fp:
            false_positives[name] = fp
        scores.append(Score(
            name=name, recall=round(recall, 4), precision=round(precision, 4),
            prescribed=len(want_bars), detected=len(got_bars), hits=len(hits),
            gated=floors is not None,
            recall_floor=floors[0] if floors else 0.0,
            precision_floor=floors[1] if floors else 0.0))
    return Evaluation(agreement=agreement, scores=tuple(scores),
                      false_positive_bars=false_positives,
                      excluded=dict(excluded or {}), checked=True)
