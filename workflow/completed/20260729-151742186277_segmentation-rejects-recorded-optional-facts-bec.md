## 2026-07-29 (15:17) — Segmentation rejects recorded; optional facts become relations; certify invariants 11-12

Phase 2 refused 289 of 1,884 sources and said why only in a log line, so the corpus
recorded THAT 1,168,677 notes (30%) had no encoding and never why. Three refusal
paths now write `tSegmentReject` (source PK, kind, detail, stamp) and certify gates
its presence: 239 unsegmented, 50 unidentified, 0 empty-window. The third path --
identified AND planned but every window empty -- produced no record at all before,
not even a log line.

Optional facts became RELATIONS, not nullable columns (operator ruling): `tNoteJunk`
(4,190 rows, was a column 99.89% NULL) and `tNoteReleaseDoubt` (17,936, 99.54% NULL).
Their companion CHECK (never both) cannot span two tables, so it is re-gated as
invariant 2 with its own reject fixture. `window_notes` and `vNoteStrict` LEFT JOIN
both, so the read shape is unchanged -- the decomposition is in the storage.

`tEncoding.channels` added: the VOICE-INTENT count. Measured over 1,226 canonical
movements, channels stratify by register -- 2 -> S 70.7 / B 54.4, 3 -> S 71.5 / A
63.1 / B 51.4, 4 -> S 72.5 / A 66.8 / T 58.7 / B 50.0, cleanly separated in 98/94/76%
-- so 2=SB, 3=SAB, 4=SATB. The composable slice (channels 2-4) is 851 movements
(69.4%), 942,073 notes. `tracks` is KEPT: it is the ACTUATOR count and disagrees with
channels on 156 movements (BWV1046 is 1 track / 11 channels, BWV11 is 17 / 9), which
is the only way to see how a file is laid out.

Certify gained two invariants after the operator judged it "far too weak" -- the
first ten are structural and never look at a VALUE.
  11 FIELD DISCIPLINE: all 98 columns declare, as data, when they may be NULL and
     what values they admit. 84 never-NULL, 14 NULL-licensed. The third clause is
     COVERAGE -- the declared set must EQUAL the live schema, so a new column without
     a rule fails. It found 3 real defects on first run (untitled tWork rows), root-
     caused to blank catalogue cells and licensed as sparse stubs.
  12 COUNT CROSSCHECKS: every stored count recomputed from GIVEN rows, cardinalities
     reconciled, and all 19 FK edges walked (PRAGMA foreign_keys is per-connection).

`vNoteStrict` fixed: it withheld a note's Duration on its ENCODING's aggregate doubt,
which withheld 703,233 durations stamped durationDoubt = 0 and served 8,193 stamped 1.
It now withholds exactly the flagged notes (444,904) and carries duration_over_budget,
so the doubly-strict reading is a WHERE clause. vMovementStrict still selects whole
movements -- each view withholds at its own level.

Also: certify_agreement's "EVERY stamped column" comment became a checker (it nearly
drifted when tSegmentReject.stamp was added); certify_counts read encoding rows
positionally against a parallel tuple and now reads by name.

canonical.db rebuilt from scratch and certified GREEN (0 violations). 228 tests pass.
