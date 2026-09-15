# `data/mined/` — the analysis pipeline's one data home

One folder per **slice**: `data/mined/<slice>/`. A slice is a genre-coherent set of
canonical-corpus movements (`inventions` = the 15 two-part inventions, `preludes` = 96
preludes). Everything the analysis pipeline reads or writes for that slice lives in its
folder and is **committed** — a mined grammar is corpus work, not scratch, and the digests
that produced it are the same claim about the same corpus generation (operator ruling
2026-08-02; `src/analysis/io/paths.py`).

**The slices on disk** (corrected 2026-09-15: this readme named two; five are committed).
`inventions` (15 movements), `preludes` (96, `--max-actuators 4`) and `motion_preludes` (20
preludes named by BWV number; the `prelude` genre's `schedule_type`) are full device-schedule
mines. `canon2v` (11 movements, `--genre canon --max-actuators 2`) carries no `grammars/`,
`figure_recipes.yaml`, `cell_vocabulary.yaml` or `run.json`, and is **evidence only**: three
Tier-3 design docs cite its measurements and no code reads it, a legitimate state for a mined
slice. `sinfonias/` holds one file, `weave_grammar.yaml`, written by
`tools/mine_sinfonia_weave.py` rather than this pipeline; no `src/` or `tests/` code loads it.
`_corpus/` is not a slice: its corpus-wide tables have their own `_readme.md`. Beside the
pipeline's own files, three tools write into a slice folder: `tools/mine_prelude_journey.py`
(`prelude_journey.yaml`), `tools/mine_prelude_cadence.py` (`prelude_interior_cadence.yaml`) and
`tools/mine_prelude_break.py` (`break_grammar.yaml` — per piece the two-voice contract, the
harmonic clock, the form events with their crest window, and the pooled rates; the prelude break
plan's alphabet, `docs/Tier3_Design/prelude_break_plan.md` §5.2).

Produced whole, or not at all, by one fail-fast run:

```
tools\analyse.cmd --genre invention --name inventions
```

Twelve phases in order, from the **main checkout** (the corpus DBs are gitignored and live
only there). Re-running a slice overwrites its folder; there is no partial update.

## What each phase leaves behind

| Path | Phase | Holds |
|---|---|---|
| `provenance.json` | 6–11 | The slice as the **query** the operator named (never as the ids it resolved to), the corpus **stamp** (schema + `derivations`), and the movement ids selected. The gate that catches a stale artefact. |
| `run.json` | all | Per-phase seconds and reports — corpus layer row-counts, how many movements were selected, and every **drop** (unbarred movements, single-stream openings) with its reason. |
| `piece/<id>.txt` | 3 | Per-movement digest: surface occupancy, streams, currency mix, texture, landmarks, bar-pair recurrence. Form-agnostic. |
| `features.json` | 4 | One numeric row per movement over its opening 128 notes — key, metre, duration profile, homorhythm, imitation lag, bass step/leap, register. The table every later threshold is taken against. |
| `form/<id>.txt` | 5 | Whole-piece form digest: a 4-bar window table (currency, notes/bar, treble:bass, homorhythm, register, bass root) and the derived tonal path. Heuristic. |
| `tier2/<id>.txt` | 5b | What the **corpus states**: key areas, cadences, sections, themes, classification — each with its `method` and `confidence`. On disagreement with `form/`, this wins. |
| `detected_raw.json` | 6 | DETECT output in the discovery schema: per movement, its `figures` and `devices` with the bars each occupies (`S:1,3-5;A:8-17`), and the whole-piece `rules` that fired. Corpus-stamped. The input to phases 10 and 11. |
| `gesture_grammar.yaml` | 7 | Composer-character gesture vocabulary mined from the slice: `marginals` (melody and bass tonal/rhythmic counts), `succession` (what follows what), `conversation` (how the two voices trade), `imitation`. |
| `payload/` + `args.json` | 8 | The hand-off to the agent step. `payload/opening/<id>.note` is the first 128 notes as `.note` text; `payload/form/` and `payload/tier2/` are the two digests; `payload/feats/<id>.json` is the projected feature row. One file per movement per kind, because the AGENT that needs it opens it — a workflow is launched with `{repo_root, slice}` and derives every path from that, so nothing is transcribed into the launch (#0276). `args.json` holds the roster, the agent-phase `sample` and the feature table, and no absolute paths: those pinned this committed folder to whichever checkout wrote it. The **sample** is the subset the per-movement agent phase reads (#0277) — 15 movements by default (`--sample N`), chosen deterministically to span the slice's texture space, because that phase is one agent per movement while every phase above it is free. **This is where the deterministic engine stops.** |
| `decorated/<id>.txt` | 9 | The slice decorated bar by bar, one line per voice, each note a `PITCH:DEG:RHY:FLAGS` token (degree against the tonic, note value, chord-tone/NCT and dissonance-vs-bass flags), with the bar's harmony in the header. The file states its own legend. Phase 11 mines it. |
| `grammar.json` | 10 | The device **relation** graph: chronology (where in the piece each device sits, 0–1) and containment. |
| `grammars/<slice>.yaml` | 10 | The mined **device-schedule grammar**: a length knob `R`, START/END bigram counts over the device alphabet, per-device `span_bars` (how many bars each device runs), and `members[]` — each movement's own device path, for the fidelity dial. Composition reads `data/grammars/device_schedule/`; promoting one there is a separate, deliberate act. |
| `figure_recipes.yaml` | 11 | How each figure is **realised**: currency mix, contour, notes per run, axis interval. Only parameters free of the figure's own shape-predicate are mined. Not the live `base_recipes.yaml`. Promoted the same deliberate way as the grammar, and to the same place: it becomes the `figures:` span of `data/grammars/device_schedule/<slice>.yaml`, so one file per slice carries everything mined from that slice. |
| `figure_recipes.evidence.json` | 11 | The acceptance evidence behind those recipes — n, self-keep recall, the confusion matrix against every other figure, and global coverage. |
| `cell_vocabulary.yaml` | 12 | Each source movement's **invariant cell** — the bar figure it demonstrably TILES, as its rhythm, its modal real contour, and the scale degrees the source anchored it on — plus the exclusion ledger (a through-composed movement contributes nothing, and says so). The vocabulary a `cell_source: mined` genre draws its figure from; promoting one to `data/grammars/device_schedule/<type>_cells.yaml` is a separate, deliberate act. |
| `<kind>_result.json` | workflows | The `opening`/`form` workflow's structured return — `{coverage, taxonomy, vocab, [reuse,] verds}`, validated against `src/analysis/contract/`. The DELIVERABLE. `coverage` states how many movements the analysis actually read against how many the slice holds; there are no per-movement profiles, which never left the workflow runtime (#0277). |
| `<kind>_dossier.md` | workflows | The readable face of that result, rendered and contract-validated by `tools/analysis/dossier.py` — regenerable from the JSON at any time, and no longer written by an agent (#0277). A dossier is analysis DATA and lives here (operator ruling 2026-08-04), never under `docs/`. |

## Reading it

- **"What is this music?"** → `piece/` for the surface, `form/` for the shape over time,
  `tier2/` for what the corpus asserts about key and section.
- **"What grammar does the slice speak?"** → `grammars/<slice>.yaml` (device order),
  `figure_recipes.yaml` (device realisation), `gesture_grammar.yaml` (line character).
- **"Is this number trustworthy?"** → `figure_recipes.evidence.json` for the figure mine,
  the `confidence` on every Tier-2 value, and `run.json` for what was dropped.

## The two rules that make it safe

**Ids are corpus-generation-scoped.** `13` and `1362` are `tMovement` ids assigned by the
build, not BWV numbers. Read against a later corpus they resolve silently to different
music — which is why `provenance.json` and `detected_raw.json` carry the corpus stamp, and
why artefacts are **regenerated, never repointed**.

**The slice is the category.** One grammar per slice, named after it and corpus-stamped.
There is no classifier assigning types within a slice; sub-families are discovered, with
evidence, by the analysis workflows.

A folder also reflects the pipeline **as it stood when that slice was mined** — read
`meta.corpus.derivations` and `provenance.json` before comparing two slices. The three
device-schedule slices (corrected 2026-09-15: this said "both current slices")
carry `span_bars`, and all five are stamped against the 2026-08-03 corpus: `preludes/`
was re-mined at `ac02613e` against it (96 movements at `--genre prelude --max-actuators 4`,
92 of them reaching the payload — the other four expose one stream in their opening window).
The sentence that stood here said the preludes were stamped against the PRE-2026-08-03
corpus and had to be re-mined before any number was quoted; that was true when written and
the re-mine is what made it false.
