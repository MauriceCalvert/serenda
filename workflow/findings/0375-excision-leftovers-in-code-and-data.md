---
id: 375
slug: excision-leftovers-in-code-and-data
severity: medium
disposition: open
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
- **Inert knobs are still validated and documented.**
  - `bass_idiom`: **resolved 2026-09-15 (survey tranche D).** Retired with the `spun_thread`
    renderer, its only reader; `brief_resolver_genre._RETIRED_KNOBS` refuses it and
    `tests/brief_retired_knob_test.py` pins the refusal.
  - `codetta`: mandatory, but read by nothing since 128812bf.
  - `archetype_bias_refinement`: never had a reader.
- **An orphan constant (verified).** `FIGURATION_CHROMATIC_PATTERN` (`constants_figuration.py:218`)
  is only re-exported by `constants.py`.

**Prose in code and data** (same root, no behaviour)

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

**Dead code the excisions left**

- `planner.plan_invariants.validate_variation_invariants`: no caller but the `formal_planner`
  re-export, and the variation Form is excised.
- `SolverResult.grid` (`src/episode/solver_types_data.py`): no production path sets it (only
  `common/testing/service_builders.py` does). Its comment's design doc and function model are gone.

**Two more pruned design docs still cited as live**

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
