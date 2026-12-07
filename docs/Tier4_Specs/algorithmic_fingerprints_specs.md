# Algorithmic fingerprints — the build specs: index, common contract, session protocol

**Status:** Specification index (2026-09-18); each item's build status is the table's last column
(2026-09-22). The campaign is `docs/Tier3_Design/algorithmic_fingerprints.md`
(the charter: roots, rulings, gates, what is refuted). This file is the contract every item spec
below shares, and the order they are built in. Sessions are SEQUENTIAL (operator, 2026-09-18); the
operator manages sessions; each session builds ONE spec (S2 builds two) in its own worktree.

| Session | Item | Spec | Builds after | Ear-gated | Status (2026-09-22) |
|---|---|---|---|---|---|
| S1 | Step 0 measurements | [`fingerprints_s0_measure.md`](fingerprints_s0_measure.md) | nothing | no | **BUILT** (`b5c6baace`); re-mined on the 2026-09-21 corpus by #0523 (`924f55268`, `f6e59269d`); numbers PROVISIONAL until the last rebuild and the S1 re-run (charter §5.1 item 10) |
| S2 | W1 form + W2 devices | [`fingerprints_w1_form.md`](fingerprints_w1_form.md), [`fingerprints_w2_devices.md`](fingerprints_w2_devices.md) | S1 | yes (form): a blind Bob read of the FORM on one duetto and one sinfonia (charter §5.1 item 2) | **BUILT, on `master` 2026-09-19** (`d757106fb`; S2b `68437bdce`); gate NOT met |
| S3 | W3 seams | [`fingerprints_w3_seams.md`](fingerprints_w3_seams.md) | S1; the PRELUDE arm after the n-voice preludes' S1.0 is on `master`; the imitative arm does not wait (charter §5.1 item 1) | yes (arrival rhetoric; Bob is the gate) | **IMITATIVE ARM BUILT** 2026-09-23 on `s/w3-seams`, Bob-refused at two of its own seams and PARKED on two questions, both RULED 2026-09-23 (charter §5.1 items 17-18); resumed on `s/w3-land`; PRELUDE ARM, the span gate (§11) and W3(d) the close (§12) NOT BUILT |
| S4 | W4 octaves | [`fingerprints_w4_octaves.md`](fingerprints_w4_octaves.md) | S1; the cello prelude's S5 (checker) landed or in one session [2026-09-23: not built; W4 went first under the build-now ruling, and that stage rebases over W4]; the PRELUDE arm after the n-voice preludes' S1.0, the imitative arm now (charter §5.1 item 1) | no (corrective, corpus-grounded) | **IMITATIVE ARM BUILT** 2026-09-23 (`s/w4-octaves`; charter §4 W4 Status); its CP-SAT subject law reaches `master` only after the W7 re-sweep; the prelude arm deferred [was: **NOT BUILT**] |
| S5 | W7 subjects | [`fingerprints_w7_subjects.md`](fingerprints_w7_subjects.md) | S1's T1 for `duetti`/`sinfonias`; the six-frame re-sweep runs NOW, after the certifier's parallel-unison fix, not after S4 (charter §5.1 items 3, 5) | blind ranking of demos, by Bob, across inventions and duetti (charter §5.1 item 4) | **PARTLY BUILT**: option 1, the stretto gate's tail clause (`6093bbd7f`); the re-sweep not run (all six `subject_prizes.yaml` date from `fd28ee68f`) |
| S6 | W6 episodes | [`fingerprints_w6_episodes.md`](fingerprints_w6_episodes.md) | S2, S4, S5; the ear has heard S2 (S2's Bob FORM pass discharges it: charter §5.1 item 2) | yes (texture; the release explicitly) | **§3, §3.3, §3.4 LANDED** 2026-09-23 (`5a4b16bb2`, `cdd66453d`, `ac2dca4a3`); the link texture next; §2, §4-§8 NOT BUILT |
| own | W5 register | [`fingerprints_w5_register.md`](fingerprints_w5_register.md) | §2–§5 any time after S1; §6 after the n-voice preludes' S1.0 and the two rulings | yes (#0466's drain) | **CLOSED by #0521's direction ruling** (`wontfix`, 2026-09-21), with residue: Step 0 item 11 is owed and ruled to be measured (charter §5.1 item 11), ruling 2 is answered by §5.1 item 8, the rep-joint register root is open #0414 (§5.1 item 12) |
| own | W8 weave | [`fingerprints_w8_weave.md`](fingerprints_w8_weave.md) | S2, S3 (the plan's causes, combinations and seam grades reach the woven plan) | yes (whole pieces) | **PARTLY BUILT**: §3's station key (`2cf1743b8`) and §4's mint half (`c00b37ed9`); #0411 open |

**S1 is done** (`b5c6baace`, 2026-09-19): the seven tools, their cores, and `inventions` /
`preludes` / `duetti` / `sinfonias` mined on the 2026-09-17 corpus, then re-mined on the 2026-09-21
corpus by #0523 (`924f55268`, `f6e59269d`). Read `algorithmic_fingerprints.md` §3 before predicting
anything, and its §9 beside it: the refutation S1 reported as the largest, that the far point does
not attract entry piles (2 of 43), was itself **OVER-CORRECTED** (§9): 27 of the 43 are the
movements' own expositions, and against the 16 interior piles the far point is at its base rate
(2 observed, 1.27 expected), neither attractor nor repellent. The cello-prelude ruling is MADE
(#0523, operator 2026-09-21): solo strings are excluded from the `preludes` slice at its descriptor
(96 works again), which let `prelude_journey.yaml` and `break_grammar.yaml` be re-mined;
`{preludes,inventions}/register_frame.yaml` hard-stopped and is ruled regenerated (charter §5.1
item 9).

**Order, therefore** (amended 2026-09-22 by charter §5.1 items 1, 3 and 14): S1 (tools and
provisional numbers, in parallel with both external campaigns) → S2 → W8 may start (it needs S2 +
S3's plan data; if S3 is not yet in, W8 builds against W3's `seam_grade` contract from its spec and
re-reads when S3 lands) → FIRST the stretto certifier's parallel-unison fix and S5's six-frame
re-sweep, now rather than after S4 (a second sweep is accepted if S4 later moves the solver's legal
set) → S3 → S4 → S6 last (W5 closed by #0521; its residue is in its row), S3 and S4 building their
IMITATIVE arms without waiting for the n-voice preludes. Only their PRELUDE arms wait for the
n-voice preludes' S1.0; S1's
final numbers wait for the last rebuild and the S1 re-run (§5.1 item 10). Past what goes first,
the order is the 2026-09-18 one (§5.1 item 14 rules nothing further). The external re-assessment
of duetto G/1 runs after S4 and again after S5 (§8).

---

## 1 · What a spec is, and what the campaign doc stays

Each item spec fixes: the responsibility and its bounds; the settled data shapes and exact
signatures (module, function, keyword-only parameters, return types); every constant's home and
value; every genre-YAML key and its grammar; every trace line; the invariants; the must-reject
fixtures; the predictions per matrix cell; the gate; the doc-drift list; the hard stops. The
implementing session transcribes it (`way_of_working.md`: "code is a transcription of a settled
design"). Where a spec says "the session settles X into the campaign doc before code", X is a design
point the spec could not fix without a measurement or a ruling; it is written into
`algorithmic_fingerprints.md` §4 under the item, and the operator reads it there, BEFORE code.

The campaign doc keeps: the roots (§2), the corpus facts and Step 0 numbers (§3, filled by S1),
the item briefs (§4, each gaining its "settled" and "outcome" paragraphs from its session), the
rulings (§5), the gates and matrix (§6), what is not done (§7), and the refutation record (§9,
appended to whenever a session refutes a spec claim — a refuted claim is corrected in the spec in the
same commit and recorded there so it is not re-proposed).

**W5–W8 open with "What the extraction corrected"**; S0–W4 carry their corrections in-line where the
claim lives (W1's, for instance, in its §11: the spine route is the live prelude journey,
`MIN_EPISODE_BARS` has no renderer reader, `brief_mined_gate` is vm-scoped). Every spec was then
checked against the code by a refutation pass (one refuter and one skeptic per spec, 2026-09-18;
135 upheld findings folded in). All of it was made against `master` at `3231a16a` by read-only
extraction. Line numbers drift; module statement counts drift. **A session re-measures before it
trusts:** M008 counts with the repo's own `check_m008._statement_lines` (CLAUDE.md § Testing),
signatures by reading the source, and any claim "X is unwired / has no reader / is at cap" by grep —
S1–S4 do this extraction at settle time before trusting the charter's §2/§4 claims for their item. A
spec claim found false is a stop: correct the spec, record it in §9, then continue.

---

## 2 · The genre matrix and the reference compose

The matrix (`algorithmic_fingerprints.md` §6): genres invention (1-bar and 2-bar subject), duetto,
sinfonia, prelude, praeludium; keys C, G, Am, Dm; seeds 1000–1004. Not every item touches every
cell — each spec names its cells. Reported per item, per cell: error-clean count before/after
(never worse); the item's own counts (W4 warning shares against T3's per-piece ceiling; W1's
entry-gap histogram against T2's [since the layout settle, 2026-09-23: W1's equal-gap run against
Bach's bound, with the `[2.5, 3.5)` SL share and the floor-period share as diagnostics]; W2's
device sequence; W3's seam grades; W6's skeleton sources and release; W7's frame and rung; W8's stations and stated pivots). Warnings are reported, never gating
(E010: zero ERRORS before anything is heard).

One confirming compose per cell, predicted on paper first; a five-seed distribution test where the
spec names one. A surprise is a stop. A second recompose on one change is a stop.

Reference (from a checkout root):
```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key G --seed 1 --out output\duetto_g1 --no-pdf --mechanical
```
Four of the six genres run through that CLI per cell (`--genre`, `--home-key`, `--seed`). The two
INVENTION cells cannot: `tools/compose.py` has no subject-length flag, the length is drawn per seed
(`subject_length_source: inventions`, 4:2) and only a BRIEF's `subject_length_bars` pins it — so
each invention cell is composed from a brief YAML (`genre: invention`, `home_key: <key>`,
`subject_length_bars: 1` or `2`; `--seed` works with either source, `--home-key` is REFUSED beside a
brief file) passed as the positional `brief` argument (the #0481 sweep's own idiom), the brief files
under `output\` (untracked) or emitted by the sweep script from its genre/key/seed/length arguments.
Any invention count names which length it reports. A session may script the sweep under `output\` —
the script takes genre, key, seed and length as arguments (M010) and is committed only if it is a
tool (`tools/`), never a one-off.

---

## 3 · Common conventions — binding on every spec

**Git and environment.** `wt.cmd <topic>` FIRST (an external worktree on `s/<topic>`); every command
through the checkout's own `.venv\Scripts\python.exe`; never a bare `.cmd` from a tool shell; never
commit without the operator's approval; never touch `master` except by ff after the checks; prune
only after the ff has landed. Session start: `git rebase --autostash master` in the worktree's
branch, then re-measure (§1).

**Code.** Type hints everywhere; asserts, never `if: raise`; early returns; try/except only with a
`# lawcheck: L001 <reason>`; no function that "fixes" (fix at source; a post-hoc transpose, clamp or
shift is illegal — D008, W5 §9); constants at minimal scope by reach — cross-module or normative
in `common/constants*.py`, single module private, single function local; never a magic number inline,
never a constant duplicated across files (W7 §8 removes two); path components refuse `/`, `\`, `.`,
`..` explicitly.

**M008.** Module ≤ 80 logical statements, function ≤ 30, for every module NEW after 2026-06-29 —
the specs name each capped module they touch and the sibling that takes the growth. A grandfathered
over-cap module (`brief_resolver.py` 90, `driver.compose` 34) NEVER grows. Measure directly
(`workflow/tools/lawcheck/check_m008.py::_statement_lines`) before the gate; the gate's
`--new-only` grandfathering can lie for an edited module.

**M010, and thresholds are data.** No code names a genre or a slice; a tool takes them as arguments;
a genre's slice is a key on its YAML, registered in `src/brief/brief_keys.py` (#0380) and
`grammar.md`. A threshold or a population is DATA under `data/` (mined, with a provenance stamp and
a `# regenerate:` line), never a python table; a design bound (a feasibility minimum, a search cap)
is a constant with its rationale. The finding behind the second rule is the `s/prelude-voices`
branch's `the-s0-tools-pre-registered-bands-and-shared-vocabulary-are-still-python` (its #0485 there;
NOT on `master`, where #0485 is a mix finding — the integrator renumbers cross-branch ids, so the
specs cite this rule by THIS paragraph, never by that number).

**L021 / L030.** No silent or degrading fallback; throw at source naming the fix; refuse, never
clamp. A drawn value with no table is a refusal, not a default. "Fallback is a sin."

**L028 / D018.** No musical decision from a fixed number or an index clock (parity, `% n`, position
in a loop). `random.Random(seed + SALT)` (or `axis_rng(seed=, salt=)`) needs NO marker — the tree's
salted draws carry none and the checker registers no `*_SALT` name; a seed reduced by a modulus into
an INDEX (`(seed + k) % n`) carries `# lawcheck: L028 <what the index selects>` on any line of the
expression (`seed` is a registered index unit and rule L028b1 fires on it); every same-unit modulus
(`% 7` degree, `% 12` pitch class, `% bar_length` time) likewise carries its marker naming the unit.
Salts are reserved below.

**L029.** Musical-decision fields (`data/lawcheck/musical_fields.yaml`) are drawn or justified, never
literal in code.

**A005 / A009 / D008 (with D010).** A musical decision is made ONCE, in the planner, and stamped on
the plan; the renderer reads it (A005: RNG in the planner, determinism in the executor; A009: the
executor never imports the planner; D008: nothing downstream repairs; D010: guards detect,
generators prevent). No renderer reads realised predecessor notes to decide a seat (W5 §1.2); no
renderer imports the register script (`register_wiring_test`).

**A005 / L025.** Realisation is deterministic; RNG only in the planner from `seed + salt`; stable-hash
tokens for in-carrier variety; explicit octaves.

**Data files.** Hand-rolled YAML/CSV writers (never `yaml.dump`), ASCII, LF, sorted keys where order
carries no meaning, a header with the tool's regenerate line, `corpus_stamp` from `stamp_of`, and the
population stated. Readers validate every key and refuse with the file path and the fix in the
message.

**Trace.** New plan facts get `L1`/`L2` lines through `tracer_plan_lines` (each spec names its line);
new renderer decisions get `L2`/`L3` lines through `tracer.trace_decision`. Prose in the trace is
never the authority — the plan object is (`result.plan`).

**Invariants.** Every new plan fact has a check in `plan_invariants*.py` with a must-reject
fixture; a missing or inconsistent fact raises naming the episode/entry/bar.

**Tests (E007/E008/E009).** `check_*` functions and `Check*` classes; every checker, gate, draw and
reader ships with fixtures it MUST reject, authored by hand (never extracted from composed output);
no golden files, no comparison with past output (the ONE carve-out is
`weave_realizer_test::check_frames_reproduce_the_demonstration_note_for_note`); tests are WRITTEN as
the module is built and RUN only at the gate — the spec's list plus the tier pins, never the full
suite. Don't run what a hook runs.

**Docs.** Doc drift is a defect: every document stating the old behaviour changes in the same
commit; each spec carries its list; each item's section in the campaign doc gains its settled design
and outcome; `_readme.md` files of touched packages updated (W8 owes `src/weave/_readme.md`; as of
2026-12-07 the package carries no `_readme.md` yet).
Findings kept current in the session that touches them; an `implemented` finding gets
`## Resolution` in the same commit; new findings only for work that deserves its own session
(`way_of_working.md` § "When you find an issue"; bugs in the work at hand go on the session's
outstanding list, empty at the commit gate).

**Log.** `.venv\Scripts\python.exe workflow\tools\log.py "Short title"` (body on stdin) after the
pipeline has been read; `workflow\tools\validate.py` before asking to commit.

---

## 4 · The salts and constants this campaign reserves

Existing (`src/common/constants_form.py`, `constants_cadence.py`, `constants_planner_axes.py`):
2, 101, 211, 307, 313, 409, 421, 433, 443; 419, 431, 523; 617, 619, 631, 641, 643, 647, 653, 719,
727; the register frame bases 659, 673, 683, 691, 701, 709 each spanning `+ REG_VOICE_SALT_STRIDE ×
voice`. Reserved here (verified free on 2026-09-18; re-grep `_SALT` at session start):

| Salt | Value | Spec | Home |
|---|---|---|---|
| `SEED_FORM_WALK_SALT` | 457 | W1 | `constants_form.py` |
| `SEED_FORM_LINK_SALT` | 461 | W1 | `constants_form.py` |
| `SEED_FORM_PILE_SALT` | 463 | W1 | `constants_form.py` |
| `SEED_FORM_SPAN_SALT` | 479 | W1 (the layout settle, 2026-09-23: the panel-span draw) | `constants_form.py` |
| `SEED_EPISODE_SEQUENCE_SALT` | 467 | W6 | `constants_form.py` |
| `SEED_EPISODE_RELEASE_SALT` | 469 | W6 | `constants_form.py` |
| `SEED_AXIS_SEAM_GRADE_SALT` | 733 | W3 | `constants_planner_axes.py`, added to `AXIS_SALTS` |

The collision fixtures in `tests/axis_draw_test.py` read every salt from the TREE, never from a
hand list. [Corrected 2026-09-23: the hand list `_EXISTING_SALTS` this paragraph described -- eight
non-axis salts, already missing 421, 431, 433 and 443 -- was replaced earlier by a list the fixture
IMPORTS: every `SEED_*` integer of `constants_form` and `constants_cadence`. A salt added to either
module is therefore seen with no edit to the test, and the per-session "add it to the list" step is
gone.] `check_every_axis_salt_is_distinct` checks that the axis salts (`AXIS_SALTS`) are distinct,
disjoint from every non-axis salt, and at or above the 601 axis floor, which keeps them clear of
the unsalted `seed` / `seed + 1` streams. `check_every_non_axis_salt_is_distinct` (added by W1's layout settle) checks the
non-axis salts against each other, which nothing checked before. Both filter with
`type(v) is int`, because the `SEED_FORM_VARIES_*` knobs are bools and `isinstance(False, int)` is
True. The must-reject is `check_the_distinct_salt_check_rejects_a_collision`: a duplicated salt is
caught, and two bool knobs are not read as two salts of 0. A salt RESERVED here but not yet defined
(W6's 469) is outside the tree, so the fixture cannot see it: re-grep this table
before choosing a new one. W3's 733 is in `AXIS_SALTS` (built 2026-09-23).

Constants moved or added with a cross-module home: `HULL_MAX_WEIGHT = 0.50` (W1, from
`axis_hull._HULL_MAX_WEIGHT` to `common/constants_planner_axes.py` beside `HULL_BLEND_K`, re-exported
through the `common/constants.py` facade — which defines no value itself), `COMPOUND_LINK_MIN_BARS`
(W1, `constants_figuration.py`; 3 at W1, raised to 5 by the operator on 2026-11-29 so the compound
carrier hosts only the longest links), `beat_octave_cost` (W4, DATA in `solver_config.yaml`). W3 added or
moved these:
- `SEAM_GRADES`, new in `constants_form`;
- `JOURNEY_STATIONS`, moved from `analysis.form.journey_stations.STATIONS` to `constants_form`;
- `CORPUS_CADENCE_TYPES`, moved from `analysis.harmony.cadence_mine.CADENCE_TYPES` to
  `constants_cadence`, and renamed because `CADENCE_TYPES` there is a different set;
- `MINED_DIR`, new in `constants_root`.

All four are re-exported by the facade, so the planner never imports `analysis` (A009). S0's `beat_grid` uses the corpus layer's `GRID_FINE` (no new grid constant).
W2 and W8 draw nothing (the ledger is a build order; the weave is a pure function of the plan).

---

## 5 · The session protocol (`workflow/way_of_working.md` governs)

1. **Settle.** Read the spec, its "what the extraction corrected", the campaign doc's §2 root, §4
   brief and §9 record for the item, and the S0 artefacts the spec reads. Re-measure (§1). Write
   the item's settled points into the campaign doc §4 (the table in its §10 names them). Obtain
   the rulings the spec says are owed BEFORE the part that depends on them (W5 §3, W7 §4).
2. **Predict.** Per matrix cell, on paper, in the campaign doc: what the trace will say, what the
   counts will be, what the `.note` will carry. Falsifiable.
3. **Build once**, canonically, tests written beside the code.
4. **Gate.** The spec's tests and tier pins; lawcheck `--new-only` on every touched file; M008
   measured directly; `validate.py`.
5. **Confirm.** One compose per cell; read the outputs (trace, `.note`, checker) against the
   predictions. A surprise is a full stop: back to 1, never a tweak. The checker at zero errors
   before anything is heard (E010).
6. **Bob → Chaz** on one seed per genre the item touches: Bob blind (`.note` + `workflow/bob.md`),
   perceptual only; Chaz (`workflow/chaz.md`) reads the trace against the plan and the mined tables.
   Vocabularies never mixed. Bob unhappy = not fit to audition.
7. **The ear**, where the table above says ear-gated: whole pieces, unhumanised `.mid` (or `.flac` +
   `.mid` to `d:\downloads\serenda`; harpsichord, Werckmeister III, A4 = 415), before merge. No A/B
   for a corrective, corpus-grounded change (W4); the operator's ear on seeds otherwise.
8. **Log**, findings updated, docs drifted in the same commit, outstanding list empty, then **ask
   the operator to commit**; ff into `master` after approval; prune after the ff lands.

**Hard stops** (any one ends the attempt; report and re-analyse — `way_of_working.md` § "Hard
stops" first): the first follow-on fault (a fix that spawns a new fault); the second recompose on
one change; a surprising compose/check result (a failed prediction); reaching for a generation knob
(seat, band, clamp, octave count, weight) to make a reported fault go away; a spec claim found false
and built on anyway; a statement added to a module at cap; a clock or a literal threshold
introduced; a fallback; a seat reading realised notes; a fixture extracted from output; a `.cmd`
from a tool shell; a commit without approval. When a stop fires, the output is a written diagnosis
and a question to the operator, not a fake win.

---

## 6 · The two parallel campaigns — the rules

- **N-voice preludes** (`docs/Tier3_Design/prelude_voices.md`; no branch or session as of
  2026-09-22, charter §10): rebuilds the
  prelude family's realizer (`realizer/spun_*`), register seats (`register/skeleton`, `seat_window`,
  the ladder) and plan data; its S1.0 is a restatement predicted note-identical against
  ear-approved P4 baselines. **W3's prelude arm and W4's prelude arm start only after S1.0
  is on `master`** (they touch its seats; W4's imitative arm no longer waits, charter §5.1 item 1);
  W1, W2, W6, W7, W8 do not touch its files. A session finding itself
  editing a `spun_*` or `register/skeleton` module before S1.0 has landed stops.
- **Cello prelude** (`solo_line`; S4a on `master`): one voice, no pairs — no overlap with the seats.
  **Its corpus work is the shared surface**: the 2026-09-17 `canonical.db` rebuild staled every mined
  slice (the `s/prelude-voices` branch's finding
  `staged-mined-slices-address-pre-cello-split-movement-ids`, its #0484 there; master's #0484 is a mix
  finding — cite the slug), and #0474 may rebuild it again. S1 writes its tools now against the current DB;
  **S1's numbers are final, and the slices regenerated for good, only once the corpus is declared
  frozen**. [2026-09-22: the freeze was granted 2026-09-21 (#0405) and the slices re-mined on it
  (#0523); the one rebuild #0473 forces after #0474's re-split is still owed, and the S1 re-run after
  it ends PROVISIONAL (charter §5.1 item 10).] Its checker stage S5 and W4 touch `checker/`: W4
  after S5, or in one session with it. [2026-09-23: W4's imitative arm was built first, under the
  build-now ruling, with no live session on `checker/`; the cello checker stage rebases over W4 and
  registers its new kinds in `constants_piece.py`'s tier-partition assert.]

---

## 7 · What must not be re-proposed

`algorithmic_fingerprints.md` §7 and §9, `docs/Tier3_Design/planner_authority_rejected.md` (its §8
holds the register routes rejected at design), `register_authority.md` §7 (rejected alternatives)
and §9.1 (the graveyard rules), and each spec's "out of scope, deliberately" list. Named here
because they recur: a modulus or per-piece random bar draw for entries; a positional multiplier; a
new tension curve; a new contrapuntal device; a checker-first fix for the octaves; a corridor clamp
or post-hoc octave shift; realised-feedback seating; a byte-identity acceptance criterion; the joint
subject product; a rung stepped down at runtime; canon or lab work; the weave refusing a piece for
a device; a genre branch in an engine.

---

## 8 · The external re-assessment

After S4 and again after S5: re-publish duetto G/1 through the publish procedure (`runbook.md` §4;
the attestation of #0370 runs there) and re-run the same external assessment on the republished
bundle — same rubric, same three files (`.trace`, `.note`, `.brief`), seed 1 stays the reference
(`publish\001_Duetto_G_Major_Harpsichord\assessment.md` in the MAIN checkout only — `/publish/` is
gitignored like the corpus DBs, and the re-publish itself needs the main checkout — is the 25/30
baseline). The result is
recorded in the campaign doc §0; the operator's ear is the final gate, not the score.

---

## 9 · Session-start checklist (copy into the session's first message to itself)

- [ ] `wt.cmd <topic>` created; `git rebase --autostash master` clean; `.venv\Scripts\python.exe` used.
- [ ] Spec read in full, including its correction notes (the opening section in W5–W8; in-line in
      S0–W4) and "hard stops".
- [ ] Campaign doc §2 root, §4 brief, §5 ruling, §9 record for the item read.
- [ ] S0 artefacts the spec reads exist on `master` with the frozen stamp (or the session is S1).
- [ ] M008 counts re-measured for every module the spec names as capped or near cap.
- [ ] Every "X is unwired / has no reader / is a literal" claim re-grepped.
- [ ] Owed rulings identified and asked before the dependent part.
- [ ] Settled points and predictions written into the campaign doc §4 BEFORE code.
- [ ] The outstanding list open and empty at the commit gate; `validate.py` green; log written;
      operator asked to commit.
