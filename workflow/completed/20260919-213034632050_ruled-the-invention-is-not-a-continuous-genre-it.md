## 2026-09-19 (21:30) — RULED: the invention is not a continuous genre -- it wants an arrival that thins, not one that halts

The D017 question blind Bob forced in S2b, put to the ear and answered.

AUDITION: invention C/1000 (2-bar subject) composed with `continuous_flow: false` -- the only
change -- so the interior key arrivals were allowed a cadence. It landed two, bar 20 (G) and bar 27
(Dm), both 1-bar `comma` gestures at strength 3; a third at bar 12 was demoted by the budget. 37
bars, 0 errors. Rendered on the English harpsichord, Werckmeister III, A4=415, temperament VERIFIED
(3.28 cents RMS vs the declared temperament against 4.89 vs equal, hypotheses 4.15 apart). Delivered
to d:\downloads\serenda\invention_joints\.

RULING (operator, by ear): **"Yes, but lighter than this. The arrival is right but a bar of 4
attacks is too much of a stop. Keep them and make the gesture thinner -- the motor should THIN, not
HALT."**

So: **the invention is NOT a continuous genre.** Bob's loudest fault is upheld -- the piece needs
joints. What it must not have is the joint this engine can currently build.

ROOT CAUSE, and it is not subtle. At bar 20 both voices take the SAME two minims in lockstep:
F#5/D4 then G5/G3, four notes in the bar, against 18 in the bar before and 22 in the bar after. An
interior slot builds `sop_raw` AND `bass_raw` from the drawn template, so the template replaces
both lines for its span and a two-voice homophonic block lands inside a two-voice polyphonic
texture. D017 has always required an interior cadence to be "light: barely audible and not breaking
the flow"; **the implementation has never honoured that clause**, and `continuous_flow: true` on the
imitative genres has been a workaround for the breach rather than a claim about the genre. The
2026-07-12 "anvil" fix shortened the final-weight stamp to a 1-bar comma -- which made the halt
briefer without making it lighter, because the halt IS the two-voice lockstep, not its length.
D017 itself is unchanged and needs no ruling.

The corpus backs the ear on both halves. `data/mined/inventions/interior_cadence.yaml`: a lower-bound
mean of 1.13 interior cadences per invention movement, max 3, overwhelmingly PAC, usually at the
`middle` station -- with the mine's own caveat that the degree-arrival detector under-fires on
ELIDED cadences, "about zero in the two-part inventions despite their known midpoint cadence". So
"none" was never what the corpus said. And the thinning device the ruling asks for is already
measured: `episode_material.yaml` -- **18 of 89 invention episodes (20%) HOLD one voice while the
other attacks**, held_beat_share 0.068, with the bass's direction under a held voice recorded as
held_bass_steps. One voice holds, the other keeps running. That is Bach's, and it is committed.

#0490 filed and owns the build: the interior arrival CARRIED by the running surface instead of
stamped over it -- the cadential harmony arrives, one voice takes the long note, the other keeps its
figuration, and the attack rate roughly halves rather than falling by four fifths. Measure Bach's
own attack-rate ratio across an interior cadence bar first; that is the number the fix is held to.
`confirm_key_seams: true` (the elided applied-dominant pivot carried by the running figure) is the
half that already exists and marks nothing rhythmically, which is exactly why Bob heard the piece as
never breathing. **`continuous_flow` comes off the invention only after #0490 lands** -- flipping it
first is what produced this audition, and the ear has judged that result.

`data/genres/invention.yaml` now carries the ruling beside the flag, since its comment stated the
superseded reason. The campaign doc carries it under W1's outcome.

Nothing committed. The audition brief is `output/s2b_briefs/inv_C_2bar_joints.yaml` (output/ is
untracked); no engine behaviour changed for this audition.
