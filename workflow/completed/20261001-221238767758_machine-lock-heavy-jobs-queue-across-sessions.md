## 2026-10-01 (22:12) — Machine lock: heavy jobs queue across sessions

Operator 2026-10-01: sessions sharing the 32 GB / no-pagefile machine must QUEUE for heavy jobs instead of each
counting python processes and free memory by hand (2026-09-30: two 32-worker jobs at once lost 23 composes to
MemoryError, one hung 70 min).

Built `tools/machine_lock.py` (job half + CLI) and `tools/machine_lock_file.py` (file half): one OS file lock
(msvcrt.locking on byte 0 of `serenda_heavy.lock` in the repo's COMMON git dir, shared by every worktree, untracked),
released by the OS when the holder dies -- no stale lock, no pid file. A sidecar `serenda_heavy.holder` names the
holder (label, pid, worktree, start time, command); a waiter prints it every 60 s; a record beside a free lock is a
holder that died holding it. `heavy_job(label)` context manager; `machine_lock.py run --label X -- <cmd>` and
`machine_lock.py status`. The holder exports its pid (SERENDA_HEAVY_LOCK_PID): a descendant runs inside the lock
(Q1's items run `compose.py --workers N`), a value naming no ancestor is ignored.

Wired at the outermost entry points: `tools/q1.py compose` holds it for the whole run; `tools/compose.py` holds it
for a seed batch of more than one worker (`compose_run.run_batch_held`; `_run_batch` stays lock-free). q1_guard's
budget/watchdog logic unchanged. Docs: way_of_working "Use every core", runbook S0.

Tests: tests/machine_lock_test.py 19 passed (another process holding makes this one wait; killing the holder releases
it; status names the holder and a dead holder; stale HELD_ENV lets nobody in; a holder's child passes; must-rejects:
empty label, run without a command, a missing lock dir; q1 and compose wiring by recorders). Existing q1_test,
blas_caps_test and the compose_* / publish_performance tests green. No Q1 or compose batch was run.
