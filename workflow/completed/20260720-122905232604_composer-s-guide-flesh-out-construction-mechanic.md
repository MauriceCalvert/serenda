## 2026-07-20 (12:29) — Composer's guide: flesh out construction mechanics

Added ~90 lines of construction-mechanics prose to
docs/Tier5_Guides/composition_guide.html, grounded by reading each
subsystem's source (not invented):

- 4 Pipeline: "Where the seed enters" (RNG only in the planner,
  decorrelated salt streams -> byte-reproducible .note) + "How the
  humanisation pass performs" (timing/dynamics/articulation stages;
  the sanctioned-but-not-yet-stochastic A005 exception).
- 6 Forms: "How the planner lays out bars" (coverage invariant;
  imitative place-then-validate vs tile-by-construction; journey/arc
  placement).
- 9 Subjects: "How the generator searches" (30-attempt derived-seed
  loop + five-stage candidate cascade).
- 10 Exordia: "How an event becomes notes" (octave dodge, anacrusis
  breath, exposition-window bound, joint spelling).
- 12 Devices: "How a schedule executes" (load->walk->resolve bars->
  spine->tile->cell->expand->grid->render->trace).
- 13 Realisation: "How a span is built" (bar/run loop, pack_runs,
  emit-once, seam carry).
- 15 Figuration: "How a gap is filled" (diminution selection
  algorithm: span+length class -> attribute filter -> weighted
  deterministic draw -> anti-planing -> solver targets).
- 16 Harmony (flagship): three-pass build + per-owner root table +
  degree->pitch-class arithmetic + four-case dominant-upgrade rule +
  a worked D-minor final cadence (V/V, the C->C# raise, held dominant
  across the barline).
- 20 Checker: "How a check runs" (sanity -> split -> check groups ->
  conditional grid/section checks -> severities -> sort/log).

Doc-only; no behaviour changed, so no other doc drifted. Corrected the
chromatic-idiom gloss (upper-voice neighbour over a held bass, not a
descending chromatic bass -- that is the lament ground). Validated:
tags balance (21 sections, 54 h3, 807 rows), zero bare ampersands.
