---
id: 0243
slug: select-prefers-an-octave-displaced-reading
severity: high
disposition: implemented
scope: src/corpus/tools/canonical/canonical_select.py, src/corpus/tools/canonical/selection_rules.yaml, src/corpus/tools/canonical/certify_fields.py
rules: [E007, D003]
blocked_by: []
---

# `canonical_select` prefers an OCTAVE-DISPLACED reading of BWV 847, and 9 other works show the same signature

## Repro -- BWV 847, proven by hand

Work 923 (BWV 847) holds five files: two long-name split (prelude, fugue), one long-name
FUSED, and `bwv0847_01.mid` / `bwv0847_02.mid`. Two of them encode the prelude:

```
mov 1140  preferred=1  ppq 240  E:\...BWV847 - 1.Prelude.mid
mov 1564  preferred=0  ppq 480  E:\Music\midi\Bach\bwv0847_01.mid
```

Their opening bars carry the same figure with the upper line a whole octave apart:

```
mov 1140 (PREFERRED)  upper: 84 75 74 75 72 75 74 75   C6 E♭5 D5 E♭5 C5 E♭5 D5 E♭5
mov 1564 (not pref.)  upper: 72 63 62 63 60 63 62 63   C5 E♭4 D4 E♭4 C4 E♭4 D4 E♭4
                             +12 +12 +12 +12 +12 +12 +12 +12
```

Both lower lines are identical (`48 55 53 55 51 55 53 55` -- C3 G3 F3 G3 E♭3 G3 F3 G3).
**The operator identified by ear that the correct reading opens C3 + C5**, which is mov 1564 --
the one the corpus rejects. The preferred reading sits the right hand an octave too high,
opening a 17-semitone gap between the hands where the piece is close-textured.

The two readings are not otherwise identical (1090 vs 1094 notes; compass 40..92 vs 36..80),
so this is two transcriptions of one piece, not one file transposed.

## Scale -- 10 of 638 preferred/alternative pairs

Comparing, for every `(work, ordinal)` group holding both a preferred and an alternative
reading, the first 8 notes of the highest-mean actuator, and flagging pairs whose entire
opening differs by a CONSTANT whole-octave offset:

```
preferred/alternative openings compared:                      638
preferred opening is a whole-octave transposition of another:  10

BWV 1048 ord=1  mov 191  vs 190   +12        BWV 526 ord=1  mov 1248 vs 1021  -24
BWV 588  ord=1  mov 1359 vs 365   +12        BWV 526 ord=2  mov 1022 vs 1249  +12
BWV 572  ord=1  mov 1342 vs 468   -24        BWV 526 ord=3  mov 1250 vs 1023  -24
BWV 981  ord=2  mov 1818 vs 892   +12        BWV 530 ord=1  mov 1260 vs 1033  -24
BWV 847  ord=1  mov 1140 vs 1564  +12        BWV 530 ord=3  mov 1262 vs 1035  -12
```

10 is a FLOOR, not a ceiling: the test demands a constant offset across all eight opening
notes of one actuator, so it cannot see a reading displaced in only one hand or only in part.

**Not every entry is a defect.** BWV 526, 530, 572 and 588 are organ works, where an 8' versus
4' transcription or a pedal part written at sounding versus notated pitch differs by an octave
legitimately; BWV 1048 is an ensemble work. BWV 847 is a two-hand keyboard piece, and there
the displacement is simply wrong. Deciding the rest is an ear question, not a query.

## Root cause

`canonical_select` ranks readings on note count, title and encoding traits. **Nothing in the
rule set looks at register**, so two readings an octave apart are indistinguishable to it and
the winner is decided by unrelated criteria. `certify` cannot catch it either: both readings
are internally consistent, every field is populated, and no invariant compares a reading's
compass against its siblings'.

The falsifiable checker this wants is the query above, run at certify time: a preferred reading
whose opening is a constant whole-octave transposition of a rejected sibling is flagged for
adjudication, with these 10 as the fixtures it must surface.

## Method note (E007)

The first detector written for this returned **0** and was wrong: it required the two readings
to hold the same note count, which excluded BWV 847 (1090 vs 1094) -- the one case already
proven by hand. It was caught by running the known positive through it before believing the
null. A sweep that has never returned its own positive control proves nothing.

## Relationship to #0239

Distinct. #0239 is fused-versus-split (a prelude+fugue file preferred over a prelude-only
reading). This is register. Both are `canonical_select` preferring the wrong reading of the
same work, and both should be fixed in the same rule set, but neither test finds the other's
cases -- BWV 847 is on this list and not on #0239's.

## Consequence for consumers

Any analysis reading a preferred movement's absolute register -- compass, ambitus, tessitura,
seat, hand-gap -- may be reading a displaced transcription. Intervals, durations and contour
are unaffected. The divergence study takes BWV 847 from **mov 1564**, not from `vMovement`,
for exactly this reason.

## Resolution

`certify_register.displaced_readings` runs inside the certify gate and NAMES every preferred
reading whose opening is a constant whole-octave transposition of a rejected sibling. On the
2026-08-01 rebuild it reports all ten, in the certify output, as an adjudication list.

Reported, not failed -- which is this finding's own ruling, not a softening of it. BWV
526/530/572/588 are organ works where an 8'-versus-4' transcription or a pedal part at
sounding versus notated pitch differs by an octave legitimately, and BWV 1048 is an ensemble
work; only BWV 847 is proven wrong, and it was proven by ear. A gate would fail every build
over four decisions nobody has made. A count would say "there are 10" and leave nobody able
to act. A named line puts each pair in front of the person who can decide it.

### It reproduces the finding's own measurement exactly

Run against the corpus this finding was measured on, the detector returns the same 10 pairs,
the same movement ids and the same intervals -- BWV 1048 +12, BWV 526 ordinals 1/2/3, BWV 530
ordinals 1/3, BWV 572, BWV 588, **BWV 847 +12**, BWV 981.

### The method note is enforced, not just recorded

This finding warns that its first detector returned 0 and was wrong, because it required the
two readings to hold the same note count -- which excludes BWV 847 itself (1,090 against
1,094), the one case already proven by hand. So the positive control is a CHECK here rather
than a remark: `check_the_known_positive_control_is_detected` runs BWV 847's actual opening
through the comparison, and `check_the_detector_names_the_movements_it_flags` builds two
readings of one movement an octave apart over the real schema and asserts the pair and the
interval are both named.

The rejects are what keep it from becoming noise: two readings at the same pitch, a
transposition by a fifth (a different key is not a displaced transcription), an offset that
holds for seven notes and breaks on the eighth (an ordinary difference of edition), and an
opening too short to establish a constant offset at all.

### What stays open, and it is not code

Which of the ten are wrong is an EAR question and remains unanswered for nine of them. BWV 847
is settled: the operator identified C3 + C5 by ear, which is the reading the corpus rejects.
Re-pointing it is an `operator_pins.yaml` entry, not a rule change -- selection cannot see
register and, per this finding, should not be taught to guess at it.

The consequence for consumers is unchanged and still worth stating: any analysis reading a
preferred movement's absolute register -- compass, ambitus, tessitura, seat, hand-gap -- may
be reading a displaced transcription. Intervals, durations and contour are unaffected.
