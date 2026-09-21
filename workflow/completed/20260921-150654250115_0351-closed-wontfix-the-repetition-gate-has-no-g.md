## 2026-09-21 (15:06) — #0351 closed wontfix -- the repetition gate has no ground to exempt

Finding #0351 asked whether the literal-repeat gate's 10/1221 false positives on real
Bach should be cured by a `cantus`-aware exemption -- sparing a voice the PLAN declares a
ground. Its own 2026-09-05 update set the bar: re-site the cure on whatever survives as the
plan-level declaration of a ground/ostinato voice. Measured on branch `s/f0351-repeat`:
nothing survives, nothing ever reached the checker, and the class claim is wrong.

1. THE CHECKER RECEIVES NO VOICE-ROLE DECLARATION. `check_piece` takes notes, metre, spans,
   voice_ranges, harmonic_grid, voice_bodies, cadence_onsets, retrieved_spans,
   free_tail_spans, check_span_boundary -- the only per-voice fact is `voice_bodies`, a
   physical instrument id for the #0103 crossing scope. The gate is
   `_check_literal_repeats(by_voice, metre)`. The finding's own evidence path is narrower
   still: `repetition_cli.check_file(path)` reads a bare .note or .mid, which carry no
   declaration at all. So no plan-aware exemption can move the 10/1221 number by
   construction.

2. THERE IS NOTHING TO DECLARE. `GeneratorSpec.material == "cantus"` is the only ground
   declaration the system has. WRITTEN in two constructors (canon_spec_parse._generator,
   canon_spec_v1.translate_v1) and READ in none -- no loader, no renderer branch, no gate.
   `data/cantus/` does not exist. Zero of eight canon presets sets it. No genre in
   data/genres/ is a ground-bass form. The engine cannot compose a piece that HAS a ground,
   so the gate cannot cry wolf on one. It would bite if it could: `literal_repeat` is in
   PIECE_ERROR_KINDS and TWO_VOICE_HARD_ERROR_KINDS -- it refuses generation, not merely warns.

3. THE CLASS CLAIM IS REFUTED. Re-measured over all 1221 corpus/samples/bach openings:
   still 10 flagged (0.8%), unchanged -- but the finding's table names only 8, and one
   omission is not a ground at all. 861_..._BWV972 flags VOICE 1, mean pitch 76.8 against
   the bass's 56.8: the TOP line looping the 8-event ritornello figure 81 78 78 74 79 76 81
   78 three times across bars 4-7. That is the literal-figure rut the gate exists for,
   sounded by Bach in the leading voice; a declared-ground exemption would never have spared
   it. (912_..._BWV978 voice 2, mean 54.5, cell 62 57 53 50 twelve times over bars 1-6, IS a
   continuo ostinato.)

NO BEHAVIOUR CHANGED. Tuning a threshold here would be aiming at a corpus ratio, which the
operator forbids. What changed is that the code now states what was measured:
 - src/checker/repetition.py: the residue claim carried the 2026-07-04 study only; it now
   carries the 2026-09-21 re-measurement and its three classes, plus a new bullet recording
   that the gate is ROLE-BLIND by design -- no voice spared for being the bass or a declared
   ground, and guessing which voice is a ground would be a fixer (D008).
 - tests/repetition_test.py: the ceiling comment claimed "every one is that class";
   corrected, all ten named, marked a ceiling and never a target. New falsifiable fixture
   check_looping_voice_is_flagged_in_either_register -- the same cell looping under a live
   upper line and over a live lower line must give the identical verdict. It fails the moment
   a register or ground heuristic is slipped in.
 - docs/Tier3_Design/canon_engine.md section 11: its one-line reference repeated the refuted
   class claim.

Reopen only if a ground-bass genre is added; then the declaration exists and can be threaded
to check_piece beside voice_bodies. Until then the answer is not "not now", it is "there is
nothing to exempt".

GATES. pytest tests/repetition_test.py 16 passed 1 skipped (the corpus-backed Bach test
skips in a worktree by its own skipif); piece_checker_test + repetition_invariant_test 71
passed; lawcheck exit 0; validate OK 489 findings. Corpus evidence re-run on branch: 10 of
1221, unchanged, which is the point. Confirming compose invention C seed 1000: 37 bars, 593
notes, 0 errors, 5 warnings (all chord_not_stated) -- E010 clean, and identical in kind to
master since no note moved.
