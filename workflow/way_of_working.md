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
write it — go read the corpus (`gestures/corpus/*.db`; for Bach the frozen artefacts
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

## What "understanding" must produce before code

- The **corpus fact** the change is grounded in (real pieces, read from the DB), not
  an invented recipe. Decent baroque is mined grammar spun through an authored form,
  never a template.
- A **prediction** of what the realised notes will do (register, texture, voice
  relationships) and *why that is clean and musical*.
- The **root**, not a symptom: why the existing code produces the current behaviour,
  traced to one cause (Chaz), against what the ear reports (Bob).

## Relationship to CLAUDE.md

This operationalises rules already in CLAUDE.md that were being ignored:
"root-cause analysis first, do not read the code and tweak"; "quick fixes
forbidden"; "run validators only when complete"; "the ear is the only oracle";
"analyse real Bach to design"; "Bob → Chaz checkpoint". Where this file and CLAUDE.md
agree, CLAUDE.md governs; this file is the *procedure* for honouring it.
