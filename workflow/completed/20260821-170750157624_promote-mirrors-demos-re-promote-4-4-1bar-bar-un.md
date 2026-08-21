## 2026-08-21 (17:07) — Promote mirrors demos; re-promote 4-4_1bar_bar under third term

Modified promote_manifest to mirror the sweep's per-subject demo files
(.mid/.note/.pdf/.yaml/.stats.txt) into the committed store beside the manifest,
clearing any prior promotion's demos first (no orphans); manifest+provenance
excluded by name. Falsifiable test added (mirrors every kind, clears a stale
orphan, skips a non-demo). 5 promote tests green.

Re-promoted 4-4_1bar_bar from the 96-unit seed sweep run under the imperfect term:
500 subjects, 120 grails, delivered ~35-36% imperfect (old ~28%). Replaces the
pre-term committed frame; 120 demo bundles (~7.7MB, 120 PDFs) now tracked with it.
Landed @4afab56e; master + maurice ff'd; worktree pruned. Operator explicitly
approved committing the binary demos.
