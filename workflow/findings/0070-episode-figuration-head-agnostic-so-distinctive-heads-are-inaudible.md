---
id: 70
slug: episode-figuration-head-agnostic-so-distinctive-heads-are-inaudible
severity: medium
disposition: wontfix
scope: episode (Phase F figuration), subject_generator
rules: [D005, D004]
blocked_by: []
---

# A distinctive subject head is inaudible: the episode body's figuration is head-agnostic, so swapping the head changes the notes but not the heard character

## Repro

Same brief (Klage / A minor / seed 3331, genre `full`), two composes that
differ ONLY in the subject head:

- **mined**: `SERENDA_HEAD_GESTURES` = the mined Bach pool +
  `SERENDA_GESTURE_MODE_CONGRUENCE_WEIGHT=1.5`. The 2.3 steer picks
  `bach_chromatic_10` (chromatic, 82% minor-habitat), and it now survives to
  render (post the #0028 predicate-unification fix). Head: a high A5->C6 reach
  then a long stepwise descent.
- **unmined**: serenda's curated vocabulary. Head: `rhythmic_syncopated`, a
  mid-register A4 neighbour wiggle on offbeat sixteenths.

```
output/ab_mined/full_Am_3331.Harpsichord_Zell.wav
output/ab_unmined/full_Am_3331.Harpsichord_Zell.wav
```

The two pieces are objectively DIFFERENT: only 29% of notes share
(offset, pitch, track); the subjects are plainly different shapes. Yet the
operator (listening, the only acceptance authority -- the ear, not the score)
**cannot tell them apart.** Bob concurs: no defensible audible difference.
This is the standing "equally bland" verdict (OD-2), reproduced with a head
that IS distinctive by construction.

## Cause

The subject head differs for ~1.5 seconds; the remaining ~28 bars -- which
dominate the piece's duration -- are the same kind of busy A-minor
counterpoint in both. The body's figuration is drawn from a FIXED Phase F
figure pool that is independent of the head's idiom. Both pieces' episode
traces draw from the identical generic vocabulary:

```
upper_neighbor_down, lower_neighbor_up, mordent_static,
filled_third_{up,down}, broken_chord_sixth_{up,down}, bass_filled_third_down
```

So the head can change ~70% of the notes but ~0% of the perceived character,
because the character the ear tracks lives in that episode figuration, which
the head never touches. The head's distinctiveness is LOCAL (the statement
plus the entries) and TRANSIENT; it does not seed the surface that fills the
rest of the piece. A chromatic-lament head gets the same neighbour-and-mordent
decoration as a triadic or syncopated head.

(The episode SKELETON does derive from the subject -- a sequential
transposition of a head fragment, cf. #0061 -- but the audible FIGURE
character does not: the skeleton is decorated from the generic pool regardless
of the head's chromatic / triadic / rhythmic idiom.)

This is the project's own thesis applied at bar 1 and nowhere else: "Baroque
melody is figure-driven... style is the distribution of figures, not their
legality" (`subject_gestures.md`). The head is figure-driven; the body is
rule-driven, drawing from a head-blind pool (a D005 inversion: the figures are
effectively predefined for the body rather than computed from the subject).

## What this finding asks

Make the head's idiom PROPAGATE: the episode figuration should be seeded by
the subject head's gesture, so a chromatic-lament head spins chromatic-lament
episodes, a triadic head arpeggiated ones, a syncopated head syncopated cells
-- motivic development, not a fixed decoration pool. Then a distinctive head
colours the whole piece and the ear can hear the difference the statistics
promise.

*What the goal requires that the obvious approach does not address:*

- **"Add more / richer figures to the pool" does NOT fix it.** A bigger
  head-blind pool still decorates every head the same way; the problem is the
  COUPLING (figures chosen per-head-idiom), not the pool size. Phase D's
  Andante-table lift is therefore not the answer to THIS.
- **It must not relearn structure** (corpus-learning postmortem): the coupling
  is head-gesture -> figure-family selection, a deterministic steer at
  realisation, not a learned sampler. A005 determinism holds.
- **It must stay within the harmonic/skeleton frame** (D004: melodic approach
  separate from harmonic formula): seeding figures from the head changes the
  surface idiom, not the harmonic grid or the cadence plan.
- **It needs a head-idiom descriptor** the episode layer can read. The mined
  habitat already carries `archetype` (scalar/triadic/chromatic/rhythmic);
  curated heads carry `archetype` + `character`. That is the natural key from
  head idiom to figure family -- but the episode figuration currently has no
  consumer for it. Wiring that consumer is the load-bearing unknown.

This is the real lever on blandness, and larger than the gesture pipeline
(which is now proven end-to-end: mine -> steer -> render). Acceptance is by
ear: a mined chromatic head and a curated triadic head, same brief, must
sound DIFFERENT in character -- not just in notes -- before this closes.

Related: [[corpus-learning-postmortem]] (don't learn structure),
#0061 (episode transposition monotony, a sibling episode-surface item),
`docs/Tier3_Design/subject_gestures.md` (the figure-driven thesis),
`docs/Tier3_Design/composer_gesture_steering.md` (the head-side work this
exposes the ceiling of).

## Resolution — wontfix (re-aimed, operator ear ruling 2026-06-22)

The head→episode figure steer was built and auditioned end to end, and the
operator's ear ruled it does NOT make a chromatic-head invention sound
different in character from a triadic-head one. The lever is re-aimed, not
the blandness concern dismissed: **audible head character in the invention is
not reachable by steering episode figuration**, for two structural reasons
discovered by building it:

1. **Scalar vs triadic is gap-geometry-bound, not head-steerable.** In the
   diminution pool a figure's idiom family is a function of the gap it fills
   (short gaps ⇒ leaps/triadic, long gaps ⇒ runs/scalar). The head cannot
   override geometry, so a scalar head and a triadic head render *identically*.
   The family descriptor + `archetype → family` steer is laws-clean and A005
   deterministic, but inert on this axis.

2. **The chromatic axis is the only geometry-independent one, and it does not
   transplant to co-equal episode counterpoint.** Four approaches were tried
   (post-solve inflection; clean step-resolving neighbours only; a solver
   chromatic-passing channel exempting the anti-stasis veto so a passing tone
   may share a neighbour's pitch level; the same gated to the upper voice).
   Each yielded either WRONG notes (the chromatic tone leaps in/out, or clashes
   vertically, because both voices move) or colour too faint to change
   character (≈1 clean chromatic tone per 30-bar piece). A chromatic
   passing/neighbour needs stepwise voice-leading on both sides AND an
   undisturbed vertical; the invention's two co-equal moving voices supply
   neither reliably.

**Where the character actually lives (the re-aim).** The prelude probe (Probe
2, `docs/Tier3_Design/prelude_probe.md`) PROVED figure-idiom drives character —
but in **figure-over-bass** texture, where the held bass makes the chromatic
upper line clean by construction (oblique motion, no leap, no clash). So the
audible chromatic character is a property of the **figuration `composition_
model`** (the prelude), not of invention episodes. Invention blandness is a
genre-pluralism question (a chromatic-charactered keyboard piece *is* a
prelude, which already works), not an episode-figuration defect.

Do not re-attempt the head→episode chromatic steer. The genre-pluralism
programme (`docs/Tier3_Design/genre_pluralism.md`) is the route to audible
per-piece character. All experimental code was reverted; this finding records
why, so the lever is not rebuilt.
