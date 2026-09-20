---
id: 505
slug: duetto-refuses-two-fifths-of-its-seeds-at-the-far-point-pile
severity: high
disposition: open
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
