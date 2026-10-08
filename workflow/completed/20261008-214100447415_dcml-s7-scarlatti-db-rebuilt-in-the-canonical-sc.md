## 2026-10-08 (21:41) — DCML S7: scarlatti.db rebuilt in the canonical schema from 69 DCML sonatas

dcml_programme.md S7 built: scarlatti.db is a canonical-schema corpus of the 69 DCML sonatas.

The canonical chain takes a corpus PROFILE (canonical_profile: BACH, SCARLATTI -- catalogue,
exclusions, manifest, identities); every entry point (input fingerprint, currency plan, full build,
certify) takes it, BACH the default. A root a profile lacks is '' in SourceRoots; invariant 19 has
nothing to hold without a committed root. K is Domenico Scarlatti's catalogue, reached only through a
DCML name (dcml_k096_01.mid). docs/Tier6_Reference/scarlatti_catalogue.yaml is generated from DCML's
metadata by tools/corpus/dcml_catalogue.py (facts only). tools/corpus/build_scarlatti.cmd.

Rehearsal: 69 movements, every one metred, harmony and cadences transcribed for all 69 (260 key areas,
809 cadences), roles derived over the expert harmony; certify GREEN at the first run. Bach rebuilt under
the refactor: all seven Tier-2 tables byte-identical, certify GREEN.

S8 study, first pass (scarlatti.db): metres 3/8 23, 4/4 17, 2/4 10, 3/4 9, 12/8 5, 2/2 4; median 70 bars
(22-247); first half median 46% of the bars (p10 39%, p90 52%) closing on a PAC in 62 of 68; 1.94 chord
spans per bar; median 10 cadences (PAC 358, HC 250, IAC 149, deceptive 31, evaded 21); phrases median 4
bars (4 > 2 > 5 > 8 > 6); right hand plays 1.5x the left's notes (1.0-3.6).

Doc drift cleared: CLAUDE.md, corpus/samples/README.md, src/corpus/README.md, analysis_harness.md,
src/analysis/docs/README.md (Scarlatti mining unblocked), detect_pass.md, nvoice_legacy_read, runbook.
