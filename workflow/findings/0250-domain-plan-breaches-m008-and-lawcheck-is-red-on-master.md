---
id: 0250
slug: domain-plan-breaches-m008-and-lawcheck-is-red-on-master
severity: medium
disposition: open
scope: src/common/domain_plan.py, workflow/tools/lawcheck
rules: [M008, L028, L029, E007]
blocked_by: []
---

# `domain_plan.py` is red on three laws (M008, L028, L029), and has been silently

## Repro

```bash
python workflow/tools/lawcheck/lawcheck_run.py src/common/domain_plan.py
```

```
src/common/domain_plan.py:1:   [M008] module has 88 statements (M008 cap 80)
src/common/domain_plan.py:56:  [L028] L028b3: arithmetic across disjoint musical units
src/common/domain_plan.py:119: [L029] hardcoded musical parameter 'contour'
src/common/domain_plan.py:132: [L029] hardcoded musical parameter 'density'
```

Pre-existing: the same run against the file as of `01bc6843` (before the 2026-08-01 drain
session) reports **87** for M008. The session's single added field made it 88; the breach is
not the session's.

## Widened 2026-08-15 — two more laws now land on the same file

The finding was filed against M008 alone. `check_l028` and `check_l029` have since shipped
and both report on this file, so it is now red on three laws. Severity raised low → medium:
one over-cap module is housekeeping, three laws on the file every planner extends is a
compliance hole with traffic through it.

The two new reds are probably **justification** sites, not code changes — but that is a
judgement no checker can make (E007), so it is the reviewer's call, and the finding must not
prejudge it:

- **line 56, L028** — `self.order[index % len(self.order)]`, the rotating-entry lead lookup.
  A modulus on an index used to select a musical value is L028's second forbidden family.
  The counter-argument is that this is a ROTATION over a voice-order list — an identity, like
  the pitch-class and diatonic-degree wraps L028 exempts — not a clock derived from a bar
  index. If that holds it wants `# lawcheck: L028 <reason>`.
- **lines 119 / 132, L029** — `contour: str = "arch"` and `density: int = 0`, both dataclass
  field DEFAULTS whose own comments say the value is seed-drawn ("the contour must depend on
  the RNG", operator 2026-06-29; "0 = legacy (no density bias)"). If the planner draws them
  per piece then the default is not the musical decision and L029 is reading the declaration
  rather than the choice — again a justification, or else drop the defaults so the field
  cannot be constructed unset. If some path DOES construct them unset and ship the literal,
  it is a real L029 breach and the draw is what is missing.

Establish which of the two readings holds for each site before writing anything. A blanket
`# lawcheck:` comment sprayed over three sites to turn the run green is exactly the laundering
L029 exists to catch.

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
