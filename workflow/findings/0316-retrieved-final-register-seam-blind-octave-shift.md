---
id: 0316
slug: retrieved-final-register-seam-blind-octave-shift
severity: medium
disposition: implemented
scope: src/cadence/cadence_gesture_render.py
rules: [D010]
blocked_by: []
---

# The retrieved-final octave seat is blind to the preceding voice's register

`cadence_gesture_render.render_retrieved` seats a retrieved Bach final by anchoring the
gesture's LOWEST note (across both voices) to the bass instrument's floor
(`_octave_shift`, cadence_gesture_render.py:32) -- "so nothing sinks below the compass
while the spacing is preserved." That anchors the gesture in absolute register with no
reference to where the running texture HANDS OFF into it. When the retrieved gesture's
top line opens well below the running soprano's last note, the join is a plummet the
checker flags as a `physical_leap`.

## Repro

```bash
python tools/compose.py --genre invention --home-key Am --seed 1004 --bars 30 --tempo 80 --out d:/downloads/serenda/am1004
```

Trace / `.note`, bar 29 (movement offset 28.x; 1-bar anacrusis):

```
28: [error] physical_leap (soprano) -- leap B4 -> D2 = 33 semitones exceeds the instrument's physical ceiling of 24
```

The running upper voice ends on **B4** (offset 27.81); the retrieved final's HI line opens
on **D2** (offset 28.0) -- a 33-semitone drop across the seam. The gesture itself is a real,
appropriate, grid-clean Bach final (its own internal soprano ambit is bounded by
`CADENCE_RETRIEVAL_MAX_SOPRANO_RANGE_SEMITONES`); the defect is the JOIN, not the gesture.

## Root cause

`_octave_shift` chooses the whole-gesture shift purely from `min(gesture notes) -> bass
floor`. The preceding voices' register at `spec.bar - spec.bars` is never consulted, so the
retrieved gesture can seat an octave (or more) away from the line it continues. A retrieved
gesture whose top line dips low relative to its own close (the docstring's own stated case)
is exactly the one that seams badly against a soprano that was up high.

## Direction (analyse first; corpus-grounded, ear-gated)

Seat the gesture so its TOP line joins the preceding upper voice by step/small leap, while
still keeping the bass on a grounded low tonic within compass -- i.e. choose the octave
shift from the SEAM (the outgoing soprano's register and the gesture's opening top note),
not from the gesture minimum alone, then verify the bass floor is still respected (and drop
by whole octaves only if it is breached, as the deceptive-6 fit already does). This is a
register-continuity constraint at the retrieved-cadence boundary. Predict against a working
join and audition -- the seat is a musical choice, not just a checker pacifier.

## UPDATE 2026-08-23 — a BASS/pedal-seam variant (not just the soprano)

Surfaced again during the #0318 crossing sweep: `invention --home-key C --seed 1002 --subject
prize_Cm_45_45` -- `36.3: physical_leap (bass) -- leap G1 -> C4 = 29 semitones`. Here the seam is on
the LOWER voice: a dominant PEDAL sits on G1 (31) through bars 34-36, then the retrieved final's bass
opens on C4 (60). Same root as the soprano case (the retrieved gesture is octave-seated blind to the
preceding register -- here the pedal's), just the other voice. The register-continuity constraint in
Direction must read BOTH seam voices (the outgoing soprano AND the outgoing bass/pedal), not the
soprano alone. Still ear-gated (the finding's own note); untouched pending operator direction.

## Provenance

Surfaced 2026-08-22 during the Am seed-1004 crash fix (finding 0314 UPDATE (3),
`s/0314b-figure`). PRE-EXISTING and independent of that fix (the grid-stampability skip
changes WHICH grid-clean final is drawn, not how any final is octave-seated); the same seam
leap can occur for any retrieved final whose top line opens far from the running soprano.
One of the ambient `physical_leap` / register faults the running-invention error-drive
(finding 0314 Task 3) will keep meeting until the seat is register-aware.

## UPDATE 2026-08-23 (2) — the seed-1002 bass leap was a DEGENERATE final, not the seating; FIXED at the draw

The UPDATE above attributed `invention C seed 1002`'s `36.3 physical_leap (bass) G1 -> C4 = 29 st`
to register-blind octave-seating. Verified by a debug of the raw drawn gesture: it is actually a
DEGENERATE mined final. Its `hi` and `lo` TAILS are IDENTICAL (`[69,70,69,70]`) -- the two voices
collapse to a UNISON trill at the close (the `parallel_perfect` run C4/C4->B3/B3), and the `lo` line
itself runs from a low pedal UP to that high trill (the 29-st internal leap, which floor-grounding
then exposes). This is not a proper two-voice final; the mining left a handful like it.

FIXED at the DRAW, not the seat: `cadence_retrieval._two_voice_fit` rejects a final whose voices
form a simultaneous-unison run or carry an internal leap wider than the actuator ceiling; the draw
walks past it to the next appropriate + stampable + FIT final (throws if none -- no fallback, L030).
seed 1002 8 -> 4 (the 4 parallel_perfect + the physical_leap cleared); seed 1005 8 -> 2; all other C
seeds byte-identical (their finals were already fit); `tests/cadence_retrieval_test.py` +3 fixtures;
no new throws on the C/G/D sweep. The REPLACEMENT final on seed 1002 carries its own
`unwarranted_chromatic` (F#3 in IV, bar 35) -- a separate retrieved-final-vs-grid mismatch (#0310
class), not this leap.

**#0316's CORE stands and is untouched:** the soprano-seam plummet (the Am/1004 repro, B4->D2) is a
FIT final octave-seated blind to the preceding register. That is the register-aware-seating work;
this fix only removes the degenerate-final subclass that masqueraded as it on seed 1002.

## UPDATE 2026-08-23 (3) — draw filter now also rejects UNWARRANTED-CHROMATIC finals (the replacement's #0310 residual)

UPDATE 2's degenerate-final filter cleared seed 1002's unison/leap final but its REPLACEMENT carried
an `unwarranted_chromatic` (F#3 in the IV slot of C -- a source-figural chromatic that does not resolve
by semitone once stamped against the piece's simpler cadence grid, #0310-class). Extended
`cadence_retrieval._two_voice_fit`: a final is unfit if a voice carries a tone non-diatonic to the
final's OWN key that does NOT resolve by semitone within its line (a minor final's melodic raised 6/7
are kept). seed 1002 4 -> 3 (the chromatic cleared, NO new fault -- the next fit final is fully clean,
unlike the earlier opening-dissonance filter which was a net-zero swap); all other C seeds
byte-identical; no throws across C/G/D/Am/Em/Gm/Dm/Fm; `tests/cadence_retrieval_test.py` +2 fixtures
(one reject: leap-away chromatic; one keep: semitone-resolving figural chromatic); lawcheck clean.
seed 1002's CADENCE is now fully clean; its residual 3 are the modulating episode (finding 0314).

## Resolution (2026-08-24) — seat the TOP line in the top voice's compass, bass floor as the safety

`cadence_gesture_render._octave_shift` no longer anchors the whole gesture's LOWEST note to the bass
floor (which let a gesture whose top opens low seat its soprano down in the bass register). It now
grounds the gesture's TOP line at/above the TOP voice's floor -- the soprano gesture in the soprano
compass -- and raises by whole octaves only if that would sink the bass below its own floor (the
safety, spacing preserved). So the running upper voice hands into the final by a leap bounded by the
top voice's own range, never a keyboard-wide plummet. `render_retrieved` now reads the top voice's
`sounding_low` from the scoring alongside the bass floor.

WHY the compass, not the literal outgoing soprano: the retrieved final is seated in
`driver_pipeline._render_cadences` **before** the body figuration renders (the episode-seam contract),
so the actual outgoing soprano note does not yet exist at seat time -- a true note-level seam-join
would need the PLANNED outgoing register plumbed down or a post-assembly reseat. Grounding to the top
voice's compass removes the plummet with only the scoring, and bounds the join leap by that voice's
range.

Verified: `prelude seed 1` (Bb) `bar 28 physical_leap F5 -> A2 = 32 st` CLEARED (seed 1 now 0 errors);
no other prelude seed changed; inventions C 1000/1002 byte-identical (their finals already sat in the
top compass), Am 1004 fails identically to baseline for the pre-existing #0314 episode-developability
reason (unrelated). EAR-GATED (this finding's own note): the change lifts every retrieved final's
soprano into the soprano compass -- the operator auditions whether the higher, soprano-seated close
sounds right across genres. The Direction's exact note-level seam-join (join the outgoing soprano by
step) remains available as a refinement if the compass seat reads too high on audition.
