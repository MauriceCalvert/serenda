# Planner Authority — what was rejected, and why

These are proposals the project set aside. Each entry records the evidence that settled it. A fresh proposal needs fresh evidence. The planner design carries the directions still in use.

---

## 1 · Measurements that died on their own adversarial pass

Session 2026-08-05. Three independent adversaries; three of six conclusions refuted, two
over-claimed.

| claim | verdict | why |
|---|---|---|
| Density is a per-piece SCALAR, not a curve (ICC 0.740) | **REFUTED** | ICC(1) is a variance ratio and is **exactly invariant to bar order** — shuffling bars within every movement returns 0.739684, bit-identical. It cannot answer a question about shape. |
| Density is not where within-piece variety comes from | **REFUTED** | Within-piece CV 0.23, max/min 3.7, range ≈ the piece's own mean, lag-1 autocorrelation **+0.18** against a shuffled null of −0.01, positive in 73.5% of movements. |
| Metre beats genre for rhythmic placement | **REFUTED** | `offbeat_share` is defined off the notated beat, so `time_den` alone scores η² 0.290 against metre's 0.254; within `time_den = 4` (70% of the corpus) metre collapses to 0.023 while genre reaches 0.293. The supporting ARI was manufactured by leaving metre's four defining columns in the clustering matrix — removing them drops it 0.266 → 0.037 while genre's rises. |
| Genre is a weak category | **OVER-CLAIMED** | η² 0.15–0.23 is Cohen f 0.43–0.55, large by convention, and 8–55× the permutation null. Dropping the junk `(none)` bucket *raises* it. |
| The duration columns are confounded by data quality | **BACKWARDS** | `Duration` is nulled where `durationDoubt = 1` — a held note under a moving line. Coverage is a **texture** measurement. |
| Bach's close can run to tens of bars | **REFUTED as typical** | Median **2 bars**; 42% of movements close in one; p99 = 10, max 22. "Tens" is the 99th percentile. |
| Lead-in length is a function of harmonic distance home | **REFUTED** | If the journey is complete the piece is already home, so the distance is zero by construction. Nothing predicts close length (ρ ≤ 0.047 against every candidate). |

**Unsupervised clustering of movement-level properties: abandoned.** Silhouette 0.115–0.134 at
every k against 11-dimensional Gaussian noise at 0.062–0.070. The corpus is a continuum in this
space. Any ARI table over labels of different cardinality is a race the coarse label always wins —
genre's attainable ceiling is ~0.12 (k=2) to ~0.22 (k=3) against metre's 1.000. Do not re-run.

---

## 2 · Designs condemned before they were built

Five adversaries, 40 "certain" failure modes. The architecture in `planner_authority.md` is what
survived; these are what did not.

* **The rhythm plan's founding observation was a three-seed artefact.** "The relief modulus and the
  carrier-swap period together *are* the engine's equal class" holds in seeds 1000, 1009, 1010 and
  fails in the other nine; 1002 and 1004 fire the relief on exactly those bars and produce **zero**
  equal bars. The effect also runs backwards from the assumption: in the locked region the two
  moduli **suppress** the equal class, which only appears after `press_bar` breaks the lock.
* **`BarRhythm(lead, upper, lower)`, one per bar, cannot express a within-bar slot** — it forecloses
  the §5.10 element 1–3 work it was meant to enable.
* **The close engine must not generalise `reseat_cadence_seams`.** It is dormant on the one hard
  fault that motivated it (both leaps 9 semitones against a ceiling of 24) and **could not fix it if
  it fired**: `seam_octave_shift` is whole-octave and interval class is invariant under ±12. The
  only way it could silence D013 is by reversing a voice's direction — checker-clean, ear-worse.
* **`lead` as a per-bar field with a per-bar draw rate had no measurement behind it** when proposed.
  It does now (measurements §3), but the rate is conditioned on *position*, not on harmonic function.

---

## 3 · Mechanisms ruled out for the decision layer

* **A modulus on the bar index.** Three attempts, three failures: mod 4, then a coprimality guard,
  then mod 3. A fixed modulus de-correlates only against periods coprime to it and **resonates with
  periods equal to it**. Widening or tuning the modulus is the same mistake in a new modulus.
* **The per-bar rotation phase** — built, measured (12/44 → 8/44 verbatim duplicates on the target
  slice), and **reverted**: it turned `prelude_arch` red by manufacturing a three-bar literal loop
  where the harmonic seat already repeated on 3.
* **A per-piece random draw of *which bars* get a musical event.** Operator ruling: still a formula,
  with the arbitrariness moved from the bar index to the seed. The switching needs a musical reason.
* **A voice-count gate on the final cadence menu.** Refuted by §5.20: it would delete a shape Bach
  uses in one close in ten and make the close 100% seed-invariant. The defect is template
  **content**, not the gate.
* **A fitted parametric distribution (Beta, copula) for the per-piece rates.** An authored model
  laid over mined data, and wrong at the zero end for the one class measured: p10 = 0.0000 means a
  tenth of movements never do it, and a Beta assigns probability zero to zero.
* **Drawing a piece's whole parameter vector from one movement.** R5: that is the movement's
  fingerprint, and a surface plagiarism gate cannot see it (the one that then existed was retired
  2026-09-15).

---

## 4 · Standing refusals that constrain this design

Older rulings, restated so the design is not re-argued against them.

* **Learning structure, form or repetition from a corpus.** ~2 years and ~12 architectures, all
  failed; the constraint approach is the considered outcome. Measuring axis values and correlating
  them with declared labels is a corpus FACT informing an AUTHORED design and is sanctioned; fitting
  a generative model of structure is not.
* **Voice separation / phase 3.** Built, measured, degraded gait, contour and imitation. Refused
  work, not deferred. Axes are read off `(track, channel)`. Scope (clarified 2026-08-27): the
  refusal forbids SPLITTING interleaved keyboard streams, not SELECTING movements whose streams
  are already one voice each — the ensemble/N-voice mining populations of
  `register_authority.md` §6.8/§6.9 touch neither ruling.
* **The 3-voice layered-inner-voice build (TV-2 / T1b), as built.** Ruled 2026-06-23 ("solver =
  sequential layering, not a joint N-voice DP"), built through T1b sub-step 3 (`d69a4365`), and
  **ear-rejected and excised 2026-06-28**; the RETIRED design doc was later pruned outright and
  survives only at `c45aacb3:docs/Tier3_Design/three_voice_texture.md` (recorded here 2026-08-27
  because a readiness audit unknowingly re-proposed the route). Layering itself is not banned —
  it remains the plausible N-voice solver shape — but any future campaign's FIRST act is reading
  that excision record and stating what distinguishes its inner-voice MATERIAL from the stacked
  fill the ear refused. New evidence, not a new argument.
* **`BaroqueGrammarModel`.** Excised. Do not rebuild.
* **Byte-identity guards and golden files.** Removed (E008). Never re-add.
* **Row A3's 5×5 root-motion transition table.** Refused on its adversarial pass — seven
  independent implementations reproduce all thirteen figures bit-for-bit, which settles only that
  they share one definition, and the definition is where the row fails.

---

## 5 · Finding #0278 — the premise, not the fix

**16,707 D013 consultations, zero exhaustions**, across five configurations: shipped, at the corpus
currency ratio, with the RUNNING peer shape on every bar, at **full rhythmic unison**, and over a
60-cell five-genre sweep. The fallback is dead code even at first-species density.

Every `parallel_perfect` the engine emits is at the **body → final-cadence seam**, outside the spun
family entirely. The finding's causal claims — that it explains master's faults, that it blocks
Bach's equal bar, that the peer's seven-bar shape schedule is a floor around it — are all refuted.

The line remains illegal under R014: a relaxation must try the softer constraints first and must be
logged, and it did neither. A tiered fix was built and measured byte-identical, then discarded with
the rest of that branch. The disposition stands at **open**.
*(Corrected 2026-12-07: #0278 was resolved 2026-08-14 -- the peer's candidates widened to its register band
and the illegal fallback deleted -- and closed `implemented`; the finding is archived at
`workflow/findings/archive/0278-first-parallel-free-emits-a-known-parallel-instead-of-refusing-it.md`.)*

---

## 6 · Defects in the measurement instruments

The scripts that produced §1 are at `D:\downloads\axis_property_study.py` and
`conditional_rates.py`. The first has known defects; its columns are not to be trusted until they
are fixed.

* `k_keep` is a bug — PCA fit with 10 components whose cumulative variance tops at 0.735, so
  `searchsorted(cs, 0.90)` returns the past-the-end index and "11 components (90% of variance)" is
  the array length plus one. Every clustering number inherits it.
* The feature matrix is **singular**: `density = density_upper + density_lower` exactly,
  `upper_busy + lower_busy + equal_share = 1`, `key_areas_per_bar × bars = key_areas`. Rank 30 of
  32; density enters four times, which is why PC1 "discovered" density.
* `chromatic_share` does not measure chromaticism — it is |pitch-class set| / 12, saturating, 56% of
  movements pinned at 1.000, Spearman +0.44 against note count. It measures *is the piece long
  enough to touch all twelve*. The mode conclusion rested on it.
* `contour_slope` is a correlation coefficient, not a slope.
* Inner voices are silently discarded — every texture property uses only the highest- and
  lowest-mean-pitch actuators, by a genre-dependent amount.
* The ≥16-two-voice-bar filter is strongly genre-correlated: passion 71.4% deleted, aria 52.2%,
  cantata and sonata 50.0% — against invention, menuet and variation at 0.0%.
* η² from Kruskal–Wallis is **rank** variance; the header says variance.
* `between sd` prints √MS_between, ~7.8× the true between-movement sd.
* `duration_entropy` and `distinct_durations` are uncorrected plug-in estimators that grow with
  sample size.

**And one methodological lesson worth more than the list:** with a one-bar cell, Wilcoxon's tie
structure destroys the power. It reported p = 0.17 for the final-bar `equal` effect; the correct
Poisson-binomial across 227 movements gives **z = +8.26**. Match the test to the cell.

---

## 7 · A PREDICTIVE harmonic model — REFUSED, and the analysis cycle with it

**Operator ruling 2026-08-06**, after the quality analysis (`planner_authority_measurements.md` §8):

> *"every time we do a new analysis, we refute the previous one and assert a new one, ad nauseum.
> bach is not predictable and we're wasting our time. our problem is cranking out root motion with no
> quality. we can't predict either, at best we can say that when we see A,B, it is more probable that
> B is followed by C rather than D. so there are broad rules, the rest we leave to the rng"*

**The measurement agrees with the ruling.** `H(quality) = 2.706` bits; the best conditioning found —
degree + mode + predecessor — leaves **1.775**. **66% of the choice is irreducible.** Any further
search for a harmonic model is a search for structure the corpus says is not there.

### What is refused

* **A learned or predictive harmonic model** of any kind — Markov chain over qualities, higher-order
  chain, or anything fitted to reduce that residual. The residual is the music.
* **Further measurement before implementation.** The tables in §8 are sufficient. This section exists
  because the cycle — measure, over-claim, re-measure, refute — consumed a full session and produced
  four corrections to a conclusion that was available from §8.1 alone.

### The refutation cycle, and whose fault it was

Worth recording honestly so the next session does not read "Bach is unpredictable" as the lesson.
**One of the four refutations was a measurement failing** (A3's root-motion transitions, killed by a
composition-preserving null). **Three were interpretation errors** made by comparing mismatched
quantities: root counts against root-and-quality counts; repeat rates in relative numerals against an
absolute corpus; a table that clears a null promoted to "the headline" without asking how many bits it
carried. **The data did not move.** The habit to stop is declaring a headline from a partial view.

### What survives, and it is all that gets built

R4 already said it — *where the corpus measures that Bach does X at frequency Y, the planner draws X
at Y*. The quality axis is four broad rules and an RNG:

1. **`P(quality | degree, mode)`** — §8.1/§8.2, drawn against per chord. A table, not a chain: it
   carries 0.802 of the 0.853 available bits, where the predecessor adds 0.051.
2. **A veto:** `dominant` function admits no minor-flavoured quality — `.000` for `minor7`, `minor`
   and `major7` across 2,490 chords. Hard constraint, not a weight.
3. **A shape rule:** never repeat a quality 2-4 times running; alternate, or sustain 5+ (§8.7's
   bimodal run length). The suppressed middle is what sounds mechanical.
4. **A close rule:** the final chord is a plain triad 78.5% of the time (§8.8). The close engine's.

Everything else in §8 — the 3-gram alternations, the (degree, quality) bigrams, memory depth — is
worth about 6% and is **recorded but not to be built**. Reopening it is this section's subject.

---

## 8 · Register Authority — routes rejected at design (2026-08-27)

Registered from `register_authority.md` (APPROVED, operator ruling 2026-08-27) §7 and its §12 pre-mortem; the full
rationale and named harms live there. Curt by this file's charter: anything below that is
re-proposed needs new evidence, not a new argument.

* **A smarter repair layer** (partner-aware octave shifts, lookahead reseats). Same
  architecture, O(N²) unowned boundaries remain, D008 still violated; its slope was measured
  live on 2026-08-24→26 (the mole series).
* **A whole-surface constraint solve** (CP/SAT over all notes). Destroys the mined-gesture
  architecture; unpredictable at exactly the point the working method requires prediction.
* **A generative AR(1) register walk.** Encodes the measured signature instead of the
  mechanism (material-anchored events); systematic drift is the structurally unrecoverable
  damage (Bob consult Q6). The AR(1) numbers validate the script; they must never generate it.
* **Corridor clamps without events.** Built-adjacent and refused twice by ear (#0244, "no
  foundation"); a band without motivated moves is drift with walls.
* **Realized-feedback seating** (a renderer reading predecessor notes to choose its seat).
  R2/A005 breach; it is `_thread_bar_octave` reborn — the tree's own tombstone names the
  pattern ("the repair IS the root cause").
  **The one live instance is CLOSED** (#0518, 2026-09-21): the episode carrier's band endpoints
  were read out of `all_notes` and now come from `driver_spans.planned_stamp_pitches` -- what the
  adjacent entry and cadence specs themselves state. Six pieces byte-identical, so the seating the
  ear approved is reproduced exactly; only the provenance moved.
  **One ruled exception stands:** the pedal walk's holder threads its seat from its own last rendered
  note inside a pedal span (`realizer/realize_span.py`, `low_seat`). The operator's 2026-09-28 ruling
  item 2 ("at a planned pedal's parallels nothing gives way", `prelude_voices.md` S9) freezes the pedal
  path, and figure memory (M1, `figure_memory.md` S4.4) keeps pedal notes out of the line plan's view.
  The spun renderers still read realised notes today (`prev_pos`, the window and span seams); M1, as
  designed, removes those reads. *(2026-12-07: M1 landed 2026-10-01 (`figure_memory.md`); the spun line is
  planned at plan time by `src/planner/spun_line_*`, which now carry `prev_pos`, and the render emits the plan.)*
  **The imitative episodes' seam reads** (#0008's verticals, the entry-seam law's openings) still read SOUNDED
  verticals, but since M3a (2026-10-01, `planner.episode_cascades`) they read them at PLAN time, from the stamps
  (rendered by the body's own renderers) and the earlier episodes' realised doors, as a later layer reads earlier
  FIXED layers (`figure_memory.md` S4.5). What closed is their dependence on render order; no renderer reads a
  note to choose anything, and the compose's emitter re-reads them over the sounding surface and refuses a
  mismatch (L030).
* **The cadence adopting the body's register.** Produces the unfloored ending ("no listener
  forgives it"); the close's lead-in walks TO the cadence register, never the reverse.
  **Not to be confused with FLOORING the close at the body's floor** (#0417, 2026-09-21), which is
  the opposite fact and the corpus's own: over 82 two-voice movements Bach's close sits a median
  one semitone ABOVE the floor its body held, and goes under it at all in ten, by at most seven. A
  close seated in the body's MIDDLE is what this refuses; a close that may not speak from BELOW
  everything the piece played is a window, and the gather target still chooses where inside it the
  gesture sits.
* **Generalising `reseat_cadence_seams`.** Already condemned above (§2); the design deletes it.
* **Tuned DP cost-weight ratios.** The register script's solve prices moves with co-equal unit
  costs or corpus-quantile costs only (`register_authority.md` §4.3); introducing a numeric
  weight ratio requires an operator ruling (D016) — a weight nudge to pass an ear-gate is the
  named hard-stop reflex, not a fix.
* **Hand-travel biomechanics as a design obligation** (2-voice). Checked and refused by the
  pre-mortem: at one voice per hand it IS the continuation discipline; the one real fact (a
  resting hand repositions free) is the entry-after-breath license derived independently.
* **A registral-dialogue event type.** Scope creep beyond register authority; the octave-echo
  candidate survives only via M4's UNCLASSIFIED-residue gate (`register_authority.md` §12).


---

## 9 · The per-slice planner-axis artefact and the rhythm plan — REFUSED (2026-09-15)

Operator ruling at the survey close-out: *refused*, and the rhythm plan with it.

### What is refused

* **The per-slice planner-axis artefact**: `tools/mine_planner_axes.py` and
  `data/grammars/planner_axes/<slice>.yaml`, the per-slice matrix of per-movement parameter vectors
  (`planner_authority_specs.md` §6.2, §10). Never written.
* **The rhythm plan** (`planner_authority.md` §8 step 5; specs §7): the per-bar, per-slot density
  class drawn from that artefact, with its bar-context multipliers (specs §5.5-§5.7) and its density
  curve walk (§6.8).

### Why

Nothing was ever mined for it. Step 4's machinery landed on 2026-08-06, and by 2026-09-15 no slice
artefact existed. Step 5's own evidence (measurements §5) was never measured. Everything built
against it had tests as its only callers.

### Deleted with it

`axis_draw/axis_artefact_{load,parse,axes,stats}.py`, `axis_resolve.py`, `axis_walk.py`,
`axis_hull.blend_conditioned`, `axis_artefact.ClassMultiplier` and `PlannerAxes`'s
`context_multipliers` / `autocorrelation` / `within_sd`, `close/close_context.py`,
`planner/rhythm_plan_context.py`, their fixtures, and the constants only they read: `BAR_CONTEXTS`,
`OPENING_BARS`, `MIN_SLOT_ATTACKS`, `DENSITY_AXIS`, `DENSITY_CLASSES`, `AXIS_KINDS`, `AXIS_DRAWS`,
`SERIAL_KINDS`, `EQUAL_UNISON_SHARE`, `CONTINUO_SHARE`, and the salts 601 / 607 / 613.

### What survives, and is live

* **The hull machinery**: `axis_hull.simplex_weights` / `blend_vectors`, `axis_streams`,
  `axis_quote` and `axis_artefact`. The quality draw, the register frame and the close length read
  it.
* **`HULL_MAX_WORK_SHARE`.** Its only enforcement was the deleted parser, so
  `planner.register_frame_load` now asserts it: the register frame is the one artefact that reaches
  the quote gate.
* **`axis_distribution`** stays as D018's distribution-test arithmetic.
* **The measurements** (measurements §3) remain true; nothing consumes them.
