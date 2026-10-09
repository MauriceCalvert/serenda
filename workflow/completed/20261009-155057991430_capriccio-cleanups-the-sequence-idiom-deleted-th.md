## 2026-10-09 (15:50) — Capriccio cleanups: the sequence idiom deleted, the sectional Form's integration tests, slices from data; every note unchanged

The operator, 2026-10-09: "do the cleanups then ask me questions", on the capriccio code review (two read-only studies:
what the capriccio development taught, and whether its code is clean and reusable for the organ toccata).

Built, every capriccio note unchanged:
1. **The sequence idiom deleted** (retired on his ear, S4i): 12 modules (`planner.sequence_{draw,witnesses,path,keys,
   pitch,lines,figure,link_variation,plan}`, `realizer.realize_sequence`, `common.domain_sequence`,
   `composition_model.sectional_sequence`), their branches through `sectional`, `_layout`, `_plan`, `_sections` and
   `_close`, the `FigurationSpec.sequence` door, `FIGURE_FAMILY_SEQUENCE`, `SECTIONAL_IDIOM_SEQUENCE`,
   `SEED_LINK_VARIATION_SALT`, `seq.yaml` and `tools/mine_toccata_sequences.py`, `capriccio_sequence_test.py` and the
   item-9 checks of `capriccio_omissions_test.py`. `sequence` left `VALID_IDIOMS` and `legality.yaml`, and joined
   `vector_resolver._RETIRED_IDIOMS`: `--idiom sequence` is refused with its reason. Kept: `link_rules` and
   `sequence_links.yaml` (the fugue's episode variation), `tools/toccata_seq_study.py`, `planner.sequence_progression`.
   Record: toccata_implement.md S4i's last paragraph; toccata.md S6q's status.
2. **Integration tests** `tests/sectional_sections_test.py`: `build_sections` through the driver's chain to the plan,
   the chordal body `plan_chordal` planned under it, and the opening's four-part support rendered by
   `realize_inner_support`; every roster genre on the sectional Form (M010), one major and one minor key; must-reject:
   a spine from another draw, a support span without its plan.
3. **The fugue hooks' slices from data**: `paired_ideas.paired_slices` finds each slice by the `slice:` its mined
   `fugue_ideas.yaml` gives (two folders naming one refused); `entry_variation`, `entry_pairs`, `key_arrivals` and
   `episode_variation` share it instead of four copies of a hard-coded `SLICES` lookup, and `link_rules.links_path`
   reads the slice's own `sequence_links.yaml`.
4. **Shared constants**: `APPROACH_BARS` (two copies), the chord-tone and chord-third intervals and the inner leap
   (three copies across `support_inner`, `chordal_cost`, `support_beats`) now in `common.constants_sweep`.
5. **Names after the rename**: the genre file's header, `legality.yaml`'s comment, `capriccio_fugue.py`'s docstring
   (it writes `<occasion>_<key>_<seed>`), `section_join` and `paired_ideas`' prose; seven comments the rename had
   wrongly changed restored (Bach's toccatas, the praeludium, an August genre list).
6. **Small**: the toccata study tools' default `_DB` found the corpus only from a worktree; now the main checkout's
   from anywhere (`tools/main_corpus.py`). Unused imports and a placeholder-less f-string. Readme entries for the
   capriccio's ~50 undocumented modules (planner, realizer, composition_model, common, paired_ideas, assembly) and
   the mined readme's toccata rows.

Screen (E012, before and after in this worktree, at once): capriccio_fugue C/1002 and Dm/1000,
capriccio_arioso_fugue Gm/1005, capriccio_imitation_fugue D/1004 -- every `.note`, `.mid`, `.human.mid` and `.trace`,
each movement and the joined work, byte-identical; checker 0 errors on all four. Tests: the 22 affected files and the
census test pass (397 passed, 6 skipped, 6 xfail); the whole suite collects.

Not done, put to him: the searches' budgets (one policy or three), the chordal search's `fallbacks`, the
`toccata` occasion and slice names before an organ genre, the two-part support path, the unread link-rule fields,
`paired_compose`, `ORNAMENTED_SHARE`.
