# Subject generation, gesture-first — a design (2026-09-03)

> **STATUS: APPROVED 2026-09-03; head-first landed (`6dbb3971`), then SUPERSEDED IN PART by the
> CONSTRUCT approach of `docs/Tier3_Design/sg_engaging_subjects_solution.md` (the rut synthesis).** A §7
> "measure first" probe (2026-09-03) validated construct-first — the head-cell restatement metric
> moves 0.00 (library) → 1.00 (constructed) vs Bach 0.27, and freely-constructed subjects admit an
> invertible countersubject at a healthy rate — so **fork 2 is REVERSED: the tail is CONSTRUCTED by
> spin operators, not a CP-SAT figure-placement constraint** (see §5 and §10 step 3 below).
> **Session 1 (the product-A subject composer) is BUILT** — see "Session 1 — the composer (LANDED)"
> at the end. A build authority beside `counterpoint_solver_legal_set.md` (the DCP legal set) and
> `sg_engaging_subjects_solution.md` (the construct design it now follows).
> *(Corrected 2026-12-07: the library's subjects are composed by `counterpoint.subject_library_compose`
> (`subject_quality_first.md` P6); this document's composer, `counterpoint.gesture_compose`, serves only the
> closed canons' on-demand subject (`DcpSubjectSource.generate_subject`). The current offline sweep is
> `subject_search_meterless.md`.)*

## 1. The verdict this answers

Operator ear-verdict on the Stage-G2 A/B (2026-09-03): *"both almost all have tails that are simple
diatonic runs, characterless. mined are worse because the head is often only simple diatonic runs as
well. heads should have rhythmic and tonal character — a resolved leap, a surprising rhythm. nothing
is an improvement over the old sg."*

And the question that followed: is the current generator a faithful implementation of the retired
`docs/Tier4_Specs/subject_generator.md`? **No.** The current generator is the DCP legal-set solver;
it retired that spec at Stage F and, with it, the entire layer that produced character:

| The spec had | The DCP legal-set has |
|---|---|
| Kopfmotiv **hard gate**: ≥1 characteristic realised leap + ≥1 direction reversal; a "leap **recovery**" quality metric | a soft leap-*magnitude* reward (`kopfmotiv_interest`); no resolution notion |
| curated km-templates keyed by `rhythmic_archetype` — chosen because "enumeration produces anonymous patterns that drown out distinctive ones" | rhythm drawn from corpus note-value mixes = the anonymous patterns |
| three zones **Kopfmotiv → Fortspinnung → Kadenz**, with a **figure-placement objective (weight 100)**: the tail places the head's interval cell at transposition levels | no zones, no figure term; the tail maximises step + continuity, so a diatonic run **is** the optimum |
| transforms (inversion/augmentation/retrograde) + a cell catalogue for motivic coherence | none |

The DCP rewrite bought **guaranteed invertibility** (the 8/10/12 prizes, stretto, voice-exchange)
and a clean legality-vs-taste split, and paid for it by dropping the character layer. The ear is
hearing that bill: legal, invertible, characterless.

## 2. What character IS — grounded in the corpus, not asserted

Read `data/mined/inventions/` first (operator ruling). Three corpus facts define the target:

**(a) The line is a LEAP-dominant gesture sequence, not a stepwise run.**
`gesture_grammar.yaml` (15 inventions) classifies ONE gesture figure PER BAR (the generator
alphabet of `analysis/gesture/gesture_grammar_figures.py`: `leap` = any bar interval ≥ 5 semitones,
`skip` = a third, `scale`/`neighbour` = steps, `repeat`; distinct from the ruler's window alphabet).
Melody bar-figure marginals: `leap 306`, `skip_down 53`, `skip_up 36`, `scale_up 38`, `scale_down
35`, `neighbour 18`, `repeat 20` — **leaps+skips = 78% of bars, scale-bars only 14%** (measured
2026-09-03). The bar-to-bar succession clusters: after a `leap` bar the next is a `leap` bar **71%**
of the time. **The DCP objective rewards `step` — the 14% minority — so its optimum is the inversion
of the corpus line.** This is the tail defect at its root: not a weak objective, a *backwards* one.
(A caveat kept honest: this is a BAR-level grammar with no live consumer — see §8 on why walking it
to make notes is the ear-rejected path, #0118. It is used here only as a coarse leap-dominance
prior, never a note engine.)

**(b) A characterful head is a RESOLVED LEAP on a DISTINCTIVE RHYTHM — a real, identifiable minority.**
From the mined `head_source` tables (556 Bach subjects):
- resolved-leap heads: `(0,3,2)` leap-a-third-then-step-down (2.9%), `(0,7,6)` octave-then-step-down
  (1.3%), `(0,-3,-2)`, `(0,4,2)`, `(0,5,4)`, `(0,7,6,7)`, `(0,3,2,1)` — each 0.5–3%.
- distinctive rhythms: `1/4|1/16|1/16` (the pillar — a long note then a fast pair, 2.9%),
  `1/2|1/8|1/8` (held-then-run, 1.4%), `1/4|1/8|1/8`, `1/8|1/16|1/16`.

MEASURED (2026-09-03, head3 across the listed corpus): **bland (no leap ≥ a 4th) = 71%** — the
frequency peak G2 sampled; **resolved leap (a leap then a step-back recovery) = 10.5%** — the
shoulder; leap-unresolved (arpeggio/leap-chain) 18%. Opening RHYTHM: **uniform (all-equal) = 59%**;
**distinctive (non-uniform) = 41%**, of which **27% are long-first** (`1/4|1/16|1/16`, `1/2|1/8|1/8`
— the held-note-then-fast-pair pillar).

Each characterful shape is a small share, which is **exactly why Stage-G2 frequency-drawing produced
the opposite** — frequency samples the *mode* (the 71% bland peak, the 59% uniform rhythm), and
character lives in the distribution's shoulder, never its peak. Character is a **class to select FOR**,
not a frequency to sample. (The gate reads `pitch_levels` and calls a LEAP a diatonic **fourth or
wider** — `|Δ| ≥ 3` in pitch-level steps — which is the class every one of the shapes above belongs
to and what the 10.5% measures. That is stricter than the ruler's ≥3-semitone (minor-third) leap,
deliberately: the head wants a real leap, and the threshold is ear-tunable if it proves too tight.)

**(c) A subject DEVELOPS one cell — it tiles a head motif.**
`cell_vocabulary.yaml`: each invention has ONE invariant cell it **tiles** across 20–58% of its bars
— e.g. BWV775 `intervals [6,-1,-1,-1,-1]` (a sixth leap resolved by a descending run), BWV780
`[-1,-1,1,-2,5]`. The tail is not a free line ranked by an objective; it is the head cell **spun**
(sequenced, inverted, transposed). This is the Fortspinnung, and the corpus already carries the
per-piece cell.

## 3. The design — Kopfmotiv → Fortspinnung → Kadenz, ON the DCP legal set

Reinstate the spec's three-zone gesture architecture, grounded in the mined corpus data (which is
richer than the spec's hand-curated templates), keeping the DCP's invertibility guarantee.

**Zone 1 — Kopfmotiv (the head), SELECTED for character.**
The head is a GESTURE, not a shape draw. Its admission is a character gate, not a frequency or a
memorability score:
- a **resolved leap** — at least one interval ≥ a third whose next interval steps back in the
  opposite direction (the `(0,3,2)`/`(0,7,6)`/`(0,-3,-2)` class; the spec's "characteristic leap +
  recovery", now falsifiable on `pitch_levels`);
- a **distinctive rhythm** — drawn from the archetype-distinctive openings (`1/4|1/16|1/16`,
  `1/2|1/8|1/8`, dotted), NOT the uniform mode;
- the corpus **gesture grammar** (`gesture_grammar.yaml`) as the prior over what gesture follows what,
  so the head is a corpus-plausible gesture SEQUENCE, not an arbitrary leap.

**Zone 2 — Fortspinnung (the tail), DEVELOPS the head.**
The tail is the head cell **spun**, not a fresh objective-maximised line:
- **figure-placement** (the spec's weight-100 term, or a hard placement): the head's interval cell is
  restated at diatonic transposition levels / inverted across the tail — the corpus `cell_vocabulary`
  tiling made a generation rule;
- the **gesture grammar** shapes the connective tissue (leap→leap/scale succession), so the tail is
  leap-inflected like the corpus, not a scale wall;
- the step/continuity objective that currently OWNS the tail is **removed or dominated** — it is the
  cause of the run, and (a) shows it is backwards.

**Zone 3 — Kadenz (the close).** Cadential broadening (the spec's kadenz: durations increase toward
the end, a closing chord tone), so the subject *arrives* rather than stops.

**Preserved from the DCP (non-negotiable):** the subject-hard legal set (§6 conformance), the
invertibility measurement + the 8/10/12 DCP prizes, the CS solve, the committed-library pipeline. The
head+fortspinnung are still solved/checked legal and still measured for invertibility. **Character is
added on top of the legal set; it never relaxes it** (design commitment 3: a preference reorders the
legal set, never removes from it).

## 4. The genuinely hard part (stated, not hidden)

The DCP's bland run-tails are bland **because** they are easy to make invertible: a stepwise line has
small, forgiving verticals. A **leap-inflected, figure-placed, developing** tail is exactly the line
that is HARDER to keep 8/10/12-invertible against a countersubject. So the real design tension is:

> **Can a corpus-cell-tiled, leap-inflected Fortspinnung stay invertible at 8/10/12 against a clean
> CS — often enough to yield a library?** 

This is the question the design must answer before it is worth building, and it is measurable on the
existing DCP machinery (generate character-first subjects, run them through the invertibility
certification, count the yield). If characterful subjects invert rarely, the answer is a *selection*
regime (character-first, keep the invertible survivors) rather than a *constraint* regime (invert-first,
add character) — and which one is a fork below. This is why the design comes before the code: the
wrong choice here is another month of whack-a-mole.

## 5. Forks — SETTLED by operator ruling (2026-09-03)

- **Fork 1 (head select vs compose): SELECT.** "pick heads from the shoulder, not by frequency" — a
  character gate over the corpus head classes, not a gesture-grammar walk (that walk is #0118, §8).
- **Fork 2 (fortspinnung constraint vs objective): ~~HARD CONSTRAINT~~ → CONSTRUCT (reversed
  2026-09-03).** The original settlement made figure-placement a CP-SAT hard constraint on the
  solved tail. The rut synthesis (`sg_engaging_subjects_solution.md` §4.2) and the §7 probe reverse
  this: the tail is not solved at all — it is CONSTRUCTED by spin operators (a bounded sequence of
  the head's own cell + a neighbour decoration), then CHECKED legal. "No more tails are runs by
  construction" is still the goal, now met by construction rather than a constraint. The reason:
  once the cell positions and rhythm are fixed the pitch freedom a solver would keep is the
  connective notes, which it turns back into runs; a constructed line carries its own provenance
  and is predictable on paper. An objective knob remains the proven dead lever (§8).
- **Fork 3 (invertibility regime): decided by the §6 measurement**, not a priori (see §9).
- **Fork 4 (cell source): the head's OWN cell** — a subject spins its own opening; `cell_vocabulary`
  is the character prior, not the per-subject cell.
- **Fork 5 (scope): HEAD-FIRST**, then Fortspinnung — the loudest defect, the smallest testable step.

The original fork text, for the record:

## 5b. Forks (original proposal text)

1. **Head: select or compose?** (a) SELECT from the corpus head-gesture classes (resolved-leap ×
   distinctive-rhythm), ranked, ear-gated; or (b) COMPOSE from the gesture grammar (a seeded gesture
   walk with a required resolved leap). (a) is closer to the corpus and simpler; (b) is more general.
   *Recommend (a) first.*
2. **Fortspinnung: constraint or objective?** Is figure-placement a HARD rule (the tail MUST restate
   the cell) or a strong objective (heavily rewarded)? Hard is more characterful and more likely
   infeasible-against-invertibility; objective is softer. *Recommend a hard placement of ≥1 cell
   restatement, objective beyond that — measure the invertibility yield first (§4).*
3. **Invertibility regime:** character-first-then-keep-invertible (selection), or
   invertible-first-then-add-character (constraint)? Settled by the §4 measurement, not a priori.
4. **Cell source:** the per-piece `cell_vocabulary.yaml` cells (concrete, corpus-real) vs the head's
   own cell (self-similar). *Recommend the head's own cell (a subject spins ITS OWN opening), with
   `cell_vocabulary` as the character prior.*
5. **Scope:** restore all three zones at once, or Kopfmotiv-character first (the head), measure, then
   Fortspinnung? *Recommend head-first: it is the loudest defect and the smallest testable step.*

## 6. What must be measured before any build (the §4 answer)

A one-page corpus/feasibility probe, no new architecture:
1. Define the resolved-leap + distinctive-rhythm head class falsifiably on `pitch_levels`/durations.
2. Generate ~50 character-first heads, solve each a legal invertible tail on the DCP frame, and count
   the 8/10/12 yield vs the current enumerated pool's yield.
3. Read the survivors: do characterful heads survive invertibility, and does the figure-placed tail
   read as development or as a constrained scramble?
This decides fork 3 and whether the architecture is feasible, on the machinery that already exists.

## 7. Grounding sources

`data/mined/inventions/gesture_grammar.yaml` (line character: the gesture Markov),
`cell_vocabulary.yaml` (the tiled invariant cell), the `head_source` section of
`data/counterpoint/subject_geometry.yaml` (resolved-leap shapes, distinctive rhythms),
`docs/Tier4_Specs/subject_generator.md` (the retired zone/figure-placement architecture),
`docs/Tier3_Design/counterpoint_solver_legal_set.md` (the DCP legal set + invertibility, preserved).

## 8. Rejected (do not re-propose)

- **The gesture-grammar note engine (#0118, WONTFIX).** `gesture_grammar.yaml` once fed the
  `gesture_stream` composer — a direction-driven note generator (P3) + turn-taking conversation (P4)
  that WALKED the mined grammar to make notes (`9ef06c1c`). The operator EAR-REJECTED it — *"modern
  player improvising Bach"* — and had it removed entirely, keeping only the ruler + the mining
  (`bb671a51`; findings #118/#157 → wontfix). `src/gesture_stream/` was emptied, and has since been removed; the grammar has no
  live consumer. **The lesson: sampling a gesture distribution produces locally-plausible moves with
  no motivic through-line — improvisation, not composition.** This is the SAME failure as G2's
  frequency heads and the DCP's move-scoring objective: all three *sample* a distribution; character
  comes from *developing one motif*. So the gesture grammar is a coarse prior at most, NEVER a note
  engine, and rebuilding `gesture_stream` is closed.
- **Stage-G2 frequency-drawn heads.** Frequency samples the bland mode; character is in the shoulder.
  Ear-refuted 2026-09-03 ("mined are worse"). The parsing/table machinery is reusable; the
  frequency-draw selection is not.
- **Stage-H `objective_motif` at weight 30 as specced.** A pale objective term on the same assembly
  architecture; the spec's own figure development was weight 100 PLUS the zone structure, and an
  objective knob is the proven dead lever. Motif development must be structural (a zone that spins the
  cell), not a soft reward.
- **More objective weights in general.** The tail defect is that the objective is *backwards* (rewards
  the rarest gesture); adding terms to a backwards objective is whack-a-mole.

## 9. The gesture landscape (so a future reader is not confused)

Three DIFFERENT gesture vocabularies exist; keep them straight:
- the SPEC's per-subject degrees/intervals (`subject_generator.md`) — the generation architecture here;
- the GENERATOR bar-alphabet (`analysis/gesture/gesture_grammar_figures.py` → `gesture_grammar.yaml`)
  — one figure per bar, leap ≥ 5 semitones; a coarse prior, **no live consumer** (§8, #0118);
- the RULER window-alphabet (`analysis/gesture/gesture_figures.py`, `gesture_ruler.py`) — a
  composer-CHARACTER acceptance floor (piece-level, ≥30 notes), NOT a generation objective (ruling
  2026-07-11). Its `sequence_fraction` — repeated interval patterns, destroyed by a contour-scramble
  — is the ORDER-BORNE character signal, and it is exactly what figure-placement raises. Used as a
  downstream floor, never maximised.

## 10. Build plan (head-first, additive, ear-gated)

Each step is additive behind a switch (default = the current DCP path), byte-identical off, and the
ear gates before the next. Legality and the 8/10/12 invertibility machinery are untouched (§3).

1. **Head selector (SELECT from the shoulder).** A character head source: from the `head_source`
   shapes keep the RESOLVED-LEAP class (≥1 interval ≥ a diatonic third with a step-back recovery on
   the next interval), paired with a DISTINCTIVE opening rhythm (the non-uniform / long-first shoulder,
   never the uniform mode). Selected + ranked, not frequency-drawn. Additive behind the head-source
   switch; `kopfmotiv_interest` stays a rank key, never a gate. Fixtures reject a bland shape and a
   uniform rhythm.
2. **Head feasibility probe (decides fork 3).** Pin the character heads on the existing DCP frame,
   grow the tail + CS as today, count the 8/10/12 yield vs the enumerated pool; render demos. If
   characterful heads invert often enough, the regime is SELECTION (keep the invertible survivors);
   if rarely, CONSTRAINT. This runs on the machinery that exists — no new solver code — and it is the
   §6 measurement. EAR: does a characterful head help, with the tail still a run?
3. **Fortspinnung (figure-placement, the tail).** The structural fix for "tails are runs": the tail
   must restate the head's interval cell (transposed/inverted) at least once — a HARD requirement
   (fork 2), the step-reward demoted to smoothing. Built after step 2's ear+yield, once the solver's
   diatonic-interval encoding is read (it decides whether placement is a CP-SAT constraint on the
   grid or a constructed-and-pinned continuation). EAR: does the tail read as development?
4. **Kadenz.** Cadential broadening so the subject arrives.
5. **Ruler floor.** Compose pieces from the survivors; check they sit in Bach's gesture region
   (a floor, not the taste gate — the ear stays final).

## 11a · The rhythm envelope is DRAWN, not authored (built 2026-09-05)

The composer's duration window, its seam breath and its close arrival stood in `gesture_compose` as
the constants `(1/4, 1/4)`, `4` and `4`. A composed subject therefore could not hold a note longer
than a crotchet and could not rest at all — which is what Bob was describing on the canons
(*"fourteen bars without a rest, without a long note"*), and it was a property of this module rather
than of the music. All three are now one DRAW per subject from a mined table
(`counterpoint/gesture_rhythm.py`, A003/D018), and WHICH table is a genre key
(`subject_rhythm_source`): `inventions` returns exactly the old three constants for every rng, so
every genre that has not opted in composes what it always did; `canon` reads
`data/mined/_corpus/canon_rhythm.yaml`, where Bach's canonic voices hold at least a minim in every
one of the thirteen canons and rest 4–20 % of the time.

The rest is carried as `Subject.sounding` — a per-note SOUNDING length beside `durations`, the
difference being silence, `None` meaning legato. `durations` stays the inter-onset interval, so the
frame arithmetic, the zones and the legality checks are all untouched by a breath.

See `docs/Tier3_Design/canon_breathing_solution.md` Stages A1/A2 and
`docs/Tier4_Specs/canon_engine_specs.md` §24 for the mine.


## 11. Session 1 — the composer (LANDED 2026-09-03)

The product-A subject composer (`sg_engaging_subjects_solution.md` §4.2 / §6 Session 1). It CONSTRUCTS
a subject — never solves it — and CHECKS the realised line legal. Pure and deterministic (A005/A008),
no CP-SAT, additive: an entirely new path that leaves the DCP subject solve (enumerated + the
`head_gesture` step-1 switch) untouched, so the default output is byte-identical. *(That old solve, its
enumerated pool and `head_gesture` were retired 2026-09-16 in Session 4; every sweep now composes with this
composer. `sg_engaging_subjects_solution.md` §5.)*

**Modules** (`src/counterpoint/`, all under the M008 cap):
- `gesture_source.py` — the shared Bach `head_source` reader (shapes + distinctive rhythms per
  note-count) and the head-shape CLASSIFIER (the six classes of §3, by interval content).
- `gesture_class.py` — the class QUOTA: the corpus share of each class (classified head_source
  counts) scaled by the genre `archetype_bias`, apportioned by largest remainder into an exact,
  evenly-spread per-draw schedule (#0350: select across classes, never sample the peak).
- `gesture_figure.py` — the mined figure currencies + run-length bands (`figure_recipes.yaml`).
- `gesture_head.py` — head SELECTION per class (widens the retired `head_gesture`'s resolved-leap-only case to
  all six), a count-weighted corpus shape on a window-legal rhythm: a distinctive one at equal odds
  (`head_rhythm_policy: distinctive`, the canon family) or any listed regular one by Bach's count, uniform
  openings included (`corpus`, the 1-bar library frame since 2026-09-15).
- `gesture_spin.py` — the spin operators: a bounded fixed-transposition DESCENT sequence of the
  head's own cell (not a step-link — that made a rising arpeggio climb its ambitus away, the probe
  defect) and a neighbour DECORATION about a chord-tone axis; currency-drawn, run-capped.
- `gesture_close.py` — the Kadenz: broaden onto tonic-triad chord tones, then land on a chord tone of
  the frame's FINAL slot, its degree drawn uniformly (the tonic triad on a 1-bar frame, the dominant
  triad under a 2-bar I→V skeleton; the canon family passes the tonic alone, so its subjects are
  unchanged). Until 2026-09-15 it landed on the tonic unconditionally.
- `gesture_legal.py` — single-line legality (at least six notes and two note values before the close,
  ruled 2026-09-15; compass, ambitus ≤ a twelfth, the octave leap ceiling, no augmented second, D006
  asymmetry). Its must-reject fixtures ship in the test (E007). This
  re-enters only the composer's own accept/reject; the DCP legal set is untouched (commitment 3).
- `gesture_compose.py` — `compose_subject` (head → sequence → breath → decoration → close, budget-
  exact, refuse-and-redraw) and `compose_batch` (over the class schedule). Returns `common.domain.Subject`.
  *(2026-09-30, `subject_quality_first.md` P6: `gesture_compose` is the closed canons' composer only;
  `compose_batch` moved to the library's own composer, `counterpoint.subject_library_compose`, which the DCP
  sweep builds every row's subject with.)*

**DTO:** `common.domain_subject.Subject` (product A: degrees / pitch_levels / durations / alteration /
truthful `SubjectZones` / a `gesture` provenance string / home_key / metre). No CS, answer or
invertibility — those are the `complex` product built on a frozen Subject in Session 2.

**Tool:** `tools/gesture_subjects.py` emits a batch as bare single-line `.mid` (WIP ear-gate) and
prints the Session-1 predictions (head cell restated, long notes on the beat, ends broadened on a
chord tone of the frame's final slot). *(Since 2026-09-30 it emits LIBRARY subjects
(`counterpoint.subject_library_compose`), with no `--rhythm` option, and reports the chord-tone ending as a
measurement: under ruling E1 a library subject may end off the final chord.)* Measured on a confirming run (2026-09-03, when the close still
landed on the tonic): 1-bar restatement ≈ 0.42 (Bach ≈ 0.36), 2-bar ≈ 1.00, ends-on-tonic 1.00,
ambitus 4.8–6.8 diatonic (Bach clean ≈ 6.8), all in the corpus band.

**NOT in Session 1 (deferred):** the countersubject / complex product, `DcpSubjectSource.generate_subject`
and the `solo` library rung (Session 2); `subject_capabilities` (self/mirror stretto, `canon_admits` —
built where it is consumed); per-genre currency/frame/close tuning (Session 3); the ruler floor and
the retirement of the old paths (Session 4). `head_gesture.py` stays as the DCP step-1 selector; a
later pass may fold it onto `gesture_head`/`gesture_source` (both parse `head_source`). *(Session 4 deleted
`head_gesture.py` with the joint path on 2026-09-16 instead of folding it, and struck `subject_capabilities` /
`canon_admits`: a `solo` subject is composed on demand and the canon family is closed. The ruler floor was built
the same day, `gesture_floor.md`; it fails the composed inventions, which the operator hears as pleasant (#0437).)*
