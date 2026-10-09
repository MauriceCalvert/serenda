## 2026-10-09 (16:38) — Capriccio: occasion and slice renamed (capriccio, manualiter_toccata) so the organ genre takes toccata; every note unchanged

His answer, 2026-10-09: "Rename both" -- before the organ toccata, our genre gives up the name `toccata` wherever it
was ours, so the organ genre takes it whole.

- The OCCASION: `capriccio.yaml` `occasion: capriccio`; `legality.yaml`'s row `capriccio: {group: free, default_form:
  sectional}` (was `toccata`). It selects the Form and prints in the score header; it feeds no draw.
- The SLICE: `data/mined/toccata/` moved to `data/mined/manualiter_toccata/` (git mv, the files untouched);
  `plan_models: manualiter_toccata`; the loaders' defaults (`paired_rules.RULES_PATH`, `link_rules.LINKS_PATH`), the
  miners' output paths (`mine_toccata_openings`, `_adagios`, `_ideas`, `toccata_links --out`), the docstrings,
  readmes and tests that name the files.
- `vocabulary.md` (toccata): the occasion and slice are ours and renamed; the corpus side keeps his title -- the corpus
  form label, the studies and miners, and the labels the miners write inside the mined files (`toccata_openings`,
  `toccata_adagios`, `toccata_fugues`, the last also the fugue's `restatement_variation` in suites.yaml). Those are
  corpus-stamped artefacts: renaming them means re-mining from today's canonical.db (rebuilt after fugue_ideas was
  mined, so its numbers could move) or hand-editing a mined file, and neither is a rename.

Screen: the four works, every `.note`, `.mid`, `.human.mid` and `.trace` against the cleanup's baseline (see below).
Tests: the 11 files the rename touches, 226 passed.
Screen result: all four works byte-identical to the baseline, 52 of 52 files.
