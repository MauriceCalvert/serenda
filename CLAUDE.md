# Sérenda Project Guide — Claude Code

You **MUST** read these files now and keep them in the foreground:
1. `workflow/way_of_working.md` — **HOW to work here (operator-approved method): analysis-first, predict-before-run, one confirming compose, stop on surprise. Read this FIRST; it governs everything below.**
2. **Tier-1 Normative governing spine** — read all four now, keep them foreground:
   - `docs/Tier1_Normative/laws.md` — the laws (each a falsifiable checker or a named review-gate).
   - `docs/Tier1_Normative/vocabulary.md` — **the canonical dictionary of terms: the composition hierarchy, the classifying/decorating axes, consort & instrumentation, compass/ambitus/tessitura/register, and material/figure/transform. On any terminology disagreement this file wins and the other must be fixed.**
   - `docs/Tier1_Normative/ontology.md` — the six causal layers (Rhetorical · Tonal · Schematic · Metric · Thematic · Textural) and the top-down decision chain.
   - `docs/Tier1_Normative/axes.md` — **the genre parameter model: the 5 dimensions, ~20 axes, the 4 type-classes, presets-not-axes, and tension-as-arc. Authoritative over previous work wherever they overlap on the genre model.**
   The other two Tier-1 files are **reference, read on demand** (not foreground): `definitions.md` (numeric/encoding conventions + the values the code accepts today) and `grammar.md` (domain-type BNF + YAML file grammars).
3. `workflow/chaz.md` — your architectural diagnosis persona
4. `workflow/bob.md` — your musical ear
5. `samples/README.md` — how to parse `.note` files (for **gesture** analysis; musical analysis reads the corpus DB — see below)

## Musical Analysis

**Musical analysis is performed on the corpus DB, not the `.note` samples**
(operator ruling 2026-07-10 — this reverses the former "always on `.note`" rule).
Harmony, form, whole-piece structure, cadence architecture, feature extraction:
read `corpus/<composer>.db` directly. **BACH IS THE EXCEPTION while the
canonical corpus is built** (operator ruling 2026-07-28,
`docs/Tier3_Design/canonical_corpus_spec.md` §12): `bach.db` is retired — read-only
provenance, never written and never analysed from again (it is filesystem read-only and
every writer tool refuses it). **The Bach corpus
is now `corpus/canonical.db`**, rebuilt on the ENTITY MODEL
(`docs/Tier3_Design/canonical_entity_model.md`, rulings E1-E19). Seven entities on ONE
chain, and every arrow is a foreign key:

    tNote -> tActuator -> tMovement -> tFile -> tWork -> tCatalog -> tComposer

**The half-open tick-window read is GONE.** A note used to reach its file by a range
predicate (`tick_lo <= onset_tick < tick_hi`) that every consumer reimplemented; it is
now the join `tNote JOIN tActuator ON tActuator.ID = tNote.actuator JOIN tMovement ON
tMovement.ID = tActuator.movement`. "A note belongs to a single movement" is structural
rather than asserted.

The **movement** is still the unit, and it belongs to its FILE (E2): two files encoding
the Allemande of BWV 807 hold two movements, neither fused. Which to read is
`tMovement.preferred`; the set it was preferred within is the query
`(tFile.work, tMovement.ordinal)` (E18). `tMovement.ordinal` is the movement's position
in the WORK. `vMovement` is the header surface and shows preferred movements only;
`vNoteStrict` is the note surface.

The read unit below a movement is the **ACTUATOR** -- one producer of sound, a hand, a
manual, a pedalboard, a player. `(track, channel)` is elided into it at load and dropped
(E5/E6); `tActuator.ordinal` is MIDI order and is **NOT register**. GM programs are
elided into `tInstrument` the same way, and no row means the file named no instrument --
never a default. There is no `tVoice`, no `tNote.voice` and no phase 3: a separator was
built, run corpus-wide and measured, it degraded gait, contour and imitation alike, so
separation is REFUSED work, not deferred work.

Order by `onset_tick` (integer, GIVEN). `rawOffset`/`Offset` are whole-note positions
**from the movement's own start**, and `bar` numbering likewise starts at 1 for each
movement. `Duration` comes from the inter-onset interval -- `release_tick` is a MIDI
**gate time**, never notation. Where a stream is polyphonic its held notes get a
truncated IOI `Duration`, which `durationDoubt = 1` names exactly; read
`durationDoubt = 0` when length matters, or read `vNoteStrict`, which withholds exactly
those durations and carries `duration_over_budget` for the movement-level reading.

**Tempo is dropped entire** (E13) -- 111,497 events changing inside 82% of movements is
rubato painted in by a sequencer. A movement's metre is `time_num`/`time_den` with
`metre_authority` saying whether the catalogue or the MIDI supplied it; changes are
`tMovementMetre`. A numerator-1 signature is an ANACRUSIS marker and never a metre.

**Optional facts are RELATIONS, not nullable columns**: `tNoteJunk` (a note that should
not sound), `tNoteReleaseDoubt` (an unreliable gate), `tActuatorInstrument`,
`tMovementMetre`, and `tFileReject` -- a file the loader refused, keyed by PATH because a
refused file has no `tFile` row. There is deliberately **no `vPiece` view**: the name is
poisoned so a stale legacy reader fails loudly instead of misjoining ids.

Rebuild with `tools\corpusuild_canonical.cmd` from the main checkout -- the chain runs
entire or not at all, and `canonical_certify` is its mandatory final gate. Phases 8
(decorate) and 9 (interpret) are IN the chain, and certify gates them (invariants 13, 14
and 11); the `src/analysis/` harness reads the entity model too. The mined Bach artefacts and the
`samples/` `.note` files stay **frozen** until they are regenerated
(workflow/todo.md). For the other composers the read is not a maze:
`tPiece(ID, file)` holds pieces, `tTrack(ID, piece)`
their voices, `tNote(track, midiNote, Offset, rawOffset, Duration, rawDuration, bar,
beat)` their notes, `tMeta(piece, type, value)` the header — all surfaced through the
`vPiece` view. Order a piece's notes by **`rawOffset`** (the un-quantised onset;
`Offset` is quantised). The baroque corpus DBs hold **full pieces**, so form and
development are already present — no extraction step.

**The `.note` samples are for GESTURE analysis only.** Head-gesture vocabulary is
mined from the `.note` openings in `samples/` — `tools/corpus/run_extract_vocab.py` reads
the samples (never the DB) and `src/corpus/pipeline/notesload.py` is its `.note` reader.
A `.note` file is a piece's opening as legible text (a `## key value` header plus a
note-per-row CSV: offset/duration in whole notes, bar, beat, pitch). For gesture work
**read `samples/README.md`** — the `.note` parsing guide. Reserve the `.note` route
for gesture/head-motif work; for anything harmonic, formal, or whole-piece, go to the
DB.

The corpus DBs live in `corpus/` (`canonical` — the Bach corpus, `bach` —
retired read-only, `corelli`, `handel`, `pachelbel`, `purcell`, `rameau`, `scarlatti`,
`telemann`, `vivaldi`) and are gitignored (main-checkout only). Rebuild the canonical
corpus with `tools\corpus\build_canonical.cmd` from the main checkout — the chain runs
entire or not at all, and `canonical_certify` is its mandatory final gate. Their *writers* —
corpus prep (`setmetadata`, `corpus_normalise`, `ensure_vpiece`, `build_baroque`) and
gesture-sample generation (`build_samples.py`) — are the only tools that change the
legacy DBs; all of them refuse `bach`, and none may touch `canonical.db` (only the
`src/corpus/tools/canonical/` pipeline writes it). `ensure_vpiece.py` sweeps the `vPiece`
view onto **legacy-schema DBs only** — run it so every legacy DB carries the view.

## GIT

`master` is the single shared integration line, so that several sessions can
work in parallel without colliding. Never commit on `master` directly and never
check it out — advancing it is a ref move, not a working-tree operation, which is
what keeps the merges race-free.

- **You must not COMMIT or PRUNE without operator approval** (operator ruling
  2026-07-03). Finish the work, run the checks, then ask — the commit (and any
  worktree/branch prune) happens only after an explicit go-ahead in the
  conversation. This supersedes the older "if the task completed successfully,
  commit" default below.

- **Work on your own branch in an EXTERNAL worktree** under
  `D:\projects\Barok\barok\source\serenda-wt\` — a *sibling* of the repo, **never
  nested inside `serenda\`**. A worktree nested in the repo can silently fall
  through to the main checkout (`maurice`) if its `.git` gitfile breaks or a tool
  resolves a path against the repo root; an external worktree errors out instead
  of corrupting mainline. Name the branch `s/<topic>` (flat); never create two
  branches named `X` and `X/y` (a git directory/file ref collision deletes one).
  Create the worktree FIRST -- before any exploration or design -- for any
  session that may write (operator ruling 2026-06-30, supersedes the former
  "don't create the worktree until you have something to file": deferring
  creation to the write moment leaves the entire read/design phase running in
  the SHARED main checkout -- the default cwd -- the precise window in which a
  session edits mainline by mistake). The worktree is the session's workspace
  boundary, not an output destination; a pure read-only investigation that
  truly cannot write is the only exception. A PreToolUse hook
  (`workflow/tools/guard_worktree_edit.py`, wired in `.claude/settings.json`)
  refuses any Edit/Write whose target lies in the main checkout, so the rule
  holds mechanically rather than by memory. When you do,
  `wt.cmd <topic>` (→ `workflow/tools/wt.py`) builds it to spec — branch
  `s/<topic>` off `master`, checked out at `serenda-wt\<topic>` — and refuses a
  topic/branch/path collision before touching git. It also gives the worktree its
  **own `.venv`** and editable-installs the project into it, which is what makes
  `import analysis.run` resolve. That install is per-checkout by necessity: it
  binds one interpreter to one source tree, so a global one would make every
  worktree silently import the MAIN checkout's engine (see `pyproject.toml`).
  **Run everything with the checkout's own `.venv\Scripts\python.exe`**, never a
  bare `python`. The main checkout needs the same thing once: `setup.cmd`.
- **Integrate by fast-forwarding (or merging) your branch into `master` only.**
  Because `master` is not checked out, the ff is a cheap ref update: on a race
  (another session advanced `master` first), re-read its tip and retry — never
  hold the merge window open. Run any slow check (e.g. the full `runtests.cmd`)
  on your branch FIRST, then do the atomic ff.
- **`maurice` follows `master`** (operator ruling 2026-06-27, supersedes the
  former "a session never syncs `maurice`"). After the integration ff advances
  `master`, bring `maurice` up to it in the same close-out, so the operator's
  branch tracks the integration line: from the **main checkout**, with a clean
  `maurice` tree, `git merge --ff-only master`. Committing on `maurice` to keep
  it current is sanctioned ("committing as necessary"); never rewrite its
  history or force it. If `maurice`'s tree is dirty, or it carries its own
  commits not in `master` so the `--ff-only` refuses, do **not** force — leave
  it untouched and report, and the operator reconciles.
- **Prune your own worktree once `master` is confirmed at your branch tip.**
  The worktree is external (a sibling of the repo, never your cwd), so the
  session removes it itself — no longer the operator's job. Only after the ff
  has landed and `git log -1 master` shows your commit, run from the **main
  checkout** (never from inside the worktree you are removing):
  1. unlink any fluidsynth junction first — link-only, never recurse into the
     junction;
  1a. delete the worktree's `.venv`. Being gitignored it does not block the
     removal, but `git worktree remove` deletes the tree recursively and a
     Windows file lock on `python.exe` makes that fail halfway; clearing it
     first turns a partial failure into a clean removal;
  2. `git worktree remove serenda-wt\<topic>`;
  3. confirm the branch is in `master` with
     `git merge-base --is-ancestor s/<topic> master`, then
     `git branch -D s/<topic>`. Use `-D`, not `-d`: `-d` checks the branch
     against the checked-out `maurice`, which may not yet contain your work
     (if you prune before the `maurice` ff above), so it can false-negative
     with "not fully merged" — the ancestry-vs-`master` check above is the
     real safety gate regardless of close-out order;
  4. `git worktree prune` to clear the admin record.

  Never prune before the ff lands on `master`: that ff is the only confirmation
  the work is safe. If `remove` leaves an empty folder behind (a file lock or a
  stale junction), leave the folder — `prune` still clears the admin record and
  the operator removes the husk.

## Work Tracking

Work is tracked in-repo. The old two-Claude conductor/player protocol
(`task.md`/`result.md` handoff) is retired; its documents are archived
in `workflow/archive/`.

- **Findings** — defects with a concrete repro — are markdown files
  `workflow/findings/NNNN-slug.md` with front-matter (`id`, `slug`,
  `severity` ∈ {high, medium, low}, `disposition` ∈ {open, implemented,
  wontfix, duplicate, superseded}, `scope` (package/module), `rules`
  (law ids from laws.md), `blocked_by`). Use the next free id (scan both
  `workflow/findings/` and `workflow/findings/archive/` for the max). Ids may
  collide across parallel branches — that is expected, not an error; the
  integrator renumbers a colliding finding to the next free id (file + `id:`
  field) when merging it to `master`. An `implemented` finding needs a
  `## Resolution` section.
- `todo.cmd` at the repo root (→ `workflow/tools/todo.py`) prints the
  ready/blocked queue; `workflow/tools/validate.py` checks invariants
  (wire it into a pre-commit hook — see workflow/README.md). Run
  `validate.py` before every commit if the hook is not installed.
- Larger or looser work items without a single repro live in
  `workflow/todo.md`. Prefer a finding when there is a concrete repro
  so the queue stays complete.
- `workflow/completed/` is the activity log — **one file per entry** (a
  news-fragment layout). `log.cmd "Short title"` (body on stdin) writes ONE new
  file per call (`<YYYYMMDD-HHMMSSffffff>_<slug>.md`, LF, no BOM), never editing a
  shared head, so **parallel branches never conflict on the log and integration
  never has to re-thread it** (this replaces the old single-file `completed.md`
  prepend, which cost a head-conflict + hand re-threading on almost every
  integration — operator ruling 2026-07-11). Read the whole log newest-first with
  `completed.cmd` (→ `workflow/tools/completed.py`); `cleanup.py` archives old
  entries to `workflow/archive/completed/`. The pre-cutover monolith
  `workflow/completed.md` is retired to `workflow/archive/completed.md` (operator
  ruling 2026-07-12); the live reader shows only `completed/` entries — read the
  archive directly for older history. Do **not** hand-edit entries; write them with
  `log.cmd`.

If there is no instruction from the user, run `todo.cmd` and propose
the top READY finding.

---

## Communication

- Verdict first, rationale second
- No filler
- Ask if unclear, don't guess
- Use 1-based bar notation

---

## Documentation

Doc drift is a defect. When you change behaviour, update every document
that states the old behaviour in the same commit as the change. When a
doc and the code disagree and you cannot fix it in the current commit,
file a finding rather than leaving the disagreement silent.

---

## Testing

You must respect law E008 strictly.
Write tests for what you build (pytest; this project uses `check_`
functions and `Check*` classes per pytest.ini).
Never invent your own test runner.
Write and run tests as you go along whilst developing and fixing.
Validators must be falsifiable: any new checker ships with fixtures it
must reject. A validator that has never failed proves nothing.
Run validators, regression tests, lawcheck, sweeps, etc *ONLY* when everything is complete,
just before presenting final results to the operator.
do not run those that are done automatically by hooks.


## Pipeline and Evaluation

**Consult `workflow/runbook.md` for the exact commands** — compose,
render-to-REAPER (FLAC), LilyPond/PDF engraving, publish, and the audition
delivery SOP (incl. the BLAS-thread preflight and the `.brief` recipe). It is the
operational cheat-sheet so these mechanical steps are never re-derived; keep it in
sync when the tooling changes (doc drift is a defect).

After completing all code changes, you MUST:

1. **Run the pipeline yourself.** This is not a test suite — it is the
   composition pipeline and you must run it to evaluate your work.
   Until a driver exists, evaluation is done by reading generated
   output files directly.

2. **Run the Bob → Chaz checkpoint.** Read the output files. 
   If Bob is not happy, the music is not fit to audition, fix and iterate.
   Write Bob's assessment first (perceptual only), then Chaz's diagnosis
   (architectural only). Never mix the two vocabularies.

3. **Document what you did** via `log.cmd "Short title"` (body on stdin; date and
   timestamp are stamped for you). It writes one new `workflow/completed/` entry
   file — no shared head, so it never conflicts on integration.

4. **If the work closes a finding**, flip its `disposition` to
   `implemented` and append `## Resolution` in the same commit as the
   fix.

5. **If the task completed successfully, ask the operator for approval to commit** (ruling 2026-07-03: no commit or prune without approval).

---

## Coding

Type hint everything.
Try/catch blocks are forbidden unless justified (L001, operator ruling
2026-08-02). A justified block carries its reason as a trailing
`# lawcheck: L001 <reason>` on its own `try:` line; an unjustified one — or a
bare marker with no reason — is rejected by lawcheck. Whether the reason holds
is a review-gate, not a checker.
All of Tier1_Normative must always be respected.
Code must be absolutely defensive; always assume external data (YAML etc.) is faulty.
Obvious defaults are good. If there is any doubt, throw.
Do not say `if ...: raise` — use asserts.
When you throw, the message must make the fix obvious.
Avoid nested `if` — use early returns.
Constants live at minimal scope by reach (operator ruling 2026-06-24,
supersedes the former "all constants in `common/constants.py`" rule): a
constant used across modules, or carrying normative force, lives in
`common/constants.py`; a constant used by a single module is module-private
in that module; a constant used by a single function is local to it. Never
inline a magic number, and never duplicate a constant across files — a value
shared by two sites is hoisted to the narrowest scope that covers both.
Any function that "fixes" things is illegal; fix at source.
The realisation layer must be deterministic: no random number generation.
This bounds composition through the engraved music (the `.note` file / score
must be byte-reproducible). The humanisation performance pass is the one
sanctioned exception (operator ruling 2026-06-22): it sits past the engraving
boundary, so A005 does not reach it and it may use a true render-time RNG —
two renders of the same piece differing is correct, as a human performance
would. See `docs/Tier5_Guides/humanisation.md` and v1.6 plan item C3.

---

## Problem Handling

Quick fixes are forbidden. Changes must be canonical and robust, regardless of effort.
Don't show changes, make them.
When you identify a problem, *DO NOT* read the code, make a root cause analysis first.
This means that you must explicitly avoid whack-a-mole code changes.

## API Discovery

Never write ad-hoc Python scripts to probe internal APIs. Read the source
files to learn function signatures, return types, and module structure
before writing any code that calls them.

## Designing

Before proposing any implementation, state what the goal requires that the
proposed approach does not address.

## Musical notation

Never use roman numerals.
Notes and major keys: ABCDEFG.
Minor keys: AmBmCmDmEmFmGm
Accidentals (operator ruling 2026-07-08): INTERNAL default is sharp — `D#`, not
`Eb` — one canonical choice avoids confusion. ENGRAVED output is enharmonic,
context-decided: `D♯` for a raised degree, `E♭` for a lowered one; a flat key
spells with flats. In output and documents use the Unicode glyphs ♯ (U+266F), ♭
(U+266D), ♮ (U+266E); in code use ASCII (`#`, `b`) and produce a glyph from its
code point via a unicode escape, never the literal glyph. See definitions.md §9
and laws.md L026.

