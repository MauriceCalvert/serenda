## 2026-10-02 (17:33) — B_007 brief consort fix reverted (Q1 set B watchdog)

Reverted the 2026-10-02 in-place fix to publish\007_*\*.brief (consort wind_trio back to sinfonia_trio).

With wind_trio the brief composes, but the woven sinfonia's weave search ("no candidate for this complex (G) under any earlier choice" at bars 2, 4, 12) runs past Q1's 300 s watchdog, so every Q1 including set B was marked INVALID on any tree (lane B saw it twice). With the old name the brief fails fast, as it did before today. The bundle stays as published (operator ruling). The slow weave search on this brief is an open defect for the operator to assign.
