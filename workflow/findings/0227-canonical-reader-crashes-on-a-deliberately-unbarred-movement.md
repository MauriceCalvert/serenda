---
id: 0227
slug: canonical-reader-crashes-on-a-deliberately-unbarred-movement
severity: high
disposition: implemented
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

## Resolution (2026-07-31)

All three parts built, plus a fourth the repro exposed.

**1. The reader refuses.** `canonical_reader.load_movement` calls `assert_barrable` BEFORE
building rows, so the diagnosis arrives instead of the coercion. The message names the
movement, the cause (distinguishing "the source states no time signature at all" from "a
metre IS stated but its map was unusable" -- different fixes), that the withholding is
DESIGNED, and where the real fix lives. `assert` evaluates its message lazily, so the extra
`metre_authority` query costs nothing on the passing path.

**2. The predicate is a query.** New `src/analysis/io/barring.py`: `is_barrable`,
`assert_barrable`, `metre_authority`, `partition_barrable` and `barring_note` -- the same
shape as `vNoteStrict` serving duration refusal as a query rather than a nullable column.
`partition_barrable` reads the unbarred set ONCE for the whole corpus and intersects, so a
driver's cost does not scale with slice size.

**3. The engine counts and reports it.** Phase 2 partitions, passes only barrable movements
downstream, and carries the loss in the run record beside the slice's own size. A slice with
nothing left refuses rather than reporting success on zero. Confirmed on the finding's own
repro:

```
phase 2 selection  {'movements': 17, 'selected': 21, 'unbarred': "slice 'drain_allemande'
  analyses 17 of 21 movements: 4 carry no bar numbers because the corpus could not
  determine their metre, and every bar-anchored phase excludes them (1940, 1956, 1963,
  1970)", 'genre_bound': ...}
...
ENGINE GREEN
```

17 of 21 allemandes, matching this finding's own table exactly.

**4. Phase 8 was reaching round the partition.** `tools\analyse.cmd --genre allemande` still
died at phase 8 after the above, because `analysis.run.prepare` runs its OWN
`select_movements` off the slice rather than reading the ids phase 2 resolved -- a second,
independent selection (A007). The filter is now applied inside `prepare`, which is where the
read is, so the standalone `tools/analysis/run_cli.py` is covered by the same line rather
than being left with the hole.

### The operator decision this finding raised

It asked whether bar-dependent phases should SKIP these movements or the whole slice should
REFUSE. Built as **exclude-and-report**, because refusing the slice makes `--genre chorale`
(8 of 25 unbarred) wholly unanalysable and loses the 17 analysable movements for nothing --
and because this finding's own acceptance sentence ("a genre slice that analyses 17 of 21
allemandes must say so in the phase report") presumes exclusion with the report as the
honesty gate. Reversing it later is a one-line change at the phase-2 partition. Flagged for
the operator rather than treated as settled.

### Falsifiability (E007)

`tests/analysis/barring_test.py`, 10 checks, hermetic -- a real canonical schema built in
memory with one barred and one unbarred movement, so it runs in a worktree where the corpus
DBs are absent, and pins the DESIGNED state rather than what the installed corpus holds
today. The reject fixture
(`check_the_reader_refuses_rather_than_raising_typeerror`) was PROVEN to reject: replaying
the pre-fix coercion over the same fixture rows reproduces
`TypeError: int() argument must be ... not 'NoneType'` -- the finding's own traceback -- which
`pytest.raises(AssertionError)` does not catch. Both directions are asserted throughout, so a
predicate that always answers "barrable" fails.
