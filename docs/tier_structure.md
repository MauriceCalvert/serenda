# Documentation Tier Structure

The documentation hierarchy mirrors the canonical systems engineering
layering: concept → architecture → design → specification → code.
Each tier constrains the one below. Decisions flow top-down; failures
propagate bottom-up.

**Governance** (outside the tiers): `CLAUDE.md` — the binding read-when
table — and `workflow/way_of_working.md`. These govern everything. Not numbered
because they sit above the hierarchy.

> **Route corrected 2026-09-14.** This paragraph used to name `workflow/conductor.md` and
> "the Principles of Baroque Music". `conductor.md` is no longer read: it lives at
> `workflow/archive/conductor.md`, where its *Principles of Baroque Music* section survives
> as history. Governance today is `CLAUDE.md`'s read-when table plus
> `workflow/way_of_working.md` (analysis-first, predict-before-run, one confirming compose,
> stop on surprise), both binding over every tier below.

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
| `vocabulary.md` | Canonical **terms** — what each word means and how a piece decomposes. Wins every terminology disagreement; the other document is the one that gets fixed |
| `axes.md` | The genre parameter model — the axes, their types, and which named things are presets rather than axes. Authoritative on anything genre-shaped |

> **Rows added 2026-09-14.** `vocabulary.md` and `axes.md` are binding Tier 1 authorities and
> were never listed here: CLAUDE.md's read-when table routes every terminology question to the
> first and everything genre-shaped to the second, and each file's own header declares "Tier 1,
> Normative". The index was wrong, not the doctrine.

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
| `planner_architecture.md` | ARCHIVED 2026-09-15 (`docs/archive/`): it taught the FormalRegion/SectionSpec structure Tier 1 retired. The live planner design is `Tier3_Design/planner_authority.md` |
| `subject_architecture.md` | SUPERSEDED (history; its engine was deleted at `128812bf`). The live subject-generation authority is `Tier3_Design/counterpoint_solver_legal_set.md` |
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
| ~~`templates/imitative.md`~~ | invention, sinfonia, duetto — **never written** (marked 2026-09-14). The live Form description is `src/composition_model/_readme.md` + `src/composition_model/imitative.py`, parameterised per genre by `data/genres/*.yaml` `form: imitative` |
| `templates/sectional.md` | toccata, fantasia *(planned)* |
| `templates/binary.md` | minuet, gavotte, bourree, sarabande *(planned)* |
| `templates/cantus_firmus.md` | chorale *(planned)* |

> **Correction 2026-09-14 — there is no `docs/Tier3_Design/templates/` directory**, so all four
> rows above are dead routes; only `imitative.md` was ever presented as written. Per-genre form
> is not a document tier any more: it is a registered Form class (the closed `MODELS` set,
> `src/composition_model/__init__.py:25`) chosen by the `form:` key of a genre YAML, with the
> taxonomy in `docs/Tier3_Design/genre_taxonomy.md` and the parameter model in
> `docs/Tier1_Normative/axes.md`. The *sectional* (toccata, fantasia) and *variation* Forms
> listed as "planned" were deleted outright by the VM migration — see the `MODELS` comment and
> `docs/Tier3_Design/vm_migration.md` §5.6, which records the genre line that restores each.

### 3b — Design Documents

| Document | Content |
|---|---|
| `pair_design.md` | Pair structure, CS derivation, invertibility |
| `pair_rules.md` | Consolidated pair constraints (hard/soft/preference) |
| ~~`exordium_design.md`~~ | Opening section design — **archived** to `docs/archive/`; the live contract is Tier4 `exordium_recipe.md` |
| ~~`pitch_realization.md`~~ | Pitch pipeline: tessitura, voice separation, octave placement — **no such file anywhere in the repo, `docs/archive/` included** (marked 2026-09-14): never written, not moved. The live authority is `register_authority.md` (APPROVED 2026-08-27) executed per `docs/Tier4_Specs/register_authority_specs.md`; voice→instrument seating is `voice_layout_unify.md` + `voice_instrument_model.md` |
| `harmonic_grammar_campaign.md` | The fifths-fabric rework: measurements, analysis gates, build order, checks — **superseded for direction 2026-08-05**; kept as the measurement log and the record of what was tried |
| `planner_authority.md` | **The live design** — what to build and who decides what. `planner_authority_measurements.md` holds every number; `planner_authority_rejected.md` holds what must not be re-proposed |

> **Scope note 2026-09-14.** This 3b table names five documents; `docs/Tier3_Design/` holds 66.
> It is a sample, not an inventory. The live routes are CLAUDE.md's read-when table and
> `todo.cmd`; each package's `_readme.md` is the route from a document into the code.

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
