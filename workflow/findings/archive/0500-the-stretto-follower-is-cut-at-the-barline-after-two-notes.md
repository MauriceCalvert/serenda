---
id: 500
slug: the-stretto-follower-is-cut-at-the-barline-after-two-notes
severity: high
disposition: implemented
scope: EVERY delayed entry (stretto, mirror_stretto) in every genre; W2's exhibition ledger
rules: [L030]
blocked_by: []
---

# The exhibition ledger claims a stretto the notes do not sound: the follower is cut at the barline

## Problem

Invention C/1000 at `intricacy: grail`, drawn subject `prize_C_24_1000` -- a row certified strettable
against itself AND against its own mirror. The plan fires the device and records it:

```
L1 Exhibition: [inversion@None bar 13, stretto@1/2 bar 33]
L2d Entry bar 33: treatment=stretto cause=peroration combination=1 delay=1/2 octaves={1: 3, 0: 4}
```

The LEADER sounds in full: voice 1, bar 33, `C3 D3 | E3 C3 G3 G3 | G3` -- the subject, one bar.
The FOLLOWER enters at the planned half-bar delay and then stops:

| | planned | sounded |
|---|---|---|
| bar 33 beat 3 | C (crotchet) | C4 crotchet |
| bar 33 beat 4 | D (crotchet) | D4 crotchet |
| bar 34 beat 1 | E, C, G, G (semiquavers) then G | D4, F#4, A4, F#4, D4 ... a D major arpeggio |

**The follower sounds the subject's first two notes and is cut at the barline.** Its entry spans
exactly the remainder of the leader's bar -- the delay, 1/2 -- instead of running its full
subject length into the next bar, which is what a stretto at a half-bar delay IS.

So no two statements of the subject ever overlap for more than two notes, in a piece whose whole
point was that its row could. Blind Bob, reading the notes with no context (2026-09-20):

> The nearest approach is bar 33 beat 3, where the upper voice enters C4-D4 against the bass's
> subject already in progress. **It survives two notes.** ... No statement of the subject overlaps
> another.

## Why it matters

This is L030's certify-on-deploy read from the other end: the row certifies a capability, the plan
schedules it, the ledger reports it FIRED, and the surface does not carry it. Every reader
downstream -- the trace, W2's exhibition attestation, and anyone measuring whether a genre exhibits
its devices -- is told a stretto happened. It did not.

It also explains a result that has now survived three independent blind reads: the invention has
never once been heard to stretto (#0496; Bob on `subject_C_7_411`, "nowhere in 37 bars do two
statements of the subject sound at the same time"; Bob here). #0497 assumed the cause was the
MATERIAL -- that the drawn rows could not stretto. That half is real and is fixed. This is the
other half, and it is in the deployment: **even a row certified for stretto does not get to sound
one.**

## What this is NOT

Not the subject's static tail (#0497's screen) and not #0498's joint stall -- those govern whether
a fired device is AUDIBLE. This governs whether it is sounded at all, and it would truncate a
perfect subject just the same.

## Repro

The piece was composed with the invention at `intricacy: grail`, which is REVERTED; the row is
pinnable on master and the pin reproduces it exactly (it bypasses the pool, not the realiser):

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1000 --subject prize_C_24_1000 --out output\f0500
```

37 bars, 0 errors. Read bars 33-34 of the `.note` against the `L2d Entry bar 33` line of the
`.trace`. The inversion at bar 13 is by contrast sounded in FULL -- voice 1, `G3 F#3 | E3 G3 C3 C3
| C3`, the subject's exact diatonic mirror with its rhythm, in the arrival key -- so the entry
machinery can place a whole derived statement; it is the stretto's second voice that is clipped.


## It is not the invention, and it is not this subject: EVERY delayed entry is cut, in every genre

Checked against the DUETTO -- a different genre, a different frame (the invertible one), a
different subject (`prize_C_21_20`, 8 notes, one bar), a different delay (1/4), and a
`0 errors / 2 warnings` piece composed on master's own draw at seed 1000. Its ledger claims more
than the invention's:

```
L1 Exhibition: [exchange@8 bars 8-9, exchange@10 bars 11-12, inversion@None bar 17,
                exchange@12 bars 22-23, mirror_stretto@1/4 bar 29, stretto@1/4 bar 44]
```

**Both of its strettos are cut at the same place.**

*`stretto@1/4 bar 44`.* The leader sounds the subject entire in bar 44: `C4 C5 B4 C5 D5 E5 E5 C5`.
The delayed copy enters on time at beat 2 and sounds `C3 C4 B3 C4 D4 E4 E4` -- **seven of eight
notes** -- and the final crotchet, which would cross into bar 45, is gone: at bar 45 beat 1 that
voice plays D3.

*`mirror_stretto@1/4 bar 29`.* Same. The mirror enters at beat 2, sounds its seven notes
(`D4 D3 E3 D3 C3 A#2 A#2`, the exact diatonic inversion), and loses the eighth at the barline.

### The rule, and it is arithmetic

A delayed copy sounds exactly **`bar_length - delay`** of the subject and stops at the barline:

| piece | subject | delay | of the bar left after the delay | notes sounded |
|---|---|---|---|---|
| duetto C/1000 bar 44 | 8 notes, 1 bar | 1/4 | 3/4 | 7 of 8 |
| duetto C/1000 bar 29 (mirror) | 8 notes, 1 bar | 1/4 | 3/4 | 7 of 8 |
| invention C/1000 bar 33 | 7 notes, 1 bar | 1/2 | 1/2 | **2 of 7** |

In every case the sounded prefix fills the remainder of the leader's bar to the tick and no further.
So this is not a subject property, not a genre property and not a seed: **no stretto in this system
has ever completed its follower.** The fault's audibility scales with the delay, which is why it
survived -- at 1/4 the copy is 7/8 complete and reads as a stretto with a clipped tail; at 1/2 it is
two notes and blind Bob hears antiphony, not counterpoint.

The duetto's whole genre premise is the self-stretto peroration (`bicinium_genre.md` S2.2). It has
never sounded one either.

### Consequence for the campaign

#0496 ("the invention can only stamp its subject block, never develop it") has been read as a
MATERIAL problem for two sessions -- #0497 measured which rows can stretto, swept, screened and
promoted for them. **A row that cannot stretto and a row whose stretto is cut at the barline sound
the same**, so none of that work could have been falsified by listening. The material half is real
and separate; this is why the devices are still not heard.

## Root cause, traced in code and adversarially verified (2026-09-20)

**One line, and it is asserted rather than accidental.**

`_emit_stretto` (`src/entry/entry_renderer_treatments.py:159-167`) emits the leader with
`start=start, end=end` and the follower with `start=start + spec.delay, end=end` -- **the leader's
unchanged end.** `_emit_line` (`:62-71`) then does `if onset >= end: onset += dur; continue
# R016: dropped entirely`, so every follower note at or past the end is dropped whole (a note
straddling the end is shortened instead, `:70`).

`end` has no delay term at either call site (`src/entry/entry_renderer.py:58-59`, `:88-89`:
`end = start + spec.entry_bars * bar_length`), and neither does `entry_bars`
(`src/planner/entry_planner_spans.py:151`: `ceil(sum(subject_durations) / bar_length)`;
`src/common/domain_plan.py:80` states it in the data model, with `delay` as a separate,
unrelated field). `entry_bars` is computed ONCE (`entry_planner_sequence.py:136`) and threaded
unchanged to exposition, development and peroration -- so inversion and stretto get the same span
by construction, and the inversion survives only because `_emit_inversion` (`:104`, `:122-127`)
shifts nothing.

`entry_renderer.py:108-114` then ASSERTS R016 over the rendered notes (`assert start <= n.onset <
end`, `assert n.onset + n.duration <= end`). **A complete follower would be a hard failure under
the current span arithmetic.** The clip is enforced.

**The exact rule** (corrected from the first reading): the follower loses `delay - slack`, where
`slack = entry_bars * bar_length - subject_span`. Because `entry_bars` is the CEILING of the
subject's own span, slack is zero whenever a subject exactly fills its bars -- which every
committed subject does. So loss == delay exactly, for every frame in the library, at every
certified offset.

### Three consequences the trace did not show

1. **The library certifies what the renderer structurally cannot produce.**
   `subject_dcp_stretto_offsets.py:36-40` certifies "the FULL subject ... not just the head" against
   its delayed copy, at offsets up to `sum(subject_durations)/2` (`:53`). For a subject that fills
   its bars, **every certified offset clips.** The sweep and the renderer have disagreed by
   construction since the sweep was written.

2. **The seat chooser is REWARDED for clipping harder.** `entry_planner_build.py:225-262` builds each
   candidate seat, calls `render_entry` on it and ranks by `check_piece` over the result. The
   clipping happens upstream of the fault tally, so a larger delay presents FEWER notes to fault.
   Nothing prices the loss. (This is #0466's root read from the other side -- the same workstream.)

3. **The 3-voice path already does it right, and says so.** `src/checker/piece_checker.py:106-110`:
   `check_span_boundary: when False the R016 span-boundary check is skipped ... the woven surface is
   laid as ONE continuous body, not rendered span-by-span, so its notes legitimately cross the
   plan's nominal span ends (a stretto follower runs past its lead's entry bar)`. The woven
   (N-voice) realiser renders a complete follower. Only the 2-voice span-by-span path clips.

### Why nothing caught it: there IS no gate on this path

`src/checker/device_attest.py` is the ONLY code comparing a planned device to the realised notes on
the imitative path. It has one call site, `src/publisher/publish.py:166`, guarded by
`if brief.deploy_exchange or brief.deploy_mirror_stretto` -- keys set only in
`data/genres/duetto.yaml:72-73`, and read from a closed `duetto:` block
(`brief_resolver.py:139-141`) that no overlay can switch on for another genre. **An invention's
stretto is attested by nothing at all.**

And where it does run, it cannot catch this: `device_attest_recover.recover_delayed_imitation`
(`:49-87`) tests only that the lead sounds, that some other voice sounds, and that
`foll[0].onset - lead[0].onset` is within 1/8 of the planned delay (`:72-77`). It never reads the
follower's pitches. **A two-note stump attests as a held stretto.** (For a `mirror_stretto` it adds
one bit of contour, `_first_move` at `:40-44` -- still not a subject comparison.)

The shape of the gate that is missing already exists in the repo, on another path:
`src/canon/canon_invariant.canon_breaches` (`:45-88`) enforces a BIJECTION between dux and comes --
"every dux note must have exactly one comes note a `distance` later, so a comes that deviates by a
single note fails in both directions at once" -- and it is called unguarded from
`composition_model/canon_model.py:187`. The imitative entry path has no equivalent.

## Step 2 attempted: the fix is right, the RESERVATION is a bar short (2026-09-20)

**The change, in the working tree and NOT committed.** `entry_planner_build._occupied_bars`
stamps the true footprint on each grid candidate, where the delay is first known:
`entry_bars` for an undelayed entry, `ceil((subject span + delay) / bar_length)` for a delayed
one. That is `entry_bars` or `entry_bars + 1` and never more, because the certifier bounds a
delay at half the subject's span. Every per-entry consumer then reads one honest footprint --
the renderer's write window, the episode gap finder, the checker's R016 spans, the harmonic
windows, the overlap dedup -- with no change to any of them.

It also fixes #0466's second half for free: `entry_planner_build`'s seat grid renders each
candidate and ranks it by `check_piece`, so with the candidate now rendered WHOLE a longer delay
no longer hides its own notes from the tally.

**It works, and then the piece refuses.** Invention C/1000 pinned `prize_C_24_1000`:

```
L2 Entry   bar 33 C stretto voice=1 cause=peroration     <- now occupies bars 33-34
L2 Episode bars 35-35 C -> C device=dominant_prep        <- was bars 34-35
FAILED: rhythm_grid must have >= 2 positions, got 1
```

The entry takes its second bar, the gap finder correctly yields it up, and the D major arpeggio
that used to overwrite the follower is gone. What breaks is downstream: the dominant preparation
is left ONE bar and `episode.solver_path:917` refuses a window that small. Filed separately as
**#0502** -- three constants disagree about the shortest episode
(`DOMINANT_PREP_BARS_INTERMEDIATE = 1`, `MIN_EPISODE_BARS = 2`, the solver's `>= 2`), and
`_recap_bar`'s `latest_slot` reaches that 1-bar prep on master with no entry change at all.

**This is the first follow-on fault, so the attempt stops here** (way_of_working: a fix that
spawns a new fault is the coupled-space signal; the cure is analysis, not another tweak).

### The root of the follow-on, and why it cannot be patched locally

The footprint is stamped correctly. What is a bar short is the RESERVATION:
`entry_planner_spans._recap_bar` places the peroration at
`final_start - entry_bars - DOMINANT_PREP_BARS_FINAL`, budgeting one bar for an entry that will
need two.

It cannot simply be told the delay, because the order is circular:

```
pero_bar = _recap_bar(..., entry_bars)          # the bar, from the RESERVED width
treatment, combination = treatment_for(
    ..., on_structural_arrival=_on_structural_arrival(bar=pero_bar, ...))   # needs the bar
delay = _owed_delays(combination)                # the delay comes from the treatment
```

The bar is needed to choose the treatment, and the treatment determines the delay that decides
how wide the bar must be.

### Three ways out, each a change to the FORM, each the operator's

1. **Reserve the worst case always.** A peroration (and a development pile) reserves
   `entry_bars + 1`. Deterministic, no circularity, one line. Cost: every piece's peroration
   moves a bar earlier, including pieces that never draw a stretto -- so every layout changes,
   not just the delayed ones.
2. **Two-pass placement.** Place provisionally, take the treatment, re-place if the footprint
   grew. Cost: `on_structural_arrival` was computed at the provisional bar, so the treatment can
   change when the bar moves; it needs a fixed point or a stated tie-break, and can oscillate.
3. **Make the treatment bar-independent**, so it is chosen before the slot. Cost: it changes what
   the exhibition ledger places where, which is W2's own subject matter.

(1) is the smallest and the most predictable, and its cost is exactly the "every piece
re-renders" that step 2 was always going to carry. (2) is the least disruptive to pieces that
never stretto and the most likely to surprise. Both need his ear afterwards either way.


## Attempt 2, REVERTED (2026-09-20): the stretto sounded, and left a hole

Two changes, neither of which counts bars.

1. **`entry_planner_build._occupied_bars`** stamps an entry's true footprint on each grid
   candidate, at the one place the delay is first known: `entry_bars` for an undelayed entry,
   `ceil((subject span + delay) / bar_length)` for a delayed one -- `entry_bars` or
   `entry_bars + 1` and never more, since the certifier bounds a delay at half the subject's
   span. Every per-entry consumer then reads one honest footprint with no change to any of them:
   the renderer's write window, the episode gap finder, the checker's R016 spans, the harmonic
   windows, the overlap dedup.

2. **`render_grids_tile._tiled_tail_grid`** renders a directed tail in a window of any size
   (#0502). Without it the widened entry left the dominant preparation one bar and the episode
   solver refused it -- which the first attempt read as "the reservation is a bar short" and
   proposed to fix by moving the peroration. The operator refused that framing: *"the number of
   bars before/after is irrelevant. the solution must be canonical for N-bar episodes."* He was
   right, and the bar arithmetic never had to change.

(1) also closes #0466's second half: `entry_planner_build`'s seat grid renders each candidate and
ranks it by `check_piece`, so with candidates now rendered WHOLE a longer delay no longer hides
its own notes from the tally.

### Measured, by the #0500 gate itself

| piece | before | after |
|---|---|---|
| invention C/1000 `prize_C_24_1000` | stretto follower **2 of 7** | **7 of 7**, 0 breaches, 0 errors |
| duetto C/1000 | 2 strettos breach (7/8 each) | 0 breaches, 0 errors, warnings 2 -> 1 |
| duetto C/1001 | 2 strettos breach (7/10 each) | 0 breaches |
| duetto C/1003 | 2 strettos breach (9/11 each) | 0 breaches, 0 errors |
| invention blind x3 (no delayed entry) | -- | **byte-identical**: same bars, notes and faults |
| sinfonia C/1000 | -- | unchanged, 0 errors 0 warnings |

The invention's bar 33 now sounds `C4 D4 | E4 C4 G4 G4 G4` in the follower against the leader's
whole subject -- the first stretto this engine has ever completed, in either genre.

**One seed moved the wrong way.** Duetto C/1001 goes 0 errors to 2: `range -- soprano: F#6 is
outside this voice's range F1-F6` at bar 49. That is **#0481**'s open class (episode figuration
above the voice's compass, measured at 16 of 200 pieces), reached because the stretto at bar 47
now runs into bar 48 and shifts what follows. No new fault class; a re-render landing on a
pre-existing hole, as the #0497 reshuffle did on #0472 and #0499.


### Why it was reverted, within the hour

**The footprint was rounded UP into a whole bar, and the entry claimed territory it does not
fill.** A stretto entry on a 1-bar subject at a 1/4 delay occupies 1 1/4 bars of MUSIC.
`_occupied_bars` gave it 2 bars of TERRITORY; `episode_planner_gaps._find_gaps` covers
`range(entry.bar, entry.bar + entry.entry_bars)` and so handed it both bars whole; and the
remaining 3/4 bar was written by nobody. Silence.

That is the same error the operator had just refused in its first form: **reasoning in bars.** The
entry occupies a SPAN; rounding a span to a bar-count and claiming the bar is not a fix, it is the
defect wearing different clothes.

Measured over both voices (silent windows where nothing at all sounds):

| piece | master | with the footprint change |
|---|---|---|
| duetto C/1000 | **no silent gaps** | bar 30 beat 2 -> bar 31, and bar 45 beat 2 -> bar 46 (3/4 whole-note each) |
| invention C/1000 pinned | two 1/8 gaps at bars 20 and 28 (pre-existing, at cadences) | those two, PLUS bar 34 beat 3 -> bar 35 (1/2 whole-note) |

Three delayed entries, three holes. Operator, on hearing it: *"bar 45 is a complete fail,
unacceptable."* Blind Bob, independently and without being told: *"Twice the music stops dead --
bar 30 and bar 45, three beats of nothing, with the lower voice trailing off alone into each one.
Nothing cadences into either. It reads as a fault, not a pause."*

Reverted in `entry_planner_build`; duetto C/1000 is back to master's exact surface (820 notes, 0
errors, 2 warnings, no gaps). **The #0502 tiler fix is KEPT** -- it is independently correct and,
with this reverted, inert: no committed piece currently opens a tail window shorter than one tile.
The #0500 attestation gate is kept too, and correctly reports every stretto clipped again.

### What the real fix has to do

The hole says what is missing. When the follower runs past the leader's bar, **the leader must
keep playing.** Today `_emit_stretto` emits exactly two lines -- leader = subject from `start`,
follower = subject from `start + delay` -- and nothing else, so the moment the leader finishes its
subject the texture is one voice, and the moment the follower finishes it is none. Bach's stretto
does not stop: the first voice continues in free counterpoint against the second's tail.

So the entry owes a CONTINUATION for the leader over `[start + span, start + delay + span)`, and
only then does its footprint genuinely fill the bars it claims. That is composition, not plumbing
-- what the leader plays there is a musical decision (the countersubject picked up from where the
subject ended, or a free line solved against the follower) and it is ear-gated.

**And it is necessary, not sufficient.** Bob refused the piece in which both strettos DID sound
their full lines, for a reason upstream of all of this -- see **#0503**: the drawn subject outlines
a single triad, so stacked against itself it can only make thirds, sixths, tenths and octaves, and
"two voices arpeggiating the same chord a beat apart is doubling with a delay, not counterpoint".


## Measured again from the #0503 experiment: on a half-bar frame the clip is not merely lossy, it is TARGETED (2026-09-20)

Three duetti were composed off the never-promoted `4-4_1bar_half_bar_2v` frame to settle #0503's
fork (see that finding). Every one clipped, exactly as the arithmetic above says, and the clip lands
somewhere worse than it did on the committed frames.

**The loss is structurally unavoidable on this frame.** `loss = delay - slack`, and
`slack = entry_bars * bar_length - subject_span`. All **500** distinct rows of the frame -- its whole
listed span, the sixteen prizes among them -- have a subject span of exactly 1 whole note, so slack
is 0 for every one of them and the loss is the full delay, always.
5/16, 3/8 and 1/2, so the follower loses between a quarter and a half of its line, with no row and
no offset escaping.

**And the frame puts its harmonic change in the half that gets cut.** A `half_bar` frame's skeleton
is I->V, one chord per half bar, so the notes that state the DOMINANT are the ones at the end -- and
they are precisely the ones at or past the leader's barline. In every run the follower sounded its
tonic half and lost its dominant half:

| run | pinned row | delay | follower | notes lost |
|---|---|---|---|---|
| 1 | `prize_C_16_12` | 1/4 | C D E F G | B, D -- the whole dominant triad |
| 2 | `prize_C_3_04` | 1/4 | G C E G G | D -- the only note distinguishing V from I |
| 3 | `prize_C_17_00` | 5/16 | G F E D C | A, B -- including the held C's resolution |

So for the one frame built to give a stretto TWO harmonies, the renderer guarantees the follower
sounds only ONE. **#0500 is strictly upstream of #0503's ruling**: until the follower completes, no
half-bar-frame stretto can be judged by ear for the property the frame exists to supply.

**Both blind reads found it unaided**, with no knowledge of this finding or of each other. Run 1:
*"The lower statement is incomplete ... the B is missing -- the leading-note, the sixth note of the
subject, the note that makes the tail sound like the tail."* Run 2: *"**Five notes of six** -- the
closing note never arrives; the voice leaps down to A3 for bar 30 instead."* That is the third and
fourth independent blind detection of this defect.

**It is not, however, the whole of why those pieces were refused.** Bob refused all three for
reasons that survive the truncation entirely -- parallel motion (#0509) and a subject made of chord
tones (#0503). Fixing this is necessary and still not sufficient, which is what the section above
already says and what three more pieces now confirm.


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
Corroborated on the corpus: Bach's own duetto subjects went from 2 of 23 self-delays admitted to
14 of 23, and all three now admit one (`data/mined/duetti/stretto_alignment.yaml`).

The manifests are now STALE -- they record certified sets the old gate produced -- so a re-sweep
and promotion is owed, and that is ear-gated (blind Bob on the `.note`, then the operator's blind
ranking). Full analysis: `docs/Tier3_Design/algorithmic_fingerprints.md` section 4, W7.

## Operator ruling 2026-09-21

**THE FIRST VOICE CARRIES ON ITS COMPANION LINE** while the second finishes its statement past the
barline.

The silent-hole half is already fixed under the earlier ruling (solve it canonically, never by
counting bars). This settles the remaining question: what sounds ABOVE the overhanging tail.

The companion line is the one line already CERTIFIED to work against exactly the tune the second
voice is playing there, which makes it both the cheapest and the safest answer.

REFUSED, so neither is re-proposed: a freshly solved free line per overlap (new machinery, and it
slows composing on a path that runs per overlap), and pulling the next section forward (the join
sounds abrupt and every downstream bar position shifts).

Consequence, accepted: every piece with a delayed entry re-renders. Ear check after, as
verification. This is the finding that makes a stretto SOUND at all -- until it lands, the
exhibition ledger reports devices that never happen.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.

## LEFT OPEN 2026-09-21 (s/f0511-stretto3). The ruled continuation is NECESSARY AND NOT SUFFICIENT, measured

Taken with the ruling in hand and stopped before writing code, because the arithmetic says the
ruled fix closes one half of attempt 2's hole and not the other. Nothing here contradicts the
ruling; what it adds is the size of what the ruling does not reach, and where that half lives.

### The ruled continuation is real music, not a token

The leader is free from `start + span`; the certified pairing puts `cs1[u]` under the follower's
`subject[u]`, so the material certified against *exactly the tune the second voice is playing
there* is **cs1's tail, of length `delay`**. Measured on the three duetti that actually plan a
delayed entry:

| piece | row | delay | certified continuation | unfilled remainder of the claimed bar |
|---|---|---|---|---|
| duetto C/1000 | `prize_C_21_20` | 1/4 | **4 notes** | **3/4** |
| duetto C/1001 | `prize_C_57_21` | 5/16 | **3 notes** | **11/16** |
| duetto C/1002 | `prize_C_67_23` | 1/2 | **6 notes** | **1/2** |

So the ruling is worth building: three to six notes of certified counterpoint where the texture
is one voice today.

### And it cannot fill the bar the entry must then claim

`delay <= span / 2` by the certifier's own tightness bound, so the continuation is at most half a
bar and the claimed extra bar keeps **a half to three quarters of a bar with nothing in it** --
the identical hole the operator refused (*"bar 45 is a complete fail, unacceptable"*) and blind
Bob found unaided (*"three beats of nothing ... It reads as a fault, not a pause"*). Extending the
continuation past `delay` is exactly what the ruling's own rationale forbids: beyond that point
cs1 is exhausted, and restarting it from its head puts cs1's HEAD under the subject's TAIL, which
is **not** the certified alignment.

### Why the overhang cannot simply cross into the next span instead

Measured over the survey (`output/f0500-survey`), for every delayed entry, what owns the bar it
would overhang into:

| piece | delayed entry | next span |
|---|---|---|
| duetto C/1000 | mirror_stretto bar 29 | **entry** bar 30 |
| duetto C/1000 | stretto bar 44 | episode bars 45-46 |
| duetto C/1001 | mirror_stretto bar 29 | **entry** bar 30 |
| duetto C/1001 | stretto bar 47 | episode |
| duetto C/1002 | mirror_stretto bar 26 | **entry** bar 27 |
| duetto C/1002 | stretto bar 45 | episode |

**Half of all delayed entries are immediately followed by another ENTRY**, whose lead voice is the
very voice still sounding the overhang -- a per-voice collision, not a mixing question. So
"write past the claim and let the next span have the bar" is unavailable even as a special case.

### The root, stated once

A stretto's music occupies `span + delay`. `span` is a whole number of bars by construction
(`entry_bars = ceil(span / bar_length)`, and every committed subject fills its bars exactly, so
`slack = 0`), and `delay` is not. **The 2-voice path allocates territory in whole bars** --
`EntrySpec.entry_bars`, and `episode_planner_gaps._find_gaps` covering
`range(entry.bar, entry.bar + entry.entry_bars)`. A stretto is therefore the one device whose
music cannot be expressed in that unit, and the two horns this finding already records are the
two ways of rounding it:

- **widen the CLAIM** -> the entry owns time it cannot fill -> silence (attempt 2, reverted);
- **widen the WRITE and not the claim** -> the overhang lands in a span someone else is writing,
  which is another entry half the time -> collision.

`domain_plan.py:80` states the first horn (*"a continuation for the leader, not a wider claim"*)
and the revert states the second. Both are right; neither is a fix on its own, because the unit
is wrong.

### Where the answer lives, and why not in this session

Two routes close it, and **both are outside this session's territory** (held elsewhere):

1. **Open the next span at a TIME rather than at a barline** -- `src/episode/episode_planner_gaps`.
   This is the literal reading of the operator's earlier ruling that killed attempt 1: *"the
   number of bars before/after is irrelevant. the solution must be canonical for N-bar episodes."*
   #0502's tiler already landed and renders a directed tail in a window of any size; it is inert
   today precisely because nothing yet opens a window that is not a whole bar.
2. **Render the 2-voice imitative surface as ONE continuous body**, as the N-voice path already
   does -- `piece_checker.check_span_boundary=False`, `src/weave/`. That path renders a complete
   follower today and says so in its own comment. This is the structural answer rather than a
   patch, and it is why the sinfonia has never had this defect.

A third route sits in `src/entry/` and is reachable from here, but it is **not the ruling**: let
the leader play cs1 from its START at `start + span`, filling the claimed bar entirely and
accepting an uncertified vertical (cs1's head under the subject's tail) for `delay`. That
forfeits the exact property the operator chose the companion line for, so it is his call and not
a session's. It is recorded so it is neither re-discovered nor silently built.

### Blast radius, measured -- smaller than this finding states, and it matters for #0496

This finding says "EVERY delayed entry in every genre". That is true of the MECHANISM and not of
the current plans. Over six inventions (C, seeds 1000-1005) and three sinfonias (C, seeds
1000-1002), **not one delayed entry is planned at all** -- every exhibition ledger reads
`[inversion@None bar N]`. Only the duetto plans them, exactly two per piece (a mirror_stretto in
the development pile and the peroration stretto). The invention repro in this finding used
`intricacy: grail`, which is reverted.

So for the **duetto** this is the live defect it is described as. For the **invention**, #0496's
"never once heard to stretto" is not currently reached by #0500 at all: the device is never
scheduled, which is a separate cause upstream of the renderer and belongs with #0496 / #0497.

### State

No code written. `#0502`'s tiler stays landed and inert; the attestation gate stays and keeps
reporting every stretto clipped, which it did in this session's own confirming compose (duetto
C/1000 bar 44: the follower sounds `C4 C5 B4 C5 D5 E5 E5`, seven of eight, and bar 45 beat 1 is
`G3`). `disposition` stays `open`.

### A SECOND fault of the same entry, found by blind Bob in this session's own compose

Bob read duetto C/1000's `.note` in the dark and refused it, naming bar 44 -- the peroration
stretto, the piece's single device:

> They take it in the same octave. On the last sixteenth of beat 3 both voices sound E5, the
> identical note; through the whole of beat 4 the lower voice sits a third *above* the upper. It
> is the only unison in 815 notes and the only crossing in 815 notes... You do not hear a stretto
> there. You hear one hand, briefly fumbling.

He measured the piece's hand gap at a median of nineteen semitones and bar 44's at **two**.

The plan says the same thing: `L2d Entry bar 44 ... octaves={0: 4, 1: 4}`, and bar 29's
mirror_stretto likewise. **For a delayed entry the two voices carry the SAME line**, so a seat
that puts them in one octave makes them identical in pitch wherever the delay brings the same
notes together -- unisons and crossings are then arithmetic, not bad luck. For an undelayed
entry the two voices carry DIFFERENT lines (subject and cs1), so one octave is merely tight.

**The obvious generalisation is refuted, measured over the three duetti's plans**: same-octave
seating is neither peculiar to delayed entries nor universal among them. C/1000 seats both of its
delayed entries at `{0:4, 1:4}`; C/1001 seats its at `{0:4, 1:3}` and `{1:3, 0:5}`, C/1002 at
`{0:5, 1:4}` and `{1:3, 0:4}`. And two UNDELAYED statements share an octave too (C/1002 bars 25
and 37). So this is the seat grid's ranking landing badly on one piece, not a structural rule --
and the reason it can land there at all is that nothing in the grid knows a delayed entry's two
voices are the same line.

**Not fixed here, deliberately.** `entry_planner_build` ranks candidate seats by `check_piece`
over a RENDERED candidate, and that render is still the clipped one this finding is about, so a
seat rule tuned now is tuned under a broken renderer. Reaching for a seat to make a reported
fault go away is a named hard stop (`way_of_working.md`). It belongs with the rest of #0500, and
whoever takes the ruled fix should take this with it: the repair is a complete follower AND a
pitch level at which it can be heard as a second voice.

Bob's own instruction, recorded verbatim so it is not softened: *"throw out the stretto at bar 44
and rebuild it -- not at a shorter delay, not at a longer one, but at a different pitch level, so
the follower is a fourth or a sixth away from the leader and can actually be heard as a second
voice."*

## ROUTE 1 DOES NOT LIVE IN `episode_planner_gaps` (read 2026-09-21, `s/f0439-ep3`)

The section above offers *"open the next span at a TIME rather than at a barline --
`src/episode/episode_planner_gaps`"* as the reachable route. Read from inside that module, it is
not: the gap finder is a CONSUMER of bar-valued plan data, not the place the unit is chosen.

```python
for entry in entries:
    for b in range(entry.bar, entry.bar + entry.entry_bars):
        covered.add(b)
```

`_find_gaps` takes `list[EntrySpec]` and `list[CadenceSpec]` and returns `(start_bar, bars)`
pairs. Every term it reads is an integer bar on the plan -- `EntrySpec.bar`, `EntrySpec.entry_bars`
(`src/common/domain_plan.py`, written by `src/planner/entry_planner_spans`), `CadenceSpec.bar` /
`.bars`. Teaching it a time would mean an entry that states its footprint as a TIME, which is a
change to `EntrySpec` and to the planner that fills it, and then to every consumer that takes a
`(start_bar, bars)` gap back: `EpisodeSpec`'s own start and width, the harmonic windows, the
checker's R016 spans. Nothing in `src/episode/` decides the unit; it only inherits it.

That matches this finding's own root sentence -- *"the 2-voice path allocates territory in whole
bars"* -- and sharpens where the change starts. It does not touch route 2 (`src/weave/`), which is
still the structural answer.

Two further consequences, both already implied by measurements above and worth stating so the
route is not re-attempted piecemeal:

- Even with a time-valued window, the entry must WRITE past its bar, and the write window
  (`entry_renderer`'s `end = start + entry_bars * bar_length`, with the R016 asserts over it) and
  the ruled leader continuation (`_emit_stretto`) are both in `src/entry/`. A gap finder alone
  emits no notes.
- **Half of all delayed entries are followed by another ENTRY**, not an episode (measured above,
  three duetti, three of six). For those the episode planner is not even on the path, so a
  time-valued episode window cannot be the whole fix by construction.

No code written; `disposition` stays `open`.

## LEFT OPEN 2026-09-21 (s/f0435-seam): the ruled fix's two halves straddle a module boundary

Read with the ruling in hand and stopped before writing code, for a reason the sections above
imply but do not state: **the operator's ruled fix cannot be landed from `src/episode/` or
`src/weave/`, and landing only the half that can is exactly attempt 2's silence.**

### Route 1 does not start in `src/episode/`, verified again from inside it

The `s/f0439-ep3` read above is correct and this session re-derived it independently.
`episode_planner_gaps._find_gaps` reads `EntrySpec.bar` and `EntrySpec.entry_bars` and returns
`(start_bar, bars)`; every term is an integer bar on the plan. Nothing in `src/episode/` chooses
the unit. Teaching the gap finder a TIME requires an `EntrySpec` that states its footprint as a
time -- `src/common/domain_plan.py`, written by `src/planner/entry_planner_spans.py` -- and then
every consumer of a `(start_bar, bars)` gap.

### And the WRITE and the CONTINUATION are both in `src/entry/`

The ruling is *"the first voice carries on its companion line while the second finishes its
statement past the barline."* Both of its halves live in one module this session does not hold:

- `entry_renderer.py:59` and `:89` compute `end = start + spec.entry_bars * bar_length` and assert
  R016 over the rendered notes, so a complete follower is a hard failure until that window widens;
- `entry_renderer_treatments._emit_stretto` (`:140`) emits exactly two lines and is where cs1's
  tail would be appended to the leader over `[start + span, start + delay + span)`.

`entry_planner_build._occupied_bars` -- attempt 2's footprint stamp -- no longer exists in the
tree (reverted, as this finding records), and re-adding it alone reproduces the hole the operator
refused by name: *"bar 45 is a complete fail, unacceptable."* The claim and the continuation must
land in one change.

### So the next session's shape, stated once

One session holding `src/entry/` AND `src/planner/entry_planner_build.py` takes the ruled fix
whole: widen the write window to `subject span + delay`, append cs1's tail as the leader's
continuation over the overhang, and stamp the footprint the seat grid ranks against -- with the
overhang's territory taken as a TIME, never a rounded-up bar. The measurement that half of all
delayed entries are followed by another ENTRY (three of six, above) is what forbids the cheaper
"write past the claim" variant, and stands.

### Confirmed still live on current master

duetto G/1005 composes 0 errors and its attestation reports both delayed entries clipped, at the
arithmetic this finding gives:

```
L2a Entry attest: bar 23 mirror_stretto follower v0 2/7 notes -- ... granted 1 bar(s) (1) and owes 1/2 + 1 = 3/2
L2a Entry attest: bar 45 stretto  follower v0 2/7 notes -- ... granted 1 bar(s) (1) and owes 1/2 + 1 = 3/2
```

No code written; `disposition` stays `open`.

## 2026-09-21 BUILT (s/f0500-stretto): the ruled fix, whole -- claim and continuation in one change

The operator's ruling is implemented. The follower sounds its whole statement and the leader
carries cs1's tail under it. Measured on `duetto G/1005`, the piece this finding's arithmetic
was taken from: **the follower goes 2/7 notes to 7/7 at BOTH delayed entries** (bar 23
`mirror_stretto`, bar 45 `stretto`), the leader goes 7 notes to 8, and **all four L2a entry
attest warnings are gone**. 0 errors before and after.

### The one idea: ownership stays in bars, ENTRY moves to time

Every previous attempt foundered on the same choice -- widen the claim (and leave a bar
partly silent, which the operator refused by name) or write past it (and collide with whatever
owns the next bar). Both horns assume the entry's territory and its sounding time are the same
quantity. They are not, and separating them costs one field each side:

- **`EntrySpec.overhang`** -- how far past its claimed bars a delayed entry SOUNDS. The claim
  `entry_bars` is untouched, so the plan's integer partition still tiles exactly and
  `plan_invariants_checks.assert_coverage`, `harmonic_planner._bar_owners`, `DPSpan.bars`,
  the development placer and every annotation/mix/tracer consumer are unchanged.
- **`EpisodeSpec.start_offset`** -- how far INTO its first bar an episode is entered. It still
  owns its bars and still ends on the barline; it simply opens late by exactly the overhang.

Both default to zero, so **every entry of every genre off the delayed path is byte-identical**.
Verified, not assumed: `invention C/1000` and `prelude C/1000` compose byte-for-byte identical
to master, and of `duetto G/1005`'s 49 bars **45 are byte-identical** -- the four that move are
24, 25, 46 and 47, the bars following the two delayed entries, and nothing else in the piece.

### WHICH slice of the companion line, and why it is not a choice

`counterpoint.stretto_tail.cs1_tail`. The pair `(subject, cs1)` is certified as double
counterpoint note-against-note, so at subject offset `t` the line proved legal against
`subject[t]` is `cs1[t]`. Over the overhang the follower is sounding the subject's LAST `delay`
of span -- offsets `[span - delay, span)` -- so the leader must sound cs1 over the same
offsets. **The vertical heard over the overhang is therefore one the pair already certified,
not a new one**, which is what makes this cheap and safe and why the ruling names the companion
line rather than a fresh solve. A note straddling the cut enters with its head truncated, so
the slice covers the overhang exactly: no gap for `output.rest_fill` to print as a rest, no
overlap for its same-voice cover assertion to reject.

The concatenation is made ONCE conceptually and read in two places that must agree:
`entry_planner_lines._line_for_voice` extends the LEAD's line so the existing octave machinery
seats the continuation off the same anchor and the same certified pitch levels -- the join
needs no seat of its own -- and `lead_line_with_continuation` makes the same join for the
renderer. `_emit_line`'s own length assertion is what proves they agree (A007).

### Where the overhang is NOT granted, and why that is not a degrade

`entry_planner_sequence.grant_overhangs` withdraws the overhang where the next bar belongs to
another entry or to a cadence approach. Only an EPISODE can be entered late: it is planned into
the gaps after the entries are seated. An entry and a cadence are placed on the bar grid
*before* any episode exists, and giving either a late start would move the stamp the whole plan
is built around.

This is not L021/L030 degrade-and-continue: nothing is substituted and nothing is solved
differently -- the entry is planned with the territory it actually has, and `entry_attest` still
reports the shortfall, which is the instrument this finding is measured by. **The residue is
real and is this finding's known remainder**: the measurement above (three of six delayed
entries are followed by another entry) says roughly half the population. Closing it means
giving an ENTRY a `start_offset` too, symmetric with the episode's, and that cascades -- a
shifted entry overhangs further in its turn. That is design work and it is NOT attempted here.

### Corrected in the building, so it is not re-derived

An early draft asserted the overhang below one bar, reasoning that `delay` is a within-bar
imitation offset. **It is not**: the octave canon imitates at a delay of a whole bar, and
`tests/formal_planner_test.py::check_irreducible_stretto_parallel_redelays_or_surfaces` caught
it with delay 1 against a two-bar subject. The bound is gone and
`tests/stretto_continuation_test.py` pins the lesson.

### Consequences accepted

A 2-bar gap that loses half a bar to an overhang holds one repetition instead of two --
`duetto G/1005`'s bar-24 episode does exactly that, and its note count falls accordingly (735
to 732 over the piece). The episode is shorter because the entry is longer, which is the trade
the ruling asks for. `checker.entry_attest` now grants `entry_bars * bar_length + overhang`.

## 2026-09-21 BOB READ: the target is CONFIRMED fixed by ear, and the refusal is fault-scoped elsewhere

Blind, isolated, notes only, on the built piece (`duetto G/1005`, 732 notes, 0 errors). He was
asked nothing about strettos and told nothing about what changed.

### He heard the stretto, unprompted, and called it the best thing in the piece

> *"At bar 45 the bass states the tune and the top voice, having got out of the way for two
> beats, comes back on EXACTLY THE NOTE IT LEFT ON and states the same tune two beats behind.
> That is a real piece of craft and it is the best thing in the file."*

and in his list of what is genuinely sound: *"A stretto at the octave at bars 45-46, two beats
apart, cleanly made."* Asked separately to name every place a voice stops part-way through a
statement it had begun, he named **bars 14 and 34** -- and neither delayed entry. **The fault
this finding exists for is absent from his reading.** Before the change the same piece drew
*"the top voice vanishes"* with no stretto perceived at all, because two notes of seven cannot
sound like an imitation.

### His refusal names bar 43, which this change does not touch

> *"Bar 43: the lead voice drops a bare descending ninth (B4 -> A3) in the middle of a running
> figure, with no rest and nothing covering the join."*

Measured against master at the same seed: bar 43's leap is **-14 semitones on BOTH**, note for
note. It is an episode-internal octave transfer in a duetto, pre-existing, and it belongs to
**#0414** (`duetto-c1018-bob-broken-seams-and-clashes`), which is open. Under the 2026-09-21
fault-scoping rule that is a PASS for this finding.

### One measured FOLLOW-ON, and it is this change's doing

Honesty about the cost, because the number moved the wrong way. Over bars 22-26 the lead's
vault out of the low register goes **+14 -> +17 semitones**, and moves from bar 23->24 to inside
bar 25:

| | master | branch |
|---|---|---|
| bar 22->23 (into the entry) | -19 | -19 (unchanged) |
| the vault back up | **+14** (bar 23 beat 4 -> bar 24 beat 1) | **+17** (bar 25 beat 1.5 -> beat 2) |

The cause is not a new decision: the follower is SEATED low (octaves `{1: 2, 0: 3}`), and before
this change only two of its notes sounded there, so the low seat was barely heard and the return
was shorter. Completing the statement makes the seat audible for a full bar, and the return from
it is correspondingly wider. Bob heard exactly this and read the cause correctly -- *"the PURPOSE
is sound, it clears the field for the bass's B-minor entry, but the execution is a register
dump"* -- and he ranked bars 23-25 **7th**, where the same passage was **4th** on the previous
read of this piece.

**The seat is NOT touched here.** Moving it to make a reported fault go away is the named hard
stop, and it is already this finding's and #0435's shared residue: the entry-preceded plunge
class. What this change does is make the seat's cost audible instead of hiding it behind a
truncation, which is the honest state to leave it in.

### Residue, measured rather than estimated

`grant_overhangs` withdraws the overhang where the next bar belongs to another entry or a
cadence. The finding's earlier estimate -- three of six delayed entries followed by another
entry -- suggested that would be common. Measured over `duetto G/1000-1003` plus `G/1005`:
**0 withdrawals in 5 pieces**.

> **CORRECTED 2026-09-22, and the original figure was WRONG.** Re-measured over eight duetti
> (`G/1000-1003`, `G/1005-1008`): **7 denials across 8 pieces**, in six of them --
> 1000/1001/1002/1006/1007 one each, 1008 two, and only 1003 and 1005 clean. The residue is
> common, not rare.
>
> It was wrong for TWO reasons and both are worth keeping. First, the count was taken by
> grepping a log line inside `grant_overhangs`, and a grep for a log is not a measurement of a
> decision -- the decision is now observable instead as the L2a entry attest, which fires
> exactly when an overhang is denied. Second, the rule itself got BROADER when `84b38847` moved
> the decision into the seat search: `grant_overhangs` tested only other entries' START bars,
> while `claimed_bars` tests every development cause, the exposition's entries, the recap slot
> AND the cadences. So the original number was both mis-measured and measured against a weaker
> rule than the one that now runs.
>
> **The conclusion it supported is therefore reversed.** `duetto G/1005`, the piece this finding
> is measured on, is one of the two clean ones -- which is why both its delayed entries got
> their full overhang and why the fix reads as complete there. Across the genre it is not.
> `EntrySpec.start_offset`, the symmetric field that would close this, is worth more than this
> finding's own text claims.
>
> **Measured further, and it changes what this closure means.** In all six pieces with a denial
> the follower is STILL CUT -- 7/8, 7/10, **2/7**, 5/6, 5/8, and 5/7 with 4/7. `G/1002` loses five
> notes of seven, the exact severity of this finding's own original repro. The ruled fix is
> implemented and correct; the defect it is named for survives wherever the schedule leaves no
> room, which is three quarters of the genre.
>
> **The live half now lives in `workflow/todo.md`** ("A delayed entry is SCHEDULED with no room"),
> because a Resolution is a record and not a work item. It is a PLANNER problem, not a renderer or
> seat one: the overhang is denied correctly, and granting it anyway is the D008 regression
> repaired at `84b38847`.
>
> **And this finding's ear evidence does not generalise.** `duetto G/1005` is one of the two clean
> pieces in eight, so the blind read that released this fix was taken on the least representative
> piece available. It covers the case where the overhang is granted and says nothing about the six
> where it is not.


## Resolution -- implemented: the operator's ruling is built, and Bob hears the device

Closed `implemented` at `s/f0500-stretto` (`791a48f7` the build, `6fbbd952` the ear). The
ruling of 2026-09-21 -- *"the first voice carries on its companion line while the second
finishes its statement past the barline"* -- is in the tree, whole, claim and continuation in
one change as this finding required.

**The defect is gone on its own terms.** A delayed entry's follower goes **2/7 notes to 7/7**
at both delayed entries of `duetto G/1005`, the piece this finding's arithmetic was taken from;
its leader carries cs1's tail under it; and **all four L2a entry-attest warnings** -- the
instrument this finding is measured by -- are silent. 0 errors before and after.

**The ear confirms it, blind.** Told nothing about strettos, Bob named the bar-45 stretto
*"a real piece of craft and the best thing in the file"* and listed it among what is genuinely
sound; asked to name every place a voice stops part-way through a statement it had begun, he
named two bars and **neither delayed entry**. His refusal names bar 43, whose -14 semitone drop
is byte-identical on master, is an episode-internal transfer, and belongs to **#0414**.

**What closes with it and what does not.** The design separates an entry's OWNERSHIP (bars,
untouched) from its ENTRY (time): `EntrySpec.overhang` and `EpisodeSpec.start_offset`, both
defaulting to zero, so every genre off the delayed path is byte-identical -- verified, with
`invention C/1000` and `prelude C/1000` composing identical to master.

Two things are deliberately NOT closed by this and are recorded so they are not lost:

1. **The residue**: `grant_overhangs` withdraws the overhang where the next bar belongs to
   another entry or a cadence, because only an episode can be entered late. Measured over five
   pieces, **0 withdrawals** -- far rarer than this finding's own three-of-six estimate.
   Closing it means a symmetric `EntrySpec.start_offset`, which cascades.
2. **The follow-on this change caused**, stated plainly: the lead's vault out of the low
   register over bars 22-26 widens **+14 -> +17 semitones**, because a follower that completes
   makes its low SEAT audible for a full bar instead of half of one. The seat is not touched --
   that is the named hard stop -- and it is #0435's open entry-preceded plunge residue. This
   change did not create that seat; it stopped hiding it behind a truncation.

`#0496` was blocked on this finding and is released by it.

## 2026-09-21 FOLLOW-UP: the grant had to move to the SEAT, not sit after it (D008 on master)

Landed hours after the closure above, and it is the closure's own defect. `grant_overhangs` was a
pass over the FINISHED entry list. The seat search is not after that pass -- it is
`entry_planner_build._search_anchor_grid`, which RENDERS each candidate and judges it with
`check_piece(notes=context + notes)`, where `context` is the adjoining stamps' own notes. So every
candidate was rendered with its full overhang, including candidates whose neighbour is another
stamp, and where that happened the candidate's continuation overlapped the neighbour note-on-note.

**It reached master and turned `tests/compose_brief_output_test.py` red** -- 2 of 4, both dying on
`theory.voice_line`'s D008 assertion before their own fixture refusal:

```
voice 0 has co-onset notes of unequal duration at onset 465/16 -- that is a partial
overlap, not a chord ... fix the renderer (D008)
```

The colliding pair, read out of the assertion: `('465/16', '1/4', 62)` against
`('465/16', '1/16', 65)`. Two notes, one voice, one onset, different lengths -- a quarter and a
semiquaver, which is a continuation laid over a stamp that was already there.

**The repair is one decision moved, not a new mechanism.** `_build_entry` now takes
`claimed_bars` -- every bar another stamp will own -- and each candidate's `overhang` is granted
or zeroed inside the delay x lead-drop x CS-anchor loop. The candidate is therefore judged in
exactly the shape it will be planned in. `grant_overhangs` is DELETED: holding the same rule in
two places, one of which ran too late, is the defect and not a safety net.

Both call sites can supply the set, which is why this works at all -- **every stamp's bar is known
before the first entry is built**: `development.causes` holds every development bar, `entries` the
exposition's, `_recap_bar` the peroration's, and `cadence_bars` the closes. The peroration, built
last, takes `taken | cadence_bars`.

**The piece is unchanged.** `duetto G/1005` recomposes byte-identical (`e86b2e5a`) to the file Bob
read, so the blind-read verdict above stands unaltered: follower 7/7 at bars 23 and 45, leader 8,
0 errors, no attest warnings.

**Why the original gate missed it.** The #0500 targeted band was `entry or episode or stretto or
attest or duetto or plan_invariant` and it was green at 520 passed. `compose_brief_output_test.py`
matches none of those words -- it is named for its OUTPUT, not its subject, and its subject is a
compose that refuses. The lesson is not "run the full suite" (the operator has ruled against that):
it is that a change to the PLANNER is not covered by a band selected from the planner's own
vocabulary, because the tests that exercise a whole compose are named for what they assert about.
