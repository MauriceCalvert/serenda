---
id: 466
slug: invention-entry-and-episode-hand-spacing-lurches-bar-to-bar
severity: medium
disposition: superseded
scope: planner.entry_planner (entry octaves), episode.episode_planner_octaves, entry.entry_renderer.seat_into_compass
rules: [L004]
blocked_by: []
---

# An invention's entries and episodes each seat their register alone, so the hands' spacing lurches bar to bar

## Problem

Blind Bob, on bars 1-8 of `compose --genre invention --home-key Em --seed 1105` (branch `s/exposition-seat`, after
#0464; 1 error, #0406's close in bar 36), 2026-09-17. **Bars 1-2 (the exposition): FIT. Bars 3-8: NOT FIT.**

- The gap between the hands swings 32 -> 4 -> 28 -> 1 semitones, then a unison, over five bars:
  - bar 2 into bar 3: the right hand drops D5 -> E4 to restate the subject over the left hand's C4, a third below;
  - bar 4: back up to B5 over E3-G3;
  - bar 5: a left-hand leap C3 -> C#4, then E4 over D#4 struck together at beat 3.5.
- Bar 6, beat 4.5: the right hand falls onto the E4 the left hand holds, a unison that cuts the held note short.
- Bar 7, beat 2: B4 over C4, a struck major seventh that does not resolve.

His words: "Nothing keeps the gap between the hands steady ... I hear no plan in the register."

## Not caused by the exposition

Bars 3 onward are byte-identical across the two exposition registers #0464 tried: the whole exposition lowered
(subject E3) and the answer dropped instead (subject E4). The trace seats them independently of it:
- `L2d Entry bar 3: octaves={0: 4, 1: 3}` and `bar 6: octaves={1: 3, 0: 4}`, fixed per voice;
- the episodes at bars 4-5 and 7-8 are realised by certified arpeggio and exchange reps with their own octaves.

## Analysis (summary, not traced)

Each span (an entry, an episode rep) chooses its octaves on its own and is then compass-seated. Nothing carries the
hands' SPACING from one span to the next, so the ear hears register decided per span.
- The unison at bar 6 and the semitone at bar 5 are where two spans' independent seats meet in one register.
- The first question for the session: Bach's inter-hand spacing across entry/episode seams. What range, and how far
  does it move per bar? Read `data/mined` first.
- The second: whether the invention's register ledger (R2 in the trace; `R2 Register bar N`) is read by entries and
  episodes at all.
- #0435 (a lower-led entry seats its countersubject from the lead's first pitch alone) is one instance of the same
  per-span seating.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key Em --seed 1105 --out output\f0466 --no-pdf --mechanical
```

Read bars 3-8 of the `.note`; the trace lines `L2d Entry` and `L2e Episode` give each span's octaves.

## Why its own session

It is the register plan across a whole invention body (entries and episodes), not the exposition. It needs a corpus
measurement of spacing across seams before any design, and it moves every invention, so it goes to the ear.

## Second repro: invention Dm/1000 (2026-09-17, after #0463)

Blind Bob, bars 1-8 of `compose --genre invention --home-key Dm --seed 1000` (0 errors). **Bars 1-2 FIT, bars 3-8 NOT
FIT**, and the faults are this finding's region:
- **Bar 3, the first development entry.** The upper hand drops a seventh (C5 -> D4) to restate the subject in bar 1's
  register, with the lower hand a third under it. The countersubject, moved to another interval, sounds a bare fourth
  (F4/C4) and a major seventh (A4/B♭3) that "resolves" only because the bass moves.
- **Bars 4-5, the episode.** One D-F-A-F-D-D figure twice, with ninth/tenth drops, and the bass chatters over the
  lead in bar 5.
- **Bar 7 beat 3.5:** F4/E3, a struck, held minor ninth.
- **Strong-beat octaves:** bar 4 beat 4 -> bar 5 beat 1 (C/C -> D/D) and bar 7 beat 4 -> bar 8 beat 1 (C/C -> B♭/B♭).

His root, medium confidence: "the counterpoint works at one inversion only, the octave ... wherever the counter-melody
moves to another interval, or the lines are free, there's no check on fourths, sevenths or octaves between the hands."
None of these is a checker error, so E010 lets them through.

## Third repro: invention Dm/1001, bars 8-22 (2026-09-17, after #0368)

Blind Bob: NOT FIT. The inversion entries are "the best bars in the passage"; the faults are between the spans:
- **Downbeats of bars 10-17**, eight in a row: an octave or double octave each time ("in two-part writing this
  sounds empty"). The bass doubles the treble's chord roots.
- **Bar 14 beat 4 -> bar 15 beat 1**, an entry seam: C5/C4 to E5/E4, parallel octaves in similar motion.
- **Bars 14 and 17, the episodes:** the bass rocks on neighbour notes (E-F-E-F, C-D-C-D, G-A-G-A) under the
  figure, striking tritones and ninths on the half-beats that neither prepare nor resolve. This is #0439/#0413's
  territory.
- **Struck minor ninths:** bar 16 beat 1.5 (C5/B3) and bar 21 beats 1.5 and 3 (B♭4/A3).

## Further sighting: the register leaves ONE clean seat, so an entry cannot avoid a paste (S2b, 2026-09-19)

Session S2b gave `entry_planner_build._search_anchor_grid` a per-piece seat ledger
(`planner.entry_seat_ledger`): among candidates the realisation gate scores EQUALLY, it prefers one
whose seat this piece has not already sounded, so two entries alike in `(key, treatment, lead)` do
not render note-for-note identical bars. It never trades quality for novelty -- a seat already
taken still beats a faultier fresh one (L021).

On `invention C/1000` (2-bar subject) it moved the bar-17 entry off the exposition answer's seat
and bars 17-18 stopped being bars 3-4. It could NOT move the bar-28 entry, and the new warning says
why in the log:

```
entry at bar 28 (statement, C, voice 1): every other seat in the delay x lead-drop x CS-anchor
grid renders worse, so it REPEATS a seat this piece has already sounded
```

**That is this finding, measured.** The grid offers 4 lead-drops x 9 CS-anchors = 36 seats and at
bar 28 exactly ONE of them renders cleanly: the register band the entry is handed is so narrow that
the seat has no freedom left to spend. Bars 28-29 are therefore still note-for-note bars 9-10 --
blind Bob's second literal paste, 2026-09-19 -- and no amount of choosing can fix it, because there
is nothing to choose between. **The fix is register freedom (W5 / this finding), not seat choice.**

The warning is the falsifiable half: when the register authority lands, a piece that still logs it
has an entry whose band is too tight, named by bar.

**Blind Bob on the same piece, after the ledger, names three pastes and gives this finding its own
root cause** (`output/bob_s2b_invention_C_1000_2bar.md`, 2026-09-19). Bars 17-18 are no longer bars
3-4. What survives: bars 28-29 = bars 9-10, bar 18's bass = bar 4's bass, and **bars 32-33 = bars
1-2's upper voice under bars 5-6's bass**. On the last, his words:

> Invertible counterpoint means the lines may swap; it does not mean a line may be reused at an
> unrelated transposition without checking what it now sits against.

The bar 5-6 bass was written under a subject at G5-B5, where it sat a tenth or more below. Under
the peroration's subject at G4-B4 it runs **one to four semitones away for eleven consecutive
semiquaver positions**, and on the downbeat of bar 33 the lower voice sounds E4 against a held F4.
His fix is this finding's: *"its counterpoint has to be RE-SOLVED against the register it now
occupies"*. He measures the bar-by-bar spacing between the parts at 24 semitones (bars 18, 36) down
to 0 (bars 8, 13) and -2 (bar 33): *"Nothing regulates it."*

That closes the argument about whose defect the literal pastes are. The seat ledger spends the
grid's freedom; where the register leaves none there is nothing to spend, and the counter-line is
transplanted whole. **Until this finding lands, the fingerprints campaign's W1/W2 audition stays
blocked on it** -- Bob refuses the piece on this and on W6's episode weight, not on the form.

## MEASURED, 2026-09-20: the seat is chosen by the CHECKER, and the search is mostly theatre

The finding asked for Bach's inter-hand spacing to be measured first. That measurement is NOT what
was needed, and taking it would have designed against an assumption. What was needed was a
measurement of OUR OWN engine, and it is decisive.

`tools/probe_entry_seat_freedom.py` re-walks the entry grid's own 4 lead-drops x 9 CS-anchors = 36
candidates through `_fit_and_assign` and counts the DISTINCT realised (lead octave, partner octave)
pairs:

| entry | band, lead | band, partner | distinct seats of 36 |
|---|---|---|---|
| bar 5, C, v0 leads | (67, 78) | (43, 54) | **4** |
| bar 9, C, v1 leads | (45, 55) | (69, 79) | **2** |
| bar 28, C, v1 leads | (55, 63) | (78, 86) | **1** |
| bar 32, C, v0 leads | (71, 79) | (47, 55) | **4** |
| bar 21, Dm, v0 leads | (75, 83) | (51, 59) | **2** |

**The 36-candidate search has between one and four real choices.** Thirty-two to thirty-five of
every thirty-six candidates are duplicates. Two causes compound:

1. **The per-voice bands are NARROWER THAN AN OCTAVE** -- 8 to 11 semitones. A band that cannot
   hold an octave cannot offer the anchor a second octave to choose between.
2. **`pl_anchored_octaves` CLAMPS the vertical anchor into the voice's own band** (+/-
   `PL_ANCHOR_REGISTER_MARGIN_SEMITONES` = 7, the "bounded coupling" of #0015/OD-4). The CS anchor
   exists to encode the vertical relationship to the lead, and the band overrides it. So the nine
   anchors from 5 to 24 semitones collapse onto one or two octaves.

That independently confirms the S2b seat ledger's own warning, which reported exactly one clean
seat at bar 28 -- and it explains it: there is one seat because the search can only reach one.

**And the seat that wins is the one that RENDERS with the fewest faults, not the one the register
plan asked for.** The code says so in place: *"a register is a soft hint (L003)"*. At bar 5 voice 0
seats at octave 5 with a band of (67, 78); at bar 32 the same voice's band has moved UP to (71, 79)
and it seats at octave **4** -- lower, against a higher band, because that candidate rendered
cleaner. That is Bob's fault in one line: *"Nothing keeps the gap between the hands steady ... I
hear no plan in the register."* There is a plan; the fault count outranks it.

**It is also the paste mechanism.** Between bar 9 and bar 28 both bands rise by nine to ten
semitones -- less than an octave -- so the seat QUANTISES to the same octave pair (3, 4) at both,
and the two entries render note for note identical. An arc that moves the register by less than
twelve semitones moves the music not at all.

## What this changes about the fix

The earlier note in this finding -- "the fix is register freedom" -- is right but too vague, and
the S2b seat ledger's premise (that among equally clean candidates one can prefer an unspent seat)
is now measured: at bar 28 there were no equally clean candidates because there was only ONE
candidate. Widening the bands alone would hand the fault-ranking more choices without giving it a
reason to prefer any, so the seat would still be chosen by the checker.

The shape the fix has to take is the one #0464 already took for the EXPOSITION and which its
resolution states: **the register is ONE decision for the pair, made at plan time, and the
realisation gate refuses what does not seat rather than ranking seats by fault count.** #0464 walks
candidate registers and takes the first at which EVERY event seats; the development entry needs the
same, with the pair's spacing as the thing decided rather than each voice's band.

**And #0464's other lesson governs: the RANKING was decided by blind Bob, not by the first design.**
Its first design lowered the whole exposition and Bob refused it ("a tenor statement"); the built
one keeps the subject's band and drops the answer. So the development entry's ranking is an ear
question too, and must not be settled on paper here.

## The seat grid is rewarded for dropping notes (2026-09-20, from #0500's root-cause)

This finding's measured core -- *the entry seat is chosen by the CHECKER, not by the plan* -- has a
consequence nobody had priced. `entry_planner_build.py:225-262` builds each candidate over the
delay x lead-drop x CS-anchor grid, calls `render_entry(spec=candidate, ...)`, and ranks the
candidates by `check_piece` over the rendered notes.

**The render CLIPS a delayed follower before the tally sees it** (#0500: the follower is emitted
with `start + delay` against the leader's unchanged `end`, and notes past that end are dropped).
So a candidate with a larger delay presents FEWER notes to be faulted, and scores better for it.
Nothing in the grid prices the music that was dropped.

That makes two faults one workstream:

- the ranking is a fault-count minimisation over a musical choice (this finding), and
- the thing being ranked is a mutilated render (#0500).

Fixing the span arithmetic without fixing the ranking leaves a chooser that now sees MORE notes and
therefore more faults, and will prefer whichever seat still hides the most. Fixing the ranking
without the span leaves it choosing between clipped candidates. **Treat #0466 and #0500 as one
piece of work**, in that order: the span first (so the candidates are honest), then the ranking
(#0464's "one decision for the pair", whose ranking blind Bob settled after its first design was
refused).

## MEASURED AGAIN, 2026-09-21: there IS a plan, it says what Bob asked for, and nothing reads it

The finding's own second question -- *"whether the invention's register ledger (R2 in the trace)
is read by entries and episodes at all"* -- is answered: **no**. `plan.register_script` has exactly
one consumer in the tree, `register_trace.trace_realized_register`, a post-render diagnostic. The
invention is the one imitative genre carrying a register artefact (`register_slice: inventions`), so
its frame is drawn, its script solved, its ledger built and validated, its table traced -- and the
seat reads `arc_planner.register_target` instead.

**The gap, measured on `invention C/1000` (master `4b298ca8`), both halves from its own `.trace`:**

| | planned (`R2`) | realised (`R3` / the `.note`) |
|---|---|---|
| upper voice, bars 4-12 / 14-19 / 22-27 / 30-35 | 72 / 67 / 62 / 72 | ~72 throughout -- the planned descent never happens |
| inter-hand gap, opening notes | **24 semitones, every bar** | **5 to 36** |
| realised median vs its own planned target | -- | mean **7.73** semitones off, max 21, over 56 bar-voices |
| sounding bar-voices with no planned target at all | -- | **17 of 73**, every one a counter-line |

So Bob's *"Nothing keeps the gap between the hands steady ... I hear no plan in the register"* is
literally true of the realisation and literally false of the plan. The piece has a register plan that
holds the hands two octaves apart and walks them down through the journey; the music misses it by
more than half an octave on average and swings its own gap over thirty-one semitones.

The last row is the structural half: an entry span placed only `(e.lead_voice,)`, so the plan had
**nothing at all** to say about the second hand at an entry bar -- which is precisely the gap this
finding is about.

## What landed, and what it does NOT do

`#0514` (the pair covered, the window stated as the material's real extent, the apex ceiling priced),
`#0517` (the dark regime reports instead of refusing). Both are plan-side and BYTE-INERT -- twelve
inventions compose identical to master, verified by hash.

**The seat still does not read the plan.** That is S4, and it is now blocked on two things this work
measured rather than assumed:

- **#0515** -- the episode span is still the S1 placeholder, so entry and episode compare across two
  different conventions and the chain lands an octave apart at their seam (8 rows over 12 pieces).
  Seating entries from a plan whose neighbours are fiction is the whack-a-mole this finding exists to
  avoid. **S3 first; the staging was right and now there is a measurement saying so.**
- **#0516** -- one hand carries three different apexes (the arc's 78, the instrument's tessitura 84,
  the frame's drawn 85) and six entry lines sound above the drawn one. An entry seated at a
  ceiling-breaching target would put the breach in the notes.

## The pre-code analysis S4 owes, done

`register_authority.md` S4 requires, before any deletion, an analysis of what `_search_anchor_grid`
buys BESIDES register. It buys four things:

1. **The stretto/mirror DELAY.** `delay_candidates` x the realised fault count is the only in-context
   clang gate on a subject-vs-itself overlap, and nothing in frame/script/ledger sees it. **KEEP** --
   the delay dimension survives; only the octave dimensions go.
2. **The E010 residual-fault report** ("no candidate is fault-free; keeping the least-faulty"). KEEP,
   reworded: it becomes "the planned seat renders with N faults".
3. **`crossing` / `muddy` / `inverted`.** All three price register OVERLAP, so the plan replaces them
   -- and `inverted` guarded specifically against the grid seating the lead an octave down via
   `lead_drop`, which no longer exists once the octave comes from the plan. Its cause goes with it;
   that the plan never inverts the pair is `plan_invariants_register._pairs`, which already exists.
4. **The seat ledger's `reused` term.** With one planned seat per entry there is nothing to spend, so
   two same-key same-treatment entries WILL plan the same seat. That is not a defect to design around
   -- a return to the same register is what a return IS, and the variety belongs to the treatment and
   the episode between. The ledger's warning stays as the falsifiable half, and it will fire more.

## THE CORPUS REFUTES THIS FINDING'S PREMISE (2026-09-21, #0521)

`data/mined/inventions/register_frame.yaml` has carried the answer since S0 and nothing read it.
Per movement it records `gap_q`, the per-bar `(upper - lower)` p10/p50/p90 of Bach's two hands:

| | p10 | p50 | p90 | within-piece spread |
|---|---|---|---|---|
| **Bach, 15 two-part inventions** | **10.8** | **18.0** | **25.1** | **13.9** |
| **master, 12 composed inventions** | **10.3** | **17.5** | **23.3** | **12.5** |

Same basis both sides (`tools/probe_hand_gap.py`). **Master already reproduces Bach's whole
distribution to within a semitone at every quantile, spread included.** Bach's own gap swings
about fourteen semitones inside a single piece -- BWV 772 from 8.2 to 22.1, BWV 776 from 7.5 to
28.7.

**So "nothing keeps the gap between the hands steady" asks for something Bach does not do, and
our gap is not less steady than his.** This finding's whole premise -- that the lurch is a defect
and a register plan should remove it -- does not survive the measurement.

What Bob hears is real, but it is not the gap's distribution. It is that our hands never CROSS and
never share compass (zero crossing bars in thirty-seven, 85% of verticals an octave or wider),
which is a property of the LINES. He named the cause himself, twice, unprompted: *"the two hands
are being written against a shared chord rather than against each other"*, and *"the subject
contains one conjunct step in ten notes ... the line has to be able to sing first."*

And the built fix makes the measured thing worse: seating the entries from the plan moves every
quantile 2-3 semitones wider (#0520). The root is #0521 -- the frame mines the joint gap and the
DP places each voice from its own marginal, and two marginals cannot reproduce a joint
distribution.

**Disposition:** left open, but what it asks for has changed. It is no longer "steady the gap". It
is #0521's target -- reproduce `gap_q` from the plan rather than from the fault count -- and
#0521 is where that work belongs.


## Resolution — SUPERSEDED by #0521 (2026-09-21)

No code. Closed terminal because the measurement above refutes the premise outright and the
work it now asks for belongs to another finding, which is what `superseded` is for.

`tools/probe_hand_gap.py` reads Bach at p10/p50/p90 10.8 / 18.0 / 25.1 and master at
10.3 / 17.5 / 23.3 -- inside a semitone at every quantile, within-piece spread included. So
"nothing keeps the gap between the hands steady" asks for something Bach does not do. The
built fix (#0520, `s/w5-entryseat`) moves every quantile 2-3 semitones WIDER and is marked
do-not-merge.

What survives is stated in #0521: the frame mines the JOINT hand gap and the DP places each
voice from its own MARGINAL, and two marginals cannot reproduce a joint distribution. The
falsifiable target lives there (`gap_q` from the plan, within about a semitone of the slice's
own), not here.

This finding's body is kept verbatim as the record of the eight commits of analysis that
reached that conclusion; it is archived, not deleted, and `FindingStore` still resolves `#466`.
