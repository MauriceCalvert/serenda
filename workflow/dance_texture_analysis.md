# Analysis — the melody-led dances are the wrong texture (root of the whack-a-mole)

Corpus read: `bach.db` (English Suites / Partita dances), via `analysis/io/corpus_reader`.

## What the corpus says (ground truth)

**Gavotte & bourrée are TWO-VOICE counterpoint** — not a melody over a chordal triad:

| piece | tracks | texture | RH (tune) | LH (bass) | gap | bass motion |
|---|---|---|---|---|---|---|
| Gavotte, Eng.Suite 3 (id 1107) | 2 | single line each, **0 chords** | 472 notes, midi 62–84 | 372 notes, 38–65 | ~20 st | 64% step / 26% leap |
| Bourrée 1, Eng.Suite 2 (id 1099) | 2 | single line each, **0 chords** | 796 notes, 64–84 | 647 notes, 36–69 | ~19 st | 36% step / **63% leap** |
| Bourrée 2, Eng.Suite 1 (id 1093) | 2 | single line each | 412 notes, 56–74 | 462 notes, 33–65 | ~14 st | 75% step |

- **Two independent single lines** (each track `max simultaneous = 1`): a high tune, a low bass.
- The **bass is a real contrapuntal line**, as busy as the melody (372–647 notes), moving by
  step (a walking bass) or by leap (a broken-chord bass) — **never a static block chord**.
- The two hands sit **~1.5 octaves apart** and move in contrary/oblique motion; that separation +
  independence is *why* the texture is clean.

**Sarabande is a DIFFERENT texture** — chordal (id 1091: RH 604 notes, up to 4-note chords, 110
chord-onsets; grave self-accompanying style). It must not be lumped with gavotte/bourrée.

This matches the operator's standing model: *"everything is 2-voice (sop+bass) until fugues; a chord
is one harmonic gesture, not N voices."*

## Root cause of the whack-a-mole

The current gavotte/bourrée genres are built as **`voice_count: 4`, `keyboard_4voice`, `pulsing_triad`**
— a melody over a 3-note triad struck on strong beats (inherited wholesale from the *arioso*, a
cantabile-prelude idiom). That is a **category error**: a 4-voice chordal texture imposed on a
2-voice contrapuntal genre.

Every fault I chased was a symptom of it:

- **The unavoidable parallels** (the item-3 mole): 4 voices on a 3-note triad *must* double a tone;
  voice-leading the doubled triad smoothly under a fixed, active melody forces octave/fifth parallels
  that **no candidate-voicing search can dodge** — proven, widening did 6→6. Structurally unfixable
  *in that texture*. A 2-voice texture has **one** voice-pair to keep clean (not six pairs among four
  voices), trivially cleaned by contrary/oblique motion.
- **The "pulsing triad"** doesn't even resemble the real bass (an active, leaping/walking line).
- **`voice_led_motif`** tried to make the *melody* shapely while it sat over the wrong accompaniment.

The prior session went the **wrong direction**: the dance YAMLs say *"Replaces the earlier bespoke
2-voice periodic gait."* It abandoned the correct 2-voice texture (to avoid fixing a dance upbeat) and
adopted the 4-voice arioso surface — which is what set up the whack-a-mole.

## Design implication (not yet a build — for judgement)

1. **Gavotte & bourrée are 2-voice**: an RH melodic line + an **independent, active LH bass line**
   (walking or broken-chord), a single voice-pair kept clean by counterpoint. Revert the 4-voice
   surface for these two.
2. **The surface algebra is not wrong — the recipe was.** The algebra already anticipates a
   `two_voice` register (S4.5) and a `walking_bass` accompaniment (S4.4) as "next entries." The dances
   want *those* primitives (a 2-voice frame + an independent bass line), not `keyboard_4voice` +
   `pulsing_triad`. The fix lives *inside* the algebra's own roadmap.
3. **Two existing 2-voice machineries** could carry it: the **periodic gait_renderer** (proven on the
   ear-approved minuet) or the **line-engine socket** (a runner tune + a bass companion). Choosing
   between them is a design decision, not something to re-invent.
4. **Sarabande** is a separate, chordal construction — analyse it on its own before building.

## Open questions for the operator (design gate)

- Agree the gavotte/bourrée should be **2-voice** (tune + independent bass), reverting the 4-voice
  surface?
- Preferred mechanism: reuse the **periodic gait** (like the minuet) or the **line engine** (socket)?
- Is the dance work even the priority, or was it a symptom I should have questioned before building?
