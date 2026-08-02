---
id: 0271
slug: banalyser-cannot-launch-a-workflow-by-its-committed-path-on-windows
severity: medium
disposition: implemented
scope: .claude/skills/banalyser, src/analysis/workflows
rules: [E007]
blocked_by: []
---

# The launch the banalyser skill documents is refused on Windows — the Workflow tool rejects a CRLF script before parsing it

## Repro

Measured 2026-08-02 on `master` @539686cd, following `.claude/skills/banalyser/SKILL.md` §3
verbatim:

    Workflow({ scriptPath: "src/analysis/workflows/opening.js", args: <args.json> })

```
The permission handler returned updatedInput for Workflow that failed schema validation:
  path: ["script"]
  message: "script contains control characters that would be hidden in the approval dialog"
```

The control characters are CR. Both scripts are CRLF in the working tree:

```
opening.js  14643 bytes  {CR: 202, LF: 202}
form.js     16336 bytes  {CR: 185, LF: 185}
```

Copying each to an LF file and pointing `scriptPath` at the copy launches normally — that
is how the 2026-08-02 invention banalysis was run.

## This is not a line-ending defect

The repo's policy is correct and is being followed. `.gitattributes` declares `* text=auto`
and the stored blob is LF — `git show HEAD:src/analysis/workflows/form.js` counts 0 CR
against 185 LF. `core.autocrlf` is `false`, so `core.eol` takes its default of `native`,
and on Windows a checkout therefore writes CRLF into the working tree **by design**. The
same is true of every worktree `wt.cmd` creates.

So there is nothing to "fix" in the file or in git. What is wrong is that the skill
documents a launch that cannot work on the platform this project is developed on, and
says nothing about it — an operator following it gets a message about an approval dialog,
which points at neither the cause nor the remedy.

## Why it stayed invisible

It is masked by [#0270](0270-form-js-has-shipped-unparseable-since-b9658f70.md): the same
`form.js` also could not parse, so the two faults were indistinguishable from "the
workflow does not run" until the CR rejection was separated from the syntax error. Note
the ORDER — the CR check runs in the permission layer, BEFORE the parse, so #0270 was
invisible while #0271 held. Fixing #0270 alone leaves the documented launch still refused.

## Fix direction (NOT ruled — the options differ in who owns the workaround)

1. **Pin the scripts to LF.** Add `src/analysis/workflows/*.js text eol=lf` to
   `.gitattributes`. One line, checkout writes LF on every platform, the documented launch
   then works as written. Costs nothing elsewhere: nothing reads these files as native
   text. This is the narrowest fix and the only one that removes the workaround rather
   than documenting it.
2. **Ship the LF copy from the driver.** Have `analysis/run.py` phase 8 emit an LF copy of
   each workflow script beside `args.json` and name it in the payload, so the skill points
   at the run directory. Robust to any future line-ending drift, but it puts a build step
   in front of a file that is already committed and correct.
3. **Document it only.** State the constraint in SKILL.md and leave the operator to make
   the copy. Cheapest, and wrong: it makes every future banalysis carry a manual step whose
   omission produces an error message about dialogs.

Option 1 is the obvious one and 2 and 3 are recorded so the choice is visible; it needs an
operator ruling because `.gitattributes` is repo-wide policy and #0270's own history shows
what a silent exception to that policy costs.

## Resolution

**OPERATOR RULING 2026-08-02: option 1, scoped to the package —
`src/analysis/workflows/*.js text eol=lf`.**

Scoped to the directory rather than to `*.js` deliberately, and the rule carries that
reason as a comment: the constraint is not *"JavaScript needs LF"* but *"this consumer
refuses CR"*. A future `.js` elsewhere in the tree carries no such constraint, and a
repo-wide `*.js eol=lf` would assert one it does not have. Nothing falls through the crack,
because a workflow script has nowhere else to live — the engine resolves them from this
package. (Today the two rules select the same set: the repo tracks exactly two `.js` files,
and both are workflow scripts.)

**The working tree needed renormalising, which the attribute alone does not do.** Adding
`eol=lf` governs future checkouts; the files already materialised stay CR until re-written.
So: `git add --renormalize src/analysis/workflows/`, delete both files, `git checkout --`.
Verified after: `form.js` 16,153 bytes CR=0 LF=185, `opening.js` 14,441 bytes CR=0 LF=202.

**The guard is a SEPARATE gate from #0270's, and must be.** The permission layer refuses
control characters *before* the parse, so a parse check cannot catch this — node accepts CR
without complaint. `tests/analysis/workflow_parse_test.py` therefore grows
`CheckWorkflowScriptsAreLaunchable`, which carries no `node` skipif because it needs none:

* `check_shipped_scripts_carry_no_control_characters` reads the FILESYSTEM, not git. That is
  the load-bearing detail — the blob was always LF, and it was the working tree that
  carried CR, so any check reading `git show` would have passed throughout the outage.
* `check_the_control_char_gate_rejects_crlf` is the falsifier (E008): the gate must return
  true for `b"...\r\n..."` and false for LF+TAB, so a gate that accepts everything fails
  its own test.

Seven checks pass in the file; lawcheck clean.
