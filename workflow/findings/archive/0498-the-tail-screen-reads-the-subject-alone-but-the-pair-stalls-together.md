---
id: 498
slug: the-tail-screen-reads-the-subject-alone-but-the-pair-stalls-together
severity: high
disposition: implemented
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


## Resolution

Implemented on `s/f0497-prizes`. **The companion line gained the KEEP-MOVING obligation, exactly as ruled** --
a construction rule in `counterpoint.cs_build_motion`, applied where the composer already refuses a draft and
draws again (`cs_build_compose`), never a screen over the committed library and never a wait on #0511.

**THE RULE: across a half bar in which the SUBJECT sounds ONE pitch, the companion must sound at least THREE.**
It counts PITCHES, not attacks: a held note and a restruck one are the same stillness, and so is the two-note
alternation this finding named. That is the distinction the mined `beat_attacks` table cannot make -- it counts
attacks -- which is why the draw already never rested against a resting beat and the pair still went limp.

**MEASURED ON BACH BEFORE IT WAS DESIGNED** (`tools/probe_joint_stall.py`, the countersubject-figure mine's own
54 windows, voice A against the first answer). This is item 1 of *What must be measured*:

| grain (x/4, the 35 movements the construction builds for) | spans | subject sounds ONE pitch | companion also one | companion three or more |
|---|---|---|---|---|
| crotchet beat | 249 | 71 | **20** | 29 |
| half bar | 126 | 11 | **0** | **10** |
| bar | 49 | 1 | 0 | 1 |

**The grain is the HALF BAR, and two other conditions were REFUTED by the corpus -- do not re-propose them:**

* **Not the crotchet beat.** Bach's two voices stand still together in 20 of 71 x/4 beats (33 of 135 over every
  metre) -- better than one beat in four. "The companion must attack whenever the subject rests", the rule the
  per-beat rhythm draw would naturally carry, has no spine in the corpus.
* **Not "the subject slows".** Conditioned on the subject sounding at most TWO pitches over an x/4 half bar, the
  companion sounds three or more in only 26 of 37. The condition had to be the subject sounding exactly ONE.
* Outside x/4 it does not hold (10 of 22); all three complete joint stalls in the corpus are alla breve 2/2,
  where a half bar is one minim. `cs_build_rhythm` refuses any beat but the crotchet, so x/4 is the whole
  population the rule governs.

A span the subject RESTS through is not a span it stands still through -- there is no vertical there to be
inaudible. Admitting one moves the crotchet census by two spans, and the probe states the rule explicitly.

**ITS REACH -- and this corrected a wrong model held mid-session.** `compose_countersubject` has TWO callers:

* `cs_build_pairs.constructed_pairs`, the SWEEP. A compose draws a committed row whose exposition countersubject
  is already built, so that half reaches a piece only at the next sweep of a line frame. The committed rows were
  NOT re-swept or promoted (the re-sweep is ear-gated and owed separately).
* `inversion_counter._construct`, **AT COMPOSE TIME** -- the free counter-line an inversion entry sets against the
  inverted subject (#0368). That is a companion line against a frozen subject exactly as the exposition's is, so
  the obligation governs it, and it changes pieces today.

**Blast radius, measured over the first 200 rows of each frame the live genres draw:** the inversion counter-line
changes for **4 of 200** line-frame rows (the invention's) and **6 of 200** invertible-frame rows (the duetto's);
**one** of those 200 stops admitting an inversion entry at all, its twenty draws having all stalled. Narrow,
because a refused DRAFT costs only a redraw: the obligation refuses **52 of 240** drafts against a still-tailed
subject and still builds all 240 lines. The certified stretto-offset set is untouched -- no sweep was run, no
manifest rewritten.

Item 3 of *What must be measured* -- **whether it is a screen at all** -- was answered by the operator's ruling,
not by a measurement: it is `counterpoint.cs_build_*`, and screening the committed library was refused. Item 2
(the per-row distribution over the committed library) was therefore not taken: it was decision-relevant only
while "is it a screen?" was open, and the ruling closed that.

**Confirming composes, read.** Invention and duetto C/1000 are byte-identical before and after (their drawn rows
are not among the ones that move), so the change has no collateral reach. Pinned to a row that DOES move
(`subject_C_5_31`), the invention's diff is confined to bar 13's companion voice -- the inversion entry -- which
is exactly where the rule applies; 0 checker errors.

**BOB -- two blind reads, and the refusal is fault-scoped elsewhere.**

The first read was on a row (`subject_C_0_24`) picked for mechanical reasons, and it has an ambitus of a MAJOR
THIRD with five of seven notes on the tonic. Bob refused it on the subject itself -- *"The subject is not a
subject ... Fix the subject. Nothing downstream of it can be fixed while it is this"* -- and found the joint stall
at eight entries. That is a confounded read: those entries play the COMMITTED countersubject, which this rule
reaches only at the sweep, and the static subject tail is the screen the operator ruled OUT of #0497.

The second read, on `subject_C_5_31` (ambitus 7, moving tail), is the honest one. Asked explicitly where both
voices mark time together, Bob answers **bar 34 and nowhere else** -- and bar 34 is `device=dominant_prep`, an
episode pedal, not an entry and not a constructed companion line. **Every entry is clear of the strict joint
stall.** On bar 13, the one entry this change governs, he reports turn-taking rather than stasis: *"it is the
lower voice that holds -- D3 through beats 1-2.75 -- while the upper descends B4-A4-G4 ... In the second half
they swap."* That is the obligation doing its work.

He still refuses the piece, for faults this change does not touch and which are separately tracked: the episodes
are arpeggiated pedal points that keep the cell and drop the tune (bars 8, 22, 24 -- all `Episode` rows in the
trace) and bars 23 and 25 begin note for note identical. Those belong to **#0496** (the invention stamps its
subject block and never develops it), **#0439** (invention episodes) and **#0415** (a returning root replays its
bar note for note).

**The rule's measured LIMIT, recorded rather than tuned.** Under a definition one pitch looser than the rule's --
a companion confined to a three-note wiggle -- Bob still hears half-bars at 3, 7, 10, 16, 29 and 33 as inert.
Three pitches is NECESSARY and not SUFFICIENT. **Do not raise `_COMPANION_PITCHES` to chase this**: the corpus
picked three (Bach's companion sounds three or more in 10 of 11), and moving a threshold to make a reported fault
go away is the knob-turn this finding already forbade once. The next lever is the subject and the episode, which
is where Bob points in both reads.

Falsifiers shipped in `tests/counterpoint/cs_build_test.py`: a restruck and an alternating companion sound as few
pitches as a held one; a companion that marks time under a still subject is refused while a moving one passes; a
two-note alternation is refused although it never stops changing pitch; the obligation is vacuous where the
subject itself moves; a metre with no whole-cell half bar is refused; and every constructed line keeps moving.

Doc drift closed in the same commit: `sg_engaging_subjects_solution.md` 4.7 gains the rule as step 4b, and
`counterpoint.inversion_counter`'s docstring records that its counter-line now carries the obligation and what
that costs.
