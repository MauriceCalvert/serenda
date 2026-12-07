# Harmonic Grammar Campaign

> ## SUPERSEDED FOR DIRECTION — 2026-08-05
>
> **This document is no longer read for what to build.** The design is now
> [planner_authority.md](planner_authority.md), with
> [planner_authority_measurements.md](planner_authority_measurements.md) for the numbers and
> [planner_authority_rejected.md](planner_authority_rejected.md) for what died and why.
>
> **This file remains the MEASUREMENT LOG**, and it is kept whole on purpose. Sections 5.1–5.25
> (and §5.27, a 2026-08-23 invention key-journey record appended later; there is no §5.26)
> carry the corpus passes with their populations, their confidence intervals and — the part worth
> most — the reasoning behind each refutation. Section 8 is the durable defect list. A number cited
> in the new documents traces back to a section here.
>
> Two things to know before reading it. It is long (3,600+ lines) and **much of it is superseded by
> its own later sections**: rows and premises are refuted in place rather than deleted, so an early
> figure may have been overturned twenty sections later. And the build items it proposes were
> written before the five rulings of 2026-08-05; where they conflict, the rulings govern. Check
> `planner_authority_rejected.md` before acting on anything proposed here.
>
> **Note (2026-12-07):** the code paths quoted throughout are those of August 2026. The spun
> engine's `figuration_spun_*` modules now live in `src/realizer/spun_*.py` (relocated
> 2026-08-07), and the genres measured here (`prelude_fortspinnung`, `wtc_prelude`,
> `prelude_figural`, `invention_schedule`) left the roster in the August 2026 cull; the
> device-schedule prelude is now `data/genres/prelude.yaml` (variants `standard`, `arch`) and
> `invention` is an imitative Form. The current status of each §8 defect is given at the head of §8.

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
[#0261](../../workflow/findings/archive/0261-interpret-occasion-splits-compound-work-genres.md) lands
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

> **CORRECTED AGAIN 2026-08-05 (§5.23): the clean-column figures quoted in this banner are the
> STRICT reading, which drops a bar whose downbeat carries no chord — a drop biased toward
> motion. Two gap-repairing lenses converge on ≈.185/.285/.205/.289/.036, and that is the
> adopted marginal.**
>
> **CORRECTED 2026-08-05 — the Bach column below was measured against the retired salami chord
> column and its fifth share is 1.7x too low. Re-derived on the clean column (§5.11): same 0.197 /
> step 0.275 / third 0.189 / fifth 0.312 / tritone 0.027.** The diagnosis survives — ours at 0.657
> against 0.312 is still 2.1x, and the run-length finding below is undisturbed — but the DEFECT is
> the chain, not the share, and §4's numeric target is restated in §5.11. The retired figures are
> left standing here rather than rewritten, so what was believed stays visible beside what replaced
> it.

| bar-to-bar root motion | Bach *(retired column — see §5.11)* | ours (figuration path) |
|---|---|---|
| same root (prolongation) | 0.156 | 0.086 |
| **step (1-2 st)** | **0.351** | **0.059** |
| third (3-4 st) | 0.256 | 0.065 |
| **fifth/fourth (5 st)** | **0.187** | **0.657** |
| tritone | 0.051 | 0.132 |

And, decisively, the RUN LENGTHS of consecutive circle motion (5 or 6 semitones):

> **CORRECTED 2026-08-05 (§5.22) — this table uses the LOOSE predicate `5 or 6 semitones`, which
> A5 refuted: on the clean column 54.3% of runs it counts are not fifths chains at all. Strictly
> (`folded == +5`), Bach's WTC-49 reads circle motion 0.198, longest run **5**, mean run **1.22**.
> The Bach row barely moves. THE ENGINE ROWS BELOW HAVE NOT BEEN RE-TAKEN on the strict predicate,
> so 10.71 / 13 / 3.26 / 3.38 / 1.50 are not comparable with any corpus figure quoted after §5.11
> — and the campaign has been comparing them since.**

| | circle motion | longest run | **mean run** | barlines inside a run >= 4 |
|---|---|---|---|---|
| **Bach, 49 WTC preludes** | 0.238 | **5** | **1.39** | **0.016** |
| ours, `prelude_fortspinnung` | 0.862 | 13 | **10.71** | **0.851** |
| ours, `wtc_prelude` | 0.713 | 7 | 3.26 | 0.494 |
| ours, `minuet` | 0.621 | 10 | 3.38 | 0.333 |
| ours, `invention` | 0.259 | 3 | 1.50 | 0.000 |

**Our average circle chain is twice Bach's longest chain anywhere.** This is a difference of kind,
not degree: Bach does not write extended circle-of-fifths chains in the WTC preludes at all.

`_FIFTHS_CYCLE = (1, 4, 7, 3, 6, 2, 5)` (`device_schedule.device_schedule_device_isa`) and
`STATIONS_SPIN` (`common.constants_phase_bank_arch`) are DIATONIC degree cycles. They never leave the key.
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
([#0258](../../workflow/findings/archive/0258-tier2-layers-are-gated-then-never-read.md): 359,829 rows of
Tier-1/Tier-2 fact about 77 movements, of which the engine reads ONE). Specifically:

* [#0255](../../workflow/findings/archive/0255-harness-never-selects-the-movement-key-then-calls-it-noise.md)
  — 1,178 of 1,230 movements carry a catalogue-authority key and every one reaches the agent as
  `?` under "the inferred key is NOISE". That is the same wound as `tKeyArea`'s 0.4 ceiling, seen
  at the reader rather than at the store.
* [#0257](../../workflow/findings/archive/0257-cadence-arrest-flag-is-metre-blind-and-fires-on-56-percent.md)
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
| A8 | In a TILING texture, what differs between two Bach bars on the same chord? | whether the architectural gap is closed by a richer bar-variation rule inside the existing tiling, or needs a different generative model for the bar | `root_pc` + the note surface — attempted 2026-08-03, BLOCKED on the chord layer, **ANSWERED 2026-08-05 (§5.9)** | each candidate relationship measured against the ALL-PAIRS base rate, so a share is only a result if it carries LIFT; and the answer holds under leave-one-out on the dominant movement |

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
| **A1** | **The gate as written is a TAUTOLOGY and must be rewritten.** `is_final = 1` is emitted UNCONDITIONALLY — 1,221 of 1,221 movements carry exactly one, and it is a *certified invariant* (D017) enforced by `certify_harmony.py`, not a detection. So "fires on >= 90% of preludes" reads 98.4% and measures nothing. Strip the free final and **interior coverage is 58.7%** (74/126), with 52 preludes at zero. Worse, firing is governed by TEXTURE not phrase: the interior test wants a bass note >= 5x the movement's median duration, which in a figuration prelude is constant for the whole piece — 26 of the 27 preludes whose bass never reaches 5x have ZERO interior cadences, while BWV 846 sits at 16x and gets 44 in 35 bars. Same defect class as [#0257](../../workflow/findings/archive/0257-cadence-arrest-flag-is-metre-blind-and-fires-on-56-percent.md), one layer down. **Restate the gate as an interior-close rate band.** |
| **A2** | **DECIDED WITHOUT BUILDING THE LABELLER — express the filler as raw root intervals, not functions.** The gate fails 4.7x over (`other` = 23.685%, and there is *no* subsetting that reaches 0.05), and the column is not repairable by re-labelling: 68% of `other` is a chord-IDENTIFICATION artefact — 51.21% of harmony rows rest on a bare two-pitch-class dyad, and 29.4% of `other` is `augmented`, a chord Bach does not write, from a transposition-DEPENDENT tie-break. Only 33.5% of PACs read D->T. And the transition matrix reproduces the marginal (D->T 55.6% against a 55.7% marginal), so **the column carries no sequential information at all** — a grammar mined from it would encode the labeller's failure modes. Root motion needs nothing that does not already exist. This closes the row per section 0's rule: an analysis item whose decision can be made without building it does not get built. **RE-RUN 2026-08-05 against the beat-aligned column (§5.9): the DECISION stands, its RATIONALE does not.** `augmented` is extinct (0 rows), the artefact premise is dead (tie fingerprints *anti*-enriched, 27.2% of `other` at confidence 1.0), and the column carries real sequential information (D->T lift 1.675, MI 0.102 bits). `other` = 12.24% — still 2.4x the gate, but now an enumerable rule-coverage gap. The column is PROMOTED to conditioning/validation. |
| **A3** | **Answered on its robust half, which is actionable; one clause held.** The campaign's own tables reproduce (max bucket delta 0.002). What replaces the cycle: **P(step\|step) = 0.474 against P(fifth\|fifth) = 0.239** — a step fabric is self-sustaining in Bach and a fifth fabric is not; **0.569 of step->step REVERSES direction** (a neighbour, not a walk) and 0.557 of fifth->fifth likewise, which IS the mechanism behind his 1.39-bar mean chain; and **prolongation is first-class** (`same` 0.147, `0,0` the commonest bigram). HELD: "reserve the fifth for cadences" rests on a 1.43x that falls to **1.11x** once the cadence-flooded movements are dropped — on the clean subset the cadence marker is THIRD (1.51x) and SAME (1.45x). So A1 is load-bearing for the fifth rule, and the skeleton is built on step-fabric + prolongation, which survive every sensitivity run. **REFUSED 2026-08-05 (§5.23):** the transition table carries no sequential information for three of four classes against a composition-preserving null (only `third` clears, lift 1.47, p = 0.0004); the shipped step reversal 0.569 is on the WRONG side of chance (corpus 0.4658 [0.4404, 0.4929]) and 0.557 is excluded by 0.5052 [0.4803, 0.5299]; the shipped third 0.500 is CORRECT and confirmed; `same` 0.147 moves to ≈.185 and is not a root motion at all. Only `ROOT_MOTION_TARGET` is adopted, at ≈.185/.285/.205/.289/.036. |
| **A4** | **ANSWERED: NO. Harmonic rhythm stays fixed — do not build the axis.** Once the labelling artefact is removed it is ~1 chord per bar in EVERY genre (WTC 1.61 roots/bar at a 1/4 threshold, calibrating to ~1.1 against BWV 846's known 1.00); the genre spread collapses from 3.2x to 1.35x **and inverts**, which proves the raw spread was note density; and there is no end-of-piece acceleration anywhere (ratio 0.986). The engine's existing one-chord-per-bar is CORRECT. The one cheap refinement the data supports is a second chord in the bar ~43% of the time — a two-state choice, not an axis. ~~**Row closes.**~~ **RE-OPENED and corrected 2026-08-03, when it was mined in order to BUILD it — see §5.3.** The "1.61 roots/bar" and the "~43%" are two different readings of the column (1.61 needs raw spans and gives 33.4% two-or-more; 43% needs root-coalescing and gives 1.76). The 43% is a knife-edge on one predicate, is governed by METRE (2/2 0.105 .. 9/8 0.890) rather than texture, and is POOLED — per-movement p10 0.107 to p90 0.868 — so "a two-state choice" does not survive as an authoring model. The chord lands on the next BEAT, not the midpoint. And it is LESS likely over a repeated root (0.388 vs 0.423), which kills the use §5.2 proposed for it. |
| **A5** | **ANSWERED, and it is the circle-device rule.** A chain is RARE (1.05–1.07 per 100 bars; 60.6% of 439 movements contain none at all, 35 of 49 WTC preludes contain none), SHORT (89.7% are 2–3 barlines; median span 3 bars), MID-piece (median position 0.45), ENTERED from a step (0.355) or a third (0.305) and LEFT to a step (0.365) or a third (0.273) — essentially never from or to another same-direction fifth — and functionally shaped: it DEPARTS a dominant (2.17x), LANDS on a predominant (1.94x), is FOLLOWED by a dominant (1.76x), and does NOT land on the tonic (0.72x). **Withdrawn on confirmation:** the chain-end cadence-adjacency ratio, which rests on 4–5 events in the WTC and is indistinguishable from baseline. **Measurement artefact to carry forward:** the predicate must be `folded == +5` exactly — 17.8% of runs under `abs(folded) in {5,6}` are alternating TRITONE oscillations, which section 1.1 inherited. **RE-RUN 2026-08-05 against the beat-aligned column (§5.22): the row STANDS.** Three implementations agree on all 1,221 movements; the rate moves 1.27 → 1.405 per 100 bars (2.37 once the withheld bars are accounted for), the shape — rare, short, 2–3 barlines, mid-piece, most movements have none — is unchanged, and the artefact guard is *three times* more load-bearing (54.3% impure under the loose reading). Two clauses struck: **"FOLLOWED by a dominant (1.76x)" is REFUTED** (1.27x corpus, 0.65–0.83x on the prelude populations), and "essentially never from or to another fifth" is 0.179 / 0.168 — a direction reversal, which is §5.21's oscillation. |
| **A6** | **ANSWERED: ONE grammar, not per-slice.** Across the 11 slices with >= 15 measurable movements (525 movements, 27,730 barlines) the between-slice sd of every bucket is roughly a QUARTER of the within-slice per-piece sd, and all ten non-prelude slices' marginals fall inside the prelude slice's own p10..p90 band — **50 containments out of 50**. Mine the 124-movement prelude slice, keep the WTC-49 as the calibration control. ~~**Corrects section 1.1:** "Bach's longest run anywhere is 5" is true of the WTC-49 and false of the corpus (prelude reaches 12, toccata 21).~~ **THAT CORRECTION IS ITSELF REFUTED (§5.22)** — 12 and 21 are the *loose* predicate reading the row's own hazard forbids. Strictly, BWV 534/1 tops out at 4 and BWV 540/1 at 1; the corpus maximum is **6** and section 1.1's original "5" was very nearly right. The defensible check is still the DISTRIBUTION, re-measured: 99.4% of movements top out at <= 5, no movement has a mean chain above **3.00** (p90 **1.571**), so Step 3's check is written against mean < 1.57 with a hard ceiling of 3.0. **The 10.71 does NOT belong in this comparison** — it is a loose-predicate number and no strict engine reading of `prelude_fortspinnung` has been taken. **The row's HEADLINE re-runs clean (§5.22): 65 containments out of 65 on the beat-aligned column, between/within sd ratio 0.22–0.37. One grammar, not per-slice grammars, on both columns.** **The CONTAINMENT survives; the INVARIANCE does NOT (§5.23).** A genre-label permutation test finds real genre signal in every marginal cell (p ≤ 0.009) and every diagonal cell (p ≤ 0.025), obs/null 1.37–1.81, and `diagonal[fifth]` is genuinely genre-dependent (prelude ≈ 0.42 against corpus 0.3692 [0.3547, 0.3834]). Genre is not a nuisance parameter. |
| **A7** | Out of scope, unchanged. |
| **A8** | **ANSWERED 2026-08-05 on the clean key (§5.9), and it CONFIRMS the architectural verdict rather than inheriting it.** A repeated chord licenses exact repetition (lift 4.1–5.5, concentrated at adjacency: 17–24% of adjacent same-chord bars against a 4–6% null) and, in five pieces, octave block-shift (lift 5.6–6.3 on 15 pairs); transposition is *anti*-predicted (0.39–0.48). Everything else — 88–90% of pairs at lift 0.95 — is a genuinely new bar in the same rhythm mould, and decomposing that mass finds no responsive class above ~2%. **A richer bar-variation rule cannot close the gap**; the bar needs a generative model of its pitch path given the chord, plus three cheap add-ons (adjacent-repeat allowance, occasional octave shift, bass-hold bias ~50% vs ~18%). |

---

## 4. Where we need to go

The target, stated so it can be checked rather than admired:

> **A figuration piece's harmony is a sequence of PHRASES, each closing in a named key with a
> named cadence type. Between the closes the roots move mostly by step and third; the fifth is
> reserved for the approach to a close; the harmony is allowed to sit still. A circle-of-fifths
> chain is a DEVICE deployed at chosen places with an entry and an exit, never the default.**

Concretely, per section 1: root motion mix within a factor of ~1.5 of ~~step 0.351 / third 0.256 /
fifth 0.187~~ — **RESTATED on the clean column (§5.11): step 0.275 / third 0.189 / fifth 0.312,
with prolongation at 0.197** — ~~mean circle-chain length under ~2 bars outside a declared circle
device~~ **RESTATED on §5.22: mean `+5` run under 1.57 barlines on the strict predicate, hard
ceiling 3.0**; the register statistic (median per-bar move) falling from 4.06 toward 2.46 WITHOUT
any change to the seat.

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
**RE-RUN 2026-08-05 (§5.9): "~1 chord per bar" is DEAD — the slice reads 2.006 named roots per bar
(bracket 2.0–2.7), the piece-level-rate finding SURVIVES (overdispersion 5.9–15.8x) and is keyed on
METRE, and the repetition conditional above is REFUTED as a musical fact (a sustain tautology plus
a null re-onset arm). The metre ordering extremes quoted here fail under both universes: 12/16 is
mid-pack, and it is also the metre the identifier withholds most.**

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
  ([#0255](../../workflow/findings/archive/0255-harness-never-selects-the-movement-key-then-calls-it-noise.md)).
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

### 5.9 · Rows A2, A4, A8 RE-RUN against the beat-aligned column (2026-08-05)

The stated prerequisite for everything downstream. Each row was measured twice by independent
readings, then attacked by a third implementation that re-derived every headline, took the nulls
the readings had not, and swept every threshold — the standard that has now killed **ten**
campaign premises. Two of the three rows lost a headline to it, and **both losses were the
readings' own new claims, not the old ones.** Full working in the run's scratchpad reports; the
numbers below are the third implementation's.

**Bar calibration first, because every row rests on it.** An independent Fraction-arithmetic bar
table (`origin_tick` + head metre + `tMovementMetre`) reproduces the stored `vNoteStrict.bar` on
**100.0000%** of every sample taken — 286,700 notes across all 1,221 metred movements in one
pass, 143,351 across the prelude slice in another — and `Offset == (onset_tick - origin_tick) /
(4·ppq)` exactly. No anacrusis shift anywhere. The certified structural properties hold as built:
0 adjacent same-root pairs, 0 overlapping spans, 0 interior onsets below the governing beat.

#### A2 — the decision STANDS; the column is PROMOTED

**Raw root intervals remain the filler's generative vocabulary, and the function column moves
from unusable to usable-as-conditioning.** The literal gate still fails — `other` = **12.243%**
of rows (10.594% by mass) against 0.05, with a fine confidence sweep flat to a **11.19%** floor
and no subsetting near the gate. But every disqualifying pathology of 2026-08-03 is gone:

* **`augmented` is EXTINCT** — 0 rows corpus-wide (the template is still in the code; the
  extinction is empirical). The retired column's 29.4%-of-`other` transposition-dependent
  tie-break has no successor.
* **The "68% identification artefact" premise is DEAD.** The tie fingerprints are all
  *anti*-enriched in `other` (conf 0.667 lift 0.614; conf 0.667 & major 0.365; conf 0.75 & dom7
  0.505 — 2.97% of `other` between them), and **27.18% of `other` sits at confidence 1.0**.
* **The "no sequential information" premise is DEAD.** D→T reads **0.6804 against a 0.4063
  marginal — lift 1.675** on contiguous pairs (0.6514/1.603 in-sequence), MI 0.1023 bits, χ²
  17,121 at 16 df. The retired column read 0.556 against a 0.557 marginal, i.e. nothing.
* At the close, **P(final = tonic | penult = dominant) = 0.9349** (lift 1.226, n = 538), with the
  movement-final bigram D→T at 0.4143 — measured without a cadence detector, which row A1 does
  not supply.

What `other` now is: an **enumerable rule-coverage gap**, 57.19% natural-degree and 42.81%
inflected, with ~85% of it in three families — minor's deg-7 subtonic 22.67% (of which
dom7-on-subtonic = V7-of-the-relative, 10.43%, the single largest cell), the minor-v family
~31%, and chromatic non-(major, dom7) sevenths. So the column is fit for conditioning and
validation **now**, and fit for primary mining only after a bounded extension of the labelling
rule — a rule change, not a new identifier.

**Corrected by the adversary:** the pooled D→T is texture-weighted. Withholding correlates with
sparseness (Spearman −0.481 vs actuators, −0.398 vs note density), and D→T falls monotonically
0.7202 → 0.6184 across coverage quartiles. **State it as a 0.62–0.72 band**; the contrast
survives in every stratum (worst-quartile lift still 1.52) and every genre (0.635 sarabande –
0.724 menuet).

**One structural fact neither reading surfaced, and it matters to any cadence work:** a
**diminished seventh is unnameable by construction** — 3 rows corpus-wide. The (0,3,6,9) template
yields the same pitch-class set at all four roots, so identical precision and recall tie them and
`CHORD_ROOT_MARGIN` withholds the window. **Full dim7 sonorities live in the GAPS**, which is
consistent with gapped finals reading D→T 0.304 against contiguous 0.4554. Cadential dim7
approaches are systematically under-counted; this is the §5.8 BWV 846 bar-12 mechanism
generalised from one bar to the corpus.

#### A4 — "one chord per bar" is DEAD, and the row's own flagship is REFUTED

**The engine's fixed one-chord-per-bar is wrong in every bracket.** Named root events per bar:
prelude slice median **2.006** (p10 1.140 / p90 3.173), corpus 1.883. That figure is a FLOOR —
it counts named onsets only, and withheld mass biases it down (Spearman(uncovered, epb) = −0.30),
so the honest bracket is **2.0–2.7** (well-covered movements median 2.473, coverage-normalised
2.742). §5.8's own record (2.01 at 23.5% uncovered) reproduces exactly.

**It is a PIECE-level rate drawn once, not a per-bar coin.** Overdispersion against a binomial
runs **5.9–15.8×** across every universe and null combination; per-movement P(2+) spans 0.00 to
1.00. **Metre governs the level** (rooted-universe P(2+) 0.475 in 2/4 to 0.941 in 4/2; the
ordering is essentially beats-per-bar), and per-beat normalisation compresses the spread from
3.7× to 2.2× (0.31–0.68 events per notated beat for den ≤ 8; den = 16 metres sit at 0.17–0.18
even normalised — they need their own felt-beat treatment, which is the open compound-metre
question arriving from a second direction). Texture is second-order once metre is fixed.

**REFUTED — the repetition conditional, as a musical fact.** Both readings and the 2026-08-03 run
before them reported P(2+ | downbeat root repeats) = 0.6165 < P(2+ | changed) = 0.7384 at
z = −24.9, and drew from it *"a prolonged root is where Bach moves the harmony least"*. All three
implementations agree on the number. **The number is a mixture of two things, and neither is that
claim.** Split by HOW the root repeats:

| sub-case | n | P(2+) | vs changed (0.7384) |
|---|---|---|---|
| **sustain** — one span covers both downbeats | 4,228 | **0.3623** | z = **−50.9** |
| **re-onset** — the root returns after intervening harmony | 6,635 | **0.7784** | z = **+6.9** |

The sustain arm is a **tautology**: its covering span occupies a median **83% of the bar** against
33% in the other classes — a chord that lasts the bar leaves no room for a second one. That is
composition read backwards. The re-onset arm — the only genuine repetition — is **null within
movements** (paired sign test 229+/201−/29=, median difference 0.000, p = 0.19; the pooled +6.9
was piece-level clustering). The engine consequence both readings drew happens to be safe, but
for the opposite reason: repetition carries **no signal at all**, rather than a negative one.
**Eighth premise refuted by measurement, and the first to die by decomposing a number every
implementation had reproduced correctly.**

**REFUTED — the hand-off.** P(chord 2 == next bar's downbeat root) = 0.130, *below* every null
(random earlier downbeat 0.164), and **100% of the cases are one span crossing the barline**. On
a root-coalesced column that identity is sustain, not music. The 2026-08-03 figure (26.2% vs
14.0%, a claimed 2.9× lift) is reversed for good.

**SURVIVES, and sharpens — the one refinement worth building.** The move that lands ON a barline
is **+5 at 0.3691** against a flat ~0.245 for every other move class (within-bar 0.2446, crossing
but not landing on a bar start 0.2475, downbeat → first interior 0.2456), with −5 *dropping* to
0.1021. z = +49.5. So: **bias the last chord of a bar to be the dominant of the next downbeat.**
The dominant is placed to resolve INTO the barline; the first move *off* a downbeat is not
special. Lift 1.5 on the toughest null, 2.4 on chance.

Also surviving: root changes land on integer notated beats (structural), beat 2 modal (4/4 0.577,
3/4 0.643), **the midpoint only where it is a beat and never in triple metre** — `start + bl/2`
stays refuted; the within-bar alphabet is the bar-to-bar alphabet re-weighted (third up 0.309 vs
0.252, step down 0.268 vs 0.337, fifth equal; χ² 860.9 at 3 df), so no new within-bar mechanism;
and no end-of-piece acceleration (median ratio 0.9716).

**Decision:** no planned per-bar axis and no fixed constant — a per-piece rate drawn once at plan
time, keyed on metre, per-beat parametrised; no repetition-conditioned rule of any kind; and the
barline dominant bias as the single null-proof refinement.

#### A8 — UNBLOCKED, and it confirms the architectural verdict

The row died in §5.5 on its pairing key (a kept bar carried a mean 3.88 roots). The clean key
binds: **1.948 spans per bar, 2.064 roots overlapping a bar, per-movement median 2.15**, with
27.7% of downbeats withheld — and that exclusion is **texture-neutral** (named-downbeat share
72.2% on modal-signature bars, 72.2% on non-modal figure bars, 76.5% on figure-silent bars) and
WTC-neutral. §5.5's fatal confound is gone.

Re-posed with both section constructions (modal-signature runs and any-repeated-signature runs),
the two readings' apparent disagreement decomposed entirely into those two definitions plus
signature multiplicity — no arithmetic error anywhere, and the any-variant reproduced
**bit-for-bit** between reading and adversary.

**What a repeated chord licenses, all null-taken and LOO-proof:**

| relationship | matched share | lift | after every attack |
|---|---|---|---|
| **exact repetition** | 5.9–8.2% | **4.1–5.5** | LOO 4.5–5.4 · whole-piece dedup 4.2–4.6 · WTC control 4.8–5.0 · strictest key 6.4–7.3 · present in 11–14 movements |
| **octave block-shift** | ~1.9–2.1% | **5.6–6.3** | strictest key 10.1–11.1, but **15 pairs / 6 movements / 5 distinct pieces**, 7 pairs after dedup — a per-piece device, never a slice law |
| pitch-class re-voicing | ~1.7% | 3.7–4.0 | a micro-class both readings missed; 10 of 13 pairs from one duplicated piece — directional only |
| **transposition** | — | **0.39–0.48** | *anti*-predicted: a repeated root SUPPRESSES the sequence device, which is how Bach changes chords |
| **recomposed** | 88–90% | 0.95–0.96 | 82–85% at the strictest key |

Exact repetition concentrates at **adjacency**: 17–24% of adjacent same-chord tiling bars are
verbatim repeats against a 4–6% null (lift 3.7–4.2). The one positive surface tendency inside
otherwise fresh bars is a **bass-pc hold, ~49–51% against an ~18% base** (partly mechanical);
register is NOT held (0.97–0.98), note count is not conserved, inversion is weak. Decomposing the
88–90% recomposed mass finds **no responsive class larger than ~2%**: contour-preserving
recomposition is the base state of tiling texture (55–62% of *all* pairs) and is flat-to-negative
on chord repetition — Bach keeps the figure's shape whether or not the chord repeats.

**Verdict: the architectural conclusion of §5.3–§5.4 is CONFIRMED on a clean key, not merely
inherited.** A richer bar-variation rule inside per-bar tiling cannot close the gap. The bar needs
a generative model of its **pitch path given the chord**, with the section's rhythm signature as
the mould, plus three cheap add-ons the corpus does license: an adjacent-repeat allowance, an
occasional octave shift, and a bass-hold bias. "He simply composes a different bar" is now
measured against a key that binds.

**Carried from this row, not fixed here.** (1) The prelude slice contains BWV 846's prelude
**twice** (846 and 846a), inflating every pooled figure by ~25% of section matched pairs; every
headline above is reported dedup'd and none overturns. (2) Withholding is **NOT metre-neutral** —
named-downbeat rate is 77.8–80.7% in simple metres but **39.2% in 12/8, 40.0% in 12/16, 53.6% in
9/8, 57.5% in 3/8**. Within-movement pairing is unaffected, but any slice-level generalisation
carries a simple-metre weighting. **This is direct evidence for the open compound-metre question**
(§5.7/§5.8: whether compound metres should window on the dotted beat): the notated-beat window is
demonstrably worse at naming compound-metre harmony, and A4's den = 16 per-beat outlier says the
same thing independently. The ruling is still the operator's; it now has a measurement behind it.

### 5.10 · THE HARMONIC PLAN — the design, against the re-run rows

The campaign's next act. Design only; nothing here is built. Every element names the measurement
it rests on, and the one element the rows REFUSE is named as loudly as the five they support.

**What the plan is, in one sentence.** Today the model hands `plan_harmonic_grid` exactly one root
degree **per bar** and every consumer reads one grid slot at the downbeat; the harmonic plan
replaces that with a **SLOT SEQUENCE** — a per-piece harmonic rhythm, slots landing on notated
beats, each slot carrying its degree, its function, and whether it is chromatic.

**Why the slot, and not another fabric weight.** The fabric is already on Bach: step 0.373 against
0.381, third 0.253 against 0.241, fifth 0.166 against 0.178 (§5.1). Nothing below asks for a
different marginal. What the engine cannot currently express is a harmony that moves **inside** a
bar, and every one of the five elements below is blocked on that same missing degree of freedom.

#### Element 1 — harmonic rhythm is a PER-PIECE rate, drawn once, keyed on metre

| | Bach (A4 re-run) | this engine |
|---|---|---|
| named roots per bar | median **2.006**, bracket 2.0–2.7 | **1.000**, by construction |
| is it a per-bar coin? | **no** — overdispersion 5.9–15.8x; per-movement P(2+) spans 0.00–1.00 | n/a |
| what sets the level | **metre** (rooted P(2+) 0.475 in 2/4 … 0.941 in 4/2; ordering ≈ beats per bar) | nothing |
| per-beat | 0.31–0.68 events per notated beat, den ≤ 8 | 0.25 at 4/4 |

Draw the rate ONCE per piece from its metre's measured band, per-beat parametrised. Never a
per-bar coin (it reproduces the corpus mean and no individual prelude), never a fixed constant.
Compound metres (den = 16) sit at 0.17–0.18 even normalised and are **excluded pending the open
dotted-beat ruling** — they are the metres the identifier itself withholds most (A8: 39–40% named
downbeats against 78–81% in simple metres), so both the target and the evidence for it are weakest
exactly there. Do not extrapolate the simple-metre band into them.

#### Element 2 — a within-bar slot lands on a NOTATED BEAT, beat 2 modal

Structural in the corpus (the identifier is beat-windowed) and modal at beat 2 — 4/4 0.577, 3/4
0.643. **The bar midpoint is refuted** as an authoring rule: it stands out only where it coincides
with a beat, and is 0% in every triple metre. `start + bl/2` — the split `_cadence_bar_protos`
already uses — is the wrong seat.

#### Element 3 — the BARLINE DOMINANT, and it unparks step 3b for free

> **BLOCKED, found after this element was written (§5.14).** The lowest voice states the planned
> root on **1.7% of bars** — the bass is permanently on the fifth or the third. This element is a
> claim about BASS POSITION, so until that is fixed it would measure green at the root level and
> stay inaudible. The bass-position fix is a prerequisite of this element, not a follow-on.

A4's one null-proof refinement. The move that lands ON a barline is **+5 at 0.3691** against a flat
~0.245 for every other move class (within-bar 0.2446, crossing-but-not-landing 0.2475,
downbeat→interior 0.2456), with −5 *dropping* to 0.1021; z = +49.5. The dominant is placed to
resolve INTO the next downbeat. So: **bias the last slot of a bar toward the dominant of the next
bar's root.** Note what this is not — it is not the hand-off (chord 2 == next downbeat's root),
which is refuted at 0.130, below every null, and 100% barline-crossing sustain.

**And this dissolves the trade §5.1 asked the operator to rule on.** Step 3b (phrasing) is PARKED
because *"at ONE CHORD PER BAR an audible interior close costs a whole barline of fifth motion"*,
and §5.1 named its own entry condition: A4's second chord in the bar. **That condition is now met,
and on far better evidence than when it was written** — not "~43% of bars", a knife-edge predicate
on the retired column, but *the corpus states 2.006 roots per bar*. With a second slot the close
puts its V in the second half of the bar and its I on the next downbeat, so §5.1's exact and
verified cost model — `fifth ≈ (2/L)·0.593 + (1 − 2/L)·0.17` — **loses its `2/L` term entirely**.
The phrasing trade does not need to be ruled on; it needs the slot. `s/phrasegram` unparks when
element 1 lands, and the parked branch's arrival placement (0.97 → 0.82 through the body, final
quarter 0.72 → 0.57) should then come free of the marginal cost that parked it.

#### Element 4 — the circle of fifths as a DECLARED DEVICE (A5's shape)

> **RE-MEASURED on the clean column 2026-08-05 (§5.22). The shape below is confirmed in every
> clause but one — "FOLLOWED by a dominant (1.76x)" is REFUTED (1.27x corpus-wide, and 0.65–0.83x
> on the prelude populations this element is built for). Read §5.22's figures, not these.**

A5 answered this and nothing has disturbed it. A chain is **rare** (1.05–1.07 per 100 bars; 60.6%
of 439 movements contain none; 35 of 49 WTC preludes contain none), **short** (89.7% are 2–3
barlines, median span 3 bars), **mid-piece** (median position 0.45), **entered** from a step
(0.355) or a third (0.305), **left** to a step (0.365) or a third (0.273) — essentially never from
or to another same-direction fifth — and functionally shaped: it DEPARTS a dominant (2.17x), LANDS
on a predominant (1.94x), is FOLLOWED by a dominant (1.76x), and does NOT land on the tonic
(0.72x). The predicate must be **`folded == +5` exactly**: 17.8% of runs under
`abs(folded) in {5, 6}` are alternating TRITONE oscillations, which §1.1 inherited.

The ear-approved circle pieces keep their own authored stations and never reach this. What is new
is that a device-schedule genre may DECLARE a circle span with a measured entry and exit, instead
of the fabric drifting into one.

#### Element 5 — chromatic slots are declared BY THE PLAN

The engine-side diagnosis stands unchanged (it is about code paths, not ids): two multiplicative
gates. `_apply_sequence_applied_dominants` triggers on the single root bigram `2 -> 5`, which was
14.3% of barlines **by construction** under the deleted `_FIFTHS_CYCLE` and fell to 1.94% under the
mined walk; and `D.trade`'s ground put `spun_dialogue` — on `_APPLIED_DOMINANT_SKIP_FAMILIES` — over
85.5% of figuration bars. Neither gate alone restores anything (counterfactual: HEAD 0,0,0,0 ·
skip-list emptied 0,0,0,2 · cycle restored 0,1,0,2 · **both 3,9,5,4**).

**Measured on the current build, 5 fresh `prelude_figural` seeds (3,600 notes):**

| | this engine, today | Bach (§5.12, P2ma) |
|---|---|---|
| chromatic notes | **1.53%** pooled (per seed 0.00 / 0.89 / 0.92 / 1.37 / 3.96) | **7.45%**, drawn per piece from 3.5–11% |
| a piece with NONE at all | **seed 1002: 0 of 828 notes over 69 bars** | — |
| bars carrying one | **0–19%** (0/69, 1/40, 2/43, 3/45, 9/47) | **39%** |
| distinct pitch classes, whole piece | **7** on a 69-bar piece | ≥ 10 on 97% of movements ≥ 32 bars |

The fix layer is the **harmonic plan**, and it is the only layer that can be: the speller and the
spun families correctly refuse to invent notes the plan did not authorise, and
`interval_vocabulary.chromaticism` is a DEAD FIELD (parsed, validated, read by nothing) that must
NOT be wired up as a shortcut. A slot carries a chromatic flag or it does not.

**But §5.12 relocates most of this element.** Only ~15% of Bach's chromatic events are
tonicisations; **75.9% of the major-mode chromatic content is FLAT-side modal mixture**, led by
lowered-7 at 42.3%. So the applied-dominant pass this element was framed around addresses a
minority of the target, and the plan's chromatic slot must principally emit **borrowed degrees**,
not secondary dominants. Four applied moves survive a conditional null and are worth planning
(lowered-7 → IV, minor raised-3 → iv, raised-4 → V, raised-1 → ii); the rest belongs to the
colour/figure layer. Placement is a plan property too: keep the opening diatonic (the strongest
effect in the data), suppress on the downbeat, and raise density 2–5 bars before the close.

#### Element 6 — the final cadence is DEAD, and it is also THE SAME EVERY TIME

Bob's standing complaint is *"not audible as a cadence"*. Measured here on all five seeds, and the
mechanism is sharper than the `requires_major` note this document carried:

```
seed 1000  bar 39 (the DOMINANT)  soprano F4 F4 E4 D4   bass F2 G2     -> 4-4-3-2 over 4-5
           bar 40 (the TONIC)     soprano C4            bass C3        -> a bare octave
```

**The leading tone is not sounded in the penultimate bar of any of the five.** The dominant is
voiced bass = degree 5, melody = degree 2 — **a bare fifth, no third, no leading tone** — resolving
to a bare octave. In a strictly 2-voice texture that is not an authentic cadence in any sense a
listener can hear, and `requires_major` is a red herring: degree 7 is diatonic in major, so mode
was never the obstacle. `cadenza_piana` (4-3-2-1) and `cadenza_grande` (6-5-4-3-2-1) are pure
scalar descents that **never touch degree 7 by construction**, and with the bass on the root of V
there is no other voice to carry it. Only `cadenza_finale`'s 2-7-1 cantizans states the leading
tone in two voices.

**Design:** in a 2-voice texture the final dominant must place degree 7 **in the melody** — bass on
5 for a PAC leaves nowhere else for it — so `piana` and `grande` are structurally unavailable
there, and the gate that expresses this is voice count, not mode.

**A second defect, found in the same measurement and not previously recorded:** the final two bars
are **byte-identical across four of the five seeds** (`4 4 4 5 3 2` then `1 1`; seed 1001 differs
only slightly). The bodies now differ in length, cell, rhythm and contour — the identity work of
2026-08-04 — but every piece still ENDS the same way, because the final-cadence variant is picked
by `variant % N` over a 3-template list and lands on the same template nearly every time. The close
is the last thing a listener hears, and it is currently seed-invariant. Fixing the voicing above
without also varying the draw would leave a piece that is individual for 40 bars and generic for
its last two.

#### What the goal requires that this design does NOT address

The honest statement, per CLAUDE.md's Designing rule. **Row A8 says the remaining architectural gap
is one layer below this design, and the harmonic plan does not close it.** In a texture that tiles,
88–90% of Bach's same-chord bar pairs are a genuinely new bar in the same rhythm mould, at lift
0.95 — and decomposing that mass finds no responsive class above ~2%. A richer harmonic skeleton
gives the bar more chords to be seated against; it does not give the bar a **generative model of
its pitch path given the chord**, which is what A8 says is required. Everything above will make the
harmony move like Bach's and leave the BAR still tiling one invariant cell per slot.

What the plan does buy for that gap is the three cheap add-ons A8 *does* license, all of which are
plan-level rather than figure-level: an **adjacent-repeat allowance** (exact repetition is lift
4.1–5.5 and concentrates at adjacency, 17–24% of adjacent same-chord pairs), an **occasional octave
block-shift** (lift 5.6–6.3, but 15 pairs in 5 pieces — a per-piece device, never a slice law), and
a **bass-pc hold bias** (~49–51% against an ~18% base). And one prohibition: **uniform
transposition must NOT be used to vary a repeated chord** — it is *anti*-predicted at 0.39–0.48,
because it is how Bach CHANGES chords.

#### The falsifiable checks (each fails today, each with its reject fixture)

| check | fails today because | reject fixture |
|---|---|---|
| named roots per bar sits inside 1.8–2.8 on a composed sweep | it is exactly 1.000 by construction | today's build |
| the per-piece rate VARIES across seeds (sd > 0 over a 12-seed sweep) | there is no rate; every piece is 1.000 | today's build |
| every within-bar slot onset lands on an integer notated beat | there are no within-bar slots | a plan seating one at `start + bl/2` |
| the last slot of a bar is +5 into the next downbeat at 0.30–0.45 | no within-bar slot exists to carry it | a plan at the generic 0.245 rate |
| a declared circle span is 2–3 barlines and is entered/left by step or third | the fabric can drift into a longer chain with no declared entry | a span entered from a fifth |
| the penultimate bar of a 2-voice final cadence sounds degree 7 | 5 of 5 seeds sound none | today's build |
| the final two bars are not identical across seeds | 4 of 5 seeds are byte-identical | today's build |
| the chromatic rate sits in 3.5–11%, drawn per piece (§5.12) | it is 1.53% pooled, and one seed is 0.00% | today's build |
| a movement of >= 32 bars uses >= 10 distinct pitch classes (§5.12) | a 69-bar seed uses 7 | today's build |
| the opening decile is LESS chromatic than the piece (lift ~0.5) | there is nothing to be less chromatic than | today's build |

### 5.11 · §1.1's OWN TABLE re-derived on the clean column — the campaign's target moves

The single most load-bearing table in this document is §1.1: *"bar-to-bar root motion — the chord
at one downbeat against the chord at the next"*, Bach at step 0.351 / third 0.256 / fifth 0.187,
ours at 0.059 / 0.065 / 0.657. It is the diagnosis, it is §4's stated target ("within a factor of
~1.5 of step 0.351 / third 0.256 / fifth 0.187"), and it is what `constants_harmonic_grammar`'s
sampler weights were mined for.

**It was measured against the retired salami column, where "the chord at the downbeat" was whatever
sixteenth-long span happened to cover it** — a column that named 8.37 chords per bar, 43.6% of them
bare-dyad artefacts. Rows A2, A4 and A8 were all re-run for exactly this reason (§5.9). §1.1 itself
was not. It is re-derived here, on §1.1's own definition, and **the target moves materially.**

| bar-to-bar root motion | §1.1 (retired column) | **clean column, WTC-49** *(strict; superseded by §5.23's ≈.185/.285/.205/.289/.036)* | prelude slice | actuators ≤ 4 | whole corpus |
|---|---|---|---|---|---|
| same (prolongation) | 0.156 | **0.176** | 0.197 | 0.203 | 0.213 |
| step | **0.351** | **0.273** | 0.275 | 0.264 | 0.265 |
| third | 0.256 | **0.195** | 0.189 | 0.189 | 0.198 |
| **fifth** | **0.187** | **0.326** | 0.312 | 0.315 | 0.301 |
| tritone | 0.051 | 0.030 | 0.027 | 0.028 | 0.022 |

**The COLUMN is the cause, not the population — controlled rather than assumed.**
`constants_harmonic_grammar` states its provenance as *"WTC preludes, 1,841 bigrams"* (49
movements) while the slice above holds 127, so the comparison confounds two changes at once. The
WTC-49 column isolates it: measured on **the constants' own population**, the clean column still
reads fifth **0.326** against the recorded 0.187, step 0.273 against 0.351, third 0.195 against
0.256. The full slice differs from WTC-49 by at most 0.021 in any class. The shift is the chord
identifier, end of story.

Method, stated: downbeat root = the root of the span COVERING the bar's start instant; a bar whose
start falls in a withheld gap has no downbeat root and its pairs are dropped (never bridged);
n = 3,982 bar pairs on the slice, 51,114 corpus-wide; bar table built independently from
`origin_tick` + head metre + `tMovementMetre` and calibrated at **100.0000%** against the stored
`vNoteStrict.bar`. Excluding `same`, this reads step 0.337 / third 0.252 / fifth 0.383 / tritone
0.028 corpus-wide — **reproducing the A4 adversary's independently-derived b2b figures to three
decimals**, which is two implementations agreeing on a number neither took from the other.

**What this changes, stated plainly.**

* **[§5.23: the DIRECTION survives, the MAGNITUDE does not — the adopted fifth is ≈.289, not
  .312 or .326; fifth reads .326 strict / .292 nearest-in-bar / .286 next-chord / .260
  carry-forward / .3014 corpus.]**
* **Bach's bar-to-bar fifth share is 0.312 on the prelude slice, not 0.187 — 1.7x what the campaign
  has been steering to.** The engine's grammar was built to hit ~0.17–0.18 and does; it was aiming
  at the wrong number. §5.1 recorded the phrasing trade as taking "fifth outside section 4's own
  ~1.5x band" at 0.295 — against the corrected target of 0.312, **0.295 was never out of band at
  all.** That trade looks different now and §5.10's element 3 removes its cause regardless.
* **Prolongation is commoner than recorded** (0.197 vs 0.156) — which strengthens A3's
  "prolongation is first-class" clause rather than weakening it.
* **[§5.23: A3's conditionals ARE now re-derived, and REFUSED. `step→step` does not clear a
  composition-preserving null after correction, and the 0.569 reversal is BELOW chance on the
  two best-powered estimates. The sentence below saying they are untouched is superseded.]**
* **Step and third are both LOWER than recorded** (0.275 vs 0.351; 0.189 vs 0.256). The step fabric
  is still the largest non-fifth class and A3's mechanism (P(step|step) self-sustaining, 0.569 of
  step→step reversing) is untouched — those are *conditional* statistics and are not re-derived
  here — but the marginal they produce should now be checked against 0.275, not 0.351.
* **The original diagnosis SURVIVES, at half the size, and it relocates.** Ours at 0.657 against a
  corrected 0.312 is still 2.1x. But the CHAIN finding is untouched and is now the whole of the
  case: on the clean column WTC-49 carries 209 `+5` chains of 2+ bars, **mean 2.22, max 6**, with
  19.8% of barlines sitting inside one (the slice: 625 chains, mean 2.28, max 6, 20.1%) — against
  our mean chain of **10.71**. What dies is the rhetorical form of the claim, *"he barely writes
  fifths and we write nothing else"*. **He writes a descending fifth on very nearly a third of his
  barlines and spends a fifth of them inside a chain.** He simply never writes a LONG one. The
  defect was always the chain, and this section is what makes that precise instead of incidental.

**Consequences, none of them optional.** §4's numeric target must be restated on these figures.
This document's §1.1, §1.2 and §4 all quote the retired figures and are corrected by reference to
this section rather than being silently rewritten, so the retired numbers stay visible next to what
replaced them.

#### And A3's CONDITIONALS — the sampler's live weights — move further still

`common/constants_harmonic_grammar.py`'s `ROOT_MOTION_TRANSITION` and `MOTION_REVERSAL_P` are what
`planner.harmonic_grammar` draws from on every bar of every device-schedule prelude. A3 mined them
on 2026-08-03, the day BEFORE the identifier landed, so they are stale by the same argument that
re-ran A2/A4/A8. **ONE READING, on the constants' own WTC-49 population, and NOT adopted** — the
campaign requires two independent readings plus an adversarial pass before a number becomes a
normative constant. It is recorded here to size the change, and the size is large:

| | shipped (retired column) | clean column, WTC-49 | slice | corpus |
|---|---|---|---|---|
| **P(step \| step)** | **0.474** | **0.382** | 0.411 | 0.382 |
| **P(fifth \| fifth)** | **0.239** | **0.422** | 0.432 | 0.369 |
| P(same \| same) | 0.184 | 0.250 | 0.301 | 0.331 |
| reversal, step | 0.569 | **0.529** | 0.412 | 0.466 |
| reversal, fifth | 0.557 | **0.576** | 0.526 | 0.505 |

**A3's load-bearing sentence is REVERSED.** It reads: *"P(step\|step) = 0.474 against
P(fifth\|fifth) = 0.239 — a step fabric is self-sustaining in Bach and a fifth fabric is not,
which is the single most useful number for killing the cycle."* On the clean column, on its own
population, **the fifth is the MORE self-sustaining class: 0.422 against the step's 0.382.**

**But A3's rule 2 SURVIVES, and the two together are the real mechanism.** A repeated class still
reverses more often than not — step 0.529, fifth **0.576**, both above chance on WTC-49. So a high
`P(fifth|fifth)` does *not* mean Bach writes chains: it means he writes fifth OSCILLATIONS, `+5`
then `−5` then `+5`, and a genuine descending chain stays short (mean 2.22 bars, max 6, above).
The retired column got the transition badly wrong while getting the reversal roughly right, and
because the two were read together the error cancelled into a story that happened to produce
short chains for the wrong reason.

#### What this means for the ENGINE — measured, not inferred

The `.trace` states one planned root per bar, which IS the downbeat root, so the engine can be read
on §5.11's exact definition with no chord inference and nothing circular. Five fresh
`prelude_figural` seeds, 228 bar pairs, against Bach on the clean column:

| bar-to-bar | **engine, today** | Bach (WTC-49, clean) | ratio |
|---|---|---|---|
| same (prolongation) | **0.110** | 0.176 | 0.63x |
| step | **0.404** | 0.273 | **1.48x** |
| third | 0.215 | 0.195 | 1.10x |
| fifth | **0.259** | 0.326 | 0.79x |
| tritone | 0.013 | 0.030 | 0.43x |
| **mean `+5` chain** | **2.00–2.50, max 4** | **2.22, max 6** | **on it** |

**The campaign's founding defect is FIXED.** Fifth 0.657 → 0.259 and mean chain 10.71 → ~2.1, against
Bach's 0.326 and 2.22. The chain — which §5.11 above establishes was always the real defect rather
than the share — is now inside the corpus band, and if anything our chains are slightly SHORT.

**What is left is milder, and it is not what the campaign was looking for.** The fabric is **too
stepwise** (0.404 against 0.273, the largest residual at 1.48x) and **under-prolongs** (0.110
against 0.176). Both are direct consequences of a sampler steered to a target that over-counted
step and under-counted fifth. Against §4's own "within a factor of ~1.5" criterion and the
CORRECTED numbers, every class is now inside the band — so the fabric is, on its own terms,
essentially done.

**Which relocates the campaign.** Bob's blind reads of these same five seeds (§5.13) fault them on
verbatim repetition, absent chromaticism, a dead cadence and no interior articulation — **not one
of which is a root-motion marginal.** Re-running A3 properly remains a prerequisite of §5.10's
harmonic plan, because its conditionals are what the plan samples from. But the evidence now says
fixing the fabric further will not move the ear, and §5.10's own honest note — that A8 puts the
remaining architectural gap one layer BELOW the harmonic plan, in the bar — is where the campaign
is actually heading.

**Caveat, carried honestly.** 33% of prelude-slice bars have no named downbeat root and are
excluded. A8 measured that exclusion as texture-neutral on this slice (72.2% named on
modal-signature bars against 72.2% on non-modal figure bars) but **not** metre-neutral (39–40% named
in 12/8 and 12/16 against 78–81% in simple metres), so the corpus-wide row under-weights compound
metres. The direction and size of the correction are stable across all three populations above.

**Ninth premise refuted by measuring it first — and the first one that was the campaign's own
founding table.**

### 5.12 · The chromaticism target RE-DERIVED — and the recorded figures were the wrong QUANTITY

Two independent readings plus an adversarial pass that re-derived every headline by two further
code paths (a Python note pass and a pure-SQL join). **The readings agree to three decimal places
on the rate and both independently chose the same predicate**, so the number is not in doubt; the
adversary's work was on the interpretations laid over it, and it overturns most of what this
project had recorded.

**The recorded 11–12% was measuring the wrong thing.** It is a HOME-KEY rung, and a home-key
predicate measures **MODULATION, not chromaticism** — `vMovement.key` disagrees with the local key
of the movement's own final span on 42.1% of movements. Adopting it would instruct the planner to
modulate more, which is a different subsystem, and leave the surface exactly as diatonic as it is
today.

**The target.** Predicate **P2ma**: a note whose pitch class lies outside the **LOCAL** key's
collection (`tHarmony.local_key` of the covering span), minor read **mode-aware** (raised 6 and 7
diatonic by L007). Covered notes only — a withheld gap is excluded and **never** defaulted to the
home key, which would inflate the rate by +1.35pp.

| | prelude, actuators ≤ 4 | corpus |
|---|---|---|
| **rate** | **7.45%** of notes (6.99% duration-weighted) | 6.40% |
| per-piece band | major median 7.0% (3.5–10.3) · minor median 7.8% (3.8–11.0) | — |
| bars carrying ≥ 1 | **39%** (p10 22 / median 39 / p90 59) | 37% |

**Draw it per piece and hold it, exactly as A4 found for harmonic rhythm.** p90/p10 = 2.86,
CV 0.45, and **only 56% of real movements sit within ±33% of their own slice median** — a checker
testing a mean would be wrong about nearly half of all pieces. One band serves both modes:
**3.5–11%, centre ~7.4%.** Read the 7.45% as a floor about 0.25pp low, since withheld stretches are
measurably *more* chromatic than covered ones.

**The KINDS — and this is the biggest correction.** The recorded claim was that applied leading
notes (raised-4/1/5) carry 63% of the content with raised-4 → V the largest single kind at ~28%.
Measured on the clean column, in major local keys (74% of all chromatic notes):

| lowered-7 | lowered-6 | raised-4 | lowered-3 | raised-1 |
|---|---|---|---|---|
| **42.3%** | 18.8% | 16.2% | 14.8% | 8.0% |

**The FLAT side is 75.9%.** The dominant chromatic gesture in Bach is **MODAL MIXTURE**, not the
applied dominant — and only **~15% of chromatic events are confirmed tonicisations**, corroborated
independently by `tHarmony.function`, which files 4.9% under `tonicisation`. In minor local keys
only three chromatic degrees exist under the mode-aware collection: lowered-2 (Neapolitan) 36.8%,
raised-3 32.3%, raised-4 30.9%.

**And the applied-dominant lifts were measured against the wrong null by both readings** — the
unconditional base rate, when `ii → V` is diatonically common anyway. Under a conditional null
holding the current root fixed, **three of them vanish**. Four survive and are the ones a planner
should emit, in order of reliability: **lowered-7 → IV (1.88), minor raised-3 → iv (2.02),
raised-4 → V (1.57), raised-1 → ii (1.43)**. Leave lowered-6, lowered-3 and minor lowered-2 to the
colour/figure layer — they carry no applied lift at all.

**PLACEMENT.** Keep the OPENING diatonic — decile-1 lift **0.52** pooled, per-movement median 0.16,
85% of movements below 1.0, the strongest effect in the data. Suppress on the downbeat (0.85;
offbeat 1.02). Raise density **2–5 bars before the close (1.33–1.41)**, then collapse it in the
final bar (0.45). Flat through the piece otherwise. Resolve chromatic notes **by step**
(stepwise-out lift 1.13, and 1.18 on the trustworthy 2-actuator movements).

**THE GATE — and the recorded one rejects 60.9% of real Bach.**

> **A movement of ≥ 32 bars must use ≥ 10 distinct pitch classes.**

Key-free, so no home-key or detector error can contaminate it. Rejects 3.0% of corpus movements
≥ 32 bars and 1.6% of the engine's own slice. The length conditioning is **not optional**: all five
real prelude movements using < 10 pitch classes are short (12–44 bars). Fine sweep at ≥ 32 bars:
8 → 0.0%, 9 → 1.0%, **10 → 3.0%**, 11 → 7.3%, 12 → 21.8% — no knife-edge at 10. Secondary clause:
the MEDIAN rolling 8-bar window must hold ≥ 8 pitch classes (rejects 3.8%); it is secondary because
it carries a knife-edge in the median convention.

**Do NOT ship `≥ 9 distinct pcs in EVERY 8-bar window`** — the recorded formulation. It rejects
**60.9%** of real Bach, and the minimum-over-windows shape cannot be rescued at any threshold: the
only threshold with acceptable rejection (7) does not reject a 7-pitch-class piece, because 7 is
not fewer than 7. **The old figure conflated a window-level MEDIAN (which really is 10, reproduced
exactly) with a per-piece FLOOR (which is 8).**

**Against the engine, measured on the same five seeds:** 1.53% pooled against a 7.45% target
(seeds 0.00 / 0.89 / 0.92 / 1.37 / 3.96); 0–19% of bars carry one against 39%; every 8-bar window
holds 7 pitch classes, and **seed 1002 uses 7 pitch classes across all 69 bars** — rejected
decisively by the new gate, and unlike 100% of corpus movements in its length band.

### 5.13 · Bob's five blind reads — 0 of 5, and the faults are the campaign's own open list

The prelude-identity change (intro excised, cell law rescoped to subjects, cell drawn from the
slice's mined vocabulary) was auditioned per the standing protocol: five `prelude_figural` seeds,
home key C, each read by an **isolated** Bob given the `.note` file and the rubric and nothing else
— no goal, no diff, no knowledge that the other four existed.

**Its stated goal was met.** Asked blind what KIND of piece each was, the five readers described
five different pieces: a crotchet broken-chord wheel with nothing faster than a quaver; a
semiquaver perpetuum-mobile traded between the hands; a two-note rocking figure on a four-bar
clock; a dyad "flicker" struck twice a beat over a walking quaver bass; and a broken-triad template
opening with a dropped sixth over a neighbour shiver. Different figures, different rhythms,
different surface rates, described without any reader knowing there was a comparison to make. The
2026-08-04 identity work did what it claimed.

**And all five are NOT FIT TO BE HEARD** — which is a hard stop, not a caveat. The faults are
consistent across every seed, and every one of them is already on this document's open list:

| Bob's fault, in every seed | where it already lives |
|---|---|
| verbatim whole-bar duplication, **15–46% of bars** | §5.2/§5.4 (figure layer exhausted), A8 (§5.9) |
| no chromaticism — 0 to 3 accidentals per piece | §5.10 element 5, §5.12 |
| final cadence with no leading tone, "stops rather than ends" | §5.10 element 6 |
| no interior arrival anywhere; nothing punctuates | step 3b, parked (§5.1); §5.10 element 3 |
| register "reset" by octave leaps at barlines | §8 #3/#4, register trajectory (out of scope) |
| the accompanying voice out-moves the melody | new — see below |

Two independent confirmations are worth recording because they were reached blind. **Bob named the
harmonic rhythm defect in the engine's own words** — *"Harmonic rhythm is one chord per bar,
invariant, for the whole piece. No bar changes harmony twice, no harmony spans two bars"* — which
is precisely §5.10 element 1, heard rather than measured. And **he found the dead cadence
independently of §5.10's measurement of it**: *"the dominant is a bare G2 with D4 above it, no
third, hence no leading tone anywhere in the cadence"*.

**The one fault not already on the list** is a density inversion: in 26 of 69 bars of one seed the
lower voice carries twice the notes of the upper, so the accompaniment takes the foreground. It is
a consequence of `D.trade`'s carrier swap combined with a cell whose statement is much shorter than
the bar, and it is NOT addressed by any current design.

**What this settles about sequencing.** The dominant complaint by a wide margin is repetition — and
§5.10 states plainly that the harmonic plan does **not** address it, because A8 puts that gap one
layer below, in the bar's pitch path. So the ear and the measurement now agree on the same next
act, from opposite directions. Bach's own rate is the calibration: exact repetition at **5.9–8.2%**
of same-chord pairs, concentrated at ADJACENCY (17–24% of adjacent same-chord pairs). Ours is
distant repetition at 15–46% of all bars — the opposite distribution, not merely too much of the
same thing.

### 5.14 · Chaz's diagnosis — and the one finding that BLOCKS §5.10

Chaz traced all five blind reads to source with the full context Bob was denied. Four fault classes
are designed-in (§5.10 elements 1/2/5/6), two are known-open (§5.2/§5.4 verbatim bars; §8 #4
register), and **nine are covered by no design and no open item.** Seven of the nine sit in two
modules the ear pinned without knowing either existed — `figuration_spun_peer` and
`device_schedule_cells`.

> **FIXED 2026-08-05 (operator ruling: "fix the bass position first, then re-audition"). The
> lowest voice now states the planned root on 83.3% of bars, from 1.7% — see the sub-section
> below.**

#### The finding that changes the plan: the bass is never on the root

> **The lowest sounding voice states the planned chord root on 4 of 233 bars — 1.7%.**

Verified independently of Chaz, from the `.trace`'s planned root against the `.note`'s lowest
downbeat pitch (he read 3 of 232; the difference is one definitional edge). What the lowest
downbeat pitch actually is, relative to the root the planner chose:

| the fifth | the third | the minor third | the flat 7th | the sixth | the 7th | **the ROOT** |
|---|---|---|---|---|---|---|
| **25.3%** | **24.0%** | 15.0% | 11.2% | 9.0% | 7.7% | **1.7%** |

**Every chord is permanently in inversion, and nothing chose that — it fell out of a sort order.**
`figuration_spun_cell.rotation_anchors` returns its anchors sorted ASCENDING (line 110) and
`spin_bar_figure` opens every bar at `s = 0` (line 145) reading `anchors[s % len(anchors)]`, so the
figure opens on the chord's fifth BELOW the seated root whenever that is in compass; and
`figuration_spun_peer._ranked_peer_positions` ranks on (consonance, clearance, step-size, contrary)
with **no root term at all**.

**The sharpest statement of it: the code contradicts its own docstring.** `spin_bar_figure` says
*"each statement opens on the NEXT rotation anchor (root, third, fifth, rolling over)"* — root
first. `rotation_anchors` picks the three candidates nearest the seated root and then
`return sorted(nearest[...])`, discarding that order for an ascending one. The documented contract
is root-first; the implementation is lowest-first. Nobody decided to invert every chord in the
engine — one `sorted()` did, and the docstring has been asserting the opposite ever since.

This is Bob's *"functional support is absent throughout, which is why no interior arrival is
audible"* — heard, then traced, then confirmed by measurement.

**And it BLOCKS §5.10.** Element 3 (bias the last slot of a bar toward the dominant of the next
downbeat) is a claim about BASS POSITION. A dominant whose bass sits on its fifth or third will
measure green at the root level and stay inaudible — the harmonic plan would land, verify, and
change nothing the ear can hear. **The bass-position fix is a prerequisite of the harmonic plan,
not a follow-on.**

#### The rotation regression — mine, confirmed with the before/after Chaz asked for

Chaz reported that the within-bar rotation is dead in all five pieces (`_fits_metre` requires the
cell span to DIVIDE the bar; all five seeds drew span-1 cells; `spin_bar_figure`'s loop runs once
and `s` never advances, so the module's own named anti-loop device never fires) — and stated the
caveat honestly, that the pre-change distribution for THIS genre was unmeasured and the sweep he
could cite was a different genre on a different pool. **That measurement is now taken, and it
confirms the regression.** `generate_subject_cell` is unchanged on disk, so the before-side needs
no checkout — call it with the same brief and the same `seed + _CELL_RNG_SALT` stream the model
used:

| seed | OLD (generator) | NEW (mined) |
|---|---|---|
| 1000–1004, all five | span 3/16, 3 notes — **5.33 statements/bar** | span 1, 4–16 notes — **1.00 statements/bar** |

**The gate that did it was mine and was never in the ruling.** The 2026-08-04 ruling said to keep
the seatability and interest gates; `_fits_metre` is a third gate I added on my own reasoning
("tiling would truncate its identity every bar") without measuring what it did to statements per
bar. That is an unmeasured premise about my own code — the exact failure this campaign keeps
catching, and the tenth.

**What it does and does not cost, because the obvious repair does not work.** Restoring rotation
would NOT reduce the verbatim duplication: `spin_bar_figure` resets `s = 0` every bar, so two bars
on the same root produce the same statements from the same anchors whether the cell states once or
five times. Chaz's independent ranking agrees — byte-identical pairs sharing (device, root, led
voice) run 6/6/32/6/6 against 0/0/2/0/2 for pairs with a different key, so **duplication is a
harmonic fact, not a cell fact**, and the cell path contributes "essentially nothing" to it. What
the regression costs is the SURFACE: one statement per bar is why Bob heard *"nothing moves faster
than a quaver"* and *"the same four rising notes, never varied"*. The rotation was a third MASK over
the repeated-bar defect, of the same kind as §8 #3's parity arch and #5's cell overflow, and
removing it exposed rather than caused.

**Two candidate corrections, both measured, NEITHER adopted — this is an operator question.**
Requiring ≥2 statements per bar empties the pool at 3/8 outright (4/4 goes 15 cells → 5; 3/4 goes
20 → 7; 12/8 is unaffected; **3/8 goes to 0**), and a gate that can empty a legal metre is a bug,
not a tuning. A ranked preference instead — rotating cells drawn first, non-rotating still
reachable, the same idiom as the seatability gate — cannot empty the pool. But neither touches the
repetition, and either changes every prelude's identity again and so needs a fresh audition. Per
the way of working a hard stop's correct output is a diagnosis and a question, not a tweak.

#### The other new faults, in Chaz's order of value

| # | fault | location |
|---|---|---|
| 3 | the drawable pool is 15 of 46 at 4/4, and **BWV 846 and 846a — the canonical C-major prelude figure, span 7/8 — are both excluded by `_fits_metre`**; two of five seeds drew the same cell | `device_schedule_cells._fits_metre` |
| 4 | a four-bar textural LOCK-STEP: `_PEER_RHYTHMS` has period 4, the mined swap period is 2, and 4 % 2 == 0, so the (rhythm, lead-role) pair repeats exceptionlessly for 32 bars — Bob's "metronomic four-bar cycle" and why the density inversion reads as a clock | `figuration_spun_peer.py:45-50,61`; `device_isa._trade_specs` |
| 5 | **no rest is constructable**: the peer always includes slot 0 and sustains to the next onset, the figure tiles bar-start to bar-end — zero gaps in all five pieces, both voices attacking every downbeat | `figuration_spun_peer`, `figuration_spun_cell` |
| 6 | dissonance has **no preparation or resolution term** — consonance is the fourth sort key on a weak eighth, so a clash is admitted and quit by leap | `_ranked_peer_positions` |
| 7 | the surface RATE is a cell side-effect, not a plan property | the draw |
| 8 | **`D.trade span_bars: 32` is a RESIDUAL used as a DURATION** — the mined YAML says so itself, and `tile` reads it as a proportional weight, handing D.trade ~76% of the body (up to 64 of 69 bars) | `extract_span_bars` ground solve → `device_schedule_geometry.tile` |
| 9 | the key-journey SNAP-BACK: `key_journey` returns home with one entry appended at the close's first bar — no pivot, no preparation. Bob: *"F-sharp simply stops being written"* | `device_schedule_geometry.key_journey` |

**#8 deserves emphasis** because it is a units error, not a taste one: the span mine solves the
ground device's length as *what the episodes leave over*, and the executor then uses that residual
as a per-device weight in a proportional tiling. Those are different quantities. It is why one
device owns three-quarters of every piece and why the collision space for duplicate bars is a
single 32-bar block.

**One harness defect, mine:** the Bob-fault collector zipped results in COMPLETION order against a
launch-ordered seed list, so `bob_faults.txt`'s seed headers are permuted. No number quoted in this
document came through it — §5.10 element 6's cadence reading and every measurement above read the
`.note`/`.trace` files by name — but the scratchpad file must not be trusted for seed attribution.
The re-audition harness carries the seed in each reader's own structured return instead.

### 5.15 · The bass position FIXED — 1.7% → 83.3%, and the first design was wrong

Operator ruling, on §5.14: *"fix the bass position first, then re-audition."*

**The first attempt was wrong and the measurement caught it, which is the point of predicting
first.** It made `rotation_anchors` open on the ROOT unconditionally and added a root term to the
peer's downbeat ranking. Predicted 0.75–0.95; measured **0.421**, and the split says why:

| | bass-on-root |
|---|---|
| bass-led bars (the FIGURE is the bass) | **93 / 93 = 100.0%** |
| soprano-led bars (the PEER is the bass) | **5 / 140 = 3.6%** |

The two halves were competing for one pitch. With the figure on the root, a peer on the root is
an OCTAVE, and `figuration_spun_vertical._consonance_rank` ranks a perfect interval (1) *under* a
third or sixth (0) — correctly, because a bare octave is bad two-part writing and is exactly the
hollowness Bob faults at the cadence. So the upper figure sitting on the root actively PUSHED the
bass off it.

**The corrected design: the root belongs to the LOWER voice and to it alone.** A bass figure opens
on the root; an **upper figure opens on the THIRD**, which makes the root the uniquely best bass
note — an imperfect consonance against the figure where every rival is a perfect one, so the
existing consonance-first ranking now selects it without being overridden. The two halves stopped
competing and started cooperating.

| | before | after |
|---|---|---|
| **lowest voice states the planned root** | **1.7%** (4/233) | **83.3%** (194/233) |
| bass-led | 100% | 100% |
| soprano-led | 3.6% | **72.1%** |
| what the bass is when it is not the root | fifth 25%, third 24%, ♭3 15%, ♭7 11% | third 9.4%, ♭3 5.2%, fifth 1.7% |

The residual is first- and second-inversion chords, which is real music rather than a defect —
100% root position would be worse. Note counts, bar counts and hard-fault counts are **identical**
across all five seeds (0 errors, 0 warnings), so this is purely a voicing change.

**One prediction I got wrong, stated rather than buried.** I predicted the register would be
"essentially unchanged", reasoning that rotating the anchor list preserves the cyclic move
multiset. That is true WITHIN a bar and irrelevant BETWEEN bars, which is what the statistic
measures — the bar's opening anchor is precisely what changed. Measured per voice, median per-bar
move: the upper voice falls **5.00 → 3.00** semitones (mean 6.05 → 4.14; octave-scale events
30.5% → 14.2%), toward Bach's 2.46; the lower rises **3.00 → 4.00** (8.4% → 20.2%). A functional
bass leaps where a smooth counter-line did not, and the lower-voice figure is additionally
confounded by the 2-bar carrier swap (§8 #4: a swap is the figure changing hands, not a leap).

#### And it SPAWNED A NEW FAULT — the first hard stop, fired

**The bass now takes the right pitch class in the wrong REGISTER.** Bob's blind re-reads named it
in four of five seeds without knowing anything had changed — *"it spends bars 33-35 and 40-45
between B3 and F4, above the upper voice's own floor, so the harmony has no bass whatever"*; *"in
bar 10 the lowest note in the entire bar is middle C"*; *"for two bars there is, functionally, no
bass at all"*. Verified on the notes: seed 1001 bar 10 runs the lower voice C4-B3-A3-B3 under an
upper voice at E5-B5.

**My first attempt to check this used a threshold that could not see it** — "does the lower voice
dip below middle C in this bar", which answers 0.0% and is useless, because a bass sitting at
A3-C4 dips just under. Re-measured on where the lower voice SITS (its per-bar median) rather than
where it dips:

| | bars whose lower voice sits at G3 or above | per-bar median pitch (p10/med/p90) |
|---|---|---|
| before the fix | **4.1%** | 42 / 48 / 51 |
| after the fix | **23.9%** | 44 / 50 / **57** |

**A six-fold increase, and the cause is in the fix.** The peer's new root term outranks `step`, so
among candidates it will now climb to a root that voice-leads badly rather than stay low —
`_PEER_BAND` admits ±7 diatonic steps from the seat, so a root a full octave above the seat is
legal. The term says *prefer a root* and never says WHICH root; the surviving tie-break is
distance to the PREVIOUS note, not to the register seat.

**The diagnosed correction, NOT applied.** `base_pos` is the bass's own register authority — the
root seat `_bar_bases` chose for this bar in this voice's compass — so among root candidates the
ranking should prefer the one nearest **`base_pos`**, not the one nearest `prev`. That is a
one-line change to the sort key.

It is not applied here because **two hard stops have now fired on this change**: the first
attempt's surprise (0.42 against a predicted 0.75–0.95) and this follow-on fault. The way of
working's output at a hard stop is a diagnosis and a question, not a third attempt — and either
correction changes every prelude again and needs its own audition. **Bob remains 0 of 5.**

**What the ear says did change**, and it is a real move: his previous round read *"functional
support is absent throughout"*; this round reads *"this is not the pathology of a bass that never
states a root — roughly two bars in five are properly footed"*. His own rooting counts (23–50%)
sit well below the measured 83.3% because he judges the SOUNDING chord over the whole bar and
weighs register, where the metric asks only whether the lowest pitch class at the downbeat instant
matches the plan. **Both are right; they measure different things, and his is closer to the thing
that matters.** The metric should be re-stated to include register before it is trusted again.

**Convergent across all five re-reads, and new:** the approach to the close is uniformly unrooted
(bars 34–38, 37–41, 33–42 in three seeds), because the cadence approach is where the locked
parallel-sixth texture puts the lower voice in a doubling role — *"a doubling voice cannot root a
chord"*. That is `figuration_spun_parallel`, which is deliberately exempt from
`clears_the_figure`, and it is not covered by any design.

#### The register correction applied — and it RELOCATES the defect rather than closing it

Operator ruling: *"apply the register correction and re-audition."* Applied: among root
candidates the downbeat bass now ranks by distance to `base_pos` — its own seat — rather than to
the previous note, with a discriminating reject fixture (two roots, equally consonant, equally
clear, one nearer the seat and one nearer `prev`).

**It is correct, and it moved almost nothing: 23.9% → 23.5%.** Split by which voice actually
carries the bass, the reason is plain, and it is not the peer:

| lower voice is | before any fix | after fix 1 | after the seat correction |
|---|---|---|---|
| the **PEER** (soprano-led) | 7.2% | 17.3% | **16.5%** |
| the **FIGURE** (bass-led) | **0.0%** | **36.6%** | **36.6%** |

The correction works where it applies — the peer — and the peer is the minority cause. **The
register rise is the FIGURE**, and it is fix 1's own doing: a bass figure used to open each bar on
`base_pos - 3`, the fifth BELOW its seat, and now opens on `base_pos`. Median lower-voice pitch
46 → 52, almost exactly that fifth.

**Which exposes a third mask, and this is the finding.** The old ascending-sort accident was not
merely choosing the wrong chord tone — it was silently transposing the bass figure a fifth below
the register the planner had chosen for it. So **the bass figure's planned seat is about a fifth
too high, and has been all along**; the sort accident was compensating. That is the same shape as
§8 #3 (the parity arch) and §8 #5 (the cell overflow): a defect whose only visible effect was to
hide another one. Removing it makes the seat's error audible for the first time — Bob, blind, in
four of five seeds.

**And it cannot be repaired here.** Within the current anchor machinery, opening on the root
*necessarily* means opening at `base_pos`: the three nearest anchors are the fifth below, the
root and the third, so `base_pos` is the only root among them. Lowering the bass without losing
the root means changing the SEAT — `plan_figure_register` / `figuration_spun_seat._voice_octave`
— which is the register-trajectory work already scoped as **its own session** (§8 #4, and the
operator's `workflow/todo.md`). It is explicitly out of this campaign's scope.

**The re-audition was not run, and that is the honest call rather than a skipped step.** The
correction changed 0–1.5% of note-lines, and **two of the five seeds are byte-identical** to the
files Bob had just read 0/5. Re-reading them would have re-derived the same verdict at the cost of
a full audition cycle; the ear is asked when there is something new to hear.

**Standing state of the bass-position work:** rooting fixed and confirmed (1.7% → **83.3%**, and
Bob's own language moved from *"functional support is absent throughout"* to *"roughly two bars in
five are properly footed"*); the register defect it exposed is real, measured, attributed to the
seat, and belongs to the register-trajectory session.

### 5.16 · The engine baseline RE-TAKEN before building — and four of its recorded numbers move

Every §5.10 check was re-measured on freshly composed output before anything was changed, because
a build gate is worthless if its BEFORE side is not reproducible. Twelve `prelude_figural` seeds in
C (1000–1011; the five §5.13/§5.15 read are the first five, and reproduce bar-for-bar and
note-for-note). Four numbers reproduce exactly and four move.

**Reproduced to the digit, which is what makes the rest trustworthy.** Bar-to-bar root motion over
the five seeds reads same **0.110** / step **0.404** / third **0.215** / fifth **0.259** / tritone
**0.013** over n = 228 — §5.11's engine row, independently. Bars whose lower voice sits at G3 or
above: **24.6%** (5 seeds) / **23.7%** (12), against §5.15's 23.9%, and the bass-led split is
**36.6%** exactly. Downbeat-instant rooting is **83.6%** against §5.15's 83.3%.

#### The recorded engine chromaticism was measured on the predicate §5.12 REFUTED

§5.10 records the engine at **1.53% pooled**, per seed 0.00 / 0.89 / 0.92 / 1.37 / 3.96. Measured
here, the **home-key** predicate reproduces that set exactly (0.92 / 1.37 / 0.00 / 0.89 / 3.96 —
the same five numbers in a different seed order, which is §5.14's own harness permutation defect
confirmed from a second direction). So 1.53% was a HOME-KEY reading, and §5.12 establishes that a
home-key predicate measures **modulation, not chromaticism**.

On §5.12's own P2ma — outside the **LOCAL** key's collection, minor mode-aware — the engine reads
**0.09% pooled over 12 seeds**: eleven of twelve seeds have *literally none*, and the twelfth has
0.50%. Against the 7.45% target the gap is about **80×, not 4.9×.** The design is unchanged —
element 5 is still the fix — but the hole was under-recorded by more than an order of magnitude,
and any check written against 1.53% would have been scoring modulation.

#### The rooting metric restated to include register — and it lands on Bob's number

§5.15 closed by requiring the 83.3% metric to be re-stated before being trusted against the ear.
Restated, on the same 448 bars, three ways:

| metric | reads |
|---|---|
| **A** lowest sounding pitch class at the bar's FIRST ONSET == planned root | **84.6%** |
| **B** the LOWEST pitch anywhere in the bar == planned root | **25.0%** |
| **C** the lower VOICE's lowest note in the bar == planned root | **25.0%** |

B and C are equal to the note, so the two parts never cross and the lowest sounding pitch is always
the lower voice. **B is Bob's question and it lands inside his own blind 23–50% band.** The bar
opens on the root and the figure then descends below it — a median **7 semitones** on a bass-led
bar (opening 54, floor 47) and 3 on a peer bar. Metric A is not wrong, it is answering a question
about one instant; **metric B is the one to report from here on.**

#### The dead cadence and the seed-invariant close are ONE defect, and the mechanism is exact

`realise()` picks the final template as `final_avail[variant % 3]` over
`[cadenza_finale, cadenza_piana, cadenza_grande]`. The realisation variant is the second draw of
`random.Random(seed + SEED_CADENCE_VARIANT_SALT)`, so for seeds 1000–1004 the index is
**1, 2, 1, 1, 1** — four `cadenza_piana`, one `cadenza_grande`. Verified against the composed
notes: four seeds close soprano 4-4-3-2 → 1 over bass 4-5 → 1, and seed 1001 differs only as
`grande` differs from `piana`.

**`cadenza_finale` — the ONLY final template whose soprano states degree 7 (its 4-2-7-1 clausula) —
was never drawn in any of the five.** So §5.10 element 6 and §8 #6 are not two defects that happen
to coincide: the two templates that are reachable are exactly the two that never touch the leading
tone, and §5.10's measurement of a leading-tone-free close is a measurement of *which template got
drawn*.

**And the obvious repair makes the second half worse.** Element 6's gate is voice count: `piana`
and `grande` cannot voice degree 7 when the bass is on the root of V, so in two voices they are
structurally unavailable. Applying that gate leaves `cadenza_finale` as the **only** legal two-voice
final — i.e. the close becomes 100% seed-invariant rather than 80%. **Element 6 cannot be built
without authoring further two-voice closes**, which makes the corpus clausula vocabulary its entry
condition, not a nicety.

#### Element 1's real entry condition: the drawn cell IS the whole bar

Measured over 455 figure bars: the figure fills each bar with **one statement of 4, 8 or 16 evenly
spaced notes** (pooled 2:36 · 3:29 · 4:102 · 6:4 · 8:169 · 11:4 · 16:111), onsets at exact 1/4, 1/8
or 1/16 of the bar. That is §5.14's rotation regression seen from the surface: `_fits_metre`
requires the cell span to divide the bar and the mined pool draws span-1, so the cell IS the bar.

`spin_bar_figure` tiles a window and truncates its last statement at the window's end. **So if the
span orchestrator's loop becomes a SLOT loop and a bar carries two half-bar slots, each slot renders
the first half of the same cell, twice** — same rhythm, same contour, transposed. That doubles
within-bar repetition and halves the cell identity the 2026-08-04 work established and Bob confirmed
blind. Building element 1 naively on today's cell vocabulary would make the dominant fault worse.

Four routes, and none of them is free:

| route | what it costs, measured |
|---|---|
| (A) cells that fit the SLOT — `_fits_metre` gates on the slot, not the bar | shrinks a pool §5.14 already measured as EMPTYING 3/8 at ">= 2 statements per bar" |
| (B) let the cell RUN across the slot, re-anchoring | §5.4: the register-safe reading is INERT on 26 of 50 mined gestures and costs 3.00 register against a shipped 2.00 |
| (C) keep the figure on the bar's opening chord, move only the second voice | §5.4's "unmoors the figure from the chord it sounds over", in a milder form |
| (D) ONE cell statement per bar, and the slot changes the CHORD its strong-beat notes are snapped and spelled against | identity preserved entire; but the snap is `elaborate`-only (§8 #6) and the un-snapped weak notes keep a contour computed against the FIRST chord |

**(D) is the only route that preserves the cell identity, and it is the one nobody has measured.**
§5.10 does not name this dependency at all.

#### One inconsistency, four sites, and it is element 5's load-bearing gate

Whether the carrier-swap DIALOGUE texture can carry an applied dominant is asserted in four places
and they do not agree:

* `harmonic_planner_dominant._APPLIED_DOMINANT_SKIP_FAMILIES` — dialogue **cannot** ("its moving
  peer cannot keep OFF the raised leading tone, so a V/V there would false-relate"), so it is
  skipped;
* `device_schedule_texture.auto_texture_sequences` — dialogue **can** ("trade (dialogue peer) and
  modulate (gesture support) already keep off the leading tone, so they carry a V/V without the
  upgrade");
* `figuration_spun_dialogue._moving_peer` — dialogue **can** ("a moving peer MAY pass through the
  leading tone (the speller raises it in step), unlike the sustained drone which must not hold
  it"), and `spin_bar_peer` does not read `raised_pcs` at all;
* `spun_applied_dominant_test.check_sequence_texture_auto_selects_by_applied_dominant` — dialogue
  **cannot**: a V/V span must not be `spun_dialogue`.

Two say yes, two say no. This is not a doc-drift nuisance: the skip list is one of element 5's two
multiplicative gates and 27 of 27 figuration bars are `spun_dialogue`, so it is the single reason
the applied-dominant pass is inert. It is settled by **measurement** — put a chromatic slot on a
dialogue span and count `cross_relation` faults — not by choosing a docstring, and that measurement
belongs to element 5's build. The red test is not to be weakened: the route it points at is the one
`auto_texture_sequences` already implements, an UPGRADE of the carrying span's family.

#### The repetition defect is NOT a rate defect — the rate is already Bach's

The campaign's dominant complaint, Bob's in every seed, is verbatim whole-bar duplication. It has
been recorded as *"distant repetition at 15–46% of ALL bars"* against Bach's *"5.9–8.2% of
same-chord pairs concentrated at adjacency"* — two figures with different denominators, compared as
if they had the same one. Measured like for like, over 12 seeds, 9,468 bar pairs:

| | this engine | Bach (A8, §5.9) |
|---|---|---|
| exact repetition, share of **same-chord pairs** | **6.2%** (85 / 1,365) | **5.9–8.2%** |
| share of **ADJACENT** same-chord pairs that are verbatim | **0.0%** (0 / 47) | **17–24%** (null 4–6%) |

**Our repetition RATE is inside Bach's band. Only its PLACEMENT is wrong, and it is wrong
completely.** He repeats next door and recomposes at a distance; we do the exact inverse.

And the placement has one mechanism, with no residue at all. Of the 85 identical pairs:

* **100%** share the planned chord root,
* **100%** share the led role,
* **100%** share the bar index **mod 4**, and every single pair's distance is a multiple of 4
  (4:14 · 8:12 · 12:29 · 16:5 · 20:7 · 24:8 · 28:1 · 32:2 · 36:1 · 40:1 · 44:1 · 48:3 · 52:1).

That is §5.14 #4 exactly — `_PEER_RHYTHMS` has period 4, the mined swap period is 2, and 4 % 2 == 0
— confirmed here on the surface rather than in the source, and with **zero exceptions in 85 pairs.**
Adjacent bars can never share a bar index mod 4, which is why our adjacency rate is not merely low
but structurally zero.

**So the bar is a pure function of three inputs: (chord root, led role, bar index mod 4).** That is
the precise form of A8's "the bar needs a generative model of its pitch path": today it has no free
parameter at all beyond those three, so two bars agreeing on them agree on every note. It also
sharpens what the next act has to buy — not a lower repetition rate, which is already right, but a
repetition that is *placed* where Bach places it, and a bar that can differ when those three agree.

#### Carried, not fixed here

`prelude_figural` C/1008 composes an **8-bar** piece (6 figure bars) where every other seed in
1000–1011 is 34–69 bars. Recorded so it is not re-discovered.

### 5.17 · Where Bach's two-voice bass ACTUALLY sits — and §5.15's diagnosis is REFUTED

§5.15 closed by attributing the register defect to the seat: *"the bass figure's planned seat is
about a fifth too high, and has been all along."* That was inferred from a before/after inside the
engine — the figure used to open at `base_pos − 3` and now opens at `base_pos`, so the sounding
register rose by about a fifth — and never checked against the corpus. It is the corpus's answer
that decides it, so the corpus was asked: **two independent readings plus an adversarial pass**, on
two-actuator keyboard movements of `canonical.db`.

The two readings gated the population differently (223 movements / 10,361 bars by catalogue block;
231 movements / 11,275 bars by a genre whitelist plus an instrument gate) and agree on every
headline within a semitone. **The adversary then killed three of their claims and confirmed the
rest**, on 11,133 bars over 205 movements with movement-clustered bootstraps:

* **KILLED — the "weak but real key effect"** both readings reported (η² 0.10–0.12, p ≈ 0.03).
  Neither controlled for COLLECTION. η² by collection × genre is 0.5046 on the same movements;
  centre each movement on its own collection × genre mean first and η² by tonic pitch class falls to
  0.0223 against a permutation null whose *mean* is 0.0293 — **p = 0.683, i.e. the tonic explains
  less than chance.** The effect was the Goldbergs sitting in G.
* **KILLED — "the bass sits higher when it is busy"**, which reading 1 called *"a design FACT"*.
  Neither ran a test. Paired within-movement sign test: +68 / −55 / 17 ties, **p = 0.279** — and on
  the engine's own genres the sign is NEGATIVE (+10 / −13, p = 0.678). The bar-weighted +1.1 is a
  Simpson artefact.
* **KILLED — reading 2's "the evidence cannot distinguish 52 from 54, do not rewrite it."** That
  confused the per-bar DISPERSION (IQR 49–57) with the uncertainty on the centre. The clustered
  bootstrap on the pooled per-bar median gives 53.5, CI **[53.0, 54.0]** — 52 is outside the CI in
  two of three populations.
* **CONFIRMED** — the seat (53–54), the yardstick (≥ G3 at 0.4320, CI [0.4025, 0.4634]), the gap
  (18.00, CI [17.5, 18.5], with 21 independently re-confirmed as the FOUR-voice number), and
  absolute-not-key-relative on four collection-controlled designs (residual-sd ratios 1.44–1.86,
  collection-centred OLS slopes −0.05 to +0.04 where key-relativity predicts +1).

| | this engine (12 seeds, 448 bars) | Bach, 2-voice clavier |
|---|---|---|
| lower voice's SEAT (per-bar median pitch) | **51** | **53–54** |
| bars whose seat is at or above G3 (55) | **23.7%** | **41.9–44.4%** |
| lower voice's bar FLOOR (median) | 47 | 48 |
| bars whose floor touches ≤ 52 | 86.4% | 73.9% |
| bars whose floor touches ≤ 48 | 67.6% | 51.8% |
| the piece's ABSOLUTE lowest note | median **38** | median **38** (IQR 36–39) |
| UPPER voice's seat | 72 | 71.5 |
| GAP between the two seats | **20** | **17.5–18** |
| corr(lower seat, upper seat) per bar | **+0.152** | **+0.168** |
| the bar's LOWEST note states the chord root | **25.0%** | **34.1–47.6%** |
| the LOWER voice is the busier one | 34.2% | **25.9%** |
| the UPPER voice is the busier one | 40.4% | **60.5%** |

**On every register statistic the engine's lower voice is at or BELOW Bach's, never above.** The
seat is 2–3 semitones LOW, not a fifth high; the absolute depth is Bach's to the semitone; and the
gap's dependence on the bass is reproduced almost exactly (it collapses monotonically 32.5 → 11
across our own seat range, which is the corpus's own causality — the top does not track the bass).

**So §5.15's third mask is refuted, and the direction matters.** The pre-fix state — a bass-led
figure with 0.0% of its bars at or above G3 — was a fifth too LOW, and the 2026-08-05 rooting fix
moved the register TOWARD the corpus, not away from it. Applying the diagnosed correction would
have seated the bass around MIDI 46, eight semitones under Bach's own median. **The seat is not to
be lowered.** As the second reading puts it: 52 sits inside every measured interval and one
semitone below the median, the per-movement sd of the seat is 3.3 semitones, and the evidence
cannot distinguish 52 from 54 — *the value is not the defect.*

**And "for two bars there is functionally no bass" is something Bach does routinely.** 53.4% of his
two-voice movements park the lower voice at or above middle C for two or more consecutive bars, and
92.2% do it at G3 or above; the longest such run is 35 bars. The complaint therefore cannot be about
the seat's height at all.

**Two facts settled in passing, both normative.**

* **The seat is ABSOLUTE, not key-relative — the hand stays where the hand is.** Rayleigh on the
  per-movement seat: the absolute model reads R = 0.415, p ≈ 7e-14; the tonic-relative model reads
  R = 0.053, p = 0.61, indistinguishable from uniform. An independent one-parameter model
  comparison agrees (residual sd 3.45 absolute against 4.22 tonic-relative, in all four
  populations). A residual key effect exists but is worth ±1–2 semitones, is not monotone in the
  tonic, and is most plausibly genre. **`FIGURATION_LOWER_TARGET_MIDI` is rightly a MIDI number.**
* **`tActuator.ordinal` is not merely uninformative about register — it is strongly ANTI-correlated
  with it.** Measured independently over the whole corpus: the HIGHEST ordinal carries the lowest
  mean pitch in 94.6% of two-actuator movements, 94.1% of three and 81.0% of four. Ordinal 1 is
  essentially always the TOP voice (the right hand is written first). CLAUDE.md's warning that
  ordinal is MIDI order and not register is correct and understated; code that picks ordinal 1 as
  the bass is wrong about 95% of the time, not 50%.

#### The seat constant is CORRECT for the mechanism this engine actually has

The adversary's recommendation forks on one engine fact it deliberately refused to look up: *"the
whole 48-vs-52 fork turns on whether the figure runs upward only from the seated root or spans it.
Settle this by reading one function, not by another corpus measurement."* If the figure runs
**upward only**, the seated root IS the bar's floor and the constant should be **48**; if the figure
**spans** its root, the unconditioned root seat is median **52.00** and *"52 is already correct and
the defect is entirely motion + compass"*.

**It spans.** Measured, not read: on bass-led bars the figure opens on the root at a median MIDI 54
and the bar's floor is 47 — a median drop of **7 semitones below its own anchor**. So the corpus's
answer for this engine is **52, which is what is shipped.** `FIGURATION_LOWER_TARGET_MIDI` is not
to be changed, in either direction.

#### What IS left, and it is a CELL property, not a seat one

Bach's seat-minus-floor is a median **4.5** semitones (CI [4.0, 5.0]). Ours is **7** on a bass-led
bar. Seat the same root and let the figure hang three semitones further below it, and the sounding
seat lands three semitones low — which is exactly the residual: **51 against 53.5.** The gap follows
from the same cause: our lower voice sits low, so the two hands read 20 apart against 18.

So the bass residual is **the drawn cell's downward reach from its anchor**, and the seat is
innocent. That is the third distinct thing the 2026-08-05 rooting fix has exposed, and unlike the
first two it is not a register-trajectory question at all — it belongs to the cell vocabulary and
the draw.

**Running the adversary's own six falsifiers against the engine, which it could not do** (it was
held away from `src/` and from composed output):

| # | its requirement | engine | |
|---|---|---|---|
| 1 | movement absolute minimum ≤ 44 — *"the decisive one"* | median **38**, worst 40 | **PASS** |
| 2 | bar floor median in [47, 50], p10 ≤ 42 | 47, p10 41 | **PASS** |
| 3 | seat median in [53, 55], share ≥ 55 in [0.40, 0.49] | **51**, **0.237** | **FAIL** |
| 4 | bar-to-bar \|Δ\| median 3, 0.024–0.042 of steps ≥ 12 st | 4.00, **0.039** | partial |
| 5 | gap median in [17.5, 18.5], collapsing with the bass | **20**, collapse 32.5 → 11 ✓ | partial |
| 6 | final-decile drop of 2–3 semitones | not measured | — |

Its "decisive" falsifier — that the engine never descends and would fail on compass — is **wrong,
and wrongly inferred rather than measured**: our per-piece lower-voice minimum is median 38 against
his 37, and every seed reaches 40 or lower. The engine's only real failures are #3 and #5's median,
and both are the one cell fact above.

**Two candidates survive as separate work, neither of them register.**

1. **The bar's lowest note states the chord root on 25.0% of our bars against Bach's 34.1–47.6%.**
   Metric B of §5.16 — the register-aware rooting, and the one Bob's blind reads track.
2. **The carrier swap is symmetric where Bach's texture is not.** In 60.5% of his two-voice bars
   the UPPER voice is the busier one and in only 26.7% the lower; ours runs 40.4 / 34.2. Note what
   the adversary killed here and what it did not: *"the bass sits higher when it is busy"* is dead,
   but the **ratio imbalance itself is confirmed** (0.6056 / 0.2673, n = 10,984) and it left it
   open with the words *"that is a separate finding and deserves its own session"*. It is §8 #7's
   density inversion, and this is the first corpus target it has ever had.

**A premise refuted in passing, and it is the engine's own.** Bach's two-voice bass states the
chord root in only **34.1%** of bars, and the bar's chord is in root position in only **43.6%** —
stable at 0.34–0.36 across two-, three- and four-voice textures and across the prelude slice. The
engine's premise, *seat a root every bar and play a figure from it*, is at odds with the corpus two
thirds of the time. The figure is not fundamentally a root elaboration; it is a line whose floor
happens to be the root about a third of the time. That does not license removing the rooting fix —
1.7% was pathological and 25% is much nearer 34% than 1.7% is — but it does say the target is
about a third, not "as high as possible".

### 5.18 · The BAR's pitch path — the design, now that the defect has an exact shape

A8 (§5.9) put the remaining architectural gap one layer below the harmonic plan and named it *"the
bar needs a generative model of its pitch path given the chord"*. §5.16 measures what that gap
actually is, and it is narrower and sharper than the campaign has been treating it.

**The rate is already right. Only the placement is wrong, and the placement has one cause.** Ours:
6.2% of same-chord pairs are exact repeats, against Bach's 5.9–8.2% — inside his band. Ours: 0.0%
of *adjacent* same-chord pairs are repeats, against his 17–24% against a 4–6% null. And 100% of our
85 identical pairs share (planned root, led role, bar index mod 4), with every distance a multiple
of 4. **The bar is a pure function of those three inputs.**

#### Act 1 — two changes the corpus licenses outright, neither of which is a new model

1. **Break the periodic lock-step.** `_PEER_RHYTHMS` has period 4, the mined swap period is 2, and
   4 % 2 == 0, so the (peer rhythm, lead role) pair recurs exceptionlessly (§5.14 #4). This is the
   *whole* mechanism of our duplication — not a contributor, the entirety of it, with zero residue
   in 85 pairs. De-correlating the two periods reduces the coincidence rate by roughly the ratio of
   the periods and costs nothing musically, because neither period is itself a corpus fact.
2. **Allow an ADJACENT repeat, at Bach's own rate.** Today it is not rare, it is *structurally
   impossible*: adjacent bars can never share a bar index mod 4, so the peer's rhythm always
   differs. Allowing it means holding the peer's rhythm and the lead role across an adjacent
   same-root pair, on a planned draw at 17–24%.

**And act 1 has a supply constraint that ties it back to row A3.** An adjacent repeat needs an
adjacent same-root pair to sit on, and we have 47 in 436 barlines — 10.8% — against Bach's `same`
marginal of 0.176. **A3's prolongation correction (`P(same|same)` 0.184 → 0.250, marginal 0.147 →
0.176) is therefore a prerequisite of the adjacent-repeat allowance, not an unrelated tidy-up:
without it there is not enough to repeat.** That is a causal chain from the row the campaign
re-ran to the fault the ear complains most about, and it was not visible before the duplication was
decomposed.

**And the chain closes on itself, which is why none of these is separately fixable — measured, not
argued.** Re-implementing the walk faithfully (`_by_class`'s diatonic support, `_weighted_pick`'s
renormalisation, `_pick_direction`'s reversal and `_closing_a_loop`, 200 walks of 45 bars in C),
with the re-measured A3 conditionals, and toggling the loop guard alone:

| | `same` | step | third | fifth | tritone |
|---|---|---|---|---|---|
| guard ON (as shipped) | **0.146** | 0.290 | 0.203 | 0.353 | 0.008 |
| guard OFF | **0.186** | 0.275 | 0.196 | 0.336 | 0.007 |
| **Bach, WTC-49** | **0.176** | 0.273 | 0.195 | 0.326 | 0.030 |

**With the guard relaxed the re-measured constants reproduce Bach's bar-to-bar marginal to within
0.010 on every class except the tritone.** The guard is the single thing standing between this
engine's harmonic fabric and the corpus — and it is not a tuning: it exists for exactly one reason,
which its own docstring gives, *"the spun families tile ONE invariant cell per chord, so an
alternating root pattern renders as literally the same bars."* **The engine cannot prolong like Bach
because its bar is a pure function of its root** — the same sentence as the mod-4 finding above. So:

> a bar that can differ on a repeated root (act 2) → `_closing_a_loop` can relax → prolongation
> reaches 0.176 → the supply of adjacent same-root pairs rises from 10.8% toward Bach's 17.6% →
> act 1's adjacent-repeat allowance has something to sit on.

Four things this campaign has been treating as separate items — A3's prolongation, the literal-repeat
guard, the verbatim-duplication fault and A8's missing bar model — are one dependency chain with a
single root. That is the strongest argument yet that act 2 is the campaign's real remaining work,
and it is an argument from mechanism rather than from the size of a residual.

#### What act 1 does NOT address, stated plainly

Breaking the lock-step makes the coincidence rarer; it does not give the bar a degree of freedom.
Two bars that still share (root, led role, rhythm slot) will still be byte-identical, because
nothing else varies — which is A8's 88–90% "genuinely new bar" restated as an engine property. In a
deterministic engine the only way a bar can differ from another bar with the same harmonic and role
context is for **the PLAN to carry a per-bar variation index**.

So the design act 2 asks for is exactly that, and A8 already supplies the menu it should draw from,
with weights:

| what the bar does against a same-chord predecessor | Bach's share | constraint |
|---|---|---|
| **recomposed** — a new bar in the same rhythm mould | 88–90% | contour-preserving recomposition is the base state (55–62% of ALL pairs) and is flat-to-negative on chord repetition |
| **exact repetition** | 5.9–8.2% | concentrated at ADJACENCY (17–24% of adjacent same-chord pairs) |
| **octave block-shift** | ~1.9–2.1% | lift 5.6–6.3 but 15 pairs in 5 pieces — a per-PIECE device, never a slice law |
| **uniform transposition** | — | **PROHIBITED**: anti-predicted at 0.39–0.48, because it is how Bach CHANGES chords |

plus a **bass-pitch-class hold** at ~49–51% against an ~18% base.

That index is a plan property, not a figure-layer one — which is where §5.10 already says the three
cheap add-ons belong — and it is what makes "he simply composes a different bar" expressible at all.
Its hard part is unchanged and is the honest residual: **the 88–90% recomposed class still needs a
generator**, and A8's decomposition of that mass found no responsive sub-class above ~2%. Act 1 is
cheap, corpus-licensed and removes 100% of the *measured* mechanism; act 2 is where the real model
still has to be authored.

### 5.19 · The harmonic plan's BUILD parameters — measured, and one of them is refused

§5.10 designs the plan but states no number a builder can draw from: *"a per-piece rate keyed on
metre"* is not a distribution, and *"a slot lands on a notated beat"* is not a seating table. Both
were measured, two independent readings, on the beat-aligned column. **THE ADVERSARIAL PASS DID NOT
RUN (session limit); nothing below is adopted.** The readings' bar tables both calibrate at
**100.0000%** against `vNoteStrict.bar` — one over 2,006,292 notes, the other exhaustively over
1,298 of 1,298 movements — and both independently discovered the same undocumented rule, which
belongs in the entity model: **a `tMovementMetre` row at or before `origin_tick` REPLACES
`tMovement.time_num/time_den`.** Without it calibration stalls at 99.2470% with every miss in four
movements (BWV 78/1, 248/4, 1060/2, 661/1).

**The parametrisation is events per NOTATED BEAT, not per bar — and that is a measurement, not a
preference.** Between-metre spread of the per-metre median collapses from a CV of 0.25–0.40 per bar
to **0.07–0.12 per beat**, while the within-metre spread is unchanged; per whole note of absolute
time it is worse than per beat. **Metre governs harmonic rhythm almost entirely through the
NUMERATOR**: draw the beat rate, multiply by `num`. Reading 2's phrasing is the one to keep — *the
notated beat, not absolute time and not the bar, is the unit Bach counts in.*

| metre | n movts | raw / beat | fully-named / beat | coverage-normalised / beat | → events per bar (full) |
|---|---|---|---|---|---|
| **4/4** | 515 | 0.5875 | **0.6950** | 0.7679 | **2.78** |
| **3/4** | 235 | 0.5208 | **0.6296** | 0.7014 | **1.89** |
| 2/2 | 70 | 0.6188 | 0.7730 | 0.8142 | 1.55 |
| **3/8** | 64 | 0.4583 | **0.5684** | 0.6994 | **1.71** |
| 2/4 | 56 | 0.5899 | 0.7113 | 0.7515 | 1.42 |
| 6/8 | 52 | 0.4474 | 0.5163 | 0.6406 | 3.10 |
| **12/8** | 48 | 0.3501 | 0.3526 | 0.5939 | 4.23 |

**The seating table** — bars with exactly two named events whose first is on the downbeat, which is
the engine's own case. The two readings gate the bars differently (one admits a root carried in from
the previous chord, the other takes fully-named bars only) and agree on the ordering everywhere and
on the shares to within about 5pp:

| metre | beat 2 | beat 3 | beat 4 | rest |
|---|---|---|---|---|
| **4/4** | 0.183 / 0.198 | **0.522 / 0.573** | 0.295 / 0.229 | — |
| **3/4** | 0.428 / 0.459 | **0.572 / 0.541** | — | — |
| **3/8** | 0.435 / 0.410 | **0.565 / 0.590** | — | — |
| 2/2, 2/4 | 1.000 (forced) | — | — | — |
| 6/8 | 0.094 / 0.133 | 0.111 / 0.042 | **0.398 / 0.575** | b5 0.145/0.042 · b6 0.252/0.208 |
| **12/8** | **REFUSED by both readings** — n = 87 and n = 8 | | | |

**Two questions §5.10 asks cannot be answered on this column, and saying so is the finding.** The
identifier's onset grid IS the notated beat — **0 of 162,461 onsets lie off it, in every metre**. So
(a) "what share of interior slots lands off a beat" answers 0.0000 *by construction*, a fact about
the instrument and not about Bach; and (b) **the bar midpoint is inexpressible in every triple
metre**, where it is a half-beat. §5.10 element 2 states the midpoint is refuted as an authoring
position; that conclusion survives, but the evidence for it must be the surrogate rather than the
zero: **the midpoint dissolves into the metric hierarchy.** Wherever it looks elevated it is also
the metre's secondary accent, and the same elevation appears at accents that are *not* midpoints —
in 9/8, where no midpoint exists on the grid at all, beat 7 is the single most-used interior
position (0.1431).

**The barline dominant is LARGER than §5.9 recorded, and the two readings agree to three decimals.**
Measured on contiguous event pairs rather than bar-to-bar: **+5 at 0.4120 / 0.4048 landing on a
barline, against 0.2517 / 0.2531 within the bar** (z = +55.8 / +40.3), with −5 *falling* to 0.0912 /
0.0891 and thirds collapsing from 0.309 to 0.168. All four metres the engine composes in agree
within 0.042. §5.9's 0.369-against-0.245 was the bar-to-bar reading of the same effect; at event
resolution it is 0.41 against 0.25. **Element 3 is the best-evidenced thing in the whole design.**

**Two cautions that bound what may be built.** *Ceiling censoring:* 70.4% of fully-named 2/2 bars
and 59.5% of 2/4 bars sit AT the two-event ceiling, and 38.4% of 4/4 bars at four — those metres'
rates are FLOORS, not measurements. *Coverage:* within a metre the raw events-per-bar figure
correlates with coverage at r = +0.62 (4/4) to +0.85 (12/8), so an uncorrected median is in
substantial part a measurement of how much of the harmony was named. **12/8 and 6/8 are the only
metres whose grid is fine enough to escape the ceiling, and they are precisely the metres whose
coverage is worst (0.58 and 0.63). There is no metre where both problems are small.**

**So the plan is buildable for 4/4, 3/4, 3/8 and the duple metres, and NOT for the compound ones** —
which is the open dotted-beat ruling arriving from a third independent direction, after A8's
withholding split and A4's den = 16 outlier.

### 5.20 · The two-voice close, measured twice — element 6's premise does not survive, but the headline is WINDOW-DEPENDENT and NOT settled

§5.10 element 6 reasons from five composed pieces: the final dominant sounds no leading tone, so *"in
a 2-voice texture the final dominant must place degree 7 in the melody"* and `cadenza_piana` /
`cadenza_grande` are *"structurally unavailable"* there. The corpus was asked — two independent
readings, both locating the close from the NOTES rather than the harmony column.
**THE ADVERSARIAL PASS DID NOT RUN (session limit), and the two readings DISAGREE on the headline.
Nothing here is adopted.**

**The disagreement is the finding, and it is a window definition.** How often does degree 7 sound at
all?

| window | reading 1 (n = 185) | reading 2 (n = 233) |
|---|---|---|
| the last 3 distinct degrees before the tonic | **49.19%** | — |
| the cadential dominant proper | 46.76% (clean V→I subset) | **55.79%** |
| the PENULTIMATE BAR | — | **71.67%** |
| the last TWO bars | — | **90.56%** |

So "half of Bach's two-voice closes have no leading tone" is true of a *tight* window and false of a
loose one, and the two readings chose differently. **This is exactly what the missing adversary was
for.** What both agree on, and what the design actually needs:

* **The UPPER voice carries it** — 85.7% / 91.6% of the movements where it sounds at all. Element 6
  is right about WHERE.
* **Mode makes no difference** (48.9% major vs 49.5% minor in reading 1; 75.0% vs 68.1% in
  reading 2's penultimate-bar window). §5.10's "`requires_major` is a red herring" is confirmed
  twice, from two different windows.
* The two commonest upper clausulae are **7-1** and **2-1** (38.4% / 28.6%), and the
  leading-tone-free tenorizans (3-2-1 major, ♭3-2-1 minor) is ~22.6% between them.

**The voice-count gate is refuted on either reading, and that much IS safe.** `cadenza_piana`'s
4-3-2-1 IS one of Bach's commonest two-voice closes (10.7%) and `cadenza_finale`'s 2-7-1 another
(9.5%). Gating them on voice count would remove a shape the corpus uses one close in ten, and would
make the close 100% seed-invariant into the bargain (§5.16). **Do not build that gate.**

**One population fact neither §5.10 nor this campaign had, and it bounds everything above:** only
**39.06%** of two-actuator closes never sound more than two distinct pitches from the dominant onset
to the end (max distinct pitches across the close: 2 → 39.1%, 3 → 17.6%, 4 → 21.5%, 5 → 14.2%,
6+ → 5.6%). **"Two actuators" is not "two voices" at a cadence** — Bach thickens the close. The
strict two-voice subset is n = 91 of 233, and it is that subset the engine must imitate.

**The engine's final TONIC is right, and conservative.** 60.5% of Bach's two-voice closes sound
nothing but the tonic pitch class and 82.2% put the outer voices an octave or two apart; ours is a
bare octave. Its bass is right too: 5 → 1 in 75.1% of his closes.

**The defect is one interval, and it is the one nobody named.** Read at the bass's last pre-tonic
onset, the interval between the two voices:

| | Bach (n = 185) | this engine |
|---|---|---|
| **dissonant 4th** | **35.7%** | 0 of 5 |
| 5th | 16.2% | — |
| major 6th / major 3rd | 9.7% each | — |
| minor 6th | 8.6% | — |
| **unison / octave** | **6.5%** | **5 of 5** |

**Bach's melody sits a dissonant FOURTH over the dominant bass — degree 1 over degree 5, the 4-3
suspension — and resolves through 7 or 2 to 1.** Ours sits on degree 2, a consonant fifth, and the
penultimate downbeat is a bare octave. And the reading's sharpest observation is that the engine's
*shape* is not the problem: upper 2-1 over lower 5-1 is Bach's **second most common joint close,
25.95%** — but inside that group 85.4% still form a dissonance against the dominant bass and 77.1%
form the dissonant fourth specifically. **The engine writes Bach's shape with the dissonance removed,
which is exactly a cadence that "stops rather than ends".**

**None of the three shipped final templates ever puts degree 1 over the dominant.** `cadenza_piana`
is 4-3-2-1 over 4-5-1 (octave, 6th, 5th, octave); `cadenza_grande` is a longer descent of the same
kind; `cadenza_finale` is 4-2-7-1 over 4-5-1. So this is a template-CONTENT defect, not a gate or a
mode defect, and the fix is to author Bach's own commonest shape — **1-7-1, 20.8%, the cantizans
with its 4-3 suspension** — which the engine does not possess in any metre.

**Two corpus traps recorded because they would silently corrupt any re-measurement.** (1) `tHarmony`
is withheld at the final note's offset in **71.1%** of movements — its beat-windowed spans stop at
the last onset, so the final tonic has no span and anything reading "the last harmonic event" from
the column is reading the final DOMINANT. (2) **`vMovement.key` is a key SIGNATURE, not a key**:
keyed to it the bass lands on "degree 6" at the final tonic in 19.5% of closes, because relative
major and minor collide (BWV 807's A-minor prelude is labelled C major). `tCadence.key` gives
91.3% on degree 1 and is the reliable field.

### 5.21 · Row A3 RE-RUN — two readings agree bit-for-bit, and it is STILL NOT ADOPTED

The prompt's task 1, and the stated prerequisite of §5.10: `ROOT_MOTION_TRANSITION` and
`MOTION_REVERSAL_P` are what `planner.harmonic_grammar` samples on every bar of every
device-schedule prelude, and §5.11 had them on ONE reading. Two independent implementations were
run, blind to each other, on the constants' own WTC-49 population.

**They agree BIT-FOR-BIT** — every transition cell to ten decimal places, every reversal, the same
n (1,009 bigrams from 2,321 candidates; 1,285 moves from 2,370 pairs). Both bar tables calibrate at
**100.0000%** against `vNoteStrict.bar` over 2,006,292 notes. And they reproduce §5.11's single
reading exactly.

| | shipped (retired column) | **re-measured, WTC-49** | n | cluster boot 95% |
|---|---|---|---|---|
| P(step \| step) | 0.474 | **0.3824** | 272 | [0.307, 0.459] |
| P(fifth \| fifth) | 0.239 | **0.4223** | 341 | [0.319, 0.531] |
| P(same \| same) | 0.184 | **0.2500** | 168 | [0.168, 0.329] |
| P(third \| third) | 0.289 | **0.3350** | 200 | [0.261, 0.406] |
| reversal, step | 0.569 | **0.5288** | 104 | [0.423, 0.644] |
| reversal, fifth | 0.557 | **0.5764** | 144 | [0.448, 0.679] |
| reversal, third | 0.500 | **0.3582** | 67 | [0.230, 0.509] |
| marginal (same/step/third/fifth/tritone) | .147/.381/.241/.178/.053 | **.176/.273/.195/.326/.030** | 1,285 | — |

**THE RECONCILIATION THE ROW WAS ASKED TO EXPLAIN, COMPUTED RATHER THAN ASSERTED.** P(continue a
+5 run) = P(fifth\|fifth) × (1 − reversal_fifth) = 0.4223 × 0.4236 = **0.1789**, so the mean length
of a run of ≥ 2 is 1 + 1/(1 − 0.1789) = **2.22** — *exactly* Bach's measured mean chain of 2.22. A
high P(fifth\|fifth) and a short chain are the SAME fact, and the three numbers are mutually
consistent to two decimals. Under the shipped pair they were not (0.106 → 2.12 with a 0.239
transition; the retired column got the transition badly wrong and the reversal roughly right, and
the error cancelled). The sign split confirms the mechanism directly: of 144 fifth→fifth pairs,
(+,+) 46 · (+,−) 47 · (−,+) 36 · (−,−) 15 — oscillation and chaining in almost equal measure, with
the descending chain never dominant.

**The engine consequence, PREDICTED before any code change** (the walk re-implemented faithfully —
diatonic support, renormalisation, reversal, loop guard — 200 walks of 45 bars in C; the simulation
reproduces the shipped engine within 0.02 on four of five classes, the fifth's +0.041 being the
`TONIC_CLOSE = (5, 1)` appended at every phrase seam):

| | simulated, shipped | engine, measured | simulated, re-measured | **predicted engine** | Bach |
|---|---|---|---|---|---|
| same | 0.127 | 0.106 | 0.146 | **~0.125** | 0.176 |
| step | 0.409 | 0.400 | 0.290 | **~0.281** | 0.273 |
| third | 0.262 | 0.242 | 0.203 | **~0.183** | 0.195 |
| fifth | 0.189 | 0.230 | 0.353 | **~0.394** | 0.326 |
| tritone | 0.013 | 0.023 | 0.008 | **~0.018** | 0.030 |

Step and third would land essentially ON Bach; the chain stays right (2.13, max 4); **fifth would
OVERSHOOT at ~1.21×** — inside §4's own 1.5× band, but it must be said rather than discovered; and
**`same` would stay low and cannot be fixed by the matrix at all** (§5.18: `_closing_a_loop` is the
cap, and relaxing it lands every class within 0.010 of Bach). **The TRITONE cannot be fixed by the
sampler either**: only 2 of 7 diatonic degrees reach one (4→7, 7→4), so the emitted rate is ~2/7 of
the drawn weight whatever the matrix says. Bach's 0.030 needs roots outside the diatonic set — it
is element 5's chromatic slot, not A3's.

#### And it is NOT ADOPTED, because the third pass did not run

**The adversarial implementation hit the session's usage limit and never completed.** The campaign's
standard — the one that has now killed ten premises — is two independent readings PLUS an
adversarial pass, and the prompt states it again: *"Do not write anything into the constants on one
reading."* Two agreeing readings are not that standard, and agreement is precisely what a shared
definitional error produces. **`constants_harmonic_grammar.py` is UNCHANGED.**

What the readings did supply of the adversary's job: movement-cluster bootstraps (4,000 resamples),
an i.i.d. sign null for the reversals (step's excess over null is only **+0.029** — the step reversal
is close to chance, where the shipped 0.569 was a real effect; the fifth's is +0.100), the 846/846a
dedup (no headline moves), the cadence-filter question (the shipped provenance's "away from a
cadence" filter is not reproducible in number and is immaterial either way), and a withholding
audit showing the bar-level sample is **not** downbeat-biased (excess ≤ 1.6pt, zero corpus-wide) —
though it costs 45.8% of pairs and 56.5% of bigrams.

What is still un-attacked, and what the next session must run before writing anything: shuffled-null
LIFTS per transition cell; the direction-availability confound; conditioning on the current ROOT
rather than the class; leave-one-movement-out stability; decomposing P(fifth\|fifth) by mode, metre,
texture and position; and the per-piece-draw test that killed A4's flagship. **Note the third
reversal in particular: 0.3582 at n = 67 with a bootstrap interval of [0.230, 0.509] that contains
the shipped 0.500, while the corpus reads 0.493 and the prelude slice 0.385. That number is not
ready to ship on any evidence now in hand.**

### 5.22 · Rows A5 and A6 RE-RUN — three readings agree bit-for-bit, and A6's correction to §1.1 was the artefact

§5.9 ruled A3's conditionals stale because they were mined the day before the chord identifier
landed. **That argument does not stop at A3.** Every number in
`common/constants_harmonic_grammar.py` is a statistic over `tHarmony` roots read at the downbeat,
and the file's own header dates all of them to the 2026-08-02 corpus. Rows A5 (the circle chain as
a device) and A6 (genre invariance) were never asked the question. They are asked here.

**Standard met in full, and the adversary ran BEFORE anything was written rather than last.**
Three implementations sharing no code path — one through the corpus's own `MetreMap`, one building
the bar grid from `origin_tick` + head signature + `tMovementMetre` in integer ticks, one written
to attack the result — **agree on every movement they share, with zero disagreements**: readings 1
and 2 on 49/49 WTC-49, 125/125 prelude slice and 1,199/1,199 corpus-wide (reading 2 drops 22
movements carrying no measurable move at all, which is a population edge, not a disagreement), and
reading 1 against the adversary on all **1,221/1,221**. Every bar table calibrates at
**100.0000%** against `vNoteStrict.bar` (2,007,005 notes corpus-wide). Reading 1 also reproduces §5.11's
independently-taken chain figures exactly (WTC-49 209 runs / mean 2.22 bars / max 6 / 19.8% of
barlines inside one; slice 625 / 2.28 / 6 / 20.1%) and its `n` to 0.07% (51,079 moves against
51,114 pairs).

Definitions, stated because the shipped constants leave them implicit: a **chain** is a maximal
run of consecutive `folded == +5` moves, **counted in barlines**, of length ≥ 2 — so a chain of 2
spans 3 bars. A bar whose start falls in a withheld gap has no downbeat root, and its moves are
dropped, never bridged.

#### THREE quantities have been called "the mean chain", and conflating them is the live hazard

This must be pinned before anything below is read, because §5.11's clean-column figure and
`CIRCLE_MEAN_RUN_TARGET` have already been mistaken for the same number, which would make the
constant look refuted by a measurement that does not touch it.

| | what it counts | unit | WTC-49 |
|---|---|---|---|
| §5.11 / §5.21's **2.22** | ALL maximal `+5` runs, singletons included, POOLED | **bars** (moves + 1) | **2.220** |
| mean chain of the ≥ 2 population | runs of ≥ 2 only, pooled | barlines | 2.314 |
| `CIRCLE_MEAN_RUN_TARGET` / `_CEILING` | ALL maximal runs, per movement, then the p90 / max **across movements** | barlines | p90 1.333 / max 2.333 |

The identification of the first row is not inference. On WTC-49 the corpus holds 255 `+5` moves in
209 maximal runs, so 255/209 = 1.220 moves per run and **2.220 bars** — §5.11's 2.22 — with the
longest run 5 moves, **6 bars** — §5.11's max 6 — and 255/1,285 = **19.8%** of barlines inside one,
§5.11's own third figure. On the prelude slice the same three reproduce at 2.283 / 6 / 20.1%
against §5.11's 2.28 / 6 / 20.1%. Six quantities on two populations; the unit is settled.

**So §5.11's 2.22 and the shipped 2.0 were never in disagreement** — they are a pooled per-run mean
in bars and a p90 of a per-movement distribution in barlines. The constants' figures were stale by
provenance, which is why they are re-measured here, and NOT by contradiction with §5.11.

**And A3's reconciliation is UNMOVED.** §5.21 adopts A3 partly on
`P(fifth|fifth) × (1 − reversal_fifth) = 0.1789 → 1 + 1/(1 − 0.1789) = 2.22`, "exactly Bach's
measured mean chain". That is the first row above, and this re-measurement reproduces it to three
decimals rather than moving it. Note the algebra is ambiguous where the measurement is not:
`1 + 1/(1 − q)` and `2 + q/(1 − q)` are the same expression, so the formula alone cannot say
whether it predicts the pooled all-runs mean in bars (2.220) or the ≥ 2 mean in barlines (2.314).
The corpus says the former. **A3's headline evidence and A5's constants are therefore NOT the same
measurement written twice** — they are two statistics over one column, and only the second moved.

| A5 statistic | shipped (retired column) | **corpus, clean** | WTC-49 | prelude slice |
|---|---|---|---|---|
| movements / bars | 439 / 26,693 | 1,221 / 86,065 | 49 / 2,419 | 126 / 7,075 |
| bars with a named downbeat root | ~all | 74.2% | 70.5% | 72.3% |
| **chains ≥ 2, per 100 bars** | **1.27** | **1.405** [1.284, 1.528] | 1.447 | 1.682 |
| chains ≥ 2, per 100 *measured moves* | ~1.27 | **2.367** | 2.724 | 2.991 |
| **2 or 3 barlines** | **89.7%** | **84.3%** | 94.3% | 84.9% |
| mean chain (barlines) | — | 2.521 [2.458, 2.588] | 2.314 | 2.487 |
| median chain span | 3 bars | 3 bars | 3 bars | 3 bars |
| movements with NO chain ≥ 2 | 60.6% (35/49 WTC) | 60.9% | 65.3% (32/49) | 60.3% |
| movements with NO chain ≥ 3 | 86.8% | 83.5% | 85.7% | 82.5% |
| **longest chain anywhere** | **12 / 21** | **6** | 5 | 5 |
| movements whose longest is ≤ 5 | 96.2% | 99.4% | 100% | 100% |
| per-piece mean run — median | 1.33 | **1.00** | 1.00 | 1.00 |
| per-piece mean run — p90 | **2.0** | **1.571** | 1.333 | 1.667 |
| per-piece mean run — max | **4.17** | **3.000** | 2.333 | 3.000 |

**The shape of the change is the opposite of what §5.11's marginal shift predicts.** The `+5`
share of moves nearly doubled with the column (fifth 0.187 → 0.326), so the naive expectation is a
chain rate several times higher. It is **1.27 → 1.405 per 100 bars**, +11%; corrected for the 26%
of bars the clean column withholds — which the retired column never did, and which can only
*suppress* a chain by breaking it — **1.27 → 2.37**, a doubling and no more. Longer runs did not
appear, because run length is governed by the continuation probability, and §5.21 already computed
that: `P(fifth|fifth) × (1 − reversal_fifth) = 0.179`, mean run 2.22 bars. **A5's picture — rare,
short, 2–3 barlines, most movements have none — is the same picture on the clean column.**

**What DIED is A6's side-correction, not A5.** A6 corrected §1.1's *"Bach's longest run anywhere
is 5"* to *"true of the WTC-49 only; the corpus reaches 12 (prelude BWV 534/1) and 21 (toccata BWV
540/1)"*. On the clean column, with the strict predicate, **BWV 534/1 tops out at 4 and BWV 540/1
at 1.** The corpus maximum is 6, and 99.4% of movements top out at ≤ 5. §1.1's original claim was
very nearly right and A6's correction was reading the retired column's noise.

#### The adversary, five attacks, none of which overturned it

1. **The predicate.** Under the refuted loose reading `abs(folded) in {5, 6}` the corpus yields
   3,124 chains against 1,209 and **max 12 — A6's own number.** 54.3% of loose runs are not pure
   `+5`, against 17.8% on the retired column: the artefact is *three times worse* on the clean
   column, because beat-alignment sharpened the tritone motions too. `CIRCLE_STEP_SEMITONES` is
   more load-bearing now, not less.
2. **Withholding.** The headline attack: 26% of bars have no root and an unnamed bar BREAKS a run,
   so "max 6" could be pure gap. Re-measured with unnamed bars **bridged**, the maximum is still
   **6** and the per-piece mean maximum still **3.000**; chains rise 1,209 → 1,542 while the mean
   *falls* 2.521 → 2.460. The collapse is the column, not the gap.
3. **Population.** Shipped pooled 439 movements, ours 1,221. On slices of ≥ 15 movements only
   (1,040 movements) the rate is **1.410** against 1.405 — not a population effect. Per metre, 12/8
   is the one outlier (0.283 per 100 bars at a 39.2% named share), which *deflates* the pooled
   figure; every simple metre sits in 1.37–1.67.
4. **Resampling.** Movement-cluster bootstrap, 2,000 resamples: rate 1.405 **[1.284, 1.528]** — the
   shipped 1.27 sits just outside — and mean chain 2.521 **[2.458, 2.588]**.
5. **The extremum.** `CIRCLE_MEAN_RUN_CEILING` rests on a per-piece *maximum*, which is fragile by
   construction. Leave-one-out leaves it at 3.000 (BWV 527/1, 558/1 and 581/1 tie), but the
   distribution below it is p99 2.400, p95 1.857, p90 1.571 — so the ceiling is a statement about
   three movements and is recorded with its distribution beside it.

#### A5's functional shape — confirmed except in one clause, which is refuted

Re-measured against the marginal over every named downbeat (lifts; entry/exit renormalised to
exclude the withheld-neighbour category, which the retired column could not produce):

| clause | shipped | corpus, clean | prelude slice | WTC-49 |
|---|---|---|---|---|
| DEPARTS a dominant | 2.17x | **2.11x** | 2.26x | 1.52x |
| LANDS on a predominant | 1.94x | **1.72x** | 1.73x | 1.68x |
| does NOT land on the tonic | 0.72x | **0.67x** | 0.55x | 0.73x |
| **FOLLOWED by a dominant** | **1.76x** | **1.27x** | **0.83x** | **0.65x** |
| entered from a step / a third | 0.355 / 0.305 | 0.285 / 0.235 | 0.333 / 0.267 | 0.179 / 0.321 |
| left to a step / a third | 0.365 / 0.273 | 0.333 / 0.218 | 0.389 / 0.232 | 0.290 / 0.226 |
| entered from / left to another fifth | "essentially never" | **0.179 / 0.168** | 0.211 / 0.168 | 0.286 / 0.258 |
| median position through the movement | 0.45 | 0.506 | 0.471 | 0.321 |

Three of the four functional clauses hold. **"FOLLOWED by a dominant" does not**: corpus-wide it is
a weak 1.27x, and on both prelude populations — the ones element 4 is authored for — it is *below*
baseline, with the tonic the commonest follower. The clause is struck.

**"Essentially never from or to another same-direction fifth" is also wrong, and it was wrong as
stated rather than as measured.** A neighbouring `+5` cannot exist — it would extend the chain — so
the only fifth a chain can be entered from or left to is a `−5`, a *direction reversal*, and that
happens at 0.17. That is not an anomaly, it is §5.21's oscillation mechanism seen from the other
end (of 144 fifth→fifth pairs: (+,−) 47, (−,+) 36). And a chain is framed by a REPEATED ROOT far
more often than the shipped text admits — `same` at 0.249 in / 0.204 out, a class it does not
mention at all.

#### Row A6 itself SURVIVES — one grammar, not per-slice grammars

A6's headline is a between-slice comparison of marginals off the same column, so it inherits the
same question. Re-run on a stated population (genre-resolved slices with ≥ 15 movements, each
movement carrying ≥ 20 measured moves: **14 slices, 614 movements, 35,789 moves**; A6's own 11-slice
/ 525-movement set is not reconstructible from this document):

* **65 containments out of 65** — every one of the 13 non-prelude slices, on every one of the five
  motion classes, falls inside the prelude slice's own per-piece p10..p90 band.
* Between-slice sd against within-slice per-piece sd: **0.348 / 0.366 / 0.359 / 0.218 / 0.251** for
  same / step / third / fifth / tritone — "roughly a quarter", as A6 said, on both columns.

The widest slice marginals are menuet (`same` 0.320, `step` 0.190) and trio (`step` 0.359), and
both sit inside the band. **"One grammar, not per-slice grammars" is confirmed on the clean
column**, which is what the four promoted slice grammars rest on.

#### Two things found while measuring, and neither is what the audit expected

* **Not one of the five `CIRCLE_` constants is read by any code, and neither is
  `ROOT_MOTION_TARGET`.** `planner.harmonic_grammar` imports `MOTION_CLASS_BY_ABS`,
  `MOTION_CLASSES`, `MOTION_REVERSAL_P`, `MOTION_SAME` and `ROOT_MOTION_TRANSITION`, and that is the
  whole live surface. So `CIRCLE_MEAN_RUN_CEILING` is **not** an acceptance gate that has been
  passing or failing pieces on a retired measurement — §6's *"mean circle-chain length < 2 bars
  outside a declared circle device"* is still an unbuilt check, and these constants are the
  measurement it will be written against. Adopting them changes no engine behaviour today.
* **The engine side of the ceiling's own comparison was never taken on the strict predicate.** The
  constants cite *"our `prelude_fortspinnung` measures 10.71, which is outside the entire corpus"* —
  but 10.71 comes from §1.1's table, which counts `5 or 6 semitones`, the **loose** predicate,
  while the corpus ceiling is strict `+5`. §5.11's engine re-read gives mean `+5` chain 2.00–2.50,
  max 4 — but for `prelude_figural` after the sampler was rebuilt, not for `prelude_fortspinnung`.
  **There is no like-for-like engine number for the ceiling to indict.** The comparison is struck
  from the constants rather than repeated; taking it belongs with whoever next runs a fortspinnung
  sweep.

**Adopted.** The four `CIRCLE_` values and the A5 comment block are rewritten on these figures,
and the file's stamp is split per row — A5/A6 on the 2026-08-04 beat-aligned column, A3's marginal,
transition and reversal still on the retired 2026-08-02 one, pending the task-1 adversary. §5.21's
rule stands: A3's three tables are ONE reading and move together or not at all.

### 5.23 · Row A3's adversarial pass RUN — the row is REFUSED, and the object is wrong, not the values

The prompt's task 1, and the standard the campaign has applied ten times: two independent readings
plus an adversary. §5.21 had the two readings and its adversary died on the session limit. It ran
here — four lenses, plus a third full re-derivation, plus a synthesis pass. **`constants_harmonic_
grammar.py`'s A3 block is still unchanged, and now it is unchanged on evidence rather than for want
of it.**

**Seven independent implementations reproduce all thirteen figures BIT-FOR-BIT** — three full
re-derivations and four adversarial lenses, on bar calibrations of 100.0000% (47,011 / 47,011 notes
on WTC-49; 2,007,005 / 2,007,005 corpus-wide). That is the third, fourth and fifth agreement in a
row, and it settles only that they share one definition. **The definition is where the row fails.**

#### The three findings that override every per-cell ruling

**W1 — the transition table carries NO sequential information for three of four classes.** The
correct null is a *composition-preserving* one: permute the class labels among a movement's own
slots, holding each movement's own mix and gap structure fixed, destroying order alone. Against it:

| cell | observed | null | lift | p |
|---|---|---|---|---|
| fifth → fifth | 0.4223 | 0.3946 | 1.07 | **0.180** |
| same → same | 0.2500 | 0.2030 | 1.23 | **0.090** |
| step → step | 0.3824 | 0.3240 | 1.18 | 0.015 → **dead after correction** |
| **third → third** | **0.3350** | **0.2279** | **1.47** | **0.0004** |

Only `third` clears Bonferroni-25, and it clears in all three bar-root readings. An out-of-sample
test agrees from a second direction: leave-one-movement-out predictive log-loss over 46 folds,
movement-clustered, gives conditioning on the previous class **+0.0238 bits with a 95% CI of
[−0.0631, +0.0112] straddling zero** and only 24 of 46 movements improving — a coin flip. Mutual
information is 0.054 bits, 2.6% of the marginal entropy.

> **`ROOT_MOTION_TRANSITION` should be `ROOT_MOTION_TARGET` plus ONE third-stickiness term of
> about +0.10 — not twenty-five free cells.** The campaign has re-measured those cells three times;
> this is the finding that says it should stop.

One trap recorded so it is not re-fallen-into: a *diagonal-minus-pooled-marginal* comparison shows
all four diagonals exceeding the marginal, and that is **not** a counter-argument. It baselines on
the pooled marginal and therefore absorbs between-movement composition — a fifth-heavy prelude
contributes disproportionately many fifth→fifth pairs. It measures a Simpson effect. The
composition-preserving null is the correct baseline.

**W2 — the conditioner is the wrong variable, and the process is not first-order anyway.** The
CURRENT ROOT's scale degree (relative to `tHarmony.local_key` / `tKeyArea`, never `vMovement.key`)
gains **+0.0759 bits/motion out of sample with a movement-clustered CI excluding zero**, 32 of 46
movements improving; MI 0.158 bits (7.6%) against prev-class's 0.054 (2.6%), a factor of 2.9. The
degree table's swings dwarf the transition table's — degree ♭6 → third .508 / fifth .017; ♭7 → step
.565; 5 → fifth .503 — and combining the two conditioners is **worse** out of sample than degree
alone (2.0595 against 2.0326 bits), so at n = 1,009 only one is estimable and it is not the one
that ships. Second order departs significantly from the first-order prediction (G² = 120.754,
df 80, n = 807 trigrams, permutation p = 0.0047) while first order captures 2.6% of the entropy:
**the parametrisation is misspecified in both directions at once.**

**W3 — a scalar is the wrong SHAPE for `fifth` and for `tritone`.** P(fifth|fifth) has a
per-movement dispersion ratio of 2.858 (df 26), parametric-bootstrap **p = 0.00005**; per movement
it runs p10 0.067 to p90 0.661 with three preludes at exactly 0.0 and one at 0.903, and it **decays
−0.146 from opening to closing within each piece** (permutation p = 0.0164). P(step|step) is not
materially overdispersed (ratio 1.260, p = 0.120) — a scalar is defensible there and not here. This
is the A4 kill pattern for the fourth time in this campaign.

#### The per-constant ruling

| constant | shipped | proposed | **ruling** |
|---|---|---|---|
| `ROOT_MOTION_TARGET` | .147/.381/.241/.178/.053 | .176/.273/.195/.326/.030 | **ADOPT, but at ≈ .185/.285/.205/.289/.036** |
| diagonal `same` | 0.184 | 0.2500 | **REFUSE** |
| diagonal `step` | 0.474 | 0.3824 | **REFUSE the cell; the marginal carries it** |
| diagonal `third` | 0.289 | 0.3350 | **REFUSE the change — the shipped value is right** |
| diagonal `fifth` | 0.239 | 0.4223 | **REFUSE** |
| reversal `step` | 0.569 | 0.5288 | **REFUSE BOTH** |
| reversal `third` | 0.500 | 0.3582 | **REFUSE the change — the shipped value is right** |
| reversal `fifth` | 0.557 | 0.5764 | **REFUSE BOTH** |

**`ROOT_MOTION_TARGET` is the one thing to adopt, and not at the proposed values.** The DIRECTION is
unanimous and decisive — every shipped value falls outside all eight population intervals, so the
founding marginal was genuinely wrong and wrong in the direction A3 claims. The MAGNITUDE is not:
`fifth` reads .326 (strict) / .292 (nearest-in-bar) / .286 (next-chord) / .260 (carry-forward) /
.3014 (corpus). The strict reading is the one that DROPS a bar when its downbeat has no chord, and
that drop is biased toward motion; two lenses instead *repaired* the 29.5% gap and tested which
repair is right (a gap downbeat fits the NEXT chord 38.0% of the time against 12.8% for
carry-forward), and they converge on ≈ .185/.285/.205/.289/.036.

Three caveats ride with it, and each is load-bearing:

1. **Every class is overdispersed piece to piece** (fifth sd .149, step .125, third .091, same .072;
   overall multinomial ratio 2.627 on df 148). This is a POPULATION mean, not a per-piece target.
2. **The tritone entry is wrong in shape AND undeliverable.** Median prelude exactly 0.000, 20 of 38
   preludes contain none; and the engine's draw-class-then-renormalise-over-available-degrees
   realises .030 as **0.0070** — a 4.3× under-emission, because a tritone root move is reachable
   from only 23.4% of diatonic states. Shipping a flat per-bar .030 puts a tritone in every piece.
3. **`same` is not a root motion at all.** Chord-to-chord sampling gives `marginal[same] = 0.000` on
   every one of eight populations: the cell measures only how often a chord outlives a bar, i.e.
   harmonic rhythm. It is also the least slice-stable cell measured (.2500 → .3007 → .3783 → .3311)
   and its input coverage varies from 25.7% of downbeats (BWV 850) to 100% (BWV 846).

**Two SHIPPED constants are refuted in passing, which no previous pass had established.**
`MOTION_REVERSAL_P[step] = 0.569` is not merely imprecise, it is on the wrong side of chance: the
two best-powered estimates put step BELOW 0.5 (prelude pooled 0.4118 [0.3460, 0.4898] p = 0.022;
corpus 0.4658 [0.4404, 0.4929] p = 0.013) while WTC-49 puts it above. `[fifth] = 0.557` is excluded
by the corpus interval 0.5052 [0.4803, 0.5299]. And the WTC figure for `fifth` is carried by ONE
movement — BWV 893 supplies 28 of the 144 pairs at 0.714, and removing it drops the headline to
0.5431.

**`MOTION_REVERSAL_P[third] = 0.500` and its comment "3rds reverse at chance; no directional
preference measured" are CORRECT and confirmed** — indistinguishable from 0.500 on all four
populations (p = 0.071 / 0.177 / 0.514 / 0.649), corpus 0.4927 [0.4607, 0.5252]. §5.21 flagged this
cell as "not ready to ship on any evidence now in hand"; it is now settled, in favour of leaving it
alone.

#### Why the reversals fail: they measure the diatonic scale, not Bach

The sharpest single result of the pass. A "reversal" requires both directions to be available, and
in a diatonic scale they usually are not:

* **the step availability baseline is exactly 0.5 in every diatonic scale** — so a measured step
  reversal near 0.5 is the scale, not a preference;
* **22 of the 144 fifth→fifth pairs were FORCED to reverse** at scale degrees 4 and 7, giving an
  availability baseline of **0.5694** against the observed **0.5764** — a lift of **1.012**.

The measured reversal preference is, to two decimal places, the shape of the seven-note scale.

#### The chain reconciliation is VOID as evidence — do not cite it again

§5.21 adopts A3 partly on `P(fifth|fifth) × (1 − reversal_fifth) = 0.1789 → mean run 2.22`,
"*exactly* Bach's measured mean chain". §5.22 then confirmed the 2.22 is unmoved. Both are true and
the inference is still worthless:

| model | predicted mean run (bars) |
|---|---|
| A3 as proposed | 2.2179 |
| **the marginal alone**, no transition table, no reversal parameter | 2.2476 |
| a random reordering of Bach's own moves | 2.2612 |
| the constants recommended here (fifth = marginal, reversal = 0.500) | 2.1689 |
| observed | **2.2201**, movement-clustered CI **[2.1356, 2.3028]** |

**Four mutually contradictory models sit inside the observed interval**, and their entire spread
(0.092) is barely one half-width. A test that four contradictory models all pass is not a test. It
discriminates exactly one thing — that the *shipped* constants are too weak (2.1184, outside).

Worse: **Bach's `+5` moves chain LESS than a random reordering of the very same moves.** The
within-movement permutation null gives p(null ≥ observed) = 0.9065 on the mean and 0.9135 on the
count. The chaining is fully explained by the marginal share of `+5` plus the gap structure; there
is no sequential circle-of-fifths surplus to reconcile with.

And the reversal term is the wrong quantity for the question anyway: a `+5` chain is
DIRECTION-specific, but 0.5764 is class-pooled, and the sign split — (+,+) 46, (+,−) 47, (−,+) 36,
(−,−) 15 — gives a continuation rate for `+5` departures of 46/93 = 0.4946, not 0.4236. **70.6% of
`−5` departures turn round against 50.5% of `+5` departures**, so the apparent precision of the
match is an artefact of averaging over the very asymmetry the chain question is about.

**A units note that belongs beside §5.22's table.** "209 runs of 2+, mean 2.22, max 6" reproduces
exactly, but only under the BARS convention, in which **209 counts ALL maximal `+5` runs including
singletons**, re-expressed as bar-spans (255 `+5` moves in 209 maximal runs). Under the MOVES
convention it is 35 runs, mean 2.31, max 5. A reader taking "209 runs of length ≥ 2" to mean 209
chains of two or more moves is wrong by a factor of six.

#### Two more claims killed in passing

* **A6's genre-invariance.** "Between-slice sd about a quarter of within-slice per-piece sd" reads
  0.27–0.35 (marginal), 0.34–0.49 (diagonal), 0.42–0.51 (reversal), and a genre-label permutation
  test finds REAL genre signal in every marginal cell (p ≤ 0.009) and every diagonal cell
  (p ≤ 0.025), obs/null 1.37–1.81. **Genre is not a nuisance parameter here**, and `diagonal[fifth]`
  in particular is genuinely genre-dependent (prelude ≈ 0.42, corpus 0.3692 [0.3547, 0.3834]).
* **§5.21's own sign-null RECIPE** (though not its numbers). "Shuffle the signs of the moves within
  each movement, preserving the class sequence" migrates the zero-signs of `same` moves and the
  fixed `+6` of tritones into step/third/fifth slots and returns a null reversal rate of ~0.60 —
  above the 0.5 ceiling any i.i.d. sign process can produce. **The shuffle must be within CLASS as
  well as within movement.** §5.21's reported excesses (+0.029 step, +0.100 fifth) are nonetheless
  reproduced to the digit against the analytic null.

#### The ONE measurement that would end row A3

**The degree-conditioned emission table** — P(motion class | scale degree of the current root
relative to the local key) — tested against a **composition-preserving** shuffle null, at CORPUS
power (the two-actuator keyboard slice at 198 movements, or all 1,216, giving 8,000–25,000 bigrams
instead of 1,009), movement-clustered, run under all three bar-root fillings.

W1 and W2 together say the OBJECT is wrong, not the values — and every per-cell ruling above is a
ruling about values inside an object two independent lenses have condemned. If the degree table
survives, `ROOT_MOTION_TRANSITION` is **deleted** rather than re-tuned and all eight rulings become
moot. If it does not, the mechanism collapses cleanly to `ROOT_MOTION_TARGET` plus a single
third-stickiness term of ≈ +0.10. **Either outcome ends the row; no other measurement can.**

It was not run because each lens crossed exactly one of the three necessary axes and none crossed
all three: lens 1 built the composition-preserving null but applied it only to the prev-class
conditioner on WTC-49; lens 2 built the degree conditioner but scored it against the marginal, never
against a composition-preserving null; lens 3 attacked shape and definition and never touched the
conditioner; lens 4 widened the population to eight nested slices but carried only the prev-class
cells across them.

---

### 5.24 · The two-voice texture BUILT — and the density inversion has one root cause left

The prompt's task 3, and §8 #7's density inversion, which had never had a corpus target before
§5.17 gave it one. **Built, measured on 12 seeds, and it is the only thing this session shipped.**

**The baseline moved under the session and this is recorded so it is not mis-attributed.** Master
advanced mid-work (the A5/A6 re-measurement and the invention grammar), and the merged master
composes differently: on the 12-seed `prelude_figural` C sweep it carries **2 hard faults of its
own** (2 `parallel_perfect`), where the pre-merge master carried none. Every before/after below is
against the MERGED master, re-measured, not against §5.16's numbers.

| | merged master | **built here** | Bach |
|---|---|---|---|
| hard faults | **2** | **1** | — |
| upper-busy / lower / equal | .402 / .336 / .262 | **.543 / .224 / .233** | .605 / .267 / .136 |
| led-role soprano share | .598 | **.699** | ~.694 |
| exact pairs sharing (root, led role, bar mod 4) | **83 of 84** | **13 of 65** | — |
| exact repeats, share of same-chord pairs | .062 | .048 | .059–.082 |
| the bar's lowest note states the root (metric B) | .464 | .449 | .341–.476 |

Three changes, each with its measurement:

1. **The peer's density is bounded by the FIGURE's.** `peer_onsets_in_bar` drew from a fixed 1/8
   grid with no reference to the figure's rate, so a bar whose cell ran quarters got eight quavers
   of accompaniment under four crotchets. The module's own constant *said* the relationship — "the
   peer's base grid: an 8th note (half the 16th figure)" — and then hard-coded the 1/8, so it held
   only for a 16th figure. It is now `max(1/8, bar_length / figure_notes)`; a 16th figure keeps the
   shipped grid to the note.
2. **The carrier swap is ASYMMETRIC**, at §5.17's measured 2.27 : 1. A swap that hands the figure
   over in equal turns cannot produce an unequal texture whatever else changes. The soprano turn
   takes the mined period, the bass turn `period / 2.27` floored at one bar.
3. **The mod-4 lock-step is broken as a MECHANISM.** §5.18 measured 100% of 85 verbatim pairs
   sharing (root, led role, bar index mod 4) with ZERO residue, because the peer's shape cycle was
   4 long and the swap's role period was also 4. The role period is now odd and the shape schedule
   seven; the survivors are coincidences rather than a mechanism. As §5.18 predicted, this is
   roughly neutral on the duplication RATE, which was already inside Bach's band.

#### A metrical invariant the shipped shapes were supplying by accident

Found by building the change and measuring: bounding the grid cost **13 R015
`unprepared_dissonance` warnings** over the sweep, interval classes 1, 2 and 5, none present before.

The four peer shapes are authored over an EIGHT-slot bar, in which slots 0 and 4 *are* the strong
beats of every metre this engine composes — so every shape contained them, and a peer note could
never sustain across an accent the figure had moved under. On a coarser grid the shapes re-index
and the syncopated one (0,3,4,7) drops the beat-3 accent; a peer note ranked consonant at its own
onset then sustains into a chord it was never ranked against.

**The peer now re-attacks wherever the figure attacks on a strong beat**, whatever the shape says.
That states what the grid was accidentally providing — a two-voice texture articulates its metre —
and it returns the sweep to zero new warnings. **Any future re-derivation of the peer's onsets
inherits this exposure**, including the mined `conversation`-table scheduling being built on
`s/invgram2`.

#### The residual, its cause, and the defect underneath all of it

The `equal` class reads **0.233 against Bach's 0.136** and did not close. Two measurements say why,
and they point at the same place.

**The equal share is not a rate.** Measured per movement over the 242 two-actuator movements with
≥ 16 two-voice bars (14,095 bars; dedup'd 136 movements / 7,676 bars, every figure holding): pooled
0.1327, but **per-piece median 0.0938, p10 0.0000, p25 0.0334, p75 0.1505, p90 0.3199, sd 0.1548**,
with an **overdispersion of X²/df = 2735.1 / 241 = 11.35** against the ~1 a single shared rate would
give. A tenth of Bach's two-voice movements never interlock at all; a tenth do it on a third of
their bars. It is a per-piece DRAW, and the pooled 0.1327 is a mean no movement takes.

**And Bach's equal bar is note-against-note.** Of 1,966 equal bars, **52.0% share every onset**
(pooled coincidence 0.7377; per-bar median 1.0000; only 9.9% share none). So the class is real, its
realisation is rhythmic unison, and both are buildable — the draw was implemented and measured.

**It costs two parallel octaves and a 25-semitone physical leap**, because rhythmic unison is
FIRST-SPECIES counterpoint — every vertical exposed, no passing notes to hide the motion — and
`figuration_spun_vertical._first_parallel_free` **returns `ranked[0]` when no candidate is free**.
That is an illegal fallback (L021, "fallback is a sin"): it emits a note it has just proved bad
instead of fixing feasibility at the draw, which is why the fault surfaces in the checker rather
than being refused upstream. Its own docstring calls the case "rare"; at first-species density it
is not rare.

> **That one line is the root cause of this section's residual AND of the merged master's own two
> hard faults**, and the per-piece draw is written and measured and waiting on it. It is filed
> separately because it is a contrapuntal-capability fix, not a texture-scheduling one.

The peer's seven-bar shape schedule is therefore **a floor around that defect, not a musical
result** — running the busy shape one bar in four costs a parallel octave, one bar in seven costs
none. It is stated as such in the code and **must be re-derived, not kept, once the fallback is
fixed.**

#### What this section does NOT address, stated plainly

Adjacent verbatim repetition is still 1 of 47 against Bach's 17–24%. §5.18's act-1 item 2 — the
adjacent-repeat allowance — was not built; it needs the supply of adjacent same-root pairs that
A3's prolongation correction was supposed to provide, and A3 is refused above. That chain is now
broken at both ends and §5.18's dependency argument needs restating before anything is built on it.

---

### 5.25 · Tasks 2 and 4 MEASURED, not built — the falsifier and the register constants

Neither was built; both had their corpus pass taken, so the next session builds against numbers
rather than deriving them.

#### Task 2's pre-registered falsifier — Bach's figure-over-chord non-chord-tone rate

Taken BEFORE any code, as the prompt required. Two-actuator keyboard movements, chord tone = pitch
class in the sounding triad derived from `root_pc` + `quality`.

| | rate | n |
|---|---|---|
| pooled | **29.26%** CI [27.99, 30.61] | 127,228 |
| upper voice / lower voice | 31.39% / 26.30% | 73,888 / 53,340 |
| **notes under the FIRST chord of a two-slot bar** | **27.80%** | 33,730 |
| **notes under a LATER chord of the same bar** | **29.73%** | 46,799 |
| worst cell (short + upper + tail of a chord) | 36.36% (WTC preludes 40.69%) | 20,850 |

**THE FALSIFIER, pre-registered:** the share of figure notes in the bar's SECOND slot that are
non-chord-tones of the new chord must not exceed **29.73%**, judged against a matched first-slot
control of **27.80%** — a delta of **+1.93 pp**. Judging the second slot against a first-slot
baseline is the discriminating test; a raw 29.26% ceiling is looser than Bach's own second-slot
behaviour by 0.5 pp.

Three things that change how element 1 should be built:

* **58.2% of Bach's bars already carry ≥ 2 distinct chord labels** (5,760 of 9,891). The two-slot
  bar is normal Bach, not an innovation.
* **The rise is not progressive through a chord's span — it is a step at the chord's own onset.**
  At the chord's attack the rate is 13.46%; strictly after it, 35.61%, flat thereafter. So the
  "tail of the figure" framing is wrong; it is an on-change vs after-change effect.
* **Metrical weight is a far stronger discriminant than span position**: downbeat 15.36%, other
  notated beat 19.66%, off the beat 37.29% — a 21.9 pp gap against the bar-half's 3.4 pp. If the
  build wants one guard rail, guarding the ACCENTED note is worth more than guarding the second
  slot.

And the per-piece rate band element 1 draws from, which §5.19 gave only as a metre median
(events per notated beat, per movement, ≥ 32 beats):

| metre | n movts | median | p10 | p25 | p75 | p90 | sd |
|---|---|---|---|---|---|---|---|
| 4/4 | 539 | 0.5833 | 0.3889 | 0.4949 | 0.6630 | 0.7222 | 0.1333 |
| 3/4 | 248 | 0.5216 | 0.3280 | 0.4360 | 0.5911 | 0.6485 | 0.1329 |
| 2/2 | 70 | 0.6188 | 0.4799 | 0.5672 | 0.6816 | 0.7576 | 0.1015 |
| 3/8 | 68 | 0.4691 | 0.2938 | 0.3846 | 0.5467 | 0.6106 | 0.2415 |
| 2/4 | 59 | 0.5948 | 0.4595 | 0.5377 | 0.6723 | 1.0410 | 0.2621 |

The medians reproduce §5.19's raw column to within 0.011 on every metre, which is the calibration.

#### Task 4's register constants — DERIVED, and the prompt's own falsifier is corrected

216 two-actuator keyboard movements, movement-clustered bootstraps, 2,000 resamples. §5.17's centres
are confirmed; three things it did not have are now measured, and one of its numbers moves.

| parameter | value | note |
|---|---|---|
| bass seat centre | **54.0** | per-movement draw mean 54.255 [53.811, 54.729]; pooled per-bar median 54.000 [53.5, 54.5] |
| treble seat centre | **71.5** | draw mean 71.441 [71.080, 71.796]; pooled median 71.500 [71.0, 72.0] |
| **gap** | **17.5, not 18.0** | per-bar gap median 17.000 [17.0, 18.0]; §5.17's 18.00 is a mild downward correction |
| bass per-piece sd | **3.4** | [2.905, 3.860] |
| treble per-piece sd | **2.7** | [2.345, 3.062] |
| **the two draws are INDEPENDENT** | **r = 0.081** | n = 216 |

**Do not encode the gap.** Drawing the treble as bass + a constant is refuted outright: it predicts
a gap sd of 0 against a measured **4.165** [3.452, 4.848], while two independent draws predict
√(3.39² + 2.71²) = 4.34, which matches. The gap falls out; it is not a parameter.

**The within-piece motion is an AR(1) about a per-piece centre** — neither an i.i.d. per-bar draw
nor a random walk, and both nulls are killed. Lag-1 autocorrelation median **+0.439** [0.418, 0.459]
with lag-2 at +0.154 (≈ ρ², as AR(1) predicts), and Var(Δ)/Var(seat) median 1.083. The stationary-
white null gives lag-1 −0.018 and a ratio of 2.033; the random-walk null gives +0.862 and 0.182.
The observed pair lands on an AR(1) at ρ ≈ 0.45.

**And the prompt's falsifier must be SPLIT BY VOICE before anything is built against it.**

| falsifier requirement | lower voice | upper voice |
|---|---|---|
| within-movement sd 4.3–6.1 st | **CONFIRMED** — median 4.87, CI [4.70, 5.04] wholly inside | **REFUTED** — median 4.31, CI [4.18, 4.44] |
| bar-to-bar median \|Δ\| = 3 | **CONFIRMED exactly** — 3.000, CI [3.000, 3.000] | holds (3.000) |
| 2.4–4.2% of barlines ≥ an octave | **CONFIRMED** — 3.560% [2.939, 4.194] | **REFUTED** — 1.914% [1.457, 2.436], below the floor |

**The octave-jump allowance is a BASS property.** Applying 2.4–4.2% to the treble would roughly
double its true rate. §5.17's falsifier was stated for "the seat" without naming a voice, and it is
right for one of them.
---

### 5.27 · Invention key-journey calibrated to the mined per-mode dwell (2026-08-23, LANDED)

The invention development journey was a hardcoded genre list (`data/genres/invention.yaml`:
`development_journey_major: [V, vi, ii]`, `development_journey_minor: [III, v, iv]`), drawn
through `draw_mode_balanced_route`'s full-or-one-shorter subset. Measured against the 15 Two-Part
Inventions it was miscalibrated: minor's `iv` appeared in 1 of 15 movements yet the natural `bVII`
was omitted and the relative major `III` was a seed-lottery; major missed `IV` and `iii`.

**The mine.** `tools/research/mine_invention_journey.py` (reusing the `journey_mine` pure core:
`key_area_itinerary` over `tKeyArea`, per home mode) emits `data/mined/inventions/invention_journey.yaml`
— the bars-weighted dwell per home-relative key area, split by home mode. Validated on ONE movement
before the batch: BWV 775 (D minor) reproduces its tier-2 digest itinerary byte-for-byte, including
the `II` (E major) the resolver cannot express. Mined non-tonic dwell (bars):

| home | resolvable non-tonic areas, by dwell |
|---|---|
| major (8 mvts, 302 bars) | V 74 · vi 36 · ii 21 · iii 17 · IV 13 · v 3 · (VI/VII/III 1 each) |
| minor (7 mvts, 206 bars) | v 49 · VII 31 · III 22 · iv 3 · IV 1 |

(`II`, the major supertonic — Cm→D, Dm→E — dwells 3–5 bars per mode but is not in
`ROMAN_OFFSETS`, so the draw skips it. Recorded for honesty; a route cannot state a key it
cannot spell.)

**The draw.** `imitative.imitative_journey.draw_route` replaces the hardcoded list with a
dwell-weighted draw over the mined alphabet: enumerate every guard-passing development route of
length 3 and 2, weight each by the PRODUCT of its tokens' dwell (weighted-sampling-without-
replacement restricted to the admissible set), and seed-pick. The **0.44 opposite-mode guard**
(`journey_mode_balance.keeps_home_mode_dominant`, operator ruling 2026-08-21) is kept and is the
sole admissibility test; **no-fallback** (L030) throws if the alphabet admits no route. Length is
out of scope — a `_LONG_ROUTE_PROB` prior holds the retired ~25–33% full-route rate so the
product weighting (which favours shorter routes) does not collapse the journey to two areas.

**Sweep (`invention --home-key {Am,Cm,C,G} --seed 1000..1005`), drawn-route distribution over 100
seeds vs the mined dwell:**

| home | drawn dev-area share | tracks corpus? |
|---|---|---|
| minor | v 40% · III 30% · VII 24% · iv 5% · IV 0% | yes — `III`/`VII` restored (were dropped/omitted); `iv` now rare |
| major | V 34% · vi 22% · IV 18% · ii 15% · iii 7% | yes — `IV`/`iii` now visited (were absent) |

Opposite-mode bar fraction: minor mean 0.238 / max 0.30, major mean 0.193 / max 0.30 — at the
corpus mean 0.255 and under the 0.44 cap. In the actual pieces the retired minor journey went to
`iv` (Cm→Fm, Am→Dm); the calibrated one goes to `III`/`VII` (Cm→Eb/Bb, Am→C/G).

**Ear-gate (Bob, blind).** The changed journeys read as *"directed, not arbitrary … goes somewhere
and comes home"* (Cm) and *"a coherent tonal argument, not a wander"* (G). Every fault Bob named —
verbatim episode bars, the two-pitch peer, the compound-sixth shadow, the final-bar unison
collapse — is an OPEN defect already recorded in §8 (#5–#8) or the thin-2-part residual (#0314),
in layers the journey does not touch. **Checker-safe:** the sweep introduces no new fault kind and
the raw fault stream is net-lower (6611 vs 6813 over 24 pieces); the +13 gated errors are all the
pre-existing `chord_not_stated` thin-harmony family, shifted by visiting new areas.

**Scope.** Only the alphabet (which keys, at what dwell). NOT journey order, length, the 35%/80%
placement shape, thin harmony, voice-leading, or the episode cell — those are separate.
---

## 6. The checks at every step

Each is falsifiable, fails today, and ships with the fixture it must reject (E007).

| step | check | fails today because | reject fixture |
|---|---|---|---|
| 0 | no sustained vertical interval between the two hands is under the ruled clearance in a spun span | `prelude_fortspinnung` G/1000 bar 15 is 2 st; Dm/1000 bar 13 is 3 st | those two bars |
| 1 | the cadence detector agrees with a hand-check on 10 preludes, and finds a final cadence in every piece | it finds confident cadences in 29 of 49 | a prelude whose final cadence it misses |
| 2 | `function` labels `other` <= 0.05 and every detected PAC is labelled D->T | `other` is 0.237 | a PAC labelled anything else |
| 3 | bar-to-bar root-motion mix per genre within ~1.5x of Bach's marginals | fifth is 0.657 against 0.187 | today's sweep |
| 3 | mean circle-chain length under the corpus p90 outside a declared circle device — **restated on §5.22: mean `+5` run < 1.57 barlines, hard ceiling 3.0**, strict predicate, over all maximal runs | UNKNOWN, and that is the defect: the 10.71 on `prelude_fortspinnung` is a LOOSE-predicate number (§1.1) and no strict engine reading of that genre has been taken. §5.11's strict 2.00–2.50 is `prelude_figural`, a different genre | today's sweep, once taken strictly |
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

> **Status note (2026-12-07), checked against the tree; the entries below keep their August
> statuses as the record.** Table rows: **#4** stands — `_APPLIED_DOMINANT_SKIP_FAMILIES` still
> holds pedal and dialogue (`src/planner/harmonic_planner_dominant.py`). **#5** stands for the
> figure (`realizer.spun_cell.spin_bar_figure` still opens each bar at `s = 0`); the peer's
> `bar_index % 4` clock was replaced 2026-08-14 by a per-bar stochastic draw
> (`peer_rhythm_grammar.md`). **#6 FIXED 2026-08-05** (`054189a2d`): the peer ranks a `prev_dir`
> line tie-break (`realizer.spun_peer_rank`). **#7**'s `invention_schedule` render path is gone;
> mined cells now carry their source metre and are metre-gated at the draw (#0507). **#8** stands,
> now `realizer.spun_parallel_seat.seam_shift`. **#9** stands. **#10**'s genres are gone, so the
> strict re-take is moot as stated. **#11**'s test file is deleted. **#12**: the M008 block is
> cleared (the sampler split into `planner/harmonic_grammar_sampler.py`), and the
> `harmonic_grammar.py` docstring still quotes 1.39 and P(fifth|fifth) 0.239. Prose entries: the
> stale `check_diminish_refuses_sub_grid` now reads its unit from `LEGAL_GRID`; `_first_parallel_free`
> (**#0278**) is **implemented** (2026-08-14) and hard-stops instead of emitting the parallel, which
> clears the blocker named under #7, #10 and §5.24; `spun_applied_dominant_test.py` (prose #9) and
> `melody_head.choose_head` (prose #5) no longer exist; `FigurationSpec.elaborate` (prose #6) is
> still one boolean.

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
| 10 | **The engine's circle-chain numbers are on the LOOSE predicate and have never been re-taken on the strict one.** §1.1's whole engine column (`prelude_fortspinnung` 10.71, `wtc_prelude` 3.26, `minuet` 3.38, `invention` 1.50) counts `5 or 6 semitones`, which A5 refuted and which inflates the corpus's own count by 2.6x. Every later comparison of an engine chain against a corpus chain — including the constants' "outside the entire corpus" — crosses the two predicates. | §5.22 attack 1: 3,124 loose chains against 1,209 strict, corpus max 12 loose against 6 strict, 54.3% of loose runs impure | **OPEN.** Costs one sweep on the strict predicate; belongs with whoever next sweeps fortspinnung. Nothing depends on it today because §6's chain check is unbuilt |
| 11 | `fortspinnung_layout_test.check_wheel_is_no_longer_one_unbroken_circle` bounds the wheel's longest single chain at 4, justified by 4.17 — a per-piece MEAN, a different quantity from what it asserts. The bound was never derived from a matching corpus statistic in either column. | §5.22: corpus longest single chain 6, per-piece mean max 3.00 | **OPEN, citation corrected, bound untouched.** The bound is defensible (4 < 6) but undetermined; deciding it is a wheel-contract question, not a measurement one |
| 12 | **`planner/harmonic_grammar.py`'s module docstring states A3's retired probabilities as live corpus fact** — *"P(step\|step) = 0.474 against P(fifth\|fifth) = 0.239: a step fabric is self-sustaining in Bach and a fifth fabric is not"*, and *"Bach's own mean run of 1.39"*. The first REVERSES on the clean column (§5.21) and the second is 1.22 (§5.22). The correction was written and then **reverted unapplied**: the file carries a pre-existing **M008** violation (102 statements against a cap of 80, added 2026-08-02 so post-cutoff), and the pre-commit hook lints every staged `.py`, so any commit touching that file is blocked until the module is split. | `lawcheck_run.py src/planner/harmonic_grammar.py` → `[M008] module has 102 statements`; the five other `.py` files this change touches pass | **OPEN, and it is task 1's to clear.** Splitting the live sampler inside a measurement commit is the unreviewable-fold the issue ruling forbids, and task 1 must touch this docstring anyway — it states the very numbers it will write. `constants_harmonic_grammar`'s per-row stamp carries the warning one import away in the meantime |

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
counter-subject at the quaver. The two jobs are now separate constants: `LEGAL_GRID` (derived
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

Making the planner authoritative over pedal bars (`span_seat` gaining a pedal vocabulary,
`plan_figure_register` no longer filtering them out, `_drone_bar` reading `fig_register_target`)
was implemented and measured over the same 18-piece sweep: the seam moved **24.50 -> 23.17**
(noise), the within-span median did not move at all (6.50 -> 6.50), and it **spawned a new hard
fault** (`prelude_solo` physical_leap 2 -> 3). A fix that buys nothing and costs a fault is the
way-of-working's first hard stop, so it was reverted rather than tuned.

**#5 — the prelude slice contains BWV 846's prelude TWICE** (as `846` and `846a`), so every pooled
prelude-slice statistic is inflated by one duplicated piece — ~25% of row A8's section matched
pairs. Found 2026-08-05 while re-running A8 (§5.9), where every headline is reported dedup'd
beside the pooled figure and none of them overturns. It is a CORPUS-population question (are the
two lawfully distinct encodings, or one movement admitted twice?), not an analysis one, so it is
recorded here rather than worked around in each measurement.

**#6 — the final cadence is seed-INVARIANT.** The final two bars are byte-identical across four of
five `prelude_figural` seeds (§5.10 element 6). The body now varies properly with the seed after
the 2026-08-04 identity work, so the close is the last surviving place where every piece is the
same piece. Mechanism: the final-cadence variant is picked by `variant % N` over a three-template
list and lands on the same template nearly every time. Distinct from — and to be fixed together
with — element 6's voicing defect, since fixing the voicing alone would leave a piece that is
individual for forty bars and generic for its last two.

**#7 — density inversion: the accompaniment out-moves the melody.** Named by all five blind reads
(§5.13); in one seed the lower voice carries twice the upper's notes in 26 of 69 bars. **Mechanism
found (§5.14 #4):** it is not the inversion itself but its PERIODICITY — `_PEER_RHYTHMS` has period
4 and the mined swap period is 2, so the (peer rhythm, lead role) pair repeats exceptionlessly for
32 bars and the device reads as a clock rather than as a swap. ~~Not addressed by any current
design.~~ **BUILT 2026-08-05 (§5.24), and it was two faults rather than one.** The periodicity is
gone as a mechanism — the exceptionless 83-of-84 is now 13 of 65 — and the density inversion itself
is separately fixed by bounding the peer's grid by the figure's, which the shipped constant already
described in words and did not implement. Upper/lower/equal moves .402/.336/.262 → .543/.224/.233
against Bach's .605/.267/.136. **The residual `equal` class is blocked on #0278**, not on this
entry.

**#10 — `_first_parallel_free` EMITS a parallel it has just detected.** `figuration_spun_vertical.
_first_parallel_free` ends `return ranked[0]` — when no candidate clears the D013 check it returns
the best-ranked one anyway, which its docstring calls a fallback "if every candidate parallels
(rare)". That is illegal under L021 and inverts D010 (refuse to CONSTRUCT what the checker
hard-rejects). It is not rare: every increase in coincident-attack density adds a parallel octave,
and it is why the merged master carries **2 hard `parallel_perfect` faults of its own** on the
12-seed `prelude_figural` sweep. It blocks Bach's "equal" bar entirely (§5.24), and it will be met
head-on by the mined `conversation`-table peer scheduling on `s/invgram2`. **FILED as #0278** —
the one entry in this section that is a finding rather than a carried note, because it is a
contrapuntal-capability change to the authority all four spun second voices share, and its gate is
an audition rather than a metric.

**#11 — this document still states A3's refuted numbers in about a dozen PROSE sites.** A sweep of
the whole tree (2026-08-05) found the load-bearing ones — §3.1's A3 and A6 verdicts, §1.1's
corrected banner, §5.11's headline table and its two conditional claims — and those now carry a
§5.23 forward-reference. The REMAINDER are narrative: §4's restated target, §5.1's trade table and
its costing prose, §5.10's "the fabric is already on Bach" justification for the slot, and the
module docstrings in `planner/harmonic_grammar.py`. Two consequences are worth stating rather than
leaving to be re-derived: **§5.10's argument for the slot rests on a marginal now known to be wrong
in every class** and must be re-made on the corrected one, and **§5.1's parked trade re-prices** —
against ≈.285/.205/.289 the AFTER side is NEARER than the BEFORE side on fifth, so the costing
inverts on two of three classes. `planner/harmonic_grammar.py` stays blocked by #12's M008 (102
statements against a cap of 80), and the A3 ruling makes its docstring more wrong, not less.
**Open, and it is a doc pass, not a measurement.**

**#9 — the chromaticism defect ALREADY HAS two falsifiable red tests, and nobody had connected
them.** `tests/spun_applied_dominant_test.py` fails two checks —
`check_applied_dominant_blooms_a_vv_on_the_sequence` ("no V/V bloom") and
`check_sequence_texture_auto_selects_by_applied_dominant` (only `spun_dialogue` appears). Both
preconditions were measured directly on the plan for that test's own brief
(`prelude_fortspinnung` C/1007, 30 bars): **0 of 26 consecutive bar pairs carry the `2 -> 5`
trigger**, and **27 of 27 figuration bars are `spun_dialogue`, which is on
`_APPLIED_DOMINANT_SKIP_FAMILIES`**. Those are §5.10 element 5's two multiplicative gates,
exactly, measured from a third direction. Both quantities are PLANNER outputs, so they are
upstream of the 2026-08-05 bass-position fix and unaffected by it. **These two tests are the
chromaticism gap's own checkers and should go green when element 5 is built** — they are not to
be "fixed" before then, and not to be weakened.

**#8 — and NINE further defects, each traced to file and line, in §5.14.** Chaz's diagnosis of the
2026-08-05 blind reads is the durable record for them and is not duplicated here. The three that
most change what gets built next: **the lowest voice states the planned root on 1.7% of bars**
(which blocks §5.10 element 3); **`D.trade span_bars: 32` is a mined RESIDUAL being consumed as a
proportional DURATION**, a units error that hands one device ~76% of every piece; and **the
within-bar rotation is dead in all five pieces**, a regression from this session's own `_fits_metre`
gate, measured before/after at 5.33 → 1.00 statements per bar and NOT repaired pending an operator
ruling (both candidate repairs are costed there).

**The operator's reading is sharper than either of the above and is the one to build on
(2026-08-03): there is a DICHOTOMY between keeping the pedal in register and the lead switching
hands.** They are two different continuities and this engine currently conflates them:

* **Register continuity is a property of a VOICE** — the right hand should go on sounding where
  the right hand was. It is what a listener actually tracks.
* **The carrier swap is a property of a ROLE** — "the figure" is a job that moves between the
  hands, and moving it is the whole point of the device.

`figure_register_trajectory.seated_root` threads ONE `prev` chain through *the figure*, i.e.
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
`SLOTS_PER_WHOLE_NOTE` / `LEGAL_GRID` split under #2 — a constant doing two jobs — and the same
remedy applies if route A is ever revived. Status: open, not filed, no change made.

**Route A is not going to be revived** (§5.4: all three figure-layer routes are now measured and
refuted), so the split's one concrete consumer is gone and there is nothing here to build. The
entry stays as a standing architecture note rather than as pending work: `elaborate` is still a
boolean doing four jobs, and the next caller that needs one of the four without the other three
should split it then, on that caller's evidence. Building it now with no consumer would be
speculative generality, which is the opposite of the minimal-scope rule it appeals to.

**#10 — the mined `conversation` table is still unwired, and the session that tried to wire it
STOPPED on a floor defect rather than landing (2026-08-05).** The whole attempt is recorded here
because its measurements stand even though none of its code does: the working tree was discarded
entire and nothing was committed.

*The baseline it started from.* `invention_schedule` re-auditioned on the merged engine
(`e98845fa`) at C/1000, G/1002, Am/1004, Dm/1006 — 28/45/39/28 bars, 0 errors, 3 warnings across
the four. **Bob blind rejected all four.** He named two mechanisms without being told they exist:
the peer's rhythm clock — *"an accompanist who changes seats every four bars … on a clock you
could set your watch by"* (C/1000, and it is `_PEER_RHYTHMS[bar_index % 4]`) — and the figure's
relief grid — *"bars 3, 6, 9 … every multiple of three and nothing else … fourteen for fourteen,
zero exceptions"* (G/1002, and it is `_RELIEF_PERIOD = 3`). The other standing faults recur
verbatim: photocopied bars (#5), the parallel-sixth collapse at the close (#8), and no key
journey (§1.1/§4). On the second voice, all four reads agree and one puts it best: *"a part that
only ever plays your tune, or a scale, or nothing, is a hand, not a voice."*

*The engine against the mine, measured with `gesture_mine`'s own classifiers* (engine 138 bars
over the four pieces; Bach 496 bars over the fifteen Inventions, read from `canonical.db`):

| | Bach | engine |
|---|---|---|
| P(bass `run` \| melody `run`) — the imitation degree | .708 | .660 |
| bass `plain` share | .014 | **.167** |
| bass `syncope` share | .020 | **.000** |
| bass `other` share | .127 | .080 |

The `plain` bar at twelve times Bach's rate **is** the mod-4 cycle's `(0,2,4,6)` quarters entry
firing every fourth bar, and the absent `syncope` is that cycle having no member that classifies
as one — its "syncopated" `(0,3,4,7)` entry classifies `dotted`. So Bob's blind complaint and the
table's largest deviation are one mechanism seen twice.

*What the conversation table CANNOT see, and it is the bigger gap.* The alphabet classes a bar of
8ths and a bar of 16ths both as `run`, so it is blind to currency. Measured on the same pieces:
per-bar onset ratio busier:quieter **median 2.00 against Bach's 1.50** (mean 2.52 against 1.89),
bars within 1.5× **.275 against .504**, median registral gap **24.2 st against 17.8**. With
`_PEER_STEP` fixed at 1/8 against a 16th figure, no dialogue bar can ever reach 1.5×, so wiring
the table alone could not have closed this. That is §5.17's density finding reached from a second
direction and it belongs to the figure-bounded grid, not to the class selector.

*`Dist.spread()` is exactly periodic at divisors of 100, which makes a bar-index draw unsafe.*
Measured directly: weight 50 → gap 2 between firings every time; weight 25 → gap 4; weight 20 →
gap 5. Maximal evenness IS periodicity. On the Inventions' real rows the dominant one is clean —
given melody `run` (75% of bars), `other` w=14 fires at gaps 5/7/9 and `dotted` w=11 at 7/8/10/12
— but **`other`→`syncope` w=31 fires at gap 3, which is `_RELIEF_PERIOD`, and
`sustain`→`sustain` w=44 at gap 2, which is the role period after the 65% escalation.** So
`Dist.pick(index=bar_index)` re-manufactures the lock-step on two minority rows, in a new modulus
— the shape §8 condemns rather than the constant. The remedy is a PER-ROW CURSOR (each conditional
advances its own counter, incremented only when that row is visited), which is also what
`Dist`'s own contract asks for: *"walking `spread()` at CONSECUTIVE offsets reproduces the mined
proportions finite-exact."* It needs piece-level state, because a `D.trade` span is a swap chunk
of 2 bars and a per-span cursor never leaves the row's first slots.

*A layering trap any composer-side consumer of a gesture-mine table will hit.* The conditioning
variable must be classified with the mine's OWN `bar_rhythm`, and `figuration` may not import it:
A009 rule 2 makes `analysis` upstream and the checker enforces it statically. Re-implementing the
thresholds is A007 and worse than a violation — two spellings of "is this bar a run?" would let
the engine satisfy a table it is not actually being measured against. The alphabet has to move to
a home both may import (`theory`), which is what `gesture_grammar_figures`'s own docstring has
promised since it was written (*"the alphabet CONSTANTS the composer consumes live in
``gesture_stream.grammar_figures`` (src/)"*) — a module that was never built.

*Why it stopped, and this is the load-bearing part.*
`figuration_spun_vertical._first_parallel_free` returns `ranked[0]` when every candidate parallels
— it emits a note it has just proved bad. It is documented and defended in place (*"rare; the
checker then logs it and generation continues, D012/D015"*), but it is a draw-time feasibility
problem, which is what L021 names and what the standing "fallback is a sin — fix feasibility at
source" ruling forbids. Master carries 2 hard parallel-octave faults on a 12-seed `prelude_figural`
sweep because of it. **Any change that raises the peer's density meets it**, and the mined `run`
row raises the peer to a busy class in 71% of bars against the authored cycle's 50% — so the
confirming compose would have run on a broken floor and any fault it produced would have been
indistinguishable from the two already there. Composing on that cannot confirm anything, so the
attempt ended at the way-of-working's hard stop instead of proceeding. The fix is its own session.

*The division of labour, agreed with the concurrent §5.17/§5.18 session rather than merged by
accident.* Both sessions had `figuration_spun_peer.peer_onsets_in_bar` open. The two changes are
not variants of each other and both are needed: the **density** layer (the peer's grid bounded by
the figure's own note count, plus a re-attack wherever the figure attacks on a strong beat) is
§5.17's, and losing the strong-beat re-attack costs 13 R015 `unprepared_dissonance` warnings over a
12-seed sweep at interval classes 1/2/5; the **class selector** (which rhythm figure the bar takes,
drawn from the mined conditional on the figure's realised class) is this entry's, and it replaces
the positional cycle that a mined grammar should never have been left to. The authored 7-entry
cycle briefly proposed as an alternative to the latter is withdrawn by its own author as *"a floor
around a defect, not a musical result"*. **The order is: `_first_parallel_free` first, then ONE
combined pass over the peer — density bound plus mined class selector on a per-row cursor — not two
passes over the same function.** A `_CLASS_SLOTS`-style fixed 8-slot map cannot survive the
figure-bounded grid: its round-trip through `bar_rhythm` assumes a constant 1/8 grid, and on a
halved grid `(0,2,4,6)` realises `sustain` rather than `plain`.

*The check that decides whether a later attempt worked*, and it is the one that found the original
defect: over the identical bar pairs, report the share sharing `(planned root, led role, bar index
mod k)` for k = 2…8. Master reads 83 of 84 at k = 4. If any k concentrates after the change, the
modulus moved rather than went away.
