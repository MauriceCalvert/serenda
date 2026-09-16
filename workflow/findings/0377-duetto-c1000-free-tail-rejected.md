---
id: 377
slug: duetto-c1000-free-tail-rejected
severity: high
disposition: implemented
scope: episode
rules: [L030, D003]
blocked_by: []
---

## Problem

`duetto` in C at the audition seed 1000 does not compose on the committed library. The episode
renderer rejects the piece: the directed free tail at bar 11 has no clean two-voice solve, even at a
full-octave follower knot window, and L030 forbids the degraded leader-aware organum, so the compose
aborts (`src/episode/render_free_tail_voices.py:350`, `_free_tail_pair_voices`). The refusal itself
is right; the defect is upstream, in whatever puts that tail out of reach (the subject draw or the
register seat, as the assertion says).

A second, smaller defect travels with it: the rejected piece never says which library subject it
drew. The abort comes before the `.brief` (`drawn_subject`) and the `.trace` are written, so the
failure cannot be debugged without re-running under a debugger (D003).

## Repro

On master `cfd6d3e3`, and identically on `5a93f623` (before the subject-library repair and before
`e0071b79` / `751a3094`), so it is not caused by any of them:

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key C --seed 1000 --out output\duetto_c1000
```

Stack: `driver.compose` -> `_render_body_stages` -> `driver_pipeline._render_episodes` ->
`episode_renderer.render_episode` -> `render_free_tail._render_free_tail` ->
`render_free_tail_voices._free_tail_pair_voices` (assertion at line 350).

## Coverage

Found 2026-09-15 while composing the Step-2 baseline of the subject-library repair
(`d:\downloads\serenda\subject_library_repair_handoff.md`). The next seed, 1001, fails differently
(#0378), so no duetto in C at the convention seeds composes on the committed 1-bar frame. Other keys and
seeds are unmeasured.

Two more seats of the same class surfaced on 2026-09-15 while re-sweeping the 1-bar library (each library
change reshuffles which row a seed draws, so which seeds fail moves with it; the draw was computed from the
manifest and verified against a composed `.brief`):

- invention C/1000 on the density-neutral re-sweep (never promoted): the directed free tail at bar 17,
  same assertion as above, on `subject_C_43_117` -- four crotchets. That subject class is now refused at
  composition (at least six notes, two note values before the close; `gesture_legal`, `a6809cce`).
- duetto C/1002 on the library promoted after that rule: `Episode bar 7 (rep 0): no rhythm transform yields
  a clean two-voice texture` (the repetition render, not the free tail) on grail `prize_C_91_18`, an
  eleven-note subject (eight 16ths, a crotchet, a 16th, a dotted 8th) that is legal under every subject
  rule. The same seed composed on the previous library's `prize_C_3_04`. Operator ruled: promote anyway and
  record it here.

**The refusal follows the row, not the key (2026-09-15, survey tranche D, on `5bf772b7`).** The library draw
ignores the key: seed 1000 drew `prize_C_67_16` in G, D and F alike. **duetto G/1002** fails with the same
message as C/1002, `Episode bar 7 (rep 0): no rhythm transform yields a clean two-voice texture`. That makes
it the same row at the same seed in another key, not an independent case. **duetto G/1000** failed the same
way on the library before `5bf772b7`, and composes error-clean on it. G/1001, D/1000 and F/1000 compose
error-clean too.

## Impact

The duetto cannot be auditioned at the runbook's seed convention, and the repair's composed-piece A/B
has no duetto baseline. The duetto is the one genre that draws the grail rung.

## Fix sketch

Analysis first, no knob: (1) make a rejected piece name its drawn subject (log the stem before the
body stages, or write the `.brief` before rendering) so the failure is self-describing; (2) with the
stem known, determine whether the infeasibility is the subject (its register or head against the
episode's follower band) or the episode plan for any subject at this seat, by re-composing with the
same row pinned (`--subject <stem>`) and a different row at the same seed.

## Analysis 2026-09-15

**Verdict.** (1) is done in worktree `s/f0377-duetto-free-tail`: a rejected compose now names its
draw. (2) The failure set moved with the library. On `5bf772b7` it is one row, `prize_C_91_18`,
and the refusal belongs to that SUBJECT, not to the seed's episode plan. The free-tail refusal this
finding was filed on no longer reproduces at C/1000. WHICH property of the subject no episode path
can realise is not established, and every fix changes notes, so the direction needs a ruling.

### (1) Self-describing rejection -- implemented, commit pending operator approval

- `driver.compose` writes `<stem>.brief` (resolved brief + `drawn_subject`) itself
  (`driver_outputs._write_brief`), directly after the subject draw -- before planning and the body
  can refuse the piece -- and again after the body with the pair that PLAYED (the weave may
  substitute). The three callers that dumped it after compose returned (`tools/compose_run.py`,
  `tools/allgenres_survey.py`, `src/publisher/publish.py`) no longer do.
- The serialiser moved, content unchanged, from `src/publisher/brief_dump.py` to
  `src/brief/brief_dump.py`: the driver may not import the publisher, which imports the engine (A009).
- Test: `tests/compose_brief_output_test.py::check_a_compose_the_body_refuses_still_names_its_drawn_subject`
  composes through an imitative model whose body refuses; the `.brief` must exist, name the seed's
  draw (re-drawn through the same resolver and model), and no `.note` may exist. It fails on the old
  code, which left no `.brief`.
- Docs brought along: runbook S1 and S6, `src/brief/_readme.md`, `src/publisher/_readme.md`, the
  `playability_schema_loader` comment, #0378's "aborts before the `.brief`".
- Seen on the composes below: every `.brief` names the row predicted from the manifest, and each
  refused seed leaves its `.brief` and no `.note`.
- Not covered here: a refused compose still wrote no `.trace` (see "What is left", item 1) -- covered
  since, in "Task 1" below.

### (2) The failure set on 5bf772b7

The duetto draws from the major grail pool of `4-4_1bar_bar_2v`: 32 rows, row = `pool[seed % 32]`
(every row is answer-clean, so the walk never moves), and C and G draw the same row. The draws were
predicted from the manifest, then composed:

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key C --seed 1000 --seed 1001 --seed 1002 --out output\f0377\establish_C --no-annotate --no-pdf --mechanical
```

(and the same with `--home-key G`; `--no-annotate` keeps #0378's writer out of the way)

| key/seed | row | result |
|---|---|---|
| C/1000 | `prize_C_67_16` | composes: 48 bars, 0 errors, 0 warnings |
| C/1001 | `prize_C_16_17` | composes: 51 bars, 0 errors, 1 warning |
| C/1002 | `prize_C_91_18` | REJECTED: `Episode bar 7 (rep 0): no rhythm transform yields a clean two-voice texture` |
| G/1000 | `prize_C_67_16` | composes: 48 bars, 0 errors, 1 warning |
| G/1001 | `prize_C_16_17` | composes: 51 bars, 0 errors, 2 warnings |
| G/1002 | `prize_C_91_18` | REJECTED: the same, bar 7 rep 0 |

The free-tail refusal at bar 11 this finding was filed on was on the joint library at `cfd6d3e3`,
where C/1000 drew `prize_C_6_97` (recomputed from that commit's manifest; 1001 drew
`prize_C_468_99`, 1002 `prize_C_467_100` -- one contrary-motion family, the subject rising to pl +10
against a countersubject falling to pl -13). None of those rows is in the library now, so that
refusal cannot be reproduced at these seeds, and its cause was never attributed.

### Subject or plan: the subject

Two composes, each predicted before it ran:

- S1, C/1000 with `--subject prize_C_91_18`: predicted REJECTED at bar 7 rep 0; it was.
- S2, C/1002 with `--subject prize_C_67_16`: predicted to compose clean; 49 bars, 0 errors, 0 warnings.

With G/1002 refusing identically (the same row a fifth higher, seated afresh), the refusal follows the
row across two seeds and two keys, and the seed-1002 plan admits another row. On the previous library
C/1002 also composed, on `prize_C_3_04`.

### Where in the plan, and what is known of why

- Bar 7 is the SECOND episode (gap index 1) of every duetto plan at these seeds (`L2 Episode bars
  7-8`). The duetto's device schedule makes odd gaps Device E compound episodes (implied polyphony,
  no exchange, top voice leads -- `episode_planner_build._exchange_and_compound`), and gap 1 takes the
  skeleton source `kadenz` (`_SKELETON_CYCLE[1]`, `episode_planner_skeleton._select_skeleton`).
- A DCP row's zones come from `counterpoint.pair_export.subject_zones` (head = `kopfmotiv_notes`,
  fortspinnung to ~70%). A 6- or 7-note row's kadenz zone holds one or two notes. `prize_C_91_18` has
  11 notes (head 4, fortspinnung to 8), so its kadenz skeleton is notes 8-10: pl 0, 7, 7 -- degree 5
  three times: a crotchet, an octave leap onto a 16th, the same pitch re-struck as a dotted 8th --
  over countersubject durations 1/2 + 1/8.
- Rep 0 of that episode tried, in order (`render_repetition._render_repetition`): the compound
  two-band carrier, the plain certified arpeggio, then the joint transform loop. All three declined
  and the loop threw. The joint path's leader is a cantus that may never repeat a pitch on an attack
  (`solver_pair`; the solo solve's HC1 in `solver_constraints_hard`), and this skeleton pins a
  re-struck pitch on adjacent knots.
- That is NOT shown to be the cause. Measured over the committed manifest: 213 of 500 rows carry a
  viable skeleton zone (two or more subject notes and two or more countersubject notes) whose leader
  line repeats a pitch -- among them `prize_C_16_17` (kopfmotiv pl 0, 0, 2, 2), which composes. A
  repeat alone does not refuse a piece. Which of the three paths declines this rep, and on what, is
  recorded nowhere: the refusal says only "leader solo infeasible, or joint failed at every window".

### What is left

1. **D003 gap in the refusal itself** (proposed as its own finding). `_reject_infeasible_rep` and the
   free-tail assert do not say why each path declined (compound carrier, plain arpeggio, per
   transform leader-solo versus joint, the pinned knots), and a refused compose writes no `.trace`,
   though its buffer holds the plan and every episode decision. Without that, the property cannot be
   named without a debugger. It changes no notes.
2. **The discriminating measurement, before any fix.** Six more major grails carry a repeated-pitch
   kadenz zone that gap 1 selects: `prize_C_19_02` [5,5], `prize_C_12_15` [3,3,5], `prize_C_25_32`
   [-2,-2], `prize_C_57_45` [-4,3,3], `prize_C_99_49` [5,5], `prize_C_22_56` [3,3,3] -- drawn at
   seeds 1025, 1031, 1009, 1015, 1016, 1018. Whether they refuse at bar 7 separates "a re-struck
   pitch in a compound-episode kadenz skeleton" from "the octave leap into it" from something else.
3. **Ear gate: the direction of the fix.** Every candidate changes notes:
   - (a) the episode plan: skeleton viability (`_zone_viable`) refuses a zone the episode cannot
     realise, so `_select_skeleton` moves on to the next source -- changes only pieces whose subject
     carries that zone, at those episodes; its reach depends on the property item 2 names ("any
     repeat" would be 213 rows, too broad);
   - (b) skeleton extraction folds a re-struck pitch into one structural note (a re-strike is rhythm,
     not structure) -- changes every episode built on such a zone, up to 213 rows;
   - (c) subject gating at the sweep or the draw ("episode-developable") -- re-indexes the pool, so
     potentially every duetto and invention seed draws a different row; the subject-library session
     owns it.
   Recommended order: item 1, then item 2, then (a) scoped to the property item 2 names.

## Diagnostics and the discriminating measurement 2026-09-15 (evening)

Operator ruling 2026-09-15: diagnostics first, then the six-seed measurement, no generation fix.

### Prediction for the no-notes-change confirmation (written before composing)

The diagnostics only count and record: the solver's veto census never feeds a veto, cost or choice;
the three restructured branches (the pair solve's spacing / unison / crossing arms split into three
`if`s, the arpeggio's in-context gate walk moved into `_refusing_gate`, the exchange's "already
tried" flag read off the decline list) keep their evaluation order and short-circuits. Predicted:

- branch duetto C/1000 (`--no-annotate --no-pdf --mechanical`) against the same compose on this
  branch before Task 1 (`output\f0377\establish_C`, base `5bf772b7` plus the `.brief` change):
  `.note` and `.mid` byte-identical;
- branch against master: the same row is drawn (`eafbbbed` adds `invertible: true` to the duetto,
  which names the invertible frame the duetto already reads), and C/1000's only cadence is the
  retrieved final with no suspension (`L2 Cadence bar 48 C PAC [final s5 None ...]`), so #0361's
  cadence tie never fires; #0378 moves artefact labels only. `.note` and `.mid` identical. The one
  channel that could still differ is `aa7a5787`'s change to the shared `tie_suspensions`, which now
  keeps every field of a held note (it rebuilt the note from five fields before): a suspension tied
  inside an entry or the exordium whose held note carries a field the rebuild dropped would read
  differently. The `.brief` differs by construction (`invertible`, and `ff98a95f` drops
  `bass_idiom`).

### Prediction for the discriminating measurement (written before composing)

The draws were re-derived from the committed manifest (`4-4_1bar_bar_2v/subject_prizes.yaml`) by
transcribing the source rules, not by calling the draw: the pool is `subjects` filtered to major and
to the grail predicate (`subject_source_dcp_select._meets_intricacy`: invertible at 10 and 12, a
stretto, a mirror stretto) in manifest order, 32 rows, every one `answer_clean`, so the
answer-clean walk never moves and the row is `pool[seed % 32]`; the zones are
`pair_export.subject_zones(n, head_notes=kopfmotiv_notes)` (as `subject_dcp_render.pair_from_survivor`
rebuilds them); a zone is viable with two or more subject notes and two or more overlapping
countersubject notes (`episode_planner_zone._zone_viable`); gap 1 takes `_SKELETON_CYCLE[1]`
(`kadenz`) when viable. The seeds 1000-1002 reproduce the table above, which checks the transcription.

| seed | row | notes | gap-1 skeleton (subject pl rebased; durations) | adjacent re-strike | octave leap into it |
|---|---|---|---|---|---|
| 1002 (control) | `prize_C_91_18` | 8-10 | kadenz 0 7 7; 1/4 1/16 3/16 | yes | yes |
| 1009 | `prize_C_25_32` | 5-6 | kadenz 0 0; 1/16 1/4 | yes | no |
| 1015 | `prize_C_57_45` | 7-9 | kadenz 0 7 7; 1/16 1/8 1/8 | yes | yes |
| 1016 | `prize_C_99_49` | 6-7 | kadenz 0 0; 1/16 1/4 | yes | no |
| 1018 | `prize_C_22_56` | 7-9 | kadenz 0 0 0; 1/16 1/16 1/4 | yes (twice) | no |
| 1025 | `prize_C_19_02` | 5-6 | kadenz 0 0; 1/8 1/8 | yes | no |
| 1031 | `prize_C_12_15` | 7-9 | kadenz 0 0 2; 1/16 1/16 1/4 | yes | no |

(For contrast: C/1000 `prize_C_67_16` has no viable kadenz and takes `inverted_kopfmotiv` 0 -1 -2 0;
C/1001 `prize_C_16_17` takes kadenz 0 2. Neither re-strikes at gap 1, so neither was evidence against
(i): the 213-row count mixed every viable zone, most of them never a gap-1 compound episode.)

Gap 1 is a Device E compound episode (odd gap), so a rep there tries the compound carrier, the plain
arpeggio, then the transform loop; a carrier that seats never pins the skeleton on the solver.
Predictions, composing `--genre duetto --home-key C` at the seven seeds in one batch:

- (i) a re-struck pitch on adjacent knots refuses: all seven refuse at gap 1 (bar 7 on the C/1000-1002
  plans; each bar is read from its trace), and each transform's decline empties at the RE-STRUCK knot
  on the re-strike veto (`repeat` in the leader solo solve, `leader_repeat` in the joint solve) --
  except under a transform that puts grid positions between the two knots, whose decline must then
  name something else or whose rep must solve.
- (ii) the octave leap into the re-strike refuses: 1002 and 1015 refuse at gap 1, the veto sitting
  at the leap or the re-strike after it; 1009, 1016, 1018, 1025, 1031 pass gap 1.
- (iii) neither: any other refuse/compose pattern, or a refusal whose declines do not empty at the
  re-strike. A result matching no hypothesis is a surprise and stops the measurement.

### Task 1 -- episode refusals are self-describing (implemented, no notes change)

Item 1 of "What is left" above; item 2 is the measurement below. Uncommitted in this worktree, commit
pending operator approval.

- **The solver names where it emptied.** `solver_path._find_path` / `solve_episode_voice` and
  `solver_pair.solve_episode_pair` take `infeasible_out: list[SolveDeath] | None`. On a None they
  append one `SolveDeath` (`episode/solver_infeasibility.py`) for the column that kept no state: its
  onset and beat, the surviving state count, each voice's candidate pitch levels there and what the
  surviving states sounded, and a per-column census of the hard vetoes (solo: `leap_beyond_octave`,
  `repeat`, `suspension_resolution`, `spacing`, `parallel_perfect`, `similar_leap_to_perfect`,
  `cadence_dissonance`; pair: `spacing`, `unison`, `crossing`, `leader_repeat`, `follower_repeat` and
  the same four). A transition counts against the first veto that fires. The pair solve's dead
  `debug_label` stderr print is replaced by it. The `CounterpointSolver` port carries the parameter.
- **Each path records its decline** (`episode/render_refusal.py`): `_certified_arpeggio_output`
  returns a `CarrierDecline` instead of None (candidate count; every refusing gate with its count --
  each `seat_faults` kind, via `counterpoint.episode_exchange.rank_seated_refusing`, and the
  in-context gates of `_refusing_gate`; or "not spellable in the frame key"); the certified exchange
  records that it declined (untallied); per transform pair the loop records a leader solo decline
  (knots + the strict solve's death) or a joint decline (both voices' knots + one line per soft-knot
  window). `reject_infeasible_rep` and the free-tail assert append them, in the order tried, under
  "Why each path declined, in the order tried:".
- **A refused compose writes its `.trace`** (`src/driver_refusal.py`, `@writes_trace_on_refusal` on
  `driver.compose`): the compose's own tracer is written where the run would have written it, closed by
  `Refused: <ExceptionType>` and the message (one indented line per line), and the exception re-raised
  unchanged. The seam choice: the refusal API signals only by raising (L030 asserts at source, the
  planner and writers assert their preconditions), so acting on it needs a catch; no structural route
  exists (a return-value refusal contradicts L030; an incremental trace flush still loses the refusal
  text and does IO per line). The one `try` is justified on its line (L001) and re-raises. It wraps the
  entry point rather than sitting inside `compose` (already over the function cap, not grown: 34
  counted statements, the decorator replacing the `def` in the count) and covers every caller (CLI
  batch, publish, survey). A compose that raises before starting its own tracer writes nothing: the
  process tracer is then the previous run's, detected by identity. The block is appended to the
  written file, so it closes the document in the device models' tree mode too.
- **Confirmation, predicted above, both held.** Branch duetto C/1000 against the pre-Task-1 compose on
  this branch: `.note`, `.mid`, `.trace`, `.brief` byte-identical. Branch against the main checkout at
  `1d5d4fbf`: `.note` and `.mid` byte-identical, `.trace` identical, `.brief` differs only by
  `bass_idiom` (dropped on master) and `invertible: true` (added). Wall time 6 s on both.
- **Tests** (targeted, gate only): `tests/episode_solver_infeasibility_test.py` (3: a solo re-strike
  names `repeat`, a feasible solve appends nothing, a pair leader re-strike names `leader_repeat` with
  both voices); `tests/episode_infeasible_fallback_test.py` (+3: the free tail names its knots and every
  window; a rep on a V/V slot the arpeggio cannot spell names the arpeggio and every transform's
  decline; a solver reporting a death through `infeasible_out` has it named per transform);
  `tests/compose_brief_output_test.py` (+2: a compose refused in the body leaves both `.brief` and a
  `.trace` holding the draw, the plan and the closing `Refused:` block; a compose refused before its
  tracer starts writes no trace, the must-reject fixture for the identity guard). 171 targeted checks
  pass across 15 test files (these three plus the solver, renderer, seam, exchange, port and
  publisher-bundle tests). lawcheck `--new-only`: clean. M008
  counted directly: `render_certified_arpeggio.py` 80 (cap 80), `render_repetition_solve.py` 78,
  `render_refusal.py` 51, `driver_refusal.py` 21, `solver_infeasibility.py` 14.
- Docs: runbook S1, `docs/Tier4_Specs/tracer.md` (and its stale `{genre}_{key}` file name),
  `docs/Tier4_Specs/episode_solver.md` S6.1, `src/episode/_readme.md`, #0378's abort sentence.

### Task 2 -- the measurement: a SURPRISE, stopped and written up

One batch, seven seeds (`output\f0377_task2\C`, `--no-annotate --no-pdf --mechanical`):

| seed | row | result | refusing rep (gap) | carriers on that rep | every transform's decline |
|---|---|---|---|---|---|
| 1002 | `prize_C_91_18` | REJECTED | bar 7 rep 0 (gap 1) | compound: seat range 4, seat masked_resolution 3, unison 3, crossing 1; arpeggio: range 4, unison 3, crossing 1 | original/original x2: leader solo, `repeat` at bar 7 beat 2.25 |
| 1009 | `prize_C_25_32` | REJECTED | bar 20 rep 2 (gap 5) | compound: masked_resolution 4, rep-seam parallel 4; arpeggio: rep-seam parallel 8 | diminish_two, original: leader solo, `repeat` at bar 20 beat 1.25 |
| 1015 | `prize_C_57_45` | composes, 52 bars, 0 errors, 8 warnings | -- | -- | -- |
| 1016 | `prize_C_99_49` | REJECTED | bar 44 rep 3 (gap 13) | compound: unison 5, cross-rep fault 3; arpeggio: rep-seam parallel 6, unison 2 | diminish_aggressive, original: leader solo, `repeat` at bar 44 beat 3.25 |
| 1018 | `prize_C_22_56` | REJECTED | bar 32 rep 3 (gap 9) | compound: masked_resolution 6, rep-seam parallel 2; arpeggio: rep-seam parallel 8 | diminish_aggressive, original: leader solo, `repeat` at bar 32 beat 3.25 |
| 1025 | `prize_C_19_02` | composes, 48 bars, 0 errors, 7 warnings | -- | -- | -- |
| 1031 | `prize_C_12_15` | REJECTED | bar 8 rep 3 (gap 1) | compound and arpeggio: unison 7, seat parallel_perfect 1 | diminish_aggressive, original: leader solo, `repeat` at bar 8 beat 3.25 |

Neither prediction held. (i) said all seven refuse at gap 1: 1015 and 1025 compose, and four refusals
fall at later reps or later episodes. (ii) said 1015 refuses and the four without an octave leap pass:
the reverse. That is a surprise under the method, so the measurement stops here.

**What the diagnostics establish (all five refusals, and the control):**

- The domain that empties is the **strict leader solo solve**, at the **second of two adjacent knots on
  one pitch**, on the `repeat` veto (a solo line admits no re-strike: the suspension licence needs a
  neighbour), with one surviving state, for **both** transform pairs tried. The joint solve is never
  reached. The octave leap is irrelevant: four refusals have none, and 1015, which has one, composes.
- Every refusing rep sits in a **kadenz compound episode**: gaps 1, 5, 9 and 13 are the odd gaps whose
  skeleton cycle position is `kadenz`.
- A refusal needs **both certified carriers to decline on the same rep**, and they decline for
  varied gate reasons (seat range, masked_resolution, unison, crossing, rep-seam parallel, cross-rep
  fault, parallel_perfect) -- no single carrier property. That is why a refusal falls at rep 2 or 3,
  or at the third or fourth kadenz episode: the earlier reps of the same skeleton were carried.

**The property that separates the seeds -- a hypothesis (iv), fitted after the fact, not yet
confirmed:** the re-strike sits on a SIXTEENTH. Every diminish transform leaves a note shorter than
its `min_input_duration` (1/8 for `diminish_one/two/aggressive`, 1/4 for `diminish_dotted`;
`rhythm_transforms.yaml`) unsubdivided, and a transform places knots only on each note's first
sub-note (`apply_transform`), so two equal pitches whose first note is a sixteenth stay on ADJACENT
grid positions under every transform pair (the scheduled one, then original/original). A re-strike
on an eighth or longer can be separated by a transform that subdivides that note, putting a free
position between the knots (a neighbour note, not a re-strike). Over the duetto's major grail pool
the gap-used skeletons re-strike in nine rows; the five on a sixteenth are exactly the five refusing
seeds (91_18, 12_15, 25_32, 99_49, 22_56), and the four on an eighth or a crotchet (19_02 at 1025,
57_45 at 1015, 16_17 at 1001, 36_31 unmeasured) are the ones that compose. NOT observed: whether
1015's and 1025's kadenz reps were carried or reached the loop with a separating transform -- a
successful compose traces neither.

**Proposed fix direction, scoped to (iv), not implemented (it changes notes; ear-gated):**

1. First confirm (iv) without changing notes: trace, for every episode rep, which path realised it
   (the compound carrier, the plain arpeggio, or transform X), then recompose 1015 and 1025 once each.
   (iv) predicts their kadenz reps are either carried or realised under a transform that subdivides
   the re-struck note.
2. Then (a), the episode plan: a skeleton whose subject line re-strikes a pitch on a note shorter than
   the smallest diminish `min_input_duration` is not viable for a rep that can reach the strict
   leader solve, so `_select_skeleton` moves to the next source. Reach over the 500 listed rows: 126
   carry such a re-strike in a compound-episode skeleton and 38 in an exchange-episode skeleton (213
   re-strike at all; 74 only on longer notes and are left alone); in the duetto's major grail pool, 5
   of 32. It changes every episode built on such a skeleton, including reps the carriers realise
   today. The alternative (b), folding a re-struck sixteenth into its predecessor at extraction (a
   re-strike is rhythm, not structure), touches the same rows and keeps the skeleton source.

## Step 1 (2026-09-16): (iv) sharpened from source, and the diagnostics to confirm it

### (v), read off the code before any run -- duration alone is NOT the property

(iv) says "the re-strike sits on a sixteenth". Reading the three functions it rests on, that is
necessary but not sufficient, and the missing half is the note's INDEX:

- `rhythm_transform_subdivide._subdivide_note` returns ONE unsubdivided knot (`[duration], [True]`)
  in TWO cases: `duration < min_input_duration`, **and** `n <= 1`, where `n` is
  `transform.subdivisions[i]` for the note's index `i` in the fragment.
- `render_knots_build._build_knots` appends a knot only where `grid.knot_mask` is True, consuming
  one skeleton degree each, so the non-first sub-notes of a subdivided note are solver-FREE.
- `render_repetition_frame._build_rep_slice` fixes `transform_pairs` as (the scheduled pair, then
  `original`/`original`), and `original` is type `original` -- `_apply_original` makes EVERY
  position a knot and subdivides nothing. So the second pair can never separate anything, which is
  why every decline in the Task-2 table ends on `original/original`.

**(v): two adjacent same-pitch skeleton notes at indices i, i+1 are separated only when the
SCHEDULED LEADER transform satisfies `subdivisions[i] >= 2` AND `dur_i >= min_input_duration`.**
From `rhythm_transforms.yaml` that makes index 0 reachable only by `diminish_two` [2,1,2,...] and
`diminish_aggressive` [2,2,2,...]; index 1 only by `diminish_one` [1,2,1,...] and
`diminish_aggressive` (`diminish_dotted` also has subdivisions[1]=2 but needs a 1/4); index 2 by
`diminish_two` and `diminish_aggressive`.

(v) reproduces all seven recorded outcomes, and unlike (iv) it also explains why the refusals fall
at DIFFERENT reps -- `transform_schedule[r]` is built per rep by `_build_transform_schedule`, so the
same subject is separable at one rep and not at another:

| seed | first of the re-struck pair | separable by | observed |
|---|---|---|---|
| 1002 | index 1, 1/16 | nothing | REJECTED |
| 1009 | index 0, 1/16 | nothing | REJECTED |
| 1015 | index 1, 1/8 | `diminish_one`, `diminish_aggressive` | composes |
| 1016 | index 0, 1/16 | nothing | REJECTED |
| 1018 | index 0, 1/16 | nothing | REJECTED |
| 1025 | index 0, 1/8 | `diminish_two`, `diminish_aggressive` | composes |
| 1031 | index 0, 1/16 | nothing | REJECTED |

### The diagnostics (no notes change), built

`render_repetition._realised` records, for every rep that IS realised, the bar, the rep index, the
episode's SKELETON SOURCE (the `L2 Episode` plan line carries only bars and keys), how many of the
skeleton's notes this rep's fragment used, and the path that seated it -- the certified exchange
(scheduled or D3), the compound carrier, the plain arpeggio, or `transform <leader>/<follower>`.
The winning transform pair is carried on `_LoopWin.transform_name`, a defaulted field stamped at the
two break sites in `_transform_iteration` (the joint win by keyword, the pedal win via
`dataclasses.replace`). It wraps the RETURN VALUE rather than tracing beside each return because
`_render_repetition` already sits at the M008 function cap; a wrapped return replaces a statement
and adds none, and nothing is added to `render_certified_arpeggio.py`, which is AT the module cap.

### Predictions, written before the confirming composes

- P0 **no notes change.** Every `.note` and `.mid` composed on this branch is byte-identical to the
  same compose on master; 1002's refusal message is unchanged. The diff adds trace lines and one
  defaulted field, and `_realised` returns its input untouched. A single differing byte is a hard
  stop, not a tuning.
- P1 in 1015's trace, every gap-1 kadenz rep whose fragment REACHES the re-struck pair is realised
  either by a certified path, or by a transform whose leader is `diminish_one` or
  `diminish_aggressive` -- never `original/original`, never `diminish_two`, never `diminish_dotted`.
- P2 in 1025's trace, the same, with `diminish_two` or `diminish_aggressive` as the only admissible
  transforms (index 0), never `original/original` and never `diminish_one`.
- P3 the control 1002 still refuses at bar 7 rep 0 with the same declines, and its trace now names
  the paths that realised its EARLIER reps.
- P4 **the falsifier.** A gap-1 kadenz rep that reaches the re-struck pair and is realised under
  `original/original`, or under a transform that does not subdivide the first note of that pair,
  REFUTES (v): the separation would then come from somewhere this reading has not found (the
  extended-grid tail knot, the `_octave_shift_if_needed` seat, or the follower resample). That is a
  hard stop and the fix direction below must not be built on (v) until it is explained.
- P5 a rep whose `fragmentation_schedule[r]` truncates the fragment BEFORE the re-struck pair is not
  evidence either way -- there is no adjacent same-pitch pair to separate. The record carries the
  fragment length so those reps are excluded rather than silently counted as confirmations.

### Step 1 RESULT (2026-09-16): P0 and P3 held, P1 and P2 held VACUOUSLY, (v) is UNTESTED

Three composes, `--genre duetto --home-key C --seed 1015 --seed 1025 --seed 1002 --no-annotate
--no-pdf --mechanical`, branch against the same composes on master content.

- **P0 held.** `duetto_C_1015` and `duetto_C_1025`, both `.note` and `.mid`, are byte-identical
  (md5) between branch and master. The summary rows match too (1015: 52 bars, 946 notes, 0 errors,
  8 warnings; 1025: 48, 779, 0, 7). No note changed.
- **P3 held.** 1002 still refuses at bar 7 rep 0 with the same declines, and its trace now names the
  8 reps realised before it.
- M008, measured directly and differenced against master by one counter: `render_repetition.py`
  45 -> 48 (the helper), `_render_repetition` 30 -> 30 UNCHANGED (the wrapped returns add no
  statement); `render_repetition_solve.py` 93 -> 94 (the field), every function unchanged;
  `render_certified_arpeggio.py` untouched at the cap. lawcheck exits 0.

**P1 and P2 held only through their "certified path" disjunct, which makes them worthless as a
test.** Of 162 realised reps (1015: 80, 1025: 74, 1002: 8 before refusing), **exactly two reached
the transform loop** -- both in 1025, both on NON-kadenz skeletons (bar 23 rep 3
`inverted_kopfmotiv`, bar 38 rep 3 `kopfmotiv`), both under `diminish_aggressive/diminish_aggressive`.
Every kadenz rep of both composing seeds was realised by the COMPOUND CARRIER: 16 in 1015 (bars 7,
8, 19, 20, 31, 32, 43, 44 -- gaps 1, 5, 9, 13) and 32 in 1025 (bars 7, 8, 19, 20, 31, 32, 45, 46).
(v) describes what happens AFTER both carriers decline; this run never reached that state at a
kadenz rep, so it confirms nothing about (v), and P4 could not have fired. **The predictions were
malformed**: a disjunct the carriers satisfy for free cannot fail. That is the same defect as
#0389's P5, written the same day -- a prediction must be able to come out false.

**What the run DOES establish, and it redirects this finding.** 1015 and 1025 do not compose
because their re-strike is separable. They compose because the compound carrier seats every kadenz
rep, so the re-strike is never put to the solver. The re-strike decides nothing until BOTH carriers
decline. 1002's trace shows that state exactly: compound carrier declined (8 candidate pairs; seat
range 4, seat masked_resolution 3, voice unison 3, voice crossing 1), plain arpeggio declined (8
pairs; seat range 4, unison 3, crossing 1), and only then the loop met the re-strike -- leader knots
pl -7 (deg 5) at bar 7, pl 0 at bar 7 beat 2, pl 0 at bar 7 beat 2.25, the search emptying at beat
2.25 with one surviving state, vetoed by `repeat 1`.

**A fact that undercuts (iv)'s account of the control.** Both of 1002's transform attempts are
`original/original` -- the SCHEDULED pair at that rep is already `original`, which subdivides
nothing at any duration or index. So that refusal is not caused by the re-strike sitting on a
sixteenth; it is caused by the scheduled transform being `original`. The duration property (iv)
named does no work at this rep. Whether the other four refusing seeds also have `original`
scheduled at their refusing rep was the first thing to check next -- and Step 2 below MEASURED it:
they do not. 1002 is the exception; the other four each had a genuine diminish scheduled, which ran
and still could not separate the pair. So the paragraph above applies to 1002 alone.

**Consequence for the proposed fix (a).** Refusing a re-striking zone at `_select_skeleton` would
rewrite every episode built on such a skeleton. These two seeds alone carry 48 kadenz reps that the
compound carrier realises today on skeletons that DO re-strike. (a) would change all 48 to chase
five refusals. The over-broad reach was flagged as a risk above; it is now measured, and it argues
for scoping any fix to the state where both carriers have declined -- not to the skeleton, and not
to the subject draw.

**Stopped here, no fix designed.** The confirming run was uninformative about the hypothesis it was
built to test, which is a stop under the way of working, not a licence to iterate. The diagnostics
land because they change no notes and they are what made all of the above readable.

### Step 2 (2026-09-16): the four other refusers measured -- (v) CONFIRMED where it applies

`--genre duetto --home-key C --seed 1009 --seed 1016 --seed 1018 --seed 1031`, same flags,
`output\f0377_step2\refusers`. All four refuse at exactly the bar and rep the Task-2 table recorded
(1009 bar 20 rep 2, 1016 bar 44 rep 3, 1018 bar 32 rep 3, 1031 bar 8 rep 3): an exact reproduction.

**1002 is the exception, not the rule.** Four of the five refusers had a genuine diminish SCHEDULED
at the refusing rep, and it ran:

| seed | refusing rep | first pair tried | second | the equal knots, from the trace |
|---|---|---|---|---|
| 1009 | bar 20 rep 2 | `diminish_two/diminish_two` | `original/original` | pl 0 at bar 20, pl 0 at beat 1.25 |
| 1016 | bar 44 rep 3 | `diminish_aggressive/diminish_aggressive` | `original/original` | pl 0 at bar 44 beat 3, pl 0 at 3.25 |
| 1018 | bar 32 rep 3 | `diminish_aggressive/diminish_aggressive` | `original/original` | pl 0 at bar 32 beat 3, 3.25 and 3.5 |
| 1031 | bar 8 rep 3 | `diminish_aggressive/diminish_aggressive` | `original/original` | pl 0 at bar 8 beat 3, pl 0 at 3.25 |

Every pair is a SIXTEENTH apart (beat X to beat X.25), and every search empties on the SECOND of
them with one surviving state, `vetoed by repeat 1`.

**The diminish ran and could not touch the sixteenth -- observed in the grid, not inferred.** 1016
shows it outright: under `diminish_aggressive` its third knot sits at bar 44 beat 3.75, under
`original/original` at beat 3.5. The transform DID subdivide the following quarter (1/4 >= 1/8)
while leaving the re-struck sixteenth alone. That is (v) exactly: `subdivisions[i] >= 2` held and
`dur_i >= min_input_duration` did not. **(v) is confirmed as the account of the LAST step** -- why
nothing rescues a rep that reaches the loop with a re-struck sixteenth. It stays untested for a
re-strike on an EIGHTH, which 1015 and 1025 never put to the loop.

**But the TRIGGER is the carriers, and it has nothing to do with the subject's re-strike.** Both
carriers declined at every refusing rep, on varied and unrelated gates (8 candidate pairs each):

- 1009: compound seat masked_resolution 4 + parallel into a rep seam 4; arpeggio rep-seam parallel 8
- 1016: compound voice unison 5 + new cross-rep fault 3; arpeggio rep-seam parallel 6 + unison 2
- 1018: compound seat masked_resolution 6 + rep-seam parallel 2; arpeggio rep-seam parallel 8
- 1031: compound voice unison 7 + seat parallel_perfect 1; arpeggio the same

And the SAME skeleton carrying the SAME re-strike is realised at nearly every other rep: 1016's
kadenz reps at bars 7, 8, 19, 20, 31, 32, 43 and 44 rep 2 are all seated by the compound carrier,
and it refuses only at bar 44 rep 3; 1031 carries bars 7 and 8 rep 2 and refuses at rep 3; 1009
carries bars 7, 8 and 19 and refuses at bar 20 rep 2.

**Conclusion, which settles the fix direction.** The re-strike is a NECESSARY condition for these
refusals and nowhere near a sufficient one: it is present in every kadenz rep of these subjects and
refuses roughly one rep in ten to sixteen. What selects the refusing rep is the carriers' own gates
-- unison, masked_resolution, rep-seam parallel, cross-rep fault, parallel_perfect -- which are
register and context, not the subject. Fix (a), refusing the zone at `_select_skeleton`, would
therefore rewrite every kadenz rep of 126 rows to prevent a fault that materialises in about one rep
in a dozen. On this evidence the durable fix belongs at the last step, where the loop meets an
unseparable re-strike; and since NO transform in `rhythm_transforms.yaml` can separate a sixteenth,
the candidates are (b) folding a re-struck sixteenth into its predecessor at skeleton extraction --
which touches the skeleton only where the re-strike is -- or admitting a neighbour at that knot
under the solo solve's suspension licence. Both change notes, both are ear-gated, neither is
designed here.

**Not measured, for the next session:** whether a re-strike on an EIGHTH is ever actually put to the
loop, and what makes the carriers decline at one rep and not at its siblings -- that, not the
subject, is what picks the refusing rep.

## Step 3 (2026-09-16): the duplicate entry answered, and the reach of the three fixes

Operator ruling 2026-09-15 stands: confirm the cause, no generation fix. Steps 1 and 2 landed the
path-realised trace (`93be9b3d`) and the five-refuser measurement (`739a8987`). This step answers
the duplicate-entry question the #0377 integration raised, fixes it, and prices the three candidate
fixes on paper. **Nothing in the generation changed.**

### The duplicated refusal line: TWO ATTEMPTS SHARING A LABEL, not one entry written twice

Read from source, then confirmed on the control compose. `_build_rep_slice` fixes
`transform_pairs` as exactly two -- the pair the planner SCHEDULED for this rep, then
`original`/`original` (`render_repetition_frame.py`) -- and `_run_transform_loop` runs
`_transform_iteration` once per pair, appending each decline. At 1002's refusing rep the SCHEDULED
pair is already `original`/`original`, so the two pairs are the SAME pair: both attempts genuinely
ran, both genuinely declined, and they carried identical labels, identical knots and identical veto
text. Nothing was appended twice.

The second attempt is not dead code either, so it is not deduplicated: `_leader_line` mutates the
Rule-of-Three `figure_history` accumulator, so a second run of the same pair is not guaranteed to
decide the same way. Removing it would be a generation change, and this step makes none.

Fixed as diagnostics only: each attempt now names its POSITION in the back-off
(`render_refusal.transform_attempt_label`, over `_ATTEMPT_POSITIONS = ("scheduled", "back-off")`),
so the refusal reads `transform original/original (scheduled): ...` then `transform
original/original (back-off): ...`. The position also carries the fact that mattered at this rep --
the schedule was already `original`, which subdivides nothing at any duration or index, so no
diminish ever ran there. The label asserts a third pair must name itself. It sits in
`render_refusal` (the module that turns what each path did into text, 51 -> 55 statements) rather
than in `render_repetition_solve`, which was at 79 of the 80-statement M008 module cap and is left
at 79; `_render_repetition` stays at the 30-statement function cap, unchanged.

**Confirmation, predicted before composing and held exactly.** `--genre duetto --home-key C --seed
1015 --seed 1025 --seed 1002 --no-annotate --no-pdf --mechanical`, branch against the same compose
at this branch's base (`f50ae939`, the main checkout):

- `duetto_C_1015` and `duetto_C_1025`, `.note` and `.mid`: byte-identical (md5). Summaries match
  Step 1 (1015: 52 bars, 946 notes, 0 errors, 8 warnings; 1025: 48, 779, 0, 7).
- 1015's `.trace`: **0** changed lines -- it reaches the transform loop at no rep.
- 1025's `.trace`: exactly **2** changed lines, the two loop-realised reps Step 1 recorded (bar 23
  rep 3 `inverted_kopfmotiv`, bar 38 rep 3 `kopfmotiv`), each gaining ` (scheduled)`.
- 1002 refuses at bar 7 rep 0 with the same knots and the same `repeat 1`; its two decline headings
  now read `(scheduled)` and `(back-off)`.

### (v) closed for the short case: "shorter than an eighth" IS "no transform can separate it"

Measured over all 500 listed rows of `4-4_1bar_bar_2v`, rebuilding each pair with
`pair_from_survivor` and extracting every viable zone with the planner's own `_zone_viable` /
`extract_paired_skeleton`: of every re-strike whose first note is shorter than an eighth, **0** are
separable by any transform in `rhythm_transforms.yaml`. That is not a sample result -- every
diminish carries `min_input_duration` 1/8 or 1/4, so (v)'s second conjunct `dur_i >=
min_input_duration` is unsatisfiable below an eighth, whatever `subdivisions[i]` says. (iv)'s
duration test and (v)'s separability test are therefore the SAME set below an eighth; (v) is the
general statement, and it is what also decides the eighth-or-longer cases, where the note's INDEX
picks the transform (1015 index 1 -> `diminish_one`/`diminish_aggressive`; 1025 index 0 ->
`diminish_two`/`diminish_aggressive`).

The scan reproduces the 213-row count of the earlier measurement, and `pool[seed % 32]` reproduces
all nine recorded draws, so the transcription is checked against known values at two points.

| over the 500 listed rows | rows |
|---|---|
| a viable zone re-strikes at all | 213 |
| ... on a note SHORTER than an eighth (unseparable by any transform) | 136 |
| ... only on an eighth or longer (index decides) | 77 |
| short re-strike by zone: kadenz / kopfmotiv / inverted_kopfmotiv / fortspinnung | 94 / 37 / 37 / 34 |
| kadenz zones that ARE the re-struck pair (2 notes, nothing left if folded) | 32 |

**At the pool level the property is a clean discriminator, and Step 2's conclusion still stands.**
Over the duetto's 32 major grail rows, "a short re-strike in a viable zone" selects exactly
{1002, 1009, 1016, 1018, 1031} -- the five refusers -- with zero false positives among the 27 that
compose. 1015 (1/8) and 1025 (1/8) are correctly spared, and so are 1001 and 1008, whose re-strikes
sit on an eighth and a crotchet. It remains NECESSARY and not sufficient: Step 2 showed the same
subject carries nearly every other rep, and the carriers' own gates pick which rep refuses.

### Reach of the three candidate fixes (measured, not implemented)

Pools: the duetto draws the GRAIL rung (32 major rows, 38 minor); the invention and sinfonia draw
`ordinary`, i.e. the whole mode pool (245 major, 255 minor). Duetto seeds 1000-1031 in one key
cover all 32 major grail rows exactly once.

| | (a) planner skips the zone | (b) extraction folds the note | (c) the veto exempts a subject-pinned re-strike |
|---|---|---|---|
| where it acts | `_select_skeleton` / `extract_all_skeletons` | `extract_paired_skeleton` | the leader's HC1 in `solver_path` + `solver_pair` |
| library rows touched | 136 of 500 (27%) | the same 136 | 0 |
| ... by zone | kadenz 94, kopf 37, inv_kopf 37, fort 34 | the same | -- |
| duetto C seeds 1000-1031 | 5 (1002, 1009, 1016, 1018, 1031) | the same 5 | the same 5 |
| ... of those, composing today | **0** | **0** | **0** |
| duetto minor seeds 1000-1031 | 7 (1003, 1010, 1015, 1018, 1019, 1021, 1031), status unmeasured | the same 7 | only those that refuse |
| invention / sinfonia | 69 of 245 major rows (28%), 67 of 255 minor (26%) -- overwhelmingly pieces that compose today | the same rows, and a deeper change | 0 |
| does a composing piece change notes? | yes, ~1 piece in 4 outside the duetto | yes, ~1 in 4, plus a re-planned rhythm | **no, provably** |

**(a)'s collateral.** The zone is dropped for the WHOLE piece, not the one rep: `extract_all_skeletons`
builds the dict once, so every episode whose cycle position selects that source changes. Worse,
`_select_skeleton` then hands the NEXT source in the cycle, so gap 1 takes `inverted_kopfmotiv` --
which gap 2 also takes. Two consecutive episodes then share a skeleton, defeating the cycle whose
stated purpose is cross-episode variety. And the kadenz zone is the subject's cadential tail, the
one zone carrying its close; (a) removes it from every episode of ~19% of rows to prevent a fault
Step 2 measured at roughly one rep in a dozen.

**(b) cannot be built as stated.** Folding a re-struck short note into its predecessor leaves fewer
than two structural notes in **48 zones over 43 rows**, where `extract_paired_skeleton`'s
`assert len(upper_degrees) >= 2` fires. Among them `prize_C_25_32` (seed 1009), `prize_C_99_49`
(1016) and `prize_C_22_56` (1018) -- **three of the five seeds (b) exists to fix**. It would have to
refuse those zones as well, at which point it IS (a) for them, with (a)'s collateral plus a
re-planned rhythm everywhere else (the note count feeds `_compute_fragmentation_schedule` and
`_build_transform_schedule`, so every rep of every episode on that zone is re-planned).

**(c) is provably confined to pieces that are refused today.** Two facts from source:

1. At a knot the leader's candidate set is exactly `[gp.knot_pl]` (`solver_path.py:279`), and the
   leader is never given a soft last window -- only the follower is passed `knot_soft_last=True`
   (`render_repetition_solve._joint_solve`) -- so every leader knot is hard. When knots i and i+1
   pin the same pitch level, EVERY state arriving at column i+1 carries `pv == knot_pl`, every
   transition is a re-strike, and the column empties. There is no state of the world in which a
   subject-pinned re-strike is vetoed and the solve still lives, so an exemption scoped to
   `previous position is a knot AND this position is a knot AND both pin the same pl` can only fire
   where the solve dies today. A free position is untouched, which is what keeps the anti-stasis
   rule doing its work everywhere else.
2. The back-off's second pair is always `original`/`original`, which knots every skeleton note, so a
   rep whose first pair dies on a pinned re-strike is never rescued by the second. Today such a rep
   is refused unconditionally once both carriers decline.

**What (c) does not address, and must include.** R015: `solver_path.py:406` (and `solver_pair.py:499`)
veto any move after two equal pitch levels that is not a step down. Exempting HC1 alone moves the
death one column later wherever the note after the re-strike is not a step down -- and where the
subject pins THREE equal notes it still refuses: `prize_C_22_56` (seed 1018) has kadenz pitch levels
(0, 0, 0), so the third knot is neither exempt nor a step down. **(c) as stated fixes four of the
five refusers and not the fifth.** It must exempt the resolution rule at a pinned knot too. Second
gap: the exempted pair is then unpriced by the suspension machinery (which normally demands the
repeat prepare a dissonance and resolve down), so the ordinary vertical costs have to carry it.
Third, (c) leaves the TRIGGER alone -- the carriers still pick which rep falls through -- which is
the correct division of labour, not an omission: the carriers are the preference layer, the solve is
the legality layer, and the re-strike is a disagreement inside the legality layer.

### Recommendation: (c), scoped to a skeleton-pinned re-strike, HC1 and R015 together

Ranked (c) > (a) > (b). (c) is the only one that changes no piece that composes today, and it is the
only one aimed at the actual disagreement: the skeleton is a literal excerpt of a corpus-certified
subject, and it pins a repeat that the leader's cantus rule forbids -- two authorities disagreeing
about the same three notes. (a) and (b) both silence the subject to satisfy the solver, across a
quarter of the library, to prevent a fault that materialises in about one rep in a dozen; (b)
additionally breaks on three of the five seeds it targets.

This is a direction, not a design, and it changes notes in the five refusing seeds, so it is
ear-gated and stays unbuilt pending the operator.

### Still not measured

Whether a re-strike on an EIGHTH is ever actually put to the loop (1015 and 1025 never reached it),
and what makes the carriers decline at one rep and not at its siblings. That second question, not
the subject, is what picks the refusing rep -- and it is the one a fix to the carriers would need.

## Step 4 (2026-09-16): (c) built -- the anti-stasis vetoes yield to a re-strike the subject pins

Operator, 2026-09-16: unattended, sensible decisions, Bob for musical opinions, no auditions, authority
to commit and fast-forward. Direction (c) from Step 3, HC1 and R015 together.

### The rule, as designed (written before any code)

**A re-strike is PINNED at grid index i when position i and position i-1 are both knots the skeleton
pins HARD to the same pitch level** -- hard meaning the caller did not soften that knot, so the
voice's candidate set there is the single skeleton level. At such a position:

- the anti-stasis veto does not fire: the solo solve's HC1 (`repeat`) and the pair solve's
  `leader_repeat` (and, by the same property, the follower's licence test) have nothing to choose
  between -- every state arriving carries the pinned level and the only candidate is the pinned
  level, so the veto can only refuse what the subject itself states;
- the R015 resolution rule does not fire on the move AFTER it (the repeat at i-1 was admitted by the
  pin, not by the suspension licence, so it is not a suspension to resolve). Without this a subject
  pinning three equal notes (`prize_C_22_56`, seed 1018) still refuses one column later.

Everywhere else -- a free position, a soft knot (the follower's window, a soft last knot) -- the
voice has somewhere else to go, a repeat is a CHOICE, and both vetoes keep their full force.

**Where it lives.** The property is computed once per solve, per voice, from the grid the DP walks
(`GridPosition.is_knot` / `knot_pl`) and the set of knots the caller SOFTENED, by one function in a
new module `episode/solver_pinning.py`. Each caller derives the softened set from the very
expression that builds its candidate lists -- `_find_path` from its `soft_last`, `solve_episode_pair`
from `_voice_legal`'s anchors (an anchor is recorded exactly where a knot was widened) -- so the
exemption cannot drift from the pinning. The two DP loops only read the mask in their existing
conditions. No flag is threaded from any renderer, and nothing is per-genre.

**Not touched.** `hard_constraint_cost` / `transition_cost` (the context-free reference surface) have
no grid, so they cannot see a pin and keep HC1 strict; the carriers, the transform schedule and the
skeleton are untouched -- the carriers still pick which rep falls through (Step 3).

**What the rule does not address.** (1) A pinned re-strike whose second note attacks on a strong beat
will be merged into one held note by `tie_suspensions` (contiguous equal pitch, strong-beat second
attack). None of the five refusing re-strikes is on a strong beat (all at beat X.25), so it does not
reach them; where it does, the subject's re-articulation engraves as a tie. (2) The exempted repeat
is priced only by the ordinary costs (step 0, oblique motion, the departed-vertical dissonance); the
suspension reward never applies to it. (3) The solver cannot tell a subject knot from a
renderer-built one. `render_knots_context.chord_resolving_tail` has a degenerate branch: when the
slot's only chord tone in the frame is the last skeleton degree, its tail knot repeats the last
skeleton level. That is a hard re-strike too, and it is now realised instead of emptying the solve.
As with every pinned re-strike, that can only happen inside a solve that returns None today.

### Prediction (written before composing)

The baseline is this branch's base `d90cf185` (= master), composed in this worktree before the code
change (git_sop "Before/after baseline").

- **P1, byte identity -- a proof, not a hope.** Every piece that composes today is byte-identical in
  `.note` and `.mid`: duetto C 1000, 1015, 1025, invention C 1000, sinfonia C 1000. In `_find_path`,
  `pinned[t]` makes the only candidate at t the pinned level and every state at t-1 carry it, so today
  EVERY transition into t is vetoed by HC1 and the solve returns None; the R015 exemption needs
  `pinned[t-1]`, whose column already emptied, so it is never reached today either. In the pair solve
  the leader's knots are hard at both production call sites (`knot_window` 0), so `leader_repeat` at a
  pinned index empties that column the same way; the follower's knots are soft at both call sites
  (window 2/4/7 plus `knot_soft_last`), so its mask is all False and its arms are inert. The exemption
  can therefore only fire inside a solve that returns None today.
- **P2, the five refusers compose.** duetto C 1002, 1009, 1016, 1018, 1031 each compose with **0
  checker errors**. Warnings may appear; the piece checker has no repeated-note rule, so a re-struck
  pitch adds no error class. Their bar counts are those of the plan (the refusal fell mid-body).
- **P3, the trace at each previously refusing rep** (1002 bar 7 rep 0, 1009 bar 20 rep 2, 1016 bar 44
  rep 3, 1018 bar 32 rep 3, 1031 bar 8 rep 3) names a TRANSFORM as the realising path -- the scheduled
  pair (`(scheduled)`) -- never the compound carrier or the plain arpeggio, because nothing in this
  change reaches a carrier and both declined there on master. And its realised leader line holds the
  pinned levels at the re-struck knots (the equal pl on adjacent attacks).
- **Falsifiers, each a hard stop.** Any byte difference in P1. A refuser that still refuses naming
  `repeat` or `leader_repeat` at a pinned knot, or `suspension_resolution` right after one (the
  exemption did not reach). A previously refusing rep realised by a carrier. A refuser that still
  refuses on a DIFFERENT veto is not a falsifier of the rule but a new fact (the joint solve has never
  run at those reps): it is reported with its diagnostics, not iterated on.

### What was built

- `src/episode/solver_pinning.py` (new, 7 statements): `pinned_restrike_mask(grid, soft_knots)` and
  `softened_knots(anchors)`.
- `solver_path._find_path`: one hoisted mask, softened set `{n-1}` when `soft_last`. HC1 reads
  `not pinned[t]`; the R015 step-down reads `not pinned[t - 1]`.
- `solver_pair.solve_episode_pair`: `_voice_legal` returns the mask as a third element, from the
  anchors it records, with no new statement. The leader repeat reads `not l_pinned[l_i]`; the
  follower's licence reads `not f_pinned[f_i]`; its R015 step-down reads `not f_pinned[f_i - 1]`.
- M008, counted directly: `solver_pair.py` 295 -> 295, `solve_episode_pair` 247 -> 247.
  `solver_path.py` 457 -> 458 and `_find_path` 407 -> 408, the one mask read. Both modules predate
  2026-06-29 and are exempt by date. Putting the mask read into the inner loop instead would cost a
  call per state per column, against the module's inlining performance contract.
- Spec: `docs/Tier4_Specs/episode_solver.md` §5.1 (HC1 row, the pinned re-strike, R015). It also
  corrects the tie sentence: a pinned re-strike whose second note attacks on a strong beat is now
  merged by `tie_suspensions` too.
- Tests:
  - `tests/episode_solver_pinned_restrike_test.py` (13).
    - Mask units.
    - HOLD: a solo pinned re-strike; three pinned equal knots then a rise (this fails with the
      repeat exemption alone); a pair leader pinned re-strike.
    - MUST-REJECT: a re-strike through a free position (solo and pair); a re-strike onto a soft last
      knot; the step-down after a licensed, unpinned suspension.
  - `tests/episode_solver_infeasibility_test.py`: its two census fixtures were pinned re-strikes, so
    they now reach the same level through a free position that the bound leaves one choice, with
    identical expected deaths.

### Step 4 RESULT: P1 and P3 held, P2 held for composition but not for "0 errors"

One confirming batch per genre, `output\f0377_c\fix`, against the same composes on the unchanged
branch base, `output\f0377_c\base`.

**P1 held, 10 of 10 files byte-identical (md5):** duetto C 1000, 1015 and 1025, invention C 1000
(37 bars, 0 errors) and sinfonia C 1000 (28 bars, 0 errors, directed free tail through the pair
solve), each in `.note` and `.mid`.

**The five refusers:**

| seed | row | result | previously refusing rep, now realised by |
|---|---|---|---|
| 1002 | `prize_C_91_18` | 49 bars, 911 notes, **1 error**, 7 warnings | bar 7 rep 0: `transform original/original (scheduled)` |
| 1009 | `prize_C_25_32` | 49 bars, 781 notes, 0 errors, 3 warnings | bar 20 rep 2: `transform diminish_two/diminish_two (scheduled)` |
| 1016 | `prize_C_99_49` | 49 bars, 776 notes, 0 errors, 2 warnings | bar 44 rep 3: `transform diminish_aggressive/diminish_aggressive (scheduled)` |
| 1018 | `prize_C_22_56` | 46 bars, 806 notes, 0 errors, 4 warnings | bar 32 rep 3: `transform diminish_aggressive/diminish_aggressive (scheduled)` |
| 1031 | `prize_C_12_15` | 50 bars, 877 notes, 0 errors, 2 warnings | bar 8 rep 3: `transform diminish_aggressive/diminish_aggressive (scheduled)` |

**P3 held.** Each rep is realised by exactly the scheduled pair master tried first. The re-struck
pitches sound as the subject states them:
- 1002 bar 7: G3, then G4 G4 on beats 2 and 2.25.
- 1009 bar 20: B4 B4.
- 1016 bar 44: E4 E4.
- 1018 bar 32: F4 F4 F4, then E4.
- 1031 bar 8: C5 C5. The first C5 is tied back across beat 3 by `tie_suspensions`, from the previous
  rep's C5; that is a rep-seam repeat, not a pin.

1018's trace is identical to master's through the refusal point, and every later rep is
carrier-realised. The rule acted at that one rep and nowhere else.

**P2's "0 errors" failed for 1002, and the cause is not this rule.** The error is
`literal_repeat (soprano)` at bars 25-26: C5 D5 E5 looped five times by five transform-realised reps
of a same-key fortspinnung episode. That skeleton (subject pl -2, -1, 0, 1) has no adjacent equal
levels, so no position in it is pinned. Its seams come from the bar 24 stamp, rendered before any
episode. On master the episode was never rendered, so the refusal at bar 7 was hiding it. The
prediction assumed the rest of the piece was clean, which nothing had measured. The mechanism (the
transform loop gets no `prior_notes`, and the schedule's diminishes do nothing to an all-sixteenth
fragment) is filed as **#0413**.

**Re-gated after rebasing onto master `69a2e6d2`** (which brought #0346's exact `--bars` and a close
change). Master's code was exported with `git archive` and selected with `PYTHONPATH`, then composed
against the rebased branch in the same checkout:
- 10 of 10 `.note`/`.mid` files are byte-identical again (duetto C 1000, 1015, 1025; invention C 1000;
  sinfonia C 1000, now 31 bars).
- Master still refuses the five seeds at the same bars and reps.
- The branch composes them, each previously refusing rep realised by the same scheduled transform:
  1002 at 49 bars, 912 notes, 1 error (the same `literal_repeat` at bars 25-26); 1009 at 776 notes, 0
  errors; 1016 at 785, 0; 1018 at 808, 0; 1031 at 875, 0.
- The note counts in the table above are from the pre-rebase base.

### Bob -> Chaz checkpoint (duetto C/1018, the three-pin case; isolated Bob)

**Bob, verdict: BROKEN.** He names four broken passages:
- bar 26 beat 1.5 to bar 27 beat 1: dense half-step clashes, F and F sharp in one figure, an
  unresolved held E4 over D#3;
- bar 28: a passing bass note held across the beat as a minor ninth;
- bar 33 beat 4 to bar 34 beat 1: the upper voice drops two octaves onto a repeated bare fourth and
  merges into the bass;
- bar 9 to bar 10 (medium confidence): an unresolved ninth, then both voices leap onto a downbeat
  second.

He lists bar 32 (B-flat4 x4, F4 x3), **the rep this rule realised**, as "marking time, not broken".
He puts bars 8 and 20 in the same class; those are the carrier-realised kadenz reps of the same
subject. He also notes parallel octaves on entry downbeats (checker warnings).

**Chaz.** No passage Bob calls broken is in the diff's reach.
- Bars 9-10, 26-27 and 28 lie inside the trace prefix identical on master, so they are master's own
  computation.
- Bars 33-34 are a stamp into a certified-exchange rep. It was never rendered on master and is not
  produced by the rule: a certified exchange never reaches the solve, and its seams come from the
  stamp.
- Two pre-existing mechanism classes: exchange-seam register leaps, unbounded since the `max_leap`
  excision; and weak-beat dissonance density that the certified arpeggio and the joint solve admit
  off an authentic cadence (D012). Filed as **#0414**, following the #0408 precedent: Bob's blind
  read of a piece a fix made composable.

**The rule's own material is not broken. The pieces it unblocks are not all audition-fit:** 1002
fails E010 (#0413), and Bob calls 1018 broken elsewhere (#0414).

### Disposition: left OPEN, on the evidence

The operator's criterion for `implemented` was: the five seeds compose, and Bob does not call them
broken.
- Held: the five compose, and Bob does not call the rule's material broken.
- Not held: Bob calls piece 1018 broken, in passages the rule did not produce; and 1002 carries an
  E010 error from an unrelated mechanism.

Nothing remains in #0377's own mechanism: no subject-pinned re-strike refuses a repetition. Whether
to close it as `implemented` now, or once #0413 and #0414 make the five seeds audition-fit, is the
operator's call.

## Resolution

**Closed as `implemented` by operator ruling, 2026-09-16: "close now".** The leftovers are not this
mechanism, and each has its own finding, so nothing is tracked twice:
- **#0413:** duetto C/1002's `literal_repeat` at bars 25-26, from transform-realised reps.
- **#0414:** the passages of duetto C/1018 that Bob calls broken (exchange-seam leaps, weak-beat
  dissonance density), which the fix did not produce.

What landed, all on master:
- **The refusal names its draw and its reasons.**
  - `c3e23b4d` (with `0f845758`): a refused compose writes its `.brief` (the drawn subject) and its
    `.trace`, and each episode path records why it declined.
  - `93be9b3d` / `d90cf185`: the trace names which path realised every episode rep.
  - No notes changed.
- **The measurements** (`739a8987`, `d90cf185`): the refusal is the strict leader solve emptying on a
  re-strike the skeleton pins hard. The re-strike is necessary, not sufficient, and the certified
  carriers pick which rep falls through. Of the three candidate fixes, only (c) changes no piece that
  composes today.
- **The fix, (c)** (`cd860501`): `episode/solver_pinning.py`. The anti-stasis vetoes (HC1 /
  `leader_repeat`, and the R015 step-down after the re-strike) yield only where two adjacent knots pin
  the same pitch level hard.
- **The re-gate** (`da1806fe`, on master `69a2e6d2`):
  - 10 of 10 `.note`/`.mid` files are byte-identical on the pieces that already composed.
  - The five refusing duetto C seeds (1002, 1009, 1016, 1018, 1031) compose, each previously refusing
    rep realised by its scheduled transform.

The original bar-11 free-tail refusal at C/1000 was on the joint library of `cfd6d3e3`. That row is no
longer in the library, so the refusal cannot be reproduced.
