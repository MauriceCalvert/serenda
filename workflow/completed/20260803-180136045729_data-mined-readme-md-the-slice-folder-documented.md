## 2026-08-03 (18:01) — data/mined/_readme.md -- the slice folder documented

Operator asked for a concise explainer of what a data/mined/[slice] folder holds.

WRITTEN: data/mined/_readme.md. One table mapping every artefact to the phase that
wrote it and what it holds (provenance/run records, the piece/form/tier2 digests,
features.json, detected_raw.json, gesture_grammar.yaml, the phase-8 payload +
args.json hand-off, decorated/, grammar.json, grammars/<slice>.yaml,
figure_recipes.yaml + its evidence), a short "which file answers which question"
section, and the two rules that make the directory safe to read: ids are
corpus-generation-scoped (regenerate, never repoint) and the slice is the category.

OUTSTANDING ISSUES FOUND WHILE READING, RESOLVED BEFORE THE COMMIT (the new
way_of_working protocol -- carry, then drain at the clean state):

- src/analysis/_readme.md claimed the discovery JSON is written to a "gitignored
  runs/, never committed". That is the pre-ruling layout; runs/ is gone and the
  ruling puts everything in the committed data/mined/<slice>/. Corrected, with a
  pointer to the new file.
- src/analysis/device/_readme.md OUTPUTS listed runs/<label>/detected_raw.json.
  Corrected.
- tools/analysis/mine_figure_recipes.py docstring said it writes "under runs/<name>/"
  while its own code calls mined_dir(); its --name help said "label for the run dir".
  Both corrected.
- tools/analysis/analysis_engine.py phase-11 docstring said mine_figure_recipes wrote
  to analysis/runs/<name>/ "rather than to data/", and --name help said "label for the
  run dir". Both corrected.

NOT RESOLVED -- REPORTED TO THE OPERATOR: data/mined/inventions/ predates the
span_bars leg, so its grammar carries no span_bars while data/mined/preludes/ does.
Re-mining is a data change in the main checkout, not a doc change, so it was not
done here. The readme states the asymmetry rather than hiding it.

Docs only, no engine behaviour change -- no compose, no Bob/Chaz. Both touched
python files parse; validate.py OK, 265 findings valid.
