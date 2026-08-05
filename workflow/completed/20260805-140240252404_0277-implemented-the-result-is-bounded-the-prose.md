## 2026-08-05 (14:02) — #0277 implemented: the result is bounded, the prose is gone, the agent phase reads a spanning sample

Operator ruling 2026-08-05: "the prose serves no useful purpose", and "are we
over-engineering things here with so many preludes?" Both repair candidates in the
finding accepted the premise that the whole result must come back; the ruling took the
premise away.

THREE CHANGES, TWO OF THEM DELETIONS.

1. The per-movement profiles stop being returned. 70KB of the inventions' 154KB result,
   ~4.7KB per movement, and never read as output -- dossier.py renders taxonomy, vocab,
   reuse, verdicts and has never touched a profile. They stay inside the workflow runtime
   where the taxonomy and lens phases consume them. Coverage{roster, profiled} stands in
   the contract where list[Profile] stood: not a substitute for the data, the BOUND on the
   claim. dossier.py leads with it.

2. The Synthesis phase is deleted from both scripts. It spent an agent writing prose about
   the result it was about to return -- a second readable face for the one dossier.py
   renders deterministically. Across the two slices that ever had dossiers the whole
   downstream consumption of that prose was five hand-authored citations, every one a
   cross-piece claim the structured result already carries.

3. The per-movement phase reads a SAMPLE, and only that phase. New
   src/analysis/workflow_sample.py: SAMPLE_CAP 15, spanning_sample() a deterministic
   farthest-point traversal seeded at the centroid over homo/run/axis/bassstep/bassleap.
   Not nums[:cap] -- for a BWV slice that is close to key order, and a test rejects it
   explicitly because it satisfies every other assertion while analysing one corner. imit
   excluded (null in 62 of 92; "not measured" is not a coordinate), the onset counts
   excluded (they measure the 128-note window), mode excluded (splits major/minor instead
   of by manner). Chosen in Python: a script-side pick needs the feature table back by
   value, an agent-side pick has a model choose the sample it then analyses.

   The MINE is not sampled. Every deterministic phase still reads the whole slice.

WHY 15. It is where the mine itself flattens: inventions 15 -> preludes 92 is 6.4x the
movements and 8x the episode runs, and moved exactly ONE span median (D.pedal 4 -> 2), the
one whose inventions estimate rested on n=1. Four identical. Figure coverage was already
100%/0 residue.

MEASURED. Agents per workflow ~103 -> ~25 at 92 movements, and no longer scaling: grammar
depth over the preludes is ~50 rather than ~206. Result loses 81KB of the measured 154KB
and what remains is cross-piece synthesis that does not grow with the roster. Engine GREEN
on both slices; preludes sample spans BWV 846a (homo 0.00/run 0.75), 847 (1.00/1.00), 999
(bassleap 0.97), 902 (homo 0.02/bassstep 0.82), 996 (run 0.03). The inventions' 15 sample
to 15 -- cap >= roster means no sampling, and the small slice is untouched.

M008 FORCED A SPLIT, and caught a pre-existing violation: workflow_args_test.py landed at
#0276 already at 121 statements against the cap of 80. Since this touched it, it had to
comply: workflow_args_fixture.py (the shared valid-folder builder) + workflow_args_test.py
(77) + workflow_sample_test.py (54) + workflow_scripts_test.py (26).

DELETED, operator-approved: data/mined/inventions/{opening,form}_{result.json,dossier.md}.
They were written under the old contract and now fail load() with "missing field
coverage", so dossier.py cannot re-render them. Their two live citations --
base_recipes.yaml's swap_period census and invention_schedule.yaml's measured arc -- now
carry their evidence inline and say the source was retired at #0277.

CHECKS. tests/analysis: 14 failed / 300 passed / 42 skipped, and master's own run is the
SAME 14 (ornament_collapse x4, ornament_compound x8, corpus_provenance x1, readme_drift)
-- this branch adds no failure. lawcheck clean on all 15 touched files. validate.py OK,
270 findings. node present, so both scripts genuinely parse.

NOT DONE. No workflow was launched: the dossier round trip is proved on synthetic fixtures
through dossier.py, not by a live run. Producing the preludes' pair is a separate ~50-agent
run and is the operator's call.

STALE ELSEWHERE (checked, not touched): the harmonic campaign's A3 constants --
ROOT_MOTION_TRANSITION and MOTION_REVERSAL_P in common/constants_harmonic_grammar.py --
were mined 2026-08-03, the day BEFORE the chord identifier landed, so they are stale by the
same argument that forced the A2/A4/A8 re-run (campaign doc S5.9). Campaign 6 took ONE
reading and did not adopt it. Nothing in data/mined or data/grammars needs rebuilding: both
slices re-mine byte-identical against the current corpus, and all four promoted grammars are
byte-identical to their mined sources.
