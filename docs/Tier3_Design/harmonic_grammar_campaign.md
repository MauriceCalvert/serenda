# Harmonic Grammar Campaign

**Status:** planned, not started. Written 2026-08-02, to be launched when the corpus is settled
and rebuilt (operator ruling, same day).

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
| `tHarmony.root_pc` | 682,613 | one method (`template+keyarea`), mean confidence 0.748 | **YES** — every root-motion figure above rests on it |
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
  seam and a measured ceiling), **#0265** (this campaign's diagnosis), **#0264** (the figure and
  support octaves are chosen independently — hands can land 2 semitones apart and hold; found
  blind by Bob in BOTH readings).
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

Rows A1-A4 and A6 need the **settled and rebuilt corpus** (Stage 0), not the finished pipeline —
they measure against ids and genre slices the rebuild moves. The cadence detector (A1) and the
function labeller (A2) are built HERE, in step 1; no pipeline stage supplies them (section 2.2).
**A5 needs nothing and can run today.**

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

**Step 0 — do not wait for the pipeline.**
* **#0264**: `_bar_bases` chooses the figure's octave and the support's octave independently three
  lines apart. Choose them together so the pair is born clear. Needs no corpus. Ear-confirmed
  defect in both master and branch.
* **A5** (circle-chain contexts): runs on `root_pc`, available today, and it is what tells us how
  to keep the ear-approved circle pieces intact.

**Step 1 — build the instruments (A1, A2), and prove them on Bach before pointing them at us.**
A detector is not trusted because it runs; it is trusted because it reproduces a hand-check.

**Step 2 — mine the grammar (A3, A4), as an EXPLICIT authored grammar, not a learned model.**
The corpus-learning postmortem forbids learning structure statistically; measuring the corpus to
inform an explicit design is the project's own method and is what this is.

**Step 3 — build the phrase/cadence skeleton in the figuration path.**
The seam is `plan_harmonic_grid`'s figuration branch, which today takes the model's `progression`
tuple literally. The skeleton comes first, the filler second — the inverse of today, where the
cycle is the generator and cadences are stamped on top.

**Step 4 — re-measure the register, change nothing else.** Section 4's falsification test.

**Step 5 — decide the fate of `s/figreg-trajectory`** on the re-measured evidence, not on the
evidence that existed when it was written.

**Step 6 — the ear, on every one of steps 3-5**, blind A/B against the previous reading, per the
standing protocol: Bob receives the `.note` and nothing else.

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
| 4 | median per-bar figure register move falls from 4.06 toward 2.46 **with no seat change** | it is 4.06 | if it does NOT fall, section 1.4 is refuted — say so |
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
