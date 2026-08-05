# Harmonic Grammar Campaign

**Status:** **LAUNCHED 2026-08-03** on `s/harmgram`. Written 2026-08-02, to be launched when the
corpus is settled and rebuilt (operator ruling, same day) — **that gate is now OPEN**: Stage 0's
four findings (#0252 ruled rule 2, #0253, #0254, #0261) are all `implemented`, the single rebuild
landed 2026-08-02 (1,953 movements, 993 carrying a genre against 192 before; `canonical_certify`
GREEN, `catalogue_agreement` GREEN), so rows A1-A4 and A6 measure against settled ids and slices.
Step 0 is done (section 5).

**Its prerequisite is a separate, already-written plan.**
[analysis_pipeline_completion.md](analysis_pipeline_completion.md) (`s/analysis-pipeline`,
2026-08-02) is the work list for completing the harness and settling the corpus; this document is
its CONSUMER. Neither supersedes the other: theirs makes the corpus answerable, this one says
what to ask it and what to do with the answer. Read that one first.

**The gate is that plan's Stage 0 — "settle the corpus, then rebuild ONCE" — and nothing beyond
it.** Corrected 2026-08-02: this paragraph previously read "to be launched when the analysis
pipeline… is ready", which contradicted the Stage-0 wording in its own next sentence and
overstated the wait by five stages. Rows A1-A4 and A6 of section 3 measure against movement ids
and genre slices **that the rebuild moves**, which is the whole of why they wait. Stages 1-6
repair the *harness reader*; this campaign reads `canonical.db` **by direct query** — every figure
in section 1 was obtained that way — so it does not consume the reader and must not be scheduled
behind it.

**What blocks the gate is one operator ruling, not a build.** Stage 0 is *"blocked on one operator
ruling (#0252 rule 1 vs rule 2)"*, under the hard ordering that
[#0261](../../workflow/findings/0261-interpret-occasion-splits-compound-work-genres.md) lands
**before** #0252's rule 2. Until that ruling exists no amount of pipeline work opens this
campaign; once it exists, Stage 0 plus the single rebuild is the entire wait.

**What it is for.** On 2026-08-02 the register work that four findings converged on was built,
measured, and found to be aimed at a symptom. The disease is one layer up: our harmonic plan says
the same thing every bar. This document records what was measured, what it means, what we cannot
yet answer, and the order in which to answer it — so the campaign is launched from evidence
rather than from a fresh guess.

**The operator's ruling that produced it:** *"our inventions' harmonic journey is not too bad, all
the others are endless circles of fifths — these need to be reworked from the ground up. This is
the first step away from boredom."* And, on scope: *"we don't have enough information to fix what
is broken to that extent."*

---

## 0. The failure mode of this document, and its guard

This plan has the shape of the ~2 years recorded in the corpus-learning postmortem: apparatus
built, music not shipped. The guard is a rule, applied without exception:

> **Every analysis item in section 3 names the DECISION it unblocks and the GATE that closes it.
> An analysis item that cannot name a decision does not get built.**

Section 3 is a table with those two columns for that reason. If a row cannot fill them, delete
the row.

A second guard, from this session's own mistakes (section 1.3): **a premise about Bach, or about
our own code, is measured before it is built on.** Twice in one day a plausible, standard,
musically-sensible premise was asserted and was wrong. Neither was hard to check.

---

## 1. What we learned (2026-08-02)

All figures below are measured. Sources: `canonical.db` (49 WTC preludes, BWV 846-893 ordinal 1)
and a 36-piece engine sweep (`prelude_fortspinnung` + `wtc_prelude`, 6 keys x 3 seeds, 30 bars).

### 1.1 The harmonic fabric is the defect

Bar-to-bar root motion — the chord at one downbeat against the chord at the next, folded into an
octave. The most basic description of what a piece's harmony does.

| bar-to-bar root motion | Bach | ours (figuration path) |
|---|---|---|
| same root (prolongation) | 0.156 | 0.086 |
| **step (1-2 st)** | **0.351** | **0.059** |
| third (3-4 st) | 0.256 | 0.065 |
| **fifth/fourth (5 st)** | **0.187** | **0.657** |
| tritone | 0.051 | 0.132 |

And, decisively, the RUN LENGTHS of consecutive circle motion (5 or 6 semitones):

| | circle motion | longest run | **mean run** | barlines inside a run >= 4 |
|---|---|---|---|---|
| **Bach, 49 WTC preludes** | 0.238 | **5** | **1.39** | **0.016** |
| ours, `prelude_fortspinnung` | 0.862 | 13 | **10.71** | **0.851** |
| ours, `wtc_prelude` | 0.713 | 7 | 3.26 | 0.494 |
| ours, `minuet` | 0.621 | 10 | 3.38 | 0.333 |
| ours, `invention` | 0.259 | 3 | 1.50 | 0.000 |

**Our average circle chain is twice Bach's longest chain anywhere.** This is a difference of kind,
not degree: Bach does not write extended circle-of-fifths chains in the WTC preludes at all.

`_FIFTHS_CYCLE = (1, 4, 7, 3, 6, 2, 5)` (`device_schedule.device_isa`) and
`STATIONS_SPIN` (`common.constants_prelude`) are DIATONIC degree cycles. They never leave the key.
So we are not modulating by fifths — we are running a diatonic sequence in place for the whole
piece. Fifth + tritone is 0.789 of our barlines, and a diatonic circle contains exactly one
diminished fifth per revolution, which is the signature: roughly four bars in five are walking
the cycle.

### 1.2 What Bach does instead

Splitting every Bach barline by whether it sits at a cadence (the arrival bar or the one before it,
cadences at confidence >= 0.5) or away from one:

| root motion | at a cadence (371 barlines) | away from one (1999) |
|---|---|---|
| fifth/fourth | **0.251** | 0.176 |
| step (1-2 st) | 0.210 | **0.377** |
| third | 0.310 | 0.246 |
| same root | **0.213** | 0.145 |

* **Fifths are 1.43x more likely at a cadence.** They are PUNCTUATION.
* **Steps are 1.8x more likely away from one** and dominate non-cadential space at 0.377. They are
  the CONNECTIVE TISSUE — what a bass does when it is being a line.
* **The harmony sits still at arrivals** (0.213 static, 1.5x the rate elsewhere). Prolongation is
  how a key gets ESTABLISHED.

Interpretation (reasoning, not measurement, but resting on the table): a fifth is the most
directional and least stable root motion available, which is what makes it punctuation and what
disqualifies it as fabric. Used continuously it gives punctuation with no sentence — every bar
arriving, so no bar arrives. That is the mechanism under *"pleasant, but invariably boring"*:
pleasant because every individual move is the strongest correct move, boring because nothing is
established, so nothing can be departed from or returned to.

### 1.3 And he barely modulates — so "modulate more" is the wrong lesson

Cadence-confirmed keys per WTC prelude:

* **median 2 distinct keys**, mean 1.9, max 4
* home 1.000 of pieces · dominant 0.379 · subdominant 0.138 · relative 0.103 · mediant 0.103 ·
  everything else <= 0.069
* cadence types: IAC 0.532, HC 0.199, PAC 0.139, plagal 0.070, Phrygian 0.040, deceptive 0.020
* BWV 846's own path: home x8 cadences, then dominant x4, then subdominant x2

One departure and a return. Our key-journey *sizes* are, if anything, already about right. The
variety is inside the key, at the chord-to-chord level, which is exactly where our loop is.

**Confidence: SOFT.** Only 29 of 49 preludes yielded confident cadences and per-piece counts run
from 1 to 45. See section 2.2.

### 1.4 The register is DOWNSTREAM, and the whole 2026-08-01/02 register effort was misaimed

| | Bach | ours (figuration path) |
|---|---|---|
| median per-bar register move | **2.46 st** | **4.06 st** |
| P(octave event) | 0.148 | 0.279 |
| octave-event balance | -1: .071 / +1: .077 | -1: .172 / +1: .104 (drifts DOWN) |
| **sd of the per-bar centre** | **3.85** | **3.62** |
| **reach of the per-bar centre** | **12.93** | **13.01** |

**The register BAND already matches Bach.** Height was never the defect — which is why the
planning floor, the span-centred target and raising `FIGURATION_LOWER_TARGET_MIDI` all measured
clean and were all refused by the ear.

The figure is seated at the chord ROOT and the cell tiles from there
(`figuration_spun_seat._bar_bases` -> `voice_base_pos`), so the bar-to-bar register move IS the
root motion folded into the octave. That is a code fact, not a correlation, and it is confirmed
by the seat's own measured median of exactly 5.00 against a fifth-dominated root distribution.

The ceiling of any register TARGET, measured over 874 spun bars:

| rule | median\|d\| | P(octave event) | home spread |
|---|---|---|---|
| argmin to a constant (what shipped) | 5.00 | 0.329 | 4.85 |
| planned trajectory, leash +-7 | 5.00 | 0.314 | 4.95 |
| OPTIMAL, global lookahead, no leash | **5.00** | 0.176 | **7.93** |

Unmovable at the median, and the only thing the lever buys costs a home spread that the blind ear
has already refused. **Fix the root motion and the register follows for free; fix the register and
nothing follows.**

### 1.5 Two hypotheses REFUTED the same day — the pattern matters more than the content

1. **"Bach re-voices a held chord by step where we transpose a cell bodily."** Asserted, filed as
   a finding, refuted hours later: root motion predicts the register on BOTH sides with no free
   parameters (Bach predicted median 2 / mean 2.65 against measured 2.46 / 3.26; ours predicted
   5 / 4.41 against measured 4.06 / 4.45). **Bach's figure is root-anchored too.** His register is
   calm because his ROOTS are calm.
2. **"`invention` has Bach-like root motion, so its register should be calm."** Refuted by the
   control: invention measures median 4.72 / mean 4.46, WORSE than the fortspinnung path. Cause:
   invention has 0 figurations and 6 entries — a different generator entirely, whose register comes
   from the entry planner's explicit octaves. The control was invalid because its architecture was
   never checked.

Both were plausible, standard, musically sensible — and unmeasured. That is the failure mode the
second guard in section 0 exists to stop.

**A side-effect worth keeping:** invention's register drifts **+1.338 st/bar**, systematically
upward (Bach: -0.088). Over 30 bars that is an octave and a half of one-way drift. Separate defect,
different architecture, unexplained, and not part of this campaign.

---

## 2. Where we are

### 2.1 The engine

* **Two harmonic-grid generators.** `planner.harmonic_planner.plan_harmonic_grid` derives the grid
  from entries/episodes and cadence-owned bars (the imitative path), OR takes the model's
  `progression` degree tuple LITERALLY (the figuration path). The figuration path is the one whose
  tuple is a fifths cycle. **This is the seam the campaign targets.**
* `invention` is on the imitative path and measures at Bach's root motion. It is a good model for
  the harmonic rework and NOT a good model generally (its register is broken, 1.5).
* On the figuration path: `prelude_fortspinnung`, `wtc_prelude`, `prelude_cadential`,
  `prelude_figural`, `prelude_imitative`, `prelude_solo`, and the sectional/figuration models.
  Only two were measured. **The other four are unmeasured and must not be assumed.**
* The composer is otherwise healthy: 36/36 composing, 0 hard errors, 382 targeted checks green.
  The correctness floor is met. The interest bar is not, and we have almost no instrument for it.

### 2.2 The corpus layers, and their MEASURED fitness

This is the reason the campaign waits for the pipeline. Measured on the current `canonical.db`:

| layer | rows | fitness | usable for this campaign? |
|---|---|---|---|
| `tHarmony.root_pc` | 682,613 | one method (`template+keyarea`), mean confidence 0.748 | **YES** — every root-motion figure above rests on it. **SUPERSEDED by §5.8:** the §5.7 identifier replaces the method (`beatwindow+keyarea`) and the layer re-reads at ~162k beat-aligned spans once the main DB is re-interpreted |
| `tHarmony.function` | same | `other` = 23.7% of all labels | **NO** — a grammar cannot be mined from a vocabulary that is a quarter "other" |
| `tKeyArea` | 26,214 | **confidence max 0.4 corpus-wide; 78% at <= 0.1** | **NO** — could not answer the modulation question at all |
| `tCadence` | 3,903 | mean confidence 0.695, max 0.9 | **PARTIAL** — 29 of 49 preludes yielded confident cadences; per-piece counts 1..45 |
| `tSection` | — | not evaluated | unknown |

**The campaign needs exactly the three weakest layers**: where the phrases close (cadence), what
key we are in (key area), and what each chord is doing (function).

**But finishing the pipeline does not repair them, and this section used to imply it did**
(corrected 2026-08-02). Walking the other plan's stages against this table: Stage 0 fixes the
catalogue — genre, ordinals, containers; Stages 1-2 fix the harness *reader* (#0255 key selection,
#0256 hand split, #0257 the cadence flag, #0258 the unread layers); Stage 1.3 *surfaces* the
Tier-2 layers with `method` and `confidence` beside each value, which exposes the confidence
without raising it; Stages 3-6 are vocabulary, interpretation, round-trip and composability.
**No stage re-labels `tHarmony.function` or re-derives `tKeyArea`.** The other plan says as much
in its own caution — reading the Tier-2 layers "buys harmony and cadence, not form".

So repairing these three layers is **this campaign's Step 1**, not a thing to wait for: A1's gate
is a cadence detector firing on >= 90% of preludes and A2's is `other <= 0.05` corpus-wide, which
are precisely the two repairs. What the campaign genuinely waits on is narrower and is stated at
the top: Stage 0 settles the catalogue, the rebuild moves the ids and slices every row below
measures against, and one operator ruling gates both.

**And the parallel audit reached the same place from the other side**, which is worth recording
because two independent routes to one conclusion is the strongest evidence either produces. The
2026-08-02 harness stock-take found the harness *re-derives by heuristic what the corpus already
states, then presents the derivation as ground truth*
([#0258](../../workflow/findings/0258-tier2-layers-are-gated-then-never-read.md): 359,829 rows of
Tier-1/Tier-2 fact about 77 movements, of which the engine reads ONE). Specifically:

* [#0255](../../workflow/findings/0255-harness-never-selects-the-movement-key-then-calls-it-noise.md)
  — 1,178 of 1,230 movements carry a catalogue-authority key and every one reaches the agent as
  `?` under "the inferred key is NOISE". That is the same wound as `tKeyArea`'s 0.4 ceiling, seen
  at the reader rather than at the store.
* [#0257](../../workflow/findings/0257-cadence-arrest-flag-is-metre-blind-and-fires-on-56-percent.md)
  — the cadence flag fires on 56% of windows and 25x more often in 3/2 than 3/8. Row A1 below is
  the same requirement stated as a gate.

Two independent routes reaching one conclusion is the strongest evidence either produces, and what
they agree on is the **diagnosis** — the layers this campaign reads cannot currently be read, at
the store and at the reader alike. They do not, between them, establish the **schedule**: the
reader-side half is repaired by the other plan, the store-side half by this campaign's Step 1, and
neither is the Stage-0 gate. Read this subsection as evidence that the repairs in Step 1 are
necessary, never as a reason to queue this campaign behind stages that do not perform them.

### 2.3 Committed / open

* `s/figreg-trajectory`: the register trajectory, the L025 deletion of `_thread_bar_octave`,
  `octave_seats`, 13 new checks. **Merged to `master` on 2026-08-02** — the earlier decision to
  hold it off the integration line is withdrawn, because its independently-good parts (the illegal
  function gone, a crash gone, one hard error gone) do not depend on the trajectory behaviour and
  were being held hostage by it. The caveat that survives: the trajectory's *behaviour* is
  symptom-level, so it is to be re-measured after the harmonic rework rather than treated as
  settled by having landed.
* Findings: **#0229** (fix direction implemented, route refused), **#0244** (repro unchanged),
  **#0246** (climb blocked by compass arithmetic, 4 keys of 12), **#0207** (register carrier has a
  seam and a measured ceiling), **#0265** (this campaign's diagnosis), **#0264**
  (**implemented 2026-08-03**, and its mechanism corrected on measurement — the hands do land 2
  semitones apart and hold, exactly as Bob found blind in BOTH readings, but not because the two
  octaves are chosen independently; the ruled clearance was simply absent from three of the four
  spun second-voice textures. See section 5, Step 0).
* **Ear-approved and NOT to be broken without a ruling:** the circle-of-fifths minuet
  (`@9b97c8c`, recorded as the 2-voice gait reference) and the fortspinnung circle
  (`@828de47`). The circle is not wrong; its being the DEFAULT FABRIC everywhere is.

---

## 3. What we need to analyse

**Every row names the decision it unblocks and the gate that closes it. A row that cannot is
deleted, not built** (section 0).

| # | question | decision it unblocks | needs | gate that closes it |
|---|---|---|---|---|
| A1 | Where do phrases close, and in what key? | the cadence/phrase skeleton the new planner is built on | a cadence detector that fires on >= 90% of preludes with per-piece counts inside a sane band | hand-check 10 preludes against the detector; disagreement on the FINAL cadence of any piece is a fail |
| A2 | What is the functional vocabulary, with `other` under ~5%? | whether the between-cadence filler is expressed as functions (T/S/D) or as raw root intervals | a function labeller | `other` <= 0.05 corpus-wide, and the labels reproduce A1's cadences (a PAC must be D->T) |
| A3 | What are the actual bar-to-bar progressions BETWEEN cadences? | the generator's core: what replaces the fifths cycle | A1 + A2 | the mined distribution reproduces section 1.1's marginals (step 0.351, third 0.256, fifth 0.187) when sampled |
| A4 | How long are phrases, and does the harmonic rhythm vary within them? | whether harmonic rhythm becomes a planned axis or stays fixed at one chord/bar | A1 | a measured phrase-length distribution and a within-phrase chord-rate distribution per genre |
| A5 | Where do the circle chains that DO exist sit, and how are they entered/left? | how to keep the fortspinnung/minuet circle as a DEVICE without it becoming fabric | `root_pc` only — **available today** | the run-length distribution per genre-slice, with the harmonic context of each run's first and last bar |
| A6 | Does the same grammar hold outside the WTC preludes? | whether one grammar serves all figuration genres or each needs its own slice | A1-A3 on a second slice (suites, inventions, sinfonias) | the marginals from a second slice sit inside the first slice's spread, or they do not and the answer is per-slice |
| A7 | What sets register on the IMITATIVE path? | invention's +1.338 st/bar drift | nothing new | out of campaign scope; filed, not fixed here |
| A8 | In a TILING texture, what differs between two Bach bars on the same chord? | whether the architectural gap is closed by a richer bar-variation rule inside the existing tiling, or needs a different generative model for the bar | `root_pc` + the note surface — **attempted 2026-08-03** | each candidate relationship measured against the ALL-PAIRS base rate, so a share is only a result if it carries LIFT; and the answer holds under leave-one-out on the dominant movement |

Rows A1-A4 and A6 need the **settled and rebuilt corpus** (Stage 0), not the finished pipeline —
they measure against ids and genre slices the rebuild moves. The cadence detector (A1) and the
function labeller (A2) are built HERE, in step 1; no pipeline stage supplies them (section 2.2).
**A5 needs nothing and can run today.**

### 3.1 · What the rows returned (measured 2026-08-03, each independently re-derived)

Every figure below was produced twice, by two readings written independently against the rebuilt
`canonical.db`. Four rows confirmed outright; one (A5) had a sub-claim withdrawn on confirmation,
recorded as such.

| # | verdict |
|---|---|
| **A1** | **The gate as written is a TAUTOLOGY and must be rewritten.** `is_final = 1` is emitted UNCONDITIONALLY — 1,221 of 1,221 movements carry exactly one, and it is a *certified invariant* (D017) enforced by `certify_harmony.py`, not a detection. So "fires on >= 90% of preludes" reads 98.4% and measures nothing. Strip the free final and **interior coverage is 58.7%** (74/126), with 52 preludes at zero. Worse, firing is governed by TEXTURE not phrase: the interior test wants a bass note >= 5x the movement's median duration, which in a figuration prelude is constant for the whole piece — 26 of the 27 preludes whose bass never reaches 5x have ZERO interior cadences, while BWV 846 sits at 16x and gets 44 in 35 bars. Same defect class as [#0257](../../workflow/findings/0257-cadence-arrest-flag-is-metre-blind-and-fires-on-56-percent.md), one layer down. **Restate the gate as an interior-close rate band.** |
| **A2** | **DECIDED WITHOUT BUILDING THE LABELLER — express the filler as raw root intervals, not functions.** The gate fails 4.7x over (`other` = 23.685%, and there is *no* subsetting that reaches 0.05), and the column is not repairable by re-labelling: 68% of `other` is a chord-IDENTIFICATION artefact — 51.21% of harmony rows rest on a bare two-pitch-class dyad, and 29.4% of `other` is `augmented`, a chord Bach does not write, from a transposition-DEPENDENT tie-break. Only 33.5% of PACs read D->T. And the transition matrix reproduces the marginal (D->T 55.6% against a 55.7% marginal), so **the column carries no sequential information at all** — a grammar mined from it would encode the labeller's failure modes. Root motion needs nothing that does not already exist. This closes the row per section 0's rule: an analysis item whose decision can be made without building it does not get built. |
| **A3** | **Answered on its robust half, which is actionable; one clause held.** The campaign's own tables reproduce (max bucket delta 0.002). What replaces the cycle: **P(step\|step) = 0.474 against P(fifth\|fifth) = 0.239** — a step fabric is self-sustaining in Bach and a fifth fabric is not; **0.569 of step->step REVERSES direction** (a neighbour, not a walk) and 0.557 of fifth->fifth likewise, which IS the mechanism behind his 1.39-bar mean chain; and **prolongation is first-class** (`same` 0.147, `0,0` the commonest bigram). HELD: "reserve the fifth for cadences" rests on a 1.43x that falls to **1.11x** once the cadence-flooded movements are dropped — on the clean subset the cadence marker is THIRD (1.51x) and SAME (1.45x). So A1 is load-bearing for the fifth rule, and the skeleton is built on step-fabric + prolongation, which survive every sensitivity run. |
| **A4** | **ANSWERED: NO. Harmonic rhythm stays fixed — do not build the axis.** Once the labelling artefact is removed it is ~1 chord per bar in EVERY genre (WTC 1.61 roots/bar at a 1/4 threshold, calibrating to ~1.1 against BWV 846's known 1.00); the genre spread collapses from 3.2x to 1.35x **and inverts**, which proves the raw spread was note density; and there is no end-of-piece acceleration anywhere (ratio 0.986). The engine's existing one-chord-per-bar is CORRECT. The one cheap refinement the data supports is a second chord in the bar ~43% of the time — a two-state choice, not an axis. ~~**Row closes.**~~ **RE-OPENED and corrected 2026-08-03, when it was mined in order to BUILD it — see §5.3.** The "1.61 roots/bar" and the "~43%" are two different readings of the column (1.61 needs raw spans and gives 33.4% two-or-more; 43% needs root-coalescing and gives 1.76). The 43% is a knife-edge on one predicate, is governed by METRE (2/2 0.105 .. 9/8 0.890) rather than texture, and is POOLED — per-movement p10 0.107 to p90 0.868 — so "a two-state choice" does not survive as an authoring model. The chord lands on the next BEAT, not the midpoint. And it is LESS likely over a repeated root (0.388 vs 0.423), which kills the use §5.2 proposed for it. |
| **A5** | **ANSWERED, and it is the circle-device rule.** A chain is RARE (1.05–1.07 per 100 bars; 60.6% of 439 movements contain none at all, 35 of 49 WTC preludes contain none), SHORT (89.7% are 2–3 barlines; median span 3 bars), MID-piece (median position 0.45), ENTERED from a step (0.355) or a third (0.305) and LEFT to a step (0.365) or a third (0.273) — essentially never from or to another same-direction fifth — and functionally shaped: it DEPARTS a dominant (2.17x), LANDS on a predominant (1.94x), is FOLLOWED by a dominant (1.76x), and does NOT land on the tonic (0.72x). **Withdrawn on confirmation:** the chain-end cadence-adjacency ratio, which rests on 4–5 events in the WTC and is indistinguishable from baseline. **Measurement artefact to carry forward:** the predicate must be `folded == +5` exactly — 17.8% of runs under `abs(folded) in {5,6}` are alternating TRITONE oscillations, which section 1.1 inherited. |
| **A6** | **ANSWERED: ONE grammar, not per-slice.** Across the 11 slices with >= 15 measurable movements (525 movements, 27,730 barlines) the between-slice sd of every bucket is roughly a QUARTER of the within-slice per-piece sd, and all ten non-prelude slices' marginals fall inside the prelude slice's own p10..p90 band — **50 containments out of 50**. Mine the 124-movement prelude slice, keep the WTC-49 as the calibration control. **Corrects section 1.1:** "Bach's longest run anywhere is 5" is true of the WTC-49 and false of the corpus (prelude reaches 12, toccata 21). The defensible check is the DISTRIBUTION — 96.2% of movements top out at <= 5, no movement in 651 has a mean chain above 4.17 — so Step 3's check is written against mean < 2.0 with a hard ceiling of 4.2, and our 10.71 is outside the entire corpus, which is a stronger indictment than the original framing. |
| **A7** | Out of scope, unchanged. |

---

## 4. Where we need to go

The target, stated so it can be checked rather than admired:

> **A figuration piece's harmony is a sequence of PHRASES, each closing in a named key with a
> named cadence type. Between the closes the roots move mostly by step and third; the fifth is
> reserved for the approach to a close; the harmony is allowed to sit still. A circle-of-fifths
> chain is a DEVICE deployed at chosen places with an entry and an exit, never the default.**

Concretely, per section 1: root motion mix within a factor of ~1.5 of step 0.351 / third 0.256 /
fifth 0.187; mean circle-chain length under ~2 bars outside a declared circle device; the register
statistic (median per-bar move) falling from 4.06 toward 2.46 WITHOUT any change to the seat.

That last clause is the campaign's own falsification test. If the root motion moves to Bach's
distribution and the register does NOT follow, section 1.4's mechanism is wrong and must be said
so before anything is built on it a second time.

---

## 5. How to go there

Ordered so each step is separately auditable and separately revertible.

**Step 0 — do not wait for the pipeline.** **#0264 DONE 2026-08-03** (`s/harmgram`), with one
correction recorded here.
* **#0264**: filed as *"`_bar_bases` chooses the figure's octave and the support's octave
  independently three lines apart"*. **That mechanism was measured and is wrong** — over the sweep
  the independent-argmin seat produced ZERO collisions, and the bars the finding cites are bass-led
  `spun_dialogue` bars whose two seats are a clean octave apart. The real defect: the ruled
  minor-sixth clearance lived in ONE of the four spun second-voice textures and in ONE direction;
  the moving peer and the suspension support never asked the question at all. Fixed as one
  authority in `figuration_spun_vertical` (`figure_clear_midi` / `on_own_side` /
  `clears_the_figure`). The finding is rewritten with the measured mechanism, its refuted original
  preserved as #0265's was. The seat fix was kept and is explicitly NOT claimed to fix those bars —
  its hole is real, reachable and currently unreached, so it ships with a unit reject fixture
  rather than a piece-level one.
  It also reversed a prior ear-scoped decision **on measurement, not on argument**: the support's
  clearance was bass-led only because a symmetric one "would deepen every soprano-led bass"; over
  three pieces the support's lowest note is IDENTICAL either way and only the top of the left hand
  moves, while the tightest sustained pair goes 2→9, 7→10 and 2→8 semitones.
  **This is the third unmeasured premise about our own code refuted in two days**; the second
  guard in section 0 has now paid for itself three times.
* **A5** (circle-chain contexts): runs on `root_pc`, available today, and it is what tells us how
  to keep the ear-approved circle pieces intact.

**Step 1 — build the instruments (A1, A2), and prove them on Bach before pointing them at us.**
A detector is not trusted because it runs; it is trusted because it reproduces a hand-check.
**REDIRECTED by the measurements (section 3.1).** A2 is **decided without being built** — the
filler is expressed as raw root intervals, because `tHarmony.function` fails its gate 4.7x over,
is not repairable by re-labelling, and carries no sequential information. A1 is **not built here
either**: its gate was measuring a certified invariant rather than a detection, and the honest
repair is to the existing corpus writer (`interpret_cadence_scan._ARREST`, texture-blind the way
#0257's flag was metre-blind), not a new detector beside it — A009 forbids `corpus -> analysis`,
so a detector built in the harness could never feed back. **Still owed**, and A1 remains
load-bearing for the fifth-at-cadence clause of A3 alone.

**Step 2 — mine the grammar (A3, A4), as an EXPLICIT authored grammar, not a learned model.**
The corpus-learning postmortem forbids learning structure statistically; measuring the corpus to
inform an explicit design is the project's own method and is what this is.
**DONE 2026-08-03.** `common/constants_harmonic_grammar.py` holds the measured distributions as
normative constants; `planner/harmonic_grammar.py` is the authored sampler — a class-transition
table, a direction rule and two endpoint anchors, all readable and all arguable. Nothing is
fitted. A4 contributed a decision not to build.

**Step 3 — build the phrase/cadence skeleton in the figuration path.**
The seam is `plan_harmonic_grid`'s figuration branch, which today takes the model's `progression`
tuple literally. The skeleton comes first, the filler second — the inverse of today, where the
cycle is the generator and cadences are stamped on top.
**DONE 2026-08-03 for the five device-schedule preludes, deliberately NOT for the rest.** The cut
is `device_isa.next_progression`'s shared `_FIFTHS_CYCLE` cursor — measured at a fifth on **1.000**
of that path's barlines, unbroken across every span boundary, and the true source of the 0.657 /
10.71 figures. It is gone: the body's roots are planned ONCE for the whole walk
(`device_schedule_model.build_spans`) and SLICED per device, the plan-once-slice-per-span shape
`fortspinnung_layout` already used, which removes the shared mutable cursor entirely. The
ear-approved circle pieces are untouched by construction — the circle-of-fifths minuet (@9b97c8c)
keeps `GAIT_PROGRESSION_CYCLES` and the fortspinnung wheel (@828de47) keeps `_WHEEL_STATIONS`;
neither reaches the new module. ~~`wtc_prelude` was left on `STATIONS_SPIN` as an unchanged
CONTROL.~~ **Corrected 2026-08-03 — that sentence was already false when written.**
`prelude_arch._phase_spans` calls `plan_grammar_progression` for its SPIN (keeping `STATIONS_SPIN`'s
opening degree and its tonic-withheld contract, but not its tiling), which is why this document's
own step-3 table reports `wtc_prelude` moving fifth 0.598 -> 0.230. There was no unchanged control
in that sweep, and the missing control is part of why the step-4 anomaly on this genre took a
separate investigation to explain.

**Step 3b — PHRASE the walk (2026-08-03).** Step 3 rebuilt the FABRIC and stopped there. Section
4's target has two halves and only the second was built, so the body was ONE walk from the tonic
with ONE close at the very end. Measured, that is exactly what it sounds like: the body's interior
V -> I arrivals do exist (median 2 per 30-bar piece, with raised leading tones) but they sit at
**median position 0.97 through the body, 72% in the final quarter** — the walk resolving home into
the cadence, not a piece that departs and returns. `planner/phrase_plan.py` +
`common/constants_phrase_grammar.py` cut the body into phrases each closing in a named key.

**PARKED by operator ruling 2026-08-03, behind row A4's harmonic-rhythm refinement.** It is a
measured TRADE and not a measured win (section 5.1): it buys arrival PLACEMENT and pays for it in
the marginals step 3 had already landed on Bach. The ruling is not that phrasing is wrong — it is
that phrasing should not be bought at that price when the mechanism that removes the price is
already identified. **A4's "a second chord in the bar ~43% of the time" is the entry condition**:
once a close can put its V and its I inside ONE bar, it stops spending a barline of fifth motion
and the trade disappears. The work stays on `s/phrasegram`, unmerged, until then. It was NOT
auditioned, deliberately — the ear is not asked to rule on something whose known cost has a known
cure pending.

**Step 4 — re-measure the register, change nothing else.** Section 4's falsification test.
**DONE, and it PASSES — section 1.4's mechanism survives.** Measured over the same 36-piece sweep,
no seat change: the median per-bar figure register move falls **4.06 -> 3.17** toward Bach's 2.46
on the reworked genre, while the unchanged `wtc_prelude` control sits at 4.50. Fixing the root
motion moved the register for free, exactly as claimed, so the six failed register cures are
explained rather than merely abandoned.

**The `wtc_prelude` half of this test read 4.50 -> 5.83, the WRONG way, and was left undiagnosed.
It is now diagnosed, and section 1.4 is VINDICATED rather than split** (2026-08-03). The wrong-way
number was root motion PLUS an additive, root-INDEPENDENT parity term:
`figuration_spun_bar.py:60-61` reverses the rotation-anchor list on even bars, which is a within-bar
arch only when the bar fits at least as many cell statements as there are anchors. When fewer fit,
the reversal selects a different anchor SUBSET — at one statement per bar the whole bar sits on the
LOWEST anchor on odd bars and the HIGHEST on even ones. 18 of 18 sweep pieces are in that regime.
The offset's sign flips at **0.881** of consecutive spun barlines, and comparing bars TWO apart
(same parity) collapses the emitted move to median 2.00, which IS the root motion. The 2x2 that
closes it, n=354 within-phase spun seams per cell:

| spin roots | parity arch on? | root \|fold\| med | planned seat med | EMITTED med |
|---|---|---|---|---|
| tiled `STATIONS_SPIN` | ON (shipped) | 5.00 | 5.00 | 4.44 |
| tiled `STATIONS_SPIN` | OFF | 5.00 | 5.00 | 4.47 |
| grammar (current) | ON (shipped) | 2.00 | 2.00 | **7.83** |
| grammar (current) | OFF | 2.00 | 2.00 | **2.00** |

Rows 1-2: under the OLD roots the arch is FREE (+0.03). Rows 3-4: under the new roots it costs
+5.83. **Rows 2 and 4 ARE the falsification test run clean — fixing the roots takes the register
4.47 -> 2.00 with no seat change.** Why this genre and not `prelude_fortspinnung`: step 3 inserted
an RNG-consuming `plan_grammar_progression` call BEFORE `choose_head` in `prelude_arch.build_spans`
(the tiled stations consumed none), so every seed now draws a different, 4-13x SLOWER head cell —
1-2 statements per bar against `prelude_fortspinnung`'s 4-6, where the reversal is a no-op on the
bar's register. The regression is an INTERACTION between step 3 and a pre-existing latent defect,
not a main effect of either. The named candidate — the carrier swap moving the register home
64 <-> 52 — is **REFUTED**: that seam's emitted move is median 6.00, *quieter* than the within-phase
interior median of 7.83, and removing every cross-phase seam from the statistic moves the median by
0.00. **This is the fourth unmeasured premise about our own code refuted by measuring it first.**

**Also settled, and it was an open question rather than a bug hunt:** composing genre
`fortspinnung` at SELF-SIZED length shows `parallel_perfect` and a terminal 4-bar `literal_repeat`,
and it was never established whether those predate step 3. **They predate it entirely.** Measured
6 keys x 3 seeds at `3f775799` (step 3's parent) and at `01f2e3b8`: parallel_perfect 22 vs 22,
literal_repeat 17 vs 17, identical bars, identical emergent lengths, and the `.note` files are
byte-identical. The literal_repeat is structural, not incidental — exactly one per piece, always
voice 0, always "loops a 12-event cell 4x", always in the terminal wheel. The measurement is
sensitive: the same harness caught a real step-3 regression on a different genre (below).

**Step 5 — decide the fate of `s/figreg-trajectory`** on the re-measured evidence, not on the
evidence that existed when it was written.

**Step 6 — the ear, on every one of steps 3-5**, blind A/B against the previous reading, per the
standing protocol: Bob receives the `.note` and nothing else.

### 5.1 · Step 3b's result — a TRADE, stated so the operator can rule on it

Both sides measured on the same 18-piece `prelude_fortspinnung` sweep (6 keys x 3 seeds, 30 bars),
BEFORE = `01f2e3b8` in its own detached worktree, AFTER = the phrase plan, one predicate for both.
No baseline was taken for step 3 and that cost a session; one was taken here first.

| | BEFORE | AFTER | Bach |
|---|---|---|---|
| interior V -> I arrivals / piece | 2 (1-3) | **3 (1-3)** | — |
| **arrival position through the body** | **0.97** | **0.82** | — |
| **share of arrivals in the final quarter** | **0.72** | **0.57** | — |
| bars between consecutive arrivals | 11 | **8** | — |
| root motion: step | 0.373 | 0.332 | 0.381 |
| root motion: third | **0.253** | **0.166** | 0.241 |
| root motion: fifth | **0.166** | **0.295** | 0.178 |
| root motion: same | 0.199 | 0.207 | 0.147 |
| fifth AT a close vs away | — | **0.593 / 0.258** | 0.251 / 0.176 |
| hard errors | 0 | 0 | — |

**What it buys:** the arrivals move off the end and into the body, which is the whole of what step
3b was for, and the punctuation/fabric SPLIT the campaign's section 1.2 describes now exists in our
output for the first time (fifth 2.30x more likely at a close than away; Bach's ratio is 1.43x).

**What it costs:** step 3's fabric was already sitting essentially ON Bach's marginals — step 0.373
against 0.381, third 0.253 against 0.241, fifth 0.166 against 0.178 — and phrasing moves all three
away, taking fifth outside section 4's own ~1.5x band and halving the thirds.

**Why the cost is structural and not a weight to tune.** At ONE CHORD PER BAR an audible interior
close costs a whole barline of fifth motion. Bach's fifth budget survives his own punctuation
because most of his interior closes are prolongations (`1 -> 1`, 92 of 223 IACs) or a V and a I
inside the SAME bar. This engine can do neither: `figuration_spun_gesture.render_spun_span` reads
one grid slot per bar at the downbeat and tiles one invariant cell from it, so a chord change
inside a bar is invisible to the figure that would have to sound it, and a repeated root renders as
a literally repeated bar. The relationship is exact and was verified by prediction: a phrase spends
TWO barlines on punctuation (the close and its approach), so
`fifth ~= (2/L)*0.593 + (1 - 2/L)*0.17`, which predicted 0.339 at the first authored mean length of
5.0 against 0.340 measured. Raising the mean to 8.1 was that model's answer, not a knob — and it
moved the authored length TOWARD the corpus, whose 74 arrival-carrying preludes imply a median 9.9
bars per phrase.

**What would remove the cost is already identified and already closed: row A4's one supported
refinement, "a second chord in the bar ~43% of the time".** That is precisely Bach's cadential
mechanism. Building it means teaching the shared spun orchestrator to read the grid twice a bar,
which is a change to the figure engine and is outside this campaign.

**And one premise of step 3b's brief was refuted on the way:** "the pieces carry no interior
arrivals" is false as stated — the grammar walk already produces a median of 2 interior V -> I
resolutions per piece, with the leading tone raised for free by
`harmonic_planner_resolve._should_force_dominant`. What it does not do is PLACE them: 0.97 of the
way through the body is not an interior arrival, it is the ending. The correct statement of the
defect is placement, not absence.

### 5.2 · The arch's verbatim repeat — both candidate routes MEASURED, both refuted

Deleting the parity arch (§8 #3) exposed the defect it was masking: a non-elaborate spun span
states one invariant cell per chord, so a repeated root is a byte-identical bar, and
`check_prelude_arch_spin_does_not_repeat_bars_verbatim` fails correctly. Two routes were named for
giving the arch per-bar variation *that does not move the register* — make its spans `elaborate`,
or make the anchor cursor continuous across barlines. **Neither is register-free, and neither
closes the defect.**

Method: an 18-piece `wtc_prelude` sweep (C, G, D, F, Am, Em x seeds 1000/1001/1002, 30 bars),
410 spun bars. Each bar is re-seated with the production seat (`figuration_spun_seat._bar_bases`)
and re-rendered through the production `spin_bar_figure`, so the variants differ in exactly one
argument and nothing is re-implemented. The shipped variant reproduces the EMITTED notes on 408 of
410 bars; both misses are minor-key leading tones raised by `spell_and_emit` downstream of this
stage (Am/1000 bar 3, 79 -> 80, `raised={7}`), which applies identically to every variant.

| variant | reg move med | mean | N=1 | N=2 | N=3 | same-root pairs still IDENTICAL | adjacent identical |
|---|---|---|---|---|---|---|---|
| shipped | **2.00** | 2.49 | 2.00 | 2.00 | 2.00 | 259 / 280 | 44 / 44 |
| anchor cursor (route B) | **5.00** | 5.42 | 5.00 | 5.00 | 3.00 | 86 | **0** |
| rhythm only (route A's register-free half) | 2.00 | 2.79 | 2.00 | 2.50 | 3.75 | 149 | 18 |
| full `elaborate` (rhythm + snap) | 2.00 | 2.84 | 2.00 | 2.50 | 3.75 | 149 | 18 |

N = statements the drawn cell fits in the bar; the sweep is `{1: 226, 2: 138, 3: 46}` and
`len(rotation_anchors)` is 3 on all 410 bars.

* **Route B is the parity arch under another name.** It moves the emitted per-bar figure register
  from 2.00 to 5.00 — from just inside Bach's 2.46 to twice it — which is the same statistic, in
  the same direction, at the same magnitude that §8 #3 was deleted for.
* **Route A does not close the defect.** It leaves 18 of 44 adjacent same-root pairs byte-identical
  and it does NOT fix the red test. That test's pair is bars 5 and 10 (both degree 4, gap 5) and
  `bar_rhythm_cell`'s relief period is 3, so neither bar is a relief bar and the two stay
  identical. Verified by rendering that exact pair, not inferred from the period.
* **The `elaborate` bundle buys nothing here.** One boolean gates four behaviours — the per-bar
  rhythm variant (`figuration_spun_bar.py:68`), the strong-beat snap (`:82`), the seam carry
  (`figuration_spun_gesture.py:101,131`) and the raised-pc support exclusion (`:125`). Rhythm-only
  and full-elaborate are identical in EVERY column above, because the snap is keyed on the chord
  root and so changes two same-root bars the same way. Route A cannot be taken without three
  ear-gated changes that measurably do not address the thing it was proposed for.
* **Neither route is register-free at all**, which was the premise both were offered under.
  Rotation changes which statement is TRUNCATED at the barline, so it costs even at N=3 where the
  anchor set is unchanged; augmentation halves the statements that fit and drops whole anchors, so
  it costs at N=2 and N=3. Each is free only in the regime where the bar has nothing to vary.

**Why no figure-layer variation can close it.** *(A third route — the cross-barline run of §8 #5 —
was measured 2026-08-03 and is refuted too; see §5.4. This paragraph is now a RESULT, not an
argument.)* The spun figure's bar is a pure function of (chord
root, drawn cell, seat), and every FIGURATION bar carries exactly one grid slot, so equal roots give
equal bars by construction. The grammar emits equal roots deliberately:
`harmonic_grammar._closing_a_loop` refuses the THIRD bar on a root and keeps the second, because
prolongation is first-class in Bach. Nor can a harmonic constraint rescue the red test — its pair is
a recurrence FIVE bars apart, which no anti-repetition rule over seven diatonic degrees in a
thirteen-bar span can prevent.

**And the corpus says plainly that this is a defect, not a licence.** Measured on the 125-movement
prelude slice (and the WTC-49 as the control), at bar pairs whose downbeat root REPEATS: Bach writes
genuinely different material in **98.67%** of them (WTC-49 97.23%), and a literally identical bar in
**1.16%** (WTC-49 2.77%), against a 0.04% baseline where the root changes. 120 of 125 movements
never restate a bar verbatim at all; the 20 pairs that exist are concentrated in five thin
broken-chord textures (BWV 999/1, 848/1, 922/1, 894/1, 1006/1) whose identical bars carry a median
of 7 notes against 20 for the slice. His root repeats across a barline on 18.78% of prelude bar
pairs / 15.57% of WTC-49 — which independently CONFIRMS §1's 0.147-0.156 on the WTC. Our
`wtc_prelude` sweep restates the bar on **44 of 44** adjacent repeated-root pairs. That is the size
of the gap, and it is why the red test is not to be weakened.
Two caveats travel with the figure, both stated by the measurement: `tHarmony` is a Tier-2
heuristic, and only 62.7% of "repeated root" pairs also share the chord QUALITY — so a third of them
are a quality change over a held root, which is itself a mechanism we do not have. And the downbeat
root is a point sample, which over-counts prolongation and therefore biases the 1.16% UPWARD.
Two negative results worth keeping: Bach's answer is NOT a new inversion (the bass changes *less*
over a prolonged root, 0.834, than over a changed one, 0.881) and NOT a re-voicing of the same
rhythm (rhythm preserved 0.173 over a repeated root against 0.214 over a changed one).

**~~What closes it is row A4's second chord in the bar~~ — REFUTED THE SAME DAY, BY MEASURING IT
BEFORE BUILDING IT (§5.3). Bach makes a second chord LESS likely over a repeated root, not more
(0.388 against 0.423), so conditioning one on repetition would invent a mechanism the corpus
denies, and an unconditioned one at his own rate would leave most identical pairs standing. The
paragraph below is kept as written because being wrong in public is the point of this document;
read §5.3 for what replaced it.** The claim was: two bars on one root differ by their second chord,
and the seat still follows the root, so §1.4's mechanism is untouched. **Refinement of §5.1:** it
says building this
"means teaching the shared spun orchestrator to read the grid twice a bar", which is half of it and
the cheaper half is already built. `plan_harmonic_grid` ALREADY emits half-bar slots — measured, 80
of 580 slots over the sweep — but only in the terminal cadence stamp (bars 31-32 of a 32-bar piece,
degrees 4 then 5, then 5 then 1), never inside a figuration span, and `render_spun_span` reads
`slot_at(onset=bar_start)` once per bar so it could not see them if they were there. So the grid
TYPE and the planner both already carry sub-bar harmony; what is missing is the body planner
choosing to emit it and the orchestrator reading it. **JOB 1 and the phrase grammar's unparking are
therefore the same job** — a scheduling fact neither section had, and the reason no local fix to the
arch was taken.

### 5.3 · Row A4 re-opened: what the second chord actually IS, and what it is NOT

Row A4 was closed on a RATE and nothing else. Building it (operator ruling 2026-08-03, "build row
A4") required the grammar, so the grammar was mined first — 125-movement prelude slice, WTC-48 as
the control, `tHarmony` runs coalesced by root, a second root counted only where it holds at least
one NOTATED BEAT. Five results, and the first two are refutations of this document.

**1. It is NOT the cure for §5.2, and the §5.2 paragraph above is wrong.** The engine's motivating
case was "a prolonged root must not render as an identical bar, so give the bar a second chord".
Bach does the opposite: **P(2+ roots | the downbeat root repeats) = 0.388 (457/1179) against
P(2+ | it changed) = 0.423 (2175/5140)**, z = -2.2. The sign is negative at every threshold tried
(1/16: 0.847 vs 0.942; 1/8: 0.590 vs 0.691; 1/4: 0.231 vs 0.330) and in the within-movement paired
test (45 movements, median difference -0.057, repeat higher in only 16 of 45). A prolonged root is
where he moves the harmony LEAST. So the engine must not condition a second chord on repetition,
and an unconditioned one at his own rate would leave the majority of identical bars standing.
**Fifth premise of this campaign refuted by measuring it first, and the first one that was mine.**

**2. The row's own two numbers come from two different readings.** "WTC 1.61 roots/bar" reproduces
only WITHOUT coalescing consecutive same-root spans (1.622) — and that reading gives 33.4%
two-or-more, not 43%. With coalescing it is 1.761 roots/bar and 42.7%. Both numbers are in row A4
as if from one predicate; they are not.

**3. "~43%, a two-state choice" does not survive as an AUTHORING model.** The 43% is a knife-edge
on one predicate, not a plateau — 94.3% at any overlap, 78.6% at 1/8, **41.7% at one beat**, 34.9%
at a quarter, 8.0% at a half. It is governed by METRE rather than texture, because the beat
threshold means different things per metre: 2/2 0.105, 3/4 0.243, 4/4 0.419, 3/8 0.430, 6/8 0.830,
9/8 0.890, 12/16 0.964 (by actuator count it is flat, 0.314-0.461, so it is not note density).
And it is POOLED: per-movement P(2+) has median 0.359, p10 0.107, p90 0.868, spanning 0.000 to
1.000 over 123 movements. **A per-bar coin at p = 0.43 reproduces the corpus mean and no individual
prelude.** Harmonic rhythm is a property of the PIECE, drawn once, not a per-bar two-state flip.

**4. It lands on the next BEAT, not the bar midpoint** — which refutes the obvious implementation
(`start + bl/2`, the split `_cadence_bar_protos` already uses). Only 15.8% of second roots start at
exactly 0.5 of the bar (WTC 11.8%); 26.5% start one beat after the barline, 18.8% two beats, and
59.0% land on an integer beat. The midpoint stands out only where it coincides with a beat — 4/4
0.245 (statistically tied with beat 2 at 0.234), 2/2 0.324 — and collapses elsewhere: 3/4 0.107,
3/2 0.143, 12/8 0.066, 9/8 0.038, 12/16 0.000.

**5. What IS buildable, and cheaply.** The within-bar move is the same alphabet re-weighted, not a
new grammar: step 0.314 / third 0.344 / fifth 0.299 / tritone 0.044, against the bar-to-bar
(excluding `same`) 0.419 / 0.291 / 0.243 / 0.048 — ratios 1.23x fifth, 1.18x third, 0.75x step.
chi2(3df) = 66.8 against 16.3 critical at p = .001, so the re-weighting is real, but
`planner/harmonic_grammar.py` keeps its classes, its fold and its direction rule and needs ONE
extra weight row. And its FUNCTION is a hand-off, not a preparation: chord 2 IS the next downbeat's
root in 26.2% of two-root bars against chord 1's 14.0% (WTC 30.4% vs 10.6%, a 2.9x lift), while
chord 2 being the DOMINANT of the next downbeat is 14.8% against 12.6% — inside noise. The second
chord arrives EARLY at the next bar's harmony; it does not approach it with a V.

**The confound that caps all of the above: 57.1% of the qualifying chord spans rest on a template
fit <= 0.667 — a bare two-pitch-class dyad matched to a triad**, which is the very defect that
closed row A2 (`tHarmony.function` unusable, 68% of `other` a chord-identification artefact). A
passing dyad names a spurious root, so **every second-chord figure here is an UPPER bound**.
Filtering to fit >= 0.75 moves the within-bar fifth share 0.299 -> 0.455 and destroys coverage
(613 of 6443 bars), so it is directional only. Row A2 declined to build on this column; row A4
rests on the same column one level down, and that should be weighed before anything is built.
Two further construction confounds: the final bar survives in 1 movement of 125 (`_close_spans`
ends the last chord at the last slice's onset) and bar 1 in 36 of 125 (a monophonic opening names
no chord at the downbeat).

**And what Bach's answer to a prolonged root actually is, since it is not a second chord.** From
§5.2's measurement: 98.67% genuinely different material, not a new inversion (the bass moves LESS
over a held root than a changed one), not a re-voiced rhythm (preserved 0.173 against 0.214), note
count differing in 76.9%. Within the bar the one same-root mechanism that is real is the BASS —
27.5% of one-root bars carry two or more raw spans, and of those `bass_pc` changes in 50.2% and
`inversion` in 47.7% (the 84.3% quality-change figure is an artefact: `interpret_harmony.segment()`
coalesces on (root, quality), so two same-root spans MUST differ in quality). That is roughly 14%
of one-root bars. **He simply composes a different bar.** Our engine tiles one invariant cell per
chord; that is a different generative model, and no single mechanism inside it reproduces
"different material". This is the honest statement of the gap, and it is bigger than a knob.

### 5.4 · The cross-barline run measured — the THIRD route, and the figure layer is now exhausted

§8 #5 named one candidate that had never been measured: *"let a long cell RUN across barlines
instead of restarting it each bar, which would also vary the bar for free"*. It is measured, and
**"for free" is false in every reading.** With this, all three routes ever named for giving a
non-elaborate spun span per-bar variation are measured and refuted, and §5.2's "no figure-layer
variation can close it" stops being an argument and becomes a result.

"Run across the barline" is ambiguous, and the ambiguity is exactly where the cost hides, so three
readings were built. `spin_bar_figure` sets `t = bar_start; s = 0` every bar; a variant is defined
by which of those two it carries across the barline, and whether the final statement is still
truncated at `bar_end`.

| variant | cell index `k` | anchor index `s` | truncated at the bar line |
|---|---|---|---|
| shipped | resets | resets | yes |
| **C1a** | CARRIES | resets | yes |
| C1b | CARRIES | CARRIES | yes |
| **C2** (the literal reading) | CARRIES | CARRIES | no — truncated at the SPAN end only |

Same harness as §5.2 and the same predicates, re-derived independently: the 18-piece `wtc_prelude`
sweep (C, G, D, F, Am, Em x seeds 1000/1001/1002, 30 bars), 410 spun bars re-seated with
`figuration_spun_seat._bar_bases` and re-rendered through the production spin. Calibration is
exact — the shipped row reproduces the emitted notes on **408 of 410** bars, the statements-per-bar
regime reads **{1: 226, 2: 138, 3: 46}**, and the identical-pair columns read **259/280** and
**44/44**, every one of them §5.2's own recorded figure. The new rows extend that table:

| variant | reg move med | mean | N=1 | N=2 | N=3 | same-root pairs still IDENTICAL | adjacent identical |
|---|---|---|---|---|---|---|---|
| shipped | **2.00** | 2.49 | 2.00 | 2.00 | 2.00 | 259 / 280 | 44 / 44 |
| **C1a** | **2.00** | 3.07 | 2.00 | **3.00** | 2.00 | 113 / 280 | 12 / 44 |
| C1b | **3.00** | 3.93 | 3.00 | 3.00 | 3.00 | 23 / 280 | 4 / 44 |
| **C2** | **3.50** | 3.61 | 3.00 | 4.00 | 3.00 | 2 / 280 | **0 / 44** |

**C1a — the register-safe reading — fails on three counts.**

* **It is not register-free, and §6's own standing check is what catches it.** The aggregate median
  holds at 2.00, which is precisely the trap that check exists for ("measured per statements-per-bar
  regime, not in aggregate"): at **N=2 it reads 3.00 against a shipped 2.00**, the mean rises
  2.49 -> 3.07, and octave-scale events (a per-bar move >= 8 semitones) go **4/356 -> 20/356, a 5x
  multiplication**, with the worst move 10.5 -> 13.0. Route A failed this check the same way.
* **It does not fix the red test.** `check_prelude_arch_spin_does_not_repeat_bars_verbatim` stays
  red, and the reason is arithmetic rather than luck (below).
* **It is exactly INERT on 26 of the 50 mined head gestures (52%)** — those bars stay byte-identical
  to shipped. P(inert) is 53.5% for a major piece and 42.9% for a minor one. A cure that is a coin
  flip on the seed's draw is not a cure.

**The inertness mechanism, and a predicate of my own refuted on the way.** The first reading was
"C1a is inert when the cell span DIVIDES the bar" — 22 of 50 gestures. That predicate is **wrong and
it understates the inert set**, which the red test's own cell demonstrates. That cell is
`span = 11/32`, four notes, so 2.909 statements fit a 4/4 bar and it is not a bar divisor; yet the
bar consumes exactly **TWELVE** notes, 12 % 4 == 0, and `k` returns to 0 at every single barline.
The truncated final note still ADVANCES the index, so the real condition is *"the bar ends inside
the last note of a statement"*, which is far wider than divisibility. Simulating the actual loop
over the pool gives 26, not 22. Measured, printed bar by bar (bars 5-14 of C/1000/32), not inferred.

**C2 — the literal reading — closes the defect completely and is not adoptable.** It takes adjacent
identical pairs to **0/44** and same-root pairs to 2/280, and it passes the red test. It pays twice:
the register median goes 2.00 -> 3.50 with octave-scale events at 10.1%, and, decisively,
**736 of 1,892 figure notes — 38.9% — sound over a chord they were not seated for.** A statement
that crosses a barline carries the previous chord's pitches into the new one. That is the cost
§8 #5 predicted ("a statement straddling a chord change, which is the thing the current tiling
exists to avoid") and it is a categorically worse defect than a repeated bar: a repeated bar is
dull, an unmoored 39% is wrong. C1b sits between the two and is dominated by both.

**What this settles.** Every route that keeps the bar seated at its own chord and opening on its own
anchor can only PERMUTE material inside the bar, and over a 4-note cell tiled twelve times that
permutation has a fixed point on half the vocabulary. Every route that breaks the per-bar reseat
buys its difference by moving the register (B, C1b) or by unmooring the harmony (C2). There is no
third kind of move available at this layer. §5.3's closing sentence — *"He simply composes a
different bar... it is bigger than a knob"* — is now demonstrated rather than asserted, and §8 #5's
alternative is closed with it.

**Sixth premise refuted by measuring it first, and the second one that was mine.**

### 5.5 · Row A8 attempted — the headline WITHDRAWN, and the gap is blocked on chord identification

With the figure layer exhausted (§5.4) the operator ruled the architectural gap the next target,
so row A8 was posed: **in a texture that actually tiles, what differs between two Bach bars on the
same chord?** §5.2 had established what he does *not* do; nobody had asked what he *does*.

**The headline this produced is WITHDRAWN. It was measured without a null, and it has no contrast.**

The design: restrict to movements that tile (modal per-bar rhythm signature covering >= 0.70 of
bars — 12 of 126 preludes, 8 of 49 WTC-49), take the figure actuator, and partition every same-root
bar pair by a strict decision tree — identical / note count / rhythm / octave re-voicing /
transposition / recomposed. Two readings were written independently, as §3.1 requires, and they
agreed to within a point on every class (recomposed 72.3% against 71.9%, transposition 1.9% against
2.0%, N 1687 against 1702). The reported result was *"given the rhythm is held, Bach recomposes the
bar's pitches ~92% of the time and transposes it ~2%"*, with transposition — the one relationship
our engine can express — at **0.0%** between adjacent bars.

**An adversarial pass then took the null that neither reading had, and it kills the headline.**
Comparing each class's root-matched share against its share over ALL bar pairs, any root:

| class | root-matched | any pair | LIFT |
|---|---|---|---|
| identical | 0.0385 | 0.0098 | **3.92** |
| octave re-voicing | 0.0030 | 0.0009 | **3.25** |
| note count | 0.2122 | 0.2192 | 0.97 |
| rhythm | 0.0041 | 0.0071 | 0.59 |
| transposition | 0.0190 | 0.0172 | 1.10 |
| **recomposed** | **0.7232** | **0.7458** | **0.97** |

Re-derived here with a third implementation, and it holds at every threshold and on the WTC-49
control (recomposed lift 0.99 / 0.97 / 0.97 / 0.98). **Conditioning on an equal downbeat root does
not raise the recomposed share at all — it is simply the base rate for any two bars of these
movements.** A partition whose dominant class has a lift of 0.97 measures the corpus's general
variety, not its response to a repeated chord. The way of working says take a baseline before
claiming a delta; I took one on the engine side (§5.4's shipped row) and not on the corpus side.

**What survives, and it is thin but real.** Only two classes carry lift, and both hold under
leave-one-out on the movement supplying 30.3% of the pairs (BWV 869): `identical` 3.92 pooled,
**2.18** without 869 and 4.00–4.87 without any other, present in **9 of the 12** movements with
per-movement lifts 1.33–7.14; and `octave re-voicing` 3.25 pooled, 2.86–4.22 under leave-one-out
and **independent of 869**, which contributes none. So the one thing a repeated root predicts, that
our engine does not do, is **re-registration by the octave** — and that is register, where §5.2's
route B already measured badly. Everything else is chance.

**Why the row cannot be pushed further on this corpus, which is the actual finding.**

* **The pairing key has no contrast because the chord layer is too fine.** A kept bar carries a mean
  of **3.88 distinct `tHarmony` roots** (range 0–10; only 27 of 451 bars carry exactly one), because
  the template fitter names a chord per passing sonority. So "same downbeat root" barely constrains
  the bar's harmony — verified concretely on BWV 846, whose bars 2, 5 and 9 all carry the label
  root = C while sounding Dm7/C, an A-minor region and C. Tightening the key to
  `(root_pc, quality, bass_pc)` leaves recomposed dominant at 0.61 and quadruples identical to 0.16;
  tightening it to the full in-bar root sequence inverts the result but is circular, because
  `tHarmony` is DERIVED from the notes, so pairing bars by their derived harmony preferentially
  selects identical bars. **There is no clean key available.** This is the same confound that closed
  row A2 and caps row A4 (§5.3: 57.1% of qualifying spans rest on a template fit <= 0.667), now
  reached from a third direction.
* **The "tiling subset" does not select the texture it names.** It selects a constant NOTE-VALUE
  stream. BWV 869 — 30.3% of the pairs — is eight straight quavers of a freely composed continuo
  line, not a running invariant figure; BWV 896 likewise. Meanwhile BWV 848, which genuinely tiles
  (bars 2-5 are literally `[78,73,78,73,78,73]` transposed), is EXCLUDED at 0.53, because it tiles
  for two-thirds of its length and a whole-movement filter cannot see that. A per-SECTION filter is
  what the question needs.
* **The threshold is a knife-edge, and the earlier "plateau" claim was an artefact of sampling it
  only at 0.5/0.6/0.7/0.8/0.9.** A fine sweep moves the headline **-14.5 / +4.5 points** for a
  +-0.03 move, with an 11.2-point jump at 0.68 caused by dropping ONE movement; at the largest
  natural break in the distribution (~0.62) the answer is recomposed 0.569 against note count 0.365,
  a materially different picture. The WTC-49 control genuinely is flat, and that flatness was
  wrongly generalised onto the prelude slice.
* **`rhythm` at 0.4% is near-tautological**: 77.1% of root-matched pairs are modal-vs-modal by
  construction, because the subset is selected BY rhythm invariance.

**Verdict: row A8 is BLOCKED, not answered, and what blocks it is the chord-identification layer.**
The architectural gap is real — §5.4 closed the figure layer independently of any of this — but it
cannot be *characterised* against a harmony column that names 3.88 chords per bar and whose
downbeat sample carries a lift of 0.97. The two candidate targets are therefore not alternatives:
**the chord layer is the prerequisite of the architectural one.** That is a scheduling fact this
document did not have, and it was bought by a refuted measurement rather than by argument.

**Seventh premise refuted by measuring it first, and the third that was mine — the first, though,
that was refuted by a null I should have taken myself and did not.**

### 5.6 · The chord-identification layer — root cause, measured on ground truth

Ruled the next target 2026-08-03 on §5.5's evidence. This is the analysis; nothing is built yet.

**The calibration is BWV 846/1, because it removes all argument.** Thirty-five bars whose harmony
every edition and every analysis reads as ONE chord per bar. The corpus analyses it as
**293 spans over 35 bars — 8.37 per bar, an 8.4x over-segmentation — across 10 distinct roots.**

Corpus-wide the same defect, on three independent statistics:

| statistic | prelude slice | whole corpus |
|---|---|---|
| `tHarmony` rows | 59,393 | 688,279 |
| fit **exactly 0.667** — the bare-dyad signature | **51.2%** | **43.6%** |
| fit <= 0.667 | 66.6% | 58.5% |
| median span | **0.0625 whole notes = one SIXTEENTH** | — |
| spans shorter than a quarter note | **93.2%** | — |
| spans per bar, per movement | p10 4.69 · **median 9.50** · p90 14.95 | — |
| movements at <= 1.5 spans/bar (a plausible harmonic rhythm) | **2 of 125** | — |

Against row A4's own measurement of the true harmonic rhythm — ~1 chord per bar, ~1.76 with a
second chord — the identifier over-segments by **6-9x**. The unit it calls a chord is a sixteenth.
Note this is WORSE than §5.3 recorded: its 57.1% was a filtered subset, and the unfiltered
prelude figure is 66.6%.

**The root cause is a circular pipeline, and it is structural rather than a mis-tuned constant.**

1. `decorate_slices` salami-slices the movement — a new `tSlice` at every vertical change.
2. `interpret_harmony.segment` calls `interpret_chords.best_chord` on **every** slice's raw
   pitch-class set, passing tones included.
3. `best_chord` is **memoryless and context-free**: 12 roots x 9 templates, best Jaccard fit,
   floor 0.34. It knows no key, no metre, no previous chord, no note duration.
4. Consecutive slices coalesce only when they share `(root, quality)`, so any passing tone that
   flips the argmax **breaks the span**.
5. Only afterwards does T3 (`interpret_roles` -> `interpret_nct`) classify notes as chord tone or
   passing — **against the chords the passing tones helped to name.**

**And in the very texture this campaign is about, the full triad never sounds at once.** A broken-
chord prelude states one or two notes at a time, so every slice is a dyad and every chord is
inferred from one: `{C,E}`, `{C,G}` and `{E,G}` all score 0.667 against C major. Worse, `{E,G}` ties
C major with E minor at 0.667 and is decided by the template ORDER and the `-root` tie-break — so
on a two-note slice the answer is chosen by iteration order, not by music. That is §5.3's already-
recorded "29.4% of `other` is `augmented`, from a transposition-DEPENDENT tie-break", generalised:
it is not a quirk of one quality, it is what the scorer does whenever the sonority is sparse.
BWV 846's own bar 1 illustrates it exactly — correctly named C major, at fit 0.667, because no
instant of that bar contains more than two of its three notes.

**Why this is the prerequisite, and not a fourth thing to do.** One cause explains three campaign
rows that failed independently: **A2** (`function` unusable, `other` 23.7%, 68% of it a chord-
identification artefact), **A4** (every second-chord figure an upper bound, 57.1% low fit), and
**A8** (§5.5 — the downbeat root carries a lift of 0.97 because a bar holds 3.88 roots). Three
rows, three directions, one layer.

**What the goal requires that the present approach does not address** (CLAUDE.md, Designing):

* Harmony is the pitch content of a SPAN, not of an instant. Any repair must aggregate pitch
  classes over a candidate window with **duration and metric weight**, so a sixteenth passing tone
  cannot outvote a half-note chord tone. The present scorer weights every note equally and every
  instant separately.
* The window has to come from somewhere. Row A4 says the corpus's own answer is ~1 chord per bar
  with a second on a BEAT 43% of the time (§5.3 #4: 59.0% of second roots land on an integer beat,
  only 15.8% at the bar midpoint) — so **the beat is the natural candidate grid**, and the bar the
  natural default.
* Context is needed and is only partly available. The local key would disambiguate a dyad, but
  `tKeyArea` is unusable (§2.2: confidence max 0.4 corpus-wide, 78% at <= 0.1). What IS available
  is the **catalogue home key**, carried by 1,178 of 1,230 movements
  ([#0255](../../workflow/findings/0255-harness-never-selects-the-movement-key-then-calls-it-noise.md)).
  A repair that assumes a working key-area layer would be building on the same sand.
* Ties must stop being resolved by iteration order. A sparse set is genuinely under-determined;
  the honest answer is a **withheld or low-confidence** label, which the Tier-2 contract already
  supports, not a confident arbitrary one.

**Cost, stated before anything is written.** Only `src/corpus/tools/canonical/` may write
`canonical.db`, so this is a full `build_canonical.cmd` from the MAIN checkout behind the mandatory
`canonical_certify` gate — and the T2 pass is separately invocable (`interpret_all` rebuilds the
Tier-2 tables from an existing corpus), so the cost is one interpret pass, not a re-import of 1,884
sources. Downstream: every mined Bach artefact keyed on harmony is invalidated and must be
re-mined, and rows A2, A4 and A8 are all re-run against the new column before anything is built on
them.

### 5.7 · The design, SIMULATED before it was proposed

Operator ruling 2026-08-03: *design first, no code*. Every element below was modelled in a
read-only scratchpad against the real corpus before it was written down, because a plausible,
musically-sensible, unmeasured design premise is what has died seven times in this campaign.
**Two of the six elements exist only because the simulation refuted the first draft.**

| # | element | why, and what it bought |
|---|---|---|
| 1 | the window is the notated **BEAT**, not the vertical slice | row A4: 59.0% of second roots land on an integer beat, only 15.8% at the bar midpoint |
| 2 | a pitch class weighs the **DURATION it sounds inside the window** | a sixteenth passing tone cannot outvote a half-note chord tone; the shipped scorer weights every note equally and every instant separately |
| 3 | score = **weighted precision x unweighted recall** against each (root, quality) | precision = the share of window mass the template explains, recall = template members actually present, so a dyad cannot reach 1.0 against a triad |
| 4 | **coalesce on ROOT, then decide the QUALITY once** over the merged span | **added after the simulation reproduced the very defect being repaired** (below) |
| 5 | an **ambiguous window does not break a span** — absorbed when its neighbours share a root | harmony continues through an ambiguous instant; only a changed root is a boundary |
| 6 | **withhold** below a score floor, or when the best rival at a DIFFERENT root is within a margin | a sparse set is genuinely under-determined; the Tier-2 contract already supports saying so |

**Element 4 exists because the first draft committed the defect it was written to fix.** With
elements 1-3 and 6 alone, BWV 846 fell from 8.37 spans/bar to 1.86 — but bar 2 read
`D dom7 / D minor7 / D dom7 / D minor7` and bar 3 `G major / G dom7 / G major / G dom7`. On beats
where the third is absent the two templates TIE — same present set, same precision, same recall —
and the tie fell to **template iteration order**, which is exactly §5.6's diagnosis of the shipped
scorer, re-committed one layer up. The margin test missed it because it compared only rivals at a
different ROOT. The musical statement is *"the root is D, the quality is under-determined on this
beat"*, so the quality is decided once over the whole run, where the third is present somewhere.

**Measured on the calibration that removes all argument:**

| variant | BWV 846/1, 35 bars | against ground truth ~1.0/bar |
|---|---|---|
| shipped | 293 spans = **8.37**/bar | 8.4x over |
| elements 1-3, 6 only | 65 = 1.86/bar | 1.9x over |
| + element 5 alone | 65 = 1.86/bar | does nothing on its own |
| + element 4 (root-first) | 38 = 1.09/bar | 1.1x |
| **+ both — the proposal** | **34 = 0.97/bar** | **on it** |

It reads BWV 846 bars 1-12 as **C · Dm7 · G7 · C · Am · D7 · G · Cmaj7 · Am7 · D7 · G · Edim7**,
each at confidence 1.0 — the piece's actual harmony, one chord per bar.

**Across the 123 measurable preludes**, and this is where the honesty is owed:

| | p10 | median | p90 | movements at <= 1.5/bar |
|---|---|---|---|---|
| shipped | 4.69 | **9.50** | 14.95 | 2 / 125 |
| proposed, margin 0 | 1.57 | **2.53** | 3.89 | 10 / 123 |
| proposed, margin 0.05 | 0.90 | **1.72** | 3.05 | 47 / 123 |
| withheld windows, margin 0 | 1.2% | **6.9%** | 33.1% | — |
| withheld windows, margin 0.05 | 14.6% | **34.6%** | 60.4% | — |

**The margin is not a free improvement — it trades segmentation against COVERAGE.** Going 0 ->
0.05 buys 2.53 -> 1.72 spans/bar and pays 6.9% -> 34.6% withheld; the floor barely matters beside
it (2.78-3.26 across 0.45-0.65 at margin 0). A design leaning on the margin is buying its number
with silence, and that is to be stated rather than presented as accuracy. What is NOT a trade is
the rest: window + weighting + root-first coalescing gives **9.50 -> 2.53 at 6.9% withheld**.

~~**...at 6.9% withheld**~~ **CORRECTED IN §5.8, found when the identifier was BUILT:** the
margin-0 rows above were measured with an exact root tie RESOLVED BY ARGMAX ORDER — the §5.6
defect at the root level, the same slip element 4 caught at the quality level — and "withheld"
counted nameless windows, not uncovered coverage. The design's own rule ("ties must stop being
resolved by iteration order") withholds them, and the honest margin-0 price is **median 2.01
spans/bar at 23.5% median uncovered** (§5.8). Every gate above survives the correction.

**One cross-validation worth recording:** at margin 0.05 the slice median is **1.72 roots/bar**
against row A4's independently measured **1.76**. Two unrelated measurements, one number.

**A knob measured and DROPPED:** a metric boost on the window's own downbeat changed BWV 846 by
nothing at all (65 spans at boost 1.0 and at 2.0). It is not in the design — an unused knob is a
future unmeasured premise.

**The falsifiable checks, each with the fixture it must reject (E007).**

| check | fails today because | reject fixture |
|---|---|---|
| BWV 846/1 yields <= 1.3 chord spans per bar | it yields 8.37 | today's build |
| BWV 846/1 bars 1-12 read C, Dm7, G7, C, Am, D7, G, Cmaj7, Am7, D7, G, Edim7 | today's build gives 10 distinct roots over those bars and alternates within them | today's build |
| no chord span is shorter than one notated beat | the median span is a SIXTEENTH; 93.2% are under a quarter | today's build |
| the quality does not alternate inside a run of one root | the first simulation gave `D dom7 / D minor7 / D dom7 / D minor7` in bar 2 | that simulation, kept as the fixture |
| corpus-wide, spans at fit exactly 0.667 fall below 0.10 | it is 43.6% corpus-wide and 51.2% on preludes | today's build |
| the withheld share is REPORTED per movement and `canonical_certify` fails outside a declared band | nothing is withheld today, so nothing bounds it | a build that "improves" by naming almost nothing |

That last check is what keeps this honest: the identifier may not buy its segmentation number with
silence, so the silence is gated too.

**Deliberately left open for the build.** The margin value — the trade above is the operator's to
rule on, by ear on downstream output, not by metric; whether compound metres should window on the
dotted beat rather than the notated one; and whether the catalogue home key (#0255, on 1,178 of
1,230 movements) should break a residual root tie, which was **not** simulated and must not be
assumed to help.

### 5.8 · The identifier BUILT — and the simulation's margin-0 row corrected (2026-08-04)

Branch `s/chordid`. The six elements are production code: `interpret_chords` scores a
duration-weighted pitch-class profile (weighted precision x unweighted recall, root and quality
decided separately); `interpret_harmony` lays the beat grid off the movement's own `MetreMap` —
the same authority that assigned `tNote.bar`/`beat`, so the two cannot drift — calls a root per
window, coalesces on root, decides the quality once per run, absorbs ambiguous interiors and
withholds the rest; `interpret_tonal` feeds it decorated notes instead of `tSlice` and reports
the window arithmetic (`method` = `beatwindow+keyarea`, `INTERPRET_VERSION` 3.0.0). The substrate
change is measured as neutral: slice-extended profiles read 2.00 spans/bar at 24.8% uncovered
against the notes-IOI 2.01 at 23.5% on the same slice — and notes are the honest axis, since a
slice paints its pitches over the rest that follows it.

**The build refuted one number in §5.7, by the campaign's own method (two readings + an
adversarial pass; eighth premise, second caught before shipping).** Production withholding read
23.5% median where the table above said 6.9%. Not the substrate (measured, above). The withheld
anatomy on the prelude slice at floor 0.55/margin 0: **6,878 of 9,176 withheld windows — 75% —
are EXACT root ties** (a bare third fits two roots at exactly 2/3), 1,003 floor-fails, 1,256
singletons, 39 silent. Re-running the sweep with ties resolved by argmax order reproduces the
§5.7 row (floor 0.55-0.60 -> median 2.44-2.77 at 4.6-9.2% nameless; the recorded 2.53 at 6.9%
sits inside it): **the simulation's margin-0 implementation let an exact tie through to the
lowest root — iteration order, §5.6's own diagnosis — and its "withheld" counted nameless
windows, not uncovered coverage.** For a campaign whose deliverable is root-motion statistics,
naming every ambiguous third by pitch-class order would bias the marginals at the source, so the
production identifier withholds the tie and pays the coverage honestly.

**Production numbers (clone of the 2026-08-03 corpus, prelude slice = genre-resolved 127
movements, 126 measurable).** BWV 846/1: **35 spans over 35 bars = 1.00/bar** (the simulation
said 34 = 0.97 — one span of model-vs-production drift), **bars 1-12 read C, Dm7, G7, C, Am,
D7, G, Cmaj7, Am7, D7, G, E-diminished, every span at confidence 1.0**, against the shipped
293 = 8.37. The twelfth chord is the one amendment to §5.7's ruled progression, and its
mechanism is worth the record: the bar's full-sonority beats hold {C#,E,G,A#}, and **a
diminished seventh is SYMMETRIC — all four roots tie at exactly 1.0**, so those windows are
withheld and absorbed, and the unambiguous E-triad beats (1.0 against a 0.75 rival) carry the
span. The simulation's `Edim7` was the absorbed windows voting the seventh in — the same
absorbed-evidence mechanism the adversarial pass refuted (below), producing a right-looking
label by the wrong route. The slice, shipped -> built:

| | p10 | median | p90 | movements at <= 1.5/bar | uncovered med | p90 |
|---|---|---|---|---|---|---|
| shipped | 4.69 | **9.50** | 14.95 | 2 / 125 | — | — |
| built, floor 0.55, margin 0 | 1.12 | **2.01** | 3.19 | 39 / 126 | **23.5%** | 45.4% |
| built, floor 0.55, margin 0.05 | 1.09 | 1.91 | 3.05 | 43 / 126 | 25.8% | 47.0% |

The floor is flat across 0.34-0.50 (the window scores are quantised: 1/3, 1/2, 2/3, 3/4, 1) and
steps only where it crosses 1/2; **0.55 is shipped** because a bare `{C,D}` scoring 1/2 must not
name Dm7. **Margin 0 is shipped**; with ties already withheld the margin knob now moves little
(2.01 -> 1.91 for +2.3 points of silence) and stays the operator's, by ear.

**What the tie measurement buys the OPEN home-key question:** 75% of the withheld coverage is
exact ties, so the un-simulated #0255 tie-break (catalogue home key chooses between two tied
roots) now has a measured ceiling on what it could recover — most of the 23.5%. Still not built,
still not assumed; it is now the obvious next lever if the operator wants the coverage back.

**The checks landed** (E007): the pure arithmetic in `tests/corpus/interpret_harmony_test.py`
(salami bar, per-window quality alternation, tie-as-evidence, dyad cap, absorb-vs-split,
floor/margin withholding — each with its inline reject); the corpus clauses in
`certify_harmony.py` wired into invariant 14 (span >= one notated beat, adjacent same-root rows
forbidden, dyad-signature share < 0.10 armed at 1,000 rows, BWV 846/1 <= 1.3 spans/bar + the
12-bar progression, and the withholding band — reported per movement, corpus-wide ceiling
**0.35** against an honest 25.7% mass-weighted), with certify reject fixtures in
`certify_interpret_test.py`.
The pre-5.7 corpus is the standing reject fixture for four of the six: a DB interpreted by the
old pass fails the new gate until `interpret_all` re-runs.

**The full pass, run on a clone of the 2026-08-03 corpus (2026-08-04), and
`canonical_certify` GREEN over it — 0 violations with all six clauses armed.** tHarmony
688,279 -> **162,461 spans** (4.2x coarser); 325,264 beat windows, 66.3% named + 5.7% absorbed
= **72.0% covered by window count, 74.3% by mass** (the certify band reads the mass);
`unplaced` **0** (a beat-aligned span never opens before the first key area); 19,750 runs
(12.2%) carry a template-order quality tie — root solid, third never stated by a named
window — of which the pure-dyad residue at confidence exactly 0.667 is **3.61%** against the
10% gate and the retired 43.6%. The dropped-coverage tail is honest music, not a defect: the
per-movement band idea died on measurement (p99 84.1%, and the 100%-withheld movements are the
four tiny BWV 1087 canons plus the monophonic BWV 1002 Double, whose beats genuinely name no
chord — the retired scorer "named" one per lone pitch there), which is why the declared band is
corpus-wide with the per-movement shares reported beside it, worst movements named. T3 roles
rebuilt against the new column: 2,006,242 notes, 19,965 suspensions, 97 movements withheld
(92 no-metre + the 5 above) — and the `chord_pcs_at` epsilon fix below dropped the R015
flagged count **87,555 -> 57,906**: the notes at withheld-gap edges were being judged against
a chord that had already ended.

**The adversarial pass on the build itself found four defects, all fixed before the gate**
(the two-readings-plus-adversary standard, applied to the code this time): (1) the merged-run
quality vote included ABSORBED windows, so a withheld root-tied dyad could outvote the named
windows' unanimous third and flip a C-major run to C minor — the quality and confidence are now
decided over the run's NAMED windows only, absorbed windows contribute coverage and never
evidence; (2) `interpret_nct_context.chord_pcs_at`'s end epsilon leaned outward (`end + eps`),
harmless under gap-free tiling and wrong against a real withheld gap — a note attacking exactly
at a span end bordering a gap read the EXPIRED chord; flipped to half-open `[onset, end)`;
(3) the synthetic certify fixture registers as BWV 846 ordinal 1, so the calibration gate fired
twelve spurious violations on every fixture corpus and made the reject battery's
silence-assert vacuous — the gate now skips an 846/1 shorter than its twelve calibration bars;
(4) the run-dates reject test's MIN(ID) tamper rewrote the fixture's now-single tHarmony row —
retargeted at tNoteRole. One measured non-defect stands recorded: a span's stored confidence
can sit below the WINDOW floor (the floor gates windows, not merged runs) and nothing
downstream thresholds it; known, unbounded by design.

**Infrastructure follow-on, ruled during review (2026-08-04, same branch): the corpus build
is SMART and IDEMPOTENT, and staleness is now impossible to consume silently.** Reviewing this
build's cost note ("one interpret pass, run it after the merge") exposed the hole it stood in:
the interpret pass carried no version stamp, so neither certify nor the analysis engine could
tell a current Tier-2 layer from one the code had moved past — a post-merge mine would have
consumed the 8.37-spans/bar column without a word. Closed at all four layers: `interpret_all`
stamps `tDerivation` (`interpret/<version>`, single row, replaced per run); certify's
invariant 14 demands the stamp exist, be single, and match the certifying code
(`certify_snapshot`); the analysis engine refuses a stale stamp at phase 1
(`corpus_provenance.require_current_interpret`); and `build_canonical.cmd` became the one
converging front door (`canonical_currency.build_plan` + `converge`) — run it any time, it
redoes only the stale suffix, deletes only a provably stale corpus, refuses journal sidecars,
and ends on certify every time. Validated on the clone: first run planned
`INTERPRET -- stamped NEVER against code 3.0.0` and ran one pass; the second read
`CURRENT -- nothing to run`. `src/analysis/_readme.md` was rewritten in the same commit — it
still described decoration/interpret/certify as living INSIDE the analysis package, an
architecture retired with the entity model.

**And one fault the stamp itself would have spawned, caught in review before it shipped:**
`assert_same_corpus` compares the FULL corpus stamp for exact equality, so an interpret stamp
inside the identity would have invalidated every id-carrying artefact on every re-interpret —
including the fresh 2026-08-04 inventions mine, whose ids are untouched by Tier-2. Identity
and currency are two axes with two instruments now: `stamp_of` EXCLUDES the interpret pass
(identity = the Tier-1 generations that move ids and notes), the phase-1 gate enforces
interpret currency at mine time, and the run record carries the interpret stamp BESIDE the
identity for forensics.

**Unchanged opens:** compound metres window on the notated beat (the dotted-beat question
stands); the home-key tie-break (above); the margin (the operator's, with the corrected trade
table). **Downstream unchanged:** every harmony-keyed mined artefact is invalidated once the
main DB is re-interpreted, and rows A2, A4 and A8 re-run against the new column before anything
is built on them — A4's 1.76 roots/bar corroboration now reads against 2.01 at margin 0, closer
than the shipped 9.50 by a factor of 30 but no longer the two-readings-one-number coincidence
§5.7 recorded.

---

## 6. The checks at every step

Each is falsifiable, fails today, and ships with the fixture it must reject (E007).

| step | check | fails today because | reject fixture |
|---|---|---|---|
| 0 | no sustained vertical interval between the two hands is under the ruled clearance in a spun span | `prelude_fortspinnung` G/1000 bar 15 is 2 st; Dm/1000 bar 13 is 3 st | those two bars |
| 1 | the cadence detector agrees with a hand-check on 10 preludes, and finds a final cadence in every piece | it finds confident cadences in 29 of 49 | a prelude whose final cadence it misses |
| 2 | `function` labels `other` <= 0.05 and every detected PAC is labelled D->T | `other` is 0.237 | a PAC labelled anything else |
| 3 | bar-to-bar root-motion mix per genre within ~1.5x of Bach's marginals | fifth is 0.657 against 0.187 | today's sweep |
| 3 | mean circle-chain length < 2 bars outside a declared circle device | it is 10.71 on `prelude_fortspinnung` | today's sweep |
| 3 | the ear-approved circle pieces (minuet, fortspinnung) keep a declared circle device and are auditioned unchanged-or-better | — | a silent flattening of the minuet |
| 3b | interior V -> I arrivals are not all at the END: median arrival position through the body < 0.90, and < 0.65 of them in the final quarter | position is 0.97 and 0.72 of arrivals sit in the final quarter — the walk resolving into the cadence, not a piece that departs and returns | today's sweep (BEFORE side) |
| 3b | a phrase close never states a root the previous bar already stated, and never completes a third repeat across a phrase seam | an authored close appended verbatim after a free bar that legally restated its first degree gives three identical bars (seed 1007, bars 16-18) | that seam, in `phrase_plan_test` |
| 3b | a spun span's bar is not a pure function of its chord root: two bars on one root, at any distance inside a span, do not render byte-identically. Bach's rate is 0.0116 (WTC-49 0.0277) | 259 of 280 same-root bar pairs are identical, and 44 of 44 ADJACENT ones | today's `wtc_prelude` sweep; and any candidate that reads the same on the 5-bar-gap pair the red test names |
| 4 | median per-bar figure register move falls from 4.06 toward 2.46 **with no seat change** | it is 4.06 | if it does NOT fall, section 1.4 is refuted — say so |
| 4 | a candidate that claims to be register-free is measured against the SHIPPED per-bar move before adoption, per statements-per-bar regime, not in aggregate | route B reads 5.00 against a shipped 2.00, and route A reads 2.00 in aggregate while costing 3.75 at N=3 | the §5.2 table |
| 4 | the register statistic is measured on a genre whose cells fit at least as many statements per bar as `rotation_anchors` returns, or the parity term is separated out first | `wtc_prelude` reads 7.83 where its own planned seat reads 2.00 | the 2x2 in step 4 |
| 5 | the trajectory is re-measured against the reworked harmony before any merge decision | — | merging on the old evidence |
| 6 | Bob, blind, `.note` only, A/B against the previous reading | — | presenting on metrics alone |

**The standing rule over all of them:** a metric is a floor, not the goal. Every register cut in
this space passed its metrics and was refused by the ear. These checks exist to tell the operator
whether a mechanism did what it claimed — never to decide whether the music is good.

---

## 7. What this campaign explicitly does NOT do

* It does not touch the imitative path (A7, invention's register drift). Filed, separate.
* It does not drive the arc (#0207 phase 2). The register carrier has a seam and a measured
  ceiling; driving it before the harmony is reworked repeats today's mistake one level up.
* It does not propose learning structure from the corpus. Explicit authored grammar, informed by
  measurement (corpus-learning postmortem).
* It does not assume the four unmeasured figuration genres behave like the two that were measured.

---

## 8. Defects found while measuring, NOT fixed here

Turned up by the step-3b and §5.2 sweeps. Recorded so they are not re-discovered, and only the
first was fixed, because it blocked this work's own gate.

**NONE OF THESE IS FILED, and none will be — operator ruling 2026-08-03, asked directly which of
the six to open:** *"don't file findings, we're drowning in them. when you get to a suitable state,
solve your problems before continuing."* The queue stood at 265. So THIS SECTION is the durable
record — a defect lives here with its measurement until it is solved, and clearing what has
accumulated here takes priority over starting the next step. The earlier note in this section that
each entry awaited a filing ruling is superseded: the ruling is standing and it is "no".

| # | defect | evidence | status |
|---|---|---|---|
| 1 | `figuration_spun_suspension._suspension_support` never gained the `max_leap` keyword that step 3 added to the `SecondVoice` dispatch at `figuration_spun_gesture.py:128`. Three of the four implementations were updated; this one was not, so any piece routing a spun_suspension span dies with a `TypeError` — deterministically, for the whole (genre, key, seed) cell. `spin_bar_suspension` has accepted the bound since the same commit, so it was also never reaching the ranking it was added for. | 15 of 240 swept pieces (prelude_figural 6/30, prelude_imitative 6/30, invention_schedule 3/30, all minor keys); reproduces through the real CLI | **FIXED** here — it blocked the gate, and it is a two-line completion of an incomplete edit from `47446dec` |
| 2 | 7 of the 50 live mined head gestures carry a `1/32` duration, off what was then a `1/16` composition grid. `melody_head.choose_head` draws uniformly and `prelude_arch` tiles the drawn rhythm verbatim, so the whole piece inherited it and `score_source._validate` aborted the compose. Step 3 did not introduce it — it only re-rolled the RNG (0/30 before, 9/30 after, on identical combos). | `wtc_prelude` 9/30, or 3 of 10 independent draws; every other genre 0/30 | **RESOLVED by operator ruling 2026-08-03 — reinstate 1/32** (below) |
| 3 | `figuration_spun_bar.py:60-61`, the even-bar anchor reversal — an arch only when statements-per-bar >= len(anchors), and a root-independent +-7-9 st oscillation otherwise. | emitted per-bar register move median 7.83 -> 2.00 with the two lines removed; sign flips on 0.881 of barlines | **DELETED by operator ruling 2026-08-03** (below) |
| 4 | **The one body-level chromaticism producer is switched OFF for the texture this genre spends most of its bars in.** `_apply_sequence_applied_dominants` runs for the device-schedule route (`device_schedule_model.py:219` `applied_dominants=True`) but skips every bar whose family is in `_APPLIED_DOMINANT_SKIP_FAMILIES = {pedal, spun_dialogue}` (`harmonic_planner_dominant.py:31`). `spun_dialogue` is the D.trade family, and D.trade is the slice's GROUND device at 95.5%. The skip is a property of the SECOND VOICE, not of the span — dialogue is excluded because its moving peer cannot keep off the raised leading tone — and the veto it needs already exists and is deliberately unread: `SecondVoiceRequest.raised_pcs` is populated and passed, and `figuration_spun_dialogue.py:34` says so in as many words, while `figuration_spun_support.py:144` already performs exactly that read. **The mechanism is written and unwired; this is gate 2 of the two multiplicative chromaticism gates (§1.1), and the cheaper of the two.** | inventions audition 2026-08-05: spun_dialogue covers 20/28, 23/36 and 38/44 bars of the three pieces; zero V/V fired in any of them. Knock-on: `auto_texture_sequences` never sees `has_vv` (`device_schedule_texture.py:44-50`), so the parallel-sixth spans are never upgraded to the held support either | OPEN — the unwiring, not the skip list, is the root |
| 5 | **A realised bar carries no bar-position term, so equal `(cell, lead_role, chord)` triples emit note-identical bars.** `spin_bar_figure` (`figuration_spun_cell.py:124-162`) takes `bar_start` as a time origin only, never as state, and resets the anchor rotation cursor `s = 0` at every bar (line 145) — so statement 1 always opens on `anchors[0]`. The figure voice duplicates whenever the triple repeats; BOTH voices duplicate when additionally `delta_bar % 4 == 0`, because the peer's only bar-dependence is `bar_index % 4` (`figuration_spun_peer.py:60-61`). This is the same identity §5.2 measured on the arch, now confirmed on a second slice through a different model. | inventions audition 2026-08-05, verified against the traces with no exceptions: G-1002 b2=b14 (soprano-led G:G T, delta 12), b7=b11 (delta 4), b8=b20, b4=b32 (delta 28), b26=b38, b30=b42 — every delta a multiple of 4; 12 of 44 bars are verbatim duplicates in both voices, and the checker reports 0 errors | OPEN — corroborates the standing "scattered reprise has no checker" |
| 6 | **The peer has no line-level objective, so the non-running voice is a two-pitch alternation.** In `_ranked_peer_positions` (`figuration_spun_peer.py:113-127`) the `step` term (distance from the previous note, MINIMISED) outranks `contrary` in both metric branches; on a weak 8th `melodic` hard-prefers `1 <= step <= 2` and `step` breaks the tie toward 1, so every weak onset moves exactly one diatonic step and every strong onset takes the nearest consonance — which is the note it just left. `_PEER_MAX_STEP=5` and `_PEER_BAND=7` are never exercised because minimisation always picks the window's centre. Nothing in the module holds a contour target, a phrase shape or a direction across onsets. | inventions audition 2026-08-05, C-1000 bars 3-21: B-C-B-C, F-E-F-E, E-D-E-D, C-B-C-B. Bob, blind: "not a companion, a pitched metronome" — and with it goes all harmonic definition, since in two parts the counter-material carries it | OPEN |
| 7 | **The mined cell's span does not divide the bar, and the misfit is emitted identically in every fast bar.** `spin_bar_figure` lays statements end-to-end from `bar_start` with `t = t + cell_span` and no metric alignment (`figuration_spun_cell.py:146-161`). A 9-sixteenth cell in a 16-sixteenth 4/4 bar puts statement 2 on the 2nd sixteenth of beat 3; the cell's ninth interval returns it to its opening pitch and statement 2 reopens on the same anchor, so a REPEATED PITCH lands on the beat. Deterministic, therefore identical in every such bar. | inventions audition 2026-08-05: 13 bars of C-1000 (b2,4,5,7,8,10,11,13,14,16,17,19,20) and 13 of Am-1001 carry it in the same metric slot. Bob, blind: "a generator artefact rather than a syncopation ... it limps on the same foot every time" | OPEN |
| 8 | **`_seam_shift` optimises one axis and is blind to the other.** The parallel shadow is placed at `fig_pos + sign*_SIXTH + shift` (`figuration_spun_parallel.py:111`); `shift` is a whole diatonic octave chosen to minimise the HORIZONTAL leap from the previous span's close, with no constraint on the VERTICAL interval it creates. A shift of -7 turns the module's advertised locked 6th into a locked COMPOUND sixth of 20-21 semitones. The octave candidates are already enumerated at lines 76-81, so the missing filter has a home. | inventions audition 2026-08-05: C-1000 b22-24 and Am-1001 b21-23, b28-30 hold 20-21 st at every coincident onset. Bob, blind: "one line in two coats" — and it is precisely the passage he named as the only one with direction | OPEN |
| 9 | **The weak-beat passing-tone gate never checks that the note is LEFT by step.** `_ranked_peer_positions` ranks `melodic` first, `clear` second, `step` third and consonance only fourth on a weak onset, so a dissonance reached by step and abandoned by leap passes. The docstring at `figuration_spun_peer.py:92-94` claims a passing tone "between two consonances"; the key function constrains only the step INTO the note. | inventions audition 2026-08-05: C-1000 b18 beat 4, lower voice C4 under B4 — a major seventh with nothing beneath it | OPEN |

**R015 measured against real Bach — the compound-fourth hypothesis REFUTED (2026-08-05).** The
terminal-liquidation change raised one `unprepared_dissonance` warning (a compound fourth on a
strong beat), and a cheap read of the offset-free decorated `.txt` files suggested R015 was
over-applying to compound fourths specifically — Bach appearing to use them at ~5% of strong
beats, 20 of 24 compound. That measurement covered only 29% of strong beats and was biased against
cadences, so it was redone properly: R015's OWN predicates (`_dissonance_justified`,
`_is_pedal_at`, the consonance set, the 1/8 vertical gate) imported and run over all 15 Inventions
from `canonical.db` with true onsets.

| duration measure | strong-beat 2-voice verticals | R015 would FLAG | of which ic5 | compound ic5 |
|---|---|---|---|---|
| bare IOI (next onset − onset) | 1051 | 35 (3.33%) | 15 | 11 |
| sounding length (IOI bounded by gate) | 940 | 17 (1.81%) | 5 | 4 |

The bare IOI inflates any note followed by a rest past the 1/8 gate, so the truth is bounded
between the rows. **Both readings say the same two things.** First, R015 *does* flag real Bach —
1–2 times per piece, 1.8–3.3% of strong-beat verticals — so it is not a rule real counterpoint
satisfies. Second, and decisively, **the fourth is not the cause**: excluding compound fourths
moves 35→24 or 17→13, and excluding *all* fourths still leaves 20 or 12 flags standing. In the
corrected row the largest single class is the TRITONE (ic6, 7 of 17), not the fourth.

**So no carve-out.** A targeted compound-fourth exemption is not supported by the data that was
supposed to support it, and cutting one to silence a warning this work itself produced would be
whack-a-mole with a checker instead of a knob. The liquidation's single warning sits inside the
rate at which R015 flags Bach himself, and is left standing and documented rather than legislated
away. The generator-side gap (five sites deciding a strong-beat vertical differently, no floor
anywhere, `_consonance_rank` not bass-aware, consonance judged at the attack instant while D013 is
sustain-aware) is real and worth closing on its own merits — but it is NOT what this warning
demands, and it should not be justified by it.

**A stale RED test, found in passing (2026-08-05).** `tests/cell_transforms_test.py::
check_diminish_refuses_sub_grid` asserts `not can_diminish` for a cell of 1/16 notes, on the
reasoning that halving them "would compose illegal 32nds". `ef95fa76` (2026-08-03) reinstated the
demisemiquaver into `VALID_DURATIONS`, which is what `can_diminish` delegates to, so the assert has
been false since that commit and nobody saw it — the house rule is never to run the full suite, and
nothing else in the tree exercises that path. `cell_transforms.py:126-134` carries the same stale
sentence in prose. Two separate corrections: the test's premise and the docstring. Not fixed in
flight (it is outside the change that found it), and NOT the deliberately-red prelude_arch test,
which is a different thing entirely.

**What gate 1 costs, measured concretely (2026-08-05).** The slice's mined climax law — *"PLACE
the intensity peak at or just after the tonal far point"*, with a diminution wave as one of three
interchangeable devices — is now implemented (`planner.climax_placement` + the cell diminution in
`device_schedule_model.build_spans`). It works exactly where the harmony gives it something to
work with and is INERT where it does not, in the same genre, one seed apart: `invention_schedule`
C/1000 places the wave on its `D.modulate` block at b25-26, the one place the key departs, and the
two bars go 14 -> 19 notes; G/1002 is byte-identical to its pre-change render — 778 notes, every
score unchanged — because its key journey never leaves G, so there is no far point to place
anything at. That is the diatonic-only root alphabet (§1.1/§4) charged directly to a development
device: the placement law is correct and grounded, and the engine cannot supply its input. Any
further form-level device keyed on tonal distance will be inert for the same reason until gate 1
opens, which is a reason to open it before building more of them.

**On #5 and #7 — the mechanism CORRECTED, and the obvious fix MEASURED and REFUTED (2026-08-05).**
Both entries were written from the diagnosing agent's reading and #7's was wrong; decoding
`invention_schedule_G_1002.note` bar by bar settles it. The cell is **3 notes** (intervals -3,-2),
not the nine the entry claims, and `rotation_anchors` returned **three** anchors — G4/C5/E5, the
seated root/third/fifth — rotating exactly as designed: `s=0` G4 D4 B3, `s=1` C5 G4 E4, `s=2` E5 B4
G4, `s=3` G4 D4 B3, wrapping cleanly. So statement 2 does NOT reopen on the same anchor. The
repeated pitch is that the cell's net descent (-5 diatonic steps) exactly equals the anchor span
(4 -> 9), so wrapping the rotation from the TOP anchor lands on the pitch the cell has just
reached. #5's mechanism stands as written, and the two share one root: the figure's PITCH carries
no bar-position term, so its period is 1.

The exact predicate, verified against every duplicate pair in that piece: **two bars render
identically iff they share a chord seat, a lead role and a relief state, and their bar-delta is
0 mod 4** — `bar_rhythm_cell` is binary on period 3 (`_RELIEF_PERIOD`), the peer's rhythm table is
period 4, and the pitch layer contributes nothing.

**The fix that follows from that reading was built, measured and REVERTED.** Giving
`spin_bar_figure` a `rotation_phase` keyed on the bar index — rotating the START INDEX only, never
the anchor list, and only where the bar exercises every anchor anyway, so the 2026-08-03 register
ruling is respected — did exactly what it predicted on the slice it was aimed at: G-1002's verbatim
duplicate bars fell 12/44 to 8/44, clearing precisely the two pairs whose delta is not a multiple
of 3 (b7=b11, b4=b32) and leaving the four at delta 12. Bars, notes and fault count unchanged.
**It also broke `prelude_arch`:** `check_prelude_arch_composes_fault_clean` passes at `06c67688`
and fails with the phase applied — C/1234 raises a `literal_repeat` hard fault, voice 1 looping a
12-event cell 3x across bars 18-21. Baseline confirmed by running that file at HEAD with the two
source files restored, so this is a follow-on fault and not a pre-existing red.

**Why, and it condemns the shape rather than the constant:** a bar-position term with a FIXED
modulus de-correlates only against periods coprime to it and RESONATES with periods equal to it.
The modulus here is `len(anchors)` = 3; where the arch's harmonic seat already repeats on 3 the new
term aligned instead of dispersing and manufactured a three-bar literal loop. That is the deleted
even-bar parity trick's disease (modulus 2) in a new modulus, not an escape from it — the earlier
reading of that ruling as being only about REGISTER was too narrow. Widening or tuning the modulus
is the same mistake again, so no modulus was tried second. What the layer needs is variation that
is not periodic in the bar index at all, which is the `develop` vocabulary: three values
(state/descend/ascend) against a written and unreachable `figuration.cell_transforms` (invert,
retrograde, augment, diminish, fragment). Recorded here so the route is not re-attempted.

**Items 4-9 were turned up by the 2026-08-05 inventions audition** (Bob blind on three pieces, all
three rejected; Chaz's diagnosis against the traces). They are recorded, not fixed: the change in
flight that occasion was the per-slice figure overlay, which Chaz verified is DARK on the legacy
render path those pieces came from, so fixing any of these there would have been whack-a-mole on a
surface the change never touched. Items 4 and 5 are the two with the widest reach — 4 because it is
the cheap half of the chromaticism pair and the mechanism is already written, 5 because it is the
verbatim-duplicate root and the checker cannot see it. Faults from the same audition that are
already owned elsewhere are NOT duplicated here: the role-vs-voice seat and the 20-semitone bass
fall are #0229, the third-less bare-octave finals are #0246 (whose scope should grow the related
defect that `plan_tree._tells_line` prints declared tells the realised close does not contain), the
unapproached registral peak is #0207, the diatonic-only root alphabet is §1.1/§4 above, and the
figure voice's missing leap bound is the standing "FIGURE voice has no leap bound" diagnosis.

**On #2 — the ruling was to widen the vocabulary, not to guard against it.** The obvious fix was
a grid check at the vocabulary loader, mirroring the one the retired hand-authored vocabulary had
(`gestures_vocab_load.py:83-87`) and which was never carried across to the mined pool. The
operator ruled the other way, and the corpus supports it: two of the seven gestures are scalar
RUNS (`1/32 x4`, `1/32 x5`), not decorations of a main note, and they were mined from real scores.
The floor was not separating score from ornament — it was deleting a seventh of the vocabulary and
crashing on the rest.

`VALID_DURATIONS` gains the demisemiquaver. The subtlety that made this more than a one-line
change: `score_source` asserted the grid as `1 / SLOTS_PER_WHOLE_NOTE`, which is the SUBJECT
GENERATOR's lattice, so the naive fix doubles that lattice and silently perturbs every subject's
rhythm — to admit a value **no subject may take**, since `CS_MIN_NOTE_DURATION` floors subject and
counter-subject at the quaver. The two jobs are now separate constants: `COMPOSED_GRID` (derived
from the vocabulary, 1/32) and `SLOTS_PER_WHOLE_NOTE` (the subject lattice, still 16).
`rhythm_km_ratio`'s "every VALID_DURATION lands on the grid" assert was rewritten to the invariant
that is actually required — every duration a SUBJECT may emit lands on the subject lattice.
One coupling is flagged and NOT ruled on: `analysis.io.ornament_collapse._FLOOR` derives from
`min(VALID_DURATIONS)`, so a corpus 1/32 stops being classed as an ornament. That follows from
that module's own reasoning, but its headline evidence was measured at the old floor.

**On #3 — deleted, and it was never Bach.** Provenance: `9beecbd7`, 2026-07-12, closing one
audition blemish where the SPIN emitted bars 5-9 verbatim as bars 10-14, because `STATIONS_SPIN`'s
seven stations re-tiled every 5 bars and a recurring station landed on the same parity. Step 3
deleted those stations, so the rule outlived its cause. With it gone the emitted per-bar figure
register falls to **1.83** on `wtc_prelude` and **2.44** on `prelude_fortspinnung`, against Bach's
2.46 — the campaign's step-4 target, reached.

**What the deletion EXPOSES is a real defect it was masking, and it is now visible rather than
jittered away** (D008: fix at source, never hide). A non-elaborate spun span states one invariant
cell per chord, so a repeated root is a repeated BAR;
`check_prelude_arch_spin_does_not_repeat_bars_verbatim` now fails on a genuine verbatim repeat,
and `wtc_prelude`'s hard `literal_repeat` count goes 1 -> 3 over the 30-cell sweep. The test is
CORRECT to fail and has not been weakened. `prelude_fortspinnung` does not have the problem
because it is `elaborate` and `bar_rhythm_cell` varies each bar's rhythm. The arch has no such
variation, and supplying it — either by making the arch elaborate, or by making the anchor cursor
continuous across barlines — was an open design question. **Both were measured 2026-08-03 and both
are refuted; see §5.2.** Neither is register-free, one does not fix the red test, and the cause is
one layer up. The clause "variation that costs no register" is itself corrected there: rhythm
variation is free only at one statement per bar, because augmenting the cell drops whole
statements and with them their anchors.
**#4 — `figuration_pedal._drone_bar` calls `_bar_base_positions` without `fig_target`**, so the
GATHER and PEDAL spans seat the figure at the constant `roles.fig_target` and ignore the planned
trajectory; and `plan_figure_register` only visits spans carrying a `spun_cell`, so pedal bars
receive a forward-fill. The planner is not authoritative on 5 of 28 body bars in `wtc_prelude`.
Found in passing during the step-4 diagnosis. **The architectural fact is real. The DEFECT it was
thought to be is not** — see below. Open, and NOT to be fixed the obvious way.
(This entry was written as a fourth table row stranded after the #3 prose, where it did not render
as part of the table; restated here in the shape the other post-table entries already use.)

**On #4, because the obvious fix was built, measured and REVERTED the same day.** The evidence for
it was the "SPIN-b -> GATHER seam emits a median 23.17-semitone figure move", and that statistic
does not mean what it appears to. It measures "the figure voice" across a CARRIER SWAP: SPIN-b is
bass-led, so its figure is voice 1, and the pedal span is soprano-led, so its figure is voice 0.
The two-octave "leap" is the figure changing HANDS, which is the arch's design — voice 1 continues
in voice 1's register and voice 0 in voice 0's, and no listener hears one line jump.

Making the planner authoritative over pedal bars (`_span_seat` gaining a pedal vocabulary,
`plan_figure_register` no longer filtering them out, `_drone_bar` reading `fig_register_target`)
was implemented and measured over the same 18-piece sweep: the seam moved **24.50 -> 23.17**
(noise), the within-span median did not move at all (6.50 -> 6.50), and it **spawned a new hard
fault** (`prelude_solo` physical_leap 2 -> 3). A fix that buys nothing and costs a fault is the
way-of-working's first hard stop, so it was reverted rather than tuned.

**The operator's reading is sharper than either of the above and is the one to build on
(2026-08-03): there is a DICHOTOMY between keeping the pedal in register and the lead switching
hands.** They are two different continuities and this engine currently conflates them:

* **Register continuity is a property of a VOICE** — the right hand should go on sounding where
  the right hand was. It is what a listener actually tracks.
* **The carrier swap is a property of a ROLE** — "the figure" is a job that moves between the
  hands, and moving it is the whole point of the device.

`figure_register_trajectory._seated_root` threads ONE `prev` chain through *the figure*, i.e.
through the role. So at every carrier swap the chain asks the incoming hand to continue from
where the OTHER hand left off, which is neither continuity: it perturbs the voice that should
have been continuous, in the name of a line that is supposed to move. And measuring that same
chain is what produced the "23.17-semitone lurch" — an artefact of following the role across a
hand change, not a defect in the notes.

So #4 is not "the pedal ignores the plan" (true but not the point) and not "the seam lurches"
(measured, and it is the swap working). It is: **the register trajectory is indexed by role and
should be indexed by voice.** Both hands then get a continuous register of their own, the swap
stays audible as a swap, and the pedal's figure inherits the register of the hand it lands in
rather than a constant. That is a design change to the trajectory's key, not a parameter, and it
is the entry condition for repairing #4.

**#5 — `melody_head.choose_head` filters the mined head pool for pitch REACH and never for
DURATION, so `prelude_arch` spins cells that cannot spin.** The pool is gated on chromaticism and
on `_HEAD_REACH_CAP = 5` diatonic steps; the bar length is passed in and deliberately ignored —
`choose_head`'s own docstring says *"``span_bars``/``bl`` are reserved (the mined heads are
budget-agnostic)"*. `spin_bar_figure` tiles the drawn cell from the bar's anchor and truncates the
last statement at the barline, so a cell longer than the bar renders as a truncated FRAGMENT, once
per bar, with no rotation at all. Measured over the §5.2 sweep: **226 of 410 arch bars (55%) run a
cell that overflows the bar**, 180 of them a cell 2.5 bars long, losing a median of 4 of its 6
notes. The live pool is 50 gestures spanning 1/8 to 5/2 whole notes (median 1/2); 5 exceed one 4/4
bar and all 5 are Bach's. This is what leaves 54% of bars at ONE statement, which is in turn why
route B above costs register: at one statement a bar has a single anchor, so any anchor variation
is a register move. Status: **open, NOT fixed, and not a free fix.**

Narrowing the draw to heads that fit was measured through the supported injection path
(`PreludeArchModel(vocab=...)`, its own docstring's contract), at a <= 1/2 bar gate, same keys and
seeds: overflow **226 -> 0** at *exactly* no register cost (median 2.00 / mean 2.49 on both sides,
unchanged to the digit) — but hard `literal_repeat` faults only **3 -> 2**, and byte-identical
same-root pairs get **worse, 259 -> 266**. The overflow was partly MASKING the §5.2 defect, the
same way the parity arch was: a 2.5-bar cell emits one statement a bar, so two identical bars are
only two identical statements, under the 3x hard threshold; a cell that fits emits two, so the same
two bars trip it. All three of the sweep's hard faults sit on 2.5-bar cells today. And the gate has
a real cost the pool numbers make plain: the minor-habitat pool is only 7 gestures, of which 4
survive <= 1/2 bar and **1** survives <= 1/3 — every seed of a minor prelude would draw the same
cell. Note also the precedent pulls the other way: §8 #2's ruling was to *widen the vocabulary, not
guard against it*. The alternative shaped like that ruling is to let a long cell RUN across
barlines instead of restarting it each bar, which would also vary the bar for free — at the cost of
a statement straddling a chord change, which is the thing the current tiling exists to avoid.

**That alternative is MEASURED as of 2026-08-03, and "for free" is false in all three of its
readings — §5.4.** The register-safe reading (carry the cell index, re-anchor per bar) is exactly
INERT on 26 of the 50 mined gestures and costs 3.00 against a shipped 2.00 at N=2, with octave-scale
register events multiplied 5x; the literal reading (statements truncated only at the span end)
closes the defect outright — 0/44 adjacent identical pairs, and it passes the red test — and unmoors
**38.9%** of the figure's notes from the chord they sound over. So #5 has no net-positive fix at
this layer either: the <= 1/2-bar gate trades overflow for identical bars, and the cross-barline run
trades it for register or for harmony. Status unchanged — **open, NOT fixed** — but no longer for
want of a measurement: the cause is one layer up (§5.4's closing paragraph).

**#6 — `FigurationSpec.elaborate` is one boolean gating four unrelated behaviours** (§5.2): the
per-bar rhythm variant, the strong-beat chord-tone snap, the seam carry and the raised-pc support
exclusion. It is set True at exactly two sites (`device_isa.py:167`, `material_ledger.py:52`) and
read at six. The consequence is concrete and was met head-on here: the arch cannot take the one
capability it needs (register-free rhythm variation) without also taking three ear-gated changes
that the measurement shows contribute nothing to the defect. Same shape as the
`SLOTS_PER_WHOLE_NOTE` / `COMPOSED_GRID` split under #2 — a constant doing two jobs — and the same
remedy applies if route A is ever revived. Status: open, not filed, no change made.

**Route A is not going to be revived** (§5.4: all three figure-layer routes are now measured and
refuted), so the split's one concrete consumer is gone and there is nothing here to build. The
entry stays as a standing architecture note rather than as pending work: `elaborate` is still a
boolean doing four jobs, and the next caller that needs one of the four without the other three
should split it then, on that caller's evidence. Building it now with no consumer would be
speculative generality, which is the opposite of the minimal-scope rule it appeals to.
