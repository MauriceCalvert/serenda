## 2026-09-29 (08:12) — N-voice parts core K7: frame homes by part

Stage K7 of the parts-based N-voice core (docs/Tier3_Design/nvoice_parts.md S3.1, S9.1 S40-S45, A22, A23; S10.6 items 68-76; nvoice_parts_build.md K7), built under the operator's /goal delegation of 2026-09-28. The register frame's homes are drawn by part. No note moves.

Built (the source and data by an agent to my spec, reviewed by me):
- The register artefacts (`data/mined/{preludes,inventions,preludes_3v}/register_frame.yaml`) are keyed by ROW NAME (item 70): `schema: rows`, `rows: [upper, lower]` (3-row: `[upper, middle, lower]`), per-movement `rows:`, `gap_q` `upper_lower`, dispersion `home_upper` / `apex_h_upper` / `opening_upper`. Every value, null, id, bound and row order is unchanged.
  - The FIRST row carries the apex span and the quantile-drawn fields, as a schema rule the loader enforces (item 71).
  - A leftover `ranks:` key is refused.
- The frame draw loops the formation's parts and reads each part's declared `artefact_row` home. The salt and voice key are the part index. The feasibility clearance is over `order_pairs()` (item 72).
- It refuses by name:
  - a scoring with no formation;
  - a home kind other than `artefact_row` ("drawn from T1");
  - a row the artefact lacks;
  - a 3-row artefact (KB3) (item 76).
- The axes' columns follow the rows.
- `register_rank_rows` reads `rows:`. Its 3-row fields moved to the new `planner/register_rows_inner.py` (the M008 split). The engine no longer reads `common.constants_rank`, which stays for the kept tools and gains `ROW_OF_RANK` (item 75).
- duo_2 and one_player_2 declare `artefact_row` homes (upper, lower) (item 69). This restates exactly the draw SD has made since K2: the frame-drawing genres read the `preludes` rows whatever the formation. Their `band_centre` could not have been drawn (no shape, apex, opening or gather). D018 debt: a duo's own mined rows are owed.
- The writer tools emit the row schema.
- A22 moved to K8 (item 74). A23's comment was reworded.
- Correction recorded (item 68): the window work is T1's and S35's shared-only gate is M4's (with SD added):
  - `principal_of`'s window candidacy;
  - `partner_side` geometry and `free`;
  - a secondary's seat target from its home;
  - the `domain_formation` split those need.
- Docs: design items 68-76 and the row notes; an agent's sweep of the readmes, the specs and the artefact documentation.
- Tests and tools: an agent swept them.
  - The row-schema must-rejects.
  - The draw reads each part's DECLARED row, shown on a formation whose part 0 names the lower row.
  - The draw's refusals.
  - The formation-less frame tests got formations.
- The doc sweep also corrected the live forward references that still named K7 for the window work (source comments, the readmes, register_authority, prelude_voices) to T1 or M4 (item 68).
- Not covered, pre-existing: the artefact writer `tools/mine_register_frame.py` has no test file, and `mine_register_frame_ranks.schema_comparison` has no test. Both are schema-reproducible only (#0484).

Witness (transient, E008; nothing committed):
- 6000 frame draws from a HEAD copy against the new tree were identical, refusals included. They covered keyboard_2, seven duo_2 consorts, violin_duo and harp, preludes and inventions, 4 lengths and 75 seeds.
- A field-by-field value check of the old and new artefacts under the name map passed: preludes 809 scalars, inventions 370, preludes_3v 1053. Key order and scalar type were checked too. A mutant run showed the check rejects a changed value, int vs float, a swapped row and an old key.
- The plan mirror's 82 plans are identical on master's checkout and this tree.

Gate: 652 targeted tests pass (every changed test and tool test file, the row-schema and draw must-rejects, the draw-by-declared-row and apex-row checks with three draw mutants each caught, the five periodic machinery tests, the chromatic tests); lawcheck clean on every edited file; M008 within the caps (register_rank_rows 68 after the split, register_frame_load 75, register_frame_draw 75); validate OK. Q1: every set plus SD, performed pass, against q1/k6_after (compose tree = master 59549d1fe): 1464 files identical, exit codes and file counts identical, no file only on one side (a smoke over N2, SD and I first). Chromatic probe: 32 of 32 identical. The prediction (identical) held.
