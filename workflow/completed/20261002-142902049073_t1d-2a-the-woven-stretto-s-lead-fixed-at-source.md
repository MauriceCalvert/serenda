## 2026-10-02 (14:29) — T1d.2a: the woven stretto's lead fixed at source under the rotation law

Lane C, T1d.2a (design output/nvoice_parts/t1/design.md S18). Rotation genres only; dark for every shipped piece.

The woven stretto seats one geometry (the foundation leads), so the rotation law now takes a stretto event's lead as FIXED to the foundation: planner/entry_event_treatments.event_treatments replays treatment_for + ledger marks to state each rotating event's treatment before the leads (plan_entries asserts the replay equals the planned treatments), rotation_order/rotation_schedule take a required fixed= mapping (law loop refactored, behaviour preserved: law tests and the T1 census tests unchanged). imitative passes woven=is_woven(...).
Trio seeds 1-6: notes byte-identical; seed 3's peroration stretto now plans the bass, as the weave sounds it.
Q1 8 sets: 546 identical. Tests: rotation law (+2, one must-reject), lead plan, emitter, lead cycle: 26 green.
