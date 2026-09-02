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
4. **Quality is judged by ear, by the operator** — few, principled candidates
   steered by words that change the *design*. Not by Claude minimising a metric it
   cannot hear.

## Hard stops (any one ends the attempt; report and re-analyse)

- The first **follow-on fault** — a fix that spawns a new fault. That is the
  coupled-space signal; the design is wrong.
- The **second recompose** on the same change.
- A **surprising** compose/check result (per the one rule).
- Catching yourself reaching for a generation *knob* (seat, band, clamp, octave
  count, weight) to make a reported fault go away.

When a stop fires, the correct output is a written diagnosis and a question to the
operator — **"I don't understand X yet"** or **"the analysis says this is hard
because Y"** — not a fake win.

## When you find an issue (operator ruling 2026-08-03)

Discovering a defect mid-work is normal; it must neither derail the change in flight
nor be laundered into a queue entry. The old default — file a finding — turned every
workstream into a backlog of its own bugs, and at 265 open findings the operator ended
it: *"don't file findings, we're drowning in them. when you get to a suitable state,
solve your problems before continuing."* The replacement is three steps.

1. **Write a summary analysis, at once.** What is wrong, the evidence (repro,
   measurement, bar numbers), the suspected root, and what else it touches. A
   paragraph of diagnosis, not a fix. It goes where the work lives — the campaign or
   design doc under `docs/Tier3_Design/` — and onto the session's **outstanding list**.
   Do not repair it on the spot: a mid-flight side-fix *is* whack-a-mole, and the hard
   stops above still govern.
2. **Triage on one question: is this a separate problem, worth firing up its own
   session?** File a finding only when the answer is yes — the issue sits outside the
   current change's scope, needs its own analysis or corpus measurement, waits on an
   operator ruling, is blocked by other work, or is big enough that folding its fix
   into the change in flight would make that change unreviewable. Otherwise the answer
   is no: it is a bug in the work at hand, it gets **no finding**, and it stays on the
   outstanding list.
3. **At the next clean state, drain the list, then resume.** A clean state is a natural
   seam — the change is complete, its targeted tests are green, the pipeline has been
   run and read, nothing is half-done. At that seam every carried issue is fixed
   *before* the next piece of work begins: solve your problems before continuing.

An issue that **blocks** the change in flight is not an outstanding issue at all — it
is the change. A hard stop has fired; re-analyse (step 1 of the loop).

**The invariant:** the outstanding list is empty at the commit gate. Anything still on
it must by then have become a fix or a finding; it may not merely persist.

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

## Relationship to CLAUDE.md

This operationalises rules already in CLAUDE.md that were being ignored:
"root-cause analysis first, do not read the code and tweak"; "quick fixes
forbidden"; "run validators only when complete"; "the ear is the only oracle";
"analyse real Bach to design"; "Bob → Chaz checkpoint". Where this file and CLAUDE.md
agree, CLAUDE.md governs; this file is the *procedure* for honouring it.
