---
id: 389
slug: gait-bass-ranked-beat-by-beat-not-as-a-line
severity: low
disposition: open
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
