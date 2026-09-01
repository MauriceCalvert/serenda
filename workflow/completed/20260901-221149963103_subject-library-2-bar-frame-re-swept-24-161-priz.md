## 2026-09-01 (22:11) — Subject library: 2-bar frame re-swept (24 -> 161 prizes) committed; 290 MB complete manifest held out

The operator re-swept the 2-bar invention frame 4-4_2bar_bar_2v in the main checkout on
2026-09-01 (at ba2d2149, the two-manifest writer): ~500 seeds, 398,762 pairs, 1,082 with
self-stretto, 161 prizes (was 24 at 79,766 pairs), curated manifest 500 rows (224 minor).
The 24 old prize demos are replaced by 161 (mid/note/pdf/yaml); _readme.csv and
provenance.json regenerated. Committed on maurice (the work lived in the main checkout,
sanctioned per git_sop "committing on maurice"), master ff'd to it.

Doc drift fixed in the same commit: data/counterpoint/subjects/_readme.md table row,
the prize-poverty ratio (1.2 % vs 0.04 %/pair = ~30x, was ~40x), the seed-budget
sentence, and the subject_all.yaml status line.

HELD OUT of the commit, for an operator ruling (all left in place in the working tree):
1. 4-4_2bar_bar_2v/subject_all.yaml -- 290 MB. The readme's design anticipated "tens of
   MB"; the largest blob in the repo's history is 6.4 MB and a blob on master cannot be
   undone (history rewrite forbidden). Untracked but kept beside the frame, so the CS2
   layerer still finds it locally.
2. 3-4_2bar_bar_3v/ -- an unregistered 3/4 2-bar 3-voice frame (dcp_frames.yaml is 4/4-only,
   ruling 2026-08-16; no 2-voice parent frame in the library; no demos; its source manifest
   at output/subjects_dcp root is gone; no genre consumes it).
3. src/subject_generator/subject_dcp_layered.py -- a one-line working-tree hack: a second
   src_manifest assignment overriding ALL_MANIFEST with PRIZES_MANIFEST (first assignment
   dead, the assert message still names subject_all.yaml, contradicts the readme). It
   apparently served the un-promoted scratch layered sweep output/subjects_dcp/4-4_2bar_bar_3v
   over the 500 curated rows instead of the 290 MB all-set. Needs a canonical form, not a commit.
4. docs/Tier6_Reference/serenda_logo.png -- unrelated binary change.

Gate: validate.py OK (338 findings); 100 targeted subject-cluster tests green
(duetto_devices reads the new manifest's grail rows through pair_from_survivor).
Confirming compose (predict-before-run): canon C seed 1000 -- predicted draw = major row
1000 % 276 = 172, the seed-245 subject, degrees 1 6 3 4 2 3 2 1 2 5 (16ths then 8ths);
trace "subject admitted at draw 1/8", dux quotes it note-for-note from bar 1; 26 bars,
386 notes, 0 errors, 3 warnings. (A bourree compose was a null test: the periodic gait
never calls the subject source -- only canon_draw and the imitative model do.)

Worktree serenda-wt/unified-close (branch s/unified-close, c270e24d not on master, staged
cadence changes, HEAD moving during this session) belongs to another live session --
untouched, not pruned. Nothing else to prune: the cleanup had no worktree of its own.
