"""Immutable context dataclasses and the additive flag applicator shared by
the humanisation analysis layer.

The per-note context records (PerfNote plus the five *Context types zipped
into NoteContext) and the declarative FlagContribution applicator live here
so the individual analysis modules and the humanisation models all import one
canonical set of types.
"""
from collections.abc import Callable
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Internal note representation and structural inputs
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class PerfNote:
    """A note as the performance layer sees it: times in whole-note units
    (float), an explicit velocity, and the thematic flag resolved by the
    caller. Distinct from the immutable composition `Note`."""

    index: int        # position in the original stream (stable identity)
    pitch: int
    onset: float      # whole-note units
    duration: float   # whole-note units
    voice: int
    velocity: int
    is_thematic: bool


@dataclass(frozen=True)
class PhraseSpan:
    """A half-open time span [start, end) in whole-note units that the
    caller designates as one phrase. `is_cadential` marks spans whose end
    is a cadence (a real breath / ritardando point)."""

    start: float
    end: float
    is_cadential: bool


@dataclass(frozen=True)
class PhraseContext:
    phrase_id: int
    position_in_phrase: float  # 0.0 start .. 1.0 end
    distance_to_peak: float    # signed; negative = before the peak
    is_phrase_boundary: bool
    boundary_type: str         # 'cadence' | 'breath' | 'none'


@dataclass(frozen=True)
class MetricContext:
    metric_weight: float
    is_downbeat: bool
    is_syncopation: bool
    beat_subdivision: int      # 1, 2, 4, 8, 16
    bar_position: float        # 0.0 .. 1.0 within the bar
    # The MEAN metric weight over this note's own written grid in its bar: the positions
    # onset + k x duration that lie inside the bar -- where a run of notes of this value
    # would fall. The consort render's length reference (`articulation.gate_shaping`): a
    # label's fill is played at this weight, so over a bar of such notes it keeps the mean
    # the ear tuned while the strong beats land longer and the weak ones lift.
    grid_mean_weight: float


@dataclass(frozen=True)
class HarmonicContext:
    tension: float             # 0.0 consonant .. 1.0 harsh
    is_resolution: bool
    is_prepared_dissonance: bool
    interval_class: int


@dataclass(frozen=True)
class MelodicContext:
    interval_from_previous: int
    is_leap: bool
    is_peak: bool
    is_trough: bool
    contour_direction: int     # -1, 0, +1


@dataclass(frozen=True)
class VoiceContext:
    is_melody: bool
    is_thematic: bool
    activity_ratio: float
    voice_id: int


@dataclass(frozen=True)
class NoteContext:
    phrase: PhraseContext
    metric: MetricContext
    harmonic: HarmonicContext
    melodic: MelodicContext
    voice: VoiceContext


# ---------------------------------------------------------------------------
# Declarative additive flag contributions (A1-style rule application for the
# humanisation models, v1.6 Phase A2). The additive flag models -- agogic
# timing, dynamic voice balance, the flag arms of harmonic tension -- share
# this one applicator instead of each hand-rolling an `if cond: total += k`
# chain (A001/A007). NOT used for the non-commutative articulation gate
# chain or the continuous curve models (rubato, envelope, motor, contour,
# metric): those are order-dependent or scalar formulas, not flag sums.
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class FlagContribution:
    """One additive contribution to a humanisation offset: when `applies`
    holds for a note's context, `amount` is added. The amount stays
    addressable by the single intensity dial, which scales the summed
    offset once, downstream -- the rewrite does not move where intensity
    applies."""
    applies: Callable[["NoteContext"], bool]
    amount: float


def sum_flag_contributions(
    ctx: "NoteContext",
    rules: tuple[FlagContribution, ...],
) -> float:
    """Add every contribution whose predicate holds for `ctx`. Pure
    addition -- order-independent -- so the rule tuple's order never changes
    the result. Evaluated left-to-right over the firing rules, matching the
    `if`-chain it replaces byte-for-byte."""
    return sum(rule.amount for rule in rules if rule.applies(ctx=ctx))
