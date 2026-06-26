"""The render-mix resolver: turn an ensemble + the composition into the per-voice
realisation the writer applies (render_mix spec sections 4-5).

A ``MixPlan`` is what the writer reads: per voice, its instrument articulation
mix and the spans where it LEADS (everywhere else it is DUCKed), plus the shared
duck treatment. The writer asks ``is_lead(voice, onset)`` per note and reads the
fill / velocity from the instrument (LEAD) or the duck override (DUCK), exactly
disentangled by the ownership rule (section 4.4).

Two builders:

- ``static_mix_plan`` (M1/M2) pins one lead voice for the whole piece -- today's
  ``voice 0``. It proves the instrument-mix + duck machinery while reproducing the
  hand-tuned BFO render byte-for-byte.
- ``resolve_mix_plan`` (M3) builds the lead spans from the composition's
  ``FunctionSchedule x phrase_grid`` (the lead timeline already exists -- design
  section 5), with the stretto subject-statement exemption. That is the
  structural, time-varying duck the operator asked for.

Pure: a ``MixPlan`` is a deterministic function of the ensemble + the plan (no
RNG -- the mix sits past the A005 engraving boundary, spec section 6).
"""
from dataclasses import dataclass
from fractions import Fraction

from mix.ensemble import DuckTreatment, EnsembleMix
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
class MixPlan:
    """The writer-facing render-mix realisation (spec section 5.1): the per-voice
    phrasing and the shared duck treatment. A voice with no entry is treated as
    un-ducked (it plays its notes straight) -- the corpus/keyboard path never
    builds a MixPlan at all, so this only guards a partial ensemble."""

    voices: dict[int, VoicePhrasing]
    duck: DuckTreatment

    def instrument_for(self, voice: int) -> InstrumentMix | None:
        vp: VoicePhrasing | None = self.voices.get(voice)
        return vp.instrument if vp is not None else None

    def is_lead(self, voice: int, onset: Fraction) -> bool:
        vp: VoicePhrasing | None = self.voices.get(voice)
        return vp.is_lead_at(onset) if vp is not None else True


def static_mix_plan(
    ensemble_mix: EnsembleMix,
    *,
    lead_voice: int,
    total: Fraction,
) -> MixPlan:
    """A MixPlan with one fixed lead voice over ``[0, total)`` -- the M1/M2
    transitional role (today's static ``voice 0`` lead). Every other voice ducks
    for the whole piece. ``ensemble_mix.mixes`` is voice-index-ordered, so voice
    ``i`` rides ``mixes[i]``."""
    assert total > 0, f"static_mix_plan: total must be > 0, got {total}"
    assert 0 <= lead_voice < len(ensemble_mix.mixes), (
        f"static_mix_plan: lead_voice {lead_voice} is not a voice in "
        f"[0, {len(ensemble_mix.mixes)})"
    )
    whole: tuple[tuple[Fraction, Fraction], ...] = ((Fraction(0), total),)
    voices: dict[int, VoicePhrasing] = {
        i: VoicePhrasing(
            instrument=instrument,
            lead_spans=whole if i == lead_voice else (),
        )
        for i, instrument in enumerate(ensemble_mix.mixes)
    }
    return MixPlan(voices=voices, duck=ensemble_mix.balance.duck)
