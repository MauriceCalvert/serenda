## 2026-08-23 (12:52) — Dominant-opening subjects + derived answer type

Enabled dominant-opening (degree-5) subjects in the DCP sweep and made the compose
path derive the answer type (tonal vs real) from the subject instead of defaulting real.

SEAMS TOUCHED
- counterpoint/answer.py: new derive_answer_type(subject_degrees, opening_degree) --
  tonal if opening_degree==5 OR any of the first two notes is in {5,6,7}, else real
  (a sanctioned copy of subject_dcp_answer._head_emphasises_dominant, so counterpoint
  never imports the SG).
- counterpoint/pair_export.to_generated_pair: derives the answer type (dropped the dead
  answer_type="real" param); counterpoint/library.fill_library: dropped the param too.
- subject_generator/subject_dcp_render.pair_from_survivor (the production compose entry,
  DcpSubjectSource.generate): derives the answer type and threads the drawn subject's own
  opening degree into the rebuilt brief.
- subject_generator/subject_dcp_brief.build_search_brief: opening_degree is now a swept
  parameter (validated in {1,5}); the module constant became _DEFAULT_OPENING_DEGREE.
- subject_generator/subject_dcp_run._build_units + subject_dcp_pool.search_one: the sweep
  unit is now (mode, opening_degree, skeleton); opening degree is swept over (1,5) like
  the invertibility modes (skeleton set is opening-degree-independent, enumerated once per
  mode and paired with each opening).

EVIDENCE
- Small sweep (mode major, seed 0, both openings): 125 survivors -- 48 open on 1, 77 on 5.
  Invention 1-bar frame: 162 survivors -- 72 on 1, 90 on 5. Acceptance #1 met.
- pair_from_survivor on real swept rows: V-opening -> tonal (answer on tonic), tonic-plain
  head -> real (answer on dominant), tonic-with-dominant head -> tonal. Acceptance #2 met.
- Tests (run at gate): 75 pass, incl. must-reject fixtures for derive_answer_type,
  build_search_brief opening_degree, and both-openings unit build.

E010 / Bob-Chaz NOT reached (acceptance #3): every V-opening piece fires a bar-1
unrooted_arrival ERROR (subject opens on the dominant -> the opening I-arrival's lowest
note is G, not root C). Systematic across three V-opening subjects; the tonic baseline on
the same library never fires it. Filed as finding 0320 (needs a corpus-grounded operator
ruling on exempting/seating the opening arrival of a dominant-opening subject) -- not
fixed here (checker/planner scope). The other errors (voice_crossing, parallel_perfect,
masked_resolution) are the pre-existing #0314-family generation gap, present in the tonic
baseline too (uncurated per-mode-limit-6 sweep); the operator's production re-sweep +
curation is the E010-clean path.

Landed on s/v-opening-answer; not integrated (awaiting operator approval).
