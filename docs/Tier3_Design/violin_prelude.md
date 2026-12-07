# Solo violin prelude (BWV 1001–1006): what the cello taught, and the plan

**SHELVED by the operator, 2026-10-06 ("shelve ... violin prelude").** V1 stands on master as released. **Reopened 2026-11-25 for seed variety only** (§13: designed, then built and measured the same day, §13.10-§13.11).
The new design that §12.3 asks for is NOT owed. Reopen only on his word.

**Status (2026-09-24): V1 BUILT (steps 1–6) and RELEASED BY THE OPERATOR'S EAR. Bob read the four pieces
blind: 3 of 4 FIT, and the §11.13 release rule was NOT met (24 of the 26 predicted credits; the "Bob names a
Bach source" stop fired in 4 of 4). The operator then listened to the four renders and ruled *"all 4 are
astounding. commit,merge,ff.prune all"*, which releases V1 over the unmet rule (§11.15). V1 STANDS (2026-09-29):
V1.1, the narrow successor to a refused V2 design, was designed twice and refused by its critics, and the next violin
work is a new design that starts from the rulings §12.3 names (§12). Since 2026-09-25 the cello composes on this engine too (C1 of
`docs/Tier3_Design/cello_prelude_passage.md`), and the weave, its model files, the walk's device path and their tests are deleted
(its §5.5): every mention of the weave below is the record of V1's build, not the live system (§7.2, §7.4, §8 V6,
§11.7–§11.9 say so where they describe it).** — step 1, the line-engine
registry: the `solo_line` Form dispatches on the genre's `line_engine:` (`solo_line_engines.py`), the
cello's hooks moved verbatim into the `weave` engine, which reads the walk grammar from
`walk_grammar:`. Step 2, the walk extensions: the chain reads a `WalkPlan` (`domain_walk_plan.py`),
`bar_rules`/`draw_walk` take `admits` and `guarded` (the walk state gains `held`; a second
consecutive hold into a guarded bar is refused), `applied_dominants` takes `plain`, and the anchors
split into `admitted_roots` (an empty bar, unrefused, for the placement search) and `admitted` (the
refusal); the weave passes none of them. Step 3, the checker: P1 (`checker/repetition_pedal.py`)
spares an open-string pedal bariolage from `literal_repeat` in an unaccompanied bowed line, and the
repeat-run law reads the notes with chords intact; on the built checker F3 `literal_repeat` 7 → 5 (5 → 3 on
the 2026-09-23 corpus: corrected 2026-09-25, §11.8), the
cello's 10 → 8, `dead_repeat` 0 → 0 and 12 → 10, as §11.8 predicts. The cello checker calibration is
NOT re-mined in V1: its miner refused on a stale input stamp, and decision (i), taken under the
operator's delegation, carries it as documented drift for the cello campaign to re-mine after the
Stage-0 swap (§11.8, §11.13). Step 4, the plan: the frame's rule files
(`data/grammars/violin_prelude/`, every value a record with two witnesses -- from two pieces, since the
cello rewrite's commit 5 (§11.16) -- or a door tagged with its ruling), the key-free `drawn_frame` and the
`placed_frame` search (`solo_line_frame*.py`, the types in `domain_frame.py`), and the plan census -- every count §11.11 measured, reproduced exactly (§11.10 step 4).
Step 5, the surface: the passage figures as explicit per-beat cycles, their re-fits, the opening, the summit and
the last bar (`solo_line_passage*.py`, the surface's records in `passages.yaml`), and the `passage` line engine
registered beside `weave` -- the surface census reproduces §11.11's 563,216 realisations exactly, and every
sampled line through the engine's own hooks, the Form's render and the real checker is error-clean
(§11.10 step 5). Step 6, up to the compose: the genre `data/genres/violin_prelude.yaml` (§11.7's keys),
`violin.yaml`'s `gm_program: 40`, the piece-free valve reaching every slice a solo line reads, and the §11.12
pre-registration from the draw line alone -- B 1004, G 1006, B♭ 1000, B minor 1003, each placed exactly as §11.12
says -- with the prediction written before any compose (§11.10 step 6). The four pieces were then composed ONCE
each (2026-09-24): 0 errors and 0 warnings, and every bar the placement fixes, note for note, as predicted.
Bob read them blind (G NOT FIT; B minor, B♭ and B FIT) and the operator released them by ear the same day; the
read, the credits, the unmet rule, the release, Chaz's diagnosis as the V2 work list and the decisions taken
under the delegation are §11.15, and Chaz's release-review fixes (F1–F5) are applied: every frame section
states `timing` and `applied` (L031), one `PITCH_CLASSES` and one dominant index (A007), the engine asserts the
genre's grain is the surface's, the docstrings say the engine composes, and this line records the read and the
release. No violin note moved (the plan and surface censuses exact, the registered bars unchanged).
Cello notes unmoved after each step (C, D, B♭, Dm, seed 1000). The §11.14 corrections to the earlier
sections are applied. Rulings owed (§10).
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
- **Pool option:** drawn whole; EACH option needs two witnesses. Two passages of one movement are ONE
  witness: the loader counts witnesses by piece since the cello rewrite's commit 5 (§11.16).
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
absorb it later (Q8). *(As built, no `ImpliedRank` type exists: the ranks are the passage figures' named
ranks, re-fitted by `src/composition_model/solo_line_passage_ranks.py`, §11.4.)*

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

*Resolved 2026-09-25: the cello rewrite (`docs/Tier3_Design/cello_prelude_passage.md`) put the cello on the passage engine, so none of
the left column is live: every module and file it names that only the weave read -- the model plan type, the
model-read surface, the apex seat, the rules island, the bass grammar and rules, the clock, the held figure and
the close -- was deleted with the model files (its §5.5). The two cello facts that stay are shared: the #0491
repeat-run law, re-measured on F3 (§11.8), and the harness, parameterised over every passage-engine genre (its
§7.10). The table is the design's starting point.*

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
  the anti-copy gates; a one-body violin consort (none exists — `violin_isolation` is a two-voice rig);
  `gm_program: 40`; caps of 2 held / 4 rolled. Before writing it, audit the held-figure mechanisms the ear already approved (keyboard A1b, duetto
  Device E).
- **Kept in V1 (Q14):** the S4d cell path, with its tests; the commit names #0492's reds (§11.9).
  V1 deletes nothing (§11.9), so the unreachable synth modules this line once listed with it
  (`solo_line_synth_spans`, `_synth_draw`, `_synth_bands`, read only by `tests/solo_line_synth_test.py`)
  also stay, the cello campaign's to retire. *Superseded 2026-09-25 (the cello rewrite's F1, `docs/Tier3_Design/cello_prelude_passage.md`
  §4.3): Q14's reason, S5, died with the weave, and the S4d cell path, its tests and the synth modules were
  deleted at the flip (its §5.5).*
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

**The credited-sentence ledger, V1 (entered 2026-09-24; §11.15).** Bob's blind reads of the four V1 pieces credit
24 of the 26 items §11.13 predicted. Every later landing re-reads the same seeds against these sentences: "no
credited sentence lost" means each one below is still in Bob's text. Chaz matched each item to Bob's words.

- **G major, seed 1006, NOT FIT** (6 of 7):
  - key stated: *"The key is clear at once."*
  - the opening returns: *"The opening cascade comes back at bars 27-28."*
  - each bar like the last, the lowest note on the same beat: *"open G3, struck once on each downbeat, a bell
    under the changing chords"*
  - the pattern changes with the harmony: *"neighbouring chords slide into each other by step. That is
    competent, and it is the best of the figure-work."*
  - a real cadence: *"Bars 24-25, D down to open G, are the one clean cadence in the piece."*
  - an open string against a stepping voice: *"In bars 16-20 the bass steps down F#4 E4 D4 C#4 B3 under a held
    A."*
  - NOT credited, the summit: *"bar 24 is a flick of the wrist, not a summit"*.
- **B minor, seed 1003, FIT** (7 of 7):
  - key stated: *"It announces the key and the instrument together"*
  - the opening returns: *"Lovely falling opening, and it's nice when it comes back"*
  - each bar like the last: *"the three upper notes move by step from bar to bar"* and *"The bass speaks as one
    semiquaver on each downbeat."*
  - the pattern changes with the harmony: *"In bars 3-7 the inner notes move by step, so the changes glide."*
  - a summit by a run: *"The climax in bar 19 is correctly made."*
  - a real cadence: *"a proper V-i at bar 20"*
  - an open string against a stepping voice: *"In bars 11-15 the bass walks down one step a bar, F#4-E4-D4-C#4-B3,
    under a ringing open-A drone. That is idiomatic violin bariolage"*
- **B♭ major, seed 1000, FIT** (5 of 6):
  - the opening returns: *"The bar-1 cascade comes back note for note at bar 26, and the rising tonic arpeggio of
    bar 27 answers it."*
  - each bar like the last: *"the chord tones at least move by step from bar to bar"* and *"a Bb3 pedal in bars
    2-6, struck once a bar"*
  - the pattern changes with the harmony: *"the harmony changes under a fixed point, which is the most convincing
    handling in the piece."*
  - a summit by a run: *"The approach is the best-directed gesture in the piece."*
  - a real cadence: *"a genuine, final-sounding perfect cadence"*
  - NOT credited, the key stated: *"The key takes a while to settle."*
- **B major, seed 1004, FIT** (6 of 6):
  - key stated: *"It is calm, conventional and clear."* (against it: *"until bar 3 it could just as well be E
    major"*)
  - the opening returns: *"The opening sweep comes back in bar 21, and bar 22 answers it"*
  - each bar like the last: *"It holds B3 as a pedal in bars 2-6"*
  - the pattern changes with the harmony: *"Over the pedals (2-6, 15-17) it picks the nearest chord tones, so the
    inner lines step smoothly; that works well."*
  - a summit by a run: *"feeds straight into the bar 18 run: the best-prepared moment in the piece"* (the same read
    also says *"You hear a flick upward, not a summit."*)
  - a real cadence: *"A true V-I cadence lands at bar 19."*

**Bob's top three faults per seed, V1** (ranked as he wrote them; a later landing's "no new fault ranked above
it" is read against these):
- **G major, 1006:** 1 *"NOTHING PULLS"* (bars 3-23); 2 *"LITERAL COPIES"*; 3 *"D MAJOR IS VISITED, NEVER
  ARRIVED AT"*.
- **B minor, 1003:** 1 *"The figure is a template filled with chords, not a line"* (bars 3-10, 16-18, 20-21);
  2 *"Nothing arrives in the middle"* (bars 8-15); 3 *"The summit is small and unprepared"* (bars 16-19).
- **B♭ major, 1000:** 1 *"The line on top goes nowhere for 22 bars, and the piece runs on two figures, each
  repeated exactly."*; 2 *"The pivot bars go hollow, and the outer notes move in parallel octaves."*; 3 *"The
  summit is spent early."*
- **B major, 1004:** 1 *"Mechanical surface; the music marks time"*; 2 *"Bars 7-9: the bottom drops out and the
  new key never lands"*; 3 *"Bars 11-14 go hollow"*.

**The operator's verdict on the same four, by ear** (2026-09-24, the renders in
`d:\downloads\serenda\OURS_violin_v1\`, folder since cleared; recompose the six seeds on master to reproduce them,
byte-identical): *"all 4 are astounding. commit,merge,ff.prune all"*. The four V1
pieces are the TASTE BASELINE: a later stage must keep what he heard in them (decision (D-d)).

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
    operator rules on parking the weave. *Done, differently, 2026-09-25: the cello moved onto the passage
    engine as C1 of `docs/Tier3_Design/cello_prelude_passage.md`, and the weave, the model files and their tests were deleted in
    the same commit (its F1); the cello's gate is its own four pre-registered pieces read blind by Bob (its
    §7.14), not a pass keeping the weave's credited sentences.*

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
- **Cello debts** — the rescue's own Bob refusal, #0492, `[1009-F]`, #0513. (The cello-bow patch is cleared:
  the Philharmonia cello landed 2026-09-28 on the operator's *"VERY convincing, land it"*.)
- **Keyboard numbers that move when 1006 leaves those slices** — their owners judge them.

## 10. Rulings owed

**RULED 2026-09-23** (after the V0r excerpts, `d:\downloads\serenda\BACH_reference_violin_v0r\`): **Q1
layered**, **Q2 the texture sentence confirmed** as Bob's acceptance line, **Q3 one violin, one line**,
**Q5 a repeated figure over an open-string pedal passes** (a stopped-string rut is still refused), **Q10
`corpus\sources\bach\`, flat**; and the comparator download (the Bach Violin Dataset's public-domain
MusicXML, 56 files) approved. The operator heard Bach's own Preludio
through the VPO violin (`violin`, certified) and called it *"brilliant"* — the sound is not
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
- **Ruled since (the 2026-09-28 owed-questions sweep):** Q6 -- *"yes, add M011"*, law M011 in `laws.md` (text ratified 2026-09-29); Q8 (N-voice) and Q9 (budget) recorded MOOT. Nothing from §10 is owed.

**RULED 2026-09-24** (after hearing the four V1 renders, `d:\downloads\serenda\OURS_violin_v1\` (folder since cleared;
recompose the six seeds on master to reproduce them, byte-identical)): V1 is
released — *"all 4 are astounding. commit,merge,ff.prune all"* — over Bob's 3 of 4 and the unmet §11.13 rule
(§11.15).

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
| **goal-2026-09-23** (the `/goal` delegation) | *"make sensible decisions yourself"*: the records the build extended past Q15's three quoted values -- `anchors.pin_opening`, `pin.degrees`, `pin.near` (with the departure's free-bass entry), `other`, `refit.other` -- each `door: provisional, ruled: goal-2026-09-23`, retired at V2 by the passage tables (decision (D-c), §11.15). Since the cello rewrite's commit 5 it also tags the records restated there with V1's values -- `dominant`, `spacing`, `departure_bass` -- and `lengths.departure` (§11.16) | §11.4, §11.7, §11.16 |
| **V1 release** (2026-09-24) | *"all 4 are astounding. commit,merge,ff.prune all"*: the operator's ear releases V1 over the unmet §11.13 rule; it ratifies the sound of the four pieces, not the rule files' records | §11.15 |

Q7 is ruled (2026-09-23, above); Q6 was ruled 2026-09-28 (M011, `laws.md`); Q8 and Q9 were recorded MOOT 2026-09-28.

**The loader refuses:**
- a one-witness value without `door:` and `ruled: <id>`;
- an id missing from the file's `rulings:` header (id, date, quoted ruling);
- any `min`, `max` or `band` key;
- a frame section that does not state `timing` and `applied` (L031: a silence there would decide the form).

Since the cello rewrite's commit 5 it also refuses a record whose witnesses name fewer than two PIECES without a
door, a section that does not state `anchor`, and an absent or unimplemented `dominant`, `other`, `spacing` or
`departure_bass`, and it holds every per-metre table to the metres the pool draws (§11.16).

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

The build also cited Q15 for five records its ruling does not quote (the pin passage's opening on I, the pin's
degrees and nearness, the other rank and its re-fit; Chaz F6). Since the close-out they carry the delegation's
own id, `ruled: goal-2026-09-23`, still provisional until V2 measures them (decision (D-c), §11.15).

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

*(Built, step 5.)* The figures are `passages.yaml`'s `head` records by length (`door: sentence, ruled: Q4`,
*"in a figure of our own"*); the two octaves are `frame.yaml`'s `span` (24, the law 6/6 of the last bar, which
the loader holds at or under the apex offset, so the head's first note is never the maximum). The six conditions
are `solo_line_passage_gesture.head_faults`, over (onset, duration, pitch) notes and the next bar's first pitch;
the line asserts them on every opening once the bar after it is laid (`solo_line_passage.passage_line`), so a
head figure that breaks the class refuses where it is laid (it needs a key). The fixtures are Bach's own notes
(`tests/solo_line_passage_test.py`, read once from `canonical.db`): 1009/1 bar 1 and 1006/1 bars 1–2 (its quaver
rest included) accepted; 1007/1 bar 1 and 1010/1 bar 1 rejected (conditions 1, 4 and 6 -- neither opens on
T+24, and each strikes T on a rising beat head); a one-octave fall rejected; the condition-6 fixture fails
condition 6 alone. All 8 gate heads meet the class with no x–step–x.

### 11.4 Passages

| Figure | 3/4 cycle | Class witnesses |
|---|---|---|
| `fall` (HELD) | (bass top upper inner)(top upper inner upper)(top inner upper inner) | one rank pattern held ≥ 3 bars, lowest on slot 1: 1006/1 120–122; 1001/4 160–163 |
| `pin`, stopped (HELD) | (W P O P)(O P W P)(W P O P) | 1006/1 46–49 (C♯5); 1005/4 89–96 (G4) |
| `pin`, open (PEDAL) | (W P O P) ×3 | 1006/1 13–28 (E5); 1005/4 97–104 (A4) |

W is the walker, P the pin and O the other rank. Figures are explicit per-beat tuples, with onsets by accumulation (L028).

**Loader invariants** (each with a must-reject fixture):
- the `fall` bass sounds once, on slot 1 (since the cello rewrite's commit 5, the clock of §11.16: on slot 1 and
  every P slots after, nowhere else, P dividing the bar -- V1's cycle is P = the bar);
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

*(Built, step 5.)* The cycles are `passages.yaml`'s `figures` records -- one list of rank names per beat, a bar
long (`fall`, and `pin` by kind, `open` and `stopped`) -- typed as `SurfaceRules` (`common/domain_passage_rules.py`),
whose own invariants are the loader's: a fall sounds its bass once, on slot 1 (the §11.16 clock since the cello
rewrite's commit 5); a pin cycle's walker is on slot 1
and its pin at the same positions of every beat; a cycle restating one beat throughout is refused on a stopped pin
("open cycles only on open strings"); and `solo_line_passage_rules.py` holds every cycle and head to the frame's
metres at the `grain` (`[1, 16]`, `door: sentence, ruled: Q2`, *"One unbroken running line of semiquavers"*),
summed, never divided (L028). Each ships its must-reject fixture (`tests/solo_line_passage_rules_test.py`).
The re-fits are `refit.other: hold` (provisional, `ruled: goal-2026-09-23` since decision (D-c); the build first
cited Q15) and `refit.fall: least_motion` (Q2, *"A figure is held while the harmony changes under it"*), implemented by `solo_line_passage_ranks.py` over the SOUNDING chord (the
grid slot's `chord_pcs` in a compose): O and a fall's voicing read the same definitions the walk admits on --
`solo_line_frame_walk.other_pitches` (now over a chord's pitch classes) and `voicings`, the one definition of a
complete voicing (`voiced` reads it, A007). The departure's free bass enters against `pin.near` (T+12), the one
entry reference the design names for both (§11.2's entry-register column, §11.4's pin order); its note says so.
Since the cello rewrite's commit 5 that entry is its own record, `departure_bass: {near: 12, member: nearest}`, at
the same value (§11.16).
`solo_line_passage.py` writes each bar by what covers it (`bar_parts`, `bar_surface`: one pure step the compose
and the census share), lays the line in time by accumulation (`solo_line_passage_figure.timed`), writes every
pitch as its NATURAL (the Form's `LineNote` contract; the grid raises what the slot declares) and closes with the
BACKSTOP over the line as it sounds (spelled by `emission.emit.spell_and_emit`, the render's own):
`piece_checker_repetition._check_literal_repeats` with P1 must find nothing. It refuses the stopped PEDAL and
accepts G's open-A4 PEDAL and the B-minor PEDAL running into the approach (`tests/solo_line_passage_test.py`).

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

*(Built, step 5.)* `solo_line_passage_gesture.py`: the summit is `passages.yaml`'s `summit.run` (7 steps,
Q15) up the home key's NATURAL scale from D, then the bar filled at the grain by its own chord's members below
the apex, falling (`summit.resolution: dominant`, Q2); the first of them is asserted to be the scale step under
the apex (6 → 5). In minor the run is written G5 A5 and the speller raises them (`spell_line`'s pass 1 raises
the leading tone, pass 2 the 6th stepping into it), so the emitted B-minor summit is the table's, G♯5 A♯5 --
the one bar where the emitted notes are not the surface's written pitches. The last bar is `final: rise`
(1006/1, 1012/1): T and each tonic member to T+`span`, the last held to the bar line by `timed`. The test reads
all fourteen gate placements' emitted notes on the compose's own content stream: every check above holds, the
summit bar is the table's in all four keys, and §11.12's registered bars (both openings of G, each pin
passage's first bar) are the design's note for note.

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

*(Built, step 4.)* The plan types are `common/domain_frame.py`: `FrameDraw` (slice, seed, metre, mode, head,
timing, and `roles`, the sections in order with their bars), `Passage` (a `fall` over its bass, or a `pin`
with its kind, side and walker), `FrameWalkView` (the eleven `WalkPlan` fields and `admits`, `guarded`,
`plain`) and `FramePlan` (the draw, the key, T, D, the apex, the compass, the candidate taken and the
empty-bar skips before it, the passages, and `walk`, its `FrameWalkView`). The loaded rules are typed in
`common/domain_frame_rules.py` (`FrameRules`, `FrameSection`, `FramePedal`, `PassageRules`). §11.9's
modules are split further at M008: `solo_line_frame_records.py` (the record discipline), `solo_line_frame_pins.py`
(the pin candidates and walkers), `solo_line_frame_view.py` (the arch, regions and pedals of a draw in a key)
beside `solo_line_frame.py` (`drawn_frame`, `frame_draw`, `placed_frame`), `_keys` (the coordinates and the
search), `_walk` (`admits`, `guarded_bars`, `plain_bars`, and `ranks_hold`, the free-rank test the census
reads) and `_trace` (`draw_line`, `placed_lines`). The search reads the walk's own start state, so
`solo_line_walk.start_state` is new (`walk_roots` reads it too; the module is at 80/80), and the anchors'
`close` span name is public as `CLOSE_ARCH`, which the loader holds the frame to. Neither moves a cello note.
`drawn_frame` is memoized and takes no tracer, so its one trace line is `draw_line(draw=...)`, which the engine's
`plan_spine` writes first when it composes (built at step 5); the census sweeps it for seeds 1000-1039, and step 6's
pre-registration reads its seeds from those lines alone.

### 11.7 Genre, engine and data

**`data/genres/violin_prelude.yaml`:** `occasion: prelude`, `form: solo_line`, `idiom: broken_chord`, `voice_count: 1`, `harmonic_rhythm: bar`, `plan_models: violin_prelude`, `line_engine: passage`, `walk_grammar: bowed_prelude` (PROVISIONAL; `cello_prelude` until the cello rewrite's commit 1 moved the walk grammar to the shared slice, `docs/Tier3_Design/cello_prelude_passage.md` §5.3), `consort: violin`, `engrave_solo: true`, `base_subdivision: 16`, `metre: [3, 4]`, `scope: medium`, `default_affect: Freude`, `humanisation_intensity: 0.4`. There is no hold-length key: only the weave read it, and since the cello rewrite it is a retired knob, refused if a brief sets it (`brief_resolver_genre._RETIRED_KNOBS`).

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
- *(Built, step 5.)* `ENGINES` holds `passage` (`solo_line_passage_engine.PassageEngine`) beside `weave`. Its
  hooks are the Form's five: `pinned_metre`, `journey_labels` (the draw's regions as resolver labels,
  `solo_line_frame_view.region_labels`) and `body_bars` read `drawn_frame` of the genre's `plan_models:` slice;
  `plan_spine` places the frame on the instrument (`Scoring`'s open strings and compass), writes `draw_line`
  first and the placement lines after it into the trace, and returns each region at its first bar with no
  cadence; `build_spans` draws the walk on `admits`/`guarded`, the applied dominants with `plain`, builds the
  grid and writes the line (`PlanSpans.line`) for the Form's render, which is unchanged. A brief whose metre or
  key path is not the draw's refuses; `walk_grammar` is asserted non-empty where it is read. The grain is stated
  twice, the genre's `base_subdivision:` and `passages.yaml`'s `grain`, so the engine asserts they agree (grain ×
  subdivision = 1, Chaz F3); its must-reject fixture is a brief counting twice the subdivision. The applied
  dominant's licence is `solo_line_quality.applied_chord`, factored out of `applied_dominants` (the coin is drawn
  exactly where it was; the cello is byte-identical) so the census reads the same definition. Since step 6
  `data/genres/violin_prelude.yaml` names the engine.

*Since the cello rewrite (2026-09-25, `docs/Tier3_Design/cello_prelude_passage.md` §5.5): the weave engine and its hooks are deleted;
`ENGINES` holds `passage` alone and both prelude genres name it. The bullets above that name the weave are V1's
build record. The piece-free valve below is `tests/analysis/solo_line_rules_piece_free_test.py` since the
rewrite (its per-piece list emptied, every rule file held), and the promotion test that skipped the declaration is
`tests/analysis/bowed_prelude_grammar_test.py`, gating the shared harmony alone.*

**Instrument:** `violin.yaml` gains `gm_program: 40`.
- It has none today, so `driver_scoring.py:113/:124` falls back to the harpsichord.
- The `.mid` files of `violin_cello`, `violin_duo` and `violin_isolation` change; no `.note` does. This is logged.
- *(Built, step 6.)* `gm_program`'s only readers build `Instrument.gm_program`
  (`driver_scoring._monophonic_instrument`, `driver_capability`), which reaches the `.mid` program change and
  the humanise sidecar through `driver_outputs`, and nothing that composes. Read through each consort's scoring,
  the violin voices move from 6 to 40: `violin_cello` voice 0 (the genres `canon_contrary`, `canon_fifth`
  and `canon_third`), `violin_duo` voices 0 and 1, `violin_isolation` voice 0 (neither bound by any genre), and
  `violin` voice 0 (this genre). The cello's 42 is untouched.
- *(K1 of the parts core: `gm_program` is REQUIRED in every instrument file; its one reader is
  `driver_capability.part_instrument`, the builder `scoring_from_formation` calls per part, and the
  harpsichord fallback is deleted.)*

**L029:** every musical decision lives in `frame.yaml` or `passages.yaml`, with its witnesses or its door. That includes the pools and their draw rule. No code carries a pitch literal.

**The piece-free valve.** `tests/analysis/cello_prelude_rules_piece_free_test.py` becomes parameterised over the roster's `solo_line` genres.
- It reads each slice's population from `data/grammars/<slice>/_population.yaml`: 1006–1012 for the cello (a new file that moves 0 notes) and 1001–1012 for the violin.
- `population` is a provenance key.
- No mapping is keyed by slice name (M010).
- Must reject: `value: {pin_length: "1007/1 32-36"}`.

*(Built, step 4.)* The rule files are written as RECORDS: a `value` with `witnesses` (two or more), or with
`door: sentence` (its `clause:` quoted verbatim from the ruling) or `door: provisional`, each door tagged
`ruled:`; a witnessed record may also name the ruling that chose it (`apex` Q4, `sections` Q11); `weak: true`
marks [WEAK]. The doors: Q2 sentences for the summit in the pedal's last bar, the pin order (open strings
first), the walker and the fall's complete voicing; Q4 for the head's length; Q13 for minor's III; Q15 for the
pin passage's length and the arrival's length (and, at step 5, the summit's run); `goal-2026-09-23`, the `/goal`
delegation, for the pin passage's opening on I, its pin's degrees and nearness, and the other rank (step 4
first tagged these Q15, which quotes none of them; relabelled by decision (D-c), §11.15). Every section states
its `timing` and `applied`, and the loader refuses one that omits either (L031, Chaz F1; the values stated are
the ones the loader once filled in, so no note moved). Step 4 writes what the PLAN reads; the surface's figures, head, summit run and final bar join
`passages.yaml` and `frame.yaml` at step 5. The valve runs over every slice that declares a
`_population.yaml` (its `population.catalogue` is the regex), and asserts that every roster `solo_line`
genre's slice declares one -- so it covers this slice before step 6's genre file exists; `witnesses`,
`rulings`, `clause` and `population` are provenance keys. The cello's `_population.yaml` is new (BWV 1006-1012,
the numbers the valve always refused), and `tests/analysis/cello_prelude_grammar_test.py` skips the
`_`-prefixed declaration, which promotes nothing.

*(Built, step 6.)* The genre is `data/genres/violin_prelude.yaml`, with exactly the keys listed above. A dry
resolution (no compose) resolves it: 3/4, the `passage` engine, the cello walk grammar, the
`violin` scoring (compass [55, 96], open strings G3 D4 A4 E5, program 40) and the frame's key path.
Now that a genre names the slice, the step-4 stand-ins go:
- the frame and passage test fixtures read the slice, the walk grammar and the instrument off the roster's
  passage-engine genre (`engine_field`; the instrument is the one voice its consort binds), and the engine's
  name off `PassageEngine.name`. *(Since the cello rewrite's test harness, `cello_prelude_passage.md` §7.10: off
  EVERY passage-engine genre, `genre_fixture.engine_genres`, one `PassageGenre` each, every test run once per
  genre; the exact numbers of steps 4–5 are the genre's `tests/fixtures/passage/<slice>.yaml`, this slice's
  `violin_prelude.yaml`. `engine_field` itself left with the weave's fixtures when the cello flipped to this
  engine, commit 6.)*
- the two `_population.yaml` files no longer restate an instrument: the consort is its one definition (A007).
The valve now requires EVERY slice a `solo_line` genre reads, its `plan_models:` and its `walk_grammar:`, to
declare a population. Its must-reject fixture is a solo line planning from, walking on, or naming no slice that
declares none. The rest of the roster sweeps now take the genre too: the engine registry's four, the
close-coverage guarantee, and the brief-key, block-key, retired-knob, chord-quality, texture and metric-row
sweeps.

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
  - `repetition.py:94`, where `find_loops_in_notes` passes `None`, so its 11 test calls and `tools/research/repetition_cli.py:37` are unchanged (the CLI docstring says it applies no P1);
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
  *Corrected 2026-09-25 (the cello rewrite, `cello_prelude_passage.md` §7.8): on the 2026-09-23 corpus F3 reads
  5 → **3** (1006/1 92–93; 1005/4 35–36, 95–96). This measurement's 1005/4 source wrote its repeats out, so each
  of its two cells counted twice (77–78 restates 35–36; 137–138 and 197–198 are today's 95–96). The counts are
  committed as `tests/analysis/checker_bowed_preludes_test.py`; the cello's are unchanged.*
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
open strings (`_repeat_margin_rows`), so that re-mine carries P1. *Superseded 2026-09-25 (the cello rewrite's
commit 4, `cello_prelude_passage.md` §7.8): the calibration RECORD is now the committed test
`tests/analysis/checker_bowed_preludes_test.py`, run on today's corpus; `checker_calibration.yaml` is owed no
re-mine and went, with its miner, at the rewrite's flip (commit 6).*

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
- **Bach through the built checker** (`scratchpad/build/bach_real.py`, the study's population and one-line reading): F3 `literal_repeat` 7 → 5 with exactly the five residues above (5 → 3 on the 2026-09-23 corpus: corrected 2026-09-25, above), cello 10 → 8 (1009/1 21–23, 62, 64, 66, 68, 70; 1010/1 56–57; 1012/1 94); `dead_repeat` F3 0 → 0, cello 12 → 10 (1008/1 59 and 1012/1 30 leave). `check_piece` given every note reports the same bars. The study's reading carried FLOAT onsets (`dline.one_line_segments` subtracts the grid's float segment start 0.0), which its P1 draft absorbed with `int()`; the built P1 keeps the Note contract's Fraction onsets, so the run reads the same values as exact Fractions.
- **The calibration re-mine was BLOCKED, before any edit of this step, and the hard stop is resolved by decision (i)** (above, and §11.13). `tools/mine_cello_prelude_checkcal.py` refuses on its input-stamp assert: `data/mined/cello_preludes/chains.yaml` was measured on the 2026-09-17 corpus generation and `canonical.db` is the 2026-09-21 rebuild (*"re-run its tool on this DB first"*). The step's report named `solo_line_form_rules.py` and `solo_line_synth_spans.py` as readers of `chains.yaml` and `arc.yaml`; neither opens a `data/mined/` file — the two reach the compose path through the verbatim promotion into `data/grammars/cello_prelude/` described above. `checker_calibration.yaml` is byte-identical to the committed copy. The miner's own call site is updated (`_repeat_margin_rows` passes the cello's open strings), so the next re-mine carries P1.

### 11.9 Files

Modules stay ≤ 80 SLOC and functions ≤ 30 statements, with unique names.

*V1's file list, as built. Since the cello rewrite (2026-09-25, `docs/Tier3_Design/cello_prelude_passage.md` §5.5) the weave engine it
lists as moved verbatim is deleted, with the 41 other weave-only `solo_line_*` modules, ten `common/domain_*`
modules, the model files and their tests.*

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
  *(Built, step 4, on all fourteen gate placements.)* "The same walks" is the SAME WALK a fifth lower: each walk
  `draw_walk` draws on the violin (seeds 1000-1039) walks on the shifted plan degree for degree at the chain's
  own weight on every bar line. It is not the walk the same SEED draws there: a bar's roots are offered in
  pitch-class order, which a transposition permutes, so one stream picks differently in two keys (the walk's
  order, the cello's too, not a register decision).
- **Reachability:** per function.
  *(Built, step 5.)* `tests/solo_line_passage_reach_test.py`: every `def` of `solo_line_frame*.py`,
  `solo_line_passage*.py`, `common/domain_frame*.py` and `common/domain_passage_rules.py` (methods, properties
  and nested defs; not lambdas, comprehensions or Python 3.14's `__annotate__` thunks) must run under the surface
  census, a line of each gate placement through the engine, and the PEDAL unit fixture, every memoized function
  cleared first; observed with `sys.monitoring`. Its must-reject: a run calling one function of a module
  reports the rest.
- *(Built, step 5.)* The surface modules as built: `solo_line_passage_ranks.py`, `solo_line_passage_figure.py`,
  `solo_line_passage_gesture.py`, `solo_line_passage.py` (the sequencer and the backstop) and
  `solo_line_passage_engine.py`, with two splits at M008: `solo_line_passage_rules.py` (the surface's loader)
  and `common/domain_passage_rules.py` (`SurfaceRules`). The swap test through the surface runs inside the
  census: every realisation is written in lock-step on the twin placement (the instrument shifted −7, a fifth
  lower) and every bar asserted a fifth lower (`tests/solo_line_passage_census_test.py`).

**The commits.** Each needs the operator's approval and is staged by explicit path, never `git add --all`.
- **V0 is committed** (`0b44d4f20`: this plan, the one-violin consort and its tuning certificate, and `humanise_midi --target` with its test and log entry).
- **Build steps 1–3 are one commit**, rebased onto master before it is taken: the registry and the moved weave hooks, the walk's engine conditioning, P1 and the chord fix, with their tests, the documents §11.8 names, the R10 drift corrections and the step's log entry. No violin genre exists in it; its screen is the cello identity screen (0 notes moved, exactly the two new `.brief` fields). Its message names the #0492 reds (Q14) and decisions (i)–(iii) of §11.13.
- **Steps 4–5 (the plan and surface censuses)** commit on their own once every census assertion holds.
- **Step 6 (genre, `gm_program`, registration, the compose)** goes to the operator only under §11.13's release rule; its message quotes Bob's credits piece by piece, states "k of 4 FIT", and names the #0492 reds (Q14).
  *(2026-09-24: the rule was NOT met and the operator released V1 by ear, §11.15. The message quotes the credits,
  states 3 of 4 FIT and 24 of 26 credits, says the rule was not met, and quotes his release. Steps 4–6 land as
  ONE commit, not two: the steps 4–5 tests read step 6's genre file (`engine_field` on the passage engine), so a
  separate steps 4–5 commit could only be staged by reversing step 6's hunks in the index.)*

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
   - *(Built, step 4.)* Every count equals §11.11, exactly, from the built code (`tests/solo_line_frame_census_test.py`,
     `_swap_test.py`, `_test.py`, `_rules_test.py`; the numbers held in `tests/fixtures/passage/violin_prelude.yaml`
     since the harness, `cello_prelude_passage.md` §7.10): the fourteen gate placements on candidate #1 with §11.4's
     pins, T, D and apex; walks 31,020 / 38,544 (B), 31,020 / 24,090 (G), 31,020 / 38,544 (B♭), 58,724 (B minor),
     505,924 in all; the registered four's root paths per section; the anchors on every walk and on every walk
     `draw_walk` draws for seeds 1000-1039; (a) and (b) on every walk; fixture (a) with bar 8 {III, VII} and bar 9
     {II, IV, VI} and no walk (built from the frame's own parts -- a minor-late draw with 8-bar pin passages, the
     passages set by hand -- so its admitted sets are the conditioning's own); fixture (b) 24,090 walks, none rank-clean, every one dead at the home bar 1, and all
     five home bars empty with (2); Chaz's walker dead without (2); the minor-late draw refused. Over all 24
     tonics (a scratch census, not a test): 72/72 placed, 64 on #1, C late #181, F #9, A minor #6, 402 skipped,
     all on an empty bar, 3,012,450 walks -- every placement's candidate, skips and walks equal to the design's
     run line for line. The six combination draws are the lowest seeds of the sweep that take each combination:
     major late h1 1000, early h2 1003, early h1 1004, late h2 1006; minor early h1 1000, early h2 1003.
5. **Surface census.**
   - Build a PEDAL unit fixture through `check_piece`.
   - Run the exact DP over walk state × rank state × M1 colour, with every applied chord voiced as realised.
   - Assert that ranks are admissible, that no three bars are identical, and that there is no repeat run.
   - Assert that D and T are lowest at the cadence, the apex is unique, and the range stays in the compass.
   - Sampled lines through the real `check_piece` (grid, P1) must show 0 errors.
   - Every census line reaches the checker with Fraction onsets (the Note contract): a script reusing
     `designer_r1/dline.one_line_segments` reads floats, and the built P1 needs Fractions (§11.8, the
     step-3 note; `scratchpad/build/bach_real.py` is the exact reading).
   - *(Built, step 5.)* Every count equals §11.11, exactly, from the built code
     (`tests/solo_line_passage_census_test.py`, `_test.py`, `_rules_test.py`, `_reach_test.py`; the numbers held in
     `tests/fixtures/passage/violin_prelude.yaml` since the harness, `cello_prelude_passage.md` §7.10). The census is an
     exact dynamic programme over walk state × colour × rank state (× the bar written and the identical-bar run),
     each bar written by the surface's own `bar_surface` under the chord it sounds -- the realised triad, or the
     applied dominant on its root where `solo_line_quality.applied_chord` licenses one and its share is above
     nothing: 34,848 realisations in B, G and B♭ early, 43,362 in B and B♭ late, 24,090 in G late, 66,250 in B
     minor; 563,216 over the gate on 505,924 walks. On every realisation every re-fit finds its ranks, no three
     bars are identical, no pitch sounds three times running, D is lowest on the summit's slot 1 and T on the
     cadence's, the apex is the unique maximum and the range is in the compass -- and the same realisation on the
     instrument shifted −7 writes every bar a fifth lower. The test samples six lines a placement (the compose's
     own content stream first) through the Form's five hooks dispatched to the engine, the Form's render and the
     real `check_piece` (grid, P1): no error; `literal_repeat` without P1 on every G and B-minor line and on no B
     or B♭ line; the grid's chord the census's at every bar; every emitted bar the surface's written one but the
     minor summit. The design's own sample sizes ran as a scratch census (`scratchpad/build/step5/census_step5.py`
     → `gate_step5.txt`, `all24_step5.txt`): 4,200 gate lines, 0 errors, `literal_repeat` 1,800 without P1 → 0
     with it, 0 grid-chord mismatches, the apex the unique maximum on every line, ranges B3–D♯6, G3–B5, B♭3–D6,
     B3–D6, and 284 `bar_shape_repeat` warnings, all on early major placements (the design's sample saw 262, the
     same placements); all 24 tonics, 72 placements, 3,012,450 walks and 3,380,520 realisations, 2,880 lines, 0
     errors, 0 loops, 0 mismatches, every range inside G3–A♯6. The PEDAL unit fixture is the G late h2 and B-minor
     early h2 pieces on a fixed walk (each bar the lowest live root, no seed) through the real grid, the surface
     and the checker, and the G departure's PEDAL a semitone down on a stopped G♯4, refused by the checker and by
     the backstop. Reachability holds for every `def` of the engine's modules.
6. **Register and compose.**
   - Add the genre, the consort and `gm_program`.
   - Register the seeds (§11.12) and write the prediction.
   - Compose each piece ONCE.
   - *(Built up to the compose, step 6.)*
     - **The genre, `gm_program` and the valve** are as §11.7's step-6 note says.
     - **Pre-registration.** The `L1 Frame draw` line is `draw_line(draw=drawn_frame(...))`, the line the
       engine's `plan_spine` writes first. It was written for seeds 1000-1039 in each mode on the genre's
       slice, and the seeds were read from those lines as text alone, before any walk or note existed:
       major early h1 → **1004**, major late h2 → **1006**, major late h1 → **1000**, minor early h2 →
       **1003**. So the gate is (B, 1004), (G, 1006), (B♭, 1000) and (B minor, 1003).
     - **Placements.** Each placement is read from the trace the engine's own `plan_spine` writes, through the
       resolved brief and the consort's scoring, stopping before any walk.
       - Each is candidate #1 with 0 skipped, and the lengths are 22, 29, 27 and 24 bars.
       - T, D and the apex are §11.12's, and so are the pins and walkers: M2 stopped C♯5 in B; home open D4
         (walker above) and M2 open A4 in G; home stopped B♭4 and M2 stopped C5 in B♭; M2 open A4 (III) in
         B minor.
       - The section root paths over every walk are §11.11's.
     - **Every bar the placement forces** was written by the built `bar_surface`: the openings, the summit, the
       return, the last bar, each fixed first bar, and every pin passage on each root path it can take. Each
       one is §11.12's note for note.
     - **The prediction.** It went into the prediction file before any compose: the pairs, their placements,
       the bar-by-bar prediction, the checker, the leaps, the faults and the release rule.
   - *(Composed, 2026-09-24: each registered pair ONCE, `tools/compose.py --genre violin_prelude --home-key <K>
     --seed <N>`; no recompose, no redraw.)*
     - **Checker** (the pipeline's `check_piece`: grid, P1, spans): 0 errors and 0 warnings in all four, at 22,
       29, 27 and 24 bars (259, 343, 319 and 283 notes). The same notes without P1 fire `literal_repeat` in G
       (2) and B minor (1) only, as predicted.
     - **Against the prediction:** each trace's five `L1 Frame` lines are the prediction's verbatim. Every
       bar the placement fixes is §11.12's note for note: the heads and their returns, each pin passage on the
       root path the walk took, each section's first bar, the summit, the arrival's first bar and the last
       bar. Every section's root path is one of §11.11's. The apex sounds once, as the unique maximum. The
       ranges are §11.12's. D is lowest on the summit's slot 1, and T on the arrival's downbeat.
     - **Leaps:** −19 summit→arrival in all four, and +20, +20, +20 and +22 arrival→return. Over an octave: 3,
       3, 3 and 2 per piece, each under the 2,000-line mean.
     - **§6.6** on the composed notes: no 4 bars share contour and roots with any source. The only 4+ contour
       run is the predicted 5-bar M2 against 1009/1 45–49, in G and B minor, and its roots never agree over
       4 bars. The longest exact interval run is 9, under the 13 to report.
   - *(Read, then released, 2026-09-24; §11.15.)*
     - **Bob, blind:** 3 of 4 FIT (B minor, B♭, B); G NOT FIT, its top fault *"NOTHING PULLS"* (bars 3-23).
     - **The §11.13 release rule was NOT met.** Condition 1 fails at 24 of the 26 predicted credits (G's summit
       and B♭'s key stated are missing). The "Bob names a Bach source" hard stop fired in 4 of 4, through the
       read's "does it remind you of a specific piece?" question. Condition 2 holds.
     - **The operator's release,** after hearing the four renders: *"all 4 are astounding. commit,merge,ff.prune
       all"*. His ear overrules the rule and V1 lands. Bob's faults stay the V2 work list.
     - **Chaz's release-review fixes F1–F5 are applied, and no note moved.** The plan and surface census tests
       are exact and unchanged. So are the registered bars of the four placements, which are read through the
       built code with no compose. The cello identity screen (C, D, B♭, Dm, seed 1000, against
       `after_rebase`) is byte-identical.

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
   - *(Added after the read, §11.15, D8. The prediction above is left as it was registered.)* This list gives
     1006/1 landmarks only, and it misses **BWV 1007/1 for the G slot**. The statement record's witnesses are
     1006/1 3–7 and 1007/1 1–5, and the G piece puts that 5-bar tonic pedal on open G3, which is 1007/1's key
     and open string. Bob named 1007 for G, and for B too.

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

*(After the read, §11.15.)* The read fell short of this rule: 24 of 26 credits, and the Bach-source stop fired in
4 of 4. The operator then released V1 by ear. Decision (D-b) rewrites the Bach-source stop for every read after
V1. It fires only when Bob names a passage he hears as **copied**, meaning the same notes or the same passage
plan bar for bar, with the piece and the bars named. If he names only a genre or a method, that is resemblance,
and resemblance is not a stop.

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
  site already passes the open strings, so that re-mine carries P1. *(Superseded 2026-09-25: the record is
  now `tests/analysis/checker_bowed_preludes_test.py`, and the file goes at the cello rewrite's flip; §11.8.)*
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

### 11.15 The V1 read and release (2026-09-24)

**Verdict: V1 is RELEASED by the operator's ear.** Bob rated 3 of 4 pieces FIT, and the §11.13 release rule was
not met. The operator listened to the renders and released all four. The rule stays recorded as not met, and
his release is recorded as overruling it; neither is relabelled a pass. The next stage is V2, decision (D-d).

**Bob's four blind reads.** Each piece was read alone: its `.note` and `bob.md`, under a letter.

| Piece | Key, seed, draw | Verdict | His one sentence |
|---|---|---|---|
| A | G major, 1006, late h2, 29 bars | NOT FIT | *"Pretty, tidy and definitely in G, but it's the same bar over and over, it wanders off to D and back without anything happening, and it sounds like a student's study, not a prelude."* |
| B | B minor, 1003, early h2, 24 bars | FIT | *"Lovely falling opening, and it's nice when it comes back, but in between it just changes chords a bar at a time; more a tidy étude than a Bach prelude."* |
| C | B♭ major, 1000, late h1, 27 bars | FIT | *"Nice enough arpeggio study: it goes round the chords, climbs once, and ends where it started, but I couldn't hum you a tune from it."* |
| D | B major, 1004, early h1, 22 bars | FIT | *"A neat little B-major broken-chord prelude that sweeps down, circles its chords, climbs once and sweeps back, and says too many bars twice to fill the time."* |

His top faults:
- **G:** *"NOTHING PULLS"* (bars 3-23). His fault 2 is the literal copies.
- **B minor:** *"The figure is a template filled with chords, not a line"*.
- **B♭:** *"The line on top goes nowhere for 22 bars, and the piece runs on two figures, each repeated exactly."*
- **B:** *"Mechanical surface; the music marks time"*.

Three of the four top faults are the same one: one fixed figure per passage, with bars copied exactly. That is
§11.12's predicted fault 2. G's is predicted fault 1.

**The credits, per piece.** Each of §11.13 condition 1's items was matched to Bob's words by Chaz, and every
credited sentence is in §8's ledger, quoted. The count:

| Piece | Credited | Missing |
|---|---|---|
| G | 6 of 7 | the summit: *"bar 24 is a flick of the wrist, not a summit"*. He puts the real peak at bars 13-15, where *"bar 13 jumps the whole texture up ... with no approach"* |
| B minor | 7 of 7 | none |
| B♭ | 5 of 6 | the key stated: *"The key takes a while to settle."* He also says *"The bar-1 run leaves out A"* |
| B | 6 of 6 | none. The summit is credited, but the same read also says *"You hear a flick upward, not a summit."* |

Six items apply to every piece, and a seventh (the open string) applies in G and B minor, so 26 were predicted and
**24 were credited**. Chaz's verdict line and the delivery README say "26 of 28". His own per-piece ledger has 26
items and 24 credits, and this section records those numbers.

**The release rule, NOT met.**
- **Condition 1 fails.** Two credits are missing: G's summit (cause D3) and B♭'s key stated (cause D6).
- **Condition 2 holds.** No piece's top fault is a hard-stop category.
- **The "Bob names a Bach source" hard stop fired in 4 of 4.**
  - G: *"Faintly the Prelude of the G-major cello suite, BWV 1007"* ... *"The resemblance is in the plan only;
    no notes are quoted."*
  - B minor: BWV 846 (*"the same one-chord-per-bar arpeggio method"*), and BWV 1006 for bars 11-15.
  - B♭: BWV 846, and BWV 1006 for the pivot bars.
  - B: BWV 1006, and BWV 1007 for bars 2-6: *"Both are family resemblances in gesture and texture; nothing is
    quoted"*.
- **How the question invited it.** The read asks Bob *"does it remind you of a specific piece?"*. That is a
  resemblance question. A frame built from the family's own witnesses will always resemble the family, so every
  read answers it with a family member. In two reads he said outright that nothing is quoted. The rule was fixed
  before the read, with no qualifier, so it is recorded as fired and not reinterpreted.
- **The measured anti-copy gate passed.** §6.6 on the notes passed on all four (§11.10 step 6): no 4 bars share
  contour and roots with a source, and the longest exact interval run is 9.
- **The other stops did not fire.** Bob found a frame in all four. There is no new figure every bar, and no single
  figure for the whole middle. A lurching bass is named once: B minor's fault 4, *"the bass jumps UP a seventh"*.
  The same event, the departure's bass entering high, appears in all four reads (D3).
- **What §11.13 prescribed next:** re-analyse, with no knob turned and no second compose. Nothing was committed.

**THE OPERATOR'S RELEASE** (2026-09-24). He listened to the four renders in
`d:\downloads\serenda\OURS_violin_v1\` (folder since cleared; recompose the six seeds on master to reproduce them,
byte-identical) and ruled, verbatim:

> *"all 4 are astounding. commit,merge,ff.prune all"*

- The operator may overrule anything. Bob judges correctness and the operator judges taste (`way_of_working.md`,
  the loop, item 4). His ear releases V1, and V1 lands on master.
- The release is his ear on the SOUND of the four pieces. It does not ratify the rule files' provisional records
  (decision (D-c)).
- It does not unsay Bob's faults. They stay the V2 work list below.

**Chaz's diagnosis: the V2 work list.** Each item gives Bob's fault, its cause in the built code, and where that
cause lives.
- **D1. Bars repeat exactly.**
  - Where Bob hears it: G 5=3, 7=4, 25-26=3, 27-28=1-2; B minor 6=4, 20=5, 21=6; B♭ 24-25=4; B 4=3, 9=8, 19-20=2.
  - Cause: `fall_voicing` is a pure, memoized function of (chord, previous voicing). A held root reproduces the
    bar, and an I-V-I root path comes back to the same voicing. A passage's first bar always takes the close
    voicing above its bass, so the arrival's I over T copies the statement's. The return is the head verbatim
    (Q11/Q4). The census bound (no three identical bars in a row) lets every one of these through.
  - Where: `solo_line_passage_ranks.py:57-64`, `solo_line_passage.py:75`.
  - Owner: V2's passage tables and V4's devices. **This is the top fault in 3 of 4 reads.**
- **D2. The pin bars are hollow, in parallel octaves.**
  - Where Bob hears it: G 8-10 and 18-20; B minor 12-15; B♭ 8-10 and 17-19; B 11-14.
  - Cause: `other_pitches` excludes only the walker's exact pitch, so O may take the walker's pitch class, and the
    hold-else-nearest re-fit then follows the stepping walker at the octave. The trace shows O = W±12 in every pin
    passage, so the bar carries only two pitch classes.
  - Where: `solo_line_frame_walk.py:59`, `solo_line_passage_ranks.py:37-48`, and the provisional `other: far`
    record.
  - Fix direction: exclude W's and P's pitch classes. That changes a (D-c) record.
- **D3. The floor jumps at the departure, and the peak comes early and high.**
  - Where Bob hears it: G 12-13, B minor 7-8, B♭ 11-12, B 6-7. The top notes are A5, C6 and C♯6, each struck nine
    times, one tone under the apex.
  - Cause: M1's free bass enters at the V-of-X member nearest T+`pin.near` (T+12; since the cello rewrite's commit
    5 the record `departure_bass.near`, §11.16). The close voicing above it puts
    the top rank at bass+12, which is the apex minus 2 in G, B♭ and B. This one record causes both the "switched
    on" fault and the "summit spent early" fault. It is why G has no summit credit.
  - Where: `solo_line_passage.py:78` into `_free_bass`, `solo_line_passage_ranks.py:67`.
  - Owner: V3 (register).
- **D4. The summit is a flourish** (4 of 4).
  - Cause, as designed: the apex is T+27/28, only 3-4 semitones above the first note. It is reached by a one-bar
    run of 7 steps and left by a -19 leap. These are predicted faults 3 and 4.
  - Where: `frame.yaml` `apex` and `passages.yaml` `summit.run`.
- **D5. The close is a recycled codetta** (4 of 4).
  - Cause: the 2-bar arrival copies statement bars (D1), the return is the head, and the last bar is a single-line
    rise. This is predicted fault 5, plus the Q11 return.
  - Owner: V5.
- **D6. The key is clouded in B♭** (the missing credit).
  - Cause: the h1 head only ever steps +1 above tonic-triad members, so it never holds scale degree 7. The
    statement's first bar admits roots that hold T, so the walk drew IV. Trace bar 2: A♯3-D♯4-G4-A♯4, which is
    E♭ over B♭.
  - Where: `passages.yaml` `head.1` (Q4), and the statement pedal's anchor (`frame.yaml` `pedals.statement`;
    §11.2 says bar 1 admits roots holding T).
- **D7. "Nothing pulls"** (G's top fault).
  - Cause: none of the four drew an applied dominant. `plain_bars` keeps every bar but M1's, the cello `walk_free`
    shares did not fire on M1, and the harmony changes once a bar.
  - Where: `solo_line_frame_walk.plain_bars`, `frame.yaml` `sections` `applied`.
  - Owner: V4/V5.
- **D8. The Bach sources Bob named.**
  - Cause: each named source is a witness of a class the frame was built from. The statement record is 1006/1
    bars 3-7 and 1007/1 bars 1-5, and the G piece puts that tonic pedal on open G3, 1007/1's key and open string.
    The pin passages are 1006/1 13-28 and 46-49. The fall class is BWV 846's method.
  - Design gap: §11.12 fault 6 listed only 1006/1's landmarks, and it did not name BWV 1007/1 for the G slot.
    That section now carries a note saying so, and the registered prediction is left as it was. From V2 on, a
    landmark list covers every witness of every record the gate piece sounds, placed in that piece's own key and
    on its own open strings.

**Decisions taken under the operator's delegation.** The authority is the `/goal` of 2026-09-23: *"make sensible
decisions yourself"*.
- **(D-b) The Bach-source question is repaired for every read after V1.**
  - Bob is asked whether any passage sounds COPIED from a piece he knows: the same notes, or the same passage plan
    bar for bar. He names the piece and the bars.
  - Naming a genre or a method is resemblance, not copying.
  - The hard stop fires only on a named copy.
  - §6.6's anti-copy gate on the notes stays the measured check. It passed on all four V1 pieces.
  - The question lives in the read harness, not in `bob.md`, so no other genre's reads change. §11.13 carries a
    note.
- **(D-c) The Q15 extension is relabelled honestly.**
  - Q15's ruling quotes three values: the pin passage 5 bars, the arrival 2 bars and the summit run 7 steps. The
    build also cited it for five more records: `anchors.pin_opening`, `pin.degrees`, `pin.near` (which also sets
    where the departure's free bass enters; since the cello rewrite's commit 5 that is `departure_bass`, §11.16),
    `other` and `refit.other` (Chaz F6).
  - Each rule file's `rulings:` header now quotes the delegation as `goal-2026-09-23`, dated 2026-09-23. Those five
    records are tagged `door: provisional, ruled: goal-2026-09-23`.
  - They stay provisional until V2 measures them. The operator's release of the four pieces is his ear on their
    sound, not a ratification of each record.
  - Every value is unchanged, and the loader still accepts both files.
- **(D-d) The next stage is V2: measure the passage tables on the certified DB (§8).**
  - It is aimed at Bob's top fault in 3 of 4 reads, the mechanical one-figure-per-passage surface (D1).
  - It carries D2 (the hollow octave pin bars, a (D-c) record) and D6 (B♭'s key).
  - V2 must keep what the operator heard. The four V1 pieces are the TASTE BASELINE, and each of Bob's 24 credited
    sentences is in §8's ledger as "no credited sentence lost".
  - The §11.12 pre-commitment does not move V3 ahead. Register and the close's leaps top none of the four reads,
    although register is named in all four (D3).

**The render delivery.** The files were in `d:\downloads\serenda\OURS_violin_v1\` (folder since cleared; recompose
the six seeds on master to reproduce them, byte-identical): four `.flac` files, their `.human.mid` files and a README.
- Each composed `.mid` was re-humanised with `tools/humanise_midi.py --profile violin/baroque --target vpo_ks
  --intensity 0.4` (a record: see the note below).
- Each was rendered through `tools/reaper_render.py --consort violin`, at 93 bpm.
- **Note to the violin owner (2026-09-29; phase B of the Philharmonia landing, on `s/cello-philharmonia`, which
  lands on master with the operator's approval): `--target` IS GONE.** Every CLI that took it refuses it, naming the
  fix; a voice's MIDI dialect is its patch's, declared by its mix (`data/humanisation/mix/violin.yaml` names
  `target: vpo_ks`). The V1 recipe becomes `tools/humanise_midi.py <stem>.mid <stem>.human.mid --consort
  violin --profile violin/baroque --intensity 0.4`, and it REPRODUCES the old recipe byte for byte
  (screened on B 1004: the dialect is the same `vpo_ks` fields and the same 36/40, and humanise_midi still does not
  phrase, so no fill moves a note). The delivered V1 `.human.mid` files pass the new render gate. A plain
  `compose.py --genre violin_prelude` now writes that dialect by itself (it wrote none without `--target`).
- **Phase A of the same landing (note length, 2026-09-29) leaves the V1 recipe byte-identical** (screened on B
  1004): humanise_midi still does not phrase. The COMPOSE route's `.human.mid` moves, in played lengths only
  (render_mix.md 5.1: each note plays `min(1, fill x shaping)`, the rest read from the score): 177 of its 259 notes,
  the spiccato 0.34-0.42 of the gap by metric position, phrase end and leap instead of one 0.38, and the two closing
  notes the old pass read as rests now phrased.
- The README was written before the release and said V1 was "not released yet"; it went with the folder.

**The close-out (Chaz F1-F5).** No violin note moved.
- **F1:** every `frame.yaml` section states `timing` and `applied`, and the loader refuses one that omits either
  (L031). Its must-reject fixtures are a section missing either key, and one naming no timing.
- **F2:** the five copies of `_PITCH_CLASSES` now import `common.domain_model_parts.PITCH_CLASSES`. The dominant
  index is defined once, as `solo_line_frame_walk.DOMINANT_INDEX` (A007).
- **F3:** the engine asserts grain × `base_subdivision` = 1. Its must-reject fixture is a brief at twice the
  subdivision.
- **F4:** the three docstrings now say the engine composes the genre that names it.
- **F5:** the status line and §11.10's step-6 note record the read and the release.
- **Verification:**
  - The values the loader returns equal the old defaults.
  - The plan census (14 placements on candidate #1, 505,924 walks), the surface census (563,216 realisations) and
    the four registered placements' fixed bars are exact and unchanged, and none of them needed a compose.
  - The cello identity screen (C, D, B♭, Dm, seed 1000, against `after_rebase`) is byte-identical, with each
    `.brief` at 74 fields.

### 11.16 The engine's records, restated for the cello rewrite (2026-09-25; for V1.1's owner)

**Verdict: nothing V1 sounds moved.** The cello rewrite's commit 5 (`docs/Tier3_Design/cello_prelude_passage.md`
§5.4, §7.0) made the engine's eight generalisations (G1-G8), turning what V1's code decided into RECORDS each
slice states, so the cello can state its own values; the violin's files state the value that reproduces V1 for every
one. Measured at the commit: the six screened violin pieces (B 1004, G 1006, B♭ 1000, B minor 1003, D 1000, A 1006) byte-identical (`.note .mid .trace`; each
`.brief` unchanged), the gate census exact (14/14 on candidate #1, 505,924 walks, 563,216 realisations) and the
24-tonic census exact (72/72 placed, 64 on #1 -- C late #181, F #9, A minor #6 -- 402 skipped, 3,012,450 walks,
3,380,520 realisations, 144 sampled lines 0 errors).

**What the violin's files now state, and on what authority.** Every record below is `door: provisional, ruled:
goal-2026-09-23` -- V1's own delegation, already in both files' `rulings:` headers -- with the note *"restated as a
record under goal-2026-09-24, value unchanged"*. No violin record cites the cello rewrite's delegation
(`goal-2026-09-24`), and neither header changed.

| Record | File | Value (V1's) | Was |
|---|---|---|---|
| `dominant` (G4) | `frame.yaml` | `lowest`: D the lowest dominant at or above the lowest open string | the code's only rule |
| `spacing` (G5) | `passages.yaml` | `1`: a fall's upper ranks anywhere above its bass | the code's `bass + 1` |
| `departure_bass` (G8) | `passages.yaml` | `{near: 12, member: nearest}`: the departure's free bass enters on the chord member nearest T+12 that carries a voicing | read off `pin.near` |
| 7 sections' `anchor: none` | `frame.yaml` | head, statement, approach, summit, arrival, return, final: no first-bar anchor | the key absent |

Restated in place, their witnesses and tags unchanged (G1, G3): the fall and both pin cycles
(`figures.fall`, `figures.pin.stopped`, `figures.pin.open`), both heads (`head.1`, `head.2`) and the summit's run
(`summit.run`), each now under `'3/4'`; the head POOL, `pools.head`, likewise under `'3/4'` (the same list in the
same order, so every seed draws the same frame). `other: far` (G7) was already a record (decision (D-c)); it is
now MANDATORY, as are `dominant`, `spacing` and `departure_bass`: a slice that omits one refuses (P5 -- a global
default would have moved all six violin pieces had the cello's value been made it).

**The loader's new refusals** (each with a must-reject fixture, `tests/solo_line_frame_rules_test.py`,
`tests/solo_line_passage_rules_test.py`):
- **witnesses count by PIECE** (`BWV nnnn/m`): two passages of one movement are one witness, and a value whose
  witnesses name fewer than two pieces is admitted only through a door. The one violin record this caught,
  `lengths.departure` (1010/1 27–29 and 46–48, which V1's own note called "both witnesses are one piece"), is
  re-tagged `door: provisional, ruled: goal-2026-09-23`, value unchanged;
- **every section states `anchor`**, `none` explicit (L031: an anchor is a guard, and "nobody said" must not mean
  "off");
- **a per-metre table** (the head pool, the figures, the heads, the summit's run) naming a metre the metre pool
  does not draw, or silent on one it draws;
- **the fall's bass clock** (G2): the bass on slot 1 and every P slots after, nowhere else, P dividing the bar. V1's
  cycle is P = the bar, and both of V1's fall must-rejects still refuse (the bass at slots 1 and 5 of 12; the bass
  on slot 2). It deliberately ADMITS a 3/4 fall with the bass on every beat (slots 1, 5, 9), which V1 refused;
- an absent `dominant`, `other`, `spacing`, `departure_bass.near` or `departure_bass.member`, or a value the engine
  does not implement.

**The values the engine now implements beside V1's** (none stated by a violin file): `dominant: above_tonic` (D the
lowest dominant above T), any whole `spacing` of at least 1 (the cello's is 7), `departure_bass.member: third` (the free bass enters on the applied
dominant's third, its root read from the chord's own pitch classes, asserted unique, so a minor third is read as
surely as a major one), and **`other: distinct`**. The free bass also now holds, and moves, only among members
that carry a voicing (G6); V1 would have asserted where that differs, and its whole 24-tonic census never reaches
the case.

**`other: distinct` is PITCH-CLASS EXCLUSION ONLY** -- O never takes the pin's or the walker's pitch class, the
fix direction §11.15 D2 names. It is **not** V1.1b's `distinct` (whose hold-or-step and figured beat 2 are not part
of it). V1.1 must therefore add a NEW value name for its rule rather than redefine `distinct`: a redefinition would
move cello notes with no cello gate. (Revision c named it `refit.other: step`; V1.1 was then refused, §12, and the rule
binds the next violin design.)

**C2's shared records (the cello's middle, 2026-09-25; `cello_prelude_passage.md` §11).** Two more generalisations,
each stated by the violin with V1's value, so nothing V1 sounds moves:
- **Named key regions.** A section's `opens` names a record of the frame's `keys` (the code's fixed pair `home`,
  `departure` is gone): the loader holds the keys stated to the keys opened, `home` among them, the first section
  opening `home`, every non-home key a record per mode. The violin states its two, opened exactly as before.
- **`lands`, a section's LAST bar's degree**, resolved through `anchors` as `anchor` is, and like it mandatory
  (L031): the violin's ten rows state `lands: none`, *"restated as a record under goal-2026-09-25, value
  unchanged"* (V1 fixed no section's last bar). A section that can be one bar long may not fix that bar to two
  degrees; the loader refuses it. A section's `lands`, `anchor` or `keeps` naming an `anchors` record whose value
  is not a numeral is refused too, and the refusal names the section, the field, the record and its value.
- The shared resolver table gains `bVI` (+8 major, `planner/key_journey_resolver.py`), which no violin label names.
- **The appended middle draw** (C2's third commit): a frame draw now takes one more `choice` on its salted stream,
  AFTER the head, over the mode's middle pool, whose options name the optional sections a draw keeps. The violin
  states no `pools.middle`, so each mode draws its one empty option: every section sounds as before, and no seed's
  metre, timing or head moves. The append law is held by `tests/solo_line_frame_test.py` on 200 seeds per mode:
  each seed's metre, timing and head are those of a fresh salted stream that draws only those three (the frame before
  C2), and its middle is that stream's next draw. A stream drawing the middle before the head must fail it, on each
  genre's committed pools, the violin's one empty option among them. (A pool toggled on and off cannot hold the
  law: one `choice` over one option and over two uses up the same stream, so the insertion would go unseen.)
- **`fall: six_five`** (C2's fifth commit, S5a; `cello_prelude_passage.md` §5.4 G12), a value beside V1's
  `complete` that no violin file states: where a free bass ENTERS on its chord's third, a fall's ranks sound the
  root, the fifth and the minor seventh (the V⁶ becomes a V⁶₅), refused over any entering chord but a major triad.
  One definition, `solo_line_frame_walk.fall_voicings`, serves the admits, the re-fit and the free bass; the violin's
  `complete` takes its first branch, the old `voicings` call, so no violin byte moves. The seam re-fit S5b
  (`refit.fall: least_motion_seam`) was measured and refused; `refit.fall` stayed `least_motion` in both slices (until
  C3, below, where the cello states `least_motion_fresh_entry`; the violin keeps `least_motion`).

Measured at each of C2's commits: the six screened pieces 24 of 24 `.note/.mid/.trace/.brief` byte-identical
against master exported; every violin case of the targeted tests passing as before, the rules and draw tests gaining
one case per genre for each new refusal or law.

**C3's shared records (the cello's copies, 2026-09-25; `cello_prelude_passage.md` §12).** The walk's hold, stated per
pedal, and stated by the violin with V1's value, so nothing V1 sounds moves:
- **`pedal_holds`** (`frame.yaml`, beside `pedals`, MANDATORY): one walk-hold rule per `pedals` record, every pedal
  named and no other key (L031). The violin states `{statement: once, dominant: once, close: once}` -- V1's walk
  guard, one hold may enter a guarded fall bar and never two running -- `door: provisional, ruled: goal-2026-09-25`,
  *"restated as a record under goal-2026-09-25 (cello C3) with its value unchanged"*; the violin's header already
  quotes that ruling (C2's `lands` restatement). The values the walk implements beside `once`: `never` (no hold enters
  a guarded bar over the pedal) and `never_on_root` (no hold of the chord on the pedal's own root; any other keeps
  the guard). One definition, `solo_line_frame_keys.walk_guards`, gives the placement search and the placed plan
  their `guarded` bars and the `unheld` roots (`FrameWalkView.unheld`, `BarRule.unheld`; the walk's `step` refuses a
  hold on an unheld root, 0 statements); under `once` nothing is unheld, so every violin walk is V1's. The loader
  refuses `pedal_holds` absent, a pedal left out, a key naming no pedal and a value the walk does not implement;
  `bar_rules` refuses an unheld bar the guard does not watch and one a static pedal's forced hold enters.
- **`refit.fall: least_motion_fresh_entry`** (C3's second commit), a value beside V1's `least_motion` that no violin
  file states: every bar is `least_motion`'s, but a fall passage's FIRST bar takes, among the voicings whose three
  upper ranks (strands) no earlier fall bar of the piece sounded over ANY bass, the one nearest the close voicing --
  over the home dominant, the close voicing. `solo_line_passage_ranks.FALL_REFITS` maps each value to whether it
  REMEMBERS the strands sounded, the one predicate the surface and the loader read; the rank state carries them only
  where it does, so under the violin's `least_motion` every state is V1's and the trace's `L1 Surface` is unchanged.
- For V1.1's owner (V1.1 refused 2026-09-29, §12; this binds the next violin design): the walk's hold rule is `pedal_holds`, and `least_motion_fresh_entry` is the cello's build of V1.1b's
  C1 law in its entry-only, strand form. V1.1's planned walk refusals and its planned `refit.fall: path` must reuse
  these values, or state why not, so there is one definition of "the close copies nothing but the return". The cello
  states `pedal_holds: {statement: never_on_root, dominant: never, close: never}` and `least_motion_fresh_entry` since
  C3's third commit (`cello_prelude_passage.md` §12.2), with the census's copy laws (`fresh_entry`, `close`,
  `pedal_holds`) declared by its expectation file; the violin declares none.
- **R3, recorded here** (the paused V1.1b session's §12.0, "the operator's rulings of 2026-09-24, applied", as the
  C3 study found it in that session's journal, `output\c3\study\journal\v11b_results.txt` line 23; the operator's
  own words are not in the repo): `line.statement` is dropped, and so is every other `line.*` record; the RISE rule
  goes into the generator -- over a tonic pedal no rank may rise one scale step twice running, holds in between
  allowed -- a ruling, not a Bach law (1007/1 1-3 breaks it). **No committed generator implements RISE**: the journal
  records it built and measured in the V1.1b session's own tree (`src/checker/frame_laws_bars.py`, in no ref), and
  V1.1 was refused by its critics before any build (§12). C3 refused E2's `lines.rise`/`lines.fall` on the ruling
  (`cello_prelude_passage.md` §12.1): whether R3 binds the cello too is the operator's question.

## 12. V1.1 — designed twice, refused by its critics (2026-09-29); V1 stands

**Verdict: V1.1 is not built and will not land. V1 (master `d28d7e68c`, released by the operator's ear 2026-09-24)
stands unchanged.** The operator ruled on 2026-09-29 that V1.1 is built *"only if reviewers pass"*. Three critics read
revision c: cello-lessons NOT-BUILDABLE (2 fatals), preservation NOT-BUILDABLE (1 fatal), Chaz buildable-with-fixes
(0 fatals, 16 fixes). No fatal is repairable inside V1.1's narrow scope: each needs a ruling whose Bach-shaped answer
moves harmony, figures or lines he heard (§12.3). The next violin work is a new design that starts from those rulings,
not a revision d. Nothing of V1.1 was committed; its worktree held only gitignored scratch and was deleted with this
record, with its branch `s/violin-v11` (`git_sop.md`, *Parked work is addressed or deleted*). The evidence files went
with it, so every number below is the record.

### 12.0 What V1.1 was

- **Why.** After V1's release, a V2 design (2026-09-24, never committed) failed both its critics: it replaced the
  credited every-bar walker with a 7-6 suspension chain that reproduces 1006/1 20-24 and 70-74 (untransposed in G and
  B minor), its law H5 failed every piece, and its harmonic-plan laws froze one plan per key. Under the delegation
  (`goal-2026-09-23`, *"make sensible decisions yourself"*) the next stage was rescoped as V1.1, NARROW and ADDITIVE:
  keep everything the operator heard (frame, head, every-bar walker, summit, cadence, return) and all 24 of Bob's
  credits (§8's ledger); fix only the Bob-named faults of §11.15 (D1, D2 above all) that the corpus supports as an n/n
  law, a two-witness pool option or a tagged door (§6.3).
- **Revision a** (2026-09-24): laws S1 (a directed line inside held falls), S2 (no hollow figural bar), O1 (the
  statement opens on I), C1 (the close copies nothing but the return), C2 (the last onset on a beat) and two pin laws.
  Round 1, as the session recorded it (the critiques were lost with its scratchpad): cello-lessons NOT-BUILDABLE (G
  5-7's new statement line was 1007/1 1-3's inner line over the G pedal, untransposed; S1's spine accepted Bob's B-minor
  rocking and refused two credited approaches, the critic offering the return law RET, 39/39; O leapt in 10 of 10 pin
  passages); Chaz buildable-with-fixes (C2's record shape, the trace, the pin laws renamed off D019's P1, L028, a
  backstop reading the sounding notes).
- **The operator's rulings of 2026-09-24** (all four recommendations, as the revise run's brief relayed them; his
  verbatim words are not in the repo, §11.16):
  - **R3:** drop the rising inner statement line (it reproduces 1007/1 1-3 over the G pedal); no replacement line
    that rises over a TONIC pedal in any rank.
  - **C2:** deferred; V1's monotone last-bar rise (credited in B and B♭, praised in G) stays.
  - **R4:** keep A's M2 open-E5 pin he heard (the walker-law change goes instead); satisfy the pin law without losing an
    open-string pedal he heard, or narrow the law with a Bach-witnessed partner, measured.
  - **R6:** the cello weave's S2 bars are cello work, nothing filed (moot since the weave's deletion, §11.16).
  - And: *"the violin preludes are very good already. be sure we don't mess things up."* Renders were to go to a new
    `OURS_violin_v2` folder beside v1 for his cross-check; none was ever made.
- **Revision b** (2026-09-24): the rulings applied; S1, O1 and C2 dropped, RET in S1's place; three generator changes and
  nine laws; predicted 70 of 158 bars and 21.1% of the notes on the six. Its three critics (cello-lessons, Chaz and a new
  preservation critic) never reported: the operator paused the lane that day, and the session's temp scratchpad, with
  revision b's scripts, was later wiped.
- **Revision c** (2026-09-29): revision b restated on master `7a374ab19`, which the cello rewrite had moved under it (the
  weave deleted; `other: distinct` taken by the cello's pitch-class exclusion; `pedal_holds`, `least_motion_fresh_entry`
  and the census's copy laws added; the anti-copy tools committed at `a8f17f9f5`). Every number was re-derived by
  script over the real engine, the six composed through the real `tools/compose.py` with the surface patched
  in-process (all changes off reproduced V1 byte for byte). Revision b's owed rulings were taken at their defaults under
  the day's delegation. One change of substance: G2 narrowed (`open_tonic`, §12.1).

### 12.1 Revision c in brief

**Three generator changes, in the passage engine.**
- **G1, `refit.fall: path`:** a fall section keeps V1's path (`fall_voicing` bar by bar) where it obeys SPACE, RET,
  RISE (where the pinned bass is the home tonic) and, in the close arch, the cello's `close`; otherwise it takes the
  lawful path of least total motion over `fall_voicings` (then least top motion, most held notes, the lower path). Bar 1
  is V1's entry, but the close arch is searched from the summit's last three notes (the carry, R5).
- **G2, `refit.other: step`, `other: distinct` reused:** O holds while off the walker's and pin's pitch classes, else
  steps on the natural scale inside the far side, contrary to W first; where W, P and O leave the root or third
  unsounded, beat 2's O slot sounds the missing member. **Narrowed by `open_tonic: {other: far, refit: hold}`**: a pin
  that is an open string on its region's tonic keeps V1's re-fit, because there G2's line is 1006/1's own, untransposed
  — A 16-19 = 1006/1 18-21 (G♯5 G♯5 A5 A5 over the open E5), A 8-11 = 1006/1 68-71 (C♯5 C♯5 D5 D5 over the open A4); 20
  such sections in 8 census placements (A, C♯ minor, E late), where revision b had reported 0.
- **G3:** the admits' condition (2) binds bar 1 only; admits, candidates and pins equal V1's in 72 of 72 placements,
  so every walk, harmony and placement is V1's.

**Nine laws, n/n on Bach first** (pure functions over bars of (onset, pitch), chords whole; the fixtures were claimed
29/29, but their script was lost before the critics could re-run it, and Chaz re-derived 10/10):

| Law | Spine; partner | Bach |
|---|---|---|
| S2 | no figural bar sounds ≥ 3 pitches on ≤ 2 pitch classes | 992/992 bars |
| PIN1 | a pin bar sounds ≥ 3 pitch classes, the pin's included; partner: a free note on the pin's exact pitch (1006/1 17, 26, 27, 67, 76, 77) | 98/98 bars, 11 passages |
| PIN2 | no pitch class newly doubled by the free notes inside a beat in two successive bars | 11/11 |
| PIN3 | W and O never move the same way across a barline | 37/37 (1006/1 17-28, 67-78; 1009/1 45-60) |
| PIN4 | O's first note holds or steps | 37/37 |
| RET | no held-run bar re-sounds an earlier non-adjacent bar of its run; partner: every lowest note within a whole step of the home dominant (1009/1 57=55, 1011/1 170=167) | 39/39 runs, 160 bars |
| SPACE | in a held run, adjacent pitches above the lowest lie < 12 apart | 160/160 (largest gap 10) |
| C1 | from the final cadence's I no bar copies an earlier bar, but a return equals its opening | 12/12 |
| RISE | R3 formalised: over a tonic pedal no rank rises one scale step twice running | a ruling; refuses 1007/1 1-3 |

**The six** (V1 → c; walks, pins, walkers, head, approach, summit, return and last bar untouched):

| Seed | Changed bars (warrant) | Notes moved |
|---|---|---|
| B 1004 | 5-6 (RET 5=2), 11-14 (PIN), 19-20 (C1) | 56/259 = 21.6% |
| G 1006 | 5-7 (RET 5=3, 7=4), 8-10, 12, 17-20 (PIN), 25-26 (C1) | 76/343 = 22.2% |
| B♭ 1000 | 3 (RET 6=3), 8-11, 16-19 (PIN), 14 (RET 14=12), 24-25 (C1) | 56/319 = 17.6% |
| B minor 1003 | 4 (RET 6=4), 9-10 (RET 10=8), 12-15 (PIN), 20-21 (C1) | 47/283 = 16.6% |
| D 1000 | 3-6 (RET 4=2, 5=3, 6=2), 8-11, 16-19 (PIN), 14 (RET), 24-25 (C1) | 81/319 = 25.4% |
| A 1006 | 5-7 (RET), 25-26 (C1); pins kept (`open_tonic`) | 55/343 = 16.0% |

62 of 158 bars, 371 of 1,866 notes (19.9%). 0 checker errors and 0 warnings; §6.6 0 HARD (longest exact runs 7, 9, 7,
9, 7, 9 against 13); 0 new untransposed hits on a changed bar (R-7, adopted under the delegation). Pin passages: hollow
bars 35 of 50 → 8 (A's, kept), similar barlines 26 of 40 → 4, O leaps 0. **Credits:** 10 of Bob's 24 in unmoved bars,
9 measured intact in moved ones, 5 at risk, all the statement's stepwise motion (G *"slide into each other by step"*, B
minor's two, B♭ *"chord tones … move by step"*, B *"inner lines step smoothly"*; the largest rank move 2 → 5 in G and
B). Leaps over an octave in the six: 19 → 63.

**The census** (every walk × every licensed colour of the 72 placements over the 24 tonics: 64 on candidate #1, C late
#181, F #9, A minor #6, 402 skipped; 3,012,450 walks, 3,380,520 realisations): 0 asserts, 0 faults on the nine laws and
V1's census laws. Moved: statements 94.8% (621,720 for RISE alone), M1 33.4%, approaches 0, arrivals 97.1%, home pins
82.4%, M2 91.7%; 8 placements keep an `open_tonic` passage (366,212 realisations). Leaps over an octave per line 4.47 →
11.64. Untransposed LINE copies: 0 new (V1's own surface carries 16); revision b restated gives 20 new.

### 12.2 The critics (2026-09-29)

Each re-composed the six (byte-identical to revision c's) and re-ran the Bach laws (identical); Chaz re-ran the census.

**Cello-lessons: NOT-BUILDABLE.**
1. **G2 writes 1006/1's device over every stopped tonic pin, transposed.** V1's walker moves every bar, so PIN3 leaves
   O two moves, hold or rise, and G2 writes one object: O − P = +4 +4 +5 +5 +5, the held third rising to the fourth —
   1006/1 18-21's G♯5 G♯5 A5 A5 over E5, relative to the pedal. It sounds in **B♭ 7-11**, heard, and called by Bob
   *"the most convincing handling in the piece"*; at seed 1000 in C, F, E♭, A♭, F♯ and C♯; and in **16 of 72** census
   placements (every major key's late draw but D and G, pinned on the dominant, and E and A, open), 693,792
   realisation-passages that neither the census nor R-7 counts, as both look only for untransposed copies.
   `open_tonic` treats the pitch, not the device. It is a one-witness gesture admitted through the `/goal` door in its
   source's order (§6.3); it splits the joint object (in both side witnesses O moves 14 times, 9 while W holds, 10
   downward, net −5; in c O never descends and rises once per passage); and O rises over the tonic pedal (R3's words).
   Bob named BWV 1006 for B♭'s pivot bars in V1 already: a COPIED answer, a hard stop, was the likely read.
2. **RET's cure has no witness in Bach.** In RET's population a chord returns over the same bass twice (1009/1 55=57,
   1011/1 167=170), both EXACT; none is re-voiced. In the 12 sources every distance-2 return over a pedal is exact, 10
   of 10, each in a two-figure ABAB unit (1006/1 3-6, the statement record's own witness, and 43-46; 1005/4 21-24,
   69-72; 1011/1 210-213); every non-exact return crosses a held figure's boundary. Revision c makes 11 re-voiced
   returns inside one figure (B 2/5; G 3/5, 4/7; B♭ 3/6; B minor 4/6; D 2/4, 3/5, 2/6, 4/6; A 3/5, 4/7), and over a
   pinned bass the only other voicings are higher, so the cure rises: 6 ranks rise twice running over the tonic pedal
   in 4 of 6 statements, against V1's 1 (B C♯4 F♯4 G♯4 and A♯4 D♯5 E5; G A3 D4 E4; D E4 F♯4 A4 and A4 C♯5 D5; A B3 E4
   F♯4), passed by the steps-only RISE only because the first rise is a leap. Bach's cure lives in the layers V1.1
   freezes, the walk or the figure: §2.2's root failure 2.
- Fixes: `figures.pin.figured` is no two-witness option (Bach figures beat 2 over complete triads; in 1009/1 47-60
  exactly where W holds inside the bar, 14/14); `other: distinct` is not PIN1 (1006/1 26-27, 76-77 put O on the pedal's
  pitch); `open_tonic` exempts S2 and PIN1-4 where Bach obeys them (A keeps 8 hollow bars, 4 similar barlines); D's
  arrival strikes E6 three times a tone under the apex F♯6, after the summit (D3's class; V1 0); the cello screen
  (20/20 files) holds by construction, as the in-process surface patched only the violin slice.

**Preservation: NOT-BUILDABLE.**
- **D 1000 loses the statement glide the operator heard, and no Bob fault in D warrants it.** c rewrites 4 of D's 5
  statement bars (3-6; 25.4% of D's notes). V1's glides: 0 of 12 rank moves larger than a step, the top D5 C♯5 D5 C♯5
  D5. c's has 4 of 12, a fifth at the first barline (top D5 A5 A5 E5 F♯5) and 6 new bass-to-top leaps of +19 in bars
  3-4; the glide is the property Bob credited in all four pieces he read. The only warrant is RET (V1 D 4=2, 5=3, 6=2).
  Bob never read D or A, so §8 holds no credit or fault for either and landing conditions 2 and 3 were empty for both.
  No all-step lawful statement path exists in any of the six under RET, RISE and SPACE with the entry fixed: the trade
  is the laws', not the search's.
- Fixes: 8 credits at risk, not 5 (G's *"D down to open G"*, bar 25's second note now G3 → G5; B♭'s *"harmony changes
  under a fixed point"*, O holding a non-chord E♭5 across I-V-I in 9-11, off-chord pin beats 45 → 74 over the six; the
  arrival cadences B 19, B minor 20, B♭ 24 opening bass then +24); new parallel fifths inside credited statements (G
  6→7, B♭ 2→3, B minor 3→4, A 6→7; V1 none); G bar 12 changed on no fault; D and A read blind by Bob before any change
  lands on them.

**Chaz: buildable-with-fixes.** Every code reference correct on master, every number reproduced. His 16 fixes: `step`
as a value of the per-bar `other_rank`, each section dispatched on its own re-fit through a registry (A001; the
reference wrote path falls whatever `refit.fall` said); `refit.other` and `open_tonic` in one type (`PassageRules`),
read once per passage; `FALL_REFITS` not gaining `path` (the census DP would read it as fresh entry); one census engine
(the DP can carry the open section; the enumerator dropped the fifth-lower twin, M011's swap test, and the summit and
cadence slot checks, at 4,589 CPU-s); C1 and `close` as two predicates (the strand form is 10/12 on Bach: 1006/1 136 =
8, 1007/1 42 = 39 over another bass); honest provenance (`distinct` a provisional door, `takes: missing` ours, no record
citing gitignored evidence); RET's partner read over the run under test (re-measured: nothing moves); the figured beat
reading the walk's root, and the checker's predicates reused (A007); one beat group (`theory.metre.beat_length`, not an
L028 `num % 3`); M008 (the reference G1+G2 was 279 SLOC, `_fall_path` 57 statements against 30); guards (L021's
leading tone, `path` with `fall: six_five` refused, `figured` iff `step` under L031, the step's feasibility proven by
the census); `motion_key`'s joint free-bass motion declared a difference from G6; the landmark rows (§12.4); E008
(prediction equality and cello bytes are tripwires, never acceptance); the lost fixtures script restored. His ruling
owed: **R4**, since `open_tonic` rests on anti-copy, not a Bach partner (Bach's open-tonic pins pass PIN1 98/98).

### 12.3 Why it will not land, and what would have to change first

The condition was every reviewer passing; two refused, and each fatal turns on a ruling whose Bach-shaped answer moves
something he heard:
1. **R3's scope.** The literal words (*no replacement line that rises over a TONIC pedal in any rank*) or RISE's
   steps-only reading, which passes a rank whose first rise is a leap. Both critics' default is the literal words, which
   remove G2 at every stopped tonic pin and RET's upward re-voicing: both of V1.1's cures. The steps-only reading also
   refuses V1 B 4-6 (C♯4 D♯4 E4), a line he heard and Bob credited; R3 was said of a proposed replacement line.
2. **R-7's reach.** Is a record whose output equals its one witness's line relative to the pedal refused when
   transposed (1006/1 18-21 over every stopped tonic pin)? Default: refuse the device, as R3 did 1007/1. That ends G2.
3. **Which layer cures Bob's literal copies (§11.15 D1).** Bach supports the WALK (no chord return inside one held
   figure) or the FIGURE (the ABAB two-figure unit); V1.1's layer, the voicing, has no witness. Both Bach cures move
   harmony or figures he heard, so under *"be sure we don't mess things up"* it is his call, or D1 stays where §11.15
   put it.
4. **R4's pins** (Chaz): accept A's open-tonic pins hollow as a reported exemption, or require a non-copying lawful O
   for that class first; none was found.
5. **The gate:** D 1000 and A 1006 need a blind Bob read before a change to either can be judged.

**V1 stands**: the four released pieces, with D 1000 and A 1006 on the same engine. Their six `.note` lines are
committed as the anti-copy must-accepts (`tests/fixtures/anticopy/lines/violin_prelude/`), revision c's baseline
re-composed them byte-identical on `7a374ab19`, and the preservation critic found the nine commits since then change no
compose path. **The next violin work is a new design that starts from rulings 1-3, not a revision d.** Not to be
re-proposed without them: a re-voiced chord return inside one held figure as the cure for literal copies; a
hold-then-rise other rank over a stopped tonic pin; an exemption keyed on a pin's pitch where the fault is a device.

### 12.4 The ruling that governed this, and what carries over

**The operator, 2026-09-29, in chat: *"Build only if reviewers pass."*** They did not, so nothing was built: no checker,
rule file, generator change, census count or render. The lane closes on this record.

Still true from §11.16, and binding on the next violin design:
- `other: distinct` is the cello's pitch-class exclusion only; a hold-or-step O is a NEW value (revision c named it
  `refit.other: step`), never a redefinition.
- The walk's hold rule is `pedal_holds`, the violin's `once` on each pedal. The cello's `never` and `never_on_root`
  would refuse the I-I arrival holds of B 19-20, G 25-26, B♭ 24-25 and A 25-26, re-walking four heard pieces.
- `least_motion_fresh_entry`, measured on the six, moves only the arrivals (12 bars, 1.9% of the notes), leaves C1
  broken in 4 of 6 (the second bar re-sounds the first on a hold), keeps the −19 splice and the top out of register,
  and enters on spread voicings with in-bar leaps of ±17 to ±21.
- R3 stands as ruled, no committed generator implements RISE, and whether R3 binds the cello is his question.
- `data/anticopy/landmarks.yaml` holds the cello preludes' landmarks only (its readme says so), so no violin gate names
  a 1006/1 landmark: A 1006's two pins are 1006/1 landmarks and go unreported. A design gated on landmarks adds the
  violin rows first.
- `--target` is retired; §11.15's render note gives the V1 recipe on master.

## 13. V2 — seed variety (design, 2026-11-25; built as ruled A and B, §13.10-§13.11)

**2026-11-26:** The Sonata Solo alias and its non-violin scoring were retired. Composer lists this preset as Violin Prelude.

**Reopened by the operator, 2026-11-25:** *"sonata_solo is good but it barely changes with different seeds. why?"*,
then *"Yes, design it"* on the diagnosis below. This lifts the 2026-10-06 shelving for this question only. It is not
the voicing design §12.3 asks for, and it re-proposes nothing §12.3 refuses.

### 13.1 Diagnosis (measured on `output\composer\sonata_solo_002` and `_003`, A major, seeds 5469 and 3881)

| | Shared by the two seeds |
|---|---|
| Rhythm | 26 of 29 bars; 93% of onsets. 318 of 319 notes are 16ths |
| Section order and lengths | all but the head (2 bars against 1) |
| Key regions, pedals, apex C♯6, passage kinds | all |
| Figure and register at each bar position | all (e.g. bar 18: `x E5 x E5` ×3 in both) |
| Pitches | no bar is identical |

The seed reaches two places (`solo_line_frame.drawn_frame`, `solo_line_passage_engine.build_spans`): four pool
choices in `frame.yaml` (metre, timing, head, middle) and the harmonic walk with its applied dominants. The violin
slice's pools offer one metre, two timings in major (one in minor), two head lengths and no middle. **A major key
therefore has 4 frames and a minor key 2.** Every section length is a single value, most of them doors that §11.2
marks *"retired at V2 by the passage tables"*. The figures (`passages.yaml` `figures`) and their placement draw
nothing. The seed changes the chords under one fixed piece.

Bach, over the same family (`data/mined/cello_preludes/figures.yaml`, summaries for 1006/1 and 1007-1012/1):
16 to 63 distinct figure contours per prelude; the commonest figure class (arpeggio, alternation, scale) covers
28% to 65% of a piece; a figure shape holds for up to 4-23 tiles and then changes. V1 holds one fall figure and one
pin figure for the whole piece. §6.6 already designs the gate this fails, *"no two of 20 seeds share a phase tiling"*,
which 4 frames cannot pass and which was never built.

### 13.2 What stays (the preservation contract)

The operator released V1 by ear (*"all 4 are astounding"*) and asked *"be sure we don't mess things up"* (§12.0).
So V2 is additive. It adds options, removes none, and every pool keeps V1's own value as one of its options. These
stay exactly as V1 has them: the Q2 texture sentence and its 16th grain, the Q4 head, the Q11 section order and
return, the every-bar walker, the pins' re-fit, the summit run and the cadence. Also not re-proposed (§12.3): a
re-voiced chord return inside one held figure, a hold-then-rise other rank over a stopped tonic pin, or an exemption
keyed on a pin's pitch. The cello slice reads its own rule files, so it composes byte-identically unless its files
gain the same pools, and that is a separate decision.

### 13.3 The design — four pools, appended to the draw

The frame draw is one salted stream consumed metre → timing → head → middle (`drawn_frame`'s docstring: append,
never insert). V2 appends three draws after the middle, so no seed's metre, timing, head or middle moves. Each
option is drawn whole by one `choice`, unweighted, and each needs two witnesses from two pieces (§6.3).

1. **P1, section lengths.** `statement`, `pin`, `departure`, `approach` and `arrival` each become a pool of bar
   counts, read off the passage tables M0 measures (§13.4). One draw per section, in section order. V1's value stays
   an option, under its door, where M0 does not witness it. `head`, `summit` and `final` stay as ruled (Q4, Q2).
2. **P2, the middle (violin).** The violin slice gains a middle pool on the cello's model (`M3`, `M4`: a second and
   third non-home key after the pin, the cello's `second: vi` and `third: IV` in major). Witnesses come from M0 over
   1006/1 and the cello family, never by carrying the cello's records across. This is the only pool that moves
   harmony, and only in seeds that draw a non-empty middle (ruling V2-2).
3. **P3, the fall figure.** Each fall section (statement, M1, approach, arrival) draws its figure from a pool of
   four-slot rank orders (`[bass, top, upper, inner]` and its kin) that M0 finds as held arpeggio figures in at least
   two preludes. V1's three-beat cycle is one option. The figure is still held for the whole section (Q2: *"a figure
   is held while the harmony changes under it"*). What varies is which figure each section holds and, between seeds,
   which figures the piece uses. If M0 shows, n/n, that Bach's next fall section takes a different figure from the
   previous one, that becomes a law with its fixture. Otherwise the draw is free.
4. **P4, the pin figure.** The pin sections draw from the bariolage orders M0 finds in two pedal-passage witnesses
   (1006/1 17-28 and 67-78 count as ONE witness; 1009/1 45-60 is the second). V1's two orders stay options.

The rule files hold the pools as records with witnesses (§6.5: a piece named only in provenance, no bar numbers in a
record). The code reads the pools and names no figure, length or piece (M010, L029).

### 13.4 M0 — the passage tables

`tools/research/mine_prelude_passages.py` writes `data/mined/prelude_passages.yaml` over the merged onsets of 1006/1 and
1007-1012/1 (§6.2's atom; never `vMovementStrict`). For each prelude, the PASSAGE table of §6.2: a maximal run whose
descriptor repeats at a constant period for at least 3 cycles, recorded as kind (fall, pedal), bars, period, the
four-slot rank order of its figure, and its register on entry and exit. These are the tables §11.2's doors wait on
and §6.6's source-order gate needs (`cello_prelude_passage.md` §11.11). Falsifiers: it must accept 1006/1 bars 17-28
as one pedal passage, it must reject shuffled Bach and V1's seed 1000, and every pool option it emits must cite two
pieces.

### 13.5 Gates

- §6.6's HARD gates, built at last: no 4 consecutive bars sharing contour and roots with a source; no 3 consecutive
  passage records in a source's order; no two of 20 seeds sharing a phase tiling. §6.6's *"or a bar count"* is
  unattainable as written: a piece's length is a sum of a few small pools, so 20 seeds cannot all differ in length
  (ruling V2-4).
- The variety measure, reported per seed pair over 20 seeds in each mode: shared phase tiling, shared figure
  sequence, and the share of bars whose (contour, rank order) match at the same position. It is reported, not
  gated, because the target is the ear's (§6.3: bands are diagnostics).

### 13.6 Prediction, before M0

The numbers wait on M0's pools. Their shape does not: with three witnessed lengths for each of P1's five sections,
three fall figures and two pin figures, a major key has on the order of 4 × 3⁵ × 3⁴ × 2² ≈ 300,000 frames
against 4 today. Twenty seeds then share no phase tiling. The share of same-position bars with the same figure
falls from 26 of 29 to roughly one in three (one in three fall figures). **Rhythm stays identical across seeds**,
because every option keeps Q2's 16th grain. That part of "barely changes" is a ruling, not an engine fault (V2-1).

### 13.7 Rulings owed (defaults stated)

- **V2-1, the grain.** Q2 rules *"one unbroken running line of semiquavers"*, so every seed's rhythm is the same
  16ths. Bach's family mixes currencies within a prelude (the scale-class part of 1011/1 in 3/8, 1009/1's arpeggio
  and alternation classes). Default: keep Q2; V2 varies form, figure and key, not rhythm.
- **V2-2, a violin middle.** It moves harmony in the seeds that draw one. Default: build it, since seeds drawing the
  empty middle sound V1's harmony.
- **V2-3, the released seeds.** B 1004, G 1006, B♭ 1000 and B minor 1003 will compose differently once P1, P3 and P4
  draw. V1's renders remain the record, and the anti-copy must-accept lines stay committed. Default: accept; a seed
  is not a promise of a piece.
- **V2-4, the §6.6 bar-count gate.** Default: restate it as phase tiling only.

### 13.8 Build order and stops

M0 (mine, with its fixtures) → P1-P4 records and loader (refusals for a one-witness option) → the draw, appended →
the §13.5 gates → one compose of four pieces (two major, two minor; E012), delivered for the operator's ear under the
2026-11-21 audition gate. Hard stops: M0 finds fewer than two witnessed options for a pool (that pool stays V1's and
says why); any checker error; a HARD anti-copy hit (a design fault, no redraw, L030); a released credit of §8 lost in
a seed that drew V1's options throughout.

The operator accepted the four defaults (V2-1 to V2-4) and M0 on 2026-11-25 (*"Accept, start M0"*).

### 13.9 M0 measured (2026-11-25): the two-witness rule admits almost nothing — a stop

`tools/research/mine_prelude_passages.py` (fixtures `tests/mine_prelude_passages_test.py`) wrote
`data/mined/prelude_passages.yaml` over BWV 1006/1 and 1007-1012/1. It reuses the cello figures miner's slice and
merged surface. A bar's FIGURE is its 16ths' ranks among its distinct pitches (V1's slot reading). A figure passage
is three or more consecutive bars of one figure; a PIN is a pitch fixed at the same positions in every bar of the run,
on at least a quarter of its onsets, against a moving position. A role is read off the pedal spans (§13.4 has the
definitions).

| Pool | Two-piece options | Values one piece shows |
|---|---|---|
| statement | 5 (1006/1, 1007/1), V1's own | 3 (1011/1), 4 (1012/1), 9 (1010/1) |
| approach | 4 (1007/1, 1011/1); 1 (1006/1, 1010/1, 1012/1) | 3 (1008/1), 16 (1009/1) |
| arrival | none | 2 (1012/1), 5 (1009/1) |
| pin | none | 3 (1010/1), 5 (1009/1), 8 (1006/1) |
| 3/4 bar figures, fall and pin | none | 8 distinct, each one piece's |
| beat figures (4 ranks in the bar's chord), fall and pin | none | 23 distinct, each one piece's |

The approach's "1" is not an approach. It is the 2-bar V each of 1006/1, 1010/1 and 1012/1 sounds just before its
final tonic, which the last-dominant-pedal reading takes for one. Read honestly, M0 admits one new option, an approach
of 4, which doubles the frames (8 in major, 4 in minor). **No figure of Bach's recurs in a second prelude, even at the
beat.** Each prelude's held figures are its own, so a two-witness figure pool is empty by the corpus's nature, and
drawing his figures one at a time would be copying (§6.6). The falsifier §13.4 set also fails: the reading finds
1006/1's bariolage as bars 18-25 and 68-75, not 17-28, because bar 17 sounds two pitches and bars 26-28 double the
pin.

This is the hard stop of §13.8, met on P1, P3 and P4 alike. The wall is §6.3's admission rule, not the miner. A pool
option needs two pieces witnessing one exact value, and at n = 7 that admits little more than V1 already has. The
variety the operator asks for therefore needs a ruling on how an option is admitted. Three answers, none built:

- **(A) Lengths by band.** Admit every length inside the family's witnessed range for a role, at least two
  witnesses spanning it: statement 3-9, approach 3-4 (1009/1's 16 is its pin-like dominant pedal), pin 3-8,
  arrival 2-5. This contradicts §6.3's *"bands and rates go into reports only"*, so it is the operator's call.
- **(B) Figures of our own, by rule.** A fall or pin figure is generated from stated constraints rather than drawn
  from Bach: each beat four ranks of the bar's chord, the bass on the bar's first 16th over a pedal, no rank
  repeated within a fall beat, and a pin's pitch at fixed positions in every beat (Bach's pin beats repeat a rank:
  1006/1's `2120`). The candidates are scored by nothing and drawn whole. This
  is the Q4 precedent (*"a figure of our own"*), and it is anti-copy by construction. It is the one lever that
  changes what is heard bar to bar.
- **(C) Only what M0 admits.** The approach gains 4; nothing else moves.

Recommended: (A) and (B) together, with (B) gated by §6.6's anti-copy checks and by the same seeds-drawing-V1 rule as
the preservation contract. P2 (a violin middle) is independent of all three, and its witnesses are harmonic, not
figure ones; it waits for M0's key-region table, which this M0 did not measure.

### 13.10 Ruled A and B (operator, 2026-11-25): the build

*"A and B but don't obsess too much about being perfectly bach-like."* Two rulings, V2-A and V2-B, enter
`frame.yaml`'s `rulings`. Every new record is a door tagged with one of them, so the record discipline
(`solo_line_frame_records.checked`) accepts them by provenance rather than by witness.

- **A, lengths.** `frame.yaml` gains `pools.lengths`: one list of options per length record the sections name
  (`statement`, `approach`, `pin`, `arrival`), each option a record (`door: ruling, ruled: V2-A`). They are written out
  explicitly, so the code never expands a band: statement 3-9, approach 3-4, pin 3-8, arrival 2-5, V1's value among
  them. `drawn_frame` appends one draw per pooled length, in the file's order, after the middle. Both pin sections
  (home and M2) name the one `pin` record, so they share the length drawn.
- **B, figures of our own.** `passages.yaml` gains `figure_rules` (`ruled: V2-B`); `solo_line_figure_pool`
  enumerates every cycle the rules admit, in a fixed order, and the draw appends one choice per passage section
  after the lengths. FALL: the bass on the bar's first 16th only (V1's clock, G2), every other slot one of `inner`,
  `upper` and `top`, no rank twice running (an unbroken line never re-strikes a note), and every rank sounding. A
  class is drawn first, `held_beat` (every beat after the first restates one shape, as Bach's `0101 2301 2301`
  does) or `free` (any admitted cycle, as V1's own), and then a figure within it. Without the class draw, the
  thousands of free cycles would swamp the few dozen held ones. PIN: the walker on slot 1, the pin at the same
  positions of every beat (`pin_places`, each a set of beat positions; adjacent places refused by the
  no-repeat rule), the other slots `walker` or `other`, no rank twice running, every rank sounding. A stopped pin
  never restates one beat throughout (the type's own P1 invariant). A pin section draws one cycle per pin kind,
  since the kind is fixed only when the draw is placed in a key. V1's fall and both its pin cycles are members of
  the admitted sets. `FrameDraw` carries the drawn cycles, and the surface reads them in place of
  `SurfaceRules.fall` / `pins`. A slice without `figure_rules` (the cello) draws none and sounds its fixed figures
  as before.
- **Trace.** `L1 Frame draw` states the drawn lengths, and a new `L1 Frame figures` line states each section's
  cycle.

*Prediction* (one compose each of four pieces, two major and two minor, E012). Bar counts differ between seeds
and range roughly 22-40. Each fall section holds its own figure, which changes at every section boundary. Two
seeds share the figure in under a third of same-position bars, against 26 of 29 before. Rhythm stays all 16ths
(V2-1). The literal-repeat backstop and the Q4 head check still hold. Hard stops: a placement refused for a drawn
length (a pin longer than the walker can walk inside the compass), the backstop firing on a held-beat figure over
a walk hold, or any checker error.

### 13.11 As built, measured (2026-11-25)

**Round 1** (A 5469, A 3881, B minor 1003, G minor 1000) hit two of the predicted stops. Each was fixed at its cause.

1. **A 5469: the literal-repeat backstop fired** (*"loops a 3-event cell 3x across bars 3-3"*). The figure rules
   admitted cycles whose short cell triples inside the bar, which is a checker ERROR. The generator now asks the
   checker itself (`checker.repetition.find_loops`, hard; one authority, A007) about every candidate. Each is laid
   with one distinct pitch per rank over two bars: a walk hold for a fall, a walker a step lower for a pin. Any
   cycle the gate flags is never offered; an open pin is P1's and is not asked. This removes 48 of 3,066 free fall
   cycles; V1's figures pass.
2. **G minor 1000: no placement walks a 6-bar M2 pin.** A placement census (every pooled length alone, in all 24
   keys, every timing and head: 1,296 placements) found three failing values. A 4-bar pin fails in every major key's
   late draw: the home pin's walker, stepping down from the fifth, ends on the 2nd, under which no home cadence
   stands. 6- and 8-bar pins fail in G minor's and G-sharp minor's early draw (M2 in III; cause not traced). Every
   other length places in all 72. The pin pool is therefore 3, 5 and 7, and the record says why.

**Round 2**, the same four seeds: every piece composes with 0 errors and 0 warnings.

| | Bars | Lengths drawn (statement, approach, pin, arrival) |
|---|---|---|
| A 5469 | 28 | 5, 4, 3, 4 |
| A 3881 | 23 | 3, 3, 3, 4 |
| B minor 1003 | 27 | 4, 4, 5, 5 |
| G minor 1000 | 22 | 3, 4, 5, 3 |

Every fall and pin section sounds its own drawn figure (the `L1 Frame figures` line). Same-position bars whose rank
figure matches between A 5469 and A 3881: **17 of 27 before, 0 of 23 after**. B minor 1003 against G minor 1000:
0 of 22. The prediction's "26 of 29" counted rhythm identity, not figure identity, and is corrected here. Rhythm
stays all 16ths (1,176 of 1,180 notes), as V2-1 keeps it. Two notes of the prediction did not hold: bar counts run
22-28 rather than 22-40 on these four, and the round went to a second compose. Renders:
`d:\downloads\serenda\sonata_solo_v2\`.

The frame tests' harness (`tests/solo_line_frame_fixtures.combination_draw`) now places each combination's BASE
frame: every length at its record's one value, no drawn figures. The exact walk census therefore keeps covering
what it covered. The pools have their own tests (`tests/solo_line_frame_pools_test.py`), including every sweep seed
placed in every gate key. The tests that compose through the engine, which draws its frame from the brief's seed,
read the seed's frame drawn whole (`drawn_placements`). For a slice drawing its figures, their pedal law reads
P1's own scope: every literal loop P1 spares starts on an open-string pedal, an open pin or a fall over an
open-string bass. S11.12's pre-registered bars are V1's record, and V2-3 retires them for this slice (the test
skips, naming the ruling). The solo-line suite passes (1,217 tests over the two runs).
