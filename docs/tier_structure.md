# Documentation Tier Structure

The documentation hierarchy mirrors the canonical systems engineering
layering: concept → architecture → design → specification → code.
Each tier constrains the one below. Decisions flow top-down; failures
propagate bottom-up.

**Governance** (outside the tiers): `workflow/conductor.md` and the
Principles of Baroque Music. These govern everything. Not numbered
because they sit above the hierarchy.

---

## Tier 1 — Normative

**Question answered:** What is always true everywhere in the system?

Laws, definitions, vocabulary, encoding conventions. No document in
any other tier may contradict Tier 1. If something is missing, add it
here first.

Stable across all genres, all releases. Changes here are rare and
require auditing every downstream document.

| Document | Content |
|---|---|
| `laws.md` | Binding constraints on all code and design |
| `definitions.md` | Encoding conventions, vocabulary, piece decomposition |
| `grammar.md` | Formal grammar for YAML and domain types |
| `ontology.md` | Domain concept relationships |

---

## Tier 2 — Architecture

**Question answered:** What are the parts, what does each own, and
how do they talk to each other?

Genre-agnostic. Describes the system's permanent structural decisions:
the declare-then-fill principle, the skeleton concept, the three-level
planning hierarchy, the specification/realisation separation, the
generator-planner-renderer pipeline, seam pitch threading, nested
tension arcs, formal templates as an extension point.

A Tier 2 document should survive the addition of a new genre without
rewriting. If a section is specific to inventions or fugues, it
belongs in Tier 3.

| Document | Content |
|---|---|
| `design.md` | System-wide architectural overview, two-layer model |
| `compose_pipeline.md` | End-to-end stage-by-stage map (brief → `.note` → `.wav`), module ownership, the A005 boundary, source `file:line` anchors |
| `planner_architecture.md` | Skeleton concept, declare-then-fill, tension model, seam threading, structural invariants, formal template dispatch |
| `subject_architecture.md` | Subject/pair generation pipeline, cell tables, zone model |
| `playability.md` | Instrument playability constraints (compass, hand-span) |

---

## Tier 3 — Design

**Question answered:** How does each part work?

Algorithms, data flows, per-genre formal templates, interaction
sequences. Changes when you add a genre, rework an algorithm, or
redesign a generator. Detailed enough to write a task brief from.

### 3a — Formal Templates

One document per genre family. Each defines the section vocabulary,
sequencing grammar, generator assignments, and proportional rules
for that family.

| Document | Genres covered |
|---|---|
| `templates/imitative.md` | invention, fugue, ricercar, canzona |
| `templates/sectional.md` | toccata, fantasia *(planned)* |
| `templates/binary.md` | minuet, gavotte, bourree, sarabande *(planned)* |
| `templates/cantus_firmus.md` | chorale *(planned)* |

### 3b — Design Documents

| Document | Content |
|---|---|
| `pair_design.md` | Pair structure, CS derivation, invertibility |
| `pair_rules.md` | Consolidated pair constraints (hard/soft/preference) |
| ~~`exordium_design.md`~~ | Opening section design — **archived** to `docs/archive/`; the live contract is Tier4 `exordium_recipe.md` |
| `pitch_realization.md` | Pitch pipeline: tessitura, voice separation, octave placement |
| `harmonic_grammar_campaign.md` | The fifths-fabric rework: measurements, analysis gates, build order, checks |

---

## Tier 4 — Specification

**Question answered:** What is the contract for this module?

Per-module documents. Inputs, outputs, types, invariants, error
behaviour. What Claude Code reads to implement a function. One spec
per source module.

A Tier 4 spec never explains why a design decision was made (that
is Tier 2 or 3). It states what the module must do.

---

## Tier 5 — Guides

**Question answered:** How does baroque music work?

Technique reference for the conductor and for task briefs.
Compositional techniques, melodic conventions, rhythmic cells,
harmonic practice. Not system-specific — a human musician would
recognise these descriptions.

---

## Tier 6 — Reference

**Question answered:** What do the scholars say?

Academic sources, treatise summaries, historical rules. Read-only
reference material. Never modified except to add new sources.

---

## Summary

| Tier | Name | Stability | Changes when... |
|---|---|---|---|
| 1 | Normative | Permanent | A universal convention changes |
| 2 | Architecture | High | A structural decision is revisited |
| 3 | Design | Medium | A genre is added or an algorithm reworked |
| 4 | Specification | Medium | A module interface changes |
| 5 | Guides | Low | Musical knowledge is refined |
| 6 | Reference | Static | A new source is added |
