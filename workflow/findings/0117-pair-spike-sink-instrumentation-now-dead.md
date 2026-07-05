---
id: 117
slug: pair-spike-sink-instrumentation-now-dead
severity: low
scope: src/episode/solver_pair.py (PAIR_SPIKE_SINK, spike_cols), src/episode/episode_solver.py (PAIR_SPIKE_SINK facade)
rules: [A007]
blocked_by: []
disposition: implemented
---

# The tractability-spike instrumentation (`PAIR_SPIKE_SINK`) is dead after the 3-voice excision

## Repro / evidence

The `PAIR_SPIKE_SINK` per-call problem-dimension recorder in
`solver_pair.solve_episode_pair` (the `spike_cols` accumulation, the final
`PAIR_SPIKE_SINK.append({...})`) and its `episode_solver` facade
(`__getattr__`/`__setattr__` forwarding, the `PAIR_SPIKE_SINK` `__all__` entry)
existed to feed the v1.7 Phase-1 joint-K tractability spike. Its only consumers —
`tools/joint3_spike.py`, `tools/tractability_spike.py`, and
`src/episode/joint_tractability.py` — were deleted with the 3-voice excision
(branch `s/excise-3voice`, Stage 5). Nothing arms the sink anymore, so the
instrumentation is dead.

It is INERT, not merely unused: `PAIR_SPIKE_SINK` is `None` in production, so the
`spike_cols` are never accumulated and the pair solve is byte-identical whether
the hooks are present or not (the byte-identity guard cannot distinguish them).

## Fix direction

Remove `PAIR_SPIKE_SINK`, the `spike_cols` threading through
`solve_episode_pair`, and the `episode_solver` forwarding facade, then confirm
the byte-identity guards stay green (they must — the sink was `None` in
production). Left as a follow-up rather than folded into the excision: it is
woven through the kept 2-voice hot path, so it deserves its own focused, guarded
change rather than byte-risky surgery at the tail of the excision.

## Resolution

Removed in s/fixbatch-jul05 (2026-07-05). Deleted `PAIR_SPIKE_SINK` and the
`spike_cols` threading from `solver_pair.solve_episode_pair`, and the whole
`episode_solver` forwarding facade (the PEP-562 `__getattr__`, the
`_FacadeModule.__setattr__` + `sys.modules` reassignment, the now-unused
`import sys` / `from types import ModuleType` / `solver_pair` alias, and the
`PAIR_SPIKE_SINK` `__all__` entry). A repo-wide grep confirms no remaining
consumer (the spike tools and `joint_tractability.py` are gone). The corpus
byte-identity guard stays green (4 passed) and the 62 episode-solver tests pass,
confirming the removal is byte-identical -- as expected for a sink that was
`None` in production. Stale doc mentions of the removed consumers were trimmed in
the same change.
