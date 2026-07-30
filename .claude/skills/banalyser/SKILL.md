---
name: banalyser
description: >-
  Baroque Analyser — extract STRUCTURE, GRAMMAR, and VOCABULARY from a genre-coherent
  set of Baroque pieces, via the src/analysis/ harness (analysis_harness.md). Trigger when the
  operator says "banalyse <work-set>" or asks to analyse / mine the structure, grammar, or
  vocabulary of a corpus slice (e.g. "banalyse the corelli trio-sonata allegros", "banalyse
  telemann_fantaisie at full depth"). Reads the corpus DB for structure + grammar and the
  .note openings for gesture vocabulary (CLAUDE.md "Musical Analysis").
---

# banalyser — Baroque Analyser

The invokable front door to the `src/analysis/` harness. It drives the harness end to end over a
**genre-coherent work-set** and returns the structure, grammar and vocabulary of that set.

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
  tonal-path/return/cadence evidence; the surface **verbs are left for authoring**), never a
  finished generative grammar.

**Faithfulness, not value.** The workflows' verify phases check that the analysis *read the
notes right* — NOT that the result is good music. banalyser cannot self-certify a grammar; the
operator's ear is the only quality oracle (memory `musical-life-and-no-automated-oracle`).

**Coherent set precondition.** A random grab-bag yields mush. The set should be a genre/type
family; if it is heterogeneous, the taxonomy phase discovers sub-families — read them and, if
they diverge sharply, analyse per-family.

## Procedure

**1. Resolve the work-set.** Either an existing descriptor in `src/analysis/worksets/*.yaml`
(e.g. `telemann_fantaisie`, `bach_concerto`), or a new one you author for the requested set:
a regex family (`index_patterns` + `tiebreak`) or an ad-hoc id list (`pieces: [...]`), plus
`db` and optional `voice_roles` (default `keyboard_2hand`; a non-keyboard set needs its splitter
built first — it will throw, not fall back). See `src/analysis/io/worksets.py` for the schema.

**2. Run the driver** (from the repo; from a worktree point `--corpus` at the main checkout's
`corpus`, or set `SERENDA_CORPUS`):

    python tools/analysis/run_cli.py --workset <name> [--corpus <dir>] [--limit 128]

It writes `src/analysis/runs/<name>/` — `opening/<i>.note` (openings, DB-sourced), `form/<i>.txt`
(whole-piece digests), and `args.json` (the projected feats + digest paths). It refuses an
empty work-set.

**3. Run the workflows** by the requested **depth** (Workflow tool, `args` = the parsed
`args.json`). `full` is heavyweight (~35 agents/workflow) — confirm before launching it.

| depth | workflows | yields |
|---|---|---|
| `structure` | `form.js` | form taxonomy + section/cadence/reprise grammar |
| `grammar` (default) | `opening.js` + `form.js` | + opening archetypes, vocabulary lenses, reuse map |
| `full` | `opening.js` + `form.js` | + emphasise vocabulary distinctiveness + assemble the grammar scaffold (below) |

    Workflow({ scriptPath: "src/analysis/workflows/opening.js", args: <args.json> })
    Workflow({ scriptPath: "src/analysis/workflows/form.js",    args: <args.json> })

Each workflow's `Synthesis` phase returns a `dossier` (markdown) alongside the structured
result `{profiles, taxonomy, vocab, [reuse,] verds}`.

**4. Persist the outputs** under `docs/Tier3_Design/<name>_analysis/`:
- the structured `result.json` (the checkable record; validate it with `src/analysis/contract/contract_schema.py`);
- `dossier.md` — the workflow's synthesised `dossier`, or the deterministic fallback:
  `python tools/analysis/dossier.py --kind opening|form --result <result.json> --out dossier.md`.

**5. (`full` only) Assemble the grammar scaffold** in `data/grammars/<name>/` — the four-layer
stack (program → skeletons → bar_programs → cells, see `data/grammars/ritornello/`). banalyser
drafts **Layers 1–2** (program + harmonic skeleton) from the tonal-path / return / cadence
evidence and attaches the **distinctiveness-labelled vocabulary** to Layers 3–4; the surface
**verbs are authored by hand/agent**, then the genre is auditioned. This step is a human/agent
authoring loop, not an automatic emit.

## Device-schedule grammar (Part 3 move)

A separate harness move mines the **device schedule** — the device→device Markov chain + verb
order a `device_schedule` genre executes (see `docs/Tier3_Design/device_analyser.md`). It is the
third part of the device analyser: Part 1 `src/analysis/device/device_probe.py` DECORATES a piece; Part 2 (an
agent discovery pass) emits a `discovery_raw.json` of concrete verbs/devices/rules per piece; Part
3 `src/analysis/device/device_relations.py` turns that discovery into a `grammar` (chronology, hierarchy,
schedule, verb-order, global rules). Part 3 is corpus-parameterised (the DB resolves via
`analysis.worksets`, as `run.py`) and **work-set aware** — `--workset` subsets the discovery to
that set's pieces, so one shared discovery serves several genre slices:

    python tools/analysis/device_relations_cli.py --workset <name> \
        --discovery src/analysis/discovery/bach_prelude/discovery_raw.json --corpus <corpus_dir> \
        --out src/analysis/runs/<name>/device_grammar.json

It prints the schedule + verb-order report and writes `device_grammar.json`. It needs a Part-2
discovery that COVERS the work-set; if the discovery and the work-set do not intersect it fails
loud (run Part 1/2 over the set first). Reads the corpus DB only for per-piece total-bar
normalisation (position 0=open..1=close), never the `.note` samples.

## Report

Lead with the three tiers, in the honesty order: the **vocabulary** (with each cell's
generic-vs-dialect-vs-off-limits label), the **structure** (form-type + sections + cadence/tonal
architecture + returns), and the **grammar** (the scaffold + what evidence supports it, and that
the verbs remain to be authored + auditioned). State plainly that faithfulness was verified but
musical value is the operator's ear.

## Sources (the 2026-07-10 ruling)

Structure + grammar read the **corpus DB** (`corpus/<composer>.db`); the gesture
**vocabulary** reads the **`.note` openings** (`src/analysis/run.py` dumps them from the DB — no
`samples/` dependency). Scope is Baroque (the Form axis, counterpoint rules, cadence templates):
generic across Baroque composers and genres, not all music.

**Bach exception (operator ruling 2026-07-28, canonical_corpus_spec.md §12):** `bach.db` is
retired read-only and never analysed from again; Bach banalysis is frozen until
`corpus/canonical.db` lands. The other composers' DBs stay live.
