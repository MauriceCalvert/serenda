# Completed

## 2026-06-15 (23:39) Affect-owned gesture admission (#0027): allow-list + gate rescope + leap split + line-span soft cost

Branch `claude/nostalgic-banzai-8fe68c` (off master 31437ee). Implements
the APPROVED design docs/Tier3_Design/affect_gesture_admission.md -- the
four moves that retire the `gesture_gate_waivers` bandaid and let curated
head gestures actually reach rendered output. Resolves finding #0027;
surfaces a follow-up coupling finding #0028.

**Move 1 -- affects own an allow-list.** Each affect YAML gained
`allowed_gestures: [...]`; brief_resolver validates every name against
head_gestures.yaml (falsifiable: two new rejection tests) and plumbs a
frozenset to `ResolvedBrief.allowed_gestures`. The per-affect lists are
PROVISIONAL (derived from each gesture's `character` vs the affect) and
marked in every YAML as awaiting the operator's subjects-tab audition.

**Move 2 -- interest gates enumerated-only.** `_passes_interest_filters`
(no_repeat/tonic_cap/characteristic_leap) judges enumerated candidates
only; gesture admission is allow-list membership. `gesture_gate_waivers`
and all its plumbing deleted (constant, tunable, the `tunable_str_set`
accessor it was the sole user of, the search_kopfmotiv param).

**Move 3 -- leap-model split.** The gesture path no longer runs
`_passes_legality_filters`, so the affect `max_leap_semitones` no longer
gates the gesture head (the allow-list licenses its leaps);
`max_leap_semitones` still governs the generated continuation / CS.

Moves 1-3 are gesture-path only and VERIFIED byte-identical to master at
`gesture_pool_bias` 0 -- all five batch seeds, .note AND .mid sha1
unchanged (C 42/7/13, Am 99/2026). The enumerated loop is untouched.

**Move 4 -- line span: hard reject -> relaxable cost (separate,
output-changing step).** The line span is now a soft cost in the
continuation AND CS solve (`line_span_excess_penalty` 25 beyond
`line_span_soft_target` 13, PROVISIONAL); the hard post-hoc reject in
`generate()._attempt_pair` is demoted from 13 to a safety ceiling of 16.
This retires an L003 wart (a hard range-style reject in a soft-hints
codebase) and is the D010 prevention move. It changes the solve for ALL
pairs (re-audition), so it is NOT under the byte-identity gate.

**Pipeline (committed config, bias 0.5).** Five batch seeds compose:
Freude 42/7/13 = 1/0/0 errors; Klage 99/2026 = 2/1 errors. Klage 99's
subject is now the `chromatic_neighbour` gesture.

**Gesture funnel (tools/gesture_sweep.py, full sweep ->
workflow/gesture_sweep.md).** BEFORE: every probe `selected: null` --
zero gestures reach render. AFTER, by bias:
- bias 0: no gestures instantiated (byte-identical reference).
- bias 0.5 (committed): Freude admits {scalar_run_4, scalar_run_6,
  triadic_ascending_3, triadic_leap_fill, dance_bourree_upbeat}, Klage
  {chromatic_neighbour, compound_held_run}; all LEAD the pool. Klage Am 99
  SELECTS `chromatic_neighbour` and renders. Freude's leading gestures hit
  the D013 statement walk (hard by design) -> generate() falls back to an
  enumerated subject (the D008 case, now finding #0028).
- bias 1.0: the mechanism delivers end-to-end -- `triadic_leap_fill` is
  selected for all 3 Freude seeds and renders FAULTLESS on 2; the curated
  vocabulary is no longer dead. (rhythmic_hammer, Freude-listed, dies at
  chord_membership_e -- the expected do-not-fix death bridging to the
  suspension machinery.)

**Bob (perceptual).** Klage Am 99, the one gesture that reaches the page:
the head is a neighbour figure circling the tonic -- up a step, down to
the leading tone, back to the tonic (A-B-G#-A) -- then the line descends
in repeated 7-6 sighs (2,7,6 / 1,7,6) into a stepwise fall to the
dominant. High confidence on the shape (it is in the degrees): it leans
on the leading tone twice and never climbs above the second degree, so
the gesture reads as a tight, grieving turn rather than an opening
gambit -- apt for Klage. Low-confidence inference (I am imagining the
sound): against its inverted countersubject it should feel close-knit,
maybe airless; two strong-beat dissonances near bars 12 and 24 will bite.
The Freude pieces are the same enumerated tonic-triad heads as before
(1,5,3 descending arpeggiation) -- pleasant, unsurprising; the brighter
driving/open gestures the affect now lists never make it past the pair
gate, so Freude still sounds like the machine pool, not like a curated
opening.

**Chaz (architectural).** Bob says Klage 99 carries a neighbour-figure
head and Freude carries the old triad heads. Cause: admission (#0027,
search_kopfmotiv allow-list membership) now succeeds for both affects --
gesture candidates lead the rng-shuffled, bias-promoted pool
(kopfmotiv.py, GESTURE_POOL_BIAS 0.5). For Klage 99 the chosen gesture's
pair clears `_attempt_pair`'s D013/R015 statement walk, so
GeneratedSubjectPair.gesture is non-null and the subject_writer emits it.
For Freude the gesture-led pairs return >=1 `parallel_perfect` from
`_pair_statement_faults` (generate.py), `_attempt_pair` returns None, and
the deterministic retry sequence returns an enumerated subject; pair.
gesture is null. Location: the parallels are intrinsic to the
subject-vs-CS statement (the CS kopfmotiv is an inversion transform of
the gesture head, countersubject.py -> transform.generate_cs_kopfmotiv_
candidates), not the admission gate. Fix: tracked in #0028 (fix the
gesture-vs-CS coupling at source, D008; make the fallback non-silent).
Move 4's line-span term is wired into both the continuation objective and
the CS objective (solver.py line_span_excess_penalty); it is the lever
that flipped Klage 99 from null to `chromatic_neighbour` between the
Moves-1-3 funnel and the Moves-1-4 funnel.

**OPEN for the operator (decisions to rule on):**
1. The PROVISIONAL per-affect `allowed_gestures` contents (all 8 affects)
   -- a musical-taste artifact; gate on the subjects-tab audition.
2. Where the line-span cost lives -- continuation solve, CS solve, or
   both (currently BOTH) -- and its weight/target (currently 25 / 13,
   safety ceiling 16), calibrated against the R014 hierarchy.

Full suite: 454 passed, 1 xfailed. validate.py: 28 findings valid.

## 2026-06-15 22:45 Lab: subject-generator widget split + countersubject regroup

Branch `claude/admiring-mcnulty-dd74b8` (worktree). UI-only reorganization of
the serenda-lab knob widgets. No `data/` value or key changed, so composed
output is byte-identical — verified by the full suite staying green.

**Problem:** the "subject generator" widget rendered 41 knobs (15 curated +
26 scanned) — too many to navigate, and it carried knobs that act on the
countersubject.

**Changes:**
- `tools/lab/lab_core.py`: `build_manifest` now lets a curated entry carry
  its own `file:` (defaulting to the group's `file:`), so one widget can
  gather knobs that physically live in several YAML files. The knob id
  already carries the file and `split_overrides` already routes by file, so
  override patching and the shadow build needed no change. `curated_by_file`
  keys off the entry's file (keeps a moved knob out of its origin file's
  "show all"); a small per-file doc cache (`_doc_for`) avoids re-reading.
- `tools/lab/manifest.yaml`:
  - Split the one `sg_tunables` group into three: `subject · kopfmotiv` (9),
    `subject · line` (10), `subject · pair scoring` (2 curated + the 12
    scanned weight-vector leaves; this is the `scan_rest` group). Most
    previously-scanned knobs were promoted to curated with real ranges.
  - Renamed `countersubject weights` → `countersubject`; it now gathers its
    two suspension gates from `cs_weights.yaml` plus the seven CS objective/
    span knobs from `sg_tunables.yaml` (contrary/oblique/stepwise/harmonic-
    direction/max-descent + the two generator-side suspension weights).
    Gate vs generator-side weights disambiguated in the labels.
  - `km` → `kopfmotiv` in the display labels (keys/code untouched, per
    operator ruling — keeps the v8 freeze and the sg_constants loaders).
  - `complementarity_min` placed in `subject · pair scoring` (operator
    ruling: it is a pair-selection gate).
- Sorting unchanged: knobs sort by display label; curated and show-all are
  filtered subsequences of one sorted list, so each is sorted independently
  (`check_widget_knobs_sorted_by_label`).
- Drift fixed same commit: `tools/lab/static/index.html` candidates-pane
  anchor (`sg_tunables` → `subject_kopfmotiv`); `tools/lab/README.md` Subjects-
  tab text; the affect-group scan_doc cross-reference in `manifest.yaml`.
- Tests `tests/lab_core_test.py`: rewrote the three checks that assumed a
  single `sg_tunables` group; added `check_countersubject_gathers_both_files`
  (falsifiable: asserts the moved knob's value tracks the real
  sg_tunables.yaml, and that it no longer appears in any subject group).

**Bob:** Silent. No notes changed — the lab edits values' presentation, not
their values; every composed piece is byte-identical to before.

**Chaz:** The one-file-per-group assumption was the only structural barrier
to "all CS knobs in one widget"; lifting it at the manifest layer (per-entry
`file:`) was the canonical fix — the knob-id/override pipeline was already
file-addressed, so nothing downstream moved. Splitting the subject widget
reused the existing multi-group-per-file + `scan_rest` pattern (as the solver
groups already do). No production loader, key, or default touched, so the v8
freeze is intact by construction.
## 2026-06-15 (21:30) 3-bar invention subjects: scalar length, tunable head-note ceiling, planner robustness

Branch `claude/three-bar-subjects` (off master a77c8ba). Goal: admit the
long head gestures the 2-bar kopfmotiv budget locked out, by lengthening
the invention subject to 3 bars and widening the head-note ceiling. Two
commits.

**Step 1 (cf2c5b2, byte-identical refactor):** `subject_length_bars`
became a single positive int (was a `[min,max]` pair both genres always
set to min==max -- a dead degree of freedom). `KM_MAX_NOTES_OFFSET` (the
kopfmotiv head-note ceiling, km_max = subject_length_bars + offset) moved
from an sg_constants literal to a tunable. Lab: new `genre` manifest group
exposes `subject_length_bars`; `km_max_notes_offset` documented under the
sg_tunables group. Docs (grammar.md Tier1, subject_architecture.md Tier2,
rules.md) updated off the old schema. generate() kept a degenerate
randint(n,n) so the rng stream position held -- verified byte-identical
(all five batch .note/.mid sha1 unchanged at the committed default; suite
447 passed).

**Step 2 (this commit, output change):** invention `subject_length_bars`
2 -> 3; `km_max_notes_offset` 2 -> 3 (km_max = 6 at 3 bars, enough for the
six-note gestures); the transitional randint(n,n) draw removed (clean
scalar assignment) in generate() and gesture_sweep. The episode planner's
hard `assert total_planned <= available` is replaced by graceful handling
(D015): a 3-bar subject makes entry_bars 3, and tiling leaves the
occasional 1-bar connective gap shorter than a single statement span
(~1.5 bars); since the statement span is fixed and n_reps cannot drop
below 1, the single statement is emitted and the renderer clips it to the
gap boundary via the existing R016 truncation (rep_end = min(episode_end,
...)) -- the same mechanism episode tails already use. A short gap is a
fillable connective, not an instability.

**Bob (perceptual):** The subjects breathe longer -- a 3-bar arc with an
extended Fortspinnung rather than the compact 2-bar statement. Characters
the 2-bar head budget had locked out now open subjects: `dance_bourree_
upbeat` (C_42, an upbeat step-leap-fill) and `triadic_wide_4` (Am_99, the
bold wide opening). Smoothness holds across the batch (0.43-0.55, census
stepwise ~0.39-0.58), comparable to the 2-bar default with a touch more
spread (C_7 dips to 0.43, Am_99 rises to 0.55). Two pieces close with a
one-bar truncated dominant-prep connective into the final cadence -- short
by design, to be checked by ear. This wants the operator's audition before
the 3-bar default is blessed.

**Chaz (architectural):** entry_bars = ceil(subject_bars) steps 2 -> 3 and
propagates through the formal layout; the only structural break was the
sub-minimal tail gap, now absorbed at the episode planner's own boundary
(no downstream patch -- the renderer already owned R016 truncation). Batch
criterion-2 errors fell 5 -> 1 (the surviving one is Am_2026's cadence
unprepared_dissonance, pre-existing class, not introduced here). Full
suite 447 passed / 3 skipped / 1 xfailed; validate.py clean (26 findings).
The 2-bar path is untouched and still exercised by the test fixtures and
fugue_2. The 3-bar default is now a single genre-file value plus a tunable
offset, both lab-exposed -- the operator can retune or revert without code.

## 2026-06-15 Phase S gate waivers + survival funnel + retry-parallel speedup

Branch `claude/gesture-funnel`. Let the full head-gesture vocabulary reach
selection in the kopfmotiv search, instrument where each gesture dies, and
(follow-up) cut subject-generation latency. Six step-commits plus a perf
commit; no committed default moved (gesture_pool_bias stays 0.5,
gesture_gate_waivers stays []).

**Code changes:**
- `src/subject_generator/kopfmotiv.py`: split the gates into a LEGALITY
  group (`_passes_legality_filters` -- opening, max leap -- plus the
  (e)/(f)/(g) chord/inversion/stretto/answer block in
  `_evaluate_candidate`) always applied, and an INTEREST group
  (`_passes_interest_filters` -- no_repeat, tonic_cap, characteristic_leap,
  symbolic-named per L002) the gesture loop waives by data. Replaced
  `_passes_degree_filters`. `search_kopfmotiv` takes `gate_waivers`.
- `src/subject_generator/sg_constants.py`: `GATE_*` names,
  `GESTURE_INTEREST_GATES`, `GESTURE_GATE_WAIVERS` (loaded via new
  `tunable_str_set`, validated against the gate names).
- `data/rules/sg_tunables.yaml`: `gesture_gate_waivers: []` (default empty
  == strict v8 at any bias).
- `src/subject_generator/generate.py`: pass the waivers; run the retry
  attempts on a ThreadPoolExecutor (lowest-index passing wins,
  byte-identical), pool size 2, lazy caches warmed first.
- `src/subject_generator/solver.py`: #0025 -- the CS adjacent
  repeated-degree ban now exempts a fixed-prefix pair that actually
  repeats, so a hold-based head can complete a pair (the k+2 oscillation
  ban stays, load-bearing for byte-identity).
- `tools/gesture_sweep.py`: rewritten from selection counts to a
  per-gesture 6-stage survival funnel from real run data (replayed gate
  functions + real pair tag + real driver faults, D003).
- Tests: `tests/exordium_unusual_shapes_test.py` (#0021 regression),
  `tests/cs_prefix_hold_test.py` (#0025), `check_generate_parallel_
  matches_sequential`. Finding `workflow/findings/0025-*`.
  `workflow/gesture_sweep.md` populated; `docs/Tier3_Design/
  subject_gestures.md` as-built deltas.

**Bob:** Operator audition verdict -- with the characteristic_leap waiver
the subjects are "MUCH better". The new audible character is
`scalar_run_dotted_start` (a stepwise/scalar head the v8
characteristic-leap gate blocked): reaches selection on 3/5 seeds at bias
1.0 and renders faultless. `triadic_leap_fill` / `triadic_wide_4` already
won without waivers (triadic_wide_4 always carries 1 render fault).
Recommended for audition: characteristic_leap (or both); NOT tonic_cap
(degrades faultlessness). Several characters that clear the waivers still
die at the strong-beat chord-membership gate (e) -- expected, bridges to
the suspension work, gate (e) left intact.

**Chaz:** Byte-identity held throughout: seeds 42/7/13/99/2026 produce
identical .note/.mid vs v8 master at gesture_pool_bias 0, 0.5, and 1.0
with empty waivers. The gate restructure preserves the candidate set and
pool order; the #0025 carve-out is dormant unless a waiver admits a hold;
the threaded retries return the same lowest-index passing pair (CP-SAT
releases the GIL). Speedup is modest and GIL-bound: profiling put CP-SAT
solving at ~74% with 2-4+ retry attempts per subject (the ~1-min cases are
the many-attempt ones). Retry-parallelism is speculative and the kopfmotiv
scoring is GIL-bound, so W=2 is the largest pool that never regresses a
subject (~1.7x on the many-attempt ones); processes cap at the same ~2.2x
(floor = one attempt's latency). The real levers past ~2x are
parallelizing ACROSS subjects (embarrassingly parallel, scales to the
48-core box) or cutting the retry count -- which means revisiting why so
many pairs fail the D013 statement walk (see the D013 handoff prompt).

**Flags for the operator:**
- `gesture_pool_bias` is committed at 0.5 (operator-ruled S1 verdict), not
  0 as some planning text says; left unchanged per "do not move defaults".
- Pre-existing tracker breakage: two findings share id 24 (committed
  `0024-episode-follower-...` and untracked
  `0024-zeroed-gesture-default-...`), so `validate.py`/`todo.cmd` assert on
  the duplicate. Not mine to renumber; should become 0026.
- Branch is local, not pushed; no PR opened.

Operator pre-listening note: C_42 bars 10-13 one voice alone, "more
or less in all the pieces" (measured: longest solos 4.5/3/2.5/2.5
bars batch-wide). Root cause: asymmetric grid prep in
episode_renderer — the leader's grids always _extend_grid to their
span's end, the follower's were truncate-only, so wherever a span
outlives the lower material (free tails, common since N4's longer
episodes; last repetitions without a tail) the follower ran out of
grid and fell silent. Fixed at source: _follower_rep_grid (shared by
the main path and both soft fallbacks) extends closing spans, and
the free-tail follower grid extends like the leader's. Fixture
falsifiability-verified against the pre-fix renderer (fails there,
passes now).

Re-cut output/v1_5: every piece's longest one-voice span is now
exactly the 2-bar exposition statement (by design); errors 6 -> 5
(the denser C_13 tail retired its interior parallel; the remaining
5 are #0023's, unchanged onsets); smoothness/census held or improved
(C_13 0.615; Am_2026 v0 stepwise 0.31 -> 0.47); +14..+29 notes per
piece (the tails now carry both voices); deterministic (seed-42
re-cut hash-equal). Suite 440 green. Checkpoint dashboard refreshed;
sixth listening remains the gate.

