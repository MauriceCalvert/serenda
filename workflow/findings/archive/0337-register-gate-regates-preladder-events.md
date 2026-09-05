---
id: 337
slug: register-gate-regates-preladder-events
severity: medium
disposition: implemented
scope: planner.register_driver_step
rules: []
blocked_by: []
---

## Problem

After `apply_ladder` repairs a plan, the driver re-gates it against a ledger rebuilt from the
**pre-ladder** events while the returned script carries the **post-ladder** events — so a rung-2
or rung-3 repair is undone at the gate and the validator mixes two event chains.

Mechanism (all confirmed at 8b42434c):

1. The ladder mutates the event chain: `_rung_breath` (`src/planner/register_ladder.py:43-47`)
   inserts `entry` events at span boundaries; `_rung_exchange` (`:50-51`) drops exchanges.
   `events_now` is carried across rungs, and the residual is proven against
   `build_seam_ledger(..., events=events_now)` (`register_ladder.py:75-78`). The returned script
   carries `events_now` (`assemble_script`, `register_script_solve.py:103`).
2. `run_register_plan` then rebuilds the gating ledger from the ORIGINAL pre-ladder `events`
   (`src/planner/register_driver_step.py:68`) and gates `report_only=False` on the figuration
   path. A seam that rung-2's inserted entry excused inside the ladder is re-judged as an
   unexcused violation at the gate; conversely the gate's event view no longer matches the
   script it certifies.

Found by the 2026-08-28 multi-agent adversarial review (0db021cf..8b42434c); CONFIRMED by an
adversarial verifier.

## Repro

Latent today: the ladder fired 0 times on the Bb 1-24 battery (§13.8), so the two event chains
are currently always identical. Live the first time a walk violation triggers rung 2+: construct
a plan whose walk placement violates a reach row that rung-2's inserted `entry` excuses — the
ladder proves the residual clean, then the driver's re-gate judges the same seam against the
pre-ladder ledger and throws (or, worse, passes on a chain the script no longer carries).
The missing per-rung fixtures (#338) are why no test currently reaches this state.

## Coverage

No test drives `run_register_plan` through a firing ladder (see #338).

## Impact

The Q1 hard gate — the campaign's central safety property — silently certifies against the
wrong event chain the moment the ladder does its job.

## Fix sketch

Gate against the ledger built from the script the ladder returned (its own `events`), i.e. reuse
the ladder's final `build_seam_ledger` result or rebuild from `script.events` — single source of
truth, one event chain end to end.

## Riders (gate/ledger/ladder subsystem, drain in the fixing session)

- `register_ladder.py:79` — rung firings are logged via `trace_decision`, which tree mode
  discards on the only path where the ladder is live (device-schedule prelude), defeating the
  §4.4b rate-review requirement. SUSPECTED major (reported by the solver reviewer, not
  adversarially verified — confirm before fixing).
- `register_ladder.py:67` — rung transforms are untargeted and the `violations` input is
  discarded (every rung transforms the whole chain regardless of what violated).
- `register_driver_step.py:167-170` — canon path: §4.7's "OK-by-exemption named verdict" is
  unimplemented; the validator's report-only result is discarded and the trace hardwires
  `violations=()`, so a canon-script violation would silently vanish.
- Regime tag `"script"` is traced unconditionally, including the dark imitative path and canon;
  the trace footer still says "(S1, dark)".
- `src/common/domain_register.py:111-125` — `RegisterScript.window()`'s "keyed to the event's
  side" clause is unimplemented (onset is presence-checked only, never used), and the event-bar
  guard hard-codes `bar_length = 1`.
- `src/planner/register_ledger_build.py:27` — `reach_bounds` ignores `SeamBound.trusted`
  (§12.2 B.4 robust default unimplemented).
- `src/planner/register_ledger_build.py:53` — ledger reach-row boundary anchored at the barline,
  not the event onset (§10 says `bar_length` was added exactly to anchor seams to event onsets).
- Spec §12.1's A2/A3 carriage table contradicts the domain assert the code follows
  (`register_events.py:51`) — doc drift, align the table.

## Resolution

The post-ladder gating ledger is now built from `script.events` -- the event chain the ladder
RETURNED -- not the pre-ladder `events` (`register_driver_step.py`, the rebuild inside
`if violations:`). One event chain end to end: a seam that a rung-2 breath excused inside the
ladder is judged against the same excused chain at the gate, never re-condemned.

**Fixtures (tests/register_ladder_test.py):**
- `check_run_register_plan_gates_the_post_ladder_chain_not_the_pre_ladder_events` -- the driver-level
  FIX-GUARD. A tight-continuation / loose-entry bound (monkeypatched `reach_bounds`) fires the
  latent ladder to rung 2; `run_register_plan` must gate the breath-mutated script clean. Verified
  to FAIL on the old code (it raised `register plan is not provable (gating): ['reach v1 bar 2:
  7 > 1 (continuation)', ...]` -- the pre-ladder chain re-condemning the excused seams on the
  figuration path where `report_only=False` raises) and pass on the fix.
- `check_rung_2_breath_resolves_what_rung_1_cannot` -- the S4.4b per-rung transition fixture
  (#0338 item 1, rung 2): rung 1 (trim) leaves residual, rung 2 (breath) clears it, breaths enter
  the chain.
- `check_gate_uses_the_ladders_returned_event_chain_not_the_pre_ladder_events` -- pins the
  invariant: the pre-ladder ledger re-judges the excused seams (non-empty), the returned chain is
  clean.

**Latency:** the prelude seed-1000 compose is byte-identical (0 errors) -- the ladder fires 0 times
on real preludes, so the fix is inert today and becomes live the first time a walk violation
triggers rung 2+.

**Riders NOT drained -- split to #0342** (each a distinct mechanism, none part of the event-chain
gate fix): the CONFIRMED tree-mode discard of the ladder's rung-firing trace (was the SUSPECTED-
major rider; confirmed here -- tree mode replaces `_lines`, the R1 `ladder/refusals` counts final
gated violations not firings), plus untargeted rungs, the discarded canon validation, the hardwired
"script" regime tag, `RegisterScript.window`'s unimplemented event-side + `bar_length=1` hard-code,
`reach_bounds` ignoring `SeamBound.trusted`, the ledger barline (not onset) boundary, and the §12.1
carriage-table doc drift. The remaining #0338 fixture debt (per-rung rung-3, carrier thread, Q1
red-gate) stays with #0338.
