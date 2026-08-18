# Retiring `subject_generator` (the old kopfmotiv/cell/gesture engine) + `subject_gestures`

**Status:** SCOPE — not started. This is the plan; each phase is its own session with its own
ear-gate. **Nothing is deleted until the DCP path is lifted off the old code (Phase 0) and a
replacement subject source is ear-approved (Phase 1).**

**Goal.** The hand-authored, template-driven subject engine (`src/subject_generator/`'s
kopfmotiv/cell/CP-SAT/gesture machinery) and its curated gesture vocabulary
(`data/subject_gestures/head_gestures.yaml`) are superseded by two corpus-grounded subject
sources — the **DCP counterpoint solver** (`src/counterpoint/` + the `subject_dcp_*` bridge)
and the **mined real-Bach pairs** (`subject_mining/`). Retire the old engine, keeping BOTH new
sources as first-class, **operator-selectable** options.

---

## 1. What `subject_generator` actually is — three layers, not one

14,457 LOC across 113 modules, in three distinct layers (full module manifest in §5):

| Layer | Modules | LOC | Fate |
|---|---|---|---|
| **OLD generator** — kopfmotiv / cell / CP-SAT `solver` / continuation / countersubject / transform / scorer / objective / codetta / zones | 73 | ~10,200 | **remove** (Phase 4) |
| **DCP bridge** — `subject_dcp_*` (glue from the DCP brief to `counterpoint.*`) | 15 | ~1,930 | **keep** — but sever from OLD first (Phase 0) |
| **SHARED infra** — `subject_writer*` (MIDI/serialisation), `subject_checker*`, `subject_library*`, `answer_generator`, `__init__` | 25 | ~2,330 | **keep / relocate** |
| `data/subject_gestures/` + `theory/gestures*` + `gesture_pool_bias` plumbing | — | ~500 | **remove** (Phase 3) |

Two facts make retirement possible at all:

- **`src/counterpoint/` never imports `subject_generator`.** Its `__init__` states it, and
  `answer.py`/`select.py` carry only provenance comments ("COPIED"/"ADAPTED"). The new solver is
  clean by ruling — removing the old core cannot touch it.
- **`subject_mining` (`MinedSubjectSource`) imports nothing from `subject_generator`** — it is
  already an old-free subject source, usable as an audition option today.

---

## 2. The pivotal constraint: the DCP bridge is NOT yet independent of the old generator

The DCP path was built *on top of* the old engine — `subject_dcp_search` "replaced collect_pairs'
pair-production core" but still leans on the old solver/generate/stretto helpers. Eight live
edges cross from the KEEP set into the OLD set; each must be severed (relocated, reimplemented,
or repointed at an existing copy) **before** the OLD bucket can be deleted:

| OLD module (KEEP-blocking) | DCP consumer | Disposition |
|---|---|---|
| `layer1_harmony` (harmonic-skeleton build/enumerate) | `subject_dcp_bridge`, `subject_dcp_pool` | relocate to the DCP/counterpoint side |
| `subject_stretto` (stretto offsets) | `subject_dcp_search`, `subject_dcp_output` | relocate |
| `solver.FixedVoice` (one type) | `subject_dcp_search` | extract the type to a small keep-module |
| `generate`, `generate_stretto_rank` | `subject_dcp_search` | extract the used slices |
| `generate_statement_gate` | `subject_dcp_certify` | extract the used slice |
| `countersubject_rhythm_life` | `subject_dcp_search` | relocate |
| `answer_generator` (SHARED, but itself imports OLD `generate_candidate_cascade` + `kopfmotiv_evaluate`) | `subject_dcp_answer` | **repoint to `counterpoint.answer`** (already a clean copy) |

That last row is the template for several severings: `counterpoint/` already re-implemented the
answer generator and the kopfmotiv scorer as clean copies, so some cuts are "point the DCP glue
at the counterpoint copy and drop the old import," not a fresh rewrite.

**This severing (Phase 0) is the hard, non-obvious majority of the work.** The other phases are
mechanical once the KEEP set imports nothing from OLD.

---

## 3. The subject-source contract, and the OPTION requirement

`ImitativeModel.generate_pair(subject_source=DEFAULT_SUBJECT_SOURCE)` injects a `SubjectSource`
(`subject_source.py`, a `Protocol` with `.generate(brief) -> GeneratedSubjectPair`). Today
`DEFAULT_SUBJECT_SOURCE` lazy-imports `subject_generator.generate.generate` — **the live compose
pipeline runs on the old engine.**

Operator requirement (2026-08-18): the replacement must be a **selectable option so both new
sources can be auditioned by ear**, not a hard flip. Design:

- **Three co-existing sources** during the transition, all behind the one `SubjectSource` port:
  - `DcpSubjectSource` — wraps `subject_dcp_bridge` (brief -> pairs; pick one by seed). *(new,
    Phase 1, depends on Phase 0)*
  - `MinedSubjectSource` — real Bach pairs from `data/mined_subjects` *(exists, old-free today)*.
  - `LegacySubjectSource` — the current old-generator path *(kept through the transition, deleted
    at Phase 4)*.
- **A selector** resolves the active source from an explicit knob — a `brief`/config field or an
  env selector (e.g. `SERENDA_SUBJECT_SOURCE=dcp|mined|legacy`) — so the SAME brief composes
  through each and the operator A/Bs the rendered results. Default stays `legacy` until the ear
  picks a winner.
- **Post-retirement both new sources remain registered.** Retirement removes only `legacy` (the
  OLD engine); `dcp` and `mined` stay as standing, ear-selectable options — both are
  corpus-grounded and old-free.

---

## 4. Phasing (each phase = one session, its own gate)

0. **Sever DCP <-> OLD** *(the crux)* — relocate/extract/repoint the eight §2 edges so every
   `subject_dcp_*` module imports nothing from the OLD bucket. Gate: the DCP library build +
   render still produce byte-identical output (before/after baseline), and `import counterpoint`
   / the DCP tools pull in no OLD module.
1. **Selectable subject source** — build `DcpSubjectSource`; add the selector (dcp/mined/legacy);
   **ear-gate**: compose the same brief through all three, audition the renders.
2. **Relocate `subject_writer*`** (MIDI/serialisation infra, ~10 external importers in
   `exordium/`, `chromatic/`, `realizer/`, `driver_*`) to a neutral home (`src/midi/` or
   `src/common/`); repoint importers. Gate: renders unchanged.
3. **Cut `subject_gestures`** — delete `data/subject_gestures/`, `theory/gestures*`, and the
   `gesture_pool_bias` plumbing (reached only by OLD `generate` + `kopfmotiv_archetype`, plus a
   few dormant references in `theory/sg_constants`, `composition_model/imitative`,
   `corpus/pipeline/bridge`, `common/constants_form`). Well-isolated.
4. **Delete the OLD bucket** (~10,200 LOC, 73 modules) + `LegacySubjectSource` + the old-core
   tests. Migrate the stray external users of old internals first: `composition_model/
   device_schedule_cells`, `realizer/spun_rosalia`, and `exordium/exordium_cell_parade` all
   import OLD `cells`/`spun_cell`.
5. **Docs sweep** — `_readme` files, CLAUDE.md, this doc's status -> done.

---

## 5. Module manifest (bucketing)

**DCP bridge (15, KEEP):** subject_dcp_answer, _bridge, _brief, _campaign, _certify, _entry,
_output, _pool, _progress, _render, _report, _report_survivor, _run, _search, _stats.

**SHARED (25, KEEP / relocate):** answer_generator; subject_checker(_pitch/_treatments/_voices/
_cells); subject_library(_consonance/_cs2/_validation/_yaml); subject_writer(_shared/_midi/
_events/_events_cells/_yaml/_yaml_fields/_yaml_tables/_stats/_stats_agg/_stats_report/_stats_tail/
_cli); __init__. *(Several `subject_writer_*` and `subject_checker_cells` currently import OLD
`subject_stretto`/`cells`/`generate`; those imports are cut or the helper inlined during the
relevant phase.)*

**OLD generator (73, REMOVE):** kopfmotiv(_archetype/_evaluate/_filters/_search_pool/
_search_select/_sequence/_viewpoints), km_types, objective_kopfmotiv_score; cells(_extract/
_pairing/_types), cell_tables(_cell_selection/_pair_tables/_tick_geometry), subject_cell_b;
transform(_catalogue/_consonance/_cs_kopfmotiv/_result); continuation(_replay/_rhythm_splits/
_solver_context/_split_solve); countersubject(_dud_beats/_realised_gate/_rhythm_life/_scoring/
_solve); cs_contributions(_dissonance/_parallel/_suspension); solver(_contour_span/
_degree_constraints/_objective_bonuses/_objective_figure/_pitch_level/_seam/_seam_parallel/
_spine/_tables), solve_pool; generate(_candidate_assembly/_candidate_cascade/_seed_context/
_seed_setup/_statement_gate/_stretto_rank); objective(_pair_consonance/_pair_quality/_ranking/
_transform_counts); subject_scorer(_cells/_harmony/_melodic/_onsets/_stretto); subject_stretto;
spun_cell; layer1_harmony; zones; codetta.

---

## 6. Risks & magnitude

- **~10.7k LOC removed, ~2k severed/relocated, ~44 test files touched, ~30 external importers
  repointed, 2 ear-gates.** Multi-session.
- **Phase 0 is the risk concentration** — the DCP path silently depends on OLD behaviour
  (`layer1_harmony` skeletons, `subject_stretto` offsets, `solver.FixedVoice`, three `generate`
  slices). A before/after byte-identity baseline on the DCP library build is the safety net.
- **`subject_writer` is load-bearing shared infra**, not part of the generator — its removal must
  be decoupled (Phase 2) or unrelated render paths break.
- **Do not delete before the ear picks.** `legacy` stays until Phase 1's audition chooses dcp or
  mined as the standing default; only then does Phase 4 remove the old engine.

---

## 7. Open decisions

- **Selector mechanism** — env var (`SERENDA_SUBJECT_SOURCE`), a `brief`/config field, or a
  composition-model registry entry. (Recommend a resolved-brief field so it travels with the
  compose request and is auditable.)
- **`subject_writer*` relocation home** — `src/midi/`, `src/common/`, or a new `src/notation_io/`.
- **Whether `mined` or `dcp` becomes the standing default** after the audition — deferred to the
  ear at Phase 1.
