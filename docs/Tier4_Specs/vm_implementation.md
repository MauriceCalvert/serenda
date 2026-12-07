# Spec: vm_implementation — replacing `src/figuration/` with the VM

> **Status: EXECUTED 2026-08-14 — a historical record of the migration plan, not the current
> architecture.** T1–T13 landed (T10–T13 on 2026-08-14; T13 marked the migration COMPLETE);
> P1a was built and measured, P3 stays parked. Several of the plan's end-state premises were
> later reversed: the invention returned to `form: imitative` on 2026-08-16 (`ba246faf7`); the
> ritornello Form and `src/grammar/` were cut on 2026-09-02 (`76c3e7117`); and the
> Form registry has since grown well beyond the four models of §2.1, `prelude_arch` and a new
> `sectional` among them. The current truth lives in `src/composition_model/__init__.py`
> (`MODELS`, the closed Form set), `data/taxonomy/legality.yaml` and `data/genres/*.yaml`
> (which Form each genre composes on), `src/realizer/_readme.md` (the VM), and
> `docs/Tier3_Design/vm_migration.md` (the architecture). Counts, paths and test states below
> are as of the plan's run (2026-08) unless a later note says otherwise.

**Tier 4, executable.** The task list for the operator ruling *"build vm and excise figuration"*
(2026-08-07), scoped by the same day's *"the dances are deferred until later"*.

`docs/Tier3_Design/vm_migration.md` is the architecture and the evidence; this file is the work.
Nothing here restates a measurement — it points. Every task states its preconditions, its exact
edits, a mechanical verification, and the gate that must pass before the next task begins.

Baseline: `master` 72b64e1d. Branch `s/figvm`.

---

## 1 · Decisions, taken and closed

Operator-ruled 2026-08-07. **These are not re-opened by any task below.**

| # | Decision | Consequence |
|---|---|---|
| D1 | **The dances stay deferred.** | The four dance genres keep `render_gait`. `src/figuration/` shrinks to a dance surface and is renamed (T12), not emptied. |
| D2 | **The spun engine relocates unchanged.** | `render_spun_span` and its seating/arch/lift tuning move into `src/realizer/` as `state_subject`'s implementation. **No re-derivation, no ear risk.** |
| D3 | **Delete the genre-less models.** | Eight were named; **seven are deleted** — see the exclusion in §2.2, which is arithmetic, not interpretation. |
| D4 | **The ladder drops the home note.** | The upper voice runs the chord's tones *above* the root; the bass keeps the root, as it already does 83.3% of the time. |

### 1.1 Defaults chosen where no ruling was sought

Stated so they are visible, not buried. Any of them may be overturned; none is load-bearing.

- **The VM route stays in `device_schedule_vm_route`**, not lifted to `CompositionModel.render_body`.
  Lifting it only pays when a non-`device_schedule` model routes spans, and D1 removes the only
  candidate. The route's legacy-fallback branch is deleted at T10 instead, making it VM-only.
- **The substrate splits into two packages, not one**: `src/register/` (position→pitch geometry) and
  `src/emission/` (spelling and note emission). One package would need a name meaning both, and
  there isn't an honest one.
- **`src/grammar/` (the ritornello engine) is out of scope.** It is genre-less like the others, but
  it is a *separate engine*, not figuration, and deleting it is a larger act than this ruling
  covers. Flagged in §6 for its own decision. *(Decided later: the ritornello Form and
  `src/grammar/` were cut entire on 2026-09-02, `76c3e7117`; no genre selected them.)*

---

## 2 · End state

### 2.1 What exists when every task has landed

| package | holds | source |
|---|---|---|
| `src/realizer/` | the one note-making engine: runner table, companion table, the relocated spun engine, seam + emit tail | grown |
| `src/register/` | `key_pos_midi`, `voice_base_pos`, `octave_seats`, `_root_degree_in_frame`, span roles, seat geometry, **the shared chord ladder** | new, from `figuration/` |
| `src/emission/` | `spell_and_emit`, `RawVoices`, `_spell_chord_tone`, the stall checker | new, from `figuration/` |
| `src/gait/` | the four deferred dance genres' surface: 7 modules + `walk_line` | renamed from `figuration/` |
| `src/planner/` | `_figuration_spans` (span tiling), register trajectory | grown |

`src/figuration/` **does not exist**. `src/composition_model/` holds four models: `imitative`,
`canon`, `periodic`, `device_schedule`.

*(This is the plan's 2026-08 end state. Later work re-introduced Forms the plan had deleted —
`prelude_arch` (the WTC 846 phase bank, rendering through the VM) and a new `sectional` (the
toccata's section chain) — and added `cantus_variation`, `canon_engine`, `solo_line`,
`manual_pedal`, `ground_variation`, `sectional_itinerary` and `phrase_exchange`. The live set is
`MODELS` in `src/composition_model/__init__.py`.)*

### 2.2 D3's exclusion — stated because it contradicts the ruling as worded

The eight genre-less models named in `vm_migration.md` §2 were `prelude_arch`,
`prelude_derivation`, `sectional`, `variation`, `fortspinnung`, `ritornello`, `device_schedule`,
`line_engine`.

**`device_schedule` is not deleted: it is the model the prelude and the invention migrate onto.**
Deleting the destination would delete the migration. **`ritornello` is not deleted** either, per
§1.1. So D3 deletes six model families outright — `prelude_arch`, `prelude_derivation`, `sectional`,
`variation`, `fortspinnung*`, `line_engine` — and `figuration` becomes the seventh at T10, once the
prelude no longer selects it.

### 2.3 Line ledger

| | modules | lines |
|---|---|---|
| `src/figuration/` today | 97 | 11,615 |
| deleted outright (T1, T10) | ~70 | ~7,900 |
| relocated to `src/realizer/` (D2) | 17 | 1,863 |
| relocated to `src/register/` + `src/emission/` | 8 | ~900 |
| surviving as `src/gait/` (D1) | 8 | 1,233 |

---

## 3 · Invariants — true at every task boundary

A task is not complete until all six hold. They are the definition of "green" below.

1. **`workflow/tools/validate.py` exits 0.**
2. **The pre-commit hook passes** (lawcheck over new/changed modules).
3. **No module under `src/` imports `figuration.*`** — after T2, from the packages that replaced it.
4. **Every genre in `data/genres/` composes.** `compose.cmd --genre <g> --seed 1` (repo root) exits 0
   for all seven (the genre count at the plan's run; `data/genres/` has since grown to 29 YAMLs). This is the regression net for the deferred dances, which no task below auditions.
5. **A005 holds**: the same seed renders byte-identically twice within the run.
6. **The test suite is green in THREE parts, and the invariant names all three** -- because P1a
   found a whole category the old wording could not see. *(The counts and file names in 6a/6b are
   the P1a measurement of 2026-08-07; `tests/figuration_test.py` has since been deleted, and the
   suite's size has moved on.)*

   a. **FAILING: exactly seven, all pre-existing** -- **five** in `tests/figuration_test.py`,
      **one** in `tests/figuration_trading_test.py` (`check_trading_prelude_is_parallel_clean`;
      the file is `tests/prelude_lead_swap_guards_test.py` since 2026-09-15, when its inert knob was deleted)
      and **one** in `tests/device_schedule_recipes_test.py` (`check_trade_swaps_lead_role`).

   b. **UNCOLLECTABLE: zero.** `pytest tests/ --collect-only -q` reports **2,966 collected, no
      errors**. It takes seconds and it is now part of every gate. At P1a it found **two** modules
      that had not collected since T1 -- `periodic_fortspinnung_test.py` (importing
      `_mark_development_span`, deleted with the periodic fortspinnung branch) and
      `hoisted_duration_constants_test.py` (importing `figuration.fortspinnung`, deleted with the
      tower). Both were T1 residue whose SUBJECT no longer exists, both deleted at P1a. **A test
      that does not collect is not a passing test; it is an invisible one**, and no run in eight
      tasks had reported them.

   c. **THE SELECTION ACTUALLY RUN is stated with the result.** E009 forbids the full suite
      mid-flight, so "green" always means green over a named selection; a selection that never
      included a file cannot vouch for it. This is how the spec came to say *four and four* --
      `figuration_trading_test.py` was not in a targeted run before T4, and
      `device_schedule_recipes_test.py` not before P1a.

   *(Re-counted at P1a. The spec said eight, four and four; running all three files whole gives
   5 + 1 + 1, and the identical seven fail from a `git archive` of the pre-P1a tree with
   `PYTHONPATH` pinned at it -- the S3.2 technique, so this is measured, not inferred from a
   shared symptom. The third file was never in a targeted run before, exactly as
   `figuration_trading_test.py` had not been before T4.)* Most share one root cause:
   `genre_length.py:129`'s
   `MIN_BODY_BARS` assert on a drawn prelude total (*"a drawn total of 12 bars less the close's 5
   leaves a body of 7"*). They are pre-existing and are not to be "fixed" in passing.

   *(Corrected at T4. The spec said four, and four is what every targeted run had selected;
   `figuration_trading_test.py` was simply never in one. Proved pre-existing by the sanctioned
   `git archive` + `PYTHONPATH` baseline (S3.2), not by inference from the shared symptom -- the
   first archive run silently imported the WORKTREE's `src` through the editable install and had
   to be re-run with `PYTHONPATH` pinned at the archive, which is the trap that technique exists
   to avoid.)*

**Testing discipline (E009):** tests are written with each task and **run only at that task's gate**,
targeted — never the full suite mid-task.

### 3.1 A gate that cannot check must REFUSE, never pass

`analysis/proof/roundtrip.py` states the principle in its own scope note: the executor realises one
key, 4/4, two voices, so *"a grammar outside that shape cannot be executed and therefore cannot be
round-tripped — the gate REFUSES it rather than passing it vacuously, which is the distinction
between 'this grammar holds' and 'this grammar was not checked'."*

**That rule governs every gate in this file.** Three sites inherit it directly, and each says so:
T5's unmined-genre refusal (#0292), T5a's harmony-agreement pre-gate under modulation, and T6's
single-key precondition. A gate outside its competence reports *unchecked*, never *green*.

### 3.2 Pure-motion tasks are proved by BYTE identity, not by note counts

T2, T4 and T8 are file motion. **A note count is a weak invariant — every pitch can move and the
count hold.** Prove those tasks with the sanctioned before/after technique: render the reference
seed from a `git archive` of the pre-task tree with `PYTHONPATH` pointed at it, render again after,
and assert the `.note` files are **byte-identical**.

This is not E008 comparison-with-past: no quality judgement is made, and E008 explicitly preserves
A005 reproducibility. It is the difference between "the refactor moved nothing" and "the refactor
produced a note count I expected".

---

## 4 · Tasks

### T0 · Hear the VM before anything changes underneath it

**Preconditions: none. This runs FIRST, before T1's deletions and before T3 touches the ladder.**

**Why it exists.** T3 rewrites the ladder and T6 is the first audition. Without T0 the first time the
VM is ever heard, **two variables have moved at once** — a genre onto a never-run engine, and the
ladder beneath it — and a bad result cannot be attributed to either. That is the confound
`way_of_working.md` exists to forbid, at the largest scale in this plan. T0 is the only opportunity
to hear the VM as a separate variable, and it costs one YAML edit and one compose.

It also de-risks T1: that task deletes six engines and ~7,900 lines before anything is auditioned.
Git holds the code, but the knowledge that an engine existed is what evaporates.

**Do:** the T6 genre edit (`form: device_schedule`, `schedule_type: preludes`, `cell_source: mined`,
`realizer: vm`) plus `prelude.default_form: device_schedule` in `legality.yaml`, against **today's**
ladder. **Single-key render** (§3.1). Predict what the gather will do — the VM claims only
`figure_family == "pedal"`, so the body stays on the spun engine — then compose **once**.

**Gate:** Bob (blind, `.note` only), then Chaz; operator ear. **Revert the genre edit afterwards** —
T0 is a listening exercise, not a migration; T6 makes it permanent once the ladder and the gates are
in place. Record the verdict in this file beside T6.

**A surprising result is a full stop** and re-plans the whole file, which is exactly what T0 is for.

#### T0 · RUN 2026-08-07 — the result, and what it re-planned

**RAN. Two surprises, both acted on. T0 paid for itself before T1 deleted a line.**

*Prediction accuracy, recorded because the predictions were written before the compose.* Exact: the
walk opened `D.trade` and ran its mined 32-bar ground, and the piece came out 40 bars against a
predicted 35-45. **Refuted: P(walk draws `D.pedal`) was predicted at 25-35% and is ~2 in 9.**

**Surprise 1 — the VM's only device is nearly unreachable, so T6 was vacuous.** `D.pedal` is the sole
device with `policy: pedal`, and `vm_figure_bars` claims a span iff `figure_family == "pedal"`, so
`D.pedal` is the *entire* VM surface. Over nine seeds it appeared **twice**, and where it appeared it
was **2 bars of 40-47**. Seven seeds rendered zero VM bars, and `realizer: vm` was proved
**byte-identical** to `realizer: legacy` on seed 1000 — an inert knob.

The cause is structural, not luck: `D.trade`'s mined span is **32 bars** — the GROUND — so one trade
block spends the length budget at `R: 0.90` and a walk is only 2-6 devices long. A device with a
12.5% start weight and thin transition mass is then rarely drawn at all.

**Consequence, applied below: T6 is demoted from an audition to a smoke test, and the first ear gate
moves to T9**, the first task at which the VM renders a device that actually occurs.

**Surprise 2 — the VM had never once produced an engraved piece, and 100% of its renders crashed.**
Two of nine seeds died with `output.spelling.spell_voice`'s finding-0179 assert. They were **exactly
the two seeds whose walk drew `D.pedal`** — i.e. every seed that reached the realizer, and only
those. `src/realizer/` never stamped `Note.local_key`, which every other renderer does at its own
tail. The notes composed and range-guarded cleanly and died at ENGRAVE, so the failure read as an
output bug rather than a missing stamp.

**FIXED, not filed** (`realize_emit._keyed`, with `tests/realizer_local_key_test.py`). Nine of nine
seeds now compose, and the VM produced its first engraved output: seed 1004, bars 38-39,
`realise pedal 24 v0 / 4 v1`. **Every VM gate in this file was unreachable until this landed.**

**Also observed, not acted on:** piece length varies 8-69 bars at a fixed `R: 0.90` (seed 1008 gives
an 8-bar prelude). Length-as-an-output is `planner_authority.md`'s intent, but that spread is worth a
look when its step 2 lands. Not a defect on this plan's evidence.

---

### T0b · The surface dashboard — the instrument for boring music

**Preconditions: `canonical.db`.** *(Corrected at T0b -- the original "none, reads committed
artefacts" is false for part (a).)* Under `data/mined/<slice>/`, `piece/*.txt` and
`decorated/*.txt` are digest REPORTS and `payload/feats/*.json` are derived FEATURES; Bach's
raw note rows exist only in `canonical.db`, which is gitignored and main-checkout only. The
sanctioned route is `analysis/io/selection.default_corpus` reading `$SERENDA_CORPUS` -- its
docstring names this exact case. Open READ-ONLY, and REFUSE on a `-wal`/`-shm`/`-journal`
sidecar (#0200). Part (b) genuinely has no preconditions.

**The problem it solves.** E004's negative-musical fixtures are **per-run and local** — they reject a
bad *run*. Boredom is a whole-piece property: repetition, flat density, flat register, a small
vocabulary. **No per-run contract can see any of it**, and the round-trip cannot either (T5a). Today
nothing in the pipeline would catch a piece that is a loop wearing a grammar.

**Build two things.**

**(a) A whole-piece profile, computed by the SAME detector for Bach and for us.** Per piece: distinct
bar-shape count (interval sequence + onset set), notes-per-bar variance, realised ambitus per phrase,
figure-type mix, and a **bar-recurrence histogram** — for every pair of bars, are the interval
sequence and onset set identical, and at what distance?

Compare our render against the mined slice, measured identically. **A classifier bias that afflicts
both sides cancels in the difference** — which is exactly why `F.scale direction {down: 55, up: 45}`
being identical across two corpora 10x apart in size was diagnostic in #0293. Turn that around: where
Bach and we differ *under the same instrument*, the difference is signal. Four distinct bar-shapes
against Bach's twenty-two is boredom, measured, with no new oracle and no ear spent.

**The bar-recurrence histogram is not optional.** The literal-repeat law sees only **consecutive**
loops; a 40%-verbatim piece with its repeats scattered scores zero errors today. **The VM makes that
more likely than the budget engine did**: `Dist.pick` is `spread()[index % 100]` and `stream_index`
is linear in the run ordinal, so currency, contour and run-length all recur with period 100 runs —
about 25 bars at four runs a bar. A 30-bar prelude can see a full parameter recurrence, and where the
harmonic plan revisits the same root there, the bar is identical. **This is a boredom mode the VM
introduces by construction and nothing else in this plan looks for it.**

**(b) Musical mutants — mutation-test the acceptance suite itself (E005).** A green suite that
survives deliberate breakage proves nothing; apply that to *pieces*, not code. Build five dead pieces
and require the suite to **reject** each:

| mutant | what it proves if it passes |
|---|---|
| a one-bar loop repeated sixteen times | the suite cannot see repetition |
| a drone under a moving part, no harmonic motion | it cannot see harmonic stasis |
| every bar transposed by the same interval | it cannot see a sequence with no escape |
| a palindrome | it cannot see shape |
| a random walk with clean voice-leading | it cannot tell counterpoint from music |

**Expect failures.** A perfect loop round-trips perfectly and would pass §10's precision/recall
outright. That result is worth having **before** any gate in this file is trusted.

**Gate:** invariants 1–3. Nothing composes for acceptance; this builds the instrument the later gates
report through.

---

### T1 · Delete the six genre-less model families

**Why first:** the largest single reduction, it unblocks nothing and nothing blocks it, and every
later task operates on a smaller tree.

**Preconditions:** none.

**Delete — `src/composition_model/`:**
```
prelude_arch.py  prelude_derivation.py  sectional.py  variation.py  dialogue_model.py
fortspinnung.py  fortspinnung_grid.py  fortspinnung_layout.py  fortspinnung_model.py
fortspinnung_plan.py  fortspinnung_render.py  fortspinnung_reseat.py  fortspinnung_spans.py
fortspinnung_subject_draw.py  periodic_arioso.py  periodic_development.py
```
**`pedal_surface.py` is NOT deleted here — corrected at T1, moved to T10.** It is not a model: one
function, `draw_pedal_scale_bars`, no `CompositionModel` subclass, no registry entry, no `form:`. It
is planner code misfiled under `composition_model/` (the same misfiling `_figuration_spans` gets at
T4). Its importers were `prelude_arch.py` (deleted here) and `figuration.py`, which lives until T10 --
and it is imported at **module scope**, so deleting it at T1 breaks every compose. It dies with
`figuration.py` at T10.

`periodic_development.py` joins the list: `periodic.py`'s fortspinnung-treatment branch was its only
importer, so it has zero references once that branch goes.
`periodic_arioso.py` goes because no genre declares `idiom: arioso`; `periodic.py`'s `_is_arioso`
branch and its import go with it (T1 edit below).

**Delete — `src/figuration/`:** the whole `fortspinnung/` subpackage (35 modules), `arioso_*.py` (5),
`ground_*.py` (3), `idiom_fingerprint.py`, and `melody_core/{melody_core,melody_head,melody_fill,
melody_bass,melody_rhythm,head_from_subject}.py`. **Keep** `melody_core/melody_skeleton.py` and
`melody_skeleton_contour.py` — the planner reads them (T2 moves them).

**Edit:**
- `src/composition_model/__init__.py` — remove six imports and six `MODELS` entries.
- `src/composition_model/periodic.py` — delete `_is_arioso`, its branch in `render_model_body`, the
  `periodic_arioso` import, and the `PERIODIC_USE_FORTSPINNUNG` / `PERIODIC_USE_MELODY_CORE` /
  `PERIODIC_CIRCLE_OF_FIFTHS` branches. **The `render_gait` call is the only surviving branch**,
  which closes outstanding item 7 of `vm_migration.md` §8 (A001, D016).
- `src/common/constants_form.py` — delete the three now-unread env constants and
  `PERIODIC_CIRCLE_OUT_STEPS`; delete the stale `minuet_C_42 byte-identity guard` prose (§8 item 8;
  that guard was removed under E008).
**Edit — `data/taxonomy/legality.yaml`. Read this sub-task in full: the naive edit breaks every
compose.** `brief/vector_resolver.py:120-128` asserts two things at load, for every occasion, on
every run: `legal_forms` must be a **non-empty list**, and `default_form` must be **in** it. Stripping
the six deleted forms from each list therefore empties four occasions and dangles two defaults, and
the assert fires before any genre composes.

The edit, exactly:

| occasion | today | action |
|---|---|---|
| `toccata` | `[sectional, figuration]` | **remove the occasion** — both forms die, it has no genre file |
| `fantasia` | `[sectional]` | **remove the occasion** |
| `overture` | `[sectional]` | **remove the occasion** |
| `rondeau` | `[sectional]` | **remove the occasion** |
| `fantaisie` | `[figuration, periodic, imitative, sectional]`, default `figuration` | keep; strip to `[periodic, imitative]`; **`default_form` → `periodic`** |
| `canzona` | `[imitative, sectional]` | keep; strip to `[imitative]` |
| `prelude` | `[figuration, prelude_derivation, sectional, prelude_arch, baroque_grammar, device_schedule, fortspinnung, line_engine]`, default `figuration` | strip to `[figuration, device_schedule]` now; **`default_form` → `device_schedule`** at T6, and `figuration` leaves at T10 |
| `chaconne`, `passacaglia`, `folia`, `partite` | `[variation]` | **remove all four occasions** — `variation` was their only Form |
| `aria` | `[periodic, sectional]` | keep; strip to `[periodic]` |
| `concerto` | `[ritornello]` | untouched (§1.1) |

The last two rows were **missing from this table** and added at T1: deleting `variation` empties the
whole `ground` group (its header comment goes with them), and `aria` carries `sectional`. The rule
above is what governs, not the enumeration — an occasion whose `legal_forms` would empty is removed,
one that keeps at least one Form is stripped.

Then delete the six from the `forms:` block.

**Two idiom phantoms go in the same edit, for the same reason as `baroque_grammar`.** `arioso` leaves
`periodic.legal_idioms`, and `fortspinnung` leaves `figuration.legal_idioms` and
`imitative.legal_idioms`. Their engines die at T1, and `vector_resolver` validates an explicit
`--idiom` against the **form's** `legal_idioms` (line 232), so leaving them advertises a choice that
now falls through to a different renderer without erroring. A dangling *form* name is rot; a dangling
*idiom* name is silently different music. The constant `FORTSPINNUNG_IDIOM` **stays** —
`brief_resolver_genre.py:73` reads it, and an idiom is a taxonomy axis value that outlives its
engine. *(Superseded 2026-09-15, #0375: nothing read the constant after T10, and the idiom was
retired with the six others no live Form admitted.)*

**`baroque_grammar` is already a phantom** — it sits in `forms:` and in `prelude.legal_forms`, but
`BaroqueGrammarModel` was excised and is not in the registry. The loader does **not** check that a
named form exists, which is why this has survived. Delete both references in the same edit and note
it; it is the same class of rot this task exists to clear.

**Reject fixture (E007):** a `legality.yaml` with an occasion whose `legal_forms` is empty, and one
whose `default_form` is absent from its list, are both **rejected** by `vector_resolver`. Both
already hold — assert they still do after the edit rather than assuming.

**Delete — `tests/`:** every test whose subject is a deleted model. The 12 `fortspinnung_*_test.py`,
`idiom_fingerprint_test.py`, `melody_core_test.py`, `head_from_subject_test.py`,
`prelude_arch_test.py`, and the `prelude_*` suite bound to the deleted engines. **The rule, not a
list:** a test that imports a deleted module is deleted with it; a test that merely imports a
*relocated* symbol is repointed at T2. M010 already governs this — *"a test that cannot be written
without naming a particular genre is testing the genre, not the engine, and is deleted rather than
repointed."*

**Record before deleting.** For each deleted model, append to `vm_migration.md` §5.6 the one-line
`data/genres/*.yaml` that would restore it. The code is in git; the *knowledge that it existed* is
what is lost, and that is what the line preserves.

**Verify:** `grep -rE "prelude_arch|prelude_derivation|sectional|variation|fortspinnung|line_engine|
arioso" src/ tests/ data/` returns only `dance_readme.md` prose and `axes.md` §3a.

**THE RULE ALL FOUR ARE INSTANCES OF, stated first because it is the transferable part:**

> **A check that reports nothing is not evidence of nothing — ask what shape of absence each sweep
> is blind to.**

**Its sibling, learned twice on the ceiling spec** (`planner_authority.md` §10.8) — once when
`expands` being *descriptive* was read as a mechanism it could not reach, and again when a flat
sixth *"arriving as a chord tone, not a root"* was read as exempting it from a function that
operates on every chord pc:

> **A value's provenance does not determine which code paths touch it. The consumer does.**

**Four sweep lessons, learned one per task, recorded here because they generalise to T10 and
T12 — and each cost a spec error found only by checking the tree:**

1. **An engine can be reached by a NAME as well as by an import.** `fortspinnung_compose.py` and
   `tools/fortspinnung_audition.py` import `driver`/`compose` and name the dead engine only
   through a **genre string**, so no dotted-path sweep could find them (deleted at T2). A
   genre-string sweep is a separate check.
2. **On a partial move, the symbol's importers are not the module's importers.** T2 moved two
   symbols out of `figuration_spun_seat`; the spec named one importer, and a second
   (`figuration_spun_gesture.py:45`) surfaced only when the code was RUN.
3. **"Does not import X" is not "does not use X".** `figuration_arpeggio` reaches
   `FIGURATION_CHORD_TONE_LADDER` through `FIGURATION_FIGURE_SHAPES`, whose first entry IS that
   constant (T3). A name-based sweep answers a name-based question, and **reachability is not a
   name-based question.**

4. **A surviving module can lose a SYMBOL, and no module-level sweep sees it.** Invariant 3 asks
   which modules import a DELETED module. At P1a two test modules were found broken since T1 by
   the other shape: `composition_model.periodic` and `figuration.fortspinnung` still resolve as
   import targets, but `_mark_development_span` and `answer` had gone out from under them. The
   importer fails at COLLECTION, which is neither a red test nor a sweep hit — **it is silence.**
   *(Added at P1a, 2026-08-07.)*

   **The check is `pytest tests/ --collect-only -q`, it costs seconds, and it is now in every
   gate** (invariant 6b). It would have caught both at T1.

**And the older rule they also share: the spec's lists are illustrative; the tree is
authoritative.**

**Gate:** invariants 1–6. No audition — no live genre's notes change. Prove that: compose all seven
genres at one seed before and after, and assert the note counts are unchanged. *(This is a
within-change reproducibility check, not an E008 comparison-with-past: no quality judgement is made.)*

---

### T2 · Create `src/register/` and `src/emission/`; move the substrate

**Preconditions:** T1.

**Move to `src/register/`** (pure motion, no edits to bodies):

| from | symbols |
|---|---|
| `figuration/_skeleton.py` | `PosMidi`, `key_pos_midi`, `voice_base_pos`, `pedal_midi`, `octave_seats`, `_root_degree_in_frame`, `tonic_pedal_midi` |
| `figuration/figuration_span_frame.py` | `SpanRoles`, `span_roles`, `_bar_base_positions`, `_line_roles` |
| `figuration/figuration_spun_seat.py` | **`_cell_reach`, `_fig_seat_window` only** |
| `figuration/melody_core/melody_skeleton.py` | `melody_register_band`, `MelodyFrame`, `build_frame` (`head_reach` moved to `theory/head_shape.py`, A009) |
| `figuration/melody_core/melody_skeleton_contour.py` | `plan_register_trajectory` |

**Why the seat split matters:** `planner/figure_register_trajectory.py:108` imports `_cell_reach` and
`_fig_seat_window` from `figuration_spun_seat`. Under D2 the rest of that module relocates to
`src/realizer/` — and the planner must not import the executor. These two are seat **geometry**, not
note-making, so they belong in `register/` and the coupling dissolves. This closes §8 item 5.

**Move to `src/emission/`:**

| from | symbols |
|---|---|
| `figuration/_emit.py` | `RawVoices`, `spell_and_emit` |
| `figuration/figuration_chromatic.py` | **`_spell_chord_tone` only** — `src/grammar/emit.py:18` and `ritornello/suspension.py:26` import it, so it cannot die with the chromatic family *(both importers were cut with the ritornello Form, 2026-09-02)* |
| `figuration/figuration_checker.py` | `figuration_bass_rhythm_faults` |

**Rename on move (M006, M009):** drop every `figuration_` prefix and every leading underscore that
only marked package-privacy. `_spell_chord_tone` → `emission.spell_chord_tone`;
`figuration_bass_rhythm_faults` → `emission.bass_rhythm_faults`.

**Repoint every importer.** 33 modules outside `figuration/` import it today; after T1 fewer. The
list is mechanical: `grep -rlE "^(from|import) figuration" src/ tests/`.

**Verify:** `grep -rn "^from figuration\.\(_emit\|_skeleton\|figuration_span_frame\|figuration_checker\)"
src/` returns nothing. Both new packages' `__init__.py` are empty (L018).

**Gate:** invariants 1–6, plus the note-count identity check of T1. **Pure import motion must move
zero notes.** If it does, a move was not pure — stop and find it.

---

### T3 · One shared chord-derived ladder [finding #0294]

**Preconditions:** T2.

**Add `src/register/chord_ladder_pos.py`** (M006: the name is unique; `theory/chord_ladder.py` is the
MIDI-space sibling and is untouched).

**The rule (D4):** the ladder's rungs are the slot's chord tones **above the root**, in diatonic
position space, tiled by octave from `base_pos`. The root is excluded because the bass states it —
83.3% measured. Derived from `slot.chord_pcs`; **never a fixed tuple**.

```
offsets = the diatonic-position offsets of slot.chord_pcs above the root, ascending
          (third -> 2, fifth -> 4, seventh -> 6), root (0) EXCLUDED
rung k  -> base_pos + offsets[k % len(offsets)] + 7 * (k // len(offsets))
```

**The invariant, with its proof.** Every adjacent rung must be a third or wider
(`PIECE_LEAP_MIN_SEMITONES = 3`), or a monotonic run stops re-detecting as `F.arpeggio` and the mine's
keep-gates are stated over that predicate. Excluding the root guarantees it for **every** chord shape:

| chord | offsets | adjacent gaps | wrap gap |
|---|---|---|---|
| triad | 2, 4 | 2 | 4→9 = 5 |
| seventh | 2, 4, 6 | 2, 2 | 6→9 = 3 |
| seventh, fifth dropped (20.8%) | 2, 6 | 4 | 6→9 = 3 |
| seventh, third dropped (13.8%) | 4, 6 | 2 | 6→11 = 5 |

Every gap is ≥ 2 diatonic steps, and a diatonic third is ≥ 3 semitones. **The invariant holds by
construction for all four shapes**, which is what the retained-root ladder could not do.

**Edit:**
- `src/realizer/realize_ladder.py` — `chord_tone_pos` takes the slot and delegates here. Delete
  `_TRIAD_POS_OFFSETS`.
- `src/common/constants_figuration.py` — **`FIGURATION_CHORD_TONE_LADDER` STAYS until T10.**
  *(Corrected at T3; the original said delete it, and said the legacy arpeggio would use the
  shared ladder until T10. Neither is implementable.)*

**Why the two ladders cannot be merged, with the mechanical proof.** `constants_figuration.py:184`
asserts, at import, that every legacy figure shape's ladder **opens on the root**
(`_shape.ladder[0] == 0`). D4 **excludes** the root. They are structurally disjoint, and the
assert refuses the merge at load. On top of that the legacy consumers index a FIXED-length
ladder by position — `shape.peak_indices` / `trough_indices`, validated at `:193` as real rungs
— while the shared ladder is per-slot and 2 or 3 rungs long depending on the chord. Merging is
a peak-selection redesign, in `figuration_arpeggio`, which is **live prelude code**: an audible
change with no ear budgeted, in a module T10 deletes.

**Both legacy consumers reach the constant, and one does so transitively.** `figuration_pedal`
imports it directly; `figuration_arpeggio` imports `FIGURATION_FIGURE_SHAPES`, whose first
entry's `.ladder` **is** that constant (`constants_figuration.py:167`). *"Does not import X" is
not "does not use X"* — recorded as a sweep lesson below.

**The A007 breach is accepted, nominal, and expires at T10.** Two ladders exist from here to
T10. They serve **disjoint engines** — the shared one only the VM's primitives, the legacy one
only families no VM span renders — so they cannot disagree in any rendered piece. A007 exists
to stop one musical fact having two homes that DRIFT; two homes that never meet is bookkeeping,
and T10 deletes the legacy one with the family it serves.
- `figuration_pedal`, `FIGURATION_FIGURE_SHAPES` and `tests/seed_variance_test.py` are
  untouched at T3 for the same reason.

**Tests** (`tests/chord_ladder_pos_test.py`, `check_*` per `pytest.ini`), four per E004:
- POS technical: all four shapes above give gaps ≥ 3 semitones; rung *k* is a pure function of *k*.
- NEG technical: a ladder including the root is **rejected** by the gap assertion (the reject fixture).
- POS musical: a monotonic run over a seventh chord re-satisfies `figure_run`'s arpeggio predicate.
- NEG musical: a run laid on the old `(0,2,4,7,9)` ladder over a seventh chord **omits** the seventh
  — the fixture that fails before this task and passes after.

**Gate — RE-PLANNED at T3. `chord_not_stated` and the ear both move to T9.**

The original gate asked for `chord_not_stated` to fall from 21 on prelude/C/1000, with an ear.
**It is vacuous, in exactly the way T0 found T6 to be**, and for a reason that has to be traced
rather than assumed:

- The prelude's 21 errors come from the arpeggio **VOICING** (`_figure_tones`' mid-rule, the Q2
  trap `vm_migration.md` §4.1 places in the legacy shape table), not from either ladder. T3
  cannot touch them.
- The shared ladder is reached only by `realize_broken_chord` / `hold` / `osc_axis` — the VM's
  primitives — and the VM claims only `figure_family == "pedal"` spans on a genre routed
  `realizer: vm`, which none is until T6.

**So T3 changes nothing any live genre renders, and its falsifier is byte identity, not a fault
count: all seven genres identical. A moved note means a ladder is reachable by a path nobody has
found — a full stop, not a result.** *(Measured at T3: all seven identical.)*

**Gate:** invariants 1–6, seven-genre byte identity, and the fixtures. **No `chord_not_stated`
measurement, no ear** — both are T9's, where the prelude body first renders through this ladder.

**The retired gate text, kept because its warning still governs T9:**
- `chord_not_stated` on `prelude/C/1000` **falls from 21**, and the residual sits inside the measured
  drop set (fifth absent ≤ 20.8%, third ≤ 13.8%). **Not zero** — zero overshoots the corpus.
  **Never report it alone.** It counts slots where a chord tone is missing, so **the cheapest way to
  make it fall is to play more notes** — a busier, less shaped surface scores better. That is the
  checker-optimising failure `way_of_working.md` was written about, aimed squarely at this plan's
  headline gate. Report it beside **notes-per-bar and the piece's note total** (T0b's dashboard), so
  a fall bought by density is visible instead of reading as progress.
- **Operator ear.** This moves every prelude: the upper voice becomes airier and less anchored.
  `chord_not_stated` proves the note is *present*; it says nothing about whether it is *reached*
  idiomatically — that is T3b's, and this gate must not be read as closing it.

**T3b · Approach — blocked on T3a's measurement, not on scope.** Bach walks onto the seventh 49.6% of
the time and leaps onto it 32.6%; a ladder is a leaping device and can only ever produce the second.
D004 keeps approach out of the *ladder*; it does not make approach someone else's problem. T3b is
unspecified because **the shape of the fix is unknown until T3a runs**, and it must never be read as
closed by T3's gate.

---

### T3a · Measure how Bach reaches the seventh, and which figure claims the approach

**Preconditions: none.** Reads only committed artefacts; independent of every other task and of the
corpus rebuild. May run before T1.

**The question.** The corpus says half of Bach's sevenths are walked into. The figure taxonomy says
an arpeggio's every adjacent interval is a leap (`figure_shapes._arp_ok` requires
`a.chordtone and b.chordtone and is_leap`). **Both cannot describe the same run.** Either the
step-approach lives inside a figure our vocabulary cannot express, at a seam between figures, or in
no figure at all. Each answer makes T3b a different task, so the measurement precedes the design.

**Why the fragment distribution is NOT the evidence** (recorded so the wrong link is not re-made).
`_run_claim` walks `resid` — a **gapped** index list — and evaluates `ok` across the gaps, so a claim
may span an excluded token; `classify`'s output loop then regroups in **token** order and chops it
there. The excluded tokens are therefore ones already claimed by a higher-precedence figure
(frame / hold / osc) or below the figuration band — **not** step-approaches. A step-approach at
figuration speed sits *in* `resid` and fails `_arp_ok`, which breaks the group by a different path
and leaves its notes unclaimed. So #0293's 494 single-note `F.arpeggio` runs are a grouping defect
and carry no approach signal.

**Inputs, all committed:** `data/mined/{preludes,inventions}/detected_raw.json` and `decorated/`;
`tHarmony` for the planned chord per span. No mining run, no corpus rebuild.

**Method.** For every span whose chord carries a seventh, locate the token that first sounds the
seventh and record:

1. the melodic interval, in semitones, from the preceding token in the same stream;
2. whether the preceding token's pitch class is in the slot's `chord_pcs`;
3. which figure claims the **seventh** token — `F.arpeggio`, `F.scale`, an osc family, or `unclaimed`;
4. which figure claims the **preceding** token, and whether an `F.arpeggio` run terminates on it;
5. the slice, and the seventh's chord function.

Instrumentation lives in a **new module under `analysis/`** (A009 — it may import analysis) and
**must not modify `figure_shapes.py`.** This is a measurement, not a fix.

**Branches, declared in advance so the result is falsifiable** (way_of_working: predict, then run).
Let *S* be the share of sevenths reached by step from a non-chord-tone.

| branch | reading | T3b becomes |
|---|---|---|
| **A** | *S* ≥ 0.40, approach token mostly `unclaimed` or `F.scale`, immediately after an `F.arpeggio` run ends | approach is a **seam between figures**: a mixed-figure span, or a planner-scheduled scale cell where the chord carries a seventh |
| **B** | *S* ≥ 0.40 and the seventh sits **inside** an `F.scale` run | approach is the **scale primitive's**: schedule `F.scale` against seventh-bearing slots |
| **C** | *S* ≥ 0.40 and both the seventh and its approach are **unclaimed** | the taxonomy has **no figure** for it: T3b is a new primitive, and the mine has been blind to it |
| **D** | *S* < 0.40, or no reading above holds a majority | **report and do not design.** Escalate for a ruling; a mixed result is not a licence to guess |

**Fixture (E007).** The instrumentation ships a synthetic voice-bar with a known step-approached
seventh, which it must classify as step-approached, and one with a leapt-to seventh, which it must
not.

**Deliverable.** A numbered section appended to `planner_authority_measurements.md` (where
measurements live), and the branch recorded in §6 of this file. **T3a changes no engine code.**

**Gate:** invariants 1–3 only. Nothing composes; nothing is auditioned.

---

### T4 · Move the span tiler; isolate the gait cluster

**Preconditions:** T2.

- Move `composition_model/figuration.py::_figuration_spans` (and `_span`, `_assign_lead_roles`) to
  `src/planner/figuration_span_plan.py`. It is span tiling — planning, not a Form. Repoint
  `periodic.py:55`. Closes §8 item 4.
- Repoint `figuration/gait_renderer_bass.py:15` and `figuration/ground_bass_walk.py:19` to import
  `_walk_parallel` from `figuration_walk_line`, its home. **`ground_bass_walk.py` is deleted at T1**,
  so only the gait edit survives. Closes §8 item 3.

**Verify:** `grep -rn "from figuration.figuration_renderer import" src/` returns no `gait_*` hit. The
gait cluster's figuration closure is exactly 8 modules: the 7 `gait_renderer*` plus
`figuration_walk_line`.

**Gate:** invariants 1–6 + the note-count identity check. **This is the prerequisite for T10** — the
facade cannot be deleted while it is the dances' only route to `_walk_parallel`.

---

### T5 · The unmined-genre refusal gate [finding #0292]

**Preconditions:** T2.

Built to `vm_migration.md` §5.3a, whose three answers are settled. Model on
`src/axis_draw/axis_artefact_load.py::axes_for` (deleted 2026-09-15), which solved the identical
problem for the planner axes.

- **Criterion — attribution, not age.** An overlay is mined *for this genre* iff its provenance
  names `slice.name == brief.schedule_type` **and** `slice.genre == brief.genre`. Promotion copies
  `data/mined/<slice>/provenance.json`'s `slice` and `corpus` blocks into the promoted grammar, since
  composition reads `data/grammars/` and never `data/mined/`, and the realizer may not import
  `analysis/` (A009) — the stamp crosses as **data**.
- **Two refusal sites, two messages.** Brief resolution raises a *configuration* error naming the
  genre file and the available slices. `_overlay_path` asserts a *data* error naming the mismatch;
  it is unreachable if the first holds, which is what makes it the right assert (D010).
- **The hatch names the lender:** `--borrow-mine <slice>`, recorded in the `.trace` at the resolve
  line and in the piece header, and **not settable from a genre YAML**.

**Scope the brief-resolution check to `realizer == "vm"`, or this task breaks all four dances.**
The dances are unmined by definition (D1) and compose on the legacy route. An unscoped check fires
for them too, and **invariant 4 fails at T5's own gate.** The refusal is about *the VM composing on
another slice's numbers*; a genre that never reaches the VM is not in its scope. Ship the fixture:
a dance genre at `realizer: legacy` **composes**, and the same genre at `realizer: vm` is **refused**.

**Do not widen `grammar_load`'s typo guard** — that is about a malformed grammar; this is an absent
one, and folding them makes a missing genre read as a syntax error.

**Reject fixtures (E007):** a genre with `realizer: vm` and no promoted overlay is rejected at brief
resolution; an overlay attributed to another genre is rejected at `_overlay_path`; a
`--borrow-mine preludes` run composes **and** emits the borrow in its trace — the fixture that fails
if the hatch goes quiet.

**Gate:** invariants 1–6. No audition — no genre's notes change.

---

### T5a · Build the round-trip gate — it does not exist

> **RETIRED 2026-09-15 (operator ruling, survey tranche B).** T5a built LAYER 1
> (`analysis/proof/roundtrip_vm.py`) and LAYER 2's prescription boundary and scorer
> (`realizer/realize_prescribe.py`, `analysis/device/prescribe.py`, `analysis/device/detect_eval.py`),
> never `ingest.py`, and no compose path wrote the sidecar or ran the ledger: only their own tests
> called them. The VM migration completed without the gate, so the four modules and their two test
> files were deleted; the A009 boundary fixture that lived in `tests/roundtrip_vm_test.py` moved to
> `tests/analysis_imports_no_engine_test.py`. The text below records what T5a was for.

**Preconditions:** T5.

**T6's gate cites `recipe_driven_realizer.md` §10 as if it were runnable. It is not.** All three
analysis-side modules §10 depends on are **missing**, specced in its §8 and never built because the
genre that would have exercised them was culled:

| module | responsibility |
|---|---|
| `analysis/proof/roundtrip_vm.py` | the LAYER-1 structural ledger, **forked** — three of stock `roundtrip.py`'s predicates false-fail on the real device-schedule surface (§10.3: strict `==7` fifths, `F.scale`-in-the-close, fixed track1=bass) |
| `analysis/device/prescribe.py` | `ResolvedPlan` → per-(voice,bar) ground-truth labels, the LAYER-2 target |
| `analysis/device/ingest.py` | realised notes → `.note` + DB row → `DecoratedPiece` for `detect_piece` |

Build all three to §10, with each fork shipping a fixture the **old** predicate fails and the new one
passes (E007).

**Two things this gate is not, stated so it is never read as either.**

**It does not judge musical value.** `analysis/proof/roundtrip.py` says so in its own opening:
*"Mining that cannot be executed back into notes, and recovered again, has proved nothing. This is
the only automated falsifier the pipeline can have. It does not judge musical value — the ear is the
only oracle for that — it judges whether a mined grammar says what the notes say."* It answers *does
the renderer do what the plan says*, and nothing else.

**A perfect loop round-trips perfectly.** Sixteen identical bars recover every label at precision and
recall 1.0. §10's tables look like a quality score and are not one. **Boredom is T0b's instrument,
never this one**, and a green round-trip beside a dead dashboard means the piece is dead.

**Under modulation it must refuse, not score** (§3.1). §10.4's harmony-agreement pre-gate — re-inferred
root ≥ 90%, chord-tone flags ≥ 85% — precedes figure precision/recall, because `decorate` re-infers
harmony under a *global* `guess_key` that is lossier than the grid the realizer built against. Below
those floors the gate reports **unchecked**; it does not report a low score that reads as a bad surface.

**T0b's `figure_mix` unblocks here.** That measure refuses permanently until `ingest.py`
exists: `figure_shapes.classify` partitions `Tok`s, and a `Tok` carries `deg`/`chordtone`/
`susp` -- decoration facts produced against a harmonic reading, not recoverable from a
`.note`. When `ingest.py` lands, wire `piece_boredom.figure_mix_refusal` to the real mix and
T0b's profile completes; otherwise it stays `UNCHECKED` for ever and nobody remembers why.

**Gate:** invariants 1–3, plus the forks' reject fixtures passing. Nothing composes for acceptance.

---

### T6 · Make the VM route permanent — a SMOKE TEST, not an audition

**Preconditions:** T3, T5, T5a. T0's verdict is recorded and understood.

**Demoted by T0's result (2026-08-07).** This task was written as the first audition. It cannot be
one: the VM's whole surface is `D.pedal`, which appears in roughly **2 seeds in 9** and spans **2
bars of ~40** where it does. Seven seeds in nine would audition a piece the VM never touched, and on
seed 1000 `realizer: vm` was proved byte-identical to `legacy`. **An ear spent here buys nothing**,
and worse, it would read as evidence about the VM. **The first ear gate is T9.**

What T6 is for: making the genre edit permanent, and proving the route survives a seed that actually
reaches it. **Compose seeds 1004 and 1006 specifically** — T0 established those are the two in nine
whose walk draws `D.pedal`. A seed that renders no VM span proves nothing here.

**Single-key render, and this is a precondition, not advice.** #0294 predicts `realize_contract.py:45`
**fires** on a chord that is not the diatonic triad on its root — a secondary dominant, a borrowed
quality — because `pos_midi` applies no chromatic alteration. A modulating prelude is the normal case,
so the first VM compose may simply throw. §10.4 already constrains the first gate to a single key;
honour it here, and treat a throw as **the #0294 prediction confirming**, not as a build failure.

**Edit `data/genres/prelude.yaml`:** `form: device_schedule`, `schedule_type: preludes`,
`cell_source: mined`, `realizer: vm`. The legality matrix already permits the pair
(`legality.yaml:104`); both grammar files exist. **Also set `prelude.default_form: device_schedule`**
in `legality.yaml` — T1 left it at `figuration`, and T10 deletes that form, so the loader's
`default_form in legal_forms` assert must be satisfied before then, not after.

**Predict before composing** (way_of_working's one rule). The VM claims only spans with
`figure_family == "pedal"`, so **the 2-bar gather renders through the realizer and everything else
renders on the spun engine**. Write the prediction down and compose.

#### T6 · RUN 2026-08-07 -- two defects, an operator ruling, and the new baselines

**Nine of nine compose.** Prediction 4 never fired: `realize_contract`'s `chord_pcs` check
passed on every seed, so #0294's second half remains **untested**, not disproved. It stays
live for T9.

**Two defects, both introduced by T3's ladder, both invisible to byte identity** because no
live genre reached the VM's primitives before this task:

1. **The compass overshoot.** D4 changed rungs-per-octave from 3 to 2 on a TRIAD, so
   `_ARPEGGIO_SPAN_RUNGS = 6` -- which meant "two octaves" in the old ladder's units, as its
   own comment said -- climbed three octaves and left the instrument range. Fixed by
   expressing the extent in OCTAVES and deriving the rung count from the live ladder. On a
   triad this restores the old reach exactly (top at position 11); on a seventh it lifts by a
   third, which is D4's intended effect.
2. **The `cadence_arch` turn collapsed.** With `span_rungs == descent == 4` the climb's last
   rung and the descent's first were the SAME rung: a repeated pitch, delta 0, failing the
   leap assert. **The old code worked by arithmetic accident** -- with 6 rungs and a 12-note
   climb, `11 % 6` happened to be 5 -- and nothing enforced it.

**OPERATOR RULING (2026-08-07): the funnel always reaches the bottom.** *"The descent takes
as many notes as it needs; the climb takes the rest of the bar. The landing point is the
invariant; the moment the run turns over may move, and may differ by chord."* So `descent`'s
purpose -- descend chord tones to the chord base -- governs, and "over the last beat" is
demoted to how long that took on the root-anchored ladder.

Implemented as: `descent = span_rungs - 2` (two below the summit, because ONE below repeats
the climb's second-to-last pitch two positions back and trips `osc_mask` -- the old ladder
skipped a rung at the turn and nothing said so), and the climb's PHASE chosen so it ends on
the summit for every ladder and bar size. On a seventh at 16 notes this reproduces the old
allocation exactly (phase 0, descent 4), so the generalisation changes nothing where the old
arithmetic was right.

**THE TWO BASELINES.** T6 changes the FORM; T9 changes VM COVERAGE. Recording both keeps
those variables separable, which is the whole reason T0 exists.

| measure | LEGACY `figuration` (T0b, seed 1000) | `device_schedule` + VM-on-pedal, seed 1004 (REACHES the VM) | seed 1000 (does NOT) |
|---|---|---|---|
| bars / notes | 29 / 374 | 47 / 829 | 40 / 229 |
| `notes_per_bar` | 12.9 | 17.64 | **5.725** |
| `notes_per_bar_var` | 7.334 | 29 | 2.749 |
| `shape_ratio` | 0.8148 | 0.8444 | **0.4167** |
| `recurrent_bars` | 0.3448 | 0.3404 | 0.5 |
| `ambitus_spread` | 5.568 | **6.664** | 4.173 |
| verdict | OUT: `notes_per_bar` | OUT: `ambitus_spread` | OUT: `notes_per_bar`, `var`, `shape_ratio` |

Bach's band, 43 4/4 preludes: `notes_per_bar` 15.69-31.7, `var` 3.358-55.17, `shape_ratio`
0.4706-1, `recurrent_bars` 0-0.6857, `ambitus_spread` 3.215-6.498.

**Read with care, because almost none of this is the VM's doing** -- it renders ~2 bars in 40.
The Form switch moved the surface far more than the realizer did, which is exactly what the
two-baseline discipline is for. The seed that does NOT reach the VM is the sparser and more
repetitive of the two on every measure, so the device schedule's own variance across seeds
dwarfs the VM's contribution at this coverage.

**Gate:** the whole nine-seed scan composes (T0's regression set — it caught a 100%-crash defect the
targeted tests could not see); the round-trip built at T5a, which **refuses rather than scores** if
harmony agreement is below its floors (§3.1); T0b's dashboard recorded as a datum.
**No ear.** Bob and the operator are spent at T9, where there is something of the VM's to hear.

---

### T7 · Join the two halves

**Preconditions:** T6 green.

- `realize_span._realize_bar` calls `companion_of(...)` from `realize_companion_table` instead of
  `drone_bar` directly. The companion name comes from the device recipe.

  **Measured, and this is now the task's main musical payload** — `planner_authority_measurements.md`
  §9, taken after T0's render when the operator's ear reported the pedal bass as *"2 D3 minims per
  bar"*. In Bach's two-voice `D.pedal` spans the lower voice **MOVES 93.3%** of the time and holds
  6.7%; its note values are quaver 39.6% / crotchet 31.1% / semiquaver 27.9%, and **minim 0.7%**.
  Across all textures, **84.4% of pedal spans have no voice sustaining anything at all** — `D.pedal`
  is a harmonic *prolongation*, not a held note, and realising it as a drone is a category error.

  So the drone is not the wrong *rate*, it is the wrong *companion*, chosen 100% of the time because
  the call site is hardcoded. `walk` is already in `_COMPANIONS`. **Draw the companion (D018) at
  roughly 93% moving / 7% held**, with the held case at **one** note per bar, not two. Do **not**
  re-tune `_DRONE_STRIKE`: that fixes the 6.7% and leaves the 93.3%, which is the fourth hard stop.
- `realize_dialogue.run_dialogue` accepts `realize_figure` as its `lead_of`, replacing
  `dialogue_model._make_runner` (deleted with `dialogue_model.py` at T1). **NOT DONE at T7,
  and the reason is that T1 hollowed it out:** `run_dialogue` already takes `lead_of` as an
  injected callable, and its only remaining callers are `tests/companion_socket_test.py`,
  `socket_coverage_test.py` and `socket_fixtures.py` -- its production caller WAS
  `dialogue_model.py`. Wiring `realize_figure` into a socket nothing reaches would be
  untestable preparation; it belongs with **T11**, where an invention's `D.trade` gives it a
  first real driver and the wiring can be exercised rather than asserted. (No driver came:
  `realize_dialogue.py`, `socket_fixtures.py` and the dialogue checks were deleted at the parts
  core's K3, address-or-delete.)
- The carrier-swap schedule moves to the planner as a drawn parameter. **CLOSED BY T1, and
  nothing was built here.** `dialogue_model.py:95`'s `((bar - 1) // _SWAP_BARS) % 2` died with
  the file. Verified at T7: no swap schedule survives anywhere -- `run_dialogue` reads
  `dw.lead_high` off the `DialogueWindow`s its **caller supplies**, so the schedule is already
  DATA passed in rather than a modulus computed in the executor, which is what R4 asks for.
  Inventing a planner draw for a schedule nothing reads would be building to a spec line
  rather than to a need. **§8 item 6 is closed-by-T1**, not closed-by-T7.

**Gate — NO EAR (supervisor override, T7, same arithmetic that demoted T6).** The stated gate
was "T6's render re-auditioned fresh". The VM renders ~2 bars of 47, on 2 seeds in 9, so a
companion change there is two bars of music and an ear spent on it would read as evidence
about the VM. **The first ear remains T9.**

Invariants 1–6; six-genre byte identity; the nine-seed scan; T0b's dashboard against the T6
baseline, reported on the seed that reaches the VM.

---

### T8 · Relocate the spun engine into `src/realizer/` [D2]

**Preconditions:** T2, T7.

Move all **18** spun modules -- `figuration_spun_*` (**14**), `spun_elaboration`,
`spun_thread_*` (3) -- into `src/realizer/`, **bodies unchanged**. Drop the `figuration_`
prefix. `figuration_spun_seat` moves minus the two geometry helpers T2 took.

*(Corrected at T8: this said 17 and 13, as does `vm_migration.md` S1.5's ledger. The tree has
14 `figuration_spun_*`. Counted from the tree, which is authoritative -- moving 17 and leaving
one behind is exactly the partial-move defect class this task exists to stress.)*

**This is file motion, not a rewrite.** The private ear tuning — `_bar_bases`, `_cell_reach` seating,
the bar-parity rotation arch, `_BASS_LED_SUPPORT_LIFT` — moves intact and is
not re-derived. (The lift was later promoted to `constants_figuration`, and at the N-voice parts core's K4
became Form data, the seat-target file's `principal_lift` -- `nvoice_parts.md` §3.3.) That is exactly what D2 rules. (The rosalia agogic lean stood in this list until
2026-08-15, when it was DELETED rather than moved: a hardcoded 1/8 duplicating the planner's drawn
relief schedule, which also broke the figure's bar tiling — `prelude_subject_spine.md`, "What landed".)

**Gate:** invariants 1–6 + the note-count identity check. **A relocation that moves a note is not a
relocation.**

---

### T9 · Widen VM coverage to the spin device

**Preconditions:** T8.

`realize_plan.vm_figure_bars` claims spun spans as well as `pedal`. `state_subject` dispatches to the
relocated `render_spun_span` — whole-span delegation per `recipe_driven_realizer.md` §5.6, unchanged
in behaviour, now inside the VM's dispatch. **The prelude's body is now VM-rendered.**

**Also fix, because this task is where it bites:** `assert_run_realizes` is called on the whole bar
but its design says *maximal run* (`recipe_driven_realizer.md` §4.8), so `FIGURE_RUN_MIN_NOTES` is
vacuous — a bar always holds ≥ 8 notes at `denom >= 8`. Restate it per run, which is the granularity
`figure_shapes.classify` claims at. This is the consumer half of **#0293** and closes §8 item 1.
Expect it to reject `notes_per_run: [2, 4]` runs — that is the point, and the producer half is #0293's.

**Three predictions, written before this gate runs (T3), so nothing here is diagnosed fresh
or mis-attributed to the VM.**

1. **`chord_not_stated`'s residual will contain missing-ROOT slots, and the gate's own criterion
   would fail on them.** D4 gives the root to the bass, which states it 83.3% of the time; in the
   other 16.7% the root may sound nowhere in the span. A missing root is **not** in Bach's
   measured drop set (fifth 20.8%, third 13.8% — the root is never dropped), so *"the residual
   sits inside the measured drop set"* is not satisfiable by construction. **Do not deviate from
   D4 to pre-empt this** — it is an operator ruling; measure what it costs, and that measurement
   is the evidence any revision would need.
2. **The ladder fixes DEGREES, not PITCHES under alteration.** All eight drawable chord qualities
   (`data/mined/_corpus/chord_quality.yaml`: dom7, major, minor7, minor, major7, halfdim7,
   diminished, dim7) collapse to `(2, 4)` or `(2, 4, 6)` in position space, so the ladder cannot
   distinguish `dom7` from `major7` from `dim7`. The quality difference is entirely `pos_midi`'s,
   and `pos_midi` is a pure diatonic map of the frame key applying no accidental. **On a
   secondary dominant or a borrowed quality the emitted pitch is the diatonic approximation and
   `chord_not_stated` flags the altered tone as missing.** That is #0294's second half (§6, T3b),
   NOT a T3 regression.
3. **`realize_contract.py:45` may fire, and a throw is the prediction CONFIRMING** rather than a
   build failure (#0294). Same cause as (2).

**Gate — THE FIRST EAR GATE OF THE WHOLE PLAN** (moved here from T6 by T0's result). This is the
first task at which the VM renders a device that actually occurs: the spin family is on every walk
T0 observed, where `D.pedal` was on two in nine. Until here, the VM's contribution to a typical
prelude is zero bars and no ear is worth spending.

Invariants 1–6; the nine-seed scan composes; T0b's dashboard beside `chord_not_stated` and
notes-per-bar; **the T5a round-trip at LAYER 1 ONLY** -- LAYER 2 reports `unchecked`, having
no feed (S6); a gate that names an instrument it does not run is S3.1's failure one level up
-- **then** Bob (blind), Chaz, and the operator's ear.

**The LEGACY baseline, measured at T0b and recorded here so this gate can attribute what it
sees.** On `prelude/C/1000` at `form: figuration`, `realizer: legacy` (i.e. with the VM
touching nothing):

| measure | legacy | Bach band (43 4/4 preludes) |
|---|---|---|
| `recurrent_bars` | **0.3448** | 0 .. 0.6857 |
| recurrence histogram | `{10:2, 12:1, 14:1, 20:1}` — **no consecutive pair** | — |
| `notes_per_bar` | **12.9** | 15.69 .. 31.7 (OUT, too sparse) |

Two things follow. **The scattered-repeat defect is the legacy engine's, present today** —
five verbatim bar recalls, none consecutive, so the literal-repeat law scores zero on all
five. And `Dist.pick`'s period-100 recurrence remains **untested**: nothing in that render
went through the VM's kernel. At this gate the VM finally does, so a `recurrent_bars` reading
above 0.3448 is the prediction confirming and one at or below it is the VM leaving recurrence
alone — a distinction impossible to draw without the number above.

---

### T10 · Delete `FigurationModel` and the budget family

**Preconditions:** T4, T9 green.

**Delete — `src/composition_model/`:** `figuration.py` and `pedal_surface.py` (moved here from T1:
`figuration.py` was its last importer). **Delete — `tests/`:** `pedal_scale_cascade_test.py`.
**Delete — `src/figuration/`:** `figuration_renderer.py` (the facade), `figuration_arpeggio*.py` (3),
`figuration_bariolage.py`, `figuration_chordal.py`, `figuration_chromatic.py` (T2 took
`spell_chord_tone`), `figuration_inner_fill.py`, `inner_fill_core.py`, `figuration_pedal.py`,
`figuration_pedal_scale.py`, `figuration_scalar.py`, `figuration_suspension.py`,
`figuration_walk.py`, `rhythm_budget.py`. **Keep `figuration_walk_line.py`** — a shared voice-leading
helper the deferred dances need.

**Edit:**
- `device_schedule_vm_route.render_one_span` — delete the legacy fallback branch and the
  `render_figuration` import. The route is VM-only.
- `composition_model/__init__.py` — remove `FigurationModel`.
- `data/taxonomy/legality.yaml` — remove `figuration` from `forms:` and every `legal_forms`
  (`axes.md` §5: form is a preset, dissolved).
- `common/constants_taxonomy.py` — delete `IDIOM_FIGURE_FAMILY`; `common/constants_figuration.py` —
  delete `VALID_FIGURE_FAMILIES`, `FIGURE_FAMILY_DEFAULT`, **and `FIGURATION_CHORD_TONE_LADDER`
  with `FIGURATION_FIGURE_SHAPES` and its import-time guard** (deferred here from T3: the legacy
  ladder must open on the root and the shared one excludes it, so they could not be merged while
  both engines lived). **Delete `tests/seed_variance_test.py`'s ladder assertion with them.**
  This is where T3's accepted A007 breach expires.

**Gate:** invariants 1–6; the prelude re-auditions clean.

#### T10 · LANDED 2026-08-14 — after the chromatic probe was migrated to the VM (#0295 ruling)

The edit list missed a consumer: `src/chromatic/panel_render.py` (driven by `tools/chromatic/generate.py`,
tested) called `render_figuration` at `figure_family` in `{arpeggio, chromatic}`. Operator ruled
(2026-08-14): **migrate the probe to the VM**. Done — `panel_render` renders each constant-key region
span through the VM `broken_chord` via `realizer.realize_authored.render_authored_arpeggio_span` (an
authored figure recipe, since the probe has no slice to mine). That surfaced #0294 (the probe's minor-key
dominants crashed the diatonic ladder); fixed note-neutrally (the ladder now snaps to the chord's real
pitch class). With the probe migrated, nothing consumes the budget engine, and T10 deleted it:
`FigurationModel` + the budget family (18 modules), the VM route made VM-only, the constants and the
`figuration` Form removed. Byte-identical for every composing genre; all seven compose; chromatic renders
all 8 through the VM. **T12 (rename) then followed.** #0295 records the ruling and the three options.

---

### T11 · The invention onto the VM

**Preconditions:** T10 (see T11's run below — functionally independent of T10's deletions).

`data/genres/invention.yaml`: `form: device_schedule`, `schedule_type: inventions`, `realizer: vm`.
Its `figures:` overlay is its own slice's mine, so T5's gate passes on attribution.

**This deletes nothing** — the imitative path touches no figuration module. It is the engine's real
audition: an invention is a carrier-swap dialogue, so `D.trade` drives T7's joined runner and
companion tables against each other for the first time.

**Keep `form: imitative` reachable until the ear rules.** If the VM invention loses, revert the YAML;
nothing else depends on it.

**Gate:** invariants 1–6; A/B against the imitative render; operator ear.

*(Superseded 2026-08-16: the invention returned to `form: imitative` (`ba246faf7`, "invention→imitative
+ gate-and-pick head selection") and composes there today (`data/genres/invention.yaml`); it keeps
`device_grammar: inventions` for its development walk. The run below is the record of T11 as
landed.)*

#### T11 · RUN 2026-08-14 — Bob FIT, but HELD on invariant 4 (pre-existing #0296)

Three edits the spec line did not name were required, all found from the tree, not guessed:
1. **`device_schedule.legal_idioms` gains `dialogue`** (`legality.yaml`). The invention declares
   `idiom: dialogue` and the occasion default is `dialogue`; `vector_resolver` validates the genre idiom
   against the FORM's legal set, and `device_schedule` listed only `[broken_chord, scalar]`. The
   invention's `D.trade` ground IS a dialogue, so this is the honest fix — the device ISA owns the
   surface, so the idiom is a taxonomy label (inert for the VM route).
2. **`cell_source: subject_generator`, NOT `mined`.** `device_schedule_cells.py` rules the invention
   keeps the subject generator (its cell is a SUBJECT, not a figure) — the 2026-08-04 ruling named the
   prelude path only. So no `inventions_cells.yaml` is needed; mirroring the prelude's `mined` throws
   for a missing vocabulary.
3. Prediction 3 (#0294's `realize_contract` throw) did NOT fire on the audition seed; the invention
   composes on ~11/12 seeds.

**Result:** invention seed 1000 → 28 bars, 476 notes, 6 errors (low `chord_not_stated` residual).
**Bob returned FIT** (blind, `.note` only, isolated): a genuine two-part invention, the carrier-swap
invertible counterpoint (T7) working ("behaves, not decoration"), a subject that develops, an authentic
circle-of-fifths cadence, a real registral arc. Faults noted, non-sinking: parallel twelfths bar 4, a
chromatic patch he'd want to hear, tessitura extremes, narrow rhythmic vocabulary.

**LANDED** after fixing its blocker. Invariant 4 (compose at seed 1) first failed — invention seed 1
hard-threw on the pre-existing shared **#0296** Q3 bug (`V/V -> V`). Per way-of-working ("the blocker IS
the change"), #0296 was fixed note-neutrally (a validator false-positive on a compelled applied-dominant
pair — see its Resolution): prelude/invention seed 1000 byte-identical, so **Bob's FIT verdict stands
unchanged**, and all seven genres now compose at seed 1. #0294 remains (mixture seeds still hard-throw,
prelude 3/7/1006, invention 1001 — a separate deferred ladder-spelling defect). T11 + #0296 integrated;
seed 1000 named for the operator's morning ear.

---

### T12 · Rename the remnant

**Preconditions:** T10.

`src/figuration/` now holds only the dance surface: `gait_renderer*.py` (7) + `figuration_walk_line.py`.
Rename the package to **`src/gait/`** and drop the `gait_renderer_` prefixes. A package holding only
the dance surface is not "figuration", and `gait` names a **technique**, not a genre — `axes.md` §3a
already draws that line, and M009 requires it.

**Preconditions:** T10 — **and a step-9 ruling on `src/surface/`, which T12 cannot pass without.**

T1 kept `arioso_pulse_accompaniment`, `arioso_fill`, `arioso_rhythm`, `arioso_voicing` and
`melody_core/melody_fill.py` because `src/surface/`'s render half imports them at module scope. Those
five **fail this task's gate** while they sit under `figuration/`. The likely exit is **relocation,
not deletion**: `surface/` is their only remaining consumer, so moving them into it is pure import
motion with one home rather than two — A007-clean, and it resolves T12 without prejudging whether
`surface/` itself survives. Not taken at T1, because a relocation must not ride inside a deletion
commit.

**Gate:** invariants 1–6 + note-count identity. `grep -rn "figuration" src/` returns nothing.

#### T12 · LANDED 2026-08-14 (`22b92e0b`) — status noted 2026-09-15

The remnant was renamed to `src/gait/` and the arioso modules relocated to `src/surface/` (the
relocation exit above); `git ls-files src/figuration` is empty. The gate's literal grep is not empty
today: the word survives in live `src/` names (e.g. `FigurationSpec`, `planner/figuration_span_plan.py`).

---

### T13 · Documentation sweep

**Preconditions:** T12.

Doc drift is a defect and must land in the same commits as the behaviour. Sweep and correct:
`recipe_driven_realizer.md` (its Phase 3/4 roadmap is now this file), `line_engine_socket.md`,
`vm_migration.md` (status → implemented), `axes.md` §5 (`form: figuration` retired),
`genre_taxonomy.md`, `analysis_harness.md`, every `_readme.md` under a moved package, and CLAUDE.md's
Musical Analysis pointers.

Close **#0292** and **#0294** with `## Resolution` sections and flip `disposition: implemented`.
Report to #0293's session what T9 changed on the consumer side.

#### T13 · LANDED 2026-08-14 (`2bf281de`) — status noted 2026-09-15

`2bf281de` swept the docs, marked the migration COMPLETE and closed #0292, #0294 and #0295. Survivors
it missed were corrected on 2026-09-15: `vm_migration.md` §0a's prose, and `recipe_driven_realizer.md`'s
status line and source anchors.

---

## 4a · P1-P3 — the prelude's inertness (operator ruling 2026-08-07)

**Fix the cheap causes, then re-audition. T10-T13 wait.** Bob called the surface NOT FIT and Chaz
attributed the causes (`vm_migration.md` S6a). **None is the spun engine's note-making**, so the
S5.1 fork is not the answer; these three are. Written by the session that found them, so a fresh
session executes without re-deriving. **None is started.** *(Status as written 2026-08-07. P1a was
built and measured the same day — see P1a's RESULT below; the relief schedule lives on as
`FigurationSpec.relief_bars` and `planner.relief_schedule`. P2 proved not to be a defect; P3 stays
parked.)*

### RULING 2026-08-07 (second, after P2 was corrected) -- do P1 and the CHROMATIC CEILING

The first ruling said "the three cheap causes", taken on a framing that turned out to be wrong:
**P2 is not a defect** (see below), so it was never a fix. That leaves **P1** as the only cheap
cause, and **P3 needs a ruling and a measurement**, not a value. The operator was told, and ruled:

> **Do P1, and go after the chromatic ceiling. Park P3.**

**Why the ceiling, which the first ruling deprioritised.** T0b measured this piece's
`harmonic_change` at **1.0** -- the TOP of Bach's band -- while Bob counted **two accidentals in
755 notes**. *The chords move every bar; the key never does.* BWV 846 is one broken-chord figure
for 35 bars and is not inert, because applied dominants and mixture move underneath it. So Bob's
**"one figure"** and **"a key it never leaves"** are probably ONE complaint, and the load-bearing
half is the diatonic ceiling -- ~~`harmonic_grammar.py:147,309` `range(1, 8)`~~ **(SITE CORRECTED
2026-08-07: those two are the GENERATOR, and widening them alone changes nothing. The ceiling is
`harmonic_planner_resolve.py:181`, `root_pc = natural_scale_pcs(key=p.local_key)[p.root_degree - 1]`
-- the one line where a degree becomes one of seven pitch classes. `planner_authority.md` §10.1.)**
Under it **no
chromatic degree is representable at all**: no mixture, no applied chord, no tonicisation. The
project's own prior measurement agrees -- our chromaticism 7.45%, Bach's 75.9% modal mixture.

**Do not read this as "P1 is optional".** P1 is one drawn schedule and buys 18 currently-inaudible
carrier swaps (Bob's complaint 4) -- cheap, and the only one of the four with a fix already
designed. The ceiling is complaint 3, and probably most of complaint 1 as it is *perceived*.

**Scope warning for whoever picks this up.** The ceiling is harmonic-grammar work, not a constant.
It belongs to `planner_authority.md`'s territory, not to this file's task list, and it should be
specced there before it is built. **SPECCED, 2026-08-07: `planner_authority.md` §10.** Three things
from it that a reader of this file needs and would not guess: the ceiling is **not** the two
`range(1, 8)` sites but `harmonic_planner_resolve.py:181`, where a degree becomes one of seven
pitch classes; `HarmonicSlot` is **already** chromatic-capable, so nothing below the planner needs
widening; and the alteration channel is **raise-only**, so a flat-side borrowing — 75.9% of the
content — is today filed as its sharp enharmonic and then cancelled on the descending line where
the corpus puts it. It waits on one Tier-1 ruling (§10.7: may a roman numeral carry a flat). **Re-read S4a's own claims against the tree before executing any
of them** -- this campaign corrected its spec eight times by doing exactly that, and P2 below is
the ninth, found after it had been reported twice and accepted upstream.

### P1 · The phase lock -- SPLIT INTO P1a AND P1b (2026-08-07, after measurement)

**This section fused two defects with different fixes and different evidence, and asserted two things
that are false.** Both were caught by reading the tree and then measuring, per this section's own
closing instruction. What was struck, and why, is recorded before the corrected text so the reasoning
is not re-derived:

- ~~*"the canonical fix dissolves the lock for free, because a drawn schedule cannot be in lockstep
  with the role period"*~~ -- **FALSE AS REASONING.** `realize_dist.Dist.spread()` is largest-deficit
  apportionment: **maximally even, and therefore quasi-periodic by construction**. The per-KIND salt
  and `span_base` shift the **phase, not the period**. Inside one 32-bar `D.trade` span the span base
  is constant, so a draw at a rate near 1/3 re-phases the lock rather than dissolving it -- plausibly
  into the inverse pathology, the bass-led bar always taking the FULL figure. **A draw dissolves a
  lock only when the drawn RATE puts its period out of phase, which is a measurement, never a
  property of drawing.** It happens to hold here (S10: 5%, spread period ~20, coprime to both 3 and
  `PEER_RHYTHM_CYCLE_BARS = 7`) and that is why P1b falls out of P1a -- contingently, by number.
- ~~*"Blocked on: nothing"*~~ -- **the mechanism named was wrong.** `realize_companion_draw` was cited
  as the precedent; it draws inside `realize_span`, where a `Locus` exists. `Locus(` is constructed at
  exactly ONE site, `realize_span.py:91`, and a spin span returns from `realize_span:169` **before**
  `_build_span_ctx` runs -- so no `Locus` exists on this path at all, and reaching `bar_rhythm_cell`
  from one would mean threading it through the ear-approved spun stack and through
  `figuration_renderer._SPUN_FAMILIES`, whose other caller has no `ResolvedPlan`. That crosses the D2
  boundary the campaign ruled moves intact.
- **The correct mechanism needs no `Locus` and crosses nothing.** A005's actual shape is *the planner
  draws and the executor reads*; the executor drawing deterministically is a special case, not the
  rule. So the schedule is **drawn in the planner and carried on `FigurationSpec`**, exactly as
  `pedal_walk_bars` and `pedal_scale_bars` already are -- *"the ABSOLUTE bars that ..., seed-drawn in
  the planner (A005)"*, `domain_plan.py`, produced by `composition_model/pedal_surface.py`.
  `spun_bar._bar_fig_notes:32-36` **already takes `spec: FigurationSpec`**, one layer above
  `bar_rhythm_cell`; it passes the field down and nothing else moves.

**What P1a buys, precisely -- it is NOT Bob's complaint 1.** At a drawn ~5% there is no regular
every-third-bar event left, so **complaint 2 ("a rigid 2+1 grid, bar 1 to 27, no elision") is fixed
outright**, and **complaint 4 (the 18 structurally invisible carrier swaps) dissolves** with the
lock. **Complaint 1 gets rhythmically WORSE** -- 5% relief is a more uniform surface than 33% -- and
complaint 3 is untouched. Both of those are the chromatic ceiling's. In Bach what relieves a running
figure's uniformity is harmonic, not rhythmic, which is the operator's ruling arriving from a second
direction. **So P1a must not be auditioned alone**: a worse ear verdict on P1a by itself would be a
misreading, not a regression. Build P1a, spend no ear, then the ceiling, then one audition.

#### P1a · The authored modulus -- illegal whatever the rate

**Site:** `realizer/spun_elaboration.py:14,28` -- `_RELIEF_PERIOD: int = 3`, `if bar % _RELIEF_PERIOD != 0`.

**Defect class: L028 family 2 -- a modulus on a bar index selecting a musical value, undeclared.**
Identical to `dialogue_model.py:95`'s `((bar - 1) // _SWAP_BARS) % 2`, which this campaign retired at
T1. The augmentation is a pure function of the ABSOLUTE bar ordinal: no phrase, harmony, device seam
or cadence approach reaches it.

**Defect class: L028 family 2 -- a modulus on a bar index selecting a musical value, undeclared**, and
D018 -- a musical decision taken from a fixed number. Illegal **whatever the rate turns out to be**,
and illegal independently of the lock. The augmentation is a pure function of the ABSOLUTE bar
ordinal: no phrase, harmony, device seam or cadence approach reaches it.

**And the number was wrong, not merely undeclared.** `_RELIEF_PERIOD = 3` is 33%; the preludes slice
measures **5.14% pooled, median 2.4%, with 26 of 78 movements never relieving at all**
(`planner_authority_measurements.md` S10, which carries the definition, the full per-movement
population and the limits). The constant asked the figure to breathe about six and a half times as
often as the corpus does.

**Canonical fix: the planner draws, the executor reads.** Two stages, the second being the
`pedal_scale_bars` shape verbatim:

1. **Per PIECE**, draw a relief RATE from S10's per-movement population -- not the pooled mean. The
   precedent and its reason are `data/mined/_corpus/chord_quality.yaml`'s `profiles` beside its
   `marginal`: *"the pooled row alone would hand every piece the corpus mean"*. A piece that never
   relieves is then a legal outcome, and the corpus says it is the commonest one.
2. **Per BAR**, each candidate bar of each elaborate span is an independent weighted draw at that
   rate, yielding the ABSOLUTE relief bars, carried on `FigurationSpec.relief_bars`.

`_RELIEF_PERIOD` is **deleted**, not re-valued.

**DO NOT choose a coprime constant.** It is knob-reaching, D018 forbids it, and it is fragile: the
role period follows the swap ratio, so a future ratio change re-locks it silently. **The near-miss to
remember: `_bass_led_bars` WAS engineered coprime to `PEER_RHYTHM_CYCLE_BARS = 7`; nobody checked it
against `_RELIEF_PERIOD = 3`.** A third constant would need checking against both, and the next one
against three.

**Blocked on:** nothing, now that S10 exists. It was blocked on that measurement, and the measurement
was load-bearing rather than decorative -- see P1b.

#### P1a's RESULT · the old constant was a FAKE RECURRENCE-BREAKER (measured 2026-08-07)

**The most valuable thing P1a produced is not the fix; it is what the fix exposed.** Dashboard
delta on `prelude/C/1000`, against a `git archive` of the pre-P1a tree (S3.2 -- `t1_base` predates
the prelude's move onto `device_schedule` and is the wrong baseline):

| measure | before | after | Bach band |
|---|---|---|---|
| notes_per_bar | 5.725 | **6.600** | 15.69 – 31.7 |
| notes_per_bar_var | 2.749 | **1.640** | 3.358 – 55.17 |
| shape_ratio | 0.4167 | **0.3611** | 0.4706 – 1 |
| **recurrent_bars** | 0.500 | **0.775** | 0 – 0.6857 |
| ambitus_spread / harmonic_vocabulary / harmonic_change / bass_change | | all in band, ~unmoved | |
| `chord_not_stated` and the rest | 9 errors | **9 errors** | unchanged, as predicted |

Three measures out of band became four; `recurrent_bars` is newly out. **This was predicted in
writing before the build, so it is a confirming compose and not a surprise** -- at 5% the surface
is more rhythmically uniform than at 33%.

**The reading: `_RELIEF_PERIOD = 3` was jittering the surface into looking less repetitive than it
is.** Thinning every third bar broke up bar-shape recurrence that the piece really has; remove the
disturbance and the recurrence becomes visible at 0.775. **The recurrence was always there.**

**This is the same shape as the even-bar anchor reversal**, and `spun_bar._bar_fig_notes`' own
docstring already tells that story: *"What the reversal was MASKING is now visible rather than
jittered away, which is the point (D008: fix at source, never hide)."* Two position-driven
constants, in one subsystem, both papering over something rather than fixing it. **When a
position-driven constant is deleted, expect a measure to get WORSE, and read that as the mask
coming off.**

**So the number moving away from Bach is evidence FOR P1a, not against it** -- and it is the
concrete answer to *"inside Bach's band is necessary and not sufficient"* run the other way:
`recurrent_bars` out of band is a REAL signal here, because recurrence is precisely Bob's
complaint 1. **P1a did not cause that complaint and does not fix it; it made it MEASURABLE for the
first time**, and it now sits on the instrument where the chromatic ceiling's work can be judged
against it. That is worth as much as the fix.

#### P1b · The phase lock -- dissolved BY P1a, at the measured rate, and not by drawing as such

`device_isa._bass_led_bars` gives the trade a role period of 3 (swap 2 : bass 1), and 3 ==
`_RELIEF_PERIOD`, so every bass-led turn landed on the thinned bar and **the bass never received the
running figure** -- 18 carrier swaps rendered structurally invisible.

**P1a dissolves this, and the reason is the RATE, not the mechanism.** At the measured ~5% the relief
schedule's period is about 20 bars, coprime to the role period 3 and to `PEER_RHYTHM_CYCLE_BARS = 7`.
Had the measurement come back near 1/3, an evenly-spread draw would have re-phased the lock and left
it standing, and P1b would have been its own design problem: a decorrelator that is not a period at
all. **Recorded this way deliberately** -- written as *"the drawn fix dissolved the lock"* it hands
the next constant sitting near 1/3 a free pass on an argument that was never valid.

### P2 · `expands: {F.subject: 100}` -- NOT A DEFECT. My finding was right and my reading was wrong.

**The finding stands:** the VM's four runner primitives (`broken_chord`, `scale`, `hold`,
`oscillate` -- everything T3's chord-derived ladder feeds) are **unreachable on the body**.

**The attributed cause was wrong.** `base_recipes.yaml:28` states the design in its own words:

> *"`expands` is CONSULTED where a policy draws (pedal upper figure, close tells) and **DESCRIPTIVE
> for spin (the figure IS the invariant cell, honesty ledger S10)**."*

So `{F.subject: 100}` on a `policy: spin` device is **not a degenerate distribution suppressing the
primitives -- it is a true statement about what a spin device is.** A spin device's surface IS the
tiled cell; that is D2/fork (a), operator-ruled. Replacing the value would not unlock the runner
table, it would misdescribe the device.

**I inferred a mechanism from a data value without reading the comment above it** -- the same class
as T3's *"does not import X is not does not use X"*. Recorded so nobody acts on the original framing.

**What IS real, and already known:** `D.pedal.expands` is `{F.arpeggio: 100}` and is **deliberately
NOT the mined `{arpeggio ~60, scale ~40}`**, because the VM realises `F.arpeggio` only -- drawing
`F.scale` would label a bar with a figure the renderer did not realise (D003). The legacy pedal
renderer realises both (#0165). **One renderer ahead, one behind**, and restoring the mined
distribution waits on the VM growing an `F.scale` branch (`device_schedule_executor.md` S13, #0165).

**So the real P2 is: give the VM's pedal an `F.scale` branch, then restore the mined distribution.**
That is a narrower, already-identified piece of work, and it reaches `D.pedal` spans only -- two bars
in forty-seven on the seeds observed. **It will not fix Bob's "one figure".**

**Checked, so nobody repeats it:** nothing under `data/mined/` and nothing in `src/analysis/`
produces a per-device figure distribution. `span_bars` IS mined (`analysis/device/extract_span_bars.py`);
`expands` is authored throughout.

### P3 · `span_bars: {D.trade: 32}` -- a category error, and the fix needs a ruling

**Site:** `data/grammars/device_schedule/preludes.yaml:47`, against `base_recipes.yaml:79`'s authored 4.

**Effect:** `D.trade` occupies **32 of 43 bars (74%)**. The walk drew five devices; one constant
squashed four of them into 11 bars. **The data, not the walk and not `R`.**

**The category error, stated plainly:** if `D.trade` is the mine's **residual** bucket -- everything
`figure_shapes.classify` did not classify, lumped together -- then 32 is not *"Bach's trades last 32
bars"*. It is *"the unclassified remainder, measured as if it were a device"*. **Using a residual's
span as a device's span is a category error**, and it is #0293's hazard landing on real output:
#0293 established that only `currency` carries corpus signal and the shape fields are artefacts of
the segmenter that also produced the discovery labels.

**LIKELY REQUIRED AT THE RAISED BAR (2026-08-07).** The operator has since said he would rather wait
for something decent than hear something early, so the target is no longer *auditionable* but
*good*. That changes P3's status without changing its parking: of Chaz's four causes, P1a fixed
complaint 2, the ceiling addresses 3 and part of 1, and **complaint 4 -- "one structural event,
stated twice and dropped" -- is P3's alone.** At the old bar it could plausibly have been left
standing; at this one it probably cannot. **Still parked and still not to be started** -- it needs a
ruling and an analysis-side measurement -- but it should be re-put to the operator when the ceiling
lands and we can see whether complaint 4 survives.

**Do NOT pick a fix.** Excluding the residual from `span_bars`, capping it, or re-deriving it are
three different claims about what the mine measured. **The question, for a ruling and a
measurement:** is `D.trade` in `preludes.yaml` a measured device or the segmenter's residual -- and
if it is the residual, should `span_bars` exclude residual buckets entirely rather than cap them?
That belongs to the analysis side.

### Two lines the next session must not re-derive

1. **The VM's four runner primitives are unreachable on the BODY by DESIGN, not by coverage or by a
   bad constant** -- a spin device's figure IS the cell (D2 / fork (a)). Everything T3's ladder feeds
   is dark on the body until a device with a drawing policy renders it. **On `D.pedal` it is one
   renderer ahead of the other (#0165); that is the reachable part.**
2. **Inside Bach's band is NECESSARY AND NOT SUFFICIENT** -- measured on real output (prelude/C/1003
   sat inside on every measure and Bob called it inert), not inferred from the `random_walk` mutant
   that predicted it.

---

## 5 · Acceptance for the whole plan

- All seven genres compose; the four dances are **byte-identical** to baseline, proved by the
  `git archive` before/after render (§3.2) rather than by note counts.
- **T0b's musical mutants are all rejected.** If the suite passes a sixteen-bar loop, the suite is not
  measuring music and no other item on this list means anything.
- The prelude's surface profile sits inside Bach's on the dashboard's measures — distinct bar-shapes,
  notes-per-bar variance, bar-recurrence — or the divergence is recorded and ruled on.
  **NECESSARY AND NOT SUFFICIENT, measured 2026-08-07** (`vm_migration.md` S6a): prelude/C/1003 sat
  inside Bach on *every* measure and Bob called it NOT FIT. Passing this line is not a musical
  verdict and must never be reported as one; the ear remains the oracle and this makes its verdict
  attributable, nothing more.
- The prelude and the invention render entirely through `src/realizer/`, ear-approved. *(Met at
  T11; the invention later returned to the imitative Form, 2026-08-16, so today the prelude alone
  of the two renders through the VM.)*
- `src/figuration/` does not exist.
- `chord_not_stated` on the prelude has fallen and its residual is inside the measured drop set.
- Every checker ships a fixture it rejects (E007).

---

## 6 · What this plan does NOT deliver (D014)

Named so their absence is deliberate and no gate is read as covering them.

- **T3b — idiomatic approach to the seventh. One measurement away from planned.** The ladder makes it
  present; Bach walks onto it 49.6% of the time and a ladder can only leap. **T3a is in this plan and
  decides T3b's shape** — seam, scale primitive, or a new primitive. Record T3a's branch here when it
  runs. **The single largest remaining correctness gap**, and the reason T3's gate is worded to prove
  presence only.
- **The dances (D1).** Blocked on a mined dance grammar, then a melody primitive designed against it.
  Nothing in `_REALIZERS` makes a phrase-arched tune.
- **The rhythm plan.** `planner_authority.md` step 5 cannot begin — its evidence does not exist. Until
  it lands, the planner does not state note density and the VM resolves rhythm from mined `currency`.
  So "the renderer does what the plan says" is not yet true of rhythm.
- **Round-trip under modulation.** `recipe_driven_realizer.md` §10.4's harmony-agreement pre-gate
  depends on `decorate`'s global `guess_key`; the first gate is deliberately single-key.
- **LAYER 2 of the round-trip has no FEED** *(moot since 2026-09-15: T5a was retired and its LAYER-2
  modules deleted; see T5a)*. T5a built the prescription boundary, the scorer
  and the harmony pre-gate; **ingest half (b) is deferred** (T5a). It needs a render written
  into a corpus-schema DB before `device_probe.decorate(conn, piece_id, tonic, mode)` can run,
  and no such writer exists: `canonical_build.py` ingests MIDI sources, not composed output,
  and corpus writes are guarded to `src/corpus/tools/canonical/` (`corpus_writer_guard_test`).
  That is a corpus-side design decision, not a round-trip detail. **The cost, plainly: figure
  precision/recall is never run against a real render, and T0b's `figure_mix` stays
  permanently `UNCHECKED` -- one of the five profile measures.** Off the critical path: the
  ear and T0b's dashboard judge the music; LAYER 2 is a precision instrument for the
  mine-to-realize contract.
- **What the mine is worth.** #0293 measures that only `currency` carries corpus signal. The honest
  claim for this plan is *one engine, and the surface becomes data* — **not** *the surface becomes
  measured*. That second claim is #0293's to earn.
- **`src/grammar/` (ritornello)** — genre-less, but a separate engine; its own decision (§1.1).
  *(Decided 2026-09-02: cut entire with the ritornello Form, `76c3e7117`.)*
