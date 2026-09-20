---
id: 494
slug: suspension-tie-swallows-a-subjects-own-repeated-note
severity: high
disposition: implemented
scope: theory/harmony_realise
rules: [A007, D008]
blocked_by: []
---

<!-- filed as #0491 on s/mid-subject-import, renumbered to #0493, and renumbered again to #0494 on the 2026-09-20 rebase: master took 0492 for the solo_line integration finding and the branch shifted by one (CLAUDE.md: cross-branch id collisions are expected; the integrator renumbers). -->

# The suspension tie identified a suspension by its silhouette, and rewrote 17% of the library

`theory.harmony_realise.tie_suspensions` merged any pair of notes equal in pitch, contiguous, and
whose second attacked on a strong beat. That is the silhouette of a suspension. It is also the
silhouette of **any repeated note**, which is ordinary melodic material.

Its docstring claimed the merge was safe:

> A material with no equal-pitch strong-beat repeat (every non-suspension line) is returned
> unchanged, so the merge is byte-identical off the suspension path.

Measured against the committed library, that is false. Of 2662 rows, **455 (17%) hold a SUBJECT
of exactly that shape**, plus 157 countersubjects (6%). Every piece composed on one of those rows
has been sounding a different subject from the one the library certified -- fewer notes, different
rhythm, no warning. The claim was asserted in prose and never checked.

## Root cause

Not the merge. The merge is a symptom of an intent that is decided and then discarded.

The solver decides a suspension **with full harmonic context** -- consonant against the fixed voice
at the preparation, dissonant where it is held, resolving down by step -- and knows exactly which
indices they are (`susp_indices`, #0037). It then **encodes that decision as a re-articulated
equal-pitch repeat**, which is indistinguishable from a repeated note, and a downstream pass
reconstructs the intent by pattern-matching the shape with no harmonic context at all.

It encodes it that way for a structural reason: **the attack pattern is drawn and pinned before
pitch is solved** (`draw_durations` -> `add_attack_pattern` -> solve). A tie is a *rhythmic* fact --
the absence of an attack -- so by the time pitch is chosen the attack is already committed and
cannot be removed. The solver's only way to signal "I meant a tie" is to put the same pitch either
side of an attack it is not allowed to delete.

That is the deeper shape of it: the architecture solves pitch against a rhythm fixed without
reference to pitch, and a suspension is exactly where the two are inseparable. Pitch is carried
losslessly and guarded (`pair_export._assert_frozen_subject` refuses a solve that bent the
subject); rhythm is reconstructed by heuristic and guarded by nothing.

#0037's own fix sketch, item 4, demanded "unify the preparation definition ... reconcile to one so
the reward and the guard stop disagreeing". What shipped was a translator: the solver still says
*repeat*, the checker still says *tie*, and `tie_suspensions` converts between them at the end.
Three definitions became two and a converter.

## Repro

Import the full 4-bar Scarborough Fair phrase, whose first four notes are D D A A -- "Are you
go-ing", the syllabic repetition that IS the tune -- and compose on it. The library row carries
eight notes; the rendered `.mid` sounds six. Both repeated pairs are tied away.

## Resolution

**The function now tests what a suspension IS, not what one looks like.** It already received every
voice, so it needed no new context and no signature change for the harmonic test: a candidate is
merged only when the re-struck note is DISSONANT against what sounds under it (diatonic interval
class outside `CONSONANT_INTERVAL_CLASSES`, the project's one consonance set) and RESOLVES DOWN BY
STEP. An ordinary repeated note is left alone. An unaccompanied line -- the exposition's opening
statement -- can never tie, because nothing sounds under it.

**Eligibility was separated from the harmonic test.** `voices` now says which voices a caller means
to tie; every note is still read for the dissonance test. The cadence renderer had been passing the
soprano ALONE to keep the old shape test away from its template basses, which "re-strike their
dominant on strong beats by design" -- a workaround that also hid the harmony, so under the
corrected test that soprano could never tie. It now passes the whole texture with
`voices={soprano_voice}`, and the basses survive because they are consonant, which is what the
workaround was trying to achieve.

Verified: the 4-bar Scarborough subject now states all eight of its notes (0 errors, 37 bars); the
1-bar piece recovered 7 notes that were being swallowed elsewhere in its texture. 884 targeted
tests green across every renderer that calls the tie.

`tests/suspension_tie_test.py` carries the contract with an input it must refuse for each half: a
real 7-6 suspension ties; a consonant repeat on the same strong beat does not; a dissonance that
leaps away instead of resolving does not; an unaccompanied line never does; and #0361's ornament
and local-key preservation still hold.

## What this does NOT fix

The reconstruction is now correct, but it is still a reconstruction. The canonical fix is for the
producer to carry the tie -- the solver has `susp_indices` at the moment of decision -- so that
nothing downstream infers anything. That requires the rhythm/pitch ordering to change or the tie to
become a field the representation carries, and it would let this function be deleted rather than
corrected. Left open deliberately; the correctness bug is closed.

Related, and FIXED in the same branch: `theory.metre.is_strong_beat_onset` applied a `% 2`
alternation to the bar's beats, so a 3-beat bar reported beats 1 AND 3 strong -- beat 3 of 3/4 being
the classic weak beat. A bar that does not divide into whole groups now accents its downbeat alone.
That correction exposed a third instance of the same conflation: the gait read the ACCENT to place
its melody's chord tones when it wanted the PULSE a dance treads, so `is_pulse_onset` is now its own
predicate (the gait, the continuo and the arioso accompaniment read it; all three already called the
result `pulses`).
