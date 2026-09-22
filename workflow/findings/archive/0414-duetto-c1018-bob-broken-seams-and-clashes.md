---
id: 414
slug: duetto-c1018-bob-broken-seams-and-clashes
severity: medium
disposition: superseded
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

## Progress 2026-09-22 (drain triage) -- THE 2026-09-22 RULING'S NAMED MODULE CANNOT BE REACHED FROM THIS PATH, AND ITS OBVIOUS BUILD WAS ALREADY TRIED AND REGRESSED

### What this finding is actually about now

Not `duetto C/1018` and not "broken seams and clashes": it is **the octave an episode's carrier
picks at each repetition joint**, in `counterpoint.arpeggiate` /
`episode.render_certified_arpeggio` / `episode.render_certified_exchange`. The head's piece,
subject `prize_C_22_56` and repro are dead (stated at lines 69-87 above; re-confirmed here, a
`grep` for `C_22_56` under `data/` returns nothing). The live repro is `duetto G/1005` bar 43, and
the live mechanism is the one stated at lines 236-284: every repetition seats its own octave from
its own authority, and the only correction reachable at the joint is a whole octave.

### The scope question the 2026-09-22 ruling ordered answered "with a measurement, not an assumption" -- answered from source, and the answer flips the ruling's named home

The ruling (lines 352-386) puts the re-voiced anchor in `planner/figure_register_trajectory`.
**That module is not on this finding's path at all.** Its only production importers are
`src/composition_model/device_schedule_model.py:69` and
`src/composition_model/prelude_arch.py:91` (both `from planner.figure_register_trajectory import
stamp_figure_register`); everything else naming it is a comment or docstring, and the only other
importers in the tree are `tools/census_nvoice_seats.py:88` (two constants) and
`tests/figure_register_seam_test.py:16`. Nothing under `src/episode/` or `src/counterpoint/`
reaches it. And this finding's population cannot select either importer:
`data/genres/duetto.yaml:10` is `form: imitative`, and `src/composition_model/__init__.py:27-48`
keys `MODELS` by each strategy's `name`, which the same comment states is the genre YAML's `form:`
value -- so a duetto is built by `ImitativeModel`, never by `DeviceScheduleModel` or
`PreludeArchModel`. The chord-ROOT anchor the ruling attacks lives in the **spun** path
(`realizer/spun_seat.py`); this finding's carrier anchor lives in `counterpoint/arpeggiate.py`.
**Answer: its own seam, and the seam is `counterpoint.arpeggiate`.**

`docs/Tier3_Design/register_authority.md:188-189` -- *"The engine currently has no such degree of
freedom anywhere: the anchor is the root, always, in every family"* -- is **overbroad and false as
written**. `counterpoint/arpeggiate.py:71-75` `_COMPOUND_PATTERNS` already opens on the THIRD
(`(2,4,0,4)`) and on the FIFTH (`(4,0,4,2)`), and it is live: `render_certified_arpeggio.py:231`
passes it as `carrier_patterns` whenever `compound`.

### REFUTED, and this is the one that must not be re-proposed: widening `_ARPEGGIO_PATTERNS` to third/fifth openings is not a free data change -- it was BUILT and it REGRESSED

`src/episode/render_certified_arpeggio.py:53-56`, landed with `c1d9ef730 feat(episode):
arpeggio-over-pedal for the dominant-prep rep (#0314, 6->2 err)` (2026-08-22):

> *"All four start on the ROOT so a short rep always states it; adding shapes that open on the
> third/fifth regressed chord-statement (`rank_seated` is grid-blind, cannot prefer a root-stating
> figure), so the set stays root-anchored."*

The mechanism is truncation, read out of source and not inferred: `arpeggiate._arpeggio_line`
resets `pat_i = 0` at every slot start (`arpeggiate.py:228`) and then consumes
`pattern[pat_i % len(pattern)]` once per DRAWN duration (`:230`). All four `_ARPEGGIO_PATTERNS`
(`arpeggiate.py:58-63`) visit 0/2/4, so the chord is stated only when the slot draws enough notes;
a slot that draws one or two notes states exactly `pattern[0]` (and `[1]`). Root-opening therefore
guarantees the root in a short slot and third/fifth-opening does not -- and `rank_seated` cannot
prefer the one that does. **So the ruling's lever, applied to this path as a tuple edit, is the
same edit that already failed.** A correct build here must make the pattern choice aware of the
slot's drawn note count, which is code in `arpeggio_dovetail_candidates` (`arpeggiate.py:247-311`)
/ `render_certified_arpeggio._arpeggio_candidate_pairs`, not a constant.

Still refuted from the earlier entries, unchanged: a threshold on the joint (#0435, #0518,
`continue_code_drain.md:490-509`); widening `_HALF_LADDER` (`arpeggiate.py:94`) or
`_EDGE_HYSTERESIS` (`:99`) so continuity can reach an octave; a "nearest the previous root" walk;
any octave-lattice cure (#0520, #0514, S13.11 Finding 1).

### Verified at master (`c0c0b491d`), so the diagnosis above stands on current source

- `arpeggiate.py:155` `reach = _HALF_LADDER + _EDGE_HYSTERESIS` = 4; `:157-159` the candidate set
  is the three octave neighbours of `p` filtered to `abs(pl) <= 4`, where
  `p = _pl_for_degree(m, frame_deg, near=0)` is clamped into `[-3, +3]` by the two `while` loops at
  `:108-111`. For `p` in `{-2,-1,0,1,2}` both neighbours fail the filter, so **the candidate list
  is a singleton for 5 of the 7 seed values** and the continuity term `abs(pl - near)` at `:162` is
  minimised over one option. The finding's *"it looks; the correction is unavailable"* is exact.
- `render_certified_arpeggio.py:146-164` `_voice_near` does hand the voice its own departing note
  (the previous rep's close for `r > 0`, `ctx.arrival` at `r == 0`).
- `render_certified_arpeggio.py:105-143` `_register_frame` re-samples the arrival-to-departure
  interpolation once per rep, at `:138` `rep_mid=(frame.rep_onset + frame.rep_end)/2`.
- `render_certified_exchange.py:221-222` still seats `lead_oct` / `foll_oct` from
  `ctx.spec.opening_octave[...]`, predecessor-blind -- term 1, the residue, untouched.
- `arpeggiate.py:296` `carrier_patterns[(rep_index + j) % len(carrier_patterns)]`: the rotation is
  deterministic on the tuple's LENGTH, so growing the pattern set re-indexes the shape chosen by
  every existing duetto and invention episode. Nothing would be byte-identical; any such change is
  ear-gated across the genre, not only at the bad joints.
- #0518 is genuinely landed and `blocked_by: []` is correct: `driver_spans.planned_stamp_pitches`
  (`src/driver_spans.py:179`) is called at `src/driver_pipeline.py:223` and reaches the renderer as
  `ctx.arrival` / `ctx.departure` (`render_certified_arpeggio.py:112` cites it).

### M008 is LIVE on all three modules, and two of them have ZERO headroom

Measured directly with the checker's own counter (`workflow/tools/lawcheck/check_m008.py`
`_statement_lines`), not trusted from a green lawcheck:

| module | logical statements / cap 80 | add-commit |
|---|---|---|
| `src/episode/render_certified_arpeggio.py` | **80 / 80** | `b76b89c9a` 2026-08-22 |
| `src/episode/render_certified_exchange.py` | **80 / 80** | `c0c60d102` 2026-08-20 |
| `src/counterpoint/arpeggiate.py` | 76 / 80 | `b76b89c9a` 2026-08-22 |

All three post-date `gitdate.CUTOFF = "2026-06-29"` (`workflow/tools/lawcheck/gitdate.py:48`), so
M008 is live on them and none is grandfathered. **Any new statement in either renderer trips M008
on the spot.** The exchange's 80/80 is recorded here for the first time, and it is the module term
1's fix has to touch.

### Genuinely still open, and the smallest correct next step

Open: (1) the internal-joint half of the population has never been swept by a tool -- every number
in the 2026-09-21 entry above for rep k -> rep k+1 came from a hand attribution of five bars in
`duetto G/1005`; `tools/probe_episode_seam_leap.py` reads rep 0 only, and says so itself in its
own docstring (lines 28-29). (2) Term 1, the exchange's `opening_octave` seat. (3) Whether the
anchor lever reaches this path at all, given the truncation refusal above.

Smallest correct step, and it costs no engine change: **extend `tools/probe_episode_seam_leap.py`
past its `_REP0` regex (`:43`, which matches only `L2e Episode bar N (rep 0, ...)`) to every rep,
so it reports the joint k -> k+1 per realiser PAIR**, then re-run it with
`tools/probe_sequence_joint_register.py` on the 8-piece pool named at line 219. Only after that
number exists may a mechanism be proposed -- and the mechanism cannot be a widening of
`_ARPEGGIO_PATTERNS`, for the reason above.

### The blocker that is a ruling, not engineering

Operator, 2026-09-22 (lines 352-386): *"Whether extending it to the figure sits inside
`figure_register_trajectory` or needs its own seam is the first question a build session answers
-- with a measurement, not an assumption. If it turns out it cannot be done without giving the DP
the figure, STOP: that is the option he did not take, and it comes back to him."* That measurement
is taken above and the answer is "its own seam". What is NOT settled, and is his: the seam is
`counterpoint.arpeggiate`, where the anchor's freedom is bounded by chord statement under
truncation, and `c1d9ef730` records that the seat objective cannot pay for it. Also in force:
S13.7 (2026-08-27) and S13.14 (2026-08-28) are NOT reversed
(`docs/Tier4_Specs/register_authority_specs.md:1241`), and #0414/#0417/#0435/#0515 are one defect
(`workflow/continue_code_drain.md:322`), two of whose local repairs were already ear-REFUSED --
`s/f0417-close` tip `470a50697`, `s/f0435-residue` tip `2c3f6b2d2`. Neither touches this path.


## 2026-09-23 -- the ANCHOR SEAM is BUILT (ruling S5.1 item 12) and the named joint is gone; what #0414 still holds

**The ruling** (`algorithmic_fingerprints.md` S5.1 item 12, 2026-09-22): *"#0414's anchor seam may be built in
`counterpoint.arpeggiate`: at a rep joint, register continuity wins over full chord statement when the figure is
truncated. Bob gates."* It answers term 2 above: every carrier shape opened on the slot's ROOT, `_carrier_pls`
can seat a member at one pitch level for 5 of 7 frame positions, so a frame drift of a step or two became a
twelve-semitone joint.

**Built.** `counterpoint.arpeggio_anchor` (new, 11 statements): at the rep's FIRST slot -- the joint -- the carrier
figure is ROTATED through its chord's members (root -> third -> fifth) so its first note is the member whose nearest
reachable pitch level lies closest to the voice's previous close; ties keep the figure as drawn. The shape keeps
its inversion (1-3-1-5-1 on the third is 3-5-3-1-3); later slots are untouched. `arpeggiate._reachable_pls` is now
the one statement of "where a carrier may seat a degree", read by `_carrier_pls` and the anchor alike.
`_ARPEGGIO_PATTERNS` is NOT widened (the c1d9ef730 regression) -- the tuple, its indexing and every episode's shape
draw are unchanged. arpeggiate.py 80/80, `_arpeggio_line` 27/30.

**Measured**, 7 pieces (duetti G/1005, C/1000, C/1001; inventions C/1000, C/1001, G/1000, G/1001), all 0 errors,
`tools/probe_sequence_joint_register.py`, master against the seam:

| consecutive rep units, one voice | master | seam | Bach duetti / inventions |
|---|---|---|---|
| registers OVERLAP | 86.0% | **88.5%** | 91.1% / 94.1% |
| disjoint joints | 78 | 64 | -- |
| joints >= 9 st (units >= 3 notes) | 64 | **39** | -- |
| arpeggio -> transform, disjoint | 36% | 14% | -- |
| transform -> arpeggio, disjoint | 18% | 6% | -- |

**Bob, blind** -- a FAULT-SCOPED pass. Both pieces are refused on grounds the seam does not touch (entries at one
pitch, the missing close, a low stall), and on register continuity:
- duetto G/1005: the bar-4 break he named in the original read is gone (the top now runs G5-E5-B4-E4 where it fell
  G5-E4). Bar 17's octave is *"deliberate ... the best moment in the piece"*. The one broken episode join he lists
  (bar 43, B4 -> A3) is a TRANSFORM rep, identical on master.
- invention G/1000: every break he lists predates the seam (bars 5 and 13 note-for-note identical on master; bar
  11's G3 -> E5 in both) -- support-line and frame joints the carrier's first note does not govern.

### What #0414 still holds

1. **Term 1** -- the certified exchange seats at `spec.opening_octave`, blind to the note before it; the
   arpeggio -> exchange joint is still disjoint 21%. Its module is at 80/80.
2. **The register FUSION at entries** -- homed here by S5.1 item 13, and named again tonight by Bob: invention G/1000
   bars 2, 7 and 21 (the bass a third under the top, *"the two hands tangle into a single band"*), duetto G/1005's
   answer split across two octaves (bar 2 beat 4 -> bar 3, A4 -> E3), and its bars 18-25 sinking into one tenor.
   S2's root: *"one partner of an entry is transposed and the other is not"*.
3. Mechanism (b), weak-beat dissonance density -- never measured across the pool, no live repro.

## 2026-09-23 -- the register FUSION at entries: measured, root-caused, a cure BUILT and REVERTED on its first follow-on fault

Holding 2 above (S5.1 item 13, and Bob blind the same night). Nothing of the build is in the tree.

### Reproduced on master `69e0c6730`

- **invention G/1000.** Bar 2 (exposition): the countersubject B3-C#4 (57-61) over the answer G2-G3
  (42-55), the lines 2 semitones apart at their facing extremes. Bar 7: the bass subject D3-D4
  (47-62) under the countersubject F#4-E4-D4 (62-66) -- the countersubject's floor IS the subject's
  peak. Bar 21: E3-E4 (48-64) under G4-F4-E4 (64-67), the same. The trace's L2d line gives bar 7
  and bar 21 `octaves={1: 2, 0: 3}`, and bar 3 the same pair reversed `{0: 3, 1: 2}` -- where the
  upper voice leads (bars 3, 10, 16, 29) the lines sit 5 apart with a median vertical of 16; where
  the lower leads, 0 apart with a median vertical of 8. Bars 16-20: the upper-led bar-16 subject
  sits high (A4-A5, the arc near its climax) and its countersubject is seated just under it, C#4-A3
  (57-61); the episode keeps the bass there and the bar-20 cadence's bass goes A3 -> D4.
- **duetto G/1005.** Bar 2 (exposition): the answer D4-A4 (62-69) under the countersubject B4-D5
  (66-74), the lines overlapping by 3, a median vertical of 5; bar 3 the lower voice drops to its
  countersubject at E3 (A4 -> E3, -17). Bar 23, the mirror stretto: the follower B3 A3 | G3 B3 E3
  over the leader B2-F#3, half the bar within a major third, and the episode after it stays down
  (bar 24 v0 52-61 over B2).

### The corpus: who yields at an entry

`canonical.db`, the exact entry rows of `tTheme` (head, answer, ritornello, subject at 0.85) in the
staged `inventions` (BWV 772-786) and `duetti` (BWV 802-805) slices, one bar of the movement's own
metre from each entry, both voices sampled every 1/32 on `vNoteStrict`; the upper voice is the
actuator with the higher mean. "Clearance" is the upper line's lowest note minus the lower line's
highest over the window; "dev" is a voice's window mean minus its movement mean (its home). Ours:
the same statistics over seven master pieces (inventions G/1000, C/1000, C/1001, G/1001; duetti
G/1005, C/1000, C/1001), entries from the trace's `L2 Entry` lines.

| | n | median vertical p10/p50 | clearance p10/p50 | entries with ANY vertical within a major third | lead dev p50 | partner dev p50 (p10) | r(lead dev, partner dev) |
|---|---|---|---|---|---|---|---|
| Bach inventions, LOWER leads | 33 | 15 / 20 | 5 / 10 | **1** | **-1.5** | **0.0** (-4.4) | +0.16 |
| ours inventions, LOWER leads | 18 | 8 / 9 | -2 / 2 | **10** | +0.3 | **-3.5** (-9.7) | +0.43 |
| Bach inventions, upper leads | 39 | 10 / 17 | 0 / 9 | 7 | -0.8 | -0.5 | +0.07 |
| ours inventions, upper leads | 14 | 15 / 16 | 5 / 7 | 0 | +0.4 | +2.5 | +0.47 |
| Bach duetti, lower leads | 16 | 10.5 / 20 | 0 / 12 | 1 | +0.5 | -0.8 | -0.62 |
| ours duetti, lower leads | 22 | 7 / 13 | 1 / 8 | 6 | -0.7 | +0.5 (-11.3) | +0.73 |

On a half-bar window Bach's lower-led invention entries sound NO vertical within a major third at
all (median vertical 23.5, clearance p10 8). His exposition answers sit 15-28 apart (median
vertical; one BWV 803 row at 3 is the exception), ours at G/1000 8 and at G/1005 5.

**So the fusion is exact and one-sided:** at a LOWER-voice-led entry our partner sinks onto the
lead, where Bach's partner HOLDS its home and his bass sits a little LOW for its entry. Ours moves
with the lead (r +0.43 to +0.73); his does not (r near 0). The per-bar `gap_q` #0521 matched is a
marginal over every bar, and these entries are its tail.

### Root, from source (master)

1. **The partner is placed from the lead's OPENING note.** `planner/entry_planner_lines.py:165-171`:
   `target = lead_first_pitch +/- cs_anchor`, over `CS_ANCHOR_CANDIDATES`
   (`planner/entry_planner_build.py:54`), a grid written for a counter-voice BELOW the lead
   (`cs_anchor_below = 9`, `036822728`) and mirrored for one above (`824b59fa4`). A subject whose
   body lies above its first note -- `subject_C_10_299` climbs an octave from it -- takes its first
   clean anchor on its own peak. The pair's certifier measures the exchange on the LINES
   (`counterpoint.certify.exchange_shift`: `max(subject) - min(cs)`); the seat measures it on first
   notes. And the partner's own band ranks after that target (`entry_planner_octaves.py:196-202`),
   which is why it moves with the lead.
2. **The gate calls a third clean.** `planner/entry_planner_crossing.py:16,38`: the collision band is
   (-octave, minor third), so a third-apart seat is a PERFECT candidate and the early return
   (`entry_planner_build.py:363-365`) takes it.
3. **The lead cannot yield.** `pl_anchored_octaves` ranks the tessitura cap FIRST
   (`entry_planner_octaves.py:189-202`), so a bass subject that would VISIT below the left hand's
   planning floor (`harpsichord.yaml` `tessitura_low: 41`, F2) for a single note is never seated there
   while any octave stays above it -- `lead_drop` 12/17's target included, which the cap outranks.
   invention C/1000's bar-7 subject (G3-G4) needs one note, E2 (40), to drop. That is stricter than
   the ruling it implements (v1_5 OD-C: *"lines visit below F2, they do not live there"*).
4. **The exposition is the same root in another module.** `exordium/exordium_span_octave.py:40-41`: a
   voice's later event -- the countersubject -- KEEPS the octave number of its first (the subject's
   opening degree) while the answer stacks a key-octave under it, and
   `exordium_safe_octave._score_octave_penalty` (`:98-110`) prices a collision, the tessitura and a gap
   WIDER than 24, never a narrow one. S2's *"one partner of an entry is transposed and the other is
   not"* is literally this line.
5. **Bars 16-20** are the partner glued UP under a high subject, on an arc whose left-hand band itself
   climbs to the left hand's apex, C4 (`arc_planner.voice_register_apex`, 80% up the planning band).

### Built, measured, and REVERTED -- the partner yielded where the lead should have

Predicted in writing first. **(A)** the partner's anchor measured between the lines' FACING extremes
(its lowest note a clearance above the lead's highest, or its highest below the lead's lowest), via an
`anchor_at` on `pl_anchored_octaves`; **(P)** the collision band widened to a major third
(`MUDDY_MIN_SEPARATION` 3 -> 5). One compose of the seven pieces plus sinfonia G/1000, all **0
errors**:

- **The fusion went, at every development entry.** Inventions, lower leads: median vertical p50
  **9 -> 20** (Bach 20), clearance p50 **2 -> 10** (Bach 10), entries with a vertical within a major
  third **10 -> 2** (the two exposition bar 2s, which the exordium seats). G/1000 bar 7 F#5-D5 over
  D3-D4, bar 21 G5-E5 over E3-E4; duetto G/1005's follower at bar 23 an octave up and bar 24 v0 at
  64-73.
- As predicted, inventions G/1000 and C/1000 bar 33 then REPEAT bar 7 note for note (the fused octave
  is refused, the next is off the keyboard). NOT predicted: the seat ledger's novelty now reaches the
  octave above a spent seat -- duetto G/1005 bar 13 (a paste of bar 6 on master) moved up an octave,
  invention G/1001 bar 32 to a median vertical of 33.
- **HARD STOP -- the first follow-on fault.** Raising a partner an octave raises the next episode's
  ARRIVAL while its departure stays, and the carrier travels between them by whole-octave rep joints
  (this finding's own subject, holding 1 and the anchor seam above). New: invention C/1000 bars 8-9
  v0 B5 -> D4 (-21), C4 -> E5 (+16), D5 -> A3 (-17), where master had -9, +4, -5, and bars 5-6
  climbing to E6 (88) over the right hand's tessitura (84);
  duetto G/1005 bar 13 -> 14 G5 -> G4 (-12); duetto C/1000 bar 23 C6 -> E4 (-20); duetto C/1001 bar
  29 C6 -> A4 (-15); invention G/1001 bar 34 A5 -> D4 (-19). E011 screen 57% moved (positional, four
  pieces changed length). Reverted; Bob was not asked. (P) alone reaches the same bar-7 seat in
  C/1000 through the grid's 24-semitone candidate -- read from source, not composed.

**Do not re-propose**: seating the partner by line clearance (A), widening the collision band (P), or
both -- each moves the PARTNER an octave where Bach moves the LEAD, and the episodes either side pay
for it in octave joints.

### What the next attempt must be

The table says who yields: Bach's partner holds its home, his bass drops for its entry. So the entry
is ONE register decision for the pair, ranked in that order -- the lead drops toward its entry floor
first, the partner leaves its home only when the lead cannot -- with (P) so the novelty search cannot
buy a collision. Three things stand in the way, and none is engineering alone:

- the lead's octave ranking must admit a VISIT below the left hand's planning floor, down to the floor
  Bach writes at an entry (38 at a lower-led invention entry, 4 of 33 windows below 41; 41 in the
  Duetti) -- a reading of OD-C, the operator's;
- the lead cannot always carry it: G/1000's bar-7 subject would need B1 (35), under any of those 33
  windows, so there the partner does rise (Bach's upper voice reaches 83-84 at 2 of 33 lower-led
  entries; F#5-D5 is ordinary) -- and any partner move of an octave meets the carrier's octave
  joints, so the attempt is judged on the episode joints either side, not at the entries alone;
- the exposition (4 above) is its own seat and was not touched.

The measuring scripts and the reverted patch are in the session's scratch
(`Temp/claude/f0414/scripts/entry_spacing_{bach,ours}.py`, `Temp/claude/f0414/attempt_A_P.patch`),
not in the tree.

## 2026-09-23 (attempt 2) -- the pair as ONE register decision in Bach's order: the fusion went, the neighbours broke, REVERTED

The section above prescribed it; the coordinator ruled OD-C (delegated by the operator):
`tessitura_low` is a SOFT planning hint (L003, `playability.md` S5), so a lead that visits below F2
at an entry is within the ruling, down to Bach's own entry floor and never below the instrument.

### The entry floor, measured -- and kept

`tools/mine_entry_register.py` -> `data/mined/{inventions,duetti}/entry_register.yaml`: at each exact
entry the lower voice leads, the lowest note it STRIKES in the first bar of its statement (or the
whole subject when that is shorter). **Inventions 38** (BWV 781 bar 28, 33 entries, BWV 778/784
counted out for want of a subject length), **Duetti 41** (BWV 803, 17 entries). The window is
measured, not chosen: a bar alone reads BWV 772's last head restatement into its final cadence's C2
(36), and a whole long subject reads BWV 802's C2 five bars on. The mine reads subject lengths
through the new `analysis.form.subject_length_read`, which also replaces the two hand copies in
`mine_entry_spacing` and `mine_episode_material` (both artefacts regenerate byte-identical). **No
planner reads the table now** -- it is the corpus fact the next attempt starts from.

### Built once, predicted first (scratch `PREDICTION_2.md`)

The grid ran exactly as on master and returned its seat R. Where R sounded any vertical within a
major third (a crossing under an octave included), three seats were judged by one shared judge
(the grid's terms, extracted to `entry_seat_judge`): R; the LEAD an octave away from the partner (a
lower lead down to the entry floor); the PARTNER an octave away from the lead (inside its planning
band). Ranked (errors, inversion, fusion, warnings, crossing, seat reuse, yield rank): a collision
never won back, a repeated seat never beat a fresh one, and Bach's order broke ties.

### What it did -- seven pieces plus sinfonia G/1000, all 0 errors

- **At the entries it did what Bach does.** Inventions, lower leads: median vertical p50 **9 ->
  20** (Bach 20), clearance p50 **2 -> 10** (Bach 10), entries sounding a vertical within a major
  third **10 -> 2** (the two exposition bar 2s). Duetti, lower leads: median vertical 13 -> 16,
  such entries 6 -> 3 (both exposition bar 2s and duetto C/1001 bar 30). The LEAD dropped at
  invention C/1000 bars 7 and 21 and C/1001 and G/1001 bar 20; the partner rose where the lead
  could not (G/1000 bars 7 and 21 would need B1/C2 under 38; duetto G/1005 bar 23 would need B1
  under 41). Invention G/1000 and C/1000 bar 33 came out as master's own notes. duetto C/1000 and
  sinfonia G/1000 byte-identical.
- **duetto G/1005, the named piece, lost two leaps and gained none** (bar 23 F#5 -> B3, -19, and
  bar 25 +12, both gone).
- **Episode rep joints improved** (`probe_sequence_joint_register`): overlap 88.5% -> 89.8%,
  disjoint 64 -> 57, widest hole 12 -> 10 st, joints >= 9 st 39 -> 38.
- **HARD STOP -- follow-on faults, every one where the moved voice meets a neighbour that seats
  itself blind to it:**
  - invention C/1001 bar 21 -> 22 v1 C3 -> D4 (**+14**, master +2) and G/1001 bar 21 -> 22 v1 G2 ->
    A3 (**+14**): the dropped bass runs into an episode whose rep 0 is a TRANSFORM, seated at its own
    planner octave (`probe_episode_seam_leap`: rep-0 seams over 12 st 3 -> 4);
  - invention G/1001 bar 19 -> 20 v1 D4 -> C3 (**-14**): out of the cadence into the dropped entry;
    C/1000 bars 6-7 v1 F3 -> D2 (-15) and A3 -> G2 (-14) on the way into its dropped bar 7;
  - duetto C/1001 bar 28 -> 29 v0 C6 -> A4 (**-15**): the raised partner into the next entry, a
    mirror stretto; invention G/1001 bar 26 -> 27 G4 -> A#5 (+15) and A#2 -> C4 (+14).
  - Removed on the way: G/1001's exchange seam at bar 11 (+17) and leaps of +19, +15 and +20.
- **Missed predictions**, both of the same kind: the trigger reads the entry's WHOLE rendered line
  while the prediction read a one-bar table, so it fired where the table was clean (duetto C/1000
  bar 44, C/1001 bars 12 and 30 -- notes unchanged -- G/1001 bar 13, sinfonia bar 8); and the lead's
  median deviation did not move toward Bach's (+0.3 -> +0.4) because only four entries could drop.
- E011 (onset-keyed): 9.46% of notes moved, 1 piece of 7 bit-identical. Bob was not asked. The
  engine change is reverted; the patch and its three new modules are in the session's scratch
  (`Temp/claude/f0414/attempt2/`).

### What it proves

The pair decision is right AT THE ENTRY in both directions -- the fusion measure lands on Bach's
numbers, and the named duetto clears. What breaks is the neighbourhood: a voice moved an octave at an
entry has to be met by the spans either side, and only the certified arpeggio meets it (it reads
`ctx.arrival` / `ctx.departure` from `driver_spans.planned_stamp_pitches`). The TRANSFORM rep, the
certified EXCHANGE (holding 1 above: `render_certified_exchange` seats at `spec.opening_octave`),
the cadence stamp and a neighbouring entry all seat themselves blind to it, so the octave comes back
as a joint. **So the fusion cure is BLOCKED on the episode renderers reading the entry's planned
register** -- the transform rep and the exchange's opening octave first, then this decision again
from the scratch patch, judged on the same probes. **Do not re-propose** this pair decision alone.


## Resolution 2026-09-23 -- SUPERSEDED by the register authority's entry decision (`register_authority.md` §6.x)

Disposition set by the drain session under the operator's delegation of 2026-09-22.

| what this finding held | outcome |
|---|---|
| duetto C/1018's four passages (the filed repro) | dead with its subject (`prize_C_22_56` left the library) |
| term 2 -- the carrier's rep joint quantised to an octave | **BUILT**: the anchor seam, `69e0c6730` (ruling S5.1 item 12); joints >= 9 st 64 -> 39, Bob's named bar-4 break gone (fault-scoped pass) |
| the register FUSION at entries (homed here by S5.1 item 13) | measured and root-caused (sections above); two cures built at the entry, both reverted on follow-on joints (the second preserved at `2fc70b642`); the pair decision is RIGHT and blocked by neighbours that do not read the entry's register -> `register_authority.md` §6.x, with its re-entry condition |
| term 1 -- the certified exchange seats blind to the note before it | the same piece-level authority -> §6.x |
| the exposition's bar 2 and invention G/1000 bars 16-20 | -> §6.x |
| mechanism (b), weak-beat dissonance density | never measured across the pool, no live repro, no listener has named it since the filed piece died -- not pursued (E011: a statistic nobody heard) |
| the entry-downbeat parallel octaves of the dead piece | warnings on a dead repro, ~1.2% of its notes -- not pursued (E011) |

**Kept on master from this finding's work:** `counterpoint.arpeggio_anchor` and `arpeggiate._reachable_pls`; the
entry-floor mine (`tools/mine_entry_register.py`, `data/mined/{inventions,duetti}/entry_register.yaml`); the shared
subject-length reader (`analysis.form.subject_length_read`).

**Reopen** only through §6.x's re-entry condition. **Do not re-propose** the partner-measured-from-the-line cure,
the pair decision before its neighbours read the entry register, or any item of this finding's hazard lists.
