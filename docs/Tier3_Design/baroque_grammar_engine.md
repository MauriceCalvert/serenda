# The Baroque Grammar Engine

**A data-driven grammar-inheritance tree over a shared verb vocabulary.**

Status: **DESIGN** — first-principles; not yet built. This is the durable spec for a
`BaroqueGrammarModel`: one engine that hosts every baroque instrumental form as a node in
an inheritance tree, where a child inherits its parent's grammar and refines it, over a
single closed vocabulary of structural verbs.

Provenance: synthesised **from first principles** (deliberately not anchored to the current
renderers — the operator's instruction: "code comes later"). Derived via a design workflow
(four foundational passes → three complete architectures from different angles → adversarial
critique of each → synthesis → completeness pass). 2026-07-12.

Anchor: the shipped WTC-prelude line (the `prelude_arch` phase-bank + the `spun_gesture`
mined-cell family) is one leaf of this tree — `Prelude → ThroughComposed` and
`Prelude → RoundedBinary`. Reproducing it is the regression anchor for the build (§9).

---

## 0. The recipe, restated

The settled principle: **decent baroque = MINED CELL + AUTHORED FORM.** The characterful
material (the invariant cell / subject / head-gesture) is drawn per piece from a mined
gesture vocabulary; the form — the verb sequence and its tonal/temporal contract — is
authored grammar. This design makes the *form* a data object: a tree of grammar nodes, each
a partial grammar; a concrete piece resolves an inheritance chain (root → leaf) into exactly
one effective grammar and deploys it deterministically.

Three pillars:

1. **One closed alphabet** — 14 structural verbs (§1), shared by every node in the tree. A
   form is a *sentence* in these words. No node ever coins a new verb.
2. **An inheritance algebra** (§2) that folds a chain into exactly one ground grammar, or a
   located hard error — total, deterministic, order-independent.
3. **A finite tonal type-check** (§2.5) that decides, *before a single note exists*, whether
   a resolved form is coherent (the referent is founded, exactly one terminal home close, no
   hanging pedal, balanced panels).

Everything past the single seeded draw (§6, stage 4) is a pure function of the resolved
grammar: same `(node, seed)` ⇒ byte-identical score (A005). Humanisation is the only later
sanctioned RNG.

---

## 1. The shared verb vocabulary (14 verbs)

Grouped by what they act on. **Every note body — including the surface verbs — is derived
from the bound mined cell's motivic material, never an independent chord-arpeggiator** (the
cell-derived-surface constraint), so the mined-material-only rule holds across the FIGURED
surface, not just the "material" phases. **Sanctioned exception — the GATHER pedal point:**
GATHER's contribution is the sustained pedal itself (the tonal skeleton, a held scale
degree), and its idiomatic above-pedal figuration is the proven pedal-family renderer, not
a cell derivation. This is a deliberate carve-out (the pedal point is a structural anchor,
not figured material), required so the reproduced arch matches the shipped prelude's pedal
spans (§10 regression anchor); threading the cell through the above-pedal figure is a
possible later refinement, not a correctness obligation.

### Material verbs — deploy the per-piece mined cell(s)

| Verb | Role | Key params |
|---|---|---|
| **STATE** | *Birth.* Found a NAMED referent: assert a mined cell as fresh identity-bearing material and plant a key under it. The only verb that creates a referent; may found a cell-SET (subject+countersubject; two subjects; ground bass) whose relations were proven at pool build. | cell/set, key, referent_id, register, dwell, metric_anchor |
| **RESTATE** | *Block return.* Bring a founded referent back bodily at a chosen level: home recap (rounded/da-capo), dominant-or-tonic pillar (ritornello/concerto tutti), foreign relaunch (binary strain B). Refers, never founds. **Reserved for block/pillar/recap returns — never for imitative middle entries.** | referent, level, register, recap, extent, transform |
| **ANSWER** | *Imitation.* The **sole** verb for any imitative entry, including every fugal middle entry: a time-overlapped entry of a founded referent in another voice at a transposition, with real/tonal adjustment. `overlap→0` = stretto; `mode ∈ {prime, inverted, retrograde, augmented}` covers canon/counter-fugue with no new verb. | referent, voice, interval, overlap, tonal_adjust, mode |
| **COMBINE** | *Vertical.* Sound two founded referents together in invertible counterpoint, asserting vertical order and the invertibility contract (a relation proven over cell-tuples at pool build). Owns double-fugue simultaneity and subject-against-countersubject — what a single reproduced line (ANSWER) or a traded figure (SWAP) cannot express. | referent_a, referent_b, vertical_order, invertible_at |
| **SPIN** | *Development / fortspinnung.* Propagate ONE referent by harmonic sequence (falling-5ths/3rds/step); may withhold the tonic to build excursion pressure; carries `from_key→to_key` when the iteration itself modulates — but **never** sets `dominant_locked` (only TRANSIT-retransition does). The continuous-motion engine of preludes, concerto solo episodes, fugal episodes. | referent, pattern, steps, transpose_step, tonic_withheld, from_key, to_key |
| **GROUND** | *Ostinato.* Establish a repeating bass referent and iterate continuous divisions over it (chaconne/passacaglia). The one **accepted straddle** of the material/frame partition (a cyclically-restated bass hosting variation). Without it the Variation family is unseatable; the alphabet closes at 14 *with* it. | bass_referent, division_level, iterations, variation_rate |

### Frame verbs — the authored tonal skeleton

| Verb | Role | Key params |
|---|---|---|
| **TRANSIT** | *Journey.* Carry the tonal centre to a named pole by directed functional progression; `purpose ∈ {excursion, retransition}`. **TRANSIT(retransition) is the UNIQUE writer of `dominant_locked`** — the precondition a RESTATE-recap and the terminal home close both require. Distinguished from SPIN by being goal-directed rather than sequence-iterated; its body may still deploy cell-derived figuration (a spinning retransition). | from_key, to_key, route, purpose, span |
| **GATHER** | *Approach.* Converge register and pool voices onto a sustained bass degree (dominant pedal then tonic pedal; the fugal pedal-point). The run-up to a close — distinct from CLOSE (the arrival) and LIQUIDATE (which fragments identity rather than converging register). | pedal_degree, register_target, voices_pooled, duration |

### Surface verbs — texture and time

| Verb | Role | Key params |
|---|---|---|
| **INTENSIFY** | *Energy.* Signed change of rhythmic currency / textural density with material identity and harmony **held**: escalate/diminution raises it (terminal drive; a subject in diminution), augment/thin lowers it (a subject in augmentation; a durezze plateau). Irreducible — augmentation of an intact subject is expressible by no other verb. | sign, factor, scope, density_target |
| **SWAP** | *Carrier-swap.* Trade the SAME running figure between voices/hands while material and harmony stay invariant, sustaining perpetual motion in a thin texture (the WTC-prelude idiom; the durezze chain). Its two halves must be swap-complementary — a relation proven over the cell-tuple. **A mandatory sentence phase in Prelude** (carrier-swap non-negotiable), not a toggleable default. | carrier_from, carrier_to, figure, period |
| **CONTRAST** | *Sectioning + recursion + composition.* Open a discontinuous panel along `axis ∈ {metre, tempo, texture, scoring}` hosting its own nested sub-sentence OR a `delegate=<node-id>` (resolved in a fresh Σ cadence frame). `axis=scoring` realises tutti↔solo (the concerto). The one verb that opens a panel *bracket* (counted against `panel_ceiling`) and the tree's cross-family embedding point; `cell_inherit` threads the parent cell across a delegate seam. | axis, new_surface, sub_sentence, delegate, cell_inherit, return_after |
| **BREATHE** | *Negative space.* Insert a caesura: rhetorical silence or held/fermata sonority that suspends motion with **no** harmonic arrival (stylus fantasticus, phrase separation). Leaves `terminal_owed` unchanged (unlike CLOSE). | length, fill, locus |
| **LIQUIDATE** | *Dissolution.* Fragment a founded referent into cadential figuration (the run-up to a close): identity is broken down rather than converged (distinct from GATHER, which pools register with identity intact). The 14th verb. | referent, target_currency, span |

### Cadence verb — the sole arrival

| Verb | Role | Key params |
|---|---|---|
| **CLOSE** | The sole arrival-maker: `strength ∈ {half, authentic, deceptive, plagal, phrygian-half}`, at a named `locus` key, with `finality ∈ {interior, terminal}` and a Picardy raised third at a minor final. It clears `terminal_owed` **only** when `finality=terminal ∧ locus=home`; an interior close at `locus=home` articulates (rondeau refrain, binary double-bar in home) *without* discharging the terminal obligation. Exactly one terminal home close per atomic resolved node. | strength, locus, finality, picardy, approach |

Partition for the recipe (14 verbs): **MATERIAL** = {STATE, RESTATE, ANSWER, COMBINE,
SPIN, GROUND}; **FRAME** = {TRANSIT, GATHER, CLOSE}; **SURFACE** = {INTENSIFY, SWAP,
CONTRAST, BREATHE, LIQUIDATE}.

---

## 2. The inheritance algebra

**Model.** Monotone typed specialisation down a **single-parent spine**, plus
**constraint-and-default-only mixins** (mode / national / character). A node stores only its
delta (prototypal) and denotes a *set* of admissible pieces. The constraint strata are
subset-monotone (subtype = subset); the sentence stratum is elaboration-monotone under an
explicit preservation invariant (§2.4). Resolving a leaf folds its ancestor chain + attached
mixins into exactly one ground grammar, or a located hard error. Total, decidable,
order-pinned.

### 2.1 Dimensions: CONSTRAINT xor DEFAULT (and "drawn" is not a third bucket)

A fixed finite dimension schema Δ, each dimension classified **once at the root** as
CONSTRAINT (normative, narrow-only) or DEFAULT (non-normative, cascade). A dimension is
*never* a constraint in one node and a default in another — this kills cross-stratum
collision by construction.

A **DRAWN** choice is not a third bucket: it is a CONSTRAINT dimension whose residual
admissible set has cardinality > 1 and which an instantiable node exposes on its
`seed_surface`; the seed picks a point from the surviving set. A DEFAULT resolves to a single
value and is **never** drawn.

- **CONSTRAINT**: mode, voices, forces (scoring), panel_ceiling (ℕ∪∞, meet = min), metre,
  cadence_inventory (product of class × locus × finality flags), tonal_plan, cell_traits,
  currency, register, sequence_engine (domain), foreign_relaunch_key (domain), length_band,
  seed_surface.
- **DEFAULT**: tempo, harmonic_rhythm.

This is the decisive move that eliminates variant-explosion (see §2.4 two-way-resolution ban).

### 2.2 Constraint narrowing — lattice meet

Each dimension carries a bounded lattice ordered by admissibility (mode = powerset ∩;
voices/forces = interval/set ∩; panel_ceiling = min; cadence_inventory = product-of-flags;
sequence_engine/foreign_key = domain ∩; cell_traits = trait conjunction ∧; tonal_plan =
templates ordered by "refines"). Accumulated `C* = ⊓` over the chain + mixins,
coordinate-wise. Meet is commutative + associative + idempotent, so `C*` is **independent of
fold order** — constraints need no chosen order.

Constraints may be **parametric domain-narrowings**: `away_pole ∈ idiomatic(mode)` = {dominant}
if major, {relative-major, minor-dominant} if minor; `picardy` allowed iff `mode ∋ minor`.
Binding an upstream param downstream shrinks the dependent domain automatically — no override,
still a plain meet, still confluent.

- A residual domain of cardinality > 1 at an instantiable leaf goes onto the `seed_surface`.
  **This is the only route to a sub-choice.**
- **Empty meet on any dimension = hard error** located at the offending node.
- A child that **widens** (re-admits a narrowed class, raises a lowered ceiling) = hard error
  naming node + ancestor + dimension. The remedy is to state the constraint more permissively
  *at the ancestor* (the parent-altitude audit).

### 2.3 Default override — cascade

Last-writer-wins per key, pinned by a total order: spine root → leaf first, then mixins in the
fixed precedence rank **spine ≺ mode ≺ national ≺ character**. Two mixins of the *same*
precedence class writing the *same* default key = hard error (no intra-class tie-break). A
default advertises no guarantee, so overriding one can never break an ancestor promise. A
default key is never also on the `seed_surface`, so "resolved default vs draw" can never
conflict.

### 2.4 Sentence patch — elaboration-monotone, spine-only

**The preservation invariant.** A child's resolved sentence must contain **every ancestor
phase id, in the ancestors' relative order** (a subsequence embedding); ancestor phase
params/local-constraints may only be narrowed, never widened or verb-swapped. *This* is the
checkable meaning of "sentence refinement" — the naive subset claim is false for this stratum
and is dropped.

Only three ops, and **only spine nodes may use them** (mixins never patch the sentence, so the
sentence fold is strictly linear along the single spine and trivially confluent):

- `bind(id, verb | sub-sentence | delegate)` — fill a HOLE phase, keeping its id.
- `override(id, {params?, local_constraints?})` — params cascade; local tonal
  pre/postconditions and cadence-class **narrow only**; never widens, never swaps the verb.
- `insert(anchor_id, before|after, phase)` — splice a phase with a FRESH id (collision = hard
  error) drawn from the closed 14, between existing ids, preserving the ancestor subsequence.

There is **no remove and no destructive reorder** in the inheritance path. A phase an ancestor
might not always want is marked `optional?` and dropped (if at all) by a `seed_surface`
inclusion draw at realisation — never by a descendant deleting it. This closes two holes: the
"remove+insert circumvents the swap guard" hole, and the "child authors an unrelated sentence
yet calls itself a refinement" hole. After every node's patch batch, the full tonal type-check
(§2.5) re-runs, so any unsoundness is caught at resolution, before any draw.

### 2.5 The tonal type — a finite automaton Σ

The sentence is a real type. **Σ** is a finite symbolic record: `region` ∈ a bounded slot set
{home, dominant, subdominant, relative, mediant, away1, away2, dominant_of_home, foreign_a,
foreign_b} (§8 open decision: the count bounds how chromatic a form can be; overflow is a
located hard error, no fallback); `referents ⊆` a bounded id set; `dominant_locked`, `pedal`,
`terminal_owed` ∈ bool; `carrier`; `forces ∈ {tutti, solo}`; `currency ∈ {low, mid, high}`;
`panel_depth ∈` bounded ℕ.

Each verb is a **partial transition** Σ ⇀ Σ, defined only where its precondition holds:

- `RESTATE.pre`: referent ∈ Σ. `ANSWER.pre`: referent ∈ Σ ∧ voices ≥ 2.
  `COMBINE.pre`: two referents ∧ the invertibility relation flagged.
- `TRANSIT(retransition).post`: `dominant_locked := true`, `region := dominant_of_home` — the
  **unique** writer. `SPIN.to_key` may reach any region but never sets `dominant_locked`.
- `RESTATE(recap).pre`: `dominant_locked`.
- `CLOSE(terminal).pre`: `region = home ∧ terminal_owed`; post clears `terminal_owed`.
  `CLOSE(interior, locus=home)`: legal, leaves `terminal_owed` unchanged.
- `CONTRAST`: `panel_depth += 1` opening a bracket auto-closed (`-= 1`) at its
  sub-sentence/delegate end, and `CONTRAST-count += 1`.

A sentence **type-checks** iff the composition is defined on σ₀ and σₙ ∈ **Accept** = {≥1
referent founded; `terminal_owed` cleared exactly once by a terminal home close; ¬pedal;
`panel_depth = 0`; `CONTRAST-count ≤ panel_ceiling`}. The panel_ceiling↔CONTRAST-count wire
makes *continuity a typed property*; the `dominant_locked` writer-uniqueness makes the
retransition single-valued.

### 2.6 Delegation frame

`CONTRAST(delegate=N)` recursively resolves N in a **fresh Σ frame**: carrier / register /
voice / forces thread across the seam, and the cell/referent threads too iff `cell_inherit =
true`; `terminal_owed` is **scoped to the frame**, so N's terminal close discharges N's own
obligation, never the parent's. The "exactly one terminal home cadence" law is therefore **per
atomic (non-delegating) resolved node** — composites (Suite, Minuet-with-Trio,
Toccata-and-Fugue, sonata-da-chiesa Cycle) are legal, each movement closing in its own frame.

### 2.7 Resolution theorem

For any node with a finite acyclic ancestor chain + mixins: the fold terminates (finite chain,
bounded-height lattices, elaboration-monotone linear sentence patch, decidable finite-automaton
type-check) and yields **exactly one** ground grammar or a located error; the result is
order-independent because the only order-sensitive stratum (defaults) is pinned by the fixed
precedence rank (with same-class collisions forbidden) and the sentence stratum is linear on
the spine.

**No degrading fallback anywhere.** Empty meet, empty cell/tuple pool, surviving hole at a
leaf, id collision, stranded precondition, region-slot overflow, sizing/tonal infeasibility
over the band, or a preservation-invariant violation = a hard error naming node + dimension +
fix.

### 2.8 Operator rulings, expressed as algebra

- **"No interior cadences — keep only the final cadence"** = the CONTINUOUS FORMS
  (ThroughComposed / moto), *not* the family, meet `cadence_inventory` to forbid interior
  structural close at any locus. Every other form keeps interior closes, because locus ×
  finality are dimensions and an interior home close never clears `terminal_owed` — which is
  exactly what makes rondeau / da-capo / binary legal.
- **"Carrier-swap non-negotiable"** = Prelude's sentence carries a mandatory bound `SWAP`
  phase (a preserved ancestor id), not a toggleable default.
- **Picardy** = a point-narrow at a minor terminal close.
- **Character ruler** = a hard *floor* mixin (constraint + default), ear-oracle exempt, with no
  soft-weighting semantics (there is no weighting stratum).

---

## 3. The node schema

A node is a typed record; a child supplies only deltas.

**Structural fields**
- `id` — unique addressable name; the tree namespace. A leaf id instantiates a piece; an
  interior id is what descendants `extends`.
- `extends` — exactly ONE spine parent id (null only at the root). Must resolve, be acyclic,
  terminate at the root.
- `mixins` — optional list (mode / national / character). **Constraint + default only — never
  patch the sentence.** Folded in the fixed precedence rank; commute on constraints, ranked on
  defaults; two same-class mixins writing the same default key = hard error.
- `abstractness ∈ {abstract, instantiable}`. Abstract nodes may carry HOLES (unbound phases,
  poles as parametric domains). An **instantiable leaf is fully ground**, defined precisely as:
  every normative constraint met, every sentence hole filled, the sentence type-checks to
  Accept — while residual multi-point CONSTRAINT domains remain and constitute *exactly* the
  declared `seed_surface` (a residual domain is not a hole; a hole is an unfilled sentence
  phase or an unpinned normative datum). Only instantiable leaves accept a seed.

**The partial grammar (C, S, D)**
- `constraints (C)` — a point in the product lattice over Δ (§2.1). Every coordinate
  narrow-only; may be a parametric domain-narrowing. `cadence_inventory` is a product of (class
  × locus × finality) flags, so away-key authentic closes, interior home closes and terminal
  home closes are *distinct* dimensions — the basis of the interior-cadence policy.
- `phase_sequence (S)` — an ordered list of phases, each `{ id (stable, symbolic), body: an
  atomic verb | a nested sub-sentence | delegate=<node-id> (+cell_inherit), params,
  tonal_binding (key-relative, with pre/post Σ-predicates), local_constraints (narrow-only),
  weight ∈ ℚ⁺, optional?, hole? }`. Refined only by {bind, override, insert} under the
  preservation invariant.
- `defaults (D)` — the cascade layer {tempo, harmonic_rhythm}. No default is ever on the
  `seed_surface`.

**Material / plan fields (all narrow-only)**
- `cell_traits` — the admissible-cell PREDICATE (metric/upbeat shape, ambitus, contour,
  currency, spinnability, tonal-answerability, cadential fit, transposability to named poles,
  mode-affinity, character idiom tells). A cell-SET carries one predicate per element **plus
  the RELATIONS between them** (invertibility for COMBINE, swap-complementarity for SWAP,
  ground-cyclability for GROUND) — relations are pool constraints, not per-element traits.
- `metre` — time signature, beat unit, upbeat policy, hypermetre, characteristic cadence
  rhythm.
- `tonal_plan` — the key-relative journey template: ordered poles + the away-pole domain rule
  (parametric on mode), tonic-withholding, the `dominant_locked` retransition target,
  terminal-close type. Concrete home key binds only at realisation.
- `seed_surface` — the explicit, **canonically ordered** tuple of choices the seed may vary,
  each a residual CONSTRAINT domain, in a fixed field order (home_key, cell/cell-tuple,
  away_pole-residual, sequence_engine-residual, spin-turn band, total_length band,
  optional-phase inclusions, forces/scoring plan, picardy, delegate/sub-node choices). The
  fixed order is what makes `(node, seed)` byte-reproducible across implementations. Proven
  feasible over its whole range at resolution.
- `length_band` — total-length interval + weighting that apportions it across the spine,
  bar- and hypermetre-quantised.

**Well-formedness** (falsifiable; runs at resolution and as a post-check; ships with fixtures
it MUST reject — a widened constraint; a mixin patching the sentence; a child dropping/reordering
an ancestor phase; a RESTATE-recap whose `dominant_locked` was set by a SPIN rather than a
TRANSIT-retransition; a middle entry written as RESTATE instead of ANSWER; CONTRAST-count over
ceiling; unbalanced panel_depth; a cell-tuple that passes per-element but fails invertibility; a
delegate terminal close discharging the parent frame; a region-slot overflow; an empty pool; a
surviving hole; a default key also on the seed_surface).

---

## 4. The grammar tree (to real depth)

```
BaroqueGrammar [ROOT · abstract] — universals ONLY; under-commits every dimension a sibling contradicts.
  FIXES: the closed 14-verb alphabet; the mined-cell+authored-form recipe (incl. the cell-derived-surface
    rule); functional tonal syntax (tonic=centre, dominant=chief pole, argument=departure-and-return);
    CLOSE = sole structural punctuation; deterministic single-draw realisation.
  ROOT SENTENCE = [ BODY(HOLE) ]  — NO mandated top-level STATE/CLOSE; those are ACCEPT obligations.
  ACCEPT (on the fully-resolved, flattened, Σ-threaded tree): ≥1 referent founded; EXACTLY ONE terminal
    home CLOSE per atomic frame; ¬pedal at σn; panel_depth balanced; CONTRAST-count ≤ panel_ceiling.
  MIXINS (constraint+default ONLY; rank spine≺mode≺national≺character):
    ModeMixin{Major|Minor}   — Minor: away_pole → {relative-major, minor-dominant}; picardy@terminal allowed;
                               cell_traits ∧ minor-third + raisable leading-tone.
    NationalMixin{French|Italian} — narrows metre / characteristic-rhythm (never patches the sentence).
    CharacterMixin{Bach|Corelli|Handel|Rameau|…} — a hard PROVENANCE FLOOR: ∧-narrows cell_traits to the
                               composer's idiom tells + sets idiom defaults. Ear-oracle exempt.
  |
  +-- Prelude [FAMILY] — bind(BODY → spun-cell arch). MEET panel_ceiling:=1; voices:=[2,3] default 2;
  |     single tempo/metre; SPIN + a MANDATORY SWAP phase (carrier-swap non-negotiable).
  |     +-- ThroughComposed — MEET panel_ceiling:=0; NO interior structural CLOSE at any locus (the
  |     |     "no interior cadences" ruling scoped HERE). sentence: STATE(head) → SPIN(withhold_tonic, to=away)
  |     |     → SWAP → TRANSIT(retransition, sets dominant_locked) → GATHER(dominant) → GATHER(tonic)
  |     |     → INTENSIFY(escalate) → LIQUIDATE → CLOSE(terminal, home).
  |     |     +-- ThroughComposedMajor    +-- ThroughComposedMinor [picardy]
  |     +-- TwoRepriseBinary — insert(after SPIN): CLOSE(interior, locus=away_pole) ; RESTATE(relaunch,
  |     |     level=foreign) ; SPIN(wider) ; TRANSIT(retransition). No head-return.
  |     |     +-- …Major [away_pole:=dominant]    +-- …Minor [away_pole DRAWN {relative-major, minor-dominant}]
  |     +-- RoundedBinary — the TwoReprise sentence THEN insert(before the terminal tail):
  |     |     TRANSIT(retransition) → RESTATE(head, recap=true, level=tonic). The reprise IS the refinement.
  |     |     +-- …Major    +-- …Minor [away_pole DRAWN residual; picardy]
  |     +-- RitornelloPrelude — STATE → SPIN → RESTATE(dominant pillar) → SPIN → RESTATE(tonic pillar)
  |     |     → GATHER(tonic) → CLOSE(terminal).
  |     +-- FastSlowBipartite — panel_ceiling(1) honoured: <fast arch> → CONTRAST(axis=tempo, BREATHE)
  |           → <slow arch> → CLOSE(terminal).
  |
  +-- Concerto [FAMILY] — bind(BODY → ritornello-with-solo). MEET forces:={tutti,solo}; panel_ceiling:=high;
  |     CONTRAST(axis=scoring) generative. (Seats the flagship; no new verb.)
  |     +-- RitornelloConcerto [e.g. bwv1054/i] — STATE(ritornello head, tutti, home) →
  |           CONTRAST(scoring=solo, sub=[SPIN(solo episode) → TRANSIT(excursion)]) → RESTATE(head, tutti,
  |           dominant pillar) → CONTRAST(scoring=solo, wider) → RESTATE(head, tutti, further pole) →
  |           TRANSIT(retransition) → RESTATE(head, tutti, tonic pillar) → GATHER(tonic) → CLOSE(terminal).
  |
  +-- Toccata [FAMILY] — MEET panel_ceiling:=high; CONTRAST generative; free-flourish framing; admits an
  |     embedded imitative core via delegation.
  |     +-- SectionalToccata — bind(BODY): CONTRAST(flourish) → CONTRAST(plateau) →
  |     |     CONTRAST(fughetta: delegate=Fughetta.3Voice, cell_inherit=true) → CONTRAST(close-flourish).
  |     +-- ToccataAndFugue — head flourish → CONTRAST(delegate=SimpleFugue, fresh cadence frame) →
  |     |     flourish close → CLOSE(terminal).
  |     +-- DurezzeELigature — GATHER-anchored 7–6/2–3 suspension chain via SWAP; INTENSIFY=thin; one CLOSE.
  |
  +-- Fugue [FAMILY] — MEET panel_ceiling:=0; ANSWER + COMBINE generative; cell is a SET (subject
  |     [+countersubject]) with the invertibility RELATION proven at pool build.
  |     +-- SimpleFugue — Exposition(STATE(subj,home) → ANSWER(voice=2, interval=fifth, tonal_adjust=auto)
  |     |     → COMBINE(S, CS)? → ANSWER(voice=3)) → [SPIN(episode) → ANSWER(middle entry, transposed)]*
  |     |     → (ANSWER(overlap~0)=stretto)? → GATHER(dom→tonic) → CLOSE(terminal). (Middle entries ANSWER,
  |     |     never RESTATE.)   +-- .3Voice → .3VoiceMajor/.3VoiceMinor   +-- .4Voice → …
  |     +-- DoubleFugue [two founded referents; COMBINE load-bearing] → .Successive / .Simultaneous
  |     +-- CounterFugue — exposition ANSWER(mode=inverted); a pure answer-param narrow (a species = ZERO new verbs).
  |     +-- Fughetta — one exposition + brief episode + terminal; the EMBEDDABLE core Toccata/Concerto delegate to.
  |
  +-- Variation [FAMILY] — MEET panel_ceiling:=0; GROUND generative; cell_traits ∧ a cyclable-bass referent.
  |     +-- Chaconne — STATE(bass_ref) → GROUND(division_level, iterations, escalating) → GATHER(tonic) → CLOSE.
  |     |     +-- ChaconneMajor   +-- ChaconneMinor [descending-tetrachord ground + picardy]
  |     +-- Passacaglia — strict ground; may CONTRAST(delegate=Fughetta) a fughetta variation panel.
  |
  +-- Rondeau [FAMILY] — bind(BODY → refrain/couplet chain). Each refrain ends CLOSE(interior, home) — legal,
  |     NOT discharging terminal_owed; the FINAL refrain ends CLOSE(terminal, home).
  |     +-- RondeauForm — STATE(A, home) → CLOSE(interior, home) → CONTRAST(couplet B) → RESTATE(A) →
  |           CLOSE(interior, home) → CONTRAST(couplet C) → RESTATE(A) → CLOSE(terminal, home). (Rameau rondeaux.)
  |
  +-- Suite/Dance [FAMILY] — re-specialises the SAME two-reprise/rounded binary skeleton + a dance-topic
  |     SURFACE contract (metre, tempo class, upbeat, phrase+cadence rhythm); danced once. Adds ZERO verbs
  |     — only CONSTRAINTS (the proof the alphabet sits at FORM altitude).
  |     +-- Allemande · Courante{French|Italian} · Sarabande · Gigue{French|Italian} · Minuet{TwoReprise|
  |         Rounded|WithTrio(composite, delegates each panel)} · Gavotte · Bourrée · Passepied · Loure · Polonaise
  |
  +-- Cycle [FAMILY · COMPOSITE] — bind(BODY → movement chain); each movement is a CONTRAST(delegate=<form
        node>, fresh cadence frame). "Exactly one terminal home CLOSE" is PER ATOMIC frame, so many movements
        each closing is legal.
        +-- SonataDaChiesa [grave / allegro-fugue / adagio / allegro] (Corelli trio sonatas.)
        +-- ConcertoCycle [RitornelloConcerto(fast) → slow aria node → RitornelloConcerto(fast)]
```

**Arbitrary-depth witness** (each edge only binds/narrows/parametrises or spine-inserts; no
edge removes/reorders an ancestor phase; mixins never touch the sentence):
`BaroqueGrammar → Suite/Dance → Gigue → GigueFrench` (spine insert: 2nd-strain
`ANSWER(mode=inverted)`) `→ GigueFrenchMinor` (+Minor mixin) `→` [+Bach mixin] `→` a spine
sub-node narrowing `ANSWER.overlap:=~0` (stretto second strain). The depth-6 leaf ⊑ all
ancestors on the constraint strata by transitive meet; its sentence preserves every ancestor
phase id in order. Depth is taken **only** where the music genuinely bifurcates and via a
sentence insert or a constraint narrow — never by a bare parametric point the seed could draw
(that would be a redundant node, forbidden by the two-way-resolution ban).

---

## 5. Worked examples

### RoundedBinaryMinor  (= RoundedBinary → Prelude → Baroque, + Minor mixin)

- **Prelude** binds the body to `[STATE(head, ref=H) → SPIN(spin, falling-5ths) → SWAP(swap,
  mandatory) → GATHER(gather) → CLOSE(fin, terminal, home)]`; meets `panel_ceiling:=1`,
  `voices:=[2,3]`; `cell_traits ∧ {spinnable, swap-complementary(H)}`.
- **RoundedBinary** (elaboration-monotone; every Prelude id survives, in order):
  `override(spin → strain-A SPIN, to=away_pole)`; `insert(after spin)`: `CLOSE(medial, interior,
  locus=away_pole)` ; `RESTATE(relaunch, level=foreign)` ; `SPIN(spinB, wider)` ;
  `TRANSIT(retrans, purpose=retransition → sets dominant_locked)` ; `RESTATE(reprise, recap=true,
  level=tonic, transform=identity)`. `gather → fin` become the terminal tail. `away_pole ∈
  idiomatic(mode)` (parametric, mode still unbound).
- **+Minor** meets `mode:={minor}` ⇒ `away_pole` auto-narrows to the 2-element residual
  {relative-major, minor-dominant} (a *drawn* residual — there are **no** `.RelativeAway` /
  `.DominantAway` child nodes); `picardy@(terminal,home):=allowed`; `cell_traits ∧ {minor-third,
  raisable leading-tone}`. Sentence patch is minimal: `override(fin, {picardy:allowed})`.
- **seed_surface** (ordered): (home_key in minor band, cell from pool, away_pole ∈
  {relative-major, minor-dominant}, sequence_engine residual, spin-turns[3..6], total_length
  band, optional inclusions, picardy on/off).
- **Type-check**: `reprise.pre` (`dominant_locked`) is met — and met *only* because `retrans`
  is a TRANSIT-retransition (a SPIN that merely reached the dominant would not satisfy it); the
  medial close is interior@away so `terminal_owed` is untouched; `fin` is the sole terminal home
  close; `CONTRAST-count 0 ≤ ceiling 1` ⇒ Accept.
- **Realise** in Am, seed draws `away_pole=relative-major`: strain A Am→C; medial authentic in
  C (interior, away); relaunch + wider spin; retransition stands on E (raised leading-tone G♯)
  setting `dominant_locked`; reprise Am; terminal close with Picardy (raised third).

### SectionalToccataMinor  (= SectionalToccata → Toccata → Baroque, + Minor)

Four `CONTRAST` panels, each a bracket that auto-closes: P1 flourish =
`CONTRAST(texture, sub=[STATE(cell, ref=X) → INTENSIFY(escalate) → BREATHE])`; P2 plateau =
`CONTRAST(sub=[GATHER(pedal) → INTENSIFY(thin) → BREATHE])`; P3 core =
`CONTRAST(delegate=Fughetta.3Voice, cell_inherit=true)`; P4 =
`CONTRAST(sub=[INTENSIFY(escalate) → LIQUIDATE(X) → CLOSE(terminal, home)])`. The root's
founding STATE lives in P1 and the terminal CLOSE in P4 — not top-level phases; the root
mandates no top-level STATE/CLOSE, only the Accept obligation, so this is a monotone
refinement. **Cross-delegate coherence** (`cell_inherit=true`): the pool is built on the
*intersection* of the flourish predicate AND Fughetta.subject's tonal-answerable predicate, so
one mined cell X is legal as both flourish material and fugue subject; the parent's bound X
threads across the P3 seam and the Fughetta does not draw its own. Empty intersection ⇒
infeasible hard error *before* the draw. The delegated Fughetta resolves in a fresh Σ frame
whose terminal close discharges *its own* `terminal_owed`; the toccata's single terminal home
close is P4's.

### SimpleFugue.3VoiceMinor  (= SimpleFugue.3Voice → SimpleFugue → Fugue → Baroque, + Minor)

Fugue meets `panel_ceiling:=0` (a fugue is continuous), `voices:=[3,4]`; the cell is a SET
{subject S [+ countersubject CS]} whose invertibility is a relation proven over the cell-tuple.
Exposition: `STATE(S, home) → ANSWER(voice=2, interval=fifth, tonal_adjust=auto) → COMBINE(S,
CS) → ANSWER(voice=3) → [SPIN(episode) → ANSWER(middle entry, transposed)]* →
(ANSWER(overlap~0)=stretto)? → GATHER(dom→tonic) → CLOSE(terminal)`. **Middle entries are
ANSWER, never RESTATE** (the disambiguation fix; a fugue has no block/pillar returns). +Minor:
`ANSWER.tonal_adjust` auto-resolves to the minor tonal answer; Picardy at the final. An
*augmentation* middle entry is `INTENSIFY(sign=augment, scope=subject)` — the only expression
of augmentation, proving INTENSIFY irreducible even inside the fugue.

### RitornelloConcertoMajor  (bwv1054/i shape; = RitornelloConcerto → Concerto → Baroque, + Major)

Concerto meets `forces:={tutti,solo}` (the scoring dimension — the gap that made bwv1054/i
inexpressible); `CONTRAST(axis=scoring)` generative. `STATE(R, tutti, home, ref=R) →
CONTRAST(scoring=solo, sub=[SPIN(solo episode, from R fragments) → TRANSIT(excursion,
to=dominant)]) → RESTATE(R, tutti, dominant pillar) → CONTRAST(scoring=solo, wider) → RESTATE(R,
tutti, further pole) → TRANSIT(retransition) → RESTATE(R, tutti, tonic pillar, recap) →
GATHER(tonic) → CLOSE(terminal)`. Tutti/solo alternation with **zero new verbs**. The
solo-episode SPIN uses R's own fragments (cell-derived-surface), so the solo material is the
same mined identity spun thinner.

---

## 6. The generation model (node id + seed → notes)

Eight stages; **stage 4 is the sole randomness and fires before a single note exists.**
Delegation recurses on a deterministic sub-stream; `(node, seed)` is byte-reproducible.

1. **RESOLVE the chain** (pure, seed-free) — §2. Product: one candidate ground grammar, or a
   located error.
2. **TYPE-CHECK + whole-surface feasibility** (pure) — flatten the sentence tree, walk it
   through Σ from σ₀; reject if any precondition is unmet or σₙ ∉ Accept. Then prove feasibility
   over the *entire* seed_surface: `length_band.min ≥ Σ(phase floors)` and apportionment total
   over the band; the away-pole rule assigns concrete keys totally over the key-band; every
   residual domain on the surface is realisable. All failures are located hard errors *before*
   any draw.
3. **BUILD the admissible-cell pool** (pure, relational) — filter the mined vocabulary by the
   effective predicate; for a cell-SET, build over tuples satisfying every per-element predicate
   AND every relation; for `CONTRAST(delegate, cell_inherit=true)`, intersect the parent and
   delegate predicates. Empty pool = hard error; never synthesise a fallback cell.
4. **SINGLE seeded draw** (the only RNG) — one structured draw over the canonically-ordered
   `seed_surface`. Emit an immutable PLAN. Nothing downstream ever draws again.
5. **BIND the cell(s)** (pure) — resolve each plan cell id to its concrete key-relative
   skeleton; assert predicate/relations.
6. **SIZE the phases** (pure) — apportion the plan's total across the spine by
   weight/optionality; feasibility was proven over the band in stage 2, so a drawn length
   cannot fail here.
7. **RESOLVE the tonal journey** (pure) — instantiate the key-relative template against the
   concrete home key; assign every phase and internal pole a concrete key.
8. **DEPLOY verbs + assemble + post-validate** (pure) — walk the sized, tonally-resolved spine,
   invoking each verb as a pure function `verb(cell(s), harmonic_contract, bar_span, params,
   running_Σ) → events`, threading voice/register/carrier/scoring forward. FRAME/SURFACE verbs
   derive their notes from the bound cell (never an arpeggiator). A `CONTRAST(delegate=N)`
   resolves N (stages 1–8) in a fresh Σ frame on a PRNG sub-stream derived deterministically
   from `parent seed + phase id`. Concatenate; re-run the constraint set as a post-check
   (voice-leading, compass, one terminal home close per atomic frame, literal-repeat guard).
   Any violation is an engine/grammar error to fix at source.

**Determinism invariant**: stages 1–3 precede the draw and are seed-free; stage 4 is the sole
draw; stages 5–8 are pure functions of (effective grammar, plan, forward-threaded Σ). Same
`(node, seed)` ⇒ byte-identical score. Humanisation is the single sanctioned later RNG, past
the engraving boundary.

---

## 7. What this design does NOT address (honest gaps)

1. **Note-making bodies.** Each verb is specified only by its Σ contract and pre/postconditions;
   the actual deterministic realisation (voice-leading, suspension resolution, real-vs-tonal
   answer computation, the invertible-counterpoint solver behind COMBINE, seam counterpoint, and
   the cell-derived figuration the frame/surface verbs must produce) is asserted, not proven
   correct. Counterpoint correctness at seams is post-validated, not guaranteed by construction.
2. **Quality ≠ admissibility.** The type system proves a grammar well-formed and a cell
   trait-legal; it says nothing about whether the result sounds good. A piece can type-check
   perfectly and be dull. Acceptance still requires the ear oracle — entirely outside this
   formal object.
3. **Mined-trait and relation honesty.** The whole predicate/pool machinery assumes the mining
   layer emits a rich, stable, correct trait profile AND correct relations. If a tag or relation
   flag is coarse or wrong, the pool filter is unsound and "legal by construction" is a lie the
   formalism cannot detect.
4. **Empty pools at constrained leaves / tuple combinatorics.** No-fallback + AND-narrowed
   predicate + relations means a heavily-constrained leaf (minor + dance + ambitus +
   tonal-answerable + invertible countersubject) may match NO mined tuple — an unrecoverable
   resolution error the per-piece operator cannot fix (the "source" is the frozen corpus). The
   productive `(node, seed)` space is bounded by what the corpus supplies and is not
   characterised here.
5. **Cross-piece variety.** Determinism guarantees byte-reproducibility, not distinctiveness
   across seeds. With no weighting stratum (removed to resolve the character-mixin contradiction)
   the draw is uniform over the pool; nearby seeds may draw similar cells/params and produce
   near-identical pieces. There is no cross-piece stylistic-sampling policy. *(Direct tension
   with the spun_gesture goal — see §8.)*
6. **Large-scale rhetoric / proportion.** Sizing gives feasibility, not aesthetic proportion,
   convincing phrase-rhythm, long-range harmonic pacing, or the felt arch of tension.
7. **Symbolic-Σ blind spots.** The finite Σ keeps the type-check decidable but defers real key
   arithmetic, exact voice-leading distances and precise register/compass to realisation — so a
   tonally-fine symbolic plan can voice out of compass and only surface at stage 8. The
   region-slot count also silently bounds how chromatic a form can be (§8).
8. **Cell-character vs distant-pole fit.** The trait predicate has no notion of "fits at pole X
   but not pole Y"; a cell that spins beautifully near home may be forced into a foreign region
   where its idiom no longer fits, with no grammar-level guard.
9. **Ornamentation / performance** — correctly deferred to humanisation.
10. **Scoring texture realisation.** The `forces` dimension seats tutti/solo *structurally*; how
    a tutti block is voiced against a solo line is note-body work not specified here.
11. **Verb-set minimality is argued, not mechanically proven.** A future form could expose a
    move the 14 cannot express cleanly, forcing a (deliberately expensive) root-level revision.
12. **Defaults-vs-constraints bucketing** is fixed once at the root schema; the algebra polices
    monotonicity, not normativity. A genuine invariant miscategorised as a DEFAULT is silently
    overridable and no machine check catches it — the one modelling-discipline hazard.

---

## 8. Resolved decisions (operator, 2026-07-12)

All ten open decisions below were **resolved by the operator** and are now the build
contract (implemented in `src/baroque_grammar`, build steps 1-7):

1. **Σ region-slots ~10** — as designed (`sigma_state.Region`, 10 slots).
2. **Variation family / GROUND: YES** — the alphabet stays 14, GROUND included.
3. **COMBINE is its own verb** — not a param of ANSWER.
4. **Scoring = a `forces` dimension + CONTRAST(axis=scoring)** — no new verb.
5. **National-style & character = mixins** — constraint+default only, never spine nodes.
6. **`cell_inherit` = an explicit per-CONTRAST flag, default FALSE** (draw fresh);
   inheritance is the marked case declared where identity threads.
7. **Mixin precedence spine≺mode≺national≺character + same-class-collision hard error** —
   agreed (`default_cascade`).
8. **Accept the binary-skeleton duplication** — RoundedBinary/TwoRepriseBinary authored
   under Prelude and re-specialised under Dance.
9. **A first-class proportion / hypermetre-quality model IS wanted** — but built AFTER the
   engine, as its own first-principles pass; sizing stays feasibility-only for the engine.
10. **Add the read-only empty-pool DIAGNOSTIC** — reports which trait/relation emptied the
    pool; explicitly NOT a degrading fallback.

The original open-decision analysis is retained below for provenance.

### Original open-decision analysis

1. **Σ region-slot count.** Fixed here at a bounded set of ~10. More slots = more
   distant-modulation schemes typeable (a long chromatic fantasia); fewer = a smaller, faster
   automaton. Overflow is a hard error (no fallback), so this count sets the ceiling on the
   productive form space; pin it to how chromatic the intended repertoire is.
2. **Variation family / GROUND.** Chosen YES (alphabet closes at 14). GROUND is the only verb
   that straddles material/frame. Dropping it strikes Chaconne/Passacaglia; the two are
   inseparable (13-verb alphabet ⇒ no Variation family).
3. **COMBINE as a verb vs a param of ANSWER.** Kept as its own verb (ANSWER and SWAP cannot
   express invertible vertical combination). Alternative: fold into `ANSWER.against` + a
   cell-tuple relation, trading one fewer verb for a heavier ANSWER.
4. **Scoring: `forces` dimension + CONTRAST(axis=scoring) vs a dedicated verb.** Seated
   tutti/solo without a new verb. Richer concerto behaviour (a solo entry that is *also* an
   imitative answer) may want scoring to interact with more verbs, at the cost of the
   closed-alphabet claim.
5. **National-style and character as mixins vs spine nodes.** Made constraint+default mixins to
   avoid a leaf ×French×Italian×Major×Minor blow-up; the one genuinely structural national trait
   (a French gigue's imitative second strain) moved to a spine-node insert. More sentence-patching
   national/character traits ⇒ they must become spine nodes, reintroducing some duplication.
6. **`cell_inherit` default policy.** An explicit per-CONTRAST flag here. Alternative: a global
   default (always inherit within a family, always draw fresh across families).
7. **Mixin precedence rank** (fixed spine ≺ mode ≺ national ≺ character, character winning idiom
   ties as the provenance floor) and the same-class collision ban. Confirm character-idiom
   defaults should override national/mode, and that forbidding same-class collisions (rather than
   ordering by list position) is acceptable.
8. **Binary-skeleton duplication.** The two-reprise/rounded skeleton is authored in Prelude's
   binary forms and re-specialised under Dance (the one flagged single-inheritance seam).
   Promoting it to a shared `BinaryTonalSkeleton` needs a mixin that patches the *sentence*,
   which the recommended algebra forbids (to keep the sentence spine-linear and confluent).
   Recommend accepting the small duplication.
9. **Bar-sizing aesthetic policy.** Sizing currently guarantees only feasibility. A first-class
   proportion/hypermetre-quality model (phrase balance, cadence-rhythm alignment, long-range
   pacing) is a separate, deferred design.
10. **Diagnostic empty-pool mode.** Strict no-fallback means a constrained leaf can be
    unrenderable given the corpus. A **read-only** diagnostic (report which trait/relation emptied
    the pool and which cells/tuples came closest) would make "fix at source" actionable —
    explicitly NOT a degrading fallback.

**Operator's leaning (from the design review):** re-introduce a deliberate cross-piece variety
policy (item 5 in §7 is a regression against the spun_gesture goal); add the empty-pool
diagnostic (open decision 10).

---

## 9. Build order

Do not boil the ocean. The order front-loads the resolver + type-check skeleton, then anchors
on the proven prelude line before fanning out.

1. **Lock Δ and its two-bucket classification** (one-time root decision). Every dimension is
   CONSTRAINT (narrow-only meet; multi-point residual may be a `seed_surface` draw) or DEFAULT
   (cascade, never drawn). "Drawn" is not a third bucket. Move `sequence_engine` and
   `foreign_relaunch_key` into CONSTRAINT (domains, residual drawn); delete `swap_on` (SWAP is a
   sentence phase); add the `forces` dimension.
2. **Implement the lattices + meet** per dimension. Ship falsifiable fixtures: a widening attempt
   on each dimension MUST raise, naming node + ancestor + dimension.
3. **Implement the finite tonal type machine Σ** + per-verb partial transitions + Accept
   (interior-home-cadence rule; panel_ceiling↔CONTRAST-count wire; panel-depth bracket; delegation
   fresh-cadence-frame). Fixtures that MUST reject: RESTATE-recap stranded before its
   retransition-lock; CONTRAST-count over ceiling; unbalanced panel_depth; a delegated terminal
   close discharging the parent frame; two terminal home closes in one atomic frame.
4. **Implement the sentence-patch ops** as elaboration-monotone {bind, override, insert} only —
   no remove, no reorder. Enforce the preservation invariant and spine-only patching. Fixtures
   that MUST reject: a mixin patching the sentence; a child dropping/reordering an ancestor phase;
   an insert colliding an existing id.
5. **Implement RESOLVE**: single-spine sentence fold (linear, confluent) + order-invariant
   constraint meet + ranked default cascade + whole-band feasibility. One-shot-test the resolution
   theorem: a fixed set of chains each resolve to one ground grammar or a located error,
   order-independently.
6. **Freeze the 14-verb vocabulary** as pure Σ-contract stubs (signature + partial transition),
   no note bodies. Confirm each is load-bearing for ≥1 target form and each risky pair has its
   falsifiable distinguisher.
7. **Build Root + Prelude + ThroughComposed + RoundedBinary(±Major/Minor) FIRST** — the proven
   WTC-prelude line + the worked example. Wire `cell_traits` to the existing mined gesture
   vocabulary; verify non-empty pools. **Reproduce the shipped `spun_gesture` prelude as the
   regression anchor.**
8. **Implement the planner draw** as a single seed over the canonically-ordered `seed_surface`
   tuple. Add cell binding + sizing + tonal-journey resolution.
9. **Implement verb bodies incrementally**, Prelude verbs first (STATE, SPIN, SWAP, GATHER,
   TRANSIT, LIQUIDATE, INTENSIFY, CLOSE). Enforce the cell-derived-surface constraint. Post-validate
   each. Audition `RoundedBinaryMinor` (Bob → Chaz, then operator ear).
10. **Implement relational pool construction** for cell-SETs and delegation coherence (tuples
    satisfying per-element predicates AND relations; `CONTRAST(delegate, cell_inherit=true)`
    intersects predicates before the draw).
11. **Add the Fugue family** (ANSWER, COMBINE, countersubject) and the **Toccata family**
    (CONTRAST + delegation). Exercise ToccataAndFugue / SectionalToccataMinor end-to-end.
12. **Add Suite/Dance** (zero new verbs — the alphabet-altitude proof), **Variation** (GROUND),
    **Rondeau** (interior-home-cadence refrains), the **Concerto** ritornello form and the
    **Cycle** composite family. Harden: exhaustive rejection fixtures, the parent-over-commitment
    audit, and a corpus scan measuring the productive `(node, seed)` space to surface empty-pool
    leaves before shipping.

---

## 10. Relationship to the existing codebase

This is a **generalisation** of the shipped `prelude_arch` phase-bank, not a replacement to be
written blind:

- The current `PreludeArchModel._phase_spans` (the hand-authored HEAD → SPIN → SWAP → GATHER →
  PEDAL → CADENCE arch) is exactly the `Prelude → ThroughComposed` node's sentence. The build's
  step 7 regression anchor is: this engine, resolving that node, reproduces the shipped
  `spun_gesture` prelude.
- The `spun_gesture` figure family and the `pedal`/cadence renderers are candidate **verb bodies**
  (STATE/SPIN/SWAP → `spun_gesture`; GATHER → `pedal`; CLOSE → the cadence stamp). The verbs'
  Σ contracts are new; their note-making reuses the proven renderers (step 9).
- The mined gesture vocabulary (`choose_head` / `gestures/vocab/*.yaml`) is the `cell_traits`
  pool source. The relational pools (invertibility, swap-complementarity) are new mining
  requirements (open gap §7.3/§7.4).
- The `composition_model` registry gains ONE model (`BaroqueGrammarModel`); a genre YAML names a
  grammar node id (e.g. `grammar: prelude.rounded_binary.minor`). The per-form models
  (`prelude_arch`, `sectional`, `fortspinnung_model`, …) are subsumed as nodes over time; the
  ritornello `src/grammar/` engine and the fortspinnung tower are candidate future nodes/verb
  bodies, not dependencies of this design.
