---
id: 389
slug: gait-bass-ranked-beat-by-beat-not-as-a-line
severity: low
disposition: wontfix
scope: gait.gait_bass
rules: [D013]
blocked_by: []
---

## Problem

The periodic dances' gait bass chooses among the legal chord tones on each strong beat by a per-beat
preference: root first, then nearest the previous bass, then an imperfect interval
(`gait.gait_bass._gait_bass_candidates`). Nothing weighs the line as a whole: no leap size and no
register. #0362 made the search complete, so a legal line is always found when one exists. The line it
finds is still the first by that per-beat ranking, and the ranking produces these audible habits:

- the same pitch re-struck on beats 1 and 3 of almost every bar (a minim bass hammering one note);
- a bass that sinks to the bottom of the compass and then has to leap back. Bourrée C/2003 bars 15-16,
  after #0362, goes G1 (a whole bar), then C3, then E2 into the close: an 11th up, then down again.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre bourree --home-key C --seed 2003 --out <dir>
```

Read bars 13-16 of the bass in `<dir>\bourree_C_2003.note`. The beats-1-and-3 re-strike is on nearly
every seed in 2000-2029.

## Fix sketch

A line cost over each span's bass: leap size, register drift away from the bass's corpus band, and
repeated attacks on one pitch. It would choose among the complete legal lines that `_gait_bass_line`
already enumerates, not add a knob. Ground the weights in the Bach bourrée corpus (read `data/mined`
first). The #0362 session measured 14 two-voice Bach bourrées: bass median MIDI 53, 1.6% of notes below
C2; the seed baseline is median 48, 1.7%. So pooled register already matches, and the defect is in the
line's shape, not its average height.

## Measured (2026-09-16, worktree `output\f0389_measure\measure_gait_bass.py` + `gait_bass.out`)

Bach: the 14 two-actuator `bourree` movements, 10 measurable (BWV 806/807's four carry NULL bar/beat with
`metre_authority='none'`, so they have no barring to sample). Baseline: seeds 2000-2029, all composing. Both lines
sampled at exactly the offsets `_strong_beat_offsets` gives for the movement's metre (Bach 906 slots / 896 pairs,
baseline 1052 / 1022).

| | Bach | baseline |
|---|---|---|
| repeat (0 st) | 15.0% | **36.6%** |
| step / third / fourth-fifth | 16.5 / 20.8 / 25.7% | 15.9 / 18.3 / 20.9% |
| sixth or more | **22.1%** | 8.2% |
| mean, median absolute interval | 5.53, 4.0 st | 3.11, 2.0 st |
| re-strike WITHIN a bar | 24.6% | **65.0%** |
| re-strike across a bar line | 9.9% | 8.2% |
| slots inside a run of 2+ | 24.1% | **64.9%** |
| line median / p10 / p90 | 54.5 / 45.8 / 62.0 | 50.9 / 44.7 / 56.4 |
| slots > an octave below the line's own median | 4.7% | 1.9% |
| descents of 7+ st, answered by a 5+ ascent | 19.0% of pairs, 35.9% | 11.3%, 11.3% |

**The fix sketch above is refuted by this.** It proposed penalising leap size and register drift. The generated bass
does not leap too much or drift: its register already matches (#0362 said so and this confirms it, medians 50.9 vs
54.5, and it dips below its own median LESS often), and it leaps far too LITTLE (a sixth or more 8.2% against 22.1%,
mean interval 3.11 st against 5.53). Penalising leaps and drift would move it further from Bach. The "sink then leap
back" shape is not a population trait either -- the baseline answers only 11.3% of its big descents, against Bach's
35.9% -- so bourree C/2003 bars 15-16 is a local event, not the statistic.

**The one defect the corpus supports is the re-strike:** within a bar the generated bass repeats its beat-1 pitch on
beat 3 in 65.0% of bars against Bach's 24.6%, and 64.9% of its slots sit inside a run against 24.1%. Its cause is in
the per-beat ranking: with `harmonic_rhythm: bar` both strong-beat slots of a 4/4 dance sit under one chord, and
"root first, then nearest the previous bass" picks the same root twice. Bach re-strikes rarely and then commits (his
longest run is 10 slots, the baseline's 4).

**Also measured, and out of scope here (inference, flagged):** 20.1% of Bach's strong-beat bass slots are DISSONANT
over the bass and 1.8% cross or unison the outer voices. `_gait_bass_candidates` admits only consonant chord tones
strictly below the melody, so about a fifth of Bach's slots lie outside the candidate set however the line is ranked.
No ranking change can reach them; that is a separate question about the legality, not about this finding.

## Design (2026-09-16), and its predictions

Keep every legality and keep `_gait_bass_line`'s complete-lookahead search. Change one thing in the per-beat
PREFERENCE: a candidate equal to the previous slot's pitch sorts after every candidate that is not, so a re-strike is
taken only when nothing else completes a legal line. No new constraint, no knob, no weight: the line is still chosen
among the complete legal lines, and a span with no alternative still gets its bass.

**Correction to this design's first wording, made before the run.** It said the re-strike sorts "last, after root,
nearness and imperfection". That would be INERT: a re-strike is at distance 0 from the previous bass, so it wins the
nearness key before any later demotion is read. The repeat flag has to be the FIRST key in the sort -- ahead of the
root preference, which is exactly what picks the same root twice under a bar-long chord.

The change is visible in one existing fixture, so its new value is predicted here rather than read off the run:
`check_gait_bass_line_is_the_one_beat_choice_whenever_that_completes` pins the per-beat chain `[G1, C2, C2]`. At its
third beat (melody E5, previous bass C2, C major, compass [29, 65]) the legal set is G1, C2, G2, C3, G3, C4 -- the
E positions are refused as ascending parallel octaves under the melody's rise. With the repeat demoted, the first
root that is not the previous pitch is C3, so the chain must become `[G1, C2, C3]` and the line must still equal it
(the #0362 blast-radius contract survives; only the preference it reflects has changed). The other two line fixtures
must be untouched.

Predictions, over seeds 2000-2029 measured the same way:
- P1 re-strike within a bar falls to 40% or below (Bach 24.6%); slots inside a run fall to 40% or below.
- P2 the mean absolute slot-to-slot interval rises to 4.0 st or more (Bach 5.53), and a sixth or more to 12% or more
  (Bach 22.1%) -- both as a CONSEQUENCE of removing the re-strike, not by rewarding leaps.
- P3 the line median stays within 2 semitones of 50.9 and slots more than an octave below the median stay under 5%.
- P4 every seed still composes, and no seed gains a checker error.
- P5 seeds whose bass never re-strikes within a bar are byte-identical.
- P6 the re-strike ACROSS a bar line, which already matches (8.2% against Bach's 9.9%), stays at or above 3%. The
  demotion cannot tell the two apart -- `GaitBassBeat` carries an onset, not a bar -- so it falls on both. If this
  misses, the rule is too blunt as written and the bar must enter the beat, which is a HARD STOP, not a tuning.

**Built, and the fixture prediction confirmed (2026-09-16).** The change is one sort key in
`gait_bass._gait_bass_candidates`: `1 if t[1] == prev_bass_midi else 0` ahead of the root preference. Targeted run,
`tests/gait_test.py`: 20 passed, exit 0. The fixture predicted above did become `[G1, C2, C3]`, and the line still
equals the per-beat chain, so the #0362 blast-radius contract survives the new preference. A new must-reject test
(`check_gait_bass_prefers_any_legal_pitch_over_re_striking_the_previous`) pins all three halves of the rule: the
previous pitch is no longer first, it is still LEGAL, and it ranks last.

## REFUTED (2026-09-16): the demotion trades the re-strike for an octave hop

Re-measured exactly as before -- same script, same corpus read, same strong-beat offsets -- over 30 fresh composes
of seeds 2000-2029 (`measure_gait_bass.py after`, `gait_bass_after.out`; the script now takes the population's
subdirectory, and note that its second column is still HEADED "BASELINE" while holding the after-set).

| | Bach | before | after |
|---|---|---|---|
| repeat (0 st) | 15.0% | 36.6% | **0.0%** |
| re-strike WITHIN a bar | 24.6% | 65.0% | **0.0%** |
| re-strike ACROSS a bar line | 9.9% | 8.2% | **0.0%** |
| slots inside a run of 2+ | 24.1% | 64.9% | **0.0%** |
| sixth or more | 22.1% | 8.2% | **45.0%** |
| mean, median absolute interval | 5.53, 4.0 | 3.11, 2.0 | **7.77, 6.0** |
| pairs at exactly -12 / +12 st | 4.5 / 4.4% | -- | **22.8 / 12.8%** |
| line median / p10 / p90 | 54.5 / 45.8 / 62.0 | 50.9 / 44.7 / 56.4 | **44.6 / 34.2 / 53.6** |
| largest single leap (mean over lines) | 16.3 st | -- | **25.4 st** |
| parallel perfects between consecutive slots | 1.1% | -- | **3.3%** |
| descents of 7+ st, answered by a 5+ ascent | 19.0%, 35.9% | 11.3%, 11.3% | 29.3%, 50.2% |

- **P1 met, and overshot to zero.** Both figures went to 0.0%, not "40% or below": the bass now NEVER repeats a
  pitch, where Bach repeats on 15.0% of pairs.
- **P2 met numerically and is not a success.** The prediction asked for 4.0 st and 12%; the result is 7.77 st and
  45.0%, past Bach in the same stride that left him behind on the other side. P2 was written as a floor with no
  ceiling, which is a defect in the prediction: a one-sided bound cannot detect an overshoot.
- **P3 FAILED.** The line median fell to 44.6, 6.3 semitones below the 50.9 it was to stay within 2 of, and p10 fell
  10.5. (Its second half held: slots more than an octave below the line's own median are 4.9%, under the 5% asked.)
- **P4 held.** All 30 seeds composed, and seeds 2005 and 2013 carry one checker error each in the after-set -- the
  same one error at the same two seeds in the before-set's logs. No seed gained one.
- **P5 is VACUOUS, not held.** Every one of the 30 before-seeds re-strikes (per-line rep% 29.4 to 41.2, no zero), so
  the set of seeds the prediction quantified over is EMPTY, and 0 of 30 `.note` files are byte-identical. The
  prediction could not have failed, which means it tested nothing.
- **P6 FAILED**, exactly where it said it would. The across-bar re-strike went 8.2% -> 0.0% against Bach's 9.9%. It
  was the one re-strike figure that already MATCHED, and the rule destroyed it because `GaitBassBeat` carries an
  onset, not a bar.

**Diagnosis -- one root, two faces.** The key compares PITCH, and `_gait_bass_candidates` enumerates the same chord
tone at every octave (`for oc in range(-3, 3)`). So the cheapest way to satisfy "not the previous pitch" is the same
note an octave away: pairs at exactly -12 or +12 semitones are now 35.6% of all motion, against Bach's 8.9%. The
bass did not stop hammering one note; it hammers it in alternating octaves, which is the same defect wearing a
disguise, and it is worse to listen to than the re-strike was -- the mean leap nearly doubled, the largest leap ran
to 25.4 st, and parallel perfects tripled to 3.3%. The register collapse is the same fact: the octave that satisfies
the rule is as often the lower one, so the line sinks 6.3 semitones. The second face is P6's: an unconditional
demotion cannot distinguish the re-strike Bach avoids (within a bar, 24.6%) from the one he uses (across a bar line,
9.9%).

**DO NOT RE-PROPOSE:** an unconditional last-place sort on the previous bass PITCH. It is refuted here, by
measurement, on the population the finding is about.

**What a next design must address, on paper, before any code.** (1) The unit is the re-articulation of the same
pitch CLASS at the same harmonic position inside a bar -- an octave displacement is not an escape from it and must
be ranked no better than the re-strike it replaces. (2) The bar must be visible to whatever expresses the
preference, or Bach's across-bar re-strike dies again. (3) Bach re-strikes on 15.0% of pairs and commits when he
does (his longest run is 10 slots); a rule that drives any of these to 0.0% is wrong however good its intent. (4)
Every prediction must be TWO-SIDED -- a floor and a ceiling -- and must cover register and the octave-jump share,
not only the re-strike rate; three of this round's six predictions were unfalsifiable or one-sided, which is why a
refuted design still "met" P1 and P2.

The change is reverted, not committed. Its exact diff is kept at `output\f0389_measure\refuted_restrike_demotion.patch`.

## Why its own session

It changes the bass of pieces that compose today, so it needs a prediction and a verdict. The operator
finds dances too simple to judge by a blind A/B (2026-09-15, the #0361 A/B). Verify with a corpus
measurement of the realised bass lines (leap distribution, re-strike rate) against Bach's, not with an
A/B on bourrées.

Related, not this finding: the gait seam rules forbid a perfect interval or a fourth at a span's last weak
attack over a held bass. Bach's bourrées use a perfect interval there 38.8% of the time and a fourth 10.2%.
The rule stands in for a parallel check against the cadence that follows. Also measured in the #0362
session.

## Design 2 (2026-09-21): the ROOT belongs to the BAR, not to every slot

The 2026-09-16 design is on the DO-NOT-RE-PROPOSE list and this is not it. That one demoted
the previous PITCH, unconditionally, at every slot. This one changes WHICH SLOT prefers the
root, and touches no pitch at all.

**The root cause, restated from this finding's own diagnosis.** Under `harmonic_rhythm: bar`
both strong slots of a bar sit under ONE chord, and "prefer the root" fires at BOTH of them.
The root preference is correct once per bar -- the bar's first strong slot is what STATES
the harmony -- and wrong the second time, where it re-articulates a harmony already stated.

**The rule.** The chord ROOT is preferred at the BAR's FIRST strong slot. At the bar's later
strong slots the bass prefers an INVERSION -- the third or the fifth -- nearest the previous
bass. One line in `_gait_bass_candidates`: `root_rank = 0 if beat.is_bar_first else 1`, and
the existing first sort key becomes `root_rank if t[2] == 0 else 1 - root_rank`.
`GaitBassBeat` gains `is_bar_first`, set by `_bass_beats` to `j == 0`.

**How it answers each of the four things the refutation demanded.**

1. *"The unit is the re-articulation of the same pitch CLASS ... an octave displacement is
   not an escape from it."* The key is the chord MEMBER (`t[2]`, the offset 0/2/4), not the
   pitch. The same root an octave away is ranked identically to the re-strike, so the escape
   is structurally impossible rather than merely discouraged.
2. *"The bar must be visible."* It now is: `is_bar_first` IS the bar. The previous design
   could not see it -- "`GaitBassBeat` carries an onset, not a bar" -- and killed the
   across-bar re-strike that already matched. This rule is bar-scoped by construction: the
   bar's first slot still prefers the root, so a root carried across a bar line is still
   what that slot reaches for.
3. *"A rule that drives any of these to 0.0% is wrong."* Nothing is forbidden. Every chord
   tone stays LEGAL at every slot; the root is DE-PREFERRED at later slots, so a bar whose
   inversions are all refused (parallel, compass, consonance, seam) still takes it. This is
   a re-scoping of an existing preference, not a new constraint, and `_gait_bass_line`'s
   legality and completeness are untouched -- so no span that composes today can stop.
4. *"Every prediction must be TWO-SIDED."* Below.

**The corpus, re-measured for this design** (`output/f0398_measure/measure_gait_bass_slots.py`;
the 2026-09-16 script was in a pruned worktree). Bach = the 113 two-actuator barred dance
movements of the rebuilt `canonical.db` over nine genres; ENGINE = 80 composed dances,
sarabande/minuet/bourree/hornpipe in Am and sarabande/minuet/bourree in C, 20 seeds each,
all composing. Both sampled at exactly the offsets `_strong_beat_offsets` gives.

| | Bach | engine (before) |
|---|---|---|
| WITHIN a bar, same PITCH | 2796/9450 (29.6%) | **2749/3456 (79.5%)** |
| WITHIN a bar, same CLASS | 3504/9450 (37.1%) | **2765/3456 (80.0%)** |
| WITHIN a bar, octave jump | 708/9450 (7.5%) | 16/3456 (0.5%) |
| ACROSS a bar line, same PITCH | 665/5988 (11.1%) | **172/1828 (9.4%) -- already matches** |
| ACROSS a bar line, same CLASS | 866/5988 (14.5%) | 172/1828 (9.4%) |
| mean / median absolute interval | 4.15 / 3.0 | 2.03 / 0.0 |
| a sixth or more | 14.8% | 4.2% |
| exactly +/-12 | 5.7% | 0.3% |
| register median / p10 / p90 | 52 / 43 / 60 | 48 / 38 / 59 |
| longest run / slots inside a run of 2+ | 24 / 36.2% | 7 / 83.5% |

(The shares differ from the 2026-09-16 table because that population was 10 bourrees against
113 movements here, and 30 bourree seeds against 80 pieces over five genres. The SHAPE is
identical, and so is the one conclusion that matters: within a bar we re-articulate about
three times as often as Bach, and across a bar line we already match him.)

**Bach's 37.1% is NOT the target.** His within-bar re-articulation is clustered -- his
longest run is 24 slots against our 7 -- because it comes from his HARMONY (pedals, a bar
that does not move), not from a bass-ranking rule. Aiming at his share would be chasing a
statistic. The work item is the artefact: stop preferring the root twice under one chord,
and let the harmony decide what is left.

### Predictions, written BEFORE the run, every one two-sided

- **P1** within-bar same PITCH CLASS falls from 80.0% into **5%-45%**. Below 5% means this
  rule is as blunt as the refuted ban; above 45% means it barely moved. Either FAILS.
- **P2** across-bar same PITCH stays in **5%-20%** (now 9.4%, Bach 11.1%). This is the P6
  that FAILED last time, and it is the reason the rule is keyed on the bar.
- **P3** within-bar octave jump stays **below 5%** (now 0.5%, Bach 7.5%). Above 10% means
  the octave-displacement escape reopened, which is the refuted design returning in disguise.
- **P4** the slot register median stays **within 2 semitones of 48** and p10 **within 4 of
  38**. Last time the median fell 6.3 and p10 fell 10.5.
- **P5** the mean absolute slot-to-slot interval rises from 2.03 into **2.5-5.5** (Bach
  4.15). Above 5.5 is the previous failure mode, where it ran to 7.77.
- **P6** a sixth or more rises from 4.2% into **5%-25%** (Bach 14.8%). Above 25% means the
  line is leaping to satisfy the rule rather than inverting.
- **P7** all 80 sweep pieces still compose and NO piece gains a checker error -- the change
  reorders a preference and alters no legality, so `_gait_bass_line` cannot lose a line. No
  new `unrooted_arrival` either: a structural arrival is bar-aligned, so it falls on a
  bar-first slot, which still prefers the root.
- **P8** the three #0362 line fixtures are byte-identical, because the test helper defaults
  `is_bar_first=True` and those fixtures assert the one-slot-per-bar case. **Confirmed
  before the run: `tests/gait_test.py` 22 passed, the three unchanged.**

### Build 1 RESULT, and why the rule was COMPLETED rather than tuned

Measured exactly as above, same 80 pieces, same slot grid.

| | Bach | before | build 1 |
|---|---|---|---|
| WITHIN a bar, same PITCH | 29.6% | 79.5% | **47.3%** |
| WITHIN a bar, same CLASS | 37.1% | 80.0% | **47.3%** |
| WITHIN a bar, octave jump | 7.5% | 0.5% | **0.0%** |
| ACROSS a bar line, same PITCH | 11.1% | 9.4% | **9.4%** |
| mean absolute interval | 4.15 | 2.03 | **2.88** |
| a sixth or more | 14.8% | 4.2% | **4.6%** |
| register median / p10 / p90 | 52 / 43 / 60 | 48 / 38 / 59 | **52.0 / 40 / 60** |
| slots inside a run of 2+ | 36.2% | 83.5% | **60.2%** |

**P2 HELD** (across-bar 9.4%, untouched -- the figure the refuted design destroyed).
**P3 HELD** (octave jump 0.0%; the escape did not open). **P5 HELD** (2.88, inside 2.5-5.5).
**P7 HELD** (all compose, no new error). **P8 confirmed before the run.**
**P1 FAILED** narrowly on the high side: 47.3% against a 5%-45% band.
**P4 FAILED**: the register median rose 4.0 semitones to 52.0 -- onto Bach's 52.0 exactly,
but outside the "within 2 of 48" I predicted; p10 held. I did not foresee that preferring a
member other than the root lifts the bass.
**P6 FAILED** narrowly on the low side: 4.6% against a 5%-25% band.

**The diagnosis is mechanical, and it is not a tuning question.** Split by slot pair:

| | before | build 1 |
|---|---|---|
| slot 1 -> slot 2 | 76.7% same pitch | **15.7%** |
| slot 2 -> slot 3 | 83.0% same pitch | **86.2%** |

The rule did exactly what it says where it applies, and 50 of the 80 pieces are in 3/4 (10
more in 6/4), where a bar has THREE strong slots and therefore TWO transitions. I scoped
only the first: slots 2 and 3 are both "later", both preferred an inversion, and the nearest
inversion to the previous bass IS that same inversion. A 3/4 bar went from root-root-root to
root-X-X. That is the rule's own stated sentence -- "the bar states its harmony once and
then moves" -- realised for one of its two transitions, not a second lever.

So the rule is COMPLETED, not tuned: `_member_rank` now says the bar's FIRST slot prefers
the ROOT and every LATER slot prefers a member OTHER THAN THE ONE JUST SOUNDED. The previous
member is read exactly, not inferred -- within a bar every slot shares one `bass_base_pos`,
so `(prev_pos - bass_base_pos) % 7` IS the member beside it -- and it is still the chord
MEMBER, never the pitch, so the octave escape stays closed. No weight, no clamp, no band.

### The completion's predictions, written BEFORE its run

- **C1** slot 2 -> slot 3 same pitch falls from 86.2% into **10%-25%** -- slot 1 -> slot 2
  landed at 15.7% under the identical mechanism, so anything far outside that means the two
  transitions are not alike and I have misread the rule.
- **C2** within-bar same PITCH CLASS falls from 47.3% into **10%-25%**. We will then sit
  BELOW Bach's 37.1%. That is expected and is NOT a failure: his within-bar re-articulation
  is clustered (longest run 24 against our 6) because it comes from his harmony, and a
  ranking rule cannot and must not manufacture it.
- **C3** within-bar octave jump stays **below 5%**.
- **C4** across-bar same PITCH stays in **5%-20%** -- the mechanism is unchanged and
  `is_bar_first` still guards it.
- **C5** the register median stays in **50-54** (now 52.0, Bach 52.0).
- **C6** the mean absolute interval rises from 2.88 into **3.0-5.5** (Bach 4.15). Above 5.5
  is the refuted design's failure mode.
- **C7** all 80 pieces still compose and no piece gains a checker error.
- **C8** the three #0362 line fixtures and the three new #0389 fixtures all still pass: the
  bar-first case is untouched and the test helper defaults `is_bar_first=True`.

## REFUTED (2026-09-21): the bar-scoped MEMBER preference moves the sameness up a level

Same 80 pieces, same slot grid, same script.

| | Bach | before | build 1 | **build 2 (the completed rule)** |
|---|---|---|---|---|
| WITHIN a bar, same PITCH | 29.6% | 79.5% | 47.3% | **9.1%** |
| ...slot 1 -> slot 2 | -- | 76.7% | 15.7% | **5.3%** |
| ...slot 2 -> slot 3 | -- | 83.0% | 86.2% | **13.8%** |
| WITHIN a bar, octave jump | 7.5% | 0.5% | 0.0% | **0.0%** |
| ACROSS a bar line, same PITCH | 11.1% | 9.4% | 9.4% | **7.2%** |
| mean absolute interval | 4.15 | 2.03 | 2.88 | **3.67** |
| a sixth or more | 14.8% | 4.2% | 4.6% | **4.3%** |
| register median / p10 / p90 | 52 / 43 / 60 | 48 / 38 / 59 | 52 / 40 / 60 | **52.0 / 40 / 60** |
| longest run / slots in a run of 2+ | 24 / 36.2% | 7 / 83.5% | 6 / 60.2% | **3 / 15.5%** |

**C1 HELD** (13.8%, inside 10-25%). **C3 HELD** (0.0%). **C4 HELD** (7.2%, inside 5-20% --
the across-bar figure the 2026-09-16 design destroyed SURVIVES). **C5 HELD** (52.0, exactly
Bach's). **C6 HELD** (3.67, inside 3.0-5.5). **C8 HELD** (22 tests pass).
**C2 FAILED** narrowly low: 9.1% against a 10% floor.
**C7 FAILED, and it is the hard stop.**

### C7: eleven of eighty pieces GAINED a checker ERROR

Population error count **6 -> 15**; the pieces that gained one are hornpipe Am/1001 and
/1007, minuet Am/1001, /1007 and /1008, sarabande Am/1012 and /1013, sarabande C/2000,
/2001, /2002 and /2007. Every one of the new errors is the SAME kind:

> bar 3: [error] `literal_repeat` -- bass: voice 1 loops a 2-event cell 3x across bars 3-5
> (literal pitch+duration repeat)

The confirming compose on this finding's own repro (bourree C/2003) was 0 errors and
0 warnings, so the single-piece gate did NOT catch this. The population census did.

### Diagnosis: the sameness moved up a level, it did not go away

The bar now has a SHAPE -- root, then another member -- and under a stretch of one chord
**every bar gets the SAME shape**, so three consecutive bars are a 2-event cell looped 3x.
Before the change the identical inertness was a flat re-struck root, which is a ONE-event
cell and which `literal_repeat` does not catch. So the engine's bass was equally inert
before and the checker could not see it; the rule made the inertness visible without
removing it. That is this finding's recurring shape -- *the same defect wearing a disguise*
-- for the second design running.

**The root, now exposed and stated plainly.** Both refuted designs are PER-SLOT SORT KEYS,
and a key that can see only the slot beside it has no way to know what the PREVIOUS BAR did.
Whatever unit it keys on -- pitch (2026-09-16) or chord member (this one) -- it can only
relocate the sameness:

- keyed on PITCH, the line escapes into the same pitch an octave away (+/-12 went to 35.6%,
  the register fell 6.3 semitones, and the across-bar re-strike Bach uses died to 0.0%);
- keyed on the chord MEMBER, none of that happens -- the octave escape is structurally
  closed at 0.0%, the register lands exactly on Bach's 52.0, the across-bar re-strike
  survives at 7.2% against his 11.1%, and the within-bar rate falls from 79.5% to 9.1% --
  but every bar under one chord now writes the same two notes.

**DO NOT RE-PROPOSE, the list is now two:**
1. an unconditional last-place sort on the previous bass PITCH (2026-09-16);
2. a bar-scoped last-place sort on the previous chord MEMBER (2026-09-21, this section) --
   `_member_rank`, the ROOT at the bar's first strong slot and a member other than the one
   just sounded at every later slot, with `GaitBassBeat.is_bar_first` carrying the bar.

**What a next design must add, on paper, before any code.** The preference must be able to
tell THIS bar's bass figure from the PREVIOUS bar's under the same chord. That is bar-to-bar
state, and no `GaitBassBeat` sort key can hold it -- which is the finding's own title. The
place for it is `_gait_bass_line`, which ALREADY enumerates the complete legal lines and
today simply takes the first in per-slot preference order; choosing among them by a
line-level criterion is the fix sketch's MECHANISM, and that mechanism has never been tried.
Only its WEIGHTS were refuted, and this session re-confirms them refuted: our mean absolute
slot interval is 3.67 against Bach's 4.15 and a sixth or more is 4.3% against his 14.8%, so
the line still leaps too LITTLE and penalising leap size would move it further from him.

**A constraint any next design inherits:** `literal_repeat` is a checker ERROR (D012), and
the current bass evades it only by being too inert to form a two-event cell. Whatever figure
the bass takes, three consecutive bars must not share it.

**Reverted, not committed.** The measurements above and the two-item do-not-re-propose list
are what this session banks.

## Resolution -- wontfix: the root is dance-only code, and the dances stay shelved

Closed by the operator's 2026-09-21 shelving ruling (*"it's still generating hornpipes and
bourrees, tell it to stop that"*), applied the way
`archive/0372-render-surface-opt-in-cannot-be-taken.md` applies it. **No dance was composed
to close this** -- the route is a reachability trace, not a run.

**Which half was tested: the ROOT's reachability, not the symptom's.** The root named here
is the per-beat ranking in `gait.gait_bass._gait_bass_candidates`. Traced by grep on
`s/f0403-shelve`:

- `_gait_bass_candidates` and `_gait_bass_line` are imported only by `gait.gait_span`,
  `gait.gait_dev_span` and `gait.gait_renderer` -- every importer inside `src/gait/`.
- `src/gait/` is entered from outside at five sites and only ONE is a body path:
  `src/composition_model/periodic.py:52` -> `render_gait`. The other four
  (`surface/arioso_accompaniment.py`, `surface/arioso_fill.py`, `surface/melody_fill.py`,
  `surface/surface_continuo.py`) import the leaf helpers `_strong_beat_offsets`,
  `_nearest_chord_tone` and `_walk_melody_pitches` only -- never the bass line.
- `render_gait` has exactly one production caller: `periodic.py:353`.
- `periodic` sits in `legal_forms` in `data/taxonomy/legality.yaml` for exactly four
  occasions -- sarabande (line 149), minuet (150), bourree (151), hornpipe (152). The other
  five lines matching `legal_forms` with `periodic` (27, 32, 34, 35, 36) are inside the
  retired-occasion COMMENT block and select nothing. All four live occasions are shelved
  dances.

So no live genre (`prelude`, `invention`, `sinfonia`, `duetto`, `cello_prelude`) executes a
single line of this ranking, and the finding cannot be exercised, verified or auditioned
without composing a dance.

**There is no shared half.** `gait_bass` exports nothing outside `src/gait/`. `canon_bass.py`
says it *"mirrors `gait.gait_dev_span._dev_solve_bass`"* and a read confirms a copy, not an
import, so no canon path reaches this code either.

**What this finding banks, and what must not be re-proposed if the dances are ever
un-shelved.** Both designs are refuted by measurement on the population the finding is about:
1. an unconditional last-place sort on the previous bass PITCH (2026-09-16) -- the line
   escapes into the same pitch an octave away (+/-12 went to 35.6%, register fell 6.3 st, and
   the across-bar re-strike Bach DOES use died to 0.0%);
2. a bar-scoped last-place sort on the previous chord MEMBER (2026-09-21) -- every bar under
   one chord then writes the same two notes, and 11 of 80 pieces gained a `literal_repeat`
   ERROR.
The untried mechanism is a line-level criterion inside `_gait_bass_line`, which already
enumerates the complete legal lines. Penalising leap size stays wrong in either case: the
generated bass leaps too LITTLE (mean 3.67 st against Bach's 4.15, a sixth-or-more 4.3%
against 14.8%).

Reopen from here, not from the top, if the shelving is lifted.
