# RESTART — Finding 0314 via the PLANNER path

Read the mandatory docs (CLAUDE.md workflow table) before your first change:
`workflow/way_of_working.md` (governs everything — analysis-first, predict-before-run, ONE
confirming compose, a surprising result is a FULL STOP), `workflow/git_sop.md`,
`workflow/runbook.md`, and `workflow/findings/0314-episode-reps-fixed-cell-vs-moving-harmony.md`
in full — its `## UPDATE 2026-08-22` records the disproof and the ruling this prompt implements.

Create an EXTERNAL worktree FIRST and run everything with ITS OWN venv:
`.venv\Scripts\python.exe workflow\tools\wt.py 0314-episode-planner` (topic arg only; branch
`s/0314-episode-planner` off master at `serenda-wt\0314-episode-planner`).
Cap BLAS first, every shell:
`export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1`.

## GOAL

Drive the residual counterpoint faults of the running two-voice invention to zero,
CANONICALLY, across a variety of seeds, EAR-GATED (Bob judges correctness; the OPERATOR
judges taste and MUST audition — episodes re-harmonise wholesale, so re-audition and do not
merge on Bob alone). Repro:

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1000 --bars 30 --tempo 80 --out d:\downloads\serenda\prize_Cm_45_45 --subject prize_Cm_45_45
```

Baseline (master @662565bd): **15 errors + 1 warning** — chord_not_stated x8,
masked_resolution x4, literal_repeat x2, exposed_second_over_sustain x1. Other seeds 16–25.
Authoritative fault list is the `.trace` (`[error]`/`[warning]` lines), NOT the INFO log
(which double-logs and includes intermediate solves). `.note`/trace bar N = compose offset
(N−1).x  (a 1-bar anacrusis). All 15 faults lie INSIDE episodes; none in a statement/cadence.

## THE DECISION (operator ruling 2026-08-22): PLANNER path

The fix is authored in the PLANNER — plan a real harmonic sequence at design time. Two other
routes are RULED OUT:

- **Renderer skeleton-nudge (in `_build_rep_slice`) — DISPROVEN, do not retry.** See below.
- **Post-seat completion (generalize `complete_understated_slots` to the leader / certified
  path) — operator rejected: "post-seat feels like a hack."** The existing breach-only
  follower completion STAYS as the safety net; do not ADD more post-seat machinery as the
  primary fix.

## VERIFIED root cause and seams (carry forward — each confirmed with a debug print)

All faults are faces of ONE gap: a static episode's leader renders a FIXED cell against a
half-bar MOVING harmony, with no per-rep motion that tracks the chords.

- `_build_rep_slice` (`src/episode/render_repetition_frame.py:133`):
  `trans = spec.transposition_interval * r + spec.pl_offset`. **Confirmed by debug print:**
  on seed 1000 ALL 10 episodes have `transposition_interval == 0`, `pl_offset == 0` → `trans == 0`
  for every rep, so `upper_deg_t == upper_deg` (the skeleton `spec.skeleton.upper_degrees`) every
  rep — a literal loop. `trans` is applied to BOTH upper (→leader) and lower (→follower).
- `transposition_for` (`src/episode/episode_planner_transposition.py`) returns **0 for a
  same-key episode BY DELIBERATE DESIGN** — its docstring records that the old `d==0 → ±1`
  per-rep clamp was REMOVED as a defect (monotone register drift / "noodling"). **Do NOT
  reintroduce a monotone per-rep drift.** The planner fix must be a HARMONY-TRACKING sequence,
  not a constant interval.
- Geometry (seed 1000): each rep spans one BEAT (0.25 bar); the harmonic grid moves per
  HALF-BAR (2 reps). E.g. episode bars 7–8 slots: I(r0,r1) ii(r2,r3) iii(r4,r5) ii(r6,r7).
- Post-`_build_rep_slice` fork (`src/episode/render_repetition.py:99`): a non-prep rep of an
  exchange episode goes to the CERTIFIED path (`render_certified_exchange._certified_exchange_output`);
  a prep rep (dominant pedal) and any certified fallthrough go to the JOINT SOLVE
  (`_run_transform_loop`). **Confirmed:** on seed 1000 the certified path seated only bars
  25/26/28/29; bars 7 and 32–33 (both literal_repeat) FELL THROUGH to the joint solve. BOTH
  paths read `sl.upper_deg_t`/`sl.upper_pls_t`/`sl.lower_*` (certified via
  `dovetail_candidates`, line ~207; the joint solve via the transform loop). So whatever the
  planner emits into the skeleton/transposition reaches every path.

## THE DISPROOF (critical — do not repeat)

Prev session implemented the finding's family 1 in the RENDERER: per-rep, shift the leader
cell to open on the slot's chord root (first rep) / third (later rep), moving both voices for
non-prep reps and the leader only for prep reps. Predicted 15 → ~9. Actual: **15 → 18** with
follow-on faults — literal_repeat 2→0 and exposed 1→0 (good), but chord_not_stated 8→**12**
(8 NEW faults in previously-clean episodes 4/11/13/14/16/17/25), masked 4→5, and a NEW
parallel_perfect. HARD STOP.

Root of the surprise, VERIFIED at trace bar 13 (I of G, needs G/B/D): the rule targeted the
leader's opening on the ROOT G; the seat placed **C4·B3·A3 — G never sounds**. Therefore:

> **The skeleton opening-degree is only a REGISTER ANCHOR (`_compute_pl_range`). The actual
> sounding pitches are chosen downstream by the diminution + objective ranking (certified path)
> or the joint solve. Chord statement is a POST-SEAT property the skeleton target does NOT
> control.** Nudging it merely perturbs — enough to break literal loops AND to knock
> already-clean slots out of coverage, indiscriminately (it was not breach-only: it moved
> every rep of every static episode).

IMPLICATION FOR THE PLANNER PATH (be honest about this): the SEAT is the bottleneck, and it
reinterprets whatever the planner emits. A planner transposition VECTOR faces the same seat.
BUT this is exactly why MODULATING episodes already work: a non-zero transposition moves the
register WINDOW per rep (which the seat DOES honor) so the chord tones become reachable and
the seat's existing chord-targeting (`chord_context_at_onsets` / `figure_targets_for_voice` /
`leading_tone_context`) hits them. The planner fix must turn a static episode into an
effectively "modulating-like" HARMONIC SEQUENCE — a coherent moving window, not a per-rep
jitter — so the win comes from the seat's own machinery, validated by NET fault reduction and
by ear, never assumed.

## PLANNER DESIGN DIRECTION (analyse first; settle WITH the operator before coding)

Replace the scalar `transposition_interval` (0 for same-key) with a per-rep transposition
SEQUENCE that TRACKS the episode's local chord-root grid — a real fortspinnung sequence that
moves the whole module per rep so its register window sits on each successive chord. Over a
HELD chord (consecutive reps, same slot) the reps must DIFFER — root then third — derived from
the harmony (onset vs slot boundary), NEVER a rep-index modulus (L028: aligning diatonic
degrees is a legal identity; a modulus on the rep index to pick a chord tone is not).

Open questions to resolve as ANALYSIS (predict on paper, grounded in the corpus + a working
modulating episode) and to decide WITH the operator:

1. **Data model.** `EpisodeSpec.transposition_interval` is a scalar consumed at
   `render_repetition_frame.py:133`. A per-rep vector is a data-model change. Decide: add a
   per-rep transposition sequence to `EpisodeSpec`, vs. pass the planner-computed chord-root
   sequence and have the renderer apply it. Whatever you choose, it is set by the PLANNER, not
   nudged in the renderer.
2. **Grid access.** `transposition_for(from_key, to_key, bars)` currently sees only keys+bars,
   NOT the per-half-bar chord grid. The planner must read the local harmonic grid (the
   `HarmonicSlot` roots across the episode span) to plan the tracking sequence. Thread it in.
3. **Track vs. co-plan (design fork for the operator).** In real Bach fortspinnung the sequence
   and the harmony are ONE — the sequence GENERATES the harmonic rhythm. Here the harmony grid
   is planned FIRST and the episode fills it, which is why a static episode fights a moving
   grid. Option A: the episode transposition merely TRACKS the already-planned grid (grid is
   authority; simpler). Option B: co-plan the grid UNDER an episode as a sequence coherent with
   the episode's own sequence (more authentic, bigger scope, touches the harmony planner). Raise
   this with the operator.
4. **Follower.** For a NON-prep episode the two-voice module should sequence together (preserve
   the designed consonant pair). For a dominant-PREP rep the pedal must NOT move — transpose the
   LEADER only (the finding's explicit constraint; `_build_rep_slice` currently moves both).

Corpus (analyse `corpus/canonical.db`, BWV 772–786 = the 15 inventions, via
`analysis.io.canonical_reader`; NEVER the `.note` samples): root+third both present ~91% of
common-time half-bars (constrain the generator, don't relax the checker); the static /
pedal-prep upper voice is a step/third SEQUENCE tracking the harmony, never a literal cell.

## DISCIPLINE / HAZARDS

- ONE confirming compose after the design is settled; a surprising delta is a FULL STOP, not a
  re-tweak (prev session's stop is the model). Predict the fault delta on paper first.
- A global re-sequence CANNOT be breach-only (it re-harmonises clean slots too — EXPECTED and
  ear-gated per the operator's "continuous improvement; re-audition since episodes
  re-harmonise"). So validate by: (a) seed-sweep for NET fault reduction with NO new rejections
  (L030: a re-plan that finds no legal sequence must THROW, never degrade-and-continue), and
  (b) the operator's ear. Do NOT judge on this seed alone.
- CONFIRM every seam with a one-line debug print before editing (2 earlier sessions had WRONG
  code paths; this session confirmed the `_build_rep_slice` seam and the certified-vs-joint-solve
  fork — reconfirm any NEW seam you touch).
- The existing follower completion (`render_knots_complete.complete_understated_slots`) and the
  leading-tone raise (`leading_tone_context`) STAY and remain the safety net for the residual
  chromatic thirds (V of Dm needs C#, V/V needs F#) and held-pedal slots. The planner sequence
  is the PRIMARY fix; do not add more post-seat machinery.
- masked_resolution/exposed_second (family 3, `solver_pair.py:500`, beat-scoped veto) is LOWEST
  priority — Bob (blind) did NOT hear these; weigh any hard-veto change against its L030 whole-
  piece-rejection risk. Do it LAST, only if it survives the seed-sweep.

## FIRST MOVES

1. Reproduce; read the `.trace` fault list; read finding 0314's `## UPDATE 2026-08-22`.
2. Read a WORKING modulating episode (any `X -> Y` with X≠Y) in the trace and its notes to see
   how a non-zero transposition states its harmony cleanly — that is the mechanism to emulate.
3. Confirm the planner seam with a debug print: where `EpisodeSpec.transposition_interval` is
   set, and what the local chord-root sequence is for each static episode.
4. Settle design questions 1–4 above (esp. the track-vs-co-plan fork) WITH the operator BEFORE
   coding. Then implement once, predict, compose once, seed-sweep, and hand to the operator to
   audition.
