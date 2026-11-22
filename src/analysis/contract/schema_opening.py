"""Opening-workflow result contract (analysis_harness.md move D). Frozen dataclasses
matching opening.js's schemas; round-tripped losslessly against workflow_result.json.
Distinct from the form family (schema_form.py) though the section names coincide.

The bounded workflow return excludes per-movement profiles (#0277). `Coverage` states
how many movements were read; the local host persists profiles in separate files."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Coverage:
    """What the analysis actually read, in movements: `roster` is the slice, `profiled` is
    the sample the per-movement phase saw (#0277). Equal means every movement was profiled.

    It stands where the `profiles` list stood, and the trade is deliberate. The profiles
    were 70KB of the inventions' 154KB result and ~4.7KB per movement thereafter, they came
    back through the caller BY VALUE, and nothing downstream ever read them -- `dossier.py`
    renders taxonomy, vocab, reuse and verdicts and has never touched a profile. They are an
    INTERMEDIATE that the taxonomy and lens phases consume inside the workflow runtime,
    which is where they now stay.

    What is not optional is the COUNT. A taxonomy over 15 of 96 movements read as a taxonomy
    over 96 is the same class of error `genre_bound` exists to prevent, so the two integers
    ride in the result and every dossier prints them."""
    roster: int
    profiled: int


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
    coverage: Coverage
    taxonomy: OpeningTaxonomy
    vocab: list[OpeningVocab]
    reuse: Reuse
    verds: list[OpeningVerdict]
