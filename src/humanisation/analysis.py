"""Analysis layer: derive per-note context for the timing, dynamics, and
articulation models.

Five independent analyses run over the note stream and are zipped into one
NoteContext per note:

  metric    -- Lerdahl & Jackendoff metric weight from the bar position
  melodic   -- interval / leap / contour, per voice
  harmonic  -- vertical tension, resolution, prepared dissonance
  phrase    -- position within a phrase and distance to its peak
  voice     -- melody / thematic role and relative activity

The metric, melodic, and harmonic analyses are ports of the andante
engine and read only the notes. The phrase and voice analyses replace
andante's lyric-string heuristics with structure supplied by the caller
(phrase spans and thematic spans derived from the FormalPlan), so the
layer stays independent of Serenda's domain types (A006).

This module is a facade: the analyses and their data types live in cohesive
sibling modules (analysis_context_types, analysis_phrase, analysis_metric,
analysis_harmonic, analysis_melodic_voice) and are re-exported here so every
external caller resolves the public names from `humanisation.analysis`
unchanged. `build_contexts` -- the combined build that zips the five analyses
-- stays here.
"""
from humanisation.analysis_context_types import (
    FlagContribution,
    HarmonicContext,
    MelodicContext,
    MetricContext,
    NoteContext,
    PerfNote,
    PhraseContext,
    PhraseSpan,
    VoiceContext,
    sum_flag_contributions,
)
from humanisation.analysis_phrase import (
    analyze_phrases,
    phrases_by_bar,
)
from humanisation.analysis_metric import analyze_metric
from humanisation.analysis_harmonic import analyze_harmonic
from humanisation.analysis_melodic_voice import analyze_melodic, analyze_voice


# ---------------------------------------------------------------------------
# Combined build
# ---------------------------------------------------------------------------


def build_contexts(
    notes: list[PerfNote],
    metre: str,
    bar_whole: float,
    spans: list[PhraseSpan],
    melody: int,
) -> list[NoteContext]:
    """One NoteContext per note. *melody* is the part that sings, resolved by the caller on the piece's
    formation (the style's `melody:` selector; the parts core's K9b): the phrase peak prefers it and the
    voice analysis marks it."""
    phrase: list[PhraseContext] = analyze_phrases(notes, spans, melody)
    metric: list[MetricContext] = analyze_metric(notes, metre, bar_whole)
    melodic: list[MelodicContext] = analyze_melodic(notes)
    harmonic: list[HarmonicContext] = analyze_harmonic(notes)
    voice: list[VoiceContext] = analyze_voice(notes, melody)
    return [
        NoteContext(
            phrase=phrase[i],
            metric=metric[i],
            harmonic=harmonic[i],
            melodic=melodic[i],
            voice=voice[i],
        )
        for i in range(len(notes))
    ]
