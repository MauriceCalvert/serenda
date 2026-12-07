# VM migration — one engine, one genre at a time

> **Deleted since (K3 of the parts core, address-or-delete).** The holder-side driver
> `realize_dialogue.py` (`run_dialogue`, `dialogue_notes`), `realize_carrier.advance_carrier` and
> `CarrierToken.swap`/`.boundary`, and the derivation ledger (`planner/material_ledger.py`,
> `derivation_pool/_scheduler/_regions.py`) were test-only and were deleted; every reference to them
> below is the record. At K5 the rank role binding `SpanRoles` was retired: a spun span's roles are its
> planned texture (`SpanTexture`: runner, principal and the side between them, `nvoice_parts.md` S10.6
> items 54 and 57). At K11 the gait's development frame and span (`gait_dev_frame.py`, `gait_dev_span.py`, §4.1's
> `gait_renderer_dev_span.py`), which had had no caller since D3, and `gait_walk_line`'s walking-line generator
> (`_walk_parallel` stays) were deleted (items 51, 137).

**Status: COMPLETE (2026-08-14) — the VM is the one engine; `src/figuration/` is gone.** Operator ruling
2026-08-07: *"build vm and excise figuration"*, finished 2026-08-14 under the ruling *"migrate the
[chromatic] probe to the VM and finish the migration completely"*. The prelude and the invention render
through `src/realizer/`; the budget figure family is deleted (T10); the chromatic probe was migrated to
the VM; the remnant was renamed (`src/gait/` + the arioso surface into `src/surface/`, T12); #0294 (the
ladder now spells altered chord tones) and #0296 (the applied-dominant Q3 false positive) were fixed en
route. Scoped by a second ruling the same day: **the dances are deferred
until later** (§5.2/§5.3, step 8). *(Corrected 2026-12-07: the invention left the VM on 2026-08-16 for
the imitative Form, `ba246faf7`, `data/genres/invention.yaml` `form: imitative`; the genres declaring
`realizer: vm` are `prelude` (`form: device_schedule`) and `prelude_arch` (`form: prelude_arch`). The dances still compose on `form: periodic`.)* This document is the architecture and the build order; **the
executable task spec is `docs/Tier4_Specs/vm_implementation.md` (tasks T0–T13), which is where the
work has actually been done** and which the next session must follow. The reconciliation §0a below
is the bridge between this doc's step 0–10 and that spec's T-tasks, measured against the tree.

It does not restate the VM's own design. `recipe_driven_realizer.md` owns the runner side and
`line_engine_socket.md` owns the holder side; both are read here as given. What this adds is the part
neither has: **what happens to the seven genres and to the 11,615 lines of `src/figuration/`, in what
order, and against what measurement.**

The analysis below was measured against `master` 72b64e1d. Every claim carries the file it is
falsifiable against; where the tree has since moved, §0a records it.

---

## 0a · STATUS — reconciled against the tree at `f79c3524` (2026-08-14)

> **Pre-T10 snapshot (corrected 2026-09-15).** `f79c3524` predates the excision: T10 landed at `ea2e17f3`,
> T12 at `22b92e0b` and the T13 sweep at `2bf281de` (all 2026-08-14). T13 updated the table rows below but
> not the prose around them — this paragraph's "T10 has not started", the "Consequence for the remaining
> excision" and "What the next session does" paragraphs, and §0a.1's "T10 BLOCKED" all describe the tree
> before those commits. `git ls-files src/figuration` is empty.

The build order (§6) and its executable form (`vm_implementation.md` T0–T13) have **landed through
T9**: the VM is built, reachable, and renders the prelude body. **The excision itself — T10 — has not
started; nothing has been deleted from the note-making stack.** The dances stay deferred (D1).

| §6 step | executable task | state at `f79c3524` | evidence |
|---|---|---|---|
| 0 reach the VM | T6 | ✅ **landed** | `prelude.yaml`: `device_schedule`/`preludes`/`mined`/`vm` |
| 1 chord-derived ladder (#0294) | T3 | ✅ **landed** | `realize_ladder.chord_tone_pos` delegates to the shared `register.chord_ladder_pos(slot=…)`; the triad-only offsets are gone |
| 2 make it one engine (§3.1 join tables) | T7 | ✅ **landed** | `realize_span._realize_bar` dispatches the holder from `_COMPANIONS` via `draw_companion` — no longer a hardcoded `drone_bar` |
| 2 (§3.2 lift route to `render_body`) | — | ⚠️ **not adopted** | the VM route still lives in `device_schedule_vm_route` (called by the device-schedule model). Not required by `vm_implementation.md`; noted so it is not re-proposed as pending |
| 3 promote the substrate | T2, T4 | ✅ **landed** | `src/register/` (7) and `src/emission/` (4) exist; the substrate moved out of `figuration/` |
| 4 refusal gate (#0292) | T5 | ✅ **landed** | `device_schedule_vm_route._mined_recipes` asserts genre attribution + records a borrow. *(This is why `device_schedule_figure_overlay_test` is red — it calls the pre-#0292 signature.)* |
| 5 claim a body device | T9 (+ T8) | ✅ **landed (delegation, fork (a))** | `vm_figure_bars` claims `_VM_SPUN_FAMILIES` (since S1.0 C6b the one set `common.constants.SPUN_FIGURE_FAMILIES`); **all 31 prelude body spans are VM-eligible → `state_subject` → `spun_span_notes`.** The spun engine is relocated into `src/realizer/` (T8). **Deletes nothing** — the §5.1 fork is (a). |
| 6 prelude excision | **T10** | ✅ **landed** | `FigurationModel` + the budget family (18 modules) deleted; the VM route is VM-only; no `src/` module imports a budget module |
| 7 invention onto the VM | **T11** | ✅ **landed** | `invention.yaml`: `device_schedule`/`inventions`/`vm`; Bob FIT |
| 8 dances | deferred (D1) | ⏸ deferred, intact | `periodic` + the gait cluster untouched (renamed to `src/gait/` at T12) |
| 9 orphans | T1 | ✅ **landed** | the 8 genre-less models and the `figuration/fortspinnung/` tower are deleted |
| — the chromatic probe | (2026-08-14 ruling) | ✅ **landed** | `chromatic.panel_render` renders through the VM broken_chord (`realize_authored`); `#0294` fixed so it spells altered chords |
| — rename the remnant | **T12** | ✅ **landed** | `src/figuration/` renamed to `src/gait/` (dance surface) + arioso relocated into `src/surface/` |
| — documentation sweep | **T13** | ✅ **landed** | this reconciliation + the normative/design docs; `#0292`/`#0294` closed |

**§5.1 is RULED, not open (header there is stale).** The "DECISION NEEDED" in §5.1's heading was
resolved in its own body and at §6a: **fork (a) stands** — the VM owns the dispatch and the ear-tuned
spun stack survives as a called primitive (`state_subject` delegation). The ear DID ask (Bob NOT FIT,
2026-08-07), but Chaz attributed every complaint upstream of the realizer, so (b) is not triggered.
**Consequence for the remaining excision: T10 deletes the budget-family stack (2,514 lines) and
`FigurationModel` only — NOT the spun engine.**

**One of §6a's four upstream complaints is now closed.** *"One figure, ninety-six times"* — attributed
at §6a to the cell DRAW (`device_schedule_model`), not the realizer — was fixed 2026-08-14 by the
cell-variety unit (`planner_authority.md` S13): the prelude now draws a head plus a companion figure
and alternates them, and Bob no longer names it. The other three (rigid 2+1 grid, dropped event, no
modulation) are unaddressed and remain upstream of the realizer.

**What the next session does, in order (per `vm_implementation.md`):** confirm the T0–T9 gates still
hold, then **T10** (excise the budget family — coverage is complete, so the deletion is unblocked; the
gate is `chord_not_stated` non-regression + a byte/near-byte-neutral prelude, then Bob), **T11** (the
invention onto the VM — the engine's real audition, `D.trade` driving the joined runner+companion;
keep `form: imitative` reachable until the ear rules), **T12** (rename `figuration/` for what it then
is — the dance surface; M009, byte-identical), **T13** (documentation sweep, including retiring this
doc's build order in favour of the terminal state).

### 0a.1 · SESSION 2026-08-14 (`s/vmfinish`) — T11 LANDED (Bob FIT), #0296 fixed, T10 BLOCKED on chromatic

An autonomous overnight run confirmed the T0–T9 baseline composes and then **landed T11 (the invention
onto the VM) and the #0296 fix that unblocked it**, while finding **T10 blocked** for a reason the
executable spec's edit list did not anticipate. T11 + #0296 are integrated to master; T10/T12/T13 remain.

- **T10 is BLOCKED (#0295).** The excision's edit list misses a live consumer of the budget engine:
  `src/chromatic/panel_render.py` (driven by `tools/chromatic/generate.py`, tested by
  `tests/chromatic/`) calls `render_figuration` at `figure_family` in `{arpeggio, chromatic}`. Deleting
  the budget family breaks the chromatic-panel probe, and there is no mechanical repoint — the resolution
  (relocate the arpeggio+chromatic subset into `src/chromatic/` per the T12 principle / migrate the probe
  to the VM / retire it) is a materially different design choice that needs an operator ruling. **T12
  depends on T10, so it is blocked too.**

- **T11 (invention onto the VM) LANDED — Bob FIT.** Its edit list needed three additions found by the
  tree: `device_schedule.legal_idioms` had to gain `dialogue` (the invention's `D.trade` IS a dialogue,
  and the resolver validates the genre idiom against the form's set); the invention keeps
  `cell_source: subject_generator`, NOT the prelude's `mined` (its cell is a subject —
  `device_schedule_cells.py`, so no `inventions_cells.yaml` is needed); with those, seed 1000 composes
  (28 bars, 476 notes) and **Bob returned FIT** — a genuine two-part invention with the carrier-swap
  invertible counterpoint (T7's joined runner+companion) working, a subject that develops, and an
  authentic circle-of-fifths cadence. It integrated only after **#0296 was fixed** (below): before that,
  invariant 4 failed because invention seed 1 hard-threw on the Q3 bug. Seed 1000 is byte-identical
  across the #0296 fix, so Bob's verdict stands; render `invention_C_1000` for the operator's ear.

- **#0296 FIXED (note-neutral) — this is what unblocked T11.** The chord-quality Q3 validator was
  hard-throwing on a `V/V -> V` adjacency, where both slots are forced-major by the B2 leading-tone
  contract and never drawn. The fix adds a third Q3 exclusion (`_is_applied_dominant_pair`) beside the
  two it already carried (unnameable, prolongation); it moves zero notes (prelude/invention seed 1000
  byte-identical) and un-crashes the `V/V -> V` seeds. It also improves the landed prelude's robustness.

- **#0294 REMAINS — the last pre-existing hard-throw.** The broken_chord ladder still cannot spell a
  mixture chord the quality route draws, so `realize_contract` throws (a compose failure, not just a
  `chord_not_stated` fault) on prelude seeds 3/7/1006 and invention 1001. Both `device_schedule` genres
  inherit it, and it is the one remaining reason they are not robust across all seeds. It is
  harmonic-grammar / `planner_authority.md` territory (the coupling of the mixture/quality route with
  #0294's ladder), filed for its own session — the operator should rule on it before more genres route
  onto the VM.

---

## 0 · Verdict

The ruling is right, and "excise follows coverage" is the load-bearing half of it. Three terms need
correcting against the tree, and correcting them changes the order.

1. **"Build the VM" — the VM exists twice, and neither half is reachable by any genre.** The runner
   side (`realize_span.py` + `_REALIZERS`) and the holder side (`realize_dialogue.py` +
   `_COMPANIONS`) do not call each other: `realize_span._realize_bar` hardcodes `drone_bar` instead
   of dispatching a companion, and `run_dialogue` takes its runner as an injected callable instead of
   dispatching a figure. **Building the VM is joining those two tables and lifting the route off the
   one subclass that owns it.** Not a third engine, and the smallest load-bearing step here.

2. **The VM covers one device, so coverage — not genre count — paces everything.** `vm_figure_bars`
   (`realize_plan.py:41`) claims a span iff `figure_family == "pedal"`. Every body surface in the
   tree — spun, gait, arpeggio, entry, canon — is legacy. **The migration unit is a device; the genre
   is the audition unit.** Read the other way round you move a genre onto the VM and delete nothing,
   twice.

3. **"Excise figuration" cannot mean deleting the package.** The VM imports `_emit`, `_skeleton`,
   `figuration_span_frame` and `figuration_checker` from it (`realize_span.py:17-20`,
   `realize_emit.py:17-18`, `realize_context.py:16`, `realize_dialogue.py:22`). The substrate is
   promoted out first — pure import motion — and what excises is the budget-computed family
   note-maker.

4. **Excising figuration does not fix the discarded seventh — it carries the defect across (§4).**
   Verified from source: three of the VM's four runner primitives build every pitch from
   `realize_ladder.chord_tone_pos`, a diatonic triad on the slot root, and `slot.chord_pcs` appears
   nowhere in the production path. `#0291` was closed `wontfix` partly on the premise that the VM
   already solves this. It does not. The ladder is upstream of the whole migration, independent of
   the mine, and the shortest path to an audible change.

5. **The largest reduction available needs no VM at all.** 50 of 97 modules — 5,371 lines, 46% — are
   unreachable from every genre in the roster. They belong to the eight genre-less composition models
   whose genres were culled under M010. Deleting or restoring them is an operator ruling, independent
   of everything else.

6. **With the dances deferred, `src/figuration/` does not go to zero, and the campaign gets a
   definite end.** The four dance genres stay on `render_gait`, so a dance surface survives —
   measured at **10 modules / 1,483 lines**, of which `_emit` and `_skeleton` leave as substrate.
   Two consequences. **The deferral removes the one unpriced item** (§5.2's melody primitive) from
   the critical path, so everything still on it is priced except the §5.1 fork. And **it turns one
   tidy-up into a hard prerequisite**: `gait_renderer_bass.py:15` is the gait cluster's only edge
   into the budget stack, so retiring `figuration_renderer.py` at step 6 before that line is
   repointed **breaks all four dances**.

---

## 1 · What is actually in the tree

### 1.1 The roster and where its notes come from

| genre | `form:` | body renderer | figuration entry point |
|---|---|---|---|
| prelude | `figuration` | `FigurationModel.render_model_body` | `render_figuration`, family `arpeggio` |
| minuet, bourree, sarabande, hornpipe | `periodic` | `PeriodicModel.render_model_body` | `render_gait` |
| invention | `imitative` | `ImitativeModel.render_model_body` | **none** — `render_exordium` + `render_entry` |
| canon | `canon` | `CanonModel.render_model_body` | **none** — `build_canon` |

The prelude reaches exactly **one** figure family. `IDIOM_FIGURE_FAMILY`
(`constants_taxonomy.py:84`) maps its `idiom: broken_chord` to `arpeggio`; no genre declares a
`figure_family:` override; and `FigurationModel._figuration_spans` never sets a per-span family —
only `prelude_arch`, `sectional` and `device_schedule` do, and none of those has a genre. **The
thirteen-entry family table in `figuration_renderer.py:70-103` is reached, live, at one key.** The
whole spun family — seventeen modules, 1,863 lines, including the ear-tuned `render_spun_span` — is
selectable by no surviving genre.

### 1.2 The VM is dark, and no genre can reach it

- `ResolvedBrief.realizer` defaults `"legacy"` (`domain_brief.py:227`). **No genre declares
  `realizer:`.**
- The only route into the realizer is `device_schedule_vm_route.render_one_span`, called from
  `DeviceScheduleModel` alone. **No genre declares `form: device_schedule`.**
- The three that did — `prelude_fortspinnung`, `invention_schedule`, `wtc_prelude` — were deleted in
  the M010 roster cull at `ca21c0b0`, along with 40 others.
- `LineEngineModel` (the holder half's only wiring) likewise has no genre.

So the VM's reference genre was culled out from under it, and every acceptance claim in
`recipe_driven_realizer.md` §10 — the seed-1000 smoke render, the `condition_currency` ear-check, the
round-trip ledger — **has never run on a genre that exists**.

**The good news is decisive.** `data/taxonomy/legality.yaml` already permits
`prelude × device_schedule` (line 104) *and* `invention × device_schedule` (line 122), and the mined
grammars for both survive the cull: `preludes.yaml` + `preludes_cells.yaml`, and `inventions.yaml` —
which carries its own `figures:` overlay. **Reaching the VM with a real genre is a few lines of YAML,
not a build.**

### 1.3 The VM is two disjoint halves, and it claims one device

| | runner side | holder side |
|---|---|---|
| design | `recipe_driven_realizer.md` | `line_engine_socket.md` |
| driver | `realize_span.realize_span` | `realize_dialogue.run_dialogue` |
| dispatch table | `_REALIZERS` (`realize_table.py:16`) — broken_chord, scale, hold, oscillate | `_COMPANIONS` (`realize_companion_table.py:43`) — drone, follower, walk, tacet |
| its partner voice | **hardcoded** `drone_bar` (`realize_span.py:113`) | **injected** `lead_of` callable (`realize_dialogue.py:34`) |
| seam object | `SpanCarry` (per span, keyed by role; the voice-keyed `SeamCarry` since `prelude_voices.md` §10 S1.5b R0) | `CarrierToken` (per window, swapped) |
| harmonic unit | the bar | `ChordWindow` (sub-bar) |
| live user | `DeviceScheduleModel`, gather spans only | `LineEngineModel`, with a hand-written 8th-note runner (`dialogue_model.py:42-64`) |

`realize_companion_table.py:10` states the gap in its own docstring: *"No companion dispatch exists in
the substrate today: the holder is a hardcoded `drone_bar` call."* The two halves already agree on
`RawNote`, on `spell_and_emit`, and on `find_pair_parallels` as the single parallel authority. They
disagree on nothing except who calls whom.

### 1.4 The excision surface

**65 import statements in 33 modules outside `src/figuration/` reach into it**, in four kinds; only
the third is what the ruling means by figuration:

| kind | sites | example | disposition |
|---|---|---|---|
| **substrate** — emit, register skeleton, span roles, stall checker | 14 | `realize_span.py:17-20` | **promote out**; the VM needs it |
| **planner reaching into the renderer** | 5 | `planner/figure_register_trajectory.py:106-108`, `planner/figuration_variety.py:33-34` | relocate; register trajectory is planner-owned (#0229) |
| **note-making** — `render_figuration`, `render_gait`, `render_arioso`, `render_variation`, `render_continuous_span` | 8 | `composition_model/figuration.py:34` | **the excision target** |
| **orphan-model plumbing** — the `fortspinnung/` subpackage | 38 | `composition_model/fortspinnung_plan.py:19-25` | dies with its models (§6 step 7) |

`composition_model` enters `figuration` through only 7 of its modules, and `render_figuration` /
`realize_span` already take nearly the same arguments — **the swap is narrower than the line counts
suggest; the real cost is mined data per genre, not engine code.**

Two couplings are self-inflicted and cheap to remove:

- `figuration/gait_renderer_bass.py:15` imports `_walk_parallel` **from the `figuration_renderer`
  facade** rather than from its home `figuration_walk_line`. That one line is why the dance path's
  import closure is 45 figuration modules instead of about 13. `ground_bass_walk.py:19` does the same.
- `composition_model/figuration.py:143` defines `_figuration_spans` — a pure **span tiler**, planning
  work — inside a Form model, imported cross-model by `periodic.py:55`. It belongs in `planner/`.

### 1.5 The size ledger

97 modules, 11,615 lines (non-blank, non-comment; the buckets total 11,607, the difference being the
package `__init__.py` files).

| bucket | modules | lines | reached by |
|---|---|---|---|
| **unreachable from any live genre** | 50 | 5,371 | the eight orphan models only — `fortspinnung/` (35), `arioso_*` (5), `ground_*` (3), `melody_core` note-makers (5), `idiom_fingerprint` |
| **substrate** — `_emit`, `_skeleton`, `figuration_span_frame`, `figuration_checker` | 4 | 448 | the VM, and every renderer |
| **planner dependencies** — `figuration_spun_seat`, `melody_core.melody_skeleton{,_contour}` | 3 | 394 | `planner/` |
| **the budget-family stack** — arpeggio ×3, walk, walk_line, inner_fill ×2, scalar, chromatic, bariolage, chordal, pedal ×2, suspension, the facade, `rhythm_budget` | 16 | 2,514 | genre: prelude (at one key) |
| **the spun families** — **18** modules incl. `spun_gesture`, `spun_thread`, `spun_peer` (this said 17; counted from the tree at T8; `spun_thread{,_bass,_figure,_seat}` deleted 2026-09-15) | 18 | 1,863 | **nothing** — selectable only via `device_schedule`/`prelude_arch`/`sectional`, all genre-less |
| **the dance surface** — `gait_renderer*` ×7 | 7 | 1,017 | genres: minuet, bourree, sarabande, hornpipe |

`rhythm_budget.py` — 310 lines, the largest module and the one `recipe_driven_realizer.md` §1 names as
the root defect — is reached by exactly one live genre.

### 1.6 The instrument: `chord_not_stated`

`c1802e99` gave the checker two fault kinds that read `slot.chord_pcs` for the first time
(`checker/piece_checker_harmony.py:64,106`): **`chord_not_stated`** — every pitch class of the slot
must sound in it — and **`unrooted_arrival`** — the lowest note at the piece start, each key arrival
and each cadence must be the root. On prelude/C/1000 they report **21 errors where there were 0**, and
the missing tone is nearly always the seventh. (Superseded 2026-08-22: the key-arrival clause was
retired as a corpus-measured over-fire; the arrival set is now piece start + cadences only — see
`docs/Tier4_Specs/piece_checker.md` § `unrooted_arrival`.)

**This is the falsifiable gate for every step below.** If a VM change is supposed to make the figure
honour the planned chord and `chord_not_stated` does not fall, the change did not reach the notes.

**Do not drive it to zero.** `planner_authority_measurements.md` §8.10 measured that Bach drops the
fifth in 20.8% of seventh spans and the third in 13.8%, while a triad's fifth is never absent — so
the checker is stricter than Bach on four-note chords and some of those 21 are Bach-legal voicings.
The target is *the count falls and the residual is inside the measured drop set*, not zero. Relaxing
the checker needs its own ruling.

---

## 2 · Root cause

**`figure_family` is a string that selects a note-maker, and each note-maker computes its own
surface.** `recipe_driven_realizer.md` §1 diagnosed this for the mined grammar (the recipe dies at
load, at dispatch, and at note-making). Two further consequences, visible only from the roster:

- **It made the Form axis grow one engine per genre.** Twelve `composition_model` subclasses exist;
  four have a genre. The other eight — `prelude_arch`, `prelude_derivation`, `sectional`, `variation`,
  `fortspinnung`, `ritornello`, `device_schedule`, `line_engine` — are each the sole remaining caller
  of a figuration subtree. A genre that wanted a different surface got a different **engine**, because
  the only way to reach a new surface was a new family string and the only place to set one was a new
  model. That is A002 stated as a graph.

- **`form: figuration` is the same failure inside the Form axis.** `axes.md` §1: *"An invention can
  figurate because figuration is a value its surface distribution may carry, not a rival engine."*
  A Form named `figuration` is an axis value promoted to an engine, and `axes.md` §5 has already
  dissolved `form` into `opening-gambit + development-strategy + cadence-architecture + length`.
  **Retiring `form: figuration` is a deliverable of this migration, not collateral damage.**

The periodic model shows the failure one level down: `PeriodicModel.render_model_body` is a
four-branch if-ladder over `_is_arioso(brief)`, `PERIODIC_USE_FORTSPINNUNG`, `PERIODIC_USE_MELODY_CORE`
and `PERIODIC_CIRCLE_OF_FIFTHS` — three of them environment variables defaulting off
(`constants_form.py:66,80,101`). Four surfaces behind one model, selected by a lab switch: A001 and
D016 both.

---

## 3 · What the VM has to be

One engine, over one substrate:

```
   per WINDOW (a ChordWindow: sub-bar, harmonically grained)
     roles      : which voice RUNS, which HOLDS            (LineRoles / SpanRoles)
     runner     : _REALIZERS[recipe.realize](ctx)          -> RawNote list
     holder     : _COMPANIONS[schedule.companion](ctx)     -> RawNote list, vetoed vs the runner
     seam       : CarrierToken threaded by return; SpanCarry across spans (since S1.5b R0 the
                  SeamCarry the span-render loop builds from each span's rendered notes)
   per SPAN
     spell_and_emit ONCE over both voices; assert_in_range; seam veto
```

Everything a genre differs by becomes a **schedule over windows**, drawn in the planner (A005) and
executed deterministically. Nothing about a genre reaches the executor as a branch. Three structural
moves make that true, none of them large:

1. **Join the tables.** `realize_span._realize_bar` calls `companion_of(...)` rather than `drone_bar`;
   `run_dialogue` accepts `realize_figure` as its `lead_of`. Both tables exist, both return `RawNote`,
   both share the emit tail and the parallel authority.

2. **Lift the route to the base model.** `CompositionModel.render_body` (`base.py:249`) is already
   declared *"THE ONE DISPATCH POINT"* for the `data/grammars/` bridge; the VM branch belongs beside
   it. Then **any model whose body is figuration spans is VM-eligible without changing its `form:`** —
   which is what lets a genre migrate one device at a time instead of all at once.

3. **Widen `vm_figure_bars` one device at a time.** Its `figure_family == "pedal"` test is the VM's
   coverage frontier. Each device claimed is a step; each is independently auditionable; and only when
   a genre's *body* device is claimed does that genre's legacy renderer lose its caller. This is
   "excision follows coverage" in one line of code.

| genre | schedule | runner | companion |
|---|---|---|---|
| prelude | `preludes.yaml`: spin → gather → close | `state_subject` on the spin, `broken_chord` at the gather | `walk` under the spin, `drone` under the gather |
| invention | `inventions.yaml`, `D.trade` blocks | `state_subject` / `scale` | `follower`, swapping on the trade period |
| dances | binary spine, phrase-arched | **a melody primitive that does not exist** (§5.2) | `walk` |
| canon | not a schedule — a derivation (§5.4) | — | — |

---

## 4 · The ladder — the defect the excision would carry across (finding #0294)

### 4.1 The VM has two ladders, and the figure uses the one that is not chord-derived

This was contested by two sibling sessions in opposite directions, so it is settled here by reading
the production path end to end rather than by preferring a report.

| ladder | space | chord-derived | callers |
|---|---|---|---|
| `theory.chord_ladder.chord_tone_ladder` | MIDI | **yes** — `m % 12 in pcs` | `realize_parallel_filter.py:75` (the **companion's** candidate filter), `dialogue_model.py:47`, `spun_thread_figure.py:103` (deleted 2026-09-15), re-exported to the `fortspinnung/` tower |
| `theory.grid_harmony.chord_degrees_in_frame` | diatonic degree | **yes** | six `episode/` modules, `gait_renderer_dev_span.py:127` |
| `realizer.realize_ladder.chord_tone_pos` | diatonic position | **no** — `_TRIAD_POS_OFFSETS = (0, 2, 4)` tiled by 7 | `realize_broken_chord.py:31`, `realize_hold.py:27`, `realize_osc_axis.py:24` — **three of the VM's four runner primitives** |
| `FIGURATION_CHORD_TONE_LADDER = (0, 2, 4, 7, 9)` | diatonic position | **no** | legacy `figuration_arpeggio` |

**The production chain, read end to end:**

1. `figuration_span_frame._bar_base_positions` returns `fig_base_pos` = `voice_base_pos(slot, frame_key)`
   — its own docstring: *"octave * 7 + root degree - 1"*, the slot's **root degree** in the frame key.
2. `realize_ladder.chord_tone_pos` adds `(0, 2, 4)[rung % 3] + 7 * (rung // 3)` — a diatonic triad,
   tiled octave by octave.
3. `RealizeRoles.pos_midi` is `_skeleton.key_pos_midi(key=spec.from_key)`, which returns
   `lambda pos: diatonic_pos_to_midi(pos, root_pc, scale)` — a **pure diatonic scale map of the frame
   key**, capturing only the parsed root pitch-class and the major/minor scale. It never sees the
   slot.

**`slot.chord_pcs` appears nowhere in that chain.** It appears once in the VM's figure path, at
`realize_contract.py:45` — inside an `assert` over the *already-emitted* midis. That is a detector
(D010), and a detector cannot add a tone. On a `dom7` slot the ladder emits root/3rd/5th, all of
which are in `chord_pcs`, so the assertion passes and the seventh is never a candidate.

So **`#0291`'s Resolution table is half true**: the row *"ladder: derived from `slot.chord_pcs` —
respects the planned chord: yes, by assertion"* describes `theory.chord_ladder`, which is genuinely
in `src/realizer/` but filters the **companion**; it does not describe the ladder that makes the
figure's notes. The same split explains the "coordinate systems" claim — the chord-derived ladder is
MIDI-space, the figure's is position-space, and they coexist in one package.

**The consequence for the ruling.** #0291 is closed `wontfix` on the reasoning that *"here is the
engine being retired"*. Retiring `src/figuration/` does not retire this defect: the VM discards the
planned seventh at `realize_ladder.py:12`, and every genre migrated onto the VM inherits it. **The
excision and the ladder are independent pieces of work, and doing the excision alone leaves the
surface exactly as harmonically thin as it is today** — which `chord_not_stated` (§1.6) will report,
at 21 errors on prelude/C/1000, before and after.

A **falsifiable prediction** that would settle the remaining doubt in one compose: because
`pos_midi` applies no chromatic alteration, a slot whose chord is *not* the diatonic triad on its
root — a secondary dominant, a borrowed quality — should make `realize_contract.py:45` **fire**, not
merely emit a subset. It has not fired because the VM has only ever run over gather spans. Route a
modulating span through the VM and either it throws (confirming the ladder is key-derived, not
chord-derived) or it does not (falsifying this whole section).

What #0291 **measured** stands, and is not in dispute: the seventh is sounded, the dropped tone is
the fifth (20.8% against the third's 13.8%), and a chord-derived ladder buys the 32.6% of sevenths
reached by leap and none of the 49.6% walked into by step. So does its Q2 trap — `_figure_tones`
picking mid as the highest tone below the peak **drops the third where the corpus drops the fifth**.
That trap is in the legacy shape table (`figuration_arpeggio`); the octave seam below is in the VM
ladder. They are different traps in different engines and both stand.

### 4.2 The invariant that must be replaced before any code is written

`realize_ladder.py`'s docstring states the property the fix breaks: the triad *"keeps every adjacent
rung a third or wider apart, so a monotonic run is a chord-tone LEAP run (the F.arpeggio predicate)
AND osc-clean by construction."* `realize_contract._assert_broken_chord` enforces it at
`PIECE_LEAP_MIN_SEMITONES = 3`.

In diatonic positions (root 0, 3rd 2, 5th 4, 7th 6, next root 7):

```
triad      (0, 2, 4) -> 7    adjacent gaps 2, 2, 3    every gap a third or wider   OK
drop-fifth (0, 2, 6) -> 7    adjacent gaps 2, 4, 1    the seam is a SECOND         BREAKS
```

**The seam is a property of the chord, not of the coordinate system.** A MIDI-space
`chord_tone_ladder` over a dom7 gives root, 3rd, 5th, 7th, root — the 7th-to-root gap is still a
second. Switching ladder implementations does not dodge it. So the question is not "does the spacing
cap hold" but **"what replaces the octave-wrap invariant"**, and it must be settled first: a monotonic
run that steps at the octave is no longer a chord-tone leap run, and the figure mine's own keep-gates
are stated over that predicate.

Two candidates, both needing a ruling. Neither is proposed here as decided.

- **(a) Skip the seam rung.** The run steps 7th → 3rd of the next octave (a fourth), never restating
  the octave root. Predicate-safe and osc-clean (a monotonic chain never repeats). *Cost:* the ladder
  stops being a modular tile, so `chord_tone_pos` stops being a pure `rung % n` function and the
  25-line module grows a chord-shape argument.
- **(b) Give the root to the bass.** Upper-voice offsets become `(2, 4, 6)` — 3rd, 5th, 7th — tiling
  to 9: gaps 2, 2, 3, every one a third or wider, **periodic and predicate-safe with no structural
  change to the module**. Grounded in a measured corpus fact — the root belongs to the lower voice
  (the bass-root fix that went 1.7% → 83.3%) — and it composes with `chord_not_stated`, which asks
  only that every slot pitch class sound *somewhere* in the span. *Cost:* the upper voice never
  states the root, which changes every existing prelude; and on a triad the rung set differs from the
  seventh case, so the two are not one table.

### 4.3 One ladder or two

Fixing only `realize_ladder` leaves every legacy figuration genre with the defect. Fixing both
duplicates a musical fact across two modules (A007). **The argument for one shared ladder should be
made explicitly rather than assumed**, and the shared ladder is *substrate* — so it lands where the
substrate lands (§6 step 2), not in either engine.

Note the ladder does **not** depend on the mine: it gates which *tones* are available; the mine gates
*rhythm and shape*. If the seventh should be audible sooner, this is the shorter path.

---

## 5 · What the goal requires that this approach does not address

Analysis, not deferral (D014, and CLAUDE.md *Designing*). Six items; three are blockers.

### 5.1 The VM's own design keeps the spun engine, so claiming the prelude's body deletes nothing — DECISION NEEDED

`recipe_driven_realizer.md` §5.6 is deliberate: a uniform `F.subject` span **delegates whole** to
`render_spun_span`, because the ear tuning that makes it work — born-in-compass bar seating, the
bar-parity rotation arch, the bass-led support lift, the rosalia agogic lean — is module-private in
`figuration_spun_gesture` and `figuration_spun_seat`. §2.2 lists `render_spun_span` and
`figuration_spun_thread` in the **reuse tail that stays**. So there is a fork, and it is the
difference between a tidy engine and 1,863 deleted lines:

- **(a) Keep delegating.** The VM owns *dispatch*; the spun stack survives as a called primitive. A002
  satisfied at the seam. Deletes nothing. Honest about what is ear-tuned.
- **(b) Re-realise the cell in the VM.** `state_subject` becomes a real per-bar primitive; the private
  seating helpers are promoted to a public seating module first (byte-neutral), then reused — never
  re-derived. Deletes the spun stack. **Risks the one surface the operator has approved by ear**, and
  under E008 it is judged fresh, not against what it replaced.

**Recommendation: (a) now, (b) only if the ear asks.** Under (a) the payload is the budget-family
stack (2,514) plus the orphans (5,371) — 68% of the package — without touching auditioned music.

**THE EAR HAS NOW ASKED, AND THE ANSWER IS NOT (b) — 2026-08-07, S6a.** Bob called the surface NOT
FIT, so the trigger this recommendation named has fired. But Chaz attributed the four complaints and
**none is the spun engine's note-making**:

| complaint | owner | does (b) touch it? |
|---|---|---|
| one figure, 96x | the cell DRAW, `device_schedule_model.py:182` — one per piece | **partly**: (b) could vary currency/contour per run, but not the CELL, which it does not touch |
| rigid 2+1 grid | `spun_elaboration._RELIEF_PERIOD = 3`, keyed on absolute bar index (**fixed at P1a** -- drawn per piece, S10) | **no** |
| one event, dropped | the period-3 phase lock between `device_isa` and `spun_elaboration` | **no** |
| no modulation | `D.modulate`-only key motion + a degree-only root vocabulary | **no** |

**Taking (b) would delete 1,863 lines of ear-approved engine and leave three of four complaints
standing.** So the ear asking is not sufficient to trigger (b): the ear's complaint has to be
attributable TO the thing (b) replaces, and it is not. **(a) stands**, and the work Bob's verdict
actually calls for is upstream of the realizer entirely.

### 5.2 The dance melody is not a figure, and no primitive makes one — DEFERRED (the reason for the ruling)

`_REALIZERS` holds `broken_chord`, `scale`, `hold`, `oscillate`. All four realise a **harmonic slot**
— `figure(slot, window, seat)` in `vocabulary.md` §7 terms. `render_gait` builds something else: a
recurring rhythmic cell placed bar by bar, its pitch a stepwise line taking chord tones on strong
beats, climbing to a peak near the phrase middle and settling toward the cadence
(`gait_renderer.py:1-30`). That is a **tune** — a phrase-scale shape with a goal — and no run-scale
primitive can produce it, because the arch is not a property of any run.

The tree holds one candidate, `figuration/melody_core/` (five note-making modules, ~1,000 lines),
env-gated off and never auditioned. Whether a melody becomes a fifth `_REALIZERS` entry, a
phrase-scale socket above the run loop, or a planner-side contour the runner follows, is
**undesigned**.

**This is why the dances are deferred, and the deferral is the right call**: it was the one unpriced
item in the campaign, and it is a design problem whose input (§5.3) has not been gathered. Deferring
it costs nothing that the other steps need — no step below step 8 touches `render_gait` — and it
removes an undesigned dependency from a build order that is otherwise fully priced.

### 5.3 The dances are unmined, and the VM must refuse to compose them — DEFERRED; the refusal gate is what enforces it

Grammars exist for two slices: `preludes` and `inventions`. There is none for any dance, and
`_overlay_path` (`device_schedule_vm_route.py:37`) falls back to the shared `figure_recipes.yaml` —
**which is not a neutral default; it is the wtc_prelude workset's mine.** So an unmined genre composes
on prelude numbers and, in the docstring's own phrase, *"looks mined when it is not"*. Five of seven
genres are unmined, so this is the majority case. Finding **#0292** carries it, with the operator
ruling: **the VM must refuse to compose an unmined genre.** Three things it leaves open — what counts
as "mined" when the overlay itself is stale, where the refusal fires (brief resolution vs
`_overlay_path`), and what the development escape hatch is, *noting a silent escape hatch is the
current defect wearing a flag*. (#0292 is uncommitted on `s/figmine`.)

Nor may the dance surface be authored from constants: **D018** forbids taking a musical decision from
a fixed number, and the four dances currently differ from one another by `metre`, `tempo` and nothing
else. Same shape as `planner_authority.md` §8 step 5 — the corpus holds the movements, the mine has
not been run. `banalyse <slice>` is the instrument, and **its output is the input to §5.2's design**,
not the other way round.

### 5.3b · What the mine is actually worth (#0293)

The overlay's provenance is now settled beyond doubt — `db_label: canonical.db`, derivations stamped
2026-08-03, and re-running the miner over the committed inputs reproduces both artefacts
byte-identically. **Nothing in this plan should carry a "re-mine first" prerequisite.**

But #0293 measures that **only `currency` carries corpus signal**; `contour`, `direction`,
`axis_interval` and `notes_per_run` are artefacts of `figure_shapes.classify`, the segmenter that
also produced the discovery labels. The tell is that the shape fields do not separate two repertoires
10x apart in size — `F.scale direction` is `{down: 55, up: 45}` in *both* slices, `notes_per_run`
identical for scale/osc_axis/neighbour/turn — while `currency`, the one field `classify` does not
constrain beyond `denom >= 8`, differs sharply (`{16:47, 8:41, 32:12}` against `{8:67, 16:33}`).

**This must be stated in the plan rather than inherited silently, because it is the migration's own
argument turned on itself.** The case for excising `src/figuration/` is that an authored constant
becomes a mined distribution. Today that trade is good for `currency` and, for the other four fields,
swaps an honest constant for a measured-*looking* one that is really the segmenter's statistics —
#0292's hazard one level down.

It nonetheless **strengthens "excise anyway"**, for two reasons the plan can rely on. The legacy
engine's equivalents are not better-founded — they are authored constants and a stamped rhythm
template, with no provenance at all — so the trade is never worse. And the VM makes the defect
*addressable*: a mined field is a data artefact with a stamp, so fixing the segmenter re-conditions
every genre at once, whereas `FIGURATION_CHORD_TONE_LADDER` and `rhythm_budget.py` would each need
re-authoring by hand. **The honest claim for the campaign is "one engine, and the surface becomes
data" — not "the surface becomes measured".** The second is #0293's to earn.

**The deferral and #0292 are the same decision from two directions.** The dances are deferred
*because* they are unmined; the refusal gate is what stops them being composed anyway. Without it a
deferral is a note in a document — a dance genre routed at `realizer: vm` would compose on prelude
numbers and look finished. **So step 4 is not weakened by the deferral; it is what makes the deferral
enforceable**, and it should land whether or not the dances are ever mined.

**The shared overlay is not stale — it is misattributed.** `data/grammars/device_schedule/figure_recipes.yaml`
is byte-identical, modulo comments, to `data/mined/preludes/figure_recipes.yaml` (diffed at
`7e38f1ba`); its own header records it was re-promoted from the re-run preludes mine after a
zero-weight bug. So #0292 question 1's worry — *"a grammar naming an overlay that is itself stale
(the live `figure_recipes.yaml` predates the corpus rebuild)"* — does not hold at HEAD, and #0291's
*"nobody consulted it"* is true of **consumption** (nothing loads it until a genre runs
`realizer: vm`) but must not be read as "a better file sits unused". It is the same file, correctly
mined, serving as the default for five genres it does not describe.

**That simplifies the criterion: the gate is attribution, not age.**

### 5.3a · #0292 — the three open questions, answered

The finding leaves three to this work. There is a precedent for all of them already in the tree —
`axis_draw/axis_artefact_load.axes_for` (deleted 2026-09-15 with the refused planner-axis artefact),
which solved the identical problem for the planner axes.

**Q1 · What counts as "mined"?** *Whose numbers are these*, not how old they are.
`data/mined/<slice>/provenance.json` already carries `slice.name`, `slice.genre`, and
`corpus.{schema, db_label, derivations[]}` (versioned and timestamped). An overlay is mined **for this
genre** iff its provenance names `slice.name == brief.schedule_type` **and** `slice.genre ==
brief.genre` — and it is the second conjunct that the shared fallback cannot satisfy for the other
five genres, which is the whole defect. Staleness then rides free as a *second*, later gate: the same
stamp compared against the live corpus's, which `analysis/io/corpus_provenance.is_canonical_schema`
and `discovery_io`'s provenance gate already do for discovery artefacts. Two constraints on the
build: the promoted overlay must **carry** its stamp, because composition reads `data/grammars/` and
never `data/mined/` (the deleted `axis_artefact_load`'s stated boundary — *"promotion is a separate, deliberate
act and a mining run never writes there"*); and the realizer may not import `analysis/` (A009), so
the stamp crosses as **data**, exactly as the four inverse-contract constants crossed via `common/`.
*The producer half — making promotion copy the stamp — belongs to the mining side, not here.*

**Q2 · Where does the refusal fire?** **Both sites, because they are two different refusals** — the
shape `axes_for` already uses:

- **At brief resolution — a configuration error.** "This genre asks for a mined figure grammar and
  declares no slice / names a slice with no promoted overlay." The operator learns before a compose
  runs; the message names the genre file to edit and the available slices. This is the L021
  throw-at-source, and it is the one that fires in practice.
- **In `_overlay_path` — a data error.** "This overlay's provenance says slice X / genre Y; the brief
  asks for genre Z." It sits where the knowledge lives and should be **unreachable** if the brief
  gate holds — which is precisely what makes it the right kind of assert (D010: the guard detects
  what construction prevents).

One site would force a single message to serve both, and the finding's own warning applies —
*do not widen the `grammar_load` typo guard*: a missing genre must not read as a syntax error.

**Q3 · The escape hatch.** The finding's warning is the whole specification: a silent hatch is the
defect wearing a flag. Three properties follow.

- **It names the lender, not the permission.** Not `--allow-unmined` but `--borrow-mine <slice>`, so
  the operator must state *whose* numbers. That turns a default into an assertion.
- **It propagates into the artefacts.** The borrow is recorded in the `.trace` at the line where the
  recipe resolves, and in the piece's header. A piece composed on borrowed numbers must be
  identifiable **from its own output**, or the next session re-derives #0292 from a piece that looks
  mined.
- **It is not settable from a genre YAML.** A borrow is a development act, not a genre property;
  `borrow_mine:` in `data/genres/` would make it permanent by accident, which is today's behaviour
  with extra steps.

**Reject fixtures it ships with (E007):** a genre with `realizer: vm` and no promoted overlay is
**rejected** at brief resolution; an overlay whose provenance names another genre is **rejected** at
`_overlay_path`; and a `--borrow-mine preludes` run composes **and** emits the borrow in its trace —
a fixture that fails if the hatch goes quiet.

### 5.4 The imitative body is `transform(material)`, not `figure(slot)` — SCOPE

Invention and canon do not render spans. The invention renders **entries** — subject placements,
reseated against their realised predecessor. The canon renders a **derivation**: one voice built, the
other minted from it by a fixed lock, with a falsifiable breach check. Both are the `transform` half
of `vocabulary.md` §7; the VM realises the `figure` half. **Migrating the canon buys zero figuration
deletion** and would put a derivation behind a schedule that cannot express it. The invention is
different — it has a mined device schedule and its texture is carrier-swap dialogue, exactly the joint
of §3 — but it too deletes nothing directly. Both are engine gates, not excision steps.

### 5.5 There is no green baseline to migrate from

The VM has never composed a genre. Its acceptance gate (`recipe_driven_realizer.md` §10) is specified
and unrun, and `condition_currency` (§6.4), the one ear-gated knob it names, has never been
auditioned. **The first step is not a migration**; it is reaching the VM with a real genre and running
the gate once. Until then every claim about what the VM sounds like is unfalsifiable, and
`way_of_working.md`'s one rule forbids finding out by composing repeatedly.

### 5.6 Deleting the orphan models is an operator decision, not a consequence

Step 7 would delete eight subclasses and 5,371 lines. Several were built, auditioned and ear-approved
— the fortspinnung circle-of-fifths and the phase-bank arch among them. They are unreachable **because
their genres were culled under M010**, a roster ruling, not a verdict on the music. Restoring any is
one genre file. **This document does not propose deleting them; it proposes asking**, one at a time.

#### 5.6a · The restore lines — what each deleted Form was reachable by

Written at T1, **before** the deletion, per `vm_implementation.md` T1 *"Record before deleting"*: the
code is in git, but the knowledge that an engine existed is what evaporates. Each line is the
`data/genres/<name>.yaml` body that would make the Form reachable again. Restoring also needs its
`forms:` entry and the occasion's `legal_forms` back in `data/taxonomy/legality.yaml` (T1 removed
both), and the model's row in `composition_model/__init__.py`'s `MODELS`.

| Form | restore with | notes |
|---|---|---|
| `prelude_arch` | `occasion: prelude`, `form: prelude_arch`, `idiom: broken_chord` | the WTC 846 phase-bank (HEAD→SPIN→GATHER→PEDAL→cadence); ear-approved |
| `prelude_derivation` | `occasion: prelude`, `form: prelude_derivation`, `idiom: broken_chord` | the BWV 926 per-bar derivation ledger |
| `fortspinnung` | `occasion: prelude`, `form: fortspinnung`, `idiom: broken_chord` | the circle-of-fifths spun-cell Form; ear-approved |
| `sectional` | `occasion: toccata`, `form: sectional` — **the occasion needs restoring too** | the only Form toccata/fantasia/overture/rondeau had; its ABA' ternary also needs the `da_capo:` brief knob back (`ResolvedBrief.da_capo`, deleted 2026-09-15 as readerless). **2026-10-07: the NAME is reused** by the toccata's new Form (`toccata.md` S6d); this restore line is not that design and still restores only the old layout |
| `variation` | `occasion: chaconne`, `form: variation` — **ditto** | the ground Form; chaconne/passacaglia/folia/partite had no other |
| `line_engine` | `occasion: prelude`, `form: line_engine`, `idiom: broken_chord` | the carrier-swap dialogue holder half |

Two surfaces died as **idioms** rather than Forms, so they have no `form:` line. Restoring either also
needs its idiom put back in the relevant `legal_idioms` roster — T1 removed those, because an idiom
whose engine is gone silently renders as something else:

| idiom | was reachable by | was rendered by |
|---|---|---|
| `arioso` | any `periodic` genre declaring `idiom: arioso` | `periodic_arioso.draw_arioso_spans` + `figuration/arioso_renderer` |
| `fortspinnung` (the idiom, distinct from the Form above) | any `figuration` genre declaring `idiom: fortspinnung` | `FigurationModel`'s delegation to the tower model |

**`src/surface/` is now a step-9 question in its own right.** T1 kept `arioso_pulse_accompaniment`,
`arioso_fill`, `arioso_rhythm`, `arioso_voicing` and `melody_core/melody_fill.py` because
`src/surface/`'s render half imports them, and `surface/` is out of scope here (§7). Those five are
the arioso engine's surviving remnant, and `surface/` is their only remaining consumer.

#### 5.6b · `prelude_arch` rebuilt on the VM as an EXPERIMENT (2026-08-16) — the four decisions

> **STATUS — LANDED 2026-08-16 (operator ruling), after the ear vindicated it.** It began as an
> experiment to compose against BWV 846 and measure the difference (§ 5.6e). The operator then
> heard it, drove the cell-draw to its 846 figure, and ruled it in. The Form, its genre file,
> registry row, `legality.yaml` entries and `formal_planner` geometry are now in the tree, together
> with the two draw/mine changes that made it work (§ 5.6g). D1–D4 below record the decisions AS
> TAKEN; where the merge with `master` moved the ground under them, § 5.6g is the correction and
> wins. #0305 (the pedal two-tone) remains OPEN — the arch composes a lovely figure and a flawed
> pedal close; the operator accepted that for the landing.

The four decisions, settled in writing before any code:

The operator took §5.6's ask for this Form: the arch is the only model the engine has ever had for
BWV 846, and the shipped `device_schedule` prelude cannot reach either of the two things it wants.
**Descending fifths across the whole body**: the device walk plans its roots through
`plan_grammar_progression`, a mined bigram grammar that takes a fifth at the corpus's marginal rate,
never as a declared circle. **Real arpeggios**: only `D.pedal` expands to `F.arpeggio`, every spin
device pins `expands: {F.subject: 100}`, and `D.pedal`'s mined `span_bars` is 3 against `D.trade`'s
4 tiled over a 30-bar body — an arpeggio *fabric* is unreachable there by construction, not by
tuning.

The restore is the §5.6a line (`occasion: prelude`, `form: prelude_arch`, `idiom: broken_chord`)
plus its `forms:` entry, its `legal_forms` seat, and its `MODELS` row. Four decisions had to be
settled in writing first, because three of them are not discoverable by composing.

**D1 · The model keeps its PLAN and moves its RENDER seam onto the VM.** `render_figuration` and
the budget figure family are NOT restored — that would put two figure engines back and undo T10
(A002: the VM is the one figure engine). `render_model_body` builds a `ResolvedPlan` from its own
frozen figurations and calls `realize_span` per span (since 2026-09-23, prelude_voices.md S1.0 C1,
through the span-render loop it shares with device_schedule, `realizer.span_render_loop`; no note
moved). Nothing else about the phase bank moves. This
is what "T9 claims the body" was always meant to be, arriving on a Form that was already shaped for
it: the arch's spun phases are `spun_gesture`, which `vm_figure_bars` claims as `state_subject` and
`realize_spun_delegate` renders through the untouched spun stack (D2), and its pedal phases are the
`pedal` family, which the VM claims as `F.arpeggio` over the held companion. The pedal phases
therefore carry arpeggios *because that is `D.pedal`'s policy*, with nothing authored here.

The four dead dependencies resolve as: `render_figuration` → `realize_span`;
`pedal_surface.draw_pedal_scale_bars` → **dropped entirely** (the VM pedal route never reads
`FigurationSpec.pedal_scale_bars`; the surface it drew is the VM's own arpeggio policy now);
`melody_head.choose_head` → `device_schedule_cells.draw_cell` (`cell_source: mined`, the slice's
own `preludes_cells.yaml`); `VALID_FIGURE_FAMILIES` → **dropped with its assert**, because the
injectable `spun_family` knob it guarded went with it (its stated consumer was the pinned-cell
Bach-divergence study, which is not this work, and the arch's default `spun_gesture` — the figure
over a held strong-beat support — *is* the BWV 846 texture the Form was built for). The model is a
plain stateless singleton again, like every other.

**D2 · `brief.realizer` — YES, it is needed, and #0292's gate MUST cover this Form.** The tempting
reading is that `realizer` is `device_schedule`'s private routing switch: its only functional
consumer is `device_schedule_vm_route.resolved_plan`, so a model that calls `realize_span` directly
would slip past the gate — which is scoped to `realizer == "vm"` — and compose without ever being
asked whose numbers it uses. **That is evasion, and it is rejected.** Since T10 excised the budget
engine there is no second route for `realizer` to select between; the field has stopped being a
switch and become the genre's *declaration* of which figure engine composes its body. That
declaration is what arms the refusal at brief resolution, and it is the only thing that does. A
Form that reaches the VM and does not declare it is precisely the silent state #0292 exists to
forbid. So `prelude_arch` declares `realizer: vm`, and asserts it at its own render seam with the
same message shape `render_one_span` uses. (Since 2026-09-23, prelude_voices.md S1.0 C1, both Forms
reach the one assert in `device_schedule_vm_route.resolved_plan`, and `render_one_span` is gone.)

**D3 · The gate compares the wrong half of the triple, and `prelude_arch` is the first case that
exposes it.** `assert_mined_or_borrowed` tests `attribution.genre == brief.genre` — but
`brief.genre` is the **preset filename** (`vector_resolver` sets `brief["genre"] = vectors.preset`),
while the mine's stamp comes from `analysis_engine --name preludes --genre prelude` and names the
**occasion** of the corpus slice. For every VM genre shipped today the two coincide (`prelude`,
`invention`), so the defect is latent. `prelude_arch` is a preset whose occasion differs from its
name — exactly the case `vector_resolver`'s own docstring anticipates (*"a preset whose name
differs from its occasion"*) — and under the old comparator it is refused for asking a
prelude-slice grammar to describe a prelude. §5.3a's Q1 is unambiguous that the criterion is
*whose slice, and whose genre, produced it*; a Form of the prelude occasion, on the prelude slice,
reading the preludes mine, is described by it. **The comparator moves to `brief.occasion` at both
sites.** It is inert for every existing genre and it keeps the refusal that matters: a sarabande
declaring `schedule_type: preludes` is still refused, because its occasion is not `prelude`.

The two refusals stay two (Q2) and both move to the occasion — `brief_mined_gate` (the
configuration error) and `device_schedule_vm_route._mined_recipes` (the data error). **This half
LANDED**, on its own merits: it is a latent bug in shipped code, and it is inert for every genre
in the tree, since preset and occasion coincide for all of them today.

(While the experiment ran, both loaders shared an extracted `mined_recipe_source` so the second
Form could not duplicate the #0292 assert. That extraction went with the apparatus — with one
VM Form again there is one caller, and a module split to serve an absent second one is dead
structure. Re-extract it if the Form is ever rebuilt; do not let the assert be copied.)

**D4 · The SPIN walks `STATIONS_SPIN`, not the harmonic grammar. — FALSIFIED by the confirming
compose; see § 5.6d. The reasoning below is kept as the record of what was decided and why it was
wrong, not as a standing decision.** The last version of this model
before deletion had already replaced the tiled station cycle with `plan_grammar_progression`
(`avoid={1}`, `close=OPEN_CLOSE`) under `harmonic_grammar_campaign` step 3, whose direction §5 of
this document supersedes. That substitution is what removes the descending fifths, and the fifths
are the operator's stated reason for wanting the Form back — restoring it verbatim would deliver a
model that does not do the thing it was restored for. So the SPIN returns to
`common.constants_phase_bank_arch.STATIONS_SPIN` — `(4, 7, 3, 6, 2)`, a diatonic descending-fifths circle
with the tonic *and* the dominant withheld, tiled across the two carrier-swapped spans.

This does not re-open the campaign's measurement, and the campaign itself says why: a **declared
circle device** is permitted (the circle-of-fifths minuet is on the ear-approved list), and what
the campaign killed was an *undeclared* shared cursor that took a fifth on 1.000 of every prelude's
barlines. Here the circle is one phase of a five-phase bank, it withholds the tonic for its whole
length so the arch has somewhere to arrive, and **the fifths do not leak outside SPIN**: HEAD tiles
`STATIONS_HEAD` (I–ii–V–I, a prolongation), and GATHER and PEDAL are single held degrees. No new
constant is added and `STATIONS_SPIN` gains its only importer back — the fourth copy of the circle
the campaign warns about is not created.

**Known limitation, recorded not repaired.** The arch's spun phases carry `elaborate=False`, which
is the contract `spun_gesture` still names them under (*"a non-elaborate span (wtc_prelude /
prelude_arch) keeps its byte-identical support"*). That flag gates three things at once — the
mined relief-bar draw, the applied-dominant leading-tone exclusion, and the finding-0177 cross-span
seam veto — and only `device_schedule` sets it. The arch therefore composes with the seam veto off,
as the ear-approved version did. Turning it on is a texture change to an ear-approved Form and
needs the operator's ear, not a flag flip here; the leading-tone half is inert either way, since
this model does not pass `applied_dominants` to the grid.
*Resolved at prelude_voices.md §10 S1.1b (2026-09-24):* the three companion semantics read no Form flag,
so the arch runs prelude's seam veto and quality want -- measured byte-inert over its 25 census seeds (the
arch's dialogue peer reads no seam carry; its figure states the vii° fifth on 129 of 132 bars).

**Length is enumerated debt.** The phase bank fixes HEAD, GATHER and PEDAL and lets SPIN take the
remainder, so the model cannot derive `body_bars` without authoring a circuit count — a hard-coded
musical parameter. It joins `_LENGTH_DEBT_MODELS` (the declared "not yet derived" state; there is
no third one) with a Form floor *computed* from its own budgets
(`HEAD + MIN_SPIN + DOMINANT_PEDAL + TONIC_PEDAL`) rather than authored.

#### 5.6c · The confirming compose, and the defect it exposed — **finding #0305**

`--genre prelude_arch --home-key C --seed 1000` composes: 35 bars, 580 notes. Every structural
claim the restore was for is on the trace and in the notes.

| gate | result |
|---|---|
| the phase bank is stated | `L2p Phase HEAD 1-4 / SPIN 5-16 / SPIN 17-28 / GATHER 29-31 / PEDAL 32-33` |
| the SPIN walks descending fifths | roots `4 7 3 6 2 4 7 3 6 2 4 7 ‖ 3 6 2 4 7 3 6 2 4 7 3 6` |
| the circle runs THROUGH the carrier swap | it does — the swap at 16/17 falls mid-circuit, not on a reset |
| the tonic and dominant are withheld for the spin | neither degree appears in 24 bars |
| one terminal cadence | `L1 Plan: … 1 cadences`, `L2 Cadence bar 35 C PAC` |
| the pedal phases carry `F.arpeggio` | `L2v realizer VM gather bars 29-31 … F.arpeggio (v0) over held pedal degree 5`, and again 32-33 on degree 1 |

**And the last row is true of the recipe while being false of the notes.** The figure over the two
pedals sounds TWO pitch classes: B–D over the G pedal, E–G over the C pedal. The root never sounds
in the figure, so what the arch's arrival and resolution actually state is an oscillation, and the
checker reports the consequence as two hard `literal_repeat` faults.

The cause is not this Form's. `chord_ladder_pos` excludes the chord ROOT from the figure's ladder —
**D4, operator-ruled**, on the measurement that *the bass states it, 83.3% of spans*. On a triad
that leaves two rungs, and `realize_broken_chord`'s `span_rungs = _ARPEGGIO_SPAN_OCTAVES *
rungs_per_octave` is then 4, so the bar's figure is a closed four-pitch cycle. Over a walking bass
those four pitches change every bar and the root is genuinely restated underneath; **over a held
pedal the chord is static and the bass states the root once and then holds it** — so both halves of
D4's premise fail at exactly the same moment, and any triad pedal span of two or more bars
literal-repeats *arithmetically*.

It is shared VM code: `device_schedule`'s `D.pedal` takes the identical path. It stayed invisible
because that walk draws pedals rarely and briefly — at seed 1000 the shipped `prelude` genre draws
none at all. `prelude_arch` is the first Form whose closing two phases are *both* pedals.

Filed as **#0305** rather than repaired here, per `way_of_working.md` § *When you find an issue*:
it revisits an operator ruling, it needs its own analysis, and any repair changes the realised
notes of an ear-approved shipped genre.

#### 5.6d · Bob's verdict — **D4 is falsified. A HARD STOP, and the decision goes back to the operator**

> "No. Not fit to be played to anyone. Thirty-five bars, five hundred and eighty notes, and I can
> account for the entire piece with eleven bars of material and a photocopier."

Bob judged blind, on the `.note` alone. Every claim he made was checked against the file and every
one holds:

| Bob | verified |
|---|---|
| bars 12–16 are 7–11 note for note | **true** — all five pairs byte-identical |
| bars 22–26 are 17–21 note for note | **true** — all five pairs byte-identical |
| bars 27–28 repeat 17–18 | **true** |
| bar 4 is bar 1 | **true** |
| not one accidental in 580 notes | **true** — seven pitch letters, no alteration anywhere |

**Thirteen verbatim bar pairs, and the checker reported none of them.** `literal_repeat` scans for a
cell looping *adjacently*; these repeats are five bars apart, so the automated gate was silent on
the worst fault in the piece and only the ear caught it. That is worth recording on its own.

**The root cause is D4 above, and it is this session's error, not an inherited one.**
`_tiled(STATIONS_SPIN, …)` has period **5**. The cell is invariant by design, the key is single by
design, and `stamp_figure_register` returns the same register for the same root — so two bars five
apart share root, key, cell, register and lead role, and are therefore *byte-identical by
construction*. Twelve-bar spin spans give two full circuits plus a remainder, which is exactly the
7–11 / 12–16 and 17–21 / 22–26 pattern Bob read off the page.

D4 reasoned from the campaign's stated objection to the tiled cycle — the fifth *rate* (0.598 against
Bach's 0.178) — and concluded that a *declared* circle device is exempt from that marginal. That
much stands. What it missed is that the tiling has a **second** property the campaign's step-3 note
did not name in the passage quoted: **exact periodicity**, which under one invariant cell tiled per
chord is a literal bar repeat. `plan_grammar_progression` never had that property because its walk
is stochastic and non-periodic. The circle-of-fifths minuet cited as ear-approved precedent does not
have it either — its surface is a gait, not one cell tiled per chord.

**The two goals are in direct tension and the resolution is the operator's, not mine.** A declared
descending-fifths circle across the whole body *requires* a short repeating cycle; the standing
hard-fault ruling on literal repeats *forbids* exactly-periodic roots under an invariant cell. No
tuning of `STATIONS_SPIN` reconciles them. Something else has to move across circuits, and each
option is a different piece:

1. **`spun_develop`** — the spin spans set it to `None` (state in place). `device_isa._develop_specs`
   already sets `"descend"` for a rosalia, which steps each restatement down a degree and breaks the
   period at the surface while leaving the roots a pure circle. The cheapest, and it is an existing
   in-model lever this port simply did not use.
2. **A register arch across the spin**, so circuit 2 sits an octave from circuit 1.
3. **Tonicisation** — `applied_dominants` / `quality` / `pivot_seams`, all of which
   `device_schedule` passes to `plan_harmonic_grid` and this model does not. It is also the answer
   to Bob's "not one accidental", which is a direct consequence of that omission.
4. **A circle longer than the span**, which stops being the 846 device.

Not attempted here: `way_of_working.md`'s one rule makes a falsified prediction a full stop whose
cure is understanding, and the choice among these four is a musical decision that trades against the
very thing the restore was asked for.

**Also from Bob, not attributable to D4** — recorded so the next session does not re-derive them:
the held upper voice through bars 17–28 ("a drone with pitch changes") is `spun_gesture`'s bass-led
support, the ear-approved 846 texture heard inverted; and the final cadence has no leading tone and
a bare octave tonic, which is the shared cadence stamp's, not this Form's.

**Consequence: the arch is structurally correct and is NOT fit to audition.** Its phase bank, its
declared fifths, its withheld tonic and its single terminal close are all exactly as specified and
verified on the trace — and the piece those correct structures produce is, in Bob's words, a
photocopier. Two independent blockers stand: **#0305** (the pedal phases) and **D4** (the spin).

#### 5.6e · The 846 difference study — RUN, and it partly REFUTES § 5.6d

The audition gate is the wrong instrument for this Form's actual purpose: the arch exists to be
compared against BWV 846. Both sides go through one extractor — `analysis/io/note_reader.load_note`
for the engine `.note` (its documented `engine` dialect, written so "every digest in the harness can
be pointed at what the composer just emitted") and `analysis/io/canonical_reader.load_movement` for
Bach; both return the same frozen `Piece`/`Row`, so `piece_boredom.profile` runs unchanged over each.
Both pieces are 35 bars, 4/4, grid 0.0625, `bar_len` 1.0 — directly comparable.

**Source adjudication (the #0243 question, settled empirically).** BWV 846 ordinal 1 has three
readings; `vMovement` is preferred-only, so the harness can read just movement **1525**
(`bwv0846_01.mid`). Its *title* is misleading — the identifier stamped "Notebook A. M. Bach (1725)
No. 29 Prelude (short version…)" onto all three files — so the title cannot adjudicate. The notes
can: 1525 and the long-name WTC file (1070) agree on **531 of 549 notes exactly**, and the fused
file (1072) opens identically. Three independent transcriptions at the same pitch. Running
`certify_register.displaced_readings` confirms the gate reports ten displaced works and **846 is not
among them** (1048, 526×3, 530×2, 572, 588, 847, 981). 1525 is sound; the earlier caution against
`vMovement` for 846 was over-broad.

| measure | BACH 846 | engine | reading |
|---|---|---|---|
| bars / notes | 35 / 549 | 35 / 580 | comparable by construction |
| `distinct_pcs` | **12** | **7** | Bach uses all twelve in "C major" |
| chromatic notes | **38 = 6.9%** | **0 = 0.0%** | C♯ 4, D♯ 6, F♯ 14, G♯ 4, A♯ 10 |
| `harmonic_change` | **1.0000** | 0.9118 | Bach's pc-set moves at *every one* of 34 barlines |
| `bass_change` | **0.4706** | **0.7353** | **inverted — see below** |
| `harmonic_vocabulary` | 0.5143 | 0.3143 | |
| `ambitus_spread` | 6.4979 | 2.1082 | ours is registrally cramped |
| `notes_per_bar_var` | 3.3584 | 14.8163 | ours lurches; Bach is near-uniform |
| `recurrent_bars` | 0.6857 | 0.8857 | **Bach recurs heavily too** |
| recalled pairs | 8 literal / 31 transposed | **21 literal / 23 transposed** | |

**§ 5.6d overstated the literal-repeat fault, and 846 is the refutation.** Bach's own bar 1 recurs
*literally* at bar 4 — the identical pair Bob condemned in our piece — and he has two adjacent
literal repeats besides, (8, 9) and (16, 17). 69% of his bars recur. So "a literal repeat is a hard
fault" is not what separates this engine from 846, and D4 should not be redesigned on that premise.

What separates them is **periodicity**. Bach's 8 literal pairs sit at irregular distances
(3, 1, 1, 9, 13, 6, 4, 4). Ours form a *grid*: (5,10) (6,11) (7,12) (8,13) (9,14) (10,15) (11,16),
then (17,22) … (21,26), every distance exactly 5 — the period of `STATIONS_SPIN`. The defect is not
that bars repeat but that they repeat *on a clock*, which is audible as mechanism. That is a
narrower and more tractable target than § 5.6d assumed.

**The genuinely new finding is the bass inversion, and `bass_change` exists to catch exactly it.**
Bach moves his harmony at **100%** of barlines while moving his bass at only **47%** — the harmony
turns over *above* a slower bass. We do the opposite: bass **74%**, harmony **91%**. We are getting
motion by walking the bass, where Bach gets it by changing what sits over a held one. Combined with
6.9% chromaticism against our 0.0%, that names the lever precisely: **tonicisation over a slower
bass**, i.e. option 3 of § 5.6d (`applied_dominants` / `quality` / `pivot_seams`, which
`device_schedule` passes to `plan_harmonic_grid` and this model does not), not option 1.

Not a distance-to-Bach score, and it must not become one: these are named, separable measures that
say *which* mechanism differs, which is what makes them actionable.

#### 5.6f · The operator's ear found the biggest one — **#0306**

Rendered to `d:\downloads` alongside BWV 846 through the same harpsichord chain, the verdict was
immediate: *"our bass is just minims, like bach, but the soprano has no resemblance whatsoever."*

The bass matched because it is right — Bach's `act3` is a minim per half-bar and so is ours. The
soprano could not have matched, and not for want of tuning: **the figure it was imitating is not
drawable.** BWV 846's cell is in `preludes_cells.yaml`, correctly, as `(2, 3, -5)` repeating — a
root-position triad over a sixth. Its mined span is **7/8**, which does not divide 4/4, so
the metre gate rejects it at every seed in every genre. (The gate is now
`device_schedule_cell_metre.cell_fits_metre`, widened by #0507; this record names it by its
then-current symbol `device_schedule_cells._fits_metre`, which no longer exists.)

`extract_cell_vocab._bar_group_cell` measures the statement from the voice's first NOTE rather
than from the bar line. 846's soprano rests for the first two semiquavers of each half-bar (the
bass and the inner voice speak there), so the leading rest is dropped from the span AND the final
note's duration runs to `bar_end` (1/16) instead of to the next statement's onset (3/16). The
second symptom destroys the reduction: the two half-bar duration groups stop matching, so
`_reduce_statement` finds no period and emits a 12-note blob. Count the rest and it reduces to the
six-note statement at span 1/2, which tiles the bar exactly twice — drawable. Six cells carry the
signature, including both readings of the canonical figure. Filed as **#0306**.

This supersedes § 5.6d's ranking a second time. The lever is not `spun_develop`, and not the
idiom-aware draw either — **it is the mine**. Fix it and the Form can draw 846's own figure, which
is the only version of this experiment worth re-running.

#### 5.6g · LANDED — what changed on the merged `master` base (2026-08-16)

The operator ruled the experiment in and the branch was merged with `master`, which had moved
under it. Everything here is `prelude_arch`-scoped by consequence of that merge; the shipped
`prelude` genre is untouched. Where this section and D1–D4 disagree, this wins.

- **The mine reads the SOPRANO only.** `extract_cell_vocab.mine_cells` now groups just the
  figure voice (highest-mean-pitch actuator per movement), because mining every actuator
  harvested accompaniment — BWV 922's left-hand broken octave `[-7,7,-7]` won its movement's
  modal vote (§ 5.6f's deeper cause). Re-mined + re-promoted `preludes_cells.yaml`: 46 all-voice
  cells → **21 soprano cells**, the bass octaves gone, 846 kept at 0.91. The operator heard all
  the soprano cells and kept them, so **no coverage floor was applied** — his earlier "excise
  tiny coverage" ruling yielded to the ear (the soprano restriction alone cleaned the pool).
  Falsifiable fixture: `tests/cell_vocab_soprano_test.py`.

- **The arpeggio preference is a draw parameter, NOT the idiom axis.** D4's `STATIONS_SPIN` is
  the SPIN's harmony; getting 846's *figure* is the CELL draw, and `master`'s #0306 had just
  retired the `idiom` axis from the schedule Forms (`form_scoped_idiom.md` is the open question
  on its replacement). So the arch does not read `brief.idiom`: it passes
  `prefer_contour="arpeggio"` into `draw_cell`, which ranks the mined pool by leap-fraction
  instead of density. The density floor stays the shipped `prelude`'s ranker (which now uses the
  subject *generator*, not this vocabulary, so it is doubly untouched). Whether the density floor
  is the right lever for that genre is deferred to the `form_scoped_idiom` ruling — this landing
  does not pre-empt it.

- **The octave gate was dropped.** The prototype extended `_interesting` to reject octave-only
  cells; the soprano mine removes them at source, so the workaround is unnecessary and not landed.

- **Confirmed on the merged base:** `--genre prelude_arch --home-key C --seed 1000` composes 35
  bars / 468 notes / 7 errors, cell `[2,3,-5]` — 846's own arpeggio, byte-for-byte the result the
  operator approved. Seeds 1001→BWV 887, 1002→939: real arpeggios, robust across seeds.

- **Still open, landed anyway (operator's call):** #0305 (the pedal phases sound a two-tone
  oscillation), the 5-bar `STATIONS_SPIN` periodicity (§ 5.6d), and the flat diatonic harmony
  (§ 5.6e). The Form's *figure* is the vindicated part; its pedal close and harmonic journey are
  not.

---

## 6 · Build order

Each step is independently verifiable under `way_of_working.md` (predict, one confirming compose,
Bob → Chaz, ear) and **no step requires the next**. `chord_not_stated` (§1.6) is the objective
instrument at every gate; the ear is the quality oracle.

**0 · Reach the VM and audition what it already does.** Point `data/genres/prelude.yaml` at
`form: device_schedule`, `schedule_type: preludes`, `cell_source: mined`, `realizer: vm` — the
legality matrix already permits the pair and both grammar files exist. This routes the **gather**
through the VM and leaves the body on the spun engine, which is what the VM covers today; predict that
before composing. One compose; `recipe_driven_realizer.md` §10; Bob, then Chaz; ear. A surprise here
is a full stop — the cure is understanding, not a second compose.

**1 · The ladder (§4, finding #0294).** Read the archived #0291 Resolution first — it records a design worked to the
point of prediction and deliberately kept so it is not re-derived, including the Q2 mid-rule trap.
Then settle the octave-wrap invariant and the one-or-two question *in writing*, and only then build
one shared chord-derived ladder. *Gate: `chord_not_stated` falls on prelude/C/1000 and the residual
sits inside the measured drop set; ear.* Independent of the mine and of every step below — it can run
before step 0, and **the excision does not substitute for it** (§4.1).

**2 · Make it one engine.** Join the runner and companion tables (§3.1); lift the VM route from
`device_schedule_vm_route` to `CompositionModel.render_body` (§3.2), so eligibility is a property of a
span, not of a subclass. No genre changes. *Gate: step 0's render re-auditions fresh (E008 — judged on
its own merits, never diffed).*

**3 · Split `figuration/` on its real seam.** Promote the substrate — `_emit`, `_skeleton`,
`figuration_span_frame`, `figuration_checker` (448 lines) — and the shared ladder into a package named
for what it is; move the planner's dependencies and `_figuration_spans` to `planner/`; **repoint
`gait_renderer_bass.py:15` and `ground_bass_walk.py:19` at `figuration_walk_line`, which is
`_walk_parallel`'s home and imports nothing from `figuration/`.** Pure import motion; M006 governs the
new filenames; documentation updated in the same commit. **This turns "excise figuration" from
impossible into a deletion — and with the dances deferred, the repoint is a hard prerequisite of
step 6, not a tidy-up** (§0.6).

**4 · The refusal gate (#0292).** Build it to §5.3a: attribution as the criterion, two refusal sites
with two messages, a lender-naming hatch that propagates into the trace and the header, and the three
reject fixtures. Model it on `axis_draw/axis_artefact_load.axes_for` (deleted 2026-09-15), which
solved this for the planner axes. No re-mining is needed — the shared overlay is current, just misattributed.

**5 · Claim a body device.** Widen `vm_figure_bars` past `pedal` to the spin device, on the §5.1 fork
the operator picks. **This is the first step that makes any deletion possible** — nothing before it
deletes a line of note-making code. *Gate: the prelude body re-auditions.*

**6 · Genre 1 — the prelude.** With its body claimed, `FigurationModel` has no genre and
`figuration_renderer.py` no live caller: retire the budget-family stack and `rhythm_budget.py`
(**2,514 lines**), and retire `form: figuration` from `legality.yaml` in the same commit (`axes.md`
§5). **Blocked on step 3's repoint** — the facade is the dances' only route to `_walk_parallel`, and
deleting it first breaks all four. Keep `figuration_walk_line` (216 lines): it is a shared
voice-leading helper, not a figure family, and the deferred dances need it.

**7 · Genre 2 — the invention.** `form: device_schedule`, `schedule_type: inventions`,
`realizer: vm`; its `figures:` overlay is its own slice's mine. Where step 2's joint earns its keep —
an invention is a carrier-swap dialogue, so `D.trade` drives runner and companion against each other
for the first time. **It deletes nothing** (§5.4); it is the engine's real audition. Keep
`form: imitative` reachable until the ear rules.

**8 · Genres 3-6 — the dances. DEFERRED (operator ruling 2026-08-07).** They stay on `render_gait`,
which after step 3 is a self-contained cluster: the 7 gait modules plus `figuration_walk_line`, over
the promoted substrate — **10 modules / 1,483 lines, with no edge into the budget stack**. Nothing in
steps 0-7 touches them, and step 4's refusal gate is what keeps the deferral honest. When they are
picked up, the order is: a mined dance grammar (§5.3) **first**, then a melody primitive (§5.2)
designed against it. All four move together.

**9 · The orphans — ask, then delete or restore.** Eight genre-less models hold **5,371 lines**. The
largest single reduction here, and **independent of the VM** — it can run at any point. One operator
question per model: *does this genre come back, or does its engine go?*

**10 · Genre 7 — the canon.** Out of scope (§5.4).

**Terminal state if steps 0-7 and 9 land, with the dances deferred:** the budget-computed family
note-maker is gone, and what was `src/figuration/` is **the dance surface and nothing else** —
7 gait modules plus `figuration_walk_line`, 1,233 lines once `_emit` and `_skeleton` leave as
substrate. Beside it: the substrate and shared ladder (relocated), the planner's seating helpers
(relocated), the spun engine if the §5.1 fork goes to (a), and whichever orphan engines get their
genres back.

That end state has a naming consequence worth taking at step 6 rather than later. A package holding
only the dance surface is not "figuration" — and `gait` is a technique, not a genre (`axes.md` §3a
already distinguishes `gait_renderer*.py` as *the dance realisation*, which "merely shares the name"
of the excised axis). **Under M009 it should be renamed for what it then is**, in the commit that
empties it of everything else.

---

## 6a · THE AUDITION, 2026-08-07 — Bob's verdict and Chaz's attribution

**The state of the art after T9a, and the campaign's most important measurement.** Recorded here
rather than in the task file because it outlives the task: it says what the surface actually is,
what causes it, and what the S5.1 fork can and cannot fix.

### 6a.1 What was heard

`prelude/C/1003`, `form: device_schedule`, `realizer: vm`, VM-dispatched body. **Chosen because it
was the ONLY one of nine seeds fully inside Bach's band** -- `notes_per_bar` is out on 6 of 9 (too
sparse), `ambitus_spread` on 5 of 9 (too wide). That is selection, not quality, and the other eight
are worse by the instrument.

**Bob, blind, on the best available seed: NOT FIT.** *"One figure, ninety-six times, in a key it
never leaves ... It is not a phrase, it is a wheel ... a good ending cannot retroactively give a
middle a reason to exist."* Eight distinct bars carry twenty-four bars of running material; the
2+1 grid never breaks from bar 1 to 27; two accidentals in 755 notes.

### 6a.2 Chaz's attribution -- NONE of it is the spun engine's note-making

| Bob's complaint | owner | site | mechanism |
|---|---|---|---|
| "one figure, ninety-six times" | the cell **DRAW** | `device_schedule_model.py:182`, reused 239-246 | ONE `draw_cell` per piece, handed to every device block. The tiling varied (rotation anchors, re-seating); the family varied (`spun_dialogue` -> `spun_parallel` -> `spun_gesture`). The cell never did. |
| "a rigid 2+1 grid, no elision" | the **realizer's elaboration** | `spun_elaboration.py:14,28` `_RELIEF_PERIOD = 3` | Augments the cell on every bar whose ABSOLUTE index is a multiple of 3. A pure function of position: no phrase, harmony, device seam or RNG reaches it. **FIXED (P1a): the constant is deleted, the schedule is drawn per piece in the planner off the measured slice population -- 5.14% pooled against this 33% (`planner_authority_measurements.md` S10).** |
| "one structural event, dropped" | a **PHASE LOCK** between two packages | `device_isa.py:190` x `spun_elaboration.py:14` | The trade swaps **18 times** in bars 1-32, and every bass-led turn lands on a bar = 0 mod 3 -- always the thinned bar. **The bass never receives the running figure.** The lock breaks only at `press_bar` 28, which is why bars 29/31 are the only two bars where the lower voice runs 16 semiquavers. |
| "two accidentals in 755 notes" | **geometry + planner vocabulary** | `device_schedule_geometry.py:162-177`; `harmonic_grammar.py:147,309` | Keys move ONLY at a `D.modulate` block, sized 2 bars by the mined `span_bars`. And the body's root vocabulary is `range(1, 8)` -- scale degrees only, so **no chromatic degree is representable at all**: no mixture, no applied chord, no tonicisation. **Site corrected 2026-08-07: those two lines are the GENERATOR; the ceiling is `harmonic_planner_resolve.py:181` (`planner_authority.md` §10.1), and the flat side is additionally MISSPELLED below the planner (§10.3).** |

### 6a.3 Three findings that outrank the table

**1 · The VM's runner table is unreachable on the BODY -- and it is BY DESIGN, not by a bad
constant. (CORRECTED 2026-08-07; the first reading of this finding was wrong.)**

The fact stands: `F.arpeggio`, `F.scale`, `F.trill` and `oscillate` -- the four primitives
`_REALIZERS` binds, everything T3's chord-derived ladder feeds -- **cannot be selected anywhere
except `D.pedal` and `D.close`**, because every `policy: spin` device declares
`expands: {F.subject: 100}`.

**It was first written up as a degenerate distribution suppressing them. It is not.**
`base_recipes.yaml:28` states the design: *"`expands` is CONSULTED where a policy draws (pedal upper
figure, close tells) and **DESCRIPTIVE for spin (the figure IS the invariant cell)**."* A spin
device's surface IS the tiled cell -- that is D2 / fork (a), operator-ruled -- and `{F.subject: 100}`
is a true statement about the device, not a suppressor. Changing it would misdescribe the device, not
unlock the table.

**The error class: a mechanism inferred from a data value without reading the comment above it** --
the same shape as T3's *"does not import X is not does not use X"*. Recorded so nobody acts on the
original framing.

**What is genuinely reachable:** `D.pedal.expands` is `{F.arpeggio: 100}` and is deliberately NOT the
mined `{arpeggio ~60, scale ~40}`, because the VM realises `F.arpeggio` only and drawing `F.scale`
would label a bar with a figure the renderer did not realise (D003). The legacy pedal renderer
realises both (#0165). **One renderer ahead, one behind** -- and that gap, not the spin devices, is
the real work (`vm_implementation.md` S4a, P2).

**So T9a's byte identity was D2 holding at BOTH levels**, architectural and data, and the migration
has moved the dispatch exactly as designed. The note-making the VM was built for is dark on the body
because a spin device has no figure to draw -- not because a constant is wrong.

**T9a IS THE PREREQUISITE THAT MAKES P2 EFFECTIVE, NOT WORK INVALIDATED BY IT.** Read forward:
`vm_figure_bars` claiming the span is what routes it into `realize_span` **at all**; the recipe's
`realize` field then selects the primitive. Under `F.subject` it delegates to the spun engine --
which is what T9a measured. **Under a real `expands` distribution the same route reaches
`realize_broken_chord`, `realize_scale` and `oscillate` -- the primitives T3's ladder feeds.**
Without T9a, fixing `expands` would change nothing: the span would still render down the legacy
path and the VM's primitives would stay dark.

**The general form, worth keeping: a change that moves no notes today can still be the thing that
lets tomorrow's change move any.** Byte identity measured T9a's correctness; it never measured its
worth, and a future reader finding a byte-identical commit should ask what it makes reachable before
concluding it was a no-op.

**2 · The phase lock was checked -- against the wrong constant.** `_bass_led_bars` was engineered to
keep the role period **coprime to `PEER_RHYTHM_CYCLE_BARS = 7`**. Nobody checked it against
`_RELIEF_PERIOD = 3`, and the trade's 2:1 swap ratio gives role period exactly 3. Two
independently-authored period-3 constants, in different packages, silently in phase. **A near-miss
that WAS checked, against the wrong neighbour**, is the class named review gates exist for.

**3 · `span_bars: {D.trade: 32}` takes 74% of a 43-bar piece**, against `base_recipes`' authored 4.
The walk drew five devices and one constant squashed four of them into 11 bars -- **the data, not
the walk and not R** (Chaz explicit). **Connect this to #0293:** the mine measured `D.trade` as the
GROUND, the residual, and #0293 established that only `currency` carries corpus signal. So the
constant flattening this piece is very likely measuring `figure_shapes.classify`, not Bach. **This
is #0293's hazard landing on real output.**

### 6a.4 What this does to the S5.1 fork

**Fork (b) -- re-realising the cell in the VM -- touches complaint 1 only, and only partly.** It
could resolve currency and contour per run from the mined distributions, but the CELL is drawn once
per piece by `device_schedule_model`, which fork (b) does not touch. The 2+1 grid, the phase lock
and the diatonic ceiling all survive it.

**So deleting 1,863 lines of ear-approved spun engine would leave three of Bob's four complaints
standing.** That is CLAUDE.md's *Designing* rule answered with evidence rather than argument: state
what the goal requires that the proposed approach does not address.

### 6a.5 The instrument's own limit, measured

**T0b's dashboard passed this piece on every measure and Bob called it inert.** `shape_ratio` 0.902,
`recurrent_bars` 0.209, harmonic vocabulary and change all inside Bach's band.

That is not a contradiction to explain away -- it is **inside Bach's band is NECESSARY AND NOT
SUFFICIENT, measured on real output** rather than inferred from a synthetic mutant. T0b's own
`check_random_walk_is_structurally_indistinguishable` fixture predicted exactly this.

**And the sharpest reading is of `recurrent_bars`: Bach repeats bars MORE than we do** (his p90 is
0.686 against our 0.209). What differs is that his repeats are material and ours are a wheel. **The
measure counts recurrence and cannot weigh it.** Nobody should read 0.209 as health.

**What the dashboard did earn:** it made the ear's verdict ATTRIBUTABLE rather than a matter of
taste. Without it the question would be whether Bob is too harsh.

---

## 7 · Out of scope

- **The VM's own internals.** `recipe_driven_realizer.md` §4-§8 and `line_engine_socket.md` own the
  interfaces, primitives, distribution kernel and acceptance gate. Nothing here supersedes them.
- **The close engine.** `planner_authority.md` R3 puts the final cadence in a separate engine
  (`src/close/`, partly built). It appends after the body, orthogonal to which engine wrote the body.
- **Relaxing `chord_not_stated`** for Bach's legal four-note drops (§1.6). Its own ruling.
- **Whether the culled genres come back.** A roster question (§5.6), the operator's.
- **`src/grammar/` (ritornello) and `src/surface/` (surface algebra).** Two further genre-less engines
  — `surface/` is reached only by `brief_resolver.py:22` — both step-9 questions, not VM questions.

---

## 8 · Outstanding issues found while writing this

### THE ITEM AT THE TOP OF THIS LIST — P3, and it has no route

**`span_bars: {D.trade: 32}` takes 74% of a 43-bar piece** (`preludes.yaml:47`, against
`base_recipes`' authored 4). Of Chaz's four attributions for Bob's NOT FIT verdict, complaints 2
and 4 were fixed by P1a, complaints 1 and 3 belong to the chromatic ceiling — and **P3 is the only
one with no route at all.** It is #0293's hazard landing on live output: if `D.trade` is the mine's
residual bucket, then 32 is *"the unclassified remainder measured as if it were a device"*, and
using a residual's span as a device's span is a category error.

**It stays PARKED — deliberately, not by neglect.** The operator ruled P1 plus the ceiling, and P3
needs a ruling and a measurement on the analysis side that neither this session nor its supervisor
has licence to start (`vm_implementation.md` §4a P3 states the question). **It is named first here
so that the next direction ruling sees it before anything else on the list.**

---

**The campaign's live outstanding list, as of 2026-08-07 (the ceiling spec).** Each item is a
recorded decision with a stated exit rather than debris. Items 1-8 below are this document's own;
the campaign's are numbered separately in the task file's run blocks and summarised here:

| # | item | exit |
|---|---|---|
| 1 | `FigurationSpec.continuous` — writer deleted at T1, two assert-readers alive | dies with its readers |
| 2 | ~~`validate_variation_invariants` — live re-export at `formal_planner.py:40`~~ — **STRUCK 2026-09-15 (#0375)**: deleted with its re-export | closed |
| 3 | `src/surface/`'s arioso half is unreachable (its `arioso_plan` writer went at T1) | step 9 |
| 4 | ~~`gesture_cell` has no writer~~ — **STRUCK at T9a**: the field is `spun_cell` and `device_isa.py:264` writes it on the live device_schedule path | closed |
| 5 | Tier-3/4 design docs describe the pre-T2 module layout | T13 |
| 6 | `brief_resolver_genre.py` is 8 statements over the M008 cap (pre-existing; T5 added 2) | its own tidy |
| 7 | ingest half (b) unbuilt — LAYER 2 has no feed, `figure_mix` permanently `UNCHECKED` | corpus-side design |
| 8 | the VM's `broken_chord` has no born-in-compass seat (S5.1 fork's (b) sibling) | after the extent fix is trusted |
| 9 | several `analysis/` modules execute work at import (gesture proofs ran, wrote to `D:\Downloads`) | makes any import-based check unsafe |
| 10 | `_OFF_RUNGS = (1, 2, 3)` — a literal rung count plus prose asserting intervals it no longer selects (D4) | the last unfixed instance of the D4 units class |
| 11 | the `drone` companion emits two notes per bar (`drone_bar`'s `_DRONE_STRIKE`) against S9's one-note held case | needs a held companion distinct from the re-striking drone; unreachable today |
| 12 | **`local_key` is stamped at each renderer's own TAIL**, so a new dispatch path silently forgets it | A007: one fact, as many stamps as tails. **Two occurrences** — T0's `realize_emit`, T9a's spun delegate. A third would justify the work |
| 13 | **`device_schedule_texture.py:45`** upgrades a span to `spun_suspension` when a grid slot's numeral is `"V/V"` — but under a degree-only progression Chaz found **no producer of that numeral**. Medium confidence dead code; **not asserted** | its own check |



Carried on the session's outstanding list per `way_of_working.md` § *When you find an issue*; none is
a separate problem deserving its own session, so none is filed as a finding. Each is resolved at the
clean state of the step that touches it.

*Drained from this list:* the VM ladder / #0291's table row → **filed as #0294** (it has a repro, its
own unsolved invariant and its own ear gate, and it sits outside this document's scope). #0291 stays
`wontfix` — correct for its own scope, do not fix a retiring engine — and its Resolution table's VM
row is corrected in #0294 rather than edited here, since a paired session owns it.

1. **`assert_run_realizes` is a BAR aggregate where the design says maximal RUN — so it cannot
   enforce the `RUN_MIN` it names.** `_realize_bar` calls it on `runner_bar`, the whole bar returned
   by `pack_runs`, so `len(midis) >= FIGURE_RUN_MIN_NOTES` counts the bar, not a run. Since
   `_assert_figuration_band` already requires `denom >= 8`, a bar holds at least 8 notes at the
   coarsest legal grain, and **the run-min branch can essentially never fire for `broken_chord`**.
   Two consequences: the mine may ship `notes_per_run: [2, 4]` below `RUN_MIN = 3` (it does, in both
   overlays) with nothing to catch it; and the run-structure half of the round-trip inverse contract
   (`recipe_driven_realizer.md` §4.8, §10) is unenforced, because `figure_shapes.classify` claims
   *maximal runs* and the contract checks a bar. **This is the consumer half of #0293** — the mine and
   the contract are stated over the same constant and disagree about its unit. Reported to that
   finding's session rather than filed separately.

   A related non-defect, checked and recorded so it is not re-raised: a short `notes_per_run` does
   **not** change `broken_chord`'s emitted line. `realize_broken_chord` indexes its rungs by
   `ctx.notes_before + k`, a bar-global counter that `pack_runs` threads across runs, so the pitch
   sequence is identical however the runs are cut. On this primitive `notes_per_run` sets only where
   currency and contour are re-resolved — which makes the field nearly inert here, its own argument
   for #0293.

2. **`tests/figuration_test.py` has four red tests at HEAD** under #0288. Pre-existing, recorded as
   such — not a regression from any step here, and not to be "fixed" in passing.
3. **`gait_renderer_bass.py:15` and `ground_bass_walk.py:19` import `_walk_parallel` from the
   `figuration_renderer` facade.** Its home is `figuration_walk_line`, which imports nothing from
   `figuration/`. Effect: the dance path's import closure is 45 figuration modules instead of 10, and
   **with the dances deferred this is no longer a tidy-up** — it is the gait cluster's only edge into
   the budget stack, so step 6 cannot delete the facade until it is repointed. Fixed at step 3, and
   step 6 depends on it.
4. **`composition_model/figuration.py:143` `_figuration_spans` is planning code inside a Form model**,
   imported cross-model by `periodic.py:55`. Belongs in `planner/`. Fixed at step 3.
5. **`planner/figure_register_trajectory.py:106-108` and `planner/figuration_variety.py:33-34` import
   the renderer package.** Register trajectory is planner-owned (#0229); reaching into a renderer for
   its seat window inverts the intended direction. Fixed at step 3.
6. **`composition_model/dialogue_model.py:95` — `((bar - 1) // _SWAP_BARS) % 2` selects which voice
   leads.** A modulus on a bar index selecting a musical value is L028 family 2, and the line carries
   no `# lawcheck: L028` declaration. Under `planner_authority.md` R4 a swap schedule is a drawn
   parameter, not a clock. Fixed at step 2, when the schedule moves to the planner.
7. **`PeriodicModel.render_model_body` is a four-branch if-ladder on three environment variables**
   (A001, D016). Resolved by step 8, or earlier by deleting the dead branches.
8. **`constants_form.py:62,76,97` cite "the `minuet_C_42` byte-identity guard" as the thing pinning
   the off path.** That guard was permanently removed under E008. Stale prose asserting a check that
   does not exist; corrected wherever those constants are next touched.

**Added at P1a (2026-08-07):**

14. **`planner/material_ledger.ledger_to_specs` builds `elaborate=True` specs and cannot draw a
    relief schedule** (it takes no rng), so every spec it makes would be refused by
    `spun_elaboration`. Harmless today: its model (`prelude_derivation`) was deleted at T1 and its
    only remaining callers are two tests that never render. It is orphan plumbing of the same class
    as items 1 and 2 -- *dies with its readers* (it did: deleted at the parts core's K3), and the refusal is a correct detector meeting a
    dead producer, not a new defect.
15. **`src/common/domain_plan.py` is 8 statements OVER the M008 cap before anything is added**
    (88 at `694f5d1b`, cap 80), so **any new `FigurationSpec` field is blocked by the pre-commit
    hook's magnitude rule** -- it grows an existing violation. P1a's `relief_bars` is the first
    field to hit it. Not fixable inside a change that needs the field: the module is a dataclass
    registry where a field IS a statement, and the two obviously dead fields (`melody_develops`,
    `continuous`) both have live readers -- `melody_develops` in `tests/periodic_fortspinnung_test.py`,
    `continuous` in a `__post_init__` assert and `harmonic_planner_lines.py:173`. **The exit is
    M006/M008's own remedy -- split the module -- and it is the operator's call, not a mid-change
    tidy.** Recorded here because the next field-adding task hits the same wall.
