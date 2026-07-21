## 2026-07-21 (15:21) — Whole-piece-aware derivation prelude: ledger + verbs + scheduler

Operator rulings 2026-07-21: the seed-variance audition FAILED the ear (no arc, no
development, no variety, too short); the follow-up texture-schedule prelude ALSO
rejected ("2 ideas... all this is a planner job"); and the fix must NOT plagiarise
BWV926 -- "make the planner whole-piece aware, borrowing and transforming previous
ideas into new ones that are related. A serious rework, not tweaking."

Corpus grounding (bach.db): 189-prelude length survey (median 162b; our-idiom class
16-48b); BWV926 bar-by-bar derivation reading VERIFIED against the DB (8/9 operator
claims exact); five-piece derivation maps (926/939/928/999/941) mined the principles:
1-5 root ideas, no new root after 0.60 of the span, 71-97% of bars derived, immediate
development, universal end-reprise, 4/5 close with a diminution density event.

Built (branch s/seed-audition):
- planner/cell_transforms.py -- transform vocabulary on GestureCell (lift_rest,
  drop_anchor, step_run, ornament_cell + invert/retrograde/augment/diminish CONSUMING
  the orphaned planner/thematic_transform.py, A007). Each verb preserves a dimension
  of its source (related, never arbitrary).
- planner/material_ledger.py -- LedgerEntry (bar, verb, source, cell, family, role,
  degree): the piece's memory; ledger_to_specs emits 1-bar spun FigurationSpecs.
- planner/derivation_scheduler.py -- composes the chain per seed off content_rng under
  the mined constraints (regions OPEN/DEV/RETURN/REPRISE; novelty gate 0.6; derived
  floor 0.7; diminution close), all falsifiably asserted.
- composition_model/prelude_derivation.py -- the Form: subject-generator pair (head +
  NEW tail-zone adapter in head_from_subject.py), full feasibility gate in ONE
  deterministic redraw loop (generalised draw_seatable_subject, now predicate-driven;
  fortspinnung updated), single home key, ONE final cadence (D017), renders through
  the existing spun engine (lead_role trades, spun_dialogue peer).
- figuration_develop DELETED (rejected concept); subdivision plumbing reverted.
- legality.yaml + formal_planner geometry + registry entries; 19 new tests green;
  lawcheck clean (only pre-existing M008 flags: fortspinnung=finding 0176,
  domain_plan byte-identical to master); fortspinnung + prelude regressions clean.

Confirming compose (predicted, then confirmed -- no surprises): 32 bars, 0 errors both
seeds; trace carries the full derivation tree (L2d lines); two roots (head b1, tail b7);
trades/dialogue/runs/recalls; literal home reprise b25; diminution close b29-30
(density 5->10); seeds differ by 452 note-rows; A005 same-seed byte-identical.
Audition bundles: d:\downloads\prelude-derivation\ (F, seeds 1000/2000). NOT yet
ear-approved; no commit (standing rule).
