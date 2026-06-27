---
id: 92
slug: cs-suspension-and-strong-beat-dissonance-unreachable
severity: medium
scope: subject_generator/solver, subject_generator/countersubject, data/cs_weights
rules: [D008]
blocked_by: []
disposition: implemented
---

# Countersubject suspension reification and strong-beat-dissonance price never fire in production

## Repro / evidence

Surfaced while building the model-snapshot proof harness for the
subject_generator decomposition (the §7.1 instrument; see
`tests/cs_solver_model_snapshot_test.py`). Two countersubject-specific blocks
in the "generic" CP-SAT solver are unreachable through any `compose()`:

1. **Suspension reification** (`solver.py` ~:231-279, `susp_active`). Gated on
   `len(fixed_voices) == 1`. But every live countersubject solve passes **two**
   fixed voices — CS1 solves against `[subject, answer]`, CS2 against
   `[subject, cs1]` (`generate.py` ~:423) — so `susp_active` is always `False`.
   `data/.../cs_weights.yaml` nonetheless ships `suspension_chain_bonus` and
   `suspension_individual_bonus` at 60/40, i.e. a configured feature that can
   never activate.
2. **Strong-beat-dissonance price** (`solver.py` ~:815). Requires
   `strong_beat_dissonance_penalty > 0`; the YAML ships it at 0, so it is inert
   even when `fixed_voices` is non-empty.

The model-snapshot harness is the only thing that exercises either block, and
only by driving `solve_pitch_sequence` directly with a crafted single-fixed-
voice context (asserting `susp_rep_`/`sbd_` vars appear) — confirming the
blocks WORK but are never reached by the real pipeline.

## Why it matters

This is a silent feature inertness, not a crash: the countersubject is
generated without the suspension/strong-beat-dissonance refinement those
weights were meant to apply. Either (a) a latent regression — the gate
condition `len(fixed_voices)==1` no longer matches how CS solves are invoked
(they grew a second fixed voice) and suspensions SHOULD fire, or (b) intended —
suspensions are handled elsewhere now and the weights + block are dead code to
remove.

## Bob's ruling (2026-06-24): RESTORE — it is a regression, not dead code

Evidence (golden `invention_C_7.note`, both voices): once the lower voice
enters (bar 4), every strong beat lands consonant against the subject — 5ths,
6ths, 3rds, octaves — with dissonance confined to weak-beat stepwise passing
tones; the final cadence (bar 32) approaches a bare octave with **no 4-3
suspension**. HIGH confidence there are no suspensions (it is in the file);
MEDIUM confidence (imagined sound, operator's ear is the final court) that the
absence is audibly deficient rather than merely plain.

Verdict: the suspension is the expressive engine of two-part Baroque
counterpoint — the held note that turns consonance into dissonance on the beat
and leans down to resolve. A countersubject with zero suspensions, and a
cadence with no 4-3, is species-one competence: correct verticals, no pull.
The gate corroborates a regression, not a choice — the reification fires for
one fixed voice, the CS solve grew a second, the feature fell silent; the
strong-beat-dissonance penalty at 0 is the matching tell (with suspensions off
the solver just forces downbeat consonance).

Concrete harm of REMOVE: it welds the ceiling shut — every invention and fugue
countersubject this engine writes stays competent-and-polite forever, incapable
of the one gesture that makes two voices sound like Bach rather than a
part-writing exercise. A permanent cap on the whole two-voice idiom.

## Resolution path (build task — output-changing, NOT byte-identity-gated)

Restoration is not a gate flip: a suspension needs a real preparation and a
real step-down resolution, or it is a clash worse than a clean downbeat.
Required work:
1. Generalise the suspension reification to the two-fixed-voice CS solve —
   suspend against the **subject** voice (not whichever happens to be
   `fixed_voices[0]`).
2. Lift `strong_beat_dissonance_penalty` off 0 so unprepared downbeat
   dissonance is discouraged while the prepared suspension is licensed.
3. This DELIBERATELY changes the `.note` — it cannot be byte-identity-gated;
   it ships behind operator audition (Bob → operator ear) per the acceptance
   discipline.

Implication for the decomposition (Wave 4 contributor protocol): the
suspension and strong-beat-dissonance blocks are LIVE features destined to
fire — keep them as countersubject-owned contributors; do NOT delete them as
"dead". The restoration above is a separate, post-decomposition build that the
operator hears.

## Relation to the decomposition

These are exactly the order-fragile blocks §2 of
`docs/Tier3_Design/subject_generator_decomposition.md` proposed moving to
countersubject-owned contributors. Their production-deadness means moving them
is byte-safe against the `.note` guard (they do not affect live output) — but
it also means the contributor refactor must NOT silently bless the deadness:
resolve this finding first (fire-or-remove), so the refactor moves a live
feature or deletes a dead one, not "preserves" an accident.

## Resolution

Implemented on branch `drain-0092-cs-suspension` (output-changing, ear-gated
per Bob's RESTORE ruling). The fix is the full gesture, not a gate flip.

**1. Suspension reification generalised to the live two-fixed-voice CS solve**
(`src/subject_generator/cs_contributions.py`, `_SuspensionReification`). The
gate moved from `len(fixed_voices) == 1` to `len(fixed_voices) >= 1`. The
suspension now leans against the SUBJECT (`fixed_voices[0]`, always the subject
in every live solve: subject+answer for CS1, subject+cs1 for CS2). The
prep/dissonance/resolution windows are computed against the subject as before.
For every OTHER fixed voice (the answer, or cs1) the RESOLUTION is required
consonant -- but consonance against the other voice is NOT demanded at the
suspension onset. Where the other voice doubles the subject's degree (subject
and answer in unison/octaves at an entry, including the cadence tonic) the held
dissonance is the same suspension against both voices, licensed because it
resolves down by step to a consonance against every voice. Demanding
susp-onset consonance against the doubled voice empties the cadence (proven:
forcing any suspension was infeasible across all 16 live CS contexts of
invention seed 7 with that stricter rule).

**2. `strong_beat_dissonance_penalty` lifted off 0** (`data/rules/cs_weights.yaml`,
0 -> 25). The SBD block exempts the note that resolves down by step (a
suspension), so the prepared, resolving suspension is licensed while the bare
unprepared downbeat clash is discouraged. 25 sits below the suspension bonuses
(60/40) so the solve prefers a real suspension to a clean downbeat, and a clean
downbeat to an unprepared clash.

**3. Selection-time suspension reward** (`src/subject_generator/countersubject.py`,
`_count_suspensions` + `SUSPENSION_SELECTION_BONUS = 25`). The CP-SAT objective
biases each INDIVIDUAL solve toward a suspension for its own rhythm, but the
cross-rhythm selection scored by `variety - harsh` discarded suspension-carrying
candidates (a held repeat costs a variety point). Without this, the reification
fired (124/124 solves reached it) but NO suspension survived selection
(0/124 in the kept CS). The selection now rewards each true (step-down-resolving)
suspension so a leaning CS wins over a species-one one, while still yielding to
the harsh-contact penalty.

**Deliberate `.note` change.** The subject path passes all-zero
`CounterpointWeights`, so subjects and the CS-less genres (minuet, chaconne,
prelude) stay byte-identical; only the 9 CS-bearing goldens changed
(invention/fugue/full/sinfonia). Goldens regenerated under
`SERENDA_REGEN_GOLDENS=1`. Model-snapshot golden regenerated with a new
`cs_two_voice_suspension` case pinning the production two-fixed-voice
suspension constraints; the always-on #0094 gate is green.

**Falsifiable proof** (`tests/cs_suspension_two_voice_test.py`): a real
two-fixed-voice solve emits `susp_rep_`/`susp_cons_` (absent when the bonuses
are 0); the engraved invention seed-7 and fugue countersubjects each carry a
prepared+resolved suspension (held dissonant, stepping down to consonance), the
fugue's landing in the cadence region (a bass 2-3 -- the inverted voicing of
Bob's named 4-3, the subject being the fixed upper voice); and a fixture that
re-solves with the bonuses forced to 0 asserts NO suspension survives (fails if
the feature is ever turned back off).

**Bob's verdict (perceptual, gate render):** the countersubject now leans. In
the invention the lower voice's entry at bar 5 holds a tight second across the
downbeat and sags down to settle -- the lean that was missing. The fugue sings
it through bars 6-15: held dissonances on strong beats, grinding then stepping
down, including into the cadence at bar 11. Correct-and-polite is gone.
