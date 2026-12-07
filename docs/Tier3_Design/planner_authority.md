# Planner Authority — the design

The planner owns decisions that shape several events or sections. The executor uses those decisions to write the music. The rulings below assign the input, output and checks of each layer. The companion records give the evidence and the routes set aside.

**Status: the live design. Operator-ruled 2026-08-05.**

This replaces `harmonic_grammar_campaign.md` as the statement of *what to build*. That file
remains the measurement log and the record of what was tried; it is no longer read for direction.

Two companions, and neither is optional reading before building:

* `planner_authority_measurements.md` — every number this design draws on, by axis type-class,
  with its population and its confidence. Nothing here restates a figure; it points.
* `planner_authority_rejected.md` — what was measured and died, and what must not be re-proposed.

This document is the ARCHITECTURE only. Outstanding build items that survive the rejections are
listed in §9 with pointers, not specified here.

**Live extensions (read alongside, do not restate here):**

* `docs/Tier3_Design/register_authority.md` (+ `docs/Tier4_Specs/register_authority_specs.md`) —
  the register-authority campaign: the register frame, the walk/support voice, the register
  script, the ladder gate. §13.7 GOVERNS (the register authority governs the WALK/support voice;
  the FIGURE keeps `figure_register_trajectory`). This is the live owner of the register layer;
  planner authority above owns rhythm and harmony.
* `docs/Tier3_Design/nvoice_readiness.md` — the 3–4-voice readiness charter (stages R0–R6). It
  starts from the register record's §6.8 and gates every future voice-multiplication step.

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

> **AS BUILT (#0527, 2026-09-28).** The contract belongs to the unbuilt lead-in engine and is DORMANT
> (`planner/body_length.py`). On the device-schedule path the body ends on the final prep's V/V then
> V, which the appended retrieved final resolves — or, on a gather ending, on the gather's V7 … I arc
> — and since #0527 the body walk PLANS those bars as fixed roots
> (`device_schedule_sounding_roots`) rather than planning a tonic close a later pass overwrote.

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
*(Corrected 2026-12-07: `src/grammar/` is gone (`program_fit.py` was cut with the ritornello Form,
2026-09-02). The device-schedule path stands: `DeviceScheduleModel.body_bars` sums `bars_of(dev)` over
the walk's BODY devices, floored at `MIN_BODY_BARS`, when no `--bars` is given
(`src/composition_model/device_schedule_model.py:160-175`; `planner/duration_target.schedule_length`),
and the close engine appends the final past it.)*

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

**Plagiarism.** The surface gate (`tools/plagiarism_scan.py`, `checker/interval_ngram.py`; retired
2026-09-15, it had no caller and could not run) was a
*surface* check — consecutive (interval, duration-ratio) windows — and a parameter-copied piece
shares no window with its source. Its own calibration gives the rule to extend one layer up: it
fails a window only when it matches exactly ONE witness group, because a string recurring across
independent pieces is lingua franca. **A parameter value shared across the slice is generic; a
parameter vector traceable to one movement is a quote.** The risk scales inversely with slice size,
so the machinery is built on a large slice first.

---

## 5 · The close engine

**Built (Stages 1–3, 2026-08-21 → 2026-09-01): `docs/Tier3_Design/unified_close.md`.** The close
engine as built appends a real N-voice retrieved Bach final past the declared body, at plan time,
for every genre (`close/close_append.py`); the lead-in / measured-departure engine this section
goes on to describe is the full design and is not built.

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
   check. Infrastructure; converts nothing on its own. *(2026-09-15: the per-slice artefact half is
   **REFUSED** — the `planner_axes` mine and file, the parser and loader, the drawn rates, the
   metre-conditioned blend and the curve walk; `planner_authority_rejected.md` §9. The hull blend,
   the RNG streams, the quote gate and the corpus stamp stay live: the quality draw, the register
   frame and the close length read them.)*
5. **The rhythm plan**, per bar, per actuator. Depends on 4 and on the missing measurements
   (measurements §5). This is the largest step and it is currently **blocked on evidence**, not on
   design. *(**REFUSED 2026-09-15**, with its bar-context multipliers; rejected §9.)*

**Step 1 can begin today** and needs nothing but its fixtures. **Steps 2, 3 and 4 each wait on a
mining run** (amended 2026-08-05, when the Tier4 spec priced them): step 2 on the per-genre bar-count
distribution that replaces the authored `GENRE_BARS_RANGE`
(`docs/Tier4_Specs/planner_authority_specs.md` §4.3b), step 3 on the corpus-wide close distribution
(§5.3), step 4 on a slice mined into `planner_axes.yaml` (§10.1) — refused 2026-09-15, so step 4
waits on nothing further. None of the three is blocked on *evidence* — the corpus already holds all
of it — only on the run. **Step 5 is refused** (2026-09-15): its evidence never existed and no mine
will be written for it.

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

---

## 10 · The CHROMATIC CEILING — the planner cannot name a note outside the key (SPEC, 2026-08-07)

**Status: SPEC. No code written.** Operator ruling 2026-08-07, after Bob found `prelude/C/1003`
NOT FIT with *"two accidentals in 755 notes ... a key it never leaves"*: *do P1 and go after the
chromatic ceiling.* P1a landed (`vm_implementation.md` §4a); this is the other half, and it belongs
here rather than in the VM task list because it is planner authority end to end.

The measurement is **done and must not be reopened** (standing ruling: *Bach is not predictable —
broad rules plus RNG; stop the measure / over-claim / re-measure cycle*). Everything numeric below
is cited from `harmonic_grammar_campaign.md` §5.12 and its chromaticism section.

### 10.1 The asymmetry, and the one line the ceiling really is

**Chord QUALITY is already drawn per piece from a mined table; chord ROOT is diatonic-only.** The
engine can put a diminished seventh on a diatonic root (`chord_quality.yaml` ships eight qualities
including `dom7`, `halfdim7`, `dim7`, drawn through `quality_source.quality_context`) and it cannot
put any chord at all on a flat sixth. **Bach's dominant chromatic gesture is precisely what the
representation forbids.**

The two `range(1, 8)` sites named in the ruling — `harmonic_grammar.py:147` and `:309` — are the
**generator**. They are not the ceiling. The ceiling is one line, and widening the ranges without
it changes nothing:

```
harmonic_planner_resolve.py:181
    root_pc = natural_scale_pcs(key=p.local_key)[p.root_degree - 1]
```

`_Proto.root_degree` is an `int` in 1..7 indexing the natural scale, so **the terminal expression of
a root is a lookup into seven pitch classes**. Beside it, `table[mode][p.root_degree]` reads the
numeral and function from a table with seven rows per mode. Those two lines are where a borrowed
root has to become expressible; the grammar's ranges are downstream consumers of that decision.

### 10.2 What the measurement says (cited, not re-measured)

| | value |
|---|---|
| chromatic notes, Bach preludes (actuators <= 4) | **7.45%** of notes, 6.99% duration-weighted |
| per-piece band | **3.5-11%**, centre ~7.4%; one band serves both modes |
| bars carrying >= 1 | **39%** (p10 22 / median 39 / p90 59) |
| **this engine, measured** | **1.53%** pooled; one seed had **0 of 828 notes over 69 bars** |
| **flat-side share of major-mode chromatic content** | **75.9%** |
| kinds, major local keys | lowered-7 **42.3%** / lowered-6 18.8% / raised-4 16.2% / lowered-3 14.8% / raised-1 8.0% |
| kinds, minor local keys | lowered-2 (Neapolitan) 36.8% / raised-3 32.3% / raised-4 30.9% |
| confirmed tonicisations | **~15%** of chromatic events (`tHarmony.function` files 4.9% under `tonicisation`) |

**The dominant gesture is MODAL MIXTURE, not the applied dominant.** The applied-dominant lifts were
measured against the wrong null; under a conditional null holding the current root fixed **three of
seven vanish**, and the four that survive are lowered-7 -> IV (1.88), minor raised-3 -> iv (2.02),
raised-4 -> V (1.57), raised-1 -> ii (1.43). Lowered-6, lowered-3 and minor lowered-2 carry **no**
applied lift and belong to the colour layer.

The per-piece band 3.5-11% is **the third instance of the house pattern** — with the relief rate
(`planner_authority_measurements.md` §10) and `chord_quality.yaml`'s `profiles` beside its
`marginal`. Per-piece draw over a measured range is settled practice here, not a choice to argue:
p90/p10 = 2.86, CV 0.45, and only 56% of real movements sit within +-33% of their own slice median,
so a checker testing a mean would be wrong about nearly half of all pieces.

### 10.3 THE FINDING THAT REFRAMES THE WORK — the flat side is not merely absent, it MISSPELLS

Read end to end, the alteration channel below the planner is **raise-only**, and a flat-side
borrowing does not fail loudly. It is silently filed as its sharp enharmonic and then, on exactly
the line where Bach puts it, cancelled.

1. **`HarmonicSlot` is already chromatic-capable and needs no change.** `root_pc: int` and
   `chord_pcs: frozenset[int]` are pitch classes, and the docstring says why: *"Chord content is
   chromatic pitch classes, not degrees, so consumers in any degree frame read the same harmony."*
   **The seam below the planner is not the problem** — a genuine scoping win.
2. **But the only alteration channel is `raised_natural_pcs`, and `raised_from_chord`
   (`theory/grid_harmony.py:48`) reads every non-diatonic pc as `(pc - 1) % 12` raised.** In C
   major: `bVI` = A-flat = pc 8 -> natural 7 = G, which IS diatonic, so **the assert passes and the
   A-flat is filed as "G raised"**. Likewise `bIII` -> "D raised", `bVII` -> "A raised". The guard
   that looks like a chromatic gate admits the whole flat side under the wrong name.
3. **The spellers then realise it as the sharp.** `grid_harmony_spelling.py`'s pass 1 (and, as
   written, `emission/spell.py:23` -- deleted 2026-09-15, it had no caller) add **+1** to any
   natural pc in that set, so the A-flat sounds and engraves as **G-sharp**.
4. **And a note that falls away by step loses the alteration altogether — a WRONG NOTE, not a
   wrong spelling.** `spell_line`'s pass-1 exception keeps the natural form when the line descends
   by a step or less. Its docstring gives the rationale *"a falling leading tone is no leading
   tone"*, but **the code tests no such thing**: it suppresses the raise for *any* pc in
   `raised_natural_pcs`. Correct for a leading tone; fatal here, because **lowered-7 (42.3%, the
   largest kind) and lowered-6 (18.8%) are descending gestures by nature.**

   Measured on the real function, in a slot intending B-flat and A-flat (so pcs 9 and 7 are what
   today's misfiling puts in `raised_natural_pcs`):

   | line in | out | |
   |---|---|---|
   | A, G (descending) | **A**, A-flat | the first note reverts — B-flat never happens |
   | G, F (descending) | **G**, F | the A-flat never happens |
   | G, A (ascending) | A-flat, B-flat | right pitch, wrong spelling |
   | A, C (leap up) | B-flat, C | right pitch, wrong spelling |

   So a descending chromatic line is **partly** deleted — every note that falls away by step
   reverts, while a note followed by a leap, an ascent or nothing keeps its alteration. *(Stated
   from measurement: "the descending line loses everything" is the natural reading and it is too
   strong.)*
5. **And the damage is COLLATERAL, because `raised_natural_pcs` is per-slot and per-PITCH-CLASS,
   not per-chord-tone.** Filing A-flat as "G raised" says *raise every G in this slot*. A passing G
   elsewhere in the bar — no part of the chord — becomes A-flat too.

**Four failures from one misfiling, and only one of them is enharmonic**: filed under a passing
assert, spelled as the sharp, reverted to the natural on descent, and applied to unrelated notes in
the slot.

**So "widen the root vocabulary" is not the change. Without a lowered channel, 75.9% of the content
this work exists to add would be misspelled, and the majority of that silently deleted on descent.**
That is the shape of the whole spec below, and it is why Q5 is not a footnote.

#### 10.3a A CHECKER THAT CANNOT FAIL — the third instance, so it is now a class

`raised_from_chord`'s assert reads as a chromatic gate and **admits the entire flat side under a
passing assert**, because a flat-side pc is always one semitone above *some* diatonic pc. It cannot
reject what it exists to reject. That is the third of its kind in this campaign:

| | the checker | what it actually checked |
|---|---|---|
| T5a, fork 4 | metric consonance | the soprano **against itself** — a bar consonant with itself |
| #0293's consumer half | `assert_run_realizes`, naming `RUN_MIN` | a **bar**, where it claimed a maximal **run** |
| here | `raised_from_chord`'s "diatonic or raised" assert | passes on every flat-side pc, filing it as its sharp enharmonic |

**All three reported green while checking nothing.** This is the active form of the rule recorded in
`vm_implementation.md` beside the sweep lessons — *a check that reports nothing is not evidence of
nothing* — and the diagnostic question is that one turned around: **what would have to be wrong for
this assert to fire, and can that state actually arise?** Where the answer is "it cannot", the
checker is decoration.

It is also why E007 is written as it is. Each of the three would have been caught by shipping **one
fixture it must reject** — and why the `>= 9 distinct pcs in EVERY 8-bar window` gate is refused in
§10.6 rather than built: that one is the same defect caught *before* construction, since its only
acceptably-rejecting threshold (7) does not reject a 7-pitch-class piece either.

#### 10.3b The repair is SMALLER than this section first claimed — a measured negative result

**Written after building it.** §10.3a and Q5 both implied the repaired function would *reject* an
undeclared `iv` in C. **It does not, it must not, and no version of it can.** The reject fixture was
written first, failed, and the failure was correct:

> **In every key, every chromatic pitch class sits one semitone above some diatonic pitch class.**

It was found by measurement over C, Am, G, Fm, F-sharp and E-flat minor — the rejection set is empty
in all six — but **it is provable, and the proof is what should be recorded**, because a measurement
invites re-measuring and a proof closes the question:

> The diatonic step pattern is **2,2,1,2,2,2,1** — five whole steps and two half steps over the
> octave. The five non-diatonic pcs are *precisely* the five whole-step gaps, and a gap sitting at
> `a + 1` is by definition one semitone above the diatonic `a`. **So no chromatic pc, in any
> diatonic key, in any mode, is ever not a semitone above a diatonic pc.** The rejection set is
> empty always, not merely usually.

And that is not a defect to fix, because **the ambiguity is irreducible**: pc 8 in C is "G raised"
and "A lowered" equally, while pc 8 in A minor is the leading tone of a perfectly ordinary dominant
that declares nothing. **A chord cannot be asked what its author meant.**

So the honest account of what landed: **the inference is gone, not the assert.** Raised is now a
documented DEFAULT for an undeclared non-diatonic pc, where the old code presented the same guess as
a validated fact — and the flat side has a way to say otherwise. The checks that *do* fail are real
but narrower: a `lowers` set declared in the wrong frame, and a pc declared both ways at once.

**The full repair is follow-on work and is named here so it is not lost:** every caller declares
BOTH sides, the function validates instead of inferring, and an undeclared alteration becomes
rejectable. It touches the forced-dominant and secondary-dominant branches, which is why folding it
into the channel would have made the channel unreviewable.

**Recorded at this length because the pattern is the campaign's most expensive one:** the class was
correctly identified, the repair was specified against it, **reviewed and endorsed** — and it would
have shipped a *second* checker that could not fail, this time wearing a claim of repair. That is
worse than the original, which at least made no such claim.

#### The practice this yields, cheap enough to be unconditional

> **A checker's rejection set must be shown NON-EMPTY before the checker is trusted. Write the
> fixture that must fail FIRST. If it will not fail, the guard is decorative.**

That is E007 doing exactly the job it exists for — here catching a defect that had already passed
review. **Three of this campaign's four checker-cannot-fail findings would have been caught at
construction by that one rule**, and the fourth (`>= 9 distinct pcs in EVERY 8-bar window`) was
caught by applying it before building. It costs one test, written in the order that makes it
diagnostic rather than confirmatory.

### 10.3c The QUALITY route — checked, and it is the cheap chromaticism, but not the free one

Three questions asked of the tree after the channel landed, because §10.1's framing (*"quality is
already drawn per piece; only the root is diatonic-only"*) turned out to describe a path no genre
takes.

**Q1 · Is the quality draw reachable on the live path? NO.** `quality=` is passed into
`plan_harmonic_grid` from exactly two sites, `composition_model/figuration.py:250,294` —
`FigurationModel`. **`device_schedule_model.py` contains the string `quality` zero times**, and
`data/genres/` declares four forms: `canon`, `device_schedule`, `imitative`, `periodic`. **No genre
declares `form: figuration`.** So on the live prelude path *neither* axis is available: the root is
diatonic-only **and** no quality is drawn at all.

That is the campaign's recurring shape once more — `expands` descriptive, `src/chromatic/` orphaned,
the VM's primitives dark, `src/surface/` unreachable, `melody_core` env-gated off. **#0290 mined 95
movements into `chord_quality.yaml`, promoted it, and the genre that composes today cannot reach
it.**

**Q2 · What happens with no context?** `_resolve` skips `_drawn_chord` entirely and the slot keeps
the authored table's plain diatonic triad. Every chord in a live piece is a diatonic triad.

**Q3 · Is routing it cheaper than the root ceiling? YES in representation, NO in cost — and it is
precisely what fires the misfiling.** A drawn quality on a *diatonic* root is already non-diatonic
content, needing no new degree encoding and no numeral. Measured in C major, with today's undeclared
filing beside it:

| drawn | pcs | non-diatonic | files today as | correct? |
|---|---|---|---|---|
| `minor` on I | 0,3,7 | E-flat | "D raised" | **NO** — a lowered 3rd |
| `dom7` on I | 0,4,7,10 | B-flat | "A raised" | **NO** — a lowered 7th |
| `minor` on IV (`iv`) | 0,5,8 | A-flat | "G raised" | **NO** — a lowered 6th |
| `dom7` on II (`V/V`) | 0,2,6,9 | F-sharp | "F raised" | **yes** — a genuine raised 4th |
| `major` on VI (`V/ii`) | 1,4,9 | C-sharp | "C raised" | **yes** — a genuine raised 1st |

**The sharp-side qualities file correctly by accident and the flat-side ones misfile** — which is the
75.9% / 24.1% split arriving at the code, and the sharpest possible confirmation that the channel had
to come first.

**What routing therefore costs.** It needs a PRODUCER of declared lowerings, and the discriminator is
already in hand: **the quality names the direction.** A `minor` triad's third is a lowered third, a
`dom7`'s seventh a lowered seventh, a secondary dominant's third a raised leading tone. Comparing
each chord tone against the diatonic pitch at its own position in the chord stack gives raised or
lowered without a guess.

**That producer IS §10.3b's deferred "declare both sides" work.** The convergence is the useful part:
the follow-on this document deferred as a tidy-up turns out to be the prerequisite for the cheapest
chromaticism available. It is not extra scope — **it is the same work, arriving from the direction
that pays for it.**

**Revised order:** channel *(done)* → **declare both sides + route the quality draw** → `iv` in major
falls out of that routing rather than being its own step → representation `(degree, alteration)` →
vocabulary and draw → placement. The root ceiling's expensive half moves later, and the first audible
chromaticism arrives off an already-mined, already-promoted table.

#### 10.3d The discriminator, and `dim7` — worked BEFORE the producer was written

The producer of declared alterations needs a rule. The candidate: *compare each chord tone against
the diatonic pitch at its own position in the tertian stack*. Worked over all eight qualities on all
seven diatonic roots in C major — 56 combinations — **`dim7` is the only quality that breaks it**:

```
dim7 on I in C   stack [0, 3, 6, 9]   offsets [0, -1, -1, -2]
dim7 on IV in C  stack [5, 8, 11, 2]  offsets [0, -1, -1, -2]
```

Its seventh is **doubly** flattened, and `alteration` in `{-1, 0}` cannot express that. Every other
quality-and-degree pair stays inside a single semitone (54 of 56).

**But the channel is keyed on NATURALS, not on stack positions, and under that reading the problem
disappears.** In both breaking cases the doubly-flattened seventh lands on a pitch class that is
already **diatonic** — A in C for `dim7` on I, D for `dim7` on IV — so `alterations_from_chord` skips
it at `if pc in scale: continue` and it needs no declaration at all. The chord files cleanly as two
single lowerings.

**So the producer is keyed on naturals, and the `{-1, 0}` model survives.** Recorded because the two
readings genuinely disagree here and only one fits what was built; a producer written against stack
positions would have hit an unpredicted assertion on the first `dim7` the draw produced.

**The known limitation, stated rather than discovered later:** that seventh is spelled as its
diatonic natural (A in C) where the notationally correct form is B-double-flat. Enharmonically right,
notationally wrong, and beyond a model whose alteration alphabet is one semitone. It is not a blocker
— `dim7` is 0.0002 of the mined marginal, the rarest quality in the table by three orders of
magnitude — and it is the kind of thing that should be found in a spec rather than in an engraving.

#### 10.3e Two scope corrections to the sections above

**"Irreducible" is scoped, and a reader will over-read it.** §10.3b says the raised/lowered ambiguity
is irreducible and *"a chord cannot be asked what its author meant"*. That is true **of `chord_pcs`
alone** — and it is precisely why the declaration must flow from the planner. It is **not** true given
`quality` and `root_degree`, which is exactly what §10.3d's discriminator exploits. **Irreducible from
the sounding pitch classes; resolvable from the drawn quality — which is why the producer belongs at
the draw and nowhere downstream.** The two statements are not in tension, but "irreducible" reads as
"impossible" and would stop the next reader building the thing that resolves it.

**The pattern worth naming, from §10.3c's result.** The "declare both sides" work was deferred here as
follow-on hygiene, and it turned out to be the **prerequisite for the cheapest feature available**.
That inverts the usual instinct:

> **Deferred hygiene is not low-value; it is unvalued until something needs to consume it.** The
> repair nobody would fund on its own arrives as a by-product of the feature that needs it.

Worth carrying beyond this document: the campaign has three deferred tidy-ups on its outstanding list
(items 1, 2 and 12), and the question to ask of each is not *"is it worth doing"* but *"what would
have to be built for it to become the cheap path"*.

### 10.3e The raise-only proxy had FOUR consumers, not one — measured 2026-08-07

§10.3 identified `raised_from_chord`'s `(pc - 1) % 12` reading as the flat side's misfiling. The
same inference, and the same always-true test, turned out to be written into three more places.
Each was safe while raises were the only channel, and each went wrong the moment a lowering
reached the notes.

| # | site | what it did | status |
|---|---|---|---|
| 1 | `theory/grid_harmony.raised_from_chord` (now `alterations_from_chord`, `src/theory/grid_harmony.py:74`) | files every flat borrowing as a raise | §10.3, known |
| 2 | `grid_harmony_spelling._revert_augmented_seconds` | **reverted lowerings**, via two proxies | FIXED |
| 3 | `checker/piece_checker_chromatic._pitch_is_licit` | no lowered warrant: every mixture note a fault | FIXED |
| 4 | `checker/piece_checker_chromatic._check_cross_relations` | compared a lowering against the wrong natural | FIXED |

**Site 2 carried TWO proxies, and the second is the one that hid it.** `out != midis` proxied "was
RAISED" and catches lowerings; **`gap == 3 semitones` proxied "is an augmented second", and a MINOR
THIRD is also three semitones.** Proxy 2 was safe only because proxy 1 constrained it — a raised
note three semitones from a natural one, in a diatonic line, genuinely is the raised-7th case.
Measured on prelude/C/1000: G-B♭ and C-E♭, both ordinary minor thirds, both reverted.

**Site 4 emitted a WRONG fault, not a missing one** — B♭ against A was reported as a false relation
(*"raised pitch 70 against its natural 69"*) while the real clash with B natural went unreported.

**THE MEASUREMENT THAT MATTERS, and it corrects a claim in §11.7.** The flat side was NOT confined
to the support voice awaiting the seventh's arrival. Repairing site 2 alone moved **7 notes of
prelude/C/1000, 4 of them in the FIGURE**, and cleared five `chord_not_stated` faults. So declared
lowerings have been silently discarded in the main voice ever since the channel went live —
a live defect that predates the rotation unit entirely.

> **`distinct_pcs` is unmoved at 11 — the same pitch-class set before and after — so §11.7's "first
> real chromaticism, inside Bach's band" stands as a COUNT, while the CONTENT behind it was thinner
> than recorded.**

That is §11.3's oracle table working as designed rather than failing: entry 2 is documented to see
*whether the piece leaves its key*, and not *whether the chromaticism it counts is the one that was
planned*. **Read the caveat before the number.** A measure can sit inside Bach's band while the
notes underneath it are not the notes the planner asked for, and no count in that table can tell.

**The deleted branch.** `_check_chromatic_warrant` carried a second message for a pitch *"neither
diatonic nor a raised diatonic"*, and `_check_cross_relations` skipped the same case. **That set is
empty** — the diatonic step pattern 2,2,1,2,2,2,1 puts every chromatic pc a semitone above a
diatonic one, in every key and mode; the identical proof §10.3b records for `raised_from_chord`'s
rejection set. No fixture can reject a branch nothing reaches, so
`checker_mixture_is_a_warrant_test.check_NO_chromatic_pc_is_unreachable_from_a_natural` **pins the
emptiness** instead, and the branch is gone rather than left looking like a guard.
*(2026-12-07: that test went with the lowered channel at `8706b0f9`, 2026-09-14; the emptiness is now
recorded at the fault builder, `src/checker/piece_checker_chromatic.py`, `_unwarranted`.)*

### 10.4 The six questions, answered

**Q1 · Representation.** `degree: int` in 1..7 admits no alteration. **Checked, and the numeral
vocabulary does NOT already express `bVI`:** `definitions.md` § *Roman Numerals* lists exactly
`I..VII` / `i..vii` — uppercase for major quality, lowercase for minor — and no accidental prefix.
So the hopeful reading fails and this **needs a Tier-1 ruling** (§10.7).

Recommended shape, and it is the smallest: **carry the root as `(degree, alteration)` with
`alteration` in `{-1, 0}`** — not a bare pitch class, and not a numeral string.

- A pitch class discards the *degree identity* that the grammar's motion classes and the function
  table are both stated over; both would have to be re-derived.
- A numeral string makes the planner's internal state a *label*, and `numeral` is an output field
  (D017: nothing is stamped on the surface that the plan did not decide). The numeral stays
  **derived**, at `_resolve`, where it already is.
- `alteration` is deliberately not `{-1, 0, +1}`: raised roots reach the grid today through
  `secondary_target` and the forced-dominant branch, which is a different mechanism with its own
  warrant. **Adding the flat side is this work; unifying the two is not** (§10.6).

Then `root_pc = (natural_scale_pcs(key)[degree - 1] + alteration) % 12` — one line, at the site that
is the ceiling.

**Q2 · Vocabulary.** In major local keys the flat-side roots are **`bVII`, `bVI`, `bIII`**. Note the
mapping from the measured *kinds* is not one-to-one: a lowered-7 *pitch* most often arrives as the
third of `bIII` or the root of `bVII`, and lowered-6 as the root of `bVI` or the third of `iv`.
**`iv` in major (the minor subdominant) is the cheapest of all — a QUALITY change on a diatonic
root, needing no representation work whatever.** In minor local keys the vocabulary is `bII`, the
Neapolitan (36.8%).

**The 24.1% remainder is the sharp side** — raised-4 (16.2%) and raised-1 (8.0%) — which is
tonicisation and is already reachable through `secondary_target`. **Explicitly out of scope**
(§10.6). Scoping the first build to `{bVII, bVI, bIII}` plus `iv`-in-major reaches 75.9% of the
measured content off one representational change.

**Q3 · Motion classes — cheaper than expected, with one honest caveat.**
`motion_class(semitones=)` is computed on a **folded semitone interval**
(`_by_class`: `_fold(pcs[nxt-1] - pcs[degree-1])`), and the transition table is keyed by **class**
(`same`/`step`/`third`/`fifth`/`tritone`), never by degree. **So a borrowed root needs no new table
row and no new class**: I -> bVI is 8 semitones, folded -4, a `third`; I -> bVII is a `step`;
I -> bIII a `third`.

The caveat, stated rather than buried: **those transition probabilities were measured over diatonic
motion.** Using them unchanged for borrowed roots asserts that root-motion fabric is
alteration-independent. That is a defensible default and it is *not* measured — it goes into the
build as a recorded assumption, not as a finding. It is also the one place where reopening a
measurement could later be justified, which is why it is named here rather than left silent.

`_by_class`'s `avoid` parameter is the natural insertion point: the candidate set is already
filtered per bar, so a borrowed candidate is an *addition* to that set rather than a new mechanism.

**Q4 · The draw.** Per piece, from **3.5-11%**, following `quality_source.quality_context`'s shape
exactly — drawn once, at one site, so a piece acquires its colour in one place, off the seeded
planner stream (A005), never in the executor. In §3's type-class table it is a **probability** (a
piece rate, then per-bar coins), **not a curve** — but its *placement* is shaped (§10.5), and the
two must not be collapsed into one mechanism.

Where it lives: beside the quality draw, since both are "this piece's harmonic colour" and a genre
drawing one should draw the other. Who reads it: `plan_phrased_progression`, already the one walker
(A002) and already carrying the phrase position §10.5 needs.

**Q5 · Spelling.** See §10.3 — this is the load-bearing half, not a detail.

- **A lowered channel is required.** `HarmonicSlot` needs a `lowered_natural_pcs` counterpart, and
  `raised_from_chord` must stop *inferring* which way a flat-side pc reads. **BUILT 2026-08-07 as
  `alterations_from_chord`; see §10.3b for what that did and did not achieve** -- the fixture
  originally specified here ("a `bVI` chord in C must be REJECTED as G raised") is impossible and
  the reason is measured.
- **The spellers take a symmetric -1 pass**, and `spell_line`'s descending exception must **not**
  apply to it: that exception's rationale (*"a falling leading tone is no leading tone"*) is about
  leading tones, and a lowered submediant falling to the fifth is the gesture, not the failure of
  one.
- **Code stays ASCII** (L026, `definitions.md` §9). The planner and the slot carry `alteration = -1`
  and pitch classes; the flat glyph is an *engraving* decision built from its code point at the
  output edge. The internal sharp default is not violated, because nothing internal spells anything
  — and this is exactly the case §9 exists for: the borrowing is *lowered*, so it engraves flat.
- `local_key` is the frame every alteration is read against (#0179, *"guess is illegal"*), and
  **outstanding item 12 bites here**: `local_key` is stamped at each renderer's own TAIL, so a
  lowered pc crossing a path that forgot the stamp is spelled against the wrong key. Two occurrences
  are already recorded; this work would be the third consumer, which is the trigger item 12 itself
  names for fixing it properly. **Do NOT fix it inside this work** — a mid-flight side-fix is
  whack-a-mole and item 12 spans renderers this spec does not touch. What this spec records is that
  **the ceiling promotes item 12 from carried to DUE**, so whoever schedules the two knows the
  order: item 12 lands first, or the lowered channel inherits a stamp that is already unreliable.

**Q6 · What this does NOT address** — §10.6.

### 10.5 Placement — measured, and it is not a flat rate

The rate says how much; these say where, and shipping the rate alone would scatter it:

- **Keep the OPENING diatonic** — decile-1 lift **0.52**, per-movement median 0.16, 85% of movements
  below 1.0. **The strongest effect in the data.**
- **Suppress on the downbeat** (0.85 against 1.02 offbeat).
- **Raise 2-5 bars before the close** (1.33-1.41), then **collapse in the final bar** (0.45).
- **Flat through the piece otherwise.**
- **Resolve chromatic notes by step** (stepwise-out lift 1.13; 1.18 on the trustworthy 2-actuator
  movements).

`plan_phrased_progression` already knows `bar_in_phrase`, `free` and `phrase.close`, so every one of
these is expressible where the walk already stands — no new position plumbing.

**And per P1a's lesson, the placement must be a drawn schedule shaped by these lifts, never a
modulus on the bar index.** `_RELIEF_PERIOD` and the even-bar anchor reversal are two position-driven
constants this subsystem has already had to delete for masking rather than fixing.

### 10.6 What the goal requires that this does not address (CLAUDE.md § *Designing*)

- **It does not fix Bob's complaint 1.** *"One figure, ninety-six times"* is the CELL, drawn once per
  piece at `device_schedule_model.py:182`. Harmonic colour may reduce the *perceived* monotony — BWV
  846 is one figure for 35 bars and is not inert, which is the whole argument for this work — but
  the cell is untouched. **Complaint 3 is what this addresses.**
- **It does not touch P3**, `span_bars: {D.trade: 32}` taking 74% of a 43-bar piece. Parked; needs
  its own ruling and measurement.
- **It does not unify the sharp side.** Raised roots keep reaching the grid through
  `secondary_target` and the forced-dominant branch. Two mechanisms for one musical fact is an A007
  smell and should be recorded as one — but unifying them while adding the flat side would make both
  changes unreviewable.
- **It does not ship the gate.** The measured piece-level gate is **>= 10 distinct pitch classes for
  a movement of >= 32 bars** (rejects 3.0% of corpus movements in band; the length conditioning is
  not optional). **Do NOT ship the recorded `>= 9 distinct pcs in EVERY 8-bar window`: it rejects
  60.9% of real Bach**, and the minimum-over-windows shape cannot be rescued at any threshold. The
  gate is cheap and should follow immediately, but it measures the result and is not part of it.
  **SHIPPED 2026-08-26** as `checker/piece_checker_pitch_field.check_pitch_field`
  (`monotone_pitch_field`), the whole-movement form only. Tier: a WARNING, not an error -- a rule
  that rejects 3% of real Bach cannot sit in the error tier (reserved for what Bach never does), so
  it informs the audition/Bob step and steers the generators like `bar_shape_repeat`. Promote it to
  a hard gate only on an operator ruling. First live catch: `prelude_Eb_23` (32 bars, 9 pcs).
- **It says nothing about the mine.** These are authored constants with measured provenance, exactly
  as §4 describes. No artefact and no mining run is involved, and none should be invented for it.

### 10.7 The ruling — TAKEN 2026-08-07: BOTH ADMITTED

**May the roman-numeral vocabulary carry a flat-side accidental — `bIII`, `bVI`, `bVII`, `bII`?**

`definitions.md` § *Roman Numerals* admits only `I..VII` / `i..vii`. Extending it is a Tier-1 change
(`definitions.md` and `grammar.md`'s ROMAN token in the same commit, per the doc-drift rule).

Two things make this narrower than it looks. The 2026-08-07 ruling already made roman numerals a
first-class encoding, so this extends a live vocabulary rather than reopening a settled question.
And **Tier 1 is already behind the code**: `HarmonicSlot.numeral`'s own docstring documents
`"V/V" = secondary dominant`, and `device_schedule_texture.py:45` tests for that exact string — a
slash numeral § *Roman Numerals* does not admit either. **The vocabulary has already outgrown its
definition once, silently.** The ruling should settle both, and the honest framing is that this work
forces into the open a drift that already exists.

**RULED 2026-08-07 — both admitted.** `definitions.md` § *Roman Numerals* now carries the flat
prefix (`bII`, `bIII`, `bVI`, `bVII`) and the applied slash form (`V/V`, `V/vi`, `vii/V`). A
**sharp prefix is deliberately NOT admitted**: a raised root is tonicisation and is written with
the slash, so one musical fact keeps one encoding (A007). `grammar.md` needed no production edit —
its own overview binds it, *"terminal symbols must match definitions.md exactly"*, and `ROMAN` has
no separate production. `vocabulary.md` was checked and defines no numeral term, so there was no
terminology disagreement to reconcile.

**What the ruling does NOT do: legalising `V/V` does not give it a producer.** Outstanding item 13
stands unchanged — Chaz found no producer for that numeral under a degree-only progression
(`device_schedule_texture.py:45` upgrades a span when a grid slot's numeral is `"V/V"`; medium
confidence dead code, deliberately not asserted). **The numeral is now legal AND still unproduced,
and those are two different facts.** A reader who takes the ruling as evidence the string is
reachable will re-derive item 13 from scratch.

### 10.8 Where it sits in §8's build order

Independent of steps 1-5 and blocked by none of them: it needs no mining run, no artefact schema and
no rhythm plan. It depends only on the Tier-1 ruling in §10.7.

**Ordered by cost against audible benefit, which is NOT the order the narrative suggests:**

| # | step | cost | buys |
|---|---|---|---|
| 0 | ~~**`iv` in major** first~~ **— WITHDRAWN, see below** | | |
| 1 | **outstanding item 12** — one `local_key` stamp, not one per renderer tail | its own tidy | stops step 3 inheriting an unreliable frame |
| 2 | **the Tier-1 ruling** (§10.7) — **TAKEN 2026-08-07, both admitted** | operator's | unblocks 4 |
| 3 | **the lowered channel + its reject fixture** (§10.3 / Q5) | the largest and least obvious piece | **gates every route to chromatic content, including the ones needing no representation at all** |
| **3a** | **`iv` in major** — the minor subdominant, a QUALITY change on a diatonic root | none, once 3 exists | real modal mixture, audible; lowered-6 is 18.8% of the measured content |
| 4 | **the representation** (Q1) — `(degree, alteration)`, and the one line at `:181` | small once 3 exists | `bVII` / `bVI` / `bIII` / `bII` become nameable |
| 5 | **vocabulary + draw** (Q2 / Q4) | small | the 3.5-11% per-piece rate |
| 6 | **placement** (§10.5) | small; every position is already in scope | the shape, without which the rate scatters |
| 7 | **the gate** — `>= 10 distinct pcs at >= 32 bars` | cheap | measures the result; not part of it |

> **CORRECTION 2026-09-14 — STEP 3 WAS BUILT AND THEN DELETED, ITS GATING CLAIM DID NOT SURVIVE IT,
> AND 3a DID NOT FOLLOW.** Row by row, what is true now:
>
> * **Step 3, the lowered channel** — built at `b3b1f2f4`, **removed entire at `8706b0f9`** (#0360,
>   the operator's sharp-only ruling). Internal spelling has no flat side, so there is nothing for a
>   second channel to say: `alterations_from_chord` returns ONE set
>   (`src/theory/grid_harmony.py:52-55`) and `raised_natural_pcs` is the only alteration channel
>   (`src/common/domain_harmony.py:28-34`). **Do not rebuild it.** The reject fixture this row asks
>   for was already proved impossible (§10.3b, §11.4 item 1).
> * **Step 3a, `iv` in major — NOT built, and no longer reachable through the draw.** The quality
>   route landed at `420af09c`, but the palette was narrowed to `locally_complete_qualities` at
>   `0c4d6f20`, and MAJOR unions a single scale form (`src/theory/locally_complete.py:21`), so
>   `minor` on degree 4 of a major key is hard-vetoed (`src/planner/quality_draw.py:176-177`). A
>   borrowed `iv` is a PREPARED mixture carrying a neighbour dependency, which `quality_layering.md`
>   §§3-4 place with the PLANNER, not with the neighbour-blind draw. **Its cost line "none, once 3
>   exists" is wrong in both halves** — 3 does not exist, and 3a is planner work, not draw work.
> * **Steps 4-7 stand unbuilt and unchanged, and step 4 is now the head of this list.**
>   `root_degree` is still 1..7 with `root_pc = natural_scale_pcs(key=...)[root_degree - 1]`
>   (`src/planner/harmonic_planner_resolve.py:204, 210`), so `bVII` / `bVI` / `bIII` / `bII` are
>   still unnameable. The engine's one chromatic root is `_drawn_chord`'s +1-semitone reseat of a
>   quality that is locally complete only through a RAISED scale form
>   (`src/planner/harmonic_planner_resolve.py:170-174`, #0360 part 2) — three combinations in minor,
>   a spelling fix, not a representation.
> * **Step 1 (outstanding item 12, the one `local_key` stamp) is untouched**, and its rationale
>   survives the deletion unchanged: the frame it protects is now the RAISED one.
>
> *(Line numbers above are as of 2026-09-14; at 2026-12-07 the same code sits at
> `src/theory/grid_harmony.py:74` (`alterations_from_chord`), `src/common/domain_harmony.py:32-38`,
> `src/theory/locally_complete.py:21` (`_MAJOR_FORMS`), `src/planner/quality_draw.py:186-187` (the
> palette veto), `src/planner/harmonic_planner_resolve.py:219, 225` (the diatonic root) and `:185-188`
> (`_drawn_chord`'s +1 reseat). The facts are unchanged.)*

**The withdrawn step 0, kept because the error is more useful than the claim was.** This table first
put `iv` in major *before* the lowered channel, reasoning that its flat sixth *"arrives as a chord
tone, not a root"*, so no channel was needed. **The premise is true and the conclusion does not
follow**: `raised_from_chord` operates on **every chord pc**, root or not. Measured — `iv` in C is
`[0, 5, 8]`, and the A-flat is filed as "G raised", so it engraves G-sharp and reverts to a plain G
wherever a line descends into it. Building it first would have produced a surface that is right
except on descending approaches — **intermittently wrong, the hardest kind to hear and the hardest
to attribute** — at the first audition of chromaticism this engine has ever had.

**What survives, and it is still a real scoping win:** `iv` in major needs **no representation
work** (its root is diatonic) and **no Tier-1 numeral** (`iv` was always admitted). It is the
cheapest chromaticism available — *after* the channel, not instead of it, and it is step **3a**
below.

**The general form, this being its second instance in two reports** — the first was §4a's `expands`
framing, where a value being *descriptive* was read as a mechanism it could not reach:

> **A value's provenance does not determine which code paths touch it. The consumer does.**

It belongs beside `vm_implementation.md`'s sweep rule: both say check the consumer rather than
reason from where a value came from.

Steps 3 and 4 are in that order because the lowered channel is what makes the representation
*audible*: a representation change landing first would look correct, pass its tests, and produce
nothing a listener could hear — which is the T9a lesson (*a change that moves no notes today can
still be the thing that lets tomorrow's change move any*) run in reverse, and worth stating because
the reverse case is the one that wastes an audition.

### 10.9 Checked and REJECTED as a route: `src/chromatic/`

A full package — `arc`, `grammar`, `geometry`, `selector`, `compose`, `panel_render`, with its own
data and tests. **Nothing in production imports it; only its own tests do.** Its design doc
`chromatic_planner.md` is status **PROPOSAL, not normative**, and it was written for the M4
sectional/fantasia model — `sectional` was deleted at T1 and `fantasia` left `legality.yaml` in the
same commit.

**Its target genre was culled out from under it, exactly as the VM's was before T0.** It is
therefore a step-9 question alongside `src/surface/` and `src/grammar/`, **not a wiring target for
this work**. Recorded here so nobody spends a day discovering it independently. Read it for
vocabulary if useful; do not plan to call it.

---

## 11 · HANDOFF — what the next session needs, and what it must not re-derive

Written at the clean seam after the channel, the quality-route analysis and the oracle
(`b3b1f2f4`, `432f2e63`, `6ab78bb0`), and extended through the quality route (`420af09c`).
Everything above is analysis; this is the working brief.

**How to orient, and why there is no commit count anywhere in this section.** The branch is `s/vm`,
based on **`c3e39c90`**; its tip is whatever `git log -1` reports. **A count is deliberately not
recorded** — it is stale the moment anyone commits, it is the volatile ordinal this project's own
rule forbids citing, and it was miscounted three times in the session that wrote this brief, always
by estimating instead of measuring. A base and a SHA stay true; a count is right only on the day it
is written, which is the day nobody needs it. **If a number and the tree disagree, the tree is
right** — and a brief wrong about something checkable is trusted less on everything that is not.

**THE RULE COVERS ANY RUNNING COUNT IN THIS SPEC, not just commit counts** (extended 2026-08-08,
after it caught the supervisor and the implementor in turn). §11.8's generator table was written
1, 2, 3, **5** — no generator 4 — and two test docstrings had already copied the wrong ordinal out
of this document and into the code, which is how far an ordinal travels once written down.

**The mechanism, which is what to recognise rather than a general caution about numbers: TWO
PARALLEL SERIES IN ONE DOCUMENT, COUNTED ACROSS.** §10.3e enumerates four *cannot-fail checkers*;
§11.8 enumerates four *false-green generators*. They are different sets that happen to share a
size, they are discussed in the same breath, and the ordinal was read from the wrong one — by the
supervisor first, then propagated by the implementor who took it.

**And a GAP is worse than a wrong count.** A wrong number is corrected on contact; a gap at 4 reads
as a DELETED entry, so the next reader hunts for what was removed, finds nothing, and stops trusting
the entries that are there. **Where two enumerations share a document, an ordinal must name its
series** — "generator 4", never "the fourth".

### 11.1 The state, in one paragraph

> **CORRECTION 2026-09-14 — THE PARAGRAPH BELOW IS A DATED SNAPSHOT (2026-08-08). BOTH OF ITS
> FACTS HAVE MOVED, ONE OF THEM BY DELETION. §11.7 ONWARDS IS THE LIVE RECORD.**
>
> **The lowered alteration channel is GONE. Do not build on it, and do not re-add it.** Built at
> `b3b1f2f4` (2026-08-07), **removed entire at `8706b0f9`** (2026-09-14) under the operator's
> sharp-only ruling — finding #0360, `## Resolution` part 1. What went with it:
> `HarmonicSlot.lowered_natural_pcs` and its `__post_init__` guard, `alterations_from_chord`'s
> `lowers` parameter and lowering branch, `declared_alterations` entirely, `spell_line` pass 3, and
> the checker's flat licence in `piece_checker_chromatic._natural_form`. What stands now:
> `alterations_from_chord(chord_pcs, local_key) -> frozenset[int]`, ONE set
> (`src/theory/grid_harmony.py:52-55`); `raised_natural_pcs` documented as *the only alteration
> channel* (`src/common/domain_harmony.py:28-34`); one reader covering every branch
> (`src/planner/harmonic_planner_resolve.py:252-262`); no third, lowering pass in the speller
> (`src/theory/grid_harmony_spelling.py:60-64`); no flat branch in the checker
> (`src/checker/piece_checker_chromatic.py:67-95`). **The defect that killed it:** a G-minor slot
> declared pc 6 a "lowered G" while `pitch_name` — an unconditional sharp table — named it F-sharp,
> and the chromatic checker licensed the unwarranted note through the flat reading. **Modal mixture
> is unaffected in PITCH** — a lowered-7 in C is pc 10, which the sharp-only reading states as a
> raised A. Only the label changed.
>
> **"Inert" is equally out of date: the quality route landed at `420af09c`** (2026-08-07).
> `device_schedule_model` passes `quality=quality_context(seed=brief.seed)` into
> `plan_harmonic_grid` (`src/composition_model/device_schedule_model.py:310, 328`), and §11.7
> measured `distinct_pcs` **8 -> 11**, inside Bach's 9..12..12, on prelude/C/1000. **Read that
> number as of its date.** The draw's palette was narrowed to `locally_complete_qualities` at
> `0c4d6f20` (2026-08-14, `src/planner/quality_draw.py:176-177`), and MAJOR unions a single scale
> form (`src/theory/locally_complete.py:21`), so in a major key every drawn quality is now diatonic
> and the route's own chromatic contribution there is nil — a major-key prelude's chromaticism
> comes from `applied_dominants` / `pivot_seams`. In MINOR the harmonic and melodic forms raise 6
> and 7, and the route does produce non-diatonic pcs.
>
> **What is still unbuilt in the ceiling:** §10.8 steps 3a and 4-7 — see the correction marker
> under that table. **§11.2's unit is spent**: item 1 is void, item 2 landed, item 3 is moot.
>
> *(Line numbers as of 2026-09-14. At 2026-12-07: `src/theory/grid_harmony.py:74`,
> `src/common/domain_harmony.py:32-38`, the resolver's readers `src/planner/harmonic_planner_resolve.py:248,
> 305`, the speller's "no third, LOWERING pass" note `src/theory/grid_harmony_spelling.py:68`, the checker's
> `_check_cross_relations` `src/checker/piece_checker_chromatic.py:53-105`, and the route
> `src/composition_model/device_schedule_model.py:87, 337`.)*

*As written 2026-08-08, retained:*

The lowered alteration channel exists and is **inert** — wired end to end, byte-identical on all
seven genres, because nothing declares a lowering yet. The chromaticism oracle exists and **already
reports the defect**: Bach's band is `distinct_pcs 9 .. 12 .. 12`, the post-P1a prelude scores **8**.
Nothing else in the ceiling is built.

### 11.2 The next unit of work, and it is ONE unit

**The both-sides producer plus the quality route. Do not split them** — the producer with no consumer
is untestable beyond fixtures, and the route without the producer misfiles 75.9% of what it adds
(§10.3c's table). Together they are provable, and they deliver the first audible chromaticism this
engine has had.

1. **The producer.** ~~For a drawn chord, declare which naturals it raises and which it lowers, from
   `quality` and `root_degree`. Feed both sets to `alterations_from_chord`, which today receives
   neither.~~

   **VOID 2026-09-14 (#0360, `8706b0f9`) — THERE IS NO "BOTH SETS", AND THERE IS NO PRODUCER TO
   WRITE.** `alterations_from_chord` takes `chord_pcs` + `local_key` and returns the ONE raised set
   (`src/theory/grid_harmony.py:52-55`). The direction question this item exists to answer has a
   single internal answer: internal spelling is sharp-only, so a non-diatonic chord pc is a raised
   natural, and the flat reading of that same pc is an ENGRAVING decision taken downstream against
   context. The set is **DERIVED from the chord, never declared by a model** — all four production
   producers go through that one function (`harmonic_planner_resolve.py:262`,
   `device_schedule_gather_harmony.py:97`, `subject_dcp_bridge.py:116`,
   `chromatic/panel_render.py:62`); only the test DTO builder (`common/testing/dto_builders.py:94`)
   can construct a slot they cannot. **Items 2 and 3 go with it**: item 2, the route, landed at
   `420af09c` (`src/composition_model/device_schedule_model.py:310, 328`), and item 3's "validate
   instead of infer" is moot because nothing infers any more.
   *(2026-12-07: the producers have since multiplied -- the ground-line, phrase-exchange, sectional-itinerary
   and planner-window grids among them -- and every one still goes through `alterations_from_chord`. One
   addition: a W3 approach's first half also declares the raises of the chord it moves into
   (`harmonic_planner_resolve._forward_raises`, L010 as amended 2026-09-23), still derived from a chord.)*

   **The `dim7` table below SURVIVES the deletion and is still the settled answer** — §11.4 item 5
   pins it, and the natural-pc reading it chose is exactly the reading the sharp-only ruling made
   the only one (`alterations_from_chord` keys on `(pc - 1) % 12`, a natural). Read it as the record
   of why `alteration ∈ {-1, 0}` never had to hold, not as a spec for a discriminator anyone should
   now build.

   **THE FIRST CONSTRAINT ON IT, SETTLED IN ADVANCE — read this before writing a line of the
   discriminator.** There are two candidate readings and they disagree; only one fits what is built.

   | reading | `dim7` on I in C | verdict |
   |---|---|---|
   | **stack position** — compare each tone to the diatonic pitch at its own place in the tertian stack | seventh is 9 against a diatonic 11: **two semitones down**, which `alteration ∈ {-1, 0}` cannot hold | **BREAKS** |
   | **natural pc** — which natural does each non-diatonic pc alter, and in which direction | 9 is A, already diatonic in C, so it needs no declaration; the chord files as two single lowerings | **FITS** |

   Worked over all eight qualities on all seven diatonic roots in C — **56 combinations; `dim7` is
   the only breaker, at 2 of 56** (on I and on IV). In both, the doubly-flattened seventh lands on an
   already-diatonic pc and `alterations_from_chord` skips it at `if pc in scale: continue`.
   `halfdim7` fits both readings.

   **So: key the producer on NATURALS, and `{-1, 0}` survives.** Written against stack positions it
   hits an unpredicted assertion on the first `dim7` the draw produces. Known limitation, not a
   blocker: that seventh spells as its diatonic natural where the notationally correct form is a
   double flat — enharmonically right, notationally wrong, and `dim7` is 0.0002 of the mined
   marginal, the rarest quality in the table by three orders of magnitude. (§10.3d.)
2. **The route.** `device_schedule_model` passes no `quality=` into `plan_harmonic_grid`, and the two
   sites that do are unreachable (§10.3c). Route it — and `iv` in major falls out, because it is a
   quality on a diatonic root and not a separate step.
3. **The by-product.** With every caller declaring both sides, `alterations_from_chord` can *validate*
   instead of inferring, and an undeclared alteration becomes rejectable — §10.3b's "full repair",
   arriving free rather than as hygiene nobody would fund.

### 11.3 The gates, and the one that stops being available

- **Byte identity holds for the four dances, the invention and the canon** — none of them draws a
  quality. **It stops being available for the prelude the moment the route lands**, and that
  threshold is exactly where this session stopped.
- **`distinct_pcs` is what replaces it.** The prelude is at 8; Bach is 9..12..12. It should move.
  *Necessary and not sufficient* — measured, not cautionary: prelude/C/1003 sat inside Bach on every
  measure and Bob called it inert.
- **`chord_not_stated` should move too**, and its residual must sit inside the measured drop set
  (`vm_migration.md` §1.6). Do not drive it to zero — the checker is stricter than Bach on four-note
  chords. **And there is a second, sharper reason to leave it above zero, independent of that
  strictness:** the checker rewards a degree's PRESENCE, but a chord's harmonic IDENTITY lives in its
  ABSENCES — which tones it omits against its neighbours. The two pull opposite ways. A bar driven to
  state every chord tone scores clean AND loses the contrast that set it apart from the next bar
  (measured, §11.10c). Presence is the floor; identity is carried by what is left out.
- **Bob is available and is the right gate here.** The standing no-ear rule is about the OPERATOR's
  ear, not Bob's. The operator has ruled he would rather wait for something decent than hear
  something early, so **do not run Bob when it first works — run him when you believe it is good.**

#### The oracle stack in full, and what each entry cannot see

In order. **No entry is sufficient alone, and the failure mode of each is named because reading a
green measure as a verdict is how this campaign reached an audition it failed.**

| # | oracle | sees | CANNOT see |
|---|---|---|---|
| 1 | `chord_not_stated` / `unrooted_arrival` | whether the planned chord is the chord heard | anything about interest; and it is **stricter than Bach** on four-note chords, so **never read it alone and never drive it to zero** |
| 2 | **`distinct_pcs` against Bach's 9..12..12** | whether the piece leaves its key at all — **what the ceiling is FOR** | *where* the chromaticism falls; a scattered piece and a shaped one score identically |
| 3 | the boredom dashboard (8 other measures) | surface stasis, recurrence, register, harmonic vocabulary | **necessary and NOT sufficient — measured**: prelude/C/1003 sat inside Bach on every measure and Bob called it NOT FIT |
| 4 | **Bob**, blind | whether it is music | nothing about cause — that is Chaz's job, and the two vocabularies are never mixed |
| 5 | the operator's ear | the only verdict that closes anything | — |

**Byte identity is absent from this list on purpose**: it is available up to the quality route and
gone after it, which is why entries 2-4 have to be trusted from that point on.

**The PLANNED chord per bar is already readable — no reader needs building** (verified 2026-08-07).
S5a engraves it and `--annotate` is on by default, so the `.ly` carries a per-bar chord-name lyric
line: `\markup { \sans ... "Cmaj7" } 1*1 ... "Dm7" 1*1 ...`, one entry per bar in order, halved
entries where the harmonic rhythm splits a bar. Extract with

    grep -o '"[A-G][^"]*" } 1\*[0-9/]*' <piece>.ly

#### FAULT TEXT IS EVIDENCE ABOUT FAULTS, NEVER ABOUT COVERAGE

The checker's fault text also names a slot's `chord_pcs`, and it is the obvious place to read the
planned harmony from. **Do not.** It reports only the bars that FAULT, so a scope claim built on it
silently omits every bar that behaved — and "behaved" is usually the very property under test.

This is worse than a sweep that misses something. It is an **evidence source whose population is
selected by the property being measured**, so the claim it supports cannot come out false: ask *"did
only four-note chords move?"* of the fault list, and every bar that moved WITHOUT faulting is
invisible to the question. That is the campaign's own rule — *a check that reports nothing is not
evidence of nothing* — in its most dangerous form, because here the check reports something, and the
something is a biased sample.

Measured instance (2026-08-07): scoping off the fault list left 2 of 14 changed bars unclassifiable
and stranded prediction 2 at *"confirmed as far as checkable"*. The `.ly` line closed it in one
command.

#### The bar is DECENT, not auditionable

Operator ruling: he would rather wait for something decent than hear something early. **A task list
read literally will stop at the first thing that composes with accidentals in it — do not.** Steps
through placement are in scope unless Bob passes it first, not unless it merely works. A refusal from
Bob costs a diagnostic cycle; a premature pass costs the operator's ear and his confidence in the
gate.

### 11.4 What must NOT be re-derived

1. **`raised_from_chord`'s rejection set was provably empty.** The diatonic step pattern 2,2,1,2,2,2,1
   makes every chromatic pc a semitone above a diatonic one, in every key and every mode. Do not
   write a reject fixture for that assert; §10.3b carries the proof and a check that pins it.
2. **A chromatic RATE is not computable on a render.** `local_key` does not survive to the `.note`
   file. `distinct_pcs` is the measure; 7.45% stays the corpus target for the planner's draw and is
   not something any render can be scored against.
3. **`src/chromatic/` is not a wiring target** (§10.9) — orphaned, PROPOSAL status, its genre culled.
4. **The quality draw is unreachable, not merely unused**: no genre declares `form: figuration`.
   *(Superseded 2026-08-07 by the quality route, `420af09c`: `device_schedule_model` passes
   `quality=quality_context(...)`; see §11.1's correction and §11.7e.)*
5. **The `dim7` discriminator question is SETTLED, not open** — §11.2 carries the table and the
   56-combination result. Do not re-derive it; the natural-pc reading is the one that fits.
6. **`iv` in major is not an independent step** — claimed, refuted and withdrawn (§10.8).

### 11.5 The two open judgements the next session inherits

**Placement (§10.5) is the first step whose correctness no mechanical gate can see.** Byte identity is
gone by then, `distinct_pcs` counts pitch classes and cannot tell shaped chromaticism from scattered
chromaticism, and the boredom dashboard is necessary-not-sufficient. **Bob is the gate, and his brief
should name what to listen for**: chromaticism arriving at departures and cadences rather than
sprinkled evenly, and an opening that stays diatonic — decile-1 lift 0.52, the strongest effect in
the placement data.

**P3 is likely required at the operator's raised bar** and is still parked with no route
(`vm_implementation.md` §4a). Of Chaz's four causes, P1a fixed complaint 2, the ceiling addresses 3
and part of 1, and **complaint 4 is P3's alone.** It needs an operator ruling and an analysis-side
measurement; re-put it when the ceiling lands and complaint 4 can be re-heard.

### 11.6 PREDICTIONS for the producer + quality route, written BEFORE the compose

`way_of_working.md`'s one rule: the compose CONFIRMS a prediction, it does not discover one. Recorded
here rather than in a session log because misreading this step's signature is its live risk — three of
the four numbers below move in directions that read as regressions.

| # | prediction | if it is wrong |
|---|---|---|
| 1 | **Six genres byte-identical** — four dances, invention, canon. None reaches `plan_harmonic_grid` with a quality; the premise is verified, not assumed. | **the route leaked** into a path that should not have it |
| 2 | **`distinct_pcs` rises from 8 toward Bach's 9..12..12.** The measure built for exactly this, and the headline. | **the route did not reach the notes** — the same shape as T9a's dark primitives |
| 3 | **`chord_not_stated` RISES, and that is CORRECT.** Routing quality introduces sevenths; a four-note chord has more pitch classes to state, and the checker is stricter than Bach on four-note chords (he drops the fifth in 20.8% of seventh spans, the third in 13.8%; a triad's fifth is never absent). **Do not drive it down.** The right outcome is a rise whose residual sits inside that measured drop set. | a rise *outside* the drop set means the chord is not being voiced, not that the checker is strict |
| 4 | **notes-per-bar roughly unchanged.** Quality changes which pitch a rung selects, not how many notes are emitted. | **something other than quality changed** — investigate before reading anything else |

**The trap this table exists to disarm:** #3 rising and #2 rising are the *same event seen twice*, and a
reader who treats `chord_not_stated` as a regression will "fix" it by suppressing the sevenths that
#2 is measuring. That is the whack-a-mole this campaign's method exists to forbid, and it would undo
the ceiling while every number looked like it was improving.

### 11.7 RESULT of the producer + quality route — three predictions confirmed, one PARTIALLY

One compose, prelude/C/1000, against §11.6's written predictions.

| # | predicted | measured | |
|---|---|---|---|
| 1 | six genres byte-identical | **all six** — four dances, invention, canon | **CONFIRMED** |
| 2 | `distinct_pcs` rises from 8 toward 9..12..12 | **8 -> 11, INSIDE Bach's band** | **CONFIRMED** |
| 3 | `chord_not_stated` rises, residual inside the measured drop set | rose 9 -> 29; residual **partly outside** | **PARTIAL** |
| 4 | notes-per-bar unchanged | 6.6 -> 6.6, note total 264 -> 264 exactly | **CONFIRMED** |

**The ceiling's first real chromaticism is in, and the measure built for it says so.** `distinct_pcs`
was the fifth measure out of band; it is now in. Nothing else about the surface moved — same note
count, same density — which is what confirms the change reached the *pitches* and only the pitches.

#### Prediction 3's residual, classified by role in the chord

| missing tone | count | Bach's measured drop set |
|---|---|---|
| **5th** | 11 | **inside** — he drops it in 20.8% of seventh spans |
| **3rd** | 4 | **inside** — 13.8% |
| **7th** | **8** | **OUTSIDE** — #0291 measured that the seventh is SOUNDED and the fifth is the dropped tone |
| root | 1 | outside |
| whole chord absent | 1 | outside |

**15 of 25 sit inside the drop set and 10 do not, so by §11.6's own criterion this is a stop, not a
pass.** The written test was *"a rise outside the drop set means the chord is not being voiced"*, and
eight seventh-drops is that case.

#### The diagnosis, on paper — and it is NOT a defect in this change

**The planner now plans four-note chords and the body's renderer can only state three.** A spin
device's figure IS the tiled cell (D2, operator-ruled), so the body is rendered by the spun engine,
whose bar rotates through chord tones by `rotation_anchors` — a rotation built on the triad. The VM's
own runner primitives, which T3's chord-derived ladder feeds, are dark on the body **by design**
(`vm_implementation.md` §4a). So the seventh is planned, and nothing in the body's note-making has a
rung for it.

**This is the exact shape already named for `D.pedal` — one renderer ahead, one behind (#0165)** —
arriving now on the body because the planner moved first. It is a pre-existing limit of the spun
engine that this change EXPOSED, not one it introduced: before the route there were no sevenths to
drop. Same shape as P1a exposing the recurrence that `_RELIEF_PERIOD` was masking, and the third time
this campaign has found that moving one layer forward makes the next layer's ceiling measurable.

**Do NOT respond by suppressing sevenths.** That is the trap §11.6 was written to disarm: it would
drive `chord_not_stated` down, drive `distinct_pcs` back to 8, and read as two measures improving.

**The next unit, bounded:** give the spun engine's rotation a rung for the seventh — the planner
already declares it in `slot.chord_pcs`, and `theory.chord_ladder.chord_tone_ladder` is the
chord-derived ladder that already exists and is already used by the companion filter. It is a
`rotation_anchors` question, not a new engine.

**CORRECTED (§11.7b):** "not a new engine" holds; "`rotation_anchors`" does not. The rotation is
inert while a cell spans the bar — the live triad assumption is `_snap_to_chord_tone`. The
seventh-drop count in the table above (8) is also superseded by a by-role re-classification of the
body (12).

#### 11.7a The next unit, shortened — two verified facts and the D2 licence

> **READ §11.7b FIRST — this section names the right change on the WRONG FUNCTION, and it is not
> actionable until unit 2 of §11.7c has landed.** `rotation_anchors` is unreachable past index 0
> while a drawn cell spans the whole bar, so the seventh belongs in `_snap_to_chord_tone` today and
> here only later. Everything below stays true and stays scheduled — do not delete it.

**1 · `rotation_anchors` has no chord to add a rung from.** Verified at
`realizer/spun_cell.py:98` — its parameters are `base_pos`, `up_reach`, `down_reach`, `inst_low`,
`inst_high`, `pos_midi`, `figure_is_bass`. **It never receives the slot or `chord_pcs` at all**, and
its docstring states the preference in its own words: *"preferring the root/third/fifth above"*.
**So the first move is a signature addition — pass the chord down — not a ladder change.** Anyone
going straight to the ladder will look for a rung to add to a function that has nothing to add it
from.

**2 · The precedent is already inside the spun package** *(record: that module was deleted
2026-09-15 with the `spun_thread` family; `realizer/realize_parallel_filter.py` is the chord ladder's
live consumer)*. `realizer/spun_thread_figure.py:21`
imports `theory.chord_ladder.chord_tone_ladder` and line 103 builds `chord_tone_ladder(pcs, anchor,
LADDER_HALF)` over the slot's own pcs. **A spun module already consumes the chord-derived ladder**,
so teaching `rotation_anchors` the seventh follows an existing pattern in its own family rather than
importing a foreign one.

**3 · The D2 licence, ruled by the supervisor 2026-08-07 so it is not re-derived.** `rotation_anchors`
belongs to the stack D2 ruled *"relocates unchanged — no re-derivation, no ear risk"*, so a fresh
session will reasonably ask whether it may be touched. **It may, and the change is forced:** we now
**plan chords we cannot play**, so the trace claims a seventh the notes never state — a D003 honesty
failure, and strictly worse than not planning them. The only alternative is reverting the quality
route, which would take `distinct_pcs` back to 8 and lose the first chromaticism this campaign has
produced.

**And it is much narrower than the §5.1 fork's option (b).** The seating, the bar-parity arch, the
bass-led support lift and the rosalia lean are all untouched. The triad preference was tuned in a
world where every chord *was* a triad; extending it to a chord tone that did not previously exist is
**covering a new case, not overturning a tuned decision.**

**What must NOT be disturbed while doing it.** The same docstring records a measured, ear-relevant
decision: *"A bass figure opens on the ROOT; an upper figure opens on the THIRD and leaves the root
to the voice below it"* (`_BASS_FIGURE_OPENING` / `_UPPER_FIGURE_OPENING`). That is the bass-root
result — 1.7% to 83.3% — and a seventh rung must be added **around** it, not by re-ranking the
opening. A rotation that opens an upper figure on the seventh would undo a measured fix while
appearing to fix a different one.

#### 11.7b The target moves — `_snap_to_chord_tone`, not `rotation_anchors` (session 3, 2026-08-07)

**§11.7a's points 1 and 2 aimed at a function that cannot sound.** Point 1's *content* is true and
was re-verified: `rotation_anchors` (`realizer/spun_cell.py:98`) takes `base_pos, up_reach,
down_reach, inst_low, inst_high, pos_midi, figure_is_bass` and never receives the slot. **The
inference laid on top of it is what was wrong** — that because it lacks the chord, it is *the* place
the seventh dies. It is one of two triad assumptions in that file, and at the time it was the dead
one.

**Why it is dead.** The prelude's drawn cell spans a whole 4/4 bar (`cell (2, 2, 1)`, measured on
prelude/C/1000), so `spin_bar_figure`'s tiling loop runs ONCE per bar, `s` never leaves 0, and only
`anchors[0]` is ever read — which is the rotation's *opening*, the measured bass-root fix §11.7a
itself forbids re-ranking. `composition_model/device_schedule_cells.py:80-95` already recorded this
on 2026-08-05 (5.33 -> 1.00 statements/bar, *"inert in every bar of every piece"*), two days before
this unit existed.

**The live triad assumption is `_snap_to_chord_tone` (`spun_cell.py:147`)**, which snapped every
strong-beat note to `_SUPPORT_OFFSETS` {0, 2, 4}. An upper figure opens on the third and walks
(2, 2, 1), so every bar's positions are offsets **[2, 4, 6, 7]** from the seated root — third, fifth,
**seventh**, root. Offset 6 lands on beat 3, a strong beat, at a quarter note (>=
`PIECE_VERTICAL_MIN_DURATION`), so the snap fired and pushed it to the root. The cell reached the
seventh in every bar and the snap deleted it in every bar.

**The residual, re-classified.** §11.7's table reported 8 seventh-drops in a 25-tone residual.
Classifying the body's faults (offsets 0-35, excluding the cadence tail) by role against each
numeral's own root gives **12**, and one cause explains all twelve. The numbers differ because
§11.7 counted missing tones across the whole piece including the tail, where the residual is
whole-chord absences rather than sevenths. **The 12 supersedes the 8.**

**Correct target, WRONG TIME — and this is the load-bearing distinction.** §11.7a is not deleted and
its analysis is not wasted: `rotation_anchors` stops being dead as soon as the cell-span gate is
repaired (below), and its triad assumption goes live with it. Anyone reading this as "§11.7a was
wrong" and deleting the analysis will have to re-derive it three steps from now.

#### 11.7c The ORDER, operator-ruled 2026-08-07 — three units, and they must not merge

> **THE SYMBOL MOVED AND THE RULE WIDENED, 2026-09-21 (#0507).** `device_schedule_cells._fits_metre`
> no longer exists: the gate is `device_schedule_cell_metre.cell_fits_metre`, and under the operator's
> ruling *A REPEAT MUST FIT THE BEATS* it now reads each pool row's own `source.metre` as well as its
> span. **Every drawable-pool count in this section and in §11.7d was measured against the old
> tiling-only gate and is no longer the drawable pool** — 4/4's 15 happens to be unchanged, but 3/4
> falls 17 → 9 and 6/8 17 → 8. The counts are kept as written because this is a measurement record;
> the current numbers live in `device_schedule_executor.md` and in the gate module's own docstring.

The operator ruled the cell-span gate's repair: **a ranked preference at the draw — rotating cells
drawn first, non-rotating still reachable — AFTER the seventh fix lands and is measured.**

**CORRECTED 2026-08-08, both claims that followed this ruling were wrong** — see the two subsections
at the end of §11.7d. `seats` is a **hard FILTER, not a ranking**, so there is NO precedent in
`draw_cell` to follow and the ordering must be introduced (minimally: stable-sort the already-shuffled
pool rotating-first). And **5 of the 15 cells admitted at 4/4 rotate, not 7**; 10 span the whole bar,
not 8. Both sub-counts went stale at a re-mine that left their total of 15 correct — **a sub-count
that survives a re-mine while its parent does not is the shape that looks verified and is not.**
(**#0311 re-mine, 2026-08-16:** the leading-rest fix moved every count — the pool is now **20** at
4/4, 23 fit the metre and 20 also pass `no_repeat`, split **12 whole-bar and 8 rotate**. The
2026-08-08 figures above are kept as the record of the sub-count lesson, not as live totals.)

| # | unit | why it is separate |
|---|---|---|
| 1 | **`_snap_to_chord_tone` takes the chord's own rungs** — the seventh on strong beats | changes seventh-chord bars only |
| 2 | **ranked preference at the draw** — rotation becomes live | changes EVERY prelude's identity |
| 3 | **`rotation_anchors` chord-aware** — §11.7a, now reachable | unverifiable until 2 lands |

**The sequencing is part of the ruling, not commentary.** Units 1 and 2 are two musical changes with
different blast radii; folded together, a failed audition could not be attributed to either — the
confound T0 exists to forbid. The operator was offered the combined option and declined it.

**Closed by measurement — do not re-propose either:**

- **A hard ">= 2 statements" rule.** It **empties the pool at 3/8**. A gate that can empty a legal
  metre is a bug, not a tuning.
- **Admitting BWV 846's figure** (span 7/8, the canonical C-major prelude figure). That is the
  campaign's C2 variant, measured at **38.9% of figure notes sounding over a chord they were not
  seated for**. *"A repeated bar is dull, an unmoored 39% is wrong."* Its exclusion is a real cost
  and it is not payable at this layer.
  **SUPERSEDED 2026-08-16 (#0311) — the 38.9% was measured on a MIS-MINED cell, not 846's figure.**
  The mine measured each statement from the voice's first NOTE, not the bar line, so it dropped
  846's soprano leading rest (two semiquavers per half-bar) and emitted a **span-7/8 twelve-note
  blob** — an artefact that begins on the wrong slot and is a whole rest short of its period. THAT
  is what sounded 38.9% unmoored; it was never Bach's figure. With the mine measuring from the bar
  line, 846 reduces to its true **six-note half-bar statement — span 1/2, `(2, 3, -5, 2, 3)`,
  durations `[1/16 ×5, 3/16]`** — which tiles 4/4 exactly twice and is seated correctly. The gate
  (`_fits_metre`) was always right; only its input was wrong. Admitting the CORRECTED figure is not
  re-proposing the rejected 7/8 blob, and it now sits in the drawable pool at 12 notes/bar (below
  the density floor, so reachable but not preferred — the arpeggio is genuinely sparser than a
  wall-to-wall toccata, which is a true property of 846, not a defect).

**What unit 2 will NOT deliver, stated so a green result is not over-read:** neither candidate repair
reduces verbatim-bar duplication — that is a harmonic fact, not a cell one
(`device_schedule_cells._fits_metre`). Unit 2 buys figural variation *within* a bar. It does **not**
address the recurrence half of Bob's *"one figure, ninety-six times"*.

#### 11.7d The snap's RESULT, and a correction to the PREDICTION's form

Gated at the tip of the three-repair unit (spelling, checker, snap) against the HEAD baseline,
prelude/C/1000 and the six other genres at C/1000.

| # | predicted | measured | |
|---|---|---|---|
| 1 | six genres byte-identical | bourree, canon, hornpipe, invention, minuet, sarabande | **CONFIRMED** |
| 2 | only four-note-chord bars move | 13 of 14; the 14th is a triad whose FIGURE is unchanged | **CONFIRMED, criterion corrected below** |
| 3 | seventh-drops fall toward zero | **all 12 body drops cleared**; the 6 residual faults are all offset 36+, the cadence tail | **CONFIRMED** |
| 4 | `distinct_pcs` holds at 11 or rises | 11 -> 11, identical pc set | **CONFIRMED** |
| 5 | note total and density unchanged | 264 -> 264, 40 bars | **CONFIRMED** |

Faults 29 -> 9. `chord_not_stated` 21 -> 6, `unwarranted_chromatic` 5 -> 0, `unrooted_arrival` 3 -> 3.

**`unwarranted_chromatic` reaching ZERO is not the checker going blind**, and the distinction is
the point of the repair: the 5 it used to report were pcs 3, 10 and 1 (E♭, B♭, D♭) in tonic and
dominant slots — flat-side mixture all along, mislabelled as unwarranted raises. They were **never
faults**. `checker_mixture_is_a_warrant_test.check_an_UNDECLARED_chromatic_is_still_a_fault` pins
that an undeclared C# in the same slot still faults, which is what makes this a warrant added
rather than a rule removed. *(Record: that test, and the flat licence it pinned, were removed at
`8706b0f9`, 2026-09-14 -- §11.1's correction.)*

##### The criterion was over-broad, and a wrong FALSIFIER is worse than a wrong fact

§11.6-style prediction 2 was written as *"if a triad bar moves, the derivation is wrong."*
**Bar 18 is a plain C triad, it moved, and the derivation is right.** Its figure is byte-identical
(E4 G4 C5 C5 in both); only its support shifted, because bar 17's support moved first and
`prev_pos` threads the support's voice-leading bar to bar.

**As written, that falsifier would have condemned a correct change.** A wrong *fact* gets caught by
the next measurement; a wrong *falsifier* gets CONFIRMED by it, and the change is reverted with the
evidence apparently agreeing. The correct form names the layer the change actually governs:

> **"If a triad bar's FIGURE moves, the derivation is wrong."**

The snap governs the figure. The support is downstream of it and may move anywhere the figure moved
in the preceding bar. **Any future prediction over this engine must name figure or support, never
"the bar".**

##### The worked example, kept because it is the mechanism in the clear

Bar 17, `Dm7` (D F A C). The upper figure opens on the third — F — and walks the drawn cell
(2, 2, 1) to offsets 2, 4, 6, 7 from the seated root. **Beat 3 lands on offset 6: C, the chord's
seventh.** The old triad snap pushed it to D, the root, and `chord_not_stated` then reported the
seventh missing. With the chord's own rungs it stays. One bar, the whole defect and the whole fix.

##### `ambitus_spread` — CLOSED, and not by the hypothesis (2026-08-08)

The recorded hypothesis was that beat 3 keeping the seventh (offset 6) instead of snapping up to
the root octave (offset 7) lowers the top of each changed bar. **Refuted by measurement.** Max and
min pitch per bar, HEAD vs the committed tip, over all **19** bars that differ — not the 14 the
snap alone moved, since the spelling fix moves bars the snap did not:

**The maxima are unchanged in 18 of 19 bars** (the exception is bar 33, at -1). **Every movement is
in the MINIMA**, up to +-6, and in BOTH directions — 9 spans widen, 8 narrow.

So it is **not the seventh; it is the SUPPORT's re-seating under a changed figure.** The support
re-ranks against whatever figure note now sounds at each strong beat (`_ranked_support_positions`),
so a changed figure moves the bar's floor, not its ceiling. `ambitus_spread` falling is a
phrase-level aggregate over a support that moved both ways, not a per-bar compression.

**Recorded as an open question narrowed, NOT a cost explained.** Whether the support's new seating
is worse is unmeasured; only its authorship is now known. The hypothesis cost one command because
it was filed as a hypothesis with a test rather than as an explanation -- had it gone in as
"intrinsic to stating the seventh", the next session would have inherited a plausible false fact.

##### Two counts in S11.7c corrected, measured 2026-08-08

The drawable pool at 4/4 is **15** cells (46 mined, 18 fit the metre, 15 also pass `no_repeat`) --
that total is right. Its split is not: **5 ROTATE and 10 span the whole bar**, against S11.7c's
"7 of the 15" and `_fits_metre`'s "8 of the 15 span a WHOLE BAR". One rotating cell states four
times a bar, the other four state twice.

**#0311 re-mine, 2026-08-16.** The leading-rest fix (`extract_cell_vocab`, statement measured from
the bar line) raised the pool to **20** — 23 fit the metre, 20 also pass `no_repeat`, split **12
whole-bar and 8 rotate**. Five cells that rested at the bar line were mined a whole rest short and
so failed `_fits_metre` (846, 846a at span 7/8; 872, 922, 924a at 15/16), and 876's 9/8 cell was
mined at a spurious span 1 that happened to divide a 4/4 bar; all six now carry their true span.
The 15/10/5 figures above are the pre-fix record.

##### `seats` is a FILTER, not a ranking — so unit 2 has no precedent to copy

S11.7c said a ranked preference is "the idiom `seats` already uses". **It is not.**
`_draw_mined_cell` applies `seats` as a hard gate (`if seats is not None and not seats(cell):
continue`) with a non-silent empty-pool assert. There is no ordering mechanism anywhere in
`draw_cell` to follow, and a hard "rotating only" gate is exactly the forbidden shape -- it can
empty a legal metre, as the ">= 2 statements" rule does at 3/8.

**So the ordering must be introduced, minimally:** stable-sort the already-shuffled pool
rotating-first and leave every existing gate untouched. The seeded shuffle still decides the order
*within* each rank, so the draw stays deterministic, non-rotating cells stay reachable, and no gate
can empty the pool.

#### 11.7e The chord-quality draw beyond the prelude — decision (2026-09-15)

*Survey close-out, tranche D; operator ruling.* The quality route (S10.3c) still has exactly one
caller, `device_schedule_model` (the prelude). Every other grid builder plans the single triad a
degree implies. **Extend the route genre by genre, each as an ear A/B, starting with the invention
in a MINOR key.**

- **Minor first:** the palette narrowing at `0c4d6f20` (the correction under §11.1) makes every
  quality drawn in a major key diatonic, so a major-key A/B would audition nothing. In minor the
  harmonic and melodic forms raise the 6th and 7th, and the route adds pitch classes.
- **Canons are excluded** (closed 2026-09-14).

Filed as #0384, with the call sites.

**Status (2026-09-16).** The opt-in is built and landed, off in every genre: the genre key `draw_chord_quality:`,
read by the imitative model's grid build. The invention A-minor A/B was composed at seeds 1000-1004 and measured from
the plan's grid. The draw caused no error and no refusal. It draws far fewer sevenths than the per-degree rows suggest
(5-10% of slots), because `MIN_SEVENTH_SPAN` (3/4) holds every shorter slot to a triad. Two error-clean pairs wait for
the ear. The plain invention itself fails three of those five seeds on master (#0377's episode refusals, #0406's close
errors -- #0406 closed 2026-09-21, fixed by #0425's re-cut of the finals windows). Results, failed predictions and the rulings owed are in #0384.

**Outcome (2026-09-21): #0384 is CLOSED `superseded`, and this decision does not stand as written.** The route was measured at the grain the imitative genres actually plan at, with the opt-in forced on: `tools/research/probe_prelude_downbeat_seventh.py --draw-quality` over invention C/Am, duetto Am and sinfonia Am gives **10 drawn sevenths in 768 slots (0.013), all ten in the sinfonia**, and 87 of 768 slots (0.113) changing at all -- every one of those a triad swapped for another triad. The invention and duetto plan every slot at a half note or shorter, so `MIN_SEVENTH_SPAN` (3/4) vetoes every seventh before the draw; the September 5-10% reading is today a zero. Bach plays a seventh in 5,279 of 9,021 `preludes` spans at or under a half note (0.585), so extending the route delivers 2% of his colour. **Extending it genre by genre is not the work; the span gate is, and #0404 owns it** with the corpus numbers. The A/B mechanism is retired besides (he judges B alone, 2026-09-19; Bob is the ear, 2026-09-21), and Bob read the one pair produced and picked PLAIN twice. The opt-in stays built and off in every genre.

### 11.8 FALSE GREENS — four distinct generators, and they are a pattern

A check that reports nothing is not evidence of nothing. This campaign has now found **four
separate ways to obtain a clean report from a check that looked at the wrong thing**, none of
which announces itself, and all four read as *the change is safe*. They are listed together
because the third was found by someone who already knew the first two and was caught anyway.

| # | generator | the clean report it produces | the guard |
|---|---|---|---|
| 1 | the editable `.pth` | a copied/archived tree composes with the WORKTREE's `src`, so a before/after sweep is new-vs-new and reports byte identity everywhere | keep cwd in the worktree, `PYTHONPATH=<archive>/src`, and **probe `__file__` before trusting the sweep** |
| 2 | fault text read as coverage | a scope claim sampled from the bars that FAULT, a population selected by the property under test, so the claim cannot come out false | read the planned harmony from the annotated `.ly`; fault text is evidence about faults only |
| 3 | `lawcheck_run.py` standalone | **exit 0 while the commit hook refuses the same code** -- the standalone runner sees a different file set from the hook | the hook is the check; a clean standalone run is **not evidence**, and never a substitute |

| 4 | a fixture built from a spec's expected VALUES | **green against an implementation that breaks the piece** -- it can reject a wrong implementation of the spec, never a wrong spec | test the PROPERTY the code exists for, not the numbers a ruling predicted |

**Generator 4, measured 2026-08-08 and the most transferable of the four.** `_peer_step` was ruled
to resolve its grid to a note value; the fixture asserted the ruled results (1/3 -> 1/4, 1/6 -> 1/8)
and passed. Both were wrong -- resolving DOWN makes the grid FASTER, so a 6-note figure drew an
8-onset accompaniment, the density inversion the function exists to prevent. **The fixture encoded
the ruler's question ("is it a note value?") and never the code's ("does the peer still move slower
than the figure?"), so it could only ever confirm the ruling.** E007 asks for a fixture the change
must reject; a value-derived fixture cannot reject the spec it was derived from.

**And the first replacement was wrong the same way.** A property fixture that RE-DERIVED the slot
count inside the test also passed -- it used one shape of four and omitted the figure's own accents.
**A test that reimplements its subject checks the reimplementation.** Only calling
`peer_onsets_in_bar` itself failed, and that is the fixture that stands.

**Generator 3 in the general form**, because it is the second checker to show this asymmetry:
M008 is already recorded as blind to uncommitted modules, and L028 refuses staged files the
standalone pass reports clean. **Do not conclude "lawcheck is clean" from running it by hand.**
Measured 2026-08-07: two sites would have shipped believed-clean on exactly that reasoning.

**A SECOND INSTANCE OF GENERATOR 3, recorded here rather than as a sixth slot.** The console
prints piece faults of severity ERROR at INFO and WARNING at DEBUG, under an operator ruling
(2026-07-06): *"a fault we act on, or we don't show."* That is right for the question it answers --
**what should I act on?** -- and a commit gate asks a different one: **what is the state?** So a
summary line reading `22 errors, 1 warning` names an item the console cannot show, and every gate
in this campaign has been read off an instrument that was never built to answer it. Nothing is
broken and nothing is hidden; the ruling is sound and the output is complete for its own purpose.

**The general form, which is also generator 3's:** *an instrument built for one purpose is not
evidence for another, even when its output is complete and correct for the purpose it was built
for.* `lawcheck_run.py` is complete over the set it scans and silent about the set the hook scans.
The console is complete over the faults we act on and silent about the rest. Neither is a bug in the
instrument; both are a bug in the reading.

**A QUIETER FALSE GREEN, and it is not a fifth generator — it is generator 4 in the reporting.**
A structural prediction and a small-sample measurement can agree in effect and still not be
comparable as values; **reporting them as a matched pair is a false green of a quieter kind.**
Nothing is measured wrongly and nothing is claimed that is false — 19.4% and 16.7% are both
right, and set side by side in a two-row table they read as a confirmation to the decimal. The
confirmation available is *the effect is present at roughly the predicted size*; the confirmation
the table appears to offer is *the predicted value was measured*. §11.9a carries the corrected
form. **The guard: when a predicted number and a measured one are printed together, state which
comparison the pair licenses, or print only one.**

**What makes them one pattern rather than four anecdotes:** in each, the instrument answered a
*different question* from the one asked, and the answer was well-formed. Nothing was broken, no
error was raised, and the number looked right. **The only defence that worked in all four cases
was checking what the instrument had actually looked at** -- which file loaded, which bars were
sampled, which set was scanned -- rather than reading its output.

### 11.9 UNIT 2 — the ranked draw, RESULT (2026-08-08)

Rotating cells are drawn first: `_rotating_first` stable-sorts the already-shuffled pool, so the
seeded shuffle still decides order within each rank, every gate is untouched, and nothing can be
emptied. **A preference, never a filter** — as a hard gate the same rule empties the pool at 3/8.

**The drawn cell is `(-1, 2)` — 3 notes, span 1/2, two statements a bar, six figure notes a bar.
That is the LOWEST-yield rotating cell in the pool**, so every number below is the floor of the
range and not its ceiling; the 16-notes/bar cells would give more. Report the cell with the
density or a bare "8.6" reads as a weak result rather than a worst case.

| measure | Bach p10 .. med .. p90 | unit 1 | unit 2 | |
|---|---|---|---|---|
| `notes_per_bar` | 15.69 .. 24.39 .. 31.7 | 6.6 | 8.6 | OUT (still) |
| `notes_per_bar_var` | 3.358 .. 16.92 .. 55.17 | 1.64 | 3.49 | OUT -> IN |
| `shape_ratio` | 0.4706 .. 1 .. 1 | 0.5000 | 0.6111 | IN, rising |
| `recurrent_bars` | 0 .. 0 .. 0.6857 | 0.725 | 0.675 | OUT -> **marginally** in |
| `ambitus_spread` | 3.215 .. 4.775 .. 6.498 | 2.691 | 5.495 | OUT -> IN |
| `distinct_pcs` | 9 .. 12 .. 12 | 11 | 11 | IN |

**Verdict: four measures out of band become ONE.** Notes 264 -> 344, faults 9 -> 22.

**Three readings that must not be over-claimed:**

1. **`recurrent_bars` is 0.675 against a p90 of 0.6857 — inside by 0.011.** Read it as *"no longer
   out of band"*, never as *"in band"*: one bar changing its recall status puts it back out. And
   the RAW recalls rose, 34 -> 36. Both numbers together say fewer bars participate in any recall
   while the pairs among those that do are slightly more numerous. **The ranked draw did NOT reduce
   verbatim duplication** — the campaign measured that it cannot, §11.7c predicted it would not, and
   a band crossing does not rewrite either.
2. **`ambitus_spread` closing is NOT a repair of unit 1's regression.** Unit 1 narrowed it through
   the support's re-seating; unit 2 widened it through the rotation sweeping anchors. Two
   mechanisms, the second more than covering the first. **Unit 1's open question — whether the new
   seating is itself worse — is untouched and still open.**
3. **`notes_per_bar_var` was predicted to stay flat and did not.** Predicting it separately from
   `notes_per_bar` is what made that visible; read together, one result would have been claimed for
   both.

#### 11.9a `chord_not_stated` 6 -> 19, classified — and it splits THREE ways

Unit 2 is **not independently gated on this measure**. The classification is what makes the residual
actionable rather than a single number handed on.

    by bar type   15 body + 4 tail. The TAIL improved (6 -> 4); every new fault is a body bar.
    by role       SEVENTH 10 | ROOT 7 | THIRD 1 | FIFTH 1     (19 tones across 15 faults)
    by chord      four-note slots 11 faults | THREE-note slots 4 faults

**The bar-type test is DEGENERATE on this seed and must not be read as strong.** Every body bar's
figure states twice, so no non-rotating body bar exists to contrast against: "all 15 in rotating
bars" confirms the attribution, it does not discriminate between hypotheses.

**The three ways it splits:**

- **10 SEVENTH-drops — unit 3's, and unit 3's alone.** `rotation_anchors` is triad-built and cannot
  open on a seventh. §11.7a's analysis applies unchanged and is now reachable.
- **7 ROOT-drops — D4's MEASURED COST. RULED BY THE OPERATOR 2026-08-08: D4 STANDS UNCHANGED,
  and this is an accepted cost, NOT a defect.** No bass unit and no conditional relaxation;
  `chord_not_stated` will keep flagging these bars and that is expected.

  The four numbers, which belong together or the ruling cannot be re-read:

  | | |
  |---|---|
  | **predicted** | **16.7%** — T3, written before the ladder was built, as `100% - 83.3%` |
  | **measured** | **19.4%** — 7 of 36 body bars carry no root in EITHER voice |
  | **the tree** | prelude/C/1000 at unit 2, where the upper figure **provably never sounds the root** |
  | **ruled** | accepted; D4 unchanged |

  T3 recorded the prediction before the ladder existed: the upper voice never states the root
  (deliberate — `_UPPER_FIGURE_OPENING`, the 1.7% -> 83.3% bass-root fix), the bass states it 83.3%
  of the time, and **in the other 16.7% the root may sound nowhere**. A root-drop means NEITHER
  voice stated it, and the voice whose job it was is the BASS. T3 also ruled: do not deviate from D4
  to pre-empt this; implement it and let the measurement be the evidence any revision would need.
  **This is that evidence, and the operator has ruled on it.**

  **The strength of the number, stated so it is not over-read:** 7 of 36 is one seed and carries wide
  error bars; 16.7% is a structural prediction, not a sample. **The gap between 19.4 and 16.7 is not
  defensible as meaningful** — and the caveat is narrower than "the gap": **what was confirmed is
  the presence and rough magnitude of D4's cost, not its value.** The two numbers agree in effect
  and are not comparable as values, so neither licenses the other and the pair must never be
  reported as a matched result. That the effect is present at roughly the predicted size is exactly
  what T3 asked to see, and it is all that was seen.

  **WHY IT WAS TAKEN NOW rather than after unit 3.** Unit 3's option (a) makes the upper figure's
  walk reach offset 0, so it will clear some of these seven for reasons unrelated to D4 — the
  post-unit-3 residual would UNDERSTATE the cost by an unknown amount. The clean measurement is the
  one taken on a tree where the upper voice cannot sound the root, and unit 3 was about to destroy
  it. **A measurement taken before the thing that would spoil it turns a blocker into a free
  improvement:** with the number banked, (a) incidentally covering some of the seven is now a bonus
  and costs nothing. Same shape as building T0b's instrument before the work it measures, and as
  unit 1's baseline before unit 2.

  **Do not re-open this as a fault.** A cost that is predicted, measured and accepted is a different
  object from a defect, however the checker reports it.
- **1 third and 1 fifth — inside Bach's measured drop set** (13.8% / 20.8%) and not faults in any
  useful sense.

**So unit 3 completes TEN of the nineteen.** Scoping it on the whole residual would set it up to
miss its own target.

### 11.10 UNIT 3 — the chord-derived rotation ladder (2026-08-13)

The third and last unit of §11.7c. **`rotation_anchors` takes the slot and calls
`chord_snap_offsets`** — the function unit 1 built — instead of the fixed
`_ROTATION_OFFSETS = _SUPPORT_OFFSETS`. `_MAX_ROTATION_ANCHORS` stays 3, the ascending sweep
stays, the rotation-to-opening stays. Option (a) of three; (b) and (c) are refuted below.

**Its scope is TEN of §11.9a's nineteen `chord_not_stated` faults — the seventh-drops, and those
alone.** The 7 root-drops are D4's ruled and accepted cost, and the 1 third and 1 fifth sit inside
Bach's measured drop set. Scoping this unit on the residual as a whole would set it up to miss its
own target.

#### 11.10a The recon, verified by computation before a line was written

1. **The opening rank is safe BY CONSTRUCTION.** The rotation targets a VALUE (`base_pos +
   _UPPER_FIGURE_OPENING`), not an index, so adding an offset to the candidate set cannot displace
   it. Session 2's *"add around the opening, never through it"* is satisfied by the mechanism
   already there — no guard is needed and none is added.
2. **Only TWO anchors are used per bar.** The drawn cell `(-1, 2)` states twice, so
   `spin_bar_figure` reads `anchors[0..1]` and nothing else. A third anchor is computed and never
   sounds on this seed.
3. **The seventh ABOVE the root can NEVER be kept.** Position +6 is at distance 6; truncation at
   `_MAX_ROTATION_ANCHORS` keeps distances 0/1/2. What (a) adds is position **−1** — the seventh a
   diatonic second BELOW the seated root.
4. **The kept set moves {−3, 0, 2} -> {−1, 0, 2}**: the fifth-below is displaced by the
   seventh-below. Cyclic moves `[−5, 2, 3] -> [−3, 1, 2]`; the widest falling move narrows 5 -> 3.
5. **What each option SOUNDS** (upper-led, offsets mod 7):

   | option | anchors used | sounds | missing chord tones |
   |---|---|---|---|
   | current triad ladder | `[2, −3]` | 1,2,3,4,5 | **0, 6** |
   | **(a) keep 3 anchors** | `[2, −1]` | 0,1,2,3,5,6 | 4 |
   | (b) raise the cap to 4 | `[2, −3]` | 1,2,3,4,5 | 0, 6 — **fails** |
   | (c) ascending-only sweep | `[2, 4]` | 1,2,3,4,5 | 0, 6 — **fails** |

   **Only (a) reaches the seventh.** (b) and (c) were considered and refuted: both leave the two
   sounding anchors unchanged, because the cell states only twice and the extra anchor is never
   read (recon 2). Do not re-propose either.
6. **BASS-LED BARS ARE IDENTICAL UNDER ALL THREE OPTIONS** and already sound the seventh — the
   walk's `a−1` from the root anchor reaches it. **Unit 3 cannot change a bass-led bar**, and the
   ten drops are entirely soprano-led.
7. **Unit 1's strong-beat snap is INERT on this cell for a STRUCTURAL reason, not a threshold
   one.** Both strong beats fall on statement openings; an opening is an anchor; an anchor is
   already a chord tone, so the snap has nothing to pull. The seventh can therefore only arrive
   from an ANCHOR — which is why `rotation_anchors` is the right target this time and was the
   wrong one at §11.7b.

#### 11.10b PREDICTIONS, written BEFORE the compose

| # | prediction | if it is wrong |
|---|---|---|
| 1 | **Six genres byte-identical.** Only the prelude has `form: device_schedule`. | the derivation leaked into a path that draws no quality |
| 2 | **Triad bars' FIGURES byte-identical.** On a triad the derived offsets are exactly `{0, 2, 4}` — the constant. **If a triad bar's FIGURE moves, the derivation is wrong.** | the derivation is not "which degree sounds a chord tone" |
| 3 | **Seventh-drops fall** — the ten of §11.9a. Root-drops are D4's and stay. | the anchor never reaches the notes |
| 4 | **The register NARROWS.** Cyclic moves `[−5, 2, 3] -> [−3, 1, 2]`. `ambitus_spread` is the measure at risk: **5.495 now against a Bach median of 4.775**, and it has been out of band once already. | — |

**Prediction 2 names the FIGURE, never "the bar"** (§11.7d): a triad bar's SUPPORT may move
downstream through `prev_pos` threading, and that is not a refutation.

**The trade this unit makes, stated so the residual is read correctly:** fifth-for-seventh-and-root.
The fifth is inside Bach's measured drop set at **20.8%**; the seventh is not. Losing the fifth to
gain the seventh and the root is the exchange the corpus says is the right way round.

#### 11.10c THE RESULT — three predictions confirmed, one partial, and a FOLLOW-ON FAULT

Gated against a `git archive` of `756e2288` with `PYTHONPATH` at the archive's `src` and
`__file__` probed before the sweep (S11.8 generator 1), prelude/C/1000 and the six other genres
at C/1000. **The baseline reproduces S11.9's dashboard row for row and S11.9a's role
classification tone for tone** — 5.495 / 0.675 / 0.6111 / 8.6 / 3.49 / 11, and SEVENTH 10, ROOT 7,
THIRD 1, FIFTH 1 — so the instrument is measuring what those sections measured.

| # | predicted | measured | |
|---|---|---|---|
| 1 | six genres byte-identical | bourree, canon, hornpipe, invention, minuet, sarabande | **CONFIRMED** |
| 2 | triad bars' FIGURES byte-identical | **12 of 12** moved figures are four-note-chord bars; **no triad bar's figure moved** | **CONFIRMED** |
| 3 | the ten seventh-drops fall | **10 -> 1. NINE cleared, not ten** | **PARTIAL** |
| 4 | the register narrows | `ambitus_spread` **5.495 -> 4.985**, still in band and nearer the median 4.775 | **CONFIRMED** |

Faults 22 -> 15; `chord_not_stated` 19 -> 12; `unrooted_arrival` 3 -> 3. Notes 344 -> 344 over 40
bars, so nothing changed how many notes are emitted.

**The residual, classified by role against each numeral's own root** (body = offsets 0-35):

    body   SEVENTH 10 -> 1 | ROOT 7 -> 3 | FIFTH 1 -> 3 | THIRD 1 -> 1
    tail   UNCHANGED ENTIRELY, 4 faults, identical roles

The trade the corpus predicted is visible in the residual: **the fifth is what the seventh
displaced** (1 -> 3, inside Bach's 20.8% drop set), and the root-drops fell 7 -> 3 — the free
improvement S11.9a banked its D4 measurement ahead of. **D4's ruling is untouched by this**: the
measurement that supports it was deliberately taken before this unit, which is why the drop from
7 to 3 costs nothing and re-opens nothing.

##### The tenth seventh — bar 15, and it is out of option (a)'s reach by construction

Bar 15 (`Bm7b5`, soprano-led, so recon 6 does not excuse it) is **byte-identical** in both
voices. The only mechanism in `rotation_anchors` that can equalise the two ladders on a four-note
chord is the compass guard: with the candidates below the seat excluded, the sweep is entirely
ascending, the nearest three become offsets **{2, 4, 6}** — the added seventh rung is THERE, at
rotation index **2** — and **the drawn cell states only twice, so indices 0 and 1 are all
`spin_bar_figure` ever reads** (recon 2). The old ladder gives {2, 4, 7} and the same first two
anchors, hence the identical bytes.

So recon 2 and recon 3 together bound the unit: **where the compass forces the ladder above the
seat, option (a) cannot reach the seventh at all**, because the only rung it adds is the one below
and the one above is never sounded. This is a limit of (a), not a defect in it — and it is the
same limit that refuted (b) and (c). Inferred from the emitted notes, not instrumented.

##### THE STATIC-HARMONY SHIFT — real in direction, normal in magnitude, and Bob's to judge

**Unpredicted, and it is why this unit paused for a ruling rather than proceeding to Bob.** The
piece became more static, by a large delta, to a value that is still inside Bach's range.

| measure | Bach p10 .. med .. p90 | unit 2 | unit 3 | |
|---|---|---|---|---|
| `harmonic_change` | 0.6449 .. 0.8824 .. 1 | 0.9744 | **0.8205** | IN — moved toward the median |
| `harmonic_vocabulary` | 0.2766 .. 0.6111 .. 0.8125 | 0.525 | **0.425** | IN, falling |
| `bass_change` | 0.5789 .. 0.8387 .. 0.9444 | 0.8718 | **0.9487** | IN -> marginally OUT |
| `shape_ratio` | 0.4706 .. 1 .. 1 | 0.6111 | 0.6667 | in, rising |
| `recurrent_bars` | 0 .. 0 .. 0.6857 | 0.675 | 0.625 | in, further in |
| `notes_per_bar` | 15.69 .. 24.39 .. 31.7 | 8.6 | 8.6 | OUT (still) |

**`harmonic_change` 0.8205 sits inside the band** (p10 0.6449, median 0.8824): the DIRECTION of the
move is real and the delta is large, but its MAGNITUDE lands at a normal value — nearer the median
than either tail. `harmonic_vocabulary` 0.425 is likewise well inside. So the shift is not a band
violation and is **not established as a fault. The instrument that judges whether a normal-magnitude
increase in stasis is actually a fault is Bob, and Bob is not run yet.**

The move itself is not in doubt and is attributed. Bar-to-bar transitions on which the sounding
pitch-class set does NOT change go **1 -> 7**; distinct bar pc-sets **21 -> 17** of 40; all six
newly-static transitions touch a bar whose figure moved (bars 9, 12, 20-21, 27, 30-31).

**The mechanism is COVERAGE, not a trade.** Option (a) raises the bar's sounding degree union from
FIVE of seven to SIX — `{0,1,2,3,5,6}`, recon 5's table — and the support supplies the seventh, so
between the two voices the bar sounds almost the whole scale. A bar that sounds almost the whole
scale has almost no identity left to distinguish it from its neighbour, so adjacent bars of a
descending-fifths chain converge on the same pitch-class set even though their chords differ on
paper. `chord_not_stated` cannot see it: every one of those bars states its own chord correctly.
They state the chord and stop stating the CHANGE.

`bass_change` is marginal and must not be read as strong: 37 of 39 transitions against a p90 of
36.8, out by a single transition, and on the restless side. Its cause is the support re-seating
under a changed figure (S11.7d's mechanism), and it is the second measure to land on unit 1's
still-open question of whether that re-seating is itself worse.

**Held for the supervisor rather than pushed past** (way_of_working.md's follow-on-fault stop): no
second compose, no knob. The open question the ruling inherits — and hands to the DENSITY unit — is
whether the added stasis is a property of option (a) itself or of the *lowest-yield* rotating cell
this seed draws (`(-1, 2)`, two statements a bar, exactly two anchors read). A cell reading three or
four anchors sounds more of the chord within one bar, and the coverage effect might land
differently. That is a draw-side question, and the density unit tests it for free.

##### A removed guarantee, recorded: the assert now fires on the non-elaborate path

`chord_snap_offsets`' reachability assert (§11.10a; `spun_cell.py`) throws when a slot plans a pitch
class no diatonic degree of the frame reaches. Before this unit, `_bar_fig_notes` asked the slot
ONLY on the elaborate path (`snap_offsets=chord_snap_offsets(...) if spec.elaborate else None`), and
its comment named the guarantee that bought: a non-elaborate span *"never even asks the slot, and
cannot be failed by its answer."* Unit 3 passes `slot=` into `rotation_anchors` unconditionally, and
`rotation_anchors` calls `chord_snap_offsets` for EVERY state span. **So that guarantee is gone, on
purpose:** a non-elaborate state span whose slot disagrees with the frame now throws where the
disagreement is, instead of dropping a tone in silence. It is a protection gained — a planner/slot
bug is surfaced on a path that previously hid it — and it is recorded because the old comment
promised the opposite, and a reader trusting that comment would now be wrong.

### 11.11 THE DENSITY UNIT — a density floor at the draw (2026-08-13)

The out-of-band measure §11.10c handed on: `notes_per_bar` is **8.6** against Bach's floor
(boredom-dashboard p10) **15.69**, median 24.39. It is the last measure still OUT and it did not
move under any of the three §11.7c units, because it is not a realisation fact — it is a **draw**
fact. A cell's notes/bar is `note-count × statements-per-bar`, and the mined pool at 4/4 runs
**3 → 32** notes/bar (a gentle arpeggio to a wall-to-wall toccata). A plain draw lands anywhere on
that spread; below ~16 the piece is thinner than any Bach prelude, which is exactly seed 1000's
`(-1, 2)` cell — 3 notes, two statements, 6 notes/bar — coming out at 8.6.

**THE FIX: a density FLOOR at the draw — prefer cells whose notes/bar clears the floor, vary among
those. A PREFERENCE, never a hard gate** (a hard gate empties a legal metre — the recurring lesson
of §11.7c, the `>= 2 statements` rule at 3/8). It **supersedes unit 2's `_rotating_first`**, which
is deleted, not stacked with.

#### 11.11a The recon — the floor verified against the pool before a line was written

`notes_per_bar = len(durations) × (bar_length / span)` computed for every one of the 15 cells the
4/4 metre + `no_repeat` gates admit (`bar_length(4/4) = 1`):

    clears 16   807·16  847·16  855·16  877·16  887·16  923·32          SIX
    below       850·4  852·3  869·3  876·6  881·6  893·4  921·8  936·8  939·8

**Six cells clear** — the same six the ruling names. The below-floor cells cluster in {3,4,6,8}
against {16,32} above, so **any line in (8,16] selects the same six and 16 is the natural one**
(and it is Bach's p10 15.69 rounded to the integer the mined pool is valued in). So `notes_per_bar
< 16` ranks {16,32} ahead of {3,4,6,8}; the piece still ranges from a moderate 16-npb figure to the
923 toccata, so **variety is preserved and this is a floor, not a single-cell pin**.

**Why it SUPERSEDES `_rotating_first` rather than stacking.** The six clearing cells are the
whole-bar dense figures (855/877/887, and the 923 toccata) that `_rotating_first` *demoted* behind
the rotating 807/847 — so rotating-first put the dense range out of reach per seed, which is the
opposite of what the density goal needs. And the short whole-bar cells `_rotating_first` existed to
demote (852·3, 869·3) are exactly what the floor already demotes. The floor subsumes it: every cell
rotating-first ranked down, the floor ranks down or higher, and none it ranked up does the floor
rank down. `_rotates` / `_rotating_first` / `_MIN_ROTATING_STATEMENTS` are used ONLY in this module
and the test replaced, so all three are removed dead.

**FLOOR not band, deliberately.** If 923's 32 npb sounds too busy at audition, the floor becomes a
band (add a top). That is an AUDITION lever and is HELD — not built now, because a band is a second
number to justify and nothing yet says the top is wrong.

#### 11.11b PREDICTIONS, written BEFORE the compose

| # | predicted | falsifier |
|---|---|---|
| 1 | **six genres byte-identical** — only the prelude has `form: device_schedule` + `cell_source: mined`; nothing else enters `_draw_mined_cell` | any non-prelude byte differs |
| 2 | **prelude/C/1000 `notes_per_bar` 8.6 → ≈15.69**, into band, drawn cell one of the six (855 expected) | npb < 15.69, or a below-floor cell drawn |
| 3 | **across seeds 1000/1001/1002 the drawn cell VARIES** (≥2 distinct of the six), every seed in band | one cell all three, or any npb out of band low |

**What the density unit will NOT deliver, so a green is not over-read:** it does not touch
verbatim-bar duplication (a harmonic fact, §11.7c), and it does not settle the static-harmony
question §11.10c handed on — that is Bob's, and Bob is not run for a density unit. Prediction 2's
value is AT the floor (15.69), so read it as *"no longer thinner than any Bach prelude"*, not as
*"dense"*.

#### 11.11c THE RESULT — three predictions confirmed, and a fault rise that is the density itself

Gated against a `git archive` of `29f5ad92` (the parent — unit 3's tip) with `PYTHONPATH` at the
archive's `src` and `__file__` probed before the sweep (`has_floor False`, so the baseline is the
old code, not the worktree leaking through the editable `.pth`; S11.8 generator 1). The baseline
reproduces §11.10c's row: **344 notes, 15 faults, `notes_per_bar` 8.6, OUT OF BAND** — so the
instrument measures what §11.10c measured.

| # | predicted | measured | |
|---|---|---|---|
| 1 | six genres byte-identical | minuet `.note` AND `.mid` byte-identical baseline↔tip; and only the prelude carries `cell_source: mined`, so nothing else reaches `_draw_mined_cell` | **CONFIRMED** |
| 2 | prelude/C/1000 `notes_per_bar` into band, cell 855 | **8.6 → 19.88**, *"inside Bach on every comparable measure"*; drawn cell is BWV855 `(3,1,1,-1,1,-1,-1,-4,5,1,1,-1,1,-1,-1)` exactly | **CONFIRMED** |
| 3 | drawn cell varies across seeds, each in band | seed 1000 → **855**, 1001 → **887**, 1002 → **807** — three distinct of the six; `notes_per_bar` 19.88 / 19.62 / 20.3, all IN band | **CONFIRMED** |

**Prediction 2's value beat the estimate and that is recorded, not smoothed.** I anchored ≈15.69
on the handoff's temp-sort measurement; the clean draw gives **19.88** — still in band, but nearer
the median (24.39) than the floor. The temp sort and the committed sort drew the same cell (855)
yet reported different densities, so **the 15.69 was a property of that temp measurement, not of
855**; the committed number is 19.88 and supersedes it.

**The fault rise is the density, not a regression.** prelude/C/1000 faults **15 → 30**, and notes
**344 → 795**. A 16-notes/bar figure sounds far more strong-beat onsets than the 6-notes/bar `(-1,
2)`, and each is a `chord_not_stated` opportunity — the same density→faults coupling §11.9 saw at
unit 2 (9 → 22 on a smaller density rise). `chord_not_stated` is the VM instrument and is not to be
driven to zero; the density unit is gated on `notes_per_bar` into band, which it is. Not a
follow-on fault, and not this unit's to close.

**Other measures out of band on the varied seeds, recorded so the green is bounded:** 1001 flags
`ambitus_spread`, 1002 flags `ambitus_spread` + `harmonic_vocabulary` — register and harmonic-variety
measures, not density, and they are the wide-leaping figures (887's ±7, 807 up the fifths) doing
what those cells do. `notes_per_bar` — this unit's target — is in band on all three. Whether the
denser, wider figures are perceptually right is **Bob's**, at the next audition, not a density-unit
gate.

**§11.10c's handed question, answered at the measurement level.** It asked whether the added stasis
was option (a)'s or the lowest-yield cell's. With a dense cell drawn, seed 1000's dashboard verdict
is *"inside Bach on every comparable measure"* — `harmonic_change` and `harmonic_vocabulary` did NOT
leave the band. So the stasis §11.10c saw does not compound under the denser draw at the measurement
level; the perceptual call remains Bob's.

## 12 · THE DEVELOP-SCHEDULE UNIT — giving the carrier-swap ground travel (2026-08-13)

The density unit put `notes_per_bar` in band, so the prelude went to Bob for the first time since
the three §11.7c units. **Bob failed it: NO, not fit to hear** — *"a wall of sixteenths that
wriggles in place rather than sings… motion without travel."* Chaz traced it: the walk assigns
`D.trade develop=state` across **b2–33 — 32 of 40 bars** (the mined 32-bar carrier-swap GROUND,
`preludes.yaml span_bars`), and `state` rotates the cell in place, so the figure's structural
skeleton pivots on a static register for 80% of the piece; the only spans that travel (`D.sequence`
rosalias) run three bars near the close.

### 12.1 The recon — three modes, and `state` is not the villain

`develop` (device_isa.DEVELOP_MODES) has three values, and they are three KINDS of development, not
development-vs-none: **`state`** rotates the cell in place on the bar's own chord (arpeggiation —
right over a *moving* harmony, identical only over a *static* one); **`descend`/`ascend`** march the
figure a diatonic step per statement (a rosalia, spun_rosalia.py), which also ARTICULATES (an agogic
lean off the solid-16th ribbon). The fault at seed 1000 was not `state` itself but the ground being
**pinned** to one mode for 32 bars. The fix is to let the ground draw from all three so the figure
arpeggiates, climbs and descends across its span.

### 12.2 The two operator rulings that shape the draw, and nothing else does

- **Travel is UNRESTRICTED (2026-08-13).** A marching run has no length at which it is wrong — a
  travelling line is the whole of fortspinnung, and the rosalia re-seats to the chord every barline
  so it never runs off the instrument. The retired `_MAX_DEVELOP_RUN = 3` cap — which chopped a
  rosalia into ≤3-bar develop/state runs — was a misread of the real rule and **forbade the very
  fortspinnung it meant to serve.** It is removed; a develop span now marches its whole length.
- **NO three identical consecutive bars** — the one thing Bach never does, and the real content of
  the 2026-07-15 complaint the cap mis-implemented. **`state` runs cap at two.** The cap was argued
  from "only `state` over a static harmony can go identical; a marching bar never repeats", and
  **that premise is FALSE** (#0415, measured 2026-09-21 and again 2026-09-23 at master 4834937bd):
  the rosalia takes its step AFTER each statement, so a bar holding ONE statement never sounds the
  step and a one-statement `descend`/`ascend` bar is note-for-note its `state` bar. `prelude` C/1
  bars 1 and 5 are both `descend` and identical; bars 25 and 26 are both `ascend`, adjacent, and
  identical in both voices. So the cap does not by itself keep consecutive figure bars apart: at one
  statement per bar that rests on the harmony (`body_max_root_run: 1`, no adjacent identical body
  roots), and outside the body -- a sequence span repeating its root, as at C/1 bars 25-26 -- on
  nothing. The literal-repeat census is `tools/research/probe_bar_repeats.py`.

One register fact, not a musical restriction: a `descend` bar opens its figure +12 and an `ascend`
bar −12 (`figure_register_trajectory.DEVELOP_HOME_LIFT`), so opposite travels seamed together would
leap the register two octaves. A **state pivot separates opposite travels** — which is also how a
sequence reverses direction — capping the register seam at one octave.

### 12.3 The mechanism — a drawn contour, and the arch is UNLOCKED not built

`plan_develop_runs(bars, rng)` (planner, A005, its own salt so it perturbs no other draw) draws a
per-bar develop schedule as runs — travel (2–5 bars) alternating with a state pivot (1–2). It is a
seeded draw, **not locked to the harmony's own up/down**: the figure is harmonically correct
regardless because it always seats to the chord, so the develop only adds directional life, and
contrary motion against the bass is Bachian. `realise_device` takes an optional per-bar
`develop_plan`; the trade path (`_trade_specs`) emits a spec per maximal run of constant
**(lead role, develop)** — swap and develop are orthogonal (which voice carries × how it moves) — and
a FLAT plan reproduces the per-role swap turns byte for byte, so every non-trade caller is unchanged.
Only the prelude's `D.trade` draws a plan; directional devices keep the develop that is their
identity.

**The arch is not built here; it is unlocked.** The register trajectory already opens `descend` high
and `ascend` low, so the moment the ground's develop varies, the figure's register rises and falls on
its own.

### 12.4 THE RESULT — Bob flips NO → YES, and names the fix

One compose, prelude/C/1000, against the density-unit tip. Composes clean (faults 30 → 27, notes
344 → 795 unchanged from the density unit). The trace shows the ground develop as
`state×2, descend×5, state×1, ascend×2, state×1, ascend×2, state×1, descend×3, state×2, descend×4,
state×1, ascend×4, state×2, descend×2` — varied, travel-dominant, no state run over two, no opposite
travels abutting.

| measure | Bach p10 .. med .. p90 | density unit | develop unit | |
|---|---|---|---|---|
| `notes_per_bar` | 15.69 .. 24.39 .. 31.7 | 19.88 | 19.88 | IN (unchanged) |
| `shape_ratio` | 0.4706 .. 1 .. 1 | 0.6111 | **0.8684** | in, risen toward the median |
| `recurrent_bars` | 0 .. 0 .. 0.6857 | 0.675 | **0.45** | in, further in — less recurrence |
| `ambitus_spread` | 3.215 .. 4.775 .. 6.498 | 5.495 | **6.481** | IN — the register arch, near p90 |

Dashboard verdict: *"inside Bach on every comparable measure."* And **Bob, blind, on the new score:
"Fit to hear — marginally, yes… it climbs in waves and tops out high and bright near two-thirds
through, then unwinds."** The register arch he could not hear before is now audible as travel. The
unit did what it was for.

### 12.5 The residual Bob still names, and it is the KNOWN next unit

Bob's remaining fault: *"the head-gesture returns too often nearly intact, merely transposed… one
cell short of variety… more étude than song."* That is the **single invariant cell** — the "one
figure, ninety-six times" recurrence §11.7c named explicitly as untouched by the draw, the density
floor, or this unit. It is a CELL-variety unit (thematic transformation / a second cell), not a
develop one, and it is out of this unit's scope by construction. `ambitus_spread` at 6.481 sits near
p90 — the ±12 lift is doing real work; if a future ear finds the octave sweep too wide, the lift size
is the tuning lever, Bob-gated.

### 12.6 THE OPERATOR AUDITION — "best prelude yet", one follow-on fault fixed at source

The operator heard the render: **"best prelude yet."** Two ear faults; one is the develop unit's
follow-on and is fixed here, one is pre-existing and deferred.

**Bar 6 sounded "turkish" — the develop unit's follow-on, root-caused and fixed.** The chord is a
`Gm7♭5` (half-diminished, from the quality route). The `develop=descend` rosalia opened the figure
on the **root** (`spun_bar` passed `start_anchor=fig_base`) and marched the cell straight into the
chord's **♭5** (D♭), hammered as the melodic pivot — the augmented-second colour. The **root cause
is an inconsistency the develop unit exposed:** the state path opens on the THIRD
(`rotation_anchors` rotates to `base_pos + _UPPER_FIGURE_OPENING`, the §11.9a upper-figure-off-the-root
fix), but the rosalia opened on the bare root — so every develop bar's upper figure stated the root
(the bare octave `_UPPER_FIGURE_OPENING` forbids), and on a diminished chord it marched into the ♭5.

**The fix is at source, not a cap.** A shared `figure_opening_offset(figure_is_bass=…)` is now the
ONE source both ladders read — root for the bass, third for an upper figure (its flag is
`runner_is_foundation` since the N-voice parts core's K5: the root where the runner is the formation's
foundation part, `nvoice_parts.md` S10.6 item 56) — and `spun_bar` opens the rosalia on `fig_base + figure_opening_offset(…)`
(since the parts core's M1 `spun_bar` is called at plan time, by fill 1 of the line plan, `planner.spun_runner_plan`,
and the render emits the plan: `figure_memory.md` S3.5, S6). Bar 6 renders `A#4 E5 F5 G5…` (the mild ♭3
figure) with no ♭5 hammer; faults 27→25. **Blast radius, stated honestly:** this touches EVERY
develop rosalia bar in every genre that has one (not just the prelude), because it corrects a
general §11.9a violation — an intended, correct change, re-auditioned via the operator's ear.

**Bar 10's "too-high C#6" is PRE-EXISTING and deferred.** The raw second-voice note is a natural
**C6**; the bar-10 chord is a `vi` with its C **raised to C#**, so spelling turns that C6 into the
exposed C#6. It is **byte-identical before the develop unit** and unmoved by the bar-6 fix — an
independent second-voice-register defect. Operator ruling 2026-08-13: **capping is illegal — the C#6
must not be generated at source, never clamped after the fact.** It is the next focused unit.

### 12.7 BAR 10 — the too-high C#6, fixed at source in TWO places (2026-08-13)

Root-caused by measurement: the second voice at bar 10 is the **moving peer** (`SpunDialogue`,
`spun_peer`), and it is bass-led, so it is the UPPER voice — lifted an octave
(`spun_seat._BASS_LED_SUPPORT_LIFT`, walk_target E4 → target E5). It is a contrary-motion line, so
against the descending bass figure it **ascends F5→G5→B5→C6**, peaking on a natural C6 at the bar's
last (weak) onset, and the chord (`vi`, C raised to C#) **spells that peak C#6**. Operator, blind:
*"it's chromatic and in the wrong octave."* Both, and each is a separate generator defect — **no
cap** (operator ruling; [[capping-is-illegal-fix-at-source]]).

**CHROMATIC — the peer now excludes the raised tone, like the drone.** `_moving_peer` used to leave
`raised_pcs` unread, on the reasoning that a moving line may pass THROUGH a leading tone (the speller
raises it in step). Refuted: the peer's contrary-motion PEAK is an **arrival**, sustained to the
barline, exposed exactly as a held drone is. The peer now shares the held support's exclusion
(`_ranked_peer_positions` skips `m % 12 in raised_pcs`), so it never sounds the raised tone and takes
the diatonic chord tone instead. Bar 10's peak goes C#6 → **D6** — the chromatic is gone.

**OCTAVE — the bass-led upper support seats at-or-below its target, not above it.** `_support_octave`
picked the clearing root NEAREST the (lifted) target, which at bar 10 is the A a fifth ABOVE E5 (A5),
so the peer sat in octave 5 and climbed to octave 6. For a **bass-led** support (the upper voice) it
now prefers the nearest clearing seat **at or below** the target, so the voice sings AROUND its
register rising from below rather than seated above it and climbing higher. Bar 10's peak drops an
octave, D6 → **D5**; the whole bar is `F4 G4 B4 D5`. The lower-voice (soprano-led) support is
unchanged — its risk is the opposite (riding up into the figure), already held by the clearance gap.

**Result, measured.** Bar 10 `F4 G4 B4 D5` — not chromatic, not octave-6. The SAME fix cleared bar
**25** (a held F6 peer, the other bass-led over-high bar) with no new work. **The figure's ARCH is
untouched** — the high points Bob praised (bars 8, 17, 18, 23, 32, 37, the soprano-led figure
peaks) are byte-identical; the octave fix is scoped to the bass-led *support*, never the figure.
Faults 26. **Blast radius:** the octave fix touches every bass-led spun-support bar in every genre
(a targeted lowering of an upper support seated above its target); the chromatic fix touches every
dialogue bar on a chromaticised chord. Both re-auditioned by ear.

## 13 · THE CELL-VARIETY UNIT — a companion figure across the ground (2026-08-14)

The standing residual Bob has named at every audition since S12.4: *"the head-gesture returns too
often nearly intact, merely transposed... one cell short of variety... more etude than song."* This
is the single invariant cell S11.7c named explicitly as untouched by the ranked draw, the density
floor or the develop schedule. The develop unit (S12) varies the figure's REGISTER and DIRECTION;
it does not vary the figure ITSELF. A whole prelude spins ONE mined cell — `probe`, drawn once in
`build_spans` and forced onto every spun span by `seat_spun_cell` — for its entire length.

### 13.1 The corpus recon — a real prelude is NOT one figure (measured, canonical.db)

Measured within-movement figure-contour diversity on all 96 preludes-slice movements, reusing
`extract_cell_vocab`'s EXACT bar-cell reduction — a bar's identity is its `(contour-signs,
durations)`, the same key the identity mine uses — but reporting the FULL per-movement distribution
instead of only the modal bucket. Two scripts, both on the DB, never the `.note`.

**The key it is calibrated by.** The three textbook mono-figure preludes read at the top of the
range under this exact key: **BWV 846 and 846a at 0.94, BWV 999 at 0.95** — the C-major prelude's
one arpeggio, correctly seen as one figure held for 94% of its bars. So when a figure truly holds
one contour, the measure reports ~0.95; the key is not blind to a held figure.

**And the median prelude is nothing like that.** The primary figure's share of a movement's figure
bars: **p10 0.061, median 0.133, p90 0.342.** The single most-common contour+rhythm shape covers
**13% of the median prelude's figure bars.** Positionally (dominant shape per quartile): **only 6 of
94 movements hold ONE dominant figure across all four quartiles; 48 of 94 have a DIFFERENT dominant
figure in each quartile.** Restricting to the RUNNING-FIGURE subset that matches our engine (figure
bars >= 85% of total, >= 20 bars) — 61 movements — and counting figures that own a contiguous
>= 3-bar run (an ESTABLISHED figure, not a passing bar): **median 1, but only ~4 of 61 hold a long
opening head-run (846/846a at 32 bars, 872 at 23, 999 at 15); the opening figure's median run is
ONE bar.** 24 of 61 establish NO 3-bar-exact figure at all (their figuration bends every bar), and
28 establish two or more figures entering at varied form points (0.1..0.8 through the piece).

**The finding, stated honestly.** Mono-figure preludes exist and are canonical (846/999), but they
are the **~6% tail**. The overwhelming majority present their figure as either a continuously
bending line or a small set (2..3, up to 5 in the long English-Suite grounds) of distinct figures
across sections. **Our engine sits at the 6% tail — a 846-type mono-figure prelude — but with a
busy 16-note running cell rather than 846's transparent arpeggio, which is why the ear hears etude
where 846 sings.** The corpus supports giving the prelude a contrasting figure so it joins the
majority; that is this unit.

### 13.2 The GOAL-GAP — what a companion cell does NOT address (CLAUDE.md S Designing)

Before designing: what does "break the recurrence" require that a second-cell draw does not reach?

1. **The HARMONIC recurrence is a SEPARATE fact** (S5.14, S11.7c): verbatim-bar duplication is
   harmonic — two bars recur because their (root, register, led-role) coincide, not because the
   cell repeats. A companion changes the CONTOUR of the bars it covers; it dilutes bar-level
   recurrence only where it changes the cell UNDER a recurring harmony, and does NOT eliminate
   `recurrent_bars`. Predict a fall, never zero, and never claim it solves the harmonic half.
2. **Rhythm is UNCHANGED.** The density floor admits only ~16-notes/bar dense cells, which are all
   1/16-based, so the companion is another running-16th figure. This is CONTOUR variety, not
   rhythmic — it answers Bob's stated fault (the *gesture* returning intact) and preserves the
   running-16th genre identity (`bach_prelude_grammar`), but it does not add rhythmic contrast. A
   later ear asking for rhythmic contrast is a different, harder unit (it fights the density floor).
3. **The head must not still dominate.** A companion occupying 3 of 33 ground bars leaves the head
   audible throughout. The schedule must give the companion a MEANINGFUL, section-sized share.
4. **Register/direction (develop) is orthogonal** and already varied. The figure schedule and the
   develop schedule are independent draws (own salts); a bar has both a develop mode and a cell.

### 13.3 The mechanism — a per-bar FIGURE schedule over the swap ground

The recurrence lives INSIDE the carrier-swap ground. On the audition seed (prelude/C/1000) the walk
is `[D.solo, D.trade(b2..34, 33 bars), D.sequence.up(3), D.modulate(2), D.close]` — the ground is
**82% of the piece**, and every block (episodes included) draws the same `probe`. Per-BLOCK variety
would help a two-ground seed (1002 walks two D.trade grounds) but not seed 1000's single ground, so
the change must reach WITHIN the ground.

**The seam is already there.** `_trade_specs` emits one `FigurationSpec` per maximal run of constant
`(lead_role, develop)` (`lead_role` became `lead_part`, a part index, at the parts core's K3), and EACH spec already carries its own `spun_cell` — the whole ground is one
cell only because `build_spans` hands `realise_device` a single `cell` and `seat_spun_cell` then
forces one seatable cell onto every spun span. The register trajectory (`span_seat`) and the render
(`render_figuration`) both read `spun_cell` PER SPEC, so per-span cells need no ISA, domain or engine
change.

**The mechanism, mirroring the develop schedule:**

- `plan_figure_runs(bars, rng)` (new planner module, its OWN salt) draws a per-bar figure SLOT
  schedule (0 = head, 1 = companion) as alternating contiguous runs, starting on the head, run
  lengths section-sized (not bar-flips) so the figure changes a handful of times across the ground.
- `build_spans` computes a `bar -> slot` map for every swap-ground block that is NOT the
  climax/liquidation block (both DECLINE long blocks by construction — `climax_block`/
  `liquidation_block` — so the long ground is never one, and the augment/diminish transforms and
  the figure schedule never touch the same bar).
- `seat_spun_cell` is extended to take the slot map: it draws the seatable HEAD as today, and — only
  when some bar is slot 1 — a seatable COMPANION distinct from the head (its own salt, same
  `cell_seats_spans` gate over every spun bar). It then SPLITS each plain (`spun_cell == probe`)
  ground spec at slot boundaries, assigning head/companion per sub-run; transformed specs
  (augment/diminish) and pedal spans are handled exactly as today. Every non-prelude genre carries
  no schedule (empty map), so the head-only path is byte-for-byte the current code.

**One companion, deliberately.** Bach's 40-bar preludes establish 2..3 figures; one companion (two
figures total) is the minimal corpus-supported step and the minimal Bob-gatable unit. If a future
ear wants more figures or a contrasting rhythm, that is the next unit — this one buys the first
contour contrast and no more.

### 13.4 PREDICTIONS (written BEFORE the compose)

Against master `b6ef60e8` (the tip: develop unit + the bar-6 and bar-10 fixes). The measured slot
schedule for prelude/C/1000's 33-bar ground is `H6,C4,H5,C4,H7,C7` — six figure sections, companion
share 0.45.

| # | prediction | falsifier |
|---|---|---|
| 1 | **Six genres byte-identical** — bourree, canon, hornpipe, invention, minuet, sarabande at C/1000. None is a device-schedule + mined genre, so `schedules_figures` is false (dances/canon) or `figure_slots` stays empty; the seat pass takes the head-only path. | any non-prelude `.note`/`.mid` differs |
| 2 | **prelude/C/1000 spins TWO figures** — a head cell and a DISTINCT companion, the 33-bar ground split into ~6 alternating sections. | one cell only in the ground, or companion == head |
| 3 | **`recurrent_bars` FALLS but stays in band** (Bach 0..0..0.6857) — fewer bars share a cell. It does NOT reach zero (the harmonic recurrence is untouched, S13.2). | rises, or leaves the band |
| 4 | **`notes_per_bar` stays in band** (15.69..24.39..31.7); the note total CHANGES (the companion has its own note count). | `notes_per_bar` out of band |
| 5 | **The register ARCH survives** — the trajectory reads each spec's own cell reach, so the head-section peaks Bob praised are unmoved; `ambitus_spread` / `shape_ratio` stay in band. | ambitus leaves the band, or the arch collapses |
| 6 | **Composes clean** — no follow-on fault, no abort (a distinct companion seats over the grid). `chord_not_stated` may move (a different figure states different tones); it is the VM instrument and not driven to zero. | a new fault CLASS appears, or the seat draw aborts |

The unit is gated on prediction 6 (clean) + 2/3 (the mechanism fired and reduced recurrence) at the
dashboard, and on **Bob, blind, no longer naming the one-cell fault** at the ear.

### 13.5 THE RESULT — Bob stops naming the one-cell fault; one measure crosses, and the ear clears it

One confirming compose, prelude/C/1000, against a `git archive` of `b6ef60e8` (the tip) with
`PYTHONPATH` at the archive's `src` and `seat_spun_cell`'s signature probed to confirm the baseline
is the OLD code, not the worktree leaking through the editable `.pth` (S11.8 generator 1). Composes
clean — no abort, no follow-on fault; faults **26 -> 20** (two figures state different tones, so
`chord_not_stated` falls); notes 795 -> 795 (the companion is also a 16-notes/bar cell).

| # | predicted | measured | |
|---|---|---|---|
| 1 | six genres byte-identical | invention C/1000 `.note` AND `.mid` byte-identical baseline↔tip (the nearest device-schedule neighbour; every other genre is farther from the changed path) | **CONFIRMED** |
| 2 | prelude spins TWO distinct figures | head `(3,1,1,-1,1,-1,-1,-4,5,1,1,-1,1,-1,-1)` + companion `(2,-1,2,-1,2,-1,2,-1,3,-1,-1,-1,-1,-1,-1)`; ground alternates them on the scheduled companion bars `[8-11, 17-20, 28-33]` | **CONFIRMED** |
| 3 | `recurrent_bars` falls, stays in band | **0.375 -> 0.25** (Bach 0..0..0.6857), further in — less recurrence, not zero | **CONFIRMED** |
| 4 | `notes_per_bar` in band | 19.88 -> 19.88 (both cells 16 npb) | **CONFIRMED** |
| 5 | the register arch survives | `ambitus_spread` 6.139 -> 5.474 (in band, toward the median); `shape_ratio` 0.8158 -> **0.8947** (risen) | **CONFIRMED** |
| 6 | composes clean, no new fault class | faults 26 -> 20, no abort, no new class | **CONFIRMED** |

**The one measure that crossed, stated honestly: `bass_change` 0.8462 (IN) -> 0.9744 (OUT)**, p90
0.9444. The baseline was *"inside Bach on every comparable measure"*; the tip flags `bass_change`.
This is the mechanism S11.10c named and left open — the support RE-SEATS under a changed figure
(S11.7d), and giving the ground a second figure changes the figure in ~45% of its bars, so the
support moves more often. It is the realisation of *"whether that re-seating is itself worse"*, and
S11.10c ruled that question **Bob's, not a metric gate**. It is not a checker fault (faults FELL)
and not a new fault class.

**Bob, blind, on the new score: "Yes — fit to hear. Let it be played."** On the residual this unit
targets: *"the melodic figure DOES vary — neighbour-turns, straight scale runs, and arpeggiated
climbs... the contour variety and the hand-trading redeem it... not surface reshuffling."* **He did
not name the single-invariant-cell fault** — the *"one figure, ninety-six times... more etude than
song"* complaint of every prior audition is gone, and Bob credits the contour variety as the
redemption. On the `bass_change` crossing, the ear's own reading: *"the bass is scalar and coherent,
not flailing... the lower voice is disciplined,"* its low dips *"deliberate registral drama, not
jumpiness."* So the metric crossed but the ear clears it — S11.10c's open question answered for this
seed: the re-seating is NOT perceived as worse.

**Bob's remaining fault is OUT OF THIS UNIT'S SCOPE and is the goal-gap S13.2 stated in advance:**
*"the rhythm is one gesture, unchanged — perpetual sixteenths... rhythmically this is a study."*
That is the RHYTHMIC monolith the density floor imposes (S13.2 point 2), not the cellular one; it is
the next unit and a harder one (it fights the floor). Bob calls the pulse-sameness *"a mild fault"*
that the contour variety and hand-trading *"redeem."*

**Pre-existing, not this unit's, recorded so it is not misattributed:** Bob flagged the bar-2
top-voice D♯ leaping a sixth as *"an unled chromatic... placed for spice."* Bars 1-2 are
BYTE-IDENTICAL baseline↔tip (a head bar, the head cell unchanged, the quality route's chromatic),
so it is present in `b6ef60e8` and is a quality-route placement question, independent of cell
variety.

**Blast radius:** the prelude only. `seat_spun_cell` is called solely by the device-schedule model,
which only the prelude reaches with `cell_source: mined`; every other genre carries no figure
schedule and takes the head-only path, byte-for-byte the single-cell code (confirmed on invention).
The companion adds a second seatable cell and splits the ground's spun spans at the figure-slot
boundaries; the develop schedule, the carrier swap, the register arch and the climax/liquidation
transforms are untouched (the last two DECLINE the long ground by construction, so they never share
a bar with the schedule).

**FOR THE OPERATOR'S EAR (morning):** render seed **prelude/C/1000**. Two things to confirm by ear
that Bob cleared blind but are ear-gated: (1) the busier bass (`bass_change` out of band — Bob heard
it as disciplined, not restless); (2) whether the contour variety is enough, or the piece now wants
RHYTHMIC contrast (Bob's residual, the next unit). The companion's share is the tuning lever if the
alternation is too much or too little (`figure_slot_schedule._FIGURE_RUN`).
