"""Form-workflow result contract (analysis_harness.md move D). Frozen dataclasses
matching form.js's schemas; round-tripped losslessly against form_result.json. The
form run carries no `reuse` block and its vocab class field is `note` (opening's is
`plagiarism_note`) -- the two families share names but not fields.

The bounded workflow return excludes per-movement profiles (#0277). `Coverage` states
how many movements were read; the local host persists profiles in separate files."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Coverage:
    """Movements in the slice, and movements the per-movement phase read (#0277). The form
    family carries its own copy rather than importing the opening one: the two contracts are
    deliberately independent -- they already share names without sharing fields -- and one
    shared type is how they would start drifting into each other."""
    roster: int
    profiled: int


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
    coverage: Coverage
    taxonomy: FormTaxonomy
    vocab: list[FormVocab]
    verds: list[FormVerdict]
