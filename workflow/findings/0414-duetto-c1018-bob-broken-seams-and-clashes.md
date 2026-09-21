---
id: 414
slug: duetto-c1018-bob-broken-seams-and-clashes
severity: medium
disposition: open
scope: episode.render_certified_exchange, episode.render_certified_arpeggio, episode.solver_pair, driver_pipeline._render_episodes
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
