## 2026-09-30 (11:54) — N-voice parts core K11: the periodic Form (the dances) by part, restated -- no note moved

**K11 of the parts-based N-voice core: the periodic Form (the shelved dances) by part, restated. No note moved.**

What changed (design `nvoice_parts.md` S10.6 items 132-139; build card K11):
- The gait's two parts are the formation's: `gait/gait_parts.py` resolves the MELODY (the formation's first part; the
  periodic Form plans no owner) and the BASS (its foundation), each with its instrument and its seat target from the new
  `data/seat_targets/gait_2v.yaml` (owner-selector keys: first_in_order 67, foundation 52, lift 0), named by the module
  constant `gait.gait_parts.SEAT_TARGETS`. `render_model_body` resolves them once and hands them to `render_gait`
  (which no longer reads `spec.lead_voice` or the layout); the drone reads the bass part through the same call; the
  bass search takes its first-beat target from `GaitBassBeat.target_midi`. `_emit_gait_bars` 16 -> 14 parameters.
- `GAIT_MELODY_TARGET_MIDI` and `FIGURATION_LOWER_TARGET_MIDI` deleted. Their only other reader,
  `register/melody_skeleton.build_frame`'s silent per-bar default, became the ASSERT the operator had ruled
  ("absolutely strict and canonical, no exceptions", `planner_authority_specs.md` S17 item 5; deferred only on "output
  can move", which the spec review measured false: no genre declares `surface:`, every test stamps every bar).
- A25 restated: the gait bass's "below the melody" refusal stays unconditional -- it is the gait's interval frame
  (`(melody - bass) % 12` throughout), not only L004's order; the distinct-body gait has no stage while the dances are
  shelved.
- Dead code deleted: the gait's development frame and span (`gait_dev_frame.py`, `gait_dev_span.py`; no caller since
  D3; this discharges A3's gait half), `_seam_bass_position`, `gait_walk_line`'s walking-line generator (A34; only the
  symmetric `_walk_parallel` stays), `GAIT_MELODY_CORE_COUNT_RANGE`, `FIGURATION_BASS_INVERSION_OFFSETS`,
  `FIGURATION_BASS_ROOT_BIAS`, and their tests.
- Restated, not built as written (the K10 lesson): item 88 (`FigurationSpec.lead_voice` "with the gait, their last
  reader") -- the gait is not its last reader (`melody_skeleton` is), so the field and its literals go at K12 with the
  surface package, under K12's Q1; S3.3's part-NAME-keyed gait file -- built selector-keyed (item 45's reason).
- Found and fixed on the way (not filed): `tools/allgenres.py` composed every genre file, the four shelved dances
  included, against the operator's 2026-09-21 shelving ruling; its roster now skips and reports them and `--only`
  refuses one (`tests/shelved_genre_test.py`, runbook, `constants_taxonomy` and `vector_resolver` text).

Method: site map `wf_396dcec7-065` (4 mappers + a critic); decisions and the build card written before code; spec
reviewed adversarially `wf_0e131042-813` (17 material findings stood, all folded -- among them the witnesses moved
out of `gait_parts` into `render_model_body`, and the skeleton's assert); build `wf_195a06a0-729` (three parallel
writers on disjoint files + an integrator; a first run was lost to a session crash, the tree patch-rebased onto master
`1f2bd51e9` and the build relaunched); built-diff review below.

Gate. Master moved twice during the stage; the tree was patch-rebased each time and the baselines re-taken in the
main checkout (`1f2bd51e9`, then `de4eef35e`, the landing base):
- Witnesses (`# K11-WITNESS`: bass part == the layout's bass, seats == 67 / 52, `pair_class == shared` in
  `render_model_body`; melody part == `spec.lead_voice` in `render_gait`; first-beat target == 52 in the bass search):
  0 firings over the five periodic machinery tests (62 passed = 64 - the 2 deleted seam checks) and the new tests.
- Q1 (62 items, performed pass, 32 workers): on `1f2bd51e9` with the witnesses in, 1630 files identical and 5
  differing ONLY by the checkout path inside two pre-existing refusal messages (003, 007; the baseline is composed in
  the main checkout, the stage in the worktree); after the strip, 1635 identical to the witnessed read. On
  `de4eef35e`: 1633 identical, 3 differing only by that path in 007's refusal; every exit line identical. Plan mirror
  (82 plans) and chromatic probe (32 files) identical at every read.
- Strip (19 lines); pyflakes vs HEAD 0 new; the word-bounded deleted-name grep empty; lawcheck `--new-only` clean;
  M008 within caps (largest `gait_span.py` 75); `validate.py` OK; targeted tests 32 files, 704 passed (24 concurrent processes, on `de4eef35e`).
- Built-diff review `wf_f618c559-61a`: two doc sentences fixed (the drone's data flow; a test docstring citing the
  stripped witness); two claims refuted (the dormant `surface:` path already refused every compose before K11).
- Tests added: `tests/gait_parts_test.py` (keyboard; a duo_2 consort; a past-the-loader formation with the foundation
  at part 1, where a rank read gives 2; two must-rejects), the gait file's pin, the skeleton assert's must-reject, and
  a check that the bass search reads the beat's own target.

Next: W (the weave by part), then K12 (which now also owns the `lead_voice` field, `melody_skeleton` and the three
shared rank reads on the periodic path: item 138).
