## 2026-09-03 (19:43) — SG Session 2 — complex product B + on-demand solo/canon product A

Landed @b3e7b86d (master=maurice, worktree s/sg-complex KEPT pending ear gates).

Gesture-first TWO PRODUCTS (sg_engaging_subjects_solution.md, moved into docs/Tier3_Design/):

PHASE 1 (canon on-demand product A):
- INTRICACY_SOLO (loosest ladder rung). DcpSubjectSource.generate_subject composes ONE
  product-A subject per seed on demand (no committed library, operator ruling 2026-09-03);
  generate() short-circuits a solo brief to a subject-only pair (_pair_from_subject).
- The canon family draws gesture-first subjects with --intricacy solo. Confirmed: the solo
  subject opens with a crotchet head + arpeggio spin -> tonic close (vs the library's 16th-run
  rut #0349). Byte-identical off (default ordinary reads the manifest unchanged).

PHASE 2 (complex product B):
- counterpoint.solve_complex.solve_frozen_subject: freezes a composed subject to voice 0,
  solves ONLY the countersubject against it (the subject is never bent for its CS). Reuses
  build_legal_model (identical legal set) with a new additive leading_tone_voices param.
- fill_library(subject=) routes to it; the bridge composes+freezes per unit behind
  SG_SUBJECT_PRODUCT; dcp_subject_search.py --product complex. Profiles/stretto/GRAIL reuse
  the unchanged certify machinery (no subject_capabilities module needed).
- Measured (1-bar C major): 636 clean complex pairs / 36 subjects, 60% rich, 99% answer-clean;
  a 12-seed sweep -> 175 invertible, 25 mirror-stretto, 7 GRAIL (grail rate 4% matches the
  gesture probe's 3.3%; absolute 60/20 is sweep-depth, stretto being the scarce axis per S12).

FIX (operator-approved): a pre-existing crash -- the committed-library invention draw threw
when a non-answer-clean row met a counter_subject_with_answer exposition. _select_row now walks
to an answer-clean row when the recipe needs it (byte-identical otherwise). invention C/1000
(committed library) went from CRASH to 0-error.

Ear gates OPEN (operator has not ruled): product-B inventions (d:\downloads\serenda\
sg_invention_complex, all 0-error vs library's crash/error) and Phase-1 canons (sg_canon_solo).
Static-canon literal_repeat on self-similar subjects deferred to the parked harmonic journey
(#0349, updated). Tests: solo, frozen-subject falsifier, answer-clean gate, conformance
byte-identical, 3-voice layered unbroken. M008/L028 clean. Additive; switches off = byte-identical.
