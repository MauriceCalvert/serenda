## 2026-08-01 (04:58) — D.modulate detector built; the obvious version was wrong and the oracle agreed with it

Built the missing D.modulate detector (#0231 CLOSED). DETECT now emits EIGHT devices;
device_relations._CORE_DEV had listed it among its eight all along -- the consumer was waiting
for a producer.

Both design decisions settled from the corpus, not taste. 'Sustained' = 2 bars is CONFIRMED:
9,684 of canonical's 25,210 key areas (38.4%) last exactly ONE bar, the commonest length, so a
1-bar threshold would label the passing tonicisation that is the corpus's modal key area. The
frame is the HOME key, never the previous area, because base_recipes gives D.modulate
{op: modulate, step: fifth} against D.close's locus: home -- a DEPARTURE -- and a
previous-area frame would emit it on the return home, which is a resolution.

THE OBVIOUS DETECTOR WAS WRONG AND THE ORACLE WOULD HAVE ENDORSED IT. The symmetric rule scores
HIGHER precision against tKeyArea (0.730 vs 0.691) and labels a plain I-V-V-I as a modulation
to the dominant. It agrees with the oracle because the oracle makes the same mistake --
tKeyArea's profile window drifts onto the dominant in the same V-heavy bars. Trusting that one
number would have shipped it. The discriminating measurement was the single-key-area count:
1 of 46 versus 4 of 46. That is twice in one day a headline metric has argued for the wrong
change.

Six hermetic checks. The positive reject fixture was written and run BEFORE implementing and
failed with 'assert set() == {2, 3}' -- the finding's gap reproduced. The negative fixture
cannot fail against un-built code (a detector emitting nothing passes every negative test), so
it was falsified against a plausible WRONG implementation instead.

Filed #0232 (HIGH): DETECT GUESSES the home key and disagrees with the corpus's anchored one on
17 of 77 movements. Those 17 produce 60% of this detector's output, and precision rises 0.691
-> 0.805 on the 60 that agree. It poisons EVERY device label, since every degree token is
spelled against that tonic -- invisibly, because the labels stay internally consistent. The
corpus already carries the anchored key; DETECT ignores it, which is the class of defect the
InferPitch and decorate_key rulings retired everywhere else.

182 analysis checks pass, lawcheck exit 0, data/grammars byte-identical to HEAD -- no composed
note can have changed.
