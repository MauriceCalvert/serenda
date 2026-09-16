---
id: 375
slug: excision-leftovers-in-code-and-data
severity: medium
disposition: implemented
scope: data.taxonomy
rules: []
blocked_by: []
---

## Problem

The August excisions removed engines but left data, knobs and prose that still point at them.
They were the M010 roster cull (ca21c0b0), the six Form families (eef62753), FigurationModel
(ea2e17f3), the ritornello Form (76c3e711) and the kopfmotiv engine (128812bf). The #0371 guide
re-harvest surfaced these; each item marked verified was checked against the tree on 2026-09-15,
after master 5a93f623. That commit already retired `figure_trading`, `harmonic_shape` and
`da_capo`, and filed the surface algebra's throwing opt-in as #0372, so neither is repeated here.

**Functional**

- **The assemblies cannot compose (verified).** `data/taxonomy/suites.yaml` names five culled
  presets. `suite` is [allemande, courante, sarabande, minuet], `partita` is [prelude, allemande,
  sarabande, gavotte], `florence` is allemande / sarabande / sicilienne / gigue. None of
  `data/genres/{allemande,courante,gavotte,sicilienne,gigue}.yaml` exists, and
  `src/assembly/suite_composer.py` composes each movement by preset name.
  **Ruled 2026-09-15: PARKED.** `compose_suite` now refuses a suite naming a missing preset before
  composing any movement (`_assert_movements_composable`), and `assembly_test` pins that refusal.
  Un-parking means rebuilding a movement list on live presets and restoring the key-unity, order,
  fault-clean and contrast checks the parking removed.
- **`data/taxonomy/legality.yaml` still lists 15 occasions with no preset (verified).** They are
  allemande, aria, canzona, capriccio, courante, fantaisie, fughetta, fugue, gavotte, gigue, loure,
  passepied, ricercar, rigaudon and sicilienne. A culled preset raises FileNotFoundError at
  `resolve_genre` (ca21c0b0). Separately, `VALID_IDIOMS` keeps seven idioms no live Form admits:
  chromatic, scalar, pedal, suspension_chain, bariolage, arioso, fortspinnung.
- **The cadence policy is out of date (verified).** `data/cadences/policy.yaml:39` keeps a
  `slots_by_model` row for the deleted `figuration` Form. It has none for `canon`, `canon_engine`,
  `device_schedule` or `prelude_arch`.
  **Done 2026-09-15:** the `figuration` row is removed. The missing rows are not a fallback: the
  table has no production reader (Analysis 2026-09-15), which is an operator question.
- **Inert knobs are still validated and documented.**
  - `bass_idiom`: **resolved 2026-09-15 (survey tranche D).** Retired with the `spun_thread`
    renderer, its only reader; `brief_resolver_genre._RETIRED_KNOBS` refuses it and
    `tests/brief_retired_knob_test.py` pins the refusal.
  - `codetta`: mandatory, but read by nothing since 128812bf.
  - `archetype_bias_refinement`: never had a reader.
- **An orphan constant (verified).** `FIGURATION_CHROMATIC_PATTERN` (`constants_figuration.py:218`)
  is only re-exported by `constants.py`. **Done 2026-09-15:** deleted with its re-export.

**Prose in code and data** (same root, no behaviour). **Done 2026-09-15**, every item below.
`tools/compose.py` was mostly fixed on master already (f7e3cfa3); its remaining `--occasion`
`fugue` example, stale `--realizer` help and non-existent `--subject` stem example are corrected.
`briefs/prelude_probe.yaml` was already correct on master.

- `tools/compose.py`: the docstring and the `--form` / `--idiom` / `--bars` help still demonstrate
  `--genre fortspinnung`, `--form figuration`, `variation` and `prelude_fortspinnung`.
- Docstrings and trace text still describing excised machinery as current:
  - `emission/emit.py`
  - `realizer/realize_spun_delegate.py:13-16`
  - `realizer/spun_cell.py:20-23`
  - `surface/surface_deploy.py:7-10`
  - `surface/surface_rhythm.py`
  - `exordium/exordium_writer.py:1-15`
  - `exordium/exordium_events.py`
  - `brief/brief_resolver_affect.py:82-85`
  - `brief/brief_resolver_genre.py` (the voice_count 4 justification)
  - `imitative` trace ("kopfmotiv seeded by head gesture")
- Data headers:
  - `data/genres/minuet.yaml` ("only the figuration Form is idiom-wired")
  - `data/consorts/harpsichord4.yaml` (the fortspinnung Vordersatz)
  - the `base_recipes.yaml` comments
  - `prelude_probe.yaml` (composition_model figuration)
- Readmes:
  - `src/composition_model/_readme.md` still lists `ritornello_model.py`;
  - the `legality.yaml` header says "(the 5 models)";
  - the `periodic.py` docstring names the culled dances;
  - `data/genres/_readme.md` says "the eight current presets" (17 exist) and omits `canon_engine`.

## Update 2026-09-15 (survey tranche A3): more sites of the same root

The survey's A3 doc-status sweep repointed or annotated citations of retired design docs and
corrected status lines. It left the prose this finding owns alone, even where it sits next to an
edited line, and dropped its one draft that duplicated an item above (the ritornello row of
`src/composition_model/_readme.md`). Each site below was read in the tree on 2026-09-15.

**More prose that describes the excised figuration / variation Forms or culled genres as current**
(**done 2026-09-15**, every item)

- `src/composition_model/base.py`: the `PlanSpans` docstring ("the figuration model does the
  reverse") and `reprise_bars` ("the through-composed imitative and figuration models").
- `src/common/domain_brief.py`, the `composition_model` comment: `"figuration" is the prelude`.
- `src/common/domain_form.py`, the `figurations` comment: "the figuration model carries its body
  here".
- `src/brief/brief_resolver_journey.py`, `_resolve_exordium`: "a prelude opens cold on figuration".
- `src/common/constants_figuration.py`: the module docstring and the `# Figuration model -- the
  prelude` header; the section header "Variation / ground surface (the chaconne, M3)" names an
  excised Form (`GROUND_DEGREES` under it is still read by `brief_resolver.py`).
- `src/planner/plan_invariants.py:133`: "The figuration model's invariant set".
- `src/composition_model/imitative.py:62`: "invention / ricercar INTERWEAVE".
- `src/composition_model/device_schedule_vm_route.py:1-10`: every non-VM span "stays on
  `render_figuration`", which T10 deleted (`ea2e17f3`).
- `docs/Tier2_Architecture/compose_pipeline.md`, Stage 2: "(imitative, figuration, periodic,
  variation, chordal)".
- `src/composition_model/_readme.md` also omits the registered `CanonEngineModel`.

**Dead code the excisions left** (**done 2026-09-15**, both items)

- `planner.plan_invariants.validate_variation_invariants`: no caller but the `formal_planner`
  re-export, and the variation Form is excised.
- `SolverResult.grid` (`src/episode/solver_types_data.py`): no production path sets it (only
  `common/testing/service_builders.py` does). Its comment's design doc and function model are gone.

**Two more pruned design docs still cited as live** (**done 2026-09-15**: all 17 lines annotated)

`prelude_probe.md` and `periodic_probe.md` were pruned at `6d27e2b8` with `genre_pluralism.md`, but
18 lines cited them, most inside the figuration prose above. The Tier-1 one (`laws.md` L010) was
dropped by operator ruling 2026-09-15; the other 17 remain:

```
git grep -n "periodic_probe.md\|prelude_probe.md" -- src tests tools data docs/Tier1_Normative docs/Tier2_Architecture
```

## Repro

```
ls data/genres/allemande.yaml data/genres/gigue.yaml
git grep -n "figuration:" data/cadences/policy.yaml
git grep -n "FIGURATION_CHROMATIC_PATTERN" -- src tools tests
git grep -n "bass_idiom" -- src
git grep -nE "fortspinnung|--form figuration|variation" tools/compose.py
```

- The `ls` fails on both presets, yet `suites.yaml` names them.
- The `FIGURATION_CHROMATIC_PATTERN` grep shows only the definition and the re-export.
- The `bass_idiom` grep now shows only the retirement entry and a docstring (resolved 2026-09-15).

## Why its own session

Each functional item needs a decision, not a deletion. The additive ruling applies to all three:

- Are the assemblies rebuilt on live presets, or retired with their occasions? *(Ruled 2026-09-15:
  parked; see the functional item.)*
- Does legality keep occasions that have no preset?
- Are the remaining inert knobs wired, or retired the way 5a93f623 retired three?

That is an operator conversation across several subsystems, too big to fold into a guide fix.

## Analysis 2026-09-15 (prose and dead-code pass; commit pending operator approval)

**Root.** The August excisions deleted engines and Forms without sweeping the prose, data comments,
re-exports and fields that described them. Nothing here changed behaviour. The prose said the
wrong thing, and the dead code was unreachable.

**Done** (branch `s/f0375-excision-leftovers`, uncommitted):

- **Prose.** Every item under *Prose in code and data* and the A3 update's prose list now states
  what the live code does, checked against the source rather than deleted. For example:
  - which models plan FigurationSpec spans (periodic, device_schedule, prelude_arch, and the canon
    ground cycles);
  - which models load an exordium (imitative only);
  - `device_schedule_vm_route` is VM-only, and `legacy` is refused at the first span;
  - `emit.py` names its live callers (`gait_span`, `gait_dev_span`, `realize_dialogue`);
  - the exordium writer is a facade, and its demo CLI went at 128812bf;
  - the surface family is dormant (#0372);
  - the imitative `L1 Subject` trace reads `gesture <string>`, with no "kopfmotiv seeded ... (Phase S S1)".

  Other corrections:
  - `data/genres/_readme.md` had wrong defaults: `cell_source` defaults to `mined`, `cell_kind`
    to `figure`, and `legacy` is refused.
  - Its preset count now reads seventeen, and `canon_engine` joins its `form` list.
  - `canon_engine_model.py` is added to `src/composition_model/_readme.md` and the ritornello row
    is removed.
  - `vm_migration.md`'s dead-item row 2 is struck.
- **Citations.** The 17 `prelude_probe.md` / `periodic_probe.md` lines carry "design doc retired
  at 6d27e2b8", following the A3 house style. `piece_checker_chromatic` also points at the live
  authority, `laws.md` L010's figural amendment.
- **Dead code.**
  - `FIGURATION_CHROMATIC_PATTERN` and its re-export are deleted.
  - `validate_variation_invariants` and its `formal_planner` re-export are deleted.
  - `SolverResult.grid` is deleted, with its `a_solver_result` parameter. It had one production
    reader (`render_repetition_store`) but no production setter: the four constructors in
    `render_seams`, `solver_pair` and `solver_path` never pass it. The reader always took the input
    grid, so it now reads that grid directly.
- **Cadence policy.** The `figuration` row is gone and `cadence_policy_test` iterates the live
  rows.

**Evidence.**

- Prediction: no notes change, and the `.trace` changes only in the `L1 Subject` line.
- Test: invention C/1000 composed before and after the edits.
- Result: `.note`, `.mid` and `.human.mid` are byte-identical; the `.trace` differs in that one
  line only; 37 bars, 542 notes, 0 errors.
- The targeted tests pass (20 files, 204 tests), and lawcheck `--new-only` is clean on every
  changed module.

**`slots_by_model` has no production reader.**

- Two load-time checks read it (`cadence_policy_load._parse_slots_by_model` and `_cross_validate`).
  The first requires known slots and `final`; the second requires every slot in the union of rows
  to be renderable.
- `cadence_policy_select.slots_for_model`, the only per-model reader, is called only by
  `tests/cadence_policy_test.py`.
- Placement is decided elsewhere. `cadence_planner` calls `assign_slot` by role and tension, and
  the periodic model places `double-bar` itself.
- So a Form with no row (canon, canon_engine, device_schedule, prelude_arch) raises no error and
  gets no default. The row is simply never consulted, and the table constrains nothing.
- The "placement layer" claim is therefore false wherever it appears: the `policy.yaml` header,
  `docs/Tier4_Specs/cadence_planner.md:122` and the composition guide.
- Removing the `figuration` row changed nothing, because its slots equal `imitative`'s and the
  load-time union is unchanged.
- **Operator question:** wire `slots_by_model` as the placement authority (every Form gets a row and
  the planner asserts against it), or retire the table and its claims?

**More sites of the same root, found in this pass and not changed** (not in this finding's list):

- `register/skeleton.py:3-4` and `register/span_frame.py:5,9` carry the same "three
  figuration-family renderers" text `emit.py` had.
- `device_schedule/device_schedule_device_isa.py:12`, `realizer/realize_companion.py:17` and
  `realizer/realize_ladder.py:4` name `figuration_pedal` (excised at ea2e17f3) as live.
- `gait/gait_bass.py:24` and `gait/gait_renderer.py:82` name `ground_renderer` as an importer.
- `common/domain_brief.py:97` says "so chaconne/folia are byte-identical".
- The `GROUND_VARIATION_DENSITY_RANGE` and `GROUND_MELODY_*` constants have no reader outside the
  constants facade.
- `legality.yaml`'s `device_schedule` comment says `broken_chord` and `dialogue` "stay legal on
  the Forms that really do dispatch on them (periodic, imitative, canon)". In fact no Form reads
  `brief.idiom` when composing; only the header, the running text and the `continuous_flow`
  default do. It belongs with the `VALID_IDIOMS` decision.

**Still open (operator decisions, untouched):**

- the 15 legality occasions with no preset, and `VALID_IDIOMS`' seven unadmitted idioms (the
  dance family may be unshelved);
- the inert knobs `codetta`, `archetype_bias_refinement` and `bass_idiom`;
- `suites.yaml` (parked);
- the `slots_by_model` question above.

## Operator rulings 2026-09-15

**RETIRE ALL** of the open data decisions:

- `data/taxonomy/legality.yaml`'s 15 preset-less occasions;
- the 7 idioms no live Form admits: chromatic, scalar, pedal, suspension_chain, bariolage, arioso,
  fortspinnung;
- the inert knobs `codetta` and `archetype_bias_refinement` (`bass_idiom` was already retired by
  survey tranche D, ff98a95f);
- `data/cadences/policy.yaml`'s `slots_by_model` table, together with its "placement layer" claims
  (it has no production reader).

The retirement is a follow-on session. This commit lands the prose and dead-code part only, and the
finding stays open.

## Resolution

**Retire-all, 2026-09-15** (branch `s/f0375-retire-all`; commit pending operator approval). Every item
the rulings named was verified inert or unreachable before it went, and nothing retired was live.

**What was retired, and how each is restored**

- **The fifteen preset-less occasions** (allemande, aria, canzona, capriccio, courante, fantaisie,
  fughetta, fugue, gavotte, gigue, loure, passepied, ricercar, rigaudon, sicilienne) left
  `data/taxonomy/legality.yaml`. None had a `data/genres/` file, `fantaisie`'s `preset: fantaisie_moto`
  included. The file header records each row. *Restore:* build the preset on a live Form first, then
  re-add the row. `legality_matrix`'s unknown-occasion message points at that header. The `song` group is
  now empty, like `ground`. `suites.yaml` stays parked, and `assembly_test` still pins its refusal.
- **The seven unadmitted idioms** (fortspinnung, chromatic, scalar, pedal, suspension_chain, bariolage,
  arioso) left `VALID_IDIOMS`, `suspension_chain` left `CONTINUOUS_FLOW_IDIOMS`, and the unread
  `FORTSPINNUNG_IDIOM` / `PEDAL_IDIOM` constants went with their re-exports. No genre, brief, test or
  tool passed one. A request naming one is refused with its reason
  (`vector_resolver._RETIRED_IDIOMS`). *Restore:* give a live Form a consumer first (#0306), then add the
  idiom to `VALID_IDIOMS` and that Form's `legal_idioms`.
- **`codetta`** was only validated (`imitative.resolve_knobs`), then carried on `ModelKnobs` and
  `ResolvedBrief`. Its one read was `brief_dump`'s `asdict` into the `.brief`. It was removed from
  `ModelKnobs`, `ResolvedBrief`, the three inert-default Forms, `subject_dcp_brief`, `dto_builders`,
  `brief_keys._READ_BY_FORMS`, `VALID_CODETTA`, the eleven presets that set it, and L029's registry
  (`musical_fields.yaml`, `laws.md`). It now sits in `brief_resolver_genre._RETIRED_KNOBS` with its
  reason. *Restore:* only together with a generator that reads it.
- **`archetype_bias_refinement`** had no reader. It was removed from the eight affect files, `grammar.md`,
  `definitions.md` and the affects readme. The affect loader still refuses no unknown key, and no refusal
  was built here.
- **`slots_by_model`** had no production reader. The table, its parser, its validation, the
  `CadencePolicy` field, `slots_for_model` and that function's test were removed. `load_policy` refuses
  the key by name and keeps the one invariant the parser carried: `by_position` must define `final`.
  Cross-validation now covers every `by_position` slot, which for the shipped policy is the same union.
  The false "placement layer" claims were corrected in `policy.yaml`, `cadence_planner.md` and the guide.
  *Restore:* give every Form a row **and** make the cadence planner assert each assigned slot against its
  row.
- **Same-root leftovers.**
  - The eight prose sites now name their live importers or excision points.
  - The four `GROUND_*` variation constants were deleted.
  - `src/exordium/exordium_events.py` was deleted whole: `_choose_voice_octave` died with its only caller.
  - `exordium_writer`'s re-export and its unused `argparse` / `random` imports were removed.
  - `tools/exordium/exordium_all_keys.py` was deleted: it ran `python -m exordium.exordium_writer`,
    whose CLI went at 128812bf.

**Found not dead, and KEPT — operator ruling 2026-09-16.** `tools/exordium/exordium_checker.py` invokes no
CLI. It reads any `.note` through the header the live writer still emits
(`offset,midi,duration,track,bar,beat,pitch`), so it runs today. Only its default input directory came from
the deleted demo. It was put to the operator as a retire-or-keep question and he ruled **keep**: this
retirement leaves the module untouched, and it is not to be re-proposed for deletion on the strength of the
demo CLI having gone.

**Committed snapshots that still carry the retired `codetta:` line.** Nothing loads them, so nothing refuses
them, and none was rewritten here:

- the three weaver anchors,
  `docs/Tier3_Design/weaver_design/composes/sinfonia_prize_{Am_1013_08,C_1010_13,C_1022_24}/*.brief` — output
  dumps of a past compose, not inputs. They lose the line whenever they are next re-composed. They were
  deliberately NOT re-composed here: those three files ARE the weaver's byte-identity regression
  (`weaver_design/weaver_algorithm.md`), and re-composing them would rewrite the reference they exist to be.
- `docs/Tier3_Design/bicinium_genre.md` S1, the preset PROPOSAL `duetto.yaml` was built from — a design-record
  snapshot of what was proposed 2026-08-23, in prose, never loaded. The live `duetto.yaml` dropped the key.
  It is restated, not corrected, if that design is ever revisited.

**Evidence.**

- *Prediction, written before editing:* no note changes. Each `.brief` loses exactly its `codetta:`
  line, `optional` for the invention and sinfonia and `none` for the prelude and bourree.
- *Test:* invention C/1000, prelude C/1000, sinfonia C/1000 (`--subject prize_C_1010_13`) and
  bourree C/2000, composed on master `33f7155e` from the main checkout and on the branch.
- *Result:*
  - `.note`, `.mid`, `.human.mid` and `.trace` are byte-identical on all four.
  - Each `.brief` differs by that one line only.
  - All four are error-clean, with identical metrics.
- *Checks:* lawcheck `--new-only` is clean. Measured M008 module maxima are 80 (`device_schedule_model`,
  unchanged) and 79 (`prelude_arch`), and every touched function is 17 statements or fewer.
- *Tests:* 23 targeted files, 395 passed and 1 failed. The one failure is
  `lawcheck_test::check_m006_holds_across_the_project`: `src/annotation/model.py` (56dab9d9) duplicates
  the basename of `tools/weave_prototype/model.py` (0b7ccd71). It fails identically on master `33f7155e`,
  so it is not this change.
- *New must-reject fixtures:*
  - `codetta` from a genre file and from a brief, each with its reason;
  - each retired idiom inline, and `--genre invention --idiom fortspinnung` on the shipped matrix;
  - the retired `slots_by_model` table;
  - a policy without a `final` slot.

**Guide.** `digests.json` and fragments 03, 05, 07 and 17 were updated, and
`docs/Tier5_Guides/composition_guide.html` was rebuilt.
