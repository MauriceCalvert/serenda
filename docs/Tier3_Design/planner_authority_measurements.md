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

The close's extent is defined off the harmony, not assumed: the terminal run of non-tonic-function
bars before the final cadence bar — the last time the piece leaves home and does not come back.

> ### The selection criterion — AUTHORED 2026-08-06, operator-approved (#0283)
>
> **A movement is in the close population when all three hold:**
>
> 1. it has a **`tHarmony` reading**;
> 2. its **final cadence type is not `unknown`**;
> 3. it **has bar numbers**.
>
> **Each conjunct is forced by the measurement itself**, and that is the whole of the argument for
> it: without harmony there are no non-tonic-function bars to find, without a known cadence type
> there is no cadence bar to measure back from, and without bar numbers there is no run to count.
> **No conjunct was chosen to reach a population size.** This is a decision recorded before the
> mine, not a filter recovered after it.
>
> Deliberately **kept**: plagal, half and Phrygian closes. Restricting to PAC+IAC gives 974 and would
> contradict the operator's 2026-07-21 ruling that the final close may be **any distinctly audible
> cadence**, so a population that excluded them would be measuring a narrower thing than the engine
> is allowed to produce.
>
> **Why this section needed a criterion at all.** It previously read "measured on **752 movements**
> with a resolvable final cadence" and never defined *resolvable*. The word appeared twice in the
> tree, both times as the claim itself; no filter over `canonical.db` reproduces 752 (`is_final`
> gives 1221; with a `tHarmony` reading and a known type, 1016; PAC+IAC, 974). A population without
> its selection rule is a number, not a measurement — and this section's own preamble promises "its
> population and its confidence".
>
> ### The extent rule — a SECOND authored decision, found 2026-08-06 while writing the mine
>
> The population criterion above is not sufficient to run the mine, and discovering that is the
> reason this box exists. `tHarmony` is `(movement, onset REAL, span REAL, …, function TEXT)` —
> **it is beat-aligned and has no `bar` column.** So "the terminal run of non-tonic-function *bars*"
> rests on two rules that were never recorded, and each of them moves every measured close length:
>
> **(i) Onset → bar.** `tHarmony.onset` is an offset from the movement's own start; bars come from
> `tNote.bar`. The mapping is by the movement's own bar length, and a numerator-1 signature is an
> anacrusis marker, never a metre.
>
> **(ii) A bar's function, when it holds several harmonies. FIRST AUTHORED as: a bar is
> non-tonic-function when NO `tHarmony` row in it has `function` = tonic** — any tonic contact makes
> the bar tonic. The reasoning was this section's own sentence, that the close is *"the last time the
> piece leaves home and does not come back"*, under which any tonic contact is coming back.
>
> **MEASURED AND REFUTED, 2026-08-06, on the first run of `tools/mine_close_shape.py`.** It is not a
> different-but-valid population; it is degenerate:
>
> | | this rule | published (752) |
> |---|---|---|
> | population | **306** of 1021 candidates | 752 |
> | median / mean | **1** / 1.43 | 2 / 2.44 |
> | max | **6** | 22 |
> | mass at 1 bar | **0.712** | 0.423 |
> | movements with NO close at all | **710 (70%)** | — |
>
> **The mechanism, measured rather than supposed** (200-movement sample): harmony is segmented at
> **2.22 spans per bar**, and `function = tonic` is **41.5%** of all spans, so **67.5% of bars
> contain at least one tonic**. A bar being non-tonic is then near a coin flip and a *run* of them is
> geometrically short by construction — `(1 − 0.415) ** 2.22 ≈ 0.32` predicts the observed 32.5%
> non-tonic bars almost exactly. **The statistic measures chord-segmentation granularity, not
> harmonic departure.** The prose argument was sound in isolation and wrong as a measurement rule: it
> never asked how many chords a bar holds.
>
> Recorded rather than quietly replaced, because the next reader will otherwise re-propose it from
> the same sentence. **Do not re-derive the strict rule from §2's prose.**
>
> **The replacement must be chosen on musical grounds, never by which one reproduces 752.** Fitting a
> rule to a target population is the exact defect #0283 exists to prevent, and it would be worse here
> than the original sin, because it would be committed knowingly.
>
> ### (ii, second authoring) THE PREVAILING HARMONY — operator-approved 2026-08-06
>
> **A bar's function is whichever function holds the most total span within that bar; the bar is
> non-tonic-function when that winner is not `tonic`.** This is what a musician means by "this bar is
> dominant" — the bar's centre of gravity — and, unlike the refuted rule, it is insensitive to how
> finely the chord tracker segmented, which is precisely the sensitivity that broke the first attempt.
>
> Two sub-decisions, stated here because leaving them in the code is how the first rule failed:
>
> * **A span is attributed wholly to the bar it STARTS in**, matching how the corpus itself bars
>   harmony — `interpret_harmony.py:111` sets the span's bar from its start offset. Clipping spans at
>   bar lines would invent a second convention alongside the builder's.
> * **On an exact tie, the bar is TONIC.** A bar holding as much home as away has not left, so the tie
>   resolves toward home. This keeps the conservative spirit of the refuted rule at the one place it
>   costs nothing, and it makes the rule deterministic — a tie broken arbitrarily would make the mine
>   non-reproducible, which is this finding's whole subject.
>
> Rules (1) and (3) are unchanged: the population criterion stands, and a zero-length run still means
> the movement has no close and leaves the population. **Written before the re-run. Whatever the
> numbers are, they are the numbers.**
>
> ### THE MEASUREMENT — 2026-08-06, reproducible, and it does not resemble the 752 figures
>
> `python tools/mine_close_shape.py` over `canonical.db`, 1021 candidates, 0 duplicates, 5 dropped
> for carrying no harmony, 583 dropped for having no close:
>
> | | measured | old, unreproducible |
> |---|---|---|
> | population | **433** | 752 |
> | median | **1** | 2 |
> | mean (sd) | **1.67 (1.20)** | 2.44 (2.03) |
> | p10 / p25 / p50 / p75 | 1 / 1 / 1 / 2 | 1 / 1 / 2 / 3 |
> | p90 / p95 / p99 | 3 / 4 / 5 | 5 / 6 / 10 |
> | min / max | **1 / 15** | 1 / 22 |
> | mass at 1 | **0.624** | 0.423 |
>
> Moving from the refuted rule to this one shifted every figure toward the published shape — max 6 to
> 15, population 306 to 433, mean 1.43 to 1.67 — **and did not arrive at it.** The predicted median of
> 2 and mass-at-1 near 0.5 were both wrong; it is 1 and 0.624.
>
> **These are the figures the design must use.** `CLOSE_LENGTH_MAX` is **15**, not 22, and the single-
> bar close is the common case at 62%, not the 42% minority the design was written against — so
> §5.2's template invariant at `close.bars = 1` is the ordinary path, not an edge.
>
> **The open question this leaves is a DEFINITION question, not a mining one.** 57% of qualifying
> movements have no close under "the terminal run of non-tonic-function bars". Either that is a true
> fact about Bach's final bars — the tonic is regained early and the cadence is approached from home
> — or close-as-non-tonic-run is the wrong instrument for what §2 wants to measure. Deciding that is
> a change to §2's definition of the close, which is out of scope for a mine that was asked to make
> the existing definition reproducible. It is now reproducible.
>
> ### `dominant_upper` — the second measurement, and its five authored rules
>
> **What it is for**: the engine writes unison/octave over the cadential dominant 5 times out of 5,
> against a corpus share the old measurement put at 0.065. This distribution is what diversifies it.
> It is a *separate* measurement from the length, over a *narrower* population, and it was absent
> from the first staged artefact rather than invented — `parse_close_shape` correctly refuses a file
> without it.
>
> **All five written before the mine ran.**
>
> **(a) Population.** Movements already in the close population that have **exactly two actuators**.
> A two-voice reading is what the interval means; a three-voice texture has no single "upper".
>
> **(b) The moment: the LAST dominant-function harmony beginning before the final cadence bar** —
> the cadential dominant the close resolves from. One interval per movement, not one per dominant:
> §5.3 says "the interval sounding over the dominant bass at the close", singular. A movement whose
> close contains no dominant-function harmony is excluded and counted.
>
> **(c) Which notes sound there — by LAST ONSET, not by duration.** For each actuator, the sounding
> pitch is that of its last note with `Offset <= t`. This is deliberate: `tNote.Duration` is an
> inter-onset interval, and a held note in a polyphonic stream carries a *truncated* IOI, so a
> `[Offset, Offset+Duration)` containment test would silently under-report exactly the sustained
> voices a cadence is made of. The last-onset reading is immune to it. A voice whose last onset is
> more than one bar before `t` is treated as silent, and the movement is excluded and counted.
>
> **(d) Bass is the LOWER SOUNDING PITCH, never the lower actuator ordinal.** `tActuator.ordinal` is
> MIDI order and not register — a rule the corpus states in as many words — so the interval is taken
> between the two pitches found, low to high.
>
> **(e) An interval with no name is EXCLUDED and REPORTED, never coerced.** `CLOSE_INTERVALS` has
> nine names and no entry for 1, 2 or 6 semitones, so a second or a tritone over the bass cannot be
> emitted. Mapping it to a neighbour would be an L021 fallback and would corrupt the very
> distribution the draw reads. The mine counts them separately; **if the count is material, extending
> `CLOSE_INTERVALS` is a ruling to be made explicitly, not a mine's decision.**
>
> **Everything below this box is the OLD, unreproducible 752 population and is superseded on
> re-mine.** It is left in place only so the re-derived figures can be compared against what the
> design was built on. `tools/mine_close_shape.py` regenerates it from the two rules above; the
> expected population is ~1016, and **the statistics will move.**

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

**RE-BASED 2026-08-06 onto the 433-movement population.** Spearman ρ over average ranks, p by normal
approximation (n = 433), from `tools/mine_close_shape.py`.

| predictor | Spearman ρ | p | was (752) |
|---|---|---|---|
| total bars | **−0.044** | 0.365 | +0.047 |
| key areas | **+0.008** | 0.86 | +0.007 |
| density | **−0.100** | 0.039 | +0.019 |
| note count | **−0.107** | 0.026 | +0.043 |

**"Nothing predicts it" survives, but by less than it did, and the honest reading needs stating.**
Note count and density are now nominally significant at α = 0.05 and both exceed |ρ| = 0.10 — where
the old figures had all four inside ±0.05. **Four tests were run, so the Bonferroni threshold is
0.0125 and neither survives it**; that is what keeps the claim standing. Every sign also flipped from
positive to negative, which is what one expects when the population and the extent rule both changed
— the two sets of figures are not measuring the same thing and should not be read as a drift.

### "Not a proportion" — the ρ = −0.658 evidence is an ARTEFACT, and the claim survives without it

Re-based, close-as-share against total bars is **ρ = −0.859**, apparently far stronger than the old
−0.658. **It is worth nothing.** `share = close / bars` is being correlated against `bars`, so the
divisor appears on both sides and forces a negative result whether or not any relationship exists.

Tested rather than argued, by an i.i.d. shuffle null (200 resamples, close lengths shuffled against
bar counts so any real dependence is destroyed while the arithmetic coupling is not):

| | ρ |
|---|---|
| observed | **−0.859** |
| shuffled null, median | −0.846 |
| shuffled null, 2.5 / 97.5 pct | −0.864 / −0.826 |

**The observed value sits inside its own null.** It carries no information about Bach, and the same
was almost certainly true of the −0.658.

**The design conclusion is unchanged and the reasoning must be restated, not the number re-quoted.**
Reserving a percentage of the piece for the close is wrong *because close length is independent of
total bars* (ρ = −0.044, p = 0.365) — a length-proportional reserve would scale something that does
not scale. The share correlation is a restatement of that independence in a form that looks like
extra evidence and is not. **Do not cite it as the kill.**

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

---

## 8 · Chord QUALITY — the measurement the campaign never took (#0290)

Measured 2026-08-06 over the **prelude slice: 126 movements, 13,779 `tHarmony` chords**.

**Why it did not exist before.** Every harmonic measurement the tree owns is quality-blind by
construction: **A2** asked for *function* (T/PD/D), **A3** and `ROOT_MOTION_TARGET` for *root-motion
class* (step/third/fifth/same). A function histogram cannot separate a diatonic `ii` from an applied
`V/V`; root motion cannot separate `C -> Dm` from `C -> D`. We measured how the roots move, twice, at
length, and never what sits on them. `quality` is a closed set of eight values naming the chord's
interval structure — corpus-wide: `dom7` 23.2%, `major` 18.5%, `minor7` 16.6%, `minor` 14.6%,
`major7` 13.8%, `halfdim7` 6.7%, `diminished` 6.6%, `dim7` 0.002%.

**60.3% of Bach's harmony is seventh chords. Plain triads are 33.1%.** Our figuration prelude emits
`I IV V ii vi` — five plain triads, one quality per degree.

### 8.1 Quality by degree — MAJOR keys (7,357 chords)

| degree | n | dom7 | major | minor7 | major7 | minor | dim | halfdim7 |
|---|---|---|---|---|---|---|---|---|
| 1 | 1822 | .264 | **.440** | .017 | .224 | .049 | .005 | .001 |
| 2 | 970 | .202 | .048 | **.508** | .007 | .147 | .028 | .059 |
| 3 | 565 | .131 | .042 | **.418** | .005 | .122 | .186 | .096 |
| 4 | 1161 | .047 | .345 | .025 | **.433** | .134 | .016 | .001 |
| 5 | 1241 | **.579** | .210 | .088 | .041 | .058 | .007 | .016 |
| 6 | 698 | .126 | .034 | **.511** | .004 | .229 | .043 | .052 |
| 7 | 432 | .030 | .002 | .130 | .007 | .021 | **.519** | .292 |
| +b7 | 196 | .061 | .209 | .066 | **.541** | .056 | .061 | .005 |
| +#4 | 94 | .011 | .000 | .064 | .032 | .011 | **.521** | .362 |

### 8.2 Quality by degree — MINOR keys (6,422 chords)

| degree | n | dom7 | minor | minor7 | major7 | major | dim | halfdim7 |
|---|---|---|---|---|---|---|---|---|
| 1 | 1474 | .140 | **.573** | .161 | .031 | .063 | .023 | .009 |
| 2 | 722 | .155 | .022 | .260 | .003 | .018 | .184 | **.357** |
| 3 | 428 | .194 | .009 | .012 | **.488** | .248 | .049 | .000 |
| 4 | 941 | .255 | **.306** | .301 | .012 | .061 | .047 | .019 |
| 5 | 1181 | **.611** | .065 | .074 | .019 | .169 | .031 | .030 |
| 6 | 579 | .026 | .019 | .002 | **.623** | .273 | .054 | .000 |
| 7 | 352 | **.511** | .108 | .094 | .108 | .153 | .014 | .011 |
| +7 | 240 | .054 | .004 | .050 | .008 | .000 | **.721** | .163 |
| +6 | 262 | .015 | .000 | .172 | .000 | .000 | .298 | **.515** |

**No degree in either mode takes one quality.** The most concentrated cell in the tables is
`+7 diminished` at .721; every scale degree is a *distribution*. Degree 1 in major is a seventh chord
**49%** of the time (`dom7` .264 as V/IV, `major7` .224).

### 8.3 Quality by function, and by inversion

| function | n | dom7 | major | minor7 | minor | major7 | dim | halfdim7 |
|---|---|---|---|---|---|---|---|---|
| tonic | 5566 | .170 | .217 | .156 | .211 | .185 | .041 | .019 |
| predominant | 3794 | .159 | .136 | .262 | .159 | .138 | .059 | .088 |
| dominant | 2490 | **.589** | .185 | **.000** | **.000** | **.000** | .159 | .066 |
| tonicisation | 137 | .212 | **.788** | .000 | .000 | .000 | .000 | .000 |

`dominant` admits **no minor-flavoured quality at all** — three exact zeros. That is a hard constraint
a generator can enforce, and it is invisible in a function histogram. Third inversion (n=1897) is
`dom7` .310 / `minor7` .251 / `major7` .161 / `halfdim7` .141 — as it must be, since only a seventh
has one; the residual `.043` on plain triads is an identifier artefact worth a look, not a finding.

### 8.4 Sequence — and unlike A3, it SURVIVES the null

200 composition-preserving shuffles (row order shuffled within each movement, so every movement keeps
its own quality composition). **A3's root-motion transitions were refused for carrying no information
against this null. Quality transitions carry plenty: 32 cells fall outside it.**

| from → to | observed | null | lift |
|---|---|---|---|
| dom7 → minor | .218 | .146 | **1.50** |
| major7 → minor7 | .264 | .181 | **1.46** |
| halfdim7 → dom7 | .350 | .247 | **1.41** |
| diminished → dom7 | .307 | .228 | **1.35** |
| major7 → halfdim7 | .083 | .062 | 1.34 |
| minor → dom7 | .303 | .237 | 1.28 |
| **dom7 → dom7** | .155 | .246 | **0.63** |
| **minor → minor** | .087 | .170 | **0.51** |
| **minor7 → minor7** | .145 | .179 | 0.81 |
| **major7 → major7** | .141 | .169 | 0.83 |

**The strongest single pattern is a NEGATIVE one: every same-quality repetition is below the null.**
Bach does not repeat a chord quality — dominants resolve rather than chain (`dom7 → dom7` at 0.63),
and `minor → minor` at 0.51 is the most suppressed cell in the table. The positive cells are
resolutions and cadential approaches: `halfdim7 → dom7` is ii∅7-V7, `diminished → dom7` and
`minor → dom7` the same shape.

**Our engine does the opposite of the strongest measured pattern**: a degree cycle of plain triads
emits long runs of `major` and `minor`, which is precisely the transition Bach suppresses.

### 8.5 What actually predicts quality — the entropy ladder

`H(quality) = 2.706` bits of a possible 3.000, so quality is near-maximally uncertain before you
condition on anything. **Every conditional entropy below is also computed on shuffled data**, because
conditioning on a sparse variable buys bits by finite-sample luck alone; the null column is the floor
to beat and the last column is what is real.

| conditioned on | H(q&#124;X) | bits cut | null cut | **REAL** |
|---|---|---|---|---|
| **degree** | 2.135 | 0.571 | 0.005 | **0.566** |
| function | 2.410 | 0.296 | 0.002 | 0.294 |
| mode | 2.670 | 0.036 | 0.008 | 0.028 |
| metrical weight | 2.698 | 0.008 | 0.001 | **0.007** |
| previous quality | 2.640 | 0.066 | 0.013 | **0.053** |
| **degree + mode** | 1.888 | 0.818 | 0.016 | **0.802** |
| degree + function | 1.913 | 0.792 | 0.011 | 0.782 |
| degree + previous quality | 2.037 | 0.669 | 0.042 | 0.627 |
| degree + mode + prev quality | 1.775 | 0.931 | 0.079 | 0.853 |

**Quality is a function of DEGREE and MODE. The sequence barely matters.** Degree alone removes
0.566 bits; the predecessor removes **0.053**. Adding the predecessor on top of degree+mode moves
0.802 → 0.853, a gain of **0.051 bits**.

**This corrects the reading in §8.4.** That section is right that quality transitions clear a
composition-preserving null where A3's root-motion transitions did not — 32 cells outside it — but
"clears a null" and "carries information" are different claims. In absolute terms the sequential
signal is **one fifteenth** of the positional one. **A lookup table `P(quality | degree, mode)`
captures almost all of the available structure; a Markov chain over qualities captures almost none.**
That is a much cheaper mechanism than §8.4 implied, and it should be built first.

**Metrical weight is dead** (0.007 bits), and `offbeat` has n=0 — `tHarmony` is beat-aligned by
construction, so metre cannot be measured from this layer at all. Do not condition quality on it.

### 8.6 Memory depth

| conditioned on | REAL bits cut |
|---|---|
| prev | 0.053 |
| prev2 (skipping one) | 0.042 |
| prev3 | 0.019 |
| prev + prev2 | **0.100** |

Memory decays but is not exhausted at one step: two predecessors together nearly double one. Still
small against degree's 0.566.

### 8.7 The patterns are ALTERNATIONS, and run length is bimodal

Most over-represented quality 3-grams against 200 shuffles:

| lift | pattern | n |
|---|---|---|
| **2.73x** | minor → dom7 → **minor** | 210 |
| 2.65x | diminished → major → **diminished** | 53 |
| 2.46x | diminished → dom7 → minor | 96 |
| 2.38x | major7 → minor7 → halfdim7 | 50 |
| 2.32x | minor7 → halfdim7 → dom7 | 79 |
| **2.18x** | dom7 → minor → **dom7** | 249 |
| 1.99x | minor7 → major7 → **minor7** | 133 |

**Five of the top seven are ABA alternations** — the quality leaves and returns. Taken with §8.4's
suppressed same-quality repetition, the rule is *alternate, do not repeat*.

Run length of a repeated quality, against the null:

| run | observed | null | ratio |
|---|---|---|---|
| 1 | 0.8744 | 0.8253 | 1.06 |
| 2 | 0.0999 | 0.1372 | **0.73** |
| 3 | 0.0175 | 0.0282 | **0.62** |
| 4 | 0.0035 | 0.0064 | **0.54** |
| 5 | 0.0020 | 0.0013 | **1.46** |
| 6+ | 0.0027 | 0.0015 | **1.80** |

**Bimodal, and this is the subtlest result here.** Runs of 2-4 are suppressed to roughly half of
chance; runs of 5+ are nearly **twice** chance. Bach either alternates every chord or sustains one
quality for a long stretch — a prolongation or pedal — and almost never sits in between. A generator
tuned only to "avoid repeats" would reproduce the suppression and destroy the long spans.

### 8.8 Position

| where | n | top qualities |
|---|---|---|
| final chord | 126 | major .595 · minor .190 · major7 .143 |
| last 4 chords | 504 | major .288 · dom7 .224 · minor .149 |
| last 12 | 1512 | dom7 .247 · major .204 · minor .144 |
| rest of piece | 12267 | dom7 .232 · major .166 · minor7 .166 |

The close shifts toward the plain triad — the final chord is major or minor **78.5%** of the time,
against 31.1% over the body. Sevenths thin out as the piece ends, which is the one positional effect
in the data and belongs to the close engine rather than the progression planner.

### 8.9 Quality is OVERDISPERSED — the piece needs its own profile, not the pooled table

125 prelude movements with >= 20 chords, 13,761 chords. Per-movement share of each quality, against
the pooled marginal. `X2/df` is 1.0 if a single shared rate generated every movement.

| quality | pooled | median | p10 | p90 | sd | **X2/df** |
|---|---|---|---|---|---|---|
| dom7 | .234 | .245 | .130 | .321 | .075 | 2.76 |
| **major** | .170 | .150 | **.049** | **.320** | .152 | **11.94** |
| minor7 | .162 | .160 | .063 | .254 | .071 | 3.15 |
| minor | .145 | .143 | .051 | .253 | .081 | 4.14 |
| major7 | .143 | .135 | .052 | .222 | .075 | 4.36 |
| diminished | .083 | .065 | .014 | .154 | .058 | 4.34 |
| halfdim7 | .063 | .052 | .020 | .120 | .041 | 2.55 |
| dim7 | .000 | .000 | .000 | .000 | .001 | 0.95 |

**Every quality is overdispersed** (`dim7` excepted, which is absent everywhere). `major` runs from
`.049` to `.320` across real preludes — a **6.5x range** — at X2/df **11.94**, essentially the lead
axis's 11.35, which is the figure R4a was written for.

**So §8.1/§8.2 must not be applied as a fixed table.** Handing every piece `major` at `.170` is the
pooled-mean failure R4a and R5 both name. The piece draws its own profile (hull blend, R4e) and the
pooled conditional rows are tilted by it — `planner_authority_specs.md` §18.1 Q1a/Q1b. The
**conditional shape is the grammar and is shared**; the **overall colour is the piece's own**.

`dim7` at X2/df 0.95 and sd .001 is the one row consistent with a single shared rate, because that
rate is zero: 3 chords in 162,461 corpus-wide. It is attested but not usable.

### 8.10 Is a planned seventh a tone Bach SOUNDS? — #0291 question 3

Measured 2026-08-07 over the **`preludes` slice: 96 movements, 5,755 seventh spans and 4,036 triad
spans**, and over its **35-movement two-actuator subset** (2,128 / 1,673). Regenerable:

```
python tools/mine_seventh_realisation.py
```

#0291 ruled that this is measured *before* its questions 1 and 2 are answered at all, because the
renderer question — voice a planned seventh literally, sometimes, or treat the quality as a
spelling instruction — is a measurement wearing a design question's clothes.

**The instrument.** Per (chord span, chord tone): is the tone present anywhere in the span, is it
sounding at the span's first instant, does it ever sound *simultaneously* with another tone of its
own chord, what share of the span's sounding time it holds, and how its own line reaches it. Mass
comes from `interpret_windows.window_profiles` — the same function on the same duration axis the
identifier weighed when it named the chord — and the approach from the Tier-1 `leap_or_step` /
`contour` / `mel_doubt` decoration. **`tNoteRole` is deliberately unread**: `interpret_nct.classify`
returns `chord` for any note belonging to the identified chord, so asking the role layer whether a
`dom7`'s seventh is a chord tone asks the identifier to confirm its own reading.

**The control is the root, third and fifth of the same spans, plus the triad spans.** A bare rate
for the seventh decides nothing.

The two populations sum to 9,791 chords, which is `mine_chord_quality.py`'s own count for the same
slice to the chord — the two mines enumerate identically. **Sevenths are 58.8% of the slice against
§8's 60.3% over the 126-movement genre**, so the texture filter that took 126 movements down to 96
moved the seventh rate by 1.5 pp. Whatever the `diminished`/`halfdim7` difference between the two
populations is, it is not a thinner texture reading fewer sevenths.

| seventh spans (n=5,755) | present | at onset | vertical | mass share | leapt to | passing | neighb. | stepped |
|---|---|---|---|---|---|---|---|---|
| root | 100.0% | 66.0% | 93.4% | .281 | 39.8% | 27.0% | 10.9% | 19.8% |
| third | **86.2%** | 58.9% | 82.8% | .218 | 44.6% | 13.5% | 10.2% | 29.0% |
| fifth | **79.2%** | 45.8% | 75.8% | .187 | 53.2% | 13.1% | 8.9% | 22.5% |
| **seventh** | **100.0%** | 42.5% | **91.8%** | **.217** | **32.6%** | **31.4%** | **18.2%** | 12.4% |

| triad spans, the control (n=4,036) | present | at onset | vertical | mass share | leapt to | passing | neighb. |
|---|---|---|---|---|---|---|---|
| root | 100.0% | 75.3% | 93.3% | .334 | 51.2% | 10.6% | 9.6% |
| third | 92.1% | 65.2% | 86.4% | .274 | 42.1% | 15.0% | 10.7% |
| fifth | 100.0% | 63.5% | 92.1% | .290 | 54.8% | 13.6% | 9.5% |

Shape rates divide by the DECIDED readings (4,952 of 5,755 for the seventh); `edge` and `doubtful`
are abstentions and are excluded rather than folded into the denominator.

**1 · "The seventh always sounds" is FORCED, not discovered — 0 of 5,755 exceptions.** `score =`
weighted precision `x` unweighted recall, so a template whose seventh does not sound loses to its
own triad (recall 3/3 against 3/4 at no better precision). Recorded because of what it fixes: §18's
draw table was mined off these labels, so **a drawn `dom7` names a corpus event in which the seventh
was sounded**. Nothing else in this section is forced.

**2 · The tone Bach drops from a four-note chord is the FIFTH.** Within seventh spans the fifth is
absent 20.8% of the time and the third 13.8%; in triad spans the fifth is present 100%. Neither
absence is forced — the identifier names a chord at recall 3/4 — so this is a measurement, and it is
the direct answer to #0291's question 2: **a three-rung figure that must choose three of four tones
drops the fifth, not the seventh.**

**3 · The seventh holds a chord member's share of the sounding time**: .217 against the third's .218
and the fifth's .187. The ~10% residual (rungs sum to .903 here and .898 in the triad control) is
non-chord tones, and the two populations agreeing on it is the internal check on the mass axis.

**4 · It is a STATED dissonance, not an implication: 91.8% vertical, and 88.7% in two voices.**
Within one stream, IOI-adjacent notes never overlap, so a vertical reading requires a second voice
(or a chord under one hand) sounding a different tone of the same chord while the seventh sounds.
Per movement this is near-universal rather than a house style: median 97.7%, p10 82.1%.

**5 · One seventh in five is in the BASS** — 19.3% at `tHarmony.inversion == 3`, 18.1% in two
voices. A pitch put under the chord is not an implication.

**6 · Where the seventh differs is its APPROACH, and only there.** Leapt to 32.6%, against the
third's 44.6% and the fifth's 53.2%; passing-or-neighbour **49.6%**, against 23.7% and 22.0%. The
two-actuator subset widens the gap: the seventh is leapt to 34.5% where the fifth is 57.7%, and
stepped into 50.4% where the fifth is 15.5%. **Half of Bach's sevenths are walked into.**

**What this does NOT measure, stated so it is not read in.** An *implied* seventh is by definition a
span the identifier labelled a TRIAD, and there is no second oracle to say which of those should
have been a seventh — so "Bach implies sevenths as often as he states them" is untested and remains
so. What is refuted is its load-bearing half, that in a two-voice keyboard texture a labelled
seventh is a paper chord: 88.7% vertical and 18.1% in the bass says otherwise.

Three further limits: `prepared` (5.3%) counts only a literal repeat of the pitch in its own stream,
so a seventh tied over from the previous chord is one note and is counted by its own earlier
approach — true preparation is under-counted and surfaces in `at onset` instead; mass is the IOI, so
a note released early reads as sounding to the next onset, which is the same convention that named
the chord; and `inversion` is the bass at the span's first instant, so a seventh reaching the bass
later is outside the 19.3%.

### 8.11 Chord-tone statement per BEAT WINDOW, by role, function and window size (2026-08-23)

**Occasion.** The thin-two-part task (`thin_two_part_prompt.md`) — drive `chord_not_stated` to
zero the RIGHT way — asks per recurring shape: is the checker OVER-firing on Bach's own two-voice
thinness, or is the generator dropping a structural tone? The triage needs the omission rate at the
grain the checker actually reads: the harmony WINDOW, not the whole chord span (§8.10's unit). This
measures it directly, replicating the checker's `_missing` (`piece_checker_harmony._missing`): a
tone is STATED iff a note overlaps `[onset, onset+span)`.

**Instrument.** Over the strict-2-voice slice (`tMovement.preferred=1` AND actuator count = 2 —
**294 movements, 23,470 `tHarmony` windows**, the same 23,470 the overnight #0314 pass measured).
For each window, chord tones = `quality_pcs(root_pc, quality)`; heard = `{midi%12}` of `tNote`
overlapping the window (junk excluded). Role of each tone by its interval above the root. Regenerable
(read-only over `canonical.db` from the main checkout):

```python
# per window: cpcs = quality_pcs(root_pc, quality); heard = {n%12 for notes overlapping [onset,onset+span)}
# role(pc) = 0 root | 3,4 third | 7 p5 | 6,8 dim/aug5 | 9,10,11 seventh ; tally missing = cpcs - heard
```

**Omission rate by role (n windows per role differ — a triad has no seventh):**

| role | omitted | n | droppable? |
|---|---|---|---|
| **root** | **0.0%** | 23,470 | never — 0 exceptions, every function |
| dim/aug 5th | 0.0% | 3,657 | never — it names the quality |
| seventh | 0.0% | 12,496 | never |
| **third** | **17.6%** | 23,470 | yes, window-size dependent (below) |
| perfect 5th | 15.6% | 19,813 | yes — already omissible in the checker |

**Third omission by FUNCTION** (root 0.0% under every one): tonic 16.6%, predominant 20.1%,
dominant 17.2%, tonicisation 26.8%, other 15.0%. Weakly function-dependent; no function protects the
third.

**Omission by WINDOW SIZE — the load-bearing breakdown** (span in whole-notes):

| bucket | root | third | p5 |
|---|---|---|---|
| fast (< 0.25) | 0.0% | **37.9%** | 23.5% |
| beat (0.25–0.49) | 0.0% | **13.7%** | 16.9% |
| sustained (≥ 0.5) | 0.0% | **4.7%** | 4.9% |

The third is dropped freely in fast figuration and rarely once a window is sustained. §8.10's
chord-SPAN instrument reads the third present 92% and the fifth 100% over whole triad spans — i.e.
over the LONGER span the tones are far likelier present than in any single beat inside it, so **these
per-window rates are an UPPER bound relative to a half-bar slot**. The generator's episode slots are
half-bar (`beats 3-4`), so the **4.7% sustained** rate is the comparator, not the 17.6% pooled.

**Caveat, stated so it is not over-read.** `tHarmony` is identified FROM the notes
(`method=beatwindow+keyarea`), so "root present 100%" is partly definitional — the identifier
prefers a root-present reading. It is not vacuous (an inverted/rootless window is a legal reading the
identifier could return and never does here), and §8.10's independent chord-SPAN instrument
corroborates root 100% present in triad AND seventh spans. What it licenses is narrow and exactly
what the triage needs: **when Bach commits a two-voice window to a harmony, the ROOT sounds — always;
the third usually, the more so the longer the window.**

**Verdict for the task.** The checker's current calibration — root/dim-fifth/seventh essential, the
perfect fifth omissible, the third omissible only inside a directed free-tail span — MATCHES this
corpus exactly. **No checker-narrowing is corpus-warranted.** Firing the current rule over Bach
itself (no free-tail exemption, which the corpus has no analogue for) flags 17.6% of windows, ALL of
them third-only (0 root) — the residual the free-tail exemption exists to absorb.

**The sweep it explains.** `invention --home-key {Am+prize_Am_985_00, C, Cm} --seed 1000..1005`
(8 pieces) emits **38 `chord_not_stated`**: 19 root-inclusive (Bach 0% → unarguable generator gaps),
19 third-only, of which 2 are the #0314 tile (V/V whole-chord-absent beside a `literal_repeat`). All
36 non-tile faults are EPISODE-internal: the episode figure (a transposed skeleton) does not state
the deliberately-moving half-bar grid (the 2026-08-21 mined-bass walk, §harmonic_planner). These
episodes render with NO free tail (the tail-span list comes back empty), so the third-omissible
exemption is inert for them. Verdict: **generation, not checker** — the fix is a per-slot
chord-statement in the episode solver (operator ruling 2026-08-23), not a rule relaxation.


---

## 9 · What the bass does under a `D.pedal` span — the VM's drone, measured (2026-08-07)

**Occasion.** T0's first render put the VM's only device on the page and the operator's ear
reported it in one line: *"bass is indeed 2 D3 minims per bar."* `realize_companion._DRONE_STRIKE`
is a hardcoded `Fraction(1, 2)`, so that is what it emits, in every bar, in every piece. Its
docstring claims the re-strike makes the span *"sound as ONE continuous pedal on a plucked
keyboard"*. The ear heard a rhythm, not a sustain, so the mechanism was measured against the corpus
rather than re-tuned.

**Population.** The 96-movement `preludes` slice, read from the committed `detected_raw.json`
device labels and the `decorated/` note surface — no mining run, no DB read. 32 movements carry a
detected `D.pedal`; 251 pedal bars; 711 lower-voice notes.

### 9.1 In 84% of pedal spans, NOTHING is held

| voice holding ONE pitch for the whole span | spans | share |
|---|---|---|
| **none — no voice sustains** | **27** | **84.4%** |
| the bass (B) | 2 | 6.2% |
| a tenor / alto | 3 | 9.4% |

**`D.pedal` is a harmonic PROLONGATION, not a sustained note.** The detector labels a span whose
harmony stays on one degree; it does not claim any voice holds a pitch. The VM realises that label
as a literal drone, which is a category error, not a rate error.

Where a voice *does* hold, it is the **lowest** voice in **5 of 5** cases — so the VM's PLACEMENT is
right — and it holds at **1 note per bar in 100%** of those bars, never 2.

### 9.2 The two-voice subset — our own texture — is emphatic

Only 15 of the 32 spans are two-voice (the standing texture rule); 85 bars, 283 notes.

| | share |
|---|---|
| lower voice **MOVES** across the span | **93.3%** (14 of 15) |
| lower voice holds one pitch | 6.7% (1 of 15) |

Note values in that lower voice: **quaver 39.6%, crotchet 31.1%, semiquaver 27.9% — minim 0.7%**
(2 notes of 283). Notes per bar: 1 → 28.2%, 2 → 17.6%, 3 → 17.6%, 6 → 17.6%.

**The engine emits a fixed pitch at two minims per bar, always. In this population that is the least
Bach-like option available**: it picks the 6.7% texture and the 0.7% note value simultaneously.

### 9.3 What this licenses, and what it does not

**It does not license re-tuning `_DRONE_STRIKE` from 1/2 to 1.** That would fix the minority case —
the 6.7% where something genuinely holds — and leave the 93.3% wrong, which is knob-reaching at the
wrong defect (way_of_working's fourth hard stop).

**It licenses a drawn companion.** `realize_companion_table._COMPANIONS` already holds `walk`,
`follower`, `drone` and `tacet`; `realize_span._realize_bar` calls `drone_bar` directly, which is
why the drone is used 100% of the time. **`vm_implementation.md` T7 — replace that call with
`companion_of(...)` — is the fix**, and this section is its distribution: moving ≈ 93%, held ≈ 7%,
drawn per D018 rather than fixed, with the held case at one note per bar.

**Limits, stated so the number is not over-read.** n = 15 two-voice spans is small. The whole result
hinges on what `D.pedal`'s detector means: it is read here as a harmonic label, and §9.1 is the
evidence for that reading, but a looser detector would inflate the "moving" share. And the slice is
preludes; no other slice was measured.

---

## 10 · How often does the running figure BREATHE? — the relief rate, measured (2026-08-07)

The gate on `vm_implementation.md` S4a's **P1a**. `realizer/spun_elaboration.py` augmented the tiled
cell every third bar from an authored `_RELIEF_PERIOD = 3`; nothing had ever measured the rate, and
D018 forbids taking a musical decision from a fixed number. This section is what replaced it.

### 10.1 What a relief bar IS, stated so the number is falsifiable

The engine's relief bar augments the cell by `_AUGMENT = 2` -- same intervals, durations twice as
long -- so it carries about HALF a running bar's notes. The corpus analogue is defined to match:

> **within a movement holding one prevailing grain, a bar is RELIEF when its BUSIEST stream carries
> at most half the movement's prevailing busiest-stream note count.**

*Busiest stream per bar*, because the running figure is by construction the busy line and the holder
is not; `Row.track` is the ACTUATOR, never a voice (CLAUDE.md: there is no `tVoice`). *Prevailing* =
the modal busiest-count over the movement's bars, required to hold at least 25% of them, or the
movement has no running figure and "relief" is measuring nothing. Single-metre movements only: a
metre change makes bar note-counts incomparable inside one movement, and that is a fact the corpus
states rather than one to average over.

Instrument: `analysis.io.canonical_reader.load_movement` + `analysis.piece.piece_recurrence.bar_streams`
-- reused, not rebuilt (A007) -- over the 96 movements of `data/mined/preludes/provenance.json`.

### 10.2 The result

| | |
|---|---|
| movements measured | **78** |
| refused | 18 (unusable or changing metre, under 8 bars, or no prevailing grain) |
| bars | 4,245 |
| **pooled relief share** | **218 / 4,245 = 5.14%** |
| per-movement mean | 4.05% |
| per-movement median | **2.4%** |
| quartiles (Q1, Q2, Q3) | 0.0%, 2.4%, 5.1% |
| movements that NEVER relieve | **26 of 78** |
| maximum | 44.2% (one movement, 138 bars) |

The per-movement population, as integer percentages, ascending -- **this is the distribution the
planner draws from**, and it is stated in full because a mean alone would reintroduce the very defect
it was measured to fix:

```
0 x26, 1 x5, 2 x9, 3 x7, 4 x8, 5 x6, 6 x5, 7 x3, 9, 10, 11 x2, 12, 14, 23, 25, 44
```

### 10.3 What it licenses

**The authored constant was 33%. Bach's running preludes are at 5%.** `_RELIEF_PERIOD = 3` asked the
figure to breathe roughly six and a half times as often as the corpus does. That is a defect in its
own right, independent of the phase lock P1a was raised to fix.

**It licenses a PER-PIECE draw over this population, not a pooled rate.** 26 movements of 78 relieve
NEVER, the median is 2.4%, and one movement carries 44.2%. A single pooled 5/95 would assert *"every
piece breathes 5%"* where the corpus says *"most barely breathe and a few breathe a lot"* -- the
`notes_per_run` shape of #0293's hazard, a mean standing in for a distribution nobody looked at. The
precedent is `data/mined/_corpus/chord_quality.yaml`, whose header states the same reason for
carrying `profiles` beside its pooled `marginal`: the pooled row alone hands every piece the corpus
mean. A piece that never relieves is a legal outcome here, and it is the commonest one.

**It does NOT license reading the drawn schedule as a lock-breaker in general.** P1a's draw
decorrelates from `device_isa._bass_led_bars`' role period of 3 *because the measured rate is 5% and
its spread period is therefore about 20* -- not because drawing dissolves locks. `Dist.spread()` is
maximally-even by construction, so a draw at a rate near 1/3 would have re-phased that lock and left
it standing. The contingency is the measurement, and it is recorded in `vm_implementation.md` S4a in
those terms so the next constant sitting near 1/3 does not inherit an argument that was never valid.

**Limits, stated so the number is not over-read.** The definition keys on note COUNT, so a bar that
breathes by resting rather than by lengthening reads as relief too, and a bar whose busiest stream
changes hands reads by whichever line is busier. 18 movements refused and are not in the population.
The slice is preludes; no other slice was measured, and the dances are exactly the population this
would need before it could speak for them.

### 10.4 What HARMONY do the relief bars carry? (2026-08-26, root_pin.md Stage 3)

The Stage-3 question: our ×2-augmented relief bar can truncate to ONE onset, and a one-onset bar
cannot state a seventh — so may the planner simply never breathe on a quality-bearing slot? Same
instrument and population as §10.1–10.2 (calibration reproduced exactly: 78 usable, 218/4,245 =
5.14% relief), joined to `tHarmony` by window midpoint:

| windows in | major | minor | dom7 | minor7 | major7 | halfdim7 | diminished | quality-bearing | seventh-bearing |
|---|---|---|---|---|---|---|---|---|---|
| RELIEF bars (217) | 31.3% | 16.6% | 17.1% | 13.4% | 7.4% | 5.1% | 9.2% | **52.1%** | **42.9%** |
| RUNNING bars (7,754) | 16.6% | 14.2% | 23.1% | 15.5% | 14.2% | 6.5% | 9.8% | **69.2%** | **59.4%** |

**A hard "no relief on sevenths" veto is REFUTED**: Bach breathes on quality-bearing harmony in
59.3% of the relief bars that carry a window at all. The breath tilts plainer (major triads double,
31.3% vs 16.6%) but is nowhere near a veto.

What IS true: **a breathed quality-bearing bar never starves the chord.** Busiest-stream note count
of the 86 quality-bearing relief bars: median **6**, minimum 2, and only **1 of 86 has fewer than
3** — while the four 1-onset relief bars in the population all sit on PLAIN harmony. So the licensed
rule keys on the *onsets the breath leaves*, not on the chord: a relief bar whose augmented cell
cannot leave the quality tones an unaccented onset to sound on is the one thing Bach does not write
(`relief_schedule._relieved_bar_statable`).
