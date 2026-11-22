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
| `--max-actuators` | the TEXTURE bound (a filter) | `--max-actuators 4` |
| `--admit-solo-string` | admit unaccompanied violin/cello sources (opt-IN) | `--admit-solo-string` |

All of them AND together. `--max-actuators` is the one that is not a catalogue address, and
it is part of naming a genre-COHERENT slice rather than a convenience: `voice_roles` is fixed
at `keyboard_2hand`, so a five-to-seven-actuator movement is an organ or consort texture the
splitter reads WRONGLY, not coarsely. `--genre prelude` is the live case — it resolves 126
movements, of which 29 are the BWV 531-569 organ preludes with a pedal line; the keyboard
family is `--genre prelude --max-actuators 4`, and it is 96.

`--admit-solo-string` is the same argument at the other end of the corpus. A slice REFUSES
every work the catalogue scores for a solo bowed string (`tWork.scoring` `Vl`/`Vc`) unless it
asks for them, because an unaccompanied violin or cello has one line whose double stops the
encoding spreads across actuators, and a treble/bass split of that reads different music
rather than coarser music (operator ruling 2026-09-21, #0523). It is opt-IN so that
forgetting it is safe, and every run records it in its own `provenance.json`.

Start by reading the vocabulary the corpus actually carries —
guessing produces a throw, not an analysis:

```bash
tools\analyse.cmd --list-genres
```

**Genre is catalogue-authored and nothing infers it from a title** (883 of 1,322 movements take
their title from a filename or a MIDI track name — one is an email address). So a genre slice
is a **lower bound** wherever the catalogue is thin: in the corpus as built, `--genre` labels
192 movements and `--work-genre` 1,166 of 1,322. The engine announces this as `genre_bound` in
the phase-2 report — **carry that bound into your write-up**; "the 15 preludes" is not "Bach's
preludes".

The 2026-08-02 catalogue pass raises that to a projected **523 of 1,322 (39.6%)** at the next
rebuild — `prelude` 16 → 100 (all 48 WTC preludes, both books) and `fugue` 2 → 101 — so
**re-read `--list-genres` rather than trusting these figures** if the corpus has been rebuilt
since. Three findings bound what is still empty and each names a family you must not treat as
absent-because-Bach-wrote-none: **#0252** (230 movements carry a `single` ordinal, which the
loader refuses to join to the catalogue — the whole invention / sinfonia / standalone-fugue /
little-prelude tier), **#0253** (eight works whose ordinals do not index the work, incl.
BWV 988 and BWV 1080), **#0254** (the vocal ordinals, and 4 of the 25 shipped `chorale`
genres on the wrong music). Concerto, trio-sonata, keyboard-toccata and **all vocal** movements
are empty **by decision** — tempo marks, unnamed sections, and (operator ruling 2026-08-02)
the vocal type words are not genres at all. See the catalogue header's per-family ruling before
reporting any of those families as "Bach wrote none".

An empty selection **throws** — it is never reported as an empty analysis. `voice_roles` is a
`Slice` field with no CLI flag and is fixed at `keyboard_2hand`; a non-keyboard consort needs
its splitter built before it can be analysed, and will throw rather than fall back. What
`keyboard_2hand` now selects is a treble/bass split over GIVEN streams, not a model of two
hands, which is why the SOURCE question is a descriptor field of its own
(`--admit-solo-string`) rather than something that field decides.

## 2. Run the engine

```bash
tools\analyse.cmd --genre allemande --name allemande
```

Phase-ordered and fail-fast, **twelve phases**, from the **main checkout** (the corpus DBs are
gitignored and live only there; from a worktree set `SERENDA_CORPUS`). It writes
ONE place — `data/mined/<slice>/`, **committed** (operator ruling 2026-08-02: *"all data
input and output by the analysis pipeline must live together in data/mined/[slice].
src/analysis may not contain any data that changes at each mining run"*). It holds
`piece/<id>.txt` (per-movement digest), `form/<id>.txt` (whole-piece digest), `tier2/<id>.txt`
(what the corpus states), `features.json`, `payload/{opening,form,tier2,feats}/<id>.*` — what
the workflows' AGENTS open, one file per movement per kind — `args.json` (the roster and the
projected feature table), `run.json` (the run's own self-describing record),
`provenance.json` (which dates the set), and everything MINED — see the mining section below.
`--coverage` additionally measures which of `src/analysis/` the run
exercised and prints every unexercised module — and flags any FLAGS entry whose reason has
EXPIRED because the module now runs, so a stale declaration cannot outlive its subject.

**Corpus scope.** Phase 1 asserts the DB is the **canonical schema** and carries the
Tier-1/Tier-2 decoration layers, so the engine reads `corpus/canonical.db` (Bach) and **refuses
a legacy composer DB** — the catalogue-addressed selection queries `vMovement`, which only
canonical has. Analysing Corelli/Telemann/Rameau through this driver is therefore not possible
today; the single-composer legs that do read a legacy DB are run directly (e.g.
`tools/analysis/gesture_ruler_cli.py <corpus_dir> A B`). Say so rather than reporting a
half-analysis.

**Load-bearing for a genre slice.** #0227 (the unbarred-movement `TypeError` in phase 3) and
#0228 (phase 7 mining the whole corpus into the slice's run dir) are both **implemented** and
no longer block a run. What still bounds a slice is the catalogue coverage above — #0252,
#0253 and #0254 — so read the `genre_bound` line the engine emits and quote it.

## 3. Run the workflows

By the requested **depth**. `args` is the slice's **address**, never its payload — two keys,
whatever the slice's size.

| depth | workflows | yields |
|---|---|---|
| `structure` | `form.js` | form taxonomy + section/cadence/reprise grammar |
| `grammar` (default) | `opening.js` + `form.js` | + opening archetypes, vocabulary lenses, reuse map |
| `full` | `opening.js` + `form.js` | + emphasise vocabulary distinctiveness + assemble the grammar scaffold (below) |

Check the folder first — it prints exactly the value to launch with, and it is the only
thing that still reads the payload as a whole:

```bash
python tools/analysis/workflow_args_cli.py --slice-dir data/mined/preludes
```

    Workflow({ scriptPath: "src/analysis/workflows/opening.js", args: { repo_root: "...", slice: "preludes" } })
    Workflow({ scriptPath: "src/analysis/workflows/form.js",    args: { repo_root: "...", slice: "preludes" } })

**Cost is one agent per SAMPLED movement, plus about ten — so ~25 per workflow whatever the
slice's size** (#0277). The per-movement phase reads `args.json`'s `sample`, not its roster:
15 movements by default, chosen in Python and deterministically to SPAN the slice's texture
space. Everything else — every mining phase, every lens's right to cite any movement — still
sees all 92. Raise it with `--sample N` at engine time (`0` = the whole roster) when a family's
variety genuinely exceeds the default, and **say the agent count before launching**.

The default is 15 because that is where the mine itself flattens: against the inventions' 15,
the preludes' 92 — 6.4× the movements, 8× the episode runs — moved exactly ONE span median,
and only the one whose inventions estimate rested on a single run. Sampling the per-movement
phase costs precision the measurement did not have; sampling the mine would cost real
precision, which is why the mine is not sampled.

**Coverage rides in the result and leads every dossier.** `{roster, profiled}` — 15 of 92
is a taxonomy of a sample, and a reader who is not told cannot tell. Same duty as
`genre_bound`.

Those two paths launch as written on every platform, and that is load-bearing rather than
incidental: the Workflow permission layer refuses a script containing control characters
*before* it parses it, so on Windows — where `core.eol` defaults to `native` — a CRLF working
tree used to make the documented launch impossible with a message naming neither cause nor
remedy. `.gitattributes` now pins `src/analysis/workflows/*.js text eol=lf`
([#0271](../../../workflow/findings/archive/0271-banalyser-cannot-launch-a-workflow-by-its-committed-path-on-windows.md)).
If a script ever fails to launch with a complaint about the approval dialog, check for CR
before looking anywhere else.

**The hand-off is the ADDRESS, not the bytes
([#0276](../../../workflow/findings/archive/0276-args-json-handoff-does-not-scale-past-a-small-slice.md),
implemented).** `args` used to BE `args.json`, so the whole payload had to be materialised
and re-emitted verbatim into each launch — 60KB of floats for the preludes, twice at
`grammar` depth, with no downstream check (`dossier.py` validates the RESULT, never the
input). No slice bigger than the inventions' 15 could be handed over at all. The scripts now
take `{repo_root, slice}` and rebuild every path from it; the per-movement digests, Tier-2
reports and **feature rows are opened by the agents that use them**, so no payload passes
through a model and nothing can be silently mangled in transit. The launch is O(1) in slice
size.

What still crosses into the script is the **roster and the sample** — movement ids only,
because a workflow script cannot list a directory. Its first phase reads both off
`args.json`; the script cross-checks the roster against the number of files actually present
and the sample against the roster, so a lossy read stops the run instead of quietly analysing
91 of 92 movements or profiling a movement this slice does not hold.

Each workflow returns `{coverage, taxonomy, vocab, [reuse,] verds}`. **There is no prose and
no per-movement profile in it** (#0277). The profiles are an intermediate the taxonomy and
lens phases consume inside the workflow runtime — they were 70KB of the inventions' 154KB
result and ~4.7KB per movement thereafter, and nothing downstream ever read one. The
agent-written dossier is gone with them: `dossier.py` renders the same fields
deterministically, and across the two slices that ever carried dossiers the entire
consumption of that prose was five hand-authored citations in genre YAML and source comments
(operator ruling 2026-08-05: *"the prose serves no useful purpose"*).

### Local Codex runner

The same scripts can run from PowerShell with `node tools\analysis\run_workflow.mjs --kind form --slice-dir data\mined\<slice> --workers 2 --resume`. Use `--kind opening` for the opening half. The runner uses the signed-in Codex CLI at low reasoning effort, validates the payload, and saves per-movement profiles under `profiles/<kind>/`. The slice-level return stays bounded. See [workflow runner](../../../src/analysis/workflows/_readme.md) for a pilot command and the scope of the model inputs.

## 4. Persist the outputs

Save the workflow's structured `result.json` beside the run, then render it:

    python tools/analysis/dossier.py --kind opening|form --result <result.json> --out <dossier.md>

`--kind`, `--result` and `--out` are all required; `dossier.py` validates the result through
`src/analysis/contract/contract_schema.py` before rendering, so a malformed result fails there
rather than producing a plausible-looking dossier.

**The committed-dossier convention** (ruled 2026-08-02, re-homed 2026-08-04,
`analysis_harness.md` §15a):

    data/mined/<slice>/
        <kind>_result.json  that workflow's structured return -- the DELIVERABLE
        <kind>_dossier.md   the rendered readable face of it, regenerable from the above

`<kind>` is `opening` or `form`. Only `structure` depth runs ONE workflow; `grammar` and
`full` run both, and each returns its own result against its own contract, so each gets its
own pair. The pairs live FLAT in the slice's own data directory (operator ruling 2026-08-04:
a dossier is DATA from the analysis and lives with the analysis's data — there is no
`docs/Tier3_Design/<slice>_analysis/` folder any more), so the claim and the
`provenance.json` that dates it sit side by side and nothing is copied (L017).

The stamp is not a formality. A committed dossier is a claim about a corpus GENERATION, and
movement ids do not survive a rebuild — a dossier whose slice directory is missing or whose
`provenance.json` does not match the corpus in front of you is **stale by construction**:
re-run rather than re-read. That is exactly why the previous folders had to be deleted rather
than repointed.

`data/mined/<slice>/` holds a `run.json` — the run's own self-describing record (every phase
report, the slice as it was named, the corpus stamp, `genre_bound`, `unbarred`,
`single_stream` and `grammar_pieces`) — and a `provenance.json` dating the set. Read the stamp from
there.

## 5. (`full` only) Assemble the grammar scaffold

In `data/grammars/<name>/` — the four-layer stack (program → skeletons → bar_programs → cells,
see `data/grammars/ritornello/`). banalyser drafts **Layers 1–2** (program + harmonic skeleton)
from the tonal-path / return / cadence evidence and attaches the **distinctiveness-labelled
vocabulary** to Layers 3–4; the surface **figures are authored by hand/agent**, then the genre
is auditioned. This step is a human/agent authoring loop, not an automatic emit.

## The mining legs ARE in the engine — phases 9–11 (operator ruling 2026-08-02)

They used to be excluded, on the grounds that each *"OVERWRITES a frozen artefact that
composition currently runs on"*. That was wrong twice over, and the correction is worth
keeping because the shape of the error is a common one:

* the overwrite was never a property of the code — it was
  `extract_type_grammars._DEFAULT_OUT_DIR`, a **default argument** pointing at
  `data/grammars/device_schedule/`. A caller that passes `out_dir` mines into its own run;
* the figure leg's extra obstacle — no decorated `.txt` set to point `--decorated` at, the
  committed `src/analysis/discovery/` trees having been deleted with the corpus rebuild —
  was a missing *step*, not a missing capability. `device_probe.decorate` produces those
  exact bytes from an open connection.

So the pipeline now runs, every time, after the payload — and it is **authored from and to
`data/mined/<slice>/`** (operator ruling 2026-08-02: *"src/analysis contains code only,
everything related to mining inventions belongs alongside in data/mined/inventions"*). That
directory is **committed**: a mined grammar is weeks of corpus work, not scratch that a
worktree prune deletes.

| phase | writes (all under `data/mined/<slice>/`) |
|---|---|
| 6 `device` | `detected_raw.json` — the discovery both mines read |
| 7 `gesture` | `gesture_grammar.yaml` — melody/bass marginals, succession bigrams, conversation table |
| 9 `decorate` | `decorated/<id>.txt` — the device analyser's Part 1, and phase 11's input |
| 10 `grammar` | `grammar.json` (relation graph) + `grammars/<slice>.yaml` — ONE schedule, named and stamped for the slice |
| 11 `figure` | `figure_recipes.yaml` + `figure_recipes.evidence.json`, with a coverage report |
| 12 `cells` | `cell_vocabulary.yaml` — each source movement's INVARIANT CELL (the bar figure it demonstrably tiles: rhythm + contour + seat evidence), with the exclusion ledger. The vocabulary a `cell_source: mined` genre draws its figure from |

The folder is **self-contained** — inputs (`detected_raw.json`, `decorated/`) sit beside the
outputs mined from them, so the mine can be re-run from the folder — and **dated**, by
`provenance.json`: the slice as a QUERY (never as ids, which a rebuild reassigns), the corpus
stamp, and the movements resolved at the time. The agent-step digests — `piece/`, `form/`,
`tier2/`, `features.json`, `payload/`, `args.json`, `run.json` — sit in the SAME directory:
they are the same claim about the same corpus generation, and separating them is how one half
goes stale without the other noticing.

**`data/mined/` is not `data/grammars/`.** The latter is what composition *executes* at
runtime; this is evidence. `tests/analysis/mining_phases_test.py` holds that from both sides —
the mined directory fills *and* `data/grammars/device_schedule/` is byte-identical afterwards,
because either check alone is satisfied by a mine that silently did nothing — plus an AST check
that fails any `build_grammars` call omitting `out_dir`. (The test redirects `mined_root` at a
tmp dir; that override exists only so a test cannot deposit a folder in the repo.)

**Promoting a mined grammar into `data/grammars/` is still a deliberate operator act.**
Mining is a read; installing is a decision.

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
(canonical_corpus_spec.md §12). Scope is Baroque (the Form axis, counterpoint rules, cadence
templates): generic across Baroque composers and genres, not all music.

**Results are dated by their corpus.** Everything mined from `bach.db` is stale by construction
— its movement ids address an id space `canonical.db` does not share — so the analysis RESULTS
derived from it were deleted rather than repointed. Any headline number you quote must come from
a run you made against the corpus in front of you, or be stamped with the corpus it came from.
Numbers found in the harness's own `docs/` are METHOD illustrations from the retired corpus, not
current measurements.
