# analysis

Use the analysis harness for structure, grammar and vocabulary. Start with a named slice and its validated payload, then choose the whole-piece or opening workflow. The committed outputs record the evidence behind any material promoted into composition.

The **banalyser harness** — the read-only half of the project. It extracts structure,
grammar and vocabulary from the corpus DBs; it never composes, and **it never writes the
corpus**. `run.py` prepares the payload the workflows consume, and `workflow_args.py` is
the CONTRACT between the two: the `data/mined/<slice>/payload/` layout, the `Feat`→short-key
projection, and `load_args`, the loader that proves a slice folder still satisfies both. A
workflow is launched with `{repo_root, slice}` alone and derives every path from it (#0276),
so that loader is the only thing left that reads the payload whole — which is why it refuses
a drifted folder rather than letting the agent step analyse the wrong movements.
`workflow_sample.py` decides the other half of that contract: WHICH movements the
per-movement agent phase reads (#0277). The mine reads the whole slice because movements are
free there; the agent phase is one agent per movement, so it reads a deterministic sample
chosen to SPAN the slice's texture space rather than to head its catalogue order.

**Nothing in this package is runnable.** Under A010 it is library code; every entry point
lives in `tools/analysis/` and imports back into it — `run_cli.py`, `features_cli.py`,
`form_digest_cli.py`, `piece_digest_cli.py`, `dossier.py`, `decorate.py`, `analyse.py`,
the `*_build*` builders, the miners, and the proof round trip. Run them by path with the
checkout's own interpreter; the `python -m analysis.*` route is gone.

## The corpus contract (the precondition, not part of this package)

Analysis READS `corpus/canonical.db`; building it is the corpus pipeline's job —
`src/corpus/tools/canonical/`, driven by **`tools\corpus\build_canonical.cmd`**, which is
smart and idempotent (operator ruling 2026-08-04): run it any time and it redoes only the
stale suffix of load → quantise → select → decorate (Tier 1, phase 8) → interpret (Tier 2,
phase 9), ending on the mandatory `canonical_certify` gate. The decoration and
interpretation passes LIVED here once (`analysis/decoration/`, `analysis/interpret/`); they
were retired into the corpus pipeline when the entity model landed, because they write the
corpus and this package must not. What remains here only consumes their tables.

**The engine refuses a stale corpus.** Every pass stamps `tDerivation` with its code
version; `analysis_engine` phase 1 checks the interpret stamp against the running code
(`corpus_provenance.require_current_interpret`) and refuses to mine a Tier-2 layer the
code has moved past. The fix is always the same one command: `build_canonical.cmd`.

## Inputs and plumbing

- `io/` — the one analysis-grade corpus reader, the canonical-schema loader, movement
  selection, and corpus provenance (the stamp gate above). A slice is named on the command
  line and addressed by CATALOGUE (`io/selection.py`); the six committed `worksets/*.yaml`
  descriptors are gone, because they pinned raw piece ids and ids do not survive a corpus
  rebuild.
- `workflows/` — the form and opening workflow definitions. The [local runner](workflows/_readme.md) uses the original scripts, saving individual profiles and the bounded slice result.
- `contract/` — the frozen result schemas plus the prose-dossier renderer.

## What it reads from the corpus

The Tier-1 decoration and Tier-2 interpretation tables (`tNoteDeco`, `tSlice`,
`tVertical`, `tKeyArea`, `tHarmony`, `tCadence`, `tSection`, `tTheme`, `tMovementClass`,
…) — written by phases 8–9 of the corpus build, gated by certify invariants 13/14, and
consumed here read-only. `tools/analysis/analysis_engine.py` `TABLE_READS` declares
exactly which tables the engine reads and why the others are deliberately not read.

## Measurement

- `features/` — per-voice and per-piece feature records.
- `binary_journey.py` — the key journey inside two repeated halves, read from EXPERT local keys and the repeat
  map (`tScoreChord`, `tScoreMeasure`; scarlatti_genre.md S2.6): the medial, the settle and regain fractions, and
  the table `tools/research/mine_binary_plan.py` writes.
- `phrase_cadences.py` — where a binary movement CLOSES inside each half, read from the experts' cadence marks
  (`tScoreMark`; scarlatti_phrase_design.md S2.1): each half's cadences by bar, type and key; the gap sample and the
  interior types by third that `tools/research/mine_binary_phrases.py` writes (`tools/research/scarlatti_phrase_cadences.py` reports).
- `phrase_returns.py` — which expert phrases RETURN an earlier phrase's material (start-aligned point matching under one
  level shift; `tools/research/scarlatti_phrase_returns.py`, its `--control` 0-1%) and the material table the miner writes.
- `phrase_texture.py` — how each hand chords inside an expert phrase (chorded, where it starts, persistence; P3,
  `tools/research/scarlatti_phrase_texture.py`).
- `phrase_heads.py` — how each expert phrase's opening figure (its first k upper notes) relates to the earlier
  phrases' (same / intervals / inverted / rhythm / contour / new), and the heads table the miner writes (H1,
  `tools/research/scarlatti_phrase_heads.py`).
- `keyboard_texture.py`, `keyboard_texture_table.py` — the right hand's FIGURE bar by bar (scarlatti_genre.md
  S2.7): how a bar stands to the bar before (exact / transposed / diatonic / contour, else rhythm or new), the
  restatement's shift in diatonic steps, the bar's rhythm cell; the per-movement fold and the per-metre table
  `tools/research/mine_keyboard_texture.py` writes.
- `keyboard_grips.py`, `keyboard_grips_shape.py`, `keyboard_grips_chain.py`, `keyboard_grips_table.py` — each
  hand's lockstep CHORDS, its grips (scarlatti_genre.md S2.8, docs/Tier3_Design/scarlatti_grips/design.md S6.3):
  per staff the eligible onsets (`common.grip_eligibility`; the upper staff's only where the lower sounds), the
  grips (two or more pitches, one release, within the hand), each grip's class and context (the line's role in the
  expert label and the interval below it; the bass's band and the shape above it -- the classes themselves are
  `common.grip_classes`, shared with the surface's grip candidates); the chain a hand walks and its
  anonymous per-movement row (R3: chord-using sonatas only) with its longest passage and re-strikes (`longest`,
  `restrikes`, G3d.2); each grip's line ROLE and the lower staff's built-shape class pairs (G3d.2); and the
  per-metre table `tools/research/mine_keyboard_texture.py` writes beside the figure plan.
- `pattern/` — point-set pattern discovery and the chord-placement study (W4-01/W4-02,
  docs/Tier3_Design/scarlatti_grips/studies/): onsets and points in the experts' local key (`pattern_points`), exact
  seeds by SIA / SIATEC and the Forth & Wiggins cover (`pattern_sia`), fuzzy occurrences by partial matching
  (`pattern_partial`), chord agreement across occurrences (`pattern_agree`), each onset's context from the expert
  layer (`pattern_context`, `pattern_context_hands`) and a validated discriminative miner (`pattern_mine`); run by
  `tools/research/scarlatti_chord_placement.py`, `scarlatti_chord_context.py`, `scarlatti_chord_predict.py`.
- `style/` — the style scorecard's measures (W4-03, `style_metrics`): chords, figures, hands, line and repetition of
  one keyboard piece from its notes, the same definition for a Scarlatti sonata and one of ours, and the two-tune
  detector (`two_tune_*`, scarlatti_two_tunes.md T1); run by `tools/research/scarlatti_style_scorecard.py` and
  `tools/research/scarlatti_two_tunes.py`.
- `harmony/` — measurement over the Tier-2 chord grid: what a named chord's TONES do in the
  notes underneath it, as opposed to what the chord is called (#0291 question 3, driven by
  `tools/research/mine_seventh_realisation.py`).
- `form/` — whole-piece form digests and their windowing (`form/tier2_report.py` is the
  corpus-stated digest: key-area path, cadence list, section spans, themes, class).
- `piece/` — the form-agnostic single-piece digest (surface profile, self-similarity,
  texture).

## Mining and proof

SOURCE packages; these names never appear under `data/mined/<slice>/`. What each writes
there is a flat FILE, mapped phase-by-phase in `data/mined/_readme.md`:

- `device/` — the device analyser proper: DECORATE → DETECT → RELATIONS, mining figures,
  devices and harmonic sequences from a work-set and turning the found vocabulary into a
  grammar. Writes `decorated/<id>.txt`, `detected_raw.json`, `grammar.json`,
  `grammars/<slice>.yaml`, `figure_recipes.yaml` + `figure_recipes.evidence.json`.
- `gesture/` — composer-character gesture mining and the gesture ruler. Writes
  `gesture_grammar.yaml`.
- `proof/` — the round trip: execute a mined `grammar.yaml` back into notes, then recover
  the grammar from them. An acceptance gate for COMPOSED output; it writes nothing into
  `data/mined/<slice>/`.
- `anticopy/` — the anti-copy gate, the other acceptance gate for composed output: a piece's
  line against every movement its slice cites (contour and roots, HARD; exact interval runs and
  the landmark report, REPORTED), read-only by catalogue triple
  (`docs/Tier3_Design/cello_prelude_passage.md` §7.8). It writes nothing; its CLI is
  `tools/analysis/anticopy_cli.py`.

## Outputs

Everything a run reads or writes for a slice lands in `data/mined/<slice>/`, COMMITTED —
the pipeline's one data home (operator ruling 2026-08-02, `io/paths.py`).
`data/mined/_readme.md` maps every file to the phase that wrote it. The gitignored `runs/`
tree is gone.

- **Decorated pieces** — one `.txt` per piece from the DECORATE pass.
- **Discovery** — a discovery-schema JSON per slice, `detected_raw.json` from the DETECT
  pass, plus `detect` acceptance scores (precision/recall) alongside it. A discovery's
  piece ids belong to the corpus generation it was mined from, so it carries that corpus's
  stamp and is REGENERATED against a rebuilt corpus rather than repointed.
- **Grammar and vocabulary** — `figure_recipes.yaml` + `figure_recipes.evidence.json`, the
  per-type device-schedule grammars, the relations grammar JSON, mined `span_beats`, and
  the composer gesture-vocabulary YAML.
- **Reports** — per-piece JSON feature records, whole-piece form digests, the single-piece
  structural digest, and the workflow record: one `<kind>_dossier.md` + `<kind>_result.json`
  pair per workflow run. Dossiers are analysis DATA and live in `data/mined/<slice>/` with
  everything else (operator ruling 2026-08-04), never under `docs/`.
- **Proof artefacts** — `out.note` from executing a grammar, plus the recovered grammar for
  round-trip comparison.

## Committed artefacts

- `docs/` — the harness's own README and pass notes (method, not measurements).
- `proof/` — the round-trip proof's hand-written `grammar_min.yaml` and its `out.note`.

The former `discovery/` and `reference/` trees — committed catalogues, raw discovery JSON,
decorated samples and reference studies — were DELETED with the corpus rebuild. Every number
in them was measured against the retired `bach.db`, and every piece id in them addressed that
DB's id space, which `canonical.db` does not share (the corpus-provenance gate refuses such an
artefact outright). Analysis RESULTS are regenerated against the live corpus, not repointed.
