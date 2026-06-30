# melody_debugging — debugging methodology (don't flounder in code)

A binding method for diagnosis. The failure mode it forbids: poking at code, re-running,
guessing, "fixing" symptoms downstream. Diagnosis is **hypothesis-driven, single-run, and
trace-based** — and it is only possible because generation is deterministic (A005).

## The law of the single instrumented run

> When you suspect a fault, do not add one print, rerun, add another, rerun. **Blanket the
> suspected path with structured instrumentation in ONE pass, run once, and read the whole
> picture.** Generation is byte-reproducible per seed (A005), so a single run is authoritative.

Edit-and-pray loops and one-print-at-a-time are both banned: they waste runs and never build a
complete picture. One well-instrumented run beats ten blind ones.

## The method (six steps)

1. **Reproduce deterministically.** Pin the exact `(brief, seed)` that produces the fault. The
   engraved `.note` is byte-reproducible, so the repro is stable — you are not chasing a moving
   target. If the fault is not reproducible, that is the first bug (find the nondeterminism;
   suspect RNG outside the planner, set iteration, or wall-clock — A005).
2. **State a hypothesis before touching code.** Write down what you think is wrong and *where*
   (which stage, which voice, which bar). A hypothesis makes the instrumentation targeted and the
   result falsifiable. No hypothesis -> no edit.
3. **Instrument to pinpoint in one run.** Add targeted trace emits at every decision point along
   the suspected path — inputs, outputs, the branch taken, the chosen value, the rejected
   alternatives. Prefer the existing tracer (D003: the trace must debug without source); add
   temporary prints only where the tracer does not reach. Label every emit so the single run's
   output localizes the fault to a line and a value.
4. **Read the trace; confirm or refute.** The one run either confirms the hypothesis (you now
   know the exact line + value) or refutes it (form the next hypothesis — do not start editing).
   Use the 1-based bar notation the project uses so the trace maps to what the ear heard.
5. **Fix at source.** Correct the generator/planner that produced the wrong value (D008: no
   downstream fix; X-anti-patterns: no post-realisation patch, no fix loop, no separate fix pass).
   A symptom fixed downstream is a new bug. Then remove the temporary instrumentation; if a trace
   line is generally useful, keep it as a permanent labelled trace (D003), not a stray print.
6. **Lock it with a regression test.** The bug becomes a falsifiable fixture (E007): a test that
   fails on the old (broken) behaviour and passes on the fix. For the melody core this is usually
   a negative-technical or negative-musical fixture (E004) added to the relevant `*_test.py`.

## Tools and what each is for

- **Seed determinism (A005)** — makes step 1 possible; one run is authoritative.
- **The tracer (D003)** — the primary instrument; emits the decision trace without needing a
  debugger or source. Extend the melody core's trace to show the seed-drawn architecture: head
  chosen, contour + register offset, the planned per-bar register trajectory
  (`plan_register_trajectory`), the goal skeleton seated on it, density / per-bar rhythm, and the
  fill decisions, so a single run explains "why this bar sits where it does." A born-in-compass
  failure is not a trace mystery: the single-exit `assert_in_range` on `render_melody_core` names
  the offending note and voice range, pointing straight at the register seating to fix at source
  (never fold/clamp — L003/L025/D008).
- **The byte-identity guard** — bisects a *regression*: when output changed and should not have,
  the guard says which input drifted; with one-auditionable-change-per-commit, `git bisect`
  against the guard finds the offending commit cheaply.
- **The lawcheck suite** — catches law breaches at commit time so they never become runtime
  mysteries.
- **The `.mid` audition** — the ear localizes a *perceptual* fault to a bar/phrase; convert the
  ear's "bar 6 sags" into a hypothesis (step 2), then instrument that bar's generation.

## Anti-patterns (forbidden)

- **Edit-and-pray:** changing code to see if the symptom moves. (No hypothesis, no trace.)
- **One-print-per-run:** discovering the path incrementally across many runs instead of one
  instrumented pass.
- **Downstream "fixes":** patching the rendered surface instead of the generator (D008/X001/X002).
- **Chasing a non-deterministic repro:** debugging output that varies run-to-run without first
  finding the nondeterminism (A005 says the engraved layer must be reproducible).
- **Debugging the executor for a planner bug:** the value was wrong before it reached the
  renderer; instrument upstream (D002: constraints propagate upward; the cause is up-stream of
  the symptom).

## Why this belongs to the melody work

Stages 1-2 are tuned by ear, and "the bar sags / the line wanders" is a perceptual report, not a
stack trace. This method converts that report into a deterministic repro + a single instrumented
run + a source fix + a regression fixture — so tuning the melody core is disciplined diagnosis,
not flailing. See [melody_implementation_plan](melody_implementation_plan.md) for where each gate
turns an ear verdict into a hypothesis.
