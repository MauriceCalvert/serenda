# Gesture-Stream Method — what a session established about 2-voice generation

**Status:** established findings, 2026-06-28 (session: this one). A
consolidation note: it records what was *proven*, the *boundary* of the idea,
and the *one validated instrument* the work produced. It is the
composition-layer companion to `acceptance_instrument.md` (the ruler) and
`gesture_extraction.md` (figure mining), and it lives strictly inside their
shared doctrine (§0). Reference implementation: `gestures/research/*.py`.

**One-line result.** A *gesture* (an abstract verb of musical motion, in two
decoupled planes — tonal and rhythmic) is the right altitude to capture a
composer's 2-voice *texture and voice-relationship*; this was validated by a
discriminator that tells Bach from Telemann (and every composer pair) **on
order-borne evidence** without telling Bach from himself. But gestures **do
not** capture concrete *melodic identity* — that lives below the abstraction,
in the subject material — so they are necessary, not sufficient.

---

## 0. Where this sits in the corpus-use doctrine (read first)

`acceptance_instrument.md` §0 fixes the law: there are exactly three corpus
uses, and only the first is forbidden.

- **Corpus-as-architect** (FORBIDDEN) — learn the structure/idiom and generate
  from it: a sampler, a learned solver cost, **a Markov surface**.
- **Corpus-as-data** (ALLOWED) — mine distinctive figures, curate by hand into
  the generate-side vocabulary. Corpus *proposes*, operator *disposes*.
- **Corpus-as-measure** (ALLOWED) — compare the realised surface against real
  Bach to judge what we already made. Yardstick, never generator.

This note honours that line, and it must be stated plainly because the
*prototyping shortcut* used here crossed it on purpose:

> The throwaway generators (`prove_v2.py`, `prove_v3.py`) sampled per-composer
> gesture-transition distributions **at runtime** — that is a Markov surface,
> i.e. corpus-as-architect. It was used **only** to prove the idea fast and
> audibly. It is **not** the production path.

The production path keeps the law intact:
- the **gesture alphabet + the distinctive transitions/coordinations** are
  **corpus-as-data** — mined, ranked, then *curated by hand* into an authored
  deployment grammar (exactly as `gesture_extraction.md` curates head figures);
- the **discriminator/ruler** is **corpus-as-measure** — it judges serenda's
  output, never authors it;
- the **deployment grammar itself is authored** (operator, this session:
  "author the alphabet, corpus gives distributions only").

Maurice's 2-year postmortem (learning structure fails) stands unrelitigated.

---

## 1. The method, expressed

A gesture is a **verb**, not a template (a frozen pitch+rhythm instance →
pastiche). It is **polymorphic** across transposition, re-rhythmisation,
ornamentation, register, and it has **two decoupled planes**:

- **Tonal** (7 verbs): `scale_up, scale_down, skip_up, skip_down, neighbour,
  leap, repeat` — direction/span, no fixed degrees.
- **Rhythmic** (6 verbs): `run, sustain, dotted, syncope, plain, other` —
  kinetic shape, no fixed durations.

Generation = **goal-directed gesture selection from per-composer succession,
two voices chosen jointly**, in four layers:

1. **Direction** (authored spine). A phrase carries a tonal *goal* (register
   arch to a target + cadence); selection is biased to make net progress
   toward it, so the line **arrives** instead of wandering. This is the thing
   a transition model alone can never give — Markov chains noodle (the joint-3
   death). Authored, not learned.
2. **Succession** (corpus-as-data, curated). `P(next gesture | prev gesture)`
   per composer — the **order-borne** signal (see §3). In production these
   become curated grammar rules, not a runtime sampler.
3. **Conversation** (joint coordination). The two voices are coupled, not
   independent: `P(bass-gesture | melody-gesture)` per bar — melody runs while
   bass holds; bass speaks at the cadence (the Anna-Magdalena 2-voice finding).
4. **Motivic identity + imitation**. A concrete recurring **subject** (realised
   once) is stated by the lead and, for contrapuntal composers, **answered** by
   the other voice (imitation). This is the defining device the marginal floor
   lacked, and the layer that needs concrete material (→ §4, the boundary).

The re-realiser (gesture → notes over harmony/register) stays **deterministic**
(A005); the gesture is the planner-level intention.

**Authored vs corpus.** Authored: alphabet, direction grammar, coordination
structure, the subject, the re-realiser. Corpus (distributions only): the
succession + coordination + imitation-degree, curated/validated.

---

## 2. The validated instrument — the ruler (corpus-as-measure)

This realises the **Bach-distribution ruler** proposed in
`acceptance_instrument.md`, and validates it to the standard #0067 demanded
(a discriminator must be shown not to discriminate on artefacts).

**Construction.** Per-voice gesture-verb profiles over `all.db` 2-track pieces
(transposition- and tempo-invariant: scale degrees + notated durations),
z-scored; composer separation = centroid distance; significance = label-
permutation test; classification = leave-one-out nearest-centroid.

**Falsification fixtures (ship with the validator — it must be able to fail):**
- **must-flag** (read *different*): Bach vs Telemann — the hardest, closest
  real pair. If the ruler cannot separate them, it is blind.
- **must-not-flag** (read *same*): Bach vs Bach (random genre-mixed split). If
  it "separates" Bach from himself, it is keying on corpus noise, not voice.
- **order invariant**: scrambling each piece's contour (keeping the metric
  grid) must **collapse the separation toward the null** — the signal must be
  order-borne, not a bag-of-notes.

**Results** (`gestures/research/validate_method2.py`):

| pair | centroid dist | perm p | LOO acc |
|---|--:|--:|--:|
| Bach vs Telemann | 1.17 | 0.005 | 70% |
| Bach vs Pachelbel | 2.30 | <0.001 | 74% |
| Bach vs Zipoli | 2.81 | <0.001 | 82% |
| Telemann vs Pachelbel | 3.27 | <0.001 | 89% |
| Telemann vs Zipoli | 3.27 | <0.001 | 93% |
| Pachelbel vs Zipoli | 2.66 | <0.001 | 78% |
| **Bach vs Bach (null, 20 splits)** | **0.50** | — | **50.2%** |

Order test: real Bach-vs-Telemann dist 1.17 / p 0.009; contour-scrambled
0.91 / **p 0.16** (significance lost). All three fixtures pass.

**What the ruler is, and is not.** It detects *composer-distinct, order-borne
character* — so it makes the **blandness ceiling measurable** (does serenda's
output sit in a real composer's region or in generic limbo?) and gives the
**automated signal the seven-path failure lacked** ("no automated oracle"). It
does **not** measure *good music* — it is a character/blandness detector, not a
taste oracle. The ear stays the arbiter of taste.

Corpus: `all.db` (cross-composer; J.S. Bach = composer **id 120**, FullName
mislabelled "Wilhelm Friedemann Bach"; `tNote(track)` was unindexed → indexed
this session). Usable 2-track: Bach 445, Telemann 46, Pachelbel 31, Zipoli 36.

---

## 3. What the corpus told us (the order finding)

The shuffle test is the load-bearing result: **the composer signal rides on the
ORDER of gestures, not their marginal frequencies.** Destroying contour kills
significance (p 0.009 → 0.16) at the same N. Corollary: a generator that
samples marginal gesture *frequencies* (the v1 floor) reproduces only the
order-free residue — gross density/character — which the operator's ear heard
as "a little of each composer, but it reads as fast vs slow." Order is the
flesh; this is why the succession layer (§1.2) exists.

---

## 4. The boundary (the most important established fact)

**Gestures own texture and voice-relationship. They do not own melodic
identity.**

- **Owned (validated):** counterpoint-vs-accompaniment, lead/follower coupling,
  the Bach-vs-galant axis. v3 demonstrates it: Bach/Pachelbel turn
  *contrapuntal* (bass **answers** the subject; mined imitation degree
  `P(bass runs | mel runs)` = Bach 0.59, Pachelbel 0.46) while Telemann/Zipoli
  are melody-over-held-bass (0.11 / 0.09).
- **Not owned:** the difference between two composers who share a texture but
  differ in their actual tunes. **Telemann and Zipoli generated byte-identical**
  in v3 — same texture, different subjects — because that difference lives
  *below* the gesture abstraction, in the subject material, which gestures
  abstract away by design. (The ruler still separates them at 93% — it reads
  the concrete melodic surface the generator discards.)

Consequence for serenda: the gesture-stream layer supplies the *texture and the
conversation*; the **concrete subject must come from serenda's existing
`subject_generator`** (the curated head/tail/kadenz figure vocabulary,
`gesture_extraction.md`). Gestures sit *above* `GestureSeed`, not in place of it.

---

## 5. The generation ladder (audited, for the record)

| ver | layers | operator ear |
|---|---|---|
| v1 | marginal gesture sampling | "promising, a little of each composer; Zipoli wins" |
| v2 | + direction + succession + conversation | "definitely different, but reads as fast/slow; Bach not convincing; Zipoli wins again" |
| v3 | + motivic identity + imitation | "agree, we're done" — Bach gets the device; Telemann≡Zipoli exposes the boundary (§4) |

Also fixed en route: the tonal alphabet's `leap` bucket swallowed 65–79% of
windows because *thirds were miscounted as leaps* (any ≥3 semitones). Corrected
threshold: **step ≤2, skip = a 3rd (3–4), leap ≥5.**

---

## 6. Open work → serenda integration

The toy reached its ceiling (it reinvents, badly, what serenda already has).
The build is tracked in **finding 0118**: wire the validated layers —
alphabet → succession → conversation → imitation — into serenda's 2-voice
composer, with the concrete subject from `subject_generator`, the
deterministic re-realiser reusing the cadence engine + voice-leading guards,
and the **ruler (promoted from `gestures/research/validate_method2.py` to a
repo tool) as the acceptance gate.**

The learning loop: *author grammar → generate in serenda → score against the
ruler **and** the ear → iterate the authored parts.* Corpus = data + measure,
never structure.

---

## See also

- `acceptance_instrument.md` — the ruler doctrine; this note **realises and
  validates** its Bach-distribution ruler (status: built + falsification-tested).
- `gesture_extraction.md` — corpus-as-data figure mining; this note **extends
  its altitude** from the subject head (`GestureSeed`) to per-voice phrase
  streams.
- `subject_gestures.md` — the figure-driven surface; `GestureSeed` is the
  head-template layer *below* the gesture-stream.
- memory: `sequence-not-statistics-for-generation`, `barok-db-indices-and-telemann`.
