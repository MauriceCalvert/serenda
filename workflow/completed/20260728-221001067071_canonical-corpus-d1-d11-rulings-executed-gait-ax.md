## 2026-07-28 (22:10) — Canonical corpus: D1-D11 rulings executed, gait axis added, axes drift resolved

Executed the operator's reconciliation of the two parallel canonical-corpus population designs (the collision recorded at 0111cc6), added the gait axis to Tier-1 axes.md, and resolved that file's section-9 drift.

RULINGS ADOPTED (from master @98a7e6f's ruled design): D1 foreign catalogues (Wq/H/F/BWV Anh identified from the filename -- unidentified sources 108 -> 50); D2 family tWork for version-only keys (25); D5 path_order as its own selection reason (25 selections were mislabelled quantise_quality); D6 gate_constant as a REGIME (-1 irregular, 271 sources) plus the rule that an irregular source may never mint confidence; D11 certify gates tMovement's segmentation stamp; M17 the refuted F1 'gate fills to the end' premise, so F1 now checks the gate rather than trusting it; and movement labels read from FOUR meta channels (marker/cue/lyric/text), which took midi_marker boundaries 5 -> 48.

D10 DEVIATION, operator-accepted: the ruled design withholds Duration above a 2% doubt share -- measured, that is 849 of 1642 encodings (51.7%). The corpus writes and flags them instead, because refusal deletes the measurement and spec S1.1 makes a column-level fork still a fork. Visibility discharged via vMovement's doubt columns, certify naming every over-budget encoding, and vMovementStrict/vNoteStrict serving the withholding semantics as a query.

GAIT AXIS (axes.md 3a): closed set downbeat / second_beat / third_beat / half_bar / compound_lilt / hemiola_flicker, grounded in dance_readme.md. Its measurement is stated AND FAILS on this corpus -- sarabandes 37/31/32% of attacks on beats 1/2/3 with the longest mean note on beat 1, minuets 37/33/30%, indistinguishable -- because the tell lives in the melody and tVoice is empty. Recorded, not hidden. Gait joins counterpoint and surface as blocked on phase 3, which now gates ~11 of ~20 axes.

CORPUS: rebuilt and installed at gestures/corpus/canonical.db, certify GREEN (0 violations). 1,884 sources / 3,873,493 notes / 1,397 works / 1,233 movements / 1,642 encodings / 1,226 canonical / 0 unassigned notes. durationDoubt 9.72% -> 27.16% (D6 + M17 working). The stale 19:24 pre-review file is gone; install used the SQLite backup API with sidecar clearing (#0200) and was verified row-for-row.

Committed a37a12c on s/canonical-corpus (32 files, +1370/-423). 153 canonical tests, lawcheck clean on the staged set, validate 198 valid. NOT integrated -- the branch tip is still behind master.
