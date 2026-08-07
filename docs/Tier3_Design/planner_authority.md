# Planner Authority — the design

**Status: the live design. Operator-ruled 2026-08-05.**

This replaces `harmonic_grammar_campaign.md` as the statement of *what to build*. That file
remains the measurement log and the record of what was tried; it is no longer read for direction.

Two companions, and neither is optional reading before building:

* `planner_authority_measurements.md` — every number this design draws on, by axis type-class,
  with its population and its confidence. Nothing here restates a figure; it points.
* `planner_authority_rejected.md` — what was measured and died, and what must not be re-proposed.

This document is the ARCHITECTURE only. Outstanding build items that survive the rejections are
listed in §9 with pointers, not specified here.

---

## 1 · The rulings

Five, all operator-ruled 2026-08-05, all binding.

**R1 — no arithmetic across disjoint units.** You may not derive one kind of musical quantity from
another. The units: *number of notes · time · metre · tempo · note density*. This outlaws
`bar_length / figure_note_count` (time ÷ count), `bar % 3` deciding a musical event (a count
deciding a time-position), `press_bar = 0.65 × total_bars` (a proportion of a total placing an
event), `period / 2.27`, and the interpolation of any musical quantity over `bar_index / total_bars`.

**R2 — the planner owns rhythm and harmony, totally, no exceptions.** It defines the note density
for each *actuator* at each *bar*. There is no such thing as a "relief bar". The renderer realises;
it does not decide.

**R3 — exordium, body, close.** The close is a LEAD-IN towards a cadence, usually a PAC. It
provides closure. It is not placed at a percentage of the piece: it comes after the journey is
complete. A **separate engine** writes it.

**R4 — where the corpus measures that Bach does X at frequency Y, the planner draws X at Y**, from
an RNG seeded off the piece seed. This replaces every modulus. Four qualifications, each grounded
in a measurement (§4).

**R5 — stay inside the hull of real Bach, never on a point of it.** One rate carries no identity; a
vector of a dozen parameters taken from one movement is that movement's fingerprint.

---

## 2 · Three engines, two seams

```
   PLANNER  ──────────────►  RENDERER
      │      (the plan)      (realises; RNG-free)
      │
      │ body ends: journey complete, ON the tonic chord of the home key
      ▼
   CLOSE ENGINE  ──────────►  RENDERER
      (reads the body's tail; APPENDS the lead-in and the cadence)
```

**The planner** writes the body until the harmonic journey is complete. From its point of view the
piece is finished and the last bar it emits is the final bar. It plans no **final** cadence — that is
the close engine's — and it reserves no bars for anything.

**Interior cadences: laws.md D017 governs, and it PERMITS them** (operator ruling 2026-08-05, settling
this text against the law). An earlier draft of this paragraph cited "the standing
no-interior-cadence ruling"; D017 superseded that. Interior cadences are inserted only where idiomatic
— chiefly to mark a modulation to a new key area — and every one stays **light: barely audible, not
breaking the flow**, never a heavy mid-piece halt and never drawing a strength-5 tell. Only the FINAL
cadence closes hard. A continuous genre gets none, which is what `continuous=True` already means. So
the planner's interior-arrival cadence plan and its `CADENCE_BUDGET_BARS_PER` budget stay exactly as
they are; it is only the final that moves out.

**The completion contract is stronger than "the journey is complete": the body ends ON the tonic
chord of the home key.** Ending *in* the tonic key is a key statement; the close engine needs a
chord statement. Landing rather than merely stopping costs the planner nothing, and it buys the
seam outright — the handover is then always tonic → something, so a retrogression across it is
impossible by construction and only voice-leading remains to check.

**The close engine** reads the body's tail — the closing notes of each voice, their registers, the
key — and APPENDS. It never rewrites a bar the body committed. (§5.)

**The renderer** receives a plan and realises it. It decides no rhythm and no harmony, and it
carries no RNG: A005 puts the draws in the planner, and `AriosoPlan` is the working precedent —
drawn once, stamped on every spec, executed deterministically.

**Piece length is an OUTPUT.** The planner reports how long the journey took; the close engine adds
its bars. Nothing carves a number decided up front. The shape already exists in the tree —
`grammar/program_fit.py` derives its total from summed skeleton spans, and
`composition_model/device_schedule_model` returns `sum(bars_of(dev) for dev in chain)` when no
length is requested. Length-as-outcome is supported; it is simply not the default.

---

## 3 · What the planner decides, and in what shape

Following `axes.md` §2, which already declares the four type-classes and calls the type-class "the
planner/executor seam". This design supplies the values that seam has always lacked: of 50 genre
files, `density`, `surface_rhythm`, `contour` and `gait` are declared in **zero**.

| class | resolved by the planner as | example here |
|---|---|---|
| **scalar** | one value, no draw | metre; the upper:lower ratio |
| **probability** | the piece's rate, drawn from the per-movement distribution; then per-bar coins against it | the density class (which voice leads) |
| **distribution** | a weighted vector, drawn once; then sampled per slot | surface-rhythm per metre |
| **curve** | a per-piece centre **and a process** — never a rate | density; the register seat |

**A curve is not a probability, and flattening one into a per-bar coin is the i.i.d. null the
corpus has already killed** (register: white noise predicts lag-1 −0.018 against a measured +0.439).
For a curve the planner draws the centre and walks the trajectory.

The per-bar, per-actuator plan follows two precedents already in the tree rather than a new
pattern: `AriosoPlan.bar_class` (one named class per whole-piece bar, planner-drawn, renderer-read)
and `GaitVariant.register_targets` (per bar, per voice, whole-piece indexed). The same indexing
convention applies.

**What must cross the planner→renderer seam and does not today.** `device_schedule_vm_route`
receives the whole `FormalPlan` and passes only `plan.harmonic_grid`; `planner.phrase_plan.Phrase`
is built and consumed only by the tracer. The musical facts the renderer needs are already in scope
at the site that currently computes `bar % 3` — `HarmonicSlot` carries `function`, `numeral`,
`local_key`, `is_dominant_prep`, read five lines earlier. The plan is not missing; it is being
discarded at one boundary.

---

## 4 · The draw

Once per piece, in the planner, from the piece seed.

**(a) Hierarchical.** Y is a random variable, not a constant. Draw the *piece's* rate from the
distribution of **per-movement** rates, then draw the bars at that rate. A single pooled rate
reproduces the corpus mean and no individual piece — the failure that killed row A4's flagship, and
the equal-bar class overdisperses at X²/df = 11.35 against the ~1 a shared rate would give.

**(b) Empirical quantiles, not a fitted curve.** A Beta or a copula is an authored model laid over
mined data, and for the measured class it is wrong at the zero end: p10 = 0.0000 means a tenth of
movements never do it, and a Beta assigns probability zero to zero.

**(c) Conditional on musical context.** An unconditioned coin is a formula with a random argument —
it puts a hand-switch mid-phrase at exactly the right rate and sounds arbitrary. **The RNG chooses
among musically-licensed options; it must never choose whether an option is musical.** The measured
conditionals are in the measurements doc §3; the headline is that **harmonic function is not one of
them** — P(class | T/PD/D) is refuted — while position relative to the close and the cadence is
strong.

**(d) Temporal structure is a separate mined parameter.** Y says how many; it says nothing about
arrangement. Switching every third bar and switching in two long stretches are the same Y. Each
mined X needs a run-length or autocorrelation figure alongside its rate, and the i.i.d. null must
be **tested**, not assumed.

**(e) The hull (R5).** Draw the piece's parameter *vector* as a **convex blend of k ≥ 3 randomly
chosen movements' vectors, with the maximum weight bounded**. Independent marginal draws lose the
coherence between parameters; a single movement's vector is a fingerprint. The bound on the weight
is what makes "inside the hull" mean away from the vertices — uniform simplex weights give an
expected maximum weight of ~0.61, which is a point on a face near a vertex.

**Each axis gets its own RNG stream**, derived as `seed + <axis salt>` (the pattern
`SEED_FORM_BARS_SALT` already uses). One shared stream means adding an axis later re-rolls every
existing draw and every seed composes differently.

**Plagiarism.** The existing gate (`tools/plagiarism_scan.py`, `checker/interval_ngram.py`) is a
*surface* check — consecutive (interval, duration-ratio) windows — and a parameter-copied piece
shares no window with its source. Its own calibration gives the rule to extend one layer up: it
fails a window only when it matches exactly ONE witness group, because a string recurring across
independent pieces is lingua franca. **A parameter value shared across the slice is generic; a
parameter vector traceable to one movement is a quote.** The risk scales inversely with slice size,
so the machinery is built on a large slice first.

---

## 5 · The close engine

**It appends. It never rewrites a body bar.** Reaching back into committed music to satisfy a
checker is how `reseat_cadence_seams` was going to be generalised, and the adversarial pass showed
that path can only silence D013 by making the music worse — its octave shift cannot change an
interval class, so the only available move is reversing a voice's direction.

**Its span is about four bars, in two parts**, and this reconciles two measurements that look
contradictory:

* **the lead-in**, roughly 2–3 bars, still tonic-function, where the texture gathers;
* **the cadence proper**, 1–2 bars drawn from the measured distribution, where the harmony finally
  leaves home.

The lead-in leads *in* to the cadence; it is not the cadence. Bach's harmonic close — the terminal
departure from home — has a median of **2 bars** and 42% of movements close in one; but the
textural taper begins 2–4 bars out, in music that is still harmonically at home. Both belong to the
close engine.

**Its length is a free per-piece draw.** Measured over 433 movements (the #0283 criterion): nothing
predicts it. Not total bars (ρ −0.044), not key areas (ρ +0.008), not density, not note count. **And it is not a
proportion** — though NOT because of the share correlation, which is an artefact of dividing by
the variable it is then correlated against (ρ = −0.859, inside its own shuffle null). The reason is
the independence above: a proportional reserve would scale something that does not scale. Longer
pieces have
proportionally shorter closes. Draw it from the distribution; condition it on nothing.

**The handover object** carries the body's closing notes per voice, each voice's register, the key,
and the piece's drawn rates. Not the whole piece — the tail. **It must include the actual notes**:
every `parallel_perfect` this engine emits sits at this seam, because the cadence is seated from
`arc_planner.register_target` and never from the body.

**What it applies**, on top of the piece's own drawn rates (measurements §3): the lower voice
suppressed through the lead-in, the upper taking over at the penultimate bar, and the two voices
interlocking at the final bar at more than twice the piece's own rate.

---

## 6 · What each layer may not do

**The renderer** may not decide how many notes a voice plays, what note values it uses, where its
attacks fall, which voice is busier, which chord tone is taken, or when the chord changes. It may
not hold RNG. It still owns everything realisation is: voice leading, spelling, playability, and
the choice of pitch within the planned constraints.

**The planner** may not compute a musical quantity from a proportion of the total, from a modulus
on the bar index, or by interpolating over `bar_index / total_bars`. Its own existing arithmetic is
the largest violation in the tree, not the renderer's.

**The close engine** may not modify a bar the body committed, and may not re-decide anything the
planner already decided.

---

## 7 · Enforcement

A rule nobody can check is a rule that decays. Two mechanisms, both falsifiable, both shipping with
the fixtures they must reject (E007).

**A lawcheck for R1.** A new law in `laws.md` and an AST rule in `workflow/tools/lawcheck/`
rejecting arithmetic that combines a duration with a count, a modulus on a bar/slot index used to
select a musical value, and a musical quantity scaled by a fraction of a total. Legitimate sites
declare themselves with a trailing `# lawcheck: <LAW> <reason>` comment, the convention L001
already uses. Its reject fixtures are named sites from the inventory; its must-pass fixtures are
the coordinate conversions and feasibility bounds the sweep deliberately skipped.

**A distribution test, not a mean test.** Compose N seeds, measure each piece's own rate, and
compare the *distribution* against the corpus — spread as well as centre. A scalar model passes a
mean test and fails this one, which is exactly why it is the check to write first.

---

## 8 · Build order

Each step is independently verifiable under `way_of_working.md` — predict, one confirming compose,
audition — and no step requires the next.

1. **The R1 lawcheck**, with its fixtures. It converts nothing; it stops the tree getting worse and
   it makes every later step measurable.
2. **Length as an output.** Remove the up-front length draw and let the total derive from the
   composed spans. This is the common root of eleven proportion sites and it has working precedent
   in the tree. Independent of the rhythm plan.
3. **The close engine**, appending. Depends on 2. Its numbers are all measured.
4. **The mined-rate draw machinery** — the artefact schema, the draw API, the hull blend and its
   check. Infrastructure; converts nothing on its own.
5. **The rhythm plan**, per bar, per actuator. Depends on 4 and on the missing measurements
   (measurements §5). This is the largest step and it is currently **blocked on evidence**, not on
   design.

**Step 1 can begin today** and needs nothing but its fixtures. **Steps 2, 3 and 4 each wait on a
mining run** (amended 2026-08-05, when the Tier4 spec priced them): step 2 on the per-genre bar-count
distribution that replaces the authored `GENRE_BARS_RANGE`
(`docs/Tier4_Specs/planner_authority_specs.md` §4.3b), step 3 on the corpus-wide close distribution
(§5.3), step 4 on a slice mined into `planner_axes.yaml` (§10.1). None of the three is blocked on
*evidence* — the corpus already holds all of it — only on the run. **Step 5 cannot begin**: its
evidence does not exist.

---

## 9 · Out of scope

Named so their absence is deliberate and their pointers are not lost.

* The 139-site illegal-formula inventory — `planner_authority_measurements.md` §6 has the summary;
  the full list is the workflow dump referenced there.
* The remaining campaign build items that survive the rejections: the register-constant split, the
  within-bar slot elements (§5.10 1–3), the 1-7-1 cantizans, the chromaticism gates. They are
  recorded in `harmonic_grammar_campaign.md`; none is contradicted by this design and none is
  specified by it.
* Anything about voice separation, phase 3, or learning structure from a corpus — see
  `planner_authority_rejected.md`.
