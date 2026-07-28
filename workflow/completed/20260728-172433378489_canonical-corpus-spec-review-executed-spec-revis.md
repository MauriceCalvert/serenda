## 2026-07-28 (17:24) — Canonical corpus spec review executed - spec revised, bach.db retirement enforced, drift fixed

Executed the operator's "fix everything" over the 25-agent adversarial review of
canonical_corpus_spec.md (10 confirmed + 8 partial findings, 0 refuted), then a second
4-agent re-review of the fixes (21 residuals, all addressed).

SPEC (canonical_corpus_spec.md, revised in place; review decisions flagged in S15 for
operator confirmation): tEvent table with an OPEN kind roster (markers/text/programs/
CCs/pitch-bend/sysex/orphan note-offs) so midi_marker boundaries derive from the DB;
meta tables re-keyed (track, seq) with a defined shared seq space -- 40% of source
files carry same-tick conflicting set_tempo, unstorable under the old PK; note identity
(chunk, channel, pitch) with per-chunk pairing state -- pitch-only keying measured
21,832 false truncations vs 18,022 genuine; velocity-0 note-off, orphan-note-off and
SMPTE clauses; junk vs release_doubt split (real-but-imperfectly-read notes never count
toward JUNK_MAX) with a mutual-exclusion CHECK; per-pass tNote stamps (load/voice/
quantise) so invariant 5 is decidable; tTrack junk stamped; invariants 2/3/4/6/9
restated falsifiably (partition -> at-most-one + gated report; ordinals = catalogue
position, gaps legal -- BWV147 exists only as movement 10; the vacuous one-source gate
replaced by agreement gates); voices nullable; gate_constant INTEGER + cross-encoding
agreement; canonical_reason CHECK; vMovement column list closed; S12/S13 tell the truth
about migration (note readers AND header readers are rewrites; vPiece name poisoned in
canonical.db; provenance stamps re-found the membership gate; the "flag change" claim
corrected).

ENFORCEMENT (read-only must be enforced, not intended -- now it is): setmetadata/
corpus_normalise/build_baroque/build_samples refuse bach case-insensitively;
ensure_vpiece writes only legacy-schema DBs, skips bach as sweep target, refuses it at
the write site, opens its reference read-only -- canonical.db is structurally out of
reach; bach.db checkpointed out of WAL (kills the #0200 stale-WAL configuration),
quick_check ok, filesystem read-only. Every guard ships a reject test (corpus_writer_
guard_test.py + extended ensure_vpiece/build_samples tests).

DOC DRIFT: CLAUDE.md Musical Analysis + writers rewritten (Bach frozen, other
composers live); way_of_working corpus pointer; todo.md requantisation section (was
"NOT started" against a deleted spec for a COMPLETED project) replaced by the
canonical-corpus successor plan; banalyser SKILL.md, analysis/docs/README+HANDOFF,
analyse.py/build_samples docstrings de-bach_cleaned; findings 0201/0204 corrected;
dead midi_meter_test.py deleted (gestures suite collects again); the bach_clean-only
rebuild_from_clean suite (5 files) deleted.

Tests: gestures 56 passed, analysis 118 passed, validate 197 findings valid.
Awaiting operator: commit approval + the three S15 confirmations (encoding-level
one-source restatement, catalogue-position ordinals, percussion-as-junk).
