# Continue the CODE findings drain

> **2026-09-23: THE QUEUE IS EMPTY -- 0 ready / 0 awaiting / 0 blocked / 490 closed** (the unattended
> /goal drain of 2026-09-22/23, under the operator's delegation). Everything below is the record of how it
> got there; nothing in it is live work. What was not finished was CLOSED INTO an owner, and each closing
> Resolution names its home and re-entry condition: fingerprints W8 §5/§6/§1.2 and `weaver_algorithm.md`
> §2.4/§2.5b (#0411), `register_authority.md` §6.x (#0414), W6 §3 and the W7 re-sweep (#0496), a jointly
> seated prelude second voice (#0508, #0415). **2026-09-28: every `archive/*` tag named in this file was
> DELETED** (operator: parked work is addressed or deleted, never archived); the shas below are history.
> Section 6's carried items (the M008 notes, the ornament value, the cello stamp-split, the pool size) are
> not findings and still stand.

Written 2026-09-21 by the unattended drain session, paused for context, not for trouble.
Continued and extended through the night of 2026-09-21/22 by the session that picked it up.

**Queue at this writing: 8 ready / 0 awaiting operator / 0 blocked / 482 closed** (the
2026-09-22 daytime drain: #0417, #0507 and #0515 closed, the L010 `v` half built), against
7 / 4 / 0 / 479 the night before, 19 / 0 / 4 / 466 when this document was handed over, and
54 ready / 423 closed the morning before that. **Do not trust these numbers** -- derive them
(section 3).

### THE STOPPING CONDITION IS GONE -- ALL FIVE DECISIONS WERE TAKEN 2026-09-22

This document's stopping condition was that all seven READY findings were blocked on something a
session could not supply. **The operator was walked through the five decisions one at a time and
answered every one.** The queue went **3 ready / 8 awaiting operator -> 11 ready / 0 awaiting**.
Nothing is parked on him. Each ruling is written into its own finding; they are summarised here
only so a session knows what changed.

1. **#0404 + #0415 -- SCREEN AT THE DRAW. BUILT AND REFUTED THE SAME DAY -- this is no longer a
   direction.** The ruling was: a drawn `GestureCell` is screened against the chord it will be spun
   over and is **never bent**; one that does not fit is rejected and another drawn; in
   `composition_model/device_schedule_cells`, never `realizer.spun_*`; if no cell passes, THROW
   (L021). Re-fitting stays refused (the 2026-07-13 stutter), as do scrambling and moving the seat.
   **It was then built in THREE wirings and every one was refuted**, and the commits are on master's
   own history rather than on a branch, each undone by the next commit -- `237245a7a` (the
   chord-statement screen, reverted by `0ff61f249`) and `cb8516a60` (the anchor-rotation lever,
   reverted by `d4898ef2c`). So `git show <sha>` is the recovery path; there is no branch to check
   out and no reflog to lose. **And it never reached #0415 at all**: the cell it screens is drawn
   once per PIECE, so no screen on the draw can make bar 5 differ from bar 1, which is #0415's
   entire subject. Read #0404's and #0415's own 2026-09-22 sections before proposing anything here.

   **A FOURTH mechanism died the same day, and #0404's owed measurement is now TAKEN** (its
   `## Progress 2026-09-22 (the owed measurement)` section; instrument
   `tools/research/probe_lower_chordtone.py`, which imports no build). Bach's two-voice preludes say his
   LOWER voice is the BETTER of the two on every rate, and ours is the worse -- but only AT THE
   CHORD'S ONSET (peer 0.749 against our own figure 0.886), never POOLED, where the peer sits
   0.038 below the figure while Bach's lower sits 0.017-0.032 above his upper. **So the obvious
   fix -- a chord-membership term in `_ranked_peer_positions`' non-pinned keys -- is refuted by
   the measurement**, and the whole-surface 0.2 gap under Bach belongs to #0513/#0415, not here.
   The at-onset half localises to one branch with no chord term at all (a BASS-LED span's
   whole-bar downbeat, which `root_pin` cannot reach: 23/48 = 0.479 against 102/119 = 0.857 where
   it can). Routing that onset through the existing `change_rank` was built, moved it to 0.854,
   left every gate identical -- and blind Bob REFUSED it on the register it buys the chord tone
   with, because `chord` outranks `tier` and `in_window` in that key. REVERTED; nothing of it is
   on this branch.

2. **#0508 -- THE SPLIT IS BLESSED.** Half two stays on master; `archive/f0507-metre` stays held and DO
   NOT MERGE. The blessing is of how the work landed, NOT of its commit's claim: the finding stays
   OPEN, the CONTOUR axis is closed (three refutations of one kind, and by construction), and the
   live axis is the **rhythm**. First question, no ruling needed: does Bach's second figure in a
   prelude differ from his first in rhythm, in note count, or only in contour?

3. **#0491 -- S4e's REFERENCE POPULATION IS WRONG.** Re-derive its chord-statement band under the
   no-adjacency constraint the generator now obeys; the repeat-run law stands. This is a
   re-measurement, not a widening -- Bach writes a stopped three-run 0 of 2283 onsets, which is
   categorical. Derive it ONCE and keep whatever it yields; **do not tune it until `[1007-C]`
   passes**, and edit no test. *(Done: `df2703ed4` re-derived it and `[1007-C]` still failed; on
   2026-09-23 `s/f0491-chord` turned both `[1007-C]` reds green in the generator by reading the
   per-window scalars over the same population -- #0491's own section says what and why.)*

4. **#0411 -- L010 IS AMENDED.** A minor key area's dominant carries its leading tone whether or
   not it resolves down a fifth; the "stays natural" clause is struck from `laws.md` and
   `harmonic_grid.md`. It is a **CONSTANT, not a draw** (the constant beat every conditional,
   95/126 against 93/126) -- so `draw_quality` is not needed and `HULL_MIN_POPULATION` no longer
   blocks it. Still outside: the deceptive V -> VI at 58%, below the base rate.

5. **The register root (#0414/#0417/#0435/#0515) -- RE-VOICE THE FIGURE'S ANCHOR.** Stop
   hard-anchoring the figure to the chord ROOT; anchor on root/third/fifth (S4.3's bass-function
   line, S6). **S13.7 and S13.14 are NOT reversed** -- the figure keeps its ear-tuned register and
   the DP is still not given the figure thread. Settle the scope first, with a measurement: if it
   cannot be done without giving the DP the figure, STOP and come back to him. Section 3b carries
   the re-measurement this answers.

   **BUILT for the spun figure 2026-09-23 and REVERTED (#0415, build `1714fc477`).** The scope held
   (no DP change) and the register lever worked -- upper-figure bar-opening move 5.00 -> 3.00 as
   predicted -- but the moving peer's pinned root ranks under imperfect consonance, so under a
   figure opening on the fifth it left the root in 88 of 88 bars (lowest voice on the root 0.839 ->
   0.567). What it needs next is a second-voice decision, not a figure one: read #0415's 2026-09-23
   section before re-taking it.

   **The COMBINED attempt (anchor + the peer's pinned root outranking every consonance) was built
   the same day and REVERTED too (`dd6571e7f`).** The root rule works -- 70 of 71 perfect-fifth
   bars -- but the guard read 0.797 against 0.82: the anchor opened 17 DIMINISHED chords on their
   tritone fifth, where the root is a dissonance and rightly loses. The next attempt is that build
   plus one condition (a fifth opening only where the fifth is perfect) and a re-derived foil in
   `half_bar_clock_test`. #0415's second 2026-09-23 section has the numbers.

   **That FINAL attempt was built too (`ef404b4a4`) and is REVERTED: every number as predicted
   (guard 0.836, opening median 3.00, pairs 74 -> 59, 0 errors) and blind Bob refused 3/3.** Its
   own fault in his reading is parallel fifths across the barline under a fifth opening; the rest
   are replays it did not remove and cell/peer clashes present at the base. No further attempt was
   authorised; #0415's disposition is the coordinator's to set from its third 2026-09-23 section.

**A SIXTH decision was taken later the same day, and it is not in the list above.** **#0496's
axis 1 -- the invention's one-combination LEDGER -- was RULED: "re-open, allow the devices."** The
2026-08-16 ruling (*"inventions are not stretto pieces; stretto is fugal"*) is REVERSED. Exchange
and mirror stretto are permitted in the invention; the evidence is the corpus
(`entry_spacing.yaml`: 23 entry piles across 13 of the 15 inventions, 13 at the exposition), and
the cost he named and accepted is one further combination per piece plus a MORE owed six-frame
re-sweep. Built as a declaration, not code: `data/genres/invention.yaml` now carries the
device-schedule block. Axes 2 and 3 are untouched and #0496 stays OPEN. Full record in its
`## Progress 2026-09-22 (axis 1 -- the ruling)` section.

**The remaining blocks, which are NOT decisions:** #0507's route 3 was redirected by the Bob read
it owed -- his central fault is the top line's absent contour, which belongs with the trajectory
family, not the cell pool.

~~#0496's axis 3 is still blocked by W6's diatonic matcher (our side of the rate is measurable,
Bach's is not)~~ **-- FALSE, and MEASURED 2026-09-22.** Axis 3 asks a TEXTURE question, not a
quotation one, so the semitone-exact caveat on `episode_material.yaml` never reached it and no
diatonic matcher was ever needed. Bach's side is now measured with the committed figure-family
classifier (`tools/research/probe_episode_texture.py`): **27-33 of 161 invention episode bars (16.8-20.5 %)**
split broken-chord against a line, against **21 of 23 (91.3 %)** in `invention C/1000`. Full
method, the duetti, and the draw/pool/filter answer are in #0496's `## Progress 2026-09-22 (axis 3
measured)`.

### THREE BRANCHES ARE HELD -- and two of the three findings are now CLOSED (2026-09-22)

    archive/f0417-close     470a50697   two-sided close seat: BUILT, gated, EAR-REFUSED on its bass
                                  #0417 is CLOSED superseded. Its instrument was rescued to master
                                  (tools/research/probe_close_band.py) BEFORE the closure, because it imports
                                  nothing from the build -- so the branch now holds only the refused
                                  build itself, and the sha is recorded in the Resolution.
    archive/f0435-residue   2c3f6b2d2   entry seat fitted to the sounding line: EAR-REFUSED on its own bar 29
                                  #0435 is CLOSED wontfix. Same shape: the census instrument is on
                                  master as tools/research/probe_lower_led_seam.py, the branch holds the
                                  refused build.
    archive/f0507-metre     a2a4179b9   #0508 half one: DO NOT MERGE, marked so by its author.
                                  #0508 is still OPEN; this one is genuinely live.

None is stuck; each is a decision. `s/cello-wire`, `s/cello-walk-hold` and `s/recorder-trio-atb`
are other sessions' and are not yours.

**THE PATTERN WORTH COPYING, twice today:** before closing a finding whose build was ear-refused,
check whether its PROBE imports that build. `probe_close_band.py` did not -- only corpus readers,
all on master -- so it was carried across as a file and its measurement is re-derivable in one
command instead of dying with the branch. `probe_ours_close_floor.py` DOES import the build and
cannot be rescued that way. The check is one grep and it is the difference between a durable corpus
fact and a number in an archived document.

Branches survive as refs. What follows is the part that does not.

---

## 1. READ FIRST — the ways the gates read FALSELY GREEN

Every one of these was hit in a real session. Any one lets you ship a regression believing you
gated it. The list has grown twice since it was written; treat it as open, not closed.

1. **`lawcheck_run.py` with NO file arguments lints nothing and exits 0.**
2. **A directory argument (`src/`) is filtered out too** — anything not ending `.py` is dropped, so
   the natural invocation also lints nothing and exits 0 with no diagnostic.
3. **`--new-only` baselines against HEAD**, so once your own commit carries a breach it hides it.
4. **A nonexistent path crashes it with a traceback** — and grepping the output for "violation"
   reads that crash as clean. **Check the exit code, never the text.**
5. **M008/M006 fail OPEN outside a git repo** (`gitdate.is_new` gets no add-date, returns False,
   checker returns `[]`). So proving a violation pre-existing in an extracted scratch directory
   CANNOT SEE M008 — use a throwaway **git worktree** at master.

**The gate that works**, from inside the worktree, before every ff:

    .venv\Scripts\python.exe workflow\tools\lawcheck\lawcheck_run.py $(git diff --name-only master...HEAD | grep "\.py$")

Plain, explicit paths, exit code checked. Note `git diff --name-only | grep` **exits 1 when a branch
touches no Python**, which breaks an `&&` chain and looks exactly like a lawcheck failure — check
which command failed.

That grep caveat is a SIXTH defect in its own right, not a footnote: the recommended command is
routinely handed out without it, and a branch that touches only YAML or docs will look like a
failed gate to anyone chaining on `&&`.

**A sixth, separate hole: `git rebase` runs no `pre-commit` hook, and `git update-ref` runs none at
all.** Integration here is a rebase then an `update-ref`, so **every replayed commit is unhooked**.
12 of 26 commits in one range landed at a sha the hook never saw, and one carrying a live M008
breach reached master that way. The pre-ff lawcheck above is the only cover.

**Measure a module's statement count DIRECTLY** against the M008 cap of 80 when you add to one. A
green lawcheck does not prove it.

**ABOUT HALF THE QUEUE IS MIS-STATED, AND THAT IS A MEASUREMENT.** Of fourteen findings closed
in one night's drain, **six (43%) closed because the finding's PREMISE or SCOPE was wrong, not
because a defect was repaired** -- three `superseded` (#0416, #0479, #0492) and three `wontfix`
(#0389, #0398, #0403), against eight `implemented`. Counts verified from the archived
front-matter, not from memory.

That UNDERCOUNTS it, because it counts only closures. #0411, #0414, #0496, #0508 and #0515 each
had their framing refuted the same night and stayed OPEN -- the refutation exposed real work
underneath rather than nothing.

They rhyme, and the shape is worth knowing before you work one:

- **#0414** -- its own probe reads rep 0 only, so the finding never measured the half where four
  of Bob's five named faults live.
- **#0492** -- six red tests gating a path with exactly one caller in the repository; no composed
  note affected.
- **#0416** -- no live defect existed at all; the mechanism needs a gait body no live genre has.
- **#0496** -- backwards: the ONE-bar subject is the barren one, not the 2-bar frames it blames.
- **#0508** -- the contour AXIS is refuted, not the threshold, and by construction.
- **#0515** -- the ruled cure refuted for the window half; the root is one layer out.

**The common cause: each was written from a single observed symptom without first measuring the
population it belongs to.** So the same measurement gets paid for twice -- once by whoever filed,
as a guess, and once by whoever works it, properly. The operator's own rule already names the cure
(*"a corpus measurement can kill the obvious fix, and that is the win, not a setback"*), but it is
being applied when a finding is WORKED rather than when it is WRITTEN.

Recorded as an observation with its numbers, NOT as a proposal: whether a finding should owe a
population measurement before it earns an id is the operator's call and nobody else's. **The
practical consequence for you is immediate, though -- before working any finding, measure the
population its symptom belongs to FIRST.** Six of fourteen would have ended at that step.

**THE COUNT IS NOT THE CAUSE.** Same family, twice tonight, both times by a careful reader.

A session measured every live branch's `behind`/`ahead` and concluded five commits of work were
stuck behind a flood of documentation commits. Two of the five were not stuck: **one was
ear-refused on the change's own bar and one was marked DO NOT MERGE by its author.** In those two
numbers a branch nobody will ever merge looks exactly like a branch that cannot rebase. Earlier the
same evening, five importers of a module were read as five live routes into it when four were
inside an island nothing reachable imports.

**Before you report a number as a problem, check WHY each row has the value it has.** A metric tells
you where to look; it never tells you what you are looking at. The corollary matters here because
this queue is worked by metrics: `ahead`/`behind`, plunge counts, error counts, pitch-class counts.
Every one of them is a place to look.

**AND SOMETIMES THE EVIDENCE CANNOT EXIST WITHOUT THE CHANGE.** A real trap, hit on #0417: the
build was ear-refused, so the obvious move was to land its measurement and revert its behaviour.
They do not separate. `tools/research/probe_ours_close_floor.py` -- the instrument that produced the
comparison -- imports `cadence.body_register` and `final_seat.body_register_window`, and both exist
only in the build. **So the evidence for the change cannot be produced without the change**, and
there is no way to measure it against master without writing a second instrument that does not
share its code.

When that happens: land the finding record carrying the measurement in PROSE, and **name the
unmerged branch's tip sha in that commit** (`git branch -D` takes the reflog with it, so a sha in a
commit message is the only durable record). Do not spend an hour attempting the split, as I did --
check first whether the probe imports the build.

**A GREP FOR A LOG IS NOT A MEASUREMENT OF A DECISION.** Same family as the gates above:
something that looks like evidence and is not.

I measured how often a delayed entry is denied its overhang by grepping the log line the code
emitted when it denied one, got **0 in 5 pieces**, and wrote "the residue is rare" into a finding.
Re-measured against the thing the decision actually produces -- the L2a entry attest, which fires
exactly when an overhang is denied -- it is **7 denials across 8 pieces**. The conclusion reversed
completely.

Two failure modes in one, and they compound:

- **The log was not the decision.** It fired on one path through a rule that had more than one
  path. Measure the OUTCOME the decision produces, not the narration the code happens to print
  beside it.
- **The rule got BROADER underneath the number.** The figure was taken before `84b38847` moved
  the decision into the seat search, where it began testing every development cause, the
  exposition's entries, the recap slot and the cadences rather than just other entries' start
  bars. **A measurement has a shelf life the moment the thing it measures is edited**, and nothing
  warns you: the old number sits in the document looking exactly as authoritative as a fresh one.

Both are worse on a CLOSED finding, where the number is read as settled. Re-measure before
quoting your own figure, and date every figure you write.

**MASTER SHIPS 14 DELIBERATE RED TESTS.** `tests/solo_line_line_test.py` (11) and
`tests/solo_line_weave_test.py` (3). **None is a regression and none may be made green by editing
the test.** They are named, with the reason each is correct, in `workflow/todo.md` under *"Master
ships RED TESTS on purpose"*. Read that register BEFORE you bisect anything: a session that runs
either file cold will find failures it did not cause and spend an hour proving its own branch
innocent.

**THE BIGGEST HOLE IS NOT IN LAWCHECK AT ALL — IT IS IN HOW YOU PICK THE TARGETED TESTS.** E009
says run the tests only at the gate, and the operator has ruled against the full suite, so what you
run is a band you choose. The trap is choosing it from the vocabulary of the thing you changed.

A planner change of mine ran `-k "entry or episode or stretto or attest or duetto or plan_invariant"`
and was green at **520 passed**. It had put a D008 co-onset on master.
`tests/compose_brief_output_test.py` caught it — and that file matches **none** of those words,
because it is named for what it PRODUCES (a `.brief`, a `.trace`) and its subject is a compose that
REFUSES. It was found by another session hours later, not by the gate.

That is general, not an incident: **a band drawn from the changed module's own vocabulary
systematically excludes every test named for its OUTPUT — which is precisely the set of
compose-level tests that catch a planner or renderer regression.** The tests that share your diff's
words are unit tests of the thing you already understand.

So when you pick a band, **add at least one test named for the OUTPUT of what you changed, not only
tests matching its vocabulary. A compose-level test whose name shares no word with your diff is the
one that catches you.** For anything touching the planner, the renderer or the driver, that means
at least `compose_brief_output_test.py` and its neighbours in `tests/` named for artefacts
(`.brief`, `.trace`, `.note`, output, refusal) rather than for subsystems.

**And `--new-only` hides a pre-existing violation permanently.** `src/theory/grid_harmony_spelling.py`
carries five L028b3 hits, byte-identical at master, that **no committer has ever seen**: the
`pre-commit` hook runs `--new-only`, which baselines against HEAD and subtracts them. Measured on
the same file, same interpreter — plain exits 1 with five hits, `--new-only` exits 0 and silent. A
pre-ff gate run in plain mode will therefore report violations the committer never saw, and a
session editing that file inherits five it did not write.

**THE TREE CARRIES 243 VIOLATIONS IN 98 FILES.** Measured whole-tree, batched, at approximately
`84b38847`. Two earlier figures circulated tonight -- "four" and "nine in five" -- and BOTH were
subsets stated as though they were the tree; the four was really "violations among the `.py` files
changed since one commit". Do not quote either.

    L028  121      L019   57      M008   28      L001   13      L029    8
    L016    7      L018    3      M009    2      L022    2      L025    1      A001  1

**164 are actionable, in 83 files; 135 of those are under `src/`.** The difference is `tools/lab/*`
(44 hits in three files, the worst in the tree) and `tools/weave_prototype/`, both excluded because
the operator ruled on 2026-09-03 that the lab is being rewritten from scratch and is to be ignored
in any sweep. Fixing laws in code that is going away is work against a deletion.

Worst files, spot-checked against the batched run and matching exactly:

    7  src/planner/derivation_scheduler.py        5  src/theory/grid_harmony.py
    7  src/humanisation/dynamics.py               5  src/emission/bass_rhythm.py
    7  src/analysis/device/device_labels.py       5  src/chromatic/keys.py
    6  src/canon/canon_seat.py                    4  src/theory/harmony_intervals.py
    5  src/theory/grid_harmony_spelling.py        3  src/surface/surface_rhythm.py

**READ A PLAIN LAWCHECK AS A DELTA AGAINST THIS LIST, NOT AS PASS/FAIL.** With 243 standing hits a
plain run on a file you touched is noisy rather than useless: **a hit in a file you touched that is
not on this list is YOURS**. L028 at 121 and L019 at 57 are a standing condition of the tree, not a
regression, and **fixing any of them uncommanded is scope creep** -- they are not this drain's work.

**One number here is NOT trustworthy: M006.** The run was batched at 150 files per invocation
because 1564 paths blow the shell argument limit, and **M006 is cross-file** -- a batched run sees
only basename collisions WITHIN a batch. Its count of zero means nothing. Every per-file law above
is sound.

---

## 2. Rules that changed under this session (all operator, all 2026-09-21)

- **BOB IS THE EAR.** *"for everything that needs my ear, i delegate to bob."* A clean blind read
  RELEASES a change; a refusal ENDS it. "Needs the ear" is **no longer a reason to park**;
  `assignee: operator` is now 0 across the queue. The COMMIT gate is unchanged — still ask.
- **Bob's refusal is FAULT-SCOPED**: it ends the change whose fault he NAMES. If he confirms your
  target fixed and refuses for a different, separately-tracked fault, that is a PASS — say so and
  name the open finding it belongs to. Without this nothing lands; he refuses nearly every piece.
- **Bob cannot judge audio.** He reads NOTES. Timbre, mix balance, felt tempo are outside him.
- **COMPOSE NO DANCE.** Bourree, hornpipe, minuet, sarabande are SHELVED and dance generation is
  stopped **for any purpose** — not a sweep, census, probe, or one confirming compose. If a change
  can only be exercised through a dance, say so and STOP.
- **A FEW PIECES, READ — NOT BULK COMPOSING.** Cross-checking = a handful of seeds you read, and
  say why one was not enough. A POPULATION only for a question that needs one, and you must NAME
  the statistical question it answers.
- **There is no automated oracle.** `error_count` and warnings gate (E010). Smoothness, stepwise
  share, mean interval, harmonic quality, key correlation are DIAGNOSTICS you read.
- **Before parking anything**, search `workflow/completed/` and the finding's own body for a ruling
  that already settles it. Ten of thirty-three parked findings were in that state — a ruling given
  and never applied is WORK, not a question.

---

## 3. Current state — DERIVE IT, do not read it here

This section held a table of live worktrees twice and rotted within twenty minutes both times. A
snapshot of the tree is wrong by the time it is committed, so it is gone. **Run these instead; they
are never stale:**

    git worktree list
    git log --oneline -15 master
    .venv\Scripts\python.exe workflow\tools\todo.py
    git for-each-ref --format="%(refname:short) %(objectname:short)" refs/heads

**What each tells you.** `worktree list` is every live front and the branch each holds -- check
`git status --porcelain` and `git rev-list --count master..<branch>` in each before assuming it is
untouched or prunable. `todo.py` is the queue in three sections, including AWAITING OPERATOR, which
is where a finding sits when it needs his judgement rather than a session's work. Any branch ahead
of master with a dirty tree is unsaved work: **commit it as `salvage(...)` before doing anything
else** -- 27 files existed only on disk when this document was first written.

**What does NOT rot, and is therefore what this document keeps:** the gate defects in section 1,
the rules that changed in section 2, the refuted designs in section 4, the corpus facts in section
5. A refutation does not expire; a worktree table expires immediately.

### Decisions that were the OPERATOR's -- ALL ANSWERED 2026-09-22, none open

This section listed three open forks. **All three were put to him and answered**, along with two
more (#0411's L010 amendment and the register root). The rulings are summarised at the head of
this document and written in full into each finding; `assignee: operator` is now **0 across the
queue**.

Kept only as the shape of what he was asked, because it is a useful pattern: each fork was put as
ONE sentence with what each answer COSTS, and every one was answered on the first pass. The costly
part had been deriving the fork, not getting the ruling.

### `f0389-gaitbass` — PRUNED 2026-09-21, tip `cf76d9477fd53940fff892daa1712d3bd14de9f7`
It changes `src/gait/` — a SHELVED genre — and was verified by composing the bourrees the operator
then ordered stopped. #0389 stays open. If it is ever wanted it needs a route that does not require
generating a shelved genre to prove. Bob named #0389 twice as the dances' binding constraint, but
he named it while judging shelved music.

### `halfbar-frame` — PRUNED 2026-09-21, tip `ad1c84dee2c57e6961e9419a7bb389781cfaa985`
#0507 was **Bob-refused on its own fault** (*"a piece in 6/8 wearing a 3/4 barline"*); #0508
regresses `prelude --affect klage` from **18/20 to 16/20** error-clean. The operator ruled for its
DESIGN (extracted `device_schedule_cell_metre.py`) over the competing inline one. `s/f0508-figure`
was deleted; its commits are pinned at `archive/rescue-f0508-figure` (`358b60dd`) and
`archive/rescue-f0508-figure-earlier` (`0d7034b6`), trees 72 files apart, read-only reference.

---

## 3b. ONE ROOT UNDER #0414, #0417, #0435 AND #0515 — and its CURE IS REFUTED. Read before working any of them

Named 2026-09-22 by a blind read, and **re-measured against the source the same day by five
independent readers — one per unit kind, one on the approved design.** The root is real. **The
mechanism first written down for it is wrong, and the cure it implies is blocked by an operator
ruling.** What follows is the corrected statement; the original read is kept at the end because
its CONCLUSION survives even though its reasoning does not.

### What is CONFIRMED, and it is the half that matters

**The correction is quantised to a whole octave, and that is what the ear hears.** Every reader
found it independently, in its own module:

- the **close** computes a genuinely CONTINUOUS compromise between its two voices —
  `ideal = ((top_target - hi_end) + (bass_target - lo_end)) / 2` — and then throws the remainder
  away at `round(ideal / 12) * 12` (`cadence_gesture_render.py:76-77`). It never attempts the
  small correction; it cannot express one.
- the **entry**'s anchor is one of octaves 1..7 (`pl_anchored_octaves`); the fine grid around it
  is decorative, because `CS_ANCHOR_CANDIDATES` and `lead_drop` only move a TARGET that then
  selects among whole octaves. A 3-semitone correction is inexpressible.
- the **episode**'s frame is NOT quantised (`_register_frame` slides in single diatonic steps) —
  the quantisation is entirely downstream, in `_carrier_pls` / `_cell_root_pl` /
  `_octave_shift_if_needed` / `best_octave_shift_into_compass`, all of which move in 7s.
- the **register script**'s candidates are chord-root octaves, 12 apart, by construction.

### What is REFUTED — do not repeat it

**1. "A unit's octave is chosen from the unit, never from the note the voice just left."**
False for the path that realises most episode repetitions, and it is the most important
correction here. `render_certified_arpeggio._voice_near` hands the arpeggio **exactly the
departing note at every joint**, and `_register_frame` interpolates the whole episode between the
voice's arrival and its departure. *It still lands an octave off.* The reason is not blindness:
in `arpeggiate._carrier_pls` the seed is bounded to [-3,+3] and the reach filter is `abs(pl) <= 4`,
so **for 5 of the 7 seed values the candidate list has LENGTH ONE** and the continuity term is
computed over a singleton. A fix aimed at "make it read the departing note" changes nothing here.

The right statement is: **it looks, and the correction is unavailable.**

**2. "A unit is dropped into whatever octave it was written in."** False everywhere checked. The
retrieved close DISCARDS its source octave outright (`delta_pc` is pitch-class only;
`_seat_to_compass`'s docstring says its purpose is that each voice sits in its own instrument's
band "rather than inheriting the source movement's absolute register"). The template close has no
notated octave at all — it is degrees plus durations. An entry's pitch levels fix its CONTOUR
only; its anchor octave is chosen FRESH from the arc interpolation. And the register script
explicitly discards `EntrySpec.octaves` (`register_script_costs.py:164,179`) and re-derives.

Nothing is transcribed and then quantised. **Each unit CHOOSES, deliberately, from its own
reference — the arc, a mined gather target, a frame — and the references disagree.** The register
script is a THIRD opinion beside the entry planner's and the episode planner's, agreeing with
neither.

**3. "The disagreement is 3 semitones and every row reports 12."** The 3 is #0515's own
entry-vs-episode home conversion and does not generalise. The measured seams are **-22, -23, +25**
into the close, and **-19, -17, -16, -14, -12, +18, +16, +10, +9** at entry seams. Say *"the
correction is quantised to 12"*, never *"the error is 12"*.

**And "all nine rows are 12, all at entry/episode seams" is half geometry and half a DEAF
INSTRUMENT.** `sequence_walk` is the only one of the five EFFECTIVE bounds below 12
-- continuation 13, entry 13, exchange 13, gather 14, `sequence_walk` 10. **Say EFFECTIVE, not
mined** (corrected 2026-09-22): the raw p99s in `inventions/register_frame.yaml:117-122` are
continuation 13.24, entry 14.87, `sequence_walk` 10.25, exchange **7.53**, gather 13.64, so TWO
mined p99s are under 12. `register_ledger_build.reach_bounds` is what closes the gap -- it discards
entry's own tail for continuation's, and floors exchange at `max(round(p99), continuation)`. The
conclusion is unchanged and the arithmetic behind it is not: a one-octave jump is a violation at an
entry->episode boundary and **INVISIBLE at every other kind of boundary**. Worse, an episode with `exchange_at` emits its event MID-episode
(`register_events.py:73-77`), so its opening seam falls through to `continuation` (bound 13) and a
full octave passes silently. **The reporting is quantised too** — so the row COUNT is not a
measure of the fault's extent, and nobody has measured it.

**4. "Nothing carries a voice's departing pitch across a unit boundary."** A carrier exists, is
built, and is PROVEN: `driver_spans.planned_stamp_pitches` (#0518) states each adjacent span's own
sounding endpoints as a pure function of the plan, and it reaches the episode as `ctx.departure`
(`driver_pipeline.py:254`), read by `render_free_tail_prep._arrival_endpoint` and
`render_certified_arpeggio`. The dependency at the close runs the OPPOSITE way from the original
picture: **the close is the fixed point and the episode is authored toward it.**

So the gap is not "no carrier". It is that **the carrier only covers the EPISODE as receiver.**
The uncovered cases are an ENTRY or a figuration span running straight into the next stamp or into
the close.

### The cure the original read implies is BLOCKED BY RULING, not by engineering

**The figure / subject / upper line is contractually OUTSIDE the register authority.**
`register_authority_specs.md` §13.7 (operator ruling 2026-08-27) and §13.14 (approved 2026-08-28):
the trajectory voices "keep their ear-tuned register, `report_only=True`, never replaced, never
tombstoned". The DP computes a figure thread **and discards it**. So *"until the octave of each
entry is chosen from the departing note"* describes work the campaign has already excluded for
that voice. Re-opening it needs new evidence against a pre-mortem that produced four concrete
refutations.

**The design already states this root cause, and has since 2026-08-27.** §2's root-cause table:
*"the voice's own previous line (seam reach, L003) — seen today by: spun path only (SpunCarry);
episodes/entries/cadences: **repairs only**"*, and it names the whole-octave repair as too coarse
in the same paragraph. The 2026-09-22 blind read is not new evidence; it is the approved design's
stated root, re-derived from the notes.

**And the sub-octave direction is already a closed one.** Every attempt to close a sub-octave
disagreement using the octave lattice is a registered REJECTED route carrying a measurement:
#0520 (alt 9 — built, reintroduced verbatim bars, spawned an L030 refusal), #0514 (alt 8 — built
and removed; forcing the gap cost the upper voice a whole octave and put its subject through the
apex ceiling), §13.11 Finding 1 (proven impossible at the DP). The design's own named sub-octave
fix is §4.3's **bass-function line** — anchor on root/third/fifth rather than always the root, a
3-4 semitone quantum. It is S6, **unbuilt**, and it is a **LOW-voice** mechanism. *There is no
upper-voice counterpart anywhere in either document.*

### THE DECISION THIS LEAVES, and it is the operator's

Not *"do the register-authority session"*. That session's central move is forbidden by his own
2026-08-27 ruling. The question the measurement actually raises is:

> **Does the figure / subject / upper line come under a sub-octave register authority — reversing
> §13.7 and §13.14 — and if so, what is its mechanism, given that the design's only sub-octave
> proposal (§4.3's bass-function anchor, S6) is a low-voice one?**

Everything else follows from the answer. If it stays outside, then #0414, #0417, #0435 and #0515
are each bounded to what their own unit can do with a 12-semitone lever, and three of them have
already been ear-refused doing exactly that — which would make them `wontfix` on their current
framing, not open work. If it comes inside, the mechanism has to be invented, because neither
document contains one.

**Two things are session work TODAY and need no ruling**, both surfaced by this map:

- **The ledger is deaf.** Four of five mined bounds sit at 13-14, above the 12 the lattice can
  produce, and `exchange_at` routes an episode's opening seam to the wrong bound entirely. Nobody
  has measured how many octave jumps the ledger never reports. That measurement is owed before
  any row count from it is quoted again.
- **Doc drift in the spec's own header.** `register_authority_specs.md:3` states "S3-S8 were
  re-scoped at §13.14, with no build outcome recorded", while §4.4 of the same document records
  "DONE at S3 (#0518, 2026-09-21)".

### The original read, kept because its CONCLUSION survives

> *"The upper line is assembled from bar-sized units dropped into whatever octave each unit was
> written in rather than led as a continuous voice... Every good handover is one where the two
> adjacent units HAPPENED to be written in the same octave... Until the octave of each entry is
> chosen from the departing note rather than from the unit's own notation, this will keep
> happening, and no amount of tidying individual leaps will stop it."*

He proves it from inside the piece: the same countersubject bar is entered smoothly at bars 22 and
37 of `duetto G/1008` and violently at bars 2, 6 and 12. One unit, five entries, and the only
difference is whether the octaves happened to line up.

**That observation is correct and the four findings really are one defect.** What the source says
is that the units are not "dropped into" anything — they each choose, from references that
disagree — and that on the path where the departing note IS already read, the octave lattice eats
the correction anyway. **His last sentence is the true one: no amount of tidying individual leaps
will stop it.** Three local repairs, each correct about its own module, were each ear-refused.

The four faces, each diagnosed as its own module's defect before anyone saw the shape:

- **#0435** — an ENTRY's octave comes from the ARC interpolation and its own lead's first pitch, a
  simultaneity, never from the voice's departing note. An episode precedes 71% of lower-led
  development entries, and those episodes **do not exist yet** when the entry is seated.
- **#0417** — the CLOSE's gesture is seated as one rigid body by whole octaves, so satisfying its
  ceiling drags its bass an octave down. Ear-refused on the bass. `prelude C/1000`'s only available
  move was 12: it cured the treble seam (+25 -> +13) and simultaneously put the bass 7 under the
  body's floor.
- **#0414** — the EPISODE's arpeggio re-samples its frame per repetition. It DOES read the
  departing note; its candidate list is a singleton for 5 of 7 seeds.
- **#0515** — the ENTRY's plan and the EPISODE's plan choose from different candidate sets and
  different home conversions, disagreeing by 3 semitones, with only a 12-semitone lever.

**So do not take any of the four as a module-local fix, and do not take the four together as a
register-authority session either.** The first has been refused three times by the ear; the second
is refused by the design.

---

## 4. Refuted designs — DO NOT RE-PROPOSE

- **#0513**: a fixed-size figure window (the grain must be the piece's own or the result inverts);
  exact intervals as the measure (Bach is 40/42 distinct too — the difference is CONTOUR); boosting
  one shape to win 1-in-5 windows. Also **holding the PROFILE alone scored BEST on the metric
  (0.208) and Bob refused it** — the measure is not the mechanism.
- **#0403**: Bach's dance bar **has no spine** (commonest 3/4 pattern 92/935 = 9.8%). The built fix
  refused 20 of 80 — every bourree — because `_check_grid_alignment` means **zero sustaining cells
  exist in 4/4 or 3/2**.
- **#0389**: a register-blind per-beat re-ranking; and a bar-scoped chord-MEMBER preference, which
  worked on its own axis (within-bar re-articulation 79.5% → 9.1%) but gave **11 of 80 pieces a new
  `literal_repeat` ERROR** — the sameness moved up a level.
- **#0518**: reading both seam endpoints off the adjacent entries' planned lines. States the seams
  exactly (184/184, 112/112) but gives the 36-of-92 episodes running into a cadence **no departure
  at all**; Bob: *"The peak is not reached. It is teleported to."* Band occupancy **24% → 24%**.
- **#0435**: a threshold count at Bach's partner. Improved plunges 8/87 → 4/87 and **Bob still
  refused, naming the target**. Root is one layer out: `_adjacent_context_notes` cannot see
  EPISODES at all, because they are planned into the gaps after entries are seated.
- **#0411**: giving the support voice's remainder to `rest_grammar`. Our silence rate ALREADY is
  Bach's (3.6/25.8/70.6 against 2.8/25.7/71.5) — it would move a number AWAY from him.
- **#0415**: the ruling's own line — a census refuted it, 72 → 68 pairs, 28 removed but **24 created**.
- **#0425**: judging final legality on the landing voices re-admits **zero** of 67 dropped gestures.
- **#0411 (2026-09-22)**: gating `spell_line`'s pass 2 on its own slot's licence, to stop it minting
  an unwarranted raised 6th. It WORKS -- `duetto G/1007` goes 1 error to 0 and a twelve-piece batch
  is clean -- and it is refuted twice over. First, pass 2 is CONTRACTED by two dedicated tests, one
  of which builds the V of A minor and asserts an F# in a slot warranting only G, so the tree
  contracts the speller to mint exactly what it contracts the checker to fault. Second and
  decisive, **the corpus is 9:1 against it**: of 10,763 melodic steps approaching the raised 7th
  from the 6th degree, Bach raises the 6th in **90.2%** (`tools/research/probe_melodic_augmented_second.py`,
  11,794 minor key areas). Deleting pass 2 puts the engine on the 9.8% case 100% of the time.
- **#0411, same day**: relying on L010's FIGURAL amendment to license the melodic 6th. Refuted by
  construction, not by sampling: a figural chromatic must step by a SEMITONE to a licit tone, and
  pass 2 exists to make the step a WHOLE TONE. The interval it is built to produce is the one that
  disqualifies it from the only licence available.

---

## 5. Corpus facts established this session

`canonical.db` was rebuilt from scratch and **certified GREEN (0 violations)**.

- File set byte-identical to the previous DB: **1823 files, 0 added, 0 removed, 0 differing by
  sha256**. 1976 movements, 1507 works, 3,516,907 notes.
- **All 1976 movement ids are STABLE across a rebuild — 0 repointed.** Ids are deterministic given
  the same roster. The claim that they do not survive a rebuild is **FALSE**; what shifted them was
  the 2026-09-17 cello-suite split, a ROSTER change.
- The rebuild's entire musical payload: **BWV 873 `C# major` → `C# minor`**, plus **31 solo-violin
  movement rows** of BWV 1001-1006 taking their catalogue key. **36 movement rows differ, not 5** —
  do not assume "BWV 873 only". `bach_finals_features.mode()` is a hard major/minor draw filter, so
  those keys reach the finals library.
- **The "+17 sources" premise was wrong on timing**: the cello splits are stamped 2026-09-17 15:17
  and the previous build ran 15:36, nineteen minutes later. Nothing entered; nothing was dropped.
- **A rebuild can certify GREEN and still be wrong.** The first attempt used forward-slash sources
  and stored all 1823 `tFile.path` values in a mixed form. Certify passed it. Caught only by
  hand-diffing against the parked pre-rebuild DB. `tFileReject` is keyed by PATH.

**The six subject-prize manifests are stale by 1,546 offsets** -- not 98, and not 49. Both smaller
figures circulated all night and both measured only the LOST half; the live certifier returns 1,756
stretto offsets where the six frames record 406, so 1,448 are GAINED. All six still date from
`fd28ee68` while the certifier has moved four times (#0509 lockstep, #0511 suspension, #0519
contour, #0500's follower completion). The re-sweep is EAR-GATED and folded into W7 so the ear cost
is paid once. Full entry, with the instrument and W7's own stale projection, in `workflow/todo.md`.

**Contract tables HARD-STOPPED and left on their old reading** — do not regenerate without a ruling:
`_corpus/countersubject_span.yaml` (`span_draw` is the solver's live data contract),
`_corpus/close_shape.yaml` and `_corpus/genre_length.yaml` (corpus-wide, roster-moved 433→441),
`motion_preludes/{break_grammar,prelude_journey}.yaml` (read live at compose time), and
`{preludes,inventions}/register_frame.yaml` (`seam_bounds` and `apex_h_log_slope` are measured
CORPUS-WIDE, not over the slice, and `register_frame_load` reads them live).

**Still stale on master:** `_corpus/countersubject_figures.yaml` and `countersubject_span.yaml` both
hold BWV 873's fugue on the old reading, with a header stating the now-fixed defect as live.

---

## 6. Outstanding list — carried, not filed

- **`src/analysis/device/cell_bar_shapes.py` sits at 79 of the M008 cap of 80** (measured directly
  2026-09-22, not inferred from a green lawcheck). It is NEW, so M008 is live on it, and it has ONE
  statement of headroom. Anything added to the bar-cell read trips the cap on the spot -- plan it as
  data or as a further split. Its sibling `extract_cell_vocab.py` fell 132 -> 56 in the same change
  and is under the cap for the first time.
- **Two pre-existing M008 breaches**: `canonical_certify.py` at **116**, `tools/research/mine_chord_quality.py`
  at **109**, cap 80. Grandfathered; neither introduced here (certify was 122 and was *reduced*
  while gaining two invariants).
- **`tests/solo_line_line_test.py` ships 11 real failures and that is CORRECT** — five checks were
  green over a population of ZERO and three died of a `ZeroDivisionError` shipping none of the input
  they reject. It gates the CELL path, which does not compose. Cannot go green without S5.
- **`tests/solo_line_weave_test.py` ships 2 failures once `s/f0491-chord` lands (2026-09-23), both
  `[1009-F]` and both older than #0491** -- `2 failed, 10 passed` on the branch against `4 failed, 8
  passed` at its base `a83280f0c`. #0491's two `[1007-C]` reds went green in the GENERATOR, no band and
  no test edited: the strand gate's slot 0 0.445 -> 0.518 (floor 0.465), the chord gate's slot 1 0.783
  -> 0.804 (floor 0.791). **The mechanism once written here for the strand red was REFUTED** -- it said
  `_strand_slots` draws ONE slot weighted by eight `bass_share` values (0.579/1.368 = 0.423). It never
  weight-draws slot 0: slot 0 is forced where the clock pinned the window and excluded otherwise. The
  clock pinned a CARRYING window at the MARGINAL share over every window (0.524); the rate a
  carrying-only pin needs is the conditional, 39/62 = 0.629 on the no-adjacency windows. Details and
  what is left: `cello_prelude_rules_layer.md` S5 and #0491's 2026-09-23 section.
- **RESOLVED 2026-09-22 (evening): the `cross_relation` that survived in `duetto G/1005` bar 36 was
  `_revert_augmented_seconds` deleting a chord tone, and it is fixed** (#0411's speller section). No
  suppression fired there at all: the soprano's B4 -> C#5, raised to D5 -- the ROOT of `V/bIII`
  (D-F#-A), a lowered 7th in the sharp-only encoding -- read as three semitones over a natural second, so
  the cascade put the C# back AFTER the cross-voice check had run, against the bass's raised D4. The
  unit-scope reading refuted above was never it. The same function, the opposite order of the
  C/1002 case. The speller now keeps a chord-tone raise unless it is a leading tone that does not lead,
  and runs suppression and cascade to a fixpoint (repeat passes read the other voices), which also
  removed a second, unrecorded one (`duetto C/1000` bar 32, C#5 against C3). Both warnings are gone;
  4 notes of 4,068 moved over six pieces.
- **`cell_transforms._ORNAMENT_NOTE_VALUE` is 1/16 while `ornament_cell`'s docstring says the
  mordent's first two notes are "at 32nds"** -- code and doc disagree by a factor of two, and it was
  left rather than guessed. The plausible story is the same subject-lattice conflation repaired in
  `can_subdivide` beside it, but changing an ornament's note values changes composed music. Wants
  the ear or whoever wrote the 926-family derivation.
- **`data/mined/cello_preludes/` is now stamp-split**: `strands.yaml` and (since 2026-09-23, #0491's
  per-window companions) `voices.yaml` carry the 2026-09-21 corpus stamp while `census.yaml` and its
  inputs `arc`/`chains`/`plan` still carry 09-17, so
  `mine_cello_prelude_surface.py` will REFUSE to reduce them (`_check_inputs`). `surface.yaml` is
  unchanged and nothing composed reads a stamp. Completing the slice re-mine is #0405/#0523's item.
  *(2026-09-25: the surface and voices miners and their files were deleted with the cello weave,
  `docs/Tier3_Design/cello_prelude_passage.md` §5.5; the census chain that stays is re-mined with the shared
  harmony's re-promotion, the violin's V4.)*
- **`tools/compose_run.py:203`** sizes its pool at `min(seeds, cpu_count)`; many concurrent composes
  break the pool and it reports **every seed FAILED**. Use `--workers 2`.
- **`analysis.io.ornament_collapse.beat_length`** restates the beat formula a third time. It AGREES
  with theory, so it was left deliberately ("implement the ruling, not its generalisation").
- **Recorded inside #0439**: `rep_end` is `rep_onset + statement_span` for every non-last rep while
  an **augment** rep advances TWO spans, truncating its follower at half its territory. Needs a seed
  that actually draws an augment.
- **RESOLVED: `duetto G/1007` bar 32's `unwarranted_chromatic` ERROR** (from `0f48e1c17`, the L010
  `v` half) is gone since `aefeefb1b`, the melodic-minor checker clause: the F#3 in the `iv` slot steps a
  whole tone into the V's G#3, so `licit_raise_of` licenses it (`grid_harmony_warrant.py:76-77`). The
  note is licensed, not removed. Composed at master 2026-09-22 evening: 47 bars, 799 notes, **0 errors**,
  6 warnings.
---

## 7. Two process rules this session paid for

- **Name a deleted branch's tip sha in a COMMIT before deleting it.** `git branch -D` takes the
  branch reflog with it, and session output is not a record. `s/f0508-figure` was deleted with its
  tip named only in chat; its objects were unreachable from any ref or reflog and had to be rescued.
- **Never prune a worktree while its agent is running.** Doing so stripped a `.venv` to a bare
  `python.exe`; the agent's census then reported **43 of 48 REFUSED**, which reads exactly like a
  code regression and was `failed to locate pyvenv.cfg`. That is the third reading this session
  whose INSTRUMENT was broken rather than its subject — the others being certify passing a
  wrong-separator rebuild, and a `paste`/`awk` split reporting 199/199 rows changed where Python
  counted 4 of 200.

---

## 8. The lean census recipe

Landed in `workflow/runbook.md`. `--no-pdf --no-annotate --mechanical` writes **5 files instead of 9,
61 KB instead of 109**, and the **`.note` is byte-identical** (`--mechanical` skips humanisation,
which never touched the composed notes). `--no-annotate` is the lever — `.ly`/`.mxl` come from
NOTATION, and `--no-pdf` only skips compiling the `.ly` it still writes.

**It does NOT buy throughput**: 44% of files and bytes, **~6% of wall clock**, because the compose
dominates. The fix for volume is composing FEWER PIECES. `--render` needs no suppressing — it is
`store_true` and already off.
