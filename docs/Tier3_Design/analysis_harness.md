# Analysis Harness & Grammar-Stack Schema — generalising the full-piece pipeline

> **Note (2026-12-07):** the analysis harness (moves A–D, §14–§16) is live under
> `src/analysis/` and `tools/analysis/`. The grammar stack of move E (§7, §13) is a record:
> the `bwv1054` genre and the Telemann `fantaisie_*` genres were culled on 2026-08-06
> (commit ca21c0b06), and the ritornello Form, `src/grammar/` and `data/grammars/ritornello/`
> were cut on 2026-09-02 (commit 76c3e7117). The two grammars this spec started from are
> therefore analysis records; the composer's live Forms are the `MODELS` registry in
> `src/composition_model/__init__.py`.

For the current launcher, see the [workflow runner](../../src/analysis/workflows/_readme.md).
It runs the original opening and form scripts from a validated slice and saves individual
profiles alongside the bounded workflow result.

*Design spec, opened 2026-07-10 (branch `s/analysis-harness`). Generalises the
full-piece analysis apparatus proven twice — the Bach concerto → ritornello grammar
([bwv1054_genre.md](bwv1054_genre.md), [bwv1054_grammar.md](bwv1054_grammar.md)) and
the Telemann fantaisie → figuration grammar
([telemann_fantaisie_genre.md](telemann_fantaisie_genre.md),
[telemann_fantaisie_grammar.md](telemann_fantaisie_grammar.md)) — into a reusable
package and a shared grammar schema. Depends on the 2026-07-10 ruling that **musical
analysis reads the corpus DB** (CLAUDE.md "Musical Analysis"). Technical claims below
were revised against a code-grounded adversarial critique (2026-07-10): the architecture
held, but the shared/genre-specific split (§7.2) and several read-convention and
workflow-state claims were corrected.*

---

## 0. Why this exists

We have run the same full-piece analysis method twice and produced two grammars that
drove the composer in July 2026 (both genres were culled on 2026-08-06; see the note above). But the **method** and the **machinery** exist in two
incompatible states, and the **grammar data** it yields has no shared schema:

1. **The harness is proven twice, codified once, and misfiled.** The Telemann pass
   committed reusable scripts —
   `extract_features.py`, `form_digest.py`, and two
   multi-agent workflows (`analysis_workflow.js`, `form_workflow.js`). The BWV1054 pass
   did the *same five-move method* (profile → taxonomy → vocabulary → reuse → verify)
   entirely by hand as 17 markdown files. So the method is validated, but the tooling
   was captured only once — and it lives beside **one piece's prose**, hardcoded to
   `telemann.db` and the TWV-33 work-set. The next composer copy-pastes: `form_digest.py`
   already reaches into `extract_features.py` by a `sys.path` sibling hack — the tell
   that this code wants to be a package.

2. **There are four DB/score readers and they disagree.** `tools/corpus/build_samples_cli.py`
   reads notes from `tNote`/`tTrack` (header from the `vPiece` view), emits the **quantised
   `Offset`/`Duration`** values, and orders by the `(rawOffset, -midiNote, rawDuration)`
   tuple; `src/corpus/pipeline/notesload.py` reads `.note` files (gesture path);
   `extract_features.py` also reads `tNote`/`tTrack` but orders by the quantised `Offset`
   alone and shifts onsets to 0. One analysis-grade reader should exist, following
   `build_samples`' convention — the one the committed `.note` serialisation is built from:
   quantised `Offset`/`Duration` **values**, `rawOffset`-tuple **order**, `vPiece` header.

3. **The distilled grammar has two granularities and no shared schema.**
   `data/ritornello/` is a deep four-file stack (program → skeletons → bar_programs →
   cells) consumed by **23 bespoke modules** in `src/ritornello/`. `data/genres/*.yaml`
   is a flat knob-vector. Nothing connects them: a genre cannot say "I have a deep
   grammar," and a new deep analysis means writing another 23-module package rather than
   filling in a schema.

This spec makes the harness a package (**A–D**) and gives the grammar a named,
validated, engine-backed schema (**E**), so the other composer DBs
(`corelli`, `handel`, `pachelbel`, `purcell`, `rameau`, `vivaldi`, and since 2026-10-08 the
canonical-schema `scarlatti` -- dcml_programme.md S7) and the
34 genres stop being one-offs.

This is not an abstract tidy-up: it is the substrate for **`banalyser`** — a single
skill that extracts structure, grammar, and vocabulary from any genre-coherent set of
Baroque pieces (operator, 2026-07-10: *one* skill, built **on top afterwards**). The
harness is the engine room; `banalyser` is the front door (§12). Building the skill
second is what keeps it from ever promising more than the tools beneath it can deliver.

---

## 1. The pipeline today (catalogue)

Six layers, from raw corpus to rendered note. **Bold** = the reusable asset; *italic* =
its current, non-generic state.

| Layer | Assets | State |
|---|---|---|
| **0 Corpus substrate** | `corpus/*.db` (9 composers); `src/corpus/tools/` (`build_samples`, `build_baroque`, `corpus_normalise`, `ensure_vpiece`, `setmetadata`, `midi_to_note`); `tools/corpus/run_extract_vocab.py` | Generic. Only `bach` + `telemann` analysed to a grammar. |
| **1 DB→digest extractors** | `extract_features.py` (features + shared DB layer: `Row`, `load_piece`, `canonical_set`, `_voice_of`, `_dur_name`); `form_digest.py` (whole-piece window timeline + thematic-return markers) | *Hardcoded to `telemann.db` + TWV-33; sibling-imported; orders by `Offset`, not `build_samples`' `rawOffset` tuple.* |
| **2 Analysis workflows** | `analysis_workflow.js` (Profile→Taxonomy→Vocabulary→Reuse→Verify); `form_workflow.js` (FormProfile→FormTaxonomy→FormVocab→FormVerify) | *`analysis_workflow.js` inlines `DATA_CANONICAL` + a frozen `DATA_FEATS` snapshot; `form_workflow.js` reads no `args` at all and hardcodes a dead session-scratchpad path.* The **BWV1054 pass did this by hand** (proof it generalises; tooling uncaptured). |
| **3 Analysis dossiers** | Telemann: `features.json`, `form_result.json`, `workflow_result.json`. BWV1054: `dossier.md` + 5 `lens_*.md` + 5 `verify_*.md` + 7 `profile_*.md`. | *Two divergent formats (big JSON vs many markdown).* |
| **4 Grammar data** | `data/ritornello/{program,skeletons,bar_programs,cells}.yaml` (deep); `data/genres/*.yaml` (shallow vector) | *No shared schema; two granularities with no bridge.* |
| **5 Realisation code** | `src/composition_model/` (registry: `imitative`, `figuration`, `periodic`, `variation`, `sectional`, `ritornello`); `src/ritornello/` (23 modules) | *`src/ritornello/` is bespoke to one grammar; the shared-vs-genre-specific split is finer than "just the figures" (§7.2).* |

---

## 2. Target architecture

Two new homes. Analysis code and its outputs separate cleanly; the grammar gets an
engine.

```
analysis/                         # NEW package — the reusable harness (moves A–D)
  README.md                       #   run an analysis pass end to end
  corpus_reader.py                # A  the one analysis-grade DB layer (tNote/tTrack; quantised values, rawOffset-tuple order, vPiece header)
  worksets.py                     # A  pluggable work-set selection (data-driven)
  features.py                     # A  composer-agnostic opening features  (was extract_features.py)
  form_digest.py                  # A  composer-agnostic whole-piece digest
  schema.py                       # D  the analysis-output contract (dataclasses)
  dossier.py                      # D  render prose dossier from the contract JSON
  data/worksets/*.yaml            # A  one work-set descriptor per corpus slice
  workflows/opening.js form.js    # C  parameterised, args-driven workflows
  runs/                           #    gitignored working outputs (digests, result.json)

data/grammars/<name>/             # NEW schema home (move E) — the deep grammar stack
  program.yaml skeletons.yaml bar_programs.yaml cells.yaml

src/grammar/                      # NEW shared engine (move E) — consumes data/grammars/
  loader.py validate.py skeleton_composer.py plan_builder.py
  bar_interpreter.py tables.py key_resolver.py figure_registry.py
src/grammar/figures/<name>/         #    the genre-specific half (figures + form orchestration; multi-module, §7.2)

docs/Tier3_Design/<piece>_analysis/   # OUTPUT of a run: prose dossier + result.json + args
```

Rule of thumb for the relocation (move B): **reusable code → `src/analysis/`; a specific
piece's findings → `docs/…/<piece>_analysis/`; the machine grammar it yields →
`data/grammars/<name>/`.** The corpus DBs stay gitignored. `data/mined/<slice>/` is
COMMITTED (operator ruling 2026-08-02): all of a slice's data, in and out, lives there --
`src/analysis/` may hold no data that changes at each mining run, and `src/analysis/runs/`
is gone. The committed record of a run is therefore that directory plus the dossier.

---

## 3. Move A — one analysis-grade corpus reader

**Goal.** Collapse the divergent readers into a single `analysis/corpus_reader.py` that
reads the DB the way the `.note` serialisation is built (so a reader row-stream equals
the documented `.note` row), and make work-set selection **data**, not TWV-33 code.

### 3.1 The reader

Lift from `extract_features.py`, correcting the read convention to match
`build_samples.py`:

```python
@dataclass(frozen=True)          # L022: built once, never field-mutated
class Row:
    offset: float                # the QUANTISED Offset (grid-snapped — the value the .note stores), shifted to 0
    midi: int
    duration: float              # the QUANTISED Duration
    track: str
    bar: int
    beat: float
    pitch: str

@dataclass(frozen=True)
class Piece:
    piece_id: int
    header: dict[str, str]       # from tMeta + track count
    rows: list[Row]

def open_ro(db_path: str) -> sqlite3.Connection: ...   # file:...?mode=ro, uri=True
def load_piece(conn, piece_id: int, *, limit: int | None = None) -> Piece: ...
def voices(rows: list[Row]) -> dict[str, list[Row]]: ...
def dur_name(d: float) -> str: ...
```

- **Reads notes from `tNote` joined through `tTrack`; header from `vPiece`.** It emits the
  **quantised `Offset`/`Duration`** (the values the `.note` stores) and sorts by the
  `(rawOffset, -midiNote, rawDuration)` tuple — matching `build_samples._load_notes` exactly
  (`vPiece` is header-only; it carries no note-level offset). The divergence from
  `extract_features.py` is therefore the **sort order** (it sorts by `Offset` alone) and the
  **header source**, not the value column. `limit=None` reads the whole piece; a positive
  `limit` caps to an opening window (applied *after* ordering). Header keys are normalised to
  the lowercase `.note` convention (`inferpitch`/`timenum`/…) the downstream `.note`
  consumers already expect.
- **The sort-order fix is not free.** Because the opening window is taken after ordering,
  adopting `build_samples`' `rawOffset` order (vs `extract_features`' `Offset` order) can
  change which near-simultaneous notes fall inside a 128-note window — so `features.json`
  **regenerates** under the corrected reader and the Telemann feature numbers shift slightly.
  The committed Telemann grammar is therefore **re-derived, not byte-reproduced**; treat the
  old `features.json` as superseded, not as an unchanged oracle.
- **One home for `Row`/`load_piece`/`voices`/`dur_name`.** `features.py` and
  `form_digest.py` import them; the `sys.path` sibling hack dies. (A007/L002; the second
  consumer is what forces the hoist.)

### 3.2 Work-sets as data

The TWV-33 dedup (`fantaisie_number` regex + prefer-most-tracks) is the *only*
composer-specific part of `extract_features.py`. Promote it to a descriptor:

```python
@dataclass(frozen=True)
class Workset:
    name: str                    # 'telemann_fantaisie'
    db: str                      # 'telemann.db' (under corpus/)
    index_patterns: list[str]    # regexes over tPiece.file, one capture group = the index
    tiebreak: list[str]          # ordered keys to pick ONE encoding per index, e.g.
                                 # [most_tracks, prefer_named, max_id] == max((tracks, named, id))

def select_workset(conn, ws: Workset) -> dict[int, int]:   # index -> chosen piece_id
```

Loaded from `analysis/worksets/<name>.yaml` (A003). Two ship in v1:
`telemann_fantaisie.yaml` (patterns `No\.(\d+) in`, `twv33(\d\d)`; tiebreak
`[most_tracks, prefer_named, max_id]` — `canonical_set`'s exact three-level key, not
`most_tracks` alone) and `bach_concerto.yaml` (the seven first-movement concerti of the
BWV1054 pass). A
`Workset` with no dedup and a single trivial pattern selects an entire small DB. A
`Workset` is also allowed to be an **ad-hoc set** — an explicit list of `(db, piece_id)`
pairs or a query, not only a named regex family — because `banalyser` must analyse an
operator-picked set ("these 12 gigues"), not just pre-registered corpora (§12). The named
descriptor and the ad-hoc list resolve to the same `dict[index, piece_id]` the pipeline
consumes downstream.

### 3.3 Falsifiable validators (A ships with fixtures it must reject)

- `select_workset` on the Telemann DB returns **exactly 25** canonical pieces with the
  known number→file map, *and* a fixture with a deliberate track-count tie resolves to the
  `prefer_named` encoding (proves the full three-level tiebreak, not just `most_tracks`).
- A `Workset` whose `index_patterns` match nothing **throws** (empty work-set is a
  corpus/descriptor error, not a silent zero — obvious-default-or-throw).
- **Reader ≡ `.note`, checked on two axes** (values and order are independent): (a) the
  emitted `offset`/`duration` **values** equal the piece's committed `.note` quantised
  columns; (b) the **row order** equals `build_samples`' `(rawOffset, -midiNote, rawDuration)`
  tuple. The order check's falsifying fixture is a piece where quantisation demonstrably
  reorders two onsets (so `Offset`-order ≠ `rawOffset`-order) — verified to exist in the set,
  not assumed. (Toggling `Offset` order alone is the wrong axis and can silently fail to
  falsify on cleanly-notated pieces.)
- The reader is validated against the `.note` convention, **not** against the old
  `Offset`-ordered `features.json`, which it supersedes (§3.1).

---

## 4. Move B — relocate the harness

**Goal.** Reusable code stops living beside one piece's prose.

- **Code → `analysis/`.** `extract_features.py` → `analysis/features.py`;
  `form_digest.py` → `analysis/form_digest.py`; the DB layer → `analysis/corpus_reader.py`;
  the workflows → `analysis/workflows/`. `analysis/` gets its own `pytest.ini` scope like
  `src/corpus/`, or joins the root suite (§10 decision) — resolve this *before* Phase B, since
  the A009 layer name below needs `analysis` to be a top-level import package.
- **A run's outputs → where they belong.** The prose dossier stays in
  `docs/Tier3_Design/<piece>_analysis/` (design artifact); the machine grammar it yields
  goes to `data/grammars/<name>/` (move E); the `result.json` sits beside the dossier as
  the reproducible record. Digests, feature tables, the discovery, the decorated set and
  the mined grammars all go to `data/mined/<slice>/`, **committed** and dated by its own
  `provenance.json`.
- **The `<piece>_analysis/` folders lose their scripts.** `extract_features.py` /
  `form_digest.py` / `*.js` move out of the slice's `<slice>_analysis/` dossier folder; that folder keeps
  `features.json`, `form_result.json`, `workflow_result.json`, and the two `.md`
  digests-of-record. The BWV1054 folder is already prose-only — it stays, and becomes the
  template for the generated dossier layout (move D).

**Import direction (A009).** `analysis/` may import `src/corpus/` corpus utilities; neither
`src/` nor `src/corpus/` may import `analysis/` — analysis is upstream of composition, a
one-way producer of `docs/` prose and `data/grammars/` YAML. This is **not** covered by the
existing checker: `workflow/tools/lawcheck/check_a009.py` maps only `src/` sub-packages and
its rejected-edge set is executor/planner-specific. Move B must **extend** it — add
`analysis`/`src`/`gestures` layer nodes, the rejected edges (`src→analysis`,
`gestures→analysis`), and broaden the importer gate — as an explicit task, not a free
assertion. And `analysis/` importing `src/corpus/` needs `src/corpus/` importable: give
`analysis/` a path shim, or lift the reader so it carries no `src/corpus/` import at all.

---

## 5. Move C — parameterise the workflows

**Goal.** One `opening.js` and one `form.js`, driven by `args`, no frozen snapshots.

Only `analysis_workflow.js` reads `args` (L69); `form_workflow.js` reads none and hardcodes
a dead session-scratchpad path (a temp dir that no longer exists — the committed script is
already non-reproducible). So `opening.js` is *completed* and `form.js` is *rebuilt* from
scratch. Complete the job:

- **`args` contract — the ADDRESS of a slice, not its bytes** (#0276, `analysis/workflow_args.py`):
  ```json
  { "repo_root": "D:/…/serenda", "slice": "preludes" }
  ```
  Two keys, whatever the slice's size. This shipped as the payload ITSELF — `canonical`
  (an `{index → path}` map), `feats`, `repo_root` and two more path maps — on the reasoning
  that a workflow script has **no filesystem access** (no `fs`, no directory listing), so
  everything must arrive *through* `args`. The premise was half right and the conclusion was
  wrong: the SCRIPT has no filesystem, but its `agent()` calls do, and the script never
  computed on the payload — it only interpolated it into prompts. So 60KB had to be
  hand-transcribed into every launch, twice at `grammar` depth, and no slice bigger than the
  inventions' 15 could be handed over at all.

  What replaces each part:
  - the three `{id → absolute path}` maps are **derived** — `<repo_root>/data/mined/<slice>/
    payload/{opening,form,tier2,feats}/<n>.*`, the layout defined once in
    `analysis/workflow_args.py` and spelt a second time in each `.js` (no import can cross
    that boundary; `workflow_args_test.py` holds the two spellings together);
  - the **feature rows are read by the agents that use them** — `payload/feats/<n>.json`
    beside the movement's own digest — so nothing is copied through a model. A
    schema-validated agent read of `feats` was the other candidate and is **refused**: a
    schema constrains shape, not values, so it would accept `axis: 0.28` where the file says
    `0.208`. Automating a transcription is not removing it;
  - the **roster and the sample** (movement ids) are the only things that still cross into
    the script, because a script genuinely cannot list a directory. Its first phase reads
    both off `args.json`; the script cross-checks the roster against the files actually
    present and the sample against the roster.

- **The agent phase reads a SAMPLE; the mine reads the slice (#0277).** The deterministic
  phases are free per movement, so they run on all of it. The per-movement agent phase is one
  agent per movement and its profiles came back through the caller by value — 70KB of the
  inventions' 154KB result, ~431KB projected at 92 — so it runs on `args.json`'s `sample`
  instead: `SAMPLE_CAP` movements (15), chosen in Python by `spanning_sample`, a deterministic
  farthest-point traversal over the five texture shares (`homo`, `run`, `axis`, `bassstep`,
  `bassleap`). Not the head of the roster, which for a BWV slice is close to key order and
  yields a taxonomy of one corner. `--sample N` raises it, `0` disables it. The choice is a
  measurement over the feature table and stays in Python: a script-side pick would need the
  table back by value, or would have a model choose the sample it is about to analyse.

  15 is where the mine itself says the return flattens — 6.4× the movements from the
  inventions to the preludes moved exactly one span median, and only the one estimated from a
  single run. The result carries `{roster, profiled}` and `dossier.py` leads with it, because
  a taxonomy over 15 of 96 read as a taxonomy over 96 is the error `genre_bound` exists to
  prevent.

  `args.json` keeps the roster, the sample and the projected feature table and nothing else —
  no `repo_root`, no path maps. Those absolute paths pinned a **committed** slice folder to one
  checkout, and the preludes' were rooted in a *worktree*. `args.lenses` may still override
  the lens catalogue. The driver (`run.py`) reads `features.py --json` (which dumps
  `asdict(Feat)` — long field names) and **projects** it to the short keys the workflow
  indexes by `f.n`; it is *not* injected verbatim. This replaces the inline
  `DATA_CANONICAL` / `DATA_FEATS`, a one-run snapshot that must never be committed again.
- **The method stays inline, the data comes in.** The phase structure, the JSON schemas,
  the `READ` digest-preamble, and the **lens catalogue** (the reusable analytical figures —
  head-gesture / two-voice / rhythm / harmony / plagiarism for openings; section-grammar /
  development / cadence-tonal / reprise for form) stay in the script: they are the method,
  composer-agnostic already. `args.lenses` may override or extend. The catalogue is
  **keyed by form-type** — the taxonomy phase selects which grammar lenses run (a fugue
  set draws subject/answer/stretto; a ground draws bass-division; a ritornello
  frame/episode), so the lenses fit the *discovered* form rather than a fixed
  keyboard-opening list (a `banalyser` requirement, §12).
- **The Reuse phase is a second frozen snapshot.** `analysis_workflow.js`'s Reuse stage
  hardcodes a codebase file-list + absolute repo paths — parameterise it too: pass the source
  root and the model/idiom/file list via `args`, or the delta-vs-existing lens stays pinned
  to one machine's layout.
- **Two scripts, both parameterised:** `analysis/workflows/opening.js` (opening grammar)
  and `analysis/workflows/form.js` (whole-piece form — rebuilt, since the committed
  `form_workflow.js` takes no `args`). A pass is:
  `tools\analyse.cmd --genre G --name W` (phase 8 writes the payload and validates it) →
  `workflow_args_cli.py --slice-dir data/mined/W` (prints the launch value) →
  `Workflow(opening.js, {repo_root, slice})` → `Workflow(form.js, <same>)`.

**Falsifiable check.** Re-running `opening.js` against the Telemann `args` reproduces the
five archetypes of `telemann_fantaisie_grammar.md` (the current committed grammar is the
oracle); a run with an empty `feats` array **throws** in the driver before launch (no
silent analysis of nothing).

---

## 6. Move D — one analysis-output contract

**Goal.** BWV1054's 17 markdown files and Telemann's three JSONs become one machine
format, and the dossier is a *view*, not a hand-write.

- **The structured spine is JSON, in two families.** The opening and form workflows each
  define their own `PROFILE`/`TAXONOMY`/`VOCAB` under the *same names* but with *incompatible*
  fields (opening `PROFILE` carries `head_gesture`/`figuration_cells`/…; form `PROFILE`
  carries `form_scheme`/`sections`/…). So `analysis/contract/contract_schema.py` needs **paired variants** —
  `OpeningProfile`/`FormProfile`, `OpeningTaxonomy`/`FormTaxonomy`, … (plus `Reuse`/`Pick`) —
  with a run-kind discriminator on the `Result`; there is no single "one definition, two
  surfaces". The opening run returns `{coverage, taxonomy, vocab, reuse, verds}`, the form run
  `{coverage, taxonomy, vocab, verds}` (no `reuse`; the key is `verds`, not `verdicts`)
  → `data/mined/<name>/<kind>_result.json`.

  **The `PROFILE` variants are gone from the contract** (#0277). They were written as a
  returned field and were never read as one: `dossier.py` renders taxonomy, vocab, reuse and
  verdicts and has never touched a profile. They are an intermediate the taxonomy and lens
  phases consume inside the workflow runtime, and returning them cost 70KB of the inventions'
  154KB result and ~4.7KB per movement after that. `Coverage{roster, profiled}` stands in
  their place — not as a smaller substitute for the data, but as the bound on the claim.
- **There is no `Synthesis` phase, and the dossier is rendered.** A final agent used to read
  the result and write a prose dossier of it — a second readable face for the one
  `dossier.py` produces deterministically from the same fields, at an agent and ~11KB of
  return per run. Deleted at #0277: across the two slices that ever carried dossiers the
  entire downstream consumption of that prose was five hand-authored citations
  (`invention_schedule.yaml:34`, `wtc_prelude.yaml:8`, `domain_plan.py:213`,
  `domain_subject.py:17`, `fortspinnung.py:122`), every one a CROSS-PIECE claim the
  structured result already carries. Operator ruling 2026-08-05: *"the prose serves no useful
  purpose"*. The deliverable is `<kind>_result.json`; the dossier is a view of it, regenerable.

  The BWV1054 **deep single-piece** mode has *no* `result.json`, and its `lens_*.md` carry
  analysis the promoted schema cannot hold — per-track role tables with note-counts and MIDI
  ranges, whole-movement bar-by-bar form maps, ranked passages. So "the dossier is a view"
  holds only for the survey; the deep mode needs its **own richer per-piece evidence schema**
  or is explicitly exempt. This is a second output shape, not one format for both.
- **Vocabulary carries a safety label.** The mined figure recipe gains a per-figure
  **distinctiveness** field — `genre-general` (safe to reuse), `dialect` (reuse with care), and
  `distinctive-to-one-witness` (a plagiarism hazard) — the dimension the figure-mining pipeline
  lacked; a `banalyser` requirement (§12). Both prior analyses tripped on the witness's own
  contour; making distinctiveness a first-class output is what stops a mined grammar from quoting
  a single piece. **Built (#0268)** in `analysis.device.figure_recipes.distinctiveness`, from the
  figure's document frequency `n.pieces` over the slice's mined-movement total: `df == 1` is the
  one-witness pole (so a one-movement slice labels honestly rather than the miner refusing), and
  `df / total >= GENRE_GENERAL_MIN_FRACTION` (0.75, measured to sit in the empty 0.66–0.85 gap
  across the inventions/preludes/motion_preludes slices) is `genre-general`, the band between
  being `dialect`. It is idf, not full tf-idf — presence over the family is the safety question,
  and a per-run tf weight does not change which of the three a figure is.
- **Result:** every future analysis emits the same `result.json` (checkable, diffable,
  greppable) and a generated dossier, regardless of composer — no more format divergence
  between passes.

**Falsifiable check.** `schema.py` round-trips both existing Telemann outputs into their
respective variants without loss (`workflow_result.json` → the opening family incl. `reuse`;
`form_result.json` → the form family); and the reject fixtures are **per variant** — a
`FormProfile` missing `form_scheme` is rejected, an `OpeningProfile` missing `head_gesture`
is rejected (two fixtures, one per family).

---

## 7. Move E — the grammar-stack schema (the real prize)

> **Note (2026-12-07):** this section and §13 record deleted code. The `bwv1054` genre went
> on 2026-08-06 (ca21c0b06); `RitornelloModel`, `src/grammar/` and `data/grammars/ritornello/`
> went on 2026-09-02 (76c3e7117). Each "*Today*" below means July 2026. Current: the Form
> registry `MODELS` in `src/composition_model/__init__.py`.

**Goal.** `data/ritornello/` proves the target shape. Make it a *named, validated,
engine-backed schema* so a new deep analysis ships a grammar-in-schema + a figure package —
not another 23-module `src/<genre>/`. Two cautions the critique surfaced, up front: E is a
**decomposition, not a lift** (seven modules exceed the M008 cap), and the shared/genre line
runs **through** several modules, not cleanly between them.

### 7.1 The four layers, formalised

From `data/ritornello/` (→ `data/grammars/ritornello/`). Two layers lift close to as-is; two
need real schema work the current files do not carry:

| Layer | File | Contract — lift vs new |
|---|---|---|
| **1 Form program** | `program.yaml` | *Today:* a **fixed `a_segments`/`b_segments`** pair (the ritornello da-capo shape), a `ranges` stretch-table with `odd_delta`, and key ladders whose symbols are **resolved in code** (`keys.py`), not data. *New schema work:* generalising to **N named parts** + a `performance` block (which parts repeat, A004) + a **data** `key_symbols` vocabulary is a build, not a lift — ritornello's da capo is a *composed* replay driven by `plan_builder` arithmetic (§7.3). |
| **2 Harmonic skeleton** | `skeletons.yaml` | `fragments` (named chord-rows `[degree, quality, span, *flags]` in local-key degrees) + `recipes`. Close to lift-able — **but not metre-agnostic:** `skeleton_composer._fragment` and `program_segments.spec_bars` assert each fragment's spans sum to an integer number of whole notes (`denominator == 1`), which is one bar *only in 4/4*. Move E must add **metre/`bar_length` to the schema** and thread it so the check is `sum == bars × bar_length`. Until then, skeletons are 4/4-only. |
| **3 Surface script** | `bar_programs.yaml` | Per-recipe figure scripts: a step is a figure name or `{figure: {args}}`; args are literals, `$field`, `$index`. Generic *shape*; the figure names are the genre's. |
| **4 Vocabulary tables** | `cells.yaml` | Named contour/offset tables, arity-validated against each consuming figure's contract. Generic container; the table names + arities are the genre's. |

### 7.2 The split runs *through* the modules, not between them

The tidy "mechanical engine + genre figures" split does not hold: several `src/ritornello/`
modules mix a reusable **mechanism** with **ritornello policy**, and the figure registry is
hardwired to ritornello. The real split:

| Genuinely shared (→ `src/grammar/`) | Genre-specific (→ `src/grammar/figures/<name>/`, multi-module) |
|---|---|
| the **cursor walk** in `bar_interpreter` (dispatch a step by name, consume its span) | every **figure impl** (`figures_{tutti,solo,b,chain,walkup}`, `render_{epilog,far}`) |
| the fragment-**composition math** + contiguity/span validation in `skeleton_composer`/`program_segments`/`program_validate` (once metre-threaded) | `grid_builder`'s **da-capo replay + cadence-splice + hardcoded major-key cadence chords** (the ritornello FORM, not "raise naturals") |
| the stretch-fit **seed-draw** mechanism in `plan_builder`/`program` | `key_stations`' **tour/station resolvers** (what key each symbol means) |
| the `tables` **loader** mechanism | the `tables` **arity map** (per-figure contracts) + the `cells.yaml` data |
| an **engine-owned registry** the shared code never imports from a genre | `figure_registry`'s **population** — today it statically imports every ritornello figure module and hardcodes the `FIGURES` dict |

The load-bearing change: **invert `figure_registry`.** Today it imports ritornello figures and
hardcodes their names, so it is *not* shared. Recast it as an engine-owned registry each
`figures/<name>/` package **registers into** (the entry-point pattern `composition_model.MODELS`
already uses) — the shared engine never imports a genre. Whether that inversion is clean is
the crux of whether E's split is real.

**Decomposition, not a lift (M008).** Seven modules to move exceed 80 SLOC — `figures_solo`
157, `skeleton_composer` 156, `program_loader` 129, `render_far` 127, `figures_chain` 125,
`bar_interpreter` 121, `program_segments` 101. M008 governs modules created after 2026-06-29,
and these become new modules on the move, so each must be **split** into ≤80-SLOC modules. The
figures therefore stay a **`figures/<name>/` package** (one file per figure group), not a single
`figures/<name>.py`.

A grammar-genre is then: `data/grammars/<name>/` (4 YAML) + a `src/grammar/figures/<name>/`
package that registers its figures + one registry entry. Dispatch is by name (A001, no
if-chain); the engine stays pure (A008) and deterministic (A005).

### 7.3 The falsifiable proof: re-home ritornello onto the engine

The acceptance test is **reconstruction**: move `data/ritornello/` → `data/grammars/ritornello/`,
register its figures under `src/grammar/figures/ritornello/`, and confirm the `bwv1054` genre
still composes and **sounds identical**. Two things the critique makes explicit:

- **Per-form orchestration stays in the model.** `RitornelloModel.render_body` is not generic
  segment interpretation — it renders `a_segments`+`b_segments`, then **re-renders
  `a_segments` shifted by `(dacapo_start_bar−1)·bar_length` and truncates at the final-cadence
  boundary** (`replay.shifted`/`truncate`). That da-capo A B A′ shape is ritornello's and
  stays in `render_body`; only *segment-level* interpretation delegates to the engine. So the
  engine needs an explicit **form-shape** seam, or the model keeps orchestration and calls the
  engine per segment.
- **Determinism is salt-and-order-exact.** Byte-identity depends on two raw `random.Random`
  streams with their exact salts (`seed+1054` in `fit_program`, `seed+10541` in
  `plan_movement`) and their **draw order** (a `randint` per range in `program.yaml` order,
  then the rung `choice`). The refactor must keep the raw `random.Random` draw structure —
  **do not swap in `RngSource` mid-refactor** — or output moves for reasons unrelated to the
  schema. The `.note` before/after diff is a **required (if transient) Phase-E step**;
  acceptance is still **operator audition** (`bwv1054` unchanged to the ear), never a committed
  byte gate (memory `serenda-byte-identity-guard`).

### 7.4 The bridge to `data/genres/`

A `data/genres/*.yaml` gains an optional `grammar: <name>` field. But the mechanism is *not*
"the model uses the shallow vector when the field is absent" — the Form model is selected by
`form:` via registry dispatch, and each model has a **single, fixed** `render_body`
(`RitornelloModel` *always* uses the deep grammar; there is no shallow path inside it). So the
bridge is a real build:

- add `grammar` to `ResolvedBrief` (resolved in `brief_resolver_genre`);
- define **one** dispatch point — a `base.render_body` that consults `brief.grammar` and
  delegates to the engine when set — rather than editing each model;
- pin the **form↔grammar relationship**: is it 1:1 (a `grammar` implies its `form`), or does
  `grammar` *override* the model's body? Decide before building.

Done right, **depth of analysis becomes a property of the data** — a genre is a knob-vector
that *may* name a grammar stack. Pick one demo genre for the bridge (`bwv1054`, whose grammar
already exists).

---

## 8. Implementation plan (phased; each phase shippable)

Each phase closes with targeted tests + (where it touches composition) the Bob→Chaz
checkpoint on the affected genre. No phase adds a committed byte-identity test (ruling).

**Phase A — corpus reader + worksets.** `analysis/corpus_reader.py` + `worksets.py` +
two work-set YAMLs. `features.py`/`form_digest.py` re-pointed at the reader.
*Validators:* §3.3 (25-piece work-set reproduction, empty-work-set throw, `.note`
equivalence + its `Offset` falsifier). *No composition change.*

**Phase B — relocate.** Move code to `analysis/`, outputs to `docs/`+`data/`, wire the
gitignore, resolve the `analysis` package namespace (root suite or own `pytest.ini`), and
**extend** `check_a009.py` (new layer nodes + rejected edges). *Validator:* the extended
layering check rejects a planted `src/ … import analysis` fixture and still passes today's
tree.

**Phase C — parameterise workflows.** `opening.js` + `form.js` under `analysis/workflows/`,
`args`-driven, frozen tables deleted. A thin `analysis/run.py` driver chains extractor →
digest → workflow. *Validator:* empty-`feats` throws; a Telemann re-run reproduces the
five archetypes.

**Phase D — output contract.** `analysis/contract/contract_schema.py` + `dossier.py` + the `Synthesis`
phase. *Validator:* round-trips the two existing Telemann JSONs; rejects a
missing-required-field fixture.

**Phase E — grammar schema + engine (the design commitment).** **Decompose**
`src/ritornello/` into a shared `src/grammar/` (mechanisms, ≤80-SLOC modules) + a
`src/grammar/figures/ritornello/` package (figures, *registered* not imported); thread
metre/`bar_length` through the skeleton layer; move `data/ritornello/` →
`data/grammars/ritornello/`; add `grammar` to `ResolvedBrief` + one `base.render_body`
dispatch point. *Validator:* the schema validator rejects a grammar whose program references a
missing skeleton recipe / an unregistered figure / a wrong-arity cell table (three fixtures).
*Acceptance:* operator audition that `bwv1054` is unchanged + the transient `.note` diff,
preserving the exact RNG salts (`1054`, `10541`) + draw order (§7.3).

A–D touch only tooling (no *composition* change) — though the reader correction regenerates
`features.json` and re-derives the Telemann grammar numbers (§3.1) — and immediately unlock
the other seven composer DBs. E is the load-bearing design step and should not start until A–D
land and the operator ratifies the schema (§10).

---

## 9. Doc drift to fix in the same commits (CLAUDE.md Documentation law)

- **CLAUDE.md** — the "Musical Analysis" section already reads DB-first (this branch); when
  `analysis/corpus_reader.py` lands, point the "worked precedent" line at it instead of
  `extract_features.py`.
- **`genre_taxonomy.md` §5.1** — the ritornello row's `where` (`src/ritornello/`) updates to
  `src/grammar/ + data/grammars/ritornello/` after Phase E.
- **`composition_model` docs** — note that a Form model may consume a `data/grammars/<name>/`
  stack via the genre `grammar:` field.
- **The two grammar docs** (`bwv1054_grammar.md`, `telemann_fantaisie_grammar.md`) — add a
  back-reference to this spec as the harness that produced them.
- **MEMORY** — index this spec; link `analysis-on-db-not-note`.

---

## 10. Open decisions for the operator

**Ratified 2026-07-10 (operator): all three recommendations adopted** — `analysis/`
package home; `src/grammar/` engine built now and proven by re-homing ritornello; one
superset feature table with work-set-declared voice roles. The decisions are kept below
as the record.

1. **Package home.** `analysis/` (new top-level, recommended — analysis is a distinct
   lifecycle from gesture-vocab mining) vs. `src/corpus/analyse/` (co-locate all
   corpus-reading code under the existing sub-project). *Recommend `analysis/`.*
2. **Engine home for E.** `src/grammar/` (recommended) vs. folding into an existing
   package. And whether E is in scope now or deferred until a *second* deep grammar exists
   to prove the schema against more than one witness. *Recommend: build the engine now,
   prove it by re-homing ritornello, but do not author a new grammar until the harness
   (A–D) has been used to analyse a third composer.*
3. **Feature set + voice model.** v1 keeps the current rich (Telemann-motivated: axis/pedal,
   imitation lag, bass step-profile) feature table. But the RH:LH split is **2-hand-keyboard
   only** — Corelli/Vivaldi strings (3–4 independent parts) mis-split under a
   2-longest-tracks heuristic. So voice-role assignment must be **work-set-declared** (e.g.
   bass = lowest continuo track; consort vs 2-hand), not a fixed RH/LH split — or the RH/LH
   features are scoped to keyboard work-sets. Keep one superset table, but the *voice model*
   is the real decision. *Recommend: one superset, work-set-declared voice roles.*

   > **CORRECTED 2026-08-02 ([#0256](../../workflow/findings/archive/0256-rh-lh-split-ranks-by-busyness-so-the-bass-is-discarded.md)).**
   > The paragraph above declares the CONSORT the failing case and treats 2-hand keyboard as
   > the case that works. **It asserts the opposite of what is measured.** The split ranked
   > by BUSYNESS and only ordered the resulting pair by pitch; on a keyboard texture the bass
   > is the sparsest stream by construction, so busyness selected against the very line the
   > fields were named for — 33 of 77 prelude openings (42.9%) excluded the lowest-mean
   > actuator, every movement with ≥5 actuators dropped its bass, and 13 of the 48 WTC
   > ordinal-1 preludes (27.1%) did, where there is no third hand to blame.
   >
   > The fields are now `treble_*`/`bass_*` over the highest- and lowest-mean stream of the
   > window, and the hand metaphor is dropped: the corpus gives **actuators**, not hands, and
   > on a three-actuator prelude the left hand plays alto+bass, so no pair of given streams
   > is a hand. A window holding one stream is **refused** (L021) rather than served a
   > fabricated `0.0/0.0/0.0` bass profile; `analysis.io.stream_window` partitions a slice on
   > that condition so a driver meets the refusal once and reports it, exactly as
   > `analysis.io.barring` does for the metre.
   >
   > `Slice.voice_roles` and the `_HAND_SPLITTERS` dispatch table survive and still have one
   > entry. Because that field now names a SPLIT METHOD rather than a source, the question of
   > which SOURCES a slice admits became a descriptor field of its own — `admit_solo_string`,
   > default False, in `analysis.io.selection_source` (operator ruling 2026-09-21, #0523):
   > an unaccompanied violin or cello has one line whose double stops the encoding spreads
   > across actuators, so a treble/bass split of it reads different music, not coarser music. The work-set declaration site this ruling named **no longer exists** (work-sets
   > were deleted at S13), so "work-set-declared voice roles" is not implementable as
   > written; what replaced it is a split that names only what the corpus gives. A genuine
   > consort model is still unbuilt and will still throw rather than fall back.

---

## 11. What this does not address

- **The figures are hand-authored, and the dossier→grammar bridge is unspecified.** E
  generalises the *engine and schema*, not the creative act: a new deep grammar still needs a
  human/agent to write its figure package and cell tables. And there is **no converter** here
  from a Move-D `result.json` to a schema-valid `data/grammars/<name>/` skeleton — that step
  (or an explicit authoring loop) is future work; the "skeleton grammar" the harness yields is
  evidence + a hand-assembled scaffold, not an emitted artifact. The surface figures that make it
  *sound* like the composer are not automated, and this spec does not claim they are.
- **No cross-composer grammar transfer.** Nothing here lets a Corelli grammar borrow
  Telemann's figures; each grammar is self-contained. Shared figure libraries are a possible
  later economy, explicitly out of scope.
- **The analysis is still agent-judged, not metric-gated.** The workflows fan out LLM
  analysis with adversarial verification; there is no automated oracle that a mined grammar
  is *correct* (memory `bob-critical-isolation-assessment`: the ear is the only oracle).
  Generalising the harness scales the *method*, not the *judgement* — operator audition
  remains the acceptance gate for any grammar it yields.
- **Reader correctness past the opening is assumed, not proven.** The `.note`-equivalence
  check (§3.3) validates the reader on openings; whole-piece reads (voice inference,
  bar/beat past metre changes) inherit `build_samples`'s behaviour and are only as correct
  as it is — a known limit, not closed here.

## 12. Downstream: the `banalyser` skill

`banalyser` (Baroque Analyser) is **one skill** — `/banalyser <set>` — the invokable front
door to this harness, built **on top, afterwards** (operator, 2026-07-10). A–E is the
engine room; the skill is the recipe + the discipline, and it is never more generic than
the tools beneath it. Its detailed design (a `SKILL.md`) waits on A–E landing; this section
pins the **contract it needs from the harness** so A–E is built to serve it.

**One skill, depth-knobbed.** `structure` (digest + taxonomy — cheap) → `grammar` (+ the
form-typed lenses) → `full` (+ vocabulary mining + the grammar scaffold). `full` is a
**heavyweight, opt-in** run (~35 agents/workflow × 2), not a quick check.

**The honesty gradient — the load-bearing contract.** "Extract structure, grammar and
vocabulary" is three problems on an automation gradient, and only one is truly extraction:

- **Vocabulary** — the concrete recurring cells — is **mined** (recurrence + the §6
  distinctiveness label). Genuinely extractable.
- **Structure** — form-type, sections, cadence/tonal architecture, returns — is
  **digested by tool, classified and adversarially verified by agents**.
- **Grammar** — the *generative* program→skeleton→surface rules — is **authored, not
  extracted**. The corpus can *falsify* a proposed grammar and *supply distributions*; it
  can never *generate* the abstraction (`corpus-learning-postmortem`). So `banalyser`
  drafts grammar **Layers 1–2** (program + harmonic skeleton) from the tonal-path / return
  / cadence evidence, and **scaffolds Layers 3–4** (bar-programs + cells) with the mined,
  distinctiveness-labelled vocabulary attached — but the surface **figures are left for
  authoring** and the render for **operator audition**. The skill produces a grammar
  *scaffold + evidence*, never a finished generative grammar.

**Faithfulness, not value.** `banalyser`'s verify phase checks that it *read the notes
right* against the digests — not that the result is *good music*. It cannot self-certify a
grammar; the ear is the only quality oracle (`musical-life-and-no-automated-oracle`).

**Two sources, each sanctioned.** Per the 2026-07-10 ruling it reads the **corpus DB for
structure + grammar** and the **`.note` samples for the gesture vocabulary** — the one
procedure that legitimately spans both.

**The harness contract** (the four requirements, folded into A/C/D above): an **ad-hoc set
spec** (§3.2), a **form-typed lens catalogue** (§5), a **distinctiveness label** on
vocabulary (§6), and this **honesty gradient** as the stated output contract. Scope is
Baroque (the Form axis, the counterpoint rules, the cadence templates) — generic across
Baroque composers and genres, not across all music.

## 13. Phase E execution plan (map-derived, 2026-07-11)

A–D + `banalyser` are built and integrated. **E1 is now landed** (2026-07-11, `master`
@ the S5b commit): `src/ritornello/` is gone; the ritornello grammar is re-homed onto the
shared engine `src/grammar/` + the genre package `src/grammar/figures/ritornello/`, with the
four-layer stack at `data/grammars/ritornello/`. Every step was gated on the byte-equivalence
baseline (below): `bwv1054` seeds 13/3331 compose to the identical `.note` before and after.
See the **E1 status** subsection for what landed vs deferred to E2. A parallel read of all 23
`src/ritornello/` modules (workflow `ritornello-decomposition-map`, re-runnable) produced the
split below. **Sequence: re-home byte-identical (E1), then generalise (E2)** — the N-parts +
metre generalisation §7.1 calls for is a *build, not a lift* (flagged independently by multiple
readers), so it follows the provable re-home.

### E1 — re-home ritornello, byte-identical

Move each module to its target, splitting the 14 mixed ones; preserve 4/4, the A/B da-capo,
and both RNG streams verbatim. Gate EVERY step on the byte-equivalence baseline below.

- **Shared → `src/grammar/`:** skeleton mini-language (`skeleton_composer`→`skeleton_lang`),
  stretch-fit solver (`program.fit_program`→`program_fit`), segment expander (`program_segments`
  →`segments`), cursor interpreter (`bar_interpreter`, split parser/runtime for M008), tables
  loader, slot/grid primitives (`grid_builder` shared half→`grid`), emission primitives
  (`states.emit`→`emit`), `replay`, `render_dispatch`, `figure_registry`'s `Figure`+wrapper factories
  →`registry`, `plan_types`' `Chord`/`ProgramFit`/`Segment`. The loader's `key_symbols` check
  becomes data (a genre-supplied vocabulary), not an import of `key_stations`.
- **Genre → `src/grammar/figures/ritornello/`:** every `figures_*` + `render_epilog/far` (split
  `figures_solo`, 83 SLOC, for M008), `key_stations`, `grid_builder.build_grid`+`_cadence_chords`,
  `SegmentParams`+`RitornelloPlan`, `plan_movement` (da-capo geometry + salt wiring), the model
  (`composition_model/ritornello.py`→`figures/ritornello/ritornello_model.py`), and the genre halves of the
  mixed modules (SegmentParams-vocab + rung closure, compass/register constants, `_PROGRAMS_PATH`,
  the tables catalogue + arity map). **Invert `figure_registry`:** each figure module *registers into*
  an engine-owned registry; shared code never imports a genre (entry-point pattern, like
  `composition_model.MODELS`).
- **Determinism — preserve byte-exactly (do NOT swap to `RngSource`):**
  - `seed + 1054` (`program.fit_program`): `randint(lo,hi)` per `FieldRange` in `table.ranges`
    order, THEN `choice(rung_choices)`.
  - `seed + 10541` (`plan_builder.plan_movement`→`build_segments`): `randrange(4)` per Segment,
    part A(0) then B(1) in spec order.
- **Metre — leave 4/4 in E1** (ritornello IS 4/4). The hard asserts stay put:
  `program_segments.spec_bars` (`denominator==1`), `skeleton_composer._fragment`
  (`denominator==1`), `grid_builder._BAR=Fraction(1)`, `states.BAR=Fraction(1)`, `tables` y_cells
  16ths/bar. E2 threads `bar_length`.
- **Bridge:** add `grammar` to `ResolvedBrief` (`brief_resolver_genre`); a `get_grammar` registry
  in `src/grammar/__init__.py`; one `base.render_body` that consults `brief.grammar` (the da-capo
  A-B-A′ orchestration stays in the model). Move `data/ritornello/`→`data/grammars/ritornello/`;
  update the ~4 path constants (`program_loader`, `skeleton_composer`, `bar_interpreter`,
  `tables`). The da-capo DECISION + `_cadence_chords` are ritornello policy, not shared.

**Byte-equivalence gate (the safety net).** On `master` `507b2d2`, `bwv1054` composes to fixed
`.note`: seed 13 → sha1 `455d8b90af10f7d4e336ce0e0cbe28dc0876ce0a`, seed 3331 →
`de6663092e961470eb436bdf285493cb5701198b` (seed 42 fails pre-existing — pitch 87 above compass
at bar 93). After EVERY step: `mkdir <dir>; python tools/compose.py --genre bwv1054 --seed 13
--seed 3331 --out <dir>`, then `sha1sum` the two `.note` — they MUST match. A drift means
determinism broke: revert the step.

### E2 — generalise (only after E1 is proven)

Generalise `ProgramTable` A/B → **N named parts + a `performance` block**; thread `bar_length`
through the metre asserts (`sum == bars * bar_length`); the `grammar:` field on a genre YAML lets
a Form model consume the deep stack. Adds generality without changing ritornello's bytes.

### Acceptance
The sha1 gate proves determinism; **operator audition of `bwv1054`** (unchanged to the ear) is
the acceptance oracle — the one gate the session cannot close itself.

### E1 status — landed 2026-07-11 (what happened vs this plan)

Delivered in six gated slices (S1 shared types; S2 emission + figure relocation; S3a registry
inversion; S3b the M008 splits; S4 the shared engine cluster; S5a genre model/grid/plan; S5b
data move), each byte-identical on `bwv1054` 13/3331 and ff'd to `master`+`maurice`. Final
layout: shared engine `src/grammar/` (`plan_types`, `program_types`, `program_fit`, `segments`,
`program_loader`, `program_validate`, `key_resolver`, `skeleton_lang`, `tables`, `emit`,
`registry`, `bar_interpreter`, `render_dispatch`, `replay`) + genre package
`src/grammar/figures/ritornello/` (`model`, `plan`, `plan_builder`, `grid_builder`,
`figure_registry`, the figures) + `data/grammars/ritornello/`. The **registry inversion** is real:
`bar_interpreter` dispatches over the engine-owned `grammar.registry`; the genre `figure_registry`
registers into it (entry-point pattern), and the shared engine imports no genre.

Deviations from this plan's letter, each deliberate and gated:
- **Only two modules needed splitting, not seven.** The seven-module list rested on a raw-SLOC
  count; the *binding* metric is the M008 checker's logical-statement count, by which only
  `figures_solo` (module, 101) and `figures_chain.cascade_bars` (function, 31) exceed a cap. Split:
  `figures_solo`→`figures_solo`+`figures_episode`; `cascade_bars`→ a `_cascade_lh` helper. The other
  five moved whole (each already ≤ the caps), so `bar_interpreter` was **not** split into
  parser/runtime.
- **`key_stations`→`grammar/key_resolver.py` (shared), not genre.** §2's target arch lists
  `key_resolver.py` as shared; the resolvers are generic symbol→key relations and the genre
  *tour* is already data (the `program.yaml` ladders/keys). This decouples the shared loader/
  segments from a genre import **without** the resolver-injection build, so §13's "the loader's
  key_symbols check becomes data" is met by a shared resolver rather than a data vocabulary.
- **The `data/genres/` bridge is deferred to E2.** Adding `grammar` to `ResolvedBrief` + a
  `get_grammar` registry + a generic `base.render_body` dispatch (§7.4) is the *generalisation*
  that lets a genre YAML consume the deep stack — dead scaffolding until a second grammar or a
  grammar-consuming Form model exists, and `RitornelloModel` keeps its own `render_body` (the
  da-capo orchestration, §7.3) for byte-identity. It belongs with E2, matching the task's own
  E1/E2 split ("byte-identical E1 then generalise E2").

E2 remainder (unchanged in scope, plus the above): N named parts + `performance` block; thread
`bar_length` through the 4/4 metre asserts; the `grammar:` bridge; and the E1 residual
genre-couplings kept in the shared modules to preserve bytes / avoid import cycles —
`SegmentParams` + the compass/register constants (in `plan_types`/`emit`) and the `tables`
arity map — lifted to a genre-supplied schema.

---

## 14. The single-piece digest (`src/analysis/piece/`, 2026-07-30)

*Paths below are post-collapse (@c42e7ed): the harness lives at `src/analysis/`, its
tests at `tests/analysis/`, and the corpus DBs at `<repo>/corpus/`. The import name is
unchanged — the checkout's editable install maps `src/` to top-level names, so it is
still `analysis.piece.piece_digest`. (Not `pythonpath = src`: pytest.ini deliberately
sets none, so the suite cannot pass against a tree the tools themselves cannot import.)*

A third digest joins `features` (openings) and `form_digest` (work-set timelines):
**`src/analysis/piece/piece_digest.py`**, which interrogates ONE piece and reports what
is countable without assuming a form.

    python tools/analysis/piece_digest_cli.py --db canonical.db --id 1111

`--id` is a MOVEMENT id, which the build assigns and a rebuild does not preserve, so the
number above is an example rather than a name for the music (#0226). Address particular
music by CATALOGUE — `analyse.cmd --catalog BWV --numbers 855 --ordinals 2`.

Sections: `SURFACE` (the piece's own onset lattice + occupancy — a moto-perpetuo
scores 1.0), `STREAMS`, `CURRENCY`, `TEXTURE` (crossings, unison/octave collapse runs,
dovetailing), `LANDMARKS`, `RECURRENCE`, `HYGIENE`. Split per M008 into
`piece_profile` / `piece_texture` / `piece_recurrence` / `piece_digest`.

**`RECURRENCE` is the load-bearing part.** A bar's signature is `(slot, semitones from
the bar's first note)` per stream; matching bar pairs under four relations — `literal`,
`transposed`, `exchanged` (invertible counterpoint), `loose` (matching only modulo the
octave) — recovers a piece's reuse with no form-specific input. Validated against
BWV 855, where it finds unprompted: the two episode models and both their reuses (one
voice-exchanged at a fifth, one byte-literal nineteen bars later), the sequence step
inside each episode, the entry transpositions, and both bare-octave passages. The
hand analysis it reproduces is [bwv855_analysis.md](../Tier6_Reference/bwv855_analysis.md),
which doubles as the test oracle (`tests/analysis/piece_digest_test.py`).

Two deliberate non-features. It offers **no harmonic reading** — a triad-template
reduction was measured against BWV 855's chromatic subject and produced garbage, so
harmony stays an agent/human judgement (the §12 honesty gradient applies: this is
structure, digested by tool). And matching is **bar-anchored**, so a restatement
straddling a barline is invisible; a sliding window is the obvious extension.

**`src/analysis/io/canonical_reader.py`** ships with it: a narrow bridge that reads the
CANONICAL schema (movements resolved through `vMovement.preferred`, note membership by
the `tNote.actuator -> tActuator.movement` foreign key, ACTUATOR streams, `tNoteJunk`
excluded) and returns the harness's own
`Piece`/`Row`. It is **not** the full consumer repoint of `canonical_corpus_spec.md`
§13 — it repoints one reader so the digests work on the live Bach corpus, and leaves
`features`/`form_digest` on the legacy path. `piece_digest` picks its reader by
detecting the schema, never by a flag.

---

## 15. Genre addressing (`--genre` / `--work-genre`, 2026-07-31)

The engine could run over the corpus but could not name a *family* of it. Selection filtered
on catalogue, number and ordinal, so "analyse Bach's allemandes" was not a slice — it was a
hand-listed set of numbers **and** ordinals, which is exactly the pin-the-ids failure mode §13
deleted the work-sets for. `analysis.io.selection` now carries two more filters, ANDed with
the rest:

- **`--genre`** → `vMovement.genre`, the MOVEMENT's own genre (`allemande`, `gigue`,
  `chorale`) — the dance-family question;
- **`--work-genre`** → `vMovement.work_genre`, the WORK's genre (`prelude-and-fugue`,
  `suite`, `concerto`) — the repertoire-family question.

Two filters rather than one because they answer different questions and have very different
coverage: 192 of 1,322 movements carry a movement genre in the corpus as built, 1,166 carry a
work genre. Selecting a work genre returns every movement of those works *including* the ones
with no movement genre of their own, which a single conflated filter would silently drop.

**Nothing infers genre from a title, and that is the design decision, not an omission.**
`title_authority` is `filename` or `track_name` for 883 of the 1,322 movements — the title is
whatever the source file happened to be called (one is an email address; another carries
C.P.E. Bach's Wq numbering). A title→genre map over that would invent a genre the catalogue
never asserted, which is the S0 fallback sin in a new place. Where a movement genre is missing,
the fix belongs in `docs/Tier6_Reference/bach_catalogue.yaml`, at source.

**The 2026-08-02 authoring pass did exactly that**, and the catalogue now enumerates movements
for 290 of its 1,497 works (730 records, 686 with a genre) against the 162/356/353 it carried
before. Measured with `tools\corpus\catalogue_agreement.cmd`, which projects the join
without a rebuild, the next rebuild will take movement genre from **192 to 523 of 1,322
(39.6%)** and the vocabulary from 26 strings to 35 — `prelude` 16 → 100 (all 48 WTC preludes,
both books), `fugue` 2 → 101, `fantasia` 1 → 12, and nine new dances and forms (`fughetta`,
`variation`, `siciliano`, `loure`, `chaconne`, `forlane`, `badinerie`, `rejouissance`,
`polonaise`). The families deliberately left EMPTY, and why, are recorded in the catalogue's
own header: concerto and trio-sonata movement names are tempo marks, the keyboard toccatas are
continuous pieces the corpus split into sections, and the vocal type words (recitative, chorus,
arioso, duetto, terzetto, vocal `aria`) are **ruled out of `genre` entirely** — operator,
2026-08-02; if the vocal type is ever wanted it belongs in a new field beside `scoring: SATB`.
**Three findings bound what remains** — #0252 (230 movements carry a `single` ordinal
and `file_plan` refuses to join those to the catalogue at all, so no edit reaches them), #0253
(eight works whose corpus ordinals do not index the work), and #0254 (the vocal ordinals, and
4 of the 25 shipped `chorale` genres sitting on the wrong music).

A genre slice therefore remains a **lower bound**, and the bound is announced rather than left
to be discovered — `select_movements` logs it (a `warning`, so it surfaces with no logging
config at all) and the engine's phase 2 carries it into the run record as `genre_bound`.
`tools\analyse.cmd --list-genres` prints both vocabularies with per-genre counts, because the
vocabulary is the catalogue's rather than a general vocabulary of Baroque genres, and guessing
at it throws.

The vocabulary is READ from the corpus (`SELECT DISTINCT`), never hardcoded: a genre list in
the module would be a second source of truth that goes stale the first time the catalogue
gains a dance, and would then reject a genre the corpus holds.

---

## 15a. The committed-dossier convention (2026-08-02, ruled; re-homed 2026-08-04)

The old `docs/Tier3_Design/<name>_analysis/` folders were deleted with the corpus rebuild
because every number in them addressed the retired `bach.db`, and nothing replaced them —
so `dossier.py --out` pointed at a path the operator invented each time and a committed
result had no convention at all. This is that convention.

**Where.** `data/mined/<slice>/`, flat beside the run's other artefacts (operator ruling
2026-08-04: a dossier is DATA from the analysis and lives with the analysis's data). The
first cut of this convention put the pairs in `docs/Tier3_Design/<slice>_analysis/`; that
split one run's claim across two trees — the prose in `docs/`, the stamp that dates it in
`data/` — and the operator ended it: `docs/` holds method, `data/mined/` holds everything
a run produces.

**What.** The structured return and its rendering, and nothing else: `<kind>_result.json` +
`<kind>_dossier.md`, in the same directory as the digests, grammars and `provenance.json`
they describe. The **result** is the deliverable and the dossier is a view of it — since
#0277 the prose is rendered by `dossier.py` rather than written by an agent, so a dossier
can be regenerated from a committed result at any time, and a dossier without its result is
the half that cannot be checked.

**One pair per WORKFLOW, `<kind>_` prefixed, where the depth ran more than one.** Only
`structure` depth runs a single workflow; `grammar` and `full` run `opening.js` AND
`form.js`, and each returns its own result against its own contract — so a single
`dossier.md` cannot hold both without discarding one or fusing two schemas the contract
validates separately. Those folders carry `opening_dossier.md` + `opening_result.json` and
`form_dossier.md` + `form_result.json`. First applied to the inventions slice (2026-08-02;
re-homed into `data/mined/inventions/` 2026-08-04).

**Nothing is copied.** The pair sits in the directory that already carries `args.json` and
`provenance.json` (the slice as a QUERY, the corpus stamp, the ids it resolved to), so there
is no second folder to keep in sync and no stamp to duplicate (L017). The 2026-08-04 re-home
closed the last gap: the earlier `docs/`-side folder held the claim one tree away from the
stamp that dates it.

**The stamp requirement itself is unchanged and load-bearing.** *A committed dossier is a
claim about a corpus GENERATION*, its movement ids do not survive a rebuild (#0226), and a
reader with no way to date it cannot use it — which is precisely why the previous folders had
to be deleted rather than repointed. What changed is WHERE the date lives: a dossier whose
`data/mined/<slice>/provenance.json` is missing, or whose stamp does not match the corpus in
front of you, is **stale by construction**; re-run rather than re-read it.

A slice's data -- digests, payload, discovery, decorated set, mined grammars, dossier +
result pairs -- all lives in `data/mined/<slice>/`, committed. `run.json` is the run's own
self-describing record and `provenance.json` dates the set: the slice as a QUERY, the corpus
stamp, and the ids it resolved to. The dossier pair is dated by the `provenance.json` beside
it: one stamp, one directory (L017).

---

## 16. The completion plan (2026-08-02)

An audit of the engine against Bach's preludes measured the gap between this spec and what the
harness does, and produced a staged work list:
[analysis_pipeline_completion.md](analysis_pipeline_completion.md). Its governing finding is
that the harness **re-derives by heuristic the facts the corpus already states** — over a
77-movement prelude run the corpus holds 359,829 rows of Tier-1/Tier-2 fact and the engine reads
one (#0258) — and then presents the derivation to the interpreting agent as ground truth (#0255,
#0257, #0259). Eight findings, #0255–#0262, carry the repros. This section is a pointer; the plan
is the work list and this file remains the spec.

---

*Parents:* [bwv1054_genre.md](bwv1054_genre.md) / [bwv1054_grammar.md](bwv1054_grammar.md)
(the first grammar + its hand-run analysis), [telemann_fantaisie_genre.md](telemann_fantaisie_genre.md)
/ [telemann_fantaisie_grammar.md](telemann_fantaisie_grammar.md) (the second grammar + its
committed harness), [genre_taxonomy.md](genre_taxonomy.md) (the Form/occasion/idiom vectors
the genre `grammar:` field extends). *Precondition:* CLAUDE.md "Musical Analysis" (2026-07-10
ruling: musical analysis reads the corpus DB).
