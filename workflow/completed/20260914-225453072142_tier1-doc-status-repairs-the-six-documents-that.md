## 2026-09-14 (22:54) — Tier1 doc-status repairs: the six documents that would misdirect a session

Scoped by operator triage (2026-09-14): of the 36 stale-status documents the project-wide survey
found, fix only TIER 1 -- the ones whose staleness causes WRONG WORK, not merely wasted time.
Tier 2 (~20 docs saying "DESIGN" for shipped code) and Tier 3 (~7 archive candidates) stay
catalogued in workflow/survey_2026-09-14_uncompleted_work.md, unfixed, deliberately.

26 edits, 6 files, all additive -- dated correction banners above the original text, nothing
deleted. Drafted by 18 verification agents, applied centrally under a single-match assert, then
spot-checked by hand on the two highest-risk files.

- planner_authority.md (CLAUDE.md's LIVE DESIGN, and the only defect pointing the dangerous way):
  S11.1 claimed the lowered alteration channel "exists and is inert -- wired end to end". #0360
  DELETED it entire at 8706b0f9 two days ago. S11.2's "next unit of work" told the next session to
  feed both raise and lower sets to alterations_from_chord, which now takes neither. Both marked
  VOID with the deletion's scope named; the dim7 table S11.4 pins as settled is kept standing.
  The drafter found a SECOND stale fact in the same paragraph that the survey missed: "inert" is
  also wrong, the quality route landed at 420af09c.
- canon_engine.md + canon_engine_specs.md: both headers called the harmonic journey "the unanimous
  next step" while canon_engine.md's own S11.11 records the operator DROPPING it. Now separates the
  two fates the survey blurred -- `key_plan: journey` was built entire at 647bf774 and PARKED on the
  ear (all eight presets carry `key_plan: single`), while harmonic TRAVEL (canon_grid_applied) was
  DROPPED and deleted. Carries an explicit do-not-re-propose; the original text kept as record.
- Tier2 subject_architecture.md, planner_architecture.md, compose_pipeline.md: the three documents
  a new session reads first, all describing retired engines. subject_architecture called itself
  "the authoritative reference for all implementation work on the subject generator" (retired
  2026-09-03). planner_architecture specified FormalRegion/SectionSpec/PieceSkeleton -- zero hits in
  src/ -- which Tier1 definitions.md S17 explicitly retired in favour of the span. compose_pipeline
  named deleted modules as the owners of stages 3 and 4.
- tier_structure.md, the documentation INDEX: routed to six absent files and omitted axes.md and
  vocabulary.md from its Tier1 table, both binding per CLAUDE.md.

Gate: lawcheck exit 0, validate.py OK (356 findings), no .py touched, every old_text matched
exactly once. No compose -- documentation only, zero behaviour change.

HONEST FLAG on method: the drafting agents refuted 0 of 93 reports, where the survey's dedicated
refuters killed 20 of 124. Asking one agent to both verify and draft biases it toward finding work.
The two files I checked by hand hold up and one found more than the survey did, but the Tier 2/3
drafts were discarded unreviewed and should not be trusted if anyone revives them later -- re-run
the verification instead.

CARRIED FORWARD, bears on the next task: the quality route reaches only device_schedule, and its
palette was narrowed to locally_complete_qualities at 0c4d6f20. MAJOR unions a single scale form
(src/theory/locally_complete.py:21), so in a major key every drawn quality is diatonic and the
route contributes no chromaticism -- a major-key prelude's colour comes from applied_dominants and
pivot_seams instead. Only minor gets non-diatonic pcs from it. Extending the mined quality draw to
the other 16 genres may therefore buy much less than the survey implied; measure before building.
