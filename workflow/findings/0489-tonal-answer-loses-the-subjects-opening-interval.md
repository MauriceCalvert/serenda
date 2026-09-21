---
id: 489
slug: tonal-answer-loses-the-subjects-opening-interval
severity: medium
scope: theory.harmony_degrees (the tonal answer's head mutation), planner.entry_planner_answer
disposition: open
rules: [L025]
blocked_by: []
---

# The tonal answer mutates the head's first interval, so the subject's signature is gone on its first repetition

## Problem

Blind Bob has now said the same thing twice, on the same cell, six hours apart and without being
told he had said it before -- invention C/1000, 2-bar subject:

- 2026-09-19, session S2: *"the ANSWER's head opens with a leap where the subject opened with a
  step -- the signature gone on its first repetition."*
- 2026-09-19, session S2b: *"Where the tune stepped up, the answer jumps a third and then outlines
  a tritone in its first three notes. It is recognisably the same shape only from the fourth note
  onward."*

The subject (`subject_C_2_38`) opens degrees 5-6-7 -- step, step. The tonal answer at bar 3 opens
on a leap of a third and its first three notes span a tritone. The exposition is where a listener
learns the subject, and the answer is the first repetition he hears; a head he cannot match to the
one he has just heard costs the piece its subject.

This is the head's structural-5 mutation landed at `543e4a29` (sg session, 2026-09-17), which
measured Bach at 12 of 14 opening-position mutations against 3 of 50 passing ones and mutates the
head's structural 5 only. **That measurement establishes THAT Bach mutates the opening; it does not
establish that he mutates it into a LEAP where the subject stepped, nor into a tritone.** The
missing measurement is what the mutation does to the head's first INTERVAL and to its contour
class: Bach's tonal answers keep the subject recognisable, and the instrument to check that
(`data/mined/inventions/`, the head-to-answer distance T2 already computes) exists.

## Repro

From a checkout root, with a brief pinning the length (`genre: invention`, `home_key: C`,
`subject_length_bars: 2`):

```
.venv\Scripts\python.exe tools\compose.py <brief> --seed 1000 --out output\f0489 --no-pdf --mechanical
```

Bars 1-2 are the subject, bars 3-4 the tonal answer. Compare the first three degrees of each; the
trace's `L1 Subject: library row subject_C_2_38` names the row, whose `subject_degrees` are in
`data/counterpoint/subjects/4-4_2bar_bar_2v_line/subject_prizes.yaml`.

## Not the same as #0436

#0436 (implemented) is the answer's CONTOUR jumping an octave wherever the tonal step changes --
a pitch-level defect in the whole line. This is the head's first INTERVAL changing class
(step -> leap) and the resulting tritone, which is a recognisability defect at one place.

## Fix sketch

Measure first: over the invention slice, what does Bach's tonal answer do to the subject's opening
interval -- preserve its size, its direction, its class (step vs leap)? Then decide whether the
structural-5 mutation may change the head's first interval class at all, or must be deferred to the
next structural degree when it would. No code before that measurement; the current behaviour is
grounded in a real Bach count and must be replaced by a better one, not by taste.

## Blocks

The fingerprints W1/W2 audition, jointly with #0466: Bob has refused the reference cell twice and
named this both times.

## Operator ruling 2026-09-21

**ONE SESSION, MEASURE BACH'S ANSWERS ONCE, FIX BOTH #0489 AND #0510.**

They are one rule breaking the same way on two different notes: here the answer OPENS with a leap
where the subject stepped; in #0510 it FLATTENS a stepwise climb to the dominant into a repeated
note. One binary test cannot draw either distinction, and one corpus read of what Bach's answers do
to the opening settles both.

Fixing #0489 alone is REFUSED: the same measurement would have to be taken again for #0510 and the
two clauses of one rule edited twice.

Banning the class change without measuring is REFUSED outright: it replaces a rule grounded in a
real Bach count with taste, which the method forbids. Measure first, then write the rule.

Bob has refused this cell twice naming exactly this, so the invention audition is blocked on it.
Consequence, accepted: every imitative piece's second entry changes; ear check after.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.
