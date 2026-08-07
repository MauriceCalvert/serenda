---
id: 0287
slug: compose-py-exit-code-is-the-fault-count-so-failure-exits-zero
severity: high
disposition: implemented
scope: tools/compose.py, workflow/runbook.md
rules: [D010, E003]
blocked_by: []
---

# `compose.py`'s exit code is the fault count, so a total failure exits 0 and a good piece exits non-zero

`tools/compose.py:183` is `def main() -> int`, it returns `total_faults` (`:240`), and `:244` is
`sys.exit(main())`. **The process exit code is therefore the number of musical faults, not a
success/failure status**, and the two meanings are close enough to be mistaken for each other while
being nearly inverted.

Measured 2026-08-06 on the seven-genre roster at `--home-key C --seed 1000`:

| genre | outcome | exit |
|---|---|---|
| `invention` | composed, 35 bars, **2 `parallel_perfect` errors** | **2** |
| `prelude` | **FAILED — close shape not found, no output at all** | **0** |
| `sarabande` | **FAILED — close shape not found, no output at all** | **0** |
| `bourree`, `canon`, `minuet` | composed, 0 errors | 0 |

**The two pieces that produced nothing scored better than the piece that produced music.** A failure
so early that no faults could be counted is indistinguishable from a clean run, and a clean run with
two parallel fifths is indistinguishable from a crash.

## How it was found, which is the argument for `high`

A session reading exit codes reported `invention exit=2` as a contradiction of a prediction and
nearly escalated it, while reading `prelude exit=0` and `sarabande exit=0` as successes — the exact
inversion above. It caught itself by reading the summary lines instead. **Any unattended use of this
tool — a sweep, a CI step, a `for` loop over seeds, a workflow — reads the exit code and gets the
wrong answer in both directions.** That is an instrument that lies, and every measurement taken
through it is suspect until it is fixed.

It also collides with the shell: an exit code is a byte. A piece with 256 faults exits 0.

## Repro

```
python tools/compose.py --genre prelude --home-key C --seed 1000 --out <dir>   # FAILS
echo $?     # 0
```

## Resolution shape

1. **Exit code becomes a status**: 0 = every requested piece was produced, non-zero = at least one
   was not. Fault counts are output, not status — they already appear on the summary line and in the
   trace, which is where a caller should read them.
2. **A fault is not a failure and must not become one.** D015 is explicit that a counterpoint error
   is logged and generation continues; making `parallel_perfect` exit non-zero would quietly promote
   a musical fault to an abort and break every legitimate compose that carries one. This finding is
   about the *status channel*, not about tightening what counts as a fault.
3. **`workflow/runbook.md`** gains a line stating what the exit code means, since the runbook is
   where an unattended caller looks first.
4. Check the sibling entry points for the same shape — `publish`, the assembly path (`:206`, `:212`
   return other values), and anything else ending in `sys.exit(<a count>)`.

## Related

- **#0286** (`hornpipe` cannot compose) — found in the same run; its repro exits 0 too.

## Resolution

Closed 2026-08-07. The exit code is a STATUS.

`tools/compose.py:248` still reads `sys.exit(main())`, but `main()` now returns
`batch_exit_code(results)` — `tools/compose_run.py:69` — which is `EXIT_OK` when every seed
produced a piece and `EXIT_INCOMPLETE` otherwise. Resolution shape items 1 and 2 both hold, and
the second is the load-bearing one: a seed carrying counterpoint errors DID produce a piece and
exits 0, because D015 logs the fault and generation continues. A musical fault was not promoted to
an abort.

The rule is named and separated precisely so it is testable without composing a piece that happens
to fault, which is what the finding asked for.

**Verified by reading the code, not by re-running the table.** The 2026-08-06 measurement table
above is now partly stale for a second reason: `prelude` and `sarabande` no longer fail with
"close shape not found" — that was #0283's missing artefact, promoted since. The table is left
standing as the record of how the defect was found.
