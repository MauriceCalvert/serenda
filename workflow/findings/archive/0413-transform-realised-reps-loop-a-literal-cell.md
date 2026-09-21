---
id: 413
slug: transform-realised-reps-loop-a-literal-cell
severity: medium
disposition: implemented
scope: episode.render_repetition_solve._run_transform_loop, episode.render_repetition._render_repetition, episode.episode_planner_build._build_transform_schedule
rules: [D019, E010, D003]
blocked_by: []
---

# Consecutive transform-realised episode reps loop one literal cell, and nothing on that path can see it

Filed 2026-09-16 from the #0377 Step 4 confirming compose. #0377 (c) made duetto C/1002 composable.
Its first full surface carries one checker ERROR, in an episode the #0377 rule never touches.

## Problem

`duetto` C/1002 (`prize_C_91_18`), the episode at bars 25-26 (`Am -> Am`, transposition 0,
`fortspinnung` skeleton). The checker reports:

```
bar 25: [error] literal_repeat -- soprano: voice 0 loops a 3-event cell 5x across bars 25-26
```

The soprano plays C5 D5 E5 (1/16, 1/16, 1/8) at bar 25 beats 3 and 4, and at bar 26 beats 1, 2 and
3. The trace names the path for each rep: reps 2 to 6 were realised by the transform loop
(`diminish_two/diminish_two`, then `diminish_one/diminish_one`, alternating, each `(scheduled)`).
Reps 1 and 7 were realised by the compound carrier.

## Mechanism, read from source (not yet measured beyond this piece)

1. **The certified carriers guard the loop; the transform loop does not.** `_render_repetition`
   hands `prior_notes` (every rep realised so far, design S18b) to `_certified_exchange_output` and
   `_certified_arpeggio_output`. Those two paths judge each candidate against it, so they never seat
   a cross-rep `literal_repeat`. `_run_transform_loop` gets no `prior_notes`. A rep realised there
   cannot see the loop it closes.
2. **The scheduled transforms do nothing to this fragment.** The skeleton is subject notes 4-7,
   all sixteenths (pl -2, -1, 0, 1). Reps 1-6 use three of those notes. Every diminish in
   `rhythm_transforms.yaml` has `min_input_duration` 1/8 or 1/4, so it subdivides nothing here.
   `diminish_two` and `diminish_one` then give the same grid: an all-knot fragment with its tail
   extended to the rep's length. The schedule alternates two names, not two rhythms. This is
   #0377's short-note blind spot again, from the variation side.
3. **With every position a knot and transposition 0, the leader line is fixed.** The solve has
   nothing to choose, so each such rep is identical. The planned harmony moves under it (i, VII, i,
   III), and the checker also warns `chord_not_stated` at bar 25 beat 3 and bar 26.

## Why it is not #0377's rule

The fragment has no two adjacent equal pitch levels, so `solver_pinning` marks no position and the
exemption cannot fire in any solve of this episode. The episode's seams come from the entry stamp
at bar 24 (`driver_pipeline._render_episodes`: stamps render before any episode). On master
(`d90cf185`) the piece refused at bar 7, so this episode was never rendered, not rendered
differently.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key C --seed 1002 --out output\f0413 --no-annotate --no-pdf --mechanical
```

## Not measured

- How many composing pieces carry a transform-realised `literal_repeat`. On master, before #0377,
  it could only show in pieces that already composed.
- Whether the loop needs all three conditions (carriers declining, no-op transforms, an all-knot
  fragment at transposition 0), or fewer.

## Fix directions (not designed; each changes notes)

- (a) Give the transform loop the same accumulating-context gate the carriers use. A rep that
  would close a literal loop then declines, and the refusal count rises unless something else can
  realise it.
- (b) Stop the schedule naming a transform that subdivides nothing in this fragment, so the
  scheduled pair actually varies the rhythm.
- (c) Planner: do not fragment an all-short-note zone into repeated identical reps at
  transposition 0.


## The repro no longer fires; the ASYMMETRY does (2026-09-20 drain)

`duetto C/1002` composes clean on master `4942bf69`: 49 bars, **0 errors**, 1 warning. The
`literal_repeat` this finding was filed on is gone, and so is the `chord_not_stated` pair beside it.
The piece is not the one the finding measured -- today's geometry has moved under it (#0481, #0490,
W1/W2, #0505), the same expiry #0472 and #0426 both record for their own repros.

**The mechanism is untouched, and was re-read on the tip rather than assumed.**
`render_repetition_solve._run_transform_loop` still takes no `prior_notes`: its parameters are
`ctx, r, frame, sl, boundary, figure_history, tracer, declines`. The certified paths still do take
it -- `render_certified_arpeggio` computes `base_cross_rep = cross_rep_fault_count(notes=prior_notes,
...)` and passes it down its gate, and `render_certified_chord` builds `context = prior_notes + cand`.
So a rep realised by the transform loop still cannot see the loop it closes, and a rep realised by a
carrier still can. Point 1 of the mechanism above stands verbatim.

**What is therefore still owed, and what is NOT.** The finding's own "Not measured" is now the whole
of it: how many composing pieces carry a transform-realised `literal_repeat`. Until that number
exists, choosing between its three fix directions is a guess -- (a) the accumulating-context gate
raises the refusal rate by an unknown amount, and the duetto is the genre that already refuses 8 of
40 (#0505). Whoever takes this should sweep for the fault first and work from a repro found on the
tip, not from bars 25-26 of C/1002.

## Resolution (2026-09-21, `s/f0413-ep2`)

**Implemented as fix direction (b). Directions (a) and (c) were both worked through and are
REFUTED -- (c) by a sweep, with the numbers below, so neither is re-proposed. The sweep this
finding asked for was done before any code was written.**

### The sweep

The live repro on the tip is not the filed one. `duetto C/1002` still composes clean.
**`invention E/1126` bars 38-39 looped the same five-note cell four times** -- twenty identical
E4s -- which the checker spares only because `repetition_scan._cell_qualifies` exempts a cell
with fewer than two distinct pitches (the pedal exemption), so the fault class is wider than
`literal_repeat` reports. Blind Bob, given nothing but the notes, named it unprompted:
*"twenty strikes of the same note ... the music switches itself off and idles."* A second live
case appeared later in the session on `invention C/1000` (a 7-event cell, three copies, a real
`literal_repeat` ERROR).

### Root, confirmed on the tip

Point 2 of the filed mechanism is the whole of it, in one sentence: **the variety ledger
records the transform's NAME, and what a listener hears is the transform's realised GRID.**
Every diminish in `data/episode/rhythm_transforms.yaml` declines to subdivide a note already
shorter than its `min_input_duration` (1/8 or 1/4), so on an all-sixteenth fragment EVERY
diminish is the identity. `_build_transform_schedule` then spelled `original, diminish_one,
diminish_two, diminish_aggressive` across four bars that were one rhythm; at transposition 0
with every position pinned as a knot, that is four note-for-note identical statements.

### (b), built

- **`statement_rhythm`** (`episode_planner_schedule.py`): what one repetition of *n* skeleton
  notes under a transform actually sounds as -- the realised grid at onsets from zero.
- **`_fresh_transform`** (`episode_planner_build.py`): asks `select_transform` again while the
  transform it returns would re-spin a rhythm this round has already spun. Skipping is by name
  because that is the only handle `select_transform` takes; what it is skipped FOR is the
  rhythm.
- **`_build_transform_schedule`'s round** now ends when the admissible set is exhausted by NAME
  *or* by RHYTHM. Where some transform can act on the fragment, consecutive statements now
  differ audibly; where none can, the schedule is produced as before, because the schedule is
  not the lever there.

### (c) REFUTED by sweep -- do not re-propose without first giving the run-on somewhere to aim

(c) was built: where the transposition interval is zero and no admissible transform changes the
fragment's rhythm, every statement is identical by arithmetic, so cap the run at two and let
#0499's run-on take back the room.

**It does not remove the loop. It MOVES it.** The run-on is directed at the last statement's own
anchor (`target_pitch_level=(0, 0)`), so over a bar or more it has nowhere to go: its figure
selection fills with `turn_static` / `trill_static` and it oscillates a three-note cell instead.
Measured on the duetto in C with the cap in and out, everything else identical:

| seed | cap OFF | cap ON |
|---|---|---|
| 1002 | 0 errors | **3 errors** (`literal_repeat` bars 29 and 34-35, both voices) |
| 1003 | 0 errors | **2 errors** |
| 1004 | 0 errors | **2 errors** |

The cap is not in the tree. What IS in the tree is its narrow, principled cousin, which belongs
to #0465 and not here: a dominant-PREPARATION episode plans at most two statements, because
there the run-on is not the directed pair tail at all -- it is the held pedal with a solo figure
line over it, which is what Bach's upper hand does over a pedal.

### (a) REFUTED on inspection, and the reason is structural

The accumulating-context gate the certified carriers use cannot work on this path as filed. The
transform loop's leader is a SOLO solve against fully pinned knots (`_build_knots` pins every
skeleton position; at transposition 0 the line is determined), so it has no candidate set to
choose differently from. "Declining" would refuse the repetition, not vary it -- raising the
refusal rate on the genre that already refuses most, to buy nothing.

**The finding's "Not measured" is now measured, and what it measured is that a loop under an
unvaryable fragment is a MATERIAL fact, not a schedule fact.** The schedule can only stop
claiming variety it does not have, which is (b).

### Confirming composes

`duetto C/1002` (the filed repro): 49 bars, **0 errors**, 3 warnings.
`invention E/1126`: 41 bars, **0 errors**. `invention C/1000`: 37 bars, **0 errors**.
