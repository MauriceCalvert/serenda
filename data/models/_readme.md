# models

**Model files, one per model piece, each holding that piece's architecture and surface tables.** The
genre names the directory with `plan_models:` (`data/genres/_readme.md`). Ruling R4
(`docs/Tier3_Design/cello_prelude.md`) had a Form draw ONE model per piece and follow its plan in a
new key; **R10 retired that draw** (`docs/Tier3_Design/cello_prelude_rules_layer.md` S12.1). No piece
follows a model now: the solo line's plan is drawn from the promoted rules, and a model file supplies
only its SURFACE tables, for a piece in its own metre (`cello_prelude/_readme.md`). The directory
name is data, never a genre name in code (M010).

Every value is a promotion of a mined measurement, not an authored number; each directory's test
re-reads the cited mined leaf and fails on a disagreement.

## Map

- **`cello_prelude/`** — BWV 1007 and 1009, the two major models of the solo cello prelude, whose
  surface tables the `solo_line` Form's `weave` engine reads (1007 for a 4/4 piece, 1009 for 3/4). The file contract, the derived-field rules and what the files deliberately
  do not carry are in its `_readme.md`; the proof is `tests/analysis/cello_prelude_model_test.py`.
