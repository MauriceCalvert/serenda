## 2026-11-27 (21:38) — Overlap subject sweep stages

Use one bounded worker pool for both sweep stages. Schedule ready counterpoint jobs as Stage 1 finishes while retaining ordered ownership within each key and opening degree. The overlap tests and a two-worker resume smoke test passed.
