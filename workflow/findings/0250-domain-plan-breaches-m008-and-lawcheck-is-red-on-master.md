---
id: 0250
slug: domain-plan-breaches-m008-and-lawcheck-is-red-on-master
severity: low
disposition: open
scope: src/common/domain_plan.py, workflow/tools/lawcheck
rules: [M008, E007]
blocked_by: []
---

# `domain_plan.py` is 88 statements against M008's cap of 80, and lawcheck has been red on it

## Repro

```bash
python workflow/tools/lawcheck/lawcheck_run.py src/common/domain_plan.py
```

```
src/common/domain_plan.py:1: [M008] module has 88 statements (M008 cap 80)
```

Pre-existing: the same run against the file as of `01bc6843` (before the 2026-08-01 drain
session) reports **87**. The session's single added field made it 88; the breach is not the
session's.

## Why it is filed rather than left

`lawcheck_run.py` lints only the paths given as ARGUMENTS -- the 2026-08-01 handoff records
that precise trap, because it is how `check_l025` sat written-but-unwired while reporting
clean. A module that is red whenever anyone happens to lint it, and green whenever nobody
does, is the same failure one level down: the law is enforced only by who remembers to ask.

`domain_plan.py` is also the file every planner extends. Each new span facet adds a field, so
it drifts further over the cap on a schedule, and each author sees a violation they did not
cause and reasonably declines to fix.

## What the fix is NOT

Raising `_MODULE_CAP`, or exempting the file. M008's grandfather clause already exempts
pre-2026-06-29 files; `domain_plan.py` is not one, and it should not be made one -- the whole
value of the "NEW files only" gate is that a new file starts clean and stays that way.

## Fix

Split it the way `common/constants.py` was split into `constants_figuration` /
`constants_humanisation` / … : the module is a run of frozen dataclasses (`FigurationSpec`,
`EpisodeSpec`, `EntrySpec`, `CadenceSpec`, `DramaturgicArc`, `FormalPlan`, …) and each is
independently importable. A `domain_plan_figuration.py` carrying `FigurationSpec` alone --
much the biggest of them, and the one that grows -- would take the module under the cap and
give the field-adding traffic its own home. `domain_plan` re-exports, so no importer moves.

Ship it with the lawcheck run on the split modules as the falsifier: both must be green, and
the checker must still report the pre-split file if it is restored.

## Provenance

Found 2026-08-01 during the findings drain, by linting the paths a change touched. The same
run showed `figuration_pedal.py` pushed from clean to 82 by that session's own change, which
was fixed at source in the same commit (the surface dispatch moved to the module that owns
the branch) rather than filed.
