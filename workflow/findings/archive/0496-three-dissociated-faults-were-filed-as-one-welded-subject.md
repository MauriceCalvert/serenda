---
id: 496
slug: three-dissociated-faults-were-filed-as-one-welded-subject
severity: high
scope: planner.exhibition_ledger (axis 1 -- RULED and BUILT 2026-09-22: the invention now deploys the octave exchange and the mirror stretto), counterpoint.gesture_compose (the 1-bar frames' zone split), episode.render_repetition (the arpeggio carrier's share of every episode rep)
disposition: superseded
rules: []
blocked_by: []
---

# Three dissociated faults were filed as one welded subject: the invention's LEDGER holds one combination, the duetto's SUBJECT holds one material, and nine of ten episode reps are the arpeggio carrier

## CURRENT STATUS 2026-09-22 (evening) -- supersedes "What a session can do next" and "What only the operator can decide" below

Everything that section says is waiting on the operator has been ruled. The rulings are recorded in
`docs/Tier3_Design/algorithmic_fingerprints.md` §5.1 (items 3-6, 13, 14), given on a completion audit
while this drain was working the finding:

| axis | state | owner |
|---|---|---|
| 1 LEDGER | **RULED and BUILT** (`2194e89a7`): the invention deploys `exchange [8]` and the mirror stretto. Its publish gate was broken twice and is REPAIRED here (section 12) -- `--publish` refused every duetto that deploys the octave | done; residue = Bob's "the subject refuses to travel" (section 11), re-judged after the re-sweep |
| 2 ZONE | construction refusal BUILT (`8805922fa`), inert until the six-frame re-sweep. **The re-sweep is ruled to run NOW, after the stretto certifier's parallel-unison fix, and Bob ranks the demos** (§5.1 items 3-5) | the fingerprints session (`s/fingerprints-rulings`), by agreement 2026-09-22 |
| 3 REALISATION | **APPROVED** (§5.1 item 6), then **BUILT and EAR-REFUSED** (last section): the inversion works as ruled (carrier 50/58 -> 18/58 reps on invention C/1000, 0 errors, `chord_not_stated` 38 -> 35 over 8 pieces) and the duetto passes, but Bob refuses the invention twice -- its same-key episodes are an ostinato once the carrier stops hiding them, and following the grammar walk's roots only *"shuffles four cells"*. Held on `s/f0496-axis3` (`7dc14d7aa`), never merged | fingerprints **W6 §3** (a sequence whose roots follow a fixed interval), which the inversion then serves |

**Homing, ruled the same day (§5.1 item 13):** the duetto's isolated single-bar repeat shape (section
3) belongs to axis 3; the bare quarter-note octave on beat four at every statement end (invention
C/1000 bars 4/6/10/22/29/33, "unowned" below) goes to fingerprints **W4**, not here; the register
fusion the literal-paste / bar-13 items point at goes to **#0414**.

## READ THIS FIRST -- the filed premise is refuted, and what is left is THREE axes that must not be fixed as one

Filed 2026-09-20 on one sentence: *"the subject is welded to its countersubject as a two-bar block
the piece can only transpose and stamp."* Three sessions worked it under that premise. **Every
measurement taken since refutes it**, and what is left underneath is three faults that dissociate.

**The subject's LENGTH is not the variable, measured twice.** Over all six committed frames
(`tools/probe_subject_zones.py`, re-run 2026-09-22 -- every number reproduced to the row), the
2-bar frames are NEVER developmentally barren and the 1-bar frames routinely are:
`4-4_2bar_bar_2v` and `4-4_2bar_bar_2v_line` give **0 of 500** rows one distinct material, while
`4-4_1bar_bar_2v` gives **10 of 33 prizes (30.3 %)** and `4-4_1bar_bar_2v_line` **8 of 13
(61.5 %)**. And directly on the piece this finding is named after, composed BOTH ways on master's
tip (`--mechanical --no-pdf --no-annotate`, both 0 errors):

| | the genre's own seed draw | this finding's `## Repro` pin |
|---|---|---|
| `subject_length_bars` | **1** (drawn; `subject_length_source: inventions`) | **2** (pinned) |
| library row | `subject_C_10_299` (`4-4_1bar_bar_2v_line`, 12 notes, head 3) | `subject_C_2_38` (`4-4_2bar_bar_2v_line`, 20 notes, head 5) |
| distinct materials | **3** (all four zones viable) | **3** (all four zones viable) |
| row certifies | self `[]`, mirror `[]`, invertible `[8]` | self `[]`, mirror `[]`, invertible `[8, 12]` |
| `L1 Exhibition` | `[inversion@None bar 13]` -- ONE | `[inversion@None bar 13]` -- ONE |
| surface | 37 bars, 643 notes, 8 warnings | 37 bars, 616 notes, 5 warnings |

**Doubling the subject changes the material not at all and the ledger not at all.** The two-bar
subject this finding was named for has FULL material wealth and the SAME one-combination ledger.
The weld is not the fault, and a longer subject is not the fix.

### The three axes

| | axis | where it lives | `invention C/1000` | `duetto G/1005` |
|---|---|---|---|---|
| 1 | **LEDGER poverty** | `planner.exhibition_ledger` + the genre's `deploy_*` knobs | **ONE** combination | six |
| 2 | **ZONE poverty** | the 1-bar frames' library rows (`counterpoint.gesture_compose`) | 3 materials -- fine | **ONE** material |
| 3 | **episode REALISATION** | `episode.render_repetition` -> `render_certified_arpeggio` | **52 of 58 reps (89.7 %)** the arpeggio carrier | 27 of 35 (77.1 %) |

Axes 1 and 2 are **exactly inverted between the two genres**, which is why a single fix aimed at
*"the piece only stamps its subject"* would repair one and miss the other. Axis 3 belongs to
neither count: it is downstream of both, and it is the largest single number in the finding.

The ear says the same thing independently. Two blind reads on 2026-09-22, told nothing about
zones, ledgers or what either piece was for, named **two different faults** -- the duetto's harmony
never moves, the invention's key plan is *"a real plan and the one structural virtue I will not
qualify"* while its devices are absent. The full quotations are at the foot of this file.

### What a session can do next, without the operator

- **Axis 2** -- build the construction-time refusal named in section 6 below
  (`counterpoint.gesture_compose._draft` refusing a draft whose fortspinnung or kadenz zone holds
  under two notes, beside `is_legal` and `arrives` in the same retry loop). It changes no composed
  note until the six-frame re-sweep runs, and that sweep is ear-gated and homed in
  `workflow/todo.md`; the same entry already records that the sweep must gate on the zone split.
- **Axis 3** -- measure it. Nothing in the campaign has ever counted how often an episode rep is
  realised by the arpeggio carrier, and the number is 9 in 10. Its corpus counterpart cannot be
  quoted yet: `episode_material.yaml`'s `free: 78 of 89` is semitone-exact by its own caveat and
  Bach sequences diatonically, so **W6's diatonic matcher is the blocker on the corpus half**.

### What only the operator can decide

**Axis 1 is his, not a session's.** The invention's ledger is capped at one combination by a
standing ruling, not by a defect: `data/genres/invention.yaml` declares no duetto device block, so
`DeviceSchedule.from_brief` hands `build_ledger` `deploy_exchange=()` and
`deploy_mirror_stretto=False`, and `stretto: optional` rests on the **2026-08-16 ruling**
*"inventions are not stretto pieces; stretto is fugal -- reserve it for the fugue."* Both composed
rows above certify invertibility (`[8]`, `[8, 12]`) that the genre never deploys.

That ruling now sits against two independent readings:

- **the corpus** -- `data/mined/inventions/entry_spacing.yaml` records **23 entry piles across 13
  of the 15 inventions, 13 of them at the exposition** (a pile being a gap at or under the
  subject's length), verified here from `pile_sizes {2: 17, 3: 3, 4: 3}` and
  `pile_stations {exposition: 13, middle: 5, far_point: 2, return: 3}`;
- **the ear** -- blind Bob's *"no stretto ... these are the devices of the genre and they are
  absent."*

**This is an operator question and is named as one.** A session must not turn on a device the
ruling turned off. Until he rules, axis 1 is not workable and nothing below should be read as
licence to deploy one.

## The filed premise (2026-09-20) -- REFUTED, kept as the record

Blind Bob, on `invention C/1000` (2-bar subject) after #0490's carried arrivals landed, asked for
the single biggest obstacle to the piece being worth hearing (`output/bob_release_invention_C_1000.md`,
2026-09-20):

> **The subject is welded to its countersubject as a two-bar block that the piece can only
> transpose and stamp down whole.** Seven statements, never inverted, never in stretto, never
> re-counterpointed, fragmented exactly once in 37 bars.
>
> Everything above is downstream of that. The episodes are anonymous because there is no motivic
> residue to sequence. The recapitulation is literal because a piece with no developmental
> vocabulary has no other way to return. The punctuation is uniform because the joints are all the
> same joint -- the end of the same tile.

And explicitly, on the work that had just been done:

> **Do not treat this as a cadence problem.** Inserting rests or varying the beat-four octaves
> would give you a better-ventilated version of the same inert object. The fix is upstream.

His measurement: the head bar appears seven times, its consequent follows every single time, and
its countersubject accompanies every statement after the first -- **14 of the 37 bars, 38 % of the
piece, only ever transposed and laid down whole.** Entry spacings 2, 2, 4, 12, 7, 4 -- never under
two, so never in stretto.

## The root is the FRAME, not the planner

The trace's exhibition line for that piece is the whole story:

```
L1 Exhibition: [inversion@None bar 13]
```

One combination. W2 built a ledger that exhibits every certified device once, in order -- and for
this genre the ledger has almost nothing to exhibit, because `data/genres/invention.yaml` draws
from the DCP **line frame** (`4-4_{1,2}bar_bar_2v_line`, `invertible: false`), promoted 2026-09-16
after the operator's blind ear preferred its countersubject 11-4. A line-frame row certifies no
invertible counterpoint and, on these draws, no stretto offsets -- so `stretto: optional` and
`pile_floor() == 1` are not a planner choice, they are the frame reporting that it has nothing.

So the engine is working as built and the material it is given cannot be developed. That is why
the episodes fall back on generic scale-and-arpeggio work: there is no motivic residue to sequence
because the subject has never been taken apart.

## Two of Bob's sub-faults are already owned elsewhere

- *"Never inverted"* is perceptually true and mechanically false: there IS an inversion, at bar 13,
  and Bob said in his previous report that it is *"the one place a listener most needs to hear the
  line ... the bar where the two voices collapse into each other"*. The inversion is inaudible
  because the register fuses -- **#0466**.
- The literal reprints (bars 28-29 and 32-33 against 5-6 and 9-10, note for note in both voices)
  are **#0466** too, measured there: the seat search has one to four real choices of thirty-six.

What is left over, and is this finding's, is the absence of a developmental vocabulary at all.

## Also observed, unowned, and worth its own look

> Six times -- bars 4, 6, 10, 22, 29 and 33 -- the piece does the identical thing: both voices
> strike a bare octave, a quarter long, on *beat four*, and then the sixteenths resume on the next
> downbeat. A bare octave is the thinnest sonority available and it is being used as the recurring
> full stop. It does not land. It clears its throat. Six times.

Nothing in the campaign names that gesture; it is not a planned cadence (the piece has exactly
three) and it is not the carried arrival. Whatever places it is placing one thing six times.

## Why this is filed rather than fixed

It lands in **W7** (the subject frame -- "ruling first" in the campaign) and in what **W2**'s ledger
can be given to exhibit. The campaign's own order has W7 late, and its ruling names the real fork:
deeper sweeps and the double gate on the numbers, a declared rung per frame, or stay where we are.
Choosing between an invertible frame (which the ear ranked BELOW the line frame in 2026-09-16's
blind test, 11-4) and a developable one is exactly an operator ruling, not a session's call.

**It also reframes the campaign's binding constraint.** #0466 blocks the audition; this blocks the
music being worth auditioning. A better-ventilated inert object is still inert -- Bob's words, and
he said them about work that had just landed.

## Repro -- CORRECTED 2026-09-22: the filed repro names a DIFFERENT piece from the one measured

The invention's subject length is **drawn per seed** (`subject_length_source: inventions`), so
`invention C/1000` means two different pieces depending on whether a brief pins the length, and
two sessions measured one each under the one name. Both are reproduced here, both 0 errors.

**A. The genre's own draw -- this is the piece the 2026-09-21 measurement and both 2026-09-22
blind reads were taken on** (37 bars, 643 notes, 8 warnings; row `subject_C_10_299`, a **ONE**-bar
frame):

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1000 --out output\f0496_inv --no-pdf --no-annotate --mechanical
```

**B. The filed repro, which pins two bars** -- a different piece (37 bars, **616** notes, 5
warnings; row `subject_C_2_38`, a two-bar frame), and the one the 2026-09-20 blind read describes:

```
genre: invention
home_key: C
subject_length_bars: 2
```

```
.venv\Scripts\python.exe tools\compose.py <brief> --seed 1000 --out output\f0496_inv2 --no-pdf --no-annotate --mechanical
```

**Both print `L1 Exhibition: [inversion@None bar 13]`** -- one combination -- and both rows offer
three distinct materials. That identity across the two lengths is the refutation at the top of
this file. `workflow/todo.md` already records the general lesson: a finding filed on a composed
piece must state WHAT makes the repro reproduce, not the seed alone.

## The material half of this finding has an answer, and it is not the material (2026-09-20)

This finding has been read as a MATERIAL problem for three sessions: #0497 measured which rows can
stretto and swept for better ones, #0503 measured that the harmonic span is the frame's and swept a
frame that gives a 1-bar subject two chords. That frame was built, three duetti were composed off it
and blind Bob refused every one -- see #0503 for the full result, and do not promote the frame.

Two roots came out of it, both in the certifier rather than the library:

- **#0511**: `subject_dcp_stretto._check_verdict` rejects any offset whose overlap sounds a 2nd,
  4th, 7th or tritone on a STRONG beat, so no certified stretto in any frame can contain a
  suspension -- the one figure that makes the device audible as counterpoint. The system's own
  `checker.piece_checker_dissonance` admits exactly that figure, so the two halves disagree.
- **#0509**: the same gate compares semitone classes, so a chain of diatonic tenths (a scalar head
  delayed by a whole number of its own note values) certifies as perfect counterpoint.

So "the invention can only stamp its subject, never develop it" is not going to be fixed by a deeper
sweep or a better screen over rows. The exhibition ledger's devices are drawn from a certified set
that is selected for frictionlessness, and #0500 then truncates what does fire.


## STATUS 2026-09-21 -- the alignment gate's TAIL clause is fixed, and it was the largest rejector

Measured gate-by-gate over the committed frames' own rows (`tools/probe_stretto_gate.py`,
verified against the live certifier on 8,000+ offsets with zero disagreements, its prize counts
reproducing each manifest's own `prize_count`):

| refusal | `4-4_1bar_bar_2v` (2,514 delays) | `4-4_2bar_bar_2v` (4,621 delays) |
|---|---|---|
| align: straddle | 693 (27.6%) | **3,091 (66.9%)** |
| align: past_last_onset | **1,532 (60.9%)** | 1,399 (30.3%) |
| parallel | 27 | 70 |
| strong dissonance | 99 | 50 |
| viable | 157 (6.2%) | **8 (0.17%)** |

`_follower_onsets_aligned` refused 88.5% and **97.2%** of all candidate delays before a single
vertical was judged, so every gate this cluster names saw at most 3% of them. The TAIL branch
(`nxt is None` -- a follower onset past the leader's LAST onset, refused although no attack
remains there to be straddled) was never the rule the gate's docstring stated, and it is now
relaxed by operator ruling. The straddle rule and the half-span bound are untouched.

Effect on the committed rows, no re-sweep: prizes **33 / 13 / 0 / 0 / 0 -> 94 / 48 / 4 / 1 / 1**
across the five frames. **Every 2-bar frame is off zero**, which is W7's founding problem.

> **SUPERSEDED 2026-09-21, later the same day.** Re-measured against the live certifier after
> #0500 and #0519 landed, the five are **73 / 43 / 1 / 0 / 0**, so *"every 2-bar frame is off
> zero"* no longer holds -- two of the three are back at zero. #0509's lockstep class, absent
> when the line above was measured, is the mover. See section 4 of the 2026-09-21 measurement
> below and the re-sweep entry in `workflow/todo.md`.
Corroborated on the corpus: Bach's own duetto subjects went from 2 of 23 self-delays admitted to
14 of 23, and all three now admit one (`data/mined/duetti/stretto_alignment.yaml`).

The manifests are now STALE -- they record certified sets the old gate produced -- so a re-sweep
and promotion is owed, and that is ear-gated (blind Bob on the `.note`, then the operator's blind
ranking). Full analysis: `docs/Tier3_Design/algorithmic_fingerprints.md` section 4, W7.

> **REHOMED 2026-09-21 to `workflow/todo.md`**, so it does not retire with this finding. That
> entry carries the state, the instrument and the re-measured divergence (**1,546 offsets, not
> 98** -- the 98 is only the LOST half); do not restate the obligation here.

---

## MEASURED 2026-09-21, first session after the block lifted -- the premise is REFUTED and the root is not where this finding put it

Blocked on #0500 / #0509 / #0511, all now closed. Baselines recomposed on master's tip in
`serenda-wt/f0496-develop` (`--mechanical --no-pdf --no-annotate`), both **0 errors**:
`invention C/1000` (37 bars, 643 notes, 8 warnings) and `duetto G/1005` (49 bars, 732 notes,
2 warnings). Everything below is measured on those two surfaces, the corpus DB, and all six
committed library frames.

### 1. The title is wrong. It is the ONE-BAR subject that cannot be developed, not the two-bar one

An episode is *"a sequence of transposed repetitions of a paired skeleton"* cut from one of the
subject's four zones (`episode/_readme.md`; `episode_planner_skeleton.extract_all_skeletons`,
`episode_planner_material.skeleton_for`). Which zones EXIST is decided by
`pair_export.subject_zones` from the row's own `kopfmotiv_notes`, and a zone holding fewer than
two notes in either voice is not viable. `inverted_kopfmotiv` is the head read upside down, so
the count that matters is DISTINCT MATERIALS -- head / spin / close -- and 1 means the piece has
exactly one object and can only transpose it.

Every row of every committed frame, through `pair_from_survivor` then the planner's own
`_zone_viable` (`tools/probe_subject_zones.py`, new here):

| frame | stratum | rows | ONE MATERIAL |
|---|---|---|---|
| `4-4_1bar_bar_2v`      | prizes   |  33 | **10 (30.3 %)** |
| `4-4_1bar_bar_2v`      | subjects | 500 | 96 (19.2 %) |
| `4-4_1bar_bar_2v_line` | prizes   |  13 | **8 (61.5 %)** |
| `4-4_1bar_bar_2v_line` | subjects | 500 | 98 (19.6 %) -- 2 of them viable in NO zone at all |
| `4-4_2bar_bar_2v_line` | subjects | 500 | **0 (0.0 %)** |
| `4-4_2bar_bar_2v`      | subjects | 500 | 0 |

**The 2-bar frames are never barren; the 1-bar frames are barren in one row in five, and in the
PRIZE stratum in one row in three to two in three.** This finding, its `## Repro`, and three
prior sessions all pursued the 2-bar block. The 2-bar block is the only one that always has
something to develop.

### 2. The duetto and the invention do NOT share a root. They are dissociated, each way round

The convergence is real as a SYMPTOM and false as a cause. The two pieces fail on opposite
halves, and swapping the diagnoses falsifies each:

| | `invention C/1000` | `duetto G/1005` |
|---|---|---|
| drawn row | `subject_C_10_299` (12 notes, head 3) | `prize_C_24_02` (7 notes, head **5**) |
| distinct materials | **3** (all four zones viable) | **1** (`kopfmotiv` + its inversion only) |
| episode zones actually spun | kopf 2 / kadenz 2 / fortsp 2 / inv 2 -- **even over all four** | **11 of 13 `kopfmotiv`**, 2 inverted |
| `L1 Exhibition` | `[inversion@None bar 13]` -- **ONE combination** | six: 3 exchanges, inversion, mirror stretto, stretto |
| row certifies | `stretto_offsets: []`, `inversion_stretto_offsets: []`, `invertible_at: [8]` | self 1/2, mirror 1/2, `invertible_at: [8, 10, 12]` |
| bars in a note-for-note repeated class | 2 of 37 (5.4 %) | 8 of 49 (16.3 %) |

The invention has zone WEALTH and ledger POVERTY. The duetto has ledger WEALTH and zone POVERTY.
Neither diagnosis transfers.

**The duetto's mechanism reproduces Bob's sentence exactly.** He refused it blind with *"bars 3,
9 and 16 note-for-note identical in both voices"*. Signing each bar as both voices' (midi
sequence, onset+duration sequence) returns the class **[3, 9, 16, 42]** -- his three bars and a
fourth. `prize_C_24_02` is degrees `[1,2,3,1,5,5,5]` with a 5-note head, so its spin zone is one
note and its close zone is one note; the planner has the head and nothing else, and 11 of 13
episodes spin it.

**The invention's mechanism is the ledger, not the material.** `build_ledger` can hold only what
`DeviceSchedule` deploys and the pair certifies. `invention.yaml` declares no device schedule, so
`deploy_exchange = ()` and `deploy_mirror_stretto = False`: its ledger can contain inversion and
self-stretto and nothing else. Its frame's manifest certifies a self-stretto for **14 of 500**
rows (2.8 %). So ~97 % of invention seeds get a ledger of exactly one combination -- which is the
`L1 Exhibition` line this finding quoted, explained without reference to the subject's material.

### 3. Repetition is NOT the invention's fault, and the duetto's is a SHAPE, not a rate

Bar-object identity (both voices, note for note) over the corpus, through `voice_rows`:

| population | bars in a repeated class | longest repeated SEGMENT |
|---|---|---|
| Bach, 15 inventions | 26 of 508 (**5.1 %**) | 0 bars in 11 of 15; max 3 |
| Bach, 4 duetti | 80 of 369 (**21.7 %**) | 0, 1, 7, **16** |
| ours, `invention C/1000` | 2 of 37 (**5.4 %**) | **1** |
| ours, `duetto G/1005` | 8 of 49 (**16.3 %**) | **1** |

Our invention sits on Bach's invention rate. Our duetto sits INSIDE Bach's duetto range, so the
rate is not the fault. What is outside is the shape: Bach's duetto repeats come in RUNS -- BWV
803 reprises 16 consecutive bars, BWV 805 seven -- because they are reprises. Ours are **eight
repeat-pairs, every one an isolated single bar**, four times BWV 802's isolated-bar density
(0.163/bar against 0.041). *"Runs of ONE"* is also #0513's finding on the cello prelude; this is
the second genre to state it, and it is a description of stamping rather than of returning.

### 4. WHY the prize stratum is the barren one: the self-stretto selects for it

On `4-4_1bar_bar_2v`'s 500 `subjects:` rows, split by what the row certifies:

| | rows | one material |
|---|---|---|
| WITH a certified self-stretto | 93 | **34 (36.6 %)** |
| without | 407 | 62 (15.2 %) |
| WITH a mirror stretto | 68 | 14 (20.6 %) |
| without | 432 | 82 (19.0 %) |

**2.4x, and on the line frame 2.7x (50.0 % against 18.7 %). The mirror stretto and the
invertibility distances show no effect at all -- it is the self-delay alone.** W7 already
measured the mechanism from the other side: a self-strettable subject is one that lands on its
own onset lattice at every delay, which wants few distinct note values and a long opening. That
is the same shape that makes `subject_zones` hand the head everything.

So this finding's own closing sentence -- *"the certified set is selected for frictionlessness"* --
is correct and now has a number on it, but it points at the ZONE SPLIT, not at the device list.

### 5. Bach's own subjects pass our zoner, so the zoner is not the defect -- the LIBRARY is

Bach's measured invention and duetto subjects, cut from the corpus at the T1 onset length and put
through `subject_import_zones.head_notes` + `pair_export.subject_zones`:

    BWV 773  36 notes  head 6  (6, 25, 36)   3 materials
    BWV 774  12 notes  head 3  (3,  8, 12)   3
    BWV 775  12 notes  head 3  (3,  8, 12)   3
    BWV 779   6 notes  head 2  (2,  4,  6)   3
    BWV 781   9 notes  head 2  (2,  6,  9)   3
    BWV 803  13 notes  head 3  (3,  9, 13)   3
    BWV 805  48 notes  head 6  (6, 34, 48)   3
    BWV 772   8 notes  head 6  (6,  7,  8)   1
    BWV 804   3 notes  head 2  (2,  2,  3)   1   (a 3-note subject cannot hold three zones)

**7 of 9 zone to three materials.** Bach's heads are 2-6 notes of subjects 6-48 notes long. Ours
are 5 of 7. The formula is not what fails; what it is given is.

And the head length is not derived on our rows either: a composed row's zones are truthful, so
`kopfmotiv_end` is the GESTURE's own head (`gesture_compose`, `Subject.zones`).
`prize_C_24_02`'s recipe is `arpeggio(0, 1, 2, 0, 4)+seq(x4)+arpeggio+close(1/4)` -- a five-note
arpeggio head on a seven-note subject. Nothing bounds a composed head against the subject's total
note count, and on a 1-bar frame there are only 6-12 notes for it to eat.

### 6. The smallest correct seam, and why this session did not build it

**`counterpoint.gesture_compose._draft` must refuse a draft whose fortspinnung or kadenz zone
holds fewer than two notes** -- beside `is_legal` and `arrives` in the same retry loop, a refusal
at the point of construction rather than a repair afterwards (no "fixer"; fix at source). Every
alternative is worse:

- moving the zone FORMULA is refused: `subject_import_zones` records that the head boundary
  drives `derive_answer_type`, so it changes the answer every piece sounds;
- teaching the episode planner to vary what it spins when only one zone exists is a knob -- it
  would alternate head and inverted head to hide the poverty, not remove it;
- a deeper sweep is refused by this finding's own history (#0497, #0503).

**It is not built here because it is a LIBRARY change: it only reaches the music through a
re-sweep and a promotion, and that is ear-gated and already owed.** The six-frame re-sweep is
tracked in `workflow/todo.md` (rehomed 2026-09-21); this session re-measured its divergence there
and added the zone gate to what that sweep must gate on. Building the refusal without the sweep
would change nothing audible; building both without the ear would spend the audition this
finding's fix has to pass.

### 7. The invention half is an OPERATOR RULING, and it is W7's fork, unchanged

`invention.yaml` deploys no exchange and no mirror stretto, and `stretto: optional` rests on the
2026-08-16 ruling *"inventions are not stretto pieces; stretto is fugal -- reserve it for the
fugue."* Under the live certifier the invention's own frame certifies a mirror stretto for **292
of 512** rows (57 %) and a self-stretto for 92 (18 %), against the manifest's 52 and 27. So the
devices Bob heard missing are certified and deliberately not deployed. Turning either on
contradicts a standing ruling and is exactly W7's declared fork; the corpus is not neutral on it
(`entry_spacing.yaml`: 23 entry PILES across 13 of Bach's inventions, 13 of them at the
exposition, a pile being a gap at or under the subject's length), but the corpus is a diagnostic
here, not the work item.

### 8. Outstanding, carried not filed (the operator must approve a finding and he is asleep)

- **2 rows of `4-4_1bar_bar_2v_line` are viable in no zone at all** and abort the whole compose
  through `extract_all_skeletons`' assertion, which names neither the row nor the frame. Drawable
  by seed. The correct repair is the same construction-time refusal as S6, so it is the same work.
- **`episode_material.yaml`'s `free: 78 of 89` cannot be read as an answer** and its own caveat
  says so: the matcher is semitone-exact and Bach sequences diatonically. The diatonic matcher is
  still owed (W6) and no measurement here needed it, but nothing in the campaign should quote that
  78 until it lands.
- **Doc drift repaired in this commit**: `algorithmic_fingerprints.md` W7's prize projection
  (`-> 94 / 48 / 4 / 1 / 1`) and its claim that every 2-bar frame is off zero are refuted by the
  live certifier and are corrected there and in `workflow/todo.md`.

## 2026-09-22 THE DISSOCIATION IS CONFIRMED BY THE EAR — two blind reads, two different faults

The falsifiable test this finding's measurement proposed has been run: *if the invention and the
duetto fail by different mechanisms, Bob should name TWO DIFFERENT faults without being told to
look for either.* He was asked the same questions about both pieces, blind, told nothing about
zones, ledgers or what either piece was for. **He named two different faults.**

### `duetto G/1005` — the HARMONY does not move

> *"Bars 1-16 have no harmonic event of any kind -- seven subject entries at only two pitch levels
> (G4 and G2/G3), **not a single accidental in sixteen bars**, and bars 3, 9 and 16 note-for-note
> identical in both voices -- so a third of the piece circles instead of moving."*

### `invention C/1000` — the harmony DOES move, and the subject is never worked

He credits the very thing the duetto lacks, unprompted and emphatically:

> *"Key plan: C (1-11) → G (12-20, cadence at 20) → D minor / G minor (21-28, cadence at 28) → C
> (29-33) → dominant pedal on G (34-35) → C. The two cadences are articulated by genuine rhythmic
> thinning. **This is a real plan and the one structural virtue I will not qualify.**"*

and then names a completely different fault:

> *"The subject is restated note-for-note -- identical pitches, identical rhythm, identical voice,
> identical octave -- at bars 1, 3, 10 and 29... **No inversion exists anywhere in the file.** I
> scanned both voices for the inverted interval series allowing up to three mismatches: zero hits.
> **No stretto** -- the nine statements occupy bars 1, 2, 3, 7, 10, 16, 21, 29, 33 and never
> overlap. **No augmentation or diminution of the complete subject.** These are the devices of the
> genre and they are absent."*

**That is this finding's `[inversion]` — one combination — heard from the other side, and arrived
at by his own interval scan rather than by impression.** He also corroborates the zone half without
being asked: he inventories **seven identifiable ideas**, three independent, five traceable to the
subject, and concludes *"the material is not thin."*

### So the two roots are confirmed distinct, and must not be fixed as one

| | `invention C/1000` | `duetto G/1005` |
|---|---|---|
| measured here | 3 materials, ledger of **one** combination | 1 material, ledger of **six** |
| Bob's verdict | key plan REAL and credited; **devices absent** | **no harmonic event**; the journey never happens |
| the fault | device poverty on a good plan | pitch-level poverty; the plan is not sounded |

The invention's journey happens and its subject is never worked. The duetto's subject is worked
six ways and its journey is never sounded. **A single fix aimed at "the piece only stamps its
subject" would address one and miss the other**, which is what the shared symptom invited.

### New, and not in the measurement above

Bob locates a third thing neither the zone nor the ledger count reaches: **roughly ten of the
invention's thirty-seven bars are generic passagework that owes the subject nothing** -- his
"idea C", bars 4, 12, 15, 25, 30 and their partials, *"broken triads over an octave-alternating
bass... would sit unchanged in any piece in this key."* The episodes are not failing to develop the
subject; a third of them are not made of it at all. That is a separate axis from both counts here
and belongs to whoever takes the episode material question (W6's diatonic matcher, outstanding
item 2 above).

---

## AXIS 3, 2026-09-22 -- the generic passagework is the ARPEGGIO CARRIER, and it takes 9 of every 10 episode reps

The third axis was recorded above as an ear observation with no mechanism and no owner. It has
both, and neither is the zone count or the ledger count. It needs no ear to see: the trace names
the carrier on every repetition, and nothing in the campaign has ever counted them.

An episode repetition is realised by the first certified path that seats
(`episode.render_repetition`): scheduled exchange, then the compound carrier, then
`render_certified_arpeggio`, then the joint transform loop. Counted off the traces of the three
baselines:

| piece | episode reps | **arpeggio carrier** | transform | exchange |
|---|---|---|---|---|
| `invention C/1000` (drawn, 1-bar) | 58 | **52 (89.7 %)** | 6 | 0 |
| `invention C/1000` (pinned, 2-bar) | 27 | **21 (77.8 %)** | 5 | 1 |
| `duetto G/1005` | 35 | **27 (77.1 %)** (19 plain + 8 compound) | 4 | 4 |

`render_certified_arpeggio`'s own docstring describes precisely what Bob heard, because it is what
it was built to do (#0314, from BWV 779 b12-14): *"one voice ARPEGGIATES the local chord (spelling
root/third/fifth as a broken figure) while the other runs the SUBJECT as a scale."* Bob's *"broken
triads over an octave-alternating bass"* is that carrier voice, heard.

**So the device is corpus-grounded and correct; what is unmeasured is its RATE.** It was built to
clear `chord_not_stated` on static two-voice episodes and it is now the realisation of nine
repetitions in ten. The zone the planner chose barely reaches the surface: the invention spreads
its skeletons evenly over all four zones (fortspinnung 18, inverted_kopfmotiv 16, kopfmotiv 14,
kadenz 10) and then renders 52 of the 58 as an arpeggio against a scale. **That is why axis 2's
zone wealth bought the invention nothing audible**, and it is a third mechanism, not a symptom of
either count.

It is also present in the genre that has no zone problem at all (the duetto, 77.1 %), which is the
dissociation test passing a third time.

### Where axis 3 points

- **Owner: `episode.render_repetition`'s carrier order**, not the library and not the ledger. The
  question is how often Bach's episodes take the division-of-labour device against how often ours
  do, and the answer decides whether the order needs a budget.
- **Blocked on W6's diatonic matcher for its corpus half.** `data/mined/inventions/episode_material.yaml`
  reports `upper_material {head: 0, tail: 11, countersubject: 0, free: 78}` of 89 (lower 80 of 89),
  verified here -- and its own caveat forbids reading it as an answer: *"the matcher is
  semitone-exact ... Bach sequences diatonically, so a diatonically transposed quotation reads
  free here. The free share is an upper bound on free writing, and a large one."* **Nothing in the
  campaign may quote the 78 until the diatonic matcher lands.**
- **Not ear-gated to measure.** The rate is a trace count. Only a change to the carrier order
  would need the ear.

## VERIFICATION 2026-09-22 -- what was re-measured on master's tip, and what moved

Re-run in `serenda-wt/f0496-rescope` off master `a8c463750`, with the checkout's own interpreter.

- `tools/probe_subject_zones.py` over **all six** committed frames: section 1's table reproduces
  **exactly**, row for row -- 10/33, 8/13, 96/500, 98/500 (2 of them viable in no zone), 0/500,
  0/500. Nothing moved.
- **New, and it sharpens the claim:** the barrenness is a 1-bar **two-voice** phenomenon, not a
  1-bar one. `4-4_1bar_bar_3v` gives one material in **1 of 26 prizes (3.8 %)** and **5 of 391
  subjects (1.3 %)**, and `4-4_2bar_bar_3v` in **0 of 199**. The two frames the invention and the
  duetto actually draw from are the two worst in the library.
- Section 4's selection effect reproduces **exactly**: on `4-4_1bar_bar_2v`, 34 of 93 rows with a
  certified self-stretto are one-material (36.6 %) against 62 of 407 without (15.2 %); mirror 20.6
  % against 19.0 %; and on `4-4_1bar_bar_2v_line` **7 of 14 (50.0 %)** against 91 of 486 (18.7 %).
  The self-delay alone carries it.
- Section 2's row facts reproduce: `prize_C_24_02` is 7 notes, head 5, degrees `[1,2,3,1,5,5,5]`,
  ONE material, `invertible_at [8, 10, 12]`, self and mirror at `1/2`; `subject_C_10_299` is 12
  notes, head 3, THREE materials, certifying no stretto of either kind.
- Both baselines reproduce byte-for-byte on the reported statistics: `invention C/1000` 37 bars /
  643 notes / 0 errors / 8 warnings, `duetto G/1005` 49 bars / 732 notes / 0 errors / 2 warnings,
  and the duetto's `L1 Exhibition` holds all six combinations.
- The corpus claims used for the operator question reproduce: **23 piles across 13 works, 13 at
  the exposition**, and `free: 78 of 89`.
- **`blocked_by` re-checked and correct at `[]`.** It carried `[500, 509, 511]`; all three are
  archived `implemented`, as are #0497, #0519 and #0466, and #0503 is archived `superseded`.
  Nothing open blocks this finding.
- **Section 7's live-certifier counts (292 of 512 mirror, 92 self) were NOT re-measured here** --
  they need `tools/probe_stretto_gate.py` over the whole library, and the re-measured divergence
  of the manifests against the live gate is already homed in `workflow/todo.md` at **1,546
  offsets**. Nothing in this pass depends on them.

**Correction to section 2's wording, made here:** the invention's ledger is not empty because
*"`invention.yaml` declares no device schedule"* -- the genre does declare a device GRAMMAR
(`device_grammar: inventions`, the development walk). The ledger reads a different object: the
duetto's `DeviceSchedule` block (`common/domain_plan.py`), which every non-duetto genre leaves at
its byte-neutral defaults by design, so `_add_exchanges` iterates an empty tuple and
`_add_mirror_strettos` returns at once. The mechanism is as described; the name was wrong.

### Why this stays OPEN rather than closing `superseded`

Its premise is dead and its title and scope now say so. The finding is kept open because closing
it would **orphan two of the three axes**: axis 1 is an operator question with no other home, and
axis 3 is new here and has none either. Only axis 2 is homed elsewhere (the re-sweep entry in
`workflow/todo.md`, which already gates on the zone split). A session may not open a finding
without his approval, so the three are held together here until he either rules on axis 1 or
approves splitting the rest out.

## AXIS 2 BUILT 2026-09-22 -- and the section-6 spec was wrong in three places

Built the construction-time refusal section 6 names, and in measuring it found that **the root of
axis 2 is not what this finding said it was.** All three corrections were forced by measurement,
not by taste.

### 1. It is `fortspinnung` OR `kadenz`, never both

Section 6 says *"refuse a draft whose fortspinnung or kadenz zone holds fewer than two notes"*,
which reads as requiring two in each. Measured over 120 drafts per frame length, **the composer
closes on a ONE-note kadenz in almost every subject it builds** -- the splits are `(4,1,1)`,
`(3,7,1)`, `(3,5,1)`, `(3,15,1)`. Demanding two in both refused **58 of 119** one-bar drafts and
**40 of 66** two-bar drafts, which would have halved the library.

`tools/probe_subject_zones.py` -- the instrument that produced this finding's own numbers -- states
the real condition: a row whose *"spin and close zones hold fewer than two notes EACH"*. The
condemned row is the one where NEITHER spun zone is viable, leaving `kopfmotiv` and its inversion,
and the inverted head is the head read upside down. The probe confirms it directly: the 10
one-material prizes of `4-4_1bar_bar_2v` are all exactly `kopfmotiv+inverted_kopfmotiv`.

Corrected to OR, the gate refuses **1 of 119** one-bar drafts and **0 of 66** two-bar drafts --
which matches this finding's own measurement that the 2-bar frames are never barren.

### 2. The authority already exists, and construction can only see half of it

`episode.episode_planner_zone._zone_viable` is the predicate, and it is STRONGER than a note
count: it also requires enough CS notes overlapping the zone's time span. It needs a realised
subject+CS PAIR, and `compose_subject` has none -- the CS is paired later by the DCP search. So
the construction gate is the SUBJECT half only, it shares the planner's constant rather than
re-implementing its logic (A007, `MIN_ZONE_SKELETON_NOTES`), and **it cannot be the cure**: the
subject half refuses 1 in 119, while 10 in 33 prize rows are barren.

### 3. THE REAL ROOT: the manifest does not store the spin boundary, so the planner spins a GUESS

This is the finding, and it explains every number above.

`pair_export.to_generated_pair` keeps the composer's TRUTHFUL zones when the library is built. But
a manifest row stores **`kopfmotiv_notes` and nothing else** -- verified on
`4-4_1bar_bar_2v`'s first row, whose keys carry `kopfmotiv_notes: 5` and no spin boundary. On the
way back in, `subject_dcp_render` calls `subject_zones(n, head_notes=...)`, which re-guesses

    fort = max(kopf, min(n - 1, max(kopf + 1, round(n * 0.7))))

**So the split the episode planner spins is a proportion of the note count, not the split the
subject was composed with.** The two disagree systematically and in opposite directions: the
composer builds a long spin and a one-note close, while the heuristic puts the boundary at `0.7n`
and hands the close `0.3n`. That is exactly the inversion the probe reports -- in the committed
prizes `kadenz` is viable in **23 of 33** rows and `fortspinnung` in only **7**, the reverse of
what the composer produced.

The barrenness this finding measures is therefore largely an ARTEFACT of a lossy manifest, not of
the subjects. Fixed at source: `fortspinnung_notes` now travels with `kopfmotiv_notes` through
`CatalogueEntry` -> `subject_dcp_format` -> the row, and `subject_zones` takes it when present.
A row without it falls back to the heuristic exactly as before, so **`invention`, `duetto` and
`sinfonia` at C/1000 are byte-identical** -- the whole change is inert until the six-frame
re-sweep writes the field, and that sweep is ear-gated and already owed.

### One more thing the spec did not say: the refusal must NOT reach the canon

`subject_source_dcp.generate_subject` calls `compose_subject` LIVE for the canon family, and its
own comment reads *"canons are closed, so their subjects must not change."* A canon imitates its
subject whole and spins no zone, so the gate does not apply there. `zones_must_spin` is therefore
a REQUIRED keyword-only argument with no default -- every caller states which kind of subject it
is asking for, and a new one cannot silently get it wrong. `canon C/1000` and `C/1001` verified
byte-identical.

### What is still owed on axis 2

The re-sweep. Until it runs, the field is absent from all six manifests and the planner still
spins the heuristic split. The sweep must now gate on the zone split AND write the boundary;
both are recorded in `workflow/todo.md` beside the stale-manifest entry.

---

## Progress 2026-09-22 (drain triage) -- axis 3's stated blocker is WRONG: the corpus half needs a texture classifier that already exists, not W6's diatonic matcher

**What this finding is about now.** Not a welded two-bar subject, and not "the subject cannot be
developed": it is a HOLDING PEN for three dissociated axes that share a symptom and nothing else --
the invention's one-combination LEDGER (operator's, unruled), the 1-bar two-voice frames' ZONE
split (built, inert), and the arpeggio carrier taking ~9 of 10 episode repetitions (measured on our
side only). The title still names the refuted premise; the head's own first section already says
so and this section does not re-argue it. Everything below was verified at master `c0c0b491d`
in `serenda-wt/drain0922` with that checkout's own interpreter.

### 1. REFUTED HERE, and it is the item this finding has been wrong about for two sessions

Sections above (lines 66-67, 427-430, 532-537) and `workflow/continue_code_drain.md:50` all state
that axis 3's corpus half is **blocked on W6's diatonic matcher**, citing
`episode_material.yaml`'s `free: 78 of 89`. **That is the wrong instrument for the question axis 3
asks, so the block does not exist.**

- `src/analysis/form/episode_material.py:56-58` `intervals()` is *"a line's directed interval
  sequence in semitones -- what a quotation is matched on"*, and `:61-66` `_quotes()` asks whether
  the line contains the motif *"whole, as a contiguous directed-interval window"*. The caveat at
  `data/mined/inventions/episode_material.yaml:22` is about exactly that: a diatonically transposed
  QUOTATION reads `free`. The instrument, and the caveat, are about MOTIF IDENTITY.
- Axis 3 does not ask whether a voice quotes the subject. It asks whether **one voice breaks the
  chord while the other runs scalar** -- a TEXTURE question over the two voices of a span. No motif
  is matched, so no diatonic matcher is needed.
- The classifier is already built and is already addressable per VOICE per BAR:
  `src/analysis/device/figure_mine.py:25-31` `_cell_toks(deco, voice, bar)` and `:34-40`
  `_attribute` call `classify(tuple(toks))`; the families are `figure_mine.CORE` (`:19-20`):
  F.arpeggio, F.scale, F.trill, F.osc_axis, V.turn, V.neighbour, F.hold, F.suspension, F.subject.
- Both its inputs are COMMITTED for both genres: `data/mined/inventions/detected_raw.json` +
  `data/mined/inventions/decorated/`, and the same pair under `data/mined/duetti/`.
- The episode spans to restrict it to are the corpus's own `tTheme` episode rows, already read by
  `tools/mine_episode_material.py:51` (`SELECT off_lo, off_hi FROM tTheme ... role = 'episode'`).

**So `workflow/continue_code_drain.md:50` is doc drift against this section and must be corrected
with it** -- it currently advertises axis 3 as blocked, which is why nobody has taken it.

### 2. The indicative number, with the reason it is not yet the answer

`data/mined/inventions/figure_recipes.yaml`, a whole-slice figure census over all 15 inventions:
F.arpeggio is **216 of 1,492 cells (14.5 %)** and **801 of 6,448 notes (12.4 %)**; on the duetti
(`data/mined/duetti/figure_recipes.yaml`) **127 of 1,007 cells (12.6 %)**. Ours realises 52 of 58
episode repetitions with the arpeggio carrier.

**Do not quote this as the comparison.** The populations are not matched: `figure_recipes` counts
CELLS over whole movements, entries included, not episode repetitions, and one arpeggio-carrier rep
contributes an arpeggio voice AND a scale voice, so the two figures cannot be differenced. It is an
order-of-magnitude pointer, not a measurement. The matched one is step (a) below.

### 3. Re-verified here, third independent reproduction -- and the number that names axis 2's root

`tools/probe_subject_zones.py` over all six committed frames at `c0c0b491d`: **every row of the
section-1 table reproduces exactly** -- `4-4_1bar_bar_2v` 10/33 prizes and 96/500 subjects,
`4-4_1bar_bar_2v_line` 8/13 and 98/500 (2 viable in NO zone), `4-4_2bar_bar_2v` 0/500,
`4-4_2bar_bar_2v_line` 0/500, `4-4_1bar_bar_3v` 1/26 and 5/391, `4-4_2bar_bar_3v` 0/199.

And read directly off the probe's per-zone line for `4-4_1bar_bar_2v` prizes:
`{kopfmotiv: 33, kadenz: 23, inverted_kopfmotiv: 33, fortspinnung: 7}` -- the **23 kadenz against 7
fortspinnung** inversion the axis-2 section names, confirmed at the instrument rather than quoted.
Because no manifest carries the spin boundary, **these are the HEURISTIC's numbers**: the probe
renders through `pair_from_survivor` -> `subject_zones(spin_notes=None)` like every composed piece,
so the whole table is expected to move when the re-sweep writes the field. Nobody should read it as
a measurement of the subjects.

### 4. BUILT, and where

- `8805922fa` *fix(#0496): axis 2's root is a LOSSY MANIFEST* -- **on master** (`git branch
  --contains`). The construction refusal `counterpoint.gesture_legal.zones_developable` (`:101`,
  predicate at `:134-135`), wired into `gesture_compose.compose_subject`'s single retry loop
  (`:167-171`) behind the required keyword-only `zones_must_spin`; `subject_source_dcp.py:132`
  passes False so the CLOSED canon family is untouched. And the field end to end:
  `subject_dcp_entry.py:51` -> `subject_dcp_format.py:110` -> row -> `subject_dcp_render.py:136-139`
  -> `pair_export.subject_zones(spin_notes=)` (`:27`, honoured at `:42-43`, heuristic fallback at
  `:45`).
- `b74cf8e47` *docs(#0496): the premise is refuted -- retitle, rescope* -- **on master**.
- **NOTHING is on a held branch.** No branch carries work for this finding; `8805922fa` and
  `b74cf8e47` are both reachable from master.
- **Axis 2 is still INERT, verified not assumed:** a grep for `fortspinnung_notes` under
  `data/counterpoint/subjects/` returns nothing, and all six `subject_prizes.yaml` still last
  changed at `fd28ee68f` (2026-09-17), per `git log -1` per file. Every row still renders through
  `round(n * 0.7)`. No composed note has moved.

### 5. Must not be re-proposed

- **A longer subject.** 0 of 500 rows on either 2-bar frame is one-material, reproduced three
  times now.
- **The section-6 spec as written** (*"fortspinnung or kadenz ... fewer than two"* read as BOTH).
  The predicate shipped is an OR (`gesture_legal.py:134-135`), because the composer closes on a
  one-note kadenz in nearly every draft.
- **The construction refusal as the cure for axis 2.** It is the subject half only -- it cannot see
  the CS that `episode_planner_zone._zone_viable` (`:104-124`) also requires -- and the real root is
  the lossy manifest, per section 3.
- **A deeper sweep or a better screen over library rows** (#0497, #0503; #0503's frame was built,
  three duetti composed, blind Bob refused every one).

### 6. Genuinely open, smallest correct next step

**(a) Axis 3's corpus half -- needs no operator, no ear, no re-sweep, and is the only part of this
finding in that position.** Extend `src/analysis/form/episode_material.py` with a per-voice figure-
family classification over each `tTheme` episode span, calling `analysis.device.figure_mine`'s
existing `classify` through `_cell_toks(deco, voice, bar)` -- do NOT write a second classifier --
and emit a `division_of_labour` count per episode (the share whose two voices split broken-chord
against scalar) through `tools/mine_episode_material.py` into both `data/mined/inventions/` and
`data/mined/duetti/`. **One integration risk to settle first, and it is the only real cost:**
`mine_episode_material.py` reads the canonical DB (`tTheme` offsets) while `figure_mine` reads the
decorated `.txt` set keyed by BAR (`deco.bars[bar][voice]`), so the two coordinate systems must be
reconciled before any number is believed. Only when that number exists may
`episode.render_repetition`'s carrier order (`:156-190`; `_arpeggio_mode` at `:48-58` fires on
every two-voice episode, `len(ctx.scoring.assignments) == 2`) be touched. If Bach's share comes
back comparable, axis 3 is not a defect at all and the carrier -- corpus-grounded at #0314,
BWV 779 b12-14, per `render_certified_arpeggio.py:1-8` -- needs no budget.

**(b) Axis 2 stays owed to the six-frame re-sweep**, homed in `workflow/todo.md` (the stale-manifest
entry and *"The six-frame re-sweep now owes a FIELD as well as a gate"*, at :733).

### 7. The blockers that are rulings, not engineering

- **Axis 1, hard, operator only.** `data/genres/invention.yaml:44-46`, verbatim at those lines:
  *"stretto: OPTIONAL, not expected (2026-08-16) -- inventions are not stretto pieces; stretto is
  fugal. So the subject-generator's stretto-viability gate does NOT bind the invention ... reserve
  it for the fugue."* Mechanism verified: `common/domain_plan.py:44-45` defaults
  `deploy_exchange = ()` and `deploy_mirror_stretto = False`; `planner/exhibition_ledger.py:65`
  iterates the empty tuple and `:83` returns at once. The one-combination ledger is the ruling
  working, not a defect. It was **not** among the five decisions taken 2026-09-22
  (`workflow/continue_code_drain.md:14-52`: #0404+#0415, #0508, #0491, #0411, the register root).
- **And it has no home.** `workflow/tools/todo.py` at this tip prints **8 ready / 0 awaiting
  operator / 0 blocked**, with #0496 in READY -- so a third of this finding is unworkable while the
  queue shows nothing waiting on him. That mismatch is the reason the axis-1 question keeps being
  re-discovered instead of asked.
- **Axis 2's re-sweep** is ear-gated and its shape is already ruled: *"fix it, and accept
  re-certification"*, with *"fix only if nothing moves"* explicitly refused
  (`workflow/todo.md:597-599`, in the section rehomed 2026-09-21).

---

## Progress 2026-09-22 (axis 3 MEASURED) -- Bach splits broken-chord against a line in ONE episode bar in five; we do it in NINE in TEN, and the dominance is an ORDER, not a draw

Axis 3 only. Axis 1 is untouched (the 2026-08-16 ruling at `data/genres/invention.yaml:44-46` stands
and was not among the five decisions taken 2026-09-22); axis 2 is untouched (it is owed to the
ear-gated six-frame re-sweep). Everything below was measured in `serenda-wt/f0496axis3`
(`s/f0496axis3`) off master `0f48e1c17`, with that checkout's own interpreter.

### 1. The stated blocker was false, and the instrument already existed

The previous section refuted the W6 block on the argument; this is the measurement that closes it.
Nothing here matches a motif, so nothing here needs a matcher that survives diatonic transposition:
the question is whether ONE VOICE BREAKS THE CHORD WHILE THE OTHER DOES NOT, which
`analysis.device.figure_shapes.classify` already answers per voice per bar. The new instrument is
`tools/probe_episode_texture.py`, which composes readers that were all already committed --
`analysis.io.mined_slice.slice_movements` for the population, `tTheme role='episode'` for the spans,
`analysis.device.discovery_io.load_decorated` for the tokens, `classify` for the partition. It
invents no classifier and no threshold.

**The coordinate risk the previous section named is DISCHARGED, not assumed.** The episode spans are
whole-note offsets in the DB; the classifier reads the decorated `.txt` by BAR. Both derive a bar by
the same formula -- `analysis/form/form_windows.py:82` `bar_of` (behind `rebar`, which is what
stamps the `.txt`'s bar numbers) and `int(off_lo // bar_length) + 1` for the spans -- and
`probe_episode_texture.reconcile` PROVES it per movement by comparing every bar's per-voice NOTE
COUNT between the two reads, refusing by name on any disagreement. **It fired on none of the 19
movements** (15 inventions, 4 duetti). The two systems are the same system.

Two unit decisions, both stated rather than defaulted:

- **A PARTIAL bar is excluded.** An episode opening on beat 4.5 does not own the bar it opens in,
  and classifying the whole of that bar would credit a subject entry's notes to the episode. Only
  bars the span covers outright are counted (`whole_bars`).
- **NO TIE IS BROKEN.** A voice-bar is arpeggio-led when `F.arpeggio` claims more of its notes than
  any other family; when two families share the top the bar has two leaders, and inventing a
  precedence would put a rule of the tool's own inside a number about Bach. The result is reported
  as a BAND -- strict (arpeggio alone at the top) to loose (arpeggio among the top).

### 2. BACH'S SHARE

`inventions`: **15 two-voice movements, 102 stated episodes, 164 bars owned outright, 161 of them
with both voices sounding.** Nothing skipped -- unlike `episode_material.yaml`'s 89 episodes over 13
works, this needs no subject length, so BWV 778 and 784 are in.

| over 161 invention episode bars | n | share |
|---|---|---|
| **division of labour, STRICT** (arpeggio alone atop exactly one voice) | 27 | **0.168** |
| **division of labour, LOOSE** (arpeggio among exactly one voice's top) | 33 | **0.205** |
| both voices arpeggio-led | 3 | 0.019 |
| any voice arpeggio-led | 36 | 0.224 |
| any voice holds an arpeggio RUN at all (upper bound) | 57 | 0.354 |
| bars with a tied leader (why strict and loose differ) | 37 | 0.230 |

`duetti`: 4 movements, 40 episodes, 98 bars, 91 with both voices sounding. **Strict 0 of 91 (0.000),
loose 17 of 91 (0.187)** -- a band that wide because 43 of 91 bars (47.3 %) have a tied leader, and
all 17 loose hits are BWV 802's. Read the inventions as the answer and the duetti as corroboration.

**Per work (strict .. loose), inventions:** 772 0/4..1/4, 773 0/13..0/13, 774 0/16..1/16,
775 **9/42..9/42**, 776 0/0 (no whole episode bar), 777 **5/19..5/19**, 778 0/2, 779 0/2, 780 0/6,
781 2/8, 782 0/5, 783 0/12..2/12, 784 **3/7..4/7**, 785 **8/18..8/18**, 786 0/7..1/7. It is a habit
of a few pieces, not a uniform one: 775, 777, 784 and 785 carry 25 of the 27 strict hits.

### 3. THE CONTROL, and it is the result nobody predicted

The same statistics over EVERY bar of the same movements, so the episode figure has a scale:

| | episode bars | ALL bars |
|---|---|---|
| inventions, strict .. loose | 27/161 0.168 .. 33/161 0.205 | 80/496 **0.161** .. 102/496 **0.206** |
| inventions, any voice arpeggio-led | 36/161 0.224 | 114/496 **0.230** |
| duetti, strict .. loose | 0/91 0.000 .. 17/91 0.187 | 29/356 0.081 .. 52/356 0.146 |

**Bach's episodes are not texturally different from the rest of his movement on this axis.**
Division of labour is a steady one-bar-in-five habit spread across the whole piece, entries
included -- it is not an episode device at all. Ours is an episode-EXCLUSIVE device
(`_arpeggio_mode` can only fire inside `episode.render_repetition`), so we are not over-using a
device Bach reserves for episodes; we are using it almost everywhere in the one place he does not
concentrate it.

By NOTES claimed, episode bars against every bar (the tie-free reading, and the one comparable to
`figure_recipes.yaml`):

    unclaimed     .308 / .307      F.arpeggio    .079 / .086
    F.scale       .268 / .214      F.trill       .073 / .078
    F.osc_axis    .132 / .132      F.hold        .017 / .023
    V.neighbour   .111 / .140      V.turn        .010 / .018

`F.arpeggio` is LOWER inside episodes than outside them, in both slices (inventions .079 against
.086; duetti .075 against .111). And the classifier is not failing specially on episodes -- its
`unclaimed` share is .308 inside against .307 over the whole movement, identical, so the 30 % of
Bach's notes that form no three-note run of any single shape is a fact about his writing, not an
artefact of the window. **Cross-check on the instrument:** this probe counts `F.arpeggio` at 796
notes over the whole inventions slice where `figure_recipes.yaml` records 801, by a different route
(every voice-bar once, against discovery-labelled cells) -- 0.6 % apart.

### 4. The two corrections carried into this session, VERIFIED

- **There is no `F.step_chain` and no `F.run_scalar`.** `figure_mine.CORE` (`figure_mine.py:19-20`)
  is exactly `F.arpeggio, F.scale, F.trill, F.osc_axis, V.turn, V.neighbour, F.hold, F.suspension,
  F.subject`. The 342-cell family is **`V.neighbour`** and the 33-cell family is **`V.turn`**.
- **The nine families sum to 6,448 notes, not 6,423** (801 + 212 + 1220 + 2008 + 0 + 26 + 720 +
  1294 + 167), re-derived from `figure_recipes.yaml` here. So `F.arpeggio`'s note share is
  **12.4 %**, not 12.5 %, and its cell share is 216 of 1,492 = **14.5 %**.

### 5. OURS, re-verified

Both on master `0f48e1c17`, `--mechanical --no-pdf --no-annotate`, `--workers 2`, BLAS capped:

    tools/compose.py --genre invention --home-key C --seed 1000 --out output/f0496_inv ...
    tools/compose.py --genre duetto    --home-key G --seed 1005 --out output/f0496_duetto ...

`invention C/1000` (the genre's own draw): 37 bars, 643 notes, **0 errors**. Counted off the
`L2e Episode ... realised by` lines of its own `.trace`:

| | reps | arpeggio carrier | transform | exchange |
|---|---|---|---|---|
| `invention C/1000` | 58 | **52 (89.7 %)** | 6 | 0 |
| `duetto G/1005` | 35 | **27 (77.1 %)** (19 plain + 8 compound) | 4 | 4 |

**Both reproduce this finding's axis-3 table to the row.** `duetto G/1005` also reproduces 49 bars /
732 notes / 0 errors / 2 warnings exactly.

Converted to the BAR, so it is the same unit as Bach's: the invention's planner states eight
episodes spanning bars 4-6, 8-9, 11-12, 14-15, 17-19, 22-27, 30-32, 34-35 -- **23 episode bars**, 22
of which carry a repetition. **21 of those 23 bars (91.3 %) are written by the arpeggio carrier**;
the two that are not are bar 34 (a dominant-prep rep, which the gate excludes) and bar 35 (free tail
only). The duetto: 19 of its 24 rep-bearing bars (79.2 %).

**So: Bach 16.8-20.5 %, ours 91.3 %. About four and a half times, on the same unit.**

**One honest limit on that comparison, and it is the only thing axis 3 still owes an instrument
for.** Bach's number is a note-partition of what the music IS; ours is a count of which PATH the
renderer took. They agree in kind -- `render_certified_arpeggio` voices root/third/fifth as a broken
figure by construction, which is exactly what `figure_shapes._arp_ok` (a chord-tone leap between
chord tones) claims -- but they are not the same instrument, so the two numbers are not
differenceable to the decimal. Scoped in section 8.

### 6. DRAW, POOL, OR FILTER: none of the three. It is an ORDER, and that changes the cure

The finding did not distinguish these and the distinction turns out to matter more than the rate.
Read at the source, not inferred:

- **`src/episode/render_repetition.py:59`** -- `_arpeggio_mode` is `return len(ctx.scoring.assignments) == 2`.
  `Scoring.assignments` is `voice_index -> Instrument` (`common/domain_scoring.py:12`), so this is a
  pure TEXTURE predicate. **There is no weight, no table and no RNG anywhere in it**, so there is
  nothing to reweight. NOT a draw.
- **`src/episode/render_repetition.py:166`** -- `if _arpeggio_mode(ctx) and not frame.is_prep_rep:`
  is the whole gate. Every two-voice non-prep repetition of every genre enters it.
- **`src/episode/render_repetition.py:183-190`** -- the plain carrier is tried and, when it seats,
  **`return`s**.
- **`src/episode/render_repetition.py:228-232`** -- the transform back-off loop, which is where every
  other shape in the system lives, is therefore **unreachable whenever the arpeggio seats**. The
  alternatives are not generated and rejected; they are never generated. NOT a filter.
- **`src/episode/render_refusal.py:3-6`** states the mechanism in its own words: *"A rep tries its
  realisation paths in a fixed order."*
- The pool is not empty either -- `render_certified_arpeggio.py:53-57` ranks `_ARPEGGIO_VARIANTS = 4`
  candidates and seats the first that survives, deterministically. NOT a pool, in the sense of
  "only arpeggio patterns exist".

**So 89.7 % is the arpeggio carrier's SEAT RATE, not its preference.** It is what happens when a path
is placed first in a first-match cascade and asked no further question: it takes every repetition it
can physically seat, and the 6 it does not take are the 2 the prep gate excluded plus the 4 it
declined. The three cures the finding implied are all void -- there is no weight to lower, no pool
to widen, no downstream rejection to relax. The only seams are the GATE at `:166` and the carrier's
POSITION in the cascade.

### 7. Where this leaves axis 3

**It is a real defect and the measurement did not kill it** -- the opposite of the hoped-for outcome,
and worth saying plainly because a corpus measurement that kills the obvious fix would have been the
win. Ours is ~4.5x Bach's on a matched unit, and the shape of the difference is worse than the ratio:
Bach spreads the device thinly and evenly over the whole movement; we concentrate it into episodes
and then take nearly every bar of them.

It also explains, mechanically, the thing Bob named and this finding recorded without an owner --
*"roughly ten of the invention's thirty-seven bars are generic passagework that owes the subject
nothing ... broken triads over an octave-alternating bass"*. Twenty-one bars of this piece are
carrier bars. And it is why axis 2's zone wealth buys the invention nothing audible: the planner
spreads its skeletons evenly over all four zones, and then 52 of the 58 repetitions state a chord
with one voice while the skeleton survives only in the other.

### 8. The smallest correct next step

**NOT a budget, and not this number as a target.** The operator's rulings of 2026-09-19 govern: *"we're
chasing statistics, not nice music"* -- a corpus gap is a diagnostic, never the work item -- and
*Bob's sentence is the spec, never a mined ratio*. 20.5 % is the evidence that the axis is real. It is
not the goal, and anything that tunes toward it is the knob this method forbids.

The spec is Bob's sentence, and the seam the measurement found is the gate:

**(a) Narrow `render_repetition.py:166` to the fault the carrier was BUILT for.**
`render_certified_arpeggio.py:1-18` states its own charter (#0314, BWV 779 b12-14): it exists because
*"one running voice moving by seconds never sounds a triad, so the tiling cell leaves each slot's
third silent (`chord_not_stated`)"*. The gate does not test that. It tests `len(assignments) == 2`.
The correct condition is the fault -- take the carrier where the rep's ordinary realisation would
leave the grid chord unstated, not merely because the texture is two-voice. That is fix-at-source
against a named checker fault (`checker.piece_checker.check_chord_stated`, which reads the same grid),
it introduces no ratio, and whatever share falls out of it is then Bob's to judge. **It inverts the
cascade** -- the transform loop would have to run before the carrier is offered -- so it is a
behaviour replacement, not an addition, and under *"additive, never replacing"* it needs the operator
before it is built, not after.

**(b) Before (a) can be judged by measurement rather than by ear alone, ONE genuinely new extraction
is owed, and it is small.** Our side must be readable by the SAME instrument as Bach's. The bridge
does not exist: `figure_shapes.classify` needs `Tok`s, `analysis.device.device_probe.decorate` builds
them, and it is DB-bound only through `deco_context.build`'s first three lines
(`analysis/device/deco_context.py:49-51`, `load_any(conn, piece_id)`). Everything after that --
`rebar`, `voices`, `bar_bounds`, `harm_label`, `voice_tokens` -- is already pure over `Row`s. **So the
work is to split that seam** (a `build_from_rows(rows, tonic, mode)` beside `build`) and add a
`.note` -> `list[Row]` adaptor beside `analysis.device.device_recover.read_note`, which already reads
the file but yields only `(offset, midi, track, bar)` -- no `rhy_denom`, no `chordtone`. Then
`tools/probe_episode_texture.py` reads our output and Bach's with one instrument. **Do not
re-implement the classifier, and do not widen `device_recover.read_note` in place.**

**(c) Nothing here touches axis 1 or axis 2**, and this finding's `disposition` is unchanged.

### 9. Recorded so it is not re-proposed

- **Axis 3's corpus half is NOT blocked by W6's diatonic matcher.** It never was; it asks a texture
  question. `workflow/continue_code_drain.md` is corrected in the same commit.
- **Reweighting the carrier.** There is no weight (`render_repetition.py:59`).
- **Widening the shape pool.** The pool is reachable and shadowed, not empty (`:183-190` returns).
- **Relaxing a downstream filter.** Nothing downstream rejects the alternatives; they are never built.
- **20.5 % as a target.**

### 10. One number in this finding did not reproduce, and it is not axis 3's

`invention C/1000` composes 37 bars / 643 notes / **0 errors / 7 warnings** at master `0f48e1c17`,
where every earlier section of this finding records **8 warnings** at `c0c0b491d`. The bars, the note
count and every axis-3 count reproduce exactly, so no note moved. The only `src/` files changed
between those two tips are `planner/harmonic_planner.py`, `planner/harmonic_planner_resolve.py`,
`planner/phrase_plan.py` and `common/constants_phrase_grammar.py` -- `0f48e1c17`'s L010 `v` half,
which changes a minor station's PLANNED dominant. A planned chord changing while the sounding notes
do not is exactly how a `chord_not_stated` warning clears without the music moving. Stated rather
than chased: it is consistent, it was not re-derived at the old tip, and it does not touch any
measurement above.

### 11. Instrument, and its one standing exception

`tools/probe_episode_texture.py`, 104 logical statements against the M008 module cap of 80, carrying
the `# lawcheck: M008 analysis/reporting tool` waiver its siblings carry for the same reason
(`probe_stretto_gate.py` 265, `probe_skip_chordtone.py` 111, `probe_repeat_runs.py` 74). Every
function is well inside the 30-statement function cap; the largest is `collect` at 20. Measured
directly with `check_m008._statement_lines`, not inferred from a green run -- lawcheck exits 0 on it
only BECAUSE of that waiver, which is the falsely-green case section 1 of
`workflow/continue_code_drain.md` warns about.

Regenerate either number with:

    .venv/Scripts/python.exe tools/probe_episode_texture.py --db corpus/canonical.db --slice inventions
    .venv/Scripts/python.exe tools/probe_episode_texture.py --db corpus/canonical.db --slice duetti

---

## Progress 2026-09-22 (axis 1 -- THE RULING) -- re-opened, allowed, BUILT as a declaration. `stretto: optional` was a red herring; the gate was the ABSENT device-schedule block

Axis 1 only. Axis 2 is untouched (still owed to the ear-gated six-frame re-sweep) and axis 3 is
untouched (measured earlier today). **`disposition` is unchanged: this finding stays OPEN.** Built
in `serenda-wt/f0496stretto` (`s/f0496stretto`) off master `cfa2f803b`, with that checkout's own
interpreter, BLAS capped, `--workers 2`.

### 1. THE RULING, taken 2026-09-22

Put to him as one sentence with its cost: *"the 2026-08-16 ruling quoted at
`data/genres/invention.yaml:44-46` says inventions are not stretto pieces, so no session may deploy
exchange or mirror stretto there -- but Bach piles entries 23 times across 13 of the 15 inventions,
13 at the exposition."*

He chose **"re-open -- allow the devices."** The cost he named and accepted: *a one-combination
ledger per piece, plus the ear-gated six-frame re-sweep that axis 2 already owes.*

This discharges axis 1, which section 7 of the drain-triage section above records as "hard,
operator only" and as the only genuinely unruled question in the queue. **That section is superseded
on that point and on nothing else.**

### 2. WHAT ACTUALLY GATED THE DEVICES -- and `stretto: optional` was NOT it

This finding's `scope:` line said "the invention deploys no exchange and no mirror stretto" and its
sections 2 and 7 put the cause on `stretto: optional`. **The flag is a red herring for both
devices.** Established at the source before anything was changed:

| step | file:line | what it does |
|---|---|---|
| the genre file declares no block | `data/genres/invention.yaml` (no `duetto:` key) | **THIS IS THE GATE** |
| the reader | `src/brief/brief_resolver.py:139-141` `block = merged.get("duetto")` | absent -> `((), False, False, False)` |
| the carrier | `src/common/domain_plan.py:65-70` `DeviceSchedule.from_brief` | hands the planners `deploy_exchange=()`, `deploy_mirror_stretto=False` |
| exchange | `src/planner/exhibition_ledger.py:65` `for interval in plan.deploy_exchange:` | iterates an EMPTY tuple |
| mirror stretto | `src/planner/exhibition_ledger.py:83-84` `if not plan.deploy_mirror_stretto: return` | returns at once |

And the flag itself, `src/planner/exhibition_ledger.py:31` and `:99`:

```python
_NO_STRETTO: str = "none"
...
    if stretto == _NO_STRETTO or not stretto_viable(pair):
        return
```

**`optional` has always ADMITTED the self-stretto; only `none` refuses.** Proved on the music
rather than on the code: `invention Am/1002` composes `L1 Exhibition: [inversion@None bar 16,
stretto@3/8 bar 34]` with `invention.yaml` untouched -- a self-stretto, in an invention, under the
ruling that was thought to forbid one. What `optional` really governs is (a) the SUBJECT DRAW,
where the viability gate binds only `{required, expected}` -- the one true clause of the 2026-08-16
comment -- and (b) the publish attestation, which does not OWE a self-stretto at `optional`
(`checker/device_attest.py:47`). Neither is deployment.

`data/genres/invention.yaml` now carries the reversal in his words, the 2026-08-16 text verbatim as
what was overturned, the corpus count he ruled on, and this red-herring analysis, so the next reader
does not re-derive it.

### 3. WHAT WAS BUILT -- one YAML block, and ZERO Python statements

```yaml
duetto:
  deploy_exchange:        [8]
  deploy_mirror_stretto:  true
```

`duetto` is the block's SCHEMA key, read for every genre, not a genre pick: `brief_keys.py:29` lists
it in the global `_READ_BY_RESOLVER` allowlist, `grammar.md` declares `duetto_block` as an optional
genre key, and `tests/genre_block_keys_test.py:11-13` says exactly this in its own docstring. **No
rename was made and the duetto's own file was not touched.**

**`[8]` and not `[8, 10, 12]`, measured not chosen.** Over the 512 committed rows of the invention's
frame `4-4_1bar_bar_2v_line` (the dedup union of `subjects:` and `prizes:`), **512 certify the 8th,
358 the 10th, 357 the 12th**. The 10th and 12th are the INVERTIBLE frame's property and
`invertible: false` refuses them by construction (`brief_resolver._resolve_invertible`); declaring
all three would also put `min_exchange_panels` at 2-3 in a 30-40 bar body, which
`development_placer._blocks:134` conditions the development walk on and refuses the seed when it
cannot seat. The duetto affords three only on a 44-50 bar body.

**Every `src/` hunk in this commit is a comment, a docstring or an f-string message.** Measured
directly with `check_m008._statement_lines` against master, per file: `brief_resolver` 99 -> 99,
`device_attest` 30 -> 30, `entry_attest` 62 -> 62, `domain_brief` 71 -> 71, `domain_plan` 80 -> 80,
`entry_planner_mirror` 15 -> 15, `exhibition_ledger` 50 -> 50, `publish` 57 -> 57, `driver_pipeline`
68 -> 68. **Nine files, zero statements added.** (`brief_resolver` is over the M008 cap at 99 and
was before this session; `domain_plan` sits exactly ON the cap at 80. Neither grew.) Lawcheck by
explicit path over all nine: **exit 0**, read as an exit code.

The doc repair rides in the same commit, each item because the change made it FALSE: `domain_plan`
(*"every non-duetto genre builds none"*), `domain_brief` (*"every non-duetto genre plans
identically"*), `entry_planner_mirror` (*"False for every invention entry"*), `entry_attest`
(*"gated on keys only duetto.yaml sets"*), `device_attest` and `publish` (the "duetto attestation"
wording, now printed for inventions), `exhibition_ledger`, `driver_pipeline`, `grammar.md`,
`fingerprints_w2_devices.md`, `bicinium_genre.md` (two additive-proof claims, dated rather than
rewritten) and `algorithmic_fingerprints.md`'s *"no stretto anywhere"* row.

### 4. THE PREDICTION, written before the compose

From the committed manifests plus the drawn row in each baseline trace -- an arithmetic forecast per
seed, not a guess:

| seed | frame | row | `invertible_at` | self | mirror | baseline `L1` | PREDICTED |
|---|---|---|---|---|---|---|---|
| C/1000 | 1bar_line | `subject_C_10_299` | `[8]` | - | - | `[inversion b13]` | +exchange@8 = **2** |
| C/1001 | 2bar_line | `subject_C_2_42` | `[8,12]` | - | - | `[inversion b13]` | +exchange@8 = **2** |
| C/1002 | 1bar_line | `subject_C_7_302` | `[8]` | - | - | `[inversion b16]` | +exchange@8 = **2** |
| Am/1000 | 1bar_line | `subject_Am_5_152` | `[8,10,12]` | - | `[1/4]` | `[inversion b13]` | +exchange@8 +**mirror_stretto@1/4 at the far-point pile** = **3** |
| Am/1001 | 2bar_line | `subject_Am_10_452` | `[8,10]` | - | - | `[inversion b13]` | +exchange@8 = **2** |
| Am/1002 | 1bar_line | `subject_Am_1_154` | `[8,10,12]` | `[3/8]` | - | `[inversion b16, stretto@3/8 b34]` | +exchange@8 = **3** |

Also predicted: exactly ONE pile in six, at the FAR POINT; no walk refusal; **0 errors on all six**.

### 5. WHAT HAPPENED -- the prediction landed row for row, with nothing to tweak

ONE confirming compose set, `--mechanical --no-pdf --no-annotate --workers 2`:

| seed | actual `L1 Exhibition` | bars | notes (base -> now) | errors | warnings |
|---|---|---|---|---|---|
| C/1000 | `[exchange@8 bars 8-9, inversion@None bar 13]` | 37 | 643 -> 644 | **0** | 7 -> 7 |
| C/1001 | `[exchange@8 bars 11-12, inversion@None bar 13]` | 37 | 576 -> 571 | **0** | 15 -> 15 |
| C/1002 | `[exchange@8 bars 10-11, inversion@None bar 16]` | 38 | 533 -> 537 | **0** | 4 -> 4 |
| Am/1000 | `[exchange@8 bars 8-9, inversion@None bar 13, mirror_stretto@1/4 bar 22]` | 37 | 522 -> 517 | **0** | 17 -> **21** |
| Am/1001 | `[exchange@8 bars 11-12, inversion@None bar 13]` | 37 | 563 -> 567 | **0** | 5 -> 5 |
| Am/1002 | `[exchange@8 bars 10-11, inversion@None bar 16, stretto@3/8 bar 34]` | 38 | 595 -> 603 | **0** | 15 -> 15 |

Every predicted ledger is the ledger that was built. Every bar count held. **E010 is clean on all
six.** `Am/1000`'s pile is exactly where the ledger puts one -- `pile=2@bar 22`, `L2 Cause bar 22
pile block=4 D.trade station=far_point`, `L2 Entry bar 22 C mirror_stretto voice=0 cause=pile`,
`L2d ... combination=2 delay=1/4`. And `attest_entries` -- which runs for EVERY genre and reports --
emitted **no breach line** on any of the six, so the mirror stretto's leader and its follower a
crotchet later both SOUND the lines the plan owes them.

`Am/1000`'s four new warnings are all inside the pile's own bars: 22 beat 2 `parallel_perfect`
(octaves E5/E4 -> G4/G3) and `chord_not_stated` at 22 beat 3, 23 beat 3 and 24. All warnings, no
error. Reported, not chased -- the two-voice `chord_not_stated` family is #0314's, and no knob was
turned to make any of them go away.

### 6. E011'S SCREEN (the law landed mid-session and binds this)

Mandated screen, `tools/probe_notes_moved.py` over the same six seeds composed before and after in
the same checkout: **2,336 of 3,422 notes moved = 68.26%, 0 of 6 pieces bit-identical.** Far above
the 2% bar, so the screen refutes nothing and, as the law says in its own words, proves nothing.

**That 68.26% is an overstatement and the tool says so on every row** (*"NOTE COUNT DIFFERS, share
is a floor"*): it compares the MIDI column positionally, and once a piece's length changes the rows
no longer line up. The honest reading is bar-aligned -- a bar counts as moved when its notes are not
byte-identical:

| piece | bars moved | notes in moved bars | which bars |
|---|---|---|---|
| C/1000 | 2/37 | 36/644 (5.6%) | 8, 9 |
| C/1001 | 2/37 | 33/571 (5.8%) | 11, 12 |
| C/1002 | 2/38 | 40/537 (7.4%) | 10, 11 |
| Am/1000 | 7/37 | 110/517 (21.3%) | 9, **22-27** |
| Am/1001 | 2/37 | 38/567 (6.7%) | 11, 12 |
| Am/1002 | 2/38 | 44/603 (7.3%) | 10, 11 |
| **total** | **17/224 (7.6%)** | **301/3,439 (8.8%)** | |

**8.8% by the honest measure, 68.26% by the mandated one; both clear the bar.** And the change is
exactly as local as predicted: the exchange's own two bars in every piece, plus `Am/1000`'s pile and
the far-point episode it shortened. Per E011 that sends it to the ear and settles nothing itself --
and the pile count below is reported as a DIAGNOSTIC, never as the result.

### 7. THE PILES, against Bach's 23 across 13 of 15 -- a diagnostic, not a target

What the change buys is **one new OVERLAPPING entry across six pieces**: `Am/1000` bars 21-22, a
statement and the subject's own melodic inversion a crotchet apart. `Am/1002`'s self-stretto at bar
34 is a real overlap too and was **already there before the change** -- it is the red-herring proof,
not a gain.

Stated honestly against the corpus number: **it is not the same instrument.** Bach's 23 come from
`data/mined/inventions/entry_spacing.yaml`'s own miner over the corpus DB, on the definition "a gap
at or under the subject's length". Nobody has run that miner over our output, so no matched count
exists and none is claimed here. What can be said without an instrument: Bach's piles sit
`{exposition: 13, middle: 5, far_point: 2, return: 3}`, and **the ledger puts every mirror stretto
at the far point** -- his RAREST station, 2 of 23. The exposition, where 13 of his 23 are, gets none
from this change. **No attempt was made to move our count toward his** (E011, and the 2026-09-19
ruling): the devices the ruling turned on were turned on, and the ear judged what they sound like.

### 8. BLIND BOB -- REFUSES, and the fault he names is in bars this change did not touch

Fed only `invention_Am_1000.note` (renamed to `piece.note` so the filename leaked no genre) and
`workflow/bob.md`. Told nothing of the goal, the ruling, the plan or the diff.

**His verdict, verbatim:**

> *"Not fit to be heard: the architecture is orthodox and the entries are properly shared, but the
> material never develops and the last five bars stop being two-part writing at all -- parallel
> octaves at the bar 33/34 seam, a bar of octave doubling over the pedal, and two outright unisons
> at the close."*

**His single biggest obstacle, verbatim:**

> *"**The two voices stop being two voices from bar 33 to the end.** Bars 33->34 (parallel octaves,
> C5/C4 -> E4/E3, both falling a sixth); bar 34 (six of ten upper notes in bare octaves with the E3
> pedal); bar 36 beat 3.25 (unison A4); bar 37 beat 2 (unison E4, same onset and duration, reached
> by an unmotivated octave drop E5->E4 in the upper voice); bar 37 beat 3 (final sonority a bare
> octave A4/A3)."*

and his root cause for it, unprompted:

> *"The lower voice has no registral floor or ceiling relative to the upper. Its compass is wider
> than the treble's and its ceiling sits above the treble's floor... The bar 33/34 parallel octave,
> the doubled pedal, and both unisons are the same defect firing at four different offsets... Do
> **not** fix them one by one; that is whack-a-mole on a single cause."*

**IT IS A PASS FOR AXIS 1, and this is mechanical rather than argued.** Comparing the two `.note`
files bar by bar, **bars 33, 34, 35, 36 and 37 of `Am/1000` are BYTE-IDENTICAL before and after.**
The change moved bars 9 and 22-27 and nothing else in that piece. Every offset Bob names lies
outside them. His own fault is also already in the BASELINE's checker output, in the same words --
`bar 34: parallel_perfect -- soprano and bass: parallel octaves/unisons: C5/C4 -> E4/E3` -- so it
was there before the ruling was implemented and is untouched by implementing it.

It is the REGISTER ROOT, and it is separately tracked: #0414 / #0417 / #0435 / #0515, the "one root"
map at `workflow/continue_code_drain.md` section 3b (*"no amount of tidying individual leaps will
stop it"*), and the operator's own fifth ruling of 2026-09-22 -- re-voice the figure's anchor to
root/third/fifth. Bob's sentence and that map are the same diagnosis reached independently.

**His second fault IS axis 1's own, and it survives -- say so plainly:**

> *"The subject refuses to travel. Nineteen statements, one rhythm, three pitch levels, seventeen on
> downbeats, one inversion and one diminution to show for 37 bars."*

He ranks it second and defends the ranking (*"the count is not abnormal... the diagnosis is 'literal
and pitch-fixed repetition', not 'too much repetition'"*). So the ruling's accepted cost is real and
visible: **one further combination per piece does not make the subject travel**, and the rest of
axis 1's answer is behind the re-sweep in section 10.

**Two things he says about the new devices, neither solicited:**

- The mirror stretto's follower is **the only inversion he can hear in the piece**: *"the subject
  undergoes one inversion (bar 22 lower: G-F-G-G-G, neighbour flipped below)"*. Bar 22 is one of the
  bars this change wrote. The plan ALSO carries an `inversion` treatment at bar 13, which he did not
  find -- which is #0466 (the bar-13 inversion is inaudible because the register fuses), corroborated
  blind for the second time.
- He does **not** hear it as a stretto: *"No stretto that changes pitch level"*. He reads bars 21-22
  as three entries at one pitch level (*"Bars 21-28. The same tic, now a third higher, then a fourth
  lower. It moves! Twice."*) rather than as an overlap. **So the device DEPLOYS, ATTESTS and SOUNDS,
  and does not yet READ as a stretto to the ear.** That is the honest result of the ruling's first
  implementation and it belongs to whoever takes the re-sweep, not to a knob here.

His fault 4 (role inversion, ranked last) lists bar 9, which this change moved: `Am/1000` bar 9 goes
from 8/11 notes per voice to 5/13. He localises the family's worst case to **bar 17** (4 above, 10
below), which the change did not touch, and ranks the whole family fourth. Recorded because it is
the one thing he names that touches a changed bar.

### 9. THE FOLLOW-ON FAULT, which ENDED the build

Found by reading the notes before auditioning them, and the reason nothing further was touched.

**`checker.device_attest_recover.recover_exchange` cannot see an OCTAVE exchange.** At
`device_attest_recover.py:21-23`, `_INTERVAL_CLASSES = {8: {0}, 10: {3,4}, 12: {7}}`, and `:113-119`
refuses unless some vertical inside the episode falls in that class. For the 10th and 12th that
class IS the constructive lift -- the exchange reps seat the CS a genuine 10th/12th above the
subject -- so the test is a real signature. **For the OCTAVE the lift is a plain swap and a class-0
vertical is a coincidence.**

Measured over the six exchange episodes, off the composed `.note` files:

| piece | exchange episode | reps realised by the scheduled exchange | class-0 vertical present |
|---|---|---|---|
| C/1000 | bars 8-9 | 2 | yes |
| **C/1001** | **bars 11-12** | **4 of 4** | **NO** -- verticals are exactly {2,3,4,5,6,7,8,9} |
| C/1002 | bars 10-11 | 4 | yes |
| Am/1000 | bars 8-9 | 1 | yes |
| Am/1001 | bars 11-12 | 1 | yes |
| Am/1002 | bars 10-11 | 4 | yes |

`invention C/1001`'s device is PRESENT -- all four repetitions of its bars 11-12 episode trace
*"realised by certified exchange (scheduled interval)"* -- and the attestation would refuse it. So
`tools/compose.py --genre invention --home-key C --seed 1001 --publish` now throws before the render
on a piece that is error-clean and whose device sounds. **One seed in six.** Composing and
auditioning are untouched; this is the publish path only.

It is a PRE-EXISTING defect newly load-bearing: before today no genre scheduled the octave except
the duetto, which schedules all three. It was NOT repaired here. Repairing it means answering *what
IS the falsifiable surface signature of an octave exchange* -- the SWAP, which the recovery does not
look for at all -- and that is the publish attestation, a subsystem this ruling never named. **No
knob was turned to hide it**: the obvious dodge, dropping `deploy_exchange`, would delete half the
ruling to make a report go away.

### 10. AXIS 2'S RE-SWEEP IS MORE OWED, and by how much

The manifests were certified under the alignment gate relaxed on 2026-09-21. On the invention's own
frame the divergence is **82 offsets recorded against 541 live** (`workflow/todo.md`'s table), and
section 7 of the 2026-09-21 measurement above puts the LIVE mirror-stretto certification at **292 of
512 rows (57%)** against the manifests' 52 (~10%).

Today the reversal deploys a mirror stretto on **one invention seed in six measured**, consistent
with that ~10%. After the re-sweep it would be roughly **five in six** -- an entry pile in most
inventions rather than one in ten, which is a different piece. Two consequences, both new, both also
recorded in `workflow/todo.md`:

- the re-sweep's ear cost is now a **TWO-GENRE** cost; its blind ranking must hear inventions as
  well as duetti;
- `pile_floor()` rises with every certified mirror offset and `development_placer._blocks:144`
  REFUSES a walk whose far point cannot seat the pile. The duetto affords that on 44-50 bars; the
  invention has 30-40. **Measure the invention refusal rate BEFORE promoting the swept frames**, or
  the sweep is judged by the seeds that survived it.

### 11. SIDE EFFECT ON AXIS 3, recorded because axis 3's own number moves

The scheduled exchange takes episode repetitions ahead of `render_certified_arpeggio` in the
first-match cascade. `invention C/1000` -- axis 3's own baseline piece -- goes **52 of 58 (89.7%) ->
50 of 58 (86.2%)**; over all six pieces, 169 of 225 (75.1%) -> 154 of 220 (70.0%). **This does not
close axis 3**: Bach's matched figure is 16.8-20.5%. Recorded so the next session reads a moved
number as neither a regression nor a fix.

### 12. Gates run

- `lawcheck_run.py` by EXPLICIT PATH over all nine touched `.py` files -- **exit 0**, checked as an
  exit code, never as text.
- M008 statement counts measured DIRECTLY against master; all nine unchanged (section 3).
- E011's screen taken with `tools/probe_notes_moved.py` before reporting any count (section 6).
- Targeted tests, band chosen to include tests named for the OUTPUT and not only for the diff's
  vocabulary: `genre_block_keys`, `brief_keys`, `exhibition_ledger`, `plan_invariants_exhibition`,
  `duetto_devices`, `entry_attest`, `invertible_flag`, `compose_brief_output`,
  `compose_intricacy_flag`, `genre_length` (**107 passed**), then `plan_invariants_development`,
  `development_distribution`, `development_layout`, `entry_treatment`, `episode_planner_form`,
  `compose_exit_code` (**54 passed**). 161 green, 0 red. The full suite was NOT run and
  `tests/solo_line_line_test.py` was NOT run.
- `workflow/tools/validate.py`: **OK, 490 findings valid.**

### 13. Must not be re-proposed

- **`stretto: optional` as the gate.** It never gated deployment; `exhibition_ledger.py:99` refuses
  only `none`, and `invention Am/1002` places a self-stretto with the file untouched.
- **`deploy_exchange: [8, 10, 12]` for the invention.** The line frame certifies 10 and 12 on ~70%
  of rows, `invertible: false` refuses them by construction, and 2-3 owed exchange panels do not fit
  a 30-40 bar body.
- **Renaming the `duetto:` block.** It is the schema key for every genre by a settled decision that
  `genre_block_keys_test.py` states in its own docstring; renaming re-litigates it and touches the
  duetto for nothing.
- **Loosening `recover_exchange` to clear section 9.** The class test is not too strict; for the
  octave it is the wrong test.
- **Tuning the pile count toward Bach's 23.** E011 and the 2026-09-19 ruling both forbid it, and
  the corpus number is the evidence the ruling rested on, never the target.

## REPAIRED 2026-09-22 (evening) -- the octave exchange's publish gate. `4680697a4`'s trade test could never pass, and it broke every duetto

Section 9 above says the octave attestation "was NOT repaired"; `4680697a4` then repaired it the
wrong way. Its `_voices_traded` asked whether the voice ON TOP differs between the episode span's
ends. **The certified exchange never crosses its voices** -- it seats each voice at its own opening
octave (`render_certified_exchange.py:9-11`) and refuses any candidate that crosses
(`clears_crossing`), so the top voice cannot change and the test can never hold.

Composed at master's tip with the publish-time `attest_devices` run in-process (no render):

| piece | `4680697a4` | this repair |
|---|---|---|
| invention C/1001 (the piece the first repair was for) | exchange@8 **refused** | holds |
| invention C/1000 | -- | holds |
| duetto C/1000 | exchange@8 **refused** (passed under the old class-0 test) | holds |
| duetto G/1005 | exchange@8 **refused** | holds |
| duetto F/1003 | -- | holds |

So `--publish` was refusing EVERY duetto that deploys the octave, which is every duetto (`deploy_exchange: [8, 10, 12]`).

**What an octave exchange actually changes is WHO SOUNDS THE LINE.** From `exchange_at` the
renderer hands the skeleton's upper line to `pair_other(lead_voice)`
(`render_repetition_frame._build_rep_frame`). Read off invention C/1001 bars 11-12: reps 0-1 sound
G-F-E-G in voice 0; reps 2-3 sound G3-F3 and G3-F#3 in voice 1, with the countersubject ABOVE them
in voice 0, never crossing. The new `_leader_line_traded` recovers exactly that: at some exchange
repetition the other voice ATTACKS the line's opening degree (the skeleton's first, moved by the
rep's transposition) at the rep's onset and leaves it in the skeleton's direction. Rep windows come
from the plan through `theory.statement_span` (moved out of `episode_planner_schedule` so the checker
may read it, A009), widened one span per earlier `augment`, since a generic augment rep can advance
two spans and no plan knows which.

**It refuses what it should, on real notes.** `duetto C/1000`'s first exchange rep (rep 1) was NOT
the exchange at all -- the certified seat declined and the cascade gave it to the broken-chord
arpeggio (D5 F4 A4 F4 D4 over a held D3). Cut the episode to its first two reps and the check
refuses it, though a vertical octave sounds in the span; with the third rep (a real trade) it holds.
That is the same any-episode, any-rep rule the lifted intervals already follow.

Fixtures are the real surfaces (`tests/exchange_octave_attest_test.py`, rewritten): holds on C/1001
and on duetto C/1000; REFUSES the arpeggio-realised exchange rep, a line that never leaves the lead
voice, and a trade one span late with no augment to explain it; plus a premise test that the top
voice never changes on the real C/1001 surface. The three 10th/12th fixtures and the one-voice
refusal are unchanged. `bicinium_genre.md` §4.2's table now states the octave's signature.

No composed note moves: the attestation reads notes, it writes none.


## AXIS 3, 2026-09-22/23 -- the ruled inversion BUILT, and the ear REFUSES it on the invention twice. Held on `s/f0496-axis3` for W6

**The ruling** (`algorithmic_fingerprints.md` S5.1 item 6): the broken-chord carrier is offered only
where the rep's ordinary realisation would leave the grid chord unstated; the cascade inverts; Bob is the
gate and no share is a target.

**Built** (`s/f0496-axis3`, `7dc14d7aa`, NOT merged): `episode.render_repetition_order` owns the order
after the scheduled devices -- the D3 certified development, else the transform back-off
(`_search_transform_loop`, which now REPORTS no win and lets the caller reject), and the plain carrier
only where the ordinary realisation leaves a slot's chord unstated by the checker's own standard
(`checker.piece_checker_harmony.essential_chord_pcs`, one statement for both) or finds no CLEAN
realisation. "Clean" had to include the two cross-rep hard faults the certified seats already refuse
(`clears_cross_rep`): the first cut let the transform path loop one 3-note cell twelve times across
invention C/1000's bars 4-6 -- three `literal_repeat` ERRORS the carrier had been hiding.

**Measured**, 8 pieces (inventions C/1000-1003, Am/1002; duetti C/1000, C/1001, G/1005), all 0 errors:
the carrier falls from 8-50 reps per piece to 2-18 (invention C/1000 50/58 -> 18/58; duetto C/1001
8/89 -> 2/89); `chord_not_stated` warnings 38 -> 35 -- offered only where it is needed, the chord-stating
carrier states more chords, not fewer. 81% of notes move (E011's screen says nothing; the ear decides).

**Bob, blind:**
- duetto G/1005: PASS -- *"yes, but only just"*; its three worst faults are the entries' copied bars, the
  top line sinking into the bass, and the missing close, none of them the episodes, and the connecting
  passages *"harmonically ... do go somewhere"*. He names a new overuse: a two-note see-saw figure.
- invention C/1000: REFUSED -- *"Each is the subject's opening (octave leap, then a step) repeated in
  place as an ostinato"* (bars 4-6 bass G2-G3-F3 eight times at one pitch; 14-15; 22-27).

**The follow-on fault, root-caused.** `episode_planner_transposition.transposition_for` returns 0 for a
same-key gap -- every gap -- on a stated premise: *"its motion comes from the moving local harmony under
it"*. Only the carrier ever kept it (it arpeggiates each slot's own chord); the transform path sounds the
same fragment at the same pitch on every rep. So the inversion exposed a transform path that ignores the
harmony the planner gives it.

**One principled attempt, also refused.** `episode.render_rep_harmony` (on the same branch) shifts each
rep of a same-key episode by its planned half-bar root, measured from the episode's first root and folded
into a fourth. Predicted and confirmed: invention C/1000 bars 4-6's bass now moves G-B-G-D-B-C with the
roots; 8 pieces, 0 errors. Bob, blind, on it: *"The cells are never moved by a fixed interval, so this is
not a sequence (no fonte, no monte). It just shuffles four cells."* A grammar-walk progression is not a
sequence, and following it is not sequencing. And on the duetto it undid the pass: *"No"* -- after bar 12 the passages *"stop developing"* into *"a two-note shake (x-y-x-y), used in fourteen bars across both voices"*.

**So axis 3's cure is W6's, and waits there.** What the ear asks for is fingerprints W6 S3's own
position -- *"a sequence panel's roots FOLLOW the interval (`root_r = root_0 + interval*r`; one authority
for the sequence)"* -- a real sequence, which the carrier inversion then serves. The hard stops fired
(a follow-on fault, then a second refusal); nothing further is built here. The branch holds the built
inversion, the harmonic step and their fixtures for whoever builds W6. Do not re-propose: re-rooting on
the grammar walk's roots (refused above); carrier-first with a share cap (the ruling forbids a share as
a target).


## Resolution 2026-09-23 -- SUPERSEDED: axis 1 done here, axes 2 and 3 owned by ruled fingerprints items

Disposition set by the drain session under the operator's delegation of 2026-09-22. The filed premise (*"the subject
is welded to its countersubject"*) was refuted on 2026-09-21; what remained were three dissociated axes, each now
either done or owned by a ruled campaign item with its own session.

| axis | outcome |
|---|---|
| 1 -- the invention's LEDGER held one combination | **DONE.** Ruled 2026-09-22 and built (`2194e89a7`): the invention deploys the octave exchange and the mirror stretto. Its publish gate was broken twice and is REPAIRED (`a83280f0c`, `_leader_line_traded`: at an exchange rep the other voice opens the leader's line; `4680697a4`'s top-voice test had refused every duetto). Bob's *"the subject refuses to travel"* is re-judged after the re-sweep. |
| 2 -- the 1-bar frames' ZONE poverty | construction refusal built (`8805922fa`); it acts through the six-frame re-sweep, ruled to run NOW (S5.1 items 3-5) and run by the fingerprints session: **RUNNING** at the time of closing (the fingerprints session, 1-2 hours from master): the 2-voice frames are re-swept -- the 1-bar frame certifies 379 grails where it held 33, the line frame 56 where it held 13 -- and the sweep's `fortspinnung_notes` write alone halves the one-material prizes this axis is about (1-bar 30% -> 15%, line 62% -> 11%). It lands with W7's merge; its sha belongs to W7's record, not this finding's. |
| 3 -- the arpeggio carrier realised nine reps in ten | the ruled inversion BUILT and EAR-REFUSED twice on the invention (an ostinato, then *"shuffles four cells"*), held on `s/f0496-axis3` (`7dc14d7aa`) for **W6 §3** -- a sequence whose roots follow a fixed interval -- which the inversion then serves (recorded in W6 §3 by `883cec937`) |
| the bare quarter-note octave on beat four | homed to **W4** (S5.1 item 13) |
| the register fusion at entries | homed to #0414 (S5.1 item 13), since closed into `register_authority.md` §6.x |
| the duetto's isolated single-bar repeat shape | homed to axis 3, so to W6 |

**Do not re-propose**: everything in this file's section-13 list and the axis-3 section's (re-rooting on the
grammar walk's roots; carrier-first with a share cap).
