## 2026-09-23 (10:25) — W6 section 3: a same-key D.sequence panel steps per bar; the renderer's double transposition fixed

W6 section 3 (the D.sequence panel as a sequence) was built and landed ahead of the rest of W6,
because W1's residue (a panel departing on the subject's head) is an ostinato until the panel
steps.

DESIGN CORRECTED BEFORE CODE (spec section 3.1). The spec converted a per-bar corpus step to a
per-statement interval, which is 4x the drift at a quarter-bar statement, and the cap then cut the
sequence at 1 1/4 bars. The corpus unit is the BAR. The new tools/probe_sequence_line_step.py
shows Bach's LINE following the root step per bar: -1 moves -1 in 35 aligned pairs, 18 of them
exact; +1 moves +1; the folded fifth +3 moves +3 or -4, alternating to hold the register.

BUILT.
- planner/sequence_progression.py draws the step from the slice's floor-3 runs, conditioned on the
  drift cap. Its harmony is one unit's model, from the same grammar walk, shifted every unit, so
  the roots follow ONE interval.
- common/episode_transposition.py is the one rep-transposition function, read by the rep frame,
  the cross-rep boundary and the checker's exchange recovery.
- EpisodeSpec.sequence_step is the new field; PairedSkeleton moved to common/domain_skeleton.py
  because domain_plan was at the M008 cap. On a sequence panel the arpeggio roles stay fixed.
  The trace names the step and the roots.

HARD STOP AT THE FIRST COMPOSE: range errors in 5 of 21 duetti. The root was a LATENT BUG in
episode.render_grids_pitch._transpose_voice, which moved the degrees AND the relative pitch
levels, so a transposed rep sounded 2t. It was invisible while every same-key episode had t = 0.
Fixed at source, with a must-reject test.

CENSUS, error-clean of composed pieces (seeds 1, 1000-1019): invention C 18/18 (master 18/18),
duetto G 20/21 (master 19/21; G/1001 cleared), sinfonia C 21/21 (sound barely moved).

BOB, episodes of duetto G/1001 and invention C/1000: REFUSED, weighted on the link episodes. The
stepping panels are the parts he approves ("Competent, the only one that is"; "the one pattern
really moved to new pitches"). Landed as a step. Section 3's own residue, which he named, is next:
the unit echoes itself (a half-bar statement said twice in its bar, "a stammer") and each unit is
realised afresh ("each broken up differently"). A sequence repeats its model as a unit.
