---
id: 0276
slug: args-json-handoff-does-not-scale-past-a-small-slice
severity: high
disposition: implemented
scope: .claude/skills/banalyser, src/analysis/workflows, tools/analysis/analysis_engine.py
rules: [E007]
blocked_by: []
---

# The `args.json` hand-off is by VALUE, so a slice bigger than ~20 movements cannot be handed to a workflow at all

## Repro

Measured 2026-08-05 on `s/preludes`, engine run GREEN over `--genre prelude --max-actuators 4`
(96 movements analysed of 97 selected):

```
data/mined/preludes/args.json          82,779 bytes as written (indent=2)
                                       60,908 bytes re-serialised compact
  feats            32,424    92 rows
  opening_notes    11,024    one absolute PATH per movement
  form_digests     10,656    one absolute PATH per movement
  tier2_reports    10,748    one absolute PATH per movement
  nums                544
```

`SKILL.md` §3 says to launch each workflow as

    Workflow({ scriptPath: "src/analysis/workflows/opening.js", args: <args.json> })

and `opening.js` reads its payload straight off that value
(`const A = (typeof args === 'string') ? JSON.parse(args) : (args || {})`). So the entire
payload must be materialised in the caller's context and re-emitted verbatim into the tool
call — **once per workflow**, and `grammar` depth runs two.

At the inventions' 15 movements that is a few thousand tokens and nobody noticed. At 96 it is
~33k tokens to READ the compact form and ~17k to emit each time; the indented form on disk
does not even fit one read (40,785 tokens for the first half). The agent phases of banalyser
are therefore unreachable for the preludes, the fugues (142), the chorales (83), or any other
slice worth mining — which is every slice the harness was built for.

## Why this is a defect and not a cost

Three things make it worse than "expensive":

1. **It is transcription.** The only way to satisfy the documented protocol is to copy 60KB of
   JSON by hand into a tool call. A single mangled float silently changes an analysis, and
   nothing downstream can detect it — `dossier.py` validates the RESULT, never the input.
2. **Two thirds of the payload is derivable.** `opening_notes`, `form_digests` and
   `tier2_reports` are pure `{id -> absolute path}` maps over `nums`, rooted at
   `<repo_root>/data/mined/<slice>/`. They are 32KB of the 60KB and carry no information the
   script could not build from `repo_root` and `nums`.
3. **The scripts already have a loader.** A workflow's `agent()` calls have file tools; a
   preamble stage could read `args.json` from disk and return it, so the payload would flow
   inside the workflow runtime and never enter the caller's context at all.

## Repair candidates (not yet ruled)

- Pass `{repo_root, slice}` and have the script's first phase read `args.json` — one agent, no
  transcription, and the payload stays where the engine wrote it.
- Failing that, derive the three path maps in JS from `repo_root` + `nums` and stop emitting
  them (a ~50% cut, which fixes nothing structurally but buys the mid-sized slices).

The first is the canonical one: the engine already writes `args.json` to a known, stamped
path, and handing a workflow the PATH rather than the bytes is the same correction selection
made when it stopped pinning ids and started re-resolving a query.

## Consequence for the preludes run

`data/mined/preludes/` is complete and GREEN through phase 11 — the mined layer (vocabulary,
figures, device schedule, gesture grammar) is real and dated. What is missing is
`opening_dossier.md` / `form_dossier.md` and their `result.json`, because the workflows could
not be launched. The slice must be re-run through §3 once this is repaired.

## Resolution

Implemented 2026-08-05. **Hand over the address, not the bytes** — the same correction
`analysis.io.selection` made when it stopped pinning ids and started re-resolving a query.

`args` is now `{repo_root, slice}` and nothing else. Both scripts rebuild every path from it,
and the layout has one definition — `src/analysis/workflow_args.py` — spelt a second time in
each `.js` only because no import can cross that boundary, with a test that holds the two
spellings together.

Three parts, because the finding's two candidates were each incomplete:

- **The path maps are derived, not carried.** `opening_notes` / `form_digests` /
  `tier2_reports` are gone. So is `repo_root` inside `args.json`: those absolute paths pinned
  a COMMITTED slice folder to whichever checkout wrote it, and the preludes' were rooted at
  `serenda-wt\preludes` — a *worktree*, which is by construction temporary.
- **`feats` is read by the AGENTS that use it, not copied into the script.** The finding's
  candidate 1 — a preamble agent returning `feats` against a schema — is REFUSED, and the
  measurement is why: a schema constrains shape, not values, so it accepts `axis: 0.28` where
  the file says `0.208`. Automating a transcription is not removing it. The preludes' 92 rows
  carry the three shapes a model most reliably normalises away — `imit` null in 62 of 92,
  `curr` a string that is `16th` in some rows and `0.0417` in others, `work_genre` empty in 5.
  So `prepare` writes `payload/feats/<n>.json` beside each movement's other files and the
  profile agent opens its own row. Nothing crosses through a model.
- **The roster does cross, and is cross-checked.** A script genuinely cannot list a directory,
  so a first phase reads `nums` off `args.json` — 92 integers, not 60KB — and the script
  asserts it is strictly ascending AND that its length matches the number of files the same
  agent counted in `payload/opening/`. A lossy read stops the run instead of quietly analysing
  91 of 92 movements.

`prepare` also writes `args.json` itself now and reads it straight back through `load_args`.
Both callers used to serialise it separately — two writers for one artefact (L017), neither
checking what it wrote — and they disagreed about the layout: the engine passed
`<slice>/payload`, `run_cli` passed `<slice>`, so the standalone driver wrote the digests one
level up from where the engine put them.

**Evidence.**

- The launch value for the preludes: **60,908 bytes → 92**. O(1) in slice size, forever.
- `data/mined/preludes/` regenerated through the new payload leg against the same corpus
  (identity stamp `load@2.0.0@2026-08-03T17:58:17`, unchanged): `payload/opening/`,
  `payload/form/` and `payload/tier2/` came back **byte-identical**, 92 files each. Only
  `args.json` changed and `payload/feats/` is new; `provenance.json` is untouched and still
  dates the set, its 96 barrable movements a superset of the 92-movement roster (the four
  single-stream openings 1627, 1677, 1678, 1679 that phase 4 drops).
- `tests/analysis/workflow_args_test.py`: 31 checks, of which **13 are reject fixtures** —
  truncated `args.json`, empty, missing, a feature row missing `key_auth`, a row with a
  surprise field, the pre-#0276 by-value payload, an unordered roster, a duplicated movement,
  a roster the feature table does not match, an empty roster, and a missing payload file for
  each of the four kinds. Plus the cross-language check that each `.js` still derives the
  paths `workflow_args.payload_path` writes, and that no script reads `A.feats` any more.

**What was NOT exercised.** The dossier round trip was not run in this session: no workflow
completed, and `data/mined/preludes/` still has no `opening_dossier.md` / `form_dossier.md` —
the "Consequence for the preludes run" above is therefore still true as written. The
acceptance gate for this finding is the launch value and the regeneration, both measured
above; producing the dossiers is separate work that merely exercises the fix, and for the
preludes it is the expensive half. The reason it stays expensive is
[#0277](0277-the-workflow-result-comes-back-by-value-so-the-return-path-caps-slice-size-harder-than-the-args-path-did.md):
the RESULT still comes back by value — ~515KB for a 92-movement run, measured against the
inventions' committed pair — so the wall moved from the front of the run to the back rather
than going away. That is filed, not fixed here.
