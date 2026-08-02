## 2026-07-22 (16:51) — bach_clean pure core built + verified (Phases 0-4 logic)

Implementing docs/Tier3_Design/bach_clean_spec.md on branch s/bach-clean-build
(external worktree). Built and VERIFIED the pure analytical core -- the hard heart
of the cleaning pipeline (Phase-0 schema knowledge + the Phase 1-4 decision logic +
the split/occasion oracles). All modules typed, defensive, <=80 SLOC (M008).

Modules (gestures/tools/bach_clean/):
- keys.py       catalogue key-cell -> canonical spelling; modal/ambiguous -> flag.
- classify.py   instrument whitelist/blacklist (period/pad/modern); keep iff all period.
- occasion_data.py + occasions.py  title -> occasion(s); the title-count SPLIT ORACLE
  (Prelude and Fugue -> [prelude,fugue]) with filename->catalogue-title->container fallbacks.
- catalogue.py  parse bach_catalogue.md -> BWV -> authoritative key + meter cross-check.
- identity.py   rightmost-BWV rule, provenance (foreign) detection, name builder.
- voice.py      per-track register-rank -> S/A/T/B (deterministic, no RNG).
- tests/bach_clean_core_test.py  12 falsifiable checks (each with a reject fixture); all green.

Verified against the real bach.db (368MB): reproduces Appendix A -- 133 seam files
(exact), 133 foreign, 949 survivors after JSB+period+2-4-track filters. Occasion
coverage 844/952 named (89%); remaining ~108 flagged for review (WTC "P.&F." bare
encodings, doubtful works) -- faithful to spec "flag, never mislabel".

THREE spec gaps found by data + resolved by operator ruling (2026-07-22):
1. Split oracle: catalogue has NO per-BWV movement count for keyboard P&F -> use
   TITLE-COUNT (filename), catalogue meter-concat as cross-check only.
2. Occasion coverage: data/genres genre-set names only ~221/949; EXTENDED the
   clean-corpus occasion vocab (chorale, canon, variation, duetto, tempo-markings,
   suite/sonata containers) as a bach_clean-owned union, keeping data/genres clean.
3. Suite/sonata CONTAINERS (0 seams, no movement titles, un-splittable) -> keep
   whole, occasion=suite (also surfaced J.C.-Bach infiltration + dual-encoding dups).

REMAINING (imperative DB shell, not yet built): p0 schema-copy + add tPiece.name /
tNote.voice; p1 identity annotation; p2 scope deletes; p3 segment+rebase; p4 voice
write; p5 dedup (BWV,occasion,+-2% notes); p6 hygiene/tTimeSignature/views; p7
certify report. NOT committed (awaiting operator approval per ruling 2026-07-03).
