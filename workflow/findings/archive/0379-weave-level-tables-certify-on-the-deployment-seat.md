---
id: 379
slug: weave-level-tables-certify-on-the-deployment-seat
severity: medium
disposition: implemented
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


## Resolution

**Implemented on `s/f0411-weave2` -- the design's own rule, applied where it was not: clear RANGE
first, then judge the clashes on their own.**

### What changed

`weave_entry._stmt_clean` now realises the home-order statement on `certify_complex(cx)` -- unbounded
bands, no apex, the seating centres kept -- exactly as `weaver_tables.orbit` and
`weave_displace.displacements` already did. All three of the finding's points close with it:

1. **What it measures.** `transposition_levels`, `_answer_repair`, `tonal_answer_ficta` and
   `level_feasible` now answer the question their names, their docstrings and `weaver_algorithm.md`
   sec 4 state, with no register in it.
2. **The crash is gone at its cause, not guarded.** The table never seats in a consort compass, so
   `seat_to_apex`'s `no compass seat for CS1@-1 in (53, 76) (F)` cannot be reached from it. No
   "infeasible" conversion was added -- the design's refused local patch.
3. **The memo key now carries what the answer depends on.** After the band-clear that is the
   material plus the seating CENTRES (`weave_complex.certified_seating`): moving Example A's inner
   centre from 64 to 76 takes its level table from all eight levels to none, and its level-0 repair
   from `{}` to `{1: {3: -1}}`. The compass and the apex are NOT in the key and may not be -- the
   band-clear removes them. `_ORBIT_MEMO` and the displacement `_MEMO` carried the identical wrong
   key for the identical reason and are corrected in the same commit.

`certify_complex` MOVED from `weave_displace` to `weave_complex`, its proper home: every table needs
it, and `weave_displace` imports `weave_entry`, so the level tables could not have reached it where
it was. `weave_displace` and `weaver_tables` import it from there; behaviour is unchanged for both.

### Measured

Sinfonia, seeds 1000-1011 x C/Am (24 pieces): **5 take different entry levels** (C/1000, C/1004,
C/1007, C/1010, Am/1011 -- 2 to 82 changed `.note` lines), 19 are byte-identical, and **all 24 stay
at 0 errors**. That is the consequence the ruling accepted: different theme entries become available.
The confirming seed C/1002 is byte-identical to its pre-change self.

Docs: `weaver_algorithm.md` sec 4 (the band-clear's home, the memo key) and sec 4.2 (what the level
table certifies on, with the old behaviour and its crash recorded), sec 13.
Guards: `tests/weave_level_table_test.py` (new) -- three, each with its live REJECT half: an arch
below the tessitura whose deployment seat refuses a level the counterpoint admits; a compass no
octave of a line fits, which makes the deployment seat raise while the table answers; and two
complexes alike but for a centre, which must not share a memo entry.
