---
id: 169
slug: episode-voice-exchange-smear-in-hand-overlap
severity: medium
scope: src/episode/episode_planner_register.py, src/episode/render_repetition_lines.py, src/episode/render_repetition_solve.py
rules: [L004, D012]
blocked_by: []
disposition: implemented
---

# Episode voice-exchange smears in the F3-F4 keyboard hand-overlap

Operator ear (2026-07-18, invention C 42): the episodes at bars 16, 21, 25 "still bite" --
the two voices smear (a second/third apart, the lower line popping above the upper) rather
than reading as two clear lines. This is DISTINCT from the entry register-collision fixed on
`s/stretto` (that was the entry octave anchor; this is the episode subsystem).

## Root cause
The engine is a two-hand harpsichord: RH (voice 0) 53-89, LH (voice 1) 29-65. The hands
overlap only in the octave **F3-F4 (53-65)**. The episode does a voice-exchange (the two
voices trade the running figure), and `episode_planner_register._voice_register` pulls both
centres toward the texture middle -- soprano centre down to F4 (65), bass up to F3 (53) -- so
the exchange plays out INSIDE that narrow overlap octave, where the lines are inherently a
second/third apart. `render_repetition_lines._seed_uncross` then tries to pull them apart by a
whole octave but cannot: the bass is already at its physical ceiling (65 = LH `sounding_high`),
so any lift breaches it (`render_repetition_solve` logs "every uncrossing octave shift would
breach the follower tessitura ceiling (65)" / "fell back to leader-aware organum ... residual
verticals left to the checker", D015). At bar 25 the soprano is even placed below its own
episode register floor (A3=57 < 58).

So the smear is intrinsic to a keyboard voice-exchange forced into the F3-F4 overlap; the
register seating (`_voice_register` over-pull) and the LH ceiling compound it. Voice proximity
is not a piece_checker fault, so the piece passes 0 errors while failing the ear.

## Repro
```
compose --genre invention --home-key C --seed 42   # bars 16, 21, 25 (all L2 Episode ranges)
```
9 muddy verticals (upper-lower interval inside the open band (-octave, minor-third)), all in
episode bars 16/21/25; entries are clean after the s/stretto entry fix.

## Resolution path
Redesign the episode voice-exchange so it stays clean in (or out of) the hand-overlap: e.g.
seat the exchange with role-separation (as the entry fix does), or reduce `_voice_register`'s
pull-to-middle so the soprano is not dragged to F4, or exchange in a wider register with clean
voice-leading, or relax the uncross's tessitura bound (prefer a brief excursion over a
sustained crossing -- the operator's ear ranks the smear worse than the #0059/#0066 tradeoff the
current code chose). Ear-gated and iterative; a focused follow-up branch off the banked
`s/stretto` register work.

## Resolution
The consort centre-pull in `episode_planner_register._voice_register` is now gated on DISTINCT
physical bodies. `_compute_register` reads `Scoring.voice_bodies()` and passes
`pull_to_middle=distinct_bodies`, so a two-hand keyboard (both hands share one body) keeps each
hand in its own tessitura and the voice-exchange plays out in cleanly stacked bands; a consort
(distinct bodies) still pulls and is byte-identical. Only the register authority changed -- not
the uncross or the joint-solve back-off originally co-scoped.

Grounded in the corpus (Bach two-part inventions, `gestures/corpus/bach.db`): the two hands sit a
median 18 semitones apart, 77.8% beyond an octave, and NEVER a sustained 2nd/3rd smear (0.67%
within a minor third, all single passing semiquavers).

Verified: `compose --genre invention --home-key C --seed 42` -> the muddy verticals in episode
bars 16/21/25 drop from 10 to 0, with the piece's fault set byte-identical (no new parallels).
(The subject stretto-delay criterion @6f1953a, which landed after this finding was filed, made
seed 42's bar-22 entry an inversion rather than the reported stretto; the episode smear this
finding targets is unchanged and now clean.) Falsifiable test:
`tests/episode_hand_register_test.py`.

Residual (out of scope): at a high-tension episode OPENING seam the two lines can still converge
to a unison for the first beat -- that is the seam anchor to the prior section, not the
voice-exchange smear.
