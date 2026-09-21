## 2026-09-21 (21:26) — Support rotation: the woven inner voice is a line, not a held chord (#0411)

#0411's owed item 1 is built: the weave's support role no longer belongs to one voice.

ROOT (already traced in the finding, not re-derived): `march_candidates` hard-coded `dwell_voice =
n - 2` for every copy of every episode of every woven piece, and `data/mined/sinfonias/
weave_grammar.yaml` -- which holds Bach's own answer -- was read by no module in `src/`.

BUILT
- `src/weave/weave_support.py` (new): the reader for `weave.support_role_identity` (treble 30.1 /
  inner 47.5 / bass 22.4 over the 15 Sinfonias) plus `support_order`, the preference order a copy
  offers the support role in, apportioned by the copy's own half-bar position with a
  highest-averages sequence. Deterministic (L025), interleaving, and within 1 percentage point of
  the mined shares over 400 postures.
- `weave_dwell.dwell_lane` gains a `side` (`support_side`): the same law read from the supporting
  voice's own register position -- BETWEEN the pair (default, #0410's measured case), ABOVE it for
  a treble support, BELOW it for a bass one. Every existing caller keeps "between".
- `src/weave/weave_march.py` (new): the copy realisation `copy_notes`, shared by `episode_notes`
  (roles GIVEN -- the tables' and demonstrations' path, unchanged) and `march_notes` (roles
  ROTATED -- the compose path). Split out of `weave_episode`, which is the episode TABLE and stood
  at 83 statements against the M008 cap of 80 once the rotation was in it.

MEASURED (tools/probe_weave_support.py, new; 3 sinfonias, body bars, all 0 errors)
Support identity treble/inner/bass, against Bach's 30.1 / 47.5 / 22.4:
  C/1002   2.0 / 85.7 / 12.2  ->  30.8 / 44.2 / 25.0
  C/1000   0.0 / 89.1 / 10.9  ->  29.2 / 31.2 / 39.6
  Am/1002  0.0 / 80.8 / 19.2  ->  18.4 / 40.8 / 40.8
Inner onsets per bar, against his 6.2: 3.70 -> 6.10, 3.90 -> 6.55, 3.40 -> 5.47. The outer voices
came down toward his too (C/1002 treble 8.27 -> 7.10 against 7.5, bass 7.70 -> 7.23 against 6.8).
Support tenure now spreads across all three voices (C/1002 runs 1/43/2 -> 14/23/10) at Bach's own
median of 1.0 beat.

A CORPUS MEASUREMENT KILLED THE OTHER HALF OF THE OWED ITEM, and that is the win. The item also
asked to "give the remainder to rest_grammar". `weave.voices_sounding_at_attack` is Bach 1: 2.8,
2: 25.7, 3: 71.5; ours is 3.6 / 25.8 / 70.6 on C/1002 AFTER (72.7 before), 75.5 and 78.2 on the
others. Our silence rate already IS his -- `weave_rest_pass` has been grading it all along -- so
resting the support would move a number that is already Bach's, away from Bach. The finding's
"inner-voice rests in the body: 0" row was measured on a branch, not on master, where the same
seed reads 19. Negative result written into the finding so it is not re-proposed.

BOB: NOT FIT, and his binding fault has moved OFF the inner voice. "There is no middle voice ...
a hand holding down chords" is gone from his read; register separation PASSES, role stability
PASSES, recessive prominence MOSTLY PASSES, and he credits the middle voice with a real climb at
bars 14-17 that "briefly out-sings a lead that has stopped trying". His one binding fault is now
"the subject is stated three times in bars 1-3 and then never developed -- repeated literally at
bars 4, 8, 25 and 28, absent from 13-24" -- items 3 and 4 of the finding's owed list, not this
change's. So #0411 stays OPEN; the refusal is fault-scoped to work this change did not claim.

CHAZ: the literal repeats are the disjoint novelty namespaces already recorded (`("exp", k, ...)`
vs `("stmt", level, order, ...)`); the subject's absence from episodes is by construction, since an
episode marches half-bar CELLS. The rotation reaches episode marches only -- the exposition, the
entries and the stretto still fix their roles, which is why every entry bar pulls the shares back
toward the inner voice.

GATES: targeted pytest green (78, the weave set); lawcheck exit 0 on all ten changed .py paths,
given explicitly; validate.py 489 findings valid. Composed three sinfonias, no dance.
`tests/solo_line_weave_test.py` has 2 reds -- `composition_model/solo_line*`, untouched by this
change and the known #0492 solo-line reds.

NOT COMMITTED: the 2026-07-03 ruling. Branch `s/f0411-inner` off master `0e83e67c`, working tree
ready for the operator's approval.
