---
id: 0227
slug: canonical-reader-crashes-on-a-deliberately-unbarred-movement
severity: high
disposition: open
scope: src/analysis/io/canonical_reader.py
rules: [E007, A008]
blocked_by: []
---

# `canonical_reader` crashes with a bare `TypeError` on the 116 movements the corpus deliberately left unbarred

## Repro

```bash
tools\analyse.cmd --genre allemande
```

```
File "src\analysis\io\canonical_reader.py", line 74, in load_movement
    track=str(actuator), bar=int(bar), beat=float(beat),
                             ~~~^^^^^
TypeError: int() argument must be a string, a bytes-like object or a real number, not 'NoneType'
```

Phase 3 (piece digest) dies on the fourth allemande. Any slice that reaches one of these
movements dies the same way — it went unnoticed only because the engine's documented
example slice (`--catalog BWV --numbers 846,847`) happens to miss them.

## Root cause: the reader assumes a fact the corpus explicitly declares absent

`tNote.bar` and `tNote.beat` are NULL for 575,562 of 3,532,494 notes (16.3%), spread over
116 canonical movements. That is **designed behaviour, and correct**:
`src/corpus/tools/canonical/quantise_rebar.py` writes bar/beat NULL for *all* of a
movement's notes when its metre map is unusable, rather than inventing a metre —

> No defaulting, ever: the old importer's `(4,4)` fallback quantised every piece as 4/4
> and is the S0 sin this corpus exists to retire.

The state is never partial (0 movements are half-barred), and it has two causes:

| cause | canonical movements |
|---|---|
| `metre_authority = 'none'` — the source states no time signature at all | 80 |
| a metre IS stated but the map is unusable (first signature not at offset 0, or a change falling mid-bar) | 36 |

So the corpus is honest and the reader is not. `load_movement` coerces `int(bar)`
unconditionally at line 74, and the resulting `TypeError` names neither the movement, the
cause, nor the fix — in a module whose very next statement (`assert rows`, line 78) shows
the intended standard, naming three candidate causes and the query to run.

## Why it matters now: it is on the path of every genre slice

Genre addressing (`--genre` / `--work-genre`) makes these movements reachable for the
first time, and they are spread across the families, not pooled in one corner:

| movement genre | unbarred / total | work genre | unbarred / total |
|---|---|---|---|
| chorale | 8 / 25 | cantata | 27 / 136 |
| courante | 4 / 22 | passion | 17 / 48 |
| allemande | 4 / 21 | suite | 15 / 109 |
| gigue | 3 / 23 | concerto | 7 / 123 |
| gavotte | 3 / 9 | prelude-and-fugue | 1 / 152 |

## Fix — refuse loudly, exclude explicitly, never invent

Three parts, and the third is the one that keeps this honest:

1. **`load_movement` refuses an unbarred movement** with a message naming the cause and
   the fix, in the style of the `assert rows` beneath it: that the corpus could not bar
   this movement, what `metre_authority` says, and that bar-anchored analysis is
   therefore unavailable for it. A `TypeError` from a coercion is not a diagnosis.
2. **A barrable-movement predicate** beside the selection layer, mirroring how
   `vNoteStrict` serves duration refusal as a query rather than a nullable column — the
   corpus already models "this fact is absent" as a first-class state and the analysis
   layer should read it the same way.
3. **The engine counts and reports the exclusion.** A genre slice that analyses 17 of 21
   allemandes must say so in the phase report, exactly as a genre slice already announces
   its catalogue lower bound (`genre_bound`). Silently analysing the barrable subset would
   be the same class of error as the `(4,4)` fallback: a quiet, plausible, wrong answer.

Whether bar-dependent phases should skip these movements or the whole slice should refuse
is an **operator decision**, because it trades completeness against uniformity: the
chorales lose a third of the family either way.

## Reject fixtures (E007)

A movement whose notes carry NULL bar must produce the diagnostic refusal, not a
`TypeError` and not a `Piece` with invented bar numbers; and a movement with a usable
metre map must be unaffected.
