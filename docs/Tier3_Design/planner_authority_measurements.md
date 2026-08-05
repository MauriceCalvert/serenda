# Planner Authority — the measurements

Every number `planner_authority.md` draws on, with its population and its confidence. Nothing here
is estimated; where a figure is corpus-wide it says so, and where it is one slice it names the
slice and its n.

Organised by `axes.md` §2's type-classes, because that is the shape the planner resolves them in:
a **scalar** is one value per piece, fixed; a **probability** is a 0..1 likelihood sampled in the
planner; a **distribution** is a weighted vector over a value set, per voice for surface; a
**curve** is a trajectory over time.

Where a quantity has a per-piece *distribution* rather than a single value, the distribution is
given. A pooled mean is a value no individual piece takes, and reproducing it is a known failure
mode (row A4's flagship).

---

## 1 · Ready to draw

| axis | class | value | population |
|---|---|---|---|
| **lead** — which voice is busier | **probability**, per piece | pooled upper **0.6056** · lower **0.2673** · equal **0.1360** — see the note below | `TWO_VOICE_BUSY_TARGET`, population unrecorded |
| ↳ the per-piece draw | | **upper**: median 0.6094, p10 0.2909, p90 0.9145, sd 0.2448 · **equal**: median 0.0938, p10 **0.0000**, p90 0.3167, sd 0.1850 | as above; overdispersion X²/df = **11.35** |
| ↳ its realisation | **scalar** | **52.0%** of equal bars are in FULL rhythmic unison (pooled onset coincidence 0.7377, per-bar median 1.0000) | 1,966 equal bars |
| ↳ per slice | **scalar** per slice | prelude upper-busy **0.650** (p10 0.469, p90 0.961, sd 0.208) · invention **0.468** (sd 0.078) | preludes n=31, inventions n=15; **p = 0.0001**, survives Bonferroni across 66 pairs |
| **upper : lower ratio** | **scalar** | **2.27 : 1** | 10,984 two-voice clavier bars |
| **density** — notes per bar | **curve** about a per-piece centre | between-movement sd **8.02**, within **4.76**, mean **18.0**; within-piece CV **0.23**, max/min **3.7**; **lag-1 autocorrelation +0.18** against a shuffled null of −0.01, positive in 73.5% of pieces | 690 movements / 41,545 bars |
| ↳ per slice | **scalar** per slice | prelude **17.7** · invention **21.7** (not different, p=0.27) · menuet **9.3** · allemande **24.0** (p<0.0001) | 239 two-actuator movements |
| **register seat** | **curve**, AR(1) about a per-piece centre, **per voice** | bass centre **54.0** (per-piece sd 3.4) · treble **71.5** (sd 2.7); **ρ ≈ 0.44** — lag-1 +0.439, lag-2 +0.154 ≈ ρ², Var(Δ)/Var 1.083 | 216 movements, 2,000 movement-clustered bootstraps |
| ↳ independence | **scalar** | the two seats are independent, **r = 0.081**. **Do not encode the gap** — it falls out at sd 4.165 ≈ √(3.39² + 2.71²) | as above |
| ↳ octave-jump allowance | **probability**, **lower voice only** | **3.560%** of barlines [2.939, 4.194]; the upper is **1.914%** [1.457, 2.436] | applying the bass figure to the treble roughly doubles its true rate |
| **surface-rhythm** — events per notated beat | **distribution** per metre, drawn per piece | 4/4 median **0.5833** (p10 0.3889, p90 0.7222, sd 0.1333) · 3/4 0.5216 · 2/2 0.6188 · 3/8 0.4691 · 2/4 0.5948 | 539 / 248 / 70 / 68 / 59 movements |
| **harmonic-rhythm** | **curve**, per-piece rate | **2.0–2.7** named roots per bar, overdispersion **5.9–15.8×** | the engine sits at 1.000 by construction |
| ↳ two-slot bars | **probability** | **58.2%** of bars carry ≥ 2 distinct chord labels (5,760 of 9,891) | the two-slot bar is normal Bach |
| **non-chord-tone rate** | **probability**, conditioned on METRICAL WEIGHT | downbeat **15.36%** · other notated beat **19.66%** · off the beat **37.29%** | 127,228 notes — a 21.9 pp gap against the bar-half's 3.4 pp |
| ↳ by slot | **probability** | first slot **27.80%** · later slot **29.73%** (Δ +1.93 pp); pooled 29.26% | 33,730 / 46,799 notes |
| ↳ its shape | **scalar** | a STEP at the chord's onset — 13.46% at the attack, **35.61%** strictly after, flat thereafter | not a progressive decay |
| **chromaticism** | **probability**, per piece | **7.45%** (per-piece 3.5–11%), of which **75.9% is modal mixture** | not applied dominants |
| **close: interval over the dominant bass** | **distribution** | dissonant 4th **35.7%** · 5th 16.2% · maj6/maj3 9.7% each · min6 8.6% · unison/octave **6.5%** | 185 two-voice closes; the engine is 5 of 5 on unison/octave |
| ↳ the missing shape | **scalar** | **1-7-1**, the cantizans with its 4-3 suspension, **20.8%** — Bach's commonest two-voice close | the engine possesses it in no metre |
| ↳ who carries degree 7 | **probability** | the UPPER voice, **85.7–91.6%** of movements where it sounds | mode makes no difference (48.9% major vs 49.5% minor) |

### The lead marginal — two figures, and what the ruling settles (2026-08-05)

Two pooled marginals for the same quantity existed side by side:

| source | upper | lower | equal | population |
|---|---|---|---|---|
| `common/constants_two_voice_texture.py:54` `TWO_VOICE_BUSY_TARGET` | 0.6056 | 0.2673 | 0.1360 | **not recorded anywhere** |
| this table, as first written | 0.5979 | 0.2603 | 0.1418 | 239 two-actuator movements / 13,965 bars |

**Operator ruling: 0.6056 / 0.2673 / 0.1360 is the truth**, and the table above now carries it. The
0.5979 row is retired. Its population is the one thing neither source records — the code constant
carries no provenance comment — so the population column says so rather than inheriting the 239-movement
figure the retired row claimed. Whoever next re-measures the lead marginal should stamp it.

**And the same ruling says it must not be set in stone.** It is *not* a per-piece target: a piece that
hits 0.6056 exactly is a piece with no identity, which is the pooled-mean failure R4a and R5 both name.
The planner draws each piece's own three rates from the **per-movement distribution** in the row below
(upper median 0.6094, p10 0.2909, p90 0.9145) and never reads the pooled marginal at all. The marginal's
only legitimate use is as the population figure a **distribution** test compares an N-seed sample
against — spread as well as centre (`planner_authority.md` §7). `TWO_VOICE_BUSY_TARGET`'s name is
therefore wrong: it is a reference, not a target, and a checker that scores a single piece against it is
measuring the wrong thing.

---

## 2 · The close — length and shape

Measured 2026-08-05 on **752 movements** with a resolvable final cadence. The close's extent is
defined off the harmony, not assumed: the terminal run of non-tonic-function bars before the final
cadence bar — the last time the piece leaves home and does not come back.

**Length is a free per-piece draw. Nothing predicts it.**

| | bars |
|---|---|
| median | **2** |
| mean (sd) | 2.44 (2.03) |
| p10 / p25 / p50 / p75 | 1 / 1 / 2 / 3 |
| p90 / p95 / p99 | 5 / 6 / 10 |
| min / max | 1 / 22 |

**42% of movements close in a single bar** (318 of 752), 24% in two, 14% in three. Genre barely
moves it — medians run 1.0 to 3.0 across 22 genres.

| predictor | Spearman ρ | p |
|---|---|---|
| total bars | +0.047 | 0.20 |
| key areas | +0.007 | 0.86 |
| density | +0.019 | 0.61 |
| note count | +0.043 | 0.24 |

**And it is not a proportion.** Close-as-share-of-piece against total bars: **ρ = −0.658,
p = 2.2e-94**. Longer pieces have proportionally *shorter* closes. This is the measured kill on
reserving a percentage.

---

## 3 · The conditional rates

Measured 2026-08-05 on 239 two-actuator movements / 13,965 two-voice bars. **The test is
within-movement and paired** — each movement against itself — because a pooled conditional is
contaminated the moment busy pieces happen to carry more of one context. Ratios are observed
against what that movement's own rate predicts.

### Harmonic function — REFUTED, do not condition on it

`P(class | tonic/predominant/dominant)` does not exist. Every dominant contrast is flat within
movement: median Δ exactly 0.0000 with balanced up/down counts. The only survivor is
tonic-vs-predominant on the lower voice at median Δ **+0.021**, negligible. The pooled table shows
small differences (equal 0.118 under tonic against 0.137 under dominant); the paired test says
those are between-piece, not between-context.

### Distance to the close — CONFIRMED, and it has a shape

| context | upper | lower | equal |
|---|---|---|---|
| 5–8 bars from close | 0.96 (ns) | 1.01 (ns) | 1.14 (ns) |
| 2–4 bars from close | 1.06 · p=0.010 | **0.76** · p=6e-06 | 1.20 (ns) |
| penultimate bar | **1.20** · p=1.8e-05 | **0.57** · p=1.4e-05 | 0.95 (ns) |
| **final bar** | 0.81 · p=4e-05 | 0.83 (ns) | **2.17** · p=1.5e-16 |

**The effect switches on inside four bars — at 5–8 out there is nothing.** The upper voice takes
over while the lower is suppressed, then on the final bar the two converge and interlock at more
than twice the piece's own rate.

> The final-bar `equal` figure needs the right test. With a one-bar cell, Wilcoxon's tie structure
> destroys the power and reports p=0.17. The Poisson-binomial across 227 movements — each
> contributing one final bar as a Bernoulli at its own rate — gives 67 observed against 30.8
> expected, **z = +8.26**. The penultimate bar is the mirror: upper 169 against 141.3 (z = +4.29),
> lower 34 against 60.1 (z = −4.34), equal flat.

### Interior cadences — CONFIRMED, lower voice

At a cadence bar the lower voice's chance of being the busier one falls to **0.62** of the piece's
own rate (p=1.2e-05; 51 movements up, 154 down). One to two bars before: **0.84** (p=0.0036). Same
direction as the close, weaker.

### The opening — CONFIRMED, a suppression

In a movement's first four bars `equal` runs at **0.83** of the piece's own rate (p=0.0012; 49 up,
132 down). The texture is established with a clear leader; the hands do not interlock until the
piece is under way.

### The usable form

Draw the piece's three base rates from §1, then apply a context multiplier and renormalise:

| context | multiplier |
|---|---|
| opening 4 bars | equal × 0.83 |
| baseline — 3+ from a cadence, 5+ from the close | ×1.00 |
| 1–2 before an interior cadence | lower × 0.84 |
| at an interior cadence | lower × 0.62 |
| 2–4 from the close | lower × 0.76, upper × 1.06 |
| penultimate bar | upper × 1.20, lower × 0.57 |
| final bar | equal × 2.17, upper × 0.81 |

**Caveat:** these are multipliers pooled across movements. How much the *multiplier itself* varies
piece to piece is the same hierarchical question one level down, and it is unmeasured.

---

## 4 · Category structure — what the labels are worth

| question | answer | evidence |
|---|---|---|
| Does genre carry information about the surface? | **Yes, a large effect** — η² 0.15–0.23 on the load-bearing properties | Cohen f 0.43–0.55; the k=23 permutation null is mean 0.0042, 95th pct 0.0203 |
| Is genre the whole story? | **No — 77–85% of the variance is within genre**, and the measurement is reliable enough (Spearman–Brown 0.986–0.996) that the residual is real music | **the per-piece draw is the larger half of the model; the slicing is the smaller half** |
| Is metre a rival category? | **No.** Conditional on notation, genre carries more | within `time_den = 4` (70% of the corpus): metre 0.023, genre 0.293. Cramér's V(genre, metre) = 0.524 — metre is largely a coarsening of genre |
| Does mode predict anything but chromaticism? | **No.** Every texture, rhythm, lead and contour property reads η² ≈ 0.000 | and the chromaticism column itself is defective — see the rejected doc |
| Is there latent cluster structure? | **No.** Silhouette 0.115–0.134 against 11-dimensional Gaussian noise at 0.062–0.070 | the corpus is a continuum in this space |

---

## 5 · NOT MEASURED — the rhythm plan is blocked on these

1. **The conditional rates for the density CLASS beyond position.** §3 settles position and refutes
   harmonic function. What is still missing is P(class | metrical position within the phrase),
   which needs a phrase segmentation the corpus does not carry directly.
2. **The run-length / autocorrelation of the density class** (R4d). The register seat has it
   (AR(1), ρ ≈ 0.44); the density class does not. *Measurement:* lag-1 and lag-2 autocorrelation of
   the per-bar busier-voice label within each movement, against the i.i.d. null at that movement's
   own drawn rate.
3. **The carrier-swap period's distribution.** `base_recipes.yaml:61-78` states that its `2` is a
   **15-movement census** and that the 0.65 escalation point is **authored**, because "no detector
   measures a swap period". Fifteen movements is exactly the size R5 calls unsafe.
4. **The relief set** — which bars the figure augments — has no corpus distribution at all, and a
   draw would not satisfy R2 anyway: it must be keyed to a musical event, and the relief bar is
   abolished as a concept.

---

## 6 · The illegal-formula inventory

139 sites found by a five-angle sweep: **85 audible, 52 structural, 2 cosmetic**; 60 cannot convert
until the rhythm plan exists. Four families:

* **proportions of the whole** — `press_bar = round(total_bars × 0.65)`; the key journey at
  `_FIRST_AREA_FRACTION = 0.35` and `_TONIC_RETURN_FRACTION = 0.80`; da capo at 0.4/0.6; the coda at
  `round(body_end × 0.18)`; the climax refused past 0.75; the cadence budget as
  `total_bars // CADENCE_BUDGET_BARS_PER`;
* **interpolation over position** — the whole of `arc_planner` (7 sites), `melody_skeleton_contour`,
  `gait_renderer_melody_walk._arch_offset`, `solver_path`'s `phrase_frac`;
* **moduli** — `_RELIEF_PERIOD = 3`; `_PEER_SHAPE_CYCLE[bar_index % 7]`; `_develop_specs`' `i % 2`;
  inversion on `dev_index % INVERSION_DEV_PERIOD`; `PRELUDE_FORMS[seed % len(...)]`, which picks the
  *form* by a seed modulus; `cadence_policy_select`'s `variant % len(allowed)` in three places,
  which is the identical-close root;
* **thresholds on a fabricated curve** — `tension >= 0.7` picks the suspension type,
  `TENSION_DENSE_THRESHOLD = 0.65` the rhythm transform, `FRAGMENTATION_TENSION_THRESHOLD = 0.6`
  fragmentation, `STRETTO_DEV_TENSION = 0.75` stretto. The curve is itself `f(bar / total_bars)`, so
  the arithmetic reaches into the counterpoint.

**The common root:** `planner/formal_planner.py:197` draws the piece's length up front, and every
planner downstream carves that number. Once length is an input, "where does X happen" can only be
answered as a fraction of it.

Three things the sweep found that nobody had recorded:

* **`rhythm_budget.py` already implements R2, in the renderer, wrongly** — `density = CALM +
  (PEAK − CALM) × arc_pos`, then `count = round(density × beats)`. R2 is not adding a mechanism; it
  is moving and re-grounding one that exists.
* **A second relief mechanism** — `surface/surface_rhythm.py:37-47` runs a repose/run cycle on
  modulus **4**, independent of `_RELIEF_PERIOD = 3`. Two unrelated relief clocks on coprime periods.
* **Tempo is derived from density** — `planner/tempo.py:102-109` crosses two of R1's five units in
  one line.

Full site list: the workflow dumps at `D:\downloads\wf_inventory_dump.txt` (session 2026-08-05).

---

## 7 · Population facts and corpus traps

* canonical.db: **1,313 movements**; **884** at 2–4 actuators, 877 after same-movement dedup, **690**
  measurable; **294** at exactly 2 actuators, 290 after dedup, **239** measurable.
* **92 movements carry no bar numbers at all** — all-or-nothing, never partial — and all 66 with no
  resolvable metre are among them.
* The **preludes slice** (`data/mined/preludes/`, `max_actuators: 4`) is **96 movements**, of which
  **35** are two-actuator and **31** pass a ≥16-two-voice-bar filter.
* `Duration` is NULL for **14.4%** of notes on average and for every note of 45 movements. It is the
  inter-onset interval, absent where the IOI is undetermined — i.e. **on held notes in polyphony**,
  so its coverage is a texture measurement, not a data-quality one. The lowest-coverage genres are
  the sustained ones: sarabande 0.81, allemande 0.84, chorale 0.89.
* 690 movements come from **335 works**, and genre is frequently a work-level label. Any test
  assuming independent observations is anti-conservative.

**Traps, each of which silently corrupts a measurement:**

* the UPPER voice must be decided by **mean pitch** — `tActuator.ordinal` is anti-correlated with
  register (the highest ordinal is the lowest voice in 94.6% of two-actuator movements);
* `vMovement.key` is a key **signature**, not a key — use `tCadence.key`, which spells
  `"F minor"` / `"F# major"`, **not** the project's internal `Am` convention. Testing for a trailing
  `m` labels every movement major;
* a `tMovementMetre` row at or before `origin_tick` overrides the header — **and where there is no
  header the FIRST declared row is the metre**: 37 of the 45 header-less movements declare theirs
  after `origin_tick`;
* a numerator-1 signature is an **anacrusis marker**, never a metre;
* genre resolves as `COALESCE(NULLIF(genre,''), work_genre)`;
* dedup on (catalog, base number, **ordinal**, title) — keying on the work alone collapses a suite
  to a single movement and deletes three dance movements in four;
* `tHarmony.onset`/`span` and `vNoteStrict.Offset` share one movement-relative whole-note
  coordinate (verified); `vNoteStrict.onset_tick` is file-absolute.
