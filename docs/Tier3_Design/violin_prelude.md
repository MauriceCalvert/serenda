# Solo violin prelude (BWV 1001–1006): what the cello taught, and the plan

**Status (2026-09-23): DESIGN ONLY — nothing built, rulings owed (§10).** Evidence: a ten-slice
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
  3/4, against the family's longest 3/4 prelude of 88). The rescued C piece opens without stating
  its key. What the ear held in the copied form, in Bob's words: *"a tonic pedal figure that returns,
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
| 6 | A C-only gate hid key-dependent faults twice | PROXY | Every confirming compose runs in four keys: E, G, B♭, B minor (open-string tonic high and low, none, minor) |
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
- **Identity:** 1006 → Partita No. 3, violin (`bach_catalogue.yaml:13920-13925` says `lute`). The
  sonata openers keep an empty genre (a tempo mark is not a form) and are selected by catalogue triple.
- **Segmentation:** the whole-sonata file (movement 963) excluded; "Menuet I and II" stays one
  movement (a split renumbers later triples and gains the prelude nothing); the staged #0474 cello
  re-splits go in.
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
(the committed files load first), so every id-stamped artefact is re-keyed by catalogue triple (§5.6).

**5.5 Certify invariant 19 — BUILT.** The folder and the manifest name the same files; the manifest's
`supersedes` equals the exclusions; each manifest movement has exactly one `tFile`, under the token,
at the manifest sha, holding one movement of the claimed work whose metre, key, notes, bars, actuator
count and instrument equal the manifest; no claimed work from another root; no fold leaves a repeat.
Must reject: a sha mismatch, a duplicate from E:, a bar count off by one, an unfolded repeat, an
unmanifested file, an exclusion nothing supersedes, a wrong metre, a second actuator, a defaulted
instrument.

**5.6 Re-mine: predict, then decompose (#0523).** List every mined artefact touching 1001–1012
(`prelude_journey.yaml:89` is read live at compose time); re-key staged artefacts by catalogue
triple; stop on any unpredicted move.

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
made. "The opening returns before the close" (1009 bar 87 = bar 1; 1006/1 bars 136–137 ≈ 1–2): n = 2,
admitted. "A block restated in another key" (1006/1 10–31 → 60–81): n = 1, WEAK. "Pedal passage"
(1006/1, 1005/4, 1007 31–37, 1009): n = 4, admitted.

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
- **Built new, selected by `surface: passage`:** the plan type; the passage surface (≤ 6 modules,
  ≤ 80 SLOC each); `ImpliedRank`; idiom checkers; the anti-copy gates; a one-body violin consort
  (none exists — `violin_solo` is a two-voice rig); `gm_program: 40`; caps of 2 held / 4 rolled.
  Before writing it, audit the held-figure mechanisms the ear already approved (keyboard A1b, duetto
  Device E).
- **Deleted in V1:** the S4d cell path and the unreachable synth modules, with their tests.
- **Never carried over:** model files, the metre-chosen surface, the weave's per-slot marginals, the
  per-window coin, `strands.yaml` bands, cello-mined numbers.

**7.5 Plan object, frame and succession.** The plan is drawn ONCE per (slice, seed, mode) and cached
(the cello derived it five times per compose). Its first field is the **FRAME** — statement (the key
stated over a tonic pedal figure) → departure → return of the opening figure → the approach (a
dominant or other pedal) → summit reached by a run → cadence — the thing Bob held in the copied form
and missed in the drawn one (§2.3). Inside the frame: the archetype gives phase kinds; each phase's
devices are drawn whole; a passage spans one device (a run lies inside one key region in 14 of 19
cello cases); passage kind and figure type are drawn together as one record; the figure changes only
at a joint, exit register sets the next entry, and a joint thins the motion without stopping it
(ruling 2026-09-19). The held figure is an explicit list of cycles, never a modulus on a slot index
(L028).

**7.6 Independence from the cello rescue.** The violin branches from **master**, not from
`s/cello-wire-rescue`: the rescue is awaiting the operator's audition after Bob refused it, and the
violin needs none of its surface — only the genre-agnostic pieces in §7.4, which master already has.
If the rescue lands, the two surfaces coexist until V6.

## 8. Build stages

**Common gate, in order:** prediction written → ONE confirming compose in E, G, B♭, B minor →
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
  cell path deleted. *Checker first:* the hard `literal_repeat` rule (ruled 2026-07-11) is predicted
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
