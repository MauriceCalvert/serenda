---
id: 0276
slug: args-json-handoff-does-not-scale-past-a-small-slice
severity: high
disposition: open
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
