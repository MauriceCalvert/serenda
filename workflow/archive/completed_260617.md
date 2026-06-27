# Completed

## 2026-06-17 23:00 Humanisation is now the default renderer (everywhere)

Operator: wire 0.35 in as the default renderer everywhere. Flipped
`driver.compose(humanise_profile=...)` from None to
`HUMANISATION_DEFAULT_PROFILE` ("harpsichord/baroque", new constant), so
every composed .mid is humanised at intensity 0.35 — the single seam all
renders pass through, so the lab (shadow_runner) and gesture_sweep
inherit it automatically (they call compose() without the arg). The
.note artifact and the checker/scorer still see mechanical notes.
`compose_cli.py` defaults to humanised with a `--mechanical` escape
hatch; `compose(humanise_profile=None)` is the programmatic opt-out.

Verified: default CLI render → 20 distinct velocities / 238 shaped
onsets; `--mechanical` → 2 velocities / on-grid. New falsifiable guard
(`check_humanisation_is_the_default_renderer`) pins the default-on
decision. Full suite green. Doc banner updated to say "default renderer".

## 2026-06-17 22:52 Humanisation: intensity dial + melody-only lead (too blatant)

Operator's verdict on the first cut: idea right, far too blatant. Two
causes and fixes:

- The melodic-lead model advanced the melody AND delayed the
  accompaniment, splitting every simultaneity into a ~36 ms flam. Now
  only the melody advances (more correct; halves the separation).
- Everything ran at full strength. Added a single `intensity` dial in
  [0, 1] (`HUMANISATION_DEFAULT_INTENSITY`, default 0.35) that scales
  timing shifts, dynamic deviations and articulation gates toward the
  mechanical original. `intensity=0` is bit-for-bit mechanical; 1.0 is
  the raw model. Threaded through `humanise()`, exposed as
  `tools/humanise_midi.py --intensity`; `driver.compose` uses the
  default. Operator chose 0.35 by ear.

Two new falsifiable checks (zero-intensity is mechanical; higher
intensity shifts onsets further). Full suite 519 passed / 3 skipped.

Also added `tools/humanise_midi.py`: humanise any standalone .mid (reads
tempo/metre/key, channel = voice, bar-grouped phrases, project writer).
Used it to produce output/lab/run-0027 from run-0026 (gitignored).

Bob → Chaz checkpoint: Bob — the flam is gone, the melody leads by a few
ms, dynamics sit near the base; it now reads as a player breathing, not a
special effect; 0.35 is the keeper. Chaz — the dial is a clean single
control (lerp toward the mechanical value at every stage), determinism
and the composition/performance split are unchanged.

## 2026-06-17 22:38 Port the humanisation engine into src/ (deterministic)

Operator wanted to hear whether humanisation is a worthwhile avenue, then
asked to port the engine. Reassessing the Tier6 `humanisation/` profiles
turned up the full picture: a real design doc (`docs/Tier5_Guides/
humanisation.md`, with KTH calibration) AND the engine it specifies,
fully built (~2,240 lines) in the retired andante project. Sérenda had
salvaged the doc + the profile YAMLs but not the code.

Ported the engine to `src/humanisation/` (profile, analysis, timing,
dynamics, articulation, engine — 7 modules) adapted to Sérenda's model:
times in whole-note Fractions (the `metric_weights.yaml` grid matches
that unit exactly — no conversion), velocity produced by the layer
(composition has none), and phrase/voice context derived from the
FormalPlan (sections, entries) instead of andante's `lyric` string. The
layer is decoupled from domain types (A006): it takes a `SourceNote`
Protocol and primitive phrase/thematic tuples; the driver adapts the
plan. Wired into `driver.compose` behind opt-in `humanise_profile`
("instrument/style") and `compose_cli.py --humanise`; it shapes only the
rendered `.mid` (checker/scorer/`.note`/returned notes stay mechanical —
performance is not composition).

Determinism (A005): the two andante RNG models (stochastic drift, touch
variation) were dropped, not faked. The layer is a pure function of its
inputs; re-running the humanised compose gives a byte-identical `.mid`
(md5 verified). All constants in `common/constants.py`; profiles are data
(A003). 11 new falsifiable checks (each validator ships a rejection
fixture); full suite 517 passed / 3 skipped, unchanged.

Cleanup: created live `data/humanisation/` from the Tier6 profiles minus
the byte-identical `performance/` duplicate; deleted that duplicate from
Tier6; fixed the design doc's §5.1 schema drift (it documented
never-shipped key names) and added an implementation-status banner.
Follow-ups filed: finding 0039 (melody velocity saturates at the ceiling
post-clamp) + todo.md items (validation corpus, A001 declarative-rules
pass, planner-side seeded stochastic).

Pipeline run: `briefs/v1_freude_c.yaml` seed 42, mechanical vs
`--humanise harpsichord/baroque`. Same 258 notes; humanised `.mid` has 21
distinct velocities (70–90, the harpsichord window) vs 2, and all 258
onsets shaped off-grid vs 0. Rendered both to WAV (Harpsichord_Zell) for
the operator.

Bob → Chaz checkpoint (read the rendered output):
- Bob: the sewing-machine grid is gone — downbeats lean late, the melody
  speaks just ahead of the bass, the line breathes through the phrase.
  Clearly worth pursuing. Reservation: the soprano pins to the ceiling
  and loses its dynamic arc; the rubato is mild and a touch regular.
- Chaz: the layer sits cleanly after composition, determinism holds, and
  it never imports domain types. Three diagnoses — velocity is summed
  then clamped, so the melody saturates (filed 0039); the models still
  use per-note `if` accumulation (A001 follow-up); and the §5.1 doc drift
  (fixed this commit).

## 2026-06-17 21:45 SessionStart hook: auto-load CLAUDE.md mandated files

Operator asked to guarantee (not just nudge) that CLAUDE.md's four
mandated foreground files are in view each session. Added a committed
`.claude/settings.json` with a `SessionStart` command hook (bash) that
prints `docs/Tier1_Normative/laws.md`, `v1_plan.md`, `workflow/chaz.md`,
`workflow/bob.md` (~21 KB total) to stdout, which Claude Code injects as
session context. Paths are relative to the project root, so it works in
the main checkout and every worktree. Committed (operator chose project
scope) so it applies to all current/future checkouts. JSON validated;
the stored command was executed verbatim and reproduces the four files.
Takes effect next session (the settings watcher does not pick up a
file that did not exist at session start; `/hooks` or restart reloads).

Bob → Chaz checkpoint N/A: tooling/config only, no composition output.

## 2026-06-17 21:30 lab soundfont bootstrap (setup_soundfonts.py)

Publishing prep. The lab's optional HQ render needs a `.sf2` under the
gitignored `fluidsynth/`; a fresh public clone has none (banks are large
and often non-redistributable) and falls back to the browser synth. Added
`tools/lab/setup_soundfonts.py`: downloads a free, redistributable bank,
verifies it against a pinned size + SHA-256 (fail-closed — prints both
digests on mismatch), handles both bare `.sf2` and `.zip` downloads
(zip: per-member CRC check + largest-`.sf2` extraction), confirms the
RIFF/sfbk header, and installs atomically. Idempotent; resolves the
target folder exactly as `lab_core` does (`$SERENDA_FLUIDSYNTH_DIR` →
`<repo>/fluidsynth`, `--dir` overrides). Stdlib only.

Three pinned sources, all checksums computed from the actual files:
`Harpsichord_Zell` (musical-artifacts #728, ~420 MB, **default** — the
pipeline composes for harpsichord), `GeneralUser_GS` (Dropbox zip,
~28 MB), `FluidR3_GM` (archive.org GM+GS, ~144 MB). `lab_core`'s
`SF2_PREFERRED_DEFAULT` flipped `MuseScore_General` → `Harpsichord_Zell`
so the lab reaches for the harpsichord first when present (safe fallback
to alphabetical-first when absent; no soundfont required). README and
file list updated.

Verified: ran the script for real — GeneralUser_GS (zip path) and
FluidR3_GM (bare-`.sf2` path) both download/verify/install and stay
gitignored; re-run skips (idempotent); Harpsichord_Zell URL HEAD confirms
live + Content-Length == pinned. 23 falsifiable network-free checks
(header detection, checksum/size mismatch, non-sf2 zip member, empty
archive, registry well-formedness) ship in
`tests/setup_soundfonts_test.py`. Full suite green (506 passed, 3
skipped) on the combined state after rebasing onto #0037 + #0038;
validate.py OK.

Bob → Chaz checkpoint N/A: tooling only, no composition output changed.

## 2026-06-17 20:05 #0037 -- CS suspension reward self-vetoes (implemented)

The CS suspension reward (`suspension_*_bonus`, live at 60/40) was worse
than dead: its held shape `pl[k]==pl[k-1]` was forbidden by the adjacent-
repeat ban, the a==b-free span table, AND Step 2's consonance gate, so
`b_eq` was always false -- it priced a shape the model could never build.

Fix (the finding's order):
1. **Model** -- `solver.py` reifies a suspension only at sanctioned
   interior strong indices (gated on the weights AND a single fixed
   voice): a held repeat `d[k]==d[k-1]` admitted only as a prepared
   (consonant-prep), dissonant, down-by-step-resolving suspension. The
   span table gains the held tuple, the repeat ban skips it, Step 2
   allows `consonant OR held`. Off the path: byte-identical.
2. **Realisation (A007)** -- `_tie_suspensions` promoted to
   `harmony.tie_suspensions`, called by the statement realiser (CS gate),
   episode, entry, and exordium renderers. The solver's re-articulated
   repeat is merged into the sustained note R015 accepts, so the CS gate
   KEEPS the suspension it used to decline and every surface agrees.
3. **Prep definition** unified on the checker's tie (repeat->tie;
   cadence template already realises a sustain).

Scope: single fixed voice (2-voice CS-vs-subject); the fugue's CS2
(multi-fixed-voice) is excluded -- a suspension reified against one voice
cannot stay prepared against a second. The xfail fixture was unsatisfiable
(the fixed voice never moved between prep and resolution); replaced with a
satisfiable one. Tests: ex-xfail asserts a true consonant-resolving
suspension (a chain of two); a tie/R015 test asserts the re-articulated
surface faults and the tied surface does not. Full suite 482 passed, 3
skipped (fugue CS2 best-effort), 0 failed. Determinism holds.

### Bob (perceptual)

The countersubject can finally lean. Where before every strong beat had
to land clean -- the lower voice forbidden from holding a note into a
clash -- it now prepares a note on a weak beat, holds it as the upper
voice moves to bite against it, and eases down a step to resolve. That
suspended ache, held and released, is the single most baroque thing the
two-voice writing has been missing; it was specified, weighted, and
silent. In the invention it sings cleanly and resolves where it should.
The fugue's denser bar shows a few more passing stings at the entries --
but those are at the seams, not where the lower voice suspends; the
suspensions themselves are clean.

### Chaz (architectural)

The reward keyed on `pl[k]==pl[k-1]`, unreachable under three hard
constraints, so the bonus priced an empty set -- dead, not merely self-
vetoing. The reification opens the adjacent-repeat ban, the span table,
and Step 2 at exactly the sanctioned suspension index and gates the whole
block on a single fixed voice, so the subject path and every multi-fixed-
voice solve stay byte-identical. The realisation half was an A007 break:
`_tie_suspensions` lived only in `episode_renderer`, so `realise_statement
_voices` (the gate) and the entry/exordium renderers emitted the held
note as a re-articulation `check_piece` rightly flagged. Promoting the
merge to `harmony` and routing all five paths through it makes the gate
verdict and the rendered surface identical. The +3 fugue warnings are at
entry/seam onsets, never at a held-note onset -- a CS1-changed entry-clang
shift (#0036), not an untied suspension.

## 2026-06-17 19:10 #0038 -- final-cadence soprano/bass span breaches spacing ceiling (implemented)

The bar-29 spacing warning (31 semitones, ceiling 30) on the seed-3331
close was intra-cadence: the cadential soprano climbs to its apex (D5)
while the bass descends onto a low dominant pedal (G2). `_octaves_for`
only coupled the first note, so the running span went unchecked.

Fix (the finding's preferred mechanism -- lift the pedal, keep the
soprano climax): `cadence_planner._octaves_for` now assigns the soprano
first at its arc register, then re-seats the bass in a window floored at
`sop_max - PIECE_MAX_SPACING_SEMITONES` and capped below the soprano floor
**only** when the arc register would otherwise breach. Best-effort when
the instrument range cannot close the gap (no crossing, no assert; L003
soft hint, L025 explicit octaves, X001 no post-realization fix). On the
re-compose the bar-29 pedal rose G2->G3 (gap 19); the spacing warning is
gone (9 -> 8 warnings), no new fault. Interior cadences (bars 14, 20) do
not breach and are untouched. Falsifiable test added; full suite 484.

### Bob (perceptual)

The final cadence no longer gapes. Before, the top voice reached its peak
while the bottom sat on a low pedal a hair too far below -- a hollow at
the very close. The pedal now sits a register higher, the two voices
close the distance, and the cadence lands as one gesture instead of two
strata. The soprano's climb to its peak is untouched -- that was the
point: pull the floor up, not the ceiling down.

### Chaz (architectural)

`_octaves_for` was first-note coupling only (soprano = bass_first + 16),
blind to the running span; the cadenza_trillata bass arc register (41,49)
seated the pedal at G2 while the soprano apex realised at D5. Inverting to
soprano-first exposes sop_max/sop_min; a conditional bass re-seat
(triggered by `bass_register[0] < sop_max - ceiling`) lifts the pedal into
a fitting window above the breach floor. The lift is gated on the breach
so non-breaching cadences keep their arc register; the realiser
(cadence_renderer) reads the planner's explicit octaves unchanged.

## 2026-06-17 18:36 #0035 + #0036 -- terminal-PAC dominant prep + priced CS strong-beat dissonance (implemented)

**#0035 (terminal PAC reached with no dominant preparation).** Chose
option A -- reserve a pre-cadential bar at the source of the squeeze.
`entry_planner.plan_entries` peroration fallback no longer goes flush
against the close (`final_start - entry_bars`, zero prep bars); it
reserves at least one bar (`final_start - entry_bars - 1`), and when no
prep-reserving position fits, drops the peroration so the freed bars
become the grid's dominant-prep episode. Spec updated
(entry_planner.md). Falsifiable test in formal_planner_test (forces the
old flush path; falsified under the reverted code).

**#0036 (unprepared strong-beat dissonance should be priced).** Audit
found no existing CS-objective consonance term (Step 2 is a hard attack
gate; `oblique_motion_bonus` dead; `_count_harsh_contacts` is a
selection-layer sibling that misses class-1 ninths). Added a wire-but-
zeroed CS objective term pricing the fixed-voice-attack-during-CS-sustain
vertical by degree class (seconds/sevenths above fourths), exempting a
downward-step resolution (suspension). Weight in cs_weights.yaml defaults
0 -> byte-identical. Two-arm falsifiable solver test.

Full suite green (483 passed, 1 xfailed). Pipeline (seed 3331, full,
span-10 override) re-composed deterministically.

### Bob (perceptual)

The close finally breathes before it lands: there is now a clear bar of
dominant tension leaning into the final cadence, where before the music
threw itself straight from the last close-packed entry into the cadence
with nothing to set it up. That is the real gain -- the ear is prepared
for the end. Two things are unchanged. The final sonority's outer voices
still yawn apart at the penultimate bar -- the top voice climbs to its
peak just as the bass sinks onto its lowest holding note, and the middle
falls hollow. And the upper voice still bumps against held notes on the
strong beats of the entries -- a seventh, a ninth -- the same small
stings as before; nothing was asked to smooth them yet.

### Chaz (architectural)

#0035: the flush peroration fallback in `entry_planner.plan_entries` was
the root cause; replacing it so the placement reserves >= 1 episode bar
makes `harmonic_planner._apply_dominant_prep` find an episode-owned bar
(28) and emit a V pedal -- the "dominant prep skipped" trace decision is
gone. The bar-29 spacing breach is a separate data flow: the final
cadence's octaves come from `cadence_planner._octaves_for`, whose
soprano-to-bass coupling is a first-note-only target and does not bound
the running span; it is intra-cadence, not an inherited entry octave, so
it is unaffected by the placement change. Split to #0038. #0036: the new
objective term is guarded by a zero-default weight, so it adds nothing to
the model on the frozen path -- the unchanged warning set on this run is
expected; the term is the in-solve gradient the operator will calibrate
against an audition, not a default move.



The operator's lab is launched detached with no console
(`pythonw.exe tools/lab/serve.py`), so `sys.stderr is None`. Every route
worked except `/api/compose`, which closed the connection with no
response -> the browser showed "Failed to fetch". Reproduced against the
operator's running server (PID 22708) and a fresh detached `pythonw`;
the same code under `python.exe` (valid stderr) composes fine, which is
why it never showed in terminal-launched dev runs.

Cause: `LabHandler.log_message` logs ONLY `/api/compose` to cut
polling/static noise, delegating to `BaseHTTPRequestHandler.log_message`,
which does `sys.stderr.write(...)`. That call is reached from
`send_response` BEFORE the body is written, so on `None` stderr it raises
`AttributeError` mid-response and the socket closes empty. The override's
`/api/compose` gate is exactly why this one route crashed and the rest
did not.

Fix (tools/lab/serve.py): `log_message` early-returns when
`sys.stderr is None`; added `import sys`. A logging side-effect must never
kill a request. Regression test `tests/serve_test.py` drives the logger
with `sys.stderr = None` on a `/api/compose` line -- it fails with the
original `AttributeError` pre-fix and passes after. Verified the fix on a
detached `pythonw` server: `/api/compose` now returns `{"job": "..."}`.
Full suite: 479 passed, 1 xfailed.

NOTE for the operator: the running server PID 22708 is the old code; kill
it and relaunch to pick up the fix.

## 2026-06-17 17:30 #0033 -- episode planner tolerates an unviable kopfmotiv skeleton (implemented)

After #0032 unlocked gesture pairs at the generator, seed 44 still failed the
full compose: `episode_planner.extract_all_skeletons` aborts on
`assert "kopfmotiv" in skeletons`. Confirmed cause: the kopfmotiv zone
`[0, 1/2)` holds the 3-note triadic head, but the chosen CS opens with a single
1/2 note spanning it -> 1 CS note < 2 -> kopfmotiv skeleton unviable while
fortspinnung is viable (10 CS notes). Pre-existing on master (fails identically).

The invariant was wrong: episode planning needs SOME viable paired skeleton,
not kopfmotiv specifically, and `_select_skeleton` already cycles to the first
available source. Fixed at the episode layer (NOT by constraining the CS solve
to subdivide the kopfmotiv zone -- that would re-introduce the #0032
over-constraint trap): `extract_all_skeletons` asserts `skeletons` (>= 1
viable) instead of `"kopfmotiv" in skeletons`; `_select_skeleton`'s unreachable
fallback returns any available skeleton instead of `skeletons["kopfmotiv"]`.

Byte-identical for every pair whose kopfmotiv zone is viable; only previously
CRASHING pairs change (now compose via fortspinnung). Verified: seed 44 composes
(36 bars, 277 notes, no parallel_perfect); 42/99/7/13/2026 unchanged; full
pytest 477 passed / 1 xfailed; two new falsifiable tests
(`tests/episode_planner_form_test.py`). Docs: `episode_planner_v2.md` skeleton
sections updated (doc drift). #0033 -> implemented.

**Bob (perceptual):** seed 44's ascending-triad gesture invention now plays end
to end -- its episodes spin out the fortspinnung material (the head's zone was
too compressed to seed episodes), which is idiomatic. Nothing else changes to
the ear.

**Chaz (architectural):** same lesson as #0032, one layer down -- enforce
requirements at the layer that can satisfy them, not by tightening an upstream
solver. The episode planner already had the machinery (skeleton cycling) to
cope with a missing source; the only defect was a too-strong assert encoding a
false invariant ("kopfmotiv always viable"). Relaxing it to "some skeleton
viable" is byte-safe and unblocks the gesture pieces #0028/#0032 unlocked. The
gesture-rendering chain (#0027 admission -> #0028/#0032 CS coupling -> #0033
episode skeleton) is now clear end-to-end for the tested seeds.

## 2026-06-17 16:14 #0032 -- CS realised-pitch coupling moved from hard veto to selection filter (implemented)

#0028 was closed on master (objective-torvalds) by encoding the realised-pitch
D013 coupling as a HARD CP-SAT veto (solver Step 8c). Diagnosis (reproducer
`tools/lab/_falsify_cs.py`) showed that veto over-constrains the CS solve to
infeasibility for gesture subjects with abundant clean CS -- seed 2026's
gesture CS went feasible (21 clean) -> no feasible CS at all, gesture dropped;
raising the rhythm cap 40->400 did not recover it.

Reworked per the operator's generate-and-test design: removed Step 8c and
`_add_realised_parallel_constraints` from the solver; added the shared
realiser `harmony.realise_statement_voices` (the pair gate
`generate._pair_statement_faults` now calls it too -- byte-identical, no
duplication); added `countersubject._cs_realised_clean` and wired it into
`_solve_best_cs_safe` -- for a gesture-led solve, solve freely, DECLINE any CS
whose realised statement walk has a D013 parallel / unprepared dissonance
(the `check_piece` authority), pick best-by-score among the clean, early-exit
on clean count, drop the cap for that path. A selection filter cannot make a
clean-feasible CS disappear; a hard veto can.

Verified: full pytest 475 passed / 1 xfailed (replaced the 8c solver test with
a falsifiable filter test). Byte-identical for non-gesture pieces by
construction (enumerated subjects carry no pitch_levels -> filter skipped, cap
kept, 8c was already inert). Gesture rendering: seed 44 + 99 render
(triadic_ascending_3); seed 42 newly renders dance_bourree_upbeat AND
composes; seed 2026 CS no longer infeasible (regression fixed) though its
gesture still drops downstream. Compose: 42/99 gesture pieces compose, 7/13/2026
enumerated compose; seed 44 fails compose on BOTH master and this branch
(pre-existing episode-planner issue, filed #0033). Findings: #0032 implemented,
#0028 annotated superseded, #0033 (episode kopfmotiv-skeleton) opened.

**Bob (perceptual):** the first audible payoff of the whole gesture thread --
seed 42's Freude invention now opens with the bright bourree-upbeat head
instead of a plain enumerated line, and it actually plays through. Seeds 44/99
carry the ascending-triad head. Nothing else changes to the ear: the plain
inventions sound exactly as before.

**Chaz (architectural):** the fix relocates the D013-coupling enforcement from
INSIDE the search (a hard veto that can empty the feasible set) to AFTER it (a
filter over solved candidates), which is the right altitude for a check that is
expensive/awkward to encode exactly in CP-SAT -- proven by 8c being both
over- and under-tight. One realisation now feeds both the gate and the filter,
so they cannot drift. Blast radius is contained to gesture-led solves;
everything else is byte-identical. The newly exposed episode-skeleton obstacle
(#0033) is the same one-layer-down pattern #0028 itself was relative to #0027.

## 2026-06-17 14:12 #0031 -- lab "generate" parallelism restored (implemented)

User report: a 10-subject lab generate was slow with CPU at a few percent;
parallelism wasn't working. Diagnosis: `subject_runner.py` only takes its
`ProcessPoolExecutor` branch when a batch has >1 seed, but the UI's
`generateCandidates()` issued ONE `/api/subjects/audition` request per seed
(`seeds: [seed]`) in a sequential await loop. Every subprocess saw one task,
took the sequential fallback, and paid a full `build_shadow`/spawn/`drop_shadow`
per seed -- 10 CP-SAT solves serialised on one core. The server's
`_compose_lock` is a second wall (concurrent browser requests would serialise
anyway), so parallelism can only live inside one multi-seed subprocess.

Fix (operator ruling: single batch): `generateCandidates()` now sends the full
seed list in one request; `subject_runner` gets `len(tasks) == count`, spreads
the solves across cores, and builds the shadow once. Tradeoff accepted -- cards
arrive together at batch end, stop cancels the whole batch.

Verified via `lab_core.audition_batch` (8 seeds, invention/Freude, 48-core box):
one 8-seed batch 109s vs eight single calls 260s (2.4x); pair hashes
bit-identical per seed (determinism preserved). Residual gap from 8x is per-seed
solve-time variance -- the batch finishes with its slowest seed, not a
serialisation bug. README and finding #0031 updated; full suite green.

**Bob (perceptual):** nothing changed to hear -- the candidates a 10-seed
generate produces are byte-for-byte the same pairs, just delivered as one strip
that lands sooner instead of trickling in.

**Chaz (architectural):** the fix moves the fan-out boundary to the only layer
that can exploit it. Parallelism was implemented one layer too deep
(`subject_runner` over a batch) while the caller fragmented the batch into
size-1 requests; the lock made browser-side fan-out a dead end. Sending the
whole strip as one batch is the canonical seam -- one shadow, one lock
acquisition, N solves across cores -- and it preserves determinism because each
`_one_seed` generate is independent and seed-pure.

