---
id: 505
slug: duetto-refuses-two-fifths-of-its-seeds-at-the-far-point-pile
severity: high
disposition: implemented
scope: planner (the far-point pile's block sizing), episode.render_seams._span_is_dominant_prep
rules: [L030]
blocked_by: []
---

# The duetto refuses 16 of 40 seeds, and the biggest class is the far-point pile against its block

## Problem

A 160-piece sweep on 2026-09-20 (invention, duetto, sinfonia, canon x C, G, Am, Dm x seeds
1000-1009) produced 142 pieces. **Every one of the 18 refusals is a duetto or a sinfonia, and 16 of
them are the duetto** -- two fifths of the genre's seeds. The invention and the canon refused none.

Three distinct classes, two of them unfiled:

| class | duetto seeds | filed |
|---|---|---|
| the far-point pile does not fit its block | **10** | **no -- this finding** |
| episode fill UNDERFILLS its gap | 4 | #0499 |
| a message-less `assert start < end` | 2 | **no -- this finding, S2** |

(The two sinfonia refusals were a defect in #0481's own seat clamp, fixed the same day, and are not
part of this.)

Every refusal is CORRECT in the L030 sense -- none degrades, each names what it will not do -- so
the defect is upstream of the assert in all three.

## S1. The far-point pile against its block (10 seeds)

```
AssertionError: the far-point pile owes 3 entries of 1 bars and the block at bar 34 is 4 bars:
a pile fills 3 bars exactly and must still leave a 2-bar episode after it. Lengthen the body or
widen the far-point key area -- never a trimmed pile, which would drop a certified combination
the exhibition owes
```

The message states the arithmetic and the two legitimate cures, and refuses the illegitimate one.
Observed shapes: 3 entries into a 4-bar block, 4 entries into 4 bars, 4 entries into 5 bars. The
constraint is `pile_bars + 2 <= block_bars`, and the planner sizes the block without honouring it.

**The cure the message names is a PLANNER decision, not a renderer patch**: either the body is
lengthened or the far-point key area is widened, and which of those the duetto should do is the
question the session must answer. A third possibility the message does not raise is that the pile
should own fewer entries where the block is short -- but the message explicitly forbids TRIMMING the
pile, because that drops a certified combination the exhibition owes, so any such route needs its
own justification.

### Repro

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key Am --seed 1004 --no-pdf --mechanical --out <dir>
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key Am --seed 1005 --no-pdf --mechanical --out <dir>
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key G  --seed 1005 --no-pdf --mechanical --out <dir>
```

Full list of the 10: Am/1004, Am/1005, Am/1009, C/1005, C/1007, Dm/1004, Dm/1005, Dm/1009, G/1005,
G/1007.

## S2. A message-less assert in the seam reader (2 seeds)

`duetto Am/1006` and `duetto G/1001` abort on

```
File "src\episode\render_seams.py", line 178, in _span_is_dominant_prep
    assert start < end
AssertionError
```

A bare `assert` with no message, so the refusal says nothing about what produced an empty or
inverted span, and the operator gets `FAILED: AssertionError` on the dashboard. That is a defect in
its own right (CLAUDE.md Coding: *"on any doubt, throw, and make the message make the fix
obvious"*). Two things are owed: a message naming the span, the episode and where the bad bounds
came from; and the upstream fix for whatever hands `_span_is_dominant_prep` a span whose start is
not before its end.

### Repro

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key Am --seed 1006 --no-pdf --mechanical --out <dir>
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key G  --seed 1001 --no-pdf --mechanical --out <dir>
```

## Coverage and rate

40 duetto seeds swept, 24 produced, **16 refused (40%)**. Measured on `master` at the #0481 fix; the
filter that fix adds is a **no-op for every one of these seeds** (checked directly: the drawn final
is the same BWV and the same bar count with and without it), so none of them is caused by it.

The same sweep refused 0 of 40 invention, 0 of 40 canon, and 0 of 40 sinfonia seeds after the #0481
clamp fix.

## Why its own session

The rate is the point: the duetto is the genre where two fifths of seeds do not compose at all, and
S1 is a length/key-area planning decision the message's own wording says must be made in the
planner. S2 is small but separate, in the episode seam reader rather than the planner. Both are
outside whatever change surfaces them; this finding exists so the next sweep does not re-derive the
rate from scratch, as this one had to.


## Resolution (2026-09-20)

**S1 is fixed and its class is gone; S2 got the message it was owed, and its upstream cause turned
out to be #0499's, measured and written there.** The duetto's 40-seed sweep: **16 refusals -> 8**,
and every one of the 24 seeds that composed before composes to the same bars, notes, errors and
warnings (six further pieces across invention, sinfonia and canon at C/1000 and C/1002 are
byte-identical `.note` files).

| class | master | after |
|---|---|---|
| produced | 24 | **32** |
| S1 the far-point pile does not fit its block | 10 | **0** |
| S2 a message-less `assert start < end` | 2 | 0 (now a named refusal) |
| the overrun the message names (#0499's root) | -- | 4 |
| #0499 episode fill UNDERFILLS its gap | 4 | 4 |

### S1: the ledger's floor conditions the walk; the corpus surplus fits the block

The measurement that decided it: over all ten refusing seeds the ledger owed **two** entries --
`pile_floor() == 2` every time -- while `draw_pile_size` drew three or four. The refusal was
almost never about a combination the exhibition owes; it was the corpus's flavour draw refusing to
fit a block nobody had sized for it.

So the two bounds were separated, because they do not have the same authority:

* **The floor is owed, so the WALK is drawn until a block can seat it.** `development_walk.
  pile_seats` is a fourth condition on the conditioned draw, beside the ground block, the exchange
  panels and the per-block minimum -- a property of the draw, tested before it is accepted, which
  is what the other three already were. Nothing tested the pile before: the walk was accepted and
  the pile then discovered whether the block that happened to land on the far point could hold it.
  On a five-key journey that block is routinely three or four bars.
* **The surplus above the floor is flavour, so it takes the room it is given.** `draw_pile_size`
  gains a `ceiling` beside its `floor` and returns `max(floor, min(drawn, ceiling))`. This drops no
  certified combination -- the only thing `_assert_fits` forbids trimming -- and that assert's
  message now says so, since by the time it can fire every entry left IS one the exhibition owes.

`_pile_size` moved from `development_placer` to `development_cells` as `pile_size_for`, beside
`pile_entries_for` and `draw_pile_size`: the three pile decisions are now one module's, and the
placer stays under its M008 cap.

Am/1009 and Dm/1009 are the seeds that show both halves: their far-point block was three bars and
could not seat even the floor, so no clamp could help; the fourth condition rejected five walks and
the sixth opened the far point on a nine-bar ground block.

### S2: the message is delivered, the upstream fix is #0499's

`render_repetition_frame._build_rep_frame` now asserts that a rep OPENS inside its episode, naming
the rep, the episode's bounds, the statement span, and both schedules -- the twin of
`_render_repetition`'s UNDERFILL assert, and in the module that builds the window rather than two
calls down in `_span_is_dominant_prep` (whose own bare assert also got a message). The operator gets
a refusal that states its arithmetic instead of `FAILED: AssertionError`.

The upstream cause is NOT in this scope, and the session proved that the hard way. The planner
counts statements by the raw span while the renderer advances by what each rep's PATH realised --
the certified exchange and arpeggio by one span whatever the transform, the generic path by two
under an augment. Solving the count against the planner's own forecast was implemented, swept, and
**reverted**: it takes the 40-seed duetto sweep to 12 produced / 28 refused, because the forecast
drops statements the renderer would have fitted. That measurement, the path table and the two
candidate designs are now in **#0499**, which owns the disagreement. Both of this finding's
remaining refusal classes are that one root.

### What this does NOT fix

Blind Bob on `duetto Am/1009` -- one of the eight pieces that exists only because of this change,
0 errors, 1 warning -- refuses it, and for a reason this finding does not own:

> The subject does not move, and everything the piece knows how to do depends on it moving. Five
> of its seven attacks are repeated notes ... when the two stretti finally fire -- bar 30 by
> inversion, bar 45 at the octave, the best craft in the piece -- the overlapping entries produce
> a held tenth instead of audible imitation.

He credits the craft (octave inversion at bar 24, a real tonal scheme, both stretti correctly
executed) and refuses the material. That is #0497's moving-tail screen and #0503's single-triad
trap, reached independently on a third subject (`prize_Am_23_29`). **This finding removes a
refusal; it does not make the duetto worth hearing.**
