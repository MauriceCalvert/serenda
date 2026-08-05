## 2026-08-05 (13:57) — Campaign 2: four refutations, A3 measured but not adopted

Campaign session 2 (branch s/harmplan2 off master @6c7bbc12). Measurement only -- NO code changed;
the engine is byte-identical to master. Campaign doc gains sections 5.16-5.21 (612 lines).

Four measurement studies were run, each as two independent blind readings plus an adversarial pass.
THREE OF THE FOUR ADVERSARIES HIT THE SESSION USAGE LIMIT AND NEVER RAN (A3, harmonic-plan
parameters, the two-voice cadence). Only the register study completed its third pass. Everything
those three produced is recorded as measured-not-adopted.

WHAT LANDED

5.16 -- the engine baseline re-taken on 12 fresh seeds. Four recorded numbers reproduce exactly
(bar-to-bar motion, the 36.6% bass-led figure share, 83.3% rooting). Four move:
 * the recorded engine chromaticism (1.53%) was measured on the HOME-KEY predicate 5.12 refuted;
   on P2ma it is 0.09% and the gap is ~80x, not 4.9x;
 * the 83.3% rooting metric restated to include register reads 25.0% -- inside Bob's own 23-50%;
 * all five audition seeds drew the same final template, and cadenza_finale (the only one that
   sounds degree 7) was never drawn;
 * element 1 has an unnamed entry condition -- the drawn cell IS the whole bar, so a within-bar
   slot renders its first half twice. Four routes costed, none free.

5.17 -- 5.15's bass diagnosis is REFUTED (two readings + adversary, 11,133 bars). Bach's two-voice
lower voice sits at 53-54 with 43.2% of bars at G3+; ours at 51 with 23.7%. FIGURATION_LOWER_TARGET
_MIDI = 52 is CORRECT for a figure that spans its root, which ours does. The residual is the cell's
7-semitone down-reach against Bach's 4.5. The adversary also killed the readings' own "real key
effect" (p = 0.683 once collection is controlled) and "the bass sits higher when busy" (p = 0.279).

5.18 -- the repetition defect has an exact shape. Our RATE is already Bach's (6.2% of same-chord
pairs vs 5.9-8.2%) but 0.0% at adjacency against his 17-24%, and 100% of 85 identical pairs share
(root, led role, bar mod 4). The bar is a pure function of three inputs.

5.19 -- the harmonic plan's build parameters, two readings: events per NOTATED BEAT is the
parametrisation (between-metre CV 0.07-0.12 vs 0.25-0.40 per bar); the seating table per metre;
the barline move at +5 = 0.41 against 0.25 within-bar, z = +55.8. 12/8 REFUSED by both readings.

5.20 -- element 6's premise does not survive, but the two readings DISAGREE on the leading-tone
rate (49-56% vs 72-91%) because they chose different windows. Both agree the UPPER voice carries
it and that mode is irrelevant. The voice-count gate is refuted on either reading. The real defect
is one interval: Bach's melody sits a dissonant FOURTH over the dominant bass (35.7%) where ours is
a bare octave (his 6.5%), and no shipped template ever puts degree 1 over the dominant.

5.21 -- row A3 re-run. Two readings agree BIT-FOR-BIT. The reconciliation is computed, not
asserted: 0.4223 x (1 - 0.5764) = 0.1789 -> mean +5 run 2.22, exactly Bach's measured chain. The
engine effect is predicted by a faithful re-implementation of the walker. NOT ADOPTED -- the
adversarial pass never ran, and the standard is explicit.

ONE RESULT WORTH CARRYING: with the re-measured A3 constants and _closing_a_loop relaxed, the
walker reproduces Bach's marginal to within 0.010 on every class. The loop guard is the only thing
between the fabric and the corpus, and it exists solely because the bar is a function of its root.
A3's prolongation, the literal-repeat guard, the verbatim duplication and A8's missing bar model
are ONE dependency chain.

CORPUS HAZARDS FOUND: tHarmony is withheld at the final note in 71.1% of movements; vMovement.key
is a key SIGNATURE (19.5% of final basses read "degree 6"); a tMovementMetre row at or before
origin_tick OVERRIDES the head metre (needed for a 100% bar calibration); tActuator.ordinal is
strongly ANTI-correlated with register (the highest ordinal is the lowest voice in 94.6% of
two-actuator movements).
