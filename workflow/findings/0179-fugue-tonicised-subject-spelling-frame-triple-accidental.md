---
id: 0179
slug: fugue-tonicised-subject-spelling-frame-triple-accidental
severity: medium
disposition: open
scope: output/spelling / planner/harmonic_planner
rules: [L026, D008]
blocked_by: []
---

# A tonicised subject statement crashes engraving: the spelling frame's local key does not cover the tonicisation (triple accidental)

## Repro

```
OPENBLAS_NUM_THREADS=1 python tools/compose.py --genre fugue --home-key Am --seed 1000 --out output/tmp
```

Aborts (hard) with:

```
AssertionError: note at onset 83/2 in voice 0 (midi 67) sits 5 semitones off letter D
  -- a triple accidental; the key region frame is wrong, extend key_regions to cover
  this tonicisation
```

Traceback: `driver.compose -> output/engrave.engrave_score -> output/score_source.build_score_source
-> output/spelling.spell_voice (spelling.py:97-98) -> _fold (spelling.py:40)`.

## Scope: ENGRAVING ONLY -- the composition is fine

The crash is gated on `annotate=True` / `SERENDA_NOTATION=1` (the notation/engraving path).
The composed `.note` and `.mid` are produced without error: `compose(brief_dict={"genre":
"fugue","home_key":"Am","seed":1000})` with the default `annotate=False` runs clean (it only
warns "no strettoable subject ... states the subject plainly"). So audio auditions are
unaffected; the bug blocks the ENGRAVED SCORE (LilyPond/MusicXML) and therefore `--publish`
and any `--annotate` run for this seed.

## Not #0160, not the cadence relaxation

- **Pre-existing on master** (dc53987): reproduces from the main checkout; the 2026-07-21
  cadence-law relaxation (`LastCadenceIsPAC` -> `LastCadenceIsAudible`) only touched
  cadence-type validation and is NOT the cause (both master and the relaxed branch crash
  identically under `annotate=True`).
- **Distinct from #0160** (`ricercar-voice0-register-overflow`, implemented): that is a
  register/compass overflow (L003, voice 0 above the instrument range). This is a
  spelling-frame / key-region coverage bug in the NOTATION layer -- a different subsystem,
  symptom, and root.
- **Seed-specific**: `fugue --home-key Am --seed 2000` engraves fine.

## Root cause

`spell_voice` (spelling.py:97) derives the letter from the note's DEGREE in the slot's
LOCAL KEY: `letter = advance(base_letter_of(slot.local_key), degree - 1)`, then `_fold`
(spelling.py:40) asserts the sounding pitch is within +/-2 semitones of that letter.

At onset 83/2 (bar ~21, voice 0) the note sounds G4 (midi 67, pc 7) carrying **degree 4**.
The slot's `local_key` is **Am** (base letter A), so degree 4 -> letter **D** (pc 2). G is
5 semitones above D -> `_fold` rejects (a triple accidental).

The note is really **degree 4 of a Dm (subdominant) tonicisation**: in Dm (base D) degree 4
= G (offset 0, spells cleanly). The fugue states the subject in a tonicised key area (the
stretto search failed for this seed, so the subject is stated plainly and travels through
tonicised areas), but the harmonic grid's `key_regions` do NOT record that tonicisation --
`slot.local_key` stays the home Am -- so the degree->letter frame is wrong for the
tonicised note. The assert message names exactly this ("extend key_regions to cover this
tonicisation").

## Fix direction (root-cause, not a respell patch)

Fix at the harmonic planner: extend `key_regions` (planner/harmonic_planner) so a tonicised
subject statement records its local key area, so `slot_at(...).local_key` reflects the
tonicisation the notes were transposed into and `spell_voice`'s degree->letter frame is
correct. Do NOT patch by post-hoc respelling in `spelling.py` -- that is a D008 surface
repair (the frame is wrong upstream; the spelling layer is correctly refusing to guess).
The `_fold` assert is the right guard and should stay; it is currently the falsifiable
detector that surfaces the missing key region.

A cross-check worth doing: whether the note's DEGREE (4) is itself correct for a Dm
tonicisation, or whether the degree tracking through the subject's transposition/tonal
answer is also off -- if the degree is right and only the local_key is missing, the
key-region fix alone closes it; if the degree is also inconsistent, the entry/answer
degree-tracking through tonicised transposition needs the same key frame.
