"""The dashboard: our surface against BACH's, and the mutant verdicts (T0b).

Two jobs, one instrument. `band()` reduces a set of profiles to a per-measure range --
what the mined slice actually does, measured by `piece_boredom` -- and `verdict()` asks
whether one profile sits inside it.

**The thresholds are Bach's, not mine.** Nothing here authors a number for what counts as
boring; the band is the corpus's own spread, and a piece is out of band when it is outside
the slice's p10-p90. That is what keeps this a measurement rather than a taste dressed as
one, and it is why the comparison is against Bach and never against our own past output
(E008: a golden file was permanently removed from this repo).

**Refusals propagate.** A measure that refused on either side is not compared -- it is
reported `unchecked` and excluded from the verdict, never treated as in-band or as a zero
(S3.1). A verdict computed over no comparable measures is itself a refusal.
"""
from __future__ import annotations

import statistics
from dataclasses import dataclass

from analysis.piece.piece_boredom import Profile
from analysis.piece.piece_boredom_types import Unchecked

# The measures the verdict is taken over. `recurrence` (a histogram) and `figure_mix`
# (always refused, see piece_boredom.figure_mix_refusal) are reported but not scored.
SCORED: tuple[str, ...] = (
    "notes_per_bar", "notes_per_bar_var", "shape_ratio", "recurrent_bars", "ambitus_spread",
    "harmonic_vocabulary", "harmonic_change", "bass_change", "distinct_pcs",
)

# The band's edges. p10-p90 rather than min-max: one anomalous Bach movement should not
# widen the band until everything fits inside it.
_LO_PCT: float = 10.0
_HI_PCT: float = 90.0


@dataclass(frozen=True)
class Band:
    """One measure's range over a corpus slice, with the sample size behind it."""
    measure: str
    lo: float
    median: float
    hi: float
    n: int


@dataclass(frozen=True)
class Verdict:
    """Where one piece sits against the band, per measure. `out` names the measures
    outside it -- for a mutant those are the reasons it was REJECTED, and an empty `out`
    means it SURVIVED, which is the finding."""
    out: tuple[str, ...]
    inside: tuple[str, ...]
    unchecked: tuple[str, ...]

    @property
    def rejected(self) -> bool:
        return bool(self.out)


def _value(profile: Profile, measure: str) -> "float | None":
    """A measure's number, or None when it refused (or is not a number, like the
    recurrence histogram) -- None means NOT COMPARABLE, never zero."""
    raw = getattr(profile, measure)
    if isinstance(raw, Unchecked):
        return None
    return float(raw) if isinstance(raw, (int, float)) else None


def band(profiles: list[Profile], measure: str) -> "Band | Unchecked":
    """One measure's p10/median/p90 over the slice, or a refusal if too few pieces
    carry it. Two values cannot describe a spread, so the floor is 3."""
    values = sorted(v for p in profiles if (v := _value(p, measure)) is not None)
    if len(values) < 3:
        return Unchecked(measure, f"{len(values)} piece(s) carry this measure -- a band needs 3")
    return Band(measure=measure,
                lo=round(_percentile(values, _LO_PCT), 4),
                median=round(statistics.median(values), 4),
                hi=round(_percentile(values, _HI_PCT), 4),
                n=len(values))


def _percentile(values: list[float], pct: float) -> float:
    """Nearest-rank percentile over a sorted list -- no interpolation, so every reported
    edge is a value some real movement actually has."""
    assert values, "_percentile: empty sample"
    rank = max(1, min(len(values), int(round(pct / 100.0 * len(values)))))
    return values[rank - 1]


def bands(profiles: list[Profile]) -> dict[str, "Band | Unchecked"]:
    """Every scored measure's band over the slice."""
    return {m: band(profiles, m) for m in SCORED}


def verdict(profile: Profile, reference: dict[str, "Band | Unchecked"]) -> "Verdict | Unchecked":
    """Which measures sit outside Bach's band. A measure refused on either side is
    excluded rather than counted -- an unchecked measure is not evidence of health."""
    out: list[str] = []
    inside: list[str] = []
    unchecked: list[str] = []
    for measure in SCORED:
        ref = reference.get(measure)
        value = _value(profile, measure)
        if isinstance(ref, Unchecked) or ref is None or value is None:
            unchecked.append(measure)
            continue
        (out if value < ref.lo or value > ref.hi else inside).append(measure)
    if not out and not inside:
        return Unchecked("verdict", "no measure was comparable on both sides")
    return Verdict(out=tuple(out), inside=tuple(inside), unchecked=tuple(unchecked))
