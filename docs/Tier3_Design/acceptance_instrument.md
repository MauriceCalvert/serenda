# Acceptance at Saturation — ranking + the Bach-distribution ruler

**Status:** design note, opened 2026-06-20 (session strange-allen, at v1.6
M0 ratification). A *prototype-from-cold* spec: it assumes no prior
conversation, only this file plus the codebase. It is the **corpus-as-
measure** sibling of `gesture_extraction.md` (corpus-as-data); read that
one's §0 too — the two share a philosophy and may share extraction code.

> **UPDATE 2026-06-28 — the ruler is BUILT and falsification-tested** at the
> gesture-profile altitude. A discriminator over per-voice gesture-verb
> distributions separates every composer pair (Bach vs Telemann, the hardest,
> p=0.005) **and** fails to separate Bach from himself (null at chance),
> **and** loses its separation when contour order is scrambled (so it reads
> order-borne character, not a bag-of-notes) — the validation #0067 asked for.
> Reference impl `gestures/research/validate_method2.py`; full write-up and the
> falsification fixtures in `gesture_stream_method.md` §2. Do not rebuild it
> from cold — promote that script to a repo tool (finding 0118).

**One-line goal.** Give the project a discriminator finer than the
operator's unaided ear for the regime it has now entered — *checker-clean,
only subtle flaws* — without making the corpus an author of the music. Two
moves: **(1)** reframe human judgement from absolute fault-finding to
**pairwise ranking**, and **(2)** build a **Bach-distribution ruler** that
turns "a flaw I can't name" into "this statistic is N σ off Bach," and that
doubles as a **stopping criterion**.

---

## 0. Why this is the right corpus use (read first)

Maurice spent ~2 years proving that *learning musical structure* from a
corpus fails (see the `corpus-learning-postmortem` memory and
`Design/whyGPTFailsAtMusic.md`). serenda's answer is explicit structure + a
figure-driven surface. **This note does not relitigate that.**

There are exactly three things you can do with the corpus, and only the
first is forbidden:

- **Corpus-as-architect** (FORBIDDEN). Learn the structure/idiom and
  generate from it — a sampler, a learned solver objective, a Markov
  surface. Dead end, ruled out.
- **Corpus-as-data** (ALLOWED — `gesture_extraction.md`). Mine distinctive
  figures and curate them, by hand, into the generate-side vocabulary. The
  corpus *proposes*, the operator *disposes*.
- **Corpus-as-measure** (ALLOWED — this note). Compare the *realised
  surface's distribution* against real Bach to detect and rank residual
  flaws. The corpus is a **yardstick**, never a generator and never a
  solver cost.

The boundary is sharp: corpus-as-measure reads the corpus to *judge what we
already made*; it never lets the corpus decide what to make. v1.6's **C2**
already sanctions corpus-as-validator for the humanisation layer (compare
timing/dynamics against the transcribed performances in
`docs/Tier6_Reference/andante/viterbi/bachsamples/`). This note **extends
that sanctioned use** from performance to *composition* — the figure,
density, and sequence statistics of the notes themselves — against the
symbolic corpus `bach.db` (see the `bach-corpus-available` memory: 1,883
pieces / 3.83M notes, per-piece key pre-inferred via `tMeta.inferpitch /
infermode`).

**Hard rule (A005, and the postmortem):** the ruler is a *diagnostic*, read
*after* realisation. It is never wired as a cost in the solver and never
introduces RNG into the realisation layer. The moment a Bach statistic
becomes an optimisation target, it has become corpus-as-architect in
disguise — and Goodhart guarantees it stops measuring what you wanted (§6).

---

## 1. The problem this solves

v1.0–v1.5 were driven by the **checker**: hard rules → errors → fix. The
checker is now **saturated**. Full/{13,42,3331} compose with **0 errors**;
what remains is warning-tier faults (D012) and *subtle perceptual flaws*.
The v1.6 plan already names this: "the checker now flags little of
consequence; v1.6 is driven by what the ear flags."

But the ear in question is a *coarse* instrument for this job, for two
structural reasons (not a deficiency — a fact about the operator and about
human judgement in general):

1. **The operator judges by ear and does not read notation**
   (`operator-cannot-read-music` memory). Acceptance is audition +
   provenance, never score inspection. So he cannot *localise* what he
   hears.
2. **Humans are unreliable at absolute quality judgement and at
   localisation, but reliable at pairwise/ordinal discrimination.** The M0
   audition is the proof: the operator said *"seed 42 slightly less, can't
   say why."* That is a **correct ordinal call** he could not have produced
   as an absolute verdict or a localisation. The instrument is not broken;
   it was being used in its weak mode.

So the discriminator must get finer exactly as the operator's absolute
verdict goes coarse. That is the gap this note closes.

---

## 2. Prong 1 — judge by ranking, delegate localisation

Change the audition protocol:

- **Stop asking "is this good / what's wrong."** Saturated and coarse.
- **Ask "A or B."** Forced-choice preference between: system vs a matched
  Bach excerpt; system vs a deliberately *degraded* variant of itself (a
  sanity floor — if the operator can't pick the un-degraded one, the metric
  driving the degradation is perceptually inert); seed vs seed.
- **Localisation is not the operator's job.** The existing Bob→Chaz
  protocol already does it: the operator supplies the ordinal datum, **Bob**
  (reads `.note`) localises, **Chaz** (reads code) roots. This worked on
  seed 42 — operator "42 less" → Bob "the D-minor back third + the twin
  opening" → Chaz can name the config. The operator is freed from a task he
  cannot do.

This prong is cheap and needs no corpus — it is a change to how the lab
audition is framed. It pairs with Prong 2: the ruler proposes *what* to
A/B, the operator's pairwise verdict *confirms* whether the metric tracks
the ear.

---

## 3. Prong 2 — the Bach-distribution ruler

The recurring subtle flaws are **distributional** — properties of the
*statistics* of the output, not single wrong notes. Examples already on the
table, each with its ear-anchor from M0:

| Flaw (ear-anchor) | Candidate metric |
|---|---|
| Two of three pieces open with the same tune (42≡3331) | cross-piece **head-gesture variety** (distinct opening contours per batch) |
| The left hand out-notes the subject it answers | **CS-vs-subject note-density ratio** in the exposition |
| Sequences sound predictable across a piece (#0061) | **sequence transposition-interval entropy** per piece |
| The episodes lean on the same neighbour/turn furniture | **figure-vocabulary entropy** per piece |
| (general) is the arc shaped like Bach's? | **register-arc shape** vs the corpus envelope |

"Off" implies "off from what." The reference is the matched Bach
sub-corpus — **2-part Inventions (BWV772–786)** and **3-part Sinfonias
(BWV787–801)**, the on-target imitative keyboard textures — not all 1,883
pieces (§6). `bach.db` schema (from `barok.sql`): `tNote(midiNote, Offset,
Duration, bar, beat)` per `tTrack` (voice) per `tPiece`, with `tMeta`
(`inferpitch`/`infermode`) and `tTimeSignature`.

For each metric, extract the Bach **band** (the distribution over the
sub-corpus), then place each generated piece against it as a z-score /
percentile. A subtle flaw becomes a number: *"seed 42's CS/subject density
sits at the 99th percentile of Bach — the chatter is real and measurable."*

**Falsifiability (the load-bearing discipline).** A metric earns its place
only if it **separates a liked seed from a disliked one**. Anchor every
candidate to the M0 set: it must score seed 42 worse than 13/3331 on the
axis Bob localised, *and* must not flag the liked seeds as bad. A metric
that fails to separate is **inert and discarded** — same rule as a
validator that must reject a fixture (laws: "a validator that has never
failed proves nothing"; `serenda-queue-drain-acceptance-bar` memory: never
false-close by wiring an inert measure).

---

## 4. Prong 3 — the stopping criterion (why this resolves the worry)

The operator's actual worry — *"I'm becoming incapable of faulting it"* —
has exactly two resolutions, and the ruler is what tells them apart:

- **(a) Still short of Bach.** The output's flaw-statistics sit outside the
  Bach band. The ruler shows the *direction* and the *distance* — what to
  lift and by how much.
- **(b) Already in-distribution.** The flaw-statistics sit *inside* Bach's
  own variance. Real Bach has odd moments too; if the output is
  indistinguishable from Bach on the flaw-correlated axes, the remaining
  "flaws" are phantoms. **Stop polishing.**

Without the ruler you cannot tell (a) from (b): you either chase phantom
flaws forever or stop too early. With it, *"I can't fault it"* stops being a
worry and becomes either a **heading** or a **finish line.**

---

## 5. Flaw taxonomy → which judge

Route every residual flaw by kind:

- **Distributional** (recurring, systemic): twin-opening, chatter-density,
  figure narrowness, predictable sequences → **the ruler** (objective,
  fine, automatable).
- **Structural one-off** (a single awkward seam/descent, e.g. seed 42's
  climax dropping straight into the dark detour with no transitional bar) →
  **Bob localises + operator A/B confirms.** Not distributional; the ruler
  is blind to it.

Knowing the kind tells you the judge. The genuinely hard residue is a flaw
that is *neither* — the ruler can't see it and the operator can't localise
it. Those are rare and one-off; accept them as the noise floor.

---

## 6. What the goal requires that this does NOT address

(Per the design rule: state the gaps before proposing to build.)

- **Metric validity is not free.** A statistic differing from Bach is *not*
  ipso facto a flaw — serenda *legitimately* differs from Bach in scope
  (constrained 2-voice genre vs the whole keyboard output). A metric is a
  discriminator only if it **correlates with audible flaws**, proven by the
  separation test in §3. Most candidate metrics will fail it; that is
  expected and is the point.
- **Goodhart / no optimisation to the metric.** The ruler flags candidates
  for human ranking; it **never auto-accepts** and is **never a solver
  cost**. Matching Bach's marginal histograms does not imply musicality —
  you can match every histogram and still be incoherent. This is the
  corpus-as-architect trap wearing a lab coat; the A005 hard rule in §0
  exists to forbid it.
- **Reference-set scoping.** "Bach" is heterogeneous. Comparing a 2-voice
  invention against 4-part fugues or cantatas manufactures false deltas.
  The reference must be the texture-matched sub-corpus (Inventions /
  Sinfonias), and the metric must be voice-count- and metre-aware.
- **Corpus data hygiene.** The measurements are only as good as the
  extraction. Known traps (memories): `corpus-offset-shifted-to-zero` (DB
  `Offset`/`bar`/`beat` are shifted so every piece starts bar 1 beat 1 —
  true upbeat only in `rawOffset`; bar/beat useless for metre);
  `corpus-sheet-vs-human-and-coarse-quantise` (sheet `rawDuration` exact on
  a fine grid; `quantise_duration` is powers-of-2 only and mangles dotted;
  ~56% of imitative Bach is clean). Density/rhythm metrics must read the
  right columns or they measure the extraction, not the music.
- **It does not replace the ear for one-off structural flaws** (§5).

A ruler that omits the separation test or that is wired as a cost has not
solved the problem — it has built an authoritative-looking number that
either measures nothing or quietly turns the corpus into the architect.

---

## 7. Shipping ladder (each rung independently valuable + falsifiable)

- **Rung 0 — candidate metrics with ear-anchors.** Pick 3–5 metrics from §3,
  each tied to a known M0 ear-flag. Discard any that fail the separation
  test on the M0 set (seed 42 vs 13/3331). *Output: a shortlist that
  provably tracks the ear.* Ships value even with no corpus extraction yet
  (the separation test runs on generated output alone).
- **Rung 1 — the Bach band.** Extract the matched sub-corpus distributions
  for the surviving metrics. Reuse the existing figure-mining / datalayer
  machinery (`figure-mining-machinery-inventory` memory) rather than
  re-reading `bach.db` from scratch. *Output: per-metric Bach bands.*
- **Rung 2 — the report.** Place each `output/lab/run-NNNN` piece against
  the bands (z-score / percentile), surfaced in the lab beside the
  audition, so the operator sees the number next to the sound. *Output: the
  diagnostic.*
- **Rung 3 — A/B elicitation harness.** Present forced-choice pairs (system
  vs Bach excerpt; system vs degraded variant) and log preferences, to
  calibrate *which metrics actually predict the operator's ranking* — and
  to retire metrics that pass §3's separation test but don't survive real
  pairwise audition. *Output: a validated metric set + the new audition
  protocol from Prong 1.*

All four rungs are diagnostic infrastructure, downstream of realisation:
**no generator change, no solver cost, no RNG in realisation (A005).**

---

## 8. Relationship to gesture extraction and C2

- **`gesture_extraction.md` (corpus-as-data)** feeds the *generate* side —
  mine distinctive figures into the vocabulary. **This note
  (corpus-as-measure)** judges the *realised* side. They are the two halves
  of "use Bach without letting Bach dictate structure," and they can share
  the extraction/datalayer machinery. Gesture scraping is *currently in
  progress* (operator, parallel session 2026-06-20); this note is its
  sibling, not a competitor.
- **C2 (v1.6 plan, humanisation validation corpus)** is the same move for
  the *performance* layer (timing/dynamics vs `bachsamples`). This note
  generalises C2's "validate against Bach" from performance to composition.
  If both land, the system is measured against Bach end-to-end — notes *and*
  touch — while still being authored entirely by its own explicit
  structure.

## 9. Open decisions

- **OD — metric shortlist.** Which 3–5 metrics survive Rung 0's separation
  test? (Empirical; runs on the existing M0 output.)
- **OD — when.** Pull the ruler forward (before B1/B2 variety lifts, so they
  have an objective judge + stop signal) or defer to C2's slot? Recommended:
  forward — B1/B2's "audition in lab, close on ear" protocol rests on the
  very instrument this note exists to sharpen. (Parked "decide later" at M0.)
- **OD — degraded-variant generator.** Rung 3 needs a principled way to
  *worsen* a piece along one metric axis to build the A/B sanity floor;
  designing that without RNG in realisation is itself a small design task.
