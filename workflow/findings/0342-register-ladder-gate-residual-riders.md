---
id: 342
slug: register-ladder-gate-residual-riders
severity: medium
disposition: open
scope: planner.register_ladder
rules: []
blocked_by: []
---

## Problem

Split from #0337 (whose core -- the gate re-gating the pre-ladder chain -- landed with a fix +
fix-guard). These are the residual gate/ladder/ledger/canon/trace riders the 2026-08-28 review
carried on #0337; they span several mechanisms (trace routing, ladder targeting, ledger keying,
canon validation, docs) and none is part of the event-chain gate fix, so they are tracked here.

### PRIMARY -- ladder rung firings are discarded in tree mode (CONFIRMED) -- FIXED 2026-08-28

**Resolved** on `s/ladder-trace-survives`. `apply_ladder` now traces each rung via
`tracer.trace_register([...])` (the persistent `_register_lines` buffer the register footer emits in
BOTH modes), not `trace_decision` (`_lines`, which the tree replaces at serialise). Chose the
route-through-`trace_register` direction over a firing-field on R1: it keeps the ladder's own
per-rung detail (which rung, residual count) rather than a bare count, needs no signature change to
`apply_ladder`, and puts the R4 lines with the register block. **Ordering decision:** emitted at
rung time, so the R4 lines precede the R1/R2 frame lines -- a chronological refinement log before
the settled frame (documented in the code). **Label decision:** the misleading R1 `ladder/refusals
{n}` is renamed `final refusals {n}` (it counts the FINAL gated violations; the R4 lines now carry
the firing record). Doc-drift fixed same commit: `register_trace.py`'s docstring said the wrappers
push through `trace_decision` (they use `trace_register`). Fixture (E007):
`register_ladder_test.check_a_fired_ladder_trace_survives_a_tree_mode_serialise` fires the ladder
through a real `PipelineTracer` in tree mode and asserts the R4 line is in `get_output()` while a
plain `_lines` decision is NOT -- verified RED on the pre-fix `trace_decision` (the R4 line was
absent from the tree-mode serialise), GREEN after. Render byte-inert (trace file only). The riders
below stay OPEN.



`apply_ladder` logs each rung via `tracer.trace_decision("R4 Ladder rung k: ...")`
(`register_ladder.py:79`). `PipelineTracer.trace_decision` appends to `self._lines`
(`tracer_pipeline.py:76`); tree mode (`trace_tree`) REPLACES `_lines` with the tree at serialise
(`tracer_pipeline.py:83-88`, its own comment: "tree mode discards `_lines` at serialise"). The
device-schedule prelude -- the ONLY path where the ladder is LIVE (S2/S13.7) -- traces as a tree,
so every ladder rung firing is discarded from that trace. The surviving R1 line's
`ladder/refusals {n}` counts the FINAL gated violations (`register_trace.py:25`), NOT ladder
firings -- so there is no surviving record of whether/how-often the ladder fired or which rung
resolved, defeating the S4.4b rate-review requirement on the live path.

CONFIRMED at b04525ab (was SUSPECTED-major in #0337; the register R1/R2 block survives only because
it lives in the separate persistent `_register_lines` buffer -- the ladder lines do not).

**Fix direction:** route the ladder's rung lines through `trace_register` (the persistent buffer
that survives tree mode) so they sit with the register block, OR add a firing-count/per-rung field
to the R1 line that `trace_register_plan` composes. Both need a decision on ordering (the ladder
runs before `trace_register_plan`) and on the misleading `ladder/refusals` label. Ship a fixture
that asserts a fired-ladder trace survives a tree-mode serialise.

## Related unfixed riders (same review, each a concrete locus)

- **Untargeted rungs** (`register_ladder.py:67`): `apply_ladder` does `del violations` -- every
  rung transforms the WHOLE chain regardless of what violated (spec B.5 says "re-draw the
  offending field"). Coarse but functional; a deliberate re-scope, not a one-line fix.
- **Canon validation discarded** (`register_driver_step.py` `_canon_plan`): the S4.7 canon path
  runs `validate_register_plan(..., report_only=True)` and DROPS the result, then traces
  `violations=()` -- a canon-script violation would silently vanish. Pairs with #0340 (canon
  compose currently crashes before this path matters).
- **Regime tag hardwired** (`register_driver_step.py:75`): `trace_register_plan(..., regime="script")`
  is passed unconditionally, including the dark imitative path and canon; the R1 footer then says
  "[script]" for a dark plan.
- **`RegisterScript.window` event-side unimplemented** (`domain_register.py:111-125`): the docstring
  says the accessor "keys the event's side", but `onset` is only presence-checked -- it is never
  used to select a window -- and the event-bar guard hard-codes `bar_length = 1`
  (`bar_lo <= event.onset < bar_lo + 1`), wrong for any non-unit bar length.
- **`reach_bounds` ignores `SeamBound.trusted`** (`register_ledger_build.py:27`): the S12.2 B.4
  robust default (fall back off an untrusted bound) is unimplemented.
- **Ledger reach-row boundary at the barline** (`register_ledger_build.py:53`): anchored at the
  barline, not the event onset -- S10 says `bar_length` was added precisely to anchor seams to
  event onsets.
- **Doc drift** (`register_authority_specs.md` §12.1): the A2/A3 carriage table contradicts the
  domain assert the code follows (`register_events.py:51`); the code wins (vocabulary/def rule) --
  align the table.

## Impact

The primary defect is an observability gap on the live path (no correctness change today -- the
ladder still runs; only its trace record is lost). The riders are latent semantics/robustness gaps
(the `window` bar_length=1 and the ledger barline boundary become live the day a non-unit bar
length or an event-onset-keyed seam is exercised).

## Fix sketch

Triage per item; the primary (trace-discard) is the one with a clear severity claim (S4.4b
rate-review) and a fixture-testable fix. The `window` bar_length=1 hard-coding and the ledger
barline boundary are the two latent-correctness items worth doing next; the rest are hygiene/docs.
