"""Form-workflow result contract (analysis_harness.md move D). Frozen dataclasses
matching form.js's schemas; round-tripped losslessly against form_result.json. The
form run carries no `reuse` block and its vocab class field is `note` (opening's is
`plagiarism_note`) -- the two families share names but not fields."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Section:
    bars: str
    character: str


@dataclass(frozen=True)
class FormProfile:
    num: int
    form_scheme: str
    sections: list[Section]
    development: str
    cadence_tonal_architecture: str
    thematic_returns: str
    distinctive: list[str]
    one_line: str


@dataclass(frozen=True)
class FormType:
    name: str
    traits: list[str]
    members: list[int]
    exemplars: list[int]


@dataclass(frozen=True)
class FormTaxonomy:
    form_types: list[FormType]
    dominant_pattern: str
    section_count_stats: str
    rationale: str


@dataclass(frozen=True)
class FormVocabClass:
    name: str
    description: str
    evidence: list[int]
    note: str


@dataclass(frozen=True)
class FormVocab:
    lens: str
    classes: list[FormVocabClass]
    summary: str


@dataclass(frozen=True)
class FormVerdict:
    claim: str
    verdict: str
    evidence: str
    correction: str


@dataclass(frozen=True)
class FormResult:
    profiles: list[FormProfile]
    taxonomy: FormTaxonomy
    vocab: list[FormVocab]
    verds: list[FormVerdict]
