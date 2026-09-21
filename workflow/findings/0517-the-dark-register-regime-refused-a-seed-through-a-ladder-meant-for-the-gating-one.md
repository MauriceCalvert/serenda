---
id: 517
slug: the-dark-register-regime-refused-a-seed-through-a-ladder-meant-for-the-gating-one
severity: high
disposition: implemented
scope: planner.register_driver_step (the ladder call site), planner.register_ladder (the rung log)
rules: [L030]
blocked_by: []
---

# A piece was thrown away because a plan nothing reads could not be proved

## Problem

`run_register_plan` ran the co-selection ladder whenever the register plan reported a violation, for
both regimes. The operator's Q1 ruling (2026-08-27, quoted in that module) splits them: *"the
figuration/prelude path is the SCRIPT regime and GATES -- a walk seam it cannot prove after the
ladder refuses at plan time (L030); the imitative path is the legacy DARK regime (no renderer reads
it) and stays report-only until its own stage."* The ladder's terminal rung throws the seed away
(`assert not entries`), so the imitative path refused on a plan **no renderer reads**.

It never fired on master only because the imitative spans had one candidate each (#0514), which makes
rung 1 -- "drop the extreme candidate" -- a no-op: `_trim` skips a span with a single candidate. Give
the DP real candidates and rung 1 becomes a global demolition, because it drops the top candidate
from EVERY span, not from the one that failed (`apply_ladder` does `del violations`; it is
violation-blind by construction).

Measured, the moment the imitative windows became the material's real extent: `invention C/1000` had
**one** unprovable row -- a 1-semitone apex breach at bar 16 -- and came back from rung 1 with
**nine** seam-reach rows, from rung 4 with more, and refused at rung 5. **Six of twelve swept
invention seeds refused the same way, every one of them composing cleanly.**

## Resolution

The ladder is confined to the gating regime: `run_register_plan` computes `scripted` before the
violation branch and calls `apply_ladder` only when it holds. The dark regime reports.

Also landed, because a report is the whole point of a dark regime and this one was illegible:

- `R4 Ladder entry: N violations -- <each named>` before the first rung fires. The rung log reported
  only what SURVIVED each rung, so the entry condition was invisible and a rung that made things
  worse read as the cause.
- Each rung line now names its residual, and the rung-5 refusal message carries it.
- `apex_supremacy` rows name the seat and what it sounds, not just the breaching top.

## Left standing, deliberately

**Rung 1 is still a global trim and the ladder is still violation-blind.** It is now confined to the
figuration path, where every span is a single bar and a global trim is closer to proportionate, and
where it has been in production since S2 without this failure. Making the rungs act on the named span
is real work with its own measurement, and it is not this stage's -- recorded here as the note the
next reader needs rather than left as a silent hazard.

**The ladder's own docstring still reads the other way** ("Rung 5 is terminal: on a committed-subject
(imitative/DCP) path a NAMED L030 plan-time refusal"). That predates Q1 and Q1 governs; the call site
says so in place.

## Tests

`tests/register_regime_test.py` (3), on a fixture that produces a genuinely unprovable plan -- without
one the checks are vacuous, which the first version of them was, and they now assert the fixture's
own unprovability so they cannot silently become so again. Falsified by reverting the guard:
`check_the_ladder_is_not_run_for_the_dark_regime` fails.
