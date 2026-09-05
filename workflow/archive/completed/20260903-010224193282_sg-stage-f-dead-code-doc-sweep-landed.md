## 2026-09-03 (01:02) — SG Stage F — dead-code + doc sweep landed

SG implementation instructions Stage F (dead code + documentation sweep) landed on
master=maurice @c88bd80b (worktree s/sg-dead-code, pruned). Overnight unsupervised run.

Removed ~3700 LOC of verified-dead code across 5 reviewable commits (each verified
zero-consumer before deletion; suite collects at every step; byte-identical sweep proves
no behaviour change):

- bfe5431f (clusters A+B+H, one island): answer_generator.py (duplicate of counterpoint.answer),
  subject_library*.py (5 files), the subject_checker facade + subject_checker_cells/_treatments,
  subject_checker_voices.pair_has_parallel_fault. subject_dcp_stretto repointed to
  subject_checker_voices; subject_checker_test trimmed to the surviving voices surface.
- fbf77a1d (cluster C): the dead subject_writer yaml/stats sub-trees (7 files) + their test;
  subject_writer.py kept as the live constant facade (write_yaml/write_stats were never called).
- 85636c91 (cluster D1+D2): theory/subject_yaml.py, exordium_cell_parade.py (+ exordium_writer's
  dead import block/docstring), and 5 dead DTO classes (EntryValidityMap, CellStretchMap, CellTables,
  CompatEntry, SubjectPair) + domain re-exports.
- 29537d52 (cluster G): scattered dead functions (finalize_frame, _realise_pair_statement,
  select_stretto_offset, is_stretto_rank_genre + STRETTO_RANK_*, solve.is_feasible, 3 dead
  _QUIET_LOGGERS entries), with orphaned imports cleaned.
- c88bd80b (item 6): documentation sweep — superseded banners on the Tier4 subject_ specs +
  rules.md + answer_generator.md, CLAUDE.md row for the solver/DCP authority,
  counterpoint_solver_legal_set.md status ("No code yet" -> built), counterpoint/__init__ voice
  count, subject_generator_retirement.md status/lab note, and the drift the deletions created.

GATE (all pass): lawcheck --new-only clean (pre-existing L028 grandfathered); targeted
DCP/counterpoint tests 469 passed / 1 skipped / 0 failed; import_root_test clean for these
changes; a 5-unit 1-bar-2v sweep byte-identical to the 883aef3c baseline (subject_prizes.yaml,
_readme.csv, all .yaml/.note/.mid/.ly identical; only LilyPond PDF ModifyDate timestamps differ).

DEFERRED (judgement, unsupervised): cluster E (constants — entangled sg_constants<->sg_constants_tables
re-export chain wrapped around live tunable-loading + relaxation + rules.md, and the sg_tunables keys
are lab-coupled); cluster F (km-ratio — delicate import-time-assert rehome in the live
rhythm_km_templates chain); cluster D3 (GeneratedSubjectPair dead-field removal — central product DTO,
answer_type wants a supervised eye); item 5 / fork 9 (lab route — operator ruled 2026-09-03 the lab is
rewritten from scratch, ignore it).

NOTE (pre-existing, not Stage F): import_root_test check_only_the_sanctioned_bootstraps_survive fails
on 15 tools/mine_*/weave_* sys.path.insert bootstraps — red on 883aef3c before this work, the #0216
tool-bootstrap debt class, out of Stage F scope.
