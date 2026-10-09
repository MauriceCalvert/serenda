## 2026-10-09 (14:51) — Purge: the Mozart tune and its partite withdrawn; the tune route kept, its tests on a made-up tune

Operator, 2026-10-09: "purge all the mozart/yesterday stuff". He chose the scope: the tune, its tests and docs go; the
`tune:` route (a tune read from its source at compose time, a pick-up, `prolong`) stays.

- Deleted: `data/counterpoint/imported/_sources/nonpiu.{mid,note}` (the "Non piu andrai" tune). Outside git: the
  `publish\015_non_piu_andrai_partite_C_Major` bundle and `serenda-wt\_prompts\nonpiu_partite.brief.yaml`. The
  "Yesterday" source, brief and worktree were already gone (e0be87c39).
- `partite_genre.md` S13 rewritten as a record of the route alone, numbering kept (S13.1, S13.2, S13.2.4, S13.5,
  S13.7 are cited from code): the piece's compose records, Bob's reads, the approval and the publication (old
  S13.4 prediction, S13.6, S13.8, S13.9) are removed; S13.4 now holds the byte-neutral screen, S13.6 the repeated-cell
  cause behind S13.7. The `yesterday.mid` lines in S0 and S8 are removed.
- `subject_import_tune_test.py`: the three checks that read the committed tune now read a made-up eight-bar tune
  written as a source `.mid` in a stand-in library (a two-quaver pick-up; bars 3-4 opening D then F, held by ii
  alone). It still must be REFUSED without `prolong` and admitted with it.
- Docstrings and docs no longer name the tune (`subject_import_tune`, `cantus_variation_test`, the imported
  `_readme.md`, the runbook). `cantus_ties` and `cantus_answer_rhythm` cited S13 for S11.2's content; corrected.
- Gate: `subject_import_tune_test.py` and `cantus_variation_test.py`, 47 passed. No compose: no code path changed.
