## 2026-09-23 (23:59) — Violin V1 build step 6 to the compose: the genre, gm_program 40, the valve, the pre-registration

Build step 6 of the solo violin prelude's V1 (`docs/Tier3_Design/violin_prelude.md` §11.10 item 6), done up to the
compose and not including it. It is uncommitted in `serenda-wt/violin-prelude` (`s/violin-prelude`). No hard stop fired.

**Built**
- **The genre.** `data/genres/violin_prelude.yaml` carries exactly §11.7's keys:
  - `line_engine: passage` and `walk_grammar: cello_prelude` (PROVISIONAL);
  - `plan_models: violin_prelude` and `consort: violin_unaccompanied`;
  - `engrave_solo`, `base_subdivision: 16` and `metre: [3, 4]`;
  - `voice_count: 1`, `occasion`, `form`, `idiom`, `harmonic_rhythm`, `scope`, `default_affect: Freude` and
    `humanisation_intensity: 0.4`;
  - no `figure_hold_windows`.
- **`gm_program: 40` in `violin.yaml`.** Its only readers build `Instrument.gm_program`, which reaches the `.mid`
  program change and the humanise sidecar, and nothing that composes. Read through each consort's scoring, the
  violin voices move from 6 (the harpsichord fallback) to 40:
  - `violin_cello` voice 0 (`canon_contrary`, `canon_fifth`, `canon_third`);
  - `violin_duo` voices 0 and 1, and `violin_solo` voice 0 (no genre binds either);
  - `violin_unaccompanied` voice 0 (the new genre).

  No `.note` moves.
- **The step-4 stand-ins, retired now that a genre names the slice.**
  - The frame and passage fixtures read the slice, the walk grammar and the instrument off the roster's
    passage-engine genre (`engine_field`; the instrument is the one voice its consort binds), and the engine's
    name off `PassageEngine.name`.
  - Both `_population.yaml` files drop `instrument:`, because the consort is its one definition (A007).
- **The piece-free valve.** Every slice a `solo_line` genre reads, its `plan_models:` and its `walk_grammar:`,
  must now declare a `_population.yaml`. The new must-reject fixture is a solo line planning from, walking on,
  or naming no declared slice.
- **Docs:**
  - `data/genres/_readme.md`: the solo-line section, `base_subdivision`, and "required by the weave engine";
  - `src/composition_model/_readme.md` and the `solo_line.py` docstring;
  - the runbook's §1 (the solo-line genres and V1's gate);
  - the slice readmes, `data/grammars/_readme.md`, `data/consorts/_readme.md` and the rules layer;
  - `violin_prelude.md`: the status line and the §11.6, §11.7 and §11.10 step-6 built notes.

**Dry resolution** (no compose). `violin_prelude` B seed 1000 resolves to:
- 3/4, the passage engine, the cello walk grammar, the path B B F♯ B and 27 bars;
- scoring compass [55, 96], open strings G3 D4 A4 E5, program 40.

**Pre-registration (§11.12).** The seeds were read from the `L1 Frame draw` lines alone, seeds 1000–1039, before
any walk or note existed:
- B major early h1: **1004**;
- G major late h2: **1006**;
- B♭ major late h1: **1000**;
- B minor early h2: **1003**.

**Placements.** Each was read from the trace the engine's own `plan_spine` writes, through the resolved brief and
the consort's scoring.
- Every one is candidate #1 with 0 skipped.
- The lengths are 22, 29, 27 and 24 bars.
- T, D, the apex, the pins and the walkers are §11.12's. The section root paths over every walk are §11.11's:
  31,020, 24,090, 38,544 and 58,724 walks.
- Every bar the placement forces is §11.12's note for note: the openings, the summit, the return, the last bar,
  each fixed first bar, and every pin passage on each root path.

The prediction file was written before any compose (scratchpad `build/v1_prediction.md`).

**Gate**
- **Targeted tests:** 507 passed, 8 skipped, and 1 failed, the known pre-existing
  `cello_prelude_grammar_test::check_every_cited_mine_carries_the_promoted_corpus_stamp`. They covered:
  - the frame and passage tests (8 files) and the engines test;
  - the valve and the cello grammar test;
  - brief keys, block keys, retired knobs, chord quality, close coverage, texture, the metric row and
    instrument playability.
- **Laws:** `lawcheck --new-only` exits 0, and `validate.py` is OK.
- **Cello identity screen** (C, D, B♭, Dm, seed 1000, `after_step6` against `after_rebase`): `.note`, `.mid` and
  `.trace` are byte-identical, and each `.brief` has 74 fields with 0 differing.

**Next** is the compose: each registered piece composed ONCE, then read blind by Bob under §11.13's release rule.
