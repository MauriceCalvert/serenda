"""Opening-workflow result contract (analysis_harness.md move D). Frozen dataclasses
matching opening.js's schemas; round-tripped losslessly against workflow_result.json.
Distinct from the form family (schema_form.py) though the section names coincide."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class OpeningProfile:
    num: int
    home_key: str
    mode: str
    metre_feel: str
    head_gesture: str
    voice_relationship: str
    rhythmic_currency: str
    figuration_cells: list[str]
    bass_character: str
    harmonic_opening: str
    distinctive_features: list[str]
    texture_label: str


@dataclass(frozen=True)
class Archetype:
    name: str
    defining_traits: list[str]
    members: list[int]
    exemplars: list[int]
    contrast_axis: str


@dataclass(frozen=True)
class Pick:
    archetype: str
    why_distinct: str
    home_key: str
    mode: str
    metre: str
    tempo: int
    exemplars: list[int]
    model_hint: str


@dataclass(frozen=True)
class OpeningTaxonomy:
    archetypes: list[Archetype]
    three_picks: list[Pick]
    rationale: str


@dataclass(frozen=True)
class OpeningVocabClass:
    name: str
    description: str
    evidence: list[int]
    plagiarism_note: str


@dataclass(frozen=True)
class OpeningVocab:
    lens: str
    classes: list[OpeningVocabClass]
    summary: str


@dataclass(frozen=True)
class ReusePick:
    archetype: str
    composition_model: str
    idioms: list[str]
    reused_verbatim: list[str]
    minimal_new_code: str
    sloc_estimate: int
    risks: str


@dataclass(frozen=True)
class Reuse:
    picks: list[ReusePick]
    shared_notes: str


@dataclass(frozen=True)
class OpeningVerdict:
    archetype: str
    verdict: str
    evidence: str
    correction: str


@dataclass(frozen=True)
class OpeningResult:
    profiles: list[OpeningProfile]
    taxonomy: OpeningTaxonomy
    vocab: list[OpeningVocab]
    reuse: Reuse
    verds: list[OpeningVerdict]
