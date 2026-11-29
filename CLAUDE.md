# Sérenda Project Guide — Claude Code

Everything here is binding. Nothing is auto-loaded: **read a file below when the work
touches it**, not at startup.

| Read when | File |
|---|---|
| Always, before your first change | `workflow/way_of_working.md` — analysis-first, predict-before-run, one confirming compose, stop on surprise. **Governs everything below.** |
| Any rule question | `docs/Tier1_Normative/laws.md` — falsifiable checkers + named review-gates |
| Any terminology question | `docs/Tier1_Normative/vocabulary.md` — **wins every terminology disagreement; fix the other doc** |
| Deciding what causes what | `docs/Tier1_Normative/ontology.md` — the six causal layers, top-down |
| Anything genre-shaped | `docs/Tier1_Normative/axes.md` — **authoritative on the genre model** |
| Encoding / accepted values | `docs/Tier1_Normative/definitions.md` |
| BNF, YAML file grammars | `docs/Tier1_Normative/grammar.md` |
| Diagnosing architecture | `workflow/chaz.md` |
| Judging music | `workflow/bob.md` |
| The solo cello prelude | `docs/Tier3_Design/cello_prelude_passage.md` — the cello on the violin's `passage` engine (the weave, S4d and R10 rules island are deleted). **R10 still binds: study -> rules -> compose, and composing never reads a named Bach piece.** The superseded campaign (`cello_prelude.md`, `cello_prelude_rules_layer.md`, `cello_prelude_phrasing.md`) stays the measurement record; `cello_prelude.md` S8.11-S8.12 is the design of the walk both preludes run |
| Parsing `.note` | `corpus/samples/README.md` |
| Compose / render / engrave / publish | `workflow/runbook.md` — the command cheat-sheet |
| Worktrees, integration, prune | `workflow/git_sop.md` |
| Corpus schema in full | `docs/Tier3_Design/canonical_entity_model.md` |
| Subjects, the counterpoint solver, the DCP library | `docs/Tier3_Design/counterpoint_solver_legal_set.md` — the live authority (legality = the subject-hard set; preference is the objective; subjects are composed, then frozen) + the committed library under `data/counterpoint/subjects/_readme.md`. The Tier4 `subject_{generator,scorer,checker,library}` specs and `src/subject_generator/rules.md` are SUPERSEDED |
| **Removing the search code (resumed 2026-11-15)** | `docs/Tier3_Design/plan_execute.md` -- **the operator's ruling: plan, then execute; no search.** Planner (may optimise exactly) -> plausibility check -> executor (left to right, best of local options, never backtracks) -> checker once; a fault is a bug. Phase 1 (capriccio) landed; phase 2 (woven fugue) landed in part -- S7.3.2 step 1 done (**S7.3.3**), step 2 next |
| What to build, and who decides what | `docs/Tier3_Design/planner_authority.md` — **the live design.** Its `_measurements` companion holds every number; its `_rejected` companion holds what must not be re-proposed. `harmonic_grammar_campaign.md` is superseded for direction and kept as the measurement log |

If there is no instruction from the user, run `.venv\Scripts\python.exe workflow\tools\todo.py` and propose the top READY finding.

## Musical Analysis

Analyse the **corpus DB**, never the `.note` samples (ruling 2026-07-10). `.note` is for
**gesture/head-motif work only** — read `corpus/samples/README.md`. The corpus source
material lives under `corpus/`: `corpus/samples/<composer>/` are the per-piece openings,
`corpus/subjects/<composer>/` the extracted subject+bass — `corpus/samples/` and
`corpus/subjects/` sit beside the DBs, gitignored, main-checkout only; `corpus/sources/bach/` holds
the build's source of truth for BWV 1001–1012 (see its `_readme.md`); its MIDI is gitignored, local only.

**Bach = `corpus/canonical.db`.** `bach.db` is RETIRED: read-only provenance, never written,
never analysed. Full schema in `canonical_entity_model.md`; the load-bearing facts:

- One chain, every arrow a foreign key:
  `tNote -> tActuator -> tMovement -> tFile -> tWork -> tCatalog -> tComposer`.
  The half-open tick-window read is **GONE** — join, never `tick_lo <= onset_tick < tick_hi`.
- The **movement** is the unit and belongs to its FILE. Which to read is `tMovement.preferred`;
  `tMovement.ordinal` is position in the WORK. `vMovement` = header surface (preferred only),
  `vNoteStrict` = note surface. There is deliberately **no `vPiece`** — the name is poisoned so
  a stale legacy reader fails loudly.
- Below a movement is the **ACTUATOR** — one producer of sound. `tActuator.ordinal` is MIDI
  order, **NOT register**. No `tVoice`, no `tNote.voice`, no phase 3: separation was built,
  measured, and degraded gait/contour/imitation — it is REFUSED work, not deferred.
- Order by `onset_tick`. `Offset`/`bar` start at the **movement's** own start.
- `Duration` is the inter-onset interval; `release_tick` is a MIDI **gate time**, never
  notation. Held notes in a polyphonic stream get a truncated IOI — read `durationDoubt = 0`
  when length matters, or read `vNoteStrict`.
- **Tempo is dropped entire.** Metre is `time_num`/`time_den` + `metre_authority`; changes are
  `tMovementMetre`. A numerator-1 signature is an **anacrusis marker**, never a metre.
- Optional facts are RELATIONS, not nullable columns: `tNoteJunk`, `tNoteReleaseDoubt`,
  `tActuatorInstrument`, `tMovementMetre`, `tFileReject` (keyed by PATH — a refused file has no
  `tFile` row). No instrument row means the file named none — never a default.
- Corpus material is selected by **channel** count, never track count (tracks are kept for
  posterity only); the composable strict-2-voice slice is **channels 2-4** (851 movements). The
  read unit inside a movement is the `(track, channel)` stream — type-0 files separate parts by
  channel, type-1 by track.

**Scarlatti = `corpus/scarlatti.db`** (2026-10-08, `docs/Tier3_Design/dcml/dcml_programme.md` S7): the
CANONICAL schema, built by the same chain (`build_canonical.cmd`'s `--profile scarlatti`) from the
69 DCML expert-annotated sonatas (K 1-100 subset), catalogue `K`. Its Tier 2 is TRANSCRIBED from
the experts' labels (`method = 'dcml'`), not inferred. The 553 performance-MIDI sonatas of the
retired legacy DB are gone; their MIDI stays on E:.

**Legacy DBs** (`corelli`, `handel`, `pachelbel`, `purcell`, `rameau`, `telemann`, `vivaldi`):
`tPiece` / `tTrack` / `tNote` / `tMeta`, surfaced through `vPiece`. Order by
**`rawOffset`** (`Offset` is quantised). They hold full pieces — no extraction step.

All DBs live in `corpus/`, gitignored, **main checkout only** (a worktree may rehearse a build
into its own `corpus/`). Rebuild Bach with `tools\corpus\build_canonical.cmd` from the main
checkout — the chain runs entire or not at all and `canonical_certify` is its mandatory final
gate. `build_canonical` reads two roots, the played E: roster and the committed
`corpus/sources/bach/`, stored in `tFile.path` as `<repo>/corpus/sources/bach/<name>`. Only
`src/corpus/tools/canonical/` writes `canonical.db`; every other writer refuses `bach`.
`ensure_vpiece.py` is **legacy-schema only**. Mined Bach artefacts and `corpus/samples/` `.note`
files were regenerated from `canonical.db` (#0201, #0204, #0248); none reads `bach.db`.

## Git

Full recipes and reasons: `workflow/git_sop.md`.

- **Never commit or prune without operator approval** (ruling 2026-07-03). Finish, run the
  checks, then ask.
- **Never commit on `master`, never check it out.** It is the shared integration line.
- **Work in an EXTERNAL worktree** — `wt.cmd <topic>` builds it (branch `s/<topic>` off
  `master`, at `serenda-wt\<topic>`). Create it **FIRST**, before any exploration, for any
  session that may write. A PreToolUse hook refuses edits in the main checkout.
- **Run everything with the checkout's own `.venv\Scripts\python.exe`**, never a bare `python`.
- **Integrate by ff into `master` only**; slow checks on your branch first. On a race, re-read
  its tip and retry.
- **`maurice` is auto-published to `master`** (`git_sop.md` § *maurice is auto-published*). A
  `post-commit` hook promotes every `maurice` commit onto `master` as a compare-and-swap ref move
  (`master` stays unchecked-out), auto-reconciling by `rebase --autostash` on a race; a true
  content conflict is left in progress for the operator (resolve, `git rebase --continue`,
  then `ship` — a clean-tree `ship` promotes; **`sync.cmd` is RETIRED**). Install once with
  `python workflow/tools/install_git_hooks.py`. A session brings `maurice` up to `master` with
  `git rebase --autostash master` from the main checkout (not `merge --ff-only`); on a conflict,
  leave it and report. The operator's one-word commit is `ship` (`ship.cmd` → `git_ship.py`):
  stages EVERY non-ignored change including NEW files (`git add --all`, ruling 2026-09-21),
  commits, hook promotes — refuses off `maurice`. **`.gitignore` is now the only gate on what
  stays out of git**; `ship` names every path it newly tracks before committing. **On a CLEAN
  tree `ship` promotes instead of committing** — that fold is what retired `sync.cmd`.
- **Prune your own worktree only after the ff lands** and `git log -1 master` shows your commit.

## Work Tracking

Format and invariants: `workflow/README.md`.

**When you find an issue** (rulings 2026-08-03 and **2026-09-21**, full procedure in
`workflow/way_of_working.md` § *When you find an issue*). The default is **FIX, NOT FILE**:
*"fix things before creating findings. a finding is justified only if it involves design work
that absolutely requires its own session. always ask before creating a finding."* A defect you
can repair correctly, now, inside the change in flight is repaired. One you cannot reach gets a
**summary analysis** and goes on the session's **outstanding list**, to be resolved at the
**next clean state before resuming**; the list must be empty at the commit gate. And a finding
whose premise a later measurement refutes is CLOSED (`superseded` / `wontfix`, with a
`## Resolution`), never re-framed in place and left open.

**⚠ NEVER create a finding without asking the operator first** — say what you would file and
why it can be neither fixed nor carried, and wait. The queue went 9 → 68 open in eight days
without one down day, at 2.25 filed per closure, which is what this rule ends.

- **Findings** = design work whose answer is not yet known and which **absolutely requires its
  own session** — never merely "out of scope" (that is the outstanding list), never merely "has
  a repro" (that is a reason to fix it), never merely "needs the ear" (that is `assignee:
  operator`, or a log line). **Ask first, always.** —
  `workflow/findings/NNNN-slug.md` with front-matter (`id`, `slug`, `severity`, `disposition`,
  `scope`, `rules`, `blocked_by`). Use the next free id (scan `workflow/findings/` **and**
  `.../archive/`). Cross-branch id collisions are expected; the integrator renumbers. An
  `implemented` finding needs a `## Resolution`.
- `todo.cmd` prints the queue in three sections: READY (session work), **AWAITING OPERATOR**
  (`assignee: operator` — his ruling or his ear, not session work) and BLOCKED. Run
  `workflow/tools/validate.py` before every commit; it refuses a CLOSED finding left in
  `findings/` and names `cleanup.py` as the fix.
- Loose items without a repro go in `workflow/todo.md`.
- Log an entry (body on stdin) — one file per entry, never hand-edited. From a tool shell run the
  `.py` directly, **not** the bare `.cmd` (Environment/Shell):
  `.venv\Scripts\python.exe workflow\tools\log.py "Short title"`. Read the log with
  `workflow\tools\completed.py`.

## Environment / Shell

The operator runs **Windows**. His interactive shell is **PowerShell** (`.cmd` wrappers run
under `cmd.exe`). **`rm` does not exist** as a command he can run — never hand him `rm`,
`rm -rf`, or any POSIX-only command in copy-paste / Run-button text. Use Windows-native forms:
`Remove-Item -Recurse -Force <path>` (PowerShell) or `rmdir /s /q <path>` (cmd). Write
user-facing paths with `\`, not `/`. (The Bash *tool* still uses POSIX syntax internally; this
rule governs commands handed to the operator to run.)

**Never invoke a bare `.cmd` wrapper from a tool shell** (`log.cmd`, `todo.cmd`, `completed.cmd`,
`wt.cmd`, `analyse.cmd`, …). A bare `log.cmd` is **not found**: the PowerShell tool does not search
the current directory (`log.cmd` → *"not recognized"*), and `cmd //c log.cmd` from the Bash tool
depends on the cwd — this is the recurring *"log.cmd wasn't found from cmd's context"* failure. Each
wrapper is one line — `python "%~dp0workflow\tools\<name>.py" %*` — so **run that `.py` directly with
the checkout's own venv python**; every tool anchors its own paths, so it is cwd- and shell-agnostic.
Logging, for instance (body on stdin):

```
.venv\Scripts\python.exe workflow\tools\log.py "Short title"
```

(A path with a separator needs no `.\` prefix; the Bash *tool* writes it `.venv/Scripts/python.exe
workflow/tools/log.py`.) The `.cmd` wrappers stay the **operator's** interactive convenience — when
handing HIM one to run in PowerShell, prefix it `.\` (`.\log.cmd "…"`, `.\todo.cmd`).

**NEVER `rm -rf` A PATH BUILT FROM A BARE VARIABLE** (operator 2026-10-02, after an unattended lane stalled on
it). Claude Code's built-in check prompts for `rm -rf $O/*/out_*` **even under bypass permissions** (an empty `$O`
would make it `rm -rf /*/out_*`), and the prompt halts an unattended session until he answers. Write
`rm -rf "${O:?}"/*/out_*` (aborts if unset or empty) or a literal path. The same applies to **EVERY `rm`** -- a plain
`rm -f $D/*.rpp` prompts too (2026-10-05, it stopped a render) -- and to `find ... -delete` and the PowerShell
`Remove-Item` on a variable. Every deletion through a variable is written `"${D:?}"/...`, no exception.

**NEVER USE A HEREDOC FROM A TOOL SHELL** (operator 2026-09-30: *"heredoc fails regularly, stop using it"*).
Write the script to a file with the Write tool (the session scratchpad) and run the file. The failure modes
below are why; a quoted `<<'PY'` also died on a bash parse error the same day.

**A BACKSLASH IN A BASH HEREDOC IS EATEN, even a quoted one.** `python - <<'PY'` on this machine's
Git Bash does NOT pass `\\n` through: a Python source line written `"...\\n"` arrives as a real
newline and the file you write is then a syntax error — silently, because the patch script itself
still runs. So never put a backslash in a heredoc body. Build one with `chr(92)`, or write the
patch script to a file first and run that. The same applies to `\t`, `\Scripts` and any Windows
path inside a heredoc.

## Communication

- Verdict first, rationale second
- No filler
- Ask if unclear, don't guess
- Use 1-based bar notation

## Documentation

Doc drift is a defect. Change behaviour → update every document stating the old behaviour **in
the same commit**. If you cannot, put it on the outstanding list and clear it at the next clean
state (Work Tracking above) — never leave the disagreement silent.

**`output\` is scratch** — gitignored, regenerable, never committed (ruling 2026-10-07). A design,
a stage record or a measurement a design cites lives under `docs\` (a topic's working set under
`docs\Tier3_Design\<topic>\`), never under `output\` — not even with `git add -f`;
`workflow/tools/validate.py` refuses any tracked path there.

When writing or modifying documentation, follow the rules in `docs/prose_style.txt`.

## Testing

- Respect **E008** strictly (no comparison with past output; no golden files).
- **A recompose is at most FOUR pieces, two major and two minor (E012)** -- the confirming compose, a batch after a
  fix, a Bob spot-check set alike.
- **Write** tests as you build; **run** them only at the gate — before an audition or a commit
  (E009). Never mid-flight, never the full suite.
- pytest, `check_` functions and `Check*` classes per `pytest.ini`. Never invent a test runner.
- Validators must be falsifiable: every new checker ships with fixtures it **must reject**.
- Don't run what a hook already runs.
- A green **lawcheck** run does not prove a new or edited module obeys M006/M008. `gitdate`
  grandfathers by git add-date, the same from a shell as inside the pre-commit hook (#0369: git's
  exported repository variables are cleared); a module absent from HEAD is NEW (#0279), but
  genuinely unknown provenance (no resolvable HEAD, a dateless shallow clone) fails OPEN. `--new-only`
  reports an already-over-cap module only when it grows, and the hook lints the working tree, not
  the index. Measure a new or edited module's statement count directly before trusting the gate.

## Pipeline and Evaluation

Commands: `workflow/runbook.md`. After completing code changes you MUST:

1. **Run the pipeline yourself** — it is not a test suite; evaluate by reading the generated
   output files.
2. **Gate on the checker first (E010).** A piece the checker reports **any error** on is not fit
   for audition — drive `error_count` to zero before anything else. Only an error-clean surface
   proceeds. (The generator still renders a faulty surface for *diagnosis* per D015/L030; rendering
   it is not auditioning it.)
3. **A fix that IMPROVES under 2% of notes is not worth the bother (E011).** Screen it first and
   cheaply: compose the same seeds before and after in the same checkout (the patch recipe in
   `git_sop.md`; never `git stash` in a worktree) and diff the `.note` files. **Under 2% MOVED,
   revert** — nothing unmoved can have improved — *"we're writing music not splitting statistical
   hairs"* (2026-09-22). At or above, the screen has proved nothing and the ear still decides.
   Every gate can be green while three pieces in six are bit-identical. **The bar does not apply
   to a fault a LISTENER named** (2026-09-22) -- the test is provenance, not size: a measured gap
   nobody heard needs 2%, a fault Bob or the operator named needs none.
4. **Run the Bob → Chaz checkpoint** on the error-clean piece. Bob SPOT-CHECKS a few pieces chosen
   for risk, never blanket coverage (2026-10-01; `way_of_working.md` § *Process weight*, which also
   sets one critique round and a written prediction as the defaults). Bob first (perceptual only), then
   Chaz (architectural only). Never mix the two vocabularies. If Bob names a BLOCKER it is not fit
   to audition — fix its cause and iterate. **BOB IS THE GATE** (operator ruling 2026-09-21: *"for everything
   that needs my ear, i delegate to bob"*): his pass RELEASES the change and his refusal ENDS it.
   **Bob GRADES every fault** (operator ruling 2026-10-07, `workflow/bob.md`): **BLOCKER** (a listener
   hears a mistake: a wrong note, an unresolved clash, a part vanishing, something unplayable),
   **FLAW** (a composer would tidy it, a listener accepts it) or **TASTE** (the operator's). Only a
   BLOCKER refuses. A FLAW is logged and fixed only as a CAUSE recurring across a few seeds; TASTE goes
   to the operator. A piece with zero checker errors and no BLOCKER is delivered to
   `d:\downloads\serenda\` for his ear.
   Do not wait on the operator, and do not park a finding on him for a verification listen.
   **Bach precedent overrides Bob** (2026-09-30: *"if bach does it and that's the only problem,
   override bob. bob is not infallible"*): a refusal whose only faults Bach writes, shown from the
   corpus, does not end the change (`workflow/way_of_working.md` item 4). It is **universal**
   (2026-10-02): it applies wherever Bob is consulted, fault by fault. **After one failed attempt
   against a structural wall, abandon it**: record it and move on, without asking the operator
   (way_of_working.md, Hard stops).
   **Except where Bob cannot take the measurement** — he reads NOTES, so timbre, mix balance and
   felt tempo are outside him. Build those to the measurement, deliver the render to
   `d:\downloads\serenda\` anyway, and carry on; he vetoes asynchronously.
5. **Log it** — `.venv\Scripts\python.exe workflow\tools\log.py "Short title"` (body on stdin), never
   the bare `log.cmd` from a tool shell (Environment/Shell).
6. **If it closes a finding**, flip `disposition` to `implemented` and append `## Resolution`
   in the same commit.
7. **Ask the operator for approval to commit** — the 2026-07-03 ruling, unchanged. Delegating the
   EAR to Bob did not delegate the COMMIT: a clean Bob read releases the music, not the tree.

## Audition gate (operator ruling 2026-11-21)

The operator judges new auditions by ear. Skip automated tests, Bob, and separate
musical verification for audition work. This supersedes the earlier audition gates.

## Coding

- Type hint everything. All of Tier1_Normative always applies.
- **Try/catch forbidden unless justified** (L001). A justified block carries
  `# lawcheck: L001 <reason>` on its own `try:` line; bare or unjustified is rejected.
- Be absolutely defensive — assume external data (YAML etc.) is faulty. Obvious defaults are
  good; on any doubt, **throw**, and make the message make the fix obvious.
- Use asserts, never `if ...: raise`. Early returns, never nested `if`.
- **No hard-coded musical material** (operator ruling 2026-11-21, all genres).
  Author musical rules and choices in YAML. Generate or derive the notes, rhythms,
  and voicings from those rules and the composition inputs. Python implements the
  reusable operations that apply those rules.
- **Constants at minimal scope by reach**: cross-module or normative → `common/constants.py`;
  single module → module-private; single function → local. Never inline a magic number, never
  duplicate a constant across files.
- Any function that "fixes" things is illegal — fix at source.
- **Path-component validation must reject `/` and `\` (and `.`/`..`) explicitly** — never test
  `os.sep` alone. On Windows `os.sep` is the backslash only, so an `os.sep`-only guard lets a
  forward-slashed `../` traversal escape.
- Realisation is deterministic: no RNG through the engraved music. The humanisation pass is the
  one sanctioned exception (ruling 2026-06-22) — see `docs/Tier5_Guides/humanisation.md`.

## Problem Handling

Quick fixes are forbidden — changes must be canonical and robust regardless of effort. When you
identify a problem, do **not** read the code first: do a root-cause analysis. No whack-a-mole.
Don't show changes, make them.

**Out of the rut** (operator rulings 2026-10-07, after a week of compose → one fault → one fix → a new fault;
`workflow/way_of_working.md` § *Out of the rut*, the survey `workflow/survey_2026-10-07_constraints.md`):
- **Generators are hard only on checker ERRORS and playability.** Every kind the checker classes a WARNING
  (`PIECE_WARNING_KINDS`: the parallels, crossing, unison, fusion, collision, cross relation, ...) is a COST in a
  generator's search, never a veto, filter or assert. A rule added for a fault a listener named is a cost too, unless
  it is an ERROR kind, playability, or an explicit operator ruling. Veto-or-cost is read from the checker's own
  severity, never from a per-module list.
- **A search never completes GREEDILY past a budget** (operator 2026-10-08: *"greedy is a fallback, which is illegal
  ... remove greedy completion"*). A dead end is root-caused and fixed where it arises -- a cut that drops a hard-legal
  choice, a rule that refuses legal music (toccata_implement.md S4f.2: 20,000 choices and 11 minutes for a dead end two
  such cuts made). A search may return the best COMPLETE result it found, its costs traced, never one with a checker
  ERROR. *"Fallbacks are illegal"* (2026-10-05) governs a substitute construction too (the march backstop).
- **Fix causes, not instances.** A change is judged by composing a FEW seeds at once and grouping their faults by
  cause: one fix per cause that recurs across seeds, or per BLOCKER. A FLAW on one seed is logged and left.

## Discovery

Never write ad-hoc scripts to probe internal APIs. Read the source for signatures, return types
and module structure before calling anything.
Most folders contain a _readme.md - use them when searching.

## Designing

Before proposing an implementation, state what the goal requires that the proposed approach does
not address.

## Musical Notation

- Roman numerals are permitted (ruling 2026-08-07, retiring "never use roman numerals"). They are a
  first-class encoding: `definitions.md` § *Roman Numerals* defines them, `grammar.md` gives them
  grammar tokens, and `HarmonicSlot.numeral` carries one per slot.
- Major keys `ABCDEFG`; minor keys `AmBmCmDmEmFmGm`.
- Accidentals (ruling 2026-07-08): **internal** default is sharp (`D#`, never `Eb`). **Engraved**
  output is enharmonic and context-decided (`D♯` raised, `E♭` lowered; flat keys spell flat).
  Documents and output use ♯ ♭ ♮; **code stays ASCII** and builds the glyph from its code point
  via a unicode escape — never the literal glyph in source. See `definitions.md` §9, L026.
