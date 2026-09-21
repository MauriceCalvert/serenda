## 2026-09-21 (23:54) — f0414: the seam is the rep joint, and the hole is an octave

Bob refused duetto G/1005 blind and named bar 43 (B4 -> A3, -14) as the worst fault, plus four
more uncovered leaps. All five are the joint between two episode REPETITIONS -- four of them
INTERNAL (rep k -> rep k+1), which is the half #0414 had never measured, because
probe_episode_seam_leap.py reads rep 0 only.

Corpus half (tools/probe_sequence_joint_register.py, one statistic on both corpora): consecutive
sequence units OVERLAP in register 91.1% of the time in Bach's duetti and 94.1% in the
inventions, against 80.8% in ours; when disjoint Bach's median hole is 2 semitones and ours is 3
with a max of 18. Bach's register travel happens INSIDE the unit; ours happens at the joint.

Size is not the rule: Bach's sequence joints run to 22 semitones. Two hypotheses tested and both
FAILED -- Bach's big joints are neither octave-exact nor the figure's own repeated gesture. That
independently re-confirms the refusal of a threshold (#0435, #0518).

The root is discrete, not a drift: 25 of 49 large joints would overlap the outgoing unit by >= 2
semitones if the incoming figure moved ONE OCTAVE. The arpeggio's frame is re-sampled per rep and
held, and _pl_for_degree seats the figure's opening ROOT in the octave nearest the FRAME while
_carrier_pls' hard 4-level reach puts the previous rep's close out of range -- so a 4-semitone
frame drift becomes a 12-semitone leap. Aggravated when the REALISER CHANGES mid-episode:
arpeggio <-> exchange joints are disjoint 50-54% against 14-17% for same-realiser joints.

NOTHING BUILT, deliberately. The octave is chosen in counterpoint.arpeggiate, not src/episode/,
and both obvious edits are refused in writing by that module's own docstring (seating on the
previous root ratchets an octave per I-iii-V-I cycle; widening the reach is the knob). The cure
the measurement asks for is a per-episode octave LEDGER per voice, which is register-authority
design with a blast radius of every episode in every genre.
