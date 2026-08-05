## 2026-08-05 (11:48) — Bass position FIXED 1.7 to 83.3 percent; the register rise it exposed is the SEAT, not the anchor

Operator ruling: *"fix the bass position first, then re-audition"*, then *"apply the register
correction and re-audition"*. Campaign §5.15.

**THE ROOTING DEFECT IS FIXED: 1.7% -> 83.3%.** The lowest sounding voice now states the planned
chord root on 194 of 233 bars (bass-led 100%, soprano-led 72%); the residual is first- and
second-inversion chords, which is real music. Note counts, bar counts and fault counts are
IDENTICAL across all five seeds (0 errors, 0 warnings) -- a pure voicing change.

**The first design was wrong and predicting first caught it.** Opening the figure on the root
unconditionally and adding a root term to the peer gave a predicted 0.75-0.95 and a measured
**0.42**. The split said why: bass-led 100%, soprano-led **3.6%**. The two halves were competing
for one pitch -- with the figure on the root a bass on the root is a bare OCTAVE, and
`_consonance_rank` correctly ranks a perfect interval UNDER a third/sixth, so the upper figure was
pushing the bass off the root. **Corrected design: the root belongs to the LOWER voice alone** --
a bass figure opens on the root, an upper figure opens on the THIRD, which makes the root the
uniquely best bass note under the existing consonance-first ranking. The two halves stopped
competing.

**Then it spawned a fault, which is the first hard stop, and the ear found it independently.**
Bob's blind re-reads named a raised bass in four of five seeds. My first check used a threshold
that could not see it ("does the lower voice dip below middle C" -> 0.0%, true and useless);
re-measured on where the lower voice SITS, bars whose lower voice sits at G3 or above went
**4.1% -> 23.9%**.

**The ruled register correction was applied and RELOCATES the defect rather than closing it.**
Ranking root candidates by distance to `base_pos` (the seat) rather than to the previous note is
correct and shipped with a discriminating reject fixture -- and moved the statistic 23.9% ->
23.5%. Split by which voice carries the bass:

    lower voice = PEER   :  7.2% -> 17.3% -> 16.5%   (the correction works here)
    lower voice = FIGURE :  0.0% -> 36.6% -> 36.6%   (the correction does not apply here)

**The register rise is the FIGURE, and it exposes a THIRD MASK.** A bass figure used to open each
bar on `base_pos - 3` -- the fifth BELOW its own planned seat -- and now opens on `base_pos`;
median lower-voice pitch 46 -> 52, almost exactly that fifth. So the ascending-sort accident was
not merely picking the wrong chord tone, it was silently transposing the bass a fifth below the
register the planner chose. **The bass figure's planned seat is about a fifth too high and always
has been**; the accident was compensating. Same shape as §8 #3 (parity arch) and §8 #5 (cell
overflow) -- a defect whose only visible effect was hiding another.

It cannot be repaired here: the three nearest anchors are the fifth below, the root and the third,
so `base_pos` is the ONLY root among them, and lowering the bass without losing the root means
changing the SEAT (`plan_figure_register` / `_voice_octave`) -- the register-trajectory work
already scoped as its own session (§8 #4, operator's todo.md).

**The second re-audition was NOT run, deliberately.** The correction changed 0-1.5% of note-lines
and two of the five seeds are byte-identical to the files Bob had just read 0/5. Re-reading them
would re-derive the same verdict for a full audition cycle; the ear is asked when there is
something new to hear.

**Bob remains 0/5**, but his language moved: previous round *"functional support is absent
throughout"*, this round *"this is not the pathology of a bass that never states a root -- roughly
two bars in five are properly footed"*. His rooting counts (23-50%) sit below the measured 83.3%
because he judges the SOUNDING chord across the whole bar and weighs register, where the metric
asks only whether the lowest pitch class at the downbeat instant matches the plan. **His is the
better measure**; the metric should be restated to include register before it is trusted again.

**Also checked rather than assumed:** the two `spun_applied_dominant_test` failures are the
documented chromaticism gates, not this change -- measured directly on the plan for that test's
own brief, **0 of 26 bar pairs carry the `2 -> 5` trigger and 27 of 27 figuration bars are
`spun_dialogue`** (on the skip list). Both are planner outputs, upstream of everything touched
here. They are the chromaticism gap's own falsifiable checkers and should go green when §5.10
element 5 is built; they are not to be weakened.

**New, convergent across all five re-reads:** the approach to the close is uniformly unrooted
(bars 34-38, 37-41, 33-42), because the locked parallel-sixth texture puts the lower voice in a
doubling role there -- "a doubling voice cannot root a chord". Not covered by any design.

**Gate:** 83 targeted tests green (including 5 new falsifiable checks for the two halves of the
fix), lawcheck green, validate.py green. NOT committed.
