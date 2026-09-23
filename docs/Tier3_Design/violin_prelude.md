# Solo violin prelude (BWV 1001–1006): what the cello taught, and the plan

**Status (2026-09-23): DESIGN, V1 build steps 1–3 in the worktree** — step 1, the line-engine
registry: the `solo_line` Form dispatches on the genre's `line_engine:` (`solo_line_engines.py`), the
cello's hooks moved verbatim into the `weave` engine, which reads the walk grammar from
`walk_grammar:`. Step 2, the walk extensions: the chain reads a `WalkPlan` (`domain_walk_plan.py`),
`bar_rules`/`draw_walk` take `admits` and `guarded` (the walk state gains `held`; a second
consecutive hold into a guarded bar is refused), `applied_dominants` takes `plain`, and the anchors
split into `admitted_roots` (an empty bar, unrefused, for the placement search) and `admitted` (the
refusal); the weave passes none of them. Step 3, the checker: P1 (`checker/repetition_pedal.py`)
spares an open-string pedal bariolage from `literal_repeat` in an unaccompanied bowed line, and the
repeat-run law reads the notes with chords intact; on the built checker F3 `literal_repeat` 7 → 5, the
cello's 10 → 8, `dead_repeat` 0 → 0 and 12 → 10, as §11.8 predicts. The cello checker calibration is
NOT re-mined in V1: its miner refused on a stale input stamp, and decision (i), taken under the
operator's delegation, carries it as documented drift for the cello campaign to re-mine after the
Stage-0 swap (§11.8, §11.13). Cello notes unmoved after each step (C, D, B♭, Dm, seed 1000). The
§11.14 corrections to the earlier sections are applied. No violin genre exists yet; rulings owed
(§10).
Evidence: a ten-slice
post-mortem of the cello prelude campaign (chronology, both halves of `cello_prelude.md`, the rules
layer, the defect record, the code, the ear record, the violin corpus, shared infrastructure, the
operator's principles), three independent plans (method, architecture, ear), two critics (lesson
compliance, feasibility against the repo), and two things measured today on the cello itself (§2.3).

## 1. Verdict

1. Build a **running-semiquaver solo violin prelude** as a second genre on the one `solo_line` Form,
   with each layer ruled from its own population — FORM and HARMONY from the seven bowed preludes
   (BWV 1006/1 + 1007/1–1012/1), IDIOM from the six violin running-line movements, INSTRUMENT facts
   from `violin.yaml` only — so no decision rests on one piece and no code or rule file names an
   instrument.
2. **Stage 0 is the sources**: BWV 1001–1012 audited against an independent edition, committed flat
   under a repo path with a manifest that `build_canonical` reads as the source of truth (ruled
   2026-09-23), certified in the worktree, swapped into the main checkout at a moment the operator
   names — because other sessions read the same DB.
3. **A crude violin piece goes to blind Bob in the first build session**, beside Stage 0 (composing
   never reads `canonical.db`), and it already carries the FRAME the ear holds: the key stated, the
   opening figure returning, a summit reached by a run, a real cadence (§2.3).
4. A rule gets in only as an **n/n law with n ≥ 2 inside its layer**, a **pool option with two
   witnesses of its own**, or a **listener sentence the operator adopts by ear**; bands and rates are
   diagnostics, never targets.
5. From then on **Bob's top-named fault is the next work item**, a change lands only on a whole-piece
   pass or a quoted before/after of the same seeds, and the campaign stops for re-planning if four
   landed stages or five sessions pass with no seed FIT.

## 2. The cello post-mortem in one page

### 2.1 The record

- **8 days, 44 commits** on cello paths (2026-09-16 → 23); the plan layer rebuilt **four** times, the
  surface **five** (tiles → cells → strands-as-targets → weave → weave + held figure); ~67k words of
  design docs; 21 miners, 20 of them with the population hard-coded in Python.
- **50 `solo_line_*` modules (2,809 statements); 17 unreachable from the Form** — the S4d cell path
  (tested, composing nothing: #0492's 11 reds and 18 greens over zero data) and the whole R10 rules
  island, built beside the live path and wired only in an uncommitted worktree that sat 276 commits
  behind master.
- **~19 blind Bob reads, every one NOT FIT.** The operator liked two moments and both were taken apart
  the same day: S4a ("a good start", then heard as *"very close to plagiarism of bwv1007"*), and the
  exact bass clock (*"clock2 is very close, starting to hear 2 voices well"*, 09-19), which S17 turned
  into a per-window coin at the family's average rate.
- **Master still composed from ONE named Bach piece** (`drawn_model`: BWV 1007 or 1009 — 29 structural
  read-sites against 3 pooled ones) after R8, R9 and R10 each retired that.

### 2.2 Three root failures (everything else is a symptom)

1. **The object was never settled before measuring.** Family, texture target (one line → compound
   melody → two woven voices, by operator redirection on days 3–4), what may be borrowed, the form's
   two archetypes, the figure as a HELD object — each was discovered after something had been built
   on its absence.
2. **Marginals where Bach holds a joint object — at every layer, fixed one layer at a time.** The
   figure redrawn per window (42 of 42 bar contours distinct against Bach's 28 of 42; #0513), weave
   members per slot, the clock's opening rate (marginal 0.524 vs Bach's conditional 0.629; #0491), the
   roof's class vs member, the register gap (S11.6), and — measured today — the whole FORM (§2.3).
3. **Statistics as the target instead of the listener's sentence.** Bands from n = 3, "laws" from 3/3
   of a hand-picked subset, Wilson floors moved by 0.004–0.011 over three sessions (#0491) while Bob
   refused 4 of 4 reads and the result was logged a "fault-scoped PASS". The operator said it four
   times (*"we're chasing statistics, not nice music"*); the work queue did not change.

**What worked, and is kept:** a listener's sentence turned into ONE measured quantity (S13.10 → S14,
the only time the ear heard "two voices"); the corpus used to REFUTE the obvious fix (S15.3, S16.4);
categorical n/n laws (the repeat-run law, 6/6 vs 0/2283, ear-released); the held figure (#0513, Bob:
*"it is the best thing here"*); the falling-fifth spine; the hand-read root grid; predictions written
before every compose.

### 2.3 Two confirmations measured today (2026-09-23, rescuing `s/cello-wire`)

- **A "law" from the spec subset refused every piece in G or D.** `form.yaml` promoted
  `apex_ceiling: G4 in every key` from 3/3 of the spec (1007/1008/1009) while its own mine listed
  1010 F4, 1011 D#4, 1012 G5 as counterexamples (3/6 of the family). A V chord in G or D has no G,
  so the walk admitted no root at the apex bar. The branch's gate ran only in C — the same blind spot
  as its own "every pedal on pitch class 0" fault. Operator ruling: a ceiling, not a pitch — then
  *"that seems to imply that we're hardcoding for cello"*; the apex is now its bar's chord's highest
  member inside the slice's MINED top band (`cello_prelude_rules_layer.md` S12.7).
- **The rules-drawn FORM is heard as worse than the copied one.** Two blind Bob reads of four pieces
  (the rescued rules-drawn form vs master's BWV-1007-copied form, same seeds): both rescued pieces NOT
  FIT in both reads and ranked below master's; master's took one FIT in each read. The rescued G
  piece: *"Pleasant for the first minute; after that it just circles the same octave"* (112 bars of
  3/4; the family's longest 3/4 prelude is 1006/1's 138 bars, the cello's longest 1009/1's 88). The
  rescued C piece opens without stating its key. What the ear held in the copied form, in Bob's words: *"a tonic pedal figure that returns,
  then a dominant pedal and cadential 6/4 peak that end in a real cadence"* — and he also heard the
  copy: *"one plan in two keys"*, *"the outline is borrowed"*. **Drawing a form from bands and
  archetypes removes the plagiarism and loses the FRAME.** The violin must build the frame as an
  object from the first piece (V1), never hope it emerges.

## 3. Lessons → structural rules

| # | Cello mistake | Root | Rule this plan enforces structurally |
|---|---|---|---|
| 1 | Texture changed three times in 48 h | REDIRECT | Family, texture sentence and "one line or two players?" are ruled BY EAR on rendered Bach before any mining tool exists; stage acceptance lines are quoted sentences |
| 2 | A named model was the plan (R4) and stayed live after three retirements | HABIT | The violin plan type has no source-piece field and no mandatory device; a test composes with no per-piece file on disk |
| 3 | Figure per window, clock per window, form from bands | MARGINAL | The PASSAGE (a figure held over one device) generates; bass and pedal are slots of its held figure; the FRAME is a plan object; only tables tagged FREE are drawn independently |
| 4 | Bands at n = 3 over a bimodal family; 54% of drafts rejected | STATS | The grammar loader refuses `min`/`max` keys; a quantity is a law, a pool option, or a listener sentence |
| 5 | `apex = G4` from the 3/3 spec subset | HABIT | Every rule file names its population (catalogue triples) and instrument; n/n is re-derived over the WHOLE declared population, counterexamples named |
| 6 | A C-only gate hid key-dependent faults twice | PROXY | Every confirming compose runs in four keys: B, G, B♭, B minor (a sharp key touching no 1006/1 landmark, open-string tonic low, none, minor; "tonic high" dropped by the E-slot ruling, §11.0) |
| 7 | Open strings in `style.yaml` AND `cello.yaml`; an absolute-MIDI top band | IDIOM | Instrument facts only through `Scoring`; register in instrument coordinates; lint + swap test (§7.3) |
| 8 | Bar vs window vs beat confused | UNIT | Atom = merged onset, grain = beat, bar = control; every mined header states its unit |
| 9 | 17 of 50 modules unreachable; wiring uncommitted 2 days | ACCRETION | One live path per genre; a `check_` test fails on an unreachable module, an unread grammar file, an empty population; a superseding commit deletes what it supersedes; nothing sits uncommitted past its session |
| 10 | The checker refused Bach and is silent on one line, so "error-clean" meant little | PROXY | Bach is made error-clean FIRST; every checker scope change ships with a fixture it must reject |
| 11 | Labels trusted: whole-suite files, wrong keys, 1006 filed as lute, ids shifted | LABEL | Stage 0 audit + a certify invariant; selection by catalogue triple, never a stored id |
| 12 | Gate references mined on populations the generator never makes; a circular probe | CIRCULAR | References mined with their law, conditioned on the generator; probes pre-registered with must-accept / must-reject fixtures and a predicted value |
| 13 | Approved properties lost; refusals relabelled passes | PROXY | A ledger of every sentence Bob credited, re-read on the same seeds before any landing; the landing rule is quoted in the commit |

## 4. Family and texture target

| Option | Members | n | Against |
|---|---|---|---|
| F1 | 1006/1 | 1 | Every rule is one piece's habit; R10 cannot be met |
| F2 openers | 1001/1, 1003/1, 1005/1, 1006/1 | 4 | Three textures, four encodings, 22–138 bars; needs a chord engine |
| F3 running violin | 1006/1, 1001/4, 1002/2, 1002/4, 1003/4, 1005/4 | 6 | The finales are binary dances — wrong evidence for FORM |
| F4 running preludes | 1006/1, 1007/1–1012/1 | 7 | Register confounded with instrument (median 73 vs 53–54) |
| **L, layered (recommended)** | FORM + HARMONY from F4, IDIOM from F3, INSTRUMENT from `violin.yaml` | 7 / 6 / – | The operator accepts that a violin prelude takes a prelude's form |

Only 1006/1 is a titled Preludio; the corpus measures it at 138 bars of 3/4, 0.991 semiquavers, 3
multi-note onsets in 1,629, apex E6 in bar 1, a 22-bar block (10–31) restated a fifth lower (60–81),
bariolage over pedals at 17–28 and 42–54, and it is filed as the LUTE suite with no scoring.

**Why layers:** holding a figure and bariolage each split the six violin movements, independently —
P(beat shape = previous) 1006/1 .342, 1001/4 .391, 1002/4 .205, 1005/4 .191, 1003/4 .128, 1002/2
.021; pedal-every-other-note share .263 / .000 / .004 / .272 / .000. Each is therefore a POOL OPTION
drawn whole; a band would land in the empty middle.

**What L commits to:** one running line, chords only at the close; minor keys from the first gate (4
of the 6 works are minor); the cello slice untouched. Three cello "laws" fail once 1006/1 is in the
population and become at most pool options (each still needing two witnesses): the apex inside the
dominant block (1006/1's is in bar 1), the 24-semitone final chord (1006/1 ends on one E6), leaving
home by bar 8 (1006/1 stays in E until ~bar 31).

**Texture sentence (for ruling Q2):** *"One unbroken running line of semiquavers. A figure is held
while the harmony changes under it; the lowest note lands on the same beat bar after bar; in pedal
passages an open string rings again and again against a voice walking by step. The key is stated at
the start and the opening comes back; the line climbs to a summit by a run, never a jump, and comes
home into a real cadence."*

## 5. Stage 0 — sources (RULED: committed, read by the build as the source of truth)

**5.1 Audit** — one manifest row per movement of 1001–1012, each check a committed tool with a fixture
it must reject; 1006/1 first.
- **Identity:** 1006 → Partita No. 3, violin (`bach_catalogue.yaml` filed it as a lute `Suite`; fixed
  at source with Stage 0, operator ruling Q7, 2026-09-23). The
  sonata openers keep an empty genre (a tempo mark is not a form) and are selected by catalogue triple.
- **Segmentation:** the whole-sonata file (`Sonata No.1 for Solo Violin in G_BWV1001.mid`) excluded;
  "Menuet I and II" stays one movement (a split renumbers later triples and gains the prelude
  nothing); the staged #0474 cello re-splits go in.
- **Bars, pickup, metre** against the comparator: 1006/1 is 138 full bars opening on a quaver rest
  (the `.note` header's `pickup 5/8` is fixed in the extractor rule that wrote it); cut time is stored
  as **2/2** (ruled) in the SEVEN movements the NBA writes alla breve — 1001/2, 1002/2, 1002/7, 1002/8,
  1003/4, 1005/2, 1006/3 (the MIDI wrote 4/4); 1011 (scordatura) and 1012 (five strings) contribute
  only instrument-free facts.
- **Repeats:** exact-lag detection (1001/4 = 54 + 82 ×2; 1003/4 = 24 + 34; 1005/4 = 42 + 60); the two
  passes compared note by note; each difference is a playback error (repaired through a committed
  table, the #0461/#0474 pattern) or a volta; folded at source with the fold map in the manifest and a
  test that unfolds it. The schema has no volta, so a movement with voltas stays unfolded.
- **Merge:** each file's encoding classified (onset coincidence, velocity, held-under share); a line
  split across tracks becomes one actuator at source (1006/1's E5 pedal alternates actuators 2 and 3
  in bars 17–28 — one line, bariolage, not two voices).
- **Other:** the Adagios' 32nds are Bach's text (nothing stripped); every stop passes
  `multistop_reachable`; echo velocities and gate times recorded, never mined.

**5.2 Comparator.** An independent, machine-readable, public-domain edition chosen at V0 — the
download is put to the operator first. A mechanical bar-by-bar diff; two agents read the scan only
where it disagrees; a bar still disputed is marked `open` and no rule reads it.

**5.3 Committed path.** Proposed `corpus\sources\bach\`, FLAT (the roster is a flat `os.listdir` at
three sites — `canonical_full_build.py:62`, `canonical_inputs.py:124`, `canonical_certify.py:135` —
and a file's identity comes from its basename): `bwv1001_01.mid` … `bwv1012_07.mid` (the
`FILE_SOURCE_BWV` form `source_names` parses), `_manifest.yaml` (triple, sha256, original path + sha,
each repair with evidence, fold map, notated facts, encoding, open bars), `_readme.md`. `.gitignore`
ignores only `/corpus/*.db*`, `samples`, `subjects`, so it is tracked; CLAUDE.md's "corpus/ is
main-checkout only" wording changes in the same commit.

**5.4 Build change — BUILT on `s/violin-sources`** (drivers in `tools\corpus`; only
`src/corpus/tools/canonical/` writes the DB): the committed folder is a second source root, walked
through ONE listing (`source_roots.offered_sources`) by `source_roster`, `roster_on_disk` and certify
invariant 1; a committed file is stored in `tFile.path` under the repo-relative token
`<repo>/corpus/sources/bach/<name>`, resolved against the running checkout (`checkout_roots` refuses a
`--committed` folder that is not this checkout's own), so a worktree-built DB is CURRENT in main; text
inputs are fingerprinted in git's stored form (CRLF→LF), `.mid` bytes raw, so a line-ending difference
between checkouts never plans a REBUILD; the E: copies go into `source_exclusions.yaml` as
`superseded_by_committed` (74 rows, generated from the manifest's `supersedes`); the manifest joins
`input_paths()`; `build_canonical.cmd` passes `--committed`. Consequence: every movement id renumbers
(the committed files load first), so no artefact stamped before Stage 0 may be joined to the new DB by
id (§5.6).

**5.5 Certify invariant 19 — BUILT.** The folder and the manifest name the same files; the manifest's
`supersedes` equals the exclusions; each manifest movement has exactly one `tFile`, under the token,
at the manifest sha, holding one movement of the claimed work whose metre, key, notes, bars, actuator
count and instrument equal the manifest; no claimed work from another root; no fold leaves a repeat.
Must reject: a sha mismatch, a duplicate from E:, a bar count off by one, an unfolded repeat, a fold
over silence, an unmanifested file, an exclusion nothing supersedes, a wrong metre, a second actuator,
a defaulted instrument.

**5.6 Re-mine: predicted, then verified through the old→new id map (#0523).** Scope decided under
the operator's delegation, 2026-09-23. Stage 0 re-mines the SIX staged pipeline slices (canon2v,
duetti, inventions, motion_preludes, preludes, sinfonias) against the final Stage-0 DB, in their own
commit right after the sources and before the swap. The map is joined on (`tFile.path`, ordinal); it
CHECKS the re-mine and never repoints anything. Every other mined artefact that touches 1001–1012 or
stores an id keeps its stamp until its owner regenerates it: the side files (two are read at compose
time, `interior_cadence.yaml` and `preludes/prelude_journey.yaml`), the live-read tables, both
`register_frame.yaml` (RQ14), `cello_preludes/` with its models and grammar, `nvoice/`,
`data/cadences/bach_finals.json` and `data/grammars/` — the full list is in `data/mined/_readme.md`
§ *The 2026-09-23 re-mine*. Stop on any unpredicted move.

**5.7 Swap — other sessions read this DB.** Build, certify and commit on `s/violin-sources` against
the worktree's own DB copy; then, at the operator's moment, in one sitting: ff master → `git rebase
--autostash master` in main → check readers (ListAgents + ask; Windows refuses to rename an open
file) → swap, keeping `.prev-<date>` → `build_canonical.cmd` in main must no-op with certify green, or
rename back → regenerate the `.note` extractions.

## 6. Method at tiny n

**6.1 One population per layer.**

| Layer | Population | Governs |
|---|---|---|
| Instrument | `violin.yaml` via `Scoring` | Compass, strings, stop geometry, caps on held and rolled chords |
| Form | F4 (7), register in instrument coordinates | Frame, archetypes, passage kinds, devices, summit, close |
| Harmony | Hand-read 1007–1009 + 1006/1 read by two readers; 1005/4 as a check | Walk, applied dominants (shared grid, journey, speller unchanged) |
| Idiom | F3 (6, finales folded), the six cello preludes as control | Figure hold, bariolage, the repeat law, leaps |

A fact that holds in F3 AND the cello control is instrument-free. V1 reads the hand-read cello
`walk_free.yaml` marked PROVISIONAL (harmony is a fact about preludes — the declared population minus
one, not a fallback); V4 re-promotes it with 1006/1.

**6.2 Units.** Atom: the merged onset (never `vMovementStrict`, which drops 1006/1). Grain: the beat,
the bar as control (1006/1's commonest shape covers .191 of beats but .101 of bars). PASSAGE: a
maximal run whose descriptor (contour, pitch identity, chord-member order) repeats at a constant
period for ≥ 3 cycles; record = kind, period, cycle, register on entry/exit, device, joint. Must
accept 1006/1 bars 17–28 as one pedal passage; must reject shuffled Bach and cello seed 1000.

**6.3 Admission.**
- **Law:** n/n with n ≥ 2 in its layer, stated as a spine plus a short named partner list, enforced
  by construction, a checker, and a fixture it must reject. The repeat law holds 6/6 on the cello
  and 28/28 on 1006/1 but is promoted for violin only when the other five F3 members pass (1006/1
  alone would repeat the 3/3 error); its RATE is not part of it.
- **Pool option:** drawn whole; EACH option needs two witnesses.
- **Listener sentence:** the only door for a one-witness gesture — the operator names it after
  hearing it (Q4), at most two, realised as classes, never in their source's order.
- **Diagnostic:** bands and rates go into reports only; a rule that flips when one member is added is
  marked [WEAK].

**6.4 Class identity before admission.** A class needs a structural definition, a must-accept fixture
per witness and a near-miss it must reject — lumping unlike things is how the cello's 3/3 laws were
made. "The opening returns before the close" (1009/1 bar 87 = bar 1, exact; 1006/1 bars 136–137, a
near return of bars 1–2): n = 2, admitted. "A block restated in another key" (1006/1 10–31 → 60–81):
n = 1, WEAK. "Pedal passage" (1006/1, 1005/4, 1007 31–37, 1009): n = 4, admitted.

**6.5 What may be read.** Study code reads anything and lives test/checker-side. Rule files hold
types, pools, laws, device records — a piece named only in provenance, never bar numbers, a passage
order longer than two, a key sequence, a total length, or an absolute pitch. Compose reads only rule
files, `violin.yaml` and the brief.

**6.6 Anti-copy gates** (checker/test side, where the per-piece data lives). HARD: no 4 consecutive
bars share contour + roots with a source (the plagiarism he heard was figure + form); no 3 consecutive
passage records in a source's order; no two of 20 seeds share a phase tiling or a bar count. REPORTED
to Bob: exact interval runs > 13 (Bach's own maximum across 45 pairs of different pieces). A hit is a
DESIGN fault — no redraw, no skipped seed (L021, L030).

## 7. Architecture

**7.1 One sounding voice with ranked implied voices.** In runs with a pedal every other note the
pedal is rarely the lowest note — 8 of 43 in 1006/1, 0 of 24 in 1005/4, 4 of 55 in cello 1007–1009 —
so a pedal tied to the bass (`solo_line_bass_rules.py:115`) cannot write the violin idiom, and
separate sounding voices would make every bariolage crossing an L004 fault. `voice_count` stays 1;
each passage carries 2–3 RANKS (pedal / principal / secondary) with register targets, held in a
Form-local `ImpliedRank` entered as the violin's row in `prelude_voices.md` §4.2 so N-voice S1.0 can
absorb it later (Q8).

**7.2 What in `solo_line` is cello-specific.**

| Where | Cello fact | For the violin |
|---|---|---|
| `ModelPlan` | model name, MANDATORY dominant block (`domain_model_plan.py` asserts it), five model-read surface tables | a new rules-only plan type |
| `_surface` | a model file chosen by metre (S6.4) | not used — the passage surface |
| `apex_seat` | the slice's top band, absolute MIDI | instrument coordinates |
| `rules_plan._apex` | apex inside the dominant block | a pool option |
| `bass_grammar`, `bass_rules:115` | open strings from `style.yaml`; pedal only in the bass | `Scoring`; pedal at any rank |
| `clock:116`, `weave_figure` | a per-window coin; `round(hold/0.200)` | not used |
| `solo_line_close` | `[7,16,24]`, ignoring `max_simultaneous` | a line-source row + `multistop_reachable` |
| `repeat_runs`, archetypes | measured on cello | re-measured on F3 / F4 |
| `genre_fixture.py` | one genre per Form | parameterised over genres first |

**7.3 Instrument-general by construction.** Instrument facts only through `Scoring` (the copy in
`style.yaml` deleted, moving 0 notes); each rule file declares population and instrument and the slice
refuses a mismatched consort; register in instrument coordinates (e.g. the apex N semitones above the
top open string — re-measured); a lint refuses instrument names and pitch literals in the Form, the
checker and the grammar files — proposed as law **M011**, sibling of M010 (Q6); a **swap test**
composes on a test instrument a fifth lower and every register decision must move with it (a literal
apex is its must-reject fixture).

**7.4 Reused, restated, built, deleted.**
- **Reused unchanged:** slice indirection, the walk chain (`pinned_bars`), applied dominants, the
  harmonic grid, key journey, speller, trace, R7 promotion with record-pool entries, the piece-free
  valve test, the shape of the #0491 law, engraving (`engrave_solo`, `staff_clef`).
- **Restated, moving 0 cello notes** (E011 screen in C, a sharp key, a flat key, a minor key): open
  strings via `Scoring`; `block` optional; apex placement a record field.
- **Built new, selected by `line_engine: passage`** (the engine registry, `solo_line_engines.py`):
  the plan type; the passage surface (≤ 6 modules, ≤ 80 SLOC each); `ImpliedRank`; idiom checkers;
  the anti-copy gates; a one-body violin consort (none exists — `violin_solo` is a two-voice rig);
  `gm_program: 40`; caps of 2 held / 4 rolled. Before writing it, audit the held-figure mechanisms the ear already approved (keyboard A1b, duetto
  Device E).
- **Kept in V1 (Q14):** the S4d cell path, with its tests; the commit names #0492's reds (§11.9).
  V1 deletes nothing (§11.9), so the unreachable synth modules this line once listed with it
  (`solo_line_synth_spans`, `_synth_draw`, `_synth_bands`, read only by `tests/solo_line_synth_test.py`)
  also stay, the cello campaign's to retire.
- **Never carried over:** model files, the metre-chosen surface, the weave's per-slot marginals, the
  per-window coin, `strands.yaml` bands, cello-mined numbers.

**7.5 Plan object, frame and succession.** The plan is drawn ONCE per (slice, seed, mode) and cached
(the cello derived it five times per compose). Its first field is the **FRAME**, in the Q11 order —
the opening figure (Q4) → statement (the key stated over a tonic pedal figure) → departure → the
approach (a dominant pedal) → summit reached by a run → cadence → return of the opening figure → the
final bar; the return comes in the close, after the summit (Q11, §11.2) — the thing Bob held in the
copied form and missed in the drawn one (§2.3). Inside the frame: the archetype gives phase kinds;
each phase's devices are drawn whole; a passage spans one device (a run lies inside one key region in 14 of 19
cello cases); passage kind and figure type are drawn together as one record; the figure changes only
at a joint, exit register sets the next entry, and a joint thins the motion without stopping it
(ruling 2026-09-19). The held figure is an explicit list of cycles, never a modulus on a slot index
(L028).

**7.6 Independence from the cello rescue.** The violin branches from **master**, not from
`s/cello-wire-rescue`: the rescue is awaiting the operator's audition after Bob refused it, and the
violin needs none of its surface — only the genre-agnostic pieces in §7.4, which master already has.
If the rescue lands, the two surfaces coexist until V6.

## 8. Build stages

**Common gate, in order:** prediction written → ONE confirming compose in B, G, B♭, B minor (E-slot ruling) →
checker E010 zero errors → blind Bob (`.note` + `bob.md` only) → Chaz.

**Landing rule (quoted in each commit):** Bob rates every seed FIT; or before/after reads of the same
seeds show the target fault gone, no credited sentence lost, and no new fault ranked above it. If the
stage's own sentence is refused: stop and re-analyse, never tune a knob. Bob is refuted only by
measuring the same thing at the bars he named.

**Ledgers:** Bob's top three faults per seed; sentences he credited; refuted claims; do-not-re-propose
(fixed windows, exact intervals as the measure, boosting one shape, widening a band, a per-window
coin, an apex at a fixed pitch, a form drawn without its frame).

**The operator's ear:** after V0r has certified the violin SOUND on Bach's own notes, and then every
third landed stage — the new version alone, never an A/B.

**Budget:** stop and go back to the operator if no seed is FIT after four landed stages or five build
sessions.

- **V0 · Sources** (§5), in parallel with V0r and V1. *Prediction:* the only moves are 1006 leaving the
  keyboard slices, the #0474 repairs, renumbered ids. *Stop:* any unexplained move.
- **V0r · Sound and ear rulings** (day one). A one-body violin consort and a tuned short-bow patch,
  certified by probe (the cello was judged through a wrong sound for five rounds). He judges the sound
  on Bach's notes first, then answers Q1–Q5 on rendered excerpts: 1006/1 bars 1–28, a bariolage
  stretch of 1005/4, the opening of 1009.
- **V1 · Crude first piece WITH its frame** (session one; no violin-mined number). The plan type +
  genre-parameterised tests; the genre and consort; the FRAME (§7.5) from listener sentences; two
  passage kinds — a held broken chord with the bass on a fixed beat, and a pedal passage with an
  open-string pedal at any rank; the shared key journey, the PROVISIONAL walk, a plain cadence; the
  S4d cell path kept (Q14). *Checker first:* the hard `literal_repeat` rule (ruled 2026-07-11) is predicted
  to refuse 1006/1 itself (bar 17: G♯5–E5 six times) — confirm, then rescope per Q5, still rejecting a
  rut on stopped strings. *Sentence:* "It states its key, the opening comes back, each bar sounds like
  the one before with the lowest note on the same beat, and the pattern changes when the harmony
  does." *Prediction:* Bob credits the frame and the held figure and names the middle ("wanders") next.
  *Stop:* a new figure every bar, a lurching bass, a frame the ear cannot find, or a redraw loop.
- **V2 · Measure and calibrate** (pre-registered, on the certified DB): passage tables for F3/F4;
  hand-read roots of 1006/1 and 1005/4, each bar firm or open; law admission (the repeat law predicted
  6/6 on F3); class identities; the form × idiom association test (if they co-vary, one record). The
  single-line harmony checks (cello S8.6) calibrated until F3 and F4 are error-clean. *Stop:* fixtures
  that do not separate, a law that refuses Bach, a whole class exempted.
- **V3 onward — Bob's top fault first.** Default order follows the cello's recurring faults, never
  1006/1's section order.
  - **V3 · Direction.** *"The line climbs to a summit by a run, never a jump, and comes down into the
    close."* (Bach's final top sits 0–8 below the apex; the cello copy sat 12 below; leaps over an
    octave .007 in 1006/1 vs .143 in the cello's seed 1000.)
  - **V4 · Mined succession.** *"It goes somewhere; arrivals thin the motion without stopping it."* F4
    archetypes and devices replace V1's provisional form INSIDE the frame; harmony gains 1006/1.
    *Stop:* a hard anti-copy hit.
  - **V5 · Close.** *"It ends with a cadence in the violin's chords; it does not just stop."* (1001/1
    and 1002/1 end on 4-note chords spanning 24 semitones.) *Stop:* a chord that cannot be held.
  - **V6 · Cello on the passage surface.** Gate: a blind Bob pass keeping every credited cello
    sentence; then delete the weave, the model files and their tests. *Stop:* two refusals, then the
    operator rules on parking the weave.

**Global stops:** a follow-on fault; a second recompose of the same change; a surprise; the same top
fault surviving two landings; E011 on a gap no listener named; the budget.

## 9. What the goal requires that this plan does not address

- **Taste** — whether it is good or interesting is the operator's to judge.
- **Sound** — timbre, felt tempo (#0486 derives 59 for the cello, probably too slow), bowing; Bob
  cannot take these measurements.
- **Echo pairs** — no dynamics layer, and Bob cannot read dynamics.
- **The chordal sonata openers (F2)** — a chord engine, an L004 ruling for a string instrument, the
  arioso surface; a later genre.
- **Work owned elsewhere** — N-voice S1.0 and the `RegisterFrame` merge, harmony changing within a bar
  (S3c), engraving of multi-stops.
- **Plagiarism** is gated, not proven absent.
- **Cello debts** — the rescue's own Bob refusal, #0492, `[1009-F]`, the cello-bow patch, #0513.
- **Keyboard numbers that move when 1006 leaves those slices** — their owners judge them.

## 10. Rulings owed

**RULED 2026-09-23** (after the V0r excerpts, `d:\downloads\serenda\BACH_reference_violin_v0r\`): **Q1
layered**, **Q2 the texture sentence confirmed** as Bob's acceptance line, **Q3 one violin, one line**,
**Q5 a repeated figure over an open-string pedal passes** (a stopped-string rut is still refused), **Q10
`corpus\sources\bach\`, flat**; and the comparator download (the Bach Violin Dataset's public-domain
MusicXML, 56 files) approved. The operator heard Bach's own Preludio
through the VPO violin (`violin_unaccompanied`, certified) and called it *"brilliant"* — the sound is not
the first need.

**RULED 2026-09-23, later the same day:**
- **Sources:** the NBA (VI/1, from the autograph) is the authority; the committed file holds the
  WRITTEN notes, ornaments go into the manifest as marks; **Q7 (a)** fix BWV 1006 (Partita No. 3, violin)
  and accept the keyboard-slice moves; 1001/1 bar 21 repaired to the NBA's printed triplet (the
  overfilled-beat policy does not govern a printed triplet); CLAUDE.md's "corpus/ is main-checkout
  only" rewritten for the committed root; the audit evidence (the comparator and the rendered NBA pages,
  never committed) lives in `d:\downloads\serenda\sources\`.
- **V1:** Q4 the opening is the class 1006/1 and 1009/1 share (a two-octave fall T+24 → T through the
  tonic chord, one or two bars) in a figure of our own; Q5b P1 only; Q11 the opening returns in the
  close after the summit; Q13 minor departs to III, PROVISIONAL; Q14 the cello's S4d path is kept;
  **Q15** the pin passage (5 bars), the arrival (2 bars) and the summit run (7 steps) are PROVISIONAL
  doors with honest provenance — Bach holds a pin against a stepwise walker only in 1006/1 bars 13–28, so
  no length is witnessed for the joint; the sharp-key gate slot is **not E** (the E piece traced 1006/1's
  outline) but a sharp key touching no 1006/1 landmark; **Q16** the close's leaps are built and predicted
  (V3 owns them; the witnessed repair is a run from the pedal note, 1007/1 37–39, 1008/1 43–44); the
  design is finalised without further critique rounds and built.
- **Still owed:** Q6 (law M011), Q8 (N-voice), Q9 (budget).

1. **Family** (after hearing the V0r excerpts): (a) F1, (b) F2, (c) F3, (d) F4, **(e) layered —
   recommended**, the only option where every layer has two witnesses of its own kind.
2. **Texture sentence (§4):** **(a) confirm — recommended**, it becomes Bob's acceptance line; (b)
   reword.
3. **1006/1 bars 17–28 — do you hear** **(a) one line — recommended** (`voice_count` 1, ranked implied
   voices), or (b) two players?
4. **Gestures only 1006/1 has** (the opening call, the block a fifth lower, the early summit): (a) none;
   **(b) up to two you name after hearing them, as classes, never in 1006/1's order — recommended**;
   (c) literally.
5. **`literal_repeat` (your 2026-07-11 ruling):** may a repeated cell pass when it holds an open-string
   pedal against a moving voice within one bar? **(a) yes — recommended**, with a stopped-string rut as
   its must-reject case (otherwise the checker refuses the Preludio itself); (b) no.
6. **"No code names an instrument" as law M011**, with the lint and the swap test: **(a) yes —
   recommended**; (b) no.
7. **BWV 1006's catalogue entry:** **(a) fix it and accept the predicted moves in the keyboard slices
   — recommended** (your stretto ruling: *"fix it, and accept re-certification"*); (b) fix and pin 1006/1
   into the keyboard populations; (c) leave it.
8. **N-voice S1.0:** **(a) the violin builds its ranks inside the Form now, S1.0 absorbs them later —
   recommended**; (b) wait for S1.0.
9. **Budget:** stop and re-plan if no seed is FIT after four landed stages or five sessions — **(a) yes
   — recommended**; (b) another bound.
10. **Source path** (the rule itself is RULED): **`corpus\sources\bach\`, flat — recommended**; or
    another committed path you name.

## 11. V1 as designed (final, 2026-09-23)

**Verdict: build V1 now. Start with the cello identity screen (§11.10 step 1). No ruling is owed.**

Changes since revision 3:
- **B major replaces E** (E-slot ruling; measured against F♯). The gate is B early h1, G late h2, B♭ late h1, and B minor early h2. No gate piece touches a 1006/1 landmark in pitch; fault 6 names the transposed ones. Plan §3 row 6's "open-string tonic high" is dropped by ruling.
- **The summit is the witnessed cadential 6/4 over D**, resolved to V inside the bar. The apex is the lowest tonic-triad member above T+24.
- **Q15's provenance is honest.**
- **Fixture (b) now fails under the adopted re-fit.**
- **Re-fits read the grid's realised chords,** including M1's applied dominants.
- **Every other critic item is applied** (§11.14).

**Measured (§11.11):**
- 14/14 gate placements are on candidate #1.
- 505,924 walks give 563,216 surface realisations, all clean.
- 4,200 lines through the real `check_piece` (real grid, P1): 0 errors, 0 loops.
- All 24 tonics place (72/72), with 0 failures and 0 errors in 2,880 lines.

**Evidence** (code at worktree HEAD `00dd0d069`): the scripts in `C:\Users\Momo\AppData\Local\Temp\claude\D--projects-serenda\aa989e37-8321-4eb9-9968-7de7c8c1ba08\scratchpad\v1\final\`, cited by name below.
- `v1f.py` is the model: the real `solo_line_walk.step` over the real `walk_free.yaml`, with `grid_harmony` chords, applied dominants, the surface and an exact census.
- `realcheck.py` runs the real `check_piece` on the real grid, with P1.
- Also re-run: `designer_r1\fixtures_v3.py`, `bach_p1.py`, `dead_p.py`, `leapshare.py`, and Study C's `stmt.py`, `basic.py`, `close.py`, `dump2.py`, `heldruns.py`, `appr.py`.

### 11.0 Rulings and door tags

| Id | Ruling | Governs |
|---|---|---|
| Q1 | layered | §6.1 |
| Q2 | the texture sentence is Bob's acceptance line; a `door: sentence` quotes its clause | Q2 doors |
| Q3 | one violin, one line | `voice_count: 1` |
| Q4 | the opening is the class 1006/1 and 1009/1 share, a figure of our own | §11.3 |
| Q5, Q5b | P1 only | §11.8 |
| Q11 | the return comes in the close, after the summit | §11.2 |
| Q13 | minor departs to III, PROVISIONAL [WEAK] | `frame.yaml` |
| Q14 | keep S4d | §11.9 |
| **Q15** (2026-09-23) | *"yes, provisional"*: pin passage 5 bars, arrival 2 bars, summit run 7 steps, each `door: provisional, ruled: Q15`, retired at V2 by the passage tables | §11.2, §11.4, §11.5 |
| **E-slot** (2026-09-23) | *"replace E"*: the sharp-key gate slot is a sharp key whose V1 piece touches no 1006/1 landmark | §11.11, §11.12 |
| **Q16** (2026-09-23) | *"build, predict it"*: the close's leaps are built as designed and named as predicted fault 3; V3 owns the close's register and pre-empts V2 if Bob names them | §11.5, §11.12 |

Q6–Q9 are owed and are not assumed.

**The loader refuses:**
- a one-witness value without `door:` and `ruled: <id>`;
- an id missing from the file's `rulings:` header (id, date, quoted ruling);
- any `min`, `max` or `band` key.

**Q15 provenance, written into the rule files.** V1's pin passage is a **joint** object: a pin at fixed beat positions, plus a voice walking one scale step per bar with W on slot 1. Bach holds this joint in **one passage only, 1006/1 bars 13–28** (restated at 63–78).
- **The walker's steps:** once per bar for four bars (D♯5 D5 C♯5 B4, bars 18–21, partly chromatic).
- **Then:** every second bar, alternating with the upper rank (B4 A4 G♯4 F♯4 over 22–28, against G♯5 F♯5 E5 D♯5).
- **No length of the joint is witnessed.**

A pin-only count also finds the records below, and none of them witnesses the joint (`dump2.py`):

| Record | What it is |
|---|---|
| 1006/1 46–49 | a held broken chord over a G♯3 bass pedal |
| 1006/1 130–133 | the close before the cadence at 134: E5 on every other note over a line moving inside each bar (lowest B4 A4 G♯4 A4) |
| 1007/1 32–36 | a repeated open A3 over the D3 dominant bass (lowest D3 D3 D3 G3 E3) |
| 1009/1 29–32 | a pin over a rising lowest line, B2 B2 C3 C3 |
| 1009/1 45–60 | a G2 bass pedal, lowest in all 16 bars |
| 1005/4 5–14, 89–104 (F3) | a pin over a 4-bar unit stated twice (E4 E4 F4 D4; B3 B3 C4 A3 \| B3 B3 C4 C4; C♯4 C♯4 D4 B3 \| C♯4 C♯4 D4 D4) |

So each of these carries `door: provisional, ruled: Q15` with this provenance:
- `pin_length: 5`;
- `arrival_length: 2` (1006/1 134–135; 1009/1's arrival is 6);
- `summit_run_steps: 7` (1006/1 bar 8, E5→E6).

**Why not L = 4:** it walks only 8 of the 14 gate placements, and every late one fails. A 4-note walker stepping every bar cannot close its region V→I and then lead into V of X. That is a consequence of the one-step-per-bar door, not of Bach.

### 11.1 What V1 must earn, and what it leaves out

**It must earn** the §8 V1 sentence and two Q2 clauses:
- *"climbs to a summit by a run, never a jump, and comes home into a real cadence"*, in all four pieces;
- *"an open string rings again and again against a voice walking by step"*, in G and B minor.

**It leaves out:**
- violin-mined numbers; the cello walk grammar is read, PROVISIONAL;
- chords (V5); the 7/7 law "chords in the last 8 bars" is knowingly broken;
- 4/4;
- devices and archetypes (V4);
- register beyond the entry rules (V3).

### 11.2 The frame, in the Q11 order

**Coordinates come only from `Scoring`:**
- O_low and O_top: the lowest and highest open strings;
- T and D: the lowest tonic and the lowest dominant at or above O_low;
- the compass [lo, hi].

**The apex** is the lowest tonic-triad member strictly above T+24: T+28 in major, T+27 in minor. In the gate that is D♯6, B5, D6 and D6.
- It must be strictly above T+24 because the head opens there and the apex must be the unique maximum.
- Placement asserts apex ≤ hi (L021). The highest apex in any key is 94.

**Summit harmony** is a pool option with two witnesses: the apex over a cadential 6/4 on the dominant bass, at 1007/1 bar 39 (G4 over D3) and 1011/1 bar 220 (E♭4 over G2).
- **Walk and surface.** The walk keeps the bar V (`cadence−1`, `solo_line_walk_anchors.py:59-66`). The surface resolves the 6/4 inside the bar, because the summit ends the dominant pedal (the Q2 door below).
- **Where each witness resolves.** 1011/1 220 resolves inside its bar; 1007/1 resolves across bars 40–41.
- **The apex member** is 1011/1's, the 6 at T+27. 1007/1's apex is the 4, at T+24.

**Laws** (F4, re-run with `close.py`, `stmt.py` and `basic.py`):
- the first onset is the tonic (7/7);
- the last bar spans T..T+24 (6/6; 1012 excluded, and it holds too);
- the top of the last two bars is the highest tonic ≤ apex (7/7);
- the apex is above O_top and ≥ T+24 (6/6);
- the departure has an applied dominant, and the close goes V→I from the home V (7/7).

**Pools.** Each option is drawn whole, by one `rng.choice` in file order, with no weights.
- **Timing by mode:**
  - major: early (1007, 1009, 1012) or late (1006, 1010);
  - minor: early only (1008, 1011 whole) [WEAK].
- **Head:** h ∈ {1, 2} (Q4).
- **Statement:** a 5-bar tonic pedal (1006/1 3–7; 1007/1 1–5). The others run 1, 1, 3, 4 and 9 bars.
- **Approach:** a 4-bar dominant pedal (1008/1 43–46, lowest A3 throughout; 1011/1 171–174, G2). The others run 3, 5, 7 and 17 bars; 1010 has none.
  - **The summit in the pedal's last bar is `door: sentence, ruled: Q2`.** No witness puts it there:
    - 1008/1's summit G4 is bar 44, the pedal's second bar;
    - 1007/1's is bar 39, the third bar of its D3 pedal (37–41);
    - 1011/1 171–174 reaches only C4 and holds none of its D♯4 apex touches (164, 182, 220).
- **M1:** a held `fall` of 3 bars, witnessed in the departure role by 1010/1 27–29 and 46–48 (`heldruns.py`) [WEAK: one piece]. 1006/1 120–122 is withdrawn from this row: it is 1006/1's approach, which the approach pool already counts.
- **Return:** the cadence comes first, then the return over I (1006/1 134 → 136; 1009/1 81 → 87).

**Sections** (reused `PlanBars`, `domain_model_parts.py:37-43`):

| # | Role | Bars | Walk | Surface | Entry register |
|---|---|---|---|---|---|
| 1 | head | h | I (`phase_degrees`) | §11.3 | T+24 |
| 2 | statement | 5 | `PlanPedal(I, changes_harmony=True)`; bar 1 admits roots holding T; region 0 closes V→I | `fall`, bass T | complete voicing above T |
| 3 | home (late, major) | L | own region; bar 1 = I | `pin` | §11.4 |
| 4 | M1 | 3 | bar 1 = V of X | `fall`, free bass | the V-of-X member nearest T+12 whose close voicing stays ≤ apex−1 |
| 5 | M2 | L | bar 1 = I of X | `pin` | §11.4 |
| 6 | approach | 3 | `PlanPedal(V, changes_harmony=True)` over approach + summit = `block` | `fall`, bass D | complete voicing above D |
| 7 | summit | 1 | `cadence−1` = V | §11.5 | D |
| 8 | arrival | A | arch span **`close`** (bar 1 = cadence = I); `PlanPedal(I, changes_harmony=True)` | `fall`, bass T | as the statement |
| 9 | return | h | I | the head's notes | T+24 |
| 10 | final | 1 | I | §11.5 | T |

- **The arrival's pedal must change harmony.** A static pedal pins every bar to V (`:63-64`), and `admitted` would then assert at the cadence.
- **X** is V in major and III in minor (Q13).
- **Length:** 20 + 2h bars early and 25 + 2h late, against Bach's 42–138.

**Joints** (every walk, `joints_final.py`). Every joint changes the figure or the bass.
- **Statement→M1** keeps the figure and changes the bass, from pinned T to a V-of-X member. Its root pitch class can still hold: in B, 7,854 of 31,020 walks go C♯ minor (II of B) → C♯ major (V of F♯), with E→E♯ at the seam.
- **G late's home→M1** is II → V of X in every walk (A minor → A major), and the figure changes there.
- **Every other joint where the root holds** changes the figure.

### 11.3 The opening (Q4), as in revision 3

**Conditions:**
1. The first onset is T+24, with nothing sounding above it.
2. Nothing sounds below T, and T opens the next bar.
3. Every beat head is a tonic-triad member.
4. The beat heads never rise.
5. The head lasts 1 or 2 bars.
6. No beat head inside the head equals T.

**Fixtures:**
- Must accept: 1009/1 bar 1; 1006/1 1–2.
- Must reject: 1007/1 bar 1; 1010/1 bar 1; a one-octave fall; T+24 T+19 T+16 T+12 | T T+4 T+7 T+4 ×2 (which fails condition 6 only).

**Figures,** as (member, scale offset) with m0 = T+24 … m6 = T:
- h1: `(0,0)(1,+1)(1,0)(2,+1)(2,0)(3,+1)(3,0)(4,+1)(4,0)(5,+1)(5,0)(6,+1)`
- h2: `(0,0)(1,+1)(1,0)(0,0)|(1,0)(2,+1)(2,0)(1,0)|(2,0)(3,+1)(3,0)(2,0)|(3,0)(4,+1)(4,0)(3,0)|(4,0)(5,+1)(5,0)(4,0)|(5,0)(4,0)(5,+1)(6,+1)`

All 8 final heads meet all six conditions, with no x–step–x (`headcheck_final.py`).

### 11.4 Passages

| Figure | 3/4 cycle | Class witnesses |
|---|---|---|
| `fall` (HELD) | (bass top upper inner)(top upper inner upper)(top inner upper inner) | one rank pattern held ≥ 3 bars, lowest on slot 1: 1006/1 120–122; 1001/4 160–163 |
| `pin`, stopped (HELD) | (W P O P)(O P W P)(W P O P) | 1006/1 46–49 (C♯5); 1005/4 89–96 (G4) |
| `pin`, open (PEDAL) | (W P O P) ×3 | 1006/1 13–28 (E5); 1005/4 97–104 (A4) |

W is the walker, P the pin and O the other rank. Figures are explicit per-beat tuples, with onsets by accumulation (L028).

**Loader invariants** (each with a must-reject fixture):
- the `fall` bass sounds once, on slot 1;
- W is on slot 1;
- P sits at fixed positions;
- open cycles only on open strings.

**Near-misses:**
- 1006/1 bar 7 against `fall`;
- bar 4 against `pin`;
- E5 F♯5 D♯5 E5 against PEDAL.

**Pins** (`passages.yaml`): each is degree 1 or 5 of its region.
- **Candidate order:** open strings first, then nearness to the home T+12, then degree 1.
- **Walker order:** below the pin before above it, entering nearest the pin.

**Placement search.** `solo_line_walk_anchors.admitted` (`:41-51`; its only caller is `solo_line_walk_rules.py:49`) splits in two:
- `admitted_roots(*, plan, keys, regions, admits) -> list[frozenset[int]]`, which may return an empty set;
- `admitted`, which keeps the `:49` assert for `bar_rules`.

`placed_frame` then works through the candidates in order:
1. Skip any combination with an empty bar.
2. Run `bar_rules` and `backward` on the rest, and take the first whose start state is live.
3. If none is live, assert, naming every candidate tried (L021).

There is no try/except (L001) and one copy of the anchors (A007). Over all 24 tonics, 402 candidates are skipped, all on an empty bar.

**The walker** goes **down only**, one scale step per bar, over L notes.
- **Position:** below the pin if it fits above the floor, otherwise above it (≤ apex−1).
- **Tag:** `door: sentence, ruled: Q2` (*"against a voice walking by step"*).
- **Provenance:** the clause covers "by step" only. The one-step-per-bar rate comes from 1006/1 18–21 alone, partly chromatic. From bar 22, Bach steps every second bar, alternating with the other rank.
- **No second witness:** 1005/4's lines are units stated twice, and 1001/4 160–163 has no pin. "Up" is dropped.

**Walk conditioning** (`admits`, in `solo_line_frame_walk.py`):
- **Pin bars** admit only roots whose **realised** triad holds W's note and (2) leaves O a pitch.
- **`fall` bars** admit only roots with a complete voicing between the bass and apex−1.
- **The realised triad** is `theory.grid_harmony.triad_pcs`, or `dominant_triad_pcs` for minor V (`grid_harmony.py:50-62`). #0411 is never restated.
- **No pin passage lies in a minor region.** Home is major-late only, and X is always major. `placed_frame` asserts this (L021); the must-reject fixture is a hand-built minor-late `FrameDraw`.
  - So the minor pin-bar case is reached only by fixture (a).
  - The minor realised triad is still live in `fall` bars.

**Re-fits** (no RNG; asserts if nothing fits, L030) read the grid slot's `chord_pcs` (`slot_at`). That set already carries the raised 7th and the applied dominants, so M1's applied bars are voiced on their realised chord. The census matches the grid chord at every bar of 9,480 sampled lines.
- **Pin bars** (Study B):
  - O holds while it is admissible; otherwise it takes the nearest admissible pitch, ties going lower.
  - Admissible means a chord member on the far side of the pin from W, never the pin or W's pitch, inside [lo, apex−1].
- **`fall` bars:**
  - The bass is pinned; in M1 it is the nearest member, holding when it can.
  - The three upper ranks sound the chord's three members, one each, rising, ≤ apex−1, and never on the pinned pitch.
  - The least-moving voicing wins. Ties go to the most held notes, then the lower voicing.
  - Tag: `door: sentence, ruled: Q2` (*"a figure is held while the harmony changes under it"*).
- **Ranks module:** `solo_line_tiles.refits` (`:86-102`) cannot hold a second fixed rank, so `solo_line_passage_ranks.py` is new.

**Loops.**
- Two complete-voicing `fall` bars are identical only on a walk hold, and the guard refuses a second consecutive hold inside a `fall` passage.
- Pin bars never repeat, because W moves every bar.
- **Backstop:** the surface runs the checker's own `_check_literal_repeats(by_voice, metre, open_strings)` over the finished line, with P1, and asserts it finds nothing. This is a design-fault assert, not a filter.
  - It must reject the stopped PEDAL.
  - It must accept G's open-A4 PEDAL, and the B-minor PEDAL running into the approach.

**The approach's climbing top stays withdrawn** (V3; `approach_top.py`).

**PEDAL availability** (first candidate everywhere):

| Key | Home passage (late) | M2 |
|---|---|---|
| B | stopped B4, walker below F♯4→B3 | stopped C♯5, walker below A♯4→D♯4 (through E♯4) |
| G | **open D4**, walker above B4→E4 | **open A4**, walker below F♯4→B3 |
| B♭ | stopped B♭4, walker below F4→B♭3 | stopped C5, walker below A4→D4 |
| B minor | — | **open A4** (III), walker below F♯4→B3 |

**`plain`** covers every bar except M1's.

### 11.5 Summit, cadence and close

**The summit bar:**
- **Slot 1:** D, the lowest note.
- **Slots 2–9:** an 8-note step run up to the apex, the 6 of the 6/4. In minor it ascends through the raised 6th and 7th (`grid_harmony_spelling.py:28`).
- **Slots 10–12:** the 6/4 resolving to V. These are the three V members below the apex, falling, the first by step (6→5).

| Key | Summit bar |
|---|---|
| B | F♯4 · D♯5 E5 F♯5 G♯5 A♯5 B5 C♯6 **D♯6** · C♯6 A♯5 F♯5 |
| G | D4 · B4 C5 D5 E5 F♯5 G5 A5 **B5** · A5 F♯5 D5 |
| B♭ | F4 · D5 E♭5 F5 G5 A5 B♭5 C6 **D6** · C6 A5 F5 |
| B minor | F♯4 · D5 E5 F♯5 G♯5 A♯5 B5 C♯6 **D6** · C♯6 A♯5 F♯5 |

**The cadence is sounded in every walk:** D is the lowest note on the summit's slot 1, and T is the lowest on the arrival's.

**The final bar** is T, then the tonic members up to T+24, onsets by accumulation. One pitch sounds at a time: six semiquavers, then T+24 held to the bar line (6/16). `final_sonority` admits a single note (`piece_checker_final.py:76-77`). Chords are V5's.

**The close's leaps (Q16), predicted fault 3.** Every leap over an octave in 2,000 lines per piece (`leaps.py`):

| Piece | Summit→arrival | Arrival→return | Inside `fall` bars, bass→top (lines) | Per line (share) |
|---|---|---|---|---|
| B | −19, every line | +19/+20/+22, every line | statement +14/+16/+17 (1,005); approach +14 (1,054); arrival +14 (419) | 4.16 (0.016) |
| G | −19 | +19/+20/+22 | statement +14/+16/+17 (1,067); approach +14 (1,051); arrival +14 (432); statement→home +14 (377) | 4.36 (0.013) |
| B♭ | −19 | +19/+20/+22 | statement +14/+16/+17 (1,082); approach +14 (1,073); arrival +14 (441) | 4.23 (0.013) |
| B minor | −19 | +19/+21/+22 | approach +13 (1,338); statement +14/+15/+17 (257); arrival +14 (228); M1 +16 (210) | 3.07 (0.011) |

- **Into the summit,** slot 1→2 is +9 (+8 in B minor). E's +19 is gone.
- **Diagnostic only:** Bach F4's share is 0.005–0.080; 1006/1's is 0.006 (`leapshare.py`).
- **If Bob names a jump into the summit,** the witnessed repair is to start the run from the pedal note (1007/1 bars 37–39; 1008/1 43–44).
- **Leaps after the summit** are V3's.

**`solo_line_passage_test`** reads the emitted notes in every gate key and checks:
- D is lowest on the summit's slot 1, and T on the next downbeat;
- the return equals the head;
- the apex is the unique maximum;
- slots 2–9 rise by step, and 9→10 falls by step;
- the final bar sounds one pitch at a time, its last note held.

### 11.6 Plan types, caches and the walk interface

**`FrameDraw`** is key-free and frozen: provenance, metre, mode, h, timing and roles.
- It is built by `drawn_frame(slice, seed, mode)`, `lru_cache`d, from one salted, append-only stream.
- It writes one trace line, which pre-registration reads.

**`FramePlan`** adds:
- T, D, apex, regions, pedals, `block` and the arch (with `close`);
- the resolved passages;
- `admits: Mapping[int, frozenset[int]]`, `guarded` (every `fall` bar except each passage's first) and `plain`.

It is built by `placed_frame(draw, home_key: str, open_strings: frozenset[int], compass: tuple[int, int], walk_grammar: str)`, `lru_cache`d.
- It loads `load_walk_grammar(slice_name=walk_grammar)` inside. `WalkGrammar` and `Scoring` hold dicts (`solo_line_walk_grammar.py:21-27`, `domain_scoring.py:11-13`), so neither can be a cache key.
- Placement draws nothing.

**The walk interface.** No parameter has a default (L031); the cello passes `{}` and `frozenset()`.
- `draw_walk(*, plan, grammar, rng, admits, guarded)`.
- `bar_rules(*, plan, admits, guarded)`; `BarRule` gains `guard`.
- `applied_dominants(*, plan, walk, shares, rng, plain)` skips a plain bar *before* `rng.random()` (`solo_line_quality.py:69`).
- The `WalkPlan` Protocol lists the 11 fields the chain reads: `arch, bars, block, devices, home_key, metre, model, pedals, phase_degrees, phases, regions`.
- `State` becomes `(root, heard, last, run, held)`. A hold into a guarded bar while `held` is refused. The cello never guards, so its draws do not change.
- *(Built, step 2.)* `solo_line_walk_anchors.bar_keys(*, plan)` gives each bar's key and region index once; `bar_rules`, `applied_dominants` and the placement search read it (A007), so the search's `keys, regions` are the rules' own. Next state's `held` is *hold into a guarded bar*, so the guard counts only holds inside a guarded passage.

**Call sites:**
- the 14 calls:
  - `tests/analysis/cello_prelude_walk_rules_test.py:47,55`
  - `tests/solo_line_fixtures.py:46,47`
  - `tests/solo_line_quality_test.py:36,45`
  - `tests/solo_line_walk_test.py:36,90,91,131,139,150,161,167`
- the literal States at `tests/solo_line_walk_test.py:57` and `tests/analysis/cello_prelude_walk_rules_test.py:57`;
- the callers of `step`, `backward` and `walk_roots` in those files and in `tests/solo_line_quality_test.py`;
- a third literal State, `tests/solo_line_walk_test.py:172`, which this list first missed (step 2 found it).

`tests/piece_checker_repeat_runs_test.py:17`, once listed here, imports `check_repeat_runs`, not the
walk chain: it belongs to §11.8's chord fix, and step 3 updated its callers (they pass `notes`).

**M008:**
- `solo_line_walk.py` is at 78/80. The guard goes inside existing statements. On overrun, `_dead` and `_region_firsts` move to `solo_line_walk_trace.py`.
- `check_piece` is at 30/30, so it gets argument edits only.
- `_voice_loops` is at 27/30 and gains one statement.

### 11.7 Genre, engine and data

**`data/genres/violin_prelude.yaml`:** `occasion: prelude`, `form: solo_line`, `idiom: broken_chord`, `voice_count: 1`, `harmonic_rhythm: bar`, `plan_models: violin_prelude`, `line_engine: passage`, `walk_grammar: cello_prelude` (PROVISIONAL), `consort: violin_unaccompanied`, `engrave_solo: true`, `base_subdivision: 16`, `metre: [3, 4]`, `scope: medium`, `default_affect: Freude`, `humanisation_intensity: 0.4`. There is no `figure_hold_windows`: only the weave reads it.

**Brief keys and labels:**
- `line_engine` and `walk_grammar` join `_READ_BY_RESOLVER` (`brief_keys.py:27-37`).
- Itinerary labels are case-sensitive (`key_journey_resolver.py:5-18`). A minor home is `i` with X = `III`; a major home is `I` with X = `V`.

**Data:**
- `data/grammars/violin_prelude/` holds `frame.yaml`, `passages.yaml`, `_population.yaml` and `_readme.md`.
- There is no models directory: the passage engine never calls `slice_dir(kind="models")`.

**Engine:**
- `ResolvedBrief` gains both keys, each asserted non-empty where it is read, as `solo_line_weave_engine._hold` asserts `figure_hold_windows`: `line_engine` at the dispatch (`solo_line_engines.line_engine`), `walk_grammar` in `solo_line_weave_engine._walk_grammar`.
- `ENGINES` dispatches (A001). An unknown engine asserts with the legal set (L021).
- The weave reads `brief.walk_grammar` in `WeaveEngine.build_spans`, through `_walk_grammar`, for the walk and its applied dominants. Its value is unchanged, so no cello note moves.

**Instrument:** `violin.yaml` gains `gm_program: 40`.
- It has none today, so `driver_scoring.py:113/:124` falls back to the harpsichord.
- The `.mid` files of `violin_cello`, `violin_duo` and `violin_solo` change; no `.note` does. This is logged.

**L029:** every musical decision lives in `frame.yaml` or `passages.yaml`, with its witnesses or its door. That includes the pools and their draw rule. No code carries a pitch literal.

**The piece-free valve.** `tests/analysis/cello_prelude_rules_piece_free_test.py` becomes parameterised over the roster's `solo_line` genres.
- It reads each slice's population from `data/grammars/<slice>/_population.yaml`: 1006–1012 for the cello (a new file that moves 0 notes) and 1001–1012 for the violin.
- `population` is a provenance key.
- No mapping is keyed by slice name (M010).
- Must reject: `value: {pin_length: "1007/1 32-36"}`.

### 11.8 The checker

**P1** is `checker/repetition_pedal.py:pedal_exempt(events, run, metre, open_strings, min_bars)`. It covers the voice that `_bowed_solo` returns (`piece_checker_repeat_runs.py:103`, made public).

Each `literal_runs(hard=True)` run (`repetition_scan.py:62-96`) is judged in `_voice_loops`, before the union (`repetition.py:141-166`). A run is exempt when both hold:
- **(a)** some open string is the k-th onset, for one fixed k, of every beat **wholly** inside the run (at least one such beat), and the chain of beats carrying it, extended both ways, covers at least `min_bars` whole bars, with bar = `onset // bar_length` (L028);
- **(b)** fewer than 2 whole bars lie inside the run.

Notes on the rule:
- **"Wholly"** is needed because `literal_runs` can carry a copy one note onto the next passage (`:78-95`).
- **`min_bars` is `_MIN_LOOP_BARS`** (`repetition.py:67`), passed in by `_voice_loops`, since importing it would create a cycle.
- **Nothing else is added** but the one named constant for (b)'s 2, `repetition_pedal._RESTATED_BARS`,
  which CLAUDE.md requires (no inline number; decision (ii), §11.13): no pitch literal, no P2.

**Call sites:**
- `_check_literal_repeats(*, by_voice, metre, open_strings)` exempts the bowed-solo voice only.
  - `piece_checker.py:175` passes `check_piece`'s `open_strings`.
  - `src/episode/render_certified_context.py:72` (the existing keyboard caller) passes `None`.
- `find_loops(by_voice, metre, hard, open_strings)` passes metre and the voice's open strings to `_voice_loops`. Its callers:
  - `piece_checker_repetition.py:40`;
  - `repetition.py:94`, where `find_loops_in_notes` passes `None`, so its 11 test calls and `tools/repetition_cli.py:37` are unchanged (the CLI docstring says it applies no P1);
  - `tests/repetition_test.py:148`;
  - `tools/mine_cello_prelude_checkcal.py:603`, where `_repeat_margin_rows` gains the open strings the miner already holds at `:825`.

**Chord fix:** `check_repeat_runs` groups `notes` itself; today it receives chord heads (`piece_checker.py:168`, `:203`). 1008/1 59–62 must pass, and three stopped A2s must be refused.

**Fixtures** (`fixtures_v3.py`, re-run: **21 of 21 behave as required**). The windows are the bars
`fixtures_v3.py` measured: its `window(b0, b1)` keeps bars b0 THROUGH b1, so each label here is the
measured window, one bar longer than this table first said (decision (iii), §11.13).

| Must accept | Must reject |
|---|---|
| 1006/1 13–31 and 60–83 | R1: a semitone up (stopped F5) |
| R2b, R2c: the viola swaps | R2a: on the viola |
| 1007/1 31–34; 1009/1 45–48 | R3: bar 18 held for 3 bars |
| 1006/1 3–13; 1005/4 97–106, 157–166 stay clean | R4: the seed-1001 wobble; R5: 1005/4 33–38 |
| V1's open PEDAL, O held across bar lines, 3 and 8 bars | R6: bar 92's cell ×6 |
| V1's PEDAL on the open D4 (walker F♯5 E5 D5 F♯4) into the next passage: `fixtures_v3.py`'s synthetic seam case, not §11.4's B-minor M2 | D019's three identical bars |
| V1's stopped HELD cycle, 8 bars | V1's PEDAL on a stopped pin, 3 bars |

**Bach, re-measured** (`bach_p1.py`, `dead_p.py`):
- F3: `literal_repeat` 7 → **5** (1006/1 92–93; 1005/4 35–36, 77–78, 137–138, 197–198); `dead_repeat` 0 → 0.
- Cello: `literal_repeat` 10 → **8** (1009/1 ×6; 1010/1 56–57; 1012/1 94); `dead_repeat` 12 → **10**.

**The calibration is NOT re-mined in V1 (decision (i), §11.13).** The design had planned to re-mine
`data/mined/cello_preludes/checker_calibration.yaml` via `tools/mine_cello_prelude_checkcal.py` in the
P1 commit, predicting `literal_repeat` 8 → 6 in both `kinds_that_fire_on_bach` and
`kinds_that_fire_as_ERRORS` (the 1007/1 bar-31 rows and the 1009/1 bar-45 rows leaving) and nothing
else moving. Neither half can hold now:
- **The miner refuses.** It asserts that its inputs `chains.yaml` and `arc.yaml` carry the DB's corpus
  stamp; they carry the 2026-09-17 one and `canonical.db` is the 2026-09-21 rebuild.
- **Re-mining those inputs moves cello generator inputs.** `chains.yaml` and `arc.yaml` head the
  `cello_preludes` mining chain (`mine_cello_prelude_form`, `_archetypes`, `_census`, `_cells` and the
  rest read them), whose leaves are promoted VERBATIM into `data/grammars/cello_prelude/` (R7;
  `tests/analysis/cello_prelude_grammar_test.py` asserts every promoted value equals its mined source),
  and the weave engine reads that grammar at compose time (`load_form_rules`, `load_archetypes`). That is
  the cello campaign's change, gated by the ear.
- **"Nothing else moves" was already false.** The committed calibration predates #0491 (`dead_repeat`,
  `unseated_repeat`), W4 (`beat_octaves`, the vocabulary partition) and `final_sonority`.
- **A re-mine now would be redone.** The pending Stage-0 DB swap (§5.7) changes the cello sources from
  2 actuators to 1.

So it is carried as documented drift: it still records 1007/1 bar 31 and 1009/1 bar 45 as
`literal_repeat` errors, and the cello campaign re-mines it with the whole `cello_preludes` chain after
the swap (`cello_prelude.md` S8.6; `data/mined/_readme.md`). The miner's call site already passes the
open strings (`_repeat_margin_rows`), so that re-mine carries P1.

**Documents to update in the same commit:**
- D019 and `piece_checker.md`;
- `repetition_scan.py:22-24` and `repetition.py:14-17`;
- the repeat-run law's "not past the cello";
- `cello_prelude.md` S8.6, which also records the drift;
- `data/mined/_readme.md`, which records the owed re-mine. The calibration file itself is untouched.

*(Built, step 3.)* As designed, with these facts the build found:
- **The "2" of (b)** is the module constant `repetition_pedal._RESTATED_BARS` (CLAUDE.md: no inline number), accepted by decision (ii). Nothing else is added: no pitch literal, no P2. `find_loops`'s `open_strings` is keyword-only with no default (L031); `_check_literal_repeats` hands it the `bowed_solo` voice's strings alone.
- **The fixture windows were one bar longer than the table's labels** (the table now carries the measured windows, decision (iii)). `fixtures_v3.py`'s `window(b0, b1)` keeps bars b0 THROUGH b1, so "1006/1 13–30" measured 13–31, "60–82" 60–83, "3–12" 3–13, "1005/4 33–37" 33–38, "97–105"/"157–165" 97–106/157–166, "1007/1 31–33" 31–34 and "1009/1 45–47" 45–48. It matters once: 1007/1 bar 31's first beat has no A3, so a window ending at bar 33 holds two whole pedal bars and P1 rightly refuses it; the pedal runs on through bar 34, which is why the population run exempts bars 31–33. `tests/repetition_pedal_fixtures.py` holds the measured windows, literally.
- **Added beyond the table:** V1's M2 PEDAL on the open A4 (§11.12's G and B-minor M2, walker F♯4→B3, O = D5 held, 5 bars) accepted, and its twin a semitone down on a stopped G♯4 refused; unit checks of (a)'s whole-bar floor (2 bars refused, 3 accepted), of (b) (a run holding two whole bars refused where the one-bar runs around it are exempt) and of "wholly"; and the chord pair (1008/1 57–62 passes, three single stopped A2s refused), through `check_piece`.
- **Bach through the built checker** (`scratchpad/build/bach_real.py`, the study's population and one-line reading): F3 `literal_repeat` 7 → 5 with exactly the five residues above, cello 10 → 8 (1009/1 21–23, 62, 64, 66, 68, 70; 1010/1 56–57; 1012/1 94); `dead_repeat` F3 0 → 0, cello 12 → 10 (1008/1 59 and 1012/1 30 leave). `check_piece` given every note reports the same bars. The study's reading carried FLOAT onsets (`dline.one_line_segments` subtracts the grid's float segment start 0.0), which its P1 draft absorbed with `int()`; the built P1 keeps the Note contract's Fraction onsets, so the run reads the same values as exact Fractions.
- **The calibration re-mine was BLOCKED, before any edit of this step, and the hard stop is resolved by decision (i)** (above, and §11.13). `tools/mine_cello_prelude_checkcal.py` refuses on its input-stamp assert: `data/mined/cello_preludes/chains.yaml` was measured on the 2026-09-17 corpus generation and `canonical.db` is the 2026-09-21 rebuild (*"re-run its tool on this DB first"*). The step's report named `solo_line_form_rules.py` and `solo_line_synth_spans.py` as readers of `chains.yaml` and `arc.yaml`; neither opens a `data/mined/` file — the two reach the compose path through the verbatim promotion into `data/grammars/cello_prelude/` described above. `checker_calibration.yaml` is byte-identical to the committed copy. The miner's own call site is updated (`_repeat_margin_rows` passes the cello's open strings), so the next re-mine carries P1.

### 11.9 Files

Modules stay ≤ 80 SLOC and functions ≤ 30 statements, with unique names.

**New modules:**
- `common/domain_walk_plan.py`, `common/domain_frame.py`;
- `solo_line_engines.py`, `solo_line_weave_engine.py` (moved verbatim), `solo_line_passage_engine.py`;
- `solo_line_frame_rules.py`, `solo_line_frame.py`, `solo_line_frame_keys.py` (the search), `solo_line_frame_walk.py` (`admits`), `solo_line_frame_trace.py`;
- `solo_line_passage_ranks.py`, `solo_line_passage_figure.py`, `solo_line_passage_gesture.py` (head, summit, final), `solo_line_passage.py` (the backstop);
- `checker/repetition_pedal.py`.

**Edits:**
- `solo_line.py` (dispatch);
- `_walk` and `_walk_rules` (guard, `admits`);
- `_walk_anchors` (the split);
- `_quality` (`plain`);
- `_plan` (hints);
- brief keys;
- the §11.8 checker files;
- `genre_fixture.py:96-103` (`engine_field`).

**Tests:**
- **Swap:** on `violin.yaml` shifted −7, built in the test. Each gate key on the violin, set against the key a fifth lower on the shifted instrument, must give equal walk counts and candidates, pins −7, and every pitch −7 on the same walks. It holds in all four keys (`swap_final.py`). A literal apex must be rejected.
- **Reachability:** per function.

**The commits.** Each needs the operator's approval and is staged by explicit path, never `git add --all`.
- **V0 is committed** (`0b44d4f20`: this plan, the one-violin consort and its tuning certificate, and `humanise_midi --target` with its test and log entry).
- **Build steps 1–3 are one commit**, rebased onto master before it is taken: the registry and the moved weave hooks, the walk's engine conditioning, P1 and the chord fix, with their tests, the documents §11.8 names, the R10 drift corrections and the step's log entry. No violin genre exists in it; its screen is the cello identity screen (0 notes moved, exactly the two new `.brief` fields). Its message names the #0492 reds (Q14) and decisions (i)–(iii) of §11.13.
- **Steps 4–5 (the plan and surface censuses)** commit on their own once every census assertion holds.
- **Step 6 (genre, `gm_program`, registration, the compose)** goes to the operator only under §11.13's release rule; its message quotes Bob's credits piece by piece, states "k of 4 FIT", and names the #0492 reds (Q14).

### 11.10 Build order

1. **Cello identity screen (first).**
   - Add `ENGINES`, `engine_field` and the moved weave hooks.
   - Add `line_engine: weave` and `walk_grammar: cello_prelude` to `cello_prelude.yaml` and to `_READ_BY_RESOLVER`.
   - Compose seed 1000 in C, D and B♭, before and after, using `git_sop`'s patch recipe. The cello has no minor model (R5).
   - **Predict:** 0 notes moved and exactly 2 new `.brief` fields.
2. **Walk.** Add `admits`, `guarded`, `plain`, the Protocol, the 5-tuple and the split. Update the §11.6 call sites. Screen again: 0 moved.
3. **Checker.**
   - Build P1, the chord fix, the call sites and the fixtures.
   - ~~Re-mine the calibration.~~ Not in V1: carried as drift by decision (i) (§11.8, §11.13).
   - Run Bach first; every §11.8 count must match.
4. **Plan census.**
   - Build 6 FrameDraws and place them in B, G, B♭ and B minor (14 placements). Sweep seeds 1000–1039 into the trace.
   - Assert that every placement takes candidate #1 and matches §11.4.
   - Assert that every walk draws, with pin bar 1 = I, approach bar 1 = V, `cadence−1` = V, region 0 closing V→I, and the late seam walking.
   - **(a)** Every bar has an admitted root on a live walk. The search implies this for a placed frame.
   - **(b)** Every free rank has a pitch at every bar of every walk.
   - **Fixture (a)** is hand-built BarRules: the 8-bar B-minor home passage, with a stopped F♯4 pin and the walker B5→B4. Bar 8 admits only III and VII, bar 9 only II, IV and VI; no walk exists.
   - **Fixture (b), at L = 5:** G late, with the home pin on the compass floor (open G3) and the walker above it (B4 A4 G4 F♯4 E4), fed to the walk **without condition (2)**.
     - It gives 24,090 walks, and 0 are surface-clean. Every walk dies at the home bar 1, where O's window [55, 54] is empty.
     - With (2), all five home bars admit nothing, and the search skips the candidate.
     - Chaz's walker G4→C4 cannot walk even without (2), because its region has no V→I (`fixb_search.py`).
   - **The minor-late `FrameDraw`** must be refused.
5. **Surface census.**
   - Build a PEDAL unit fixture through `check_piece`.
   - Run the exact DP over walk state × rank state × M1 colour, with every applied chord voiced as realised.
   - Assert that ranks are admissible, that no three bars are identical, and that there is no repeat run.
   - Assert that D and T are lowest at the cadence, the apex is unique, and the range stays in the compass.
   - Sampled lines through the real `check_piece` (grid, P1) must show 0 errors.
   - Every census line reaches the checker with Fraction onsets (the Note contract): a script reusing
     `designer_r1/dline.one_line_segments` reads floats, and the built P1 needs Fractions (§11.8, the
     step-3 note; `scratchpad/build/bach_real.py` is the exact reading).
6. **Register and compose.**
   - Add the genre, the consort and `gm_program`.
   - Register the seeds (§11.12) and write the prediction.
   - Compose each piece ONCE.

### 11.11 Feasibility, measured (L = 5, A = 2, run 7)

| Measure | Gate (B, G, B♭, B minor) | All 24 tonics |
|---|---|---|
| Placements that walk | 14/14, all on candidate #1 | 72/72; 64 on #1 (C late #181, F #9, A minor #6); 402 skipped, all on an empty bar |
| Walks / exact realisations (walk × M1 colour) | 505,924 / 563,216 | 3,012,450 / 3,380,520 |
| Rank failures / 3 identical bars / repeat runs | 0 / 0 / 0 | 0 / 0 / 0 |
| Lines through the real `check_piece` (grid, P1) | 4,200: 0 errors; `literal_repeat` 1,800 today → 0; 262 `bar_shape_repeat` warnings | 2,880: 0 errors, 0 loops |
| Grid chord = model chord; apex unique; range | 0 mismatches; always; inside [55, 96] | the same |

**Walks and realisations per piece:**
- B early h1: 31,020 / 34,848;
- G late h2: 24,090 / 24,090 (its M1 meets no falling fifth);
- B♭ late h1: 38,544 / 43,362;
- B minor early h2: 58,724 / 66,250.

**Root paths per section:**
- statement: 61 in B, 73 in G and B♭, 71 in B minor;
- home: 1 (G: I V I V II; B♭: I II I V I);
- M1: 11 (6 in G);
- M2: 2 (I V I V II or I II I V II);
- approach: 11 (14 in B minor);
- arrival: 3 (4 in B minor).

The walker drives the harmony, which bears on §6.6's tiling gate.

**The E slot.** At early h1, B and F♯ measure the same: 31,020 walks and 34,848 realisations, 0 failures, 0 checker errors in 300 lines, stopped pins only, and 0 bars with a contour equal to a 1006/1 bar. **B is chosen** for three reasons:
- **Summit leap:** B's summit slot 1→2 is +9, where F♯'s is +21 (its D, C♯4, lies below T).
- **Apex:** B's D♯6 sits 9 below the compass top; F♯'s A♯6 sits only 2 below.
- **Spelling:** B spells E♯ only in its F♯-major departure; F♯ spells E♯ at home and B♯ in C♯ major.

### 11.12 Registration, pre-registration and prediction

| Key | Timing | h | Bars | Pin passages | Range |
|---|---|---|---|---|---|
| B major | early | 1 | 22 | M2 stopped C♯5 | B3–D♯6 |
| G major | late | 2 | 29 | home **open D4** PEDAL; M2 **open A4** PEDAL | G3–B5 |
| B♭ major | late | 1 | 27 | home stopped B♭4; M2 stopped C5 | B♭3–D6 |
| B minor | early | 2 | 24 | M2 **open A4** PEDAL (III) | B3–D6 |

**Coverage:**
- `fall` ×4, stopped pins ×3, open PEDAL ×3 (one of them in the home key);
- both head lengths, both timings, and minor;
- four pairwise-different key-free draws;
- G keeps "open-string tonic low" (open G3); "tonic high" is dropped by ruling.

**Pre-registration:**
1. Each row's seed is the lowest ≥ 1000 whose `FrameDraw`, for that mode, has the row's timing and h.
2. It is read from `drawn_frame`'s trace line alone, before any walk or note exists.
3. The four (key, seed) pairs, their placements from the trace, and this section go into the prediction file before the first compose.
4. Each piece is composed once and read blind and alone.

All four are in 3/4 semiquavers on a treble staff, with 5-note walkers.

**B, early h1 (22 bars):**
- 1: B5 G♯5 F♯5 E5 D♯5 C♯5 B4 G♯4 F♯4 E4 D♯4 C♯4.
- 2–6: `fall` over B3.
- 7–9: M1 in F♯; bar 7 is C♯ major over C♯5, and bar 8 is V/V (G♯ major) in 3,828 of 34,848 realisations.
- 10–14: C♯5 pin, walker A♯4→D♯4. Bar 10 = A♯4 C♯5 F♯5 C♯5 | F♯5 C♯5 A♯4 C♯5 | A♯4 C♯5 F♯5 C♯5.
- 15–17: on F♯4.
- 18: the summit.
- 19–20: on B3.
- 21: the head.
- 22: B3→B5.

**G, late h2 (29 bars):**
- 1–2: G5 E5 D5 G5 | D5 C5 B4 D5 | B4 A4 G4 B4 ‖ G4 E4 D4 G4 | D4 C4 B3 D4 | B3 D4 C4 A3.
- 3–7: open G3.
- 8–12: B4 D4 B3 D4 ×3, walker B4→E4 above the open D4, on I V I V II.
- 13–15: M1 in D; bar 13 is A major over A4.
- 16–20: F♯4 A4 D5 A4 ×3, walker F♯4→B3.
- 21–23: on D4.
- 24: the summit.
- 25–26: on G3.
- 27–28: the head.
- 29: G3→G5.

**B♭, late h1 (27 bars):**
- 1: the h1 head from B♭5 (§11.3).
- 2–6: B♭3.
- 7–11: F4 B♭4 D5 B♭4 | D5 B♭4 F4 B♭4 | F4 B♭4 D5 B♭4, walker F4→B♭3, on I II I V I.
- 12–14: M1 in F; bar 12 is C major over C5.
- 15–19: C5 pin, walker A4→D4.
- 20–22: on F4.
- 23: the summit.
- 24–25: on B♭3.
- 26: the head.
- 27: B♭3→B♭5.

**B minor, early h2 (24 bars):**
- 1–2: the h2 head from B5 (§11.3).
- 3–7: B3, with A♯ in the V bars.
- 8–10: M1 in D; bar 8 is A major over A4.
- 11–15: F♯4 A4 D5 A4 ×3, walker F♯4→B3.
- 16–18: on F♯4.
- 19: the summit.
- 20–21: on B3.
- 22–23: the head.
- 24: B3→B5.

**Checker: 0 errors in all four** (measured on 300 lines each).
- `literal_repeat` fires today on every G and B-minor line, and on none after P1.
- `range`, `final_sonority`, `dead_repeat` and `unwarranted_chromatic` are all 0. The grid warrants the applied thirds, the raised 7th and the summit's raised 6th.
- `bar_shape_repeat` warnings occur in B only (42 in 300).

**Bob should credit** every item of release rule 1 (§11.13).

**Faults predicted, in order:**
1. **Too short** (22–29 bars), with a middle that goes nowhere (V4).
2. **Mechanical:** one cycle per passage. The 5-bar statement is least like its source, since 1006/1 3–7 alternates two figures and ends on a scale.
3. **Leaps at the close (Q16),** every one listed per piece with its size in §11.5: −19 summit→arrival and +19 to +22 arrival→head in all four, +13 to +17 bass→top inside `fall` bars. V3 owns them and pre-empts V2 if Bob names them. If he names a jump into the summit, the witnessed repair is to start the run from the pedal note (1007/1 bars 37–39; 1008/1 bars 43–44).
4. **The summit is only 3–4 semitones above the first note** (T+27/28 against T+24).
5. **A bare arpeggio ending** (V5).
6. **Landmarks shared with Bach.** None is pitch-literal, since no gate piece is in E. The transposed ones:
   - **With h = 2,** the G and B-minor pieces open on 1006/1 bars 1–7's plan, transposed: a two-bar fall T+24→T, then 5 bars on T. They close on 1006/1 134–138's plan: cadence, 2-bar arrival, 2-bar head return, final.
   - **With h = 1,** B and B♭ put 1006/1 3–7's 5-bar statement after a one-bar fall.
   - **G's early home-key open pedal** is 1006/1 13–28's class. Bach's is open E5 with the walker below; ours is open D4 with the walker above.
   - **G and B minor's M2 PEDAL** shares its bar contour with 1009/1 45–60 for **5 consecutive bars**. The roots never agree over 4: ours move by [7,5,7,7] or [2,10,7,7], and no window of 1009/1's hand-read V I II V I IV VII III VI II V I V I II II matches (`roots1009.py`). So §6.6 passes.
   - **Every piece** ends on the 6/6 final arpeggio.
   - **Study-side §6.6** (`anticopy.py`, contour against all 12 F3/F4 sources): B and B♭ share at most 1 bar with any source, and G and B minor share 0 with 1006/1.
   - **If Bob names a Bach source, that is a hard stop.**

**Pre-commitment:** if register or the close's leaps top most reads, V3 goes before V2.

### 11.13 Release rule (fixed before the read) and hard stops

**Release rule.** V1 goes to the operator for a commit only if all three hold.
1. **Every predicted credit, on every piece.** Bob's text credits each one:
   - the key stated;
   - the opening coming back;
   - each bar like the one before, with the lowest note on the same beat;
   - the pattern changing when the harmony does;
   - **a summit reached by a run, never a jump**;
   - a real cadence;
   - in G and B minor, **an open string ringing against a voice walking by step**.
2. **No hard stop on top.** No piece's top fault is a hard stop.
3. **An honest commit.** The commit quotes the credits piece by piece and states "k of 4 FIT", never "PASS". The credits enter the ledger.

Otherwise, re-analyse with no knob turned and no second compose.

**Hard stops:**
- a cello note moves, or the screen shows anything but the 2 new `.brief` fields;
- a census assertion, fixture, placement or placement assert misbehaves;
- a checker count differs from §11.8 (the calibration half of this stop is resolved by decision (i),
  below);
- any error in a composed piece;
- the backstop fires;
- a new figure every bar, or one figure for the whole middle;
- a lurching bass;
- a frame Bob cannot find;
- Bob names a Bach source;
- a redraw or a second recompose;
- anything that contradicts §11.12.

**Decisions taken under the operator's delegation** (2026-09-23, the `/goal` *"make sensible
decisions yourself"*), after build step 3 stopped on the calibration:
- **(i) The cello checker calibration is NOT re-mined in V1.** Step 3's hard stop fired because
  `tools/mine_cello_prelude_checkcal.py` refuses: `chains.yaml` and `arc.yaml` carry the 2026-09-17
  corpus stamp. The reasons for carrying it instead:
  - re-mining those two moves cello generator inputs, which is the cello campaign's change and gated
    by the ear;
  - the committed calibration already predates #0491, W4 and `final_sonority`, so §11.8's "nothing else
    moves" could not hold on any re-mine;
  - the pending Stage-0 DB swap changes the cello sources (2 → 1 actuators), so a re-mine now would be
    redone.

  It is carried as documented drift (§11.8; `cello_prelude.md` S8.6; `data/mined/_readme.md`), to be
  re-mined with the whole `cello_preludes` chain after the swap by the cello campaign. The miner's call
  site already passes the open strings, so that re-mine carries P1.
- **(ii) `repetition_pedal._RESTATED_BARS`, the 2 of P1(b), is accepted** as a named constant:
  CLAUDE.md forbids an inline number, so §11.8's "no constant" gives way to it.
- **(iii) The P1 fixtures hold the windows the design measured** (1007/1 bars 31–34, not the label's
  31–33; every window in §11.8's table is one bar longer than first written), and the table's labels
  are corrected to them.

### 11.14 Fix ledger (round 1 of revision 3)

Every item of both critics is applied, in the section that owns it; none is refused. One addition found in this pass: `mine_cello_prelude_checkcal.py:603` also calls `find_loops` (§11.8).

**Corrections to earlier sections, in the same commit** (all applied, 2026-09-23, at the clean state
after build step 3):
- §3 row 6 and §8: the gate reads "B, G, B♭, B minor" (E-slot ruling);
- §7.4: `line_engine`, not `surface`;
- §7.4 and §8: S4d is kept;
- §7.5: the Q11 order;
- §6.4: 1006/1 136–137 is a near return;
- §2.3: 138 bars;
- Study D: `dead_repeat` 12 → 10. Study D's text lives in the design scratchpad, not in this document;
  its one number here is §11.8's cello `dead_repeat`, which already reads 12 → 10, and the built checker
  measured 12 → 10 (step 3).
