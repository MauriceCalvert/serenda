## 2026-08-01 (00:25) — fortspinnung split three ways, and its battery along the same seam

fortspinnung.py was 159 statements against the M008 cap of 80, doubled by the form rework.
Split three ways: the model keeps FortspinnungModel (76), fortspinnung_layout.py takes the
sectioning cluster (61), fortspinnung_reseat.py the carrier-swap seam reseat (33).

The two extracted blocks turned out to be genuinely independent -- neither references the
other and only four names cross into the model -- so it is a move, not a re-plumbing. Those
four become public, matching the fortspinnung_subject_draw convention. _DOMINANT_DEGREE was
deleted rather than carried: one occurrence in the whole tree, its own definition, saying
what _WHEEL_STATIONS' trailing 5 already says.

Repointing the test's imports is a four-line edit and it tripped the #0216 trap exactly:
touching fortspinnung_form_test.py obliged compliance and it was already 107 statements.
Split along the SAME seam as the source rather than cut at statement 80 -- which is the
acceptance bar #0210 sets for its own two files. The 9 pure geometry checks now run in
milliseconds instead of sitting behind a 78-second compose. 18 checks green.
