---
id: 98
slug: subject-span-exceeds-consort-compass-at-octave-grid
severity: low
scope: subject_generator, exordium/exposition, entry/episode register
rules: [D010, A006, R014]
disposition: open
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

## Attempt 2026-06-25 — DEFERRED (held from the parallel drain)

A first build (branch `s/subject-span-fit`) bound the subject's line-span budget
to the tightest scored voice's compass at generation. It cleared the range
faults (seeds 7 and 256: 8 → 0 each) but is **not shippable as built**, for two
reasons, and was held out of the drain:

1. **It regressed the canonical audition piece.** On master `sinfonia_C_42`
   composes with **0 errors**; the re-span dropped it to **4 `parallel_perfect`**
   errors (407 notes, was 412). The tighter line-span *soft* target reshaped even
   subjects that ALREADY fit the compass (seed 42 had 0 range faults to begin
   with), squeezing the consort voices close enough to plane into parallel
   octaves/fifths. Fitting the compass must be **least-intervention**: a subject
   that already fits is left byte-identical, and only a genuinely-too-wide subject
   is re-spanned — and the re-span must not manufacture parallels (prefer the
   answer-octave lever over narrowing the line).
2. **It is slow.** The narrow recorder compass (~7 diatonic steps of budget)
   makes subject generation retry heavily; consort composes for wide seeds ran
   into minutes, not seconds. A fix that fits the compass at this cost needs the
   operator to weigh the generation-time regression, not just the fault count.

So this finding stays **open**. The WIP is preserved on `s/subject-span-fit`
(commit a20cce2 + uncommitted), but it is now behind master and unverified — a
future pass should redo it least-intervention (seed 42 byte-identical; only
out-of-compass seeds re-spanned, via answer-octave where possible; watch
generation time) rather than build on that branch. The right gate is TOTAL
hard-error count on the audition seed, not range alone ([[serenda-bob-quality-gate]]).
