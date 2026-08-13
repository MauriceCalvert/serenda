> **ARCHIVED 2026-08-13** — Deferred idea-note; its premise cites the retired bach.db and sits beside the rejected learn-structure-from-corpus direction. Never actioned. Kept for history; not current direction.

# Markov Constraints (Pachet & Roy): Ideas to Lift

**Status: FEASIBLE — reinstated (operator, 2026-06-20).** An earlier
ruling marked this RULED OUT on the assumption that no usable corpus could
exist. That assumption was wrong. `D:\projects\Barok\barok\db\bach.db` is
a machine-readable corpus of **1,883 Bach pieces / 3.83M notes** with per-
piece key already inferred (`tMeta.inferpitch` / `infermode`). The corpus
wall does not hold. This remains a *design note*, deferred until the
findings queue drains — but it is back on the table as the one identified
lever that could move the **music**, not just the hygiene.

## 0. Corpus: what exists, and the real (narrower) boundary

**The corpus exists and is rich.** `bach.db` (SQLite; schema in
`D:\projects\Barok\barok\db\barok.sql`): `tNote` (midiNote, Offset,
Duration, bar, beat) per `tTrack` (voice) per `tPiece`, with `tMeta`
carrying inferred key (`inferpitch` / `infermode`) and `tTimeSignature`.
1,883 pieces, 3.83M notes, including the 2-part Inventions (BWV772–786),
3-part Sinfonias (BWV787–801), and hundreds of fugue movements — on-target
imitative counterpoint.

**What the earlier wall got wrong:**
- *"Needs functional-degree encoding we can't produce."* Key is already
  inferred per piece. MIDI → scale-degree is `midiNote − tonic (mod 12)` —
  arithmetic, no analysis problem to solve.
- *"Too sparse — a few hundred heterogeneous subjects → mush."* 3.83M
  notes across every voice, not subjects-only. A low-order melodic Markov
  model trains comfortably.
- *"Subjects aren't extractable."* In an invention/fugue the subject is
  voice 1 up to the entry of voice 2 — **detectable from the data** via
  the second track's first onset. Structural subject extraction is a
  heuristic, not a hand-labelling project.

**What survives as a genuine (but narrower) limit:**
- **Zone sub-segmentation** (kopfmotiv / fortspinnung / kadenz *within* a
  subject) is still unlabelled. A *zone-conditioned* idiom model needs
  cadence / heuristic detection first — feasible, but extra work. A
  **zone-agnostic** melodic model needs none of it.
- **No functional-harmony labels.** Verticals are computable from offsets
  (real Bach simultaneities), but Roman-numeral function is not given.
- **Data hygiene, not a blocker.** The collection mixes J.S. and C.P.E.
  Bach (Wq. numbers present) and includes works flagged "spurious" /
  attributed — filter by composer / BWV. Use the *inferred* key, not the
  notated signature: `badkey` flags 1,013 signature-vs-inference
  mismatches and the inference is the trustworthy field (e.g. BWV781,
  notated C-major signature, correctly inferred G major). Enharmonic
  spelling in `tScale` is sharps-only — harmless for degree computation,
  lossy for spelling-sensitive work.

**Net:** the feasible first target is the **zone-agnostic melodic idiom
model** of §4 Phase 1. The only thing genuinely gated on more work is
*zone-conditioned* idiom, and even that is heuristic detection, not the
impossible hand-encoding the earlier ruling claimed. The design note below
stands — it is not superseded. **But feasibility was never the real
question — see §0.5.**

## 0.5 Historical reality check — low value, by Maurice's own record

Feasibility (§0) is settled: the corpus exists, it is local-scoped, and a
local realiser is explicitly part of the target architecture. The honest
question is **value**, and Maurice's own ~7-year record (≈12 learned
architectures; `D:\projects\Barok\Design`, esp. `whyGPTFailsAtMusic.md`
and `GlobalPlan.txt`) argues the value is **low**:

- **It targets the layer that already works.** Every learned attempt that
  failed, failed at *structure / form / long-range repetition* — never at
  *local* idiom. Local note prediction consistently produced "nice" /
  "very good" surface (`composer`, `melody`). A Markov melodic bias
  improves exactly that already-adequate local layer and does **nothing**
  for structure — which serenda already handles explicitly (planner +
  constraints + figures). It solves a problem serenda does not have.
- **It is the weakest form of the thing he moved past.** A low-order
  Markov model *is* statistical sampling — weaker than the transformers
  that already gave "nice but structureless" output. Maurice's stated aim
  is to "learn in a smarter way than statistical sampling" and he
  "suspect[s] vanilla autoregression won't cut it." Importing Pachet–Roy
  wholesale walks back toward the approach he deliberately left.
- **What his record actually endorses for serenda.** `countercpsat`:
  *"rule-based ideas can work."* That is the constraint path serenda is
  on. The one learned bright spot, `melody` (*"produces very good
  results"*), is worth understanding on its own terms **before** importing
  any textbook learned method — investigate *why melody worked*, don't
  graft Pachet on top.

**Revised recommendation:** do not build this as an idiom engine. It is
feasible but redundant against the figure system and orthogonal to the
real open problem (structure), which is not corpus-learnable per the
postmortem. Keep the note as the considered *reason not to*, not a TODO.
See the `corpus-learning-postmortem` memory and `whyGPTFailsAtMusic.md`.

---

---

**[Original design note follows.]**

**Status (original):** design note, deferred. Sibling to `strasheela.md`.
The one external idea identified so far that could move the **music**, not
just the hygiene — recorded carefully and kept separate from the refactor
notes.

**Sources:**
- Pachet & Roy, *Markov Constraints: Steerable Generation of Markov
  Sequences* (Constraints, 2011).
- Pachet, Roy & Barbieri, *Finite-Length Markov Processes with
  Constraints* (IJCAI, 2011).
- Roy & Pachet, *Enforcing Meter in Finite-Length Markov Sequences*
  (AAAI, 2013).
- Context: the Continuator (Pachet, 2002) and the Flow Machines project.

**Companion:** the survey in `strasheela.md`'s header (Anders & Miranda,
ACM Computing Surveys 2011) frames where this sits.

---

## 1. The problem it solves — and why it is the music lever

Our hard constraints (CP-SAT rules: consonance gates, parallel-perfect
forbiddance, cadence rules) guarantee **correctness**. They do not
guarantee **idiom**. A subject can be fault-free and still sound generic,
because "legal" is a vastly larger set than "Bachian." The objective
weights we hand-tune (`ObjectiveWeights` — figure, ascending, contrary-
motion bonuses) are a coarse, hand-authored proxy for idiom.

A **Markov model** learned from a corpus captures local idiom directly:
given the last *k* scale-degree / interval moves, which move comes next,
with what frequency, *in the style of the corpus*. On its own a Markov
model cannot satisfy global or hard constraints — it cannot guarantee the
subject ends on the tonic, fits the metre, contains the head motif, or
avoids parallels. **Markov constraints** are the marriage: impose hard
constraints on the *set of sequences a Markov model can produce*, so you
sample/optimise sequences that are simultaneously **stylistically likely
and constraint-correct**.

This is the direct answer to "will it improve the music?" — unlike the
applicator refactor, this one is *designed* to.

## 2. The core technique

1. **Learn** a (variable-order) Markov model from a curated corpus of
   Bach subjects/counterpoint: transition probabilities over a chosen
   alphabet (scale-degree, melodic interval, or a rhythm-pitch token).
2. **Compile** the model + the hard constraints into one constraint
   problem. Two expressible forms:
   - *Soft:* turn `-log P(transition)` into per-transition costs added to
     the objective — the solver minimises stylistic surprise subject to
     the existing hard rules.
   - *Hard:* express the model's support as a **table / automaton
     constraint** (transitions with zero corpus frequency are pruned).
3. **Solve** for sequences that respect the hard rules and are ranked by
   corpus likelihood.

**Two non-obvious results from the papers, both important here:**

- **Positional / global constraints are the hard part, and are
  solvable.** Forcing the *last* element (final tonic), or metric
  alignment, breaks naive left-to-right Markov generation. Pachet & Roy
  show these compile cleanly into the CSP — the AAAI 2013 metre paper is
  exactly "make a Markov melody land correctly in the bar."
- **MaxOrder / anti-plagiarism.** Unconstrained Markov+likelihood happily
  reproduces long verbatim chunks of the corpus (it is the *most* likely
  continuation). A **MaxOrder constraint** caps the length of any copied
  corpus substring. This maps directly onto our **D006** (motifs must be
  asymmetric) and our anti-stasis / tonic-recurrence caps: idiom yes,
  xerox no.

## 3. Why it fits CP-SAT (unlike Strasheela's dataflow trick)

CP-SAT has first-class `AddAutomaton` and table (`AddAllowedAssignments`)
constraints — the exact primitives the hard form compiles to. The soft
form is just more `objective_terms`, which the solver already
accumulates. **Nothing here needs Oz-style suspension.** The Markov layer
sits over the *same* degree variables `d[i]` the solver already exposes;
its scope (adjacent positions) is static and known, so the §3-of-
`strasheela.md` two-domain wall does not apply.

**A005 (RNG in planner, determinism in executor) is respected:** the
model is *learned offline* in the planner; the executor consumes fixed
learned weights and stays deterministic. No RNG enters realisation.

**A003 (rules are data):** the transition model is a data artifact (a
learned table), not code — the most literal possible rule-as-data.

## 4. Integration plan (when unblocked)

Staged, lowest-risk first.

1. **Phase 1 — soft melodic bias (cheap, reversible, music-positive).**
   Learn a low-order Markov model of scale-degree (or diatonic-interval)
   transitions from a curated subject corpus. Emit it as a YAML/`.npz`
   data artifact. In `solve_pitch_sequence`, add one objective term per
   adjacent pair: `weight * logprob(d[k] -> d[k+1])`, alongside the
   existing `ObjectiveWeights` terms. No hard constraint changes. This is
   a strict superset of the current hand-tuned `ascending_bonus` etc. —
   in fact it can *subsume* several of those hand weights.
2. **Phase 2 — MaxOrder guard.** Add the anti-plagiarism cap so Phase 1
   cannot pull the solver into copying a corpus subject verbatim. Ships
   with a falsifiable fixture: a corpus-identical candidate **must** be
   rejected (per "validators must be falsifiable").
3. **Phase 3 — hard automaton (optional, risky).** Only if Phase 1's soft
   bias proves insufficient: compile the model support into an
   `AddAutomaton` table to *prune* non-idiomatic transitions outright.
   High over-constraining risk (cf. the D013 demotion history) — gate
   behind a Bob audition, not a diff.

**Evaluation is perceptual, not equivalence.** Unlike the applicator
refactor, the acceptance bar here is **Bob high-confidence improvement**
on the queue-drain corpus (Full/{13,42,3331}), not a bit-for-bit diff.
This is a music change and must be judged as one.

## 5. Relationship to existing work

- **`viterbi_design.md`:** Viterbi finds the single most-likely path under
  an HMM. Markov-constraints is the same statistical substrate plus a hard
  constraint layer and a likelihood *objective* rather than a single max-
  path. If the Viterbi layer already learns transition statistics, Phase 1
  may reuse that model rather than learning a second one — check before
  building. (Possible consolidation point; possible A007 overlap.)
- **`ObjectiveWeights`:** Phase 1 generalises several hand-authored
  bonuses into learned weights. Expect to *retire* hand knobs as the
  learned model absorbs them — track which, to avoid double-counting.

## 6. What NOT to lift

- The real-time **Continuator** interaction loop and the **Flow Machines**
  end-to-end pop-song pipeline. We want only the constrained-Markov core.
- Sampling-based generation in the *executor*. Learn offline; keep
  realisation deterministic (A005).

## 7. Caveats this approach does not address

- **Needs a corpus.** A curated, encoded set of Bach subjects/answers in
  our degree representation must exist first. Garbage corpus → garbage
  idiom. This is a prerequisite, not a step.
- **Local, not structural.** A low-order Markov model improves *note-to-
  note* idiom; it says nothing about zone-level shape (kopfmotiv /
  fortspinnung / kadenz) — those stay the planner's job. Do not expect it
  to fix large-scale form.
- **Over-fitting.** A small corpus learns idiosyncrasies as if they were
  rules. Validate against Bob, hold out subjects, and prefer low order.

## 8. One-line summary

Learn Bach's local idiom as a Markov model and add it to the existing
solver as a soft likelihood objective (Phase 1), guarded against verbatim
copying (Phase 2) — CP-SAT-native, deterministic in the executor, and the
first identified lever that is *meant* to improve the music rather than
the hygiene.
