# models

**Model architectures a Form follows, one file per model piece.** Where a genre's music is best
made by following ONE real piece's plan in a new key — its bar count, phase order and proportions,
key itinerary, pedal runs, climb and close — that plan lives here, and the genre names the
directory with `plan_models:` (`data/genres/_readme.md`). The Form draws one model per piece and
never recombines two (`docs/Tier3_Design/cello_prelude.md` ruling R4). The directory name is data,
never a genre name in code (M010).

Every value is a promotion of a mined measurement, not an authored number; each directory's test
re-reads the cited mined leaf and fails on a disagreement.

## Map

- **`cello_prelude/`** — BWV 1007 and 1009, the two major models of the solo cello prelude, read by
  the `solo_line` Form. The file contract, the derived-field rules and what the files deliberately
  do not carry are in its `_readme.md`; the proof is `tests/analysis/cello_prelude_model_test.py`.
