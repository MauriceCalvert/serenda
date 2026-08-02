---
id: 0258
slug: tier2-layers-are-gated-then-never-read
severity: medium
disposition: implemented
scope: tools/analysis/analysis_engine.py, src/analysis/form/form_digest.py, src/analysis/piece/piece_digest.py, docs/Tier3_Design/analysis_harness.md
rules: [E007, D003, A007]
blocked_by: []
---

# Phase 1 gates nine decoration/interpretation layers on an assert that says the engine READS them — 10 of 5,119 SQL statements touch them, 9 of those being the gate itself

## Problem

`tools/analysis/analysis_engine.py:144` refuses a corpus that has not had phases 8/9 run over
it, with the message:

> the analysis engine READS those layers

It does not. Over a full 77-movement run the engine executes **5,119 SQL statements**, of which
**10** touch any Tier-1/Tier-2 layer: nine are phase 1's own `COUNT(*)` gate, and the tenth is
a single `tKeyArea` row. Meanwhile the digests re-derive, worse, facts the corpus already
states.

## Repro

```bash
tools\analyse.cmd --work-genre prelude-and-fugue --ordinals 1 --name tier2
```

ENGINE GREEN, 8 phases, 77 movements. Phase 1's own report:

```
phase 1 corpus  {'layers': {'tNoteDeco': 2216378, 'tSlice': 1162055, 'tKeyArea': 26214,
                'tHarmony': 682613, 'tNoteRole': 1979108, 'tCadence': 3903, 'tCell': 16025,
                'tTheme': 58294, 'tMovementClass': 1322}}
```

Wrapping `sqlite3.connect` with a trace callback and calling `run_engine` on the identical
slice:

```
distinct SQL statement texts executed: 645
total statement executions:            5119

every Tier-1/Tier-2 statement that ran, verbatim:
  x1  SELECT COUNT(*) FROM tCadence
  x1  SELECT COUNT(*) FROM tCell
  x1  SELECT COUNT(*) FROM tHarmony
  x1  SELECT COUNT(*) FROM tKeyArea
  x1  SELECT COUNT(*) FROM tMovementClass
  x1  SELECT COUNT(*) FROM tNoteDeco
  x1  SELECT COUNT(*) FROM tNoteRole
  x1  SELECT COUNT(*) FROM tSlice
  x1  SELECT COUNT(*) FROM tTheme
  x1  SELECT key, mode FROM tKeyArea WHERE movement = 1576 ORDER BY bar_lo LIMIT 1

zero executions: tSection, tCellOccurrence, tVertical, tMotion, tStreamSpan, tSequenceCand,
                 tFigureShape, and every v* view (vHarmony, vKeyArea, vCadence, vCell,
                 vTheme, vMovementClass, vSection, vNoteDeco, vNoteRole)
```

The one content read fires **once per run**, not once per movement — movement 1576 is BWV 853
Praeludium, whose catalogue key is `E♭ minor / D♯ minor`, i.e. ambiguous, so Tier 1 refuses and
Tier 2 supplies it. For the other 76 the catalogue answers and `tKeyArea` is never touched.

### What is dropped, for this slice

| layer | rows on the 77 movements | movements covered |
|---|---|---|
| tNoteDeco | 92,644 | 77 |
| tNoteRole | 92,644 | 77 |
| tCellOccurrence | 72,991 | — |
| tSlice | 55,595 | 77 |
| tHarmony | 39,753 | 77 |
| tTheme | 4,116 | 59 |
| tKeyArea | 1,386 | 77 |
| tCadence | 392 | 77 |
| tSection | 231 | 77 |
| tMovementClass | 77 | 77 |
| **total** | **359,829** | |

**Of those 359,829 rows the engine reads 1.**

### What that costs, on one prelude

BWV 847 prelude (movement 1140). The corpus states:

```
tKeyArea (18 rows)  bars 1 C minor 'anchored'; 4 F minor; 5-6 G minor; 7 C major; 8 D minor;
                    11-13 D#; 15-16 F; 17-26 C minor; 27-30 G; 31-34 C minor; 38-39 C major
tCadence (3 rows)   bar 28 plagal | bar 34 IAC | bar 39 IAC is_final
tSection (3 rows)   exordium 1-3 C minor | body 4-37 modulating | conclusion 38-39 C major
tHarmony            424 rows
tNoteRole           chord 1058 | appoggiatura 18 | neighbour 6 | passing 4 | escape 4
tTheme              199 rows (head / subject / answer / countersubject spans)
```

The engine's output for the same movement, `form/1140.txt`:

```
key(inferred, verify) ? ? | metre 4/4 | tempo ? | 39 bars | 1090 notes | 2 voices
TONAL PATH (bass-root per 4-bar window): D# C G# F C G G G F E
CADENCE / ARREST windows (long note or sparse): b25
```

`piece/1140.txt` carries no key and no harmony at all.

## Root cause

`tools/analysis/analysis_engine.py:140-147` counts nine named tables and asserts none is zero.
That is a legitimate *build gate* — "phases 8 and 9 have been run over this corpus" — and it is
correctly placed. **The defect is that its message claims a consumption that does not exist**,
so the assert reads as a dependency declaration when it is a build precondition, and nothing
in the tree records that the layers are unconsumed.

The engine has exactly the mechanism for this and did not use it: the `FLAGS` tuple
(`analysis_engine.py:71-109`) declares, per module, what the engine does not exercise and why,
and `--coverage` MEASURES the declaration rather than trusting it. **There is no equivalent
declaration for tables**, so the unconsumed layers are invisible to the same discipline.

## Second defect in the same gate — it passes a half-built corpus

The nine gated tables are not the full phase-8/9 output. Building an in-memory canonical-shaped
DB in which the nine named tables each carry one row and the other nine are present and EMPTY,
then calling `phase_1_corpus` for real:

```
phase 1 returned GREEN on a corpus whose phase-8/9 layers are half written.
gated, one row each : tNoteDeco 1, tSlice 1, tKeyArea 1, tHarmony 1, tNoteRole 1,
                      tCadence 1, tCell 1, tTheme 1, tMovementClass 1
ungated, ZERO rows  : tSection 0, tCellOccurrence 0, tVertical 0, tMotion 0, tStreamSpan 0,
                      tMovementMetric 0, tDurHist 0, tFigureShape 0, tSequenceCand 0
```

`tSection` holds 3,666 rows in the live corpus and is not counted at all.

## What is already declared, and must be said so this is not read as overstated

`tKeyArea`'s non-consumption by DETECT **is** declared, with a real justification —
`src/analysis/device/detect_modulate.py:9` records that `tKeyArea` is *the oracle this was
measured against, never an input*, because the detector must stay pure over the DB-free `.txt`
route `detect_eval` uses with no connection. That declaration covers one table and one leg.
**Nothing declares the other eight.**

"Zero consumers" is scoped to `src/analysis/` and `tools/analysis/`. Repo-wide these tables are
read by `src/corpus/tools/canonical/{interpret_*,certify_*}.py` — the writers and the certify
gate. The analysis harness is the one that does not read them.

## Fix sketch — and the design decisions it needs

Two separable pieces:

**1. Make the declaration true (small, and worth doing regardless).** Either correct the assert
message to say what it is — a build precondition — or add a table-level `FLAGS` equivalent with
a per-table reason, measured the way `--coverage` measures the module list. Extend the gate to
the full phase-8/9 table set so a half-built corpus is refused.

**2. Read the layers (medium–large, and the real prize).** A reporting phase between 5 and 6
that surfaces `tKeyArea` / `tCadence` / `tSection` / `tMovementClass` / `tHarmony` per movement,
with `method` and `confidence` carried beside every value.

### OPEN OPERATOR DECISIONS

- **Precedence.** The Tier-2 layers and the digest heuristics will disagree — on BWV 847 the
  heuristic names one arrest window and `tCadence` names three cadences at different bars
  ([#0257](0257-cadence-arrest-flag-is-metre-blind-and-fires-on-56-percent.md)). Which wins, and
  is the loser deleted or shown alongside?
- **Reduction.** 424 harmony rows for one prelude is not a digest. What summary of `tHarmony` is
  the right unit for an agent to read — the key-area path, a per-window function summary, or
  nothing at all?
- **Honesty.** `tSection` is a fixed template: 1,210 of 1,230 movements carry the identical
  exordium/body/conclusion at confidence 0.4, and `tMovementClass` is `method='authored-heuristic'`.
  Reading those layers buys harmony and cadence, **not** form. Any reporting phase must carry
  `method` and `confidence` or it launders a heuristic into a fact — the same defect as #0257,
  one layer down.

## Reject fixtures (E007)

**F1 — the gate must detect a half-built corpus.**
MUST REJECT the fixture DB above (nine named tables non-empty, the other nine empty); today
`phase_1_corpus` returns GREEN on it and a correct gate must raise naming the empty tables.
MUST ACCEPT the real `canonical.db` unchanged, so the gate cannot degenerate into "assert every
table in `sqlite_master` is non-empty" — the set is a specific, spec-authored list
(`canonical_corpus_spec.md:735-736`), not "everything".

**F2 — the declaration must be true, and must be able to go false.**
MUST REJECT a run whose SQL trace shows a table named in the assert message as READ being
touched only by the gate's own `COUNT(*)` — i.e. the trace above as it stands. The trace harness
is itself the checker: wrap `sqlite3.connect`, run one phase, assert the declared-read set
equals the observed-read set minus the gate's own statements.
MUST ALSO REJECT the opposite direction — a table read by a phase but absent from the
declaration (add a throwaway read of `tSection` and the checker must fire). Without that, the
checker degenerates into "declare nothing, pass always", which is exactly the failure mode
`FLAGS`/`--coverage` were built to prevent for modules and cannot currently detect for tables.

## Related

[#0255](0255-harness-never-selects-the-movement-key-then-calls-it-noise.md) is the same shape
one level up: the movement key is on `vMovement`, not in a Tier-2 table, and is equally unread.
[#0190](0190-ttheme-deferred-roles.md) and [#0191](0191-t6-form-type-deep-scans-deferred.md)
are about what the BUILD writes into these tables; neither says anything about who reads them.

## Resolution

Both parts implemented @b9658f70.

**Part 1 -- the declaration is true.** Phase 1's message no longer claims the engine reads the
layers; it says what it is, a build precondition. The gate reads its table set from
`DECO_TABLES + INTERPRET_TABLES` -- the writers' own schema, so a table added to phase 8 is
gated the day it is added -- which takes it from NINE tables to **eighteen**, closing the
second defect: it returned GREEN on a corpus whose `tSection` (3,666 rows live), `tVertical`
and `tMotion` were empty. `TABLE_READS` is the table-level twin of `FLAGS`, declaring per table
what is read and why not.

**Part 2 -- the layers are read.** A new phase 5b (`analysis.form.tier2_report`) surfaces
`tKeyArea` / `tCadence` / `tSection` / `tTheme` / `tMovementClass` per movement, and the
payload carries the reports so the interpretation leg reads them.

**The three operator decisions, as ruled:**

* **Precedence** -- the CORPUS layer wins where it exists, and the report says so in its own
  text. The two heuristics that disagreed with it are deleted (#0257, #0259) rather than shown
  alongside, because neither shipped a measured fire rate.
* **Reduction** -- the key-area PATH, the cadence LIST, the section SPANS and a reduced theme
  block. Never raw `tHarmony` rows: 424 for one prelude is a dump, so the count is printed and
  the rows are not.
* **Honesty** -- `method` and `confidence` on every value, and the two warnings printed in the
  file itself: `tSection` is a fixed template carried by 1,210 of 1,230 movements at confidence
  0.4, so it shows the template's shape and not the movement's form; `tMovementClass` is
  `authored-heuristic`, a hypothesis to test against the notes. Reading these layers buys
  harmony and cadence, **not form**, and the output says so.

`tTheme` is read here, which is what let #0259's marker be deleted rather than merely silenced.

**Not done:** F2's SQL-trace checker. `TABLE_READS` is a declaration a reader can check against
the code; it is not yet MEASURED the way `--coverage` measures the module list, so it can go
stale. Filed as **#0267**.
