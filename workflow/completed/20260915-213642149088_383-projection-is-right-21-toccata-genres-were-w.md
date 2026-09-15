## 2026-09-15 (21:36) — #383 projection is right; 21 toccata genres were written outside the build

Verdict: neither reading of #0383. catalogue_coverage and the build's genre join agree; the 21
movements the projection "drops" (preferred filename-numbered sections of BWV 910-916, genre
'toccata') were written into canonical.db outside build_canonical, against the catalogue's
ruled refusal ("Empty, whole family"). The next rebuild's 775 -> 754 restores the ruled state.

Evidence: tDerivation load stamp 2026-08-03T17:58:17 (the 2026-08-25 date is interpret only);
attested gate in file_plan since abe3df7a, genre join unchanged since; non-preferred BWV 915
siblings with the identical join key are blank while preferred ones carry toccata (the load
cannot do that); the certified 2026-08-03 build counted 294 BWV-slice blanks incl. "Toccata 21",
live DB now 273 = 294 - 21; no trigger, no committed/untracked writer, no transcript hit.

Done (uncommitted, s/f0383-catalogue-projection): Coverage gains lost/changed beside gained and
the CLI names all three; new tests/corpus/catalogue_coverage_test.py holds _projected_genre equal
to file_plan._catalogue_genre over all 64 gate combinations, with an attested-gate-less model as
the must-reject fixture. Confirming run against the main DB: 775 -> 754, 0 gained, the 21 named
LOST, 0 changed, AGREEMENT GREEN -- as predicted. 18 targeted tests passed, lawcheck 0.

Operator question in the finding: (A) refusal stands -- close, rebuild restores; or (B) author
toccata records at source in bach_catalogue.yaml, never a DB edit. No music impact.
