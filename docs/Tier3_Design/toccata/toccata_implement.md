# Implementing the fragment study in the build: the gap measured, the engine mapped, a staged plan (2026-10-08)

`../toccata.md` S6r points here. The prompt: `D:\projects\serenda-wt\_prompts\toccata_implement.md` (his *"write a
prompt to continue the toccata work, starting by analysing how we can implement what we've discovered"*). Branch
`s/toccata-implement`. **No engine code in this stage**: the only code is a `.note` reader for the study tools, with
tests. The plan (S4) waits for his word; the decisions are listed in S6.

**Verdict.** Measured with Bach's own rulers, our toccata's fugue (`fugue4`, 37-42 bars) is closest to Bach's in
its filler share (70-79% against 61-85%) and its subject's presence. It is farthest in five places:
1. **Its motor is slow.** It has 5.4-7.6 top-line strikes a bar, below Bach's minimum of 7.0 (up to 13.1). Bob named
   it already (S6o.2: *"busy, not fierce: an eighth-note motor"*).
2. **Its episodes are not sequences.** Bach's episode detector (GGL) labels 11-71% of his fugues' bars and 0-8% of
   ours. Our episode hands a half-bar cell to a new part every half bar, over held tones.
3. **Its exposition strikes chords.** Ours strike 1.7 chords a bar there, against Bach's 0.25. The three certified
   lines start every bar together and move on one grid. Bob also named the entries' "unprepared clusters"
   (`design_fortspinnung.md` S8.14.11).
4. **Its key order is the inventions'.** The plans go I V iii I and i v VII i, where Bach goes to the relative first
   (8/9) and the flat side after it (6/6).
5. **Its restatements are literal.** Ours repeat the subject identically (59%) or invert it. Bach keeps the rhythm
   and moves the pitches at the leaps (32% pitch-varied, over all windows that resemble an idea).

The engine has an approved cure for most of (2) built and dark: the walk (`design_fortspinnung.md` S8.13-S8.14). It
also has a data seam that lets the toccata's fugue differ from `fugue4` without touching it (`suites.yaml`
per-movement brief overrides). S4 stages the changes, smallest reach first. One stage, the episode that restates a
bar three or four times, cannot be built as first written; S4 states what it needs and S6 asks him.

---

## 1. The baseline, measured with Bach's rulers

**The set** (E012; S6q's seeds through `tools/toccata_fugue.py`, the woven fugue of S6o.3, `--no-render`):
`output\toccata\impl_base\`, four works:
- C/1000, fugue seed 1000;
- D/1004, fugue seed 1006;
- Dm/1002, fugue seed 1001;
- Gm/1005, fugue seed 1005.

All four compose with **0 checker errors** (89-110 warnings over each joined work). The fugues' subjects are library
rows `prize_C_1499_202`, `prize_C_1520_323`, `prize_Am_1548_215` and `prize_Am_1531_334` (frame `4-4_1bar_bar_3v`),
each reached after 1-8 weave substitutions.

**The adapter** is the one piece of code (`tools/note_movement.py`, `tools/note_plan.py`;
`tests/note_movement_test.py`, 15 checks, each refusal with its fixture). It reads a `.note` as a movement:
- sounding notes on ticks: ours sound for their written value, Bach's for the later of his gate and the inter-onset
  interval;
- a 4/4 grid from tick 0;
- the key areas by the corpus's own detector (`interpret_keyarea.key_areas`), anchored to the home key as
  `tKeyArea`'s are (`anchor_home`);
- the fugue's PLAN off its `.trace`: entries, episodes, cadences and journey. It reads the last plan stated, since a
  weave substitution re-plans.

Each study tool gains a `--note` branch (`toccata_fragments`, `toccata_ideas`, `toccata_variation`, `toccata_siatec`,
`toccata_filler`) or an `ours` report (`toccata_keys`, `toccata_chords`). Bach's path is unchanged:
- 911's coverage (84%/83%) reproduces;
- so do its S/C hits (21/10 and 8/4) and the variation pool (141/89/8/37);
- the key summary still reads 58 subject-carried changes of 106.

The filler's derivation control now pools Bach's fugues only, for his rows and ours alike.

**Our cuts.** Every subject is one bar on the downbeat: bar 1, top line, the first voice alone. The countersubject
(CS1) is the top line of bar 2, against the answer. One cut serves all four fugues: `S TOP 1.1 1.4.75`,
`C TOP 2.1 2.4.75`. The measurements are in `output\toccata\impl_base\measure\` (scratch; S1.1's commands regenerate
every figure).

| finding | metric | Bach (the nine toccata fugues) | ours (C, D, Dm, Gm) |
|---|---|---|---|
| | bars | 50-151 (4/4: 50, 65, 88, 88, 143) | 37, 42, 37, 39 |
| F | top-line strikes a 4/4 bar | 7.0-13.1 | 7.6, 7.3, 6.1, 5.4 |
| F | notes a bar, every part (parts) | about 19-27 (3, at most 4) | about 17-20 (4) |
| A | outer-line strikes inside a fragment recurring 3+ times, generic (top / bottom) | 77-91% / 72-92% | 77/57, 79/64, 52/51, 48/45% |
| A | the same, exact transposition | 54-78% | 61/48, 62/50, 25/29, 33/29% |
| A | bars carrying S or C exactly or as a variant (`toccata_ideas`) | 36-90% (911: 50%) | 49, 52, 30, 36% |
| A | C's exact hits in the outer lines | 911: 8 in 143 bars | 2, 1, 1, 2 |
| A | SIATEC primaries at a 5% cover floor (every voice) | 2-6 (911: 2) | 10, 5, 11, 8; the subject is #0 in all four (11-13 occurrences) |
| A | SIATEC: share of all notes the cover holds | 18-46% | 63, 45, 59, 53% |
| B | restatements: identical / pitch-varied / rhythm-varied / both (pooled windows) | 51 / 32 / 3 / 13% (275) | 59 / 17 / 0 / 24% (66) |
| B | where pitch-varied, steps kept / leaps changed | 81% / 65% | 85% / 36% (D's are 6 direction flips: inversion) |
| B | augmentation, diminution | 911: diminution x33; 910/2: augmentation | none |
| C | the plan's key journey | -- | I V iii I, I V iii I, i v III i, i v VII i |
| C | relative first off the T-D axis | 8/9 (detector) | plan 1/4 (Dm); detector 2/4 (D's vi, Dm's III) |
| C | flat side after the relative | 6/6 where both occur (detector) | plan 0/4; detector 1/4 (Dm: III then iv) |
| C | the return, as a share of the fugue (detector) | 59-95%, median 85% | 92, 93, 84, 72% |
| C | the return announced (home cadence, dominant pedal) | never: 9/9 | never: 4/4 |
| C | key changes carried by a subject entry in the new key | 58/106 | every PLANNED area opens on an entry (`development_tiler`) |
| E | struck chords (3+ attacks) in the exposition | 19 in 76 bars (0.25 a bar) | 36 in 21 bars (1.7 a bar) |
| E | struck chords a bar, whole fugue | 0.98-4.45, median 1.45 | 2.05, 2.24, 2.14, 1.97 |
| E | 4+ note chords outside cadences | in sequential episodes, 7/9 fugues | in episodes (26, 30, 22, 20), 4/4 |
| D | filler share of outer-line strikes | 61-85% | 70, 74, 79, 71% |
| D | filler labelled SEQUENCE (a 3-8 strike cell stated 3 times back to back) | 6-29% | 0, 2, 0, 0% |
| D | filler labelled HELD (a beat or longer) | 1-18% | 23, 17, 29, 40% |
| D | the GGL episode detector, bars labelled | 11-71% (inflated in 8/9 by subjects that are sequences) | 0, 1, 0, 8% |
| D | the filler's commonest value | 16th 6/9 (41-76%), 8th 2/9, triplet 1/9 | 16th 47%, 16th 41%, 8th 38%, 8th 42% (quarters and halves 18-38%) |
| D | filler's distance from a concurrent idea (median semitones; beyond two octaves) | 15-19; 9-28% | 21, 26, 24.5, 14; 29, 57, 50, 18% |
| D | filler matching the ideas' cells beyond the rotated control | 4/9 | 4/4 (own 24-45% against rotated 2-22%) |
| D | episode lengths | gaps of a bar or more: 36-74% of bars, the longest 3-32 bars | mostly 3 bars (2 lapped); 1-2 episodes a fugue reach 4+ |
| -- | the toccata half (our S6q body, outer-line coverage, generic) | free + Adagio 28-69% | 76-87% |

**Where the rulers differ, said once:**
- Per-bar figures pool Bach's 3/4 and 12/16 fugues with his 4/4 ones; a per-quarter rate would be cleaner.
- Ours are 37-42 bars, so a fragment has fewer chances to recur three times. Part of A's bottom-line gap is length.
- The SIATEC floor is a share of the piece's own notes, so our small pieces admit smaller patterns. The primary COUNT
  is not like for like; the subject's rank and the cover's makeup are.
- The plan's cadences (ours) are not `tCadence`'s detector (Bach's), so no cadence share is compared.
- The exposition chord rate is per bar, and Bach's longer subjects enter one voice at a time over about 8 bars. A
  rate over the bars where three or more parts sound is the fairer target, and E0 measures it.
- Our `--note` reads include the fugue's 2-bar close, where Bach's are cut at `last_bar` when a close follows.

### 1.1 The commands (all with the worktree's `.venv\Scripts\python.exe`)

```
tools\toccata_fugue.py --home-key Dm --seed 1002 --fugue-seed 1001 --fugue-consort harpsichord4_woven --out output\toccata\impl_base --no-render
tools\toccata_fragments.py --note <fugue.note> [--match semitone]
tools\toccata_ideas.py --note <fugue.note> --idea S TOP 1.1 1.4.75 --idea C TOP 2.1 2.4.75
tools\toccata_variation.py --note <fugue.note> --idea S TOP 1.1 1.4.75 --idea C TOP 2.1 2.4.75
tools\toccata_siatec.py --note <fugue.note> --key "D minor"
tools\toccata_keys.py ours --note <fugue.note> --trace <fugue.trace> --home "D minor" --subject TOP 1.1 1.4.75
tools\toccata_chords.py ours --note <a.note> <b.note> ... --trace <a.trace> <b.trace> ...
tools\toccata_filler.py --note <a.note> --note <b.note> ... --idea S TOP 1.1 1.4.75 --idea C TOP 2.1 2.4.75
```

### 1.2 What the numbers say, read against the notes

- **F, the motor.** Our subjects are a bar of eighths with a few 16ths (D: `4 4 4 4 2 2 4 4` in 32nds; Dm
  `4 6 2 4 4 4 4 2`). The countersubjects and the march's cells are windows of the same lines, so the whole fugue
  runs at the subject's speed. Bach's toccata fugues run 16ths (911, 914/4, 916/3) or eighths and 16ths at a fast
  tempo. The speed comes from the DRAW (which row) and the tempo (93), not from the weave.
- **A holds in kind, not in measure.** The subject is the primary pattern in all four, as Bach's is. But the cover
  splits into 5-11 small primaries (the march's half-bar cells) and holds MORE of the notes (45-63%, against 18-46%):
  exact translations, the literal restatement of B. The countersubject is barely restated in the outer lines (1-2
  exact hits), because CS1 and CS2 move between inner parts with every entry.
- **B: our variation is a device, not a habit.** What varies is the inversion (D's six direction flips) and one-note
  ficta. Bach's habit (65% of leaps changed, steps kept) does not occur, and nothing scales. **Caution:** Bach's 32%
  pools every window that resembles S or C anywhere in the fugue, sequences included (S12.3: "diatonic in
  sequences"). How much of it is subject ENTRIES, and how much episode cells, is not measured.
- **C: the order is the inventions'.** `journey_labels` draws the development from the fifteen two-part inventions'
  dwell (`data/mined/inventions/invention_journey.yaml`) and orders it by the woven genres' transitions.
  - So the major plans go to iii first, and G minor to VII.
  - What the detector HEARS sometimes differs from the plan: D reads vi first, and Dm reads i v III iv i, Bach's own
    order.
  - The T-D exposition and the unannounced return are Bach's already. On the same detector our return (72-93%) lies
    inside his range, so it is not a gap.
- **E: the exposition chord is the complex itself.** In our expositions, 7-13 onsets attack three or four parts at
  once.
  - They fall on downbeats, beats and eighths, and nearly all are the three certified lines (track sets 0-1-2, 1-2-3,
    0-1-3), not the free part (`expo_strikes.py`, scratch).
  - The frame starts all three one-bar lines on beat 1, so every bar where they all sound strikes at least one triple
    attack: a floor of about one a bar that no choice of row can lower.
  - All nine of Bach's subjects begin after the downbeat (S6.2's cuts: 1.1.25 to 1.3.5), and his countersubject runs
    on across the bar from the subject before it.
- **D: the episode is a different object.** Our trace marks each episode `sequence step=...`, and the planned roots
  do sequence. The notes do not (C/1000 bars 13-17, `toccata_digest --note`):
  - a half-bar two-cell figure, each copy in another part (alto, soprano, tenor, bass, alto ... a half bar each), the
    other parts on held dwells;
  - so no outer line restates anything, and GGL and the SEQUENCE label find nothing;
  - HELD is high, and the 16th is not the motor.

  Bach's episode restates one two-line bar three or four times, in the running value, the two lines (often top and
  BASS) keeping their roles.
- **The toccata half is now over-repetitive.** S6q's body restates its bar in every link: 76-87% coverage against
  Bach's free sections and Adagios at 28-69%. That is S6q's own next step (the chain's order), recorded for it, not
  this plan's.

## 2. Each finding mapped to the engine

**How the fugue is made.** The engine's fugue is `fugue4` on the WOVEN imitative Form:
- `driver.py:129-139` sends the body to `weave_realise.realise_notes`;
- the weave seats certified three-line blocks (subject, CS1, CS2; `4-4_1bar_bar_3v`, the grail rung) entry by entry;
- the march (`weave_march`) fills the gaps between entries;
- a free fourth part completes the harmony (`weave_free`).

**The seam.** The toccata's fugue is `{genre: fugue4}` in `data/taxonomy/suites.yaml` `toccata_fugue`.
- A per-movement mapping there carries brief overrides (`assembly/suite_composer.py:36-40, 97`; the brief is the
  genre overlaid, `brief_resolver.py:215`). So a change keyed by a brief field reaches the toccata's fugue alone, and
  `fugue4`'s own lane stays byte-identical.
- **Two limits of the seam** (build critique M6, M8):
  - The suite's `consort:` overwrites a per-movement one. The woven consort comes from `toccata_fugue.py
    --fugue-consort harpsichord4_woven`, as S6o.3's works already use.
  - A key that is not a `ResolvedBrief` field is lost from the fugue's `.brief` (`brief_dump.py:82`). A re-compose of
    that `.brief` would draw differently and `assert_recorded_agree` would refuse it. So every NEW knob (C1, E1, B1)
    needs a `ResolvedBrief` field. `ResolvedBrief` sits at its M008 cap (S6q.5 M0). A split of it is the
    prerequisite stage R0 (S4).

### F. The motor: Bach's toccata fugues run 16ths

- **Corpus:** `toccata_fragments.md` S6.3, toccata.md S6o.2 and S6p.1 rule 5; the filler's values (`toccata_filler.md`
  S7 rule 4).
- **Engine site:** the subject DRAW (`subject_source_dcp_select.py:265-294`: mode, grail rung, consort and arch
  filters, then a seeded start) over the frame's rows; the genre's tempo (93).
- **What exists:** the quality-first library order (`counterpoint_solver_legal_set.md`: subject faults, then head
  class at Bach's shares, then note count). Rank, never screen.
- **The gap:** the rows drawn are eighth-led; nothing in the draw prefers a running 16th motor.
- **Smallest change:** measure first (E0, widened). Then a rank term for the toccata's draw, preferring rows whose
  three lines run 16ths, inside the quality-first order (E1, which also ranks complementary rhythm). The tempo is a
  per-movement override if he wants it.
- **Judged by:** top-line strikes a bar; the filler's 16th share.

### A. A few ideas, each already a repetition; a countersubject locked or not kept

- **Corpus:** `toccata_fragments.md` S6.3 rules 1-3, S7.2, S12.1-2.
- **Engine site:** `imitative.generate_pair`, with `DcpSubjectSource` (`subject_source_dcp.py:143-147`) drawing a
  row of `data/counterpoint/subjects/4-4_1bar_bar_3v/subject_prizes.yaml`. A row is S + CS1 + CS2, every pair
  certified invertible at the octave and the triple clean (`counterpoint/certify.py:147-189, 318-332`).
- **What exists:**
  - The PAIR model is Bach's double fugue (913/4, 915/2: subject and countersubject locked). Ours keeps both
    countersubjects with every entry, the "locked" half of rule 2.
  - The library order pushes `sequenced_thrice` subjects down (`subject_faults`; his 2026-09-29 ruling on *"a 3-note
    scale sequenced by thirds"*).
  - `src/paired_ideas` (911's case) is read by nothing in the build.
- **The gap:** the subject is one bar said once; the cover fragments into the march's cells.
- **Smallest change:** none in this plan. A subject that repeats inside itself is a SOURCE change (S3.2), and its
  routes cross standing rulings or the certifier's model. It goes to him (S6, item 5).
- **Judged by:** SIATEC's cover makeup, the ideas' bar share.

### B. A restatement keeps its rhythm and moves its pitches at the leaps

- **Corpus:** `toccata_fragments.md` S6.4; the counts mined in `data/mined/toccata/fugue_ideas.yaml` (`variation`).
- **Engine site:** `weave/weaver_station.py` `entry_candidates` (`:145-168`) and `inversion_candidates` (`:127-142`);
  the planner's treatment vocabulary (`domain_plan.py:27` `TREATMENT_VOCABULARY`); the harmony built from each
  entry's degrees (`harmonic_planner_lines._entry_lead_degrees`).
- **What exists:** the inversion and ficta (`weave_entry.py:93-122`); `paired_vary.vary` on its own `Idea` type.
- **The gap:** no rhythm-keeping pitch variation of the subject (17% pitch-varied, against 32%).
- **Before any change, measure (B0):** split Bach's pitch-varied windows into those at subject ENTRIES (the
  `toccata_keys` entry lists) and those in episodes. If they are mostly episode windows, the walk carries them (D), and
  B1 is dropped.
- **The change, if B0 says entries** (build critique M4, M5):
  - draw the varied line at PLAN time, seeded, and carry it on the `EntrySpec`, so the harmony, the weave and the
    fidelity checks read one line. A weave-time draw would sound against a grid built from the plain subject, and the
    woven search is RNG-free.
  - `vary` accumulates its intervals, so every note after a changed leap moves. That is Bach's restatement too.
  - Drop `vary`'s lead (a halved first value) or model it: `WeaveLine` has no lead.
  - It touches the treatment vocabulary, the entry record (`weave_record_entry._shape`), the fidelity checks (E1/E3
    read the pair's subject levels; report-mode), `entry_attest._WHOLE_SUBJECT`, and a Deviation member whose
    lawfulness is a ruling.
  - A varied station that seats nothing must either refuse the subject (every note moves) or yield a statement with a
    recorded deviation; the design must choose before building.
- **Judged by:** the pitch-varied and leaps-changed shares; E011. 2-4 varied entries of about 9 notes, a few notes
  moved each, is near or under 2%, and no listener has named literal entries.

### C. Keys: T-D, the relative, the flat side, a late unannounced return, carried by entries

- **Corpus:** `toccata_keys.md` S3 rules 2, 5, 7, 12, 14.
- **Engine site:** `ImitativeModel.journey_labels` (`composition_model/imitative.py:162-204`) calls
  `imitative_journey.draw_route` with `dwell=invention_dwell()` and `transitions=woven_transitions()`. Only
  `imitative.py` reads either, and both loaders are argument-free `lru_cache`s.
- **What exists:**
  - the T-D exposition (`entry_planner_answer.py:15-26`);
  - entries opening every area (`development_tiler`);
  - no home cadence or pedal at the return;
  - the guard keeping the home mode dominant (`keeps_home_mode_dominant`);
  - the attested-order filter.
- **The gap:** the ORDER (relative first; the flat side after it).
- **Smallest change** (music critique M2: not a table, which would be built from two major fugues and seven minor
  ones, three of them in other metres): rules 2 and 5 as a RANK or FILTER over the inventions' existing route draw.
  Among the admissible routes, take relative-first ones, and among those, the flat side after the relative. The
  dwell, the guard and the attested order stay.
- **What it perturbs:** every bar of the toccata's fugue (another key plan); nothing else.
- **Judged by:**
  - the plan journeys against rules 2 and 5 on the four seeds, and the detector's stations;
  - Bob, with `fugue4`'s known BLOCKER kinds declared inherited before he reads: the stretto landing, the
    countersubjects' clusters (S6o.3).

### D. Episodes: one two-line bar restated three or four times, in the running value

- **Corpus:** `toccata_fragments.md` S6.3 rules 4-5; `toccata_filler.md` S7 rules 4, 5, 7, 11.
- **Engine site:** `weaver_search.py:151-163` calls `march_chunk`.
  - Chunks hold at most 4 copies (`_MAX_MARCH_COPIES`, `weaver_search_steps.py:23`) of a half-bar model of two cells
    sliced from S/CS1/CS2 (`weave_episode.py:37-52`, `weaver_episode.py:71-76`).
  - Two parts play the cells and two hold (`weave_march`, `_MAX_SUPPORTS = 2`).
  - The roots carry the planned step (`planner/episode_sequence_draw.py`).
- **What exists, dark: THE WALK** (`design_fortspinnung.md` S8.13-S8.14).
  - Two upper parts play RUNS of the certified complex over a walking bass constructed on the plan's roots, with a
    composed landing.
  - A run NODE is one half-bar window of two lines, laid twice in its bar ("two laps", `weave_ep_nodes.py`).
  - The bass runs in quavers (S8.13.3 W5) and may lap with the window inside its bar (Bach's bass laps .46-.53 of the
    time).
  - **His ear approved this texture for `fugue4`** (S8.13.14). It was rebuilt by construction on 2026-10-08 (104 of
    104 dry-run episodes walk, 0 errors in four composes), and Bob passed `fugue4` C 1.
  - It is lit by the brief key `episode_idiom` (a `ResolvedBrief` field, so the `.brief` records it), which flows on
    to `FormalPlan.episode_idiom` and then `walked_body` (`weave_realise.py:114`).
- **What the walk does and does not close:**
  - It removes the held dwells and the part-to-part relay.
  - It does NOT restate a bar: a node is a HALF-bar window, pass 2 chooses each bar's node afresh, and the pairwise
    kin term (`weave_ep_join._kin`, `weave_run_rank.kin_class`) prices "same window, same lines" as a breach.
  - Holding a node across 3-4 bars would give 6-8 laps of one half-bar cell: the "4+ laps" case (6-11% in WTC, 37% in
    the old march) that Bob called "one machine" (S8.13.1 item 2; S8.14.14 item 3). That is not Bach's 910/2 cell,
    which is ONE BAR. A whole bar of a one-bar complex (window 0, then its continuation) is S + CS1 itself: an entry,
    not an episode.
- **S6q's machinery is not the vehicle.** `planner.sequence_*` / `realizer.realize_sequence` tonicise every link,
  start and end at home, are bound to the hands and the `sectional` Form, and play a mined Bach model, not the
  subject's material. The fugue episode is the walk's job.
- **The changes:**
  - **(D1)** Light the walk for the toccata's fugue: `episode_idiom: wtc4` as a per-movement override, the consort by
    `--fugue-consort harpsichord4_woven`. Data only.
  - **(D2)** A bar-length restated episode. It is NOT designed here, because its unit does not exist in the walk's
    node space (build critique F1, music critique F2). What it needs, for his decision (S6, item 4):
    - a bar model made of TWO different half-bar windows, held at the plan's step for 3-4 bars;
    - the bass LAPPING across the bar with it (the walk's lapped-bass mode carried from inside a bar to across bars);
      the contour law already forbids the circling copy his ear refused (S8.12.4);
    - the precedent measured with the SAME ruler: the lap miner that gave WTC's 6-11%, run over the 4/4 toccata
      fugues (GGL stops at four repeats and cannot supply it);
    - episodes long enough to hold it: ours are mostly 3 bars (2 lapped), so D2 depends on the fugue's length (S6,
      item 3);
    - the term in pass 2 (`weave_ep_join`), keyed off a data field of its own population block (M010). The block is
      mined OUTSIDE the pooled `figures` (adding it to `POPULATIONS` would re-pool `wtc4`'s and `sinfonias`'
      figures), with its own `rest` and `seat_table` (`weave_walk_idiom.py:63-68`).
- **Judged by:** the filler's HELD, SEQUENCE and 16th shares; GGL's bar share outside subject hits; Bob on the
  toccata's fugue.

### E. Chords: none in the exposition; struck at arrivals; hammered in sequential episodes; the last spread

- **Corpus:** `toccata_chords.md` Rules 2, 5, 6, 8.
- **Engine site:**
  - the exposition's blocks (`weaver_exposition.py:46-59`);
  - the free part (`weave_free.py:97-123`, one tone a half bar);
  - the interior stamps (`weave_stamp_chord.chord_support`);
  - the final FULL close (`cadence/cadence_retrieval_voices.py:91-114`).
- **What exists:** episode chords are Bach's kind.
- **The gap:** the exposition, and Bob's "entries' unprepared clusters" (S8.14.11). The cause is the complex's shared
  grid and shared downbeat (S1.2).
- **Smallest change:**
  - **(E0)** First measure, read-only. For every grail row, count the onsets where S, CS1 and CS2 attack together at
    home, ON the downbeat (the frame's floor) and OFF it, separately, with each row's 16th share (for F).
  - **(E1)** If the off-downbeat count spreads enough to rank on, add a rank term for the toccata's draw: rows with
    complementary rhythms first, and with a 16th motor (F), inside the quality-first order.
  - **Written target for E1:** off-downbeat triple attacks in the exposition halved. The downbeat floor stays (about
    one a bar), which is still above Bach's 0.25.
- **The real lever is the off-beat subject start.** It needs a frame the sweep does not have, a resweep, and every
  certified vertical moves. It goes to him (S6, item 5).
- **The last chord spread:** a humanisation-pass matter (roll the final strike, as 910, 915 and 914 do), outside the
  `.note`. Noted for the render; not staged.
- **Judged by:** exposition chords over the bars where three or more parts sound (`toccata_chords ours`, region
  EXPOSITION).

## 3. The questions the prompt asked, answered from the code

1. **Does `fugue4` restate with the rhythm fixed and the pitches free, or literally?** Literally.
   - A block is a real transposition into its station key (`weave_station_key.py`).
   - The answer is REAL; the tonal head is shelved (`weaver_algorithm.md` S2.5.1).
   - What varies: a one-semitone ficta at a development level (`weave_entry.py:93-122`); the inversion (a diatonic
     mirror keeping the durations, `weave_line.py:88-95`); the mirror stretto.
   - **Where `paired_vary.vary` plugs in:** at PLAN time, on the `EntrySpec`, with a candidate stream beside
     `inversion_candidates` that seats the planned line (S2.B). It does not belong at weave time, nor in the march,
     whose cells are windows of the certified lines.
2. **Is the subject a library row or a `paired_ideas` line?** A library row, frame `4-4_1bar_bar_3v`, grail rung.
   What 911-shaped pairs would take:
   - **(a) The head said twice** is a two-bar subject whose second bar restates the first.
     - Nothing in the legal set forbids a restated bar (`literal_repeat` is near-vacuous at three bars,
       `counterpoint_solver_legal_set.md` S4).
     - But the library order pushes `sequenced_thrice` down by his ruling, and the objective prices re-articulation.
     - It would need its own frame (`4-4_2bar_bar_3v` exists, 20 rows, none built so) or a constructed subject.
     - The woven Form still needs a CS2 (`is_woven`).
   - **(b) A sequential countersubject** (one voice, after the subject) is NOT a pair the certifier can judge.
     - The certifier judges lines SOUNDING TOGETHER: invertibility, the answer profile, the triple.
     - A line that follows the subject is a single-line question (`gesture_legal`).
     - In 911, what is locked to the subject in time is the 16th companion (78% lockstep), which IS a pair.
   - **(c) The double-fugue case** (913/4, 915/2) is the pair model as it stands. Only the exposition recipe differs:
     ours states the subject alone in bar 1, the WTC way.
3. **Do our episodes sequence one two-line bar three or four times in the running value?** No. They hand a half-bar
   cell from part to part over held tones. **Can S6q carry a fugue episode?** No (S2.D). It is the walk's job. The
   walk's node is a half bar, so a restated bar needs D2's new unit.
4. **Does our key plan follow T-D, relative, flat side, late return, carried by entries?**
   - T-D: yes. Every planned move is carried by an entry, by construction. The return is unannounced, and on the
     detector it is as late as Bach's.
   - Relative first: plan 1/4, detector 2/4. The flat side after the relative: plan 0/4, detector 1/4.
   - The alphabet is the inventions'.
5. **Where does our build strike chords against E?**
   - The exposition strikes: the complex's shared downbeat and grid.
   - The episodes hammer, which is Bach's kind.
   - The final chord is a FULL tonic, rolled only by the humaniser.

## 4. The plan: ranked, smallest reach first

Each stage composes the same four works (E012), with the BEFORE in this checkout (E011's patch recipe). It is judged
by the S1 metric it names, a written prediction, the E011 screen, then Bob on the risky pieces.
- Each stage is a separate commit, with his approval.
- Every change is keyed to the toccata's fugue (the `suites.yaml` override and a brief field defaulting to today's
  behaviour).
- `fugue4`, the sinfonia and the trios stay byte-identical, and a test per stage says so.

**Beside S6q's next step.** S6q's next stage is the chain's ORDER (S6p.4 item 2): a fast section before the slow one,
free runs into and out of the fugue, and the fugue as the work's weight. It changes the TOCCATA half and the join.
This plan changes the FUGUE half. The two touch at the fugue's LENGTH: Bach's run 50-151 bars, ours 37-42, and D2
depends on it. Which goes first is his call (S6, item 1).

| order | stage | what | reach | metric it must move |
|---|---|---|---|---|
| 1 | D1 | the walk lit for the toccata's fugue | data (one override; the consort flag) | HELD filler |
| 2 | E0 | the library's coincident attacks (on and off the downbeat) and 16th share, per grail row | read-only tool | decides E1 |
| 3 | R0 | room in `ResolvedBrief` (a split under M008) for the toccata fugue's knobs | a structural refactor, byte-identical | none: every compose identical |
| 4 | E1 | rank the toccata's draw: complementary rhythm, a 16th motor | a rank term, a brief field | off-downbeat exposition attacks; top-line strikes a bar |
| 5 | C1 | relative first, flat side after: a rank over the existing route draw | a rank, a brief field | relative-first, flat-after on the plans |
| -- | D2 | a bar-length restated episode | a new node unit in the walk; his decision first | SEQUENCE, GGL outside subjects |
| -- | B0, then B1 | split Bach's varied windows; a planned varied entry only if they are entries | a measurement; then an EntrySpec line, a stream, records | pitch-varied share |

### D1. The walk lit for the toccata's fugue

- **Change:** `suites.yaml` `toccata_fugue` movement 2 becomes `{genre: fugue4, episode_idiom: wtc4}`; composed with
  `--fugue-consort harpsichord4_woven`. No code.
- **Prediction, line by line** (music critique F1 folded):
  - Every episode bar moves: 55-74% of each fugue's bars, about 45-65% of its notes.
  - The march's held dwells give way to the walk: HELD filler from 17-40% to under 18%.
  - The bottom line moves in quavers (W5), so the bottom filler's commonest value is the eighth. The 16th share does
    NOT rise, and may fall: the top line runs the complex's windows, at the complex's speed.
  - SEQUENCE and GGL stay under 6% and 11%: the walk changes its run every bar.
  - The entries are unchanged where the same subject is drawn. Where the walk refuses a subject, a substitution (the
    trace's `weave substitute`) moves everything; that is traced, not a surprise.
  - Compose time about 1-2 minutes a fugue (S8.14.14: `fugue4` C 1 at 57 s).
  - Faults that must NOT appear: checker ERRORS; a part vanishing at a landing (S8.13.19).
- **Hard stops:** a seed whose fugue no longer composes (no walkable subject in the draw, S8.13.15's history); a
  follow-on fault at a landing; a second recompose.
- **Gate:** Bob, blind, on one major and one minor, graded. The walk's known FLAWs (the runs' semitone swap, bare
  two-voice landings) do not refuse. Delivered for his ear: he approved the texture, but has not heard it in this
  fugue.

**D1, composed (2026-10-08; `output\toccata\d1`, the same seeds and fugue seeds; two stops, recorded).**
- **Gm/1005 REFUSES** (the registered hard stop): *"weave: no subject in the frame's pool admits its own plan for
  seed 1005 within 256 substitutions"*. The march found one at draw offset 6. Not retried on another seed (M4; a
  second compose is a hard stop). The walk's own record names the same wall (S8.13.15: fugue4 seeds 1-3 found no
  walkable subject). The minor pool is 18 grail rows.
- **C, D and Dm compose, 0 errors.**
  - The toccata halves are byte-identical, as predicted.
  - The fugues move 65.5% of their notes (E011: proves nothing; the ear decides).
  - C and D keep their subjects; Dm needs another (draw offset 10, against 8).

| metric (S1) | Bach | before (C, D, Dm) | D1 (C, D, Dm) | prediction |
|---|---|---|---|---|
| HELD filler | 1-18% | 23, 17, 29% | 16, 7, 9% | under 18%: met |
| SEQUENCE filler | 6-29% | 0, 2, 0% | 10, 12, 11% | under 6%: WRONG (inside Bach's range) |
| GGL bars labelled | 11-71% | 0, 1, 0% | 36, 52, 46% (94-97% of it in the gaps) | under 11%: WRONG (inside Bach's range) |
| filler's commonest value | 16th 6/9 | 16th, 16th, 8th | 8th 51, 66, 49% | the 8th: met |
| filler share | 61-85% | 70, 74, 79% | 80, 85, 88% | -- |
| outer-line coverage (generic, top/bottom) | 77-91 / 72-92% | 77/57, 79/64, 52/51% | 72/68, 72/76, 69/69% | -- |
| SIATEC cover | 18-46% | 63, 45, 59% | 46, 61, 41% | -- |
| struck chords a bar | median 1.45 | 2.05, 2.24, 2.14 | 2.57, 3.93, 3.14 (4+ notes: 16 in all, against 91) | -- |

**Why SEQUENCE and GGL rose: the surprise, read.** The prediction counted only bar to bar ("the walk changes its run
every bar"). It missed what happens inside the bar.
- A walk run plays its half-bar window TWICE in its bar (two laps), and the bass may lap with it (S8.13.3 mode).
- GGL counts a half-bar period repeated two or more times in both outer lines, and the SEQUENCE label a cell stated
  three times back to back. Both see the laps.
- So the walk supplies the within-bar half of Bach's episode. What it cannot supply is a bar restated across bars
  (D2).
- The surprise is understood, not tuned. By the one rule it still stops the stage for his word.

**Not yet run:** Bob, and the delivery to his ear. A stop fired first.

**Why Gm/1005 refuses: read, not guessed** (his *"2"*). The method: the fugue composed alone, the walk lit, every
substitute's reason logged (`output\toccata\d1_diag\log.txt`, `tools/compose.py` on a four-line brief). Of the 256
draws, 93 are distinct subjects; the rest repeat one already refused.
- **78 are refused by the weave BEFORE any episode is walked.** No candidate seats the grail ledger's device entries:
  - the mirror stretto 39;
  - the inversion 15;
  - a statement 8;
  - no gate-clean assembly 17.

  These refusals do not depend on the walk; the march meets them too.
- **15 reach the walk, and the walk fills every one of their episodes.** No episode is PLAN-EMPTY.
- **All 15 are then refused by his R16** (`weave_realise.py:126-129`, `home_outliers`). Part 2's body median is 62-63
  (D4-Eb4), against the home window 51-61 drawn for this seed. It is too high by one or two semitones, every time,
  for no other part.
- **The cause is two register authorities that disagree.**
  - The walk ranks a run node's register against the plan's episode BAND (`weave_ep_nodes._band`, the last rank
    term).
  - R16 judges the whole body's median against the part's drawn HOME window (`plan_fidelity_spec.md` S27).
  - The walk cannot see the window it is then refused by. Its episodes lift the tenor, and with this seed's low tenor
    window (centre 56) the median crosses the line.
  - Under the march the dwells stay at their seats, and the subject at draw offset 6 passes.
- **The remedy, for his word** (none built):
  - **(a)** the walk reads the drawn home window, so the register it ranks is the register R16 judges. That is one
    authority: the walk prices a run part's notes outside the home window, in place of or before the band. The walk
    is lit only in the toccata's fugue, so nothing else moves. The prediction is that Gm/1005 then composes with one
    of the 15 subjects. The uncertainty: whether a rank alone keeps the median inside, or the window must be a law in
    pass 2.
  - **(b)** a tolerance on R16 for walked bodies: his ruling, and the "measured tolerance" S27 names is his to set.
  - **(c)** accept the refusal and name another seed.

**His word: "b1"** (R16 judges a walked body outside its episodes). Built (`weave_home_median.body_outliers`,
`plan_fidelity_spec.md` S27). Composed once (`output\toccata\d1b`):
- **As predicted:** C, D and Dm are byte-identical to their D1 composes. Gm/1005 composes, 0 errors, on the subject
  the march drew (`prize_Am_1531_334`, draw offset 6), one of the 15 R16 had refused.
- **Gm/1005's fugue:** HELD 14%, SEQUENCE 3%, GGL 52% of its bars; the filler is 8th-led (57%); 2.51 chords a bar.
- **No Bob** (his *"no bob, let me audition"*). Rendered and delivered for his ear:
  `d:\downloads\serenda\toccata_fugue_{C_1000,D_1004,Dm_1002,Gm_1005}_d1\`.

### E0. The library, measured (read-only)

- **Change:** a tool over the frame's grail rows (34 major, 18 minor). Per row, at home: the onsets where all three
  lines attack, on the downbeat and off it, and where two do; each line's 16th share.
- **Prediction:**
  - The downbeat count is the same for every row (the frame's floor).
  - The off-downbeat count spreads at least 2:1 between the quartiles, or E1's rhythm term is pointless (recorded and
    dropped).
  - The 16th share spreads too, or F has no lever in this frame and goes to him with the subject's route (S6, item 5).

### R0. Room in `ResolvedBrief`

- `ResolvedBrief` is at its M008 cap (S6q.5 M0). E1, C1 and B1 each need a field so the `.brief` records the
  override.
- **The change:** split the record into sub-records, the toccata fugue's knobs in one. Every compose is
  byte-identical, which the gate proves on the four works plus one `fugue4` and one sinfonia.
- This is build plumbing, not music.

### E1. The toccata's draw ranked

- **Change:** a rank term inside the quality-first order, read under the toccata fugue's brief field: off-downbeat
  triple attacks fewest first, and 16th share highest first, in the order E0 supports. It is a rank, never a screen.
- **Prediction:**
  - Another row is drawn in 2-4 of the four, so every note of those fugues moves.
  - Off-downbeat triple attacks in the exposition halve.
  - Top-line strikes rise toward 7 a bar or more where a 16th row is drawn.
  - The downbeat floor stays.
  - Faults that must NOT appear: a refused draw (no row passes the walk or the weave: then the rank was too narrow).
- **Hard stop:** the drawn rows are refused by the weave more often than today (substitutions rise past 8).

### C1. Relative first, the flat side after

- **Change:** a rank over the admissible routes in `draw_route`, under the toccata fugue's brief field:
  relative-first routes, and among them the flat side after the relative. Dwell, guard and attested order are
  unchanged. A mode with no relative-first route keeps today's draw, traced.
- **Prediction:**
  - The four plans: minor homes go v, then III, then iv or VII; major homes go V, then vi, then IV or ii.
  - Every bar of each fugue moves.
  - Faults that must NOT appear: a refused route (L030's throw); a far point beyond four fifths.
- **Gate:** Bob on one piece, with `fugue4`'s known BLOCKER kinds declared inherited first.

### D2 and B1: not staged until he decides (S6, items 4 and 6)

**What the stages do not address** (named, not hidden):
- the subject's own shape (A);
- the 911 case and the double-fugue exposition;
- the off-beat subject start;
- augmentation and diminution;
- the fugue's length;
- three voices against four;
- the last chord spread;
- the provisional non-911 cuts.

## 4a. His ear on D1, and the audit it forced (2026-10-08)

**His ear on the `_d1` works:** *"much better, subject and cs work well together. one problem, once a section has
played its first bar, it's perfectly predictable"*; then *"we repeat simply by transposition -- predictable. bach
changes either the pitches or the rhythm slightly every bar or 2"*; *"a single repeat at the start is permissible
occasionally. the next bar is a variation, not a simple transposition, of the 1st bar"*; *"bach also inserts little
excursions to break monotony"*; *"paired_ideas was exactly that"*; *"that was a silly omission, make sure you didn't
forget others"*.

**Measured: each statement of S or C against the PREVIOUS statement in its line** (`consecutive_variation.py`,
scratch, over toccata_variation's windows):

| | exact | pitch-varied | rhythm-varied | both |
|---|---|---|---|---|
| Bach, nine fugues (252 pairs) | 34% | 41% | 4% | 22% |
| ours, four fugues (40 pairs) | 50% | 22% | 5% | 22% |

- Two in three of Bach's statements differ from the one before, mostly in pitch with the rhythm kept, by 1-5 places
  (911: 2).
- Ours that differ are devices, not the habit: the inversion, and a breath clipping a note.
- **Bar-to-bar restatement over whole movements** (`predictability.py`, scratch, `toccata_seq_study`'s ruler):
  - Bach's movements restate the bar before in 0-23% of their bars, nearly always one link and then a change. The
    only long chains are 910/2's Adagio (11 and 5) and 913/4 (3 and 4). His toccata halves: 0% (910/1, 911/1,
    913/1, 914/3, 915/1).
  - Ours: the toccata half 33-41%, in exact chains of 4-6 (S6q copied 910/2, the one outlier, as the whole body);
    the fugue half 14-23%, chains of 2-4.

**The omission.** `paired_vary.vary` was built the same day, from these counts, for exactly this. S2.B ranked it
LAST, gated on a measurement, and limited it to middle entries. The audit below reads every rule of the study against
the plan. Each rule is BUILT (in the engine today), STAGED (a stage of S4 builds it), or MISSED (no stage and not
named, the omissions).

| study rule | where | status | note |
|---|---|---|---|
| each restatement varies from the one before (pitches at the leaps, rhythm kept) | fragments S6.4, S12.3; `paired_vary` | **MISSED** (B1 last, entries only) | his ear's first fault; for S AND the countersubjects, in entries AND episodes |
| a single exact repeat at the start, occasionally (911's head said twice) | fragments S3.1, S6.3.2 | MISSED | allowed, not required |
| "little excursions" breaking a sequence | his word | **MISSED, unmeasured** | to be measured on 910/2, 913/4 |
| the subject a repetition itself (head twice, a sequenced cell) | S6.3.2, S12.1; `paired_ideas` composer | named only (a decision) | `paired_compose` exists |
| a countersubject LOCKED (913/4, 915/2, 911's companion) or NOT KEPT (910/2, 913/2, 916/3) | S6.3.3, S12.2 | **MISSED** | ours keeps CS1 and CS2 with every entry, the most locked case; nothing lets a fugue drop them |
| diminution, augmentation (911's middle cell x33, 910/2) | S6.4 | named, not staged | |
| subject entries carry the modulations; middle entries in pairs or chains (911: 1+1 a key) | keys S3 rules 8, 10, 12 | half: entries open areas (BUILT); pairs MISSED | |
| episodes MODULATE (45 of 106 key changes come out of an episode, 29 by a three-fold sequence) | keys S3 rule 12 | **MISSED** | every episode of ours is planned in one key (`C -> C`, `G -> G`) |
| relative first, flat side after, within four fifths | keys S3 rules 2, 3, 5 | STAGED (C1) | |
| the return late, unannounced | keys S3 rule 14 | BUILT | |
| episodes: one two-line bar restated 3-4 times, then the whole sequence RETURNS later | S6.3.4, S12.5 | half: the walk (D1); the return MISSED | |
| filler in the running value, 16ths | filler S7 rule 4 | STAGED (E1 via the draw) | |
| filler is the ideas' KIND, not their literal cells (5/9) | filler S7 rule 10 | **MISSED** | ours derive literally in 4/4 (the walk's runs are windows of the complex) |
| filler stands far from a concurrent idea (median 15-19 st) | filler S7 rule 8 | MISSED (unmeasured since D1) | ours 14-26 before D1 |
| the commonest fragment: a 3-4 note scale run in the running value | S6.3.5 | MISSED | |
| no chords in the exposition | chords Rule 5 | STAGED (E0/E1) | |
| cadence arrivals struck (fugue PAC 28/35) | chords Rule 2 | unmeasured on ours | |
| the last chord spread | chords Rule 8 | named (render) | |
| the opening's cell as the work's material (the fugue's subject, the slow section's idea) | toccata.md S6p.4 item 3, S6p.1 rule 6 | **MISSED in this plan** | S6q lists it as later |
| free runs break into the fugue and close it; a CLOSE after the fugue (3/6) | S6p.1 rule 7, S6o | S6q's chain stage | |
| a slow section of one idea VARIED, not one model copied (S6q's body) | this audit's measurement | **MISSED** | S6q's 16 exact links: S6q's own next step must include it |

**The plan, re-ranked by his ear** (each still keyed to the toccata's fugue or the toccata body alone):
1. **V, the restatement varied.** Each statement (S, CS1, CS2) is drawn at PLAN time as `vary` of the PREVIOUS
   statement of that line, chained, at Bach's measured odds. That is about two in three varied, by 1-5 places,
   rhythm kept; an exact repeat is allowed at the start.
   - It is carried on the `EntrySpec`, so the harmony (`_entry_lead_degrees`), the weave's candidate stream and the
     fidelity checks read one line.
   - It is seated and gated as the inversion is.
   - Then the walk's runs, windows of the PREVIOUS statements, so episodes vary too.
   - This is S2.B's B1 widened, on the build critique's terms (M4, M5).
2. D1 (lit), then E0/E1 and C1 as staged.
3. **Measured before designed:** the excursions; CS kept or dropped; episodes that modulate; the sequence that
   returns; filler of the ideas' kind.

## 4b. V built: each middle statement varied (2026-10-08; his "commit. then ensure that points 1 to 9 above are implemented")

**The draw** (`planner/entry_variation.py`, called by `ImitativeModel` right after the entries are planned).
- A middle statement is a `statement` outside the exposition. The exposition states the complex whole, as Bach's does,
  and a device entry is the certified device.
- For each line of the complex (subject, CS1, CS2), on its own:
  - **whole** at the mined `kept_whole` odds (IDENTICAL 141 of 275 windows, fragments S6.4);
  - else `paired_vary.vary` of the line: its rhythm and first level kept (`keep_rhythm`, new), intervals redrawn at the
    mined step and leap odds, legal from its first degree in the entry's key;
  - a line no draw makes legal stays whole.
- Seeded on the piece (`SEED_RESTATEMENT_SALT`). Each varied entry is traced as `L2 Variation bar N KEY: notes moved
  S x, CS1 y, CS2 z`.
- **Independent variants of the idea, not a chain.** They reproduce both of Bach's numbers: statements against the
  first, 51% whole; statements against the one before, two in three different. A chain would drift.

**The weave** (`weaver_station.statement_candidates`).
- A varied entry's lines are seated first (`weave_line.relevelled`: new levels, the degrees following, the name and
  so the role kept).
- Then the plain complex: a ranked stream, the plain statement the search's next-best where no varied seat gates
  clean. Their coordinates carry a `"var"` tag.
- The plan's harmony is still built from the plain subject (`plan_harmonic_grid(pair=...)`); a varied seat that
  clashes with it fails the gate and yields to the plain one.

**The checks:**
- E1/E3 (`woven_entry_fidelity._carrier`) read the varied subject first, then the plain.
- E16 (`woven_line_fidelity._companion`) reads each countersubject as the shape the notes bend from least, varied or
  plain.

**The data and the brief.**
- `PairedRules.variation.kept_whole` is read from the mined `windows`.
- The slice is named by `restatement_variation: toccata_fugues` on the toccata suite's fugue (`suites.yaml`);
  `fugue4.yaml` is untouched (`tests/assembly_test.py`).
- **Room, M008 (the R0 the plan foresaw):** `ResolvedBrief` and `domain_plan.py` stood at their 80-statement cap.
  - `episode_idiom` and the new slice now ride one record, `ResolvedBrief.woven_idioms`
    (`common/domain_woven_idioms.py`), resolved by `brief_resolver_episode.resolve_woven_idioms`. They are written
    FLAT to the `.brief` (`brief_dump._FLAT`), so a brief file is unchanged.
  - `LeadSchedule` moved verbatim to `common/domain_lead.py`, re-exported.

**Tests:** `tests/entry_variation_test.py`, 10 checks, each with the case it must refuse. All of these pass, with
the brief, woven-contract, woven-fidelity, weave and assembly suites (597 passed).

**Composed once** (`output\toccata\v1`, the four works in PARALLEL under one machine-lock job). Results:
- 0 checker errors; the toccata halves are byte-identical; the same subjects as D1.
- The fugues move 10.9% of their notes (E011: proves nothing; the ear decides).
- Delivered as `d:\downloads\serenda\toccata_fugue_*_v1\`.

**Against the prediction, a shortfall (not a fault).** Most middle entries plan a variation, as predicted (4-6 a
fugue). But only about HALF sound varied:

| work | entries planned varied | bars that moved | sounded varied |
|---|---|---|---|
| C | 5, 13, 18, 24, 29 | 5, 13-16 | 2 of 5 |
| D | 5, 16, 21, 26, 31, 34 | 9, 16, 31-33 | 2-3 of 6 |
| Dm | 5, 17, 25, 30 | 4-8 | 1 of 4 |
| Gm | 5, 15, 17, 22, 27 | 3, 5-8, 19-25 | 2-3 of 5 |

- The rest yield to the plain statement: no varied seat gates clean.
- So statement against statement, exact repeats fall only from 50% to 47%, against Bach's 34%.
- A varied line moves 1-9 of its notes: a changed interval moves every note after it, as Bach's turned-over thirds
  do.
- **The likely causes, unmeasured:**
  - ONE variant is offered an entry, so a clash leaves nothing but the plain line;
  - the plan's harmony is built from the plain subject, so a varied note on a strong beat can be a dissonance the
    gate refuses.
- **The next step:**
  - offer several drawn variants per entry, ranked, before the plain one;
  - log which gate kind refuses each varied seat, to tell the two causes apart.

## 5. The critique (one round, two critics: build, and music/gate), folded

**Build critic: 1 FATAL, 5 MAJOR, 4 MINOR. Music/gate critic: 2 FATAL, 4 MAJOR, 4 MINOR.**

- **FATAL, both critics: D2's unit.**
  - A walk node is a half-bar window laid twice a bar. Held for 3-4 bars it is 6-8 laps of one half-bar cell: Bob's
    "one machine", not Bach's one-bar cell. A one-bar window of the complex is an entry.
  - The precedent mixed kinds: 913/4 is 3/4, and 911's run at bars 55, 67 and 91 is a return, not consecutive.
  - GGL needs both outer lines, so a free bass holds it near 0.
  - Our episodes are mostly too short.
  - *Fold:* D2 is withdrawn as a stage and re-specified as a decision (S2.D, S6 item 4): a bar of two windows, the bass
    lapping across the bar, the same-ruler precedent, the length dependency, the term in pass 2 off a data field.
- **FATAL (music): the motor had no letter.** Bob named it in S6o.2, and D1's prediction of a rising 16th share was
  wrong (the walk's bass runs quavers). *Fold:* F added; E0 widened to the 16th share; E1 ranks the draw on it; D1's
  prediction rewritten line by line.
- **MAJOR (music M1; build M4, M5): B1.**
  - It misread the statistic: Bach's pool is all windows, sequences included.
  - It overstated the notes moved.
  - It would draw at weave time against a plan built from the plain subject.
  - It understated the records and fidelity checks it touches.
  - *Fold:* B0 measures first; B1 moves to plan time on the `EntrySpec` and goes last, his decision.
- **MAJOR (music M2): C1's table would be built from two major fugues.** The early return was a ruler artefact.
  *Fold:* C1 is a rank over the existing draw, implementing rules 2 and 5. The return row now compares detector with
  detector, and inherited BLOCKER kinds are declared before Bob reads.
- **MAJOR (music M3): E's floor and confounds.** *Fold:* E0 separates on- and off-downbeat attacks; E1 has a written
  target; exposition chords are read over the bars where three or more parts sound; Bob's clusters are cited. The
  off-beat frame is put to him as the real lever.
- **MAJOR (music M4): length and voices were deferred although the seam allows them.** *Fold:* both are decisions in
  S6.
- **MAJOR (build M2, M3): D2's mechanism and data.** It belongs in pass 2 (`weave_ep_join._kin`), not pass 1. A
  population in `POPULATIONS` re-pools every block's figures. *Fold:* written into S2.D's D2 requirements.
- **MAJOR (build M6): the `.brief` loses an override that is not a `ResolvedBrief` field, and the record is at its
  cap.** *Fold:* R0 added before E1 and C1.
- **MINOR, folded in the adapter:**
  - `toccata_keys ours` now anchors the opening area as `tKeyArea` does. The C fugue's opening now reads I, not vi;
    the S1 key rows were re-measured.
  - The filler's control pools Bach's fugues only.
  - `--ours-only` needs no `canonical.db`.
  - Type hints on `sources`; the ideas header; the off-grid note named in `_tick`.
  - Two citations corrected (`inversion_candidates` `:127`; `_MAX_MARCH_COPIES` in `weaver_search_steps.py:23`).
  - D1 needs the consort flag.
  - The units confounds are listed in S1.
- **MINOR, not folded:** our `--note` reads include the 2-bar close (stated in S1).

## 6. Decisions that are his

1. **The order:** D1 first, or S6q's chain order first, or the two side by side in two worktrees (they touch the
   fugue half and the toccata half).
2. **Lighting the walk in the toccata's fugue (D1).** His S8.14 note left lighting it in the genres to him.
3. **The toccata fugue's shape:**
   - its LENGTH: Bach's 4/4 fugues run 50-143 bars, ours 37-42, and D2 needs longer episodes;
   - THREE voices or four: Bach sounds 3 at 23-69% of onsets and 4 at 0-16%. The sinfonia is the three-part woven
     Form, and his ear approved the walk in it. That is a one-line option in `suites.yaml`, as data.
   - Both can be keyed to the toccata's fugue alone.
4. **D2, the restated bar:** whether to design a bar-length unit for the walk (S2.D's requirements), accepting the
   risk of Bob's "one machine" and the Bach precedent measured first. Bob, blind on six of Bach's toccatas
   (`toccata_bob_bach.md`), faults Bach's own one-cell episodes and long sequences in every work, as FLAW or TASTE,
   never as a BLOCKER: the precedent exists, site by site.
5. **The subject (A, and the levers for F and E), which route, if any:**
   - (a) a two-bar frame whose subject is said twice, against his 2026-09-29 ruling on sequenced subjects;
   - (b) `paired_ideas` as the subject source, which needs a certified companion and a CS2 to stay woven;
   - (c) the double fugue's exposition (subject and countersubject together), which the pair model already certifies;
   - (d) an off-beat subject start: a new frame and a resweep, the real cure for the exposition's chords;
   - (e) none: keep the WTC complex and rank its draw (E1).
6. **B1:** whether a varied subject entry is wanted, once B0 shows where Bach's variation lives.

**Carried, not his to decide now:**
- The non-911 subject/countersubject cuts (`toccata_fragments.md` S13). No stage here reads them. The proposal for
  when one does:
  - adopt SIATEC's primaries (S7.2) where they and the hand cut agree (911, 913/4, 914/4, 916/3's subject);
  - keep the hand cuts where SIATEC splits a long subject;
  - his ear rules 910/2, 915/2 and 915/3.
- **Owed to his ear:** the `paired_ideas` demos (`d:\downloads\serenda\paired_ideas\`); S6q's `_s6q` pieces.
- **The weave's grammar** (Sequitur over idea labels) is needed by no stage: none reads the order of ideas. It is left
  unmeasured, as the prompt allows.
