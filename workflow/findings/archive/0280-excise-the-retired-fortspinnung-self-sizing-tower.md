---
id: 0280
slug: excise-the-retired-fortspinnung-self-sizing-tower
severity: high
disposition: implemented
scope: src/figuration/fortspinnung/, src/composition_model/fortspinnung_model.py, src/composition_model/figuration.py, data/genres/fortspinnung.yaml, docs/Tier3_Design/fortspinnung_rework.md
rules: [A007, D014, L021]
blocked_by: []
---

# Excise the retired fortspinnung self-sizing tower

**Operator decision 2026-08-06: the tower is to be excised.** This finding is the standalone
execution order. It carries its own evidence so it can be picked up cold, months later, by a session
with no memory of the conversation that raised it.

## What is wrong

The tower is **retired in design and live in code**, and has been for a month. Three independent
statements in the tree say it is going, and none of them has been executed:

- `src/composition_model/__init__.py` (the registry comment): *"During migration the retired
  self-sizing TOWER still runs as the `idiom: fortspinnung` surface on the figuration Form
  (FigurationModel delegates to it); the two names sit on different axes (Form vs Idiom) and do not
  collide. **The tower is deleted once the new Form is ear-approved.**"*
- `docs/Tier3_Design/fortspinnung_rework.md:121` — *"Then the excise (tower deletion) proceeds on the
  approved, tower-parity Form."*, gated by §6 step 4's ear gate (*"No excise before approval"*).
- `workflow/archive/completed/20260720-123959238642_fortspinnung-form-rework-modulation-variety-acti.md:30`
  — *"The tower is NOT yet excised (task deferred)."*

Meanwhile `docs/Tier3_Design/fortspinnung_circle_of_fifths.md:47` describes the approved replacement:
*"a planner-scheduled N-bar Form and a sibling of `prelude_arch` — **not** the retired self-sizing
'tower' … It uses the base `resolve_total_bars` (**honours N**)."*

So the tree holds two fortspinnung engines at once. The retired one is what `--genre fortspinnung`
actually reaches.

## Two classes share the name `FortspinnungModel`, and that is why this is hard to see

**This is the single most confusing fact in the area and it must be read before touching anything.**
Two different classes with the identical name live in the same package:

| module | class | reached by | length |
|---|---|---|---|
| `src/composition_model/fortspinnung.py` | `FortspinnungModel` | the **registry** (`__init__.py:15`), `form: fortspinnung` | **no `resolve_total_bars` override** — base identity, honours N. A CONSUMER, exactly as design v2 specifies |
| `src/composition_model/fortspinnung_model.py` | `FortspinnungModel` | **`figuration.py:32`**, as the `idiom: fortspinnung` delegate | overrides at `:89` → `emergent_total_bars` → the tower. A PRODUCER |

The **new Form is already built, registered and reachable.** `fortspinnung.py`'s own docstring says it
*"replaces the retired"* tower and is *"a sibling of `prelude_arch`"*. So this finding is not "write a
replacement then delete the old" — the replacement exists. It is "prove parity by ear, then delete the
old".

There are likewise **two genres**:

- `data/genres/fortspinnung.yaml` — `form: figuration` + `idiom: fortspinnung` → **the tower**.
- `data/genres/fortspinnung_form.yaml` — `form: fortspinnung` → **the new Form**. Its own header says
  it exists *"so the build can compose and Bob-check"* pending the design-step-6 ear approval.

**So the ear gate is already wired: it is an A/B at one seed.** Compose `--genre fortspinnung` and
`--genre fortspinnung_form` at the same seed and compare. That is the tower-parity comparison
`fortspinnung_rework.md` §6 asks for, and no new genre file is needed to run it.

## Repro

```
grep -n "form:\|idiom:" data/genres/fortspinnung.yaml     # form: figuration, idiom: fortspinnung
grep -n "_fortspinnung" src/composition_model/figuration.py
```

`figuration.py:209` binds `_fortspinnung: FortspinnungModel = FortspinnungModel()` and `:214`
`_idiom_delegate` returns it for `idiom == FORTSPINNUNG_IDIOM`. The delegate is then reached
**through whichever length seam the tree currently has** — `resolve_total_bars` before step 2 part 2
of `planner_authority_specs.md`, `length_authority` after it, and the line numbers move with that
commit, so trace `_idiom_delegate`'s callers rather than trusting the numbers here. Either way it
lands on the tower's own length: `emergent_total_bars(brief)` =
`math.ceil(plan_tower(brief).end / bar_length(...))` (`fortspinnung_plan.py:96`), reaching
`plan_full_prelude` in `src/figuration/fortspinnung/full_prelude.py` and `render_full_prelude` in
`src/figuration/fortspinnung/tower.py`. The tower is on the live path for one genre.

## Why it matters beyond tidiness

1. **It blocks R1.** `docs/Tier4_Specs/planner_authority_specs.md` §4.2a is *migration scaffolding
   written solely to keep step 2 from breaking the tower* — a `length_authority` seam on the
   `CompositionModel` protocol whose entire justification is this half-migration. §4.2a names this
   finding as its deletion trigger. Excising the tower deletes a protocol method that otherwise
   becomes permanent.
2. **It leaves a superseded operator ruling in force.** Ruling 2026-07-06 (*fortspinnung has a
   natural N bars and ignores total_bars*) governs the tower. The approved Form honours N, so a
   length CONSUMER replaces a self-sizer. Both cannot govern one engine; today the older one wins
   because it is the one that runs.
3. **Two engines, one name** is the A007 shape: the same musical idea implemented twice, with the
   live copy being the one the design disowns.
4. **The shared class name has already caused one silent regression.** Both classes report
   `name == "fortspinnung"`, so a `dict[type, str]` inverted from `MODELS` — the natural way to
   resolve a model's registry name — misses on the delegate and falls back to
   `brief.composition_model` (`figuration`), which is in `_LENGTH_DEBT_MODELS`. That silently restores
   the seed-drawn length over the spun tour that ruling 2026-07-06 forbids, and it was caught only
   because the piece came out at 21 bars rather than a drawn number (2026-08-06, step 2 part 2).
   `planner_authority_specs.md` §4.2a now mandates `authority.name` for this reason, but the trap
   exists for as long as the two classes do.
5. **It forces an ambiguous entry in `_LENGTH_DEBT_MODELS`.** The registry Form is a length consumer
   and belongs in that set; the delegate derives and must not be affected. One string serves both, and
   works only because `derives` short-circuits first. Excising the tower makes the entry mean one
   thing.

## The gate that must be satisfied first

`fortspinnung_rework.md` §6 step 4, unchanged and non-negotiable: **one full-length piece, A minor,
seed >= 1000, humanised FLAC to `d:\downloads`; Bob, then Chaz; operator audition. No excise before
approval.** The excise is *tower-parity* work — the new Form must sound at least as good as the
tower, judged by ear, before the tower goes.

Run it as an **A/B at one seed**, which the tree is already set up for:

```
tools\compose.py --genre fortspinnung      --home-key Am --seed 1000 --out <dir_tower>
tools\compose.py --genre fortspinnung_form --home-key Am --seed 1000 --out <dir_form>
```

Bob first (perceptual only, `.note` alone), then Chaz (architectural only). A session picking this up
**starts here and deletes nothing until the operator has ruled on the pair.**

## Execution order

Nothing here may be started before the ear gate above passes.

1. **Repoint the genre, and collapse the pair.** `data/genres/fortspinnung.yaml` becomes
   `form: fortspinnung` (dropping `idiom: fortspinnung`), and `data/genres/fortspinnung_form.yaml` is
   **deleted** — it exists only to run the gate above, and once `fortspinnung` names the Form there is
   nothing for it to name. Two genres for one engine is how this got confusing in the first place.
2. **Delete the delegation.** `figuration.py:32` (the import of the tower router), `:209`
   `_fortspinnung`, `:214` `_idiom_delegate`, and **every `_idiom_delegate` call site — find them by
   grep, not from this list**, which was written before step 2 part 2 and will be wrong about both the
   names and the lines (`journey_labels` survives; `resolve_total_bars` became `length_authority`).
   `FORTSPINNUNG_IDIOM` goes with them if it has no other reader. **`figuration.py:199-205`'s comment block is already stale** — it
   asserts the tower strategy is "REMOVED from the MODELS registry -- no `form: fortspinnung`", which
   design v2 reversed; delete it rather than update it.
3. **Delete the tower and its router.** `src/composition_model/fortspinnung_model.py` goes **entirely**
   — the whole class, not just its `resolve_total_bars` — because it exists only to route the tower
   through `compose()`. Then the self-sizing seams under `src/figuration/fortspinnung/`: `tower.py`,
   `full_prelude.py`, `prelude.py` and whatever else the blast-radius survey proves tower-only, plus
   `emergent_total_bars` (`fortspinnung_plan.py:88`) if nothing else reads it.
   **`src/composition_model/fortspinnung.py` STAYS** — it is the new Form and the whole point.
4. **Delete `length_authority`** — both the `CompositionModel` base method and the `FigurationModel`
   override — and return `figuration` to being an ordinary `_LENGTH_DEBT_MODELS` entry. Per §4.2a
   nothing else in §4 changes; if something else does, the scaffolding was load-bearing and that is a
   surprise worth stopping on.
5. **Tests — 16 of the 18 `tests/prelude_*_test.py` files are tower tests wearing a prelude name.**
   Measured by what each imports:

   **Tower-bound, die with the excise (16):** `prelude_accompany`, `prelude_arch`, `prelude_band`,
   `prelude_climax`, `prelude_evolved`, `prelude_figure`, `prelude_full`, `prelude_head_gate`,
   `prelude_journey`, `prelude_leg_engine`, `prelude_pedal_build`, `prelude_plan`, `prelude_render`,
   `prelude_suspend`, `prelude_texture`, `prelude_voicing` — every one imports
   `figuration.fortspinnung.*`.

   **Survive untouched (2):** `prelude_arch_form_test.py` (imports `composition_model.prelude_arch`,
   the real Form) and `prelude_derivation_test.py` (imports `planner.derivation_scheduler` /
   `material_ledger`).

   > **TRAP, and it will catch someone.** `prelude_arch_test.py` tests
   > `figuration.fortspinnung.arch` — **the tower** — while `prelude_arch_form_test.py` tests the
   > `prelude_arch` **model**. The names are one word apart and point at opposite sides of this
   > excise. Delete the former, keep the latter, and re-read the pair before touching either.

   Also fully tower-bound and named for it: `tests/fortspinnung_selfsize_test.py` (imports
   `composition_model.fortspinnung_plan.emergent_total_bars`), and the rest of the
   `tests/fortspinnung_*_test.py` battery must be triaged the same way — some test the NEW Form
   (`fortspinnung_form_test.py`) and must survive.
6. **Docs, in the same commit** (doc drift is a defect): `fortspinnung_rework.md` records the excise
   done; the registry comment in `composition_model/__init__.py` loses its migration paragraph;
   `planner_authority_specs.md` §4.2a is deleted and §17's *"Does operator ruling 2026-07-06
survive"* item is answered;
   `docs/Tier1_Normative/definitions.md:459` and `genre_taxonomy.md` §27/§296 are re-read for
   statements that assume the idiom routing.
7. **Confirming compose + audition.** `--genre fortspinnung` at the same seed as the ear gate. Bob
   first (perceptual only), then Chaz (architectural only). Log with `log.cmd`.

## Blast radius, measured 2026-08-06

- **Deleted:** `src/composition_model/fortspinnung_model.py` (the router class);
  `data/genres/fortspinnung_form.yaml`; the tower-only modules under `src/figuration/fortspinnung/`
  (at minimum `tower.py`, `full_prelude.py`, `prelude.py`, `arch.py`, `planner_audition.py` —
  confirm the rest by import-tracing from the survivors, not from this list); 16 of the 18
  `tests/prelude_*_test.py` files; `tests/fortspinnung_selfsize_test.py`.
- **Edited:** `data/genres/fortspinnung.yaml` (repointed); `src/composition_model/figuration.py`
  (delegate, import, stale comment block at `:199-205`); `src/composition_model/__init__.py`
  (migration paragraph); `docs/Tier4_Specs/planner_authority_specs.md` (§4.2a deleted, §17's
  2026-07-06 item answered); `docs/Tier3_Design/fortspinnung_rework.md` (excise recorded).
- **Untouched, and this is the point:** `src/composition_model/fortspinnung.py` — the new Form —
  plus `fortspinnung_grid/layout/plan/render/reseat/spans/subject_draw.py`, which the survey must
  confirm belong to the Form rather than the tower before anything near them is deleted.
- **Re-verify before starting.** `src/fortspinnung_compose.py` and `tools/fortspinnung_audition.py`
  were not traced; both may be tower entry points.

The file list above will drift. Trace imports from the survivors at execution time rather than
trusting it.

## What this finding does NOT cover

Cited by SUBJECT, not by §17 item number — that list is appended to and the numbers move.

- **`prelude_derivation` has no genre.** `planner_authority_specs.md` §17, the item beginning
  *"`prelude_derivation` is a registered model with no genre"*. Unrelated cause, separate session.
- **The `prelude*.py` renames — now ruled and filed as #0282**, under `laws.md` **M009** (no module is
  named for a genre, ruled 2026-08-06), with #0281 for its checker. This was recorded here as an
  open vocabulary question; it is no longer open.
- **Whether operator ruling 2026-07-06 survives.** `planner_authority_specs.md` §17, the item
  beginning *"Does operator ruling 2026-07-06 survive"*. Answered *by* this excise rather than before
  it: once the tower is gone, the approved Form honours N and the question is closed.

## M009 does not touch this finding, and that is worth stating

`fortspinnung` is a **technique** under M009's criterion — `fortspinnung_form.yaml` and
`rameau_moto.yaml` both declare `form: fortspinnung` — so every `fortspinnung*.py` name is legal and
**nothing here is a renaming action**. The two modules this finding deletes that DO carry a genre name
(`figuration/fortspinnung/prelude.py`, `full_prelude.py`) are deleted rather than renamed, which is
why #0282 lists them as its own no-ops. Do not let the two findings talk you into renaming a
fortspinnung module.

## Resolution

**Implemented 2026-08-14. The tower excision landed with the VM migration; this session cleaned the
residual scaffolding.**

The ear-gated A/B this finding designed (tower vs `fortspinnung_form`) was **overtaken and made moot**
by the VM migration (commit 2bf281de). Rather than proving tower-parity for a replacement Form and then
deleting the tower behind it, the migration deleted the entire fortspinnung engine family outright under
the "build the VM and excise figuration" ruling: `FortspinnungModel` (both the registry Form
`fortspinnung.py` and the self-sizing tower `fortspinnung_model.py`), the `src/figuration/fortspinnung/`
package, `data/genres/fortspinnung.yaml` / `fortspinnung_form.yaml`, the figuration-model idiom
delegation, and all 16+ tower tests. `src/figuration/` does not exist in the tree. So no separate
audition was owed — the audible engines were gone before this session began, superseding execution-order
steps 1-3, 5, 7 and the ear gate.

**What this session removed (the residual dead scaffolding, execution-order step 4 + step 6 docs):**

- `CompositionModel.length_authority` (base.py) — **deleted**. Every model returned `self`; only
  `formal_planner` called it. The `(model, idiom)` authority concept collapsed: `formal_planner.plan`
  now classifies on `model` / `model.name` directly (`derives` test + `_LENGTH_DEBT_MODELS`).
- `formal_planner._LENGTH_DEBT_MODELS` pruned to the two live debt Forms `{imitative, periodic}`; the
  seven deleted genre-less Forms (`figuration, variation, sectional, prelude_arch, prelude_derivation,
  line_engine, fortspinnung`) removed. `_FORM_DEFAULT_MIN_BARS` / `_FORM_DEFAULT_BARS_RANGE` pruned to
  the five live registry Forms (`imitative, periodic, ritornello, device_schedule, canon`).
- Docs (same change): `planner_authority_specs.md` §4.2a deleted (excised note in its place), its §4.2
  case (a)/(b)/(c) references and §16 `_LENGTH_DEBT_MODELS` ledger corrected, and §17 item 17
  ("Does operator ruling 2026-07-06 survive") marked RESOLVED. `fortspinnung_rework.md`,
  `fortspinnung_circle_of_fifths.md`, `fortspinnung_operator.md`, `genre_taxonomy.md`,
  `bach_prelude_grammar.md`, `line_engine_socket.md`, `surface_algebra.md`, `prelude_planner.md`,
  `notation_output.md` swept for now-false tower/`FortspinnungModel`/`src/figuration/fortspinnung/`
  claims (banners on the wholly-superseded design docs; targeted fixes on the live specs).

**`FORTSPINNUNG_IDIOM` — KEPT, not deleted.** Execution-order step 2 said the constant "goes with them
if it has no other reader." It has no *code* reader (grep proof: only its def in `constants_taxonomy.py`,
the re-export in `constants.py`, and comments), but it is retained deliberately: `vm_implementation.md`
rules it stays as a taxonomy-axis value that outlives its engine, and `"fortspinnung"` remains a live
member of `VALID_IDIOMS`. Its stale rationale comment (which cited the deleted figuration-model idiom
dispatch) was rewritten to state it survives as vocabulary. The `bass_idiom`/`BASS_IDIOM_*` sites that
mention "fortspinnung" in prose are a separate subsystem (the live `spun_thread` renderer) and out of
this finding's scope — left untouched.

No confirming compose / audition was run: this is pure deletion of provably-dead scaffolding with no
audible path (the audible excise already landed and was auditioned as part of the VM migration).
