# Handoff: reconsider D013? (Sérenda, after the Phase S waiver + funnel work)

> **SUPERSEDED 2026-06-15 (#0027, #0028).** This handoff predates the
> approved "affect-owned gesture admission" design. `gesture_gate_waivers`
> is deleted; its tuning recommendation below is moot. D013 was kept HARD
> (the design's ruling); the line-span hard reject became a relaxable
> solve cost. The residual "gestures hit D013 in the statement walk"
> question is now tracked as finding #0028. Kept for historical context.

Paste the prompt below into a new chat to continue. It is self-contained.

---

You are working in the Sérenda repo (baroque counterpoint engine, OR-Tools
CP-SAT). Read in full before doing anything: docs/Tier1_Normative/laws.md
(esp. D010, D013, D012, R015, D015); src/subject_generator/generate.py,
solver.py, subject_checker.py; src/checker/piece_checker.py;
workflow/completed.md (top entry, 2026-06-15); workflow/gesture_sweep.md;
and findings 0021, 0025 under workflow/findings/. Recent work is on branch
`claude/gesture-funnel` (gesture gate waivers + survival funnel +
retry-parallel speedup); it is local and unpushed.

## First question: should we reconsider D013?

Before any other work, investigate and give me a recommendation on this,
with evidence -- do not start changing things until we have discussed it.

WHY WE ARE ASKING. We just sped up subject generation as far as exact-
output parallelism allows (~1.3-2x, GIL-bound; see the 2026-06-15
completed.md entry). Profiling showed the dominant cost is NOT one
expensive solve -- it is that `generate()` runs the ENTIRE subject+CS
pipeline 2 to 10+ times per subject. Each attempt produces a complete
pair, then the D013/R015 common-offset statement walk in `generate()`
(via `_pair_statement_faults` -> `checker.piece_checker.check_piece`)
rejects it for intrinsic parallels/unprepared dissonance, and the
generator retries on a fresh derived seed until one passes. The ~1-minute
subjects are simply the ones that need the most retries. So D013 rejection
rate is the root driver of latency.

This sits in tension with **D010 ("guards detect, generators prevent")**:
today the generator does NOT prevent D013 faults -- it emits faulty pairs
and a guard rejects them post-hoc, then we re-roll. That is a detect-and-
retry loop, which D010 says we should not rely on. So the question is
genuinely a design question, not just a speed hack:

- Why do so many generated pairs carry intrinsic parallel-perfect /
  unprepared-dissonance faults in their canonical statement alignment?
  (The cheap internal PR-011/012 attack-sampling gate passes them; the
  D013 common-offset walk -- which checks sustained-vs-attack offsets the
  attack gate misses -- catches them.)
- Should the generator PREVENT these (push the D013 common-offset check,
  or a sufficient proxy, into the CS solver / pair gate so attempt 0
  usually passes)? That would cut latency directly AND honour D010 -- but
  it changes which subjects are selected (a re-audition), so it is your
  call, not mine to assume.
- Is D013 itself correctly scoped (D012 cadence-scoping, R015 severity
  tiers), or is it rejecting pairs it should tolerate as warnings?
- Concrete datapoint: in the gesture funnel, `triadic_wide_4` reaches
  selection but ALWAYS renders with 1 hard fault -- worth understanding
  alongside the D013 retry behaviour.

Deliver: a short written analysis of the D013 rejection rate (instrument
`generate()` to count attempts and the fault kinds that cause each
rejection, across the five batch seeds and a couple of waiver configs --
real data, not guesses), the D010 tension, and a recommendation: leave
D013 as a retry gate, move it into prevention, or re-scope it. Then stop
and let me rule before implementing.

## Standing context / open items (after you have my D013 ruling)

- `gesture_pool_bias` is committed at 0.5 (operator-ruled), `gesture_gate_
  waivers` at [] (empty == byte-identical v8). The 2026-06-15 audition
  recommendation: put `characteristic_leap` (or `both`) to the subjects-
  tab audition; NOT `tonic_cap`. No default has been moved.
- Several gestures die at the strong-beat chord-membership gate (e) by
  design -- that is the bridge to the suspension work, gate (e) intact.
- Bigger speedup than retry-parallelism needs either across-subject
  parallelism (embarrassingly parallel, scales to the 48-core box, exact
  output -- a batch/lab-driver change) or the D013 prevention above.
- Pre-existing tracker breakage: duplicate finding id 24 (committed
  `0024-episode-follower-...` and untracked `0024-zeroed-gesture-...`)
  makes `validate.py`/`todo.cmd` assert; renumber the untracked one to
  0026.
- Honour the binding laws: A001/A003/R014 (relaxation is data), A005 (rng
  order), D010, D015, L002, L016, L019, L022. Keep byte-identity as the
  regression gate for any change that claims to preserve v8 output.
