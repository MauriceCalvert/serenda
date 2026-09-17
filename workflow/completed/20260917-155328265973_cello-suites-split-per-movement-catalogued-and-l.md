## 2026-09-17 (15:53) — Cello suites split per movement, catalogued and loaded; corpus rebuilt green (#0461)

Operator rulings 2026-09-17 (solo strings resumed): #0461 split + repaired; BWV 1007's older sources moved out;
dance seams carried verbatim (#0472); mined slices frozen through the rebuild; first engine target = the solo
cello prelude; partita assembly stays parked.

Built: src/corpus/tools/cello_suite_split.yaml (42 movements, source-tick segments, upbeats, five repairs),
suite_split_table.py (defensive loader, coverage-exactly-once, path-safe names), suite_split.py (cut, restate
state at tick 0, padded bar 1, refuse notes across cuts), tools/corpus/split_suite_sources_cli.py,
tests/corpus/suite_split_test.py (19 checks, 14 must-reject). plan_metre.bar_ticks made public. Catalogue:
BWV 1008-1012 movement records + keys on 1007-1012. Docs: runbook/build_canonical.cmd/canonical_build.py no
longer claim in-place edits are the only change the smart build misses (#0471); runbook certify command gains
--catalogue; green shape updated.

E: folder: 42 "(split)" files into E:\Music\midi\Bach; bwv1007-1012.mid and the two older 1007 sources into
Bach_removed_arrangements (README with sha256s).

Verified (predictions first): throwaway 42-file build -> note and bar counts identical to the .note extraction
for all 42; keys/genres/metres as authored; 1012 Gigue unbarred as predicted. Full rebuild in the worktree:
certify GREEN 0 violations; tFile 1,823 / tMovement 1,976 / tActuator 8,201 / tNote 3,516,907; withholding
27.2%. Preferred diff vs 2026-08-03: only BWV 1001-1012 plus the 21 BWV 910-916 toccata genres restored to
#0383's ruled blank.

Filed: #0471 (smart build blind to input changes), #0472 (dance seams / signature toggles), #0473 (solo violin
movements keyed by signature: G minor reads F major). Not reproducible: CLAUDE.md's "channels 2-4 (851
movements)" -- preferred 2-4-actuator movements count 884 (old) -> 908 (new); the 851 definition is unknown.

Pending operator approval: commit, ff to master, move the certified DB into the main checkout. After the swap
the frozen staged slices (data/mined/*/provenance.json) no longer match the corpus stamp, so
mine_chord_quality / mine_seventh_realisation refuse until a deliberate re-mine, and corpus/samples/bach
movement-ID names refer to the old generation.
