# The cello prelude's RULES LAYER — study, rules, compose, with a one-way valve

> **SUPERSEDED 2026-09-25 by `docs/Tier3_Design/cello_prelude_passage.md`.** The cello prelude composes on
> the violin's passage engine (C1); the rules island this document designed -- the drawn form, the archetypes,
> the devices, the synthesised plan -- was deleted with the weave (that design's §5.5). **R10 still binds**:
> study -> rules -> compose, and composing never reads a named Bach piece; its valve is
> `tests/analysis/solo_line_rules_piece_free_test.py`, over every solo-line slice. The study half and its
> measurements (S12.7 among them) stay the record the rewrite cites. *(2026-12-07: the study miners this
> document names as `tools/mine_cello_prelude_*.py` now live in `tools/research/`; the form, surface,
> archetype and device miners, their mined and promoted files, and `tools/probe_figure_hold.py` went with the
> island.)*

Operator ruling, 2026-09-20, given as three steps:

> 1. *study bach's cello preludes, their vocabulary, grammar, phrasing, etc.*
> 2. *write that out as a set of rules/guides when we want to compose a cello prelude*
> 3. *totally ignoring what we studied in 1, draw from 2 to get the shapes to write our prelude*

**Call it R10.** The operative words are *totally ignoring what we studied in 1*: composing may read the
rules and must never reach past them to a named Bach piece. This is not a preference — it is **A003,
"rules are data (YAML)"**, a Tier-1 axiom, and `grammar_yaml_schema.md` already states the same split for
every other genre: *"one grammar file per genre (mined by the analyser), one general-purpose executor
(genre-agnostic)… the grammar must be generative, not descriptive."* The solo cello prelude is the genre
that does not obey it.

R10 **retires R4** (*one prelude per piece*) for the second time — R9 retired it on 2026-09-18 and was
never built — and it goes further than R9, which named a list of fields. R10 names the discipline.

Companion documents, both commissioned by this one and both already written:
`cello_prelude.md` **S22** (the pooling settlement: which per-piece tables are really per-piece) and
`cello_prelude_phrasing.md` (M5: what phrasing can and cannot be mined).

---

## 1. Where the three stages actually stand [MEAS]

| stage | artefact | state |
|---|---|---|
| 1. study | `data/mined/cello_preludes/*.yaml`, 17 files | **done**, and in the wrong shape |
| 2. rules | `data/grammars/cello_prelude/*.yaml`, 14 files | **5 of 14 are piece-free**; no FORM rules at all |
| 3. compose | must read only (2) | **reads (1) directly, 29 sites to 3** |

**The composer's spine is a named Bach piece.** One draw — `solo_line_plan.drawn_model`, a `randrange`
over the two files in `data/models/cello_prelude/` — picks BWV 1007 or 1009, and `ModelPlan` then supplies
every structural decision: bar count, metre, arch and phase tiling, key itinerary and region bars, pedal
runs, the dominant block, apex pitch and bars, the final chord's intervals, device link classes at their
own bars, the figure window and currency, the bass clock, the soprano's window tables, and the whole
surface weave. **29 model read-sites against 3 grammar read-sites.** The pooled family survives in exactly
four thin roles: the free bar-line move table, the applied-dominant shares, the bass band and size
histograms, the top band and size histograms. Nothing pooled decides a structure.

**It is wired above the Form as well.** `brief_resolver.py:234` takes the metre from `pinned_metre` and
`brief_resolver_journey.py:103` takes the key journey from `journey_labels`; both call `drawn_model`. Then
`solo_line_plan.py:95-99` **asserts** the brief's key path and metre *are* the model's, with the message
*"a brief key_journey cannot steer it"*. Routing around the model is a hard refusal three layers up.

**Step 1 measured everything per piece and never reduced it.** All 17 mined files are keyed by named BWV.
`strands.yaml` is the only file in the project carrying explicit family min/max bands — 23 of them, all
about behaviour inside a chord window. Every form quantity a generator needs exists per named piece and in
**no pooled band anywhere**. The raw material is `arc.yaml`, which covers six preludes; nobody had ever
computed a range from it. Section 3 below is that computation.

**And the family's surface vocabulary is now dead code.** `line_cells.yaml`, `line_moves.yaml`,
`line_realise.yaml`, `line_habits.yaml` and `line_seam.yaml` are read by nothing that composes: their
loaders `load_cell_grammar`, `draw_habit` and `load_seams` are called only by `tests/solo_line_line_test.py`,
the superseded cell path (#0492). (`solo_line.py` imported the three without calling them until `eabf5113c`,
2026-09-22.) S21 (2026-09-20) replaced
a pooled surface grammar with per-slot tables measured on one piece; `solo_line_weave_grammar.py` says so
outright — *"One source only, and it is the MODEL's… Pooling those would describe no prelude."* The surface
went from pooled to per-model while the module kept the word "grammar" in its name. **That is R10 run
backwards, and it happened on the same day R10 was given.**

## 2. The contract

Three artefacts and a valve.

- **STUDY** — `data/mined/cello_preludes/`, written by `tools/mine_cello_prelude_*.py`, read by nobody
  except the promotion tools. Free to be per-piece; that is what analysis is.
- **RULES** — `data/grammars/cello_prelude/`, promoted from the mined files by a deliberate act, each file
  re-asserting its own published statistics at load and **rejecting a re-mine against a different
  population rather than adopting it silently** (the `close_shape.yaml` contract, `data/grammars/_readme.md`).
  A rule file may name no piece, and no number in it may be **one piece's coordinate**.
- **COMPOSE** — `src/composition_model/solo_line*.py`, which may read RULES and the drawn brief and nothing
  else.

**The acceptance test, and it is brutal: delete `data/models/cello_prelude/` and a cello prelude still
composes.** Today the composer cannot start. Put it in the gate as a test that constructs a plan with the
directory absent.

**A rule file may not name a piece.** Enforce mechanically: a test greps every file in
`data/grammars/cello_prelude/` for `bwv`, `BWV` and a four-digit catalogue number and fails on a hit,
excluding a `provenance:` block that names the population.

**"No piece's coordinate" is the half no grep can judge, so state what it means.** The first draft of this
section banned *any absolute bar number*, and S3.2 then made the family's tightest quantity exactly one —
**bars 5–8 for the first departure, whatever the total**. The two are not in conflict once the real
distinction is named: what is forbidden is a number that only means something inside ONE piece's own
numbering. "The close opens at bar 37" is 1007's bar 37 and is nothing at all in a 63-bar prelude; "the
first departure lands in bars 5–8, counted from the start" holds across 42, 63 and 88 bars and is the
measurement, not a coordinate. A bar COUNT — close length 5–8, pedal block 3–5, phase floor 3 — is never a
coordinate. The test that can be written is the grep; that a promoted number is scale-free is a **named
review-gate** (E007), and every entry in `form.yaml` carries the population it was measured over so the
question can be asked of it.

### 2.1 The objection this overrules, stated fairly

R4's own justification was: *"The devices are not recombined: with n = 3 and one instance of each device
per piece, there is no evidence that a mixed architecture works."* That is an **evidence** objection, not a
musical one, and it is correct as far as it goes: nobody has heard a prelude whose length came from one
piece and whose proportions came from another.

The operator has now overruled it twice (R9, R10). The safeguards that replace it are (a) the constraints
*between* quantities in section 3 — which are what stop a recombination being incoherent — and (b) the ear.
The measurement that made the objection look fatal, and does not, is in section 4: the five tables that
"cannot be pooled" collapse to three scalars once they are read at a common grain.

## 3. The FORM rules — computed, not assumed [MEAS]

Read from `data/mined/cello_preludes/arc.yaml` and `figures.yaml` over the six family preludes; R1's three
(BWV 1007, 1008, 1009) are the spec and the other three are a sanity envelope. **Every number is read or
derived, none estimated.** Promoted to `data/grammars/cello_prelude/form.yaml` by a new
`tools/mine_cello_prelude_form.py`.

### 3.1 What is INVARIANT — code these as laws, not draws

| law | evidence |
|---|---|
| **exactly 3 pedal blocks** (bass pedal, `harmony == pedal`, ≥ 3 bars) | 3/3 R1, and 1011 intro |
| **the close's first bar IS the third pedal block's first bar** | 3/3 R1 (bars 37 / 59 / 81), 4/6 family |
| **the apex sits INSIDE a home-dominant pedal block** | 3/3 R1, 5/6 family; `arc.yaml` computes the claim itself |
| ~~**apex pitch = MIDI 67 (G4)** — in G major, D minor AND C major~~ | **RETIRED 2026-09-23 (S12.7).** 3/3 R1 but 3/6 family (1010 F4, 1011 D#4, 1012 G5), and as a pitch it refused every piece in G or D. The register it named is `walk_top.yaml`'s band; the apex is its bar's chord's highest member inside that band |
| **final sonority spans exactly 24 semitones, bottom pc = top pc = tonic** | 4/4 of the family preludes that end on a chord |
| **phase 1 is the opening, the last phase is the close** | 6/6 |
| **the itinerary opens on the tonic and closes on the tonic** | 5/6 (1011 intro is an introduction and ends on v) |

### 3.2 What BANDS — draw within these

> **SUPERSEDED for the phase tiling and the length by §9 (ruling 2026-09-20).** `bars_per_phase` here is
> published as `[5.25, 8.8]` and the quantity is **bimodal with an empty interior** — 5.20 / 5.25 / 5.25
> against 8.80 / 9.45 / 10.11, and no prelude between. Drawing uniformly inside that band draws from a
> void, which is where most of §6.5's 54% rejection rate came from. §9 replaces the tiling with two
> archetypes and makes the length a product rather than a draw. **The other bands below are not
> withdrawn, but every one of them is now suspect in the same way and must be re-read for modes before
> it is trusted: a min–max is honest only where the interior is populated.**

**Every band below is the OBSERVED MINIMUM AND MAXIMUM, verbatim.** The first draft of this table wrote
several of them rounded to two decimals, and S0's build showed why that is not a readability choice:
rounding to the *nearest* hundredth produces a band that **excludes an observation** — the first pedal
block's 0.302 falls outside a 0.30 ceiling and the third block's 0.857 outside a 0.86 floor. The extremes
themselves are published instead, and the `rule` column below now quotes them.

| quantity | R1 per piece | rule |
|---|---|---|
| first departure from home | bars 5 / 6 / 8 (0.095 / 0.079 / 0.080) | **bars 5–8, whatever the length** — the tightest quantity in the set (the fractions spread 0.016). Code the bar form, not the fraction |
| final return home | 0.286 / 0.413 / 0.318 | `uniform(0.286, 0.413)` |
| home share of bars | 0.810 / 0.667 / 0.761 | assert `0.667 ≤ home/total ≤ 0.810` — the 1010/1011/1012 class R1 excludes sits at 0.341–0.462, far below, so the floor separates on evidence and not on a rounded margin |
| phase count | 8 / 12 / 10 | `randint(8, 12)`; assert `5.2 ≤ bars/phases ≤ 10.111` (the family band — 1011's intro at 5.2 and 1010 at 10.111 are the extremes, and the spec's own is 5.25–8.8) |
| phase length | pooled n=30 | histogram, six bins of width 0.025 **on the centres** 0.0625 / 0.0875 / 0.1125 / 0.1375 / 0.1625 / 0.1875, weights 9/8/5/7/0/1; normalise to 1.0, ×total bars, then **largest-remainder apportionment** — the bars handed out one at a time to the largest fractional remainders (§6.5: the first draft put the whole residue on the longest phase, which at this phase count pushed it outside the family's own band in one draw in six). **Floor 3 bars**; ceiling **0.148** — the largest spec phase that is not a dominant pedal — waived to 0.193 for the dominant-pedal phase alone |
| key regions | 4 / 6 / 4 | 4 or 6 (2 or 4 non-home) — an **enumeration**, never a range: 5 is not attested. **Hard constraint: reject any region whose signature distance from home > 1 or weber distance > 2** — that alone forces the {V, ii, vi, III, iv, v} vocabulary |
| pedal block placement | — | block 1 `uniform(0.0, 0.302)`, block 2 `uniform(0.357, 0.667)`, block 3 `uniform(0.857, 0.921)`; snap to bar lines, assert no overlap |
| pedal block length | 8 of 9 are 3–5 bars | `randint(3, 5)`, and **1 in 3** pieces gets one long block instead — 1009's 17 bars, 0.193 of the piece, which is the dominant pedal and the same phase the length ceiling exempts |
| home-dominant pedal | 5/6 family; 4 blocks over R1 | exactly one (optionally two), 4–17 bars, **any** of them starting in [0.5, 0.921] — the band is over every spec block, not one per piece, because 1008 carries two — **carrying ≥ 2 distinct chord roots above it** (the thinnest carries 2, the widest 8): a pedal under changing harmony, never a drone |
| close length | 6 / 5 / 8 bars | `randint(5, 8)` — stable across 42-, 63- and 88-bar pieces where the fraction is not. **Not** `arc.yaml`'s `close` array, which is a fixed 8-bar diagnostic window |
| figure window | 1/2 bar / none / 1/3 bar | with p ≈ 2/3 (2 of 3 spec, 4 of 6 family) give the piece a window, an exact metrical division of the bar that never crosses the bar line; otherwise **none**, and write a through-composed line (1008's case, a real negative at coverage 0.03) |

### 3.3 What does NOT band — do not invent a range

- **Apex position as a fraction**: 0.534 / 0.683 / 0.905, spread 0.371 on n=3. **The apex-inside-the-block
  law replaces it and reproduces all three fractions as a consequence.** The only honest positional claim
  is "in the second half".
- **Total bar count**: 42 / 63 / 88, gaps larger than any plausible band. Draw a length from the *genre's*
  own machinery (`genre_length.yaml` / the caller's scale), then derive every phase from the fractions —
  the family constrains the proportions, not the size.
- **Phase type ORDER**: only the first and last are fixed, and that is their own law — the opening names
  (`tonic_pedal_head`, `opening_statement`) and the closing ones (`close`, `tonic_pedal_close`,
  `dominant_pedal_to_close`) are each exclusive to their position, 6/6, and no interior phase carries one.
  Inside them there is no template: 1009 puts a `home_spin` at phase 5 between a `modulating_spin` at 4 and
  `sequence`s at 6 and 8.
- **Metre**: three observations cannot support a probability. Enumerate {4/4, 3/4}; never 12/8 (R1 refuses
  1012's texture).
- **Any confidence interval on anything above.** Every range is an observed min–max over 3 or 6 pieces, and
  must be read as "no member of the family lies outside this", never as an estimated distribution.

## 4. The pooling settlement — five tables collapse to four scalars

Full measurement in `cello_prelude.md` **S22**. The finding that reorganises it:

**The pieces do not have five independent per-piece tables. They have ONE per-piece scalar read through
five windows.** r(top hold rate, bass hold rate) = **+0.945** over the six preludes (+0.982 without the
1011 intro); r(bass hold, `clock.restated`) = **+0.783**. `top.window_motion.same` and `clock.restated`
are the same quantity measured twice.

| table | verdict |
|---|---|
| `top.by_bass_move` | BIMODAL — but the second mode is **untied**, not inverted, and the docstrings quote values the current mine no longer produces |
| `top.window_motion` | SCATTERED in class mix, POOLABLE in size — the table welds two quantities together |
| `top.window_gap` | SCATTERED in location, BIMODAL in shape (octave weave vs close weave) |
| `clock.strikes_*` | **POOLABLE once re-expressed at the BEAT** — the per-bar histogram was encoding 4/4-vs-3/4 as if it were a habit (spread 1.70× per bar, 1.31× per beat) |
| `weave` | POOLABLE at the window HEAD, SCATTERED below it |

**The grain question, answered both ways.** Re-measuring at a shared grain *fixes* the clock and *exposes*
the weave's head; it makes `window_motion` worse; and the gap never had a grain problem. The decisive
control against "it was simply never re-measured at a shared grain": BWV 1007 and 1010 are both 4/4, both
take a half bar as the window, land on the same fractions after re-expression — and still disagree by 0.29
on bass share and 0.39 on top share at fraction 3/4. **Same metre, same window, same grain, opposite
answers: the weave interior is per-piece for real.**

So the rules layer stores **four per-piece scalars** (§7's S4 added the fourth, `conjunctness`, PINNED
at 0.521 rather than drawn; this paragraph read "three" until 2026-09-21) — `hold` ∈ [0,1] given to
both strands and the clock, `weave_mode` ∈ {octave, close}, `tie` ∈ {tied, untied}, `conjunctness`
pinned — and **four family constants**: move size 4.1
semitones, pedal-strike multiplier 1.302, `opens_window` 0.42 (the MARGINAL; the clock needs the
conditional, #0491 and S5), and the weave head (chord-tone 0.92, bass
0.40, top 0.30). The gap's *centre* is a register decision that was never the family's to make.

**S22.7 point 7 converges with S21.9 from the opposite direction**: below the window head the family
constrains nothing, so the CELL decides — which is exactly what the failed weave experiment concluded.

## 5. PHRASING — mineable as grouping, never as articulation

Full design in `cello_prelude_phrasing.md`. The three facts that settle it:

1. **Velocity is the single value 127 in every note of all six preludes.** No dynamics exist to mine.
2. **`release_tick` is a flat 0.95 scaling of the notated length** (gates 92/183/274/365… against notated
   96/192/288/384…). Because the shortfall is a *ratio*, a gate-derived "breath" fires wherever the note is
   long — which is exactly where a phrase ends — and **would confirm any breath hypothesis by
   construction**. This is the S18.9 circularity trap, caught before it was built.
3. **Four silences in 193 bars.** BWV 1007 has none, and 651 of its 653 IOIs are identical. There is no
   distribution to fit.

What *is* mineable is the **joint**: the coincidence of harmonic arrival, figure change, bass event, rhythm
break, register event and restatement — and the coincidence test already exists, with a circular-shift
null, at `texture.yaml alignment_whole_part`. Nothing in the project currently occupies the 2–4 bar band
between the cell and the phase.

## 6. The engine change

### 6.1 The constraint that governs everything

**A piece's architecture is derived five separate times** — twice above the Form (`pinned_metre`,
`journey_labels`) and three times inside it (`body_bars`, `plan_spine`, `build_spans`) — and the five agree
today only because `drawn_model` is a pure function of `(slice, seed, mode)`. **That purity is the whole
contract and is the hardest constraint on any synthesis.**

The resolve-time hooks see **only** `(slice_name, seed, mode)` — no home key, no compass, no brief. So:

> `synthesized_plan(*, slice_name, seed, mode) -> SynthPlan` must be **pure and memoized on exactly that
> triple**, consuming one dedicated RNG stream in a fixed order. Anything key-, compass- or tempo-dependent
> is unreachable at hook time and would make the two resolve-time answers disagree with the three
> plan-time ones.

The existing asserts at `solo_line.py:131` and `:147` are the tripwire that catches impurity; keep them and
re-message them as the R10 determinism gate. (Since V1 build step 1 they are the weave engine's:
`WeaveEngine.plan_spine` and `WeaveEngine.build_spans` in `solo_line_weave_engine.py`, beside `_plan`'s
determinism gate.)

### 6.2 Blast radius: small

**`ModelPlan` is read nowhere outside `src/composition_model/` and `src/common/`.** The only other mention
in all of `src/`, `tests/` and `tools/` is `formal_planner.py:242`, which passes it through. `ModelPlan` is
a frozen dataclass assembled from typed parts, and `model_plan()` is its only constructor on this path, so
the swap is **a new builder returning the same aggregate**, not a new plan type.

### 6.3 The blocking sites

| file:line | today | must become |
|---|---|---|
| `solo_line_plan.py:55` | `drawn_model(slice, seed, mode)` picks one model file | `synthesized_plan(...)`, memoized on the triple |
| `solo_line_plan.py:39` | `model_files()` lists `data/models/<slice>/*.yaml` | `form_bands(slice)` reading `data/grammars/<slice>/form.yaml` |
| `solo_line_plan.py:95` | asserts the key path IS the model's | assert against the **synthesized** itinerary |
| `solo_line_plan.py:98` | asserts the metre IS the model's | assert against the synthesized metre |
| `solo_line_plan.py:103` | `ModelPlan(model=where…)` where `where` names a model file | a synthesized provenance label, e.g. `synth:<slice>#seed=<n>,<mode>` |
| `solo_line.py:86 / :90 / :108` | `pinned_metre` / `journey_labels` / `body_bars` each call `drawn_model` | each reads the memoized synthesis |
| `solo_line.py:211 / :217` | `_drawn` returns a raw YAML mapping | deleted — nothing downstream holds a raw mapping again |
| `brief_resolver_journey.py:97` | a brief `key_journey` silently overrides the Form | **decide, do not defer**: either refuse it for this Form, or let it win and drop the assert. Both are legal; leaving both is not |
| `domain_model_plan.py:46` | `transpose` = "the rise from the model's own tonic" | a synthesized plan has no source tonic — delete it or redefine it against the drawn home key |
| `domain_model_parts.py:77 / :93` | `PlanPedal.model_midi`, `PlanApex.model_midi` | rename to a register fact the synthesis can state (`seat_midi`), drawn from the family's register band |

Plus 13 non-blocking sites and two test files that assert `[42, 88]` and must become assertions about the
band and about purity.

### 6.4 What S2 found: the swap is NOT a new builder for the same aggregate [MEAS]

§6.2 said the blast radius is small because `ModelPlan` is a frozen aggregate with one constructor, so the
swap is "a new builder returning the same aggregate". Building S2 showed that is wrong, and the reason is
not architectural — it is that **more than half of `ModelPlan` has no piece-free source to build it from.**

Of its fifteen fields, the FORM rules of §3 supply **six** outright (`metre`, `arch`, `phases`, `regions`,
`pedals`, `block`) and the brief supplies two (`home_key`, `bars`, the latter once a length source is
chosen). Two more are partly supplied: `apex` gives its pitch (the ceiling law) and its window (the
dominant block) but not `climb`, `climb_start_bar`, `climb_semitones` or `climb_bars`; `close` gives its
bars and its span but not the final chord's inner intervals. And **seven have no family source at all**:

| field | why not |
|---|---|
| `bass`, `top`, `clock`, `figure`, `weave` | the five per-piece surface tables. **S4 and S5 are exactly the work of replacing them** — S22.7's three scalars and four constants, and re-pointing the Form at the pooled cell grammar |
| `devices` | the chains and period-2 runs at their own bars. `chains.yaml` is mined but nothing is promoted and §3 never reduced it |
| `phase_degrees` | `walk_degrees.yaml` carries it and is one of the eight files still keyed by named piece |
| `block_tile_end`, `PlanPedal.degree`, `transpose` | measured per piece, or (for `transpose`) meaningless without a source tonic, as §6.3 already noted |

**This re-orders the build.** S3's acceptance test — delete `data/models/cello_prelude/` and a prelude still
composes — cannot pass until S4 and S5 land, because until then the model file is the only source for the
surface. And the three hooks must NOT be re-pointed one at a time: `solo_line_plan.py:95-99` asserts the
brief's key path and metre ARE the drawn model's, so a synthesised metre reaching `pinned_metre` while
`model_plan` still reads a file makes every compose refuse. **Wiring is one atomic step, after S4 and S5.**

That is why S2 stops at `SynthPlan` rather than `ModelPlan`, which is in fact what §6.1 always named. The
architecture it produces is complete and gated; what it cannot do is fill fields whose data does not exist
yet, and inventing them would be the authored constant this whole document exists to remove.

### 6.5 Two things S2 measured that change §3 [MEAS]

**The residue rule was wrong at this phase count.** §3.2 said to round each phase share and put the residue
on the longest phase. With eight to twelve phases and a three-bar floor the residue is routinely several
bars, and giving them all to one phase pushed the longest phase outside the family's own 0.127–0.193 in
about one draw in six. It is now **largest-remainder apportionment** — the bars handed out one at a time to
the largest fractional remainders — which is the same intent without inventing a long phase the shares
never asked for. §3.2 is corrected.

**The acceptance rate is R4's objection, quantified: 407 of 1000.** Over five lengths and 200 seeds each,
drawing the family's quantities independently and holding the result to the family's own bands accepts
about two seeds in five. The rejections are not noise — they are the constraints of §2.1 doing the work
that R4's "one piece per composition" used to do. Two findings inside that number:

- Drawing a quantity before its constraint is visible is what a rejection usually is, not strictness.
  `bars_per_phase` ties the phase count to the length so tightly that **42 bars admit exactly one of the
  five attested counts and 88 bars admit three**; drawing the count against the open band 8–12 and testing
  afterwards threw away four fifths of the seeds. Moving that draw (and the close, the departure and the
  return) to where the length is known took acceptance from **17% to 41%**. The rule is now explicit in
  `SynthPlan`: the triple-pure half holds only what resolve time asks for.
- **The largest single rejection was the FLOOR of the longest-phase band** (0.127), which says every
  prelude has one phase of real weight. It looked like the one band here whose evidence would not survive
  the operator's ear — and **§6.6 shows it was the DRAW that was wrong, not the band**. Left on the record
  as how close a measured constraint came to being relaxed to suit a generator that was sampling it wrong.

### 6.6 The length is DRAWN, not handed over — operator ruling 2026-09-20 [MEAS]

> *"draw the length its own architecture admits instead of being handed one."*

`admissible_lengths(rules, lo, hi)` returns the lengths in a caller's range at which an architecture can
be built at all, and `draw_bars` picks from those. Only the length-only constraints are decidable there —
a phase count must exist, and a close length must exist that opens the last pedal block where the family
opens it — so the draw-level bands still reject; what it removes is every refusal that was arithmetic
about the length alone. **Over 30–120 bars, 60 of 91 lengths are admissible, and the admissible set is
42–101.** Bach's own 42, 63 and 88 are all inside it, which is the check that matters: a rule excluding
the pieces it was measured from would be describing something else. The floor of 42 is exactly 8 × 5.25,
the shortest piece the phase band allows, and 42 is BWV 1007's length.

**And the ruling immediately falsified a rule of §3.2.** Drawing the length dropped acceptance to 338 of
1000 — *lower* than handing over five hand-picked lengths, three of which were Bach's own and therefore
flattered the bands. Every new rejection was the longest phase landing *below* the family's floor, and the
cause is a real modelling error: **the phase-length histogram cannot be sampled independently and
normalised.** It pools thirty phases from pieces of 8, 10 and 12, so its own mean share is 0.099 — a
ten-phase piece. Draw twelve from it and the set sums to about 1.19; normalising divides every share by
that, and the longest lands near 0.116 where the floor is 0.127. **The phase count and the share
distribution are not independent, and sampling them as if they were makes every long piece flatter than
any prelude the family wrote.** The set is now drawn from the support its own band admits — the same move
the ruling makes one level up — and acceptance is **462 of 1000**, with the remaining rejections spread
across the home share, the away-region lengths and rounding at the longest phase rather than dominated by
one cause.

That also resolves the question §6.5 put to the operator about the longest-phase floor: it was not the
band that was wrong, it was the draw.

## 7. Build order, each with its gate

- **S0 — the form mine. BUILT.** `tools/mine_cello_prelude_form.py` →
  `data/mined/cello_preludes/form.yaml`, computing section 3 from `arc.yaml`/`figures.yaml`. **Gate:**
  `tests/analysis/cello_prelude_form_test.py`, 23 checks — the whole document re-derives (`build()` is run
  again over the two mined inputs and compared leaf for leaf, which catches a hand-edit, a re-mine that
  moves a number under an unchanged key, and a reduction changed but never regenerated); every law holds
  across the whole spec and accounts for all six family parts; every band contains its own observations and
  sits inside the family's; and **seven rejection fixtures** — a raised apex, a shortened pedal, a moved
  close, an itinerary ending on V, a narrowed final chord, an apex moved off the pedal and an opening name
  reused inside each break exactly one law and leave the others standing.
- **S1 — promote. BUILT.** → `data/grammars/cello_prelude/form.yaml` and, at M007, three companions:
  `form_arc.yaml` (the tonal arc), `form_phases.yaml` (the tiling and the close) and
  `form_pedals.yaml` (the blocks). **Only the SPEC band is promoted** — R1's three are the rule's
  population, and the family band stays in the mined file as the envelope; that the existing R7
  contract makes every entry declare `preludes:` out of exactly those three is the same constraint
  arriving from the other side. **Gates:** the R7 promotion test already walks every `*.yaml` here,
  so all four joined it unchanged (65 checks), and `form.yaml` is now one of its `_CORE_FILES`;
  `tests/analysis/cello_prelude_rules_piece_free_test.py` is the valve — no piece named as a mapping
  key or inside a `value`, with `preludes:`/`source:`/`note:` exempt as provenance the generator
  cannot read. (Since violin V1 build step 4 the valve runs over every slice that declares its
  population in a `_population.yaml` and refuses that file's `catalogue` -- the cello's is BWV
  1006-1012, the numbers it always refused -- and the R7 promotion test skips that `_`-prefixed
  declaration, which promotes nothing; since step 6 every slice a `solo_line` genre reads, its
  `plan_models:` and its `walk_grammar:`, must declare one; `violin_prelude.md` §11.7.) **Eight pre-R10 files were keyed by named piece** (`line`, `line_habits`,
  `line_seam`, `style`, `style_open_strings`, `walk`, `walk_degrees`, `walk_free`; `walk_free` came clean
  2026-09-25, its per-model downbeat grid stripped with the model plans, `cello_prelude_passage.md` S7.10,
  so seven remain); they are carried as a list that may only shrink — a file that comes clean fails until it is struck off — and S4/S5
  are what clear them.
- **S2 — the synthesis. BUILT, and it does NOT return a `ModelPlan` — see §6.4.** `synthesized_plan(slice,
  seed, mode) -> SynthPlan` is pure and memoized on the triple (`solo_line_synth`); the length-bound half
  is `draw_form` (`solo_line_synth_draw`), the tiling `synth_spans` (`solo_line_synth_spans`) and the band
  judgement `check_spans` (`solo_line_synth_bands`), over `FormRules` read by `solo_line_form_rules`.
  **Nothing is wired**: §6.4 says why wiring is one atomic step and why it is blocked. **Gate:**
  `tests/solo_line_synth_test.py`, 12 checks — the same triple always answers the same object, seed and
  mode both reach the draw, the tiling is deterministic in `(plan, bars)` so `plan_spine` and
  `build_spans` cannot disagree, the tiled regions ARE the itinerary the resolver was handed, every draw
  stays inside the attested metre / window / degree vocabulary, the window is as common as the family
  makes it, every tiled form obeys the five laws re-measured on realised bars, and three refusals fire by
  name (a length the proportions cannot describe, a close that places no block, a mode the family never
  wrote).
- **S3 — cut the model path.** Delete `data/models/cello_prelude/` from the compose path. **Gate:** the
  acceptance test — compose with the directory absent. **Still blocked, and now by less: §12 wired the
  FORM, so a model file supplies the five surface tables, the final chord's inner intervals and
  `block_tile_end`, and nothing else.** S4's engine swap and S5 are what remain.
- **S4 — the scalars. MEASURED AND PROMOTED; the engine swap is not done.** `tools/mine_cello_prelude_surface.py`
  → `data/mined/cello_preludes/surface.yaml` → `data/grammars/cello_prelude/surface.yaml`. Every S22
  number reproduces exactly, and three averaging disagreements with it are published side by side rather
  than resolved silently. **There are FOUR scalars, not three** — see below — and **`tie` is still
  BLOCKED, but no longer by the root grids.** `_READ_ROOTS` (2026-09-20) reads BWV 1010, 1011 intro and
  1012 to `_HAND_ROOTS`' own functional convention, each position flagged `firm` or `open`, and
  `chains.yaml` publishes them as `validation.read_roots`. What is left is `mine_cello_prelude_census.py`
  itself — scoped to three at its own `_FAMILY`, reading only `hand_roots`, and validated against
  hand-read spans for those three. That is a code change and a re-run, which is what S22.8 called *"the
  prerequisite"* — the analysis half is done. Replacing the five readers in the engine is deliberately
  NOT here: they sit in the surface path S21 half-rewrote and S5 finishes, and changing both at once in a
  coupled space is what the method exists to prevent. **Gate:** the R7 promotion test and the piece-free
  valve, both of which the new file joined unchanged.

  **The fourth scalar is the goal.** Operator, 2026-09-20: *"the goal is compound melody, no more, no
  less."* S14's blind Bob had already named its two halves — registral and metrical invariance — and the
  clock is the metrical one. The registral one is **`conjunctness`**, the share of the top's moves that
  are steps: it runs 0.112 to 0.521 across the family, 4.65x, the widest spread of any quantity on the
  top strand, and S22.7 could not set it. Its only top dial is `hold` (r = 0.692, r² = 0.48) and move
  size correctly went to a pooled constant, which left nothing choosing step against leap — so a
  generator built to S22.7 gives every piece the family's *average* conjunctness. **It is PINNED at
  0.521 by the same ruling**, the family's own maximum, rather than drawn: drawing it would draw a
  prelude that is not a compound melody at all. The first pinned rule in this layer.
- **S9 — the ARCHETYPES. BUILT (ruling 2026-09-20).** `tools/mine_cello_prelude_archetypes.py` →
  `data/mined/cello_preludes/archetypes.yaml` → `data/grammars/cello_prelude/archetypes.yaml`;
  `solo_line_archetype_grammar.load_archetypes` reads them and `solo_line_archetype.realise` draws
  one. **Gate:** `tests/solo_line_archetype_test.py`, 13 checks — the phases tile, the opening and
  close stay positional, the piece travels then comes home, the interior opens on the archetype's
  own device, the sequence count is exact, and **the two archetypes do not overlap in
  bars-per-phase**, which is the whole argument in one assertion: a generator whose output filled
  the family's empty gap would have reinvented the fault. Three refusals besides.
  **This renders S2's length machinery dead** — `admissible_lengths`, `draw_bars` and the
  feasibility intersections have no caller once the Form reads an archetype.
- **S10 — the DEVICES. MEASURED, PROMOTED AND BUILT; ON the compose path since the wiring (§12).**
  `tools/mine_cello_prelude_devices.py` → `data/mined/cello_preludes/devices.yaml` →
  `data/grammars/cello_prelude/devices.yaml`; `solo_line_devices.draw_devices` seats them and
  `solo_line_rules_plan.rules_plan` assembles a whole `ModelPlan` from the rules with the surface
  still borrowed from a model file. **Gate:** `tests/solo_line_devices_test.py` (29 checks — the
  region rule, the whole-shape rule, ten refusals) and `tests/solo_line_rules_plan_test.py`
  (14 checks — the two tilings, the two promoted bands, the devices, two refusals).
  **Until the wiring (§12) it was NOT on the compose path**: `_plan` in `solo_line.py` called `model_plan`,
  because §6.4's *"wiring is one atomic step, after S4 and S5"* still holds and S5 is not built.
  Building `rules_plan` found two faults in it that only running it could find — the key-region
  tiling dropped its final return edge, and it read the per-region `away_length_fraction` while
  ignoring `home_share`, so a 46-bar piece came home for 0.90 of its own bars.
- **S5 — restore the pooled surface.** Re-point the Form at the cell grammar (S21.9's synthesis), which
  makes `line_cells.yaml` and its four siblings live code again. **Necessary and NOT sufficient -- see S11.**
  A blind Bob read of an error-clean piece refuses it for having no figure at all, and the measurement
  behind him is categorical: 42 distinct bar contours in 42 bars against BWV 1007's 28, whose commonest
  covers ten. A weighted chain over an unheld figure still writes a different figure in every bar, so
  S5 needs a second half -- a drawn figure the piece HOLDS, the archetype ruling applied to the
  surface. Finding #0513.
  **THE SWAP IS BUILT; ONE PROBE SEED IN THREE COMPOSES (2026-09-21, `s/cello-wire`; landed with the
  wiring by the 2026-09-23 rescue, §12).**
  Re-pointing `WeaveEngine.build_spans` (`solo_line_weave_engine.py`; the Form's own `build_spans`
  until violin V1 build step 1 moved it) at `draw_line` is two lines and it refuses -- but NOT for the
  reason first written here, and that first reason is **REFUTED and must not be re-proposed**.

  **The register is not at fault.** The first diagnosis was that the rules-built plan hands the cell
  path windows too narrow for the family's vocabulary: 0.214 of composed windows sit five semitones
  or less above their bass. Asked of the family, **BWV 1007 writes 0.107 of its own figure windows at
  five semitones or less and BWV 1009 writes 0.307** (`top.window_gap.sizes`, both model files).
  Ours sits BETWEEN them. Bach writes narrow windows constantly; the question is what fills one.

  Three window classes refuse, and they are three different faults:

  1. **A ONE-SEAT window, where two rules contradict each other.** `solo_line_cell_offer.positions`
     allows a window whose roof IS its floor -- BWV 1009 writes one in 254 -- and
     `solo_line_clock.floors` then forbids a non-carrying window from touching the anchor. In a
     one-seat window every pitch IS the anchor, so the window offers nothing at all. **FIXED**: the
     exclusivity exists to separate two strands and a one-seat window has one, so it is left
     unconstrained exactly as an apex bar is.
  2. **`pedal_block` vocabulary handed to a window with no pedal under it -- the wiring's own bug.**
     `_ARCH` mapped the archetype's PEDAL phase kind straight onto the arch type `pedal_block`, and
     `line_cells.yaml`'s `pedal_block` cell is the leap-heavy arpeggiation Bach writes OVER a pedal:
     47 of its 57 shapes are one of two leaping four-note figures, which do not fit a three-seat
     window. **Both model files refute that mapping** -- BWV 1007's `pedal_on_I` (16-18) and
     `upper_reiterated_pedal_on_II` (31-36) both carry arch `home_stretch`, and the only span either
     file names `pedal_block` is the home-dominant block itself. **FIXED**: a pedal PHASE takes its
     tonal role and the BLOCK is overlaid where it actually sits. Seed 1005 then composes.
  3. **The CLOSE's own pool, still open.** `close/bar_line` holds three shapes (twelve of its
     fourteen mined cells are the single note `0|`), and in a 3/4 piece -- where the figure window IS
     one cell -- the chain asks that one cell to sound both the bass anchor and a roof eight diatonic
     seats above it. No shape can. A fourth, also open: a one-seat window reached across a 7-12
     semitone seam the family attests in 2 of 4 seatings.

  **S21.9's first half is built and kept** (`solo_line_cell_chain._steered`: the strands PREFERRED,
  never required). It moves a refusal one window earlier and no further, because the demand
  re-appears as the next window's own cell mask -- so a preference on the mask filter cannot express
  it and **S21.9's second sentence is the real mechanism**: the chain's state must carry the
  window's REALISED highest seat, weighted by `top.window_motion`, which removes the roof as a
  constraint instead of loosening it. That is a change to `solo_line_cell_weights.shape_matrices`
  (a third index), not to a filter.   **THAT SECOND HALF IS BUILT (2026-09-21), on the WEAVE rather than on the cell grammar** --
  `solo_line_weave_figure` with its `solo_line_weave_seats` companion, the hold length the genre's own
  `figure_hold_windows:` dial. It did not need S5 and does not supply it: the cell grammar is still
  read by nothing, and the pooled surface is still borrowed from a model file. What it changes is the
  half of the build order that was blocking the audition. **Gate:**
  `tests/solo_line_weave_figure_test.py`, 13 checks -- the figure opens on its bass and states no
  repeat, its profile reads off its seats on both scales, a held window writes the figure's own shape
  whatever its register, the strands stay at the window's ends and the interior within ONE seat, no
  held window restates the one before it note for note, `fits` never claims room the draw cannot use,
  a stretch runs the dial's length at the family's 0.200 and is laid only where every window can
  state the figure -- and five refusals besides. Numbers, and the three readings of "hold" the
  measurement killed, in S11.5; the constraint that now binds, in S11.6.
- **THE REPEAT-RUN LAW IS LANDED ON MASTER (2026-09-21, #0491).** Not a build item of its own — it is a
  style law across S5's territory. `checker/piece_checker_repeat_runs.py` states it over the finished
  piece (a pitch sounds three or more times running only on an OPEN STRING, 6 of 6 in BWV 1007/1008/1009
  against 0 of 2283 onsets on a stopped pitch; never more than three, 0 of 2283; a run of two is a SEAM
  event, 11 of 13) and `solo_line_weave_deal` satisfies it by construction. It removes the fault blind
  Bob refused an error-clean prelude on — repeat links per note fall from 0.1657 to 0.0203 against
  Bach's 0.0110, longest run 14 to 2, and the ear RELEASED it. `s/f0491-repeat` is gone because the
  work landed; do not go looking for it.
- **S4e's BAND WAS RE-DERIVED UNDER THE LAW, ONCE, and `[1007-C]` still refuses the piece (2026-09-22).**
  The operator ruled S4e's REFERENCE POPULATION mis-specified, not the law: a band read off every figure
  window measures a generator that does not exist, because the deal forbids a slot the pitch the slot
  before it sounded. `strands.yaml` now carries `harmony_stated.figure_slots_no_adjacency` beside the old
  table and both models promote `weave.rows` from it. What it cost Bach's own table is eight windows of
  BWV 1007 (8 of 84) and two of BWV 1009 (2 of 254) — and the eight took SIX chord tones and two
  non-chord tones out of slot 1, so the share went UP, 69/79 = 0.873 to 63/71 = 0.887, and the Wilson
  floor with it, 0.780 to **0.791**. The generator reads the new table and rises to 0.783.
  **`check_a_slot_states_the_chord_as_often_as_the_model_does[1007-C]` therefore still FAILS, by 0.007
  where it failed by 0.011.** The band is kept exactly as derived: the ruling's own guard-rail is that
  whatever the corpus yields is the number, and a re-derived band that still refuses the piece is a
  finding, not a licence to adjust. *(It went green on 2026-09-23 in the generator, with this band
  untouched -- the next bullet.)*
- **THE STRAND GATE'S RED WAS THE CLOCK, AND BOTH `[1007-C]` REDS ARE GREEN IN THE GENERATOR (2026-09-23,
  #0491, `s/f0491-chord`).** The mechanism that stood here -- `_strand_slots` drawing one slot weighted
  by eight `bass_share` values, 0.579/1.368 -- was REFUTED: `_strand_slots` never weight-draws slot 0;
  it is forced where the clock pinned the window and excluded otherwise. The clock pins only a
  CARRYING window and pinned it at `opens_window` = 0.524, the MARGINAL over every window, clear ones
  included. The rate a carrying-only pin needs is the conditional: of Bach's no-adjacency windows that
  carry the anchor, **39 of 62 open on it in BWV 1007 (0.629) and 87 of 157 in BWV 1009 (0.554)** --
  the same counts whether the anchor is read as the census's bar anchor or the chord window's lowest
  pitch. The chord gate's slot 1 was the same population read twice: our windows narrower than a
  fourth came from a `window_gap` still read over EVERY window, and every such BWV 1007 window
  restates a pitch inside itself (4 of 4), so the generator filled them with a filler forced onto a
  non-chord step. One event, one population: `strands.yaml` `figure_level_no_adjacency` and
  `voices.yaml` `filler_seats_no_adjacency` now carry the per-window statistics over the ruled
  windows, and both models read the clock's pin, the two strike histograms, the filler's seat split
  and the roof's window gap from them. Strand slot 0 **0.445 -> 0.518** (floor 0.465), chord slot 1
  **0.783 -> 0.804** (floor 0.791); `tests/solo_line_weave_test.py` 4 failed -> 2, both `[1009-F]` and
  older than #0491. No band, no test. Blind Bob refused both pieces and the same seeds at the base, on
  the same two faults -- the figure's hold and the register's arch (S11, S11.6) -- which fault-scoped is
  a pass for this change; the quotes are in #0491.
- **WHAT #0491 LEAVES, none of it a new finding (2026-09-23).**
  1. **`[1009-F]`'s slot 0 is a per-NOTE row read by a per-WINDOW gate.** BWV 1009 sounds 281 notes at
     slot 0 over 252 windows -- its double stops -- so `bass_share` 0.391 and `top_share` 0.27 are
     shares of notes, while the generator writes one note per slot and the gate counts windows. Bach's
     own per-window share of slot 0 as the lowest note is 110/252 = **0.4365**. Under the conditional
     clock the generator writes 0.452 against a band [0.335, 0.451], and the top, crowded off the slot
     the bass now holds more often, 0.220 against [0.221, 0.326] -- both a hair outside, inside a
     check already red at slot 2 (0.188 against [0.084, 0.168]). The band is not the knob and was not
     touched; the mismatch is between what the mine counted and what the gate's docstring says it
     counted.
  2. **The roof is the chord-statement deficit's main cause, and it is a design item.** Measured at the
     base `a83280f0c` over every slot of 1007, our free windows state the chord 0.722 of the time (the
     gate's own reading) against Bach's 0.791 (no-adjacency windows, the mine's functions); the TOP
     accounts for four fifths of the gap -- a chord tone 0.72 of the time per note against Bach's 0.94
     -- while the filler matches (0.670 against 0.686). `solo_line_top` draws a roof that is non-chord
     0.42 of windows against the model's 0.195. S13.8 laid the whole excess on
     the unspendable seventh; that accounts for 0.235, not 0.42. The rest is the class-first chain: the
     roof inside a bar draws the POOLED window-to-window class table (step 0.301), where Bach's top
     steps 0.190 inside a bar and 0.415 at bar lines (0.145 / 0.398 in 1009), so the inside table
     double-counts the bar-line moves `by_bass_move` already governs; and at a bar line Bach's top
     steps onto a chord tone 17 of 17 times (1007) where ours lands non-chord 0.52 of them (by the
     roof's own member label). Class and member are drawn as two factors and Bach ties them.
  3. **The filler draws from the whole-slot function counts.** `stat_slots` counts the function of
     EVERY note at a slot, strands included; the filler reads it as the filler's own, and
     `solo_line_weave_seats`' docstring said the opposite until today. Applied to Bach's own windows the
     rule over-states the filler where the strands are chordal (1007 slot 4: 0.761 against Bach's
     inner 0.633) and under-states it elsewhere (1009 slot 0: 0.791 against 0.934).
  4. **The S22 family constant `surface.yaml` `clock.opens_window` 0.436 is still the MARGINAL.** It is
     not on the compose path; before S4 wires it, it must be re-read as the conditional. The surface
     and census mines cannot re-run until the slice's stamps agree (`census`/`arc`/`chains`/`plan` carry
     2026-09-17; `strands`/`voices`/`implied_harmony` 2026-09-21).
  5. **One opening rate for pedal and free windows.** Carrying pedal windows open 24 of 40 and free
     ones 15 of 22 in BWV 1007, but 53 of 79 against 34 of 78 in BWV 1009. Recorded, not split.
- **S6 — M5, phrasing.** Per `cello_prelude_phrasing.md`.

Audition after S3 and again after S5: checker (E010) → blind Bob on the `.note` → Chaz → the ear.

## 8. What the goal requires that this does not address

- **No confidence anywhere.** n = 3, or 6 with an envelope. Every band is an observed min–max. The project's
  own floor for a pooled length distribution is 16 movements (`genre_length.yaml`); this family is a fifth
  of that. The honest form at this n is **enumerated attested alternatives plus the constraints between
  them** — draw a mode, never an average — and what makes that different from R4 is that the quantities are
  drawn *independently and recombined*, which is precisely what R4 forbade.
- **`tie` rests on three pieces**, and 1007's own table carries no signal at n=40 (G = 5.12, p = 0.275).
  Re-mining `top_anchors` over the full six-piece slice is the prerequisite for coding it.
- **`hold` is measured, not explained.** It correlates with nothing else tested. One number, not five
  tables — but still a number the family cannot derive.
- **Doc drift, now on the record and owed by whatever commit touches this code**: the `by_bass_move`
  docstrings in `solo_line_top_tables.py` and `domain_top.py` (lines 15, 124) and S13.3's table all quote
  values the current mine no longer produces, and four of S13.3's five rows cite pieces that carry no
  `top_anchors` block at all.
- **A coherent architecture is not a good one.** Nothing here says a recombined form is musical. That is
  Bob's question and then the operator's, and it cannot be answered before S3 renders.
- **Nothing in this document has been heard.**

---

## 9. ARCHETYPES — the genre has TWO coherent forms, and a piece draws one (ruling 2026-09-20)

> Operator, after reading §3–§6: *"we've spent several hours trying to fit approaches to statistics and
> failed often. the current pieces are worse than the simplistic ones we started with yesterday. are we
> over-engineering? ... we have 6 cello preludes. we want to understand their vocabulary, grammar, etc,
> knowing that they are cut from the same cloth but very different clothes. i think that statistics is
> not the efficient approach."*
>
> Ruling, in two parts: **"the genre has N coherent form-archetypes, draw one and realise it"**, and —
> on which feature to split them by — **"more musical"**.

**This section supersedes §3.2 for the phase tiling and the length.** §3.1's laws stand entirely; so do
§2's valve, §6.1's purity contract and the S0/S1 promotion chain. What it retires is the idea that a
piece is assembled by drawing each quantity from its own band and hoping the result coheres.

### 9.1 Why the bands could not work, in one number [MEAS]

**Bars per phase, all six, sorted: 5.20, 5.25, 5.25 ‖ 8.80, 9.45, 10.11.** The distribution is bimodal
and the gap between 5.25 and 8.80 **contains no prelude at all**. §3.2's promoted band is `[5.25, 8.8]`,
drawn from uniformly — that is, drawn overwhelmingly from the void.

Three consequences follow, and all three were visible before this section was written:

- **The 54% rejection rate was the model discovering its own incoherence**, not the family being strict.
  §6.5 recorded the rate as a quantity to improve, and improved it twice (17% → 41% → 46%). It was a
  verdict on the method, and reading it as a parameter is the error this section exists to correct.
- **A "band" over a bimodal quantity is not a weak measurement, it is a wrong one.** Every other §3.2
  band is suspect for the same reason and must be re-read for modes before it is trusted; a min–max is
  honest only where the interior is populated.
- **Bob's refusal of the woven surface names the same failure from the other end**: *"there is no
  figuration. The piece has a bar-by-bar chord plan and a register arch, and then fills each bar with
  sixteen unordered notes."* Sixteen unordered notes is the output signature of satisfying marginals —
  every histogram hit, no gesture anywhere.

### 9.2 The two archetypes [MEAS]

Split on the **sequence** — a multi-bar melodic sequence, `definitions.md`'s own term — because the
ruling asks for the audible feature rather than the proportion. The count is binary across all six:
**0, 0, 4, 4, 0, 0.** No prelude writes one, two or three.

| | preludes | phases | bars each | sequences | opening | close |
|---|---|---|---|---|---|---|
| **`spun`** | 1007, 1008 | 8, 12 | **5.25, 5.25** | 0 | head pedal / statement | dominant pedal |
| **`sequential`** | 1009, 1010 | 10, 9 | **8.80, 10.11** | 4 | statement / head pedal | tonic pedal |

**Three independent features agree on one 2–2 split**, and each archetype is attested twice rather than
once. Phase length is now a PROPERTY each archetype carries, not the thing that defines it — which is
what the ruling bought: a definition you can hear, and a proportion that follows from it.

The **opening** cuts across both 1–1, so it is a free choice inside an archetype and not part of it.
That factorises: two archetypes × two openings, and every combination is attested.

The excluded pieces corroborate rather than contradict. 1011's intro sits with `spun` at 5.20; 1012 has
`sequential`'s long phases at 9.45 but no sequences, and it is the 12/8 texture R1 refuses. **Under the
ruling 1012 belongs to `spun`, where it is the one member whose phase length disagrees** — recorded here
rather than smoothed away, because it is the price of splitting on the audible feature and it is worth
paying.

### 9.3 An archetype scales by adding PHASES, never by stretching them [MEAS]

Length is the product, exactly, in all six:

| 1007 | 1008 | 1009 | 1010 | 1011 intro | 1012 |
|---|---|---|---|---|---|
| 8 × 5.25 = **42** | 12 × 5.25 = **63** | 10 × 8.80 = **88** | 9 × 10.11 = **91** | 5 × 5.20 = **26** | 11 × 9.45 = **104** |

`spun`'s two members are 42 and 63 bars at an **identical** 5.25 bars per phase: the longer piece is not
a stretched shorter one, it has four more phases of the same size.

**This answers R4's objection and narrows it.** R4 held that *"block lengths do not scale with the piece
(5 / 4 / 17 bars against 42 / 63 / 88), so there is no measured basis for stretching an architecture"* —
right that stretching is unfounded, wrong that nothing scales. The basis is here, and it is not
stretching.

**So the LENGTH IS NOT DRAWN.** It falls out of the archetype and its phase count, which retires
`admissible_lengths`, `draw_bars` and the whole feasibility apparatus of §6.6 with them. The operator's
earlier length ruling — *draw the length its own architecture admits* — is satisfied in a stronger form
than it asked for: the architecture does not admit a length, it **determines** one.

### 9.4 The grammar inside an archetype [MEAS]

Four rules, each holding 4/4 across the complete preludes:

1. **Travel, then home.** Every `modulating_spin` precedes every `home_spin`. The same fact the key
   itinerary states as first-departure and final-return, seen at the phase level.
2. **The first interior phase is the archetype's own device** — a spin in `spun`, a sequence in
   `sequential`.
3. **The opening and closing vocabularies are positional** (already §3.1's `positional_phase_vocabulary`
   law, 6/6): no interior phase carries an opening or a closing name.
4. **The close opens on the last pedal block** (§3.1, 3/3 spec), and WHICH pedal is the archetype's:
   `spun` closes over the dominant, `sequential` over the tonic.

Interior vocabularies, pooled per archetype:

- **`spun`** — `modulating_spin` 5, `home_spin` 6, three interior pedals (`pedal_on_I`,
  `pedal_on_IV_of_v`, `dominant_pedal`), one `spin_in_V` and one `upper_reiterated_pedal_on_II`.
  Sixteen interior phases, no sequences.
- **`sequential`** — `sequence` 8, `modulating_spin` 3, `home_spin` 2, `dominant_pedal` 1, `spin_in_iii`
  1. Fifteen interior phases, and the sequences are interleaved with the spins rather than blocked.

### 9.5 What an archetype carries, and what realising one means

An archetype is a whole SHAPE, abstracted from the preludes that attest it and naming none of them —
which is all A003 and §2's valve ever asked for. **The purity concern and the coherence concern are
different, and dissolving the pieces into marginals answered the first by destroying the second.**

It carries: the phase-count range, the phase length, the interior device vocabulary with its counts, the
attested openings, the closing type and its pedal degree, and the key-itinerary shapes attested for it.
It does NOT carry any per-piece surface table — the five S22 tables and the four scalars of §7's S4 stay
exactly where they are, which is what keeps this from being R4 again.

Realising one: draw the archetype, draw a phase count inside its range, take the length as the product,
lay the interior out under §9.4's grammar, then put it in the drawn key and hand it to the surface.

### 9.6 What this does not address

- **Two archetypes is what four preludes support, and no more.** Each is attested twice. If the ear
  wants a third kind of prelude, the family does not contain one — that would be composition, not
  measurement, and it would have to be declared as such.
- **`spun` holds 1012 uncomfortably.** Splitting on the audible feature puts a 9.45-bar-per-phase piece
  in the 5.25 archetype. R1 excludes 1012 anyway, so nothing is composed from it, but the tension is
  real and belongs on the record rather than in a footnote.
- **The interior ORDER is a vocabulary with four rules, not a template.** §3.3's refusal of a phase-type
  template stands: 1009 puts a `home_spin` at phase 5 between a `modulating_spin` at 4 and sequences at
  6 and 8. What §9.4 adds is that the vocabulary and the counts are per ARCHETYPE, which is what the
  pooled version could not say.
- **Nothing here has been heard**, and the point of the ruling was that the last thing built was worse
  than the simple thing before it. That is Bob's question and then the operator's, and this section is
  owed a piece before it is owed any more measurement.

---

## 10. The HARMONIC DEVICES — what a sequence is in chords (ruling 2026-09-20)

S9 made the form drawable and the wiring immediately found a hole. `ModelPlan.devices` carries the
drawn piece's period-2 runs **at that piece's own bar numbers**, so a form realised at other bars has
nothing to put there, and §6.4 had already recorded that nothing piece-free supplies them. The
operator's instruction was *"do the device reduction"*, and this is it.

**Why it could not simply be dropped.** The piece composed on the current path to answer *"let me hear
one"* came back warned for **nine distinct pitch classes in forty-two bars** — harmonic monotony, on
a path that still HAS its devices. Removing them is the most likely way to make that worse. A
falling-fifth chain is what walks the harmony into new keys; without one the walk has nowhere to go.

### 10.1 Two objects share the word "sequence" and this section measures the second [MEAS]

- A **melodic** sequence is a multi-bar melodic pattern. `arc.yaml` names a PHASE by it, and §9's
  archetypes split on how many a piece has (0 or 4).
- A **harmonic** device is a **period-2 run**: two root-motion classes alternating down a chain of
  chords. That is what `ModelPlan.devices` holds and what the walk reads as link classes.

**They are not the same object.** BWV 1009 writes four of the first and six of the second, and its
runs fall in every phase type *including the opening*. Reading one for the other would put a
harmonic pattern where a melodic one belongs, and the two counts disagreeing is the evidence.

### 10.2 The law: every run turns on a falling fifth — and then it did not [MEAS]

**It held 10 of 10** over the three hand-read preludes. On 2026-09-20 `_READ_ROOTS` added machine-read
grids for BWV 1010, 1011 intro and 1012, and the law now reads **17 of 19 — 10/10 hand-read, 7/9
machine-read** — with the falling fifth the first of the two links in **12**.

**Both counterexamples are BWV 1010's, and one of them is firm at every root.** Bars 21–25 alternate
the vii°7 of C minor with its iv over a bass descending G–F–E♭–D–C–B; the functional roots are
**G F G F G**, a falling step against a rising step, and the run holds no fifth at all. That is not a
reading artefact — every position in it is flagged `firm`, the diminished sevenths are complete, and
bar 26 states the G7 outright. The other counterexample (47–52, `rising_third`+`rising_step`) walks
through two `open` readings and is the kind a musician should settle.

So the spine is what **17 of 19** runs turn on, not a fixed part of the object. Draw it and a partner:

| partner | runs (all six) | runs (hand-read three) |
|---|---|---|
| `rising_step` | 9 | 5 |
| `rising_fifth` | 5 | 1 |
| `falling_third` | 3 | 2 |
| `falling_step` | 3 | 2 |
| `rising_third` | 1 | — |

Five partners over nineteen runs, four of them already in the verified three. That is an enumeration
drawn in proportion to what the preludes wrote, not a distribution fitted to them — the same
discipline §9 applies to the phase-length pools.

### 10.3 The archetypes differ sharply here too [MEAS]

| | preludes | runs | bars each | chords | one run per | share of bars |
|---|---|---|---|---|---|---|
| **`spun`** | 1007, 1008, 1011 intro, 1012 | 10 | 4–9 | 5–10 | 23.5 bars | **0.247** |
| **`sequential`** | 1009, 1010 | 9 | 5–10 | 5–10 | 19.89 bars | **0.363** |

**`sequential` is a third of its bars by device coverage where `spun` is a quarter** — still the
sharpest difference between the two forms after the phase length itself, and still an independent
one: §9 split them on *melodic* sequences and they separate again on *harmonic* density without being
asked to. **The gap narrowed when the population went from three preludes to six**: on the hand-read
three alone it read 0.511 against 0.219, so half of that separation was one prelude's.

**And a run is about ONE PHASE long, in both.** `spun`'s runs are 4–9 bars against its 5.25-bar
phase; `sequential`'s are 5–10 against its 8.8. The harmonic device and the phase tiling are the same
length scale, which is why dropping devices would have left each phase with nothing moving inside it.

### 10.3a What the machine-read grids are worth, stated as a number [MEAS]

`_READ_ROOTS` holds **170 positions** over the three: 139 `firm`, 31 `open` (18%), the open ones
clustering on the chromatic bars exactly as the calibration predicted.

| | positions | firm | open | open *inside* a period-2 run | disagrees with M2 |
|---|---|---|---|---|---|
| BWV 1010 | 51 | 43 | 8 | **3** — 47:1, 51:1, 56:1 | 0.275 |
| BWV 1011 intro | 26 | 22 | 4 | 0 | 0.308 |
| BWV 1012 | 93 | 74 | 19 | **2** — 16:1, 87:1 | 0.290 |

**Five positions in total are both uncertain and load-bearing.** That is the short list worth a
musician's time, and it is the whole reason the readings carry a flag instead of a silent guess.

**The reader was not simply echoed.** The machine-read grids disagree with M2's primary root on
0.275–0.308 of positions — *inside* the hand-read band of 0.167–0.354 (1009, 1007, 1008). A reading
that had deferred to M2 would sit well below it.

### 10.3b WHERE a run sits — measured, and it refuses the obvious answer [MEAS]

§10.4 used to flag this as the one thing the reduction did not measure, and named the honest first
rule: *any interior phase may carry one*. Asked of the data, **that is wrong, and wrong sharply.**

| against the prelude's own phases | | against its key regions | |
|---|---|---|---|
| fills a phase exactly | **1 / 19** | lies inside ONE region | **14 / 19** |
| stays inside one phase | 7 / 19 | crosses a key boundary | 5 / 19 |
| starts where a phase starts | 4 / 19 | starts where a region starts | 3 / 19 |
| ends where a phase ends | 4 / 19 | ends where a region ends | 1 / 19 |

**A device is a HARMONIC object, not a phrase object.** It lives inside one key and is not aligned to
the phrase tiling at either end — the first bar of a run falls in an excursion 10 times, a home
stretch 5, an opening 3 and a pedal block once, across seven different phase names. Had the
generator been built to the flagged assumption it would have aligned a run to a phase, which the
family does 1 time in 19.

**The five that cross start so late in their own region that they cannot do otherwise** — each begins
in the last third of its region and lands in the next key. Two of them could not have fitted at all
(BWV 1008's 25–30 over a two-bar region, BWV 1009's 12–20 over a six-bar one). So the generative
rule is *seat a run inside a key region*, and the five are what that rule declines to write.

### 10.3c A device is drawn WHOLE, and only if it can be laid [MEAS]

Its two classes, its length in bars and the bar OFFSETS of its chords are one record. Drawing a
length from [5, 10] and a pair from a histogram would compose a device nobody wrote — the
`bars_per_phase` fault of §9 one layer down. The promoted pool holds each run once, so drawing
uniformly from it draws in proportion to what the family wrote.

**Only a run whose chords fall one to a bar can be laid at all**, because `PlanDevice` holds one
chord per bar (S8.11): **`sequential` 9 of 9, `spun` 4 of 10.** The six that cannot are BWV 1012's
12/8 half-bar and BWV 1008's 3/4 showing through, and they wait on the beat-3 clock (S3c) rather
than being quietly dropped.

### 10.4 What this does not address

- **`sequential` now rests on TWO preludes, one of them machine-read.** BWV 1010's grid is
  `_READ_ROOTS`, unverified by a musician, and both runs that break the §10.2 law are its. The entry
  in `data/grammars/cello_prelude/devices.yaml` names its `hand_read` subset so a later reader can
  see which half of the population was checked.
- **`tie` is still blocked, but not by the grids** — see S4 in §6. What remains is widening
  `mine_cello_prelude_census.py`, which is scoped to three at its own `_FAMILY` and reads only
  `chains.yaml`'s `hand_roots`. That is the next task, and it is code plus a re-run.
- **Whether two runs may overlap is still not measured.** §10.3b says where one sits; the generator
  declines to overlap them, which no measurement yet supports or refutes.
- **`spun` draws from four shapes.** The other six of its ten change chord inside a bar and cannot be
  laid until S3c's beat-3 clock exists. Four real shapes is an honest enumeration and a thin one.
- **Nothing here has been heard**, and it is the third section in a row to end that way. The device
  reduction exists so the archetype can be wired; the wiring is what produces a piece.

## 11. THE FIGURE IS NOT HELD — blind Bob, and the number behind him (2026-09-21) [MEAS]

§10 ended *"nothing here has been heard"* for the third section running. So an error-clean piece was
composed off this branch and read blind — seed 1006, 42 bars, 659 notes, **0 errors, 0 warnings**, 10
pitch classes — and refused. Bob's fault, above every other he named:

> **There is no figure.** Bars 1–41 never restate a shape. [...] the piece has no memory, no argument,
> and no reason to be forty-one bars long rather than ten or a hundred.

### 11.1 He is right, and it is categorical rather than a matter of degree [MEAS]

Each bar reduced to its sequence of interval SIGNS (`+` up, `-` down, `=` repeat):

| | bars | notes/bar | distinct contours | commonest contour's share |
|---|---|---|---|---|
| **ours, seed 1006** | 42 | 16 | **42 / 42** | **0.024** — one bar |
| **ours, seed 1001** | 88 | 12 | 87 / 88 | 0.023 |
| BWV 1007 | 42 | 16 | 28 / 42 | **0.238** — ten bars |
| BWV 1009 | 88 | 12 | 37 / 88 | **0.182** — sixteen bars |
| BWV 1010 | 91 | 8 | 25 / 91 | **0.604** — fifty-five bars |

The first two rows are **matched to the third and fourth on both bar count and notes per bar**, so
this is not an artefact of contour length. At 42 bars of 16 notes Bach reuses his commonest contour
ten times and we reuse ours never. BWV 1010 writes one seven-note contour in 55 of its 91 bars.

**And the obvious measure does not separate us from him.** On exact semitone intervals Bach is 40 of
42 distinct where we are 42 of 42 -- no separation at all; his commonest bar appears twice. The whole
difference lives in the signs. So the finding is sharper than "he repeats a bar":

> **A figure is a CONTOUR that persists while its intervals change.** Bach holds the shape -- which
> way each semiquaver goes -- and lets the chord re-voice the sizes underneath it. We hold neither.

Which is what Bob asked for without having the numbers: *"fix a single semiquaver shape [...] and
hold that shape constant for the whole piece, re-voicing it bar by bar to the changing harmony, so
that what the listener hears changing is the chord and the register, never the pattern."* A later
session must not re-measure this on exact intervals and conclude there is no case.

### 11.2 The root is the same one §9 was given to fix, one level down

`line_cells.yaml` is, in its own loader's words, *"per (phase type, bar position), how often the
FAMILY wrote each shape there"* — **a marginal**. A piece that draws a fresh shape at every window in
proportion to it reproduces the family's average bar and destroys the single thing that made each
source a piece: Bach picked a figure and held it.

That is exactly the `bars_per_phase` fault §9 exists to answer. Six preludes are six decisions, not a
sample; a band over them drew from a void, and the ruling was *"the genre has N coherent
form-archetypes, draw one and realise it"*. **The same is true of the figure, and nothing in the
build order says so yet.**

### 11.2a The same thing at the GENERATOR's own unit, which is the number to build to [MEAS]

A `Shape` here is already a contour -- onsets plus a PROFILE TOKEN per interval (0 repeat, 1 step, 2
leap). Asked in that alphabet over each piece's own figure window, against a Bach prelude matched on
bar count AND notes per bar:

| | window | windows | distinct SHAPES | commonest shape's share |
|---|---|---|---|---|
| ours, seed 1006 | 8 notes | 82 | **80** | **0.024** |
| BWV 1007 | 8 notes | 80 | **38** | **0.200** |
| ours, seed 1001 | 4 notes | 262 | **90** | **0.061** |
| BWV 1009 | 4 notes | 256 | **34** | **0.203** |

> **Bach's commonest window shape covers one window in five -- 0.200 and 0.203, two preludes, two
> metres, two grains, the same number.** Ours covers one in forty and one in sixteen, and where he
> uses 34-38 distinct shapes we use 80-90 over the same count of windows.

A spine, not a band. **The grain must be the piece's own figure window**: measured over a fixed
four-note window instead, the separation collapses and inverts -- our seed 1006 reads 0.134 against
BWV 1008's 0.093 -- because four notes cut BWV 1007's eight-note figure in half. #0513 carries that
control so a later session does not reach for a fixed window and conclude there is no case.

### 11.2b The principal shape runs in STRETCHES, which refutes the obvious fix [MEAS]

A share of 0.200 is not enough to build to -- a p = 0.2 coin flip per window would also produce it.
Where the principal shape's windows actually fall:

| | window | its windows | runs of CONSECUTIVE windows | mean run |
|---|---|---|---|---|
| BWV 1007 | half bar | 16 / 82 (0.195) | **8, 6, 2** -- windows 0-7 are bars 1-4 | 5.33 |
| BWV 1009 | beat | 52 / 258 (0.202) | **23, 6, 5, 5, 5, 2, 2, 2, 2** | 5.78 |
| BWV 1010 | whole bar | 44 / 107 (0.411) | **22, 8, 6, 4, 2, 1** | 6.29 |

> **It is never scattered. It runs in STRETCHES -- mean 5.3 to 6.3 windows in all three, longest 8,
> 23 and 22 -- and BWV 1007's first stretch is its opening four bars entire.**

So boosting one shape's weight to win a fifth of windows would reproduce the share and none of the
music: it scatters the figure where Bach holds it. A mean run of 5.3-6.3 windows is about half a
phase. Read at a FOUR-note window BWV 1010 instead looks like sixty-two runs of one, which is the
window cutting its eight-note bar figure in half -- one more reason the grain must be the piece's
own. #0513 carries the design this points at.

### 11.3 What this does to S5

S5 is *restore the pooled surface*, and S21.9's synthesis is to keep the cell as the generator and
make the strands WEIGHTS on it rather than targets. That synthesis is about the STRANDS and it does
not address this: a weighted chain over an unheld figure still writes a different figure in every
bar. **S5 as written is necessary and not sufficient**, and the missing half is a drawn figure that
the piece holds — the archetype ruling applied to the surface. Filed as **#0513**, which carries the
repro and the table.

### 11.4 One of Bob's claims was checked and did not survive

He also reports at high confidence that bars 15 and 38–41 are **unplayable** — adjacent semiquavers
two octaves apart, *"the hand cannot be in two positions at once"*. This looked like the ear-check
the `max_leap` excision (operator, 2026-08-31) left owed, so it was measured before being believed.
**Bach writes the same geometry**: his largest adjacent leap is 27 semitones (BWV 1010) against our
29, and his over-a-twelfth share runs to 0.034 against our 0.029 — ours sits *inside* the family
range. So there is no case to reinstate a physical leap ceiling on this evidence, and the excision's
owed ear-check reads asked-and-answered. What Bob is most likely hearing is *where* our leaps fall —
bunched at a climax he separately says is *"simply abandoned"* — not how far they go.

### 11.5 What was BUILT, and the three readings of "hold" the measurement killed [MEAS]

**Built (2026-09-21, #0513's operator ruling taken end to end).** A piece draws ONE principal figure
and holds it over stretches. `solo_line_weave_figure` owns it, `solo_line_weave_seats` is its M007
companion, and the hold LENGTH is the genre file's `figure_hold_windows:` — the operator's dial,
defaulted to 6, the family's own mean run. The COVERAGE is not a dial: the spine 0.200 spaces the
stretches, so a longer hold means fewer of them and the family's share is reproduced at any setting.

**The numbers, measured with `tools/probe_figure_hold.py` at each piece's own figure window** (the
tool reproduces this document's own reading of the surface before the change, 0.024 in runs of one on
seed 1006, which is what makes it an instrument rather than an opinion):

| | pieces | commonest shape's share | mean run | longest run | distinct shapes |
|---|---|---|---|---|---|
| BEFORE | 5 seeds | 0.012 – 0.111 (mean 0.049) | 1.00 – 1.16 | 1 – 3 | 78 – 90 |
| AFTER | 12 seeds | 0.024 – 0.232 (mean 0.151) | 1.00 – 6.00 | 1 – 7 | 61 – 80 |
| BACH | 1007 / 1009 / 1010 | 0.195 / 0.202 / 0.411 | 5.33 / 5.78 / 6.29 | 8 / 23 / 22 | 34 – 38 |

Nine of the twelve hold a figure; **three hold none at all** — no run of `hold` windows in the whole
piece can state one. That is not a shortfall of the hold, it is the REGISTER, and §11.6 is the
measurement.

**Three readings of "hold the figure" were built and measured. Two are dead; do not re-propose them.**

1. **Hold the PROFILE alone**, letting each held window redraw its leap sizes inside it. It reads
   BEST on the finding's own metric — 0.208 mean share over five seeds — and blind Bob refused it on
   the same fault he refused the original for: *"bar 1 does not even hold its own anchor — its low C
   falls at sixteenths 1, 6, 11, 16 [...] and bars 2 and 3 do not keep it. A bass is built from
   metrical regularity. It cannot be built from notes that turn up when they please."* **A profile of
   all leaps is nearly contentless**: any rolling-chord window matches it, so the metric rises while
   nothing is heard. The measure is not the mechanism.
2. **Hold the SEAT PATH exactly.** Over a pedal the seats do not move, so consecutive held windows are
   pitch-identical and the checker refuses the piece as a `literal_repeat` — correctly, since Bach is
   40 of 42 bars distinct on exact intervals.
3. **Hold the seat path within ONE seat, the strands held as STRANDS** — the floor at the floor, the
   roof at the ceiling, everything between within one seat of the figure's own. This is
   `solo_line_tiles.refits`' own measurement of Bach's re-voicing (his moved notes go by step, 39 of
   43; the bass, when it holds, holds) and it is what is built. Holding a strand by its SEAT NUMBER
   instead was measured too, and it halves the coverage: a figure whose top slot is seat 9 can only be
   stated in a window nine seats tall.

**And one more that reads as a detail and is not.** The figure is drawn over the piece's MEDIAN
window, not its opening one. Drawn over the opening window — the musically obvious choice, and the
one the family makes — **four pieces in twelve held no figure anywhere and the coverage fell to
0.108**; over the median it is three in twelve and 0.151. One window's width is an accident of the
roof plan; the median is the register the piece sustains.

### 11.6 The binding constraint is now the REGISTER, and it is not the surface's [MEAS]

A held window seats its interior within one seat of the figure's, so a stretch needs `hold`
consecutive windows of comparable register. The family's own strand gap spreads **11 to 17 semitones**
(p90 − p10, `surface.yaml` `gap_spread_semitones`). A composed piece's realised window span runs
**p10 4, p50 12, p90 24** on seed 1006 and **2 / 9 / 17** on seed 1001 — the first is a spread of 20,
outside the family's band, and the swings are window to window rather than section to section. Seed
1006's bars 31–33 span three to four semitones apiece, which is a major third to hold a figure in.

That is `solo_line_top`'s roof plan, not the weave's, and it is the same shape of fault as the
inventions' `gap_q` (#0521): a JOINT quantity reproduced from two MARGINALS. Nothing here should be
widened to work around it — the reach of one seat is Bach's own and moving it is the knob this method
forbids.

---

## 12. THE WIRING — the island is on the compose path (2026-09-21)

Operator: *"Wire the cello's S0-S10 island then build S5."* S6.4 had said *"wiring is one atomic
step, after S4 and S5"*; the instruction reverses that order, and this section records what the
reversal cost and what it bought. **It bought the whole FORM.** What it did not buy is S3's
acceptance test, because the five surface tables still have no piece-free source — exactly the
residue S6.4 measured.

### 12.1 What now decides a piece

| | before | after |
|---|---|---|
| metre (`pinned_metre`) | the drawn model's | `synthesized_plan(...).metre`, drawn from the attested pair |
| key itinerary (`journey_labels`) | the drawn model's | `synthesized_plan(...).itinerary` |
| length (`body_bars`) | the drawn model's 42 or 88 | the drawn archetype's own **sum of phases** (S9.3) |
| phases, arch, regions, pedals, apex, close, devices | the drawn model's | `rules_plan`, from the promoted rules |
| `bass`, `top`, `clock`, `figure`, `weave`, the final chord's intervals, `block_tile_end` | the drawn model's | **still the drawn model's** — S4's engine swap and S5 |

`solo_line_rules_draw.drawn_form(slice, seed)` is the second memoized draw beside
`solo_line_synth.synthesized_plan(slice, seed, mode)`: it draws the archetype and realises it, and
is keyed on `(slice, seed)` alone because the archetype vocabulary names no key. Together they are
S6.1's determinism gate, and `solo_line_weave_engine._plan` re-asserts it — the brief's metre and key path must
BE the synthesis's, or a brief has routed around the Form.

The model file is now chosen **by the piece's METRE** and for nothing else. That is not a
preference: the five borrowed tables are counted per bar or per beat, a half-bar figure window does
not divide a 3/4 bar, and a strike histogram counted in 4/4 describes no 3/4 piece.

### 12.2 Three faults only running it could find

All three were in the S9/S10 island, all three invisible to its own gate, and all three are fixed
here with a check that would have caught them.

1. **Every pedal block stood on pitch class 0.** `PlanPedal.pitch_class` was a literal `0`;
   `solo_line_bass_rules._seats` reads it as the pitch the bass stands on, and
   `solo_line_walk_anchors._admitted` reads it as the note the bar's triad must hold. In C major a
   hardcoded 0 reads as a perfectly good tonic pedal, which is why the S10 gate — written in C —
   passed. A block now stands on the **tonic of the key region it opens in**, and the home-dominant
   block on the **home dominant**, which is what "home-dominant pedal" means. The gate asserts it in
   A major.
2. **The last block was always the dominant, so the close opened on a V pedal.** S9.4's fourth rule
   says WHICH pedal the close stands on belongs to the archetype — `spun` closes over the dominant,
   `sequential` over the tonic — and the rule was measured and never reduced to a degree a generator
   could read. It is now mined (`closes_over`, read off the closing phase's own name:
   `dominant_pedal_to_close` → V, `tonic_pedal_close` → I) and promoted. Without it,
   `walk_anchors` narrowed one bar to the tonic (the cadence arrives there) and to the dominant (the
   block opens there) at once, and **every seed of a tonic-closing form refused**.
3. **The closing block could cover the final bar**, which `solo_line_bass.segments` refuses outright:
   which of the pedal and the stated final sonority holds that bar's bass is undecided. It is now cut
   a bar short, and the tail is the arch's `close`.

Two consequences worth stating. **The arch's closing phase is CUT where its pedal ends** for a
dominant-closing form — which is not an invention: BWV 1007's own model file makes that cut, one
`dominant_pedal_to_close` phase carrying `arch: [pedal_block, close]` and its arch rows splitting
37-41 from 42. And **`phase_degrees` is now empty.** The island stated `close: (I,)`, which holds a
whole 8-10 bar closing phase on the tonic chord where BWV 1009's own close does not (I 0.75,
III 0.125, IV 0.125); S6.4 already records that the field has no piece-free source, so a rules-built
plan states none and lets the cadence anchors do the work they already did.

`ModelPlan.transpose` is **deleted** (S6.3 asked for it): a synthesised plan has no source tonic to
have risen from, the model builder folds its own rise into the pitch classes it reads, and the only
reader was a trace line that would otherwise have printed `+0 semitones` under every prelude.

### 12.3 The fourth fault, which took two sweeps to see [MEAS]

The first thirteen seeds composed **eight** pieces and refused five, every refusal the same assert:
*"no walk honours every anchor and device from bar 1"*. The message named no bar, so the first thing
this session did was make it name one (`solo_line_walk._dead`: the DEEPEST bar with no live state,
its admitted roots, its forced link and whether it closes a region or lies inside a device — the
empty entries are a prefix, so the deepest one is the cause and every earlier one is it propagating
back). Four of the five then read alike:

```
seed 1001: Bar 75 ... admits roots (0,)  ... link out 'falling_fifth' ... inside a harmonic device
seed 1002: Bar 78 ... admits roots (7,)  ... link out 'falling_step'  ... inside a harmonic device
seed 1010: Bar 58 ... admits roots (7,)  ... link out 'rising_step'   ... inside a harmonic device
seed 1013: Bar 43 ... admits roots (7,)  ... link out 'rising_step'   ... inside a harmonic device
```

**A drawn device was seated over a bar the anchors had already pinned to ONE root.** Root 0 is the
tonic — bar 1, the final bar, or the cadence; root 7 the dominant — the bar before the cadence or
the one the dominant block opens on. A period-2 run forces a link out of every bar it covers, and a
bar whose root is fixed can honour that link only by luck. S10.3b measured where a run sits against
the key regions and against the phrase tiling and got both right; it never asked about the cadence
or the block, which are the bars the walk does not get to choose.

**The fix is a feasibility precondition with ONE authority.** `solo_line_walk_anchors.pinned_bars`
names those bars — it is the same function `_admitted` narrows them with, refactored so the two
cannot drift (A007) — and `solo_line_devices._free` seats a run clear of them. `rules_plan` builds
the arch and the pedals before the devices for exactly that reason.

**The hypothesis that was checked and REFUTED, so it is not re-proposed.** The first guess was that
a drawn class pair walks out of its key — a ten-chord `falling_fifth+falling_third` leaving C major.
It does not. `theory.root_motion.link_class` reads the key's own diminished fifth AS a fifth
(`_DIATONIC_TRITONE`: IV→VII falling, VII→IV rising), so **every one of the six link classes has
exactly one diatonic successor from every root of a natural scale** and a period-2 chain can always
be walked inside its key from any root. Filtering the pool for diatonic walkability would remove
nothing at all.

### 12.4 What it composes [MEAS]

Thirteen seeds, `--genre cello_prelude --home-key C`, after the fix:

| | seeds |
|---|---|
| error-clean, 0 warnings | **12** — 1001–1012 |
| error-clean, 1 warning | 1 — 1013 |
| refused | **0** (was 5 of 13) |

Lengths 47–86 bars against Bach's own 42–91; `spun` realises 45–68 and `sequential` 75–101, which is
the separation S9 split them on arriving at the output. Every piece states 10 or more pitch classes,
which is what §10 built the devices for.

### 12.5 A fifth fault, which only S5's probe could find

`_ARCH` mapped the archetype's PEDAL phase KIND onto the engine's arch type `pedal_block`. The
engine means something narrower by that name: in BOTH model files the only span called `pedal_block`
is the home-dominant block, and BWV 1007's other two pedal phases -- `pedal_on_I` at 16-18 and
`upper_reiterated_pedal_on_II` at 31-36 -- carry `home_stretch`. So the wiring labelled stretches
`pedal_block` with no pedal under them.

Nothing on the weave path reads the arch name, so this cost nothing there and was invisible until
S5's probe handed those bars `line_cells.yaml`'s `pedal_block` vocabulary -- the leap-heavy
arpeggiation Bach writes over a pedal, 47 of its 57 shapes being one of two leaping four-note
figures -- and the cell could not fit. **A pedal PHASE now takes its tonal role and the BLOCK is
overlaid where it actually sits**, which also folds in S9.4's closing cut as one rule rather than a
special case. Re-swept: 13 of 13 seeds unchanged on the weave path.

### 12.6 What the wiring does not address

- **A MINOR prelude is now reachable.** R5 refused one because `data/models/cello_prelude/` holds no
  minor model; the architecture no longer comes from there, and `form_arc.yaml` attests the minor
  itinerary `i III iv v iv i`. Nothing has been composed in it and nothing has been heard.
- **`solo_line_weave` is still the surface**, so `data/models/` cannot be deleted and S3's acceptance
  test cannot run. S5's swap was built and refuted the same day — see §7's S5 entry.
- **Whether a piece drawn this way is MUSIC** is Bob's question and then the operator's. Thirteen
  error-clean seeds is the precondition E010 asks for and nothing more; this is the fifth section in
  a row to end *"nothing here has been heard"*, and the first one that can be.

### 12.7 The rescue onto master, the apex that refused two keys, and the ear's verdict (2026-09-23)

**The wiring above sat uncommitted in `s/cello-wire`, 276 commits behind master, for two days.** On the
operator's *"Rescue it, now"* its diff was replayed onto master in `s/cello-wire-rescue` (patch
backups kept, the original worktree untouched). Two textual conflicts resolved -- `solo_line.py` keeps
BOTH #0513's `_hold` and this section's `_form`/`rules_plan`, and this document keeps §11.5/§11.6
beside §12 -- and master's #0491 work carries through, because it changed only the model files'
SURFACE tables, which `_surface` still reads. The branch's edit to #0492 was dropped: master's
archived #0492 already says more.

**The confirming compose refused G and D (G/1000, D/1000), in the untouched branch as well.** The law
`apex_ceiling` put the apex at G4 in EVERY key -- promoted from 3/3 of the spec while its own mine
listed 1010 F4, 1011 D#4 and 1012 G5 as counterexamples (3/6 of the family) -- and the walk asked the
apex bar's chord, pinned to V by the dominant block, to hold it. V in C holds G; V in G (D-F#-A) and in
D (A-C#-E) does not, so no root was admitted. All thirteen of §12.4's seeds were in C, the same blind
spot as §12.2's pitch-class-0 pedal.

**Ruled 2026-09-23: a ceiling, not a pitch -- and not a cello number.** The law is NOT promoted (the
grammar says why); `PlanApex` carries WHERE the apex sounds and never which pitch; `apex_seat` takes the
apex bar's own chord's highest member inside the slice's MINED top band (`walk_top.yaml`, the slice's
one register authority for the upper strand); the walk no longer holds the apex bar to a pitch class.
Predicted and confirmed: the four C seeds are BIT-IDENTICAL to before (V holds G, so the anchor was
redundant there and the seat is G4 again); G/1000 and D/1000 compose error-clean, apex F#4 and E4.
Tests: three new checks in `solo_line_rules_plan_test.py` (the apex in G and D; two must-reject
fixtures).

**Outstanding, if this lands:**
1. **In G the apex sits one semitone UNDER the final chord's top** (F#4 against G4). Bach's final top
   sits 0-8 semitones below his apex (S16.4); C (-7) and D (-2) are inside that, G is not. Bach's own
   answer in 1007 is I6/4 over the dominant pedal at the apex, which the V anchor forbids.
2. ~~**The walk refuses some `spun` plans in G and D**~~ -- **a FIXTURE artefact, resolved.** The
   refusals (bar 12, a key region's last bar, cannot sound that region's V->I) came from
   `solo_line_rules_plan_test`'s fixture, which holds ONE itinerary across every seed and so pairs
   forms and key paths no compose draws together. The whole-plan construction is now one function,
   `solo_line_rules_draw.composed_plan`, which `solo_line_weave_engine._plan` and the apex checks both call; on it,
   seeds 0-7 in G and in D all walk.
3. **`solo_line_weave_test [1007-C]` slot 1 falls to 0.779 against a floor of 0.791 -- the apex fix
   moved it (attributed: the same file on the replay WITHOUT the apex edits, exported from the index,
   runs `2 failed / 10 passed`, only master's two `[1009-F]`).** The case is BWV 1007 TRANSPOSED into C
   on the MODEL path, which no compose takes any more. The old seat put its apex at C5 -- a fourth above
   the slice's top band, S16.4's "an octave too high" -- so no free roof was ever capped below G4. With
   the apex inside the band (G4), every other roof is held under it, as Bach's are (1007's G4 sounds only
   at its apex bars), and G4 -- a chord tone of I and V in C -- leaves the free roofs. The passing number
   was an artefact of an apex outside the band. The canonical repair is to gate the weave on
   COMPOSE-PATH plans (`composed_plan`), grouped by the surface model each metre reads; not done here.
4. D/1000 carries 8 `unseated_repeat` warnings and one `monotone_pitch_field`.

**BLIND BOB REFUSES IT.** Two independent reads of four pieces -- the rescued rules-drawn form (G/1000,
C/1005) against master's BWV-1007-copied form at the same seeds, labels hidden: both rescued pieces
NOT FIT in both reads and ranked below master's; master's took one FIT in each. The rescued G piece:
*"Pleasant for the first minute; after that it just circles the same octave"* (112 bars of 3/4, where
the family's longest 3/4 prelude is 88); the rescued C piece does not state its key until bar 5. What
the ear held in the copied form: *"a tonic pedal figure that returns, then a dominant pedal and
cadential 6/4 peak that end in a real cadence"* -- and the copy was heard as one: *"one plan in two
keys"*, *"the outline is borrowed"*. **Drawing the form from archetypes and bands removes the
plagiarism and loses the FRAME.** Nothing in §9's archetypes places a statement, a return or a summit
reached by a run; they are what a form must carry as objects, not hope for.

**The operator auditioned it and ruled (2026-09-23): *"preludes are no worse, merge, ff."*** His ear
overrules the Bob gate here (renders: `d:\downloads\serenda\cello_rescue\`, G/1000, C/1001, C/1005). The
wiring lands; what Bob named -- no frame, a key not stated, circling -- is the form's open fault, and it
is the first stage of the violin plan (`violin_prelude.md` S7.5, V1).
