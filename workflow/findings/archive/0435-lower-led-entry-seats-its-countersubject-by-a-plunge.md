---
id: 435
slug: lower-led-entry-seats-its-countersubject-by-a-plunge
severity: medium
disposition: wontfix
scope: planner.entry_planner_lines, planner.entry_planner_build
rules: [L004]
blocked_by: []
---

# A lower-voice-led entry seats its countersubject from the lead's first pitch alone

Filed 2026-09-16 by the #0408 session, which was asked to attribute the plunges Bob heard in duetto G/1005
outside the exposition. They are not the exordium dodge #0408 fixed: that function never runs for a development
entry. They come from the entry planner, and the same shape recurs in other pieces.

## Problem

When the LOWER voice leads a development entry (trace `L2 Entry bar N ... voice=1`), the upper voice sounds the
countersubject above it. The planner seats that line from the lead's opening pitch and nothing else, so:

- **the upper voice plunges into it.** The countersubject's first note is anchored a sixth (then an octave, a
  tenth...) above the lead's first note, wherever the upper voice was a moment before. A countersubject that climbs
  (G/1005's spans 13 diatonic steps) is seated low to leave it room, so the upper voice falls up to two octaves
  across the barline;
- **under an inversion it opens BELOW the lead**, a minor third under it -- the shape #0408 removed from the
  exposition, reached here by another path.

## Evidence (verified from the `.note` and `.trace`, master `e28a6a72` plus #0408, byte-identical outside bar 2)

duetto G/1005 (Bob, blind: "when the top takes that figure, it must plunge across the barline to start low"):

| entry | treatment | upper voice into the entry | the lead opens on | upper voice under the lead |
|---|---|---|---|---|
| bar 6 | statement | B4 -> B3 (-12) | D3 | no |
| bar 12 | statement | F#5 -> B3 (-19) | D3 | no |
| bar 18 | inversion | B4 -> F#3 (-17) | A3 | **yes, a minor third** |
| bar 24 | statement | A5 -> D4 (-19) | F#3 | no |
| bar 30 | inversion | D#5 -> G#3 (-19) | B3 | **yes, a minor third** |
| bar 36 | inversion | D#5 -> B3 (-16) | D4 | **yes, a minor third** |
| bar 42 | statement | B4 -> B3 (-12) | D3 | no |

Across the whole confirming batch of the #0408 session (duetto G 1000-1008 less 1004, invention C 1000-1004,
invention Am 1000-1003: 105 lower-voice-led development entries in 17 pieces; main checkout
`output\pruned_worktrees\f0408-exordium-crossing\f0408\scan_lower_led_entries.py` and `.out`): the upper voice falls an octave or more into 12 of them, in
six pieces (G/1005 x7; G/1000 bar 43, -14; G/1007 bar 6, -12; G/1008 bar 42, -12; C/1002 bar 34, a stretto, -12;
**Am/1003 bar 6, A5 -> A3, -24**), and opens under the lead in 3 (all G/1005's inversions).

## Root (from source)

- `planner.entry_planner_lines._fit_and_assign`: for the non-lead voice, `cs_above = voice < lead_voice` and the
  target is `lead_first_pitch + cs_anchor`; `pl_anchored_octaves` ranks octaves by band-cap excess, then distance
  of the first note to that target. Nothing reads the upper voice's own arrival pitch (the seam INTO the entry), and
  nothing keeps the order: under an inversion the lead's first note is the MIRROR's, and a cap-excess win can put the
  countersubject's first note below it.
- `planner.entry_planner_build._search_anchor_grid` renders the `CS_ANCHOR_CANDIDATES` grid (9, 12, 16, 7, ...) and
  keeps the best by (errors, deep inversions, warnings, crossing count, muddy count). It DROPS `voice_crossing` from
  the tally for every development entry (the #0318 exemption), so a crossing is only a tiebreaker after warnings,
  and a seam leap is priced by nothing.

## What it touches, and what it does not

- #0408 fixed the same seat shape in the EXPOSITION (the exordium dodge now keeps a shared-body pair's order). This
  path never calls that dodge.
- #0368 owns the inversion entries' VERTICALS (CS1 sounded against a mirror it was never certified with). This
  finding is their register SEAT, at the same bars; the two fixes meet in `_fit_and_assign` and must not collide.
- #0318 exempted development-entry crossings as idiomatic on Bob's 2026-08-23 read. The #0408 corpus measurement
  says Bach's two-voice OPENINGS never cross (21 movements, 1,035 verticals), and #0358 measured whole two-part
  inventions crossing at 0.1% of shared attacks, never deeper than 4 semitones. Whether a development entry may open
  under its lead is therefore a ruling to revisit with the operator, not a design choice for the fix session.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key G --seed 1005 --no-pdf --out <dir>
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key Am --seed 1003 --no-pdf --out <dir>
```

Read the upper voice (track 0) across bars 5-6, 11-12, 17-18, 29-30 and 35-36 of G/1005, and bars 5-6 of Am/1003.

## Fix sketch (not decided)

1. Measure Bach first: at an entry the lower voice leads, how far does the continuing upper voice move into its
   first countersubject note, and does it ever open under the lead? No table exists for it.
2. Seat the countersubject against BOTH its constraints -- the lead (order, and the certified interval) and its own
   arrival -- in the planner, never by a downstream transpose (D008).
3. Byte-identity over every entry whose seat already keeps order and arrives within the measured bound; an ear A/B on
   rich pieces for the rest.

## Why its own session

A different planner, its own anchor grid and ranking, a prior ruling (#0318) to revisit, and every lower-voice-led
entry of every imitative piece moves.

## 2026-09-21: Bach measured, half the premise refuted, and the ROOT moved one layer out

Worked by the #0467 drain session. The fix was BUILT, measured, taken to Bob, **REFUSED, and reverted**;
the finding stays OPEN with a sharper root. Nothing of this is in the tree.

### 1. The Bach table this finding said did not exist (its own fix-sketch step 1)

`corpus/canonical.db`, the 15 two-part inventions BWV 772-786, two actuators each. Entries are `tTheme`
head-restatement rows (roles head/subject/answer) on the LOWER actuator -- the one whose median pitch is
lower, since `tActuator.ordinal` is MIDI order and not register -- with that voice's own exposition entry
excluded. **296 development entries the lower voice leads:**

- the continuing UPPER voice's move into its first note of the entry: **median 2 semitones, p90 7**, max 24;
- **an octave or more: 3/296**; a twelfth or more: **1/296**;
- **it opens BELOW the lead's first note: 0/296.**

A SPINE (the continuing voice STEPS into the entry) with one short partner (an octave, 3/296), not a band.

### 2. Re-measured on master, and half of this finding's evidence is GONE

Its own 17-piece batch recomposed (duetto G 1000-1008 less 1004, invention C 1000-1004, invention Am
1000-1003), its own instrument (`scan_lower_led_entries.py`, whose trace regex needed the `cause=` suffix
added). **87 lower-led development entries:**

- **opens below the lead: 0/87** -- the inversion half of this finding is REFUTED. It was 3/105 when filed;
  #0408, the SG register work (`fd28ee68`) and #0464/#0463/#0468 have landed since.
- falls an octave or more: **8/87** (was 12/105), median |move| **3** (Bach 2), p90 **9** (Bach 7), max 19.
- **duetto G/1005, the piece Bob's sentence came from, is down to ONE plunge** (bar 23, a mirror stretto,
  -19). Its other six lower-led entries move 0, 0, -5, +2, +7, 0.

So the live residue is the PLUNGE alone, at 9.2% against Bach's 1.0% -- real, and nine times his rate.

### 3. What was built, and the measurement that killed it

`entry_planner_seam.seam_plunge_count` -- 1 when the CS voice leaps >= an octave out of what it was already
playing into its first note of the entry, a threshold count at Bach's partner and not a distance (ranking the
distance would push the seam toward a repeated note, which is not his spine) -- ranked into
`_search_anchor_grid`'s key as `(errors, inverted, warnings, PLUNGE, crossing, muddy, reused)`: below
`warning_count`, because unlike the 0%-rate role inversion this is something Bach does; above `reused`,
because it is a quality term.

It worked, as far as it can see: batch plunges **8/87 -> 4/87**, p90 **9 -> 7** (Bach's own p90), max 19 -> 16,
5 of 17 pieces changed and 12 byte-identical. Census over 90 pieces: 14 move, controls byte-identical,
error-clean 67 -> 67, total errors **28 -> 27** (an `literal_repeat` error removed from invention F/1000),
total warnings 486 -> 487 (two pieces gained a `chord_not_stated` at a bar their notes moved, one lost one).

**Bob, blind, on the error-clean result for duetto G/1005 -- the piece this finding is built on -- NAMES THE
TARGET FAULT AND REFUSES:**

> *"The entry seams (bars 3, 23, 42, 46). The engine relocates a voice to make room for an entry by leaping
> it there, rather than leading it there over the preceding two beats. A seventeen-semitone drop at bar 3 is
> a register reset wearing a melodic costume. Bach's continuing voice walks into position; this one is
> teleported."*

Fault-scoped, that ends the change. Reverted.

### 4. The root, one layer out from where this finding puts it

Bar 23 is the seam the term fixed (-19 -> -7). **Bars 3, 42 and 46 are seams the gate CANNOT SEE**, and that
is the whole diagnosis:

`entry_planner_seam._adjacent_context_notes` supplies the gate exactly three things -- a cadence ending at
the entry's start, a cadence starting at its end, and an already-planned development/peroration ENTRY ending
at its start. Exposition entries are excluded by design (the exordium recipe realises them), and **episodes
are not there at all: they are planned into the gaps AFTER the entries are seated** (the comment in
`_search_anchor_grid` says so itself -- "episode-planned-later, so grid-invisible"). In duetto G/1005's span
layout every development entry but one is preceded by an episode or by the exposition: **1 of 13 entries has
an arrival the gate can read.**

So this finding's own fix-sketch step 2 -- *seat the countersubject against its own arrival* -- **cannot be
executed where it is aimed**: at entry-seating time the arrival does not exist yet for twelve entries in
thirteen. Pricing it in the anchor grid buys only the one seam in thirteen and Bob still hears the other
twelve. That is why the term improved every number and changed nothing he could hear.

### 5. What the next session must decide (and where it lives)

Bob's sentence is the spec: *the continuing voice WALKS into position over the preceding two beats*. Three
candidate homes, and the choice is the session's real work:

1. **The episode lands the voice.** The episode is planned after the entries and already carries per-voice
   bands (`L2 Episode ... band v0=(62,74) v1=(48,58)`); make its last beats ARRIVE on the entry's opening
   pitch. The entry seat stands, the approach is planned, nothing is transposed afterwards (D008). This is
   the design that fits the pipeline's existing order -- and it is `src/episode/`, not this finding's scope.
2. **Reorder the planner** so the approach exists before the seat. Circular as it stands: episodes are
   planned INTO the gaps the entries leave.
3. **A predicted arrival** handed to the anchor grid. Cheapest, but it prices a guess.

The exposition -> bar-3 seam (Bob's worst, -17) is a fourth case again: that approach is the exordium's.

**NOT to be re-proposed** (measured, this session): ranking the seam DISTANCE rather than a threshold (it
drives the seam to a repeated note, against Bach's median of 2); and any claim that the inversion opens below
its lead (0/296 in Bach, 0/87 in ours -- that half is refuted and must not be re-raised).

## 2026-09-21 (s/f0435-seam): the EPISODE half is BUILT and lands on Bach's spine; the residue is attributed

Taken from `src/episode/`, which is where section 5 above put the design (*"the episode lands the
voice... This is the design that fits the pipeline's existing order -- and it is `src/episode/`,
not this finding's scope"*). That half is now in the tree. The finding stays OPEN because the
measurement below attributes the remaining plunges to two classes it does not reach.

### The measurement this finding never had: WHICH SEAM carries the plunges

Its own 17-piece batch (duetto G 1000-1008 less 1004, invention C 1000-1004, invention Am
1000-1003), its own population (a lower-led development entry, the continuing UPPER voice's move
into its first note), recomposed on master and broken down by the span that PRECEDES the entry --
which nothing had done before:

| preceding span | n | median | p90 | max | >= 12 semitones |
|---|---|---|---|---|---|
| **Episode** | **60** | 3.5 | 10 | 14 | **4** |
| Cadence | 16 | 5 | 7 | 13 | 2 |
| Entry | 9 | 5 | 14 | 19 | **4** |
| all | 85 | 4 | 12 | 19 | 10 |

(Bach, for the same population over BWV 772-786: n=296, median 2, p90 7, >= an octave 3.) Opens
below the lead: **0/85**, so the refuted half stays refuted on a fresh batch.

An episode precedes **71%** of these entries and carries 4 of the 10 plunges; the ENTRY-preceded
class is 9 entries with a 44% plunge rate, the worst by far and the smallest.

### What was built

**The episode's directed free tail is aimed at the pitch the next stamp OPENS that voice on.**
Every episode ever planned carried `target_pitch_level=(0, 0)` -- "settle near the final
statement's own anchor" -- so the tail ended wherever its last repetition had opened, and the entry
after it opened wherever the entry planner had seated it. Nothing joined the two. The pitch was
already threaded in and read by ONE carrier: `driver_pipeline` renders the stamps ahead of the
episodes and hands the renderer each voice's own first sounded note in the next stamp
(`ctx.departure`, `driver_spans._voice_pitches_within`), which only
`render_certified_arpeggio` read. The tail now reads it too
(`render_free_tail_prep._arrival_endpoint`). The chord snap and the #0008 parallel veto run over
the directed endpoint unchanged.

Two things had to be corrected for it to mean anything, and both are in the same module:

1. **The tail's pl window was measured in one octave and applied in another.**
   `_pl_range_and_octave` returns bounds plus the octave it chose and says a caller realising
   pitches from them must anchor on that octave; the deleted `_compute_pl_range` wrapper discarded
   it. The free tail anchors on the LAST REPETITION's stored octave (#0472), and the re-anchor
   fires whenever that repetition's own opening degree sounds outside the band at the planner's
   octave -- so the tail was solved, and its endpoint clamped, up to an octave from the notes it
   had to join. duetto G/1005's episode at bars 7-8: frame octave 2, chosen octave 3, window
   (-4, 1) applied as if it meant G2-A2 when it meant G3-A3, an octave below the episode's own
   planned band of 48-58. **This is #0426 one level down** -- that finding fixed the identical
   defect for the repetitions and its comment names the wrapper as the thing not to use. The
   wrapper had exactly two callers, both wrong; it is deleted, and `_pl_range_in_frame` converts
   into the caller's frame instead.

2. **The window must ADMIT the arrival.** Clamping the endpoint into the episode's planned band
   guarantees a leap at the joint wherever the entry is seated outside that band -- duetto
   G/1005's peroration stretto opens the upper voice at G3 against a planned (62, 76), G/1008's
   bar 6 at 78 against (62, 74). The first build of this fix clamped, and put a NEW -12 into
   G/1005 at bar 45 where master had none. The band gives way: compass is a soft hint at planning
   time (L003) and the arrival is a note that will sound. The physical compass does not give way
   and is not reached from here -- `seat_voice` carries it separately as
   `comp_pl_low/comp_pl_high/allowed_pls`.

### Measured, same batch, same instrument

| preceding span | n | median | p90 | >= 12 st |
|---|---|---|---|---|
| **Episode** | 60 | **3.5 -> 2.5** | **10 -> 6** | **4 -> 2** |
| Cadence | 16 | 5 -> 5 | 7 -> 7 | 2 -> 2 |
| Entry | 9 | 5 -> 5 | 14 -> 14 | 4 -> 4 |
| all | 85 | 4 -> 3 | 12 -> 9 | 10 -> 8 |

Bach's own median is 2 and his p90 is 7, so the episode-preceded class now sits ON his spine. Over
ALL span boundaries and BOTH voices of duetto G/1005 -- the piece Bob's sentence came from --
episode-to-entry goes median **5 -> 2**, p90 **7 -> 5**, max **12 -> 7**, plunges **1 -> 0**.

Errors across the batch **1 -> 0** (invention C/1001's lone error is gone), warnings 106 -> 107
(invention C/1000 gains one). 17 of 17 compose; no new L030 refusal.

### The residue, and it is not in `src/episode/`

Eight plunges remain, in three classes, none of which the directed tail reaches:

- **4 are ENTRY-preceded** (duetto G/1001 bar 30, G/1005 bar 23, G/1007 bar 23, G/1008 bar 29 --
  three of them the mirror-stretto pile). The preceding span is another entry, so there is no
  episode to direct. This is the one class `entry_planner_seam._adjacent_context_notes` CAN see,
  and it is where the refused threshold-count term applied. **It is deliberately not re-proposed
  here:** three of the four are delayed entries whose seat `#0500` records as tuned under a
  renderer that still clips the follower, and reaching for a seat to move a reported fault is a
  named hard stop.
- **2 are CADENCE-preceded** (invention Am/1002 bar 22, C/1002 bar 31). The approach is the
  cadence stamp's, in `src/cadence`.
- **2 are EPISODE-preceded with NO FREE TAIL** (duetto G/1006 bar 13, G/1008 bar 6). Their
  repetitions cover the gap to the tick, so there is no directed passage to aim; verified in both
  traces, which carry no `free tail seats` line for those spans. Out of reach BY CONSTRUCTION:
  this change directs a tail, it does not create one.

**Still NOT to be re-proposed**, unchanged: ranking the seam DISTANCE rather than a threshold, and
any claim that an inversion opens below its lead (0/296 in Bach, 0/85 here, on a second batch).

### Owed

A blind Bob read on an error-clean piece with the directed tail --
`output/f3_dG1005/duetto_G_1005.note` (duetto G/1005, 49 bars, 0 errors, 2 warnings) is the piece
his sentence was written about. This session could not take it: it ran as a subagent with no way
to spawn the isolated evaluator the rubric requires mechanically, and a self-administered Bob is
the leniency leak `workflow/bob.md` forbids. The change is measured, not heard.

## 2026-09-21 BOB READ of the directed tail: a FAULT-SCOPED PASS, and the episode seams are in his PRAISE

The read the section above said was owed has been taken. Blind, isolated, notes only --
`duetto_G_1005.note` (49 bars, 735 notes, 0 errors, 2 warnings), the piece Bob's original #0435
sentence was written about.

**His verdict was REFUSE, and it does not end this change**, under the operator's 2026-09-21
fault-scoping rule: a refusal ends the change whose fault he NAMES. The fault he named is not this
one, and the seams this change built are in the half of his read that earns praise.

### The fault he named, asked for in one sentence

> *"Bars 1-16 have no harmonic event of any kind -- seven subject entries at only two pitch levels
> (G4 and G2/G3), not a single accidental in sixteen bars, and bars 3, 9 and 16 note-for-note
> identical in both voices -- so a third of the piece circles instead of moving."*

He classed it (d), inertness/direction, and called it the root: *"a listener stops listening at bar
10 and never reaches the good material at bars 22-38."* That is the exposition, not a seam. It is
the duetto's face of what #0496 records for the invention -- a subject that can only be stamped,
never developed -- and it is neither this finding's population nor reachable from `src/episode/`.

### The episode seams this change directed are the ones he calls WELL MADE

Unprompted, in his own seam section: bar 16->17, bar 28->29 (*"you hear the door open"*), bar
36->37 (*"a real hinge, correctly weighted"*), bar 37->38 into the apex (*"the best-built join in
the file"*), and bar 44->45->46 (*"register kept clean throughout"*). Every one is an episode or
pivot handover. The class this change aimed is the class he praises.

### Every seam he calls LURCHING is byte-identical on master

Verified by composing seed 1005 on master (`51af0433`) and diffing bar by bar. Of the bars he
names -- 4, 7, 20, 23, 39, 40 -- **all six are identical note-for-note between master and this
branch**. The only bars this change moves in the whole piece are **5 and 21**, and he names
neither. So:

- **Bar 23**, his fourth-worst fault (*"the upper voice vanishes for two beats, reappears far
  below... then hurls itself back up"*), is the ENTRY-preceded class this finding's residue
  section already attributes and deliberately does not re-propose. It is mechanically **#0500**:
  the attestation for this very piece reports `bar 23 mirror_stretto follower v0 2/7 notes`, so
  the vanishing IS the clipped follower. His own reading confirms the attribution from the other
  side -- *"bar 45 repeats the disappearing trick of bar 23 and does it CORRECTLY... So the thing
  knows how. It simply didn't bother at bar 23."*
- Bars 4, 39-40 and 43 are the plunge classes named as cadence-preceded or out of reach by
  construction, unchanged here.

**Conclusion: PASS for the episode half.** #0435 stays OPEN on its residue, which is what the
section above already says.

### Surfaced by this read, NOT this finding's and NOT filed

Bob names parallel octaves at bar 7 beats 1-3 and direct perfects at four barlines, on a surface
the checker calls 0 errors. Read at source, the checker is behaving as designed and he is still
right about the sound: `piece_checker_parallels.is_parallel_perfect_pair` is D013, which fires only
on two CONSECUTIVE common-offset verticals, and its docstring scopes the hidden-motion class out by
name. At bar 7 the lower voice's passing A3 at 6.125 puts a non-perfect vertical between the two
octaves (G4/G3 at 6.0, B4/B3 at 6.25), so D013 cannot see it -- while the ear hears the upper voice
LEAP a third into an octave the lower voice steps into, three beats running, the texture thinning
to one doubled line. That is a direct/hidden octave, which no rule in `src/checker/` judges.

Pre-existing (bar 7 is identical on master), and a NEW LAW is design work, so it is neither fixed
here nor filed: **the operator must approve a finding and he is asleep.** Recorded here, on the
session's outstanding list, and in the log, with the evidence above so it is not re-derived.

## 2026-09-22 BOB REFUSES THE SEAT REPAIR ON ITS OWN FAULT -- and names the root of three findings

### The refusal is this change's, not inherited, and the measurement is unambiguous

Blind read of `duetto G/1008` on the branch, the piece the building session itself chose because
it is where its change COSTS a seam. Of the five seams Bob names as the worst instances of his
named fault, **four are byte-identical on master**:

| seam (upper voice) | master | branch |
|---|---|---|
| bar 1->2 | G4->C#6 **(+18)** | **identical** |
| bar 5->6 | E4->F#5 **(+14)** | **identical** |
| bar 11->12 | A4->F#5 **(+9)** | **identical** |
| bar 32->33 | D4->C5 **(+10)** | **identical** |
| **bar 29->30** | C5->E5 **(+4)** | **C4->E5 (+16)** |

**Bar 29 is the ONLY bar in the piece that differs**, and it is 12 semitones worse. Bob names it
as the second-worst instance of his fault and anatomises the re-entry there without being asked:
*"put down and picked up somewhere else... a line that had actually settled in E4 would not need a
sixteen-semitone leap to get out of it."* So the refusal lands on the one thing the change did.
**It does not merge.**

The building session predicted this honestly and its architectural argument stands on its own
terms -- master's +4 is an ACCIDENT of #0500, and the repair returns the entry to the seat it
would have had; a seat that depends on whether a neighbour happens to be an episode is not a seat.
But the ear is the gate, and the ear refuses the result. The repair is right about the MECHANISM
(the entry was ranked over notes the renderer then truncates, so it was seated to accommodate
silence) and wrong about what to do next.

### What Bob names, and it is bigger than this finding

Asked only to judge the joins, he produced the root the last three findings have each found one
face of:

> *"The upper line is **assembled from bar-sized units dropped into whatever octave each unit was
> written in** rather than led as a continuous voice... Every good handover is one where the two
> adjacent units HAPPENED to be written in the same octave. Every bad one is where they were not.
> Nothing in the piece adjusts a unit's octave to the note the voice just left... **Until the
> octave of each entry is chosen from the departing note rather than from the unit's own notation,
> this will keep happening, and no amount of tidying individual leaps will stop it.**"*

He proves it from the inside: the SAME unit -- the countersubject bar -- is entered smoothly at
bars 22 and 37 and violently at bars 2, 6 and 12. One unit, five entries, and the difference is
only whether the octaves happened to line up.

**Three findings are three faces of this, measured independently on three different modules the
same night:**

- **#0435** (here): an entry's octave is chosen by its own seat grid, not from the voice's
  departing note. The seat repair above makes the choice more principled and the seam worse.
- **#0417**: the close's gesture is retrieved and **seated as one rigid body by whole octaves**, so
  satisfying its ceiling drags its bass an octave down. Bob refused that too, on the bass.
- **#0414**: the episode's arpeggio **re-samples its frame per repetition and seats the opening
  root nearest the FRAME**, so a 4-semitone drift becomes a 12-semitone leap at a rep joint. Four
  of Bob's five leaps in `G/1005` are internal rep joints.

Each was diagnosed as a defect of its own module. **They are one defect: a unit's octave is chosen
from the unit, never from the note the voice just left.** That is why every local repair moves the
fault somewhere else -- #0417's bass fix produced #0407's climb; #0500's completion made a low seat
audible; this repair returns a seam to its principled and worse value.

**So the next attempt on ANY of the three must be the shared one**, and it is a register-authority
question rather than a seat, a frame or a gesture question: **what carries a voice's departing
pitch across a unit boundary, and which unit yields to it.** Nothing in the plan carries it today.

## SHARED ROOT — re-measured 2026-09-22, and the cure is REFUTED

**Read `workflow/continue_code_drain.md` section 3b before working this.** #0414, #0417, #0435
and #0515 are one defect, but the mechanism first written down for it was wrong and the cure it
implies is blocked by an operator ruling. Five readers went through the source, one per unit kind
and one through the approved design.

CONFIRMED: the correction is quantised to a whole octave and that is what the ear hears. The
close literally computes a continuous compromise and then discards the remainder at
`round(ideal / 12) * 12`.

REFUTED, and none of these may be re-proposed:

- *"the unit never sees the note the voice just left"* -- `render_certified_arpeggio._voice_near`
  hands the arpeggio exactly that note at every joint and it STILL lands an octave off, because
  `arpeggiate._carrier_pls` leaves a candidate list of LENGTH ONE for 5 of 7 seeds. It looks; the
  correction is unavailable.
- *"a unit is dropped into whatever octave it was written in"* -- the retrieved close discards its
  source octave by design, the template close has no notated octave, an entry's anchor is chosen
  fresh from the arc, and the register script discards `EntrySpec.octaves` and re-derives.
- *"every row reports 12"* -- measured seams are -23..+25. Say "the correction is quantised to
  12", never "the error is 12". And the LEDGER IS DEAF: four of five mined bounds sit at 13-14,
  above what the lattice can produce, so an octave jump is only ever reported at an
  entry->episode seam.
- *"nothing carries the departing pitch"* -- `driver_spans.planned_stamp_pitches` (#0518) does,
  and it is proven. It only reaches the EPISODE as receiver.

THE DECISION IS THE OPERATOR'S, and it is not the one the handoff supposed: the figure / subject /
upper line is contractually outside the register authority by his own §13.7 and §13.14 rulings, so
the "register-authority session" this finding was waiting for has its central move forbidden. The
question is whether that ruling is re-opened, and what an upper-voice sub-octave mechanism would
be -- neither document contains one.

## OPERATOR RULING 2026-09-22 -- RE-VOICE THE FIGURE'S ANCHOR

**Stop hard-anchoring the figure to the chord ROOT. Anchor it on root / third / fifth** -- the
design's own S4.3 bass-function line, extended to the figure. That is the sub-octave lever the
whole root was missing: a 3-4 semitone quantum where today the only correction available is a
whole octave.

**Why this and not the register authority.** Put the three options to the operator, he took the
one the design's own S2 already names. Its closing paragraph is the argument: Bach's median
per-bar register move in the WTC preludes is **2.46 st against our 4.04-5.00**, and *our median
stays 5.00 under every leash and even under the GLOBAL OCTAVE OPTIMUM*, because 5 semitones IS the
falling-fifths root motion and our figure is hard-anchored to the chord root. **No octave chain,
however perfect, reaches 2.46.** S2's own words: *"the register's real jaggedness is the figure's
ANCHOR, not its octave."*

**S13.7 and S13.14 are NOT reversed.** The figure keeps its ear-tuned register and stays
`report_only`; the DP is not given the figure thread. This changes WHAT the figure is anchored to,
not who places its octave -- which is `figure_register_trajectory`'s business, where S13.7 put it.

**The one thing to settle before code, and it is scope, not permission.** S4.3's bass-function
line is written as a LOW-voice mechanism and there is no upper-voice counterpart anywhere in either
document. Whether extending it to the figure sits inside `figure_register_trajectory` or needs its
own seam is the first question a build session answers -- with a measurement, not an assumption.
If it turns out it cannot be done without giving the DP the figure, STOP: that is the option he
did not take, and it comes back to him.

**Do not re-propose**, all measured and registered: #0520 (alt 9, the flat NEAR rung -- built,
reintroduced verbatim bars, spawned an L030 refusal), #0514 (alt 8, the separation edge term --
built and removed; forcing the gap cost the upper voice a whole octave and put its subject through
the apex ceiling), S13.11 Finding 1 (the graded close descent, proven impossible at the DP). Each
is an attempt to close a sub-octave gap USING the octave lattice, and that is the thing this
ruling routes around rather than retries.

**READY FOR CODE**, with the scope question first. See `workflow/continue_code_drain.md` section
3b for the full re-measurement this ruling answers.

## Progress 2026-09-22 (drain triage) -- the 2026-09-22 ruling CANNOT REACH this finding, and the residue table is stale in exactly one of its three classes

### What this finding is actually about now, and it is not what the head says

Two of the head's three claims are dead. **The inversion half is REFUTED** -- "it opens BELOW the
lead" (head bullet 2, lines 26-27, and the three "yes, a minor third" rows at lines 37/39/40) is
0/296 in Bach, 0/87 and 0/85 in ours on two independent batches. It is stated as live at the TOP of
this file and it must not be re-derived from there. **The episode half is BUILT AND LANDED** on
master at `f4ae92415` (2026-09-21 22:33, `salvage(#0435): the episode's free tail is aimed at the
next stamp's opening pitch`) -- verified present: `src/episode/render_free_tail_prep.py:50`
`_arrival_endpoint`, called at :179 and :185, credited to #0435 in its own docstring at :63, :125,
:146. What is LEFT of this finding is one number in one class: the ENTRY-preceded plunges,
n=9 with 4 of them, three in the mirror-stretto pile.

### The mechanism half holds verbatim at master -- verified line by line

- `src/planner/entry_planner_lines.py:115` `_fit_and_assign` has **no arrival parameter**. At :167-171
  `cs_above = voice < lead_voice` and `target = lead_first_pitch +/- cs_anchor`; at :182 that target
  and the voice's own planning band are all `pl_anchored_octaves` receives.
- `src/planner/entry_planner_octaves.py:139` `pl_anchored_octaves` loops `for o in
  range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1)` at :182, with the constants 1 and 7 at :17-18 --
  **the realised first note moves in WHOLE OCTAVES however fine the target is**. At :196 the
  candidate is `(cap_excess, abs(pitches[0] - centre), excess, o)` and at :200 the `first_target`
  branch is a bare `min(candidates)`, so `cap_excess` outranks the target distance: the head's
  "a cap-excess win can put the countersubject below the lead" mechanism is still there, never
  observed on either batch.
- `src/planner/entry_planner_build.py:54` `CS_ANCHOR_CANDIDATES = (9, 12, 16, 7, 14, 19, 21, 24, 5)`;
  :313 still strips `voice_crossing` from the tally (#0318); :368 the key is
  `(len(errors), inverted, warning_count, crossing, muddy, reused)` -- **six terms, no seam term.**
- `src/planner/entry_planner_seam.py:17-54` `_adjacent_context_notes` renders adjoining CADENCES and
  already-planned development entries only. **No episode.** Section 4's root holds at master.
- `grep -rni plunge src/` returns three unrelated docstrings. `seam_plunge_count` is confirmed
  ABSENT -- the 2026-09-21 threshold term is not in the tree.

### THE 2026-09-22 OPERATOR RULING PASTED INTO THIS FILE (lines 458-492) DOES NOT REACH THIS GENRE

Verified as a call chain, not inferred. The ruled lever is the FIGURE's anchor, which lives in
`planner.figure_register_trajectory.stamp_figure_register` (`src/planner/figure_register_trajectory.py:342`,
whose own docstring calls it *"the one call both SPUN models make"*). `grep -rn` over `src/` and
`tools/` gives it exactly **two production importers**: `src/composition_model/device_schedule_model.py:69`
(used at :369) and `src/composition_model/prelude_arch.py:91` (used at :337). Every other hit is a
comment or a probe. This finding's population is duetto and invention, which are `form: imitative`
(`data/genres/duetto.yaml:10`, `data/genres/invention.yaml:12`), dispatched by
`src/brief/brief_resolver_genre.py:171` to `ImitativeModel` (`src/composition_model/imitative.py:78`,
`name = "imitative"`), which imports `planner.entry_planner` at :57 and calls `plan_entries` at :300.
**The imitative path never reaches `stamp_figure_register`.**

And the anchor this finding is about **is not a chord root in the first place**. The chord-root anchor
the ruling attacks is `src/realizer/spun_seat.py:143` (`_root_degree_in_frame` -> `voice_base_pos`), on
the spun path. #0435's anchor is `lead_first_pitch +/- cs_anchor` -- an interval from the lead's
OPENING PITCH, a simultaneity constraint out of invertible counterpoint (the comment at
`entry_planner_lines.py:157-166` says so). Re-voicing the figure's anchor to root/third/fifth changes
nothing in `entry_planner_lines`. **The 2026-09-22 ruling advances #0414 and #0515; it leaves #0435
with no lever, and nothing above this line said so.**

### Held branch -- repeat the sha, the reflog dies with the branch

`s/f0435-residue` @ **`2c3f6b2d252a58669f9686a95bbaecdca411cb20`** (short `2c3f6b2d2`, 2026-09-22
00:36:47, *"fix(#0435): a delayed entry's seat is fitted to the line that SOUNDS, not the one
planned"*). Contents: `stretto_tail.lead_sounding_notes` (branch-only -- absent from master,
confirmed) plus a `fit_notes` prefix through `pl_anchored_octaves`; touches
`entry_planner_{build,lines,octaves}.py`, `stretto_tail.py`, `tests/stretto_continuation_test.py`,
`docs/Tier4_Specs/entry_planner.md`. **EAR-REFUSED** the same hour on duetto G/1008 bar 29 (+4 ->
+16), the only bar in the piece it moved. NOT an ancestor of master;
`git merge-base --is-ancestor cfaab0bf1 2c3f6b2d2` = NO, so it does not contain #0526.

Sibling ear-refused branches, same shape, do not mine them for a fix: `s/f0417-close` @ `470a50697`,
`s/f0507-metre` @ `a2a4179b9`.

### STALE: #0526 landed AFTER the residue table and after the ear refusal -- and it moves exactly one class

`cfaab0bf1a6840a8b617e45e36b0499c0ec8451a` (2026-09-22 10:06, on master, ancestor of HEAD
`c0c0b491d`) rewrote the overhang grant: `entry_planner_build._build_entry` /
`_best_candidate_for_treatment` / `_search_anchor_grid` now take `may_overhang` + `start_offset`
instead of `claimed_bars`, fed from `entry_planner_spans.py:246-250` via
`stretto_tail.slide_chain_admissible` (`src/counterpoint/stretto_tail.py:114`). Its message records
**7 overhang denials -> 0 over eight duetti (G/1000-1003, G/1005-1008)**, all eight still
error-clean, warnings 40 -> 40, and **G/1003 and G/1005 BYTE-IDENTICAL**.

The staleness is bounded, and the bound is verifiable: `stretto_tail.entry_overhang:105` returns
`Fraction(0)` when `delay is None and start_offset == 0`, and its docstring states *"Zero for every
undelayed, unslid entry, so every entry of every genre off the stretto path is unchanged."* So:

- **Episode-preceded (n=60, 2 plunges) and Cadence-preceded (n=16, 2 plunges) are UNTOUCHED by
  #0526.** Those rows of the 2026-09-21 residue table stand.
- **Entry-preceded (n=9, 4 plunges, the 44% class) is the one that moved**, because three of its four
  ARE the mirror-stretto pile -- the delayed path #0526 rewrote. G/1001 bar 30, G/1007 bar 23 and
  G/1008 bar 29 sit in pieces the commit reports as changed; **G/1005 bar 23 sits in a piece the
  commit reports BYTE-IDENTICAL, so that -19 stands unchanged.**
- The invention half of the 17-piece batch (C/1000-1004, Am/1000-1003) was never measured against
  `cfaab0bf1`; the commit checks only `invention C/1000` for error-cleanliness, not byte-identity.

Consequence for the held branch: `2c3f6b2d2`'s defect is scoped *"wherever the overhang is
withdrawn"*, and #0526 took withdrawals to zero in that exact population. **Its ear refusal was
delivered against a master that no longer exists, and the branch may now be a partial no-op.** Do
not resurrect it without re-diffing it against `cfaab0bf1`.

### Genuinely still open, and the smallest correct next step

Open: the ENTRY-preceded plunge class alone, n=9, at an unknown post-#0526 rate against Bach's
3/296 = 1.0%. The smallest correct step is a **MEASUREMENT, not a build**: re-run the finding's own
instrument -- main checkout, `output/pruned_worktrees/f0408-exordium-crossing/f0408/scan_lower_led_entries.py`
with the `cause=` trace-regex patch this file records -- over the 17-piece batch at master, broken
down by preceding span exactly as the 2026-09-21 table is. No dance. Then dispose from the number:
at or near 1/85 close `implemented` crediting `f4ae92415` and `cfaab0bf1` and naming `2c3f6b2d2`
superseded; otherwise close `wontfix` on the current framing, because the entry unit's only lever is
a whole octave (`entry_planner_octaves.py:182`) and the ear has now refused that move three times.
**Carry the instrument into the tree as a `tools/probe_*.py` when it is next run** -- it is untracked,
outside this worktree, and one `git clean` in the main checkout destroys the only measurement
apparatus this finding has.

### Do not re-propose (each measured, each registered)

- The **threshold count** `seam_plunge_count` in the anchor grid -- `workflow/continue_code_drain.md:505`.
  It took plunges 8/87 -> 4/87, p90 9 -> 7, and Bob still refused naming the target.
- Ranking the seam **DISTANCE** -- it drives the seam to a repeated note, against Bach's median of 2.
- **Any claim that an inversion opens below its lead** -- 0/296, 0/87, 0/85.
- **Any fresh seat repair**: `2c3f6b2d2` is the ear-refused instance, and reaching for the seat to
  quiet a reported fault is the named hard stop (log 2026-09-21: *"The seat is NOT touched: reaching
  for it to quiet a reported fault is the named hard stop, and it is #0435's open residue."*).
- The **2026-09-22 figure-anchor ruling**, here: it has no call path into `entry_planner`.

### The blocker is a ruling, not engineering

Operator 2026-08-27, register_authority section 13.7: the trajectory voices *"keep their ear-tuned
register, report_only=True"* -- NOT reversed on 2026-09-22 (the ruling in this file says so at line
473). So the register authority is not the route either. With the figure-anchor lever out of reach by
call graph and the register authority out of reach by ruling, **#0435 has no unrefuted mechanism
left**, and `continue_code_drain.md:436-438` already states the conditional: if the upper line stays
outside the register authority, this finding is bounded to a 12-semitone lever it has been ear-refused
using, which makes it `wontfix` on its current framing rather than open work. That disposition needs
the measurement above, not a new design.

## PROPOSAL 2026-09-22 (measurement session) -- CLOSE `wontfix`. THE FRONT-MATTER IS NOT FLIPPED; THIS IS A DRAFT FOR THE OPERATOR

The measurement the section above called *"the smallest correct step"* has been taken. It is a
MEASUREMENT and nothing was built. The disposition it argues for is `wontfix`; the `## Resolution`
body is drafted at the end of this section, ready to be moved up and the front-matter flipped by
whoever takes that call.

### The instrument is now in the tree

`tools/probe_lower_led_seam.py`. The scratch script this finding has always depended on
(`output/pruned_worktrees/f0408-exordium-crossing/f0408/scan_lower_led_entries.py`, untracked,
in the MAIN checkout, one `git clean` from gone) was reproduced ROW FOR ROW on
`output/f0441_duetto` -- same seven entries, same pitches, same moves, same `under` verdicts --
and the preceding-span breakdown added. It reads `.note` and `.trace` only and imports nothing
from `src/`, so it measures any commit's output without sharing that commit's code.

Two columns now, because this file's own tables need them kept apart: `>=12st` is `|move|` and is
what the 2026-09-21 residue table counts (its class rows sum to its total only on that reading);
`falls>=12` is a PLUNGE, which is what the prose calls it. **Three of the seven big seams in the
current batch are RISES**, so the two columns are no longer interchangeable and a future reader
must say which one is meant. `p90` is nearest-rank; the 2026-09-21 figures' definition is not
recorded, so treat a one-step p90 difference as noise.

### The batch, and why this one

**The finding's own 17 pieces, unchanged**: duetto G 1000-1008 less 1004 (8), invention C 1000-1004
(5), invention Am 1000-1003 (4). Composing the same population on a moved tree is the only way the
result sits beside the 2026-09-21 table at all; a fresh batch would have measured a different
population and answered nothing. No dance: all 17 are `form: imitative`. Composed at master
`0f48e1c17` with the lean census recipe.

### THE NUMBER, beside the old table

Master today (`0f48e1c17`), against the 2026-09-21 post-episode-fix column of the residue table:

| preceding span | n | median | p90 | max | >=12st | falls>=12 | opens under |
|---|---|---|---|---|---|---|---|
| **Episode** | 60 -> **65** | 2.5 -> **2.0** | 6 -> **6** | -> 14 | 2 -> **2** | **0** | 0 |
| **Cadence** | 16 -> **11** | 5 -> **5.0** | 7 -> **12** | -> 13 | 2 -> **2** | **2** | 0 |
| **Entry** | 9 -> **11** | 5 -> **7.0** | 14 -> **16** | -> 19 | 4 -> **3** | **2** | 0 |
| **all** | 85 -> **87** | 3 -> **3.0** | 9 -> **10** | -> 19 | 8 -> **7** | **4** | **0** |

Bach, same population, BWV 772-786: n=296, median 2, p90 7, an octave or more **3/296 = 1.0%**,
opens below the lead 0/296.

**The first two rows reproduce, which is the check that the batch is the same batch.** Episode-
preceded holds Bach's spine (median 2.0 against his 2, p90 6 against his 7) and carries 2 big
seams, both RISES of +14 -- and they are the two the residue section names as out of reach by
construction (duetto G/1006 bar 13, G/1008 bar 6, the episodes whose repetitions leave no free
tail to direct). Cadence-preceded carries 2, and they are the same two named pieces
(invention Am/1002 bar 22 at -12, invention C/1002 bar 31 at -13). Neither row moved. `n` shifted
between the two classes (five entries changed which span precedes them) but not one instance did.

**Opens below the lead: 0/87, on a THIRD independent batch.** That half stays refuted.

### The ENTRY-preceded class in full, which is what was stale

    duetto_G_1000     bar 30  statement       81 ->  71  (-10)
    duetto_G_1001     bar 30  statement       81 ->  72   (-9)
    duetto_G_1002     bar 27  statement       79 ->  74   (-5)
    duetto_G_1003     bar 26  mirror_stretto  72 ->  76   (+4)
    duetto_G_1005     bar 23  mirror_stretto  78 ->  59  (-19)
    duetto_G_1006     bar 31  mirror_stretto  81 ->  76   (-5)
    duetto_G_1007     bar 23  mirror_stretto  83 ->  71  (-12)
    duetto_G_1008     bar 29  mirror_stretto  76 ->  76   (+0)
    duetto_G_1008     bar 31  statement       79 ->  72   (-7)
    invention_Am_1001 bar  3  statement       68 ->  84  (+16)
    invention_C_1001  bar  3  statement       62 ->  69   (+7)

Two of the four plunges the residue section names are GONE (G/1001 bar 30, G/1008 bar 29); two
stand at exactly their recorded values (G/1005 bar 23 at -19, G/1007 bar 23 at -12). The third
`>=12st` row is a RISE of +16 at invention Am/1001 **bar 3** -- the exposition-to-bar-3 seam,
which section 4 of this file already classes as *"a fourth case again: that approach is the
exordium's"*, not the entry planner's. So **the in-scope residue is two seams in seventeen
pieces**: 2/11 = 18% of the class by falls, against 4/9 = 44% when the residue table was written.

### DID #0526 MOVE THIS CLASS? Measured directly, and the answer is ONE ROW -- not the three predicted

The triage above supposed the entry-preceded class moved because *"three of its four ARE the
mirror-stretto pile -- the delayed path #0526 rewrote"*. **That inference is wrong, and the
correction is the only way to read the class's improvement honestly.**

Isolated by composing duetto G/1001, G/1005, G/1007 and G/1008 at `cfaab0bf1` and at its parent
`ffd1fdecd` -- so the delta IS #0526 and nothing else. The control is built in: #0526's own commit
message says G/1005 is BYTE-IDENTICAL across it, and `cmp` confirms it, which is what certifies
the instrument before its result is read.

| entry | before #0526 | after #0526 | at master today |
|---|---|---|---|
| G/1001 bar 30 **statement** | **-14** | **-9** | -9 |
| G/1005 bar 23 mirror_stretto | -19 | -19 | -19 |
| G/1007 bar 23 mirror_stretto | -12 | -12 | -12 |
| G/1008 bar 29 mirror_stretto | **+0** | +0 | +0 |
| G/1008 bar 31 statement | -2 | -7 | -7 |

**#0526 moved exactly one plunge out of the class, and it is the one PLAIN STATEMENT among the
four -- G/1001 bar 30, -14 -> -9.** It left all three mirror strettos untouched. And
**G/1008 bar 29 was already +0 BEFORE #0526**: that plunge was cured somewhere in the sixty-odd
commits between the residue table's branch (`s/f0435-seam`) and `cfaab0bf1`, by nothing aimed at
it. Class totals across #0526 alone, on those four pieces: `>=12st` 3 -> 2, median 12 -> 9.

The corollary is the one that matters for anyone who works this next: **two of this class's four
plunges healed under changes that were not aiming at it, and neither healing is reproducible on
demand.** The class is eleven seams in seventeen pieces and its instances move under any commit
that reaches the duetto's development; a figure drawn from it has a shelf life of days.

### Every mechanism claim in the triage above re-verified at master, line by line

Nothing below is taken on trust from the section that wrote it.

- `counterpoint/stretto_tail.entry_overhang` returns `Fraction(0)` for `delay is None and
  start_offset == 0` -- confirmed, so the Episode- and Cadence-preceded rows genuinely could not
  have been touched by #0526, which is why their reproducing above is evidence and not luck.
- `planner/entry_planner_seam._adjacent_context_notes` renders adjoining CADENCES and
  already-planned development ENTRIES. **No episode.** Section 4's root holds.
- `planner/entry_planner_build`'s key is `(len(errors), inverted, warning_count, crossing, muddy,
  reused)` -- six terms, no seam term; `CS_ANCHOR_CANDIDATES = (9, 12, 16, 7, 14, 19, 21, 24, 5)`;
  `voice_crossing` still stripped from the tally. `grep -rn seam_plunge_count src/ tools/ tests/`
  is **empty**: the ear-refused threshold term is not in the tree.
- `planner/entry_planner_octaves.pl_anchored_octaves` loops `for o in range(MIDI_OCTAVE_MIN,
  MIDI_OCTAVE_MAX + 1)` and the `first_target` branch is a bare `min(candidates)` over
  `(cap_excess, |first - centre|, excess, o)`. **The entry's only register lever is a WHOLE
  OCTAVE**, and `cap_excess` still outranks the anchor target.
- `planner/figure_register_trajectory.stamp_figure_register` has exactly two importers in the
  whole tree: `composition_model/device_schedule_model.py:69` and
  `composition_model/prelude_arch.py:91`. `composition_model/imitative.py` imports NEITHER, and
  `data/genres/{duetto,invention}.yaml` are both `form: imitative`. **The 2026-09-22 figure-anchor
  ruling has no call path into this genre** -- confirmed independently of the triage.
- `episode/render_free_tail_prep._arrival_endpoint` is present at :50, called at :179 and :185,
  credited to #0435. The episode half is landed, and the Episode row above is its receipt.
- `s/f0435-residue` @ `2c3f6b2d252a58669f9686a95bbaecdca411cb20` still resolves.

### The recommendation, and the one sentence for it

**CLOSE `wontfix`.** The residue is real -- 7/87 = 8.0% at an octave or more against Bach's 1.0%,
so it is NOT `implemented` and nobody should write that it is -- but **every mechanism that could
reach it is refuted, ear-refused, or outside this finding by call graph or by ruling**, and the
in-scope part of it is two seams in seventeen pieces.

The exhaustion, in one place:

| route | state |
|---|---|
| the episode's directed tail | **BUILT AND LANDED** (`f4ae92415`); its row sits on Bach's spine |
| threshold count in the anchor grid | ear-refused, Bob naming the target |
| ranking the seam DISTANCE | measured-refuted (drives the seam to a repeated note) |
| a fresh seat repair | ear-refused at `2c3f6b2d2`; and reaching for the seat is a named hard stop |
| the entry's own register lever | a WHOLE OCTAVE (`entry_planner_octaves:182`); the ear has refused that move three times |
| the 2026-09-22 figure-anchor ruling | no call path into `ImitativeModel` -- verified above |
| the register authority | closed to the upper line by the operator's own 2026-08-27 S13.7, explicitly NOT reversed 2026-09-22 |
| the 2 cadence-preceded seams | `src/cadence`, a different owner, named as such since 2026-09-21 |
| the 2 episode-preceded seams | no free tail exists to direct -- out of reach BY CONSTRUCTION |
| the +16 at invention Am/1001 bar 3 | the EXORDIUM's approach, never this planner's |

`wontfix` here means *this framing is exhausted*, not *the seam is fine*. If the operator ever
reopens S13.7 and gives the upper line a sub-octave register authority, the seams that remain are
`duetto G/1005 bar 23` and `G/1007 bar 23`, and the number to beat is 1.0%.

### ONE THING SURFACED BY THIS CENSUS IS NOT #0435's -- IT IS #0411's, AND IS NOT FILED

**duetto G/1007 gains a checker ERROR at `0f48e1c17`** (the L010 `v` half): `bar 32 beat 2.5:
unwarranted_chromatic -- bass: the chromatic F#3 is unwarranted in the iv (PD) slot of A minor`.
Composed at `18a3d777f`, its parent: **0 errors**. At `0f48e1c17`: **1 error**. The only harmonic
difference in that bar is `L2h Harmony bar 32+1/2 Am v D` -> `Am V D`, which is exactly what the
L010 amendment was ruled to do; the error is one beat EARLIER, in the `iv` slot that approaches
the now-raised dominant.

**F# is the raised 6th of A minor, and that is #0411's root, recorded on master in `50d541a56`
within the hour of this census being taken**: *"a minor dominant warrants its 7th and CANNOT
warrant the 6th that makes it reachable."* So this is not a separate defect and must not be filed
as one -- it is #0411's live cost on the IMITATIVE path, where it surfaces as a checker ERROR
rather than as a missing leading tone, which is evidence #0411's own section does not carry.
Carried on the session's outstanding list (`workflow/continue_code_drain.md` section 6). An
error-carrying piece is not fit for audition (E010).

---

## Resolution 2026-09-22 -- WONTFIX. The framing is exhausted: two in-scope seams and no unrefuted mechanism.

**The call was taken** (drain session, 2026-09-22), on the census below. The draft is now the
resolution; the quoting is kept so the argument reads as it was made.

> `wontfix`. The EPISODE half of this finding was built and landed (`f4ae92415`, the episode's
> directed free tail): re-measured on master 2026-09-22 over the finding's own 17-piece batch, the
> episode-preceded class sits on Bach's spine -- median 2.0 against his 2, p90 6 against his 7,
> and 0 falls of an octave or more in 65 seams. The INVERSION half is refuted: an entry opens
> below its lead 0/296 in Bach and 0/87 here, the third independent batch to say so.
>
> What remains is 7 seams of an octave or more in 87 (8.0%, against Bach's 1.0%), and it does not
> close by being small -- it closes because nothing is left that may reach it. Two of the seven
> are cadence-preceded and belong to `src/cadence`; two are episode-preceded with no free tail to
> direct and are out of reach by construction; one is the exordium's bar-3 approach; **two are
> in scope** (duetto G/1005 bar 23 at -19, G/1007 bar 23 at -12). For those two the entry's only
> register lever is a whole octave (`entry_planner_octaves.pl_anchored_octaves`), and the ear has
> refused an octave move three times -- the anchor-grid threshold count with Bob naming the target,
> the seam-distance ranking on measurement, and the seat repair held at `2c3f6b2d2`. The
> 2026-09-22 figure-anchor ruling has no call path into `ImitativeModel` (its lever
> `stamp_figure_register` has two importers, both figuration models), and the register authority is
> closed to the upper line by the operator's own S13.7, not reversed. With no unrefuted mechanism,
> this framing is exhausted.
>
> The instrument is carried into the tree as `tools/probe_lower_led_seam.py` so the number can be
> re-derived rather than re-guessed. If S13.7 is ever reopened and the upper line gains a
> sub-octave register authority, reopen against those two seams and 1.0%.
