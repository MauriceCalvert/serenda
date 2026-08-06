---
id: 0286
slug: hornpipe-cannot-compose-3-2-is-in-no-metre-table
severity: high
disposition: open
scope: src/output/rhythm_split.py, src/output/beam_units.py, data/genres/hornpipe.yaml
rules: [A003, D008, L021]
blocked_by: []
---

# `hornpipe` cannot compose a single bar — 3/2 is in no metre table, and the guard for that is dead

`data/genres/hornpipe.yaml` declares `metre: [3, 2]`. **3/2 appears in no metre table under `src/`.**
The genre clears brief validation, clears the planner, clears the length gate, and dies at the
notation edge on the first note emitted with a bare `KeyError: (3, 2)`.

It is one of the **seven genres that survived the 50-to-7 cull** (2026-08-06), which is what makes
this worth its own session rather than a curiosity: an eighth of the surviving roster cannot produce
a bar.

## The two subscripts

| site | code | table coverage |
|---|---|---|
| `src/output/rhythm_split.py:145` | `spans = _NOTE_SPANS[metre] \| (...)` | `_NOTE_SPANS` (`:47`) holds 4/4, 3/4, 2/2, 2/4, 6/8, 9/8, 12/8 |
| `src/output/beam_units.py:42` | `_SECONDARY_STEP[metre]` | same coverage; raises next once the first is fixed |

`rhythm_split.py:145` is an **unguarded subscript sitting between two `.get` calls** — line 143 is
`_REST_SPANS.get(metre, frozenset())` and line 146 is
`_NOTE_SPANS_ATTACKED.get(metre, frozenset())`. The middle one is the only hard index of the three,
which reads far more like an oversight than a decision.

## The guard exists and does not guard it — the sharper half of this finding

`rhythm_split.py:84` carries `assert metre in _NOTE_SPANS` with the intended A003-style message. **It
is in a different function.** Line 84 is inside `beat_length()`; the raising subscript is inside
`split_span()`, which begins at line 123. The assert never protected that path, so it is not a case
of one check firing before another — the diagnosis was written for a route that does not reach the
failure. The operator gets a bare tuple where a named error was authored.

`brief_resolver_genre.py:137` accepts denominator 2 without complaint, so a 3/2 genre passes every
upstream gate and fails only at engraving.

## Repro

```
python tools/compose.py --genre hornpipe --home-key C --seed 1000 --out <dir>
```

**Note the exit code will be 0** — see #0287, which is why this was nearly missed.

## Resolution shape

Two independent decisions, and they should not be conflated:

1. **Does 3/2 become a supported metre, or is `hornpipe` re-declared?** A hornpipe in 3/2 is the
   historically right reading, so adding the metre is the musical answer; re-declaring it as 3/4
   would be making the data fit the code. This needs entries in `_NOTE_SPANS`, `_REST_SPANS`,
   `_NOTE_SPANS_ATTACKED` and `_SECONDARY_STEP`, and each is a beaming/grouping judgement, not a
   mechanical copy — 3/2 groups as three minims, which no existing entry models.
2. **The unguarded subscript is a defect whichever way (1) goes.** `split_span` must fail with a
   named, actionable error listing the supported metres, exactly as `beat_length`'s assert already
   does. Fix the guard at the site that raises; do not add a `.get` with a default — a missing metre
   is not a silent-fallback case (L021), it is a hard stop with a message.

Neither fix belongs to the planner_authority work; both are notation-edge changes whose output can
move, so they need a confirming compose and an ear check of their own.

## Related

- **#0287** — `compose.py` exits 0 on a failed compose, which is how this genre looked healthy.
- Not caused by the cull. Pre-existing; the cull is only what made it visible, by leaving `hornpipe`
  in a seven-genre roster where it gets composed instead of ignored.

## Resolution

<!-- Fill on completion: the metre decision, the four table entries, and the guard. -->
