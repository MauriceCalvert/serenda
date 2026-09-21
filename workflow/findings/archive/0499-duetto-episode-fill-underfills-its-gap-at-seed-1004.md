---
id: 499
slug: duetto-episode-fill-underfills-its-gap-at-seed-1004
severity: medium
disposition: implemented
scope: episode_planner_build._fill_schedule
rules: [L021]
blocked_by: []
---

# The duetto's episode planner leaves a short last statement, and the renderer refuses to pad it

## Problem

Composing the duetto over five seeds surfaced a hard refusal the engine raises against its own plan:

```
AssertionError: episode fill UNDERFILLS its gap: the last statement at 23 spans 3/4 but the episode
ends at 24. The renderer would pad the remainder with dead filler (the old grid-stretch noodling).
Fix the PLANNER, not the renderer: episode_planner_build._fill_schedule must leave any remainder to
the directed free tail, never a short last statement.
```

The assertion is correct and is doing its job (L021: refuse rather than pad). The defect is upstream,
where the message says it is: `_fill_schedule` placed a 3/4 statement into a gap that ends a quarter
later, leaving a remainder it neither absorbed nor handed to the free tail.

**PRE-EXISTING, not caused by the #0497 draw repair.** The repro below pins the subject that the
draw selected on master (`prize_C_17_27` at seed 1004), so it reproduces on master's own behaviour.
It is recorded here because the #0497 session surfaced it and it has no finding.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key C --seed 1004 --subject prize_C_17_27 --out output\f0499
```

## Context: the duetto's seed yield

Five seeds, C major, composed on master's own draws (each pinned to the row master's `subjects:`-span
draw selects):

| seed | subject | result |
|---|---|---|
| 1000 | `prize_C_21_20` | 48 bars, 0 errors, 2 warnings |
| 1001 | `prize_C_57_21` | 51 bars, 0 errors, 6 warnings |
| 1002 | `prize_C_67_23` | 49 bars, 0 errors, 1 warning |
| 1003 | `prize_C_29_26` | 48 bars, 0 errors, 3 warnings |
| 1004 | `prize_C_17_27` | **FAILED** (this finding) |

The neighbouring failure mode -- `episode voice crossing survived the by-construction gates` -- is
#0472's class and is not re-filed here.

## Root, measured (2026-09-20, from the #0505 session)

**The planner and the renderer measure a statement in different units, and only the renderer is
right.**

`episode_planner_build._fill_schedule` counts statements by the RAW span:
`n_reps = int(available / statement_span)`. `episode_planner_schedule._compute_total_planned` then
costs the schedule, charging **two spans for any transform whose name starts with `augment`** (both
`augment` and `augment_head` carry `type: augment` in `data/episode/rhythm_transforms.yaml`, so the
name test and the type test agree). That total decides one thing only: `drift_capped`, and through
it `target_pitch_level=(0, 0) if drift_capped else None` -- whether there is a directed free tail at
all.

The RENDERER advances the cumulative offset by what each rep's PATH actually realised:

| path | file | advance |
|---|---|---|
| generic (transform back-off loop) | `render_repetition_store._finalise_repetition` | `statement_span * 2` when `leader_transform.type == "augment"`, else `statement_span` |
| certified exchange | `render_certified_exchange.py:255` | `ctx.statement_span` -- **always** |
| certified arpeggio | `render_certified_arpeggio.py:266` | `ctx.statement_span` -- **always** |

The certified paths seat a certified pair rather than the transformed skeleton, so they do not
augment anything and one span is the honest advance. But the plan has already charged two. **A
duetto is exactly the genre that takes them**: `exchange_interval is not None` makes the certified
exchange the first path tried on every non-prep rep, and it declines per rep, so a single episode
mixes both rulers.

Both directions of the disagreement are observed in one piece, `duetto Am/1006`, episode bars 3-5
(`available = 2`, `statement_span = 1/2`, transforms `[original, augment, augment_head, augment]`):

- the plan charges `1/2 + 1 + 1 + 1 = 3 1/2` into a 2-bar gap -- it already knew four statements do
  not fit, and planned four anyway, because `n_reps` never consults the transforms;
- the realisation advanced `1/2` (generic, original), `1` (generic, augment), `1/2` (**certified**,
  augment_head), putting rep 3 at exactly the episode's end with no span to open in. That is #0505's
  S2 crash -- now a message, `render_repetition_frame._build_rep_frame`.

Where the realisation instead comes up SHORT of a plan that said it covered the gap, the UNDERFILL
assert fires. Same root, other sign.

### The obvious planner-side repair is REFUTED (tried and reverted, same session)

Solving the statement count against `_compute_total_planned` -- descend from the naive count until
the last statement opens inside the gap, rebuilding both schedules per candidate -- was implemented
and swept. It uses the forecast as its ruler, so it drops statements the renderer would have fitted:
**the 40-seed duetto sweep went from 24 produced / 16 refused to 12 produced / 28 refused**, every
new refusal an UNDERFILL. The code is not in the tree; this is the measurement it bought.

**So the fill is not forecastable.** Which path realises a rep is a render-time decision (a
certified path declines on its own seat and gate tests), and the span follows the path. Any fix that
keeps the count fixed at plan time is guessing. The two candidate designs, neither cheap:

1. **The tail always exists.** Drop `target_pitch_level`'s dependence on the forecast so a directed
   free tail can absorb whatever the realisation leaves. This changes the surface of episodes in
   every genre that currently ends on a forced-full last statement -- ear-gated, operator's call.
2. **The renderer owns the count.** Stop opening statements when the gap is full and let the plan's
   surplus go unrendered. Cheaper, but `spec.repetition_count` then disagrees with the realisation,
   and the exchange placement (`exchange_at`), the trace and the attestation all read it.

Either way this is a design session with an audition at the end of it, which is why #0505 fixed its
own two classes and left this one here.

## Operator ruling 2026-09-21

**THE MIDDLE SECTION ALWAYS ENDS WITH A FREE RUN-ON** that soaks up whatever the repeats leave
over. The hard failure class disappears with it.

The reasoning is that a repeat count fixed in ADVANCE is always a guess: which path a repeat takes
is decided at render time, so the plan cannot know how much room it will use. The one attempt at
guessing halved the duetto's yield.

"Let the renderer own the count" is REFUSED: it is cheaper and barely moves the surface, but the
plan, the trace and the device attestation would then all report a repeat count the music does not
carry -- and an attestation that reports devices which do not sound is the defect #0500 exists to
end. We are not adding a second one.

Consequence, accepted: episode endings change in every genre, so every piece re-renders and owes
the ear. Roughly one duetto seed in five currently crashes instead of producing a piece; that
stops.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.

## Resolution (2026-09-21, `s/f0413-ep2`)

**Implemented. The middle section always ends with a free run-on, and the hard failure class --
both of its signs -- is gone: 22 cells, 0 refusals, against 2 on master.**

### What changed, all in `episode_planner_build._fill_schedule`

- **`target_pitch_level` is `(0, 0)` unconditionally**, so `has_free_tail` is always true and
  no last statement is ever asked to reach the episode's boundary. The UNDERFILL assert in
  `render_repetition.py` is thereby unreachable from the planner. It STANDS, because a
  hand-built spec may still carry no tail and the contract it states is still true; the ruling
  was to fix the planner, and the assert's own message says so.
- **The forced-full last statement is deleted.** When the statements were forecast to cover the
  gap, the plan used to rewrite the final fragmentation entry to the full skeleton so the
  statement reached or overran the boundary and was R016-clipped. That is precisely what the
  ruling replaces with the run-on.
- **`_compute_total_planned` is deleted**; `_max_planned` replaces it and is documented as what
  it actually is -- an UPPER bound on the advance, not a forecast. A certified exchange or
  arpeggio seats a certified pair and advances ONE span whatever its transform, so no plan can
  predict the realised advance; it can only bound it (two spans for a generic augment
  repetition, one otherwise). Its ONE use is to size the count, descending `n_reps` while the
  bound overruns the gap.
- `_schedules` extracts "recompute both schedules for a candidate count", which the descent
  needs and which was duplicated.

### Why the refuted experiment does not recur

The finding records that solving the count against the forecast was implemented, swept, and
halved the duetto's yield: 24 produced / 16 refused -> 12 / 28, **every new refusal an
UNDERFILL**. The ruling removes that failure mode entirely: with a run-on always present,
over-charging costs a longer tail and nothing else. So the descent is safe now and was not
then. The refutation is superseded by the ruling, not ignored.

### The OVERRUN sign is covered too

The finding names it as "the same root, other sign", and the ruling's "the hard failure class
disappears with it" covers both. `duetto C/1003` refused on it at the start of this session
(`episode fill OVERRUNS its gap: rep 6 of 8 opens at 46 ... transforms [... augment ...
augment_head ...]`) -- the plan charging one span for statements the renderer advances two for.
`_max_planned` is what stops it.

"Let the renderer own the count" was not built, per the ruling: the plan, the trace and the
device attestation would then report a repetition count the music does not carry.

### Measured

| | master | this branch |
|---|---|---|
| `duetto C/1004 --subject prize_C_17_27` (the repro) | `AssertionError: episode fill UNDERFILLS its gap` | 52 bars, 877 notes, **0 errors**, 2 warnings |
| duetto C seeds 1000-1009 | 9 produced, 1 refused (OVERRUN) | **10 produced, 0 refused, all 0 errors** |
| invention C/G/Am/Dm x 1000-1002 | 11 produced, 1 refused (#0472's gate) | **12 produced, 0 refused** |

### THE EAR, and it lands on the run-on

Blind Bob read the repro error-clean, told nothing but to attend to how each middle section
ENDS. **NOT FIT**, and his single most damaging sentence is about this change's own surface:

> "Seven of the ten passages between entries end where they began instead of on a cadence, so
> no entry is ever *approached* -- and an entry nobody has to approach never has to differ."

Four of those seven, he reports, "terminate in literal two-note alternation".

That is not a reason to take the run-on back out, and it is not a fault the run-on introduced:
`target_pitch_level` has been `(0, 0)` -- "settles near the final statement's own anchor" --
since it was written, so a tail has always aimed at the place it started from. What the ruling
changed is that the tail is now always there and often longer, so the aim is now audible where
it used to be hidden behind a forced-full last statement. The ruling accepted exactly this
("episode endings change in every genre, so every piece re-renders and owes the ear").

**It converges with a second, independent measurement taken in the same session.** #0413's
direction (c) -- cutting the statement count and letting the run-on take the room -- was swept
and refuted because the run-on "has nowhere to go" and oscillates a three-note cell. Bob,
reading only notes, describes the same thing and gives it the target it lacks: the run-on
should DELIVER the next entry, i.e. cadence onto it, not settle back onto the statement's own
anchor. His sentence is the spec for that work; the engine already carries the fact it needs
(`ctx.next_seam` / `departure`, each voice's first pitch in the next stamp). Two of his ten
"walk down firmly onto their goal", so the machinery can do it.

That is a design change with an audition at the end of it and it is NOT this finding, whose
ruling was the run-on's existence and whose failure class is closed.
