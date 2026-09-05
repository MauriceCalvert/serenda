## 2026-09-04 (18:47) — Canon breathing: solution + Tier4 contracts written (analysis only, nothing built)

Analysis session (main checkout, branch maurice; NO code changed; two new UNTRACKED docs). Answers
docs/Tier3_Design/canon_breathing_brief.md (Opus's binned attempt) with
docs/Tier3_Design/canon_breathing_solution.md + docs/Tier4_Specs/canon_breathing_specs.md.

FOUND (the roots, none a knob):
 1. The seven engine canon genres draw the LIBRARY: intricacy defaults to `ordinary`; product A is
    reached only by --intricacy solo. Every 11.6-11.9 measurement and Bob's "unbroken figuration"
    verdict were on a 16th-note prize. Product A itself is capped at a crotchet (default_window
    (1/4,1/4); sg fork 6 "draw longest" unbuilt) and has no rest channel; 20 composed 2-bar subjects
    -> longest value 1/4 in all 20.
 2. No harmonic plan (11.9), AND the free bass's realisation is diatonic-only (canon_bass pm(pos)),
    so its 0.000 chromatic content is structural. The spec'd `inferred` grid (Tier4 s14), the bass
    on it (s13) and build_spans storing the solution (s17) are all unbuilt.
 3. Nothing sequences a placed cell (canon_engine.md s8 Fortspinnung has no vocabulary entry).

CORPUS (canonical.db, 13 canons, read-only, this session): canonic voices hold >= a minim in EVERY
movement; rest 4-20% of time in the Goldberg pairs (2-9% AoF); 2-bar windows: 37% carry a minim, 82%
a quarter, 37% a rest; rest lengths 1/4 33% / 1/16 21% / 1/8 19%. The BASE is a 16th in 8 of 13
(6 of 9 Goldberg) -> #0349's "8th base" described the AoF slice, not the accompanied canon; the S3
eighth-base currency was reverted for exactly that reason (slowed the base, omitted the holds).
Ours (post-11.8 outputs, C/1000): pair rest 0.000, >=1/2 share 0.00, longest 1/4 (third, contrary),
staggered attacks 0.30-0.52 (Bach 0.75-0.79); the pair at the BEAT is near band (on-beat NCT 0.229
vs 0.18-0.20); the bass is out of band on every 11.9 axis, unchanged.

SOLUTION (staged, additive, ear-gated, one confirming compose each, stop on surprise):
 0 measure: canon_metrics_rhythm + tools/mine_canon_rhythm.py -> data/mined/_corpus/canon_rhythm.yaml
 A1 material: intricacy solo + subject_rhythm_source canon on the 7 engine genres; RhythmSource draws
    the window (minim P = corpus 2-bar minim share), breath and close from the mined table (D018,
    L029); fix the solo pair's fake CS1 family.
 A2 rests: WeaveLine.sounding (additive optional) carried through Subject/pair/generator/images.
 B harmony: theory/harmony_infer.implied_root (one reader), canon_grid_infer at the BEAT via the
    planner's resolve pass, applied dominants from plan_journey declared ONLY where the pair sounds
    no contradicting natural (the brief's escape hatch as a construction rule), the bass on the grid
    with spell_line (the chromatic channel), chord_degrees_in_frame(declared_only), build_spans
    stores CanonSolution on the plan.
 C Fortspinnung: a `seq` cell family (head cell restated at a fixed step down, 2-3x).
Not addressed (stated): pair modulation (lock ruling), close (R-10 follower_completes / #0352),
register arch, canon journey vocabulary, minor-key leading tone in the pair (observed in code).
Operator forks F1-F6 in the solution doc s10. Operator's mid-session question "are some subjects
impossible for a canon?" answered in s6: yes, and the engine refuses them at the draw (L021).

GATE: none (no code). Memory LIVE DIRECTION updated. Awaiting the operator's read and `ship`.
