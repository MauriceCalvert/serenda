---
id: 0270
slug: form-js-has-shipped-unparseable-since-b9658f70
severity: high
disposition: implemented
scope: src/analysis/workflows, tests/analysis
rules: [E007, E008]
blocked_by: []
---

# `form.js` has shipped UNPARSEABLE since b9658f70 — an unescaped backtick in prompt prose, and no test in the tree ever parsed a workflow script

## Repro

Measured 2026-08-02 on `master` @539686cd, launching the banalyser skill's default
depth over `--genre invention`:

```
Invalid workflow script: Script parse error: Unexpected token (97:821)

? a ritornello refrain? a da capo? Say `no return stated` where the corpus state
                                        ^
```

Reproduced outside the Workflow tool, against the committed file:

```bash
node --input-type=module --check < src/analysis/workflows/form.js
```

```
SyntaxError: missing ) after argument list
```

`src/analysis/workflows/form.js:97` is a BACKTICK-delimited template literal whose prose
contains a literal backtick pair:

    ... a da capo? Say `no return stated` where the corpus states none rather than ...

Four backticks on the line, none escaped: the one at column 820 CLOSES the template, and
`no return stated` is then parsed as bare identifiers followed by the `return` keyword.
The file cannot parse, so **`form.js` cannot run at all** — half of the banalyser's
default depth, and all of its `structure` depth, has been dead since it was introduced.

Introduced by `b9658f70` (*"feat(analysis): the harness reads what the corpus states
(#0255 #0256 #0257 #0258 #0259)"*), which added the Tier-2 instruction that carries the
quoted phrase. It survived `27ee3a82` and `539686cd` untouched.

## Root cause — not the backtick

The escape is the fault; **nothing looking** is the defect. A workflow script is the one
artefact in the tree that no test reaches:

* it is not Python, so `runtests.cmd` never sees it;
* nothing imports it — `analysis/run.py` writes the payload it consumes and never opens
  the script;
* it is first evaluated when an OPERATOR launches a banalysis, by which point the
  engine's eight phases are already spent.

`grep -rl workflows tests/` returns nothing. The scripts are ~400 lines of executable
JavaScript with zero coverage of even their syntax, so the first reader of `form.js`
after b9658f70 was the operator who tried to use it.

The same class reaches `opening.js` and any workflow added later; it is not specific to
this line or this file.

## Resolution

**The escape, at source.** `src/analysis/workflows/form.js:97` — the two inner backticks
are escaped (`` \` ``), preserving the prompt text the agent is meant to read. No prose
changed.

**The guard that was missing.** `tests/analysis/workflow_parse_test.py` parses every
`src/analysis/workflows/*.js` in the runtime's shape and asserts it is accepted:

* The Workflow runtime evaluates the body in an ASYNC context — top-level `await` and a
  trailing `return` are both legal there and both illegal in a bare ES module, and node
  has no flag for that shape. The check reproduces it: drop the `export` keyword (the
  runtime reads `meta` itself) and wrap the body in an async function, with the opening
  brace carrying no newline so reported line numbers still index the real file.
* `node` is an external oracle, gated with `shutil.which` + `skipif` exactly as LilyPond
  and MuseScore are elsewhere in this suite.
* It is a PARSE, not a lint: it asserts the artefact is JavaScript the runtime accepts,
  and says nothing about the analysis it describes.
* **Three reject fixtures** make it falsifiable (E008) — the nested backtick (this
  finding, reduced), a TypeScript annotation, and an unclosed template literal. Each MUST
  fail, so a checker that accepts everything fails its own tests.
* A second check pins `export const meta` as the first declaration, which the runtime
  requires and which the parse alone does not enforce.

Verified: with the escape reverted, `check_every_shipped_workflow_parses` fails naming
`form.js`; with it applied, both scripts parse and all three reject fixtures are refused.

## Carried forward, NOT fixed here

On a Windows checkout the scripts are **CRLF in the working tree** — correctly so: the
blob is LF (`.gitattributes` `* text=auto`, verified 0 CR in `HEAD:form.js`) and
`core.eol` defaults to `native`. But the Workflow tool's permission dialog refuses a
`script` containing control characters, so the launch the banalyser skill documents —
`{scriptPath: "src/analysis/workflows/form.js"}` — is rejected before the script is ever
parsed. This banalysis ran from LF copies. That is [#0271](0271-banalyser-cannot-launch-a-workflow-by-its-committed-path-on-windows.md),
not this finding: the parse fault and the launch fault are independent, and fixing either
alone still leaves `form.js` unrunnable.
