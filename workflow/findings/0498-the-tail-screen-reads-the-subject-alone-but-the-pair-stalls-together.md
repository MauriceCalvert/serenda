---
id: 498
slug: the-tail-screen-reads-the-subject-alone-but-the-pair-stalls-together
severity: high
disposition: open
scope: the committed library's row selection; counterpoint.cs_build_* (the constructed line-frame countersubject)
rules: []
blocked_by: []
---

# The moving-tail screen reads the SUBJECT alone; blind Bob says both lines stall in the same half-bar

## Problem

#0497 built a draw screen from Bob's sentence -- *a subject whose last half does not stop moving* --
because the highest-ranked prize of the invention's frame ended in a restruck unison and "the device
fires and produces no audible counterpoint". The screen reads the row's SUBJECT line only.

Blind Bob on invention C/1000 composed through that screen (drawn subject `subject_C_7_411`, static
tail 0.25, so the screen is satisfied) says the screen is measuring the wrong voice:

> It does not stop -- but it slows by half ... It is not a held pitch and not a restruck one, so
> anything fired against it *is* audible in principle -- the trouble is what gets fired: the same
> two-note alternation, played twice, in all nine entries. The subject's tail and its companion's
> answer both mark time simultaneously. The problem is therefore not that the subject stalls; it is
> that **the companion line stalls in the same half-bar**, so the entry's second half has two
> pitches in each voice and no motion in either.

And, unprompted, the same bars again:

> Every statement goes limp halfway through. The figure sprints for half a bar and then sits on two
> long notes. Whatever is underneath answers that with the same two-note twitch every single time --
> A-G, A-G, at beat 3.5 and beat 4.5, nine occurrences, identical rhythm, identical metric position
> (bars 2, 3, 7, 10, 13, 16, 21, 29, 33).

## Why it matters

The screen as built is a NECESSARY half of the property, not the property. A pair whose two voices
both mark time over the same half-bar presents the ear with two pitches in each voice and no motion
in either -- the same inaudibility #0497 diagnosed, one level up. And it is the same trap: a
countersubject that marks time while the subject holds is EASIER to certify invertible and easier to
stretto, so the library's rank rewards the joint stall exactly as it rewarded the solo one.

Bob's root sentence, which is the spec: *"what is absent is ... any obligation on the
countersubject's tail to go somewhere while the subject is resting. Fix [that] and the entries
acquire counterpoint."*

## What must be measured before a fix

1. **The joint property, on Bach.** How often do BOTH lines of a Bach invention's subject/counter
   pair come to rest in the same half-bar? This is the one number that says whether "never" is the
   rule or whether Bach does it deliberately at cadences.
2. **The committed rows.** The per-row distribution of the joint stall (the fraction of the pair's
   span in which NEITHER voice changes pitch), per frame, exactly as #0497 measured the solo tail --
   including how many rows a joint screen would refuse. #0497's screen costs 4-7% of 1-bar rows; a
   joint screen could cost far more, and a screen that empties a frame is not a screen.
3. **Whether it is a SCREEN at all.** #0497's was a screen because the library held plenty of rows
   that passed. If most pairs stall jointly, the answer is not to filter them out but to make the
   countersubject's tail move -- which is `counterpoint.cs_build_*` (the constructed line-frame
   countersubject), not the draw.

Do NOT turn Bob's sentence into a ratio target (operator, twice, 2026-09-19): the measurement above
is a diagnostic for choosing WHERE the fix goes, never the objective.

## Repro

The two pieces Bob read were composed under the #0497 repair, which is REVERTED. Both rows are
pinnable on master, and a pin reproduces each piece exactly (it bypasses the pool, not the realiser):

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1000 --subject subject_C_7_411 --out output\f0498a
```

37 bars, 0 errors, 3 warnings. Bars 2, 3, 7, 10, 13, 16, 21, 29 and 33 each
put the subject on two long notes and the companion on the same two-note alternation at beats 3.5
and 4.5.

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1000 --subject prize_C_24_1000 --out output\f0498b
```

37 bars, 0 errors, 4 warnings. Bar 2 beat 4 is the place to look: the bass restrikes D4-D4
while the upper voice restrikes E5-E5.

## Confirmed by a SECOND blind read, on a different subject (2026-09-20)

The invention was then set to `intricacy: grail` (operator ruling) and drew `prize_C_24_1000`,
static tail **0.375** -- inside #0497's screen, which refuses at 1/2. Bob refused that piece too,
and named the same root from the other side. He is explicit that the static tail is only a fault
when nothing moves against it:

> **What accompanies it splits three-three. It works at bars 3, 10 and 29, where the free voice
> descends B-A-G beneath the repeated G** -- but that is the same solution three times. It fails at
> bar 1 (no lower voice at all), bar 2 beat 4 (bass restrikes D4-D4 while the upper voice restrikes
> E5-E5 -- **both marking time in the same beat**), and bar 33.

and:

> If you want one place to look, it is bar 2, beat 4: both voices repeating a note simultaneously,
> which is the texture's admission that it has nothing to say there.

So: two blind reads, two different subjects, tails 0.25 and 0.375, one root -- **the fault is the
PAIR stalling together, and a subject tail that stops is harmless when the other voice moves under
it.** #0497's screen is measuring one voice of a two-voice property.

**Do NOT lower the screen's threshold to 3/8 to catch this row.** That is tuning a knob to make a
reported fault go away, and it is wrong on Bob's own evidence: he says the same tail WORKS at bars
3, 10 and 29. The number is not the defect. Measure the joint property first (the three items
above), then decide whether the answer is a screen at all or `counterpoint.cs_build_*`.

## The joint stall is the same gate's output (#0511, 2026-09-20)

The measurement this finding asks for still stands, and #0511 now says what it will find. The stretto
gate (`subject_dcp_stretto._check_verdict`) rejects an offset for a single strong-beat 2nd, 4th, 7th
or tritone, and scores what survives as `consonant / total`. Two voices standing still together hold
one interval across the strong beat -- the cheapest possible way to pass -- so the pair that stalls is
not slipping past the criterion, it is what the criterion selects for.

That does not make this finding a duplicate: #0511 is about which VERTICALS certify, and this is about
two lines agreeing to stop moving, which the gate cannot see either way. But it does mean the joint
property should be measured against a gate that admits a prepared suspension, not against today's --
otherwise the screen will be calibrated on a population the fix is about to change.

## Operator ruling 2026-09-21

**BUILD IT NOW -- the companion line gains a KEEP-MOVING obligation.** It must keep moving while
the subject rests, so an entry cannot go limp with both lines marking time together.

Waiting for #0511 is REFUSED, and the reason matters: this is a rule about how the companion line
is WRITTEN, not about which verticals the gate admits, so the gate ruling cannot invalidate it.
Holding it would leave every invention and duetto entry going limp halfway through for no gain.

Screening the committed library instead is REFUSED: Bob's own reading is that the same pause works
when the other voice moves, so a screen throws away good material and could empty a frame.

Consequence, accepted: every invention and duetto pair is re-solved and every piece re-rendered for
his ear. If the numbers want recalibrating once #0511's population lands, recalibrate then -- that
is a tuning step, not a reason to delay the rule.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.
