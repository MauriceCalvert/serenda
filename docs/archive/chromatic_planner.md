> **ARCHIVED 2026-08-13** — Proposal for the SHELVED chromatic idiom ('tried hard but failed'); depends on the removed genre_pluralism.md. Kept for history; not current direction.

# Chromatic Harmonic Planner — Design Note

*Exploratory design note for the chromatic harmonic planner, the
single hardest component of the M4 sectional/fantasia model
(genre_pluralism.md §4, fantasia_notes.md §3.1). Status: PROPOSAL,
not normative. Opened 2026-06-22.*

*Depends on: [fantasia_notes.md](fantasia_notes.md) (the genre and the
component inventory it sits in), [genre_pluralism.md](genre_pluralism.md)
(the composition_model space and the R1/R2 portability seams), and the
dual-tension arc that fantasia_notes §2.4 calls for.*

*Reading order: §1 states the problem and the paradigm choice; §2 the
one-line thesis; §3–§6 the four layers; §7 how they compose; §8 the
engine seams; §9 the laws; §10 validation; §11 build order; §12 risks;
Appendix A is the explored-and-dropped record; Appendix B the data
schemas.*

---

## 1. The problem, and the paradigm choice

A fantasia's free panels must leave the home key, reach harmonically
remote territory, and return — **convincingly**. The diatonic key
planner never really leaves home (it walks the circle of fifths; every
destination is a near neighbour). The chromatic planner must get lost on
purpose and earn its way back. The failure mode is not a crash; it is
output that sounds *random* — chromatic motion with no sense that anyone
intended it. Sounding deliberately strange and sounding merely wrong are
a hair apart, and only the ear separates them.

**What the goal requires that the obvious approach does not address.**
The obvious approach is *bottom-up*: enumerate a vocabulary of chromatic
moves, lay them end to end as a weighted graph, and search for a path
(optionally scoring the path for "intentionality"). This was explored at
length and dropped (Appendix A.1–A.3). Its irreducible defect: it tries
to *recognise* intentionality after the fact, and intentionality is not
a local property of a chord succession. It is a **global, relational**
property — a passage is intentional when it is heard as elaborating a
coherent underlying plan. A bottom-up walk has no underlying plan to
elaborate, so no post-hoc score can reliably distinguish "intentional"
from "aimless," and any learned score over the raw walk both overfits
the scarce labels and re-imports the corpus-structure-learning failure
the project already paid two years to learn (corpus-learning postmortem;
Appendix A.4).

**The paradigm this note adopts is top-down derivation.** Do not detect
intentionality — *guarantee* it by construction. Generate the surface as
a derivation from a trivially-coherent background, where every chromatic
event is a licensed elaboration of a structural parent. The output is
chromatic, remote, surprising — and intentional **by derivation, not by
luck**, because the skeleton is coherent by fiat and every detail hangs
off it.

This converts the open research question "what objective separates
intentional from random over all walks?" into the bounded engineering
question "which derivations, among those that are *already coherent*, are
most beautiful?" — a far smaller problem on a far smaller space.

---

## 2. The thesis

> **Intentionality is structural, not statistical.** A passage sounds
> intentional iff it *reduces* — iff it admits a short derivation from a
> simple background. So generate by derivation (coherence guaranteed),
> shape the surface by voice-leading geometry, choose among derivations
> by an interestingness objective, and bind the whole to a planned
> tension arc.

Four layers, each a published body of work, each supplying one thing the
others cannot:

| Layer | Supplies | Source |
|---|---|---|
| **Rohrmeier grammar** | structural intentionality, *by construction* | Generative syntax of tonal harmony |
| **Tymoczko geometry** | surface voice-leading smoothness, *measurable* | Orbifold voice-leading spaces |
| **Schmidhuber objective** | which derivation — *interestingness as compression-progress* | Formal theory of beauty/creativity |
| **Farbood arc** | the tension target the derivation must hit, *validated* | Parametric temporal model of tension |

The corpus postmortem does **not** bite here: the grammar is *known and
hand-authored* (Rohrmeier/Steedman wrote it down), not induced from data.
We are not learning how harmony is structured; we are *using a published
structural grammar*.

---

## 3. Layer 1 — Rohrmeier grammar (the spine): coherence by construction

### 3.1 What it is

A probabilistic, recursive grammar over **functional harmony**, after
Rohrmeier's Generative Syntax Model (GSM) and Steedman's CCG harmony.
Harmony is a tree, not a chain: a sequence of chords is the *yield* of a
derivation whose internal nodes are functional regions. Chromaticism and
remoteness enter as **recursive tonicization** — any region can be
re-rooted in a new key by a production, and that production can nest, so
arbitrarily remote keys are reached by *stacked local* moves, each of
which is individually licensed. This is exactly why the result sounds
intentional: there is no global leap, only a tree of local preparations.

### 3.2 The categories (nonterminals)

- `Piece` — the start symbol.
- `TR(key)` — a *tonal region* prolonging a tonic in `key`. Carries its
  key context; this is what makes tonicization recursive.
- `T(key)`, `PD(key)`, `D(key)` — the three functional categories
  (tonic, pre-dominant, dominant) within a key. (The engine's
  `HarmonicSlot.function ∈ {T,PD,D}` is exactly this alphabet — the
  grammar's terminals land directly on the existing slot type; see §8.)

### 3.3 The productions (the closed rule set, as data)

Every production is data (A003), drawn from a YAML rule file. Five
families cover the chromatic fantasia:

1. **Prolongation** — `TR(k) → TR(k) TR(k)`. A region splits into two of
   the same key; the first prolongs, the second continues. The recursion
   base of all structure.
2. **Preparation (cadence)** — `TR(k) → D(k) T(k)`, and
   `D(k) → PD(k) D(k)`. The functional cycle that *defines* a key. A
   region resolves to its tonic through a dominant prepared by a
   pre-dominant.
3. **Tonicization** — `TR(k) → TR(k')` where `k'` is reached from `k` by
   a **key-transform** attached to the rule (e.g. `→ dominant`,
   `→ relative`, `→ chromatic-mediant(b6)`, `→ enharmonic-pivot(tritone)`).
   This is the chromatic engine. The transform's *strangeness* is the
   rule weight's companion field (`remoteness`); the planner spends
   remoteness against the Farbood target (§6) and the `max_remoteness`
   cap (fantasia YAML).
4. **Diminished-pivot** — a tonicization specialisation:
   `D(k) → dim7_pivot → D(k')` where `k'` is a tritone (or minor-third
   chain) from `k`. The symmetric dim7 is the trapdoor (Appendix B, and
   the `dim7_pivot_tritone` edge from the earlier exploration — it is
   **not discarded; it reappears here as a leaf production**, now
   licensed by a structural `D` parent so it cannot fire context-free).
5. **Surface elaboration** — `T(k) → T(k) + passing/neighbour` etc.,
   handed to Layer 2 for voicing. (Skeleton-level; the figure renderer
   already owns the note surface — D004 keeps melodic approach separate
   from the harmonic formula.)

The two curated edges from the exploration (`cm_flat6`,
`dim7_pivot_tritone`) are exactly leaf productions of families 3 and 4.
The lesson of the exploration survives intact — they were never wrong,
they were *at the wrong level*: as free graph edges they could fire
anywhere; as grammar productions they fire only under a licensing parent.

### 3.4 What it emits

A **derivation tree** whose yield is a `ChordRegion` sequence — the
harmonic skeleton: ordered slots, each with `(numeral, function, key)`.
This is the input to Layer 2. The tree itself is retained (not just its
yield) because Layers 3 and 4 score *the tree*, not the flat sequence
(reducibility is a property of the tree).

### 3.5 Determinism (A005)

The grammar is a PCFG: each production family carries a weight. The
planner draws a derivation under a **seed** (RNG in the planner only).
Candidate generation (§7) draws `K` derivations from `K` seeded streams.
The executor renders the chosen tree deterministically. This is the
episode-solver discipline (planner-seeded, executor-deterministic)
applied to harmony; provenance is the existing `run-NNNN/args.json`
pattern.

---

## 4. Layer 2 — Tymoczko geometry (the surface): smoothness, measured

### 4.1 What it is

Tymoczko's result: efficient voice-leading is *short paths* in a
geometric space (the orbifold `Tⁿ/Sₙ` — n-note chords modulo voice
permutation). "Hold one voice, move the others by semitone" — the
common-tone mechanism behind every chromatic-mediant move — is precisely
a short path in this space. The geometry gives a **principled,
chromatic-native smoothness metric**, better founded than a raw
TPS scalar (Appendix A.2) because it scores the *transition* (how the
voices move) rather than the *endpoints* (how far apart the chords are).

### 4.2 What it does

It realises each `ChordRegion` as a *voiced* chord and scores each
adjacency by orbifold path length:

- **Voicing.** For each region, choose the voicing (octave placement,
  doubling within the harpsichord RH/LH pair) that minimises the orbifold
  distance to the previous voiced chord, subject to the instrument frame
  (range, max-leap from the genre profile).
- **Edge cost.** `vl_cost(a, b)` = minimal sum-of-displacements path
  length between voiced chords `a` and `b` in the orbifold. Common-tone
  retention falls out automatically (a held voice contributes zero).
- **Constraint, not just cost.** A tonicization whose only realisation
  exceeds a displacement cap is *pruned at generation* (D008 — prevent at
  source, do not voice badly and repair). This is where "getting back
  convincingly" becomes concrete: the return productions are the ones
  whose voiced realisation stays geometrically short.

### 4.3 Output

A voiced skeleton + a per-adjacency `vl_cost` vector. The voicing feeds
the existing figure/episode renderer (D004: the renderer spins figures
over this harmonic formula). The cost vector feeds Layer 3.

---

## 5. Layer 3 — Schmidhuber objective (the selector): interestingness

### 5.1 The principle

Among coherent derivations, which is *beautiful*? Schmidhuber's formal
theory: beauty is not *maximum* compressibility (that is the
chromatic-scale cliché — minimum entropy, maximally predictable, dead;
cf. finding #0061's constant `+1` sequence). Beauty/interestingness is
**compression progress** — the stimulus is compressible *and the listener
is still learning to compress it*. Interestingness is the *first
derivative* of the observer's compression, not its level. This is the
inverted-U we kept circling: too predictable → no learning → boring;
random → never learns → boring; learnable-novel structure → learning
happens → interesting.

### 5.2 The operationalisation (implementable)

Process the derivation's event stream left-to-right with an adaptive
predictor and measure how much the piece *teaches* it. Concretely, two
computable terms whose sum is the selector score:

1. **Reducibility / coherence term** `R(tree)`. A two-part MDL on the
   derivation: `|grammar| + |derivation|`. The grammar is shared (fixed
   cost, ignored); `|derivation|` is the negative log-probability of the
   tree under the PCFG — a compact tree (few, high-probability
   productions) scores low (coherent), a sprawling improbable one scores
   high (incoherent). This rewards "reduces to something simple."
2. **Information-dynamics term** `I(seq)`, after IDyOM (Pearce & Wiggins;
   the empirically-validated information-content model). Fit a
   variable-order Markov predictor over the chord-function token stream
   *online* as it reads the piece. Compute the per-event information
   content (surprise). **Interestingness = the learning-progress shape**:
   the integral of the *reduction* in predictive cross-entropy across the
   piece (the predictor should measurably improve *because of* this
   piece's internal structure), penalised for both flat-low surprise
   (cliché) and flat-high surprise (noise). This is the direct,
   computable proxy for Schmidhuber's derivative-of-compression.

`selector(tree) = −α·R(tree) + β·I(yield(tree))`, maximised. `α, β` are
typed config constants (Appendix B), tuned by the probe loop (§10), never
by RNG (A005).

### 5.3 Honest limit

`R` and `I` are *validated-but-imperfect proxies*. They reliably exclude
the two failure poles (cliché, noise); they do not perfectly rank the
interior. The interior ranking is what the probe loop calibrates and what
the operator's ear ultimately rules — but now over a space where every
candidate is already coherent and already non-trivial, which is the right
(small, bounded) place for a human-in-the-loop tune.

---

## 6. Layer 4 — Farbood arc (the target): the tension curve

### 6.1 What it is

Farbood's parametric, temporal model of musical tension — a
quantitative, *listener-validated* mapping from musical parameters to a
perceived-tension curve over time, with temporal integration (tension is
a windowed response, not an instantaneous reading). For the harmonic
skeleton the dominant input is the harmonic dimension (distance from the
home tonic, dissonance, dominant-preparation density), which the model
integrates into a `harmonic_tension(t)` curve.

### 6.2 What it does

fantasia_notes §2.4 calls for a **dual-tension arc**
(`harmonic_tension` independent of `structural_tension`). Farbood
supplies the *measurement* of the first. The planner has a **planned**
`harmonic_tension` target from the `DramaturgicArc` (the fantasia's
climax = maximum harmonic remoteness). Layer 4:

- Computes the Farbood `harmonic_tension(t)` curve realised by a
  candidate derivation (from per-slot remoteness/dissonance + the
  temporal window).
- Scores **arc-fit**: `arc_cost = DTW(realised_curve, planned_curve)`
  (dynamic time warping, so the *shape* matches even if panel boundaries
  shift). A derivation whose remoteness peaks where the arc wants the
  climax fits; one that spends its trapdoor too early (Leak 1 from the
  exploration — the same edge early reads as an error) does not.

### 6.3 Where the target comes from

The `DramaturgicArc` is a planner data type (genre_pluralism R1: typed,
model-defined sections). The dual-tension extension is the one *genuine*
architectural change fantasia_notes flags — design it now: add
`structural_tension` and `harmonic_tension` as two floats on the arc,
transfer functions take a weighted sum, weights are per-panel-type data
in the genre YAML.

---

## 7. How the four compose — the pipeline

Generation is **generate-and-select over coherent candidates**, all
seeded (A005):

```
plan_chromatic_panel(panel_spec, arc, genre, seed) -> VoicedSkeleton:
    target = arc.harmonic_tension_over(panel_spec.span)      # Layer 4 target
    candidates = []
    for i in range(K):                                       # K seeded draws
        tree   = grammar.derive(panel_spec, key=home,        # Layer 1
                                max_remoteness=genre.max_remoteness,
                                seed=hash(seed, i))
        voiced = geometry.voice(tree, instrument=genre.profile)  # Layer 2
        if voiced is None:        # pruned: no geometrically-short return
            continue              #   (D008 — prevented, not repaired)
        sel  = selector(tree, voiced)                        # Layer 3
        afit = farbood.arc_cost(voiced, target)              # Layer 4
        candidates.append((tree, voiced, sel - lambda*afit))
    return argmax_score(candidates).voiced
```

Notes:

- The grammar (1) makes every candidate *coherent*; geometry (2) makes
  every candidate *playable and smooth* or prunes it; the selector (3)
  ranks *interestingness*; the arc (4) ties interestingness to the
  *planned dramaturgy*. Each layer removes a failure mode the others
  cannot.
- `K` and `lambda` are config (Appendix B). `K` need not be large: the
  grammar's support is already concentrated on good regions, so a few
  dozen draws suffice (contrast the bottom-up search, whose support was
  mostly garbage — Appendix A.1).
- The output `VoicedSkeleton` is exactly the harmonic formula the
  existing figure/episode renderer consumes (D004). Nothing downstream
  changes.

---

## 8. Engine seams (where it plugs in)

The chromatic planner is a **generator**, not an architectural change
(fantasia_notes §7). It plugs into the already-existing seams:

1. **Input.** A `panel_spec` (from the sectional/fantasia formal
   planner) + the `DramaturgicArc`. No imitative knobs required — this is
   the non-imitative content generator genre_pluralism §11 names as the
   one new capability each non-imitative model needs.
2. **Substrate (R2).** The grammar's terminals are `(numeral, function,
   key)` — the existing `HarmonicSlot` alphabet. Reach the grid through
   the existing narrow interface (`slot_at`, chord context); **do not
   widen the tonal assumptions past the provider seam.** A future modal
   port swaps the provider; the grammar productions are the tonal-
   functional instance.
3. **Output (R1).** Emits a typed section (`FreePanel` / `RecitativePanel`)
   carrying a `VoicedSkeleton`. The renderer iterates identically; the
   formal-template dispatch (planner_architecture §9) routes to this
   generator with no special case.
4. **Determinism.** Planner draws (grammar PCFG, candidate seeds) live in
   the planner; the executor renders the chosen tree byte-identically
   (A005). The realisation layer adds no RNG.

If wiring this requires touching `FormalPlan` or the render loop, that is
a signal of an architecture gap (fantasia_notes §7), not a fantasia
special case — file a finding rather than branch-in-place.

---

## 9. The laws this honours

- **A001 / A003** — the grammar is rules-as-data (YAML productions);
  selection is data-driven dispatch, not an `if composition_model == …`
  chain.
- **A005** — all randomness (PCFG draw, candidate seeds) in the planner;
  executor deterministic. The selector/arc costs are pure functions.
- **D004** — the planner produces the *harmonic formula* only; the figure
  renderer spins the *melodic surface* over it. The two stay separate.
- **D008** — geometrically-impossible returns are pruned at generation,
  never voiced-and-repaired. No downstream fix.
- **D005** — the derivation is computed from the arc/budget (the Farbood
  target, the remoteness cap), not a predefined progression list.
- **genre_pluralism R1/R2** — typed model-defined sections; substrate
  reached through the provider seam.

---

## 10. Validation (falsifiable, per the ground rules)

Every layer ships a fixture it must **reject** (a validator that never
fails proves nothing):

- **Grammar.** A chord sequence with an unprepared remote tonicization
  (a leap with no licensing `D→T` parent) must fail to parse / must not
  be derivable. Fixture: a hand-built tree that skips preparation.
- **Geometry.** A voicing pair whose orbifold distance exceeds the cap
  must be pruned. Fixture: a forced wide-leap realisation the voicer must
  reject (and a near-cap one it must accept) — falsifiability needs both
  sides.
- **Selector.** The cliché pole (constant transposition, the #0061
  sequence) and the noise pole (a uniformly-random function stream) must
  both score *below* a hand-built coherent-novel exemplar. Fixture: the
  three streams; the exemplar must win.
- **Arc.** A derivation peaking remoteness at the wrong time must score a
  worse `arc_cost` than one peaking at the planned climax. Fixture: two
  derivations, same productions, different ordering.

**The probe loop** (the labelling experiment we designed, repurposed).
Its job is no longer "learn intentionality from scratch" — the grammar
supplies that. Its job is to **calibrate the interior ranking**: generate
coherent candidates (so labels are never wasted on garbage — the
stratified-sampling and pairwise-comparison disciplines from the earlier
discussion apply), audition, and (a) tune `α, β, λ, K`, (b) validate that
`selector + arc_cost` *correlates with the operator's pairwise verdict*,
and (c) discover any additional measurable feature the two proxies miss.
Every rendered candidate carries its seed/spec so each label attaches to
a reproducible artifact.

---

## 11. Build order

```
0. DramaturgicArc dual-tension extension (the one real architectural
   change; design before anything depends on a single-tension arc).
1. Grammar (Layer 1): YAML production schema + PCFG derivation + parser
   (the parser IS the grammar validator). Diatonic productions first;
   prove a diatonic panel derives and reduces.
2. Geometry (Layer 2): orbifold voicer + vl_cost + cap pruning. Prove the
   common-tone moves realise as zero-cost held voices.
3. Chromatic productions (Layer 1 families 3–4): tonicization +
   dim7-pivot. The two curated edges become leaf rules. Now remote keys
   are reachable and licensed.
4. Selector (Layer 3): R(tree) from the PCFG + I(seq) IDyOM predictor.
   Prove the two-pole fixture.
5. Arc (Layer 4): Farbood harmonic_tension curve + DTW arc-fit against
   the dual-tension target.
6. Compose (§7) + the probe loop (§10) to calibrate and rule by ear.
```

Layers 1–2 are the foundation (a diatonic, coherent, smooth skeleton —
already most of a *toccata* free panel). Layers 3–4 are what make it a
*fantasia*. Build the toccata baseline first (fantasia_notes §5).

---

## 12. Risk assessment

| Risk | Severity | Mitigation |
|---|---|---|
| The published grammars are proven as *analysers/parsers*, not as demonstrated *generators* of convincing free composition. | High | The grammar guarantees *coherence*, which is the property we need it for; *beauty* is Layers 3–4 + the ear. Do not over-claim the grammar composes; claim only that it bounds the space to coherent candidates. |
| Grammar admits dull-but-grammatical derivations (like a grammar admits boring sentences). | Medium | That is the *designed* residual — §5/§10 select within the coherent space. The win is the space is now small and all-coherent. |
| Schmidhuber interestingness is hard to operationalise faithfully. | Medium | Use the IDyOM-validated information-content proxy for the *shape* (progress, not level); keep `R+I` as a falsifiable two-pole-rejecting score, not a claimed perfect aesthetic. |
| Farbood model is calibrated for full texture; our skeleton is harmony-only. | Low | Use the harmonic dimension only; the surface dimensions enter later when the figure renderer realises the skeleton. Fit shape (DTW), not absolute tension. |
| Orbifold voicing is overkill vs. a simpler voice-leading heuristic. | Low | Start with the minimal-displacement greedy voicer; the orbifold framing justifies the cost metric and the cap, and is cheap at 3–4 voices. |
| The dual-tension arc retrofit is deferred and later forced. | Medium | Design it at step 0 (fantasia_notes §7's explicit warning: retrofitting a second tension dimension is harder than building for two). |

---

## Appendix A — What we explored and dropped

The path to this design, recorded so it is not re-walked. Each was a real
candidate; each was dropped for a stated reason.

**A.1 — Bottom-up weighted-graph walk (curated edges, free traversal).**
Nodes = keys, edges = curated chromatic moves with strangeness weights;
plan a panel as a graph path. *Dropped:* the search is trivially
tractable (it is just a graph walk — this was the correct rebuttal to
"intractable"), but a *free* walk has no licensing structure, so most
paths sound random, and the objective that would filter them is the
unsolved part. The edges were **kept** — they reappear as grammar leaf
productions (§3.3), now licensed by a parent so they cannot fire
context-free.

**A.2 — TPS distance as the optimisation objective.** Optimise a path
over Lerdahl's Tonal Pitch Space. *Dropped:* TPS measures *endpoint
separation*, not *transition grammar* — two paths to the same remoteness
score equally while one is parsimonious and one is a non-sequitur. Also
its extrema are wrong: min-distance → never leave home; max-remoteness →
noise. TPS *survives* as one input to the Farbood harmonic-tension
dimension (§6), not as the objective. Voice-leading smoothness moved to
the orbifold metric (§4), which scores transitions.

**A.3 — "Maximise structure / minimise entropy" as the objective.**
*Dropped:* its optimum is the *most predictable* output — the chromatic
scale, the Alberti machine, the #0061 constant-`+1` sequence. Maximising
measurable structure yields *mechanical*, the opposite failure from
random. Good music is an *interior* point; Schmidhuber's
derivative-of-compression (§5) targets the interior, the level does not.

**A.4 — Learn a reward model over the raw chord walk from operator 1/2/3
labels.** Generate MIDI, score by ear, train a predictor, optimise it.
*Dropped as the primary mechanism* (kept, narrowed, as the §10 probe
loop): (i) labels are scarce and the raw-walk space is astronomical →
overfit; a learned scorer only works over a *small musically-motivated
feature vector*, which is the feature-discovery problem, not a model
problem. (ii) Absolute 1/2/3 is noisy/non-stationary → use pairwise
comparison. (iii) Driving a generator with a learned scorer invites
Goodhart/reward-hacking → a standing relabel loop, not a one-shot
dataset. (iv) A deep scorer over raw notes *is* corpus-structure-learning
under another name — the exact failure the postmortem records across
twelve architectures. The grammar route sidesteps all four because the
structure is **known, not learned**; the probe then calibrates only the
*interior ranking* over already-coherent candidates.

**A.5 — Corpus structure-learning (induce the grammar from Bach).**
Never seriously on the table for this component, but named to close it
out: the postmortem's verdict (learning musical *structure* from corpus
fails) is *why* Layer 1 uses a **published, hand-authored** grammar. We
induce nothing structural; we author productions as data and draw from
them.

**The through-line.** Every dropped approach was *bottom-up* — build a
surface, then judge it. The kept approach is *top-down* — derive a
surface from a coherent plan, so it needs less judging, and what judging
remains is bounded to a coherent, non-trivial space.

---

## Appendix B — Data schemas (implementation-grade)

### B.1 Grammar production (YAML, A003)

```yaml
# data/grammars/tonal_functional.yaml — the closed production set.
# Each rule: lhs -> rhs, with a PCFG weight and (for tonicizations)
# a key-transform and a remoteness cost the planner spends.

productions:
  - id: prolong
    lhs: TR
    rhs: [TR, TR]                 # region splits, same key
    weight: 0.40
    key_transform: identity
    remoteness: 0

  - id: cadence
    lhs: TR
    rhs: [D, T]                   # the key-defining resolution
    weight: 0.35
    key_transform: identity
    remoteness: 0

  - id: predominant
    lhs: D
    rhs: [PD, D]
    weight: 0.25
    key_transform: identity
    remoteness: 0

  - id: tonicize_dominant
    lhs: TR
    rhs: [TR]
    weight: 0.20
    key_transform: {kind: fifth, dir: up}     # k -> dominant of k
    remoteness: 1

  - id: tonicize_cm_flat6                       # the cm_flat6 edge, lifted
    lhs: TR
    rhs: [TR]
    weight: 0.06
    key_transform: {kind: chromatic_mediant, degree: b6}
    remoteness: 3
    voice_leading_hint: {hold: 1, semitone_moves: 2}   # for Layer 2

  - id: pivot_dim7_tritone                       # the trapdoor, licensed
    lhs: D                                        #   only under a D parent
    rhs: [D]
    weight: 0.03
    key_transform: {kind: enharmonic_pivot, interval: tritone}
    remoteness: 11
    pivot_chord: dim7
```

### B.2 Emitted skeleton

```python
@dataclass(frozen=True)
class ChordRegion:
    numeral: str            # e.g. "V7", "bVI"
    function: Function      # T | PD | D   (existing HarmonicSlot alphabet)
    key: Key                # the (possibly tonicized) local key
    remoteness: int         # cumulative distance from home (for Farbood)

@dataclass(frozen=True)
class Derivation:
    tree: ProductionNode    # retained: R(tree) and reducibility score it
    yield_: tuple[ChordRegion, ...]
    logprob: float          # -log P under the PCFG  ->  R term

@dataclass(frozen=True)
class VoicedSkeleton:
    regions: tuple[ChordRegion, ...]
    voicing: tuple[Chord, ...]        # orbifold-minimal voicings
    vl_cost: tuple[float, ...]        # per-adjacency path length
```

### B.3 Config constants (common/constants.py — all typed, A005-free)

```python
CHROMATIC_CANDIDATE_DRAWS: int   = 32     # K in §7
SELECTOR_R_WEIGHT: float         = 1.0    # alpha (reducibility)
SELECTOR_I_WEIGHT: float         = 1.0    # beta  (information-dynamics)
ARC_FIT_WEIGHT: float            = 1.0    # lambda
VL_DISPLACEMENT_CAP: int         = 8      # semitones, orbifold prune
IDYOM_MAX_ORDER: int             = 4      # variable-order predictor bound
```

All tuned by the §10 probe loop against the operator's pairwise verdict;
none drawn at runtime.

---

*End of chromatic harmonic planner design notes.*
