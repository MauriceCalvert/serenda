---
id: 0154
slug: keyboard-publish-shared-staff-stem-collision
severity: medium
disposition: implemented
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

## Correction to the diagnosis (2026-07-11)

The above diagnosis was WRONG on the mechanism. Dumping the real stream at the failing
onset (rameau_moto/Am/42, bar 1) shows voice 0 (soprano) at **A4=69** and fill voice 2 at
**A3=57** -- an OCTAVE apart, NOT a unison, and the fill is already correctly BELOW the lead
at that onset. So `vordersatz_fill` is not doubling the melody, and the preferred voicing fix
would have "fixed" a non-bug -- worse, it would have moved the fill's PITCHES and so altered
the render, which the operator ear-approved on seeds 13/42/3331 (completed.d 2026-07-11).

The true cause is an ENGRAVING one, in the shared RH staff (staff 1), between the running
soprano and the sustained inner fill:

* The soprano is a BEAMED run (beam_group 1, onsets 1/2..15/16). A beam takes ONE stem
  direction (S3.4).
* At the group's first onset (1/2) the soprano is **C4=60**, BELOW the fill sounding there
  (**E4=64**), so `stem_assign._group_direction` fixes the whole beam stem-DOWN.
* Later in the SAME group (3/4) the soprano has risen to **A4=69**, now ABOVE the fill
  (**A3=57**) -- but the beam is locked down. The physically higher voice stems down, and
  `check_staff_and_stem_rules` rejects "both stem down".

The running soprano CROSSES the sustained inner fill within one beamed group. Per-onset
physical position ("higher stems up", S3.4) cannot be honoured at both ends of the crossing,
because a beam is one direction. This is genuine, idiomatic keyboard texture (a running line
over a sustained inner tone), not a voicing defect -- and it is register-independent, so it is
NOT the same family as 0143/0064 as first supposed.

## Resolution

Fixed in the ENGRAVING layer, so the ear-approved audio is byte-untouched (the `.note`/`.mid`
are byte-identical pre/post; the render is a separate humanised path). Canonical rule: when a
beamed run shares a staff with another voice, oppose by engraving VOICE NUMBER, not per-onset
position -- the same identity fallback the exact unison already uses (S3.4), and the case the
shared-staff numbering (S3.3) exists for. Because the numbering is register-derived, this equals
the old physical-position result wherever the voices do NOT cross, so every currently-passing
piece engraves byte-identically; only the previously-rejected crossing now resolves.

* `src/output/stem_assign.py`: new `_by_number`; `_group_direction` and the solo-note branch of
  `assign_stems` use it when a beamed run shares the staff-onset (`_opposed`'s unison branch now
  routes through it too).
* `src/output/layout_check_rules.py` `check_staff_and_stem_rules`: opposition stays mandatory
  (both-same still rejected, beam or not); the higher-stems-up refinement is dropped once a beam
  is present at the onset (position no longer decides).
* `docs/Tier4_Specs/notation_output.md` §3.4: the beamed-crossing rule documented.
* Falsifiable fixtures: `tests/notation_stems_beams_test.py::CheckStems::`
  `check_beamed_run_crossing_inner_voice_opposes_by_number` (the crossing engraves; FAILS on the
  pre-fix code with the exact "both stem down at onset 1/4" reject) and
  `tests/notation_reject_test.py::CheckRejectFixtures::check_rejects_beamed_shared_staff_same_direction`
  (opposition still enforced with a beam present).

VERIFY: both repros engrave clean; 57 notation tests pass; minuet/invention/prelude `.ly`
byte-identical between pre- and post-fix; rameau_moto `.note`/`.mid` byte-identical. Keyboard
genres (harpsichord4) now publish the full urtext `.mxl` + PDF bundle.
