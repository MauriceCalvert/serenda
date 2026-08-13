> **ARCHIVED 2026-08-13** — Self-marked REMOVED 2026-07-12 (the GestureStreamModel composer was ear-rejected and deleted). The surviving measuring half lives in src/analysis/gesture/. Kept for history; not current direction.

# Gesture-Stream Method — 2-Voice Composer Design (finding #118)

> **REMOVED (2026-07-12).** The note-making layer this document designs — the
> `GestureStreamModel` composer, its deploy/realise stack (`src/gesture_stream/`,
> `composition_model/gesture_stream{,_direction}.py`, `figuration/
> figuration_gesture{,_figures}.py`), the `gesture_stream` genre/Form/occasion, and
> the `gesture_composer` knob — was **ear-rejected** ("modern player improvising
> Bach") and deleted at operator request. What SURVIVES is the MEASURING half: the
> **ruler** (`analysis/gesture_{ruler,regions,features,stats,figures}.py`, D1) and the
> **grammar mining** (`analysis/gesture_{grammar_figures,mine}.py` +
> `data/gesture_grammar/*.yaml`, D2), kept as standalone corpus-analysis tooling.
> §§ below describing the four generative layers (DIRECTION / SUCCESSION /
> CONVERSATION / MOTIVIC IDENTITY) are retained as the historical design record
> only; the ruler and mining sections still describe live code.

**Status:** design for sign-off (2026-07-11). Revives the write-up finding #118
cites but which was never committed (doc-drift: `gesture_stream_method.md` and
`acceptance_instrument.md` are absent; their content survives only in
`workflow/archive/completed_260628.md` and the finding). Sources of truth for the
*validated* method are the reference scripts `src/corpus/research/{validate_method,
validate_method2,prove_gestures,prove_v2,prove_v3}.py`.

**One-line goal:** give serenda's 2-voice output composer-distinct, *order-borne*
texture and voice-relationship, by deploying a **gesture stream** — decoupled
tonal + rhythmic figures — as authored, deterministic grammar realised through
serenda's existing machinery, with an acceptance **ruler** that measures character.

---

## §0 Doctrine (non-negotiable)

> **corpus = data (curated transitions) + measure (ruler), never architect.**
> (`completed_260628.md:25-27`)

This is the considered outcome of the operator's ~2-year, ~12-architecture
failure to *learn structure* from a corpus ([[corpus-learning-postmortem]];
`gesture_extraction.md §0`). Structure is authored (grammar/planner); the corpus
supplies **distributions we curate**, and a **ruler we measure with** — never a
runtime generator. Consequences that bind every part below:

- **A005** — the realisation layer is deterministic; no runtime RNG in the
  executor. The proven generators (`prove_v2.generate`) sample a live Markov
  surface with `rng.choices` over mined bigram Counters. **That pattern does not
  cross into serenda.** Curated statistics become authored selection rules
  dispatched by position (**V001**: vary by `phrase_index`/`bar_idx`/`segment`).
- **A003** — the curated grammar is *data* (YAML), loaded and validated
  defensively, never hardcoded.
- The ruler **detects character, never taste, and is never a generation
  objective.** Optimising a generator toward a distributional target is the
  project's named failure mode (`chromatic_planner.md`, `tools/bach_ruler.py`).

---

## §1 What was proven (2026-06-28), and what remains

**Proven** (`completed_260628.md:7-27`), documentation-only, no composer code changed:

1. The **gesture** — an abstract figure on two decoupled planes (tonal, rhythmic) —
   is the right *altitude* for 2-voice texture and voice-relationship.
2. A **ruler** over per-voice gesture-figure profiles separates *every* composer
   pair (Bach vs Telemann hardest at p=0.005, LOO 70%) and does **not** separate
   Bach from himself (null LOO 50.2% ≈ chance).
3. The separation is **order-borne** — a contour-scramble that keeps the metric
   grid but permutes `(pitch,dur)` kills significance (p 0.009 → 0.16).
4. The **boundary** (§2).
5. An operator-ear generation ladder converged: v1 (marginals) bland → v2
   (+direction/succession/conversation) "different but Bach unconvincing" → v3
   (+motivic identity/imitation) "we're done".

**Remains** (all three finding deliverables OPEN): D1 promote the ruler to a
maintained, falsifiable repo tool; D2 author the alphabet + deployment grammar as
curated data; D3 build the four layers inside serenda as an A005 re-realiser.

---

## §2 The boundary (S4) — what the gesture stream owns

> gestures own **texture / counterpoint** (Bach vs galant) but **NOT concrete
> melodic identity** — that lives below, in the subject material →
> serenda's existing `subject_generator`. (`completed_260628.md:16-19`)

Proven by construction: `prove_v2` generated Telemann and Zipoli **byte-identical**,
because their difference is melodic material, not gesture-texture; the ruler
cannot and should not separate them. **Design rule:** the gesture stream never
dictates pitch identity. It sets *contrapuntal density, who-figures-when, the
bass role (pedal / functional / answering), and imitation degree*. The subject
(and its answer) come from `subject_generator`.

---

## §3 The gesture alphabet

Two alphabets exist in the reference code and must be treated separately:

| | figures | where | role |
|---|---|---|---|
| **Ruler tonal** (6) | ascent, descent, turn, neighbour, leap, repeat | `validate_method2.py:18` | **frozen** — the validated measure |
| **Ruler rhythm** (6) | run, sustain, dotted, syncope, plain, other | `validate_method2.py:19` | **frozen** |
| **Generator tonal** (7) | scale_up/down, skip_up/down, neighbour, leap, repeat | `prove_*.py:19` | finer deployment vocab |

**Decision (recommended, §8-C):** the ruler's 6-figure tonal alphabet is **frozen
as-is** — the discrimination proof is only reproducible on the exact alphabet it
was validated with; changing it re-opens every falsification test. The generator's
7-figure alphabet is a *separate, finer* deployment vocabulary that maps *onto* the
ruler's 6 for measurement (skip_up+scale_up→ascent, etc.). Finding #118's text
names the 7; this doc records the split so the two never silently diverge.

---

## §4 Deliverable 1 — the acceptance ruler as a repo tool (build FIRST)

The reusable core is `validate_method2.py`'s extraction + statistics, lifted into
a maintained tool with its falsifiable fixtures. **No new music; pure measurement.**

**Feature vector (29-dim, keep verbatim):** per-voice tonal(6)+rhythm(6) for
melody(top-note-per-onset) and bass(bottom), `seq_frac`(2, the order feature),
coordination(3: onset-sync fraction, mean registral gap in octaves, note-density
ratio). Each 2-track piece → one vector; z-scored across the pooled set; a
**composer region** = the centroid of its pieces' vectors.

**The three falsifiable fixtures (a validator that cannot fail proves nothing):**
- **must-flag** — Bach vs Telemann separate (centroid distance large, permutation
  p < ~0.05, LOO balanced accuracy ≫ 50%).
- **must-not-flag** — Bach vs Bach (random half-splits) ≈ chance (LOO ≈ 50%).
- **order-invariance** — contour-scramble (`shuffle_line`: keep the metric grid,
  permute `(midi,dur)`) collapses the Bach/Telemann separation toward the null.

**Hardening required before it is a repo tool:**
- Route DB reads through `analysis/corpus_reader.py` (the sanctioned reader), not
  raw SQL against a hardcoded `D:\…\all.db`. Regions come from the 9
  `corpus/*.db` (RULED §8-B), so `BACH=id 120` and surname lookups become
  a per-DB composer resolve.
- Fix the tonic: the prototypes read `keypitch` (notated); the project mandates
  the **inferred** key (`inferpitch`/`infermode`, `gesture_extraction.md:90-95`),
  with an opening-window inference fallback for pieces lacking a stored inferred key.
- Take an explicit **seed** parameter, not a module-global `random.seed(1729)`.
- **Add a membership scorer** (the ruler does not yet have one): score a *generated
  set*'s centroid distance to each composer region, with the null/shuffle sanity
  checks. This is the acceptance semantics finding #118 asks for — "lands in a real
  composer's region, not generic limbo" — which today's region-vs-region ruler
  cannot express.

Ship as a `check_*`/`Check*` pytest module + a callable tool. Gates corpus regen;
**never** a solver score.

---

## §5 Deliverable 2 — the authored grammar (A003 data) — THE CRUX

A per-composer YAML data contract, sibling to `src/corpus/vocab/*_gestures.yaml`,
holding the **curated** grammar (all already mineable from the reference scripts):

```
composer: bach
provenance: { source: corpus/bach.db, pieces: N, mined: 2026-07-.. }
marginals:            # prove_gestures.profile — per-voice tonal+rhythm distributions
  melody: { tonal: {...}, rhythm: {...} }
  bass:   { tonal: {...}, rhythm: {...} }
succession:           # prove_v2.mine — per-voice figure bigram tables
  melody: { tonal_bigrams: {...}, rhythm_bigrams: {...} }
  bass:   { ... }
conversation:         # prove_v2.Co — P(bass_rhythm | melody_rhythm)
  bass_given_melody_rhythm: {...}
imitation:            # prove_v3.mine
  degree: 0.59        # P(bass runs | melody runs); >=0.25 => contrapuntal answer
  bass_sustain: 0.14  # pedal (>0.12) vs functional when accompanimental
```

**The freeze-not-sample rule (the load-bearing decision).** The prototypes deploy
these tables by `rng.choices(weights=counter)` at every bar — a runtime Markov
surface A005 forbids. The production rule replaces sampling with **authored,
position-dispatched selection**:

- A mined transition table becomes an **ordered preference list** per (from-figure,
  position-class). Selection is **deterministic given the phrase position** — the
  planner picks the preferred continuation whose *deployment budget* is not yet
  spent, dispatched by `phrase_index`/`bar_idx` (**V001**), so a phrase realises a
  *composed* figure sequence, not a dice roll. Variety across a piece comes from the
  position schedule and the arc (§6 DIRECTION), not from an RNG.
- Where a genuine seeded choice is wanted (e.g. which of two equal-preference
  continuations), it is drawn **in the planner** from the sanctioned
  `content_rng` (A005: RNG in planner, determinism in executor), exactly as the
  periodic model draws its `GaitVariant`.

This converts "corpus proposes" into a fixed grammar the ear then disposes — and
it is the one part with **no reference implementation**; §9 flags the residual risk.

---

## §6 Deliverable 3 — the four layers as a `GestureStreamModel`

Realised as **a new `CompositionModel` subclass** + one `MODELS` registry entry +
a genre YAML — *zero orchestrator edits* (`composition_model/base.py:18-20`). Each
layer maps to an existing seam and **reuses** existing machinery (the generators'
ceiling was reinventing it badly):

| Layer | Seam | Reuses |
|---|---|---|
| **DIRECTION** — phrase goals bias selection toward apex/cadence | read the `DramaturgicArc` in `plan_spine`/`build_spans` | `arc_planner.plan_arc` (climax_bar, tension_curve, register apexes); mirror periodic's `plan_register_trajectory`. Wires the hardcoded `contour_apex` hooks (#0113) to the arc. |
| **SUCCESSION** — curated per-voice figure order | draw stream from `content_rng` in `build_spans`, stamp on the section spec; realise RNG-free in `render_body` | the **GaitVariant-on-FigurationSpec** precedent (`domain_plan.py:90-165`) |
| **CONVERSATION** — melody runs while bass holds; bass speaks at the cadence | the `lead_voice`/schedule field on the spec; the close is **free** | shared `plan_cadences` + driver `_render_cadences` (the #0071 slot/tells cadence engine) |
| **MOTIVIC IDENTITY + IMITATION** — recurring subject, answered per composer | `generate_pair` (seam 3a) via the `SubjectSource` port | `subject_generator` (returns a `GeneratedSubjectPair` that already carries the real/tonal/octave **answer**); imitation degree → `answer_type`/`opening_degree` + `EntrySpec.delay`, **not** a new answer engine |

**Per-voice gesture streams live in the PLAN**, drawn in `build_spans` from
`content_rng`, carried as an immutable dataclass on the section spec, and consumed
**RNG-free** in `render_body` — keeping the `.note` byte-reproducible. The
harmonic grid is built by the shared `plan_harmonic_grid` like every model.
Through-composed (`reprise_bars` → `[]`, honouring the no-reprises ruling).

**Do not reinvent:** voice-leading (`episode_solver` / `CounterpointSolver` port),
cadence (#0071), concrete subject + answer (`subject_generator`), register/arc
(`arc_planner`), output (`src/output/*`, `publisher`).

---

## §7 Phasing

- **P1 — Ruler (D1).** Lift + harden `validate_method2.py` into a repo tool with
  the three falsifiable fixtures + the membership scorer. No music. *(Resolves the
  DB-source + tonic + alphabet-freeze decisions.)*
- **P2 — Mining + grammar (D2).** A mining pass (from the sanctioned corpus DBs)
  emitting the per-composer YAML; the freeze-not-sample curation procedure; a
  falsifiable loader (rejects malformed grammar).
- **P3 — Model skeleton (D3a).** `GestureStreamModel` registered, driven by
  DIRECTION + SUCCESSION only, over the shared grid/cadence — first ear audition.
- **P4 — Conversation + imitation (D3b).** CONVERSATION schedule + subject via
  `generate_pair`, imitation degree gating the answer. Ear + ruler membership.
- Each phase is a separate branch/commit; each ear-gated; keyboard byte-identity
  guard holds for anything not intentionally changed.

---

## §8 Decisions (RULED 2026-07-11)

**A. The ruler vs. "the ear is the only oracle" (2026-07-09). — RULED: EXEMPT,
a character detector.** The gesture-figure ruler measures a **different** question —
composer *character / provenance* (does the output read as Bach vs Telemann,
order-borne) — **not** *quality* (free of dissonance / coherent), which is what
the proven-infeasible gate ([[bob-critical-isolation-assessment]]) tried and
failed. So it survives that ruling and proceeds as **D1's acceptance instrument**.
It is still **never a taste oracle**: the ear stays final for taste; the ruler
only certifies that the output carries *some* real composer's order-borne
character rather than sitting in generic limbo.

**B. DB source. — RULED: the sanctioned `corpus/*.db`.** Mine the grammar
and score the composer regions against the 9 baroque corpus DBs (full pieces,
`vPiece`; per the "analysis on the DB" ruling). The must-flag battery uses pairs
present there (Bach vs Telemann / Pachelbel / Handel / …). **Zipoli is dropped**
(not in the corpus DBs); the Telemann≡Zipoli boundary demonstration (§2) stands as
recorded history, not a live fixture. `all.db` is not used.

**C. Alphabet. — Proceeding on:** freeze the ruler's validated 6-figure tonal
alphabet; treat the generator's 7 as a finer deployment vocab mapping onto it
(§3). *(Recommendation adopted; flag if you disagree.)*

**D. Imitation — coarse vs. real. — Proceeding on:** the mined `P(bass run | melody
run)` only **gates how often the follower answers**; the actual answer is derived
by `subject_generator`. A true imitative-entry detector is a later refinement, not
P1. *(Recommendation adopted; flag if you disagree.)*

---

## §9 What the goal requires that this design does not yet address

Per the design discipline — the honest gaps:

1. **Freeze-not-sample is unbuilt and unproven (§5).** Every proven result used
   *sampling*; the ear ladder (v1→v3) that converged was RNG-driven. Converting a
   probability table to a deterministic position-dispatched rule may **lose the
   variety the sampling supplied** and read as mechanical. This is the single
   largest risk and needs an early ear probe in P2/P3, not a late discovery.
2. **The ruler measures whole real pieces; serenda pieces are short.** The proof
   used composer regions of full 2-track pieces (≥8 per composer, ≥30/≥20 notes).
   A ~28-bar generated piece is one point; "lands in the region" needs the new
   membership scorer (§4) *and* a decision on how many generated pieces make a
   trustworthy centroid.
3. **Bar-granular succession vs. sub-bar figuration.** The mined succession tables
   are one-figure-per-bar; serenda figuration is sub-bar. The mapping from a bar
   figure to a realised sub-bar figure is unspecified and may re-introduce the
   head-blind-figuration blandness (#0070) the finding attacks.
4. **The character axis may be narrower than "a composer."** The proof separated
   *contrapuntal vs. galant* strongly (Bach vs Telemann) but the boundary (§2)
   showed melodic-identity-only pairs (Telemann≡Zipoli) are invisible. The layer
   can deliver *texture-family* character, not a full composer fingerprint — set
   expectations accordingly. **Confirmed weaker on the corpus DBs (D2, 2026-07-11):**
   mined imitation is Bach 0.59 (matches the all.db proof) but Telemann **0.51**, not
   the proof's 0.11 — `corpus/telemann.db` has only 49 two-voice pieces, which
   skew contrapuntal. The galant-vs-contrapuntal contrast the grammar expresses via
   imitation is muted (the ruler still separates the two on the full vector); D3 must
   not lean on imitation degree alone for composer character.
5. **Missing precedent for DIRECTION on 2-voice.** #0113 (the arc/contour source)
   was superseded when 3-voice was excised; which current 2-voice path consumes
   the arc-driven apex must be re-derived against live code before P3.

---

## §10 Doc-drift this design fixes

- Revives `gesture_stream_method.md` (this file); the ruler spec (§4) subsumes the
  never-committed `acceptance_instrument.md`.
- Finding #118 `rules:` lists **D009**, which is merged into **V001** — correct on
  the next touch of the finding.
- Records the 6-figure (ruler) vs 7-figure (generator) alphabet split so the finding's
  "7 tonal figures" no longer silently contradicts the validated code.

---

*Related:* [[0070]] blandness ceiling (the target), [[0071]] cadence engine
(reused), [[0113]] direction+conversation, `gesture_extraction.md` (altitude),
`src/corpus/reference/subject_gestures.md` (the motivic-identity layer below).
