# Way of Working — Sérenda

The adopted method for changing this system without whack-a-mole (operator-approved
2026-07-17). A living contract; refine as needed.

## The diagnosis this fixes

Claude's default failure mode here is **substituting feedback for understanding**:
edit → run the composer → read the fault list → edit again. In a system whose real
objective (does it sound like good music?) cannot be perceived by Claude, that loop
optimises the *checker* — a floor, not the goal — as a proxy. Baroque voice-leading
is a tightly coupled constraint space, so every local tweak (a seat, a clamp, a
voicing octave) moves three other things: whack one mole, another pops. The loop
*feels* productive (a fault count dropping) while converging on something
checker-clean and musically arbitrary. Three one-hour sessions were lost this way.

**Root cause:** this is a musical-analysis task with a small coding tail, worked as
if it were a coding task with a musical flavour.

## The one rule

> **Do not run the composer to find out what a change does. Run it once to CONFIRM
> what you already predicted. A surprising result is a full stop — a surprise means
> you did not understand, and the cure is understanding, not another run.**

This forbids the entry move to whack-a-mole (the reactive tweak-and-recompose). If
you cannot predict the musical result of a change on paper, you are not ready to
write it — go read the corpus (`corpus/*.db`; for Bach the frozen artefacts
only, since `bach.db` is retired read-only provenance — canonical_corpus_spec.md §12)
and the code until you can.

## The loop (in order)

1. **Understand.** Analyse real baroque (the corpus DB is ground truth) and the
   existing architecture until you can *predict* the output and justify it. Analysis
   is the deliverable; code is a transcription of a settled design. Proceed straight
   into the change once you can predict it — no mid-work approval step; the method
   itself is the guardrail, and the hard stops below catch a wrong design fast.
2. **Implement once**, canonically (CLAUDE.md coding rules).
3. **Verify once.** Compose/check is a single confirmation gate, not a loop. A
   verification failure means the *design/analysis* was wrong → return to step 1,
   never a parameter tweak.
4. **Quality is judged by BOB** (operator ruling 2026-09-21: *"for everything that
   needs my ear, i delegate to bob"*) — a blind read of the `.note`, judged on few,
   principled candidates and answered in words that change the *design*. Not by Claude
   minimising a metric it cannot hear, and no longer by blocking on the operator.

   This SUPERSEDES "quality is judged by ear, by the operator" as the gate. It does not
   make Bob the taste authority by fiat — the operator may still overrule anything, and
   `catalog.md`'s older split (Bob rules correctness, the operator rules taste) records
   where the line used to sit. What changed is that a Bob refusal now ENDS a change and a
   Bob pass now RELEASES it, with no wait. **Since 2026-10-07 only a BLOCKER refuses** (§ *Out
   of the rut*): Bob grades every fault, and a FLAW never ends a change.

   **Bach precedent overrides Bob** (operator 2026-09-30: *"if bach does it and that's the
   only problem, override bob. bob is not infallible"*). A refusal whose every named fault is
   something Bach writes -- SHOWN from the corpus (data/mined first, canonical.db second), never
   argued -- does not end the change. A fault the pre-change material carries too is inherited
   (runbook §5), not introduced. The measurement goes on the record beside Bob's sentence, and
   any named fault that is neither Bach's nor inherited still ends the change.
   **Universal** (operator 2026-10-02: *"Bach overrides Bob universally, if demonstrated"*):
   the override applies wherever Bob is consulted -- a gate, a blind preference read, a design
   critique -- and fault by fault: each named fault Bach demonstrably writes is discounted, and
   only the remainder counts. "Demonstrated" means shown from the corpus, never argued.

   **THE ONE THING BOB CANNOT DO: Bob reads NOTES, not audio.** He is blind to timbre,
   to mix balance, to the felt speed of a render and to anything that lives in the sound
   rather than in the notes. A question of the form *does this patch sound right*, *is
   this hand too loud*, *is this tempo plodding* cannot be delegated to him — not because
   of authority but because the instrument cannot take the measurement. For those, build
   to the measurement, DELIVER the render to `d:\downloads\serenda\` anyway, and do not
   block: the operator vetoes asynchronously if he disagrees.

## Out of the rut (operator rulings 2026-10-07)

**The diagnosis** (the operator, 2026-10-07: *"compose. find a single fault. fix it. recompose. new fault. repeat. this
is whack a mole ... i suspect that what bob calls an error is often something technically imperfect but perfectly
acceptable"*). Over 2026-09-30 to 10-07 the log held 225 entries: 88 mention a refusal and 22 a pass. The survey
(`workflow/survey_2026-10-07_constraints.md`) found the same mechanism in every lane. A fault Bob named in one bar
became a hard veto in a generator, almost always a kind the checker itself rates a WARNING and Bach writes. The
generator's search starved and refused, or escaped through the one unguarded dimension, and the escape was the next
fault (toccata S6e.5: a parallel fifth refused, so the alto leapt a seventh and the runner lost its room). Three rules
end it:

1. **Bob grades** every fault BLOCKER, FLAW or TASTE (`workflow/bob.md`). Only a BLOCKER refuses. A FLAW is logged,
   and fixed only as a cause recurring across a few seeds. TASTE goes to the operator.
2. **Generators are hard only on checker ERROR kinds and playability.** Every checker WARNING kind is a COST in the
   search, ranked, never a veto, filter or assert. A search never completes greedily past a budget (operator
   2026-10-08: greedy completion is a fallback, illegal): a dead end is root-caused and fixed at its cause, and a search
   returns only a COMPLETE result it found, its costs traced, never one with a checker ERROR. Veto-or-cost is read from the checker's own verdict
   (`checker/fault_cost.py`: `hard`/`cost` over `check_piece`'s faults, `is_hard_kind` over a raw predicate's), one
   authority (L017), never re-listed per module. A rule a listener named is a cost unless it is an ERROR kind,
   playability, or an explicit operator ruling.
3. **Fix causes, not instances.** A change is judged on a FEW seeds composed at once (in parallel), their faults
   grouped by cause. One fix per cause that recurs across seeds, or per BLOCKER. A single seed's FLAW is logged and
   left.

**The ear sooner:** a piece with zero checker errors and no BLOCKER is delivered to `d:\downloads\serenda\` for his
ear. His one sentence on the toccata ("weak and lacks body") moved T1 further than four Bob rounds.

## Hard stops (any one ends the attempt; report and re-analyse)

- The first **follow-on fault** — a fix that spawns a new fault. That is the
  coupled-space signal; the design is wrong.
- The **second recompose** on the same change.
- A **surprising** compose/check result (per the one rule).
- Catching yourself reaching for a generation *knob* (seat, band, clamp, octave
  count, weight) to make a reported fault go away.
- **A change that IMPROVES less than 2% of notes — E011.** The improvement is the ear's, but
  the cheap screen is not: compose the same seeds before and after in the same checkout (the
  patch recipe, never `git stash` in a worktree) and diff the `.note` files. A change cannot
  improve a note it does not move, so **under 2% MOVED it is refuted outright** and never
  reaches the ear; at or above, the screen has said nothing and Bob still decides. Take it
  before reporting a metric gain, not after someone asks. Three of six pieces bit-identical is
  not a small win, it is no win, and every gate can be green while it is true.
  **Unless a LISTENER named the fault** -- then the bar does not apply and you fix it however few
  notes it touches (ruled 2026-09-22). The test is PROVENANCE, not size: a measured gap nobody has
  heard needs 2%; a fault Bob or the operator named needs none.
- **One failed attempt against a STRUCTURAL WALL** (operator 2026-10-02: *"After one failed
  attempt against a structural wall, abandon it"*). A wall is a limit set by the architecture or
  by a standing ruling: a fixed panel length, a root-anchored seat, a rule that forbids the obvious
  cure. It is not a tunable fault. When the first attempt fails AT the wall, abandon the line:
  record the wall in the stage's record and the log, and MOVE ON to the next item. Do NOT ask
  the operator (2026-10-02: *"after one failed attempt, give up, don't ask me, move on"*). No
  second design, no variant probes, no question parked on him. (2026-10-02: the key plan ran three designs at one wall, and the
  N=3 register ran five probes plus a dry-run at another, before this rule.)

When a stop fires, the correct output is a written diagnosis and a question to the
operator — **"I don't understand X yet"** or **"the analysis says this is hard
because Y"** — not a fake win.

## When you find an issue (operator rulings 2026-08-03 and 2026-09-21)

Discovering a defect mid-work is normal; it must neither derail the change in flight
nor be laundered into a queue entry. The old default — file a finding — turned every
workstream into a backlog of its own bugs, and the operator ended it twice.

**2026-08-03:** *"don't file findings, we're drowning in them. when you get to a
suitable state, solve your problems before continuing."*

**2026-09-21, because it came back:** *"fix things before creating findings. a finding
is justified only if it involves design work that absolutely requires its own session.
always ask before creating a finding."* The measurement that provoked it: the open
queue went 9 → 68 in eight days and **never fell once**, against 13 open on the day of
the first ruling and an all-time high before then of 29. Filing ran at 2.25 new
findings per closure, and 24 of the 26 filed over 09-20/09-21 were filed BY a session
already working a named finding — the forbidden case, at scale.

**The default is FIX, not file.** In order:

1. **Fix it, if it is in reach.** A defect you can repair correctly, now, inside the
   change in flight is repaired — not written down. This reverses the old step 1 for
   the common case, and it is the point of the 2026-09-21 ruling.
2. **If it is not in reach, write a summary analysis** — what is wrong, the evidence
   (repro, measurement, bar numbers), the suspected root, what else it touches. A
   paragraph of diagnosis, not a fix. It goes where the work lives (the campaign or
   design doc under `docs/Tier3_Design/`) and onto the session's **outstanding list**.
   A mid-flight side-fix of something you do NOT understand is whack-a-mole, and the
   hard stops above still govern.
3. **At the next clean state, drain the list, then resume.** A clean state is a natural
   seam — the change is complete, its targeted tests are green, the pipeline has been
   run and read, nothing is half-done. At that seam every carried issue is fixed
   *before* the next piece of work begins: solve your problems before continuing.

**When a finding is justified, and it is rarer than it looks.** One test, and it is
narrow: *does this require DESIGN WORK that absolutely cannot be done inside any other
session?* Not "it is out of scope" — that is what the outstanding list is for. Not "it
has a clean repro" — a repro is a reason to fix it. Not "it needs the ear" — that is
`assignee: operator` on work that already exists, or a line in the log. A finding is
for a problem whose ANSWER is not yet known and whose analysis is a session's work.

**ALWAYS ASK before creating one.** Not after drafting it, not while filing it: ask,
say what you would file and why it cannot be fixed or carried, and wait. A finding
filed without asking is a violation of this rule whatever its merit.

An issue that **blocks** the change in flight is not an outstanding issue at all — it
is the change. A hard stop has fired; re-analyse (step 1 of the loop).

**The invariant:** the outstanding list is empty at the commit gate. Anything still on
it must by then have become a fix, or a finding the operator approved; it may not
merely persist.

**Closing is part of the job.** A finding whose premise a later measurement refutes is
`superseded` or `wontfix` — terminal, with a `## Resolution` naming what replaced it —
not re-framed in place and left open. `cleanup.py` then moves it out of `findings/`,
and `validate.py` refuses a closed finding left behind. Five days of unrun cleanup put
34 closed findings in the live directory and made the queue read 102 where the open
work was 68.

This supersedes "prefer a finding when there is a repro". The finding queue is for work
that deserves a session of its own, not for the debris of the session you are in.

## What "understanding" must produce before code

- The **corpus fact** the change is grounded in (real pieces, read from the DB), not
  an invented recipe. Decent baroque is mined grammar spun through an authored form,
  never a template.
- A **prediction** of what the realised notes will do (register, texture, voice
  relationships) and *why that is clean and musical*.
- The **root**, not a symptom: why the existing code produces the current behaviour,
  traced to one cause (Chaz), against what the ear reports (Bob).
- When you need to do analysis, use data/mined brefore reaching for canonical.db.

## Process weight (operator 2026-10-01: *"this is all terribly slow"*)

Defaults for a stage; a stage may exceed them only when it says why, in its design.

- **The prediction is written, not simulated.** A stage registers a short written prediction
  before code -- which bars and parts move, roughly how many notes, which faults must NOT appear,
  and the hard stops -- and the gate checks the BUILT tree against it. A simulation (a plan-mirror
  re-implementation of the design) is built only when the effect cannot be predicted on paper,
  and the design says which question only it can answer. BR built a 1,400-line simulation and
  then transcribed it into ~35 modules: the change was built twice.
- **One critique round.** A design gets one critique (two critics at most: build, music/gate)
  and one fold. A second round runs only when the first returns a FATAL; majors are folded and
  the builder carries on.
- **Bob spot-checks, he does not cover.** Bob reads a FEW pieces chosen for risk -- the pieces
  the operator will hear, and one per new kind of gesture or fault class the change can produce
  -- not every moved piece and not a BEFORE beside each AFTER. A fault Bob names on notes the
  change did not move is inherited by construction; Chaz attributes the rest.

## Standing constraints on any change (operator rulings)

- **Additive, never replacing.** Treat every improvement as additive. Before changing anything,
  name what currently works and keep it; a new phase sits alongside the old, not in place of it. A
  request that seems to require removing prior work is a signal to stop and confirm, not to
  silently replace — a pivot that discards working code reads to the operator as going backwards.
- **Implement the ruling, not its generalisation.** A ruling names its scope. Before implementing,
  ask which subsystems it actually names; a change that perturbs one the operator never mentioned
  is scope creep — split the shared constant or seam rather than accept the collateral. The tell is
  a diff touching an unmentioned subsystem.
- **Findings stay current.** A finding is a live document: revise your open findings in the same
  turn a ruling lands that touches them; never cite a volatile ordinal (cite by subject or by
  stable finding id); when a finding's premise is overturned, say so IN the finding so it is not
  re-raised.
- **Spawn agents frugally.** A subagent is worth it for a genuine fan-out — a broad search across
  many files, or independent work whose *conclusion* (not its file dumps) is what you need. It is
  not free: each one burns tokens and wall-clock and diffuses the single thread of understanding
  this method depends on. So do not launch dozens, and do not reflexively fire a verifier per
  finding — folding the check into your own analysis is cheaper than a swarm of confirmers, and a
  verifier-per-item reflex is whack-a-mole wearing a different hat. One well-scoped agent beats ten
  redundant ones; if you cannot say what each adds that you could not do inline, do not spawn it.
- **Use every core for parallelisable work** (operator 2026-09-29: *"use all cores efficiently for all future
  parallelisable work"*). The machine has 48 cores; COMPUTE is not what the agents bullet above rations. A batch of
  independent processes -- composes, the Q1 gate (`tools/q1_compose.py` runs its items concurrently under a core
  budget), recomposes, calibrations, sweeps, test files split across several pytest processes (the venv has no
  xdist) -- runs concurrently near the core count, with BLAS threads capped per process. MEMORY binds too: the
  machine has 32 GB and no pagefile, so its commit limit is its RAM, and 44 composes at once died of it
  (MemoryError). **32 workers is the hardwired count** (operator 2026-09-29, *"hardwire 32 workers for future"*): 32
  compose processes run at about 70% CPU with commit to spare, and a Q1 takes ~90 s. **The commit other sessions hold comes
  off the same limit:** on 2026-09-30 a 32-worker Q1 beside other sessions lost 23 composes to MemoryError and one
  compose's pool hung it for 70 minutes. `tools/q1_guard.py` now kills an item that outlives its deadline with every
  process it started, never lets a failed run leak its budget slots, and marks a run with a hung, crashed or starved
  item INVALID so it is never diffed; when that happens, free memory or pass a lower `--budget` and recompose (the
  count stays hardwired: a memory-derived cap was built and removed by his 2026-09-29 ruling). **Heavy jobs QUEUE on
  the machine lock** (operator 2026-10-01): one 32-worker job at a time across every session and worktree, so nobody
  counts processes or free memory by hand. `tools/machine_lock.py` holds an OS file lock in the repo's common git dir
  (released by the OS when its holder dies); `tools/q1.py compose` holds it for the whole run and a `tools/compose.py`
  batch of more than one worker for its pool, and a waiter prints whom it waits for. Any other pool (a plan-mirror
  sweep, a census, an ad hoc script) is wrapped: `.venv\Scripts\python.exe tools\machine_lock.py run --label "<what>"
  -- <command ...>`; `machine_lock.py status` names the holder. The lock serialises sessions; `q1_guard` still guards a
  run from every other memory user. **Every compose launch carries a TIMEOUT** (operator 2026-10-10, *"when
  launching composes always set a timeout to catch loops"*; then *"timeout for a compose is 3 minutes"*): `timeout 180 .venv/Scripts/python.exe tools/... < /dev/null`
  -- stdin closed, and a report step never reads a file variable it has not checked (`grep pattern $f` with an empty
  `$f` waits on stdin forever: a four-piece recompose sat 2h32 so). Independent gate steps run
  side by side. A byte-compared gate that is
  newly parallelised is proved once against a serial run of the same tree.

## Literature and measurements

Cite the literature behind documented claims and design decisions using the [project bibliography](../docs/Tier6_Reference/bibliography.md). Reuse the same key in every document and add a source locator where it helps. Link project measurements and auditions to their own record.

## Relationship to CLAUDE.md

This operationalises rules already in CLAUDE.md that were being ignored:
"root-cause analysis first, do not read the code and tweak"; "quick fixes
forbidden"; "run validators only when complete"; "the ear is the only oracle";
"analyse real Bach to design"; "Bob → Chaz checkpoint". Where this file and CLAUDE.md
agree, CLAUDE.md governs; this file is the *procedure* for honouring it.
