## 2026-10-02 (14:44) — KB3.2 the spun rotation tenure law (dark)

Lane B, worktree serenda-wt\m1w, under his /goal (2026-10-02 evening). Record: output/nvoice_parts/kb3/design.md (KB3.2 and both critique folds).

KB3.2 -- the spun `rotation` tenure law, DARK (no shipped preset names it before KB3.3):
- Measured first (kb3/events_1_24.out): a prelude's own events (block starts; migration, swell, develop, solo, pedal, spin starts) number 4-12 (median 6.5); a rotation over them makes >= 3 turns on 24/24 seeds at tenure 2, 22/24 at tenure 6 -- every part can lead.
- A Form runs a SET of tenure laws (`CompositionModel.tenure_laws`); the preset's clock chooses; device_schedule runs {period_pair, rotation}, prelude_arch {even_split}; `TENURE_LAW_ROTATION` is `LEAD_STRATEGY_ROTATION` (one law), population reference `formation_tenure`.
- `planner/spun_rotation_owner.py`: events = block starts after the first, the REALISED migration's edges, the co-run panel's first bar (none inside it); `rotation_order` (lane C's law) over them with the formation's tenure on SEED_FORM_LEAD_SALT; the realised migration FIXED to the foundation; the foundation never leads a pedal; every_part_turn HARD over the final schedule, co-run bars excluded; a 1-bar last turn traced.
- `rotation_order` gains rung 2 (S4.2): a lead that cannot continue at an event hands over before its tenure; refuses where nobody can take it or the turn would be under 2 bars; a fixed lead must be seatable. Lane C told before the edit; their `fixed=` (T1d.2a) built on.
- `planner/spun_owner_plan.py`: ONE dispatch for the Form and the plan mirror (tools/nvoice_plan_blocks).
- `device_schedule_owner`: ONE device->cause map (`block_cause`, `is_trade`) and ONE realised-migration reading (`migrated_bars`) both laws read; `held_corun` public.
- `keyboard_3.yaml`: `tenure: [2, 6]` (the keyboard class census).
- Critiques: round 1 NOT BUILDABLE (F1 a foundation pedal, M1 migration, M2 the guarantee's turns, M3 the mirror) folded; round 2 LAND WITH FIXES (the migration realised over trades only, deterministic tests) folded.
- Gate: Q1 (N2,I,X,DA,CN,B,CS,SD) note-identical, 543 files; 737 owner/law/mirror tests + 118 rotation tests passed; lawcheck clean.
- Docs: definitions.md Tenure Laws (rotation live-dark, drawn_tenure superseded), grammar.md clock/population, prelude_voices S4.4, nvoice_parts S4.1 row, planner/_readme.
- Measured risk for KB3.9 (Bob): swaps are not events, so an opening trade ground holds one lead up to ~11 bars.
