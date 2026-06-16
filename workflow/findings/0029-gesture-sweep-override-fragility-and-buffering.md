---
id: 29
slug: gesture-sweep-override-fragility-and-buffering
severity: low
scope: tools/gesture_sweep
rules: []
disposition: implemented
blocked_by: []
---

# gesture_sweep.py is fragile to a mutating live tunables file and block-buffers its progress, so a long sweep gives no visibility and can crash mid-run on a bad override copy

## Repro

A full-brief sweep (`python tools/gesture_sweep.py --brief briefs/full.yaml
--out workflow/gesture_sweep_full.md`, #0028 work, 2026-06-16) hit two
distinct robustness failures:

1. **Override copies under `output/gesture_sweep/` were lost / inconsistent
   mid-run.** `_write_override(bias)` snapshots the live
   `data/rules/sg_tunables.yaml` to `output/gesture_sweep/tunables_b{bias}.yaml`
   and feeds it to each probe subprocess via `SERENDA_SG_TUNABLES`. During
   the run, `tunables_b0_0.yaml` went missing after the first probe used it
   (seeds 7/13/99/2026 all died `AssertionError: sg_tunables.yaml not found:
   ...tunables_b0_0.yaml`), and a later `tunables_b1_0.yaml` was missing the
   `oscillation_penalty` key (`assert_r014_ordering` -> `SG_PENALTY_TIERS
   lists 'oscillation_penalty' but sg_tunables.yaml has no such key`).

2. **The orchestrator block-buffers stdout.** Run with stdout redirected to
   a file, the per-probe progress lines (`b=.. seed=.. selected=..`) do not
   appear until the process exits, so a ~25-minute sweep looks hung. This
   actively misled the operator into thinking the run had stalled.

## Cause

(2) is plain: `print()` to a pipe is block-buffered; the tool never flushes
and is not run with `-u`.

(1) is the tool trusting two things it does not control. `_write_override`
reads the live tunables with no validation and writes into a shared,
non-isolated scratch dir (`output/gesture_sweep/`). The run coincided with
concurrent activity on the shared checkout (a mid-session `git reset` and
in-flight #0029-class knob edits to `data/rules/sg_tunables.yaml`), so a
snapshot taken at the wrong instant captured a partial/inconsistent live
file (the missing `oscillation_penalty` is exactly the dead-knob field
#0005/§knob-cleanup churns). The vanished `tunables_b0_0.yaml` points the
same way: something outside the tool mutated the scratch dir between
probes. Root cause of the deletion was not conclusively isolated, but the
tool is fragile to it either way.

## What this finding asks

1. Run probes with unbuffered/flushed stdout (`-u`, or `flush=True` per
   probe line) so a long sweep shows live progress.
2. Make each override copy self-validating before it is handed to probes:
   after writing, load it through the same `sg_constants` / `assert_r014_ordering`
   path the probe will use, and fail fast at orchestrate time with a clear
   message naming the override -- not 30 opaque per-probe crashes.
3. Isolate the scratch: write overrides to a per-run temp dir (or assert
   the file still exists + hashes as written immediately before each probe
   launch), so external mutation of `output/gesture_sweep/` cannot silently
   break a probe.
4. Cap retries for the diagnostic. A probe only needs to know WHETHER a
   gesture renders, so it can tolerate fast-fail; `generate()`'s full
   `MAX_PAIR_ATTEMPTS = 30` substitution budget (load-bearing for the
   pipeline -- see #0030) makes an infeasible seed burn ~4 min before it
   raises (e.g. `briefs/full.yaml` seed 13 at bias 0.5). Give the probe a
   low attempt cap (parameterised, NOT a change to the production constant)
   so a sweep does not spend minutes per dead seed. This is a tool-side
   speed knob only; the pipeline retry count is out of scope here (#0030).

## Severity

Low: the tool is a diagnostic, not the pipeline, and the meaningful bias
blocks (0.5, 1.0) still completed (bias 0.0 carries no gesture data). But
the failures are silent-ish and wasted a long run, so the tool should not
be trusted as an unattended audition workhorse until fixed.

## Resolution

All four asks implemented in `tools/gesture_sweep.py` (2026-06-16):

1. **Live progress.** Probe subprocesses launch with `python -u`
   (unbuffered) and every orchestrator progress line uses `flush=True`,
   so a redirected sweep streams `b=.. seed=.. selected=..` as it runs
   instead of dumping at exit.

2. **Self-validating overrides.** `_write_override` now re-reads the copy
   it wrote and runs `_assert_override_consistent`: the key set must
   match the live tunables exactly (no partial snapshot), the bias must
   be recorded, and `assert_r014_ordering` must pass — the SAME guard the
   probe's `sg_constants` import runs. An inconsistent override fails
   ONCE at orchestrate time with a message naming the file, not as N
   opaque per-probe crashes.

3. **Scratch isolation.** `_write_override` returns `(path, sha256)`; the
   orchestrator asserts the override still exists and hashes to that
   digest immediately before each probe launch, so external mutation of
   the shared `output/gesture_sweep/` dir fails fast with the cause
   named rather than silently feeding a probe the wrong file.

4. **Diagnostic retry cap.** `generate()` gained an optional
   `max_attempts` (default None → the production `MAX_PAIR_ATTEMPTS`, so
   the default path is byte-identical and #0030's load-bearing budget is
   untouched). `gesture_sweep.py --max-attempts N` threads a low cap to
   each probe so a dead seed fast-fails instead of burning ~4 min. Cap
   semantics documented: because the lowest-index passing pair always
   wins, any cap ≥ a feasible seed's first success yields the identical
   pair; only seeds whose first success lies beyond the cap are reported
   infeasible.

**Falsifiable tests.** `tests/gesture_sweep_test.py` feeds
`_assert_override_consistent` each malformed shape (non-mapping, missing
key, extra key, wrong bias) and asserts it rejects, plus a round-trip
digest check. `tests/sg_generate_test.py` adds
`check_generate_rejects_zero_max_attempts` and
`check_generate_honours_max_attempts` (every attempt forced to fail →
gives up at the cap, not 30). Full suite green; one capped probe run
end-to-end (Freude C 42, `--max-attempts 5`) returns valid JSON.

The two tooling caveats this finding shares with #0028's notes are now
both covered here; #0030 (seed-13 infeasibility) remains its own finding.
