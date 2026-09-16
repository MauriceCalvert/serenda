---
id: 462
slug: minor-subject-raises-a-leading-tone-that-leaps-away
severity: medium
disposition: open
scope: theory.leading_tone (the melodic spelling rule), checker unwarranted_chromatic, the DCP subject library
rules: [E010, L026]
blocked_by: []
---

# A minor subject raises a leading tone that leaps away, and the checker refuses it

## Problem

`compose --genre invention --home-key Dm --seed 1000` (line frame, worktree `sg-constructed-cs`, 2026-09-16) has one
checker ERROR, in the subject's own opening:

```
bar 1 beat 1.5: unwarranted_chromatic (soprano) -- the chromatic C#5 is unwarranted in the i (T) slot of D minor:
it is not diatonic, the slot declares neither a raise of C nor a lowering of D, and it is not a figural chromatic
(no semitone resolution to a licit tone)
```

The drawn subject, `subject_Am_2_184`, plays A C# A G Bb G G F F in D minor (degrees 5 7 5 4 6 4 4 3 3, alteration
`[0, 1, 0, ...]`). The raised 7th leaps back down a third and never reaches the tonic.

## The two rules disagree

- `theory.leading_tone.leading_tone_alterations`, which spells every composed subject and constructed countersubject:
  a minor degree 7 is RAISED unless a descending STEP leaves it. A 7th left by a leap, up or down, stays raised.
- The checker's `unwarranted_chromatic`: a chromatic tone in a tonic slot needs a figural semitone resolution.

The pair gate does not see it: `unwarranted_chromatic` is in `TWO_VOICE_NON_ERROR_KINDS` (an abstract pair realises in
one key), so the library certifies subjects the piece checker then refuses.

## Coverage (measured on the committed manifests)

| frame | listed minor subjects | with a raised 7th not stepping up to the tonic |
|---|---|---|
| `4-4_1bar_bar_2v` (invertible) | 255 | 71 |
| `4-4_1bar_bar_2v_line` (promoted 2026-09-16) | 230 | 75 |

It is the same in both frames, so the line frame did not cause it. Not every such row errors: whether the checker
refuses depends on the slot and on what follows. This may be part of the minor-subject problem the operator
deferred on 2026-09-16 (§4.7 ruling 1: five minor pairs "pretty awful" in both versions).

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key Dm --seed 1000 --out output\f0462
```

## Why its own session

The right rule is a corpus question: measure Bach's minor subjects and countersubjects for how a raised 7th is left
(step up to 1, step down, leap), per slot, then fix whichever rule is wrong at its source. Either the speller changes
(every composed subject re-sweeps and both 1-bar frames re-promote), or the checker's warrant widens.
