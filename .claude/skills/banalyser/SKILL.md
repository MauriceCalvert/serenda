---
name: banalyser
description: >-
  Baroque Analyser — extract STRUCTURE, GRAMMAR, and VOCABULARY from a genre-coherent
  slice of the canonical Bach corpus, via the analysis engine (tools/analyse.cmd) and the
  src/analysis/ harness (analysis_harness.md). Trigger when the operator says "banalyse
  <slice>" or asks to analyse / mine the structure, grammar, or vocabulary of a corpus
  slice (e.g. "banalyse the allemandes", "banalyse BWV 846-848 at full depth"). Reads the
  corpus DB (CLAUDE.md "Musical Analysis").
---

# banalyser — Baroque Analyser

The invokable front door to the analysis engine. It drives the engine end to end over a
**genre-coherent slice** and returns the structure, grammar and vocabulary of that slice.

## The honesty gradient (read first — it bounds what this delivers)

"Extract structure, grammar and vocabulary" is three problems on an automation gradient, and
only one is truly extraction. **Do not promise more than this.**

- **Vocabulary** — the concrete recurring cells — is **mined** (recurrence + a distinctiveness
  label). Genuinely extractable.
- **Structure** — form-type, sections, cadence/tonal architecture, thematic returns — is
  **digested by tool, then classified and adversarially verified by agents**.
- **Grammar** — the generative program → skeleton → surface rules — is **authored, not
  extracted**. The corpus can *falsify* a proposed grammar and *supply distributions*; it can
  never *generate* the abstraction (memory `corpus-learning-postmortem`). banalyser produces
  the analysis + a **grammar scaffold + evidence** (the program/skeleton layers follow from the
  tonal-path/return/cadence evidence; the surface **figures are left for authoring**), never a
  finished generative grammar.

**Faithfulness, not value.** The workflows' verify phases check that the analysis *read the
notes right* — NOT that the result is good music. banalyser cannot self-certify a grammar; the
operator's ear is the only quality oracle (memory `musical-life-and-no-automated-oracle`).

**Coherent set precondition.** A random grab-bag yields mush. The slice should be a genre/type
family; if it is heterogeneous, the taxonomy phase discovers sub-families — read them and, if
they diverge sharply, analyse per-family.

## 1. Name the slice

A slice is named on the command line and resolved against the corpus in front of you — there
are no stored descriptors. (The old `worksets/*.yaml` are gone: they pinned raw piece ids,
which do not survive a corpus rebuild, and every one of them died silently the first time it
was rebuilt.) The flags are shared by every analysis CLI (`analysis.io.selection`):

| flag | selects | example |
|---|---|---|
| `--genre` | the MOVEMENT's catalogue genre | `--genre allemande` |
| `--work-genre` | the WORK's catalogue genre | `--work-genre prelude-and-fugue` |
| `--catalog` | one catalogue | `--catalog BWV` |
| `--numbers` | catalogue numbers | `--numbers 846,847` |
| `--ordinals` | movement position within the work | `--ordinals 1` |
| `--limit-movements` | a smoke-run cap (NOT a filter) | `--limit-movements 4` |

All of them AND together. Start by reading the vocabulary the corpus actually carries —
guessing produces a throw, not an analysis:

```bash
tools\analyse.cmd --list-genres
```

**Genre is catalogue-authored and nothing infers it from a title** (886 of 1,322 movements take
their title from a filename or a MIDI track name — one is an email address). So a genre slice
is a **lower bound** wherever the catalogue is thin: `--genre` labels only 189 movements,
`--work-genre` 1,166 of 1,322. The engine announces this as `genre_bound` in the phase-2
report — **carry that bound into your write-up**; "the 15 preludes" is not "Bach's preludes".

## 2. Run the engine

```bash
tools\analyse.cmd --genre allemande --name allemande
```

Phase-ordered and fail-fast, from the **main checkout** (the corpus DBs are gitignored and live
only there; from a worktree set `SERENDA_CORPUS`). It writes `src/analysis/runs/<name>/`:
`piece/<id>.txt` (per-movement digest), `form/<id>.txt` (whole-piece digest), `features.json`,
`detected_raw.json` (device labels), `gesture_grammar.yaml`, and `args.json` — the payload the
workflows consume. `--coverage` additionally measures which of `src/analysis/` the run
exercised and prints every unexercised module.

**Known, open, and load-bearing for a genre slice** — check both before trusting a run:
- **#0227** — a movement the corpus deliberately left unbarred (116 of them, e.g. 4 of the 21
  allemandes) crashes phase 3 with a bare `TypeError`. Until it is fixed, a slice containing
  one cannot be analysed end to end.
- **#0228** — phase 7 ignores the slice and mines the WHOLE corpus, writing it into the
  slice's run dir as `gesture_grammar.yaml`. Do not report that file as the slice's vocabulary.

## 3. Run the workflows

By the requested **depth** (Workflow tool, `args` = the parsed `args.json`). `full` is
heavyweight (~35 agents/workflow) — confirm before launching it.

| depth | workflows | yields |
|---|---|---|
| `structure` | `form.js` | form taxonomy + section/cadence/reprise grammar |
| `grammar` (default) | `opening.js` + `form.js` | + opening archetypes, vocabulary lenses, reuse map |
| `full` | `opening.js` + `form.js` | + emphasise vocabulary distinctiveness + assemble the grammar scaffold (below) |

    Workflow({ scriptPath: "src/analysis/workflows/opening.js", args: <args.json> })
    Workflow({ scriptPath: "src/analysis/workflows/form.js",    args: <args.json> })

Each workflow's `Synthesis` phase returns a `dossier` (markdown) alongside the structured
result `{profiles, taxonomy, vocab, [reuse,] verds}`.

## 4. Persist the outputs

Under `docs/Tier3_Design/<name>_analysis/`:
- the structured `result.json` (the checkable record; validate it with `src/analysis/contract/contract_schema.py`);
- `dossier.md` — the workflow's synthesised `dossier`, or the deterministic fallback:
  `python tools/analysis/dossier.py --kind opening|form --result <result.json> --out dossier.md`.

## 5. (`full` only) Assemble the grammar scaffold

In `data/grammars/<name>/` — the four-layer stack (program → skeletons → bar_programs → cells,
see `data/grammars/ritornello/`). banalyser drafts **Layers 1–2** (program + harmonic skeleton)
from the tonal-path / return / cadence evidence and attaches the **distinctiveness-labelled
vocabulary** to Layers 3–4; the surface **figures are authored by hand/agent**, then the genre
is auditioned. This step is a human/agent authoring loop, not an automatic emit.

## The mining legs are NOT in the engine, by decision

Grammar mining (`device_relations`, `extract_type_grammars`) and figure mining
(`figure_gates`/`figure_measure`/`figure_mine`/`figure_recipes`) are deliberately unwired: each
OVERWRITES a frozen artefact that composition currently runs on, and regeneration is
operator-gated (#0201/#0204). The engine's own `FLAGS` list declares this, and `--coverage`
measures it rather than taking the declaration's word. Do not wire them into a banalysis run;
ask the operator.

## Report

Lead with the three tiers, in the honesty order: the **vocabulary** (with each cell's
generic-vs-dialect-vs-off-limits label), the **structure** (form-type + sections + cadence/tonal
architecture + returns), and the **grammar** (the scaffold + what evidence supports it, and that
the figures remain to be authored + auditioned). State the slice's `genre_bound` and any
movements excluded. State plainly that faithfulness was verified but musical value is the
operator's ear.

## Sources (the 2026-07-10 ruling)

Structure + grammar read the **corpus DB**; the gesture **vocabulary** reads the `.note`
openings, which the engine dumps from the DB (no `samples/` dependency). The Bach corpus is
`corpus/canonical.db` — `bach.db` is retired read-only and never analysed from again
(canonical_corpus_spec.md §12). The engine refuses a legacy composer DB outright: every phase
reads the Tier-1/Tier-2 decoration layers, which only canonical carries. Scope is Baroque (the
Form axis, counterpoint rules, cadence templates): generic across Baroque composers and genres,
not all music.
