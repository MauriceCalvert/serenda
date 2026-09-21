---
id: 379
slug: weave-level-tables-certify-on-the-deployment-seat
severity: medium
disposition: open
scope: weave
rules: [L030]
blocked_by: []
---

## Problem

The weaver's certified tables are meant to certify COUNTERPOINT under unbounded ranges, on a
band-cleared copy of the complex with no apex (`weave_displace.certify_complex`). Register fit is a
deployment concern, gated later (`docs/Tier3_Design/weaver_design/weaver_algorithm.md` §4, which warns
that forgetting to clear the apex "is a real bug").

`orbit` and `displacements` follow that rule. The TRANSPOSITION / TONAL-ANSWER tables do not.
`weave_entry._stmt_clean` realises the home-order statement on the complex it is handed, and
`weaver_station._levels` hands it the deployment complex, which carries the consort compass and the
plan's apex. So `level_feasible` answers two different questions:

1. **What it measures.** It answers "is the level counterpoint-clean *when each line is seated to the
   apex inside the consort compass*", not "is it counterpoint-clean", which is what its docstring and
   the design state.
2. **It can crash.** A home-order line that fits no octave of its voice's compass at the probed level
   trips `seat_to_apex`'s assert (`no compass seat for CS1@-1 in (53, 76) (F)`), where it should read
   the level as infeasible or, per the design, never ask the question.
3. **Its memo key omits what the answer depends on.** `_REPAIR_MEMO` keys on (key, metre, lines) and
   leaves out compass and apex. One process weaving the same lines under two consorts or two arcs
   reuses the first answer.

## Repro

Found by probing development entries *ahead* of the search, during finding #0376's measurement
(scratch `station_check.py`): the woven complex is built as `weave_realise` builds it, and
`entry_candidates` is drawn for each planned entry. For `compose --genre sinfonia` the probe reaches the
assert on 7 of 110 seed × draw-offset combinations:

- seed 1002, offsets 0-2 (`prize_C_1078_87` in F, CS1 at level −1);
- seed 1006, offset 0;
- seed 1013, offset 1;
- seed 1015, offset 3;
- seed 1023, offset 3.

In every one of those that was fully searched, the real search refused earlier, at the exposition. So
no compose has been seen to crash. The path is latent, not dead: an exposition that passes on such a
subject crashes the compose.

## Why its own session

The fix is a design decision with an audible consequence, not a guard:

- Certifying levels on the band-cleared complex, as the design says, changes which levels and ficta
  repairs are feasible, and so changes woven music. That goes to the ear.
- Converting the assert into "infeasible" would be a local patch that keeps the conflation of seating
  with counterpoint.

#0376 deliberately checks empty stations in search order, so that this assert is never reached out of
order.

## Operator ruling 2026-09-21

**FIX IT AS THE DESIGN ALREADY SAYS: clear RANGE first, then judge clashes on their own.**

The weaver currently merges two different questions -- "does this entry clash?" and "does it fit
the instrument's range?" -- and can crash the composer instead of refusing an entry. 7 of 110
probed combinations reach the crash; no real compose has hit it yet only because the search refuses
earlier.

Guarding the crash alone is REFUSED: it would bless as intended the very behaviour the design
document calls a bug, force the design to be rewritten to describe the merged version, and leave
the same confusion to resurface. It would also keep suppressing entry choices and accidental
repairs the music is entitled to.

Consequence, accepted: different theme entries become available, so sinfonia, invention and canon
output changes and owes one ear pass after it is built.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.
