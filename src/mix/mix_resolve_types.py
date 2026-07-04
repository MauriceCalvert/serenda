"""The writer-facing render-mix data types (render_mix spec section 5.1).

A ``MixPlan`` is what the writer reads: per voice, its instrument articulation
mix and the spans where it LEADS (everywhere else it is DUCKed), plus the shared
duck treatment and (M3) the per-voice mix-level ride. The writer asks
``is_lead(voice, onset)`` per note and reads the fill / velocity from the
instrument (LEAD) or the duck override (DUCK), exactly disentangled by the
ownership rule (section 4.4).

Pure DTOs: a ``MixPlan`` is a deterministic function of the ensemble + the plan
(no RNG -- the mix sits past the A005 engraving boundary, spec section 6).
"""
from dataclasses import dataclass, field
from fractions import Fraction

from mix.ensemble import DuckTreatment
from mix.instrument_mix import InstrumentMix


@dataclass(frozen=True)
class VoicePhrasing:
    """One voice's articulation realisation: its instrument mix and the whole-note
    spans where it LEADS. Everywhere outside those spans the voice is DUCKed."""

    instrument: InstrumentMix
    lead_spans: tuple[tuple[Fraction, Fraction], ...]

    def is_lead_at(self, onset: Fraction) -> bool:
        return any(lo <= onset < hi for lo, hi in self.lead_spans)


@dataclass(frozen=True)
class LevelRide:
    """A per-voice mix-level ride in the dB domain (spec section 4.3): breakpoints
    ``(onset_whole, level_db)``, piecewise-linear, held flat before the first and
    after the last. The duck's whole loudness relief (the ownership rule, section
    4.4); realised as CC7 (``value = 127 * 10**(level_db/20)``) for a MIDI target
    or a REAPER ``<VOLENV>`` (M4). Onsets strictly increase."""

    points: tuple[tuple[Fraction, float], ...]

    def __post_init__(self) -> None:
        assert self.points, "LevelRide needs at least one breakpoint"
        prev: Fraction | None = None
        for onset, _db in self.points:
            assert prev is None or onset > prev, (
                f"LevelRide onsets must strictly increase; {onset} <= {prev}"
            )
            prev = onset

    def sample_db(self, t: Fraction) -> float:
        pts: tuple[tuple[Fraction, float], ...] = self.points
        if t <= pts[0][0]:
            return pts[0][1]
        if t >= pts[-1][0]:
            return pts[-1][1]
        for (o0, d0), (o1, d1) in zip(pts, pts[1:]):
            if t <= o1:
                span: Fraction = o1 - o0   # > 0 by invariant
                return d0 + float((t - o0) / span) * (d1 - d0)
        return pts[-1][1]   # unreachable (the t >= last guard covers it)


@dataclass(frozen=True)
class MixPlan:
    """The writer-facing render-mix realisation (spec section 5.1): the per-voice
    phrasing, the shared duck treatment, and (M3) the per-voice mix-level ride. A
    voice with no entry is treated as un-ducked (it plays its notes straight) --
    the corpus/keyboard path never builds a MixPlan at all, so this only guards a
    partial ensemble. ``level_rides`` is empty at M1/M2 (no ride), so the writer
    emits no CC7 and those renders stay byte-identical."""

    voices: dict[int, VoicePhrasing]
    duck: DuckTreatment
    level_rides: dict[int, LevelRide] = field(default_factory=dict)

    def instrument_for(self, voice: int) -> InstrumentMix | None:
        vp: VoicePhrasing | None = self.voices.get(voice)
        return vp.instrument if vp is not None else None

    def is_lead(self, voice: int, onset: Fraction) -> bool:
        vp: VoicePhrasing | None = self.voices.get(voice)
        return vp.is_lead_at(onset) if vp is not None else True
