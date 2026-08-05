---
id: 0277
slug: the-workflow-result-comes-back-by-value-so-the-return-path-caps-slice-size-harder-than-the-args-path-did
severity: high
disposition: implemented
scope: src/analysis/workflows, tools/analysis/dossier.py, .claude/skills/banalyser
rules: [E007]
blocked_by: []
---

# The workflow RESULT comes back by value, so the return path caps slice size harder than the args path ever did

## Repro

[#0276](0276-args-json-handoff-does-not-scale-past-a-small-slice.md) fixed the hand-off INTO a
workflow: `args` is now `{repo_root, slice}` and the launch value fell from 60,908 bytes to 92.
The hand-off OUT is untouched and is the same defect mirrored. Each workflow ends

```js
return { ...result, dossier }
```

and that value reaches the CALLER, which must then write it to `<kind>_result.json` so
`dossier.py` can render it (SKILL.md §4). Nothing between the workflow and the file is
mechanical: the caller materialises the whole result in its context and re-emits it.

Measured 2026-08-05 on the committed inventions pair — **15 movements**, the smallest slice
the harness has:

```
data/mined/inventions/opening_result.json   154,572 bytes compact  (160,116 on disk)
  profiles   70,369    15 rows      4,691 bytes per movement
  vocab      42,754
  taxonomy   11,076
  reuse      11,286
  dossier    11,051
  verds       7,962
data/mined/inventions/form_result.json      147,759 bytes compact  (153,695 on disk)
  profiles   69,497    15 rows      4,633 bytes per movement
```

The per-movement term is the one that scales. At the preludes' 92 movements the profiles
alone are ~431KB and the whole result ~515KB, **twice per run** at `grammar` depth — against
the 60,908 bytes that #0276 called unreachable. So the args fix did not make a 92-movement
banalysis cheap; it moved the wall from the front of the run to the back, where the cost is
now paid after ~103 agents have already been spent rather than before.

## Why this is a defect and not a cost

The same three reasons #0276 gave, and the first is worse here.

1. **It is transcription, and nothing downstream can detect a slip.** `dossier.py` validates
   the result through `contract/contract_schema.py`, which asserts every declared field is
   PRESENT — it does not and cannot check that a profile's `head_gesture` still says what the
   agent said. A structurally intact result with one mangled sentence renders a plausible
   dossier. That is exactly the hazard #0276 was filed about, on the other side of the run.
2. **The expensive half is spent before the wall is met.** A payload too big to hand over
   fails at launch, for nothing. A result too big to write back fails after every agent has
   run, and the analysis is then only recoverable out of the runtime's own
   `journal.jsonl` — an internal transcript format, not an artefact the harness owns.
3. **It is the reason a 96-movement run stays expensive after #0276.** Reporting the args fix
   as "the preludes are now reachable" without this would be a false clean bill: the launch is
   O(1), the return is not.

## Repair candidates (not yet ruled)

- **The Synthesis phase writes the file itself** rather than returning it — the agent already
  receives `JSON.stringify(result)` to write prose from, and it has file tools, so it could
  write `<DIR>/<kind>_result.json` and return only a path plus a byte count the script asserts
  against. The likely shape, and the smallest change.
- **Each phase's agent writes its own fragment** beside the payload (`profiles/<n>.json`, one
  per movement, as `payload/feats/<n>.json` already is), with a deterministic Python assembler
  building the aggregate. Symmetric with the #0276 design — no model ever handles the whole —
  but it needs its own decisions: where the fragments live, whether they are committed, and how
  the assembler validates a partial set.

The second is the honest mirror of #0276 and the first is what an afternoon buys. Neither is
ruled here.

## What this does NOT block

The #0276 fix stands on its own evidence and does not depend on this: the launch value, the
byte-identical payload regeneration, and the loader's reject fixtures are all measured on the
input side. What this bounds is the *dossier* leg — producing `<kind>_dossier.md` /
`<kind>_result.json` for a large slice — which is why the preludes still have none.

## Resolution

Implemented 2026-08-05, and NEITHER repair candidate was taken. Both accepted the premise
that the result must come back whole and argued about how to carry it. The operator's ruling
took the premise away — *"the prose serves no useful purpose"*, and *"are we over-engineering
things here with so many preludes?"* — so the question became what the return is FOR.

Three changes, and the first two are deletions.

**The per-movement profiles stop being returned.** They were 70KB of the inventions' 154KB
result and ~4.7KB per movement thereafter, and they were never read as output: `dossier.py`
renders taxonomy, vocab, reuse and verdicts, and has never touched a profile. They are an
intermediate that the taxonomy and lens phases consume inside the workflow runtime, which is
where they now stay. `Coverage{roster, profiled}` stands in the contract where
`list[OpeningProfile]` / `list[FormProfile]` stood — not a smaller substitute for the data,
but the BOUND on the claim, and `dossier.py` leads with it. A taxonomy over 15 of 92
movements read as a taxonomy over 92 is the error `genre_bound` exists to prevent.

**The `Synthesis` phase is deleted.** It spent an agent asking for a prose dossier of the
result it was about to return — a second readable face for the one `dossier.py` renders
deterministically from the same fields, at ~11KB of return. Across the two slices that ever
carried dossiers the entire downstream consumption of that prose was five hand-authored
citations — `invention_schedule.yaml:34`, `wtc_prelude.yaml:8`, `domain_plan.py:213`,
`domain_subject.py:17`, `fortspinnung.py:122` — every one a CROSS-PIECE claim the structured
result already carries.

**The per-movement phase reads a SAMPLE, and only that phase.** `args.json` gains `sample`:
`SAMPLE_CAP` movements (15, `--sample N` to change, `0` for the whole roster), chosen by
`workflow_args.spanning_sample` — a deterministic farthest-point traversal seeded at the
centroid, over the five texture shares `homo`/`run`/`axis`/`bassstep`/`bassleap`. Not the head
of the roster: for a BWV slice that is close to key order, and a test rejects `nums[:cap]`
explicitly because it satisfies every other assertion while analysing one corner of the
family. `imit` is excluded because it is null in 62 of 92 rows and "not measured" is not a
coordinate; the onset counts because they measure the 128-note window rather than the texture;
`mode` because it is nearly orthogonal to texture and would buy a sample split major/minor
instead of by manner. The choice stays in Python: a script-side pick would need the feature
table back by value, or would have a model choose the sample it is about to analyse.

The mine is NOT sampled. Every deterministic phase still reads the whole slice, because
movements are free there and that is where precision comes from.

**Why 15.** It is where the mine itself says the return flattens. Against the inventions' 15,
the preludes' 92 — 6.4x the movements, 8x the episode runs — moved exactly one span median:

| device | inventions (15) | preludes (92) |
|---|---|---|
| `D.modulate` | 2 (n=3) | 2 (n=60) |
| `D.sequence.down` | 3 (n=21) | 3 (n=169) |
| `D.sequence.up` | 3 (n=12) | 3 (n=97) |
| `D.solo` | 1 (n=9) | 1 (n=101) |
| `D.pedal` | 4 (n=1) | 2 (n=82) |

Four identical; the one that moved was the one whose inventions estimate rested on a single
run. Figure coverage was already 100% with zero residue and cannot improve. What does differ
between the slices — a denser transition graph, `D.trade`'s ground at 32 bars against 20 —
is a genre fact about longer pieces, and it shows at 15 movements too.

**Measured.** The per-workflow agent count falls from ~103 at 92 movements to ~25, and stops
scaling with the slice: `grammar` depth over the preludes is ~50 agents rather than ~206. The
return loses `profiles` + `dossier`, 81KB of the inventions' measured 154KB, and what remains
is cross-piece synthesis that does not grow with the roster — so the result is bounded rather
than merely smaller. The engine re-ran GREEN over `--genre prelude --max-actuators 4`:
92 movements prepared, 15 sampled, spanning BWV 846a (`homo` 0.00 / `run` 0.75) through
847 (1.00 / 1.00), 999 (`bassleap` 0.97), 902 (`homo` 0.02, `bassstep` 0.82) and 996
(`run` 0.03).

**What this does not claim.** The return is still BY VALUE — a workflow script has no
filesystem, so that is the tool's shape and not something this fixes. What changed is that
the value no longer grows with the slice, which is what made a big banalysis unaffordable.
Both scripts parse under `node` (`workflow_parse_test.py`), and the dossier round trip is
proved on synthetic fixtures rather than by a live launch; producing the preludes' actual
pair is a separate, cheap run and is not part of this change.

### Measured on the first live run (2026-08-05), and one number above was wrong

The preludes ran both workflows at `grammar` depth, 92 movements, 15 profiled. **26 agents for
`opening.js` and 30 for `form.js`** against the ~25 predicted, 0 errors and 0 empty returns; the
sample cross-checks passed on both sides. So the agent-count claim holds and the run is now
exercised rather than argued.

**The size claim does not.** This section predicted ~73KB. Measured, compact:

| | inventions (15, old contract) | preludes (92, this contract) |
|---|---|---|
| `opening_result.json` | 154,572 | **122,381** |
| `form_result.json` | 147,759 | **188,219** |

The form result went UP, on a slice 6x larger, after 69KB of profiles were removed from it. The
structural claim is intact and is the one that mattered — there is no per-movement term left, so
neither number grows with the roster — but "bounded" was reported as if it also meant "small",
and on the evidence it does not. `vocab` is 140KB of the form result's 188KB, across EIGHT lenses
(the four general ones plus four prelude-typed ones the taxonomy phase selects), each class
carrying several sentences of grounded prose.

That is the deliverable, not padding: the lens phase is what the five downstream citations were
ever drawn from. But it means the next slice to worry about is not a longer roster — it is a
family whose taxonomy names more form types, because the lens count follows the taxonomy. Nobody
should read this section as a promise that a `grammar`-depth result fits in a small context.
