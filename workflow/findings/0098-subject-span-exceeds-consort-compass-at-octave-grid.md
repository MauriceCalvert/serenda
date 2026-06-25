---
id: 98
slug: subject-span-exceeds-consort-compass-at-octave-grid
severity: low
scope: subject_generator, exordium/exposition, entry/episode register
rules: [D010, A006, R014]
disposition: implemented
blocked_by: []
---

# A wide subject/answer pokes one semitone past a narrow consort voice at the octave grid

## Origin

Surfaced while draining #0079 (consort voices written below floor). Once
the exposition / entry / episode octave SELECTION was made compass-aware
(every voice anchored to its own scored instrument, minimal-breach octave
chosen), a small residue of range faults survived on the sinfonia consort
that the optimal octave choice cannot remove. They are a different defect
class from #0079's blind octave stacking: not a placement error, a
structural mismatch between the subject's pitch span and the narrow
recorder compass at the 12-semitone octave grid.

## Current behaviour (the defect)

A recorder consort voice clamps to a ~23-semitone compass (alto [65,88],
tenor [60,83], bass [53,76]). The subject generator's line-span soft cost
keeps most subjects inside this, but a wide subject (line span up to ~20
semitones) plus the octave-grid quantisation leaves one boundary note one
semitone outside the compass at EVERY integer-octave placement:

- The octave answer is the subject transposed down exactly 12 semitones.
  The alto floor / tenor floor gap is only 5 semitones, so an octave answer
  that seats the subject in the alto cannot also seat the answer in the
  tenor: the answer's leading tone (a semitone below the tonic, which IS
  the tenor's floor) falls one semitone under. Measured: `sinfonia_C_42`
  bar 4 / bar 27, tenor pitch 59 vs floor 60 (one note each).
- A wide subject (`sinfonia_C_256`, line span 20) leaves a single boundary
  note one semitone past the alto/tenor/bass edge at the only viable
  octave (10 such single-note breaches across the piece).

Every breach is exactly one semitone; the octave anchor already chooses
the minimal-breach placement (the +/-12 alternative breaches more). The
line genuinely does not fit the compass at the octave grid.

## Why #0079's fix cannot reach it

#0079 made the register SELECTION canonical: each voice is anchored to its
own instrument's compass (A006) and the octave with least total breach is
chosen (D010 prevent). That is optimal per-octave. The residue is not a
selectable octave away — it requires either (a) a sub-octave placement the
diatonic octave grid does not offer, or (b) a narrower subject/answer that
the generator did not produce, or (c) an answer octave the exordium recipe
does not currently allow for a consort whose voices sit less than an octave
apart. All three are generator- / recipe-side, not register-selection.

## Repro

`python tools/compose_cli.py briefs/sinfonia_probe.yaml --seed 256 --out
output/x` -> 10 single-semitone breaches from a 20-span subject. `--seed 13`
-> zero (a narrow subject fits).

Reconciled onto #0092 (2026-06-25): the suspension-restore reshuffles which
subject each seed draws, so the per-seed counts shift. On the combined code
`--seed 42` -> 0 (the pre-#0092 tenor leading-tone breach at bars 4/27 is
gone — that seed now draws a subject that fits), while `--seed 7` -> 8
range faults: its voice-0 line spans midi 60..88 = 29 semitones against the
24-semitone alto compass [65, 88], so NO octave shift can seat it (the line
is wider than the instrument, not merely off-grid). #0079's octave choice is
provably least-breach on this line; the residue is the same generator-side
subject-span-vs-compass conflict this finding owns, now surfaced on seed 7
because #0092 changed seed 7's subject. `--seed 13` stays zero.

## Requirement (a sketch, not yet a binding path)

Fit the subject/answer to the SCORED consort compass at generation, not
only at placement: tighten the line-span soft cost to the tightest scored
voice's compass (reaching it through the scoring model, A006), and/or let
the consort exposition choose an answer octave that seats both the subject
and its answer when the voices sit less than an octave apart. Range is a
hard invariant (R014); a subject the forces cannot play should be rejected
or re-spanned at source, never written off the instrument.

## Acceptance

A clean consort compose over several seeds (including a wide-subject seed
such as 256) reports zero range faults from the #0074 gate, with the
keyboard genres byte-identical and the subject's character preserved.

Related: #0079 (the register-selection fix that isolated this), #0081
(three-voice texture; the answer-interval-vs-spacing question is shared),
#0074 (the gate), voice_instrument_model.md sec 5.

## Resolution

Implemented least-intervention (commit `a20cce2` + rework). The subject's span
budget binds to the tightest SCORED voice's compass (A006, D010 prevent, R014),
but ONLY as a fallback — so a subject that already seats is generated exactly
as master does.

### The least-intervention path (why a20cce2's always-clamp was wrong)

The first build clamped the span on every pass, including the soft line-span
*target*. That reshaped subjects that ALREADY fit the compass (seed 42 had 0
range faults to begin with), squeezing the consort voices into parallel
perfects — `sinfonia_C_42` went 0 → 4 `parallel_perfect`. The rework:

1. **Natural pass first, byte-identical to the keyboard for any forces.**
   `generate.generate` runs the unclamped derived-seed loop (`_run_attempts`,
   `clamp_span=False`) and accepts its pair iff it octave-seats in every scored
   voice in the home key (`_pair_seats_in_forces`, using `voice_compasses`).
2. **Fallback re-span only when the natural pair does not seat.** Only then a
   second pass runs with `clamp_span=True`, tightening just the HARD levers —
   the per-voice span cap (`max_span_diatonic`) and the safety-ceiling reject —
   never the soft target. A seating subject (seed 42) never reaches it.
3. The A006 path is unchanged: `brief.forces` → `playability.voice_compasses` /
   `tightest_voice_compass` → `harmony.max_diatonic_span_for_semitones`
   (diatonic-step budget on the realiser's 12-semitone octave grid) → budget.
   `forces is None` (keyboard) never re-spans, so the keyboard corpus is
   byte-identical.

`harmony.line_seats_in_compass` is the exact per-line octave-seat predicate the
fixture (`subject_span_fit_test.py`) and the seat test both use.

### Forces note (combined merge)

This landed together with the sinfonia wind-trio retarget (flute / clarinet /
bassoon, `three_voice_texture.md` TV-3 amended), so the scored consort is no
longer the narrow recorder. `sinfonia_C_42.note` was regenerated from the
combined code (winds forces + least-intervention seating). Per-seed range-fault
counts and the perceptual audition are PENDING the operator ("merge now,
audition after" — [[serenda-bob-quality-gate]]); `subject_span_fit_test.py`
still asserts the always-clamp behaviour and is to be refreshed alongside that
audition.

### Keyboard byte-identity

`forces is None` → natural pass only, never clamped. The four keyboard goldens
(invention/minuet/chaconne/prelude `_C_42`) are byte-identical and the CS model
snapshot is unchanged.
