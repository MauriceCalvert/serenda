---
id: 0154
slug: keyboard-publish-shared-staff-stem-collision
severity: medium
disposition: open
scope: output/engraving
rules: []
blocked_by: []
---

# Publishing a harpsichord4 (2.5-voice) keyboard genre is blocked: shared-staff stem collision

Repro (either reproduces; the second isolates it from the FLAC render):

```
python tools/compose.py --genre rameau_moto --home-key Am --seed 42 --publish
python tools/compose.py --genre fortspinnung --home-key Am --tempo 92 --seed 42 --annotate --no-pdf
```

Both throw during engraving:

```
AssertionError: REJECT shared-staff stems: voices 0/2 both stem down on staff 1 at onset 3/4
  (src/output/layout_check_rules.py:49, check_staff_and_stem_rules)
```

`--publish` ALWAYS engraves the urtext `.mxl` (publisher/publish.py -> score_pdf.engrave_pdf
-> engrave_score -> check_layout), so `--no-pdf` does NOT skip it -- the whole publish is
blocked, not just the PDF. This is the "publisher still BROKEN for keyboard" state (memory
publisher-built): the audio path (reaper_render / render.render_flac) is unaffected, only the
engraved score is.

## Diagnosis

`bass_idiom: pedal_leap` is NOT the cause -- plain `fortspinnung` fails identically (second
repro), so it is a **pre-existing harpsichord4 (2.5-voice) engraving defect, genre-independent**,
same root family as archived findings 0143 (LY cross-staff shared-staff) and 0064 (genre-aware
staff assignment).

Onset 3/4 is bar 1 beat 4 -- the **Vordersatz**, where the RH states the head (voice 0) and the
two sparse inner FILL voices (2, 3) complete the triad under it. The stem rule
(`src/output/stem_assign.py:_opposed`, "physical position, never identity" -- D011/S3.4) opposes
two shared-staff voices by who is HIGHER; a genuine UNISON falls back to the engraving-voice-number
parity split (1/3 up, 2/4 down). Here voice 0 (RH lead) and fill voice 2 land at the same pitch (or
non-separable heights) on staff 1 and map to the same parity, so BOTH stem down ->
`check_staff_and_stem_rules` (line 49) rejects it. The fill is unison-doubling the melody it is
supposed to sit UNDER.

## Fix direction (source, not a clamp; canonical)

The fill should never unison/cross the lead it completes -- prefer the source fix over relaxing
the check:

1. **Voicing (preferred):** the 2.5-voice inner fill (fortspinnung `vordersatz_fill` / the fill
   emitter) must seat the fill tone strictly BELOW the RH lead's sounding pitch at each fill onset
   (complete the triad down, never double the melody at the unison). This removes the collision at
   source and is the musically correct behaviour (a fill under a melody, not a doubling).
2. **Engraving fallback (only if a unison-doubling is ever legitimate):** a genuine same-pitch
   two-voice unison on a shared staff should engrave as one note-head carrying a merged/opposed
   stem pair, not be rejected -- i.e. `check_staff_and_stem_rules` + `stem_assign` should resolve a
   true unison rather than assert, when the two voices are at the SAME midi.

Verify with the second repro above (it engraves without the FLAC render). A falsifiable fixture:
the Vordersatz `.mxl` engraves clean AND a constructed unison-of-two-same-parity-voices case is
resolved (not rejected). Until fixed, keyboard genres publish only their audio (reaper_render);
the canonical bundle (urtext `.mxl` + PDF) is unavailable.
