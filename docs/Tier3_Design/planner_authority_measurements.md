# Planner Authority — the measurements

These measurements support the planner design. Read a number with its population, date and confidence. A whole-corpus count and a single-slice observation answer different questions.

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
| `common/constants_two_voice_texture.py:54` (`:59` at 2026-12-07) `TWO_VOICE_BUSY_TARGET` | 0.6056 | 0.2673 | 0.1360 | **not recorded anywhere** |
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
> **MEASURED AND REFUTED, 2026-08-06, on the first run of `tools/research/mine_close_shape.py`.** It is not a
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
> `python tools/research/mine_close_shape.py` over `canonical.db`, 1021 candidates, 0 duplicates, 5 dropped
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
> design was built on. `tools/research/mine_close_shape.py` regenerates it from the two rules above; the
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
approximation (n = 433), from `tools/research/mine_close_shape.py`.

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

*(2026-09-15: its consumer, the rhythm plan, was refused — `planner_authority_rejected.md` §9. The
measurements stand; nothing draws them.)*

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

*(2026-09-15: the rhythm plan was refused, so nothing waits on these any more —
`planner_authority_rejected.md` §9.)*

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
until the rhythm plan exists (refused 2026-09-15, so those 60 need another route). Four families:

* **proportions of the whole** — `press_bar = round(total_bars × 0.65)`; the key journey at
  `_FIRST_AREA_FRACTION = 0.35` and `_TONIC_RETURN_FRACTION = 0.80`; da capo at 0.4/0.6; the coda at
  `round(body_end × 0.18)`; the climax refused past 0.75; the cadence budget as
  `total_bars // CADENCE_BUDGET_BARS_PER`;
* **interpolation over position** — the whole of `arc_planner` (7 sites), `melody_skeleton_contour`,
  `gait_renderer_melody_walk._arch_offset`, `solver_path`'s `phrase_frac`;
* **moduli** — `_RELIEF_PERIOD = 3`; `_PEER_SHAPE_CYCLE[bar_index % 7]`; `_develop_specs`' `i % 2`;
  ~~inversion on `dev_index % INVERSION_DEV_PERIOD`~~ (RETIRED 2026-09-19, fingerprints W1: the
  inversion stands on the first non-home key ARRIVAL, drawn from the exhibition ledger);
  `PRELUDE_FORMS[seed % len(...)]`, which picks the
  *form* by a seed modulus; `cadence_policy_select`'s `variant % len(allowed)` in three places,
  which is the identical-close root;
* **thresholds on a fabricated curve** — `tension >= 0.7` picks the suspension type,
  `TENSION_DENSE_THRESHOLD = 0.65` the rhythm transform, `FRAGMENTATION_TENSION_THRESHOLD = 0.6`
  fragmentation, ~~`STRETTO_DEV_TENSION = 0.75` stretto~~ (RETIRED 2026-09-19, fingerprints W2:
  every device is placed at a journey STATION from the per-piece exhibition ledger, and the entry
  path reads no tension at all). The curve is itself `f(bar / total_bars)`, so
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
python tools/research/mine_seventh_realisation.py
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
(`relief_schedule.relieved_bar_statable`).

---

## 11 · The register axis — M1–M5 (S0 of the register-authority campaign)

The register-authority design (`register_authority.md`) and its Tier4 spec
(`register_authority_specs.md` §3) replace the register WALK of §1's AR(1) row with a **frame +
events + script**, and name five measurements it needs that this document does not yet carry: M1
(homes/shape/apex/opening/sectional-shift/gap), M2 (entry displacement), M3 (bass-function line),
M4 (seam-by-type), M5 (gather). This section is their home. It supersedes nothing in §1 — the
register-seat curve (bass 54.0/treble 71.5, ρ≈0.44) is the *signature* the frame reproduces; what
M1–M5 add is the mechanism.

**Discipline (spec §3.1, design §8, binding).** These outputs are **generative priors stamped
into every composed piece**, not descriptive claims, and this project's base rate for first-pass
measurements is **3-of-6 refuted** (§2's close rule, §3's harmonic-function, the ρ=−0.658
artefact, A3's root-motion table). So the S0 protocol is: (1) **pre-register** each instrument
below — population, unit, cell, test-matched-to-cell — BEFORE the run; (2) an **adversarial pass
over the instruments AND the tables** gates FILING; (3) the **measured-once freeze begins at
FILING, never at first output**. Everything under §11.1–§11.5's *pre-registration* headers is
written before the mine. The tables land under a *MEASURED* header only after the adversarial gate.

**Tooling.** `tools/research/mine_register_frame.py` (CLI, A010) + instrument siblings
`tools/research/mine_register_m1.py … _m5.py` (`# lawcheck: M008 analysis tool`). Nothing in `src/` imports
them. Reruns regenerate the tables; the per-slice hull artefacts land at
`data/mined/<slice>/register_frame.yaml` (grammar in the spec §9.1).

### 11.0 · Shared conventions (pre-registered once; every instrument inherits)

> **The corpus below is the 2026-08-03 generation and has been REBUILT since (2026-09-17, the
> cello-suite split).** Every population and every count in §11 is against the older stamp:
> movement ids moved, the strict-2-voice population changed size, and the Tier-2 detectors state
> different things on the same works (measured instance: the prelude interior cadences went from
> 338 rows to 462 over the same 96 movements). Nothing here is repointed — artefacts are
> regenerated, never repointed — so these numbers must be RE-MEASURED before they are compared
> with anything mined on the current corpus
> (`docs/Tier3_Design/algorithmic_fingerprints.md` §3.0).

- **Corpus**: `canonical.db`, stamp `{decorate, load, pin, quantise, select}@2.0.0@2026-08-03`
  (interpret excluded from identity, currency policed by `require_current_interpret`).
- **Population base**: `vMovement` (preferred baked in) `WHERE actuators = 2` — the strict-2-voice
  slice — **deduped on (catalog, catalog_number, ordinal, movement_title)** (§7 trap:
  work-alone keying collapses a suite). Raw count **294**; after dedup the mine reports the exact
  n. Of these, **259 carry `tHarmony`** and **290 carry ≥100 notes**. The **barrable partition**
  (`analysis.io.barring.partition_barrable`) is applied and the loss is reported per §7 (116
  movements corpus-wide are unbarred by design); no bar-anchored figure is quoted over an
  unbarred movement.
- **Voice ROLE**: upper = the actuator stream with the higher per-movement **median** sounding
  MIDI; lower = the other. **NEVER `tActuator.ordinal`** (§7 trap: ordinal is anti-correlated with
  register in 94.6% of two-actuator movements). Divergence check (pre-committed): §1's centres used
  MEAN-pitch assignment; the mine reports the count of movements where median vs mean assignment
  DISAGREE (expected ≈ 0) — a non-zero count is a reported caveat, not a silent choice.
- **Per-bar sounding centre** (the space the 54.0/71.5 homes live in): per voice per bar, the
  **mean MIDI over the voice's note ONSETS in that bar** (onset-unweighted; **not**
  duration-weighted — `Duration` is NULL for 14.4% of notes and truncated on held polyphony, §7).
  A bar with no onset for a voice contributes no centre and is **not forward-filled**.
- **Bars/onsets** are movement-relative, derived through `analysis.io.canonical_grid` (the stored
  `Offset`/`bar` are read only via the harness, which recomputes from `onset_tick`; §7).
  `tHarmony.onset`/`span` share `Row.offset`'s movement-relative whole-note axis; `onset_tick` is
  file-absolute and never used for bar math.
- **Close window per movement** = `tools/research/mine_close_shape.py`'s prevailing-harmony rule
  (§2, #0283/2026-08-06): the terminal run of non-tonic-function bars before the final cadence
  bar; a bar's function is whichever holds the most span, span attributed to the bar it starts in,
  exact tie → tonic, zero-length run → no close. M1 (body-only) excludes it; M5 (gather) measures
  over it.
- **key**: `tCadence.key`/`local_key` ("F# minor"), never `vMovement.key` (a signature; §7).
- **Slices** are the analyse pipeline's genre cut. Vectors are emitted **per slice** (design §8 —
  pooling averages register identity away); the M1–M5 tables carry the **between/within-slice
  variance decomposition**. Real slice sizes over the strict-2-voice base (this mine's first
  finding): prelude ~34 · courante 21 · gigue 18 · allemande 16 · invention **15** ·
  menuet 13 · sarabande 12 · bourree 9 · gavotte 4 · fugue ~9. **Only prelude, courante, gigue,
  allemande clear `HULL_MIN_POPULATION = 16`; invention is under by one** (the named operator
  ruling, spec §3.1 / design §8 — `floor_exception` in the artefact); the smaller dance families
  are **external data debt**, mirroring the design's ensemble-corpus finding (§6.9). The
  committed-prefix paths (S2 prelude, S3–S4 invention) are the essential hull artefacts.

### 11.1 · M1 — homes · shape · apex · opening · sectional shift · gap · PRE-REGISTRATION

- **Population**: (a) home/gap sub-instrument — all barrable strict-2-voice movements
  (validated against §1's register-seat centres); (b) shape/apex sub-instrument — the pilot floor
  **≥16 bars AND ≥100 notes** (the n=247 shape pilot), so shape classes are stable.
- **Unit**: the movement (one frame-parameter vector, per voice role).
- **Cell**:
  - `home` = mean of per-bar sounding **centres** (mean MIDI/onsets) over the movement **body**;
    `home_sd` = their sd. Centre space is validated: over the barrable strict-2-voice population
    the body home means are lower **53.68** / upper **70.02** (§1's 54.0/71.5).
  - `shape` from the voice's per-bar **CEILING** series (the highest note the voice sounds in the
    bar — **not** the centre): *near-max set* = bars whose ceiling is within 1 st of the voice's
    piece maximum. first-attain fraction = first near-max bar / total; attain-count = |near-max
    set|; last-attain fraction = last near-max bar / total; `singleton` = attain-count == 1;
    `diameter` = bar span of the near-max set. **Classification (thresholds PRE-COMMITTED — the
    adversary's first target)**: `flat` if `apex_h < 2` st; else `late_singleton` if attain-count
    ≤ 2 AND first-attain ≥ 0.60; `early_corridor` if first-attain ≤ 0.35 AND attain-count ≥ 3;
    else `mid_crest`.
    — **CORRECTION recorded (validation caught it before filing):** the shape was first cut over
    the per-bar CENTRE, which smooths peaks away and gave first-attain median **0.39** /
    singleton **0.31** against the design's pilot 0.24 / 0.09. The design's pilot measures where
    the highest NOTE reaches ("where the single highest note falls" — §4.1), i.e. a **ceiling**,
    not a centre. Cut over the ceiling the instrument reproduces the pilot (first-attain **0.223**,
    last **0.839**, singleton **0.098**, attain≥3 **0.663**). Home/opening/gap/half stay
    centre-based (a centre); only shape/apex are ceiling-based. Recorded rather than replaced so
    the next reader does not re-cut it over the centre from §1's centre framing.
  - `apex_h` = voice **piece ceiling** − `home` centre; reported **conditioned on log(total
    bars)** (OLS slope + residual sd — extreme values grow with length).
  - **Mined twice**: whole-movement AND **body-only** (whole minus the close window). The delta =
    the gather-crest measurement (cadence flourishes otherwise pile position fractions near 1.0).
  - `opening` = (mean sounding centre over bars 1–2) − `home`. **FRESH mine** (the `features.json`
    opening-register column claim is verified FALSE; no proxy).
  - `half_delta` = (mean centre, 2nd half) − (mean centre, 1st half); `home_shift` gate |Δ| ≥ 3 st.
  - `gap_q` = per-bar (upper centre − lower centre) quantiles p10/p50/p90, per movement.
- **Test-matched-to-cell** (all pre-committed):
  - **T1 (validation, must pass or the home cell is wrong)**: the home-centre cell reproduces
    bass **54.0 ± 1.0** / treble **71.5 ± 1.0** on the §1 register-seat population.
  - **T2 (PASSES, ceiling cut)**: the shape-class distribution reproduces the n=247 pilot on the
    pilot population — median first-attain **0.223** (≈0.24), singleton **0.098** (≈0.09),
    ≥3-bar attainment **0.663** (≈0.68), last-attain **0.839** (≈0.85).
  - **T3**: between/within-slice **variance decomposition** (η² by one-way layout, works as the
    cluster unit — §7 non-independence) for home/apex/opening; the test that slices carry register
    identity.
  - **T4**: `half_delta` bimodality — fraction |Δ|≥3 st (pilot 27–33%) + **Hartigan dip test**
    before `home_shift` is licensed.

### 11.2 · M2 — entry displacement · PRE-REGISTRATION

- **Population**: the imitative slice (invention + fugue/fughetta/sinfonia-shaped, strict-2-voice).
  Entries = thematic subject/answer statements, detected by **thematic-match** (register-FREE:
  pitch-class-contour match to the movement's subject head), never by register.
- **Unit**: the entry event (each detected entry after the movement's first).
- **Cell**: displacement = |first note of the entry − the same voice's previous sounding note|;
  `breath` = an IOI gap ≥ threshold **(never `release_tick`-derived)**. Split by breath
  present/absent; stratified by cadence proximity (`tCadence`/`tHarmony`).
- **Test**: the entry detector is **hand-audited on a ~30-entry gold sample with a PRE-COMMITTED
  precision floor (≥ 0.90)** before the split is read; the tool ships the gold sample as an
  in-tool check. Output = the licensed curtain-up (breath-present) displacement distribution.

### 11.3 · M3 — bass-function line · PRE-REGISTRATION

- **Population**: strict-2-voice movements carrying `tHarmony` (the 259).
- **Unit**: the harmonic window (per bar AND per half-bar).
- **Cell**: the lowest sounding voice's chord member (**root / third / fifth**) at the window, by
  **context (sequence-interior vs arrival)**. Chord identity from `tHarmony` (`root_pc`,
  `quality`); the bass member is classified against **upper-voice pcs + run context — the bass
  never testifies for itself**. Arrival = piece-start / cadence (`tCadence`) / key-arrival
  (`tKeyArea`) / post-sequence landing. **Mandatory withheld/tied-rate column, split by context.**
- **Test**: hand-validated on known **6-3 chains** first; the withheld/tied-label rate is reported
  split by context (interpreter root-template ties are ejected exactly in sequence interiors —
  §8's context — which is where the bass-function question lives). Significance: root-share by
  context vs a within-movement label-shuffle null.

### 11.4 · M4 — seam-by-type · PRE-REGISTRATION

- **Population**: strict-2-voice barrable movements. Boundaries = detected span/phrase boundaries.
- **Unit**: the boundary, classified into ONE of the five events — continuation / entry /
  sequence-walk / exchange / into-cadence — using **register-FREE observables ONLY** (IOI/rest
  gaps, thematic-match onsets, material cross-similarity, cadence from `tHarmony`). *Circularity
  guard*: an exchange detected by altitude swap would confirm the taxonomy by definition (the A3
  root-motion-table failure).
- **Cell**: per boundary per voice register move (span-before exit − span-after entry). **Reach
  bounds p50/p95/p99 per event kind** = the ledger's reach bounds. Plus: sequence-walk opening
  displacement (intra-hand vs at-swap — replaces `DEVELOP_HOME_LIFT`'s authored ±12);
  within-voice consecutive-delta transition stats; cross-voice simultaneous-delta correlation at
  shared barlines; per-inter-event-stretch signed slope + reset size (declination).
- **Test** (all pre-committed):
  - Classifier **hand-audited on a ~50-boundary gold sample** before the tables are trusted.
  - **UNCLASSIFIED bin** rate + dumped examples are first-class output: **> a few % BLOCKS the S1
    event-enum freeze** and reopens the vocabulary (the `echo` candidate enters here or not at
    all).
  - **Shuffle-null over the type labels** (the significance control): per-type reach distributions
    must separate beyond the null, else the event model is unsupported.
  - Circularity guard verifiable by construction (the classifier reads no register).

### 11.5 · M5 — gather · PRE-REGISTRATION

- **Population**: strict-2-voice barrable movements with a **non-empty close window**.
- **Unit**: the movement's close window (mined per movement — **never fixed 2–6**).
- **Cell**: **BOTH columns** — per-voice register slope into the final cadence over the close
  window AND the **hinge event size** (the single gather step). Plus per-voice **final-bar register
  relative to home** (the S5 admission-target distribution). Walk shape conditioned on gap size.
- **Test**: report both columns; interpret per the design's gather-as-destination note (prefer the
  hinge — design §4.2). The final-bar-relative-to-home distribution IS the S5 retrieved-final
  admission target.

### 11.6 · Artefact + slice plan

Per-slice `data/mined/<slice>/register_frame.yaml` (spec §9.1): `corpus_stamp`, `slice`,
`population` (≥16 or the loader throws; optional `floor_exception` ruling ref for the under-floor
invention slice), per-movement `movements` (id, bars, `voices.{upper,lower}` = {home, home_sd,
shape, apex_h, apex_frac, opening, gather, half_delta}, `gap_q`), `seam_bounds` per event kind
(M4 p50/p95/p99), `dispersion` per frame field (blend-sd/corpus-sd, design §12 risk 3 — a
contracted axis switches to quantile draw at S1). Vector artefacts are emitted for the slices
clearing 16 (prelude essential for S2; allemande/courante/gigue for S8); the invention slice (15)
is emitted only under the operator's floor ruling, stamped `floor_exception`.

**OPEN operator decisions (surfaced at the S0 filing gate, not blocking the mine):** (1) the
invention-slice floor ruling (15 < 16 — explicit `floor_exception` vs augment with the §6.8
keyboard-mono population); (2) the owed-ears listen of `baseline-S0\` (the weave + #0331/#0333
recontours — Bob-approved, ears owed) plus the S6 revoicing ear-probe — its verdicts become the S2
predictions (design §9.1.9/§10). The E010 expected-faults ruling and the ear-budget confirmation
are S1 items.

### 11.7 · MEASURED — FIRST PASS, SUPERSEDED by §11.8 (the adversarial gate refuted it)

> **Do not use §11.7's numbers.** The three-adversary filing gate (2026-08-27) ruled this first
> pass **NOT FIT**: M3's bass-function prior was measured under the circularity M3 exists to
> exclude (the bass was classified against a `tHarmony` root the bass itself helped fix); and T1
> was annotated "validated" while the upper voice failed the ±1 st gate. §11.8 carries the
> re-measurement. §11.7 is kept, per this document's culture, so the next reader sees what the
> gate caught and does not re-derive it. The original first-pass block follows.

`tools/research/mine_register_frame.py --db corpus\canonical.db`, canonical.db stamp
`{decorate,load,pin,quantise,select}@2.0.0@2026-08-03`. Population: **294** strict-2-voice
preferred → 263 barrable (31 unbarred, reported) → 262 with both voices measurable. Pilot (M1
shape/apex): 246 movements ≥16 bars. **These figures are pre-freeze: the measured-once freeze
begins only after the three-adversary gate over instruments AND tables and the operator's filing
approval.**

**M1 — homes / shape / apex.** Home (body centre): upper mean **69.91** sd 4.64 · lower **53.66**
sd 4.19 (§1: 71.5 / 54.0 — validated; the ~1.6 st upper gap and the wider between-piece sd, 4.6
vs §1's 2.7, are the broad multi-genre population, tightened per slice below). Shape (ceiling
cut) upper: early_corridor **132** · mid_crest 88 · late_singleton 26 · flat 0; lower: mid_crest
117 · early_corridor 88 · late_singleton 41. The **modal upper shape is early_corridor** — the
ceiling asserted early and revisited, the design's re-scoped picture, NOT "once, late." Pilot
reproduction (T2, ✓): first-attain median 0.227, singleton 0.098, attain≥3 0.663, last 0.839
(design pilot 0.24 / 0.09 / 0.68 / 0.85). apex_h (ceiling − home) upper median 11.9 st.

**T3 — between/within-slice variance decomposition (η² over genres, works as cluster).** home_upper
**0.106** · home_lower **0.172** · apex_h_upper **0.218** · opening_upper 0.078. Register carries
**real but minority slice identity** — the same 0.15–0.23 band §4 found for the load-bearing
surface properties; the per-piece draw is the larger half, the slice the smaller. This licenses the
per-slice hull (§8): there IS 10–22% slice identity that pooling would average away. Per-genre
homes (n≥10): prelude 69.2/52.1 · gigue 69.1/53.0 · allemande 69.5/53.8 · menuet 69.7/53.2 ·
courante 69.0/52.5 · sarabande 68.7/51.5 · invention **71.8**/53.8 (highest treble) · canon
66.2/**56.2** (the tight canon band — distinctive) · bourrée 71.7/54.4.

**M2 — entry displacement** (imitative slice: texture=`imitative` ∨ form=`fugue`; 108 movements,
542 subject-head recurrences by register-free interval-string match). **breath-present (162):
displacement median 5 st, p90 12** · breath-absent (380): median 2 st, p90 10. Bob Q2 confirmed —
the breath licenses the larger curtain-up (5 vs 2 st). *Precision floor: the ~30-entry gold-sample
hand-audit is owed before the split is frozen (§11.2).*

**M3 — bass-function line** (259 movements with tHarmony; bass member vs the interpreter's chord
root; arrivals sharpened to the cadence-onset / piece-start / key-area window). arrival: **root
43.7%** · third 21.0 · fifth 23.6 · seventh 7.0 · other 4.7. interior: **root 35.9%** · third 25.0
· fifth 23.8 · seventh 8.7 · other 6.6. Non-circularity check: the chord root is recoverable from
the UPPER voice alone in **72.5%** of windows (the bass is not defining the chord it is classified
against). **Finding**: the root is the plurality bass member and clearly more common at arrivals
(+7.8 pp), but it carries only ~44% of the arrival bass and ~36% of the interior bass — third and
fifth carry ~48% throughout. This IS the re-voicing freedom §2/§4.3 says the engine lacks, and it
REFUTES an over-strict "root always at arrivals" reading (Bob Q5 — the half-bar root rule is
over-strict). A within-movement label-shuffle null over root-share by context is owed at filing.

**M4 — seam-by-type** (263 movements, barline seams, register-FREE classification). continuation
**86.4%** — |move| p50 2.6 / p95 8.7 / **p99 13.1**; entry 4.3% — p99 16.1; sequence_walk 2.6% —
p99 9.6; exchange 0.2% (n=26 — small, a caveat); into_cadence 6.6% — p99 13.6. **The design's
central M4 hypothesis is confirmed**: §1's POOLED barline p99 is 19; SEPARATED, continuation p99
is **13.1** and the big moves concentrate in entries (16.1) — the event types carry different
reach, so the ledger's continuation reach bound is ~13, not the pooled ~19. **UNCLASSIFIED**
(a continuation |move| ≥ 12 st — a move the vocabulary cannot motivate): **2.57%**, near the "a few
percent" freeze threshold; the dump clusters in a few movements (e.g. id 723) — the echo-candidate
question for Bob. *The ~50-boundary gold-sample hand-audit and the shuffle-null over type labels
are owed before the reach bounds are frozen; the sequence_walk/exchange detectors are literal and
under-detect (caveat on their bounds).*

**M5 — gather** (216 final-cadence movements; 76 carry a close window). Admission target (final
cadence bar centre − home): lower median **−5.69 st** · upper −3.18 — the octave-plus bass drop is
a signature (Bob Q4). Gather (over the close window): lower slope median **−2.17 st/bar** (a
descending lead-in), hinge median −3.56 st, to **−15.5 st** (the octave-plus hinge). 70% of
movements have no close run (§2 confirmed) — the gather walk is the ~30% with one.

**Dispersion (design §12 risk 3 — CONFIRMED).** The k=3, max-weight-0.5 hull blend contracts every
register axis to **~0.59–0.61×** the corpus sd (home 0.588/0.587, apex 0.586, opening 0.606). So
**all four frame axes are quantile-draw candidates** at S1 (else ~40% of the drawn register variety
is lost to centroid regression). One-line operator ruling owed at S1.

**Artefacts written**: `data/mined/preludes/register_frame.yaml` (34 movements ✓) and
`data/mined/inventions/register_frame.yaml` (15 — **UNDER FLOOR**, stamped `floor_exception:
PENDING-operator-ruling`; the invention ruling replaces PENDING or augments the population).

### 11.8 · MEASURED — after the adversarial gate (S0 re-measurement) — **FILED 2026-08-27**

The three-adversary gate (measurement red-team · trap/circularity · design-fidelity, then a
synthesis) ruled the first pass **NOT FIT** and returned 18 findings; the two criticals plus the
blocking artefact bugs and the unimplemented pre-registered tests were fixed, and the re-gate on
the fixed instruments returned **FIT WITH FIXES** (both criticals CLOSED-in-code) with two further
blockers now also fixed.

**FREEZE STATUS at this commit (operator filing approval 2026-08-27, "commit S0 now, provisional
M2/M4 is fine"):** the measured-once freeze (§3.1) begins now for the settled instruments — **M1
homes/shape, M3 (non-circular) bass-function, M5 gather, T3 slice-variance, dispersion** are
FROZEN. **M2 and M4 are FILED PROVISIONAL**: their tables and the M4 event-enum are not frozen —
M2's split awaits the ≥0.90 precision gold hand-audit; M4's per-type reach bounds await the
~50-boundary gold hand-audit; the M4 event-enum freeze awaits the scheduled Bob consult (the
type-separation weakness p=0.176 and the 5.36% UNCLASSIFIED both survive the proper harmonic-root
detector, so this is a real open question). Re-measuring a frozen instrument needs a new operator
ruling; a provisional one may be revised by its owed audit.

**M3 — bass-function line, RE-MEASURED without circularity (critical fix #1).** The chord root is
now called from the **upper voice over the window** (`interpret_chords.call_root`), never
`tHarmony.root_pc`; `tHarmony` is a cross-check only. Result over 23,365 windows:

| context | root | third | fifth | seventh | other (non-chord) | n |
|---|---|---|---|---|---|---|
| arrival | **30.4%** | 23.7 | 22.6 | 3.7 | 19.6 | 2,446 |
| interior | **19.0%** | 28.6 | 21.8 | 3.9 | 26.8 | 8,696 |

**52.3% of windows are WITHHELD** — the upper voice alone does not fix the harmony (the honest,
irreducible cost of a bass-independent measurement in a 2-voice texture; the prior is measured on
the 48% it can). Circularity **inflated the arrival-root share by ~9 pp** — on the SAME
non-withheld arrival windows the circular `tHarmony`-root reading gives 39.3% against the
non-circular 30.4% (the 43.7% first reported was over a larger, withheld-inclusive window set, so
that contrast conflated circularity with the withhold population; the clean like-for-like effect
is ~9 pp). The **arrival-root lift is +11.5 pp, within-movement shuffle-null p = 0.000** —
Bob's "roots at arrivals" survives non-circularly and movement-clustered. But the bass is
decisively a **re-voiced line**: even at arrivals only 30% root; in interiors 19% root, 29%
third, and **27% a non-chord tone** relative to the upper-implied harmony. This is the strongest
possible corpus support for §2/§4.3's re-voicing thesis and the firmest refutation of an
"always-root" rule (Bob Q5). Upper-derived root agrees with `tHarmony` in 76.7% of confident calls.

**T1 / homes — honestly reconciled (critical fix #2, #3).** Excluding the final cadence bar from
M1's home (matching M5) moved the treble only 69.91 → 70.01: **T1 FAILS on the upper voice**
(70.01 vs 71.5 ± 1), passes on the lower (53.80 vs 54.0). The cause is not error but **slice
dependence**: the treble home is prelude **69.2**, invention **71.8** (T3), so §1's single "71.5"
is invention-like and the pooled mean (70.0) sits between. **A one-number treble gate is
ill-posed**; the per-slice homes ARE the priors, and the hull is per-slice anyway. Recorded as a
FAILED single-number T1 with a slice-dependence resolution, not a passed gate. `role_disagrees`
(median vs mean assignment): **3/263** movements, now reported (fix #14). apex_h is emitted raw
with `apex_h_log_slope = 1.02` st/ln-bar in the artefact for S1 to de-trend (fix #7).

**M4 — seam-by-type, corrected (fixes #6/#9/#10/#5).** `entry` is now gated on the movement being
imitative (a prelude's figuration no longer masquerades as thematic entry — entry dropped 4.3% →
2.8%); the fifth key is `gather` (spec `REGISTER_EVENT_KINDS`, so the S1 loader loads it); the
UNCLASSIFIED gate is a Tukey outlier-fence on the continuation distribution, not a fixed threshold
sitting at continuation p99. Corpus-wide reach (|move| p50/p95/p99, n):

The sequence detector is the **harmonic-root-motion** instrument (operator-directed, replacing the
bracketing pair): a `sequence_walk` step requires the melodic cell to repeat at a transposition
AND the chord ROOT (`prevailing_root_by_bar`) to move by the SAME pitch-class interval — a real
sequence moves melody and harmony together, which tells it from figuration over static or
unrelated harmony (the melody-only detectors conflated these, bracketing 2.6%–15.3%). Corpus-wide
reach (|move| p50/p95/p99, n):

| event | count | p50 | p95 | p99 | n(moves) |
|---|---|---|---|---|---|
| continuation | 86.9% | 2.7 | 8.8 | 13.2 | 24,930 |
| entry | 2.8% | 3.3 | 11.4 | 14.9 | 833 |
| sequence_walk | **3.5%** | 2.0 | 7.0 | **10.2** | 1,031 |
| exchange | 0.2% | 2.7 | 7.3 | 7.5 | 52 (marginal) |
| gather | 6.6% | 3.3 | 10.2 | 13.6 | 1,938 |

The harmonic-root-motion sequence rate (**3.5%**, p99 10.2) sits between the melody-only brackets
and its reach is a defensible replacement for `DEVELOP_HOME_LIFT`'s authored ±12 (the walk is
instalments, not a leap). **Two findings SURVIVE the better detector — so they are the corpus, not
detector slack.** (1) **Type separation is weak in the tail**: entry/gather p99 exceeds
continuation p99 by only **0.5 st, shuffle-null p = 0.176 — not significant**. The first pass's
clean "the types separate" was partly the entry-contamination artifact; reach p99 is ~13–15 st
across every motivated type, differing in the BODY (p95: entry 11.4 vs continuation 8.8, sequence
7.0) far more than the tail. **So the ledger's per-type p99 bounds are weakly differentiated — an
input to the S1 event-enum decision, and a single continuation-class ~15 st tail bound may cover
them.** (2) **UNCLASSIFIED = 5.36%** of seams (continuation beyond the Tukey fence 9.8 st, counted
per-seam not per-voice-move after the re-gate unit fix) — still
above "a few percent" with the proper detector, so **the S1 event-enum freeze is NOT clear on this
evidence**: whether the residue is an `echo` event or residual slack is the Bob consult the design
routes here (§8, §12 opportunities). The M4 shuffle-null + gold-audit are implemented/emitted
(`--gold`); the frozen reach bounds still await the ~50-boundary hand-audit.

**Gate findings still OWED (not blocking a presentation, blocking the FREEZE):** the M2 ≥0.90
precision hand-audit + cadence-proximity stratification (#12); the M4 ~50-boundary hand-audit
(#4); a robustified lower-voice apex (a single crossing gives lower apex_h 28–31 st — #15); the
≥100-note shape floor (#16); T4's Hartigan dip for `home_shift` (#17). None change the two
critical reconciliations above.

**Operator rulings, 2026-08-27 (this session):**
1. **Invention floor — EXPLICIT FLOOR EXCEPTION.** The 15 two-part inventions (BWV 772–786) ARE
   the whole category; there is no 16th. `data/mined/inventions/register_frame.yaml` is stamped
   `floor_exception: operator-ruling-2026-08-27-invention-slice-is-the-15-two-part-inventions`;
   S1's loader accepts the under-floor population on that stamp.
2. **M4 — build the harmonic-root-motion detector now** (done above; sequence 3.5%). The
   type-separation weakness and the 5.84% UNCLASSIFIED survive it → the S1 event-enum freeze
   still needs the scheduled Bob consult (echo vs slack) + the ~50-boundary hand-audit.
3. **Baseline-S0 — rendered.** 29 pieces (24 prelude Bb + 5 invention C) to
   `d:\downloads\serenda\baseline-S0\` (flac + mid; `MANIFEST.md` records the 4 REFUSED). The
   operator's owed-ears verdicts here become the S2 predictions. (Standing note: WIP renders need
   only the mechanical `.mid` — the full REAPER flac is for final auditions.)
4. **Re-gate the fixed instruments** — DONE. Verdict **FIT WITH FIXES**; both criticals confirmed
   CLOSED in code (M3 root is upper-derived; T1 honestly FAILED-on-upper). Two blockers it found
   are fixed: the artefact's added keys (`apex_h_log_slope`/`work`/`n`/`trusted`) are now declared
   in spec §9.1 (doc-drift fixed same commit); the M4 UNCLASSIFIED% is unit-corrected to per-seam
   (5.36%, was a per-voice-move/seam mismatch labelled 5.84%). The ~9 pp M3 inflation figure and
   the like-for-like tHarmony cross-check are corrected above.

**S1 hand-off — three guards the re-gate surfaced (not S0 blockers, S1 must honour):**
- **The prelude hull is bimodal by body.** The lute preludes (BWV 995–999, upper home 59.6–62.3)
  pool with the harpsichord preludes (67.3–76.7) — a ~11 st valley in `home_upper`. The artefact
  stores each movement's own frame (honest), but `draw_homes` must **band-condition** (never draw
  `home_upper` from the pooled prelude quantiles) — the design §4.1/§6.9 keyboard-vs-consort band
  fix, here shown live inside one "slice".
- **`exchange` is a thin-tail bound** (n=52 voice-moves ≈ 26 seams; p95/p99 near-identical at
  7.33/7.53, `trusted:true` only because the floor counts moves). S1 should treat it as thin and
  use a robust default, not a hard 7.5 st exchange bound.
- **`apex_h_log_slope` is corpus-wide** (fit over all strict-2-voice ≥16-bar movements), stamped
  into each per-slice artefact by design (reach/length physics is slice-independent) — read it as
  a global de-trend, not a per-slice slope.
