## 2026-08-02 (16:39) — The fifths fabric: #0255 refuted and rewritten, and the harmonic grammar campaign

The operator asked whether #0255 was a dead horse. It was, and the check that killed it found
the real defect one layer up.

WHAT #0255 SAID, AND WHY IT WAS WRONG
It claimed the register gap lives in the figure's ANCHOR -- we tile a cell from the chord root
where Bach re-voices a held chord by step. The second half was never measured, only assumed.
vHarmony, one root per BAR: a root-anchored figure's per-bar register move IS the root motion
folded into an octave, so the root-motion mix PREDICTS the register with no free parameters.
Bach predicted median 2 / mean 2.65 against measured 2.46 / 3.26; ours predicted 5 / 4.41 against
measured 4.06 / 4.45. Both fit. BACH'S FIGURE IS ROOT-ANCHORED TOO -- his register is calm because
his ROOTS are calm. There is no re-voicing gap. #0255 rewritten in place (id kept, slug changed),
with the refuted original preserved at its foot.

THE REAL DEFECT, MEASURED
Bar-to-bar root motion, 49 WTC preludes vs a 36-piece sweep:
  step (1-2 st)   Bach 0.351   ours 0.059
  third (3-4 st)       0.256        0.065
  fifth (5 st)         0.187        0.657
Consecutive circle-of-fifths chains:
  Bach          circle 0.238  longest run  5  mean run  1.39  in-runs>=4: 0.016
  fortspinnung         0.862              13            10.71              0.851
  wtc_prelude          0.713               7             3.26              0.494
  minuet               0.621              10             3.38              0.333
  invention            0.259               3             1.50              0.000
OUR AVERAGE CHAIN IS TWICE BACH'S LONGEST ANYWHERE. A difference of kind, not degree.
And _FIFTHS_CYCLE is DIATONIC -- it never leaves the key, so we are not modulating by fifths,
we are running a sequence in place for thirty bars.

WHAT BACH DOES INSTEAD (barlines split by cadence proximity)
  at a cadence:  fifth 0.251  step 0.210  static 0.213   (371 barlines)
  away from one: fifth 0.176  step 0.377  static 0.145   (1999)
Fifths are 1.43x more likely at a cadence -- PUNCTUATION. Steps are 1.8x more likely away from
one and dominate non-cadential space -- CONNECTIVE TISSUE. And the harmony sits still at arrivals.
He also barely modulates: median 2 cadence-confirmed keys per prelude (home 100%, dominant 38%).
So "modulate more" is the wrong lesson; the variety is inside the key.

A SECOND HYPOTHESIS REFUTED THE SAME DAY
"invention has Bach-like root motion, so its register should be calm" -- measured 4.72/4.46, WORSE
than the fortspinnung path. Cause: invention has 0 figurations and 6 entries, a different generator
whose register comes from the entry planner's octaves. The control was invalid because its
architecture was never checked -- the same error as the anchor claim. Side-effect worth keeping:
invention's register drifts +1.338 st/bar systematically upward (Bach -0.088). Separate defect.

OPERATOR RULING
The figuration genres are reworked from the ground up -- "the first step away from boredom" -- but
not yet: "we don't have enough information to fix what is broken to that extent". The analysis
pipeline and a fresh canonical.db come first.

WHY WAITING IS RIGHT, MEASURED
The campaign needs the three weakest corpus layers. tKeyArea: confidence maxes at 0.4 corpus-wide,
78% at <=0.1 -- it could not answer the modulation question at all. tHarmony.function: 23.7%
"other". tCadence: usable (mean 0.695) but found confident cadences in only 29 of 49 preludes,
per-piece counts 1..45. Only tHarmony.root_pc is sound, and every figure above rests on it.

WHAT LANDED
docs/Tier3_Design/harmonic_grammar_campaign.md -- what we learned, where we are, what to analyse
(a table where every row names the DECISION it unblocks and the GATE that closes it, which is the
guard against the corpus-postmortem failure mode), where to go, the build order, and a falsifiable
check at every step. Queued in workflow/todo.md and indexed in docs/tier_structure.md.

The campaign's own falsification test, deliberately: the register statistic must fall from 4.06
toward 2.46 with NO seat change. If the root motion moves to Bach's distribution and the register
does not follow, the mechanism is wrong and the document says to say so rather than patch it.

NOT BLOCKED: #0256 needs no corpus; the circle-chain-context analysis runs on root_pc today.
NOT MERGED: s/figreg-trajectory stays off master. Its behaviour is symptom-level and belongs
re-measured against the reworked harmony, not merged on the evidence that existed when it was
written.
