---
id: 414
slug: duetto-c1018-bob-broken-seams-and-clashes
severity: medium
disposition: open
scope: counterpoint.arpeggiate, episode.render_certified_arpeggio, episode.render_certified_exchange, episode.render_repetition, register_authority
rules: [L004, R015, D012]
blocked_by: []
---

# Bob finds duetto C/1018 broken at two exchange seams and two clash-dense bars

Filed 2026-09-16 from the #0377 Step 4 Bob -> Chaz checkpoint. #0377 (c) made duetto C/1018
composable (`prize_C_22_56`: 46 bars, 806 notes, **0 errors**, 4 warnings). An isolated Bob read
(only `workflow/bob.md` and the `.note`, under a neutral name) called it **BROKEN**. None of the four
passages he names comes from the #0377 rule, which acts at one rep (bar 32 beats 3-4, F4 F4 F4 then
E4). Bob lists that rep under "marking time, not broken", in the same class as the
carrier-realised kadenz reps at bars 8 and 20.

## Bob's broken passages (his words, condensed)

1. **Bar 26 beat 1.5 to bar 27 beat 1:** 9 of 16 semiquaver slots are dissonant. F natural and F
   sharp sit in one figure, and D natural then D sharp in the bass. A held E4 over D#3 never
   resolves.
2. **Bar 28 beats 1.5-3.5:** a passing F#3 in the bass is held a whole crotchet across beat 2, a
   minor ninth against G5. Then a C4-against-B2 ninth, which the bass doubles before it resolves.
3. **Bar 33 beat 4 to bar 34 beat 1:** the upper voice drops two octaves onto a repeated bare fourth
   (F5/C4, then F3/C3) and merges into the bass register.
4. **Bar 9 beat 4.5 to bar 10 beat 1 (medium confidence):** an unresolved ninth (D5 over C3), then
   both voices leap (down 17 and up 7 semitones) onto a downbeat second.

He also flags parallel octaves at beats 1.25-1.5 of bars 9, 18, 27, 30 and 36, all entry downbeats.
The checker reports those as `parallel_perfect` warnings.

## Chaz: attribution (trace-first)

- **Pre-existing, identical on master.** Master (`d90cf185`) refused this piece at bar 32 rep 3.
  Its `.trace` matches the fixed compose line for line through line 199: the plan, every stamp, and
  every rep's realising path up to that rep. Passages 1, 2 and 4 lie inside that prefix:
  - 1: episode 25-26. Rep 2 is the plain certified arpeggio; rep 3 is transform
    `diminish_aggressive` (joint pair solve), over the harmony `Am v -> V/v -> Em i`.
  - 2: episode 28-29, rep 0, plain certified arpeggio.
  - 4: the bar 9 inversion stamp into episode 10-11 rep 0, certified exchange.
- **Unmasked, not caused.** Passage 3 is the bar 33 `mirror_stretto` stamp into episode 34-35 rep 0,
  certified exchange. A certified exchange never reaches the solve, and the episode's seams come from
  the bar 33 stamp, which renders before every episode (`_render_episodes`). Master never rendered
  it.
- **Two mechanism classes, neither root-caused here:**
  - (a) Exchange seams (passages 3 and 4): the certified exchange seats its register afresh at the
    episode's first rep, and nothing bounds the leap from the stamp's last note. Since the physical
    `max_leap` excision (`c87fa7b3`) seam leaps are bounded nowhere, which was flagged then as
    needing an ear check. These are two instances.
  - (b) Weak-beat dissonance density (passages 1 and 2): off an authentic cadence, R015,
    `masked_resolution` and held dissonances are soft costs or warnings (D012). The certified
    arpeggio's seat gate and the joint solve's `_pair_dissonance_cost` both admit a surface where
    most semiquavers clash and a passing note is held across a beat.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key C --seed 1018 --out output\f0414 --no-annotate --no-pdf --mechanical
```

## Not measured

- Whether (a) and (b) recur across the duetto pool or are specific to this subject.
- Why no checker rule reports passage 3's bare-fourth two-octave drop.

## THE REPRO IS DEAD, MECHANISM (a) IS MEASURED, AND THE FIX IS BLOCKED ON #0518 (2026-09-21)

### The repro no longer exists. Do not spend a session on it.

`prize_C_22_56` is **not in the committed library any more** (no row of any
`data/counterpoint/subjects/*/subject_prizes.yaml` carries that stem; the library has been
re-swept since #0377). The blind draw for `duetto C/1018` now lands on a different subject and
the piece refuses at PLAN time, before a note exists:

```
64 walks of inventions over the 39-bar development span 3-41 met none of the four conditions:
... the exhibition owes 3 exchange-capable panel(s) ... With 5 key arrival(s) splitting the span
this needs at least 18 bars
```

That is `planner.development_walk`'s named L021 refusal, not a regression and not this finding.
Nine other duetti in the same range compose clean (C/1014-1017, 1019-1021 -- 0 errors each), so
the genre is healthy; only the named piece is gone. **Bob's four passages cannot be re-heard**,
which is why the mechanism, not the piece, had to be measured.

### Mechanism (a) RECURS, and the split is exactly where the finding said it would be

`tools/probe_episode_seam_leap.py` (added with this entry) measures each episode's rep-0 leap:
per voice, from its own last note before the episode to its own first note inside it, attributed
to the realiser the trace names for rep 0. Ten duetti (C/1014-1021) and the twelve inventions
(C/G/Am/Dm x seeds 1000-1002):

| rep-0 realiser | duetto: seams / median / >12st | invention: seams / median / >12st |
|---|---|---|
| **certified exchange** | 32 / **5.0** / **6** | 8 / **5.0** / 1 |
| transform | 20 / 8.0 / 2 | 66 / 5.0 / 9 |
| compound carrier | 52 / 4.0 / 0 | -- |
| **certified arpeggio** | 60 / **2.5** / **1** | 110 / 4.0 / 1 |

Worst single seams: `du_1021` bar 24 v0 **79 -> 57 (-22)**, `du_1017` bar 10 v0 76 -> 57 (-19),
`du_1021` bar 10 v0 84 -> 67 (-17). Every one a certified exchange. That is Bob's passage 3 --
*"the upper voice drops two octaves ... and merges into the bass register"* -- reproduced on
pieces he never saw, so (a) is a property of the mechanism and not of `prize_C_22_56`.

### Root, and it is not "nothing bounds the leap"

The certified arpeggio is **the only rep-0 realiser that reads the episode's arrival register at
all** (`render_certified_arpeggio._register_frame` interpolates the band from the voice's arrival
pitch). The certified exchange seats at `ctx.spec.opening_octave[voice]`
(`render_certified_exchange._certified_exchange_output`) and the transform reps at their own
planner octaves -- both **predecessor-blind**, which `register_authority.md` S1.2 names by
file:line as the duetto-crash mechanism (*"the bar-4 episode opens it at C5
(`EpisodeSpec.opening_octave`, planned from the tension arc at the episode's first bar,
predecessor-blind)"*). The arpeggio's own docstring already refuses that field for a related
reason. So the cure is not a bound on the leap -- a bound would only refuse candidates and drop
the rep to the joint solve (L030) -- it is a **predecessor input to the seat**, which is the
register authority's job.

### Why it is BLOCKED on #0518, and not merely adjacent

The exchange needs the same seam-interpolated band the arpeggio has, and that band's endpoints
are #0518's subject. Its ARRIVAL half is settled and exact (the adjacent entry's planned line
reproduces the realised pitch in 184 of 184 seams) -- but its DEPARTURE half is open, because the
plan states no register for a cadence and dropping it was **refused by blind Bob** on 2026-09-21
(invention C/1000, bar 27 -> 28 went +9 to +21: *"The peak is not reached. It is teleported
to."*). Seating the exchange from the arrival ALONE is not an option either: it would give rep 0
a seam-aware octave and leave every later rep at `opening_octave`, a cliff INSIDE the episode
where there is none today. So the exchange's seat needs the whole interpolation, and the whole
interpolation needs #0518 finished. `blocked_by: [518]`.

Building it on `ctx.arrival` as it stands is explicitly refused: those endpoints are read out of
`all_notes` today, which is `register_authority.md` S7's rejected alternative 5, and wiring a
SECOND carrier into that breach while #0518 is open would double it.

### Mechanism (b) -- not actioned, and why

Bob's passages 1 and 2 (9 of 16 semiquaver slots dissonant; a passing F#3 held a crotchet as a
minor ninth) are weak-beat dissonance DENSITY. Both producers -- the arpeggio's seat gate and
`solver_pair._pair_dissonance_cost` -- price these as soft costs or warnings by D012, so the only
levers are a new hard gate (which refuses candidates wholesale and drops reps to the joint solve)
or a heavier weight in the objective. Both are the knob-reflex, and the first is the new checker
rule this class must not get. It needs a producer-side design -- what the figuration is allowed
to sound against a slot -- not a threshold, and it is not the seam mechanism this finding leads
with.

### Also checked and clear

The `solver_pair` position-0 DP seed (it seeds `cost_map[0]` with both voices' first knots and
tests no vertical there, so its crossing/unison vetoes only run from position 1) fires **not at
all** on this pool: zero `voice_crossing` and zero `voice_unison` faults across all twenty-two
composed pieces. It is a real hole and it belongs to #0472; it is not what Bob heard here.

## UNBLOCKED: #0518 landed (2026-09-21)

`blocked_by` cleared. The arrival/departure interpolation this finding waits on is now stated
from the PLAN (`driver_spans.planned_stamp_pitches` -- the adjacent entry and cadence specs'
own statement), and it is exact at every seam measured, the stretto follower's truncated line
included. Nothing about this finding's own diagnosis changed: #0518 moved no note, so the seams
described here are unchanged and still need their own fix.

## THE SEAM IS THE REP JOINT, NOT THE EPISODE'S ENTRY SEAM, AND THE HOLE IS AN OCTAVE (2026-09-21)

### A live repro, on a piece Bob refused blind

`duetto G/1005` composes error-clean on master (49 bars, 732 notes, 0 errors, 2 warnings) and an
isolated blind Bob read REFUSED it, naming bar 43 as the single worst fault:

> *"Bar 43, beat 3.5 into beat 4: the lead voice drops a bare descending ninth (B4 -> A3) in the
> middle of a running figure, with no rest and nothing covering the join, and simply continues the
> same two-note oscillation an octave lower -- it is a leap/seam that is too wide and wholly
> unprepared, and it is the point from which the piece never recovers."*

He named four more uncovered leaps in the same piece: bar 4 (-15), bar 17 (-12), bar 33->34 (-10),
bar 36 (-11). The old `prize_C_22_56` repro stays dead; this one replaces it.

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key G --seed 1005 --out output\f0414 --no-annotate --no-pdf --mechanical
```

### All five are ONE event: the joint between two episode REPETITIONS

Attributed by the trace's own rep spans, exact:

| Bob's bar | offset | interval | the joint |
|---|---|---|---|
| bar 4  | 3.75  | 79 -> 64 (-15) | rep 0 -> rep 1, certified arpeggio -> certified arpeggio |
| bar 17 | 16.75 | 81 -> 69 (-12) | rep 0 -> rep 1, certified arpeggio -> certified arpeggio |
| bar 34 | 33.00 | 83 -> 73 (-10) | entry -> rep 0, transform |
| bar 36 | 35.25 | 75 -> 64 (-11) | rep 2 -> rep 3, certified arpeggio -> certified exchange |
| bar 43 | 42.75 | 71 -> 57 (-14) | rep 0 -> rep 1, certified arpeggio -> certified arpeggio |

**Four of the five are INTERNAL joints** (rep k -> rep k+1), which is the half this finding has
never measured: `tools/probe_episode_seam_leap.py` reads `rep 0` only, so the previous entry's
table -- and its conclusion that the certified arpeggio is the well-behaved realiser because it
alone reads the arrival register -- is about the one joint in an episode where the fault mostly
is NOT. At internal joints the arpeggio misbehaves at the same rate as everything else.

**This also refutes a claim made above.** The previous entry argued that seating the exchange from
the arrival alone would "leave every later rep at `opening_octave`, a cliff INSIDE the episode
**where there is none today**." There are cliffs inside episodes today -- bars 4, 17, 43 are three
of them, in the arpeggio path, on master. That sentence must not be used again to gate work.

### The corpus half: Bach's sequence units INTERLOCK; ours do not

`tools/probe_sequence_joint_register.py` (added with this entry) measures ONE statistic on both
corpora. A UNIT is what a sequence repeats: one BAR of a mined sequence run for Bach
(`data/mined/<slice>/sequence_spans.yaml` + `decorated/`), one episode REPETITION for us. At each
joint, do the two units' pitch ranges in that voice OVERLAP?

| consecutive units, one voice | Bach duetti | Bach inventions | ours, 8 pieces |
|---|---|---|---|
| registers OVERLAP | **91.1%** (326/358) | **94.1%** (447/475) | **80.8%** (455/563) |
| DISJOINT, median hole | **2 st** | **2 st** | 3 st |
| DISJOINT, widest hole | 11 st | 10 st | **18 st** |

Our pool: duetto G/1005 + C/1014, C/1016, C/1019 + G/1002, invention G/1000-1001, sinfonia C/1000.

Bach's register travel happens INSIDE the unit, so consecutive units interlock; ours happens at
the joint. That is Bob's sentence measured -- *"the upper line changes octave by falling off a
cliff rather than by being led there"*.

**Size is NOT the rule, and the corpus refuses a threshold independently of L030.** Bach's
sequence-joint melodic interval has a median of 2 st but reaches 22 st (BWV 777 alto, bar 10->11);
3.9% of duetto joints and 11.4% of invention joints are >= 10 st. Two hypotheses were tested and
both FAILED: Bach's big joints are not octave-exact (14% in duetti), and they are not the figure's
own repeated gesture either (one-off in 7 of the 8 invention runs that carry one). So neither a
leap bound nor a consistency rule separates us from Bach. This is a second, independent
confirmation of #0435's and #0518's refusals -- **do not re-propose a threshold on the joint.**

### The root: the incoming repetition is placed ONE OCTAVE off

**25 of the 49 joints of >= 9 st between units of >= 3 notes (51%) would overlap the outgoing unit
by >= 2 st -- Bach's own median disjoint hole -- if the incoming figure simply moved ONE OCTAVE.**
It is not a drift to be smoothed; it is a discrete wrong octave. Worst cases:

```
duetto C/1016    77-89 then 69-81 (-20)  compound carrier  -> compound carrier
invention G/1000 62-69 then 69-81 (+19)  certified arpeggio -> transform
duetto G/1005    54-61 then 69-74 (+17)  certified arpeggio -> transform
duetto G/1005    67-71 then 57-62 (-14)  certified arpeggio -> certified arpeggio  <- Bob's bar 43
```

Read from source, not inferred:

1. `counterpoint.arpeggiate` seats every note of a rep inside ONE fixed one-octave band -- its own
   docstring: *"the register TRAVELS only as the caller moves the frame between reps"*, and the
   within-rep re-root was deliberately RETIRED. So an episode's whole register travel is emitted
   as N-1 risers at the rep joints and zero travel inside a rep.
2. `render_certified_arpeggio._register_frame` samples the arrival->departure interpolation ONCE
   PER REP, at `rep_mid=(frame.rep_onset + frame.rep_end)/2 - ctx.episode_onset`, and holds it.
   The riser is about `(departure - arrival)/N`. For bar 43: arrival 74 (D5, bar 42 beat 4),
   departure 55 (G3, the bar-45 stretto entry), N=2 -> a predicted centre riser of **-7.1 st**;
   the realised band-median riser is **-10**.
3. The realised NOTE joint is -14, not -10, because `_pl_for_degree(m, frame_deg, near=0)` places
   the figure's first member -- always the slot ROOT (`_ARPEGGIO_VARIANTS`: *"All four start on
   the ROOT"*) -- in the octave nearest the FRAME, never near the previous rep's close. The
   continuity term reaches it only through `_carrier_pls`, whose reach
   `_HALF_LADDER + _EDGE_HYSTERESIS = 4` pitch levels is a HARD bound: when the frame has moved
   enough to matter, the previous close is out of reach and cannot pull the figure back.
   **Nearest-octave rounding turns a 4-semitone frame drift into a 12-semitone leap.** Bars 4 and
   17 are exactly this: predicted centre riser -3.8 st each, realised -7.0 and -12.0.

So it is ONE mechanism -- *every repetition picks its own octave from its own authority, and the
previous repetition's close is a soft preference inside a hard band that cannot reach an octave* --
with two aggravating terms:

- **The authority CHANGES between adjacent reps.** A joint where the realiser changes is disjoint
  about half the time; where it does not, about a sixth:

```
certified arpeggio -> certified exchange    26 joints  13 (50%)
certified exchange -> certified arpeggio    24 joints  13 (54%)
certified arpeggio -> certified arpeggio   184 joints  32 (17%)
compound carrier   -> compound carrier     222 joints  35 (16%)
certified exchange -> certified exchange    44 joints   6 (14%)
```

  The arpeggio seats from the seam-interpolated frame, the exchange from `spec.opening_octave`,
  the transform from its own planner octaves. Mid-episode they disagree by an octave.
  Bob's bars 34 and 36 are both this term.
- **Within one authority, the frame is re-sampled every rep** (term 2 above). Bars 4, 17 and 43.

### Why NOTHING was built, and what must not be tried

The cure is **not reachable from `src/episode/`**. The octave is chosen in
`counterpoint.arpeggiate` (`_pl_for_degree`, `_carrier_pls`, `_cell_root_pl`); the episode
renderer only supplies the frame, and no frame value prevents a rounding flip. The two obvious
edits are both already refused in writing:

- **Seating the rep's opening root against the previous close instead of the frame.** The module's
  docstring records that a *"nearest the previous root"* walk *"ratchets an octave per I-iii-V-I
  cycle"* -- drift, which is precisely what the hard `_carrier_pls` bound exists to prevent.
- **Widening `_EDGE_HYSTERESIS` or `_HALF_LADDER`** so continuity can reach an octave. That is the
  knob the method forbids, and it dissolves the band that makes the carrier state its chords.

What the measurement actually asks for is a **per-episode octave LEDGER for each voice**: one
octave fixed for the voice across the whole episode, inside which the frame may travel freely and
every realiser -- arpeggio, exchange, transform, compound carrier -- must seat. That removes the
authority change (term 1) at source and bounds term 2 by construction. It is register-authority
design (`register_authority.md`), it touches all four realisers, and its blast radius is every
episode of every genre. **It needs its own session and the ear; it is not an episode-renderer
edit and it must not be attempted as one.**

`scope` updated: the fault is not confined to `render_certified_exchange` /
`render_certified_arpeggio` / `solver_pair`, and `driver_pipeline._render_episodes` is not where
it lives.

### Measured and clear

- `duetto C/1014, C/1016, C/1019, G/1002` and `G/1006` all crashed on `8e049d95` with D008
  (*"co-onset notes of unequal duration"*). `84b38847 fix(#0500): grant the overhang at the SEAT`
  landed during this session and all of them compose clean again. Not this finding's, fixed.
- `duetto G/1005` is byte-identical on `8e049d95` and `84b38847` (49 bars, 732 notes, 0 errors),
  so bar 43 is untouched by tonight's #0500 work.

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
