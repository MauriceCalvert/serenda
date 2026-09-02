# Retiring `subject_generator` (the old kopfmotiv/cell/gesture engine) + `subject_gestures`

**Status:** DONE (session 2026-08-19, branch `s/sg-retire`; landed on `master` @128812bf,
2026-08-19). Phase 1 @8c6b1b97. Phases 2 & 3 @123379e1 (DCP↔OLD severed, byte-identical DCP build;
`subject_writer*` → `src/midi/`). Phase 5a @d5fceccf (prelude cell retired to the mined vocab +
variety-first draw, ear-approved). **Phases 4 + 5b + 6** (this final commit): the OLD kopfmotiv bucket
(73 modules) + 21 old-core tests deleted; the head-gesture vocabulary cut (`GestureSeed` kept); the
`device_schedule_cells` generator branch pruned and the `cell_source`/`cell_kind` defaults flipped to
`mined`/`figure`; the OLD-engine demo/dev tools (`subject_writer_cli`, `exordium_writer_cli`,
`leap_sweep`, `subject_stats` + entries) retired; docs swept. **The whole retirement is re-scoped from
the original plan by three rulings this session (see the callout).** Verified: the live tree composes
prelude + invention with ZERO OLD modules at runtime; DCP build byte-identical; lawcheck + tests green.

> **OUTSTANDING (flagged, not done):** the lab "Subjects" audition tab (`tools/lab/subject_runner.py`
> + its `tools/lab/lab_core.py` spawn) still imports the deleted OLD generator, so that tab will fail.
> Moot as of the operator's 2026-09-03 ruling that **the lab will be rewritten from scratch** — the
> whole `tools/lab/*` tree is left untouched until then. Nothing on the compose/render pipeline
> depends on it. Minor: a handful of provenance
> docstrings in the keep-modules and reference docs (`corpus/reference/subject_gestures.md`,
> `gesture_design.md`, `gesture_extraction.md`) still name retired modules as history.

> **Two premises the live code refuted (2026-08-19):**
> 1. *Phase 4* — `theory/gestures*` is NOT gesture-vocabulary-only: it exports `GestureSeed`
>    (defined in `gestures_seed_build.py`), imported by the LIVE surface engine
>    (`surface/arioso_fill`, `surface/melody_fill`, `surface/surface_deploy`, `surface/surface_render`,
>    `analysis/proof/opening_cell_pin`). **Ruling:** SPLIT — keep `GestureSeed`, cut only the head-gesture
>    vocabulary (`load_head_gestures`, `gesture_seeds`, `data/subject_gestures/`, the `GESTURE_POOL_BIAS`
>    plumbing).
> 2. *Phase 5* — the OLD bucket is NOT dead once the DCP subject source is severed: the LIVE
>    device-schedule/prelude engine (`composition_model/device_schedule_cells`, imported by
>    `device_schedule_geometry/_model/_seat` and `prelude_arch`) draws cells from
>    `spun_cell.{subject_cell_request, figure_cell_request, generate_subject_cell}`, and `spun_cell`
>    pulls OLD `km_types` + `kopfmotiv.search_kopfmotiv` — the whole kopfmotiv engine. Deleting OLD
>    breaks live composition. **Ruling:** REIMPLEMENT device-schedule cell generation on the
>    counterpoint/DCP engine, THEN delete OLD. This is its own design session with its own ear-gate.
>    It also unblocks Phase 4's vocab cut (whose users are those OLD modules) and Phase 6.
>    Also on the OLD-delete path: `exordium_cell_parade` uses `cells.Cell`; and `exordium_writer_cli`,
>    `tools/lab/subject_runner`, `tools/leap_sweep` still call OLD `generate.generate` (repoint to the
>    DCP source or retire).

**Goal.** The hand-authored, template-driven subject engine (`src/subject_generator/`'s
kopfmotiv/cell/CP-SAT/gesture machinery) and its curated gesture vocabulary
(`data/subject_gestures/head_gestures.yaml`) are superseded by ONE corpus-grounded subject
source — the **DCP counterpoint solver** (`src/counterpoint/` + the `subject_dcp_*` bridge).
Retire the old engine entirely; the legacy source is **not** a kept option.

The alternative `MinedSubjectSource` (real-Bach pairs, formerly `subject_mining/`) has been
**dropped** (operator ruling 2026-08-18): it was unwired (test-only), major-key/simple-metre
only, 3 fixtures — not worth wiring as a second source when the DCP solver is key/mode-free and
universal. Its Mined modules + `data/mined_subjects/` are deleted; the shared `.note` parser it
carried is relocated to `common/note_parse.py` (the checker uses it — A009 keeps it out of the
upstream `corpus` package).

---

## 1. What `subject_generator` actually is — three layers, not one

14,457 LOC across 113 modules, in three distinct layers (full module manifest in §5):

| Layer | Modules | LOC | Fate |
|---|---|---|---|
| **OLD generator** — kopfmotiv / cell / CP-SAT `solver` / continuation / countersubject / transform / scorer / objective / codetta / zones | 73 | ~10,200 | **remove** (Phase 5) |
| **DCP bridge** — `subject_dcp_*` (glue from the DCP brief to `counterpoint.*`) | 15 | ~1,930 | **keep** — sever from OLD (Phase 2) |
| **SHARED infra** — `subject_writer*` (MIDI/serialisation), `subject_checker*`, `subject_library*`, `answer_generator`, `__init__` | 25 | ~2,330 | **keep** — `subject_writer*` -> `src/midi/` (Phase 3) |
| `data/subject_gestures/` + `theory/gestures*` + `gesture_pool_bias` plumbing | — | ~500 | **remove** (Phase 4) |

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

**This severing (Phase 2) is the hard, non-obvious majority of the work.** The other phases are
mechanical once the KEEP set imports nothing from OLD.

---

## 3. The subject-source contract (single source: DCP)

`ImitativeModel.generate_pair(subject_source=DEFAULT_SUBJECT_SOURCE)` injects a `SubjectSource`
(`subject_source.py`, a `Protocol` with `.generate(brief) -> GeneratedSubjectPair`). Today
`DEFAULT_SUBJECT_SOURCE` lazy-imports `subject_generator.generate.generate` — **the live compose
pipeline runs on the old engine.**

The retirement replaces it with **one** source; the legacy (old-generator) source is EXCISED and
`MinedSubjectSource` is dropped (§ Goal). Design (decisions locked, §7):

- **`DcpSubjectSource` — the sole `SubjectSource`.** It selects a pair from a **committed DCP
  subject library** (§3.1) by brief -> frame-config -> seed, then realises it to the brief's key.
  NOT a live per-brief solve (which grinds minutes), and NOT the gitignored search scratch.
  Key/mode-free, so with a covering library it serves the **whole brief space**. *(new — the
  library and the source both need building; see §3.1)*
- **`_DefaultSubjectSource`/the `subject_generator.generate` route is DELETED** from
  `subject_source.py`; `DcpSubjectSource` becomes `DEFAULT_SUBJECT_SOURCE`. The `subject_source`
  field could carry a source name for future alternatives, but there is only one today — no
  selector is built until a second source exists.
- **Excising the legacy SOURCE ≠ deleting the old MODULES.** The compose pipeline stops routing
  through the old engine as soon as `DcpSubjectSource` is wired (a source-port change); the 73 OLD
  modules physically remain until the DCP path is severed from them (Phase 2) and they are deleted
  (Phase 5). "Legacy excised" is done at the source port up front; the dead code is swept later.
- **Ear-gate:** with no `mined` to A/B against, Phase 1's audition is DCP against the OLD engine's
  renders as a reference — does the DCP source compose pieces at least as good before legacy goes.

---

## 3.1 Where the composer draws DCP subjects from (the store)

**Today: nowhere.** `tools/dcp_subject_search.py` writes `output/subjects_dcp/` (per-run
`.note`/`.yaml`/manifest), and that path is **gitignored scratch** — a fresh checkout has none of
it and it is not indexed for selection. There is no committed DCP library and no `DcpSubjectSource`.
This is the gap that must close before `DcpSubjectSource` can exist.

The store is the same idea as the (now-dropped) mined fixtures — a committed set of pairs the
source selects by seed — with one extra axis because DCP subjects are **frame-parameterised, not
key-carrying**:

- **A committed library `data/counterpoint/subjects/`** — beside `subject_geometry.yaml`, so the
  counterpoint solver's INPUT constants and its OUTPUT subject library share one home. Curated DCP
  survivors serialised as `.note`/`.yaml` + the `dcp_search_results.yaml` manifest (which already
  carries each survivor's subject/CS/stretto/invertibility in full), tracked in git.
- **Indexed by frame config.** A DCP subject is key/mode-free but tied to a frame — metre, bar
  count, harmonic rhythm, mode — exactly the `<metre>_<bars>bar_<hr>` subfolders the search already
  emits, plus mode. Stored under those subfolders. `DcpSubjectSource` resolves the brief's
  `(mode, metre, harmonic_rhythm, n_bars)` -> the matching subfolder -> reads its manifest -> picks
  by `seed % len` -> realises to `brief`'s key. (The brief carries all four fields already.)
- **Promoted, not scratch.** `dcp_subject_search`'s raw sweep stays in gitignored
  `output/subjects_dcp/` (exploratory — many tuning runs); an offline step curates/certifies and
  **promotes** the chosen survivors into `data/counterpoint/subjects/` with a `provenance.json`
  (the repo's mined-artifact pattern, cf. `figure_recipes`). The committed promoted subset — not
  the scratch — is what the composer draws from.
- **Coverage is the entry condition.** The library must hold subjects for **every frame config the
  compose pipeline issues**; a config with no entry has no subject, and — since DCP is now the SOLE
  source — nothing backfills. Enumerate the pipeline's frame configs and confirm the promoted
  library covers them all before Phase 1 lands. This makes concrete the "DCP covers every brief"
  gate in §6.

Store home **decided** (operator 2026-08-18): `data/counterpoint/subjects/` — the composer's
subject source must be committed and versioned, NOT read from the gitignored `output/` scratch,
and it belongs with the counterpoint solver's other data (`subject_geometry.yaml`). This is
unrelated to `data/mined/`, the analysis pipeline's grammar/vocab home for COMPOSITION (planner,
device-schedule), which stays put.

---

## 4. Phasing (each phase = one session, its own gate)

The audition comes FIRST (the DCP source works today even while still importing OLD — the OLD
modules are only deleted at the end). The severing is a prerequisite for *deletion*, not for
*use*, so it moves after the audition.

1. **Build the DCP store, wire the source, EXCISE the legacy source.**
   (a) **Build + promote the committed DCP library** `data/counterpoint/subjects/` (§3.1): run
   `dcp_subject_search` over every frame config the pipeline issues, curate/certify, promote the
   survivors with a `provenance.json`. Entry condition: coverage of all issued frame configs.
   (b) `DcpSubjectSource` resolves brief -> frame-config -> seed against that library and realises
   to key. (c) **Delete `_DefaultSubjectSource`/the `subject_generator.generate` route** from
   `subject_source.py`; `DcpSubjectSource` becomes `DEFAULT_SUBJECT_SOURCE`. **Ear-gate**: compose
   briefs through the DCP source and against the OLD engine's renders as a reference; confirm the
   DCP source is at least as good before legacy goes. *(The old MODULES still exist — the DCP path
   imports them until Phase 2 — but nothing routes through the old engine as a subject source.)*
2. **[DONE 2026-08-19]** **Sever DCP <-> OLD** *(the crux)* — relocated/extracted/repointed the §2
   edges (SEVEN live, not eight: edge 8's premise was stale — `answer_generator` imports no OLD) so
   every `subject_dcp_*` module imports nothing from the OLD bucket. New keep-modules
   `subject_dcp_{fixedvoice,harmony,stretto,rhythm_life,stretto_rank,statement_gate}`; OLD paths kept
   as re-export shims until Phase 5. Gates GREEN: DCP build byte-identical; DCP tools import no OLD.
3. **[DONE 2026-08-19]** **Relocate `subject_writer*`** (13 modules) to **`src/midi/`** (package
   `midi`); repointed every importer (`exordium/`, `chromatic/`, `driver_*`, `subject_library`, the
   DCP path). Gate GREEN: DCP build byte-identical, all importers clean. *(NOTE: `midi/subject_writer_cli`
   still imports OLD `generate` — cut in Phase 5 with the OLD-tool repoint.)*
4. **[RE-SCOPED — see the callout at the top]** **Cut the head-gesture VOCABULARY** — delete
   `data/subject_gestures/`, the vocabulary loaders (`load_head_gestures`, `gesture_seeds`) and the
   `GESTURE_POOL_BIAS` plumbing (`theory/sg_constants`, `composition_model/imitative`,
   `corpus/pipeline/bridge`, `common/constants_form`). **KEEP `GestureSeed`** — the live surface engine
   uses it. Entangled with Phase 5: the vocabulary's live users are the OLD modules Phase 5 removes.
5. **[RE-SCOPED — its own design session + ear-gate]** **Reimplement device-schedule cell generation
   on the counterpoint/DCP engine**, THEN delete the OLD bucket (73 modules) + the Phase-2 shims +
   the old-core tests. The live migration surface: `composition_model/device_schedule_cells`
   (`spun_cell` → `kopfmotiv`), `exordium/exordium_cell_parade` (`cells.Cell`), and the OLD
   `generate.generate` callers `exordium/exordium_writer_cli`, `tools/lab/subject_runner`,
   `tools/leap_sweep` (repoint to the DCP source or retire).
6. **Docs sweep** — `_readme` files, CLAUDE.md, this doc's status -> done.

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
  repointed, 1 ear-gate (Phase 1 audition).** Multi-session.
- **Legacy is excised before the OLD modules are gone.** Phase 1 removes the old-generator route
  from `subject_source.py`, so the compose pipeline immediately depends on the DCP source ALONE —
  and DCP is now the SOLE source (Mined dropped), so nothing backfills a brief it cannot serve.
  Build + promote a covering DCP library FIRST; treat "DCP covers every brief the pipeline issues"
  as Phase 1's hard entry condition.
- **Phase 2 (severing) is the risk concentration** — the DCP path silently depends on OLD
  behaviour (`layer1_harmony` skeletons, `subject_stretto` offsets, `solver.FixedVoice`, three
  `generate` slices). A before/after byte-identity baseline on the DCP library build is the safety
  net. This is only a *deletion* prerequisite — the audition (Phase 1) runs with DCP still
  importing OLD.
- **`subject_writer` is load-bearing shared infra**, not part of the generator — its relocation
  (Phase 3, -> `src/midi/`) must be decoupled from the OLD deletion or unrelated render paths break.

---

## 7. Decisions

- **Single source: DCP** (operator ruling 2026-08-18). `MinedSubjectSource` is dropped (unwired,
  major-key-only); `data/mined_subjects/` + the Mined modules deleted, the shared `.note` parser
  relocated to `common/note_parse.py`. No selector is built while there is one source (the
  `subject_source` field can carry a name later if a second source appears).
- **Legacy source EXCISED** (operator ruling 2026-08-18) — no legacy option, no legacy default;
  `DcpSubjectSource` becomes `DEFAULT_SUBJECT_SOURCE`.
- **DCP store home — `data/counterpoint/subjects/`** (operator ruling 2026-08-18): committed and
  versioned, beside `subject_geometry.yaml`, NOT the gitignored `output/` scratch. Unrelated to
  `data/mined/` (analysis grammar for composition, stays).
- **`subject_writer*` relocation home — `src/midi/`** (operator ruling 2026-08-18).
- **Phase 4 SPLIT, not wholesale delete** (operator ruling 2026-08-19). `theory/gestures.py` exports
  `GestureSeed` (the live surface engine's contour type) alongside the retired head-gesture vocabulary.
  Keep `GestureSeed`; cut only `load_head_gestures` / `gesture_seeds` / `data/subject_gestures/` and the
  `GESTURE_POOL_BIAS` plumbing. The original "delete `theory/gestures*`" was refuted by the live import
  graph.
- **Phase 5 REIMPLEMENTS, does not merely delete** (operator ruling 2026-08-19). The OLD
  `spun_cell` → `kopfmotiv` engine is not dead after the DCP subject source is severed — the live
  device-schedule/prelude path (`device_schedule_cells`) still draws cells from it. Reimplement
  device-schedule cell generation on the counterpoint/DCP engine (its own design session + ear-gate),
  THEN delete OLD. This is the true unblocker for Phases 4 and 6.
