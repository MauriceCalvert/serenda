---
id: 404
slug: quality-route-draws-a-bar-long-seventh-at-the-per-chord-row-rate
severity: medium
disposition: superseded
scope: realizer.spun_peer, realizer.spun_dialogue, realizer.spun_peer_change
rules: [D018]
blocked_by: []
---

# The quality route draws a bar-long seventh at the per-chord-ROW rate

Filed 2026-09-16 from three blind Bob reads of the toccata-prelude line (prelude break plan step B1a,
`toccata_prelude` seeds 1–3), one complaint common to all three and not the new texture's own:

- C/2: *"every one of the 22 downbeats is a seventh chord — the cell always arpeggiates 3–5–7 over
  the bass root (Cmaj7, Bø7, G7, Dm7, E7 …). A plain tonic triad never falls on a strong beat;
  hence nothing lands."*
- G/3: *"the figure is always a triad a third above the bass root, so every half-bar is a seventh
  chord — Gmaj7 on the downbeat of a G-major prelude … A chain of sevenths, never a plain root
  triad: lush, un-baroque, and why nothing settles."*
- G/1: *"every bar outlines root–third–fifth over a root bass"* (the one seed whose cell does not
  reach the seventh).

The grid is the `prelude`'s own (the toccata line changes only the second voice), so this is a
`prelude` fault too.

## Problem

`planner/harmonic_planner_resolve._resolve_diatonic` draws each diatonic slot's quality with
`quality_draw.draw_quality(degree, mode, …, span=proto.end - proto.start)` from
`data/mined/_corpus/chord_quality.yaml`, whose rows are `P(quality | degree, mode)` **per chord
ROW of tHarmony** — 9,791 rows over the 96 preludes. On a device-schedule prelude every slot is a
bar (`body_max_root_run: 1`, one chord per bar, `slots_per_bar` 1 at every link), so the draw is
made once per BAR-long chord, and `MIN_SEVENTH_SPAN` (¾ of a whole note) never gates it in 4/4.

The mined row for the major tonic reads `major 0.45, dom7 0.26, major7 0.21` — a seventh on the
tonic in 47 % of its ROWS. In Bach those seventh rows are mostly SHORT: a passing V7 or a
suspended maj7 lasting a beat inside a bar whose governing chord is the triad. Applying the
per-row rate to a bar-long chord stamps the seventh on the whole bar; the figure's
`chord_snap_offsets` then lands the running cell on the seventh as a chord tone all bar long, so
the ear hears a maj7 or dom7 on the downbeat where Bach has a triad with a transient seventh.

## Repro

```
compose.cmd --genre prelude --seed 2 --out output\f0404          (or --genre toccata_prelude)
```
Read the `.mxl` chords band or `result.plan.harmonic_grid` slot qualities: count the bars whose
drawn quality is a seventh, and the opening bar's. Bob's reads above name them.

## Impact

Perceptual: the tonic never "lands" (three blind reads); the toccata line's fixed root-per-beat
bass makes it more audible than the dialogue did, but the prelude carries it too.

## Fix sketch (root, not symptom)

Mine the quality against the grain it is drawn at. Two candidate populations, one measurement to
decide: `P(quality | degree, mode, row span >= one bar)` (rows long enough to be a bar's chord —
if the seventh share on the tonic drops to Bach's bar-long rate, draw from that table on a bar
slot), or keep the per-row table and let a drawn seventh be a WITHIN-bar event (a second half-bar
slot carrying the seventh, which is the break plan's half-bar clock, step B3). Not a cap on
sevenths, not a per-degree veto (a knob).

## A SECOND consumer, not named above (2026-09-16)

This finding names the prelude and the toccata-prelude. Since `f836b351` there is another:
`composition_model/imitative.py` passes `quality_context(...)` when the brief sets the genre opt-in
`draw_chord_quality` (#0384, the invention in a minor key; no shipped genre sets it yet, so nothing
in the product changes until one does). Whichever population the regrain picks, it must be measured
against BOTH grains -- the prelude's one-chord-per-bar device schedule and the invention's ~61 slots
over 37 bars -- or the fix lands for one consumer and misses the other.

The invention shows the same defect from the other side. There `MIN_SEVENTH_SPAN` (3/4 of a whole
note) gates nearly every slot, so the per-row rate produces sevenths on only 5-10% of slots where
the mined rows read 26-59% per degree (#0384's P2 failure). One table, drawn at two grains, is
wrong in opposite directions: bar-long sevenths in the prelude, almost none in the invention. That
is the single root -- the table is not conditioned on the span it is drawn for -- and it argues for
the first candidate population (condition the mine on row span) over the second.

Also relevant to the ear evidence here: #0384's blind A/B of the invention draw had Bob pick the
PLAIN side on both pairs, and his stated reasons were texture faults in the drawn side (a two-beat
dropout, then four consecutive double octaves before the final entry), not chord colour. Two pairs,
medium confidence -- evidence, not a verdict.

## Operator ruling 2026-09-21

**MEASURE BY CHORD LENGTH.** Condition the mined chord-quality table on how long the chord lasts,
and draw a bar-long chord only from Bach's bar-long chords.

The root is named in the finding: we copy his RATE of seventh chords without noticing that his are
brief passing ones while ours last a whole bar. The same table is currently wrong in opposite
directions in two genres -- too many sevenths in the preludes, too few where the invention opts in
-- and only conditioning on duration fixes both.

REFUSED, so it is not re-proposed: pushing the seventh into the back half of the bar. It depends on
the half-bar clock, which is not built, so it would park this behind the prelude break plan.

Consequence, accepted: prelude and toccata-prelude chord colours change on most bars. Ear check
after, as verification.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.

## Measurement 2026-09-21 — THE RULED FIX IS REFUTED, AND THE ROOT IS NOT IN THE QUALITY ROUTE

A drain session took the ruling above to code, measured Bach first, and stopped: the ruling's stated
reason is false, the fix it prescribes moves the surface the WRONG WAY, and the sevenths Bob heard
were never drawn. Nothing was changed in the engine. Two probes carry the numbers.

### 1. Bach's seventh RATE does not fall with chord length. His PLACEMENT does.

`tools/probe_chord_span_quality.py` over the `preludes` slice — the same 96 movements
`mine_chord_quality.py` builds the table from — 9,791 `tHarmony` spans. Bands are whole-note spans,
never bars (a 4/4 bar is 1.0, a 3/4 bar is 0.75):

| span <= | quality is a 7th | 7th AT ONSET | root AT ONSET | triad 3rd AT ONSET |
|---|---|---|---|---|
| 0.125 | 1205/2603 **0.463** | 622/1205 0.516 | 2133/2603 0.819 | 921/1398 0.659 |
| 0.25  | 3243/5083 **0.638** | 1432/3243 0.442 | 3254/5083 0.640 | 1209/1840 0.657 |
| 0.5   | 831/1335 **0.622**  | 286/831 0.344  | 907/1335 0.679  | 327/504 0.649 |
| 0.75  | 218/358 **0.609**   | 49/218 **0.225** | 263/358 0.735 | 86/140 0.614 |
| 1.0   | 152/245 **0.620**   | 38/152 **0.250** | 156/245 0.637 | 62/93 0.667 |
| >1.0  | 106/167 **0.635**   | 17/106 **0.160** | 123/167 0.737 | 26/61 0.426 |

**The negative result, recorded because it is the finding:** the seventh-quality share is FLAT across
span — 0.463 at an eighth, 0.635 beyond a whole note, no band below 0.46. The ruling's premise, *"his
are brief passing ones while ours last a whole bar"*, is false **as a statement about the rate**. On
the major tonic the plain triad's share actually FALLS with length: 0.59 (<=0.125) -> 0.45 (<=1.0) ->
0.18 (>1.0), with `dom7` and `major7` taking the difference.

So conditioning the table on length **inverts the intent**. A 3/4 prelude bar (span 0.75) would go
from 0 drawn sevenths today to Bach's 0.609; a 4/4 bar from 0.47 on the pooled tonic row to 0.620 on
the marginal. The ruled fix adds sevenths where three blind reads asked for fewer.

**What IS length-dependent is where the seventh SOUNDS.** At onset it falls 0.516 -> 0.442 -> 0.344 ->
0.225 -> 0.250 -> 0.160, while in the SAME spans the root holds 0.64-0.82 and the triad third 0.61-0.67.
Only the seventh falls. Bach's bar-long seventh chord does not state its seventh on the downbeat —
38/152 at a bar, 17/106 beyond one — which is Bob's sentence exactly, and it is a fact about
REALISATION, not about the draw.

### 2. The sevenths Bob heard are not drawn. Four of six seeds draw NONE.

`tools/probe_prelude_downbeat_seventh.py`, master, `toccata_prelude` and `prelude` at C and G, the
finding's own repro seeds. "Drawn" is `len(HarmonicSlot.chord_pcs) >= 4` read from
`result.plan.harmonic_grid`; the other two columns are the upper voice against the slot's own root.

| piece | metre | slots | drawn 7th | upper voice sounds a 7th | upper voice OPENS on the 3rd |
|---|---|---|---|---|---|
| toccata_prelude C/1 | 4/4 | 31 | 12/31 0.39 | 29/31 0.94 | 27/31 0.87 |
| toccata_prelude C/2 | 3/4 | 25 | **0/25 0.00** | 20/25 0.80 | 21/25 0.84 |
| toccata_prelude C/3 | 6/8 | 25 | **0/25 0.00** | 1/25 0.04 | 21/25 0.84 |
| toccata_prelude G/1 | 4/4 | 31 | 12/31 0.39 | 27/31 0.87 | 28/31 0.90 |
| toccata_prelude G/2 | 3/4 | 25 | **0/25 0.00** | 20/25 0.80 | 22/25 0.88 |
| toccata_prelude G/3 | 6/8 | 25 | **0/25 0.00** | 1/25 0.04 | 21/25 0.84 |
| prelude C/1 | 3/8 | 31 | **0/31 0.00** | 24/31 0.77 | 21/31 0.68 |
| prelude C/2 | 3/4 | 25 | **0/25 0.00** | 19/25 0.76 | 18/25 0.72 |
| prelude C/3 | 4/4 | 37 | 4/37 0.11 | 11/37 0.30 | 22/37 0.59 |

Pooled over the six `toccata_prelude` pieces: **24 of 162 slots draw a seventh (0.15)**, against
**98 of 162 sounding one (0.60)** and **140 of 162 whose upper voice opens on the third (0.86)**.
C/2 draws ZERO and sounds twenty. The relation is not merely weak, it is absent: C/3 draws 4 and
sounds 11 while C/2 draws 0 and sounds 20.

**A draw that produces no sevenths cannot be the cause of a chain of sevenths.** The Problem section's
mechanism — the per-row rate applied to a bar-long span, with `MIN_SEVENTH_SPAN` "never gating it in
4/4" — holds only in 4/4, and 4/4 is 2 of the 6 toccata seeds; in 3/4, 3/8 and 6/8 every slot is at or
under `MIN_SEVENTH_SPAN` and the gate zeroes the draw entire.

### 3. Where the root actually is

G/3's own words name it: *"the figure is always a triad a third above the bass root."* Measured, the
upper voice opens the slot on the third in **140 of 162** slots. `realizer/spun_cell.py:80` is the one
source: the upper figure's rotation base IS the third (*"third for an upper figure (the ONE source both
ladders read)"*), and `chord_snap_offsets` / `_snap_to_chord_tone` then offer the chord's own seventh
as an equal strong-beat target (`planner_authority.md` §11.7a, §11.10 — a deliberate, measured change).
A broken chord built upward from the third over a root bass spells 3-5-7 whatever the planner planned,
and states it at the downbeat, which is the one thing Bach's long chords do not do (0.250 / 0.160 above).

**This finding's scope moves to `realizer.spun_cell`.** The symptom (three blind reads, unchanged) is
live; the title names a mechanism the measurement removed.

### 4. What must NOT be done next

- **Do not condition the quality table on chord length as a fix for this symptom.** It is measured
  above and it goes the wrong way. (Conditioning the table is still the right answer to a DIFFERENT
  question — see item 5 — but it is not this finding's fix and it is ear-gated.)
- **Do not cap or veto sevenths per degree.** The finding said so already and the corpus agrees:
  Bach's rate is 0.46-0.64 at every length.
- **Do not push the seventh into the back half of the bar** — already refused by the operator (it
  depends on the unbuilt half-bar clock).

### 5. The one real defect this exposed, and why it did NOT land today

`MIN_SEVENTH_SPAN` (3/4) is an authored cliff with no corpus support, and it makes the quality drawn
depend on the METRE — which contradicts the 2026-08-24 operator ruling quoted in `draw_quality`'s own
docstring (*"the same notes barred 6/8 or 2/4 are the same notes, so rebarring cannot change the
quality drawn"*). Rebarring a prelude 4/4 -> 3/4 takes it from 12/31 drawn sevenths to 0/25. Bach plays
a seventh in **5,497 of the 9,379 spans at or under 0.75 (0.586)** — 95.8% of his prelude spans — where
we draw none.

It did not land because its only live consumer is the prelude family, where it ADDS sevenths, i.e.
more of exactly what three blind reads refused. It is ear-gated behind item 3's figure work, not
ahead of it.

**The 2026-09-21 operator ruling above is SUPERSEDED BY MEASUREMENT and must not be implemented as
written.** It is left in place so the refutation reads against it.

## Measurement 2026-09-21 (second drain session) — THE ADDED TONE IS NOT A SEVENTH, AND THE DIMINUTION RULE IS MISSING

A second drain session took the finding at its new scope (`realizer.spun_cell`), measured Bach and
three of the finding's own repro seeds with ONE classifier, and stopped. Section 3's named mechanism
— *"a broken chord built upward from the third over a root bass spells 3-5-7"* — is REFUTED as the
route the extra tone takes. What the same measurement DOES find is a rule this module's own docstring
claimed and the code has not had since 2026-07-13. No engine behaviour was changed; the docstring was
repaired and the probe committed (`tools/probe_skip_chordtone.py`, both sides, one classifier).

### 1. Bach obeys the passing-tone rule; the share is not flat, and the contrast is not circular

`tools/probe_skip_chordtone.py --bach`, the `preludes` slice (the same 96 movements the quality table
is mined from), every note against the `tHarmony` span its onset falls in, classified by the corpus's
own `tNoteDeco.leap_or_step` (step iff |interval| <= 2 semitones). `mel_doubt` at either end ABSTAINS,
so the denominators are decided notes. **56,948 decided notes.**

| approached -> left | is a chord tone of its span | share |
|---|---|---|
| leap -> leap | **15662/16585** | **0.944** |
| step -> leap | 7865/8585 | 0.916 |
| leap -> step | 7292/8466 | 0.861 |
| step -> step | **15799/23312** | **0.678** |
| pooled | 46618/56948 | 0.819 |

`tHarmony` is FITTED to his notes, so the pooled 0.819 is partly the identifier succeeding and must
not be read as a target. **The within-Bach contrast is not circular** — the identifier does not choose
which notes a line leaps into — and it is the load-bearing number: **+0.266 between leap->leap and
step->step.** A note reached and left by a skip is a chord tone; a note walked into and out of by step
is free. That is `data/mined/preludes/figure_recipes.yaml` from the other side, where `F.arpeggio` reads
`chordtone_pct: 100` (8994 notes, 93 pieces) against `F.scale`'s 49.

### 2. Ours, same classifier, the finding's own seeds

Upper voice against `result.plan.harmonic_grid` (never the trace or the chord band — both are prose).

| piece | metre | leap->leap | step->step | pooled |
|---|---|---|---|---|
| `toccata_prelude` C/1 | 4/4 | 32/45 0.711 | 155/265 0.585 | 220/415 0.530 |
| `toccata_prelude` C/2 | 3/4 | **1/15 0.067** | 18/68 0.265 | 86/187 0.460 |
| `toccata_prelude` C/3 | 6/8 | 189/230 0.822 | 3/7 0.429 | 199/245 0.812 |
| pooled | — | **222/290 0.766** | 176/340 0.518 | 505/847 0.596 |

Read honestly, seed by seed, because it is NOT uniform: C/3 separates its leaps from its steps MORE
sharply than Bach (+0.393), C/1 half as sharply (+0.126), and **C/2 INVERTS the rule (-0.198)** — its
leaps are less consonant than its steps. C/2's leap n is 15 because a scalar cell has few leaps; the
share is thin evidence, the SIGN is not.

### 3. The refutation: 0 of 68 of the figure's skip-bounded off-chord notes is a seventh

Pooled over the three seeds, **68 leap->leap notes are off the slot's chord and NOT ONE of them is a
seventh above the slot root (0/68, 0.000).** By semitone above the root they are
`{1: 8, 2: 28, 5: 13, 6: 5, 8: 4, 9: 10}` — seconds, fourths, tritones and sixths.

So the figure does not arpeggiate to the seventh, and "the cell always arpeggiates 3-5-7" is the ear's
reading of the sound, not a description of the route. Where the off-chord SEVENTHS actually are is the
step-bounded classes: C/1 step->step 47/110 (0.427) at 10-11 semitones, step->leap 7/32, leap->step
11/40; C/2 step->step 18/50.

**That is the decision-relevant negative result.** The heard seventh is a step-approached, step-left
note — the one class Bach himself leaves off the chord 32% of the time. No consonance rule can remove
it without departing from him, so the lever is not a per-note veto on the seventh. Section 4's three
prohibitions stand and this adds a fourth.

### 4. What IS missing, and why it cannot be put back here

`spun_cell`'s module docstring asserted, from 2026-07-12 until this session, that the walk snaps
*"every strong onset -- and every note reached or left by a skip -- to the nearest chord tone, so ...
only a true passing tone (step in AND out) sounds off the chord"*, and that the walk *"mirrors
surface.melody_fill._head_positions"*. **Both claims were false for 71 days.**
`melody_fill._head_positions` still implements exactly that rule; `spun_cell._cell_positions` lost it
on **2026-07-13**, when the operator refused re-snapping the figure (option 2: snapping a fast spun
cell flattened the subject into a chord-tone arpeggio and collided adjacent notes into a stutter).
The docstring is now repaired to say so.

One clause of the rule survives — `spin_bar_figure` snaps a note on a STRONG beat that is at least an
eighth long, on the device_schedule elaboration path alone — and **it is structurally inert on this
texture.** A statement opening is an anchor, an anchor is already a chord tone, and in a metre with one
accent per bar (`is_strong_beat_onset`: 3/4 and 3/8 mark the downbeat alone) the bar's only strong beat
IS the opening, so there is nothing to pull. C/2 is 3/4; its leap->leap share is 0.067.

The refusal that removed the rule is well founded and is reproduced by arithmetic: on a triad
(`chord_snap_offsets` = {0, 2, 4}) a cell walking thirds from the third gives offsets 2, 4, 6, 7, and
`_snap_to_chord_tone` rounds 6 up to 7 — the same pitch as the note that follows it. That is the
stutter, exactly. **Do not rebuild the skip-snap.**

### 5. The root, stated as arithmetic, and it is outside this finding's scope

A `GestureCell`'s intervals are **DIATONIC SCALE steps**, and the rotation transposes the cell by a
DIATONIC anchor. Transposing a chord-shaped cell therefore changes WHICH chord its skips spell. Bach
re-fits the arpeggio to the chord; we move the arpeggio and keep its shape.

Worked, `output/f0404/toccata_prelude_C_2.note` bar 1 (3/4, C major, bass C3-E3-G3): the upper voice
is E4 F4 G4 E4 F4 A4 C5 | B4 A4 — offsets 2,3,4,2,3,5,7 then 6,5. Its one skip-bounded note is **A4,
leapt into from F4 and out of to C5: an F-major arpeggio sounding over a C harmony.** Six of the seven
degrees sound in the bar. Nothing is wrong with any single note; the bar does not project a chord, and
that is "nothing lands".

The only levers that reach this are: (a) draw a cell whose literal walk from its anchor lands on the
slot's chord — `composition_model/device_schedule_cells`, i.e. the figure/cell campaign, NOT
`realizer.spun_cell`; or (b) re-fit the cell to the chord as it transposes, which is the re-snap the
operator refused. **Nothing inside `realizer.spun_cell` reaches it**, and neither does
`planner.quality_draw` (section 2 of the previous measurement: C/2 draws 0 sevenths and sounds 20).

### 6. Left open, and what it now needs

The symptom is live and unchanged (three blind reads). The scope line is now wrong in the same way the
title was: the fix is in the CELL DRAW, not in `realizer.spun_cell`, and not in the mine. What is owed
is a ruling on (a) — whether a drawn cell must be screened against the chord it will be spun over —
and it belongs with the figure work, where #0513 has just landed the same shape of answer for the
cello prelude (draw one figure and hold it). Item 5 of the previous measurement (`MIN_SEVENTH_SPAN`
makes the drawn quality depend on the metre, against the 2026-08-24 ruling) is UNCHANGED and still
correctly withheld: it adds drawn sevenths, and a drawn seventh becomes a rotation rung, so it is more
of what three blind reads refused.


## 2026-09-21 PARKED on the operator -- `assignee: operator`, same fork as #0415

Set by the overnight drain. Section 6 above already says what is owed is a RULING, not code, and
this makes the queue say it too: the finding was sitting in READY where it read as workable.

**Bob cannot discharge this.** He has refused the symptom three times and that is the evidence,
not the answer; choosing whether a drawn cell may be re-fitted is a design decision. Delegating
the ear to Bob did not delegate judgement.

**It is the SAME question as #0415** -- put them to him together, because one sentence closes
both:

> May a drawn `GestureCell` be re-fitted to the chord it is spun over, or screened against that
> chord at the DRAW, accepting the cost the 2026-07-13 and 2026-08-05 rulings were made to avoid?

#0415 measures the cell not CHANGING (two bars on one chord and seat are byte-identical by
construction; Bach's returning bar is new material in 157/161 pairs). This finding measures the
cell not FITTING (leap-bounded notes are chord tones 15662/16585 = 0.944 in Bach against
15799/23312 = 0.678 step-bounded; ours 1/15 in `toccata_prelude` C/2). Two symptoms, two corpora,
one invariance.

**Still correctly withheld, and not part of the question**: item 5 (`MIN_SEVENTH_SPAN` makes the
drawn quality depend on the metre, against the 2026-08-24 ruling). It ADDS drawn sevenths, and a
drawn seventh becomes a rotation rung -- more of exactly what three blind reads refused.

**Do not compose for this finding.** The measurement is taken (`tools/probe_skip_chordtone.py`)
and the docstring lie that hid it for 71 days is corrected on master.

## OPERATOR RULING 2026-09-22 -- SCREEN AT THE DRAW (the #0415 fork, which closes this too)

**BUILT AND REFUTED IN BOTH WIRINGS the same day -- read #0415's "THE SCREEN WAS BUILT" section before touching this.** The screen reaches the faulty half of the population (within-statement leap-bounded chord tones 0.616 -> 0.919 against Bach's 0.944) and has a degenerate maximiser -- octave displacement -- which collapses the figure onto #0508's refused octave-snap cell. One small question is owed to the operator: should an octave count as a leap for this screen? Build preserved at `237245a7a`, unmerged.

**A drawn `GestureCell` is SCREENED against the chord it will be spun over, at the DRAW, and never
bent.** The full ruling and its reasoning are recorded in #0415, which was put to him as one fork
covering both findings.

**Why it reaches this finding.** #0404's symptom is that a bar's figure does not project its own
chord -- Bach's leap-bounded notes are chord tones **15662/16585 (0.944)** against our
**15799/23312 (0.678)**. That is an admission test on a drawn cell, not a repair of a spun one, so
the screen is the mechanism this finding needed all along.

**It supersedes this finding's own 2026-09-21 ruling**, which was MEASURE BY CHORD LENGTH and was
taken to code and refuted in place: the drain session measured Bach first, found the ruling's
stated reason false and its prescribed fix moving the surface the wrong way, and stopped without
changing the engine. That section stays as the record; it is not the live direction.

**READY FOR CODE**, with #0415, in `composition_model/device_schedule_cells`.

## Progress 2026-09-22 (drain triage) -- THE RULED SCREEN WAS BUILT AND REFUTED; THIS FINDING IS NOW ABOUT THE SECOND VOICE, AND ITS SCOPE LINE IS WRONG

**Do not start work from the head, the title, the `scope:` line, or the "READY FOR CODE" sentence
immediately above this one.** All four name mechanisms that are now built and refuted. What is
live is a cause none of them touches: on the `prelude` the SECOND voice is under no obligation to
sound a chord tone of the slot the figure is spun over, so the two voices can spell different
chords in the same bar. Nobody has measured that, and it must be measured before any fourth
mechanism is proposed.

### The head is dead in source, and so is every rescope after it

- **Head (the quality draw).** `src/planner/quality_draw.py:180-183` adds `SEVENTH_QUALITIES` to
  `hard_vetoed` whenever `span <= MIN_SEVENTH_SPAN`, and
  `src/common/constants_harmonic_grammar.py:237` sets `MIN_SEVENTH_SPAN = Fraction(3, 4)`. A
  device-schedule bar in 3/4 (0.75), 3/8 or 6/8 is at or under it, so no seventh can be drawn at
  all -- which is this finding's own probe table above (4 of 6 toccata seeds 0/25 drawn against
  20/25 sounding).
- **First rescope (`realizer.spun_cell`).** Refuted above: 0 of 68 skip-bounded off-chord notes is
  a seventh.
- **Second rescope (SCREEN AT THE DRAW, the 2026-09-22 ruling in the section immediately above).**
  Built the same day in both wirings and refuted in both; rebuilt octave-blind after the
  operator's refinement and refuted again by its QUANTIFIER (a real arpeggio thrown out for
  failing 1 window of 42, while octave snaps and neighbour figures pass vacuously). Numbers in
  #0415, sections *"THE SCREEN WAS BUILT"* and *"SECOND BUILD"*.
- **Third mechanism (drop unclean anchors at the rotation).** Built, works, free -- within-statement
  leap-bounded chord tones 0.616 -> 0.657 against Bach 0.943, i.e. 0.041 of a 0.327 gap -- and blind
  Bob on the piece it moved most (`prelude Bb/4`) did not confirm the target fixed. #0415, *"THIRD
  BUILD"*.

**So the ruling recorded above is DISCHARGED BY BUILD, not pending.** The sentence *"READY FOR
CODE, with #0415, in `composition_model/device_schedule_cells`"* is stale and commands a refuted
build; `workflow/continue_code_drain.md:18` item 1 still advertises the same thing and is stale in
the same way. The front matter's `scope: composition_model.device_schedule_cells,
realizer.spun_cell` names the two modules the measurements have each removed.

### Where the code is -- both WIP builds are on MASTER'S HISTORY and reverted, not on a branch

Recorded precisely because #0415 says "held, unmerged" and that reads as a branch. There is no
branch. Both commits are ancestors of `master` and both were reverted by a later master commit,
so `git show <sha>` is the only way to get the code back:

    237245a7a  the chord-statement screen (wiring b): spun_seat.clean_anchors + device_schedule_seat
               REVERTED by 0ff61f249 (-122 spun_seat.py, -26 device_schedule_seat.py)
    cb8516a60  spun_anchor_states.kept_anchors (93 lines) + spun_bar / spun_cell wiring
               REVERTED by d4898ef2c (file deleted)

Verified at master's tip: `src/realizer/spun_anchor_states.py` does not exist, and
`grep -rn "kept_anchors|clean_anchors" src/ tools/` returns nothing. What DID land and stays:
`common.constants_piece.LEAP_OR_STEP_SEMITONES` (L017, `0ff61f249`), `tools/probe_skip_chordtone.py`
printing both octave-counting and octave-blind Bach readings with its import NameError fixed
(`dcf112c79`), and `spun_cell`'s repaired module docstring (`f508c6d85`).

### The live cause, verified in source though not yet measured on a piece

Bob's fourth read (`prelude Bb/4`, quoted in #0415): *"The cause is twofold -- a static figure with
a moving bass (1, 4, 12)."* That is checkable in the ranking, and it checks out.

`prelude` pins `contract: swap_dialogue` (`data/genres/prelude.yaml:50`,
`common/constants_two_voice_contract.py:17`), so its second voice is `realizer/spun_peer`.
`_band_candidates` (`spun_peer.py:130-137`) admits **every diatonic position** in
`base_pos +/- _PEER_BAND` (an octave either way) and scores each by
`_consonance_rank(fig_midi - m)` -- the interval **against the figure note**, never against
`slot.chord_pcs`. Chord membership enters the sort key in exactly two places: `root`
(`spun_peer.py:220`, `(pos - base_pos) % 7 == 0` -- an octave of the seat) and `states_want`
(`spun_peer.py:226`), and `want` is `quality_tone_pcs`, which is **EMPTY on a plain triad**
(`src/theory/chord_spelling.py:65-80`). The non-pinned strong-beat key is
`(tier, cons, clear, in_window, states_want, approach, persist, step, contrary)`
(`spun_peer.py:280`) and the weak-8th key `(tier, melodic, clear, ...)` (`spun_peer.py:282`) --
**neither contains `root`.** The root obligation reaches ONE onset per bar: `window_root_pin`
returns a pin only for a window that starts its bar on the peer path (`spun_request.py:106`), and
even there `root` sits third, under `cons` and `clear` (`spun_peer.py:271`). Every other peer
onset in the bar is free to be foreign to the slot as long as it is consonant with the figure --
which is how a Bb figure over a walking G-A-Bb bass makes beat 1 sound like G minor.

**The contrast that localises it:** the HELD second voice cannot do this. `_ranked_support_positions`
builds its candidate list by iterating `_SUPPORT_OFFSETS = (0, 2, 4)` (`spun_support.py:105`,
`spun_cell.py:67`) -- the slot root's own diatonic triad, by construction -- and
`spun_leapbass.py:28,88` reuses that same authority. So the `toccata_prelude`
(`contract: fixed_leaping_bass`, `data/genres/toccata_prelude.yaml:24`) has a chord-constrained
bass and the `prelude` does not. Any measurement of this cause must report the two contracts
SEPARATELY; a pooled number would average a voice that cannot fail with one that can.

### The smallest correct next step -- a measurement, not a mechanism

Extend `tools/probe_skip_chordtone.py`'s `ours_tallies` (line 138; it already reads
`result.plan.harmonic_grid.slots` and already filters `n.voice == _UPPER_VOICE`, line 52) to tally
the LOWER voice's chord-tone share against the same slots, pooled AND at the slot onset, on the
six prelude seeds -- **Bb/4 first**, the piece Bob diagnosed. Compose with `--workers 1`:
`compose_run.py`'s pool reported 5 of 8 seeds FAILED when they had not (#0415, *"Two instrument
faults this cost"*). Only after that number exists may a mechanism be proposed, and the obvious
candidate -- a chord-membership term in `_ranked_peer_positions`' non-pinned keys, under `cons`
and `clear` -- must be predicted against the number first, because the peer's freedom to leave the
chord is what makes it a counter-line rather than a second support.

### What must not be re-proposed

The three prohibitions in section 4 above stand (do not condition the quality table on chord
length; do not cap or veto sevenths per degree; do not push the seventh into the back half of the
bar), and section 3 of the second measurement adds a fourth (no per-note veto on the seventh --
the heard seventh is step-approached and step-left, the one class Bach himself leaves off the
chord 32% of the time). This section adds three more, all refuted BY BUILD above: **no fourth
cell-draw screen, in any wiring; no anchor-rotation variant; and no "the bass must state the root
at the chord change"** -- the last because #0415's anchor build already measured the rotation's
reachable set as the three rungs nearest the seat (two clean anchors in 23 of 38 rotations, one in
12, none in 3), so a root obligation on every change has nowhere to go that the seat does not
already reach.

Adversely coupled, by construction: the rotation exists so consecutive statements open on
different chord tones, which is **#0415's** defect. `cb8516a60` had to floor at
`_MIN_ROTATION_ANCHORS = 2` for exactly that reason. Any lever that makes the figure state its
chord harder buys this finding by reintroducing #0415.

### Blocker

Not engineering. The symptom is ear-gated and Bob has refused it four times (three blind reads
2026-09-16, plus the `prelude Bb/4` read on the anchor lever), and under the fault-scoping rule a
metric gain that does not fix the named fault is not a pass -- which is where all three built
mechanisms died. The owed measurement above is not ear-gated and may be taken now.

## Progress 2026-09-22 (the owed measurement) -- THE SECOND VOICE IS NOT THE POOLED FAULT, ITS ONSET IS, AND THE FOURTH MECHANISM IS EAR-REFUSED

The measurement the section above says has never been taken is now taken, on both sides with one
classifier: `tools/probe_lower_chordtone.py` (new, this session; it imports no build, so every
number below survives the revert at the end of this section). Every figure is dated 2026-09-22 and
was read at master behaviour.

**The proposed mechanism is REFUTED and a differently-located one was BUILT and EAR-REFUSED.** Four
mechanisms have now died on this finding.

### The instrument, and the one thing that makes the absolute numbers comparable

Three rates per voice, against the harmony in force: POOLED (every note, against the harmony its
onset falls in), AT ONSET (the note SOUNDING at the harmony's first instant), and ROOT AT ONSET.
A harmony whose first instant the voice does not sound at all is OPEN and counted apart, never
folded into a denominator. Where the voice sounds more than one note there the LOWEST is taken.
Bach is `tHarmony`; ours is `plan.harmonic_grid`, read from the plan.

**Bach: the `preludes` slice's 35 TWO-ACTUATOR movements**, which is the two-voice keyboard writing
`swap_dialogue` is modelled on (the same 35 / 61 split `data/mined/preludes/beat_verticals.yaml`
records, which is the instrument's own agreement check). The lower actuator is the one with the
lower MEAN MIDI -- `movement_voices.mean_midi`'s convention, since `tActuator.ordinal` is MIDI
order and says nothing about register. `data/mined/` was read first and cannot answer this: no
artefact carries a per-note chord-tone rate for the lower voice against `tHarmony`.

**THE GRAIN IS THE CONFOUND, and it is why the POOLED rate is quoted twice.** `tHarmony` names a
chord per identifier window -- 3801 chords over the 35 movements, mean length **0.301** whole notes
-- while our device-schedule grid names about one per bar. A passing tone inside a chord at the
fine grain is outside it at the coarse one, so the two absolute rates are not comparable until one
side is brought to the other's grain. Bach is therefore read a second time COARSENED to one chord
per bar (1393 chords, mean **0.825**), by the repository's own bar-root convention
(`constants_harmonic_grammar`: the row COVERING the bar's start instant; a bar starting in a
withheld gap is dropped, never bridged). **Our own six seeds sit at mean 0.419**, between the two,
so Bach's true comparator is between his two readings and nearer the fine one.

### (a) BACH, 35 two-actuator preludes, 2026-09-22

| | pooled | at onset | ROOT at onset | STRUCK at the change |
|---|---|---|---|---|
| lower, native grain (0.301) | 8821/10376 **0.850** | 3341/3501 **0.954** | 1362/3501 **0.389** | 3179/3501 0.908 |
| upper, native grain | 12710/15534 0.818 | 3222/3457 0.932 | 1042/3457 0.301 | 3185/3457 0.921 |
| lower, BAR grain (0.825) | 6617/10122 **0.654** | 1155/1251 **0.923** | 559/1251 **0.447** | 1196/1251 0.956 |
| upper, BAR grain | 9933/15588 0.637 | 1050/1180 0.890 | 293/1180 0.248 | 1075/1180 0.911 |

**In Bach the LOWER voice is the BETTER of the two on every rate, at both grains.** Read that
before anything else: it is the shape our side has to match, and the ratio is grain-proof because
both voices are measured against the same spans.

Two corpus facts nobody here had: Bach's lower voice states the ROOT at a chord change only
**0.389** (native) / **0.447** (bar grain) of the time -- so *the bass must state the root at the
change* is refuted for the third time, now by his own number -- and it **re-strikes** at the change
0.908 / 0.956, i.e. it does not hold across a chord change.

### (b) OURS -- six `prelude` seeds, READ, not swept: C/1, C/2, C/3, Bb/4, G/5, Eb/6

Bb/4 first, the piece Bob diagnosed; the other five are #0415's own set, so the two sessions'
numbers sit on one population. 138 bars, 191 slots. Composed in-process, single-threaded.

| | pooled | at onset | ROOT at onset | STRUCK |
|---|---|---|---|---|
| peer (the ROLE, per `span_roles`) | 225/425 **0.529** | 125/167 **0.749** | 78/167 0.467 | 167/167 **1.000** |
| figure (the control) | 548/966 **0.567** | 148/167 **0.886** | 53/167 0.317 | 167/167 1.000 |
| voice 1 (the index, L004's lower) | 354/604 0.586 | 156/191 0.817 | 121/191 0.634 | 185/191 0.968 |
| voice 0 | 453/867 0.522 | 139/191 0.728 | 25/191 0.131 | 185/191 0.968 |

The ROLE split is the causal one and the INDEX split is contaminated by the close, whose bars no
figuration span covers and whose second voice is chord-constrained by the cadence engine.

### THE ANSWER, and it kills the proposed fix

1. **POOLED, the peer is NOT specifically at fault.** peer - figure = **-0.038**, against Bach's
   lower - upper = **+0.017** (bar grain) / **+0.032** (native). Ours sits about 0.20-0.26 below
   Bach at comparable grain **in BOTH voices**: it is a whole-surface property, and the figure --
   which `realize_contract.assert_run_realizes` forces onto a chord tone at every strong beat --
   carries the same gap as the peer. **A chord-membership term in `_ranked_peer_positions`'
   non-pinned sort keys targets exactly this rate**, where the peer is not the outlier, and it
   would buy a number by turning the counter-line into a second support. **Do not build it.**

2. **AT THE CHORD'S OWN ONSET the peer IS specifically at fault, and only there.**
   peer 0.749 against figure 0.886; Bach's second voice is 0.02-0.03 *above* his first. The
   within-side difference is **-0.137 against Bach's +0.02/+0.03**, and the figure control sits
   within 0.004 of Bach's upper at bar grain, so the instrument contributes ~nothing to it.

3. **It is a RANKING fault, not a coverage one: 167 of 167 struck.** The peer never holds across a
   chord change (`_window_onsets` always includes the window start), so every miss is a note it
   chose and a sort key can reach.

4. **It localises to ONE branch, and that branch has no chord term at all.**
   `root_pin.stamp_root_pins` pins the seated layout's register BASS (voice 1) for the whole piece,
   so `window_root_pin` returns None for the peer on a BASS-LED span -- where the peer is the upper
   line -- and `spun_dialogue` passes `change_pcs` only for a window starting INSIDE the bar. That
   onset therefore ranked on `(tier, cons, clear, in_window, states_want, approach, persist, step,
   contrary)`, which scores a candidate by its interval against the FIGURE and never against the
   window's chord.

   | peer's onsets | n | at onset | ROOT at onset |
   |---|---|---|---|
   | `peer.pin` -- the pin reaches it | 119 | 102 **0.857** | 76 0.639 |
   | `peer.free` -- BASS-LED, no pin, whole bar | 48 | 23 **0.479** | 2 **0.042** |

   **25 of the 42 at-onset misses sit in 29% of the population.** Bach's number for that exact
   population is already in the tree: `spun_peer_change`'s own corpus reading, *the upper voice over
   a running bass sounds a chord tone 0.98 and never a tritone in 41 moves*.

5. **ROOT at the onset is not a fault of ours at all.** Our pinned peer states it 0.639 against
   Bach's 0.389/0.447 -- we OVER-state it.

### The fourth mechanism: BUILT, it worked, and blind Bob REFUSED it

One condition, one home, reusing the existing Bach-measured ranking rather than adding a key:
`spun_dialogue._make_moving_peer` passed `change_pcs` when `req.bar_start != bar_start` **or
`req.root_pin is None`**, so the unpinned downbeat ranked through `change_rank`
(`tritone, cons, clear, chord, ...`) instead of the bare strong-beat key.

Predicted before it was written, and it landed: `peer.free` at onset 0.479 -> **0.854** (predicted
0.85-0.95); peer at onset 0.749 -> **0.856** (predicted 0.85-0.90); peer pooled 0.529 -> 0.567
(predicted 0.53-0.56, so 0.007 over -- the notes after the changed onset voice-lead from it, which
the prediction under-counted); `peer.pin` and `figure` byte-identical in all six seeds, as
predicted. **Errors 0 before and after in all six; warnings identical seed by seed (2, 0, 3, 1, 9,
9); note counts identical.** No follow-on fault in the gates. 5-11 note rows moved per seed, every
one of them in the voice carrying the peer on a bass-led bar. One prediction MISSED: `peer.free`
ROOT stayed at 0.042 rather than rising to 0.10-0.30 -- `change_rank` has no root term, deliberately.

**Blind Bob on `prelude C/2` (the seed it moved most, delivered alone, never as an A/B) REFUSED,
and the fault he names is one the change made worse.** On the bar the change moved:

> *"Bar 3 is a one-bar flicker, not a hand-off. The lead jumps to the bass for a single bar and
> jumps straight back, while the upper simultaneously spikes 21 semitones to its highest note so
> far. Two disorienting events in one bar, marking nothing, undone immediately. That is role
> instability, and it reads as a lurch."*

and, in his register read: *"Bar 2 ends D4 (62); bar 3 begins B5 (83) -- a leap of 21 semitones
between consecutive notes in the same voice"*, with bar 3's vertical gap among his *"routinely too
far apart to be a texture"* list at 40 semitones. **That leap is the change**: at master bar 3 opens
E5 (76), a 14-semitone step from D4; the chord term moved it to B5 (83), the chord's third. Two of
the five bars he cites as a register vacuum (3 and 10) are bars this change moved, and it moved
both WIDER.

**The cause is in the key order and it was named in the prediction before the build**: in
`change_rank` the `chord` term sits ABOVE `tier` (the near-a-6th step window) and above `in_window`
(the scripted register window), so a chord tone an octave away outranks a chord tone in the
register the plan asked for. That is right for a mid-bar line onset in the BASS (where the B3 refit
measured it) and wrong for a whole-bar onset in the upper line.

**REVERTED.** `src/` and `docs/` are back at master; only `tools/probe_lower_chordtone.py` is added,
and it imports nothing from the build, so the measurement stands without it.

Bob's own headline fault on the same read is NOT this one and is separately tracked: *"the piece
has no tonic -- bars 1, 19 and 23 ... the figure in bar 1 spells E-G-B; the bass under it is C3.
That is C major seventh."* That is this finding's original head complaint, in the FIGURE, and it is
the live *re-voice the figure's ANCHOR to root/third/fifth* ruling (#0414/#0417/#0435/#0515), not
the peer's.

### What must not be re-proposed, added to the four prohibitions above

- **A chord-membership term in `_ranked_peer_positions`' non-pinned sort keys.** It targets the
  POOLED rate, where the peer is 0.038 BELOW the figure while Bach's lower voice is 0.017-0.032
  ABOVE his upper -- i.e. it aims at a gap the measurement shows is common-mode with the figure.
- **`change_rank` on the unpinned whole-bar downbeat**, in this key order. Built, metric-clean,
  gate-clean, ear-REFUSED on the register it buys the chord tone with.
- **"The bass must state the root at the chord change"**, for the third time and now with Bach's
  own number: his lower voice states it 0.389 / 0.447 and ours already states it 0.639.

### Genuinely open, and the smallest correct next step

The at-onset gap is real, localised and unfixed: `peer.free` 23/48 against Bach's 0.98 for that
population. What Bob's refusal rules out is buying it with register, not the obligation itself. The
next attempt must rank chord membership UNDER `tier` and `in_window` rather than over them -- state
the chord in the register the plan already asked for, or not at all -- and it is EAR-GATED on the
same bar. It is also adversely coupled to the live figure-anchor build: both change what sounds at
the downbeat, and this measurement says the FIGURE's half is the larger one (Bob named it first and
unprompted).

The POOLED half is NOT this finding's. Both our voices sit about 0.2 below Bach at comparable
grain; it is a property of the surface, and it belongs with #0513 and #0415.

### Carried, not filed

`tests/prelude_cell_pool_test.py::check_every_pool_cell_is_a_row_of_the_staged_slice_vocabulary`
fails at master: `data/grammars/device_schedule/motion_preludes_cells.yaml` carries the
2026-08-03 corpus stamp while the staged vocabulary it was promoted from now carries 2026-09-21.
Pre-existing -- this branch changes no file the test reads -- and re-promoting the pool is an
ear-gated, note-moving change that `continue_code_drain.md` section 5's hard stop covers.


## 2026-09-22 -- THE NAMED NEXT STEP IS BUILT AND INERT. Fifth mechanism, and the finding should stop here.

The section above named it precisely: *"rank chord membership UNDER `tier` and `in_window` rather
than over them -- state the chord in the register the plan already asked for, or not at all."*

Built exactly so. `spun_peer_change.bar_change_rank`, a second key order for the peer's WHOLE-BAR
unpinned onset only, the measured mid-bar `change_rank` untouched, wired through a distinct
`bar_change_pcs` so the two populations keep their own rankings.

**It works, it costs nothing, and it does almost nothing.**

| | master | with the reorder | the EAR-REFUSED build |
|---|---|---|---|
| `peer.free` at onset | 23/48 **0.479** | 27/48 **0.563** | 0.854 |
| `prelude C/2` bar 3 opens | E5 (76) | **E5 (76)** | B5 (83) -- Bob's lurch |
| errors / warnings, 6 seeds | 0 / 2,0,3,1,9,9 | **identical** | identical |
| **notes moved** | -- | **12 of 1471 = 0.82%** | 5-11 per seed |
| pieces bit-identical | -- | **3 of 6** (Bb/4, G/5, Eb/6) | 0 |

The register half of the prediction held exactly: bar 3 stays at E5, so ranking the chord under the
register terms does buy the tone without the leap Bob refused. **The rate half missed badly** -- I
predicted 0.80-0.90 and got 0.563 -- and the reason is structural: `tier` is a fine-grained
distance band, so it rarely leaves a tie for a lower-priority `chord` term to break. Ranked over
the register terms the chord term decides; ranked under them it almost never gets to.

### Why it is REVERTED rather than landed, and the reason is the operator's

> **"be careful, we're writing music not splitting statistical hairs"** (2026-09-22)

Twelve notes in 1471, with half the pieces bit-identical, is a ratio moving and no music moving. It
is precisely *"a corpus gap is a diagnostic, never the work item"* and *"Bob's sentence is the spec
-- never a mined ratio as the target"*. A change that buys eight points of a chord-tone rate and
cannot be heard is not worth the mechanism it adds, however clean its gates.

**So the at-onset gap is not closable by RANKING at all**, and that is the finding this attempt
produces. Over the register terms it is audible and wrong (ear-refused). Under them it is right and
inaudible. There is no third position in a sort key, because those are the only two places the term
can go.

### What must not be re-proposed, added to the list above

- **`bar_change_rank` in either order.** Over the register terms: built, metric-clean, EAR-REFUSED.
  Under them: built, metric-positive, **INERT at 0.82% of notes**. The sort key is exhausted.

### Where this finding actually stands

Five mechanisms have now died on it. Its measured live gap -- `peer.free` sounding a chord tone at
0.479 against Bach's 0.98 for that population -- is real and is **not** reachable from the peer's
ranking. Bob's own headline on the last read was never the peer at all: *"the piece has no tonic --
the figure in bar 1 spells E-G-B; the bass under it is C3"*, which is the FIGURE's, and the live
*re-voice the figure's ANCHOR* ruling owned by #0415.

**Recommendation, for the operator and not taken here: this finding is spent in its current
framing.** Its head is refuted, its scope line is wrong, five mechanisms are refuted or ear-refused,
and what remains of it is a measurement that belongs to the figure. It should close rather than
accumulate a sixth.


## Resolution 2026-09-22 -- SUPERSEDED. Five mechanisms dead, the head refuted, and what is left belongs to the FIGURE.

Closed by the drain session on its own recommendation, recorded here so it can be reversed in one
word. Nothing in it is abandoned: the measurements are carried below and the instruments are on
master.

### The title describes something that does not happen

*"quality route draws a bar-long seventh at the per-chord row rate"*. `quality_draw.py:180-183`
hard-vetoes every seventh quality when `span <= MIN_SEVENTH_SPAN` (3/4), so a 3/4, 3/8 or 6/8 bar
can draw **no seventh at all**. The sevenths Bob heard are not drawn and never were. The `scope:`
line -- `composition_model.device_schedule_cells, realizer.spun_cell` -- names the cell draw and the
realizer, and the live subject was neither.

### FIVE mechanisms, each measured, each dead

1. **The quality-draw rate** -- the filed premise. Refuted: the veto above.
2. **The chord-statement SCREEN at the draw** (`237245a7a`) -- the 2026-09-22 ruling's own
   mechanism. Built in both wirings and refuted; reverted by `0ff61f249`.
3. **The anchor-rotation lever** (`cb8516a60`) -- 0.616 -> 0.657 against Bach's 0.943, Bob did not
   confirm; reverted by `d4898ef2c`. Both shas are on master's OWN history, so `git show` recovers
   them and no branch or reflog is at risk.
4. **A chord-membership term in `_ranked_peer_positions`' non-pinned keys** -- refuted BEFORE it was
   built, by the owed corpus measurement: pooled, the peer is 0.038 *below* the figure while Bach's
   lower voice is 0.017-0.032 *above* his upper, so the gap is common-mode across both our voices
   and the term would aim where the peer is not the outlier.
5. **`bar_change_rank`, in both possible key orders.** Over the register terms: built,
   metric-clean, **EAR-REFUSED** -- Bob, *"bar 3 begins B5 ... a leap of 21 semitones ... that is
   role instability, and it reads as a lurch"*. Under them: built, metric-positive, and **INERT at
   12 notes in 1471 (0.82%), three of six pieces bit-identical** -- refuted by E011. A sort key has
   no third position, so the ranking route is exhausted, not merely unlucky.

### The corpus facts this finding produced, which outlive it

`tools/probe_lower_chordtone.py` is on master and re-derives all of them in one command. Over the
`preludes` slice's 35 two-actuator movements, read at BOTH grains because `tHarmony` names a chord
every 0.301 whole notes and our grid about one per bar:

- **Bach's LOWER voice is the BETTER of his two on every rate, at both grains** -- pooled 0.850 /
  0.654 against his upper's 0.818 / 0.637. That is the shape ours has to match, and the ratio is
  grain-proof because both voices are measured over the same spans.
- **He states the ROOT at a chord change only 0.389 (native) / 0.447 (bar grain).** *"The bass must
  state the root at the change"* is refuted for the THIRD time, now with his own number, and ours
  already states it 0.639 -- we OVER-state it.
- He **re-strikes** at the change 0.908 / 0.956: his bass does not hold across a chord change.

### What is genuinely still open, and where it goes

`peer.free` -- the peer's whole-bar onset on a BASS-LED span, which no root pin reaches -- sounds a
chord tone at **0.479** against Bach's 0.98 for that exact population, and it is 48 of the peer's
167 chord-change onsets. **That gap is real and this finding cannot reach it**, because the only
lever inside its scope is the ranking and the ranking is exhausted.

And it was never Bob's fault anyway. His headline on the last read was *"the piece has no tonic --
the figure in bar 1 spells E-G-B; the bass under it is C3. That is C major seventh."* **That is the
FIGURE's**, and it is the live *re-voice the figure's ANCHOR to root/third/fifth* ruling, whose
build site `planner/figure_register_trajectory` sits in **#0415's** scope line and in no other
finding's. This finding is superseded into that work.

The POOLED half belongs elsewhere again: both our voices sit about 0.2 below Bach at comparable
grain, so it is a property of the whole surface, not of the second voice -- #0513 and #0415.

### Do not re-propose, carried forward in full

Every one of the five above, plus the four already listed in the body: re-fitting a drawn cell
(2026-07-13), scrambling the offending bar, moving the seat, and bending a cell onto its chord.
