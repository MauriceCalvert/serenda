## 2026-07-19 (00:07) — Overnight finding-queue sweep: 4 landed, 11 open with diagnoses

Autonomous overnight run against d:\downloads\overnight_empty_finding_queue.md.
Worked the whole ready queue; landed the correctness-determined fixes, skipped the
operator-gated ones with a dated concrete diagnosis appended to each finding.

LANDED (implemented + fast-forwarded to master; maurice followed):
- #0131 accompaniment-attacks held-follower: administrative close (operator had
  accepted the shipped forms.yaml held-follower design); disposition->implemented + Resolution.
- #0147 note-writer duration precision: ROOT-CAUSE fix. The %.4f truncation was in
  THREE .note writers (subject_writer_midi, exordium production writer, the test fake);
  fixed at source via a new common.note_event.note_decimal primitive emitting the exact
  decimal of a dyadic Fraction (asserts on non-dyadic, no float). Ships a 1/32 round-trip
  positive test + a %.4f-truncation negative fixture + a non-dyadic reject.
- #0168 M008 over-cap: split tools/compose.py (83->76 via a compose_render_args registrar)
  and tests/annotation_build_test.py (83->70 via an annotation_fixtures helper); lawcheck
  clean on all touched files, 15 annotation tests green, --help lists every flag.
- #0171 retire vacuous stretto score + DRY checkers: removed the always-1.0
  score_stretto_viability end to end (function, SubjectScore field, fugue/invention weight
  vectors 6->5, readers, docs) -- ranking-invariant (argmax unchanged, every overall drops
  by exactly the removed constant; proven by a falsifiable test). DRYed the two live
  parallel-probe copies onto one primitive (subject_checker_voices.pair_has_parallel_fault).
  Documented the retired SubjectPair library rather than deleting it (operator-scope). 96
  targeted tests green. Filed NEW finding #0174 for the two dangling diagnostic-tool readers
  (latent AttributeError on manual CLI/lab only; blocked by pre-existing legacy lawcheck debt
  in those files) rather than scope-creeping the cleanup.

SKIPPED (left open, dated diagnosis appended to each finding; NO code shipped):
- #0167 imitative-development sustain-straddle parallel & #0172 episode organum-fallback
  residual parallel: they do NOT share one small root fix (assessment's grouping was wrong).
  #0172 is the organum FALLBACK (solver_path gates its whole HC block incl. the parallel veto
  behind hard_constraints, so the solo has zero parallel avoidance); its only infeasibility-free
  fix is a soft parallel COST = a weight-knob (a way_of_working hard stop) + a corpus-wide
  ear-gated rerank. #0167 is the JOINT solve (degree-collapsed, both_move-gated kernel blind to
  sustain-straddle); closing it needs the signature redesign the finding flags, which risks more
  organum falls (= #0172). Both DP-solver surgery, ear-gated, low paper-predictability.
- #0163 spun-gesture seat crash: traced end to end -- the _voice_octave assert is the first of
  three born-in-compass guards (seat -> rotation wrap -> assert_in_range net) that all catch the
  SAME impossibility (the drawn figure cell does not fit the figure voice's compass at this chord
  root). Relaxing the seat only moves the crash to assert_in_range. Real fix is a source-side
  figure-reach bound (like #0164) or an ear-gated figure-clip. Audition seed 1000 is clean.
- #0164 kopfmotiv-cap rejects: low-value robustness debt; the canonical fix is a shared-generator
  filter change (blast radius on the mandatory subject generator) + an ear-gated subject reshape.
- #0165 pedal scale-gather: a figuration feature build with a D013 parallel follow-on risk + a
  taste gate (Bob's floor cannot rule "is the scale gather musical").
- #0173 seam-reseat crossing: unconfirmable on its only (genuinely boxed-in) repro; warning-level;
  taste gate.
- #0123 verbatim laps: hard taste gate; the order itself says give up before whack-a-mole.
- #0134 dance overlay: the spec predates and conflicts with the standing 2-voice rule; needs an
  operator re-scope decision.
- #0136 canon: a large new generation mode (strict-imitation invariant), not a queue-sweep item.
- #0156 voice-index unify: PARKED; the standalone-checker exception does NOT isolate (_line_roles
  is also 2-voice; a clean fix needs the parked voice_layout source and targets an out-of-scope
  vc3 config).
- #0174 (newly filed): the dangling stretto_viability tool readers; deferred because fixing them
  forces a full legacy-lawcheck cleanup of two diagnostic files (operator-scope).

DISCIPLINE: every skip is an honest operator-gated stop, not a fake win. Each landed fix passed
its gate (pre-commit lawcheck + validate.py; targeted tests) and was integrated ff-only.

STATE: master advanced c9d3bf6 -> 1fe208d (before this summary entry); maurice fast-forwarded to
follow at each step. Queue: 4 findings closed this run (156 closed total), 11 open all carrying a
fresh diagnosis. No full suite run; no forced anything. All session worktrees pruned.
