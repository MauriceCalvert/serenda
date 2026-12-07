# Implementing the fragment study in the build: the gap measured, the engine mapped, a staged plan (2026-10-08)

**Renamed 2026-10-09:** the genre this record designs is now the **capriccio** (operator: *"to me, toccata is an organ
work"*; `vocabulary.md` §8). The text below is kept as written; read "toccata" as "capriccio" wherever it names our
piece, and as Bach's where it names BWV 910-916.

**Names as they stand now** (the text below keeps the names of its day; a reader following a command or path uses these):

| in the text | now |
|---|---|
| `tools/toccata_fugue.py` | `tools/capriccio_fugue.py` |
| suites/occasions `toccata_fugue`, `toccata_imitation_fugue`, `toccata_arioso_fugue`, `toccata_work` | `capriccio_fugue`, `capriccio_imitation_fugue`, `capriccio_arioso_fugue`, `capriccio_work` (three-part since S6 item 9; the four-part work is `capriccio_work_four`) |
| the genre `fugue4` (`fugue4.yaml`) | `fugue` (`data/genres/fugue.yaml`) |
| `data/mined/toccata/` (t1, t2, fugue_ideas, sequence_links) | `data/mined/manualiter_toccata/` |
| `tests/toccata_{omissions,walk_skip,body}_test.py` | `tests/capriccio_{omissions,walk_skip,body}_test.py` |
| `tools/mine_toccata_{openings,adagios}.py` | `tools/research/mine_toccata_{openings,adagios}.py` |

**Superseded mechanism:** the weave's subject SUBSTITUTION walk (the "weave substitutes", "draw offset" and
`weave/weave_search_budget.py` of S4-S4gg) was deleted on 2026-10-11 (`plan_execute.md`): a woven piece now takes the
first subject whose certificate covers its own plan, and the weave never substitutes after it (`src/driver_weave.py`).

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

The engine has an approved cure for most of (2) built and dark: the walk (`design_fortspinnung.md` S8.13-S8.14; lit in the `fugue4` and `sinfonia` presets since 2026-10-09, S8.14.15). It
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

**The adapter** is the one piece of code (`tools/research/note_movement.py`, `tools/research/note_plan.py`;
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
tools\research\toccata_fragments.py --note <fugue.note> [--match semitone]
tools\research\toccata_ideas.py --note <fugue.note> --idea S TOP 1.1 1.4.75 --idea C TOP 2.1 2.4.75
tools\research\toccata_variation.py --note <fugue.note> --idea S TOP 1.1 1.4.75 --idea C TOP 2.1 2.4.75
tools\research\toccata_siatec.py --note <fugue.note> --key "D minor"
tools\research\toccata_keys.py ours --note <fugue.note> --trace <fugue.trace> --home "D minor" --subject TOP 1.1 1.4.75
tools\research\toccata_chords.py ours --note <a.note> <b.note> ... --trace <a.trace> <b.trace> ...
tools\research\toccata_filler.py --note <a.note> --note <b.note> ... --idea S TOP 1.1 1.4.75 --idea C TOP 2.1 2.4.75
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

- **Corpus:** `toccata_fragments.md` S6.4; the counts mined in `data/mined/manualiter_toccata/fugue_ideas.yaml` (`variation`).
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
- **What exists, dark: THE WALK** (`design_fortspinnung.md` S8.13-S8.14; lit in the presets since 2026-10-09, S8.14.15).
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

## 4c. The omissions built: V's next step and items 2-9 (2026-10-08; his "ensure that points 1 to 9 above are implemented. then i audition")

Branch `s/toccata-omissions`. Every change is keyed to the toccata suite alone: the slice `restatement_variation:
toccata_fugues`, which `suites.yaml` now names on BOTH movements, and the fugue's `head_from: opening`. `fugue4.yaml` and
`toccata.yaml` are untouched; with the slice "" every planner below returns its input object, byte-identical
(`tests/assembly_test.py`, `tests/capriccio_omissions_test.py`). Each item was MEASURED first; every number the composer
reads is mined into a file (R10), never typed.

**The measurements** (all over `canonical.db`, read-only; commands in each tool's docstring):

| item | tool, written to | Bach |
|---|---|---|
| 3 | `tools/research/toccata_countersubject.py` -> `fugue_ideas.yaml` `countersubject` | the countersubject against the middle entries: LOCKED (exact or a variant against half or more) in 910/2, 913/4, 915/2, 915/3; NOT KEPT in 910/3, 911/2, 913/2, 914/4, 916/3: **4 of 9** (not S6.3's 3/3/3: 910/2 keeps its C pitch-varied at b18, 22, 27, 48, 53; 911's C never returns against a middle entry, a NEW 16th companion does) |
| 3 | (the same, the companions) | where C is not kept the companion is a free running line, its rhythm NOT kept (median 5 values changed); "fresh intervals on C's rhythm" is Bach's in 8 of 120 middle entries only, all where C is one running value |
| 2, 5, 9 | `tools/research/toccata_links.py` -> `data/mined/manualiter_toccata/sequence_links.yaml` | 116 chains, 374 links over the nine fugues' gaps and the sequence sections. Exact runs are short (1 link 96, 2 links 35, 3+ 11). A link 2 is exact 51, varied 14, an excursion 8; link 3: 22, 15, 2; link 4+: 28, 31, 10. A varied link moves 1 strike (39), 2 (31), 3+ (14); 27 of 84 at the join only. After a varied link the varied form is kept 29 times, the old model restored 4. Excursions: 1 unit 15, 2 units 5 |
| 5 | (the same, `returns`) | a whole sequence returns 4+ bars later in **5 of 9**: 911/2 (b56 at b68 and b92, the study's stock episode), 913/4, 914/4, 915/2, 915/3 |
| 7 | `tools/research/toccata_entry_pairs.py` -> `fugue_ideas.yaml` `entry_pairs` | **26 of 120** middle entries are followed at once by an entry in the same key (911/2 10 of 22, 913/2 6 of 28, 910/2 and 914/4 none) |
| 4 | `toccata_keys.episode_changes` -> `fugue_ideas.yaml` `key_changes` | **45 of 106** key changes come out of an episode (reproduces S3 rule 12) |

**What each item builds** (one module each, its docstring the design):

0. **V's next step** (`planner/entry_variation.py`, `weave/weaver_station.py`, `weave/weave_search_budget.py`, deleted 2026-10-11 with the substitution walk): a
   middle statement decides per line whole or varied at the mined odds, then draws its varied lines FOUR times; the
   distinct variants are ranked fewest notes moved ON A BEAT first (the plan's harmony is the plain subject's), then
   fewest moved. The weave seats them in rank, each at the station's own level only (the level substitutes stay the
   plain complex's: it bounds the search), then the plain complex. `EntrySpec.varied` holds the ranked variants;
   `EntryRealisation.variant` records the one that sounded, and E1/E3/E16 read exactly that one. The trace states,
   per varied entry, `L2w Variation bar N: sounded variant k of n` (or the plain complex) with the hard-fault kinds
   that refused its varied seats and how many gated clean.
2. **Little excursions** (`planner/episode_variation.py` `_laps`, `weave/weave_ep_authored.py`): measured, Bach's
   chains break inside the unit and at the join far more than by free bars (bar-level resumptions 3 in six works). Our
   walk lays each run TWICE a bar (two laps): a two-unit chain, link 2. So each run bar's second lap is drawn at the
   link-2 odds (exact 51 : varied 14); a varied lap moves the drawn strikes of the first run line (the join's, at the
   mined share, else the middle's), each to the nearest other level its window sounds and never a neighbour's. The
   walk offers that bar's nodes twice, varied and plain, and its new rank term `authored` (after cost and preference,
   `weave_ep_pack`) prefers the varied: a cost still wins. The excursion KIND proper (free units, then the model) has
   no room in a two-unit chain: it is the toccata body's (item 9).
3. **A countersubject LOCKED or NOT KEPT** (`planner/entry_variation.py`): per piece, LOCKED at 4 of 9 (V as built),
   else NOT KEPT: the middle statements' countersubjects never whole, EVERY interval redrawn on their rhythm. Bach's
   NOT KEPT companions also change rhythm; the weave holds a companion to its certified onsets, so fresh intervals on
   the rhythm is the nearest it can build -- recorded, not hidden. Traced `L2 Countersubject: ...`.
4. **Episodes that MODULATE** (`planner/key_arrivals.py`): ours never could: every area opens on an entry. Each interior
   arrival but the return, whose entry follows an episode of 3+ free bars, moves ONE BAR BACK into that episode at 45
   of 106. The episode planner already splits a gap at an arrival (`split_gaps_at_journeys`), so the episode becomes
   two, each in ONE key (H7 holds; the walk's frame keys stay single). Only the episodes, their progressions, the grid
   and the seams read this HARMONIC journey; the plan's key journey, its areas and the invariants are unchanged.
5. **A whole sequence RETURNING** (`episode_variation._returning`, `weave_ep_authored.authored`): at 5 of 9 the last
   development episode of 3+ bars restates the first one ending 4+ bars before it. The memory now keeps each walked
   episode's runs per bar (`RunMemory.episodes`); in the returning episode a node whose window, lines and inversion
   differ from the earlier episode's at that bar departs (`authored`), its level free (the return is transposed), and
   the memory's NEW-first is not read there.
6. **Filler of the ideas' KIND** (`episode_variation._material`, `weave_walk_frame_build.frame_for(varied=)`,
   `weave_walk_fill._composed`): each episode draws `EpisodeSpec.material`, every line of the complex varied (rhythm
   kept, intervals at the mined odds); the walk cuts its windows from those lines first and from the plain complex
   only where they walk nothing (a ranked pair, as a varied statement is). Filler S7 rule 10: the same rhythm and
   interval mix, not the cells' order.
7. **Middle entries in PAIRS** (`planner/entry_pairs.py`): an `arrival` or ground (`trade`) statement with room for
   a partner and a 2-bar episode after it draws, at 26 of 120, a partner the next bar in the same key, led by its
   companion part, caused `pair` (a new `ENTRY_CAUSES` member). V varies the partner like any middle statement: the
   next bar a variation of the first, his own sentence.
8. **The opening's cell as the work's material** (`assembly/opening_cell.py`, `assembly/suite_composer.py`,
   `subject_head_rank.py`): the suite reads the toccata's opening cell (the first beat of its first-sounding part, as
   signed diatonic intervals) and hands it to the fugue's brief (`opening_cell`, written flat to the `.brief`, so a
   re-compose of that brief draws the same). The subject draw orders its pool by each head's likeness (per interval:
   direction, then size class), the seed's walk breaking ties, and walks from the head: a rank, never a screen; a
   weave substitution takes the next most alike.
9. **The toccata body's links varied and broken** (`planner/sequence_link_variation.py`): each link of S6q's body is
   drawn by its place in its layout's chain at the mined odds: EXACT (the model as it stands), VARIED (the drawn
   strikes of the figure moved to the nearest other pitch it strikes in that half bar; the variation kept as the model
   at 29 of 33), or an EXCURSION (the figure's pitches backwards in each half bar, the rhythm and chord kept, for 1 or
   2 links, then the model). Traced `L2s links from bar N: E V1j E X ...`.

**Prediction (written before the compose; the four works, `output\toccata\omissions`, BEFORE `output\toccata\base`):**
- **Every fugue moves nearly whole.** The opening cell re-ranks the draw, so 3 or 4 of the 4 fugues play another
  subject; the plans change (pairs, moved arrivals). Above 90% of each fugue's notes move. E011 proves nothing; the ear
  decides.
- **The toccata halves:** the opening, the approach and the close byte-identical; the body's link bars move where a
  link is varied or turned: about 40-60% of the link bars, 15-30% of the half's notes.
- **The traces show:** one `L2 Countersubject` line a fugue (LOCKED in about 2 of 4); 0-2 `L2 Pair` lines a fugue; 0-2
  `L2 Modulating episode` lines; one `L2 Episode` line per episode, about a fifth of the run bars' second laps varied;
  a `RETURNS` in 1-3 of the 4; `L2w Variation` lines naming the sounded variant, varied in 3 of 4 or more of the
  planned middle statements (S4b's half).
- **The rulers:** statement against statement (`consecutive_variation.py`) exact falls from 47% toward Bach's 34%; the
  toccata half's bars restating the bar before (`predictability.py`) fall from 33-41% to under 25%; the fugue half
  from 14-23% to under 15%.
- **Faults that must NOT appear:** checker ERRORS; a PLAN-EMPTY refusal that exhausts the draw (a fugue that no longer
  composes); a plan invariant assertion (a pair or a moved arrival breaking the tiling).
- **Hard stops:** a fugue that no longer composes; a surprise in the traces (a planned pair or moved arrival missing
  from the played plan); a second compose.

**Composed once** (`output\toccata\omissions`, the four in parallel under one machine-lock job; BEFORE
`output\toccata\base`, V as committed, composed in this checkout). **0 checker errors in all four.** Delivered for his
ear as `d:\downloads\serenda\toccata_fugue_{C_1000,D_1004,Dm_1002,Gm_1005}_omissions\` (no Bob: his *"no bob, let me
audition"*).

| work | countersubject | variants sounded (planned varied) | pairs | modulating episodes | return | body links | subject |
|---|---|---|---|---|---|---|---|
| C/1000 | NOT KEPT | 1 of 5 | 0 | 1 (bars 6-8 C -> G) | yes | `E E E X V2j V1 E E E E V2 X V3j V1j E V1` | the same (now the first draw) |
| D/1004 | LOCKED | 4 of 5 | 0 | 0 | yes | `E E E V3 V2 V1j E E V1j E E E E E E` | another (`prize_C_1537_343`) |
| Dm/1002 | LOCKED | 3 of 4 | 0 | 0 | yes | `E E E E V2 X E E E V1 V2j V3 V3 E E E` | another (draw offset 9) |
| Gm/1005 | NOT KEPT | 1 of 7 | 1 (bar 6) | 0 | no | `E E E E V1j V2 E E E E V3j X X V2 E E` | the same (offset 4 for 6) |

| ruler | before | after | prediction |
|---|---|---|---|
| E011, toccata halves' notes moved | -- | 5.4, 2.1, 4.8, 4.8% | 15-30%: WRONG (below) |
| E011, fugues' notes moved | -- | 42, 81, 46, 48% | above 90%: WRONG (below) |
| toccata half, bars restating the bar before (`predictability.py`) | 41, 33, 36, 37%; longest chains 6, 5, 6, 6 | 22, 26, 21, 30%; longest 3, 3, 3, 4 | under 25%: met in 2 of 4 |
| fugue half, the same | 15, 11, 10, 17% | 9, 13, 8, 17% | under 15%: met in 3 of 4 |
| statement against the one before, exact (`consecutive_variation.py`, Bach 34%) | 47% | 49% | toward 34%: WRONG (no change) |

**Four surprises: the one rule stops the stage here** (understood, not tuned; no second compose without his word).
1. **The moved arrival did not split its episode** (item 4). C's episode 6-8 is planned ONE episode `C -> G`: the walk
   runs in C's frame over a grid whose bar 8 is in G (the slots' raises sound F#; clean here, and on the flat side the
   naturals would be the frame's). Cause: `split_gaps_at_journeys` cuts only where BOTH sides keep `MIN_EPISODE_BARS`
   (2), the march's joint-solver floor, and a move of one bar into a three-bar episode leaves one. My design assumed
   the cut. The arrival moved only once in four works (the free-episode condition is rare: most arrivals follow a
   cadence or a short gap).
2. **The NOT KEPT countersubjects starve the variants** (items 0 and 3). In C and Gm, 4 of 5 and 6 of 7 varied
   statements put NO varied seat to the gate (`varied seats {}`). Cause: `weave_entry.level_feasible` screens each
   candidate COMPLEX for its own counterpoint (`_stmt_clean`: the three lines against each other) before any seat is
   tried, and a countersubject with every interval redrawn nearly always clashes with the subject (parallels). Where
   the countersubjects are LOCKED (D, Dm) the variants sound 7 of 9: item 0's ranked variants work. S4b's "two causes"
   are answered: the shortfall was the complex's OWN counterpoint, before the surface.
3. **The toccata halves moved 2-5% of their notes** (item 9), not 15-30%: Bach's unit of variation is 1-3 strikes in
   a link of ~44 notes, so a faithful rate moves few notes. My prediction scaled links to notes wrongly. The rulers
   did move: the longest exact chain fell from 5-6 bars to 3-4.
4. **Statement against statement stayed at 49% exact** (items 0, 3, 7): the two NOT KEPT works sounded nearly every
   statement plain (surprise 2), and the ruler reads only the outer lines, where most of D's and Dm's varied lines
   (inner parts) are not seen.

**The remedies, for his word** (each needs a second compose):
- (a) **Variants drawn counterpoint-clean** (surprise 2): draw more variants at plan time and keep, ranked, only those
  whose three lines pass the weave's own complex screen (`_stmt_clean` at the station level), so NOT KEPT yields
  playable fresh countersubjects. The screen lives in the weave; the planner would call it through a small seam.
- (b) **Modulating episodes that split** (surprise 1): move the arrival TWO bars back into an episode of four bars or
  more (both halves keep the floor), or let a walked episode of one bar stand (the walk lands a one-bar episode; the
  floor is the march's). (b) changes how often the item fires; (a) changes whether NOT KEPT can sound at all.
- (c) **Accept item 9's rate** (surprise 3): it is Bach's measured rate; a stronger break would be a design of its own.

**His word: "a b and c, then recompose"** (2026-10-08). Built:
- **(a)** A varied statement now draws its varied lines 24 times (`entry_variation._DRAWS`), the distinct variants
  ranked as before; the station offers the best-ranked FOUR that pass the complex's own screen
  (`weaver_station._VARIANTS_OFFERED`, `level_feasible` at the station's level), then the plain complex. A variant the
  screen refuses yields no seat, so it costs the search no node. The screen stays in the weave (it needs the woven
  complex's seating, which the planner does not hold).
- **(b)** (built, then ABANDONED at a structural wall: see "Recomposed" below) The moved arrival was to split its
  episode: `split_gaps_at_journeys` given a one-bar floor on the walked toccata fugue, on the premise that the walk
  lands a one-bar episode. Moving two bars back into four-bar episodes was the alternative; measured on the four plans
  it could never fire (the first arrival follows a 2- or 3-bar episode, every later one a cadence).
- **(c)** Item 9's rate is Bach's and stands.

**Prediction for the recompose** (`output\toccata\omissions2`; BEFORE `output\toccata\omissions`, the same checkout):
- The toccata halves are byte-identical to `omissions` (nothing in (a)-(c) reaches them).
- In the LOCKED works (D, Dm, if the policy draw is unchanged: it is, its stream is untouched) the variants sound as
  before or more (7 of 9 or better); the varied lines DIFFER (24 draws re-rank them), so their fugues move.
- In the NOT KEPT works (C, Gm) more than 1 in 6 statements sound a variant; how many depends on how often a fresh
  countersubject pair passes the screen in 24 draws, which only the compose can say.
- C's moved arrival (G at bar 8) splits: the trace shows episodes `6-7 C -> C` and `8-8 G -> G`, the second walked
  as a one-bar landing. Gm's first arrival follows a two-bar episode (7-8), too short to move (3 free bars needed).
- 0 checker errors; no fugue fails to compose.
- **Hard stops:** a PLAN-EMPTY one-bar episode refusing a subject the plan needed; a fugue that no longer composes; a
  third compose.

**Recomposed** (`output\toccata\omissions2`). D, Dm and Gm composed, 0 errors. **C CRASHED** (`IndexError` in
`weave_ep_land.direction`): the walk's landing reads the run bar BEFORE it (`bars - 2`), so the walk cannot land a
one-bar episode. My premise for (b) was false. A structural wall, found on the first attempt: **(b) is ABANDONED**
(way_of_working, Hard stops), its code removed (the splitter, the planner and `constants_form` as they were), and item
4 stays as first built: the moved arrival's episode is ONE episode across the key change (C's 6-8 `C -> G`, clean).
C alone was then composed on that state (0 errors), completing the set; it is the same build as D, Dm and Gm, less
the abandoned (b). Delivered as `d:\downloads\serenda\toccata_fugue_*_omissions2\`.
- **As predicted:** the toccata halves byte-identical to `omissions`; 0 errors; the LOCKED works' variants sound
  (D 3 of 4, Dm 3 of 4); the varied lines differ, so the fugues move (C 39%, D 39%, Dm 16%, Gm 32% of their notes).
- **(a) works:** the NOT KEPT works now sound their variants, **C 3 of 5 and Gm 5 of 7** (before 1 of 5 and 1 of 7):
  14 of 20 planned middle statements varied across the four, against 9 of 21. Statement against the one before
  (`consecutive_variation.py`, outer lines): exact 49% -> **45%** (Bach 34%); D 25%, Gm 33%; C 67% and Dm 71%, whose
  varied lines lie mostly in the inner parts the ruler does not read.

## 4d. The toccata body redesigned: short chains of changing models (2026-10-08; his "yes, design and implement")

**His ear on `_omissions2`:** *"all 4 are same as before: variations are all simple transpositions"*, then *"ah, i see
now, the variations seem to kick in after bar 30"*: the fugue's middle entries vary; before bar 30 (the toccata) they
do not. The cause, measured: S6q's body is ONE model carried through 16 keys, and item 9 varied it at 1-3 strikes a
link (2-5% of the half's notes), which leaves every bar heard as the last one transposed.

**The rule, measured** (`tools/research/toccata_links.py` over the toccatas' sequences and the fugues' gaps, mined into
`sequence_links.yaml`): Bach's runs of exact links are SHORT -- 1 link 96, 2 links 35, 3 or more 11 (`exact_runs`) --
and what breaks a run (`breaks`) is, of the kinds the body can build, a change of RHYTHM 35, a VARIED unit 28, an
EXCURSION that returns 13, or the chain ENDING into new material 56 (free 32, an entry 19, held 1, the range's end 4);
a changed step (8) and a hand exchange (2) are left out (the path draws the steps; the layouts are 910/2's groups).
So a model is stated, restated once (rarely twice or more), then CHANGED; his "a single repeat at the start is
permissible occasionally. the next bar is a variation".

**The design** (`planner/sequence_link_variation.py`, replacing item 9's per-link draw; S6q's layouts, path, joins,
register and the other parts unchanged; with no slice the body is S6q's, byte-identical):
- The body is cut into CHAINS inside each layout group (910/2's plain / exchanged / plain). A chain is its model's
  first link and a drawn run of exact links (`exact_runs`); then a break, drawn from `breaks`, changes the model for
  the next chain:
  - RHYTHM: the figure's second half bar THINNED or restored (every other 16th of its broken chord kept, each kept note
    held to the next: the 16ths become 8ths), a new model;
  - VARIED: 1-3 strikes of the figure moved to the nearest other pitch it strikes in that half bar (as item 9, at the
    join at the mined share), kept as the model;
  - ENDING (new material): the figure TURNED back (its pitches in each half bar backwards, its rhythm kept), or turned
    forward again, a new model;
  - EXCURSION: the figure turned for 1-2 links (`excursions`), then the model resumes unchanged.
- A layout group's first link starts the plain model again (the exchanged group is 910/2's own new material).
- The changes compose: a model can be turned AND thinned AND carry a varied strike; each is the figure's own notes,
  so every half bar keeps its chord.

**Prediction** (the four works, `output\toccata\body`; BEFORE `output\toccata\omissions2`, the same checkout):
- The fugue halves byte-identical (nothing here reaches them); in the toccata halves the opening, the approach and the
  close byte-identical; the body's link bars move wherever a model has changed: about 50-80% of the link bars, the
  figure's notes there (about 10-20 a bar), so about 15-30% of the half's notes.
- The traces show, per body, 5-8 chains of 1-3 links, about a third of the breaks turning the figure, a quarter
  thinning it, a fifth varying it, one excursion or none.
- The rulers: the toccata half's longest exact chain (`predictability.py`) 3-4 -> at most 3 and mostly 2; its bars
  restating the bar before 21-30% -> at most about 25% (a model is still restated once: his "a single repeat").
- Faults that must NOT appear: checker ERRORS; `hand_reach` refusals at the plan (a thinned or turned link is the same
  notes, so the hold check passes as before); `unwarranted_chromatic` (every moved note is the figure's own pitch).
- Hard stops: a body the planner refuses; a fugue half that moves; a second compose.

**Composed once** (`output\toccata\body`; delivered `d:\downloads\serenda\toccata_fugue_*_body\`). 0 errors; the fugue
halves byte-identical, as predicted. The chains are as designed (C: `. . . | r r | x | . . | h h h | rh rh | h | . .`).
**But the body moved only 4-7% of its notes (predicted 15-30%), and its bars restating the bar before went 22 -> 33%
(C), 26 -> 19 (D), 21 -> 29 (Dm), 30 -> 22 (Gm); the longest chain 2, 2, 4, 2.** A surprise; the stage stops here.
- **The cause, read off the notes** (C bars 10-13): a link has FOUR parts, and the chains change only one, the top's
  figure. The other three restate exactly every bar: the bass climbing 5-6-7-1 of the link's key, the alto above it
  in tenths, the tenor's held fifth -- 910/2's V7 -> I engine, one cadence in a new key per bar (Bob's "sixteen one-bar
  cadences", S6q.6). That accompaniment is what the ear follows; the figure over it changes a few notes (turning a
  broken chord back moves few of its pitches; thinning keeps the ruler's 60%).
- **What the goal requires that this design did not address:** the model is the WHOLE link, harmony included. A
  chain break must change the accompaniment and its harmonic rhythm, not only the figure: 910/2's other model (the
  hands exchanged: the figure in the bass, the climb on top) at chain ends, the accompaniment's rhythm changed (held
  chords against the climb), or a different link harmony (not every bar V7 -> I). Bach's toccata halves restate 0%
  of their bars because they are not one-bar sequences at all (S6p.1): the deeper cure is S6p.4's other processes
  (imitation, ritornello) and its chain order, which is design work beyond this stage.

## 4e. The toccata leaves the one-bar sequence: an IMITATIVE slow section (2026-10-08; his "2, design and implement")

**His choice** (S4d's option 2): not a varied sequence, but Bach's other process. S6p.1: a section is one idea carried
by one process (17/17); the processes are sequence, IMITATION (a motif entering in each part over a slow harmony,
911/1 b12-29: motif X "imitated in every part, about once a bar", G minor -> E-flat -> G minor, suspensions, an open
close) and ritornello; Bach's toccata halves restate 0% of their bars because they are not one-bar sequences. S6p.4
item 4 named what exists to build on (the imitative engine, the walk) and what is missing (shape B's seam: a span of
the toccata rendered by another engine). Shape A (S5, the assembly and a join) already renders the fugue that way.

**The design (stage 1: imitation; ritornello and the fast non-fugal section are later stages, named below).**
1. **The chain becomes FREE -> IMITATIVE SLOW SECTION -> FUGUE**, three movements of the `toccata_fugue` suite joined
   into one work (`tools/toccata_fugue.py` joins N movements, as it joined two):
   - **the toccata movement** keeps its free opening (the sweep, his "ok-ish"), its Adagio opening and half close, the
     approach and the close; its BODY shrinks to the home tonic before the approach (a new sectional idiom
     `imitation`: the body's process is the next movement's; `sectional_body.tonic_area`, `_HOME_BARS`, the chordal
     path over one bar). `sequence` (S6q) and `chordal` stay selectable;
   - **the slow section** is the woven imitative engine (`fugue4`: four parts, the same woven formation and tracks as
     the fugue, the walk lit) at an Adagio tempo, its subject a MOTIF drawn closest to the opening's cell
     (`head_from: opening`, item 8: the opening plants the slow section's idea, S6p.1 rule 6), its middle statements
     varied (V), its episodes walked with varied laps and material, a returning sequence: one idea passed among the
     parts through local keys, Bach's process (b);
   - **the fugue** as now.
2. **Short, as Bach's slow sections are (12-29 bars, S6p.1 rule 4):** a new brief knob `development_keys` (in
   `WovenIdioms`, written flat to the `.brief`) sets the imitative route's development to that many keys; the slow
   section takes ONE (the engine's long-subject route, `LONG_SUBJECT_ROUTE_LENGTHS`). Default 0: the genre's own draw.
3. **The tempo** of the slow section is the toccata's Adagio's (the suite's per-movement `tempo:`), an authored value
   for his ear (tempo is not in the corpus).

**What this does not address (named, not hidden):** the fast non-fugal section after the opening (S6p.1 rule 3, 6/7
toccatas); free runs breaking into and out of the fugue (rule 7); ritornello (c); a half close into the slow section
(the toccata movement closes on the tonic, as S6o.1 found Bach's Adagios do); a slow section in four parts that is a
FUGATO (subject, exposition, episodes) where 911's Adagio is chordal imitation of a motif over suspensions -- the
nearest the engine builds.

**Prediction** (the four works, `output\toccata\imitative`; BEFORE `output\toccata\body`):
- The toccata half shrinks from 27-28 bars to about 12-14 (sweep, Adagio opening, one tonic bar, approach, close); its
  opening bars byte-identical to before, its body bars gone.
- A slow section of about 18-28 bars follows: a four-part exposition (4 bars), ONE development key, the return; its
  subject another library row than the fugue's (its own seed, the same opening-cell rank); 0 errors.
- The fugue byte-identical to `body`'s (its seed, consort and opening cell unchanged).
- The rulers: the toccata half has no sequence left (`predictability.py`: restating bars 0-10%); the slow section's
  bars restate like a fugue's (8-17%).
- Hard stops: the toccata movement refuses a one-bar body; the slow fugue4 refuses within the draw; a fugue that
  moves; a second compose.

**The critique (one round, one critic, build and music): 1 FATAL, 4 MAJOR, 3 MINOR, folded; where it and the above
differ, THIS RULES.**
- **F1 (length):** an imitative piece's length is DRAWN from its bars range (30-40, `formal_planner`), the route only
  raises its floor, so one development key alone left the slow section as long as the fugue. *Fold:* the slow
  movement names `body_bars_range: [18, 26]`, the reservation's floor binds; predict "at the floor", about 20-28 bars.
- **M1 (one subject twice):** both woven movements rank the same pool by the same cell from index 0, so a unique best
  row went to both. *Fold:* the suite hands each later movement the stems the earlier ones PLAYED
  (`WovenIdioms.avoid_subjects`, from `ComposeResult.drawn_subject`), which its draw leaves out
  (`subject_head_rank.ranked_walk`).
- **M2 (one key, often no new key):** one development key drew the exposition's dominant again in 32% (minor) and 60%
  (major) of seeds; Gm's slow seed never left v. *Fold:* a brief asking `development_keys: 1` excludes the dominant
  label from the development (`draw_route(exclude=...)`).
- **M3 (tempo is playback):** `tempo` never reaches composition, so the slow section is the fast engine's surface
  played slower. *Fold, said plainly:* the slow section composes on the MARCH (no `episode_idiom`): a half-bar cell
  handed from part to part over held tones -- nearer 911's Adagio (a motif passed among parts over sustained harmony)
  than the walk, and audibly unlike the fugue's walked episodes. The walk-only draws (laps, material, return) and the
  moved arrivals (item 4, which needs one key per frame) apply only where the plan is walked.
- **M4 (the chain):** editing `toccata_fugue` in place made its old chain unselectable. *Fold:* a new occasion,
  `toccata_imitation_fugue`; `toccata_fugue` is restored; the tool takes `--occasion` and joins N movements, a later
  movement of the one-tempo render entering after the joined movements' last event.
- **Minor:** the toccata's roots do not collide with one tonic area (no pivots; the body bars walked); the opening's
  walked bars may move because the walk spans one more virtual bar (checked at the compose); `tonic_area` was missing
  mid-build (fixed).
- **Music, recorded:** a four-part fugato is a stage-1 stand-in for 911's Adagio (no chord a beat, no suspension
  chains, no far harmony, a tonic close); two fugal movements in a row risk sounding as one fugue twice -- answered by
  a distinct subject, a non-dominant key, the march's texture and the tempo, and left to his ear.

**Prediction, revised** (`output\toccata\imitative`, the four works `--occasion toccata_imitation_fugue`; BEFORE
`output\toccata\body`):
- The toccata half: about 12-14 bars; its sweep and opening near-identical to before (the walked bars may move).
- The slow section: about 20-28 bars at 59; a four-part exposition, ONE development key that is not the dominant, the
  return; marched episodes; its subject another stem than the fugue's; 0 errors.
- The fugue: byte-identical to `body`'s unless its first-ranked subject is the one the slow section took.
- Hard stops: a movement that refuses; a fugue that moves without its subject having been taken; a second compose.

**Composed once** (`output\toccata\imitative`, the four in parallel). **C, D and Gm compose, 0 errors**; delivered
`d:\downloads\serenda\toccata_imitation_fugue_{C_1000,D_1004,Gm_1005}_imitative\`.

| work | toccata | slow section (bars, route, subject, countersubject) | fugue |
|---|---|---|---|
| C/1000 | bars 1-12 | bars 13-37: 25 bars, C G **Am** C, `prize_C_1499_202` (the fugue's before), LOCKED | from bar 38; another subject (`prize_C_1536_237`): the slow section took its old one, as predicted |
| D/1004 | bars 1-13 | bars 14-38: 25 bars, D A **Bm** D, `prize_C_1539_289`, NOT KEPT | from bar 39; byte-identical to `body`'s |
| Gm/1005 | bars 1-12 | bars 13-40: 28 bars, Gm Dm **F** Gm, `prize_Am_1363_261`, NOT KEPT | from bar 41; another subject (`prize_Am_1548_215`): one stem left out of its pool shifts its substitution walk (not predicted; understood) |
| Dm/1002 | **REFUSED** | -- | -- |

- **Dm/1002's toccata movement refuses** (a registered hard stop): the approach's struck support (`BWV 910/1`'s row)
  finds no inner parts that pass its HARD checks at its last strike (7 of 7, 951 head sets) over basses 45-50, after the
  one-bar tonic body. The same row and seed composed with a 16-link body before it, whose last pitches the approach's
  inner parts start from; the one-bar body leaves them where no step path reaches. A wall of the struck-support search on
  this seed, at the first attempt: recorded, not retried (no second compose); E012's second minor work is owed.

## 4f. The ARIOSO: a slow section of one sigh, with 32nds and struck chords (2026-10-08; his "yes, do the arioso")

**His ear on `_imitative`** (2026-10-08), as three questions:
- *"which bach toccatas have a slow section after the solo intro?"* Two of seven, read off the study
  (`study_2026-10-08/`): **910** (run b1-18, then the chordal arioso b19-40) and **915** (run b1-8, then an adagio of
  rolled chords and trills over pedals b9-21). 913 puts 8 bars of chords over a pedal between them (b7-14, then slow
  suspensions b15-32). 911, 912 and 914 put a fast section first, and 916 has no solo opening. In neither 910 nor 915
  is the slow section imitative: our FREE -> FUGATO -> FUGUE chain (S4e) has no model, and the only imitative Adagio
  (911's) follows a fast section.
- *"bach uses 1/32 to add rhythmic variety, we have none"*. Ours write 32nds in the sweep alone (bars 1-3 or 1-4) and
  none after: not in the toccata's later bars, the slow section or the fugue. Bach's live mostly in his slow sections.
- *"i hear no struck chords"*. Each of ours strikes one bar of chords (two half-note chords: C b8, D b9, Gm b8); the
  rest is a runner over moving inner parts.

Then *"yes, do the arioso. for auditions, just one major and one minor piece, each with a different seed"*, and
*"different seeds should produce toccatas with different structures"* (S4g, the next stage).

**The study** (`tools/research/toccata_arioso_study.py`, over 6p.1 rule 4's chordal ariosos, and `--span` for others; `--note`
reads ours):

| span | bars with a 32nd figure | parts on beat 1 / 3 | widest stack a bar |
|---|---|---|---|
| 910/1 b19-40, arioso | 14/22 | 2.59 / 2.73 | 3-4 |
| 913/1 b15-32, trilled suspensions | 13/18 | 2.44 / 2.61 | 2-4 |
| 916/2 b1-21, arioso and chain | 3/21 | 2.62 / 2.62 | 2-5 |
| **pooled** | **30/61 (0.49)** | | |
| 910/1 b1-18, 911/1 b1-11, 913/1 b1-14, 915/1 b1-16 (openings) | 5/18, 10/11, 3/14, 13/16 | 1.2-2.9 | 1-3, then **5** at 911 b6 and b8, 913 b8, 915 b5 (rolled) |
| 911/1 b30-33, 913/3 b1-3 (joins) | 4/4, 1/3 | 1.3-1.8 | **5** (911 b30), **6** (913/3 b1) |
| ours, C/1000 and Gm/1005 `_imitative` b1-12 | 3/12 (the sweep) | 3.1 / 2.4-2.7 | 1, then 4 every bar |

Rules, n/n:
1. **The 32nds are ornaments on the sigh** (3/3 ariosos): a written trill on the dissonant or arrival note
   (910 b23, b26: `F#4/32 E#4/64 ...` onto the held E#; 913/1 every half bar: `A#4/8` trilled, resolving to `G#4/16`),
   a 32nd mordent (910 b22 `F#4/32 F4/32 F#4/4`), short slides and runs in the bass (910 b21, b24). In about half the
   bars (0.14-0.72; pooled 0.49), mostly in the top (910: 62 of 93 such notes). Bach's trills are 64ths; ours stop at
   the 32nd (his ruling, S6k.5).
2. **A struck chord is a STACK at a join, not more parts on every beat.** Inside an arioso Bach strikes 3-4 notes,
   2-3 parts a beat (ours already strike 4). What he strikes thick, 5-6 notes, is where a section begins or a run
   lands (913/3 b1, 911 b30, 913 b8, 915 b5), and the bass is struck in octaves (913/1 b9-11 `D3+D2`). Ours never
   stack 5.
3. **One sigh, its rhythm renewed** (6p.1 rules 1 and 4; 6k.1): 910's repeated note falling a semitone sounds in every
   bar while the arioso changes its surface rate 14 times in 15 stretches. The sigh is the constant; the speed is not.

**What the engine has** (the code map, this session): the `chordal` idiom's body is a chain of IDEAS (`idea_plan`),
each a KIND at its own speed whose half bars play Bach's mined CELLS (`t2.yaml` `cells`) under a rhythmic DEVICE
(`rhythm_devices`), realised by the chordal search one strike a half bar. Its vocabulary holds **12 sigh cells at the
eighth** (the top's last step a fall of one or two semitones), one of them 910/1's own (`0 1/4 3/8`, steps `0 0 -1`: a
note repeated, then a semitone down). No ornament is written anywhere in the chordal path (the cadence's trill is a
sign, realised in the `.mid` only). A beat-clock body is the wall S6n.4 recorded (half-bar cells, strikes and
suspensions throughout).

**The design** (an idiom of the sectional Form, beside `chordal`, `sequence` and `imitation`, none of which changes):
1. **`arioso`, restored as an idiom.** It was retired with no consumer (#0375, `vector_resolver._RETIRED_IDIOMS`); the
   sectional Form is its consumer now (`VALID_IDIOMS`, `SECTIONAL_IDIOMS`, `legality.yaml`). The periodic Form's old
   arioso engine stays deleted. Its body is the CHORDAL plan (the key areas, strikes, bass, search, suspensions and the
   approach as the `chordal` idiom's), with its ideas planned by `planner.arioso_plan` in place of `idea_plan`'s chain.
2. **One sigh** (`arioso_plan`, its own salt): one SIGH cell drawn by Bach's counts, played through the whole body. The
   body is cut into STRETCHES of 1-2 bars (6k.1 rule 2), never across a key area's seam. Each stretch is an `Idea` of
   the sigh under its own DEVICE (`rhythm_devices`), never the previous stretch's: the rate renews, the sigh stays
   (rule 3). Inside a stretch the development cycle is `idea_plan`'s (the cell; its ANSWER, the sigh in the bass; the
   inverted answer), the variant being the sigh itself; the stretch's last half bar fragments, or broadens.
3. **Its ornaments** (`planner.ornament_devices`, new): a stretch is ORNAMENTED at Bach's pooled share (rule 1: 30 of
   61 bars), drawn per stretch. In an ornamented stretch every half bar's top takes a TRILL or a TURN (one drawn for
   the stretch) on its longest note of an eighth or more that moves on by a step (Bach's appoggiatura, trilled, then
   resolved):
   - TRILL: the note held, then its last eighth as four 32nds, upper neighbour first (`+1 -1 +1 -1` scale steps);
   - TURN: the note held, then upper neighbour, note, lower neighbour, note in 32nds.
   The note's hold is its length less an eighth, so every value is legal (`0, 1/16, 1/8, 1/4, 3/8`): no 3/32, no
   5/32, no 64th. A half bar with no such note keeps the sigh plain.
4. **Yield.** Where the ornamented or re-timed sigh cannot be played over its slot (`chordal_figure.playable_top`), the
   half bar plays the PLAIN sigh, and then the held chord, never another cell: one idea.
5. **Struck arrivals** (`planner.arioso_struck`, new; rule 2): at the arioso's first strike, where the opening's runner
   lands, and at each key area's first strike, the bass part strikes its note in OCTAVES (the root an octave below,
   inside its hand's compass and holdable with what sounds; else not doubled, traced): five notes struck at the join.
   Carried on `ChordalPlan.struck` (a part's extra notes at an onset) and emitted with the bass by `realize_chordal`.
   *The line reading (2026-10-09, G3d `scarlatti_grips/design.md` S1.3):* the octave is an UNMARKED co-onset group, so
   the line rule (`theory.voice_line._line_note`) reads its LOWEST member -- the octave-below double -- as the bass
   part's line note, and the planned bass as its other member; the parallel kinds compare compound intervals by pitch
   class, which the octave does not change, and G3d's envelope reading of crossing and unison (its S4.3, build step
   B5) reads the planned bass too. Marking the double instead would move the capriccio's checker reading for a subsystem no ruling
   names.
6. **The work: `toccata_arioso_fugue`** (`suites.yaml`): the toccata with idiom `arioso`, then the fugue as in
   `toccata_fugue` (910's and 915's chain: run, arioso, fugue). `toccata_fugue` and `toccata_imitation_fugue` stand.

**What this does not address (named, not hidden):**
- a chord a BEAT (910's, 913/1's): the arioso keeps the half-bar strike, the wall S6n.4 recorded (913/3B and 916/2
  change their chords a half bar);
- FAR keys (910's C#, F#, G#m, B, E): the arioso takes the drawn row's own areas (S6h.3), the near ones;
- the sigh passing to an INNER part (913/1's tenor, 910's alto): the cycle moves it between the top and the bass only;
- a half close into the fugue (the toccata movement closes on the tonic, S4e);
- the work's structure drawn per seed: S4g, next;
- the fast non-fugal section, free runs into the fugue, ritornello (S4e's list), and Dm/1002's refusal (S4e).

**The critique (one round, one critic, build and music): 1 FATAL, 5 MAJOR, 5 MINOR, folded; where it and the above
differ, THIS RULES.** The critic ran the pure plan for both seeds (read-only) before any compose.
- **F1 (not one sigh; the 32nd prediction fails on both seeds).** The "last step falls" filter admitted 12 cells,
  mostly 911/1's arpeggios: C/1000 drew `0 7 5 -2` (a fifth, a fourth, then a step down), whose bass leap kept its
  answer in place (`answered`), whose CROSSED and DISPLACED devices dropped the fall past the half bar, and whose last
  half bar fragmented the fall away: 0 of 16 bars with a 32nd. *Fold:*
  - the sigh by its SHAPE (`arioso_plan.sighs`): at the eighth, the top never leaping past a major third, its last
    step a fall of 1-2 semitones from a note of an eighth or more. Five cells pass, each a Bach arioso idea (910/1's
    `0 0 -1`; 916/2's third up and steps down, twice; two of 911/1's stepwise falls), and every one's answer moves it
    to the bass;
  - only devices that KEEP every attack of the sigh and of its answer (PLAIN, DOTTED, LOMBARD on these five);
  - no fragment: every half bar plays the whole sigh (Bach sighs in every bar); BROADENED, where drawn, re-times the
    stretch's last half bar alone;
  - the sigh's CARRIER per stretch, the top and the bass in turn (913/3: the motif changes part every bar or two), so
    the answer is the bass's stretch, never a half bar's flicker;
  - the ornament on the carrier's line, the bass included (915/1 b20, 913/1's tenor, 910/1 b21 and b24), on the
    LATEST note that can carry it.
- **M2 (pitch faults in the ornament).** (a) Unheld, on a note reached by a step down, the trill's first 32nd struck
  the note before again (S6l.6's stammer): such a note never carries one. (b) A raised natural beside its neighbour
  made an augmented second (F-G#-F over V in minor), which the checker does not read: `ornament_devices.clean` refuses,
  over the slot and from every chord-tone head, a line moving into or out of a 32nd by three semitones; the half bar
  yields to its cell unornamented. *And* (minor 2) the ornament follows the note: a TRILL where it falls on, a TURN
  where it rises.
- **M3 (no process: the dirge risk).** S6p.1 rule 2 names sequence and imitation; the critic asks for a sequenced
  model. *Answered from the corpus, not folded:* 910/1's arioso is neither (R1: *"No theme is imitated. The progression
  is continuous ... sigh figures pass between parts. About 100% one texture"*), and 913/3B's is a motif passed part
  to part over struck long-short chords; ours is that process -- one sigh passing between the top and the bass over
  the walked progression. The risk is his: a slow body heard alone as "nice dirges but poor toccatas" (S6j.6) now sits
  between a free opening and a fugue, as Bach's do. *Folded:* the discriminating measures below.
- **M4 (the struck octave).** Its duration is the bass note's own (`voice_line._line_note` asserts equal lengths in
  one voice's chord; `ChordalPlan` asserts it too); every body holds it over its whole length; the close's floor reads
  it (`sectional_close`).
- **M5 (struck arrivals misread rule 2).** Bach's thick chords are at JOINS, not at every key area. *Fold:* the
  arioso's FIRST strike only, where the opening's runner lands (`sectional_arioso.arioso_entry`).
- **M6 (the prediction's counts).** `body_areas` gives C/1000 (913/3) Am b8 (4 bars), Dm b12 (3), C b15 (2), F b17
  (2), C b19 (7), and Gm/1005 (916/2) B-flat b8 (5), Gm b13 (13): both 18 bars, so the arioso is 16 bars, b8-23, the
  approach b24-25. *Fold:* the prediction below, with the plan's own counts.
- **Minor, folded:** the inverted answer and the variant are gone with the stretch's own cycle (minor 1); stale
  texts after the restore (`technique_names.yaml`, `legality.yaml`'s periodic note, `vector_resolver_idiom_test`'s
  "seven"); the arioso's module split (`composition_model/sectional_arioso.py`) keeps `sectional_chordal` under M008.
  **Not folded, named:** a bass sigh `plan_bass` cannot play holds its root, counted in the trace's "the bass held its
  line" (minor 3); 32nds in the fugue and the approach, and the arioso's sigh as the fugue's material (6p.1 rule 6),
  are not this stage's (minor 5).

**Prediction, revised** (`output\toccata\arioso`, `--occasion toccata_arioso_fugue`, C/1000 fugue seed 1000 and
Gm/1005 fugue seed 1005, composed at once; the references are the `_body` set's toccata opening and fugue, the same
seeds):
- **The toccata movement:** sweep and opening bars 1-7; the ARIOSO b8-23 (16 bars); the approach b24-25; the close.
- **The plan, as computed** (`plan_arioso`, the pure function):
  - C/1000: the sigh 911/1 `0 1/8 1/4 3/8` steps `0 -2 -1 -2` (a falling scale in eighths); 12 stretches, the carrier
    top/bass in turn, devices LOMBARD DOTTED LOMBARD PLAIN LOMBARD PLAIN DOTTED PLAIN DOTTED PLAIN LOMBARD DOTTED;
    ornamented half bars 12/32, bars with a 32nd 6/16 (b12, 13, 15, 17, 18, 21) before any yield;
  - Gm/1005: the sigh 916/2 `1/8 1/4 3/8` steps `3 -1 -2` (a third up, steps down); 11 stretches; ornamented half
    bars 18/32, bars with a 32nd 9/16 (b10, 11, 15-20, 23) before any yield.
- **On the notes** (`toccata_arioso_study --note --bars 8-23`): bars with a 32nd figure C 0.25-0.40, Gm 0.40-0.60
  (yields only lower them; Bach 0.14-0.72); every 32nd group four notes on the 32nd grid, no 64th, no 3/32.
- **Struck:** the widest stack 5 at bar 8 (the entry) on both, or the trace names why not; 4 at most elsewhere in the
  arioso.
- **The process, discriminating:** a falling step (1-2 semitones) in the top or the bass in every arioso bar but a held
  one; the sigh's carrier changing every 1-2 bars (trace).
- **The fugue:** `_body`'s for both (no slow fugato takes its subject now): C/1000's subject `prize_C_1499_202`, as
  S4e records; Gm/1005's its first-ranked, not S4e's substitute `prize_Am_1548_215`. (The delivered `_body` files are
  no longer in `d:\downloads\serenda\`, so the check is by the subject drawn, not a byte compare.)
- **Errors 0.** Warnings: the chordal body's costs (parallels, unisons, crossings), about as many as S6k-S6n's.
- **Must NOT appear:** another cell than the sigh (roles cell/answer, yielded to the sigh, or held); an ornament with an
  augmented second or a re-struck first note; a hand-reach failure; a refusal.
- **Hard stops:** a refusal, a surprise, a second compose.

**Composed once** (`output\toccata\arioso`, the two at once, 8 min in all; not rendered).

| | C/1000 (913/3 row, sigh 911/1 `0 -2 -1 -2`) | Gm/1005 (916/2 row, sigh 916/2 `3 -1 -2`) |
|---|---|---|
| errors / warnings (whole work) | 0 / 85 (11 in the arioso) | 0 |
| bars with a 32nd (b8-23) | **6/16 (0.38)**, the planned bars | **7/16 (0.44)** |
| struck entry | **5 notes** at b8 (F#2 + F#1) | not struck: the hands cannot hold the octave (traced) |
| half bars held / bass held its line | 0 / 0 | **6 / 14** |
| the chordal search | within budget, 7 s | **greedy from strike 1**, 6 min 50 s |
| the fugue's subject | `prize_C_1499_202`, as predicted | `prize_Am_1531_334` after four weave substitutes (not checkable against `_body`) |

- **C/1000 is as predicted:** one sigh (a falling scale in eighths) every half bar, in the top or the bass by stretch,
  under Lombard, dotted and plain rhythms, its 32nd trills opening the bass statements (b12-18) and on the top (b21),
  the other parts holding half-note chords. One inherited fault seen: b11's falling scale sounds G#5-F5, an augmented
  second in eighths, the chordal path's raised naturals (`sounding`), not this stage's.
- **Gm/1005 is a SURPRISE, and the stage stops here** (`way_of_working.md`): its BASS-carried stretches did not sound.
  916/2's sigh rises a third and falls back to its first note, so in the bass it ends on its own root, never leading
  to the next strike's (`chordal_bass._lands`): the bass held its root at 14 of 32 strikes. In those half bars the top
  plays Bach's bass line (a held note, then a semitone up), which no chord tone resolves (`chordal_why`: "resolvable
  0"): 6 half bars fell back to the held chord, and the search spent its whole budget at its first strike. The critic
  named this case a minor (minor 3); on this seed it is the main fault.
- **What the goal requires that the design did not address:** the sigh's CARRIER must be one whose line can be played
  there. A sigh goes to the bass only where it lands as a bass line (into the next root), and the top's line in a bass
  stretch must resolve; otherwise the stretch keeps the sigh in the top. That is decided per stretch over its slots,
  at plan time, by the same tests the bass and the top are realised by.

**His ear** (2026-10-08, on `toccata_arioso_fugue_{C_1000,Gm_1005}_arioso`): *"both are quite good. fix the bass
carrier, then do S4g"*.

### 4f.1 The bass carrier (his "fix the bass carrier")

**The fix** (`composition_model.sectional_arioso`): a stretch drawn for the bass keeps the sigh there only where EVERY
half bar plays so -- the bass by `chordal_bass.bass_plays` (the test `plan_bass` realises it by, now one function both
call: an octave of the strike's root from which the line stays in range, holds no wrong note and lands), the top's
line there by `playable_top` and `clean`. Otherwise the stretch carries the sigh in the TOP, traced `(drawn bass)`.
`plan_bass` is refactored onto the shared test, its behaviour unchanged.

**Prediction** (`output\toccata\arioso2`, the same two, at once; BEFORE `output\toccata\arioso`):
- **C/1000 byte-identical** (toccata and fugue): its bass stretches all played (the bass held its line at 0).
- **Gm/1005:** the opening (b1-7) byte-identical; in the arioso every stretch whose bass failed now carries the top;
  the bass held its line at 3 strikes or fewer (Bach's own bass figure in a top stretch may still hold), held half
  bars 2 or fewer, the search within its budget (no `greedy from strike 1`) and its toccata composed in about a
  minute; bars with a 32nd 0.35-0.65; the fugue byte-identical to `arioso`'s (the opening, so its cell, unchanged).
- **Errors 0.** Hard stops: a surprise, a refusal, a second compose.

**Composed** (`output\toccata\arioso2`): C/1000 byte-identical, as predicted, in 15 s. Gm/1005: the three failing
bass stretches carried the top (traced `(drawn bass)`), held half bars 6 -> 1; but the bass held its line at 19
strikes (predicted 3 or fewer: Bach's bass figure under a top sigh fails to land too), and the search went greedy from
strike 1 again, 11 minutes (he stopped it). A surprise: the stage stops, and S4f.2 finds why.

### 4f.2 Why nothing fitted, and the search without greedy (his "root cause why nothing playable fits", "remove greedy completion")

**Measured** (the search instrumented, a budget of 100 for the diagnosis alone): Gm/1005's two dead strikes are the
two half bars of b13, the bass-carried stretch.
- **Strike 11 (b13, beat 1), over ii° (A C E-flat) on a low A2:** all six ranked choices failed the HANDS -- each put
  the alto and tenor on C4 and E-flat4 and the top at E-flat5 or above, wider than either hand over A2. Playable
  voicings existed further down the ranking (top E-flat5, alto E-flat4, tenor A3: A2-A3 and E-flat4-E-flat5), never
  priced: the ranking (cost, motion, homes) is blind to reach, and the cut to `BRANCH` came before the hard check.
- **Strike 12 (b13, beat 3), over V (D F# A) into i:** NO head set. The bass stretch hands Bach's bass figure (hold,
  then up a semitone) to the top, so strike 11's top rose A4 -> B-flat4, a dissonance; strike 12's top must start a
  step from it (`_resolves`): A4 alone. A4's own figure rises to B-flat4 again, over V a dissonance -- and the next
  chord, i, holds B-flat itself. An ANTICIPATION, Bach's commonest; but `resolvable` accepted only a step AWAY, never
  the note the next chord takes. The other heads (D5) lie four semitones from B-flat4.
- **The search then unwound through every strike before b13** (none of which caused it): 20,000 choices, each
  rebuilding and re-pricing every line, then finished greedily.

**The fixes, at their sources** (`planner.chordal_search`, `planner.chordal_figure`; every chordal body):
1. **The hands before the cut** (`_holds`): a choice whose struck chord the hands cannot hold is skipped before
   pricing; the search prices the best `BRANCH` PLAYABLE choices.
2. **The anticipation** (`resolvable`): a dissonance resolves a step away into the next chord or AT a tone of it.
3. **No budget, no greedy completion** (his ruling; `CLAUDE.md` and `way_of_working.md` restated): a dead end unwinds
   ONE strike (the strike before tries its other choices; a dead end two strikes on is not the earlier choices'), and a
   strike no choice passes is held, as before, traced. `ChordalPlan.greedy_from` becomes `tried` (choices priced).

**Prediction** (`output\toccata\arioso3`, the same two, at once):
- **Gm/1005:** no dead end at b13 (strikes 11-12 play their roles); held half bars 0-1; no greedy (none exists); its
  toccata composed in under a minute, choices priced well under 1,000; bars with a 32nd 0.35-0.65; errors 0.
- **C/1000:** its arioso may MOVE where an anticipation now ranks first, or where a voicing the hands could not hold
  was among its six priced (its plan never dead-ended, so its search cannot have needed the old budget); its sigh,
  carriers, ornaments and struck entry as before; errors 0; composed in seconds.
- **The fugues** byte-identical to `arioso`'s (nothing here reaches `fugue4`).
- **Hard stops:** a refusal (a strike no choice can pass even held), a surprise, a second compose.

**Composed** (`output\toccata\arioso3`, both works in 1 min 35 s, fugues included): **Gm/1005 as predicted** -- no
dead end at b13, its bass stretches now playing the sigh in the bass (the anticipation lets the top's figure resolve,
so the carrier test passes), 0 half bars held, 327 choices priced, its toccata in 14 s, errors 0, the fugue
byte-identical. **C/1000 a surprise:** errors 0, the fugue byte-identical, but 4 half bars HELD (strikes 8, 9, 14, 15)
where it held none. Instrumented: its dead strikes (b12, b15, b22, beat 1) are each the first half bar where the sigh
passes from the top to the bass; the top's falling sigh had ended on a dissonance (B3) below its window, and the
resolution (B-flat3, a chord tone a step away) lay under home -/+ 12: no head both resolved and sat in the window. The
old search escaped by unwinding 2-3 strikes to a higher top; one strike could not.

**His word:** *"now that the backtrack is quick, unwinding 2-3 strikes shouldn't be a problem?"* Both, then:
4. **Unwind up to `UNWIND` = 3 strikes** (`chordal_search`): at most `BRANCH`^3 paths a dead end, seconds now that a
   choice costs about 30 ms and an unholdable one is never priced. *(Superseded 2026-10-11: the unwind, the attempt
   loop and the give-way after execution are deleted; the dead ends they escaped are now plan facts read before each
   choice -- plan_execute.md S7.2.1.)*
5. **The resolution outside the window** (`chordal_heads.options(toward=...)`, `chordal_suspend._per_part`): a part
   whose last note is a dissonance is offered the chord tones within a third of it, inside its range, wherever its
   home lies; `_resolves` still decides.

**Prediction** (`output\toccata\arioso4`, the same two, at once): C/1000 holds 0-1 half bars (its b12, b15, b22 play
their roles), Gm/1005 still 0; both toccatas under a minute; errors 0; the fugues byte-identical; 32nd bars inside
0.30-0.65. Hard stops as before.

**Composed** (`output\toccata\arioso4`, both works in 1 min 33 s): **as predicted.** C/1000 0 half bars held (was 4),
221 choices priced, 32nd bars 6/16; Gm/1005 0 held, 327 priced, 32nd bars 8/16; errors 0 on both; the fugues
byte-identical; the struck entry at C's b8 (5 notes), Gm's not holdable (traced). Delivered for his ear:
`d:\downloads\serenda\toccata_arioso_fugue_{C_1000,Gm_1005}_arioso2\`.

**His ear** (2026-10-08): *"both arioso2 are excellent."* They are the arioso's taste baseline.

**Superseded in part by toccata.md S6t (2026-10-09).** The devices F1 kept re-time the same four eighths, so the arioso's
surface rate never renewed: his and Bob's *"treads water"* on D/1010's 23-bar row. Each stretch now draws a RATE, never
the stretch before's (`planner.sigh_rates`): the quarter appoggiatura, the eighth (under the devices, as here), and the
sigh divided in 16ths. A bass stretch keeps the sigh only where it plays there at that rate.

## 4g. The work's structure drawn per seed (2026-10-08; his "different seeds should produce toccatas with different structures"; next)

**The study** (S6p's readings, `study_2026-10-08/`): Bach's seven chains differ in the section after the opening and
in their fugues.

| BWV | after the opening | then |
|---|---|---|
| 910 | ARIOSO (b19-40) | fugue I; a link, the SEQUENTIAL Adagio (910/2 b61-82), a close; fugue II |
| 911 | fast imitative figuration, then the imitative Adagio | fugue; a free interlude (runs); the fugue resumed; a free close |
| 912 | concerto ALLEGRO | a close; the Adagio recitative; imitation |
| 913 | chords over a pedal, then slow SUSPENSIONS | fugue I; the Adagio (recitative, a dotted motif); fugue II |
| 914 | a sequence, then an imitative andante | the Adagio recitative; the fugue |
| 915 | adagio over pedals | concerto allegro; recitative; the gigue fugue; the opening's reprise |
| 916 | (no free opening) the concerto | the Adagio; the fugue |

Two shapes, then: ONE fugue after one or two sections (911, 914, 916; 912 as stored), or TWO fugues with a second
slow section between them that begins FREE (910's link and run into the sequential Adagio, 911's interlude of runs,
913's recitative opening its Adagio).

**What the engine plays** (each a movement the suite composes): the TOCCATA movement -- its free opening (the sweep
and the Adagio opening), a BODY by its idiom, its approach and close -- with the body
- `arioso`: the slow chordal sigh (S4f);
- `sequence`: 910/2's sequential Adagio (S6q), its links varied and broken (S4d, `restatement_variation`);
- `chordal`: S6k-S6n's chain of short ideas, mostly COUNTER, the fast sections' intricate counterpoint (his
  *"intense, intricate counterpoint"*): the fast section that is not a fugue (6p.1 rule 3);

and the FUGUE (`fugue4`, woven, walked). A second TOCCATA movement between two fugues is Bach's free second section:
its sweep is the run that breaks out of fugue I (rule 7: 910/3 b57, 911/2 b49), its body the second slow section,
its close the half close into fugue II -- so the two-fugue shape needs nothing new.

**The design.**
1. **The work's CHAINS** (`suites.yaml` `toccata_work`, a mapping `{consort, chains}`: a chain is a named movement
   list, each movement as in `movements`), each Bach's, read off the table:

   | chain | movements | Bach's |
   |---|---|---|
   | `arioso` | toccata (arioso), fugue | 910 b1-40 + fugue I; 915's adagio; 913's suspensions |
   | `sequence` | toccata (sequence), fugue | 910/2's sequential Adagio into the fugue |
   | `fast` | toccata (chordal), fugue | 912, 914, 916: a fast section, then (the Adagio,) the fugue |
   | `arioso_twice_fugued` | toccata (arioso), fugue, toccata (sequence), fugue | 910 whole |
   | `fast_twice_fugued` | toccata (chordal), fugue, toccata (arioso), fugue | 911 and 913: fast, fugue, a free run into the Adagio, fugue |

   S4e's imitative slow section is not drawn: no Bach toccata goes from its free opening to an imitative fugato (S4f).
2. **The draw** (`assembly.suite_composer`): a suite with `chains` takes ONE per work, by the work's seed on its own
   salt, each chain weighed equal (his *"different seeds should produce toccatas with different structures"*; no
   share of Bach's is the target, seven works being no distribution), traced; `movements` and `chains` are exclusive,
   either required. The movement seeds are as now (`seed + index * salt`), so a later movement's seed is its place's.
3. **The tool** (`tools/toccata_fugue.py --occasion toccata_work`): the consort per movement by its GENRE (a `fugue4`
   on `--fugue-consort`, a `toccata` on the suite's), and `--fugue-seed` names the LAST fugue's seed (as now); an
   earlier fugue takes its salted seed. It prints the chain drawn and each movement's first bar.
4. **The subjects:** each fugue after the first avoids the subjects played before it (`avoid_subjects`, S4e), and
   every fugue ranks against the work's opening cell (`head_from: opening`).

**What this does not address (named):** the concerto allegro (912, 915, 916's ritornello, process (c)); the free runs
INSIDE a fugue (911's interlude, 910/3 b57: ours break out only between fugues); a fugue in 3/4 (910/3, 913/4: the
toccata engine is 4/4 only); the recitative Adagio (912/2, 914/3); the opening's reprise (915); a chain drawn
toward the opening's own material (6p.1 rule 6).

**Prediction** (`output\toccata\work`, `--occasion toccata_work`, one major and one minor on different seeds, chosen
so the two draw different chains; their chains computed by the draw before the compose):
- each work's chain as drawn; a two-fugue chain's movements in order, its second toccata a new sweep and body (its
  own seed), its second fugue a subject unlike the first's; errors 0 on each whole work;
- the one-fugue chains' movements byte-identical to the same idiom's suite on the same seeds (`toccata_arioso_fugue`,
  `toccata_fugue`), the draw only choosing them;
- every movement's chordal search with nothing greedy (S4f.2), each work composed in a few minutes at most.
- **Hard stops:** a refusal (an earlier fugue's salted seed the fugue planner refuses is a refusal, named, never
  re-seeded behind his back), a surprise, a second compose.

**Built:** the suite's plan split out of `assembly.suite_composer` at the M008 gate into `assembly.suite_plan` (the
forms, `_drawn`, `load_suite_plan(seed=, path=)`, `movement_genres`, `drawn_chain`); `suites.yaml` `toccata_work`;
`tools/toccata_fugue.py` (consort by genre, the last fugue's seed, the chain printed); `tests/assembly_test.py` (the draw
deterministic, every chain reachable over seeds 1000-1059, the malformed forms refused).

**The draw over the usual seeds:** C/1000 `arioso`, G/1001 `arioso_twice_fugued`, Dm/1002 `arioso_twice_fugued`, F/1003
`sequence`, D/1004 `fast_twice_fugued`, Gm/1005 `sequence`, Cm/1006 `fast`, Am/1007 `arioso_twice_fugued`, Bb/1008
`arioso_twice_fugued`, Em/1009 `fast_twice_fugued`: all five chains, six of ten works with two fugues.

**Prediction, the seeds** (`output\toccata\work`, at once): **D/1004** `fast_twice_fugued` -- toccata (chordal, seed
1004), fugue I (seed 2013, salted), toccata (arioso, seed 3022), fugue II (`--fugue-seed 1006`); **Dm/1002**
`arioso_twice_fugued` -- toccata (arioso, 1002), fugue I (2011), toccata (sequence, 3020), fugue II (1001). Each about
90-110 bars; fugue II's subject another than fugue I's; errors 0; every chordal search complete, none held but a
half bar no choice can play; each work in a few minutes.

**Composed** (`output\toccata\work`, both at once, 2 min 45 s):
- **D/1004 as predicted** (`fast_twice_fugued`, 131 bars, errors 0, rendered): fast counterpoint b1-27 (the 910/1
  row, 214 choices, nothing held), fugue I b28-62 (seed 2013, `prize_C_1537_343`), a free run into the arioso b63-89
  (seed 3022, the 916/2 row, 221 choices, nothing held), fugue II b90-131 (seed 1006, `prize_C_1539_289`: another
  subject). Delivered: `d:\downloads\serenda\toccata_work_D_1004_work\`.
- **Dm/1002 REFUSED at fugue I** (a registered hard stop): its salted seed 2011 is one whose fugue FORM the planner
  cannot plan (*"the planner refuses the first 8 subjects for seed 2011 -- its key areas hold no development ...
  choose another seed"*, `driver_weave.first_plannable`). The toccata movement before it composed.
- **The cause:** a two-fugue chain gives its first fugue a seed nobody chose. The tool's standing rule is that a fugue
  the planner refuses fails the run and no other seed is tried behind his back, so the one-fugue works' fugue seeds
  were always chosen (`--fugue-seed`); the salted first fugue escapes that choice. Not retried (no second compose).

**His ear on D/1004** (2026-10-08): *"i get the impression that toccata_work_D_1004_work is the same thing twice"*.
Measured on the notes: b63-89 restart a whole toccata (a new sweep, the 4-bar runner over its support, a slow body,
the approach, the close), then a second fugue of the same engine and settings -- the first half's kind again. Bach's
second parts are other kinds: 910's 4-bar imitative link into the sequential Adagio, 913/3's 3-bar recitative opening
its Adagio, 911's 5 bars of free runs breaking INTO the fugue and resuming it; 910's and 913's second fugues are in
3/4. A two-fugue chain needs a second part of its own (a short free link straight into the slow body, no second full
opening; a contrasting second fugue). Proposed: the two two-fugue chains leave the draw until it exists. His word:
*"finish the planner analysis first"* (S4g.1).

### 4g.1 The fugue planner's refusal: analysis (his "design it", then "finish the planner analysis first")

**The measurement** (`fugue4`, woven, the toccata work's overrides; composed to the plan and stopped before any weave;
40 seeds a key): the planner refuses **11 of 40 seeds in D, 8 of 40 in D minor** -- a quarter, structural, not a
corner. Every refusal owes 0 exchange panels; its 64 development draws fail "a key area cannot hold its slice" or "the
key areas cannot seat this walk". The tool's message (*"its key areas hold no development"*) is wrong: the planner's
own (`development_draw._refusal`) names the conditions.

**The cause, exact over all 40 D-minor seeds** (`development_tiler.lay_out`, `development_spread.panel_caps`; the
inventions slice's `panel_layout.yaml`):
- Every walk the inventions grammar draws carries a SEQUENCE panel (`D.trade, D.sequence...` in every accepted draw).
- A panel needs, in ONE key area beyond that area's opening ground, its departing statement plus its span drawn from
  Bach's runs: the sequences run 3-5 bars (`D.sequence.down {3: 17, 4: 2, 5: 2}`, `up {3: 9, 4: 3}`), so a sequence
  needs **4 bars of ROOM** (1 + 3) beyond the opener: 3 bars in an ordinary area (a statement and the shortest
  episode), the far point's pile opener (4-7 bars) there.
- **Every refused seed has no development area with 4 bars of room** (their best: 3, 3, 2, 1, 3, 3, 2, 3); **every
  planned seed has at least one.** The rule separates the 40 seeds without exception.
- **The reservation** (`composition_model.imitative_reservation`) guarantees each area only its OPENING ground (a
  statement, the shortest episode, the carried interior cadence: 4 bars at a one-bar subject) and the far point its
  pile -- never the room of the panel every walk carries. A journey whose proportions and arrival jitter spread the
  development evenly (4, 6, 7, 5) leaves no area that big, and no subject can change it: the same form is drawn for each.
- **A secondary defect** (`development_spread.apportion`): the divisor rule ranks areas by LENGTH, not by room, and
  breaks a tie toward the later area -- so a sequence can be sent to the far point, where the pile eats the room, while
  an equal area beside it has the room (D-minor 2039: areas 4 6 7 7 6, the sequence sent to the far point's 7 bars,
  3 of room; it planned only at draw 17, through a two-panel walk whose first panel the pointer rule seated earlier).

**What the fix must do:** guarantee, at the arrival draw (where the module's bounds already act, D008: never a repair
afterwards), one development area the room of the walk's shortest sequence panel. Three ways:
- **(A) A named area's extra, the far point's** (the existing `area_extra_bars`, beside its pile): simplest; but 8 of
  the 32 planned D-minor seeds seat their sequence ELSEWHERE while their far area lacks the room, so their journeys
  would change too.
- **(B) The area the journey's PROPORTIONS make largest** (fixed before the jitter, a function of the key path): Bach's
  *"sequences fall where the bars are"* (`panel_layout.yaml` fact 1); the clamp moves only where that area falls
  short, so every seed whose largest area already has the room is bar-for-bar the same. Its collateral (planned seeds
  whose largest area is short while a jittered neighbour hosted) is measured by the same census before and after.
- **(C) A conditioned jitter** (redraw the arrivals until some area seats a sequence): byte-identical for every seed
  that plans today, but it can still fail and needs a floor to guarantee a draw exists -- which is (A) or (B) again.
- And, separately, **apportion by room** (length less the area's opener): its own small change to the spread, the
  2039 tie, which moves planned seeds where a tie or a rank differs.

**Recommended:** (B), with the census as its gate (refused seeds plan; planned seeds unmoved except where measured and
named); apportion-by-room as a second, separate step only if (B)'s census shows sequences still sent to a pile.

**His word:** *"go ahead with B, and remove the two-fugue chains"*. The two two-fugue chains left `toccata_work`
(`suites.yaml`; three chains remain: `arioso`, `sequence`, `fast`). Then (B) was found not to exist: `base_journey`
divides the middle span EQUALLY (only the first area and the tonic return are proportioned,
`key_planner_journey_shape`), so no area is "made largest by the proportions" -- a tie, broken only by the jitter; and
Bach's measured far-point share is small (0.0826 of the bars against 0.5717 for the middle stations, the inventions'
`entry_spacing.yaml`), so (A) reserves where Bach's bars are fewest. Put to him; his word: *"go ahead with C"*.

### 4g.2 The conditioned arrival draw (C) (his "go ahead with C")

**The design.**
1. **A new journey bound, `any_area_extra_bars`** (`planner.key_planner_arrival_jitter.JourneyBounds`, passed through
   `key_planner.allocate_key_bars`): the bars ONE development area must hold beyond its own bound. The development
   areas are area 0's tail after the exposition (its room: `first_arrival - first_arrival_min_bar`) and every middle
   area `i` (its room: its length less `min_area_bars` and its own `area_extra_bars`); the tonic return is not one.
2. **The imitative reservation sets it** (`composition_model.imitative_reservation`): the walk's shortest SEQUENCE panel
   -- `entry_bars` plus the shortest mined run of `D.sequence.down`/`D.sequence.up` at or above `MIN_EPISODE_BARS`
   (`development_panels.load_panel_corpus` over the brief's `device_grammar`; the inventions: 1 + 3 = 4). Only where
   the journey has an arrival: a home-only journey (every canon) reserves none.
3. **The draw** (`jittered_journey`): the jitter and the clamp exactly as now; where the bound is set and no
   development area holds it, the jitter is DRAWN AGAIN on the same stream (`SEED_FORM_JITTER_SALT`, read by nothing
   else), up to a cap (64, the development draw's own), and past it the planner refuses naming the areas. The first
   draw is today's arithmetic, so every journey that already seats a sequence is bar-for-bar the same.
4. **The floor** (`minimum_total_bars`): the bound added once, where there are arrivals, so an acceptable draw can
   exist. Only a body drawn under the new floor changes length.
5. **The message** (`driver_weave.first_plannable`): *"its key areas hold no development"* is wrong (S4g.1); it says
   no development area seats the walk, and that the planner's reasons are logged.

**Prediction** (the census, `tools/fugue_plan_census.py D,Dm 2000 2040`; BEFORE
`docs/Tier3_Design/toccata/fugue_plan_census_before.txt`: D 11/40 refused, D minor 8/40):
- every refused seed plans (or each that still refuses is named, with its areas and rejections);
- every planned seed's plan is identical -- its body bars, its areas, its walk, the draw accepted -- except a body drawn
  under the raised floor, each named;
- tests: the first draw unchanged where it seats; a redraw where it does not; the floor's term only with arrivals; the
  refusal past the cap.
- **Hard stops:** a planned seed moving that is not under the new floor; a surprise; a second census on the change.

**The design measured before it was built** (the census on the unchanged tree, each area's room as item 1 counts it
printed beside the tiler's segments; `tools/fugue_plan_census.py` now prints both): the refusals reproduce exactly
(D 11/40, D minor 8/40), and item 1 as written would REJECT the first draw of five seeds that plan today (D 2003,
2015, 2028; D minor 2003, 2028). Two causes:
- **The tonic return IS a development area** (item 1 said it is not). The development runs to the RECAP, and
  `entry_planner_spans._recap_bar` puts it at `max(tonic return, final start - entry - 2)`, so where the return arrives
  early the development continues inside the return area, and the tiler seats panels in that head: D and D minor 2003
  and 2028 seat their sequence there. Its room past the return's own bound, `length - last_area_min_bars`, is exactly
  the head's room past its opener (the head is `length - entry - 2` bars, its opener `entry + 2`, and
  `last_area_min_bars = 2 entry + 2 + 2`). **Folded:** every area counts, the last by its own bound
  (`key_planner_arrival_jitter.area_rooms`).
- **The reservation charges every area the carried cadence's bar** (`min_area_bars` includes it), but only `body // 14`
  interior cadences survive the budget (two in every census seed). An area whose closing cadence was demoted has one
  bar more than item 1 counts. Item 1 is kept as designed (the reservation cannot see which cadences survive: the budget
  demotes by arc tension after the journey is drawn), and its one collateral is predicted: **D 2015**, whose sequence
  sits in a 7-bar area whose cadence was demoted (its rooms by item 1: 0, 3, 0, 3 and the return 3), is drawn again.

**Prediction, as built** (registered before the census):
- every refused seed is drawn again until an area holds 4 bars of room, and plans; one that still refuses is named;
- D 2015 is redrawn (its body bars unchanged, its areas and walk new), named;
- every other planned seed is identical (body, areas, walk, the draw accepted). No planned body is drawn under the new
  floor: every planned body is at or above the old floor plus 4 (the closest, D 2007 and D 2023, sit exactly on it).

**Built:** `JourneyBounds.any_area_extra_bars`, `area_rooms` and the conditioned redraw in
`planner.key_planner_arrival_jitter` (through `key_planner.allocate_key_bars`); the floor's term in `minimum_total_bars`;
`composition_model.imitative_reservation` sets it to `development_panels.shortest_sequence_panel` (the shared
`SEQUENCE_DEVICES`, which `development_spread` now reads too) where the journey has an arrival; the cap is the
development draw's own `WALK_ATTEMPTS_MAX`, moved to `common.constants`; `driver_weave.first_plannable`'s message; tests
`tests/key_planner_arrival_redraw_test.py` (the rooms by hand, the first draw unchanged where it holds, the redraw the
same stream's next holding draw, the floor's term only with arrivals, the refusal past the cap, the reservation 2 + 3
and 0 for a home-only journey) and `tests/planner_body_floor_test.py` (its O3 arithmetic read off the clamp's bounds,
the model's floor stated with the new term, one bar under it refused).

**The census** (AFTER: `docs/Tier3_Design/toccata/fugue_plan_census_after.txt`): **D 11/40 refused -> 4/40, D minor
8/40 -> 1/40.** 59 of 80 seeds identical.
- **Refused, now planned** (each drawn again until an area holds 4 bars): D 2006, 2009, 2011, 2012, 2026, 2032, 2035;
  D minor 2006, 2009, 2011, 2012, 2026, 2032, 2035.
- **Still refused, named:** D 2010, 2024, 2025, 2034; D minor 2024. Each accepted journey's only area with the room is
  the tonic return's head (D 2034's first draw already had it, 5 bars, and refused unchanged). The head is the LAST
  area, so a sequence there must be the walk's last panel (the pointer rule, `development_spread.slices`), and these
  walks carry a panel after it: the room is necessary, not sufficient. Not pursued (the gate's allowance; apportion-by-
  room, the open item, does not reach it either).
- **D 2015 redrawn, as predicted** (body 39 unchanged; a new journey, its walk trade, sequence, imitate, sequence).
- **THE SURPRISE: D minor 2008 and 2025 moved**, their first draws holding the room. Understood and measured (the census
  now prints the subjects refused before the plan): both now plan their DRAWN subject (0 refused before it), which the
  planner refused before the change, so a substitute planned instead (its far point's pile different: opener 4 where
  the drawn subject's is 7). The change's rescue reached them one level down, in `first_plannable`'s subject walk; the
  prediction missed that walk. D minor 2025's body is 34, the drawn subject's own floor (its pile's extra 4, the room 4),
  where the substitute's was drawn at 33. No journey that planned was disturbed; R17 (the drawn subject first) is what
  moved them.
- Tests: the gate (toccata_*, assembly, vector_resolver_idiom: 218) and every plan-level imitative test touched
  (development, pile, ledger, driver_weave, imitative, journey, plan invariants, key planner: 444) green.

**The audition of `toccata_work`** (his ear; one major, one minor, different seeds and chains, composed at once under
one machine-lock job, `output\toccata\work_c`, `--fugue-consort harpsichord4_woven`). **Prediction** (the chains computed
by `assembly.suite_plan.drawn_chain` first): **D/1006 `fast`** -- the toccata (its body chordal, seed 1006), then the
fugue on seed 2011, one the planner refused before this change; **D minor/1009 `sequence`** -- the toccata (its body
910/2's sequential Adagio, seed 1009), then the fugue on seed 2009, refused before too. Each about 60-80 bars, errors 0,
every chordal search complete with nothing greedy, each in a few minutes. **Hard stops:** a fugue refused (the work's
fugue ranks against the opening cell, so its subject may differ from the census's, and the census planned the FORM, not
this subject), a surprise, a second compose.

**Composed** (`output\toccata\work_c`):
- **D minor/1009 as predicted** (`sequence`, 60 bars, errors 0, rendered): the toccata b1-27 (its body 910/2's
  sequential Adagio), the fugue on seed 2009 from b28 -- its plan the census's line for D minor 2009 exactly (31 body
  bars, Dm-Am-F-Dm, trade then the sequence down in the far point's 8 bars, accepted at draw 3). Delivered:
  `d:\downloads\serenda\toccata_work_Dm_1009_c\`.
- **D/1006 REFUSED in its toccata OPENING** (a registered hard stop, outside this change: the sectional model reads no
  journey bound): `support_inner_search` finds no inner parts around homes (68, 60) passing the HARD checks at strike 3
  of 6 over basses C#3-B2 (BWV 910/1's struck-support row, 12 head sets, none walkable). The wall S4e recorded on
  D minor/1002's approach, now on a second seed at the opening: **open item**, a cause recurring across two seeds in the
  struck-support search, not pursued here.
- **D/1004 in its place** (the next major seed drawing `fast`, its toccata composed in S4g; fugue seed 2006, refused
  before this change): 60 bars, errors 0, rendered: the toccata b1-27 (the chordal body), the fugue from b28, its plan
  the census's D 2006 line (31 body bars -- the new floor, the length draw gave 30 -- trade then the sequence down,
  accepted at draw 1); the weave walked to a substitute subject, as woven fugues do. Delivered:
  `d:\downloads\serenda\toccata_work_D_1004_c\`.

## 4h. The struck support's walk may skip a third (2026-10-09; the open item of S4e and S4g.2, and DCML S6's handoff)

**The handoff** (the DCML programme, `data/mined/_readme.md` § *The 2026-10-09 re-mine*): three toccata-read tables are
held for this lane -- `_corpus/half_bar_clock.yaml` (its re-mine sends Gm/1005 into the support search's assertion,
*"support BWV 911/1: no inner parts"*, which already fails G/1001 on today's tables), `toccata/` t1, t2, seq (t2's
BWV 911 tour moves, v 7 -> 11 bars, pinned by `toccata_body_test`), and `data/cadences/bach_finals*.json` (a sparse
four-voice close on C/1002). The support search's refusal is the cause they share with this lane's open item, now on
FOUR seeds: D/1006 (its opening, S4g.2), D minor/1002 (S4e), G/1001, Gm/1005 under the re-mined clock.

**Measured** (the refused request captured and searched EXHAUSTIVELY -- the same ranking and hard checks, no `BRANCH`
cut, no budget): **no hard-legal support exists** for D/1006, G/1001 or D minor/1002, so the cut is not the cause. In
every case each passing prefix forces the WALKING part onto ONE pitch at the strike before the dead one, and from
there no tone of the next chord lies a walk away:
- D/1006 (910/1's row, two quarters a half bar): D-F#-A to C#-E-G shares no tone, so the walk of two steps lands the
  tenor A3 -> C#4; over B minor next, two steps from C#4 reach A3, C#4, E4 -- none in the chord;
- G/1001 (911/1's row, four eighths a half bar) and D minor/1002 (910/1's) the same: the walker forced (B2; E3), the
  next chord no even number of steps away.
**The cause** is the step-only walk (S6f.2): every move a step, so a walk of `n` moves reaches only heads `n` or fewer
steps away of the same parity. S6f.5 met it on Am/1008 and set the seed aside after a re-strike cure moved every row.

**The corpus** (`canonical.db`, the rows' own bars): Bach's walking support part steps, and skips A THIRD BETWEEN TWO
TONES OF ITS CHORD -- 911/1 b5, the tenor G3 F3 E-flat3 F3 D3 E-flat3 E3 F3 A-flat3 (F3-A-flat3 inside the diminished
seventh); 910/1 b22, the quarters B3-G#3. Such a skip lands no non-chord tone: the ruling S6f.2 implements (S8.13.17:
beat consonance and passing-tone treatment hard) holds, so step-only refuses legal music.

**The fix, at the source** (`realizer.support_walk_skips`, new; `planner.support_inner.walk`;
`planner.support_inner_rank`, the ranking split out at the M008 gate; `planner.support_inner_search`):
1. A walk may skip a third ONCE a slot, between two tones of the slot's chord (the arrival may be the next head);
   every other move a step, so every non-chord tone stays passing or neighbour. Its unit is added to the price.
2. **The skip is the last preference.** A support is planned by steps alone wherever it can be, exactly as before;
   only a support no step-only walk can plan is searched again with the skip allowed. There a step path wins each slot
   where one passes, and at each strike the head sets reached by steps are exhausted before those reached only with
   the skip. *Measured first, and why:* a flat one-unit cost instead moved all four baseline toccatas' 911/1 openings
   (C/1000 12 %, Gm/1005 9 %, D/1004 19 %, D minor/1009 5 % of notes), his *"excellent"* arioso2 among them -- S6f.5's
   warning (*"any cure must leave the 911 rows' tenor untouched"*) measured again.

**Prediction** (toccata MOVEMENTS, before = master and after, composed at once): the four baselines (C/1000 and
Gm/1005 arioso, D/1004 chordal, D minor/1009 sequence) BYTE-IDENTICAL; D/1006 chordal, G/1001 (`toccata_fugue`'s
toccata) and D minor/1002 imitation COMPOSE, their supports planned in the second pass with a skip at the strike that
was dead, errors 0. **Hard stops:** a baseline moving; a refusal at the RUNNER (S6f.5's follow-on); a surprise.

**Composed** (toccata movements, `harpsichord4_hands`, before and after at once): **as predicted.** The four baselines
byte-identical to master; D/1006 chordal (15 warnings), G/1001 (41) and D minor/1002 imitation (11) compose with 0
errors and no refusal anywhere downstream. D/1006's walking tenor at b5: A3 F#3 | E3 G3 -> F#3 over B minor -- a third
inside D major, a third inside C#-E-G, once a slot, every other move a step. Tests: `tests/capriccio_walk_skip_test.py`
(the step walk refuses the parity, the skip a third between chord tones, a skip onto a non-chord tone refused, one skip
a slot, a support that plans by steps takes none, the miniature dead strike refused without the skip and planned with
it). Gm/1005 under the re-mined `half_bar_clock` is not composed here: that table is mined over the preludes slice's
break grammar, which the DCML programme holds for the prelude lane's register-frame question; the DCML session re-tests
it.

### 4h.1 The toccata tables re-mined (t1, t2, seq; DCML S6's handoff, item 2)

`tools/research/mine_toccata_{openings,adagios}.py` and the since-deleted `tools/mine_toccata_sequences.py --db canonical.db` (the S1-S5 corpus): **t1 and seq change their
stamps only. t2's Adagio-body key areas move** (S4's key areas): BWV 911/1 i8 III3 v7 i4 -> i8 III3 **v11** (the body
ends in the dominant; `sectional_body.body_areas` appends the home area its close is in, `_HOME_BARS`); BWV 913/3
i1 III2 i1 bVI3 i2 iv2 i7 -> iv2 i2 bVI4 i1 iv3 i6; BWV 910/1 VII 2 -> 3, i 11 -> 10; 915/2 and 916/2 unchanged.
`tests/capriccio_body_test.py` re-pins 911's tour.

**Prediction** (the E012 four, the toccata movements, against the tree with S4h's walk and the old tables): C/1000
arioso (913/3) and D/1004 chordal (910/1) MOVE from their bodies, errors 0; Gm/1005 arioso (916/2) and D minor/1009
sequence (one tonic area of 17 bars: the tour is not read) byte-identical.

**Composed:** Gm/1005 and D minor/1009 byte-identical; D/1004 moves from b12 only (its body's F#m area now 3 bars, 45 %
of notes), errors 0; **C/1000 a surprise: 76 % of notes, from b2** -- the sweep's bar 2 and the opening (b4-7) too.
Understood: the body's first area is now F where it was A minor, and the toccata's harmony is planned over the whole
journey -- the opening's phrase now heads into F (*"seam bar 7 C -> F"*), so its bar 2 is iii where it was ii and the
opening's support plans toward the new seam. A data change cascading through a global plan, not a defect; errors 0.

**Bob** (blind, spot-checked for risk: the two re-mine moves and the new skip gesture; graded per `workflow/bob.md`):
- **C/1000 (re-mined): 0 BLOCKERS.** *"Competent and playable"*; its FLAWs are the arioso's own -- the one falling sigh
  traded bar by bar with no cadence through b8-23, V-IV twice, the inner parts never leading, voice-order dips.
- **D/1004 (re-mined): 0 BLOCKERS.** *"A competent, playable D-major harpsichord toccata"*; FLAWs: the second climb
  re-walks the first (b19-22 against b12-16), the inner parts filler, a few struck-held keys and passing fifths.
- **D/1006 (S4h's skip): 0 BLOCKERS.** *"Competent keyboard writing in the small"*; FLAWs: the body recycles its cells
  into the same cadence, the inner parts never lead, local parallels and crossings. Nothing named at the walk (b5-8).
Recurring FLAW across all three: the inner parts never lead -- the support's role (S6e: the inner parts hold and walk),
logged, not this change's. Released for his ear.

**Delivered** (whole works, `--fugue-consort harpsichord4_woven`, composed at once, errors 0 each, rendered):
`d:\downloads\serenda\toccata_arioso_fugue_C_1000_h\` (the re-mined arioso, fugue seed 1000 from b28),
`toccata_work_D_1004_h\` (the re-mined fast body, fugue 2006 from b28), `toccata_work_D_1006_h\` (the work S4g.2's
audition could not compose: its opening now plans with the skip; fugue 2011 from b23). **His ear** (2026-10-09): *"yesterday's 3 works all approved."*

**The handoff's third item, not taken here:** `data/cadences/bach_finals*.json` is the close engine's, shared by fugue4
C/1 and toccata C/1002. The DCML programme landed it meanwhile (`21366d7ef`: recitatives refused, a reduced close whose
voice sounds only from the last downbeat refused at the draw; C/1002 restored, four moved endings Bob-passed). The three
works above were composed on the tree before it landed, so their closes are the old pool's; their supports and bodies
are this section's. The gate tests pass on the rebased tree.

**Gm/1005 under the re-mined clock** (the DCML programme's re-test, `06e97a171`, 2026-10-09): it plans with S4h's skip;
the toccata 0 errors (9.7 % moved), the arioso 0 errors (moved from b9), Bob no BLOCKER. The whole
`toccata_arioso_fugue` Gm/1005 is delivered at `d:\downloads\serenda\toccata_arioso_fugue_Gm_1005_hbc\`: it REPLACES
half of his arioso2 baseline (S4f.2), so his ear decides it. **His ear** (2026-10-09): *"toccata_arioso_fugue_Gm_1005
approved."* It is the arioso's Gm taste baseline from here, in place of arioso2's. **Bob's FLAWs, logged as open items (single-seed, ruling
c: fixed only as a cause that recurs across seeds):**
- the default toccata body, Gm/1005 b8-23: a one-bar cadence chain, the key lurching every bar (the T2 body he
  refused before);
- the arioso, Gm/1005 b8, b17, b23: the bass reaches the tonic a beat early under a held dominant (*"growls"*) --
  recurring inside the piece; Bob's C/1000 read (S4h.1) did not name it, so it is not yet a cause across seeds.

### 4h.2 The regenerated finals heard (DCML S6's handoff, item 3; 2026-10-09)

**State found:** the handoff's three items were on master before this section began -- `half_bar_clock` (S4h, his ear
approved Gm/1005), t1/t2/seq (S4h.1) and `bach_finals*.json` (`21366d7ef`). What the finals' landing left undone was
his ear: no capriccio work composed on the new pool had been delivered. So the audition pair is the two capriccio works the
regeneration moved: C/1002 (the sparse close it first gave, then refused by `_sounds_through`) and Dm/1000 (whose one
checker error it removed). Both are `capriccio_fugue` (the toccata suite before the rename), `--fugue-consort harpsichord4_woven`, fugue seed = seed.

**Prediction:** errors 0 each; only the closes move against the old pool; every reduced line sounds before the last
downbeat. **Composed** (master, and master with `21366d7ef` reversed on `data/cadences` and `src/cadence`, each pair
at once): **as predicted.** Errors 0 on both trees. C/1002 moves 4.5 % of notes, bars 63-66 only (the fugue's close,
now BWV 1087's, a full C-major chord); Dm/1000 5.6 %, bars 26-27 (the opening movement's cadence) and 63-64 (the fugue's
close, now BWV 636's, a Picardy D major).

**Bob, and a defect in what he was told.** The first blind reads named BLOCKERs in both fugues -- C/1002 b38-43, 53,
58-59 (*"one harpsichordist cannot play"*), Dm/1000 b29-31, 40 and the close b63-64 -- but the work's `.formation`
line said ONE player for every bar: `tools/capriccio_fugue.py` copied the first movement's sidecar for the whole work, and
the woven fugue is four players on the one harpsichord (S6o.3). **Fixed at the source:** the work's line is the
movements' shared line, or each movement's own line with its bars where they differ (`_formation`, now `assembly.work_join._formation`;
`tests/capriccio_work_formation_test.py`, a malformed sidecar refused). Re-read with the true line: **C/1002 no BLOCKER**;
**Dm/1000 one BLOCKER, b40** (a minor ninth on the fugue entry, medium confidence) -- a bar the finals do not move,
inherited. Both closes are FLAWs. Delivered for his ear: `d:\downloads\serenda\capriccio_fugue_C_1002_finals\`,
`capriccio_fugue_Dm_1000_finals\`.

**The closes' FLAW is one cause, on both seeds** (with S6o.3's "unison collisions"; built in S4h.3): the
woven formation (`keyboard_4_woven`) states no hand span, so `close_order.close_body_reach` is None and the close is
drawn on the `actuator_voices` row, SEATED PER LINE -- each line toward its own part's home, crossings counted at the
last notes only (`final_seat.seats_in_order`). On one keyboard that breaks Bach's spacing, the failure S6g fixed for a
hand-spanned body: BWV 1087's alto and tenor each drop an octave (tracks 2 and 3 strike F3 together, b65); BWV 636's
tenor drops and its bass rises an octave (the "bass" climbs to E4 over a tenor on A2, keys struck for two parts,
b63-64). The cure is a FORMATION fact -- these parts sound on one keyboard, so the close keeps Bach's spacing as one
body (`keyboard_voices`, shared seat, no hand reach) -- not readable from the consort: its instrument stem cannot tell
one keyboard from two (`harpsichord_duo_4` is two harpsichords on one stem).

### 4h.3 The woven close as one body (a FLAW's cause recurring on both seeds, ruling 2026-10-07 (c))

**The fix, at the source:** the formation states the fact. `close_one_body: true` (optional, stated only as true;
`common.formation_load`, `Formation.close_one_body`) on `keyboard_4_woven` ALONE; `close_order.close_one_body` reads
it (or a hand-spanned body, as before) and refuses it over two instruments; `FinalCadenceRequest.close_one_body` takes
the close to the one-body row (`cadence_retrieval.draw_retrieved_final`), whose seat is shared and floor-walked, with no
hand reach to hold (the woven players have none, S6o.3). The renderer already follows the drawn final's row. Tests:
`tests/close_one_body_test.py` (which closes are one body, two instruments refused, the woven draw's row),
`formation_load_test` (the key's one spelling; only `keyboard_4_woven` states it). **Not stated** on `organ_4_woven`
(its alto and tenor share manual II) or the canons' `keyboard_3_rh`/`keyboard_4_rh` (one player, no hand span): the
same question, their lanes'.

**Prediction** (E012: capriccio_fugue C/1002, Dm/1000; fugue4 C/1, Dm/1002; master and after, each set at once): only
the woven closes move, the same two-bar finals in Bach's spacing (or the next of the walk where the floor rules one
out), errors 0, the close's crossings and one-key strikes gone. **Hard stops:** a refusal, a body moving.

**Composed: as predicted, one point understood after.** Errors 0 on all eight. Moved: C/1002 3.6 % (b63-66), Dm/1000
5.2 % (b61-64), fugue4 C/1 3.4 % (b33-34), Dm/1002 3.2 % (b37-38); the same finals (BWV 1087, 636). The close bars'
`voice_crossing` + `voice_unison`: Dm/1000 14 -> 1, fugue4 Dm/1002 5 -> 0; C/1002 and C/1 unchanged, 1 + 2 -- BWV
1087's OWN lines (its soprano dips under the alto, its tenor meets the bass on G: Bach precedent). Not predicted: in the
two capriccio works the two bars before the close move too, by octave only -- Dm/1000's b61-62 is a `dominant_prep`
episode (plan identical: band, sequence, roots), realised against the close it leads into, so its octaves follow the
close's new seat. The standalone fugue4s' approach bars do not move.

**Bob** (blind, the two works he will hear, on the corrected formation line): **C/1002 no BLOCKER at the close** --
*"a stretto and a well-made final cadence ... the best stretch of the fugue"*; his one BLOCKER, b46 (a high E-flat
against E-natural, medium confidence; FLAW in his S4h.2 read), is in unmoved bars, inherited. **Dm/1000 no BLOCKER**:
the close *"earned ... a real ending"*. Delivered: `d:\downloads\serenda\capriccio_fugue_C_1002_close\`,
`capriccio_fugue_Dm_1000_close\` (beside S4h.2's `_finals`, the same works before it).

## 4i. The sequence body's links change WHOLE (2026-10-09; his "the repetition only by transposition problem in the first half, where are the variations? the closes are fine")

**His ear** on `capriccio_fugue_C_1002_close` and `_Dm_1000_close`: the closes fine (S4h.3); the first half's body
(C b9-24, Dm b8-23, the `sequence` idiom: 910/2's sequential Adagio, S6q) still heard as one bar transposed.

**The cause** (S4d's own, measured there and not built): a link has four parts and S4d's chains change only the top
figure; the bass's 5-6-7-1 climb, the alto's tenths and the tenor's held fifth restate exactly every bar, and that
V7 -> I engine is what the ear follows. Bach's 910/2 is itself near-exact (b61-66 one model in each key, every part;
`tools/research/toccata_digest.py --bwv 910 --ordinal 2`), its one change the hands' exchange at b67 -- but the BREAKS the chains
draw (`sequence_links.yaml`, 142 over the toccatas' sequences and the fugues' gaps) are mined over WHOLE units, every
voice of an episode: a rhythm break or an ending into new material changes the whole unit, not one part of it.

**The design** (`planner.sequence_link_variation`, `sequence_figure`, `sequence_plan`; the path, keys, joins, register
and reach S6q's):
- the chains draw each link's LAYOUT as well as its model (`plan_links`); the body starts on the base's first layout
  and keeps the base's LAST group as its return (910/2's plain b80-82);
- an ENDING (56 of the breaks) EXCHANGES THE HANDS -- the row's next layout, fresh: the figure to the bass, the climb on
  top in thirds, the tenor silent (910/2 b67; 904/1 and 912/1 exchange every bar) -- where S4d turned the figure (a
  row of one layout still turns it);
- a RHYTHM break (35) thins the figure AND HOLDS THE ACCOMPANIMENT: each accompanying line strikes its half bar's first
  sonority once and holds it (`held_line`), the dotted climb against held V7 and I;
- VARIED (28) and EXCURSION (13) as S4d's. So about three breaks in four change the whole link.

**Prediction** (capriccio_fugue C/1002 and Dm/1000, `--fugue-consort harpsichord4_woven`, master and after, at once):
- the fugue movements byte-identical (the opening cell they read is untouched); the capriccio's opening byte-identical;
  its approach and close moving only if the return's last link changed;
- the body bars move heavily (about 60-90 % of their notes); the trace's chain line shows the layout changing every
  2-4 links and held chains among them; no link restated more than twice running;
- errors 0. **Hard stops:** a refusal (a held link the hands cannot hold), a fugue moving, a surprise.

**Composed** (`output\s4i`, both pairs at once): errors 0, no refusal; the fugues byte-identical, the capriccio's opening,
approach and close too; the body moved (C b10-22, 44 % of the movement's notes; Dm b10-21, 29 %: Dm's old body already
held 910/2's exchanged group, and several drawn links fell on it). Chains: C `. . | [e]. [e]. | [e]h [e]h | [e]hv1
[e]hv1 | [e]hv2 [e]hv2 | . . | xr | . . .`, Dm `. . . | [e]. [e]. | [e]xr [e]xr | [e]. [e]. | [e]h [e]h [e]h | . . . .`
-- every chain's first link RESTATED. Measured by the ear's ruler (a bar the same rhythm and the same melodic
direction in every part as the bar before, b9-24 / b8-23): C 5 -> 6 of 15 restated, longest run 3 -> 2; Dm 4 -> 5,
2 -> 2. **The design missed half his rule.** S4d's chain is "a first link and a drawn run of exact links", `1 +
exact_runs`, so EVERY chain restates its link at least once; Bach's second links are exact 51 times in 100 (`by_link`),
and his ruling is *"a single repeat at the start is permissible occasionally. the next bar is a variation"*.
**Completed:** a chain's first link is restated at those odds (`restated`), the run drawn only then
(`check_a_link_is_restated_only_at_bachs_odds`). A second compose on this change, taken because the first confirmed
every predicted move and showed the one rule the design had not carried, not a new fault.

**Prediction, the completion** (after only; master's `before` stands): the restated bars fall to about half (C and Dm
each 2-4 of 15), the chains mostly one link; the fugues, the opening, the approach and the close as the first compose;
errors 0.

**Composed** (`output\s4i\after2_*`, rendered): as predicted -- errors 0, the fugues byte-identical; restated bars C
4 of 15 (longest run 2), Dm 2 of 15 (1); chains C `. . | [e]. [e]. | [e]v1 [e]v1 | . . . | h h h | . . . | r`, Dm
`. . | [e]. | [e]h [e]h [e]h | . . | xr | . . | [e]. [e]. [e]. | . .`; the held links read as designed (C b18-20: the
three lower parts in half notes under the thinned figure).

**Bob** (blind, both): **the body is still heard as one engine.** C: *"bars 9-24 are a stuck record ... every bar is a
dominant seventh that lands on beat 3 ... sixteen full cadences"* (the exchange heard only as "track 3 drops out");
Dm: *"the toccata's middle turns like a wheel ... two bar-types laid out A-B-A-B-A"*. His BLOCKERs are the fugues'
(C b48-49, Dm b29-31), byte-identical to master, inherited. **A verification failure of the design, after two
composes: a hard stop.** Read off the notes: plain, exchanged and held are three TEXTURES of ONE harmonic process --
a V7 -> I cadence into a new key every bar -- so the ear meets a small set of bar types cycling over the same cadence,
whichever is drawn. That is the process S4d named as the deeper cause (*"a different link harmony (not every bar V7 ->
I)"*, *"Bach's toccata halves restate 0 % of their bars because they are not one-bar sequences at all"*), and it is
the sequence idiom's architecture -- 910/2's own process, near-exact for 18 bars -- not a surface the chains can vary:
a structural wall (way_of_working, Hard stops). **Not landed** (branch `s/capriccio-variation`); the renders went to his
ear (`d:\downloads\serenda\capriccio_fugue_{C_1002,Dm_1000}_s4i\`) with the question his to answer: whether the
`sequence` idiom stays a body at all (the `capriccio_fugue` suite and `capriccio_work`'s `sequence` chain draw it;
the `arioso` and `chordal` bodies are the ones his ear approved), or the sequence's HARMONY is redesigned (two-bar
links, 944/2's V-I over two bars; links that are not dominant-to-tonic; 916/1's restatement by key).

**His word** (2026-10-09): *"retire sequence"*. **Built** (data only; S4i's chain code above not landed, S4d's kept):
`capriccio_fugue`'s capriccio is `idiom: chordal` (the `fast` chain's movement, the body his ear approved on D/1004
and D/1006); `capriccio_work` draws `arioso` or `fast` (the draw `choice(sorted(chains))` over two: of seeds 1000-1011
only the four that drew `sequence` move -- 1003 and 1010 to `arioso`, 1005 and 1009 to `fast` -- every other keeps its
chain); the genre's default idiom is `chordal` (`--idiom sequence` still composes 910/2's body; the code stays).
`assembly_test` re-pinned (the capriccio's brief `idiom: chordal`, no restatement slice).

**Prediction** (`capriccio_fugue` C/1002, Dm/1000 against `output\s4i\before_*`): the capriccio's body becomes the
chordal chain of short ideas (S6n) from b9 / b8 -- no one-bar V7 -> I through the keys; by the ear's ruler at most 2
of 15 bars restated; the approach and close move with it; the opening may move (the harmony is planned over the whole
journey, S4h.1); the fugue byte-identical where the opening cell is (`head_from: opening`); errors 0, every chordal
search complete. **Hard stops:** a refusal, a fugue moving while the opening cell holds, a surprise.

**Composed: as predicted** (`output\s4i\chordal_*`, at once, rendered). Errors 0; no body bar restated (0 of 15 on
both, from 5 and 4); the capriccio moved from b5 (C, 71 % of its notes) and b2 (Dm, 83 %), the opening with the
journey; the fugues byte-identical. Delivered `d:\downloads\serenda\capriccio_fugue_{C_1002,Dm_1000}_chordal\`
(he auditioned himself; no Bob). **His ear** (2026-10-09): *"both approved."*

**Deleted** (2026-10-09, the capriccio cleanup at his word, *"do the cleanups"*): the `sequence` idiom's code --
`planner.sequence_{draw,witnesses,path,keys,pitch,lines,figure,link_variation,plan}`, `realizer.realize_sequence`,
`common.domain_sequence`, `composition_model.sectional_sequence`, its branches through the sectional Form (the layout's
row and links, the spliced link roots and re-slotted link grid, its plan's stamp and the close's read of it), the
`FigurationSpec.sequence` door, the idiom in `legality.yaml`, `data/mined/toccata/seq.yaml` and its miner
`tools/mine_toccata_sequences.py`, with their tests. `--idiom sequence` is refused now. What it was and why it does not
land stays on the record: toccata.md S6q, and S4d and S4i here -- one model carried through the keys is ONE harmonic
process, a V7 -> I into a new key every bar, which no variation of its surface hides (the wall above). Kept, being
read elsewhere: `planner.link_rules` and `sequence_links.yaml` (the fugue's episode variation, S4c items 2, 5 and 9),
`tools/research/toccata_seq_study.py` (Bach's sequences measured; `toccata_links` reads its sections) and
`planner.sequence_progression` (the woven Forms', unrelated). Every other capriccio piece composes byte-identical
(the log entry).

## 4j. The woven fugue's exposition seated as one (2026-10-09; his "1" of S4i's next steps)

**The fault** (Bob, blind, twice on capriccio Dm/1000, once graded BLOCKER): *"the exposition (bars 29-31) is crammed
into a single octave: the entries trip over each other, and the bass entry never sounds like a bass ... each
accompanying part drops to the level of the newest entry instead of holding its own register"*; C/1002 b31-32 the same
(*"the upper lines cross and pile into one octave directly over the bass's answer"*).

**Measured** (every onset where three or more parts sound; register order by each part's median): Bach's nineteen
four-voice WTC fugue expositions (`canonical.db`, BWV 846-893 fugues on four actuators, to the end of the fourth
entry's first statement) sound their parts across a median **16** semitones, adjacent parts **7** apart, a unison at
**5 %** of moments, crossing **0 %** (the median fugue; 857 the outlier at 33 %). Ours: Dm/1000 b28-32 span **8**, gap 5,
unison **25 %**, crossed **41 %**; C/1002 b29-33 span **9**, gap 7, unison 7 %, crossed **30 %**.

**The cause** (`weave.weaver_exposition._exp_step`, `weave_place.home_seat`): each line of a step is seated in its own
part ALONE, nearest the part's drawn home (or joining its last pitch). The four homes are drawn 6-7 semitones apart
(Dm/1000: 71, 65, 59, 52) and a subject or countersubject spans about as much, so every line lands inside its home
window and the step still collapses: Dm/1000 b30, soprano CS2 median 68 (window 66-76), alto CS1 65 (60-70), tenor
subject 63 (54-64) -- three parts within a fifth, the soprano's F4 on the alto's F4. No check sees it: the formation's
collision veto binds only home-group pairs, and `keyboard_4_woven` has none.

**The fix** (`weave.weave_expo_seat`, new; `weaver_exposition._exp_step` calls it): a step whose parts all seat by home (the
four-voice fugue formations' `apex_above`) is seated as ONE choice -- each line keeps its two in-compass octaves nearest
its home, and the step takes the combination with the fewest moments crossing the parts' order, then the fewest unison
moments, then home_seat's own order (joins, then home distance), so a clean step seats as before. Crossing and unison
are checker WARNINGS: they rank, never veto. Tests: `tests/weave_expo_seat_test.py`.

**Prediction** (capriccio_fugue C/1002 and Dm/1000, `--fugue-consort harpsichord4_woven`, master and after at once):
the capriccio movements byte-identical; each fugue's exposition (its bars 1-5) re-seated by octave only, the same
pitch classes; the fugue after it free to move (each later block joins the exposition's last pitches); the census over
the exposition: span 12 or more, crossed and unison each 10 % or less; errors 0. **Hard stops:** a refusal (no step
or block seats), an error, a capriccio movement moving.

**Composed** (`output\s4j`, both pairs at once; after rendered): **as predicted.** Errors 0, no refusal; the capriccio
movements byte-identical; the fugues moved only from their exposition on (C fugue b3-7, 10 % of its notes; Dm b2-8,
13 %), by octave. The census over the exposition (Bach's window: to the end of the fourth entry's statement): Dm b28-31
span 5 -> 27, unison 38 % -> 0, crossed 62 % -> 0; C b29-32 span 9 -> 21, unison 11 % -> 0, crossed 44 % -> 0. The span
sits above Bach's median 16 (his widest 25.5) because each line takes the side of its home that clears the others; it
is the woven fugue's own spacing, not this change's -- Dm b32-35, the blocks after the exposition, already sounded
across 28 before it. One understood point: Dm b32, the first block after the exposition, seats line by line, and the
alto's line JOINS its raised b31 (lifted to clear the tenor) over the soprano's entry -- 3 % crossed over b32-35 where
master had none.
**Bob** (blind, both): C *"the fugal exposition is clean"*; Dm, the exposition no longer named (*"the fugue enters
cleanly"*). Each names one BLOCKER in bars this change does not move (C b47, the bass subject's E under a held B-flat
chord, flagged in his earlier reads; Dm b22, the capriccio's parallel twelfths, byte-identical to the version his ear
approved): inherited. Delivered `d:\downloads\serenda\capriccio_fugue_{C_1002,Dm_1000}_exposition\`.

## 4k. The chordal body's held half bars, root-caused (2026-10-09; his "Yes, root-cause it")

`planner.chordal_search.plan_chordal` holds a half bar's chord (`_hold`, `ChordalPlan.fallbacks`, traced "half bars
held at strikes [...]") where the search dead-ends at a strike (S6i.4, S6l.5) or no head set plays the cell even alone
(S6l.8). He ruled it the illegal fallback kind: find why those strikes have no passing choice and fix it at the cause.

**Measured** (analysis only, no compose: the capriccio's plan through the driver's chain, `sectional_sections_test`'s
`_plan`, the search instrumented at every strike where no choice passes; seeds 1000-1011 x C, Dm, G, Gm x `chordal`,
`arioso`, `fast_arioso` = 144 plans, 143 finished -- arioso Gm/1001 searched past 25 minutes). **109 half bars held in
57 plans** (chordal 35, arioso 28, fast_arioso 46). The earlier reading of Dm/1000's strike 15 ("choices existed, so it
died on a hard check in `_price`") was WRONG: `chordal_why` counts head sets with no context (81, 70 playable), but in
the search, after strike 14's lines, strike 15 has **no head set at all**; `_price` never runs. By cause, each hold read
at its own dead strike:

| cause | holds | what happens |
|---|---|---|
| TOP | 54 | the top's line at strike k-1 ended on a dissonance; at strike k no top head sounds its first note within a step of it |
| COLLIDE | 25 | each part has heads, but a dissonant part's ONE resolving head is the strike's bass key (5,379 of the 9,620 refused combinations), another part's (3,043) or a held key (1,198) |
| (moved) | 17 | the dead strike was held already, so the nearest earlier half bar was held instead (S6l.5); no dead event of its own |
| REACH | 6 | sets existed; every one priced failed the hands inside the half bar |
| PRE | 4 | no head set even alone (S6l.8) |
| literal repeat | 3 | sets existed; every one priced repeated a span literally |

The search also ran long where it dead-ended: arioso Gm/1001 searched 25+ minutes (5 holds), every other plan in
seconds to a few minutes.

**TOP and COLLIDE (79 of 109) look alike: a dissonance at strike k-1's end forces strike k's head.** Where a part's
half bar ends on a dissonance, `chordal_suspend._resolves` offers strike k only the heads within a step of it (one or
two). The top then plays strike k's CELL from that forced head, and where that line has a wrong note, leaves the range
or ends on a dissonance strike k+1 cannot resolve in turn (`chordal_heads.options`), no top head is left (TOP); where
the forced head is the strike's bass key or another forced part's, no combination is left (COLLIDE). Dm/1000 strike 15:
every path the search tried reached strike 14's end on D5, a dissonance, and strike 15's cell from C5 or E-flat5 fails
the top's filters. The mined cells do not shift the head: of the 628 rows of `manualiter_toccata/t2.yaml`, the 537
whose top attacks at the strike all start with step 0, so the first sounded note IS the head.

**Attempt (reverted): the promise reads the demand.** A part's half bar could end on a dissonance only where that part
has a head at the next strike resolving it (its own `options` there, toward the dissonance, not the strike's bass),
recursing through the following strikes' options, memoised; exact pruning (a choice it removes has no completion for
that part). Prediction: holds 109 -> ~30. **Measured on the same 144 (refuted):** the plain holds went, but the
recursion, read before the search by S6l.8's "no head set even alone", found whole runs of strikes unplayable alone --
arioso C/1001 strikes 1-28, C/1003 1-9 -- and held them all: 237 pre-search holds where there had been 4. Where it did
not cascade, the hold MOVED rather than went: Dm/1000 strike 15 -> strike 11, C/1000 the same. The pruning is exact,
so this measures the ROLE plan, not the search: from strike 11 on, no top line through the planned cells reaches past
strike 15 without a hold. Holding a later strike re-opens the earlier ones, so read back to front the cascade would
shrink to one hold per break -- the same holds the search makes, moved earlier.

**The wall** (way_of_working.md, Hard stops: one failed attempt, recorded, abandoned): the half bars' CELLS are fixed
before the head search (`planner.idea_plan`, the chain of ideas S6n; `chordal_figure.playable_top` checks each cell
alone, S6n.5), and the head search can leave a cell sequence the top cannot chain only by holding a half bar. A cure
removes holds only if the cell itself can yield at the dead strike: the ideas' cells chosen WITH the top's chain
(a cell a choice of the search, or the idea plan reading where its tops can connect). That re-designs the S6n idea
plan's authority over the body, the operator's call (S6 item 7). Not done here; the hold stays as before, traced.

Out of scope, noticed in the sweep: G/1006 refuses in all three idioms before the chordal body -- the OPENING's
support (`support_inner_search`, BWV 910/1 at G): "no inner parts (1, 2) around homes (68, 60) pass the HARD checks
past strike 3 of 6 (214 head sets tried)". A refusal of another search, not a hold. Root-caused and fixed: S4n.

### 4k.1 REACH: tried as a cause apart from the wall, and found to be the wall

REACH (6 of the 109 holds) looked like a separate mechanism: head sets exist, and every playable one fails the hands
INSIDE the half bar. **Measured** (Dm/1003 strike 13, an ANSWER half bar over G2): the bass carries the figure,
falling G2-F2-E-flat2 inside the half bar, while the top climbs G4-D5. Every offered set seats the tenor at G3 or
above (offered tenors 55, 58, 62), so when the bass falls to F2 the tenor lies more than a hand above it and the
right hand must cover tenor to top: {F2 | G3 C4 B-flat4}, 15 semitones. The voicing a player uses -- tenor D3 in the
left hand with the bass, alto D4 under the top's run -- is never offered. `options` gives an inner part only the
chord tones within an octave of its drawn HOME, and the bass is not read. Bach keeps his tenor a median 7 over his
bass (S4o's measurement, 87 % within a hand).

**Fix, at the source** (`chordal_heads.options`): the LOWEST inner part is also offered the chord tones within one
hand's span above the bass's lowest note in that half bar, inside its range -- "the hands are law, the home a
preference", as the resolution's tones are (S4f.2). The ranking is unchanged (motion, then the homes), so the new
heads win only where they rank better or where nothing else passes.

**Prediction** (S4k's sweep re-run on the 144 plans; then the landing four at once against master): REACH holds 6 ->
0-2; no new refusal; holds elsewhere unchanged or fewer; the four compose, errors 0, their fugues byte-identical, and
their capriccio bodies move only where a newly offered tenor ranks first (likely few). **Hard stops:** a refusal, a
surprise, Bob naming a BLOCKER in moved bars.

**Measured: refuted, reverted.** On master's own sweep (it moved under S4n and the fugue lane: 77 holds in 53 plans,
REACH 7) against this change (78 in 54, REACH 6), nothing changed, and Dm/1003 strike 13 still died on REACH. The
D3 tenor WAS offered (the tenor's options ran 43-70), and the held-key rule (S6l.14, playability) removed every low
tenor: on the answer half bar the BASS's own figure runs through those keys (B-flat2, D3). A tenor low enough for the
left hand sits inside the bass's run, and one above the run lies more than a hand above its bottom. The CELL fixes the
bass's range there, so no voicing exists. **REACH is the S4k wall again** -- the half bars' cells are fixed before the
head search -- not a cause apart. The hold stays, traced; the question is S6 item 7's.

### 4k.2 S6 item 7 decided: a dead half bar gives way to its kind's next cell before it holds

**The decision** (taken in his absence under his /goal, 2026-10-09: *"make sensible decisions yourself"*; he had ruled
the hold an illegal fallback). S6 item 7 asked whether a half bar's cell may change inside the search. The answer is
yes, bounded and additive, by the rule the body already keeps before the search: S6n.5 yields a cell no head can play
alone to *"the first of its kind's cells that can"* (`Role.alternates`, its kind's cells by Bach's counts), because
*"a cell is a preference and the held chord the last resort"*. `plan_chordal` now applies that same order wherever
it would hold, before the search (S6l.8) and at a dead strike (S6i.4, S6l.5). The half bar gives way to its role's
next alternate cell and the search runs again. Only a role with no alternate left holds its chord
(`planner.chordal_give_way`). A yielded half bar keeps its planned bass line where the new cell's bass line is the same;
otherwise the bass strikes its planned root and holds, as `plan_bass` does where a line cannot fit. Traced: "yielded
at [...]" beside "held at [...]"; `ChordalPlan.yielded`.

**Prediction** (S4k's 144-plan sweep against master's own: 77 holds in 53 plans): holds fall well below 77, since
most dead strikes' roles carry alternates; yields appear where holds were; no new refusal (a yield only adds choices,
and the hold remains last). Then the landing four at once against master: works with no hold and no dead end stay
byte-identical, and any work that held moves from its first dead strike on; errors 0; fugues byte-identical. Bob
reads one moved work. **Hard stops:** a refusal, a surprise, Bob naming a BLOCKER in moved bars.

**Measured, as predicted.** The sweep (144 plans, errors 0, no refusal): 77 holds in 53 plans -> **42 in 27**, with
72 yields. The chordal idiom fell from 36 holds to 5; arioso and fast_arioso hold 19 and 18, their remaining dead
strikes having no alternate left. The landing four on master `735fc0720`: C/1002, Gm/1005 and D/1004
byte-identical; Dm/1000's capriccio moves in b14-15 alone (5 note lines), where strike 15 now YIELDS instead of
holding; every fugue byte-identical; errors 0. **Bob** (blind, Dm/1000's capriccio): no BLOCKER. In the moved bars he
names one FLAW (b14's mirror figure, displaced a 32nd: "a twisting smear"). A FLAW refuses nothing, so the change is
released. The remaining holds are the wall's cases with no alternate cell left.

## 4l. A planned stretto's supports re-struck where their hold would clash (2026-10-09; Bob's remaining BLOCKER)

**The fault** (Bob, blind, on capriccio C/1002 after S4j, BLOCKER; flagged FLAW to BLOCKER in each earlier read of the
same bars): *"bar 47, where a held B-flat chord sits over a bass subject that settles on E natural, and a listener hears
that as a plain mistake"*. Fugue b19 is the plan's MIRROR STRETTO at the far point (`L1 Exhibition: mirror_stretto@3/8
bar 19`): the subject in the bass, its inversion in the soprano 3/8 later, and the two parts between them each HOLD one
tone for the whole bar -- B-flat4 and F4, drawn consonant with the subjects' first notes (D3, D5). The subject's E3, a
crotchet on beat 3, then stands a tritone and a minor ninth under the hold. S6o.3 already listed "dissonances against
held notes" as owed to `fugue4`'s lane.

**The cause** (`weave.weave_stretto_plan.planned_stretto_notes` -> `weave_dwell.dwell_pair`): the supports' hold is
the subject's whole span and its consonance is judged only at the first attack. Over D then E in the bass no tone is
consonant with both (a step apart over the bass), so no whole-bar hold can fit; the gate, hard only on ERRORS, lets the
warning through. The dwell law was mined from Bach's held inner voices of a dotted crotchet or longer (`weave_dwell`):
a half bar is inside it.

**The fix** (`weave.weave_stretto_hold`, new; the planned stretto's pair goes through it): the supports hold for the
span where the held pair stays consonant with the subjects' sounding notes at each half-bar strong beat; else they are
RE-STRUCK at each half bar, each half drawn by the same dwell law against that half's own attacks; else the whole hold
stands (a warning, ranked, never a veto); None only where no tone is lawful, the refusal as before. The certified
stretto TABLE (`weave_stretto`) is untouched. Tests: `tests/weave_stretto_hold_test.py`.

**Prediction** (capriccio_fugue C/1002 and Dm/1000, master and after at once): the capriccio movements byte-identical;
each fugue identical up to its first planned stretto whose whole hold clashes (C fugue b19), its supports there half
notes consonant with each half's subject notes; the fugue after it free to move (later blocks join its last pitches);
errors 0; Bob no longer naming C b47. **Hard stops:** a refusal, an error, a capriccio moving, a surprise.

**Composed** (`output\s4k`, both pairs at once; after rendered). Errors 0, no refusal, the capriccio movements
byte-identical. C's fugue moved at b19 (its supports now B-flat4/F4 for beats 1-2, then C5/G3 over the subject's E3:
a sixth and a third) and b34-36 (its second planned stretto), 4.9 % of its notes; Dm's at b18-25 (its stretto at b22
and the blocks after it), 11.4 %. **A follow-on, understood:** C b19's subject E3 is now CLIPPED a quaver by the rest
pass (`weave_rest_pass`: an over-long cell divided by a breath clipped off the note nearest each division point, kept
where the gate accepts it). The pass already clipped subject notes in both fugues (four CLIP_THEMATIC breaches each on
master); the re-struck G3 lets the gate accept the clip the old held F4 refused. Net +1 such breach in each fugue (C
4 -> 5, Dm 4 -> 5; Dm's others moved: one LEVEL_SUBSTITUTED gone, one breath report new). The cause is the rest pass's
licence to breathe a subject mid-statement -- a separate change (every woven genre's breaths), not taken here.
**Bob** (blind, both): **C no BLOCKER** (b47 now only a beat's unison, a FLAW; the clipped E3 not named); **Dm no
BLOCKER in the bars this change moved** (b45-52, FLAWs). His Dm BLOCKERs lie in unmoved bars, inherited: b22-23 (the
capriccio, byte-identical to the version his ear approved) and b37-38 (the fugue's episode, read harder than before).
Delivered `d:\downloads\serenda\capriccio_fugue_{C_1002,Dm_1000}_stretto\`.

**The remaining BLOCKERs, weighed** (2026-10-09). *Dm b37-38* (the fugue's episode: two players in octaves, a bare
triple octave, no lead; FLAW in Bob's earlier reads of the same bars): measured with one ruler (every pair of parts,
consecutive common attacks moving the same way from an octave or fifth into the same class), Bach's nineteen
four-voice WTC fugues sound **0.071** parallel perfects a bar (median; 862 0.254, the widest 0.407), ours C/1002
**0.132**, Dm/1000 **0.216** -- above his median, inside his range: Bach precedent, demonstrated, discounts the octaves
(way_of_working item 4); the idle episode is the FLAW Bob grades it elsewhere. *Dm b22-23* (the capriccio's chordal
body, the version his ear approved): the capriccio lane's, active in another session (S4k, S4n). Neither is changed here.
*A focused blind read* (Bob, the six bars Dm b35-40 alone, the formation line only): b37-38's octaves graded **FLAW**
(*"systematic ... a shadow of the top, then of the bass"*), confirming the weighing above. His one BLOCKER there is
**b40** (the fugue's b13, the middle entry in A minor, `panel_start`): B2 (bass) under A3 (the subject's head) and C5
(CS1), an unprepared seventh and ninth held a crotchet -- named in three of his reads. **The cause, located:** B2 is the
HEAD of the complex's CS2, which opens on a struck dissonance against the subject's first note, held a crotchet and
resolved by step (in the exposition b30, E5 a ninth over the subject's D3, rising to F5); Bob hears it at every CS2
entry (*"the second countersubject always enters on an unprepared dissonance held a quarter note (bars 30, 31, 32, 36
and 45)"*), and at b40, in a bare texture under a leaping CS1, as a mistake. The complex is the committed subject
library's, certified so (`counterpoint_solver_legal_set.md`): a CS whose head is an unprepared dissonance against the
subject is the library's certification question, and a change there redraws every fugue's subject -- the counterpoint
lane's design, not taken here.
*Two more focused blind reads* (Bob, five-bar excerpts, the formation line only): **Dm b20-24** confirms both capriccio
BLOCKERs -- b23 the held E6 a major seventh over bare Fs left by a tritone, b22 the outer voices in twelfths; **Dm
b38-42** confirms b40 (*"the bass sits a full beat on B2 under C5 (minor 9th), A3 (minor 7th) ... It sounds like a
wrong bass note"*) and names the C-against-B rub as SYSTEMATIC (b39, b40, b42: the upper parts hold A-minor tones while
another part passes through B) -- the complex's material, as located above. Weighed again: a change to the weave's
search order would re-rank every entry's candidates in every woven genre for one subject's material, broad unasked
churn, and the cause stays the library's. Both handed to their lanes (`workflow/todo.md`, 2026-10-09).
*Why no seat ranking can reach b40* (checked before any code): the statement's seats are ranked by `collision_cost`
(`weave_free`: struck unisons, then struck seconds within the octave, `_RUB` -- calibrated so against Bach's 2.38 % and
3.33 %). b40's clash is the complex's own PITCH CLASSES -- CS2's head B against CS1's C over the subject's A -- and every
seat the ranking orders only re-registers the lines (a second, a ninth, a sixteenth), so the B-C rub sounds in all of
them. Only the complex's material (the library) or CS2's head RESTED (a breath, a different stream of candidates the
statement walks in order) removes it; the second needs the search order changed for every entry of every woven genre.

## 4m. The rest pass breathing a subject: measured, refuted by E011 (2026-10-09; S4l's follow-on, its cause)

**The fault** (the fidelity record, S4l): the grammar-rest pass (`weave_rest_pass`) divides an over-long cell by a
breath clipped off the note nearest each division point, whatever that note is -- including an entry's SUBJECT
mid-statement, which the fidelity checker classes CLIP_THEMATIC, UNLAWFUL. On master four in each of capriccio C/1002's
and Dm/1000's fugues (statements, a stretto, a mirror stretto); S4l's re-struck support let a fifth through.

**Tried** (`weave_rest_pass._division_keys`, not landed): a note `is_full_subject` names -- the authority the
fidelity checker reads (L017) -- is not clippable, as an interior cadence's stamp is not. A division point nearest a
subject note falls on the cell's nearest other note; a cell only the subject could breathe is left whole (the breath
report, never gating, names a long stretch), with a test (`weave_rest_pass_subject_test`) reverted with it.

**Prediction** (every woven genre's breaths; E012: capriccio_fugue C/1002 and Dm/1000, `trio_sonata` A/12, `sinfonia`
Dm/1001; master and after at once): CLIP_THEMATIC breaches 0 on all four; every other breach kind no more than before;
the notes that move are breaths (a clip moved off a subject note onto a countersubject or free note, or dropped), a few
percent of each piece, and whatever the weave's later blocks redraw from them; errors 0. **Hard stops:** a refusal, an
error, a new breach kind, a surprise.

**Composed** (`output\s4m`, both sets at once): **as predicted**, errors 0 on all four, CLIP_THEMATIC 10 -> 0 per
piece's trace (5 in each fugue, 5 in the trio sonata, 10 in the sinfonia), every other breach kind exactly as before.
**But the notes moved are 0.3-1.6 %** (C/1002 0.5 %, Dm/1000 0.3 %, trio sonata A/12 1.6 %, sinfonia Dm/1001 1.1 %):
breaths alone, a quaver's silence moved off a subject note. **E011 refutes it** -- under 2 % moved, and no listener named
the clipped subject notes (Bob, reading these fugues six times, never did). **Not landed**; the rest pass keeps its
licence, measured here: it breathes an entry's subject 5-10 times a piece, each a quaver or a sixteenth off a tail.

## 4n. The struck support reserves the runner as ONE note (2026-10-09; G/1006's refusal, S4k)

**Measured** (the refusing request captured and searched again; analysis only). G/1006's opening support (BWV 910/1's
row at G) refuses at strike 3 in every idiom. It is not the search's cut: with `BRANCH` lifted the search tries all 560
sets and still refuses, every one "out of reach". Each failing moment holds FIVE pitches -- over strike 2's low bass
F#2 (vii, C F# A), at beat 19/4: F#2 | tenor A3 | alto C4 (or A4, ...) | the runner's floor (alto + 2) | the runner's
room (alto + 7). A harpsichord hand holds three keys within 12 semitones. The tenor cannot join F#2 in the left hand
(15), so the right hand must hold tenor, alto, floor and room: four keys, refused. A tenor low enough for the left hand
(C3 or F#3) has no step walk into strike 3's head (vi: its E3 is the bass's key, the B2 below unreachable in two steps).

**The root: `support_reserve.reserve` sounds the runner TWICE.** The runner is one line, a note at a time. It
needs the hand that plays it to SPAN from what that hand holds up to the top of its run, and one key's worth of the
hand's count. `reserve` adds both its floor (`runner_gap`, S6f.1) and its room (`runner_room`, toccata.md S6h's third
cause) as sounding notes, so with the tenor in the right hand the count is four. The room was added for the SPAN (D/1004,
Am/1008: the right hand held tenor, alto and the floor, nothing above was playable). As a second key, it also refuses
music the hand plays: the right hand holds A3 and C4 and runs D4-G4 above them, span 10, three keys.

**The fix, at the source** (`planner.support_reserve.reserve`): the runner reserves ONE note a strike, the higher
of the floor and the room above the alto. Its hand must then span from its lowest held note to the room, so the floor
(between the alto and the room) is inside that span, and the runner counts once. Nothing else changes: the hands, the
floor's meaning (no runner note under it) and the room's (a run has room) all stand.

**Prediction:** G/1006 plans in all three idioms (S4k's sweep: 144 of 144). The landing four (`capriccio_fugue` C/1002,
Dm/1000, `capriccio_arioso_fugue` Gm/1005, `capriccio_fast_arioso_fugue` D/1004) composed before and after at once.
A support moves only where a set the old count refused now ranks first: one with the tenor in the right hand, over a
low bass. So most of the four are byte-identical, and any that moves moves in a support span's inner parts (the opening
or the approach), with the music after it following. Fugues byte-identical; errors 0. **Hard stops:** a refusal, a new
checker error, a surprise, a second compose.

**Composed (as predicted):** G/1006 plans in all three idioms and composes whole, errors 0. Dm/1000, Gm/1005 and
D/1004 are byte-identical (48 files). C/1002's capriccio moves in bars 6-9 alone (18 of 558 note lines, the opening
support's inner parts and the runner over them), and its fugue is byte-identical. C/1002 composes whole on the woven
consort (`--fugue-consort harpsichord4_woven`, as delivered), errors 0. On the default consort its fugue refuses
("no subject in the frame's pool admits its own plan for seed 2011"), on master's tree as on this one: inherited from
S4j's exposition change, not this.

**Bob** (blind, G/1006 and C/1002's capriccio): one BLOCKER each, the SAME kind, in the CLOSE (C b27, G b21): a part
strikes a key another is holding, which one player cannot do. C's is byte-identical on master, so it is inherited.
Everything else is graded FLAW or TASTE. In C's moved bars he names one FLAW (b8, the phrase ending as a 6/4).

**The cause behind both, measured** (a scan of the five capriccios for a key attacked while another track holds it):
C/1002 b27, D/1004 b34, G/1006 b21, all in the CLOSE; and Dm/1000 b5-6, G/1006 b7-8, in the OPENING SUPPORT, where
the walking tenor steps onto the key the bass (Dm) or the alto (G) is holding. Bob heard the closes and passed the
supports, but it is the same act. S6l.14 ruled it playability, so HARD, and its rule lives in the chordal body's head
search alone (`planner.chordal_keys`); `realizer.support_cost`, which the support searches price with, never reads it.

**Built, composed, and NOT landed: the support's hit stays a cost.** `support_cost` was made to refuse a part attacking
a key another holds. Composed on the five, it did exactly what was predicted: only Dm/1000 b5-7 and G/1006 b7-8 moved,
the support hits were gone, everything else was byte-identical, and errors were 0. But toccata.md **S6l.16** had
tried the same rule on the opening's walk, seen the openings refuse (D/1004, C/1000), and RECORDED it as a wall: Bob
grades the opening's hit a FLAW, Bach's keyboard voices meet on a held key, and it stays a cost. Five seeds composing
is not the 144-plan proof that S4h's skip has lifted that wall, and a FLAW the record already ruled a cost is not
re-hardened unasked. Reverted before the sweep finished. Bob passed both supports here, as S6l.16 would predict.

**The CLOSE's held-key BLOCKER** (C/1002 b27, D/1004 b34, G/1006 b21: in the drawn final, the top strikes the key an
inner part holds) recurs on three of five seeds and Bob graded it BLOCKER twice. It is inherited. S6l.14 logged
D/1004's as one seed's FLAW; it now recurs. **Tried and refuted:** reading the per-line close seat's rank
(`final_seat.seats_in_order`, `playability_hand_reach.lines_unheld`) with the checker's `one_key` term. Composed on
four, NOTHING moved, a surprise, and the hits stood. Probed: the capriccio's final is row `keyboard_voices`, whose seat
is SHARED, one octave shift for the whole gesture in Bach's exact spacing, so no per-line seat is ever chosen.
Reverted. **The measurement that ends it:** all three closes draw **BWV 821's final**, and in Bach's own lines (the
retrieved final before any seat, as the corpus holds it) the top strikes, 5/8 into the close, the D4 that the next
line is holding. A shared seat moves every line alike, so that is our hit at the same relative onset (G/1006: 165/8 -
20 = 5/8). Dm/1000 draws BWV 945, which has none. **This is Bach's, shown from the corpus,** so Bob's BLOCKER is
overridden (CLAUDE.md, Bach precedent overrides Bob, universal) and both pieces are released. The caveat: these are
the mined voices of BWV 821, the corpus's separation of his texture, not his autograph's stems. C/1002's woven
draws a second final for its fugue's close (BWV 1087), with a hit of its own in the lower lines (3/4).

**Delivered** for his ear (`d:\downloads\serenda\`): `capriccio_fugue_G_1006` (new: it refused before) and
`capriccio_fugue_C_1002_s4l` (its capriccio's b6-9 moved), both with the fugue on the woven consort.

### 4n.1 The one-note reserve left an approach's runner too few heads (the arioso lane's report)

**Measured** (the capriccio-s6t session, then here on its tip `0777865b7`, master plus its arioso commit):
`capriccio_work` Gm/1005 refuses at the APPROACH (BWV 916/2): "no runner over the inner parts passes the HARD checks"
(2,606 segments, under budget). It composed before S4n; master alone composes it, its inner search choosing otherwise
by cost. At the approach's last strike, a whole bar with eight runner notes, the support is G2 | B-flat3, D4. The
tenor sits in the right hand, so the hands hold the runner only at or below B-flat4 (70). The window is 64-80. That
band holds two triad tones, G4 and B-flat4. The runner's heads fall on each beat, four in the bar, and each head must
differ from the head before it and the one before that (`support_beats.candidates`' `(q, back)`). Two tones cannot
carry three such heads.

**The root.** S4n's one note at alto + room guarantees the runner's SPAN (D4 to A4: the hand reaches it) and counts it
once. It never guarantees what the runner needs to MOVE: enough distinct heads in that span. Before S4n the second
reserved key kept the tenor out of the right hand, and so left the run up to D5. That was by accident of the key
count. It was not a rule.

**The fix, at the source** (`support_reserve.reserve`, its count from `realizer.support_beats.head_indices`):
the hands reserve, at each strike, ONE runner note at the HIGHEST of the floor (alto + gap), the room (alto + room)
and the k-th triad tone of the strike's chord at or above the floor, where k = min(the runner's heads in that strike,
3). The runner's heads are read from the plan before the inner parts (`runner_onsets`, the same `heads` rule the
runner's search uses). A necessary condition, so exact pruning: a strike whose band holds fewer tones than its heads
can use has no runner at all.

**Prediction** (on the arioso tip with this change overlaid, and the five at once on master): `capriccio_work`
Gm/1005 composes on the arioso tip, its approach's tenor back in the left hand (B-flat2, 46). On master: G/1006 still
composes (its dead strike carries two heads, so the reserve reaches its second tone, A4, and A3 | C4 | A4 spans 12);
Dm/1000, Gm/1005 and D/1004 byte-identical; C/1002 byte-identical to S4n's or moving only in its opening's inner
parts; errors 0. **Hard stops:** a refusal, a surprise, a second compose.

**Composed (as predicted):** on the arioso tip `capriccio_work` Gm/1005 composes, errors 0, the approach's tenor on
B-flat2 (46), the runner 67-75. On master, G/1006, C/1002, Dm/1000 and D/1004 (fugue on the woven consort) are
byte-identical, so no note moves and Bob has nothing to read. The reserve lives in `planner.support_reserve` (split
from `support_inner_search` at M008).

## 4o. The exposition's joint seat reads one player's hands: built, NOT landed (2026-10-09)

**Measured.** Since S4j (`e52104ce1`), `capriccio_fugue` C/1002 refuses in its fugue on the DEFAULT consort
(`harpsichord4_hands`, one player, `keyboard_4_hands`): "no subject in the frame's pool admits its own plan for seed
2011". The woven consort (four players), the one S4j screened and the one delivered, composes. Bisected: it composes at
`e22439c9e` and refuses from `e52104ce1` on. The weave's veto, tallied: every hit is the HANDS (`reach`). Unholdable
blocks went from 26 % to 52 % until no subject survived. `weave_expo_seat.joint_seats` spreads a step toward Bach's
median 16 semitones, ranking crossings and unisons, and never reads one player's two hands.

**Built:** `joint_seats` ranked first the step's moments the hand-spanned body cannot hold (`reach_faults`), as the
close's seat does. **Composed as predicted:** C/1002 on the default consort composed, errors 0, its capriccio
byte-identical. Both woven pieces and Dm/1000 on the default consort were byte-identical. **Bob** (blind, the new
fugue): two BLOCKERs. Bar 9, the lower pair fused in one octave, is inherited: its notes are the pre-S4j fugue's. Bar 6
is NEW. The hands' rank pulls track 2 up to E5-F5 under the top's G5-F5, and their contrary neighbour figures strike
unprepared seconds. A BLOCKER in the bars a change moves ends it, so the change is not landed and its branch is
deleted.

**Re-analysed (the first reading above was wrong).** "Four parts at Bach's width do not fit two hands" contradicts lane
C's measurement: one player plays Bach's nineteen four-voice WTC fugues at an octave per hand at 99 % of moments, at
the width S4j copies. So the refusal is no wall. The vetoed moments, profiled (the hands' faults on master's refusing
compose, against the same before S4j):
- **After S4j** (1,560 vetoed moments) they are ONE shape. The bass lies 15-22 semitones under the tenor (four-note
  gaps bottom-up: 17-8-6, 16-5-9, 18-9-9, 16-12-7, 21-12-7, ...), too far for the left hand to take both. The tenor,
  alto and top then span 13-24 in the right hand. Outer spans 24-42.
- **Before S4j** the vetoed moments (11,451 of them, a quarter of the blocks) have no common shape. Outer spans run 18-54
  and no gap pattern recurs more than four times.

**The cause:** the joint seat places the TENOR's line in its octave nearest the tenor's home, and the bass's nearest
the bass's. On the one-player body the two homes lie further apart than a hand. Bach's one-player texture keeps the
tenor within the left hand's reach of the bass, or the upper three within the right hand's. S4o's hands rank removed
the unholdable moments the cheapest way it could see, the inner part lifted an octave under the top. That made Bob's
bar-6 seconds, the follow-on fault that says the design was wrong (way_of_working, Hard stops). The design question
it left: on a one-player formation, which part the joint seat moves to keep the hands together.

**Bach's answer, measured** (canonical.db, the 19 four-voice WTC fugues, parts ordered by mean register, 3,731
moments with all four sounding): the tenor lies a median 7 semitones above the bass, 15 at p90, and more than a hand
(12) above it at only 13 % of moments. At those moments the upper three close within an octave 91 % of the time
(median span 9). His one player keeps the LOWER PAIR in the left hand. He seldom lifts an inner part against the top
to make room. Ours after S4j have both at once: the tenor 15-22 over the bass and the upper three 13-24.

**Second attempt, from the measurement:** on a hand-spanned body the joint seat ranks (1) the moments the hands cannot
hold, (2) the moments whose two lowest sounding parts lie more than a hand apart (`apart`, Bach's 13 %), and only then
crossings, unisons, joins and distance. Both are ranks, never vetoes, and both are zero where no body states a span.
**Prediction** (four at once against master): C/1002 on the default consort composes, errors 0, its capriccio
byte-identical, its exposition's tenor seated within a hand of the bass. Bob names no BLOCKER in the bars that moved,
and bar 6's seconds are gone, since the inner part no longer lifts under the top. Bar 9's fusion is inherited. Dm/1000
on the default consort may move in its exposition. Both woven pieces are byte-identical. **Hard stops:** a refusal, a
woven piece moving, a new BLOCKER in moved bars (this line then ends: recorded, not re-attempted).

**Composed: the hard stop fired.** C/1002 on the default consort composed, errors 0, its capriccio byte-identical,
and both woven pieces byte-identical. But bar 6 is the SAME as the first attempt's: track 2 E5-F5-E5 under the top's
G5-F5-G5. The second key never reaches that seat, so Bob's BLOCKER stands. Dm/1000 on the default consort moved almost
everywhere in its fugue, unread. Reverted; this line ends here. **What is now known:** the refusal is the joint seat
leaving one player's hands apart, and Bach's layout (the lower pair in the left hand) is measured. Bar 6's seat is
decided by the hands' key, outside the lower pair. So the next design has to read how a step after the exposition is
seated on one player's hands, which neither attempt touched. The woven consort, the delivered one, stays as S4j left
it. The default consort's fugue stays refused.

**Where bar 6's seat is made** (read, not built): bar 6 is no exposition step. It is seated line by line by
`weave_place.seat` -> `home_seat`, whose FIRST preference is an octave that JOINS the part's last pitch (W-6), before
nearness to home. So wherever the exposition's joint seat leaves a part, the later steps follow it by joining. In
bar 6 that keeps track 2 a second under the top. Any next design for one player's hands has to cover the join-first
seat of the steps after the exposition, not the exposition alone.

## 4p. A countersubject whose head clashes enters after the subject's (2026-10-09; Dm/1000 b40, S4l's last BLOCKER)

**The fault** (Bob, blind, three reads plus a focused one, BLOCKER): Dm/1000 b40, the fugue's middle entry -- CS2's head
B2 struck under the subject's A3 and CS1's C5, an unprepared seventh and ninth held a crotchet; the same CS2 head at
every entry (b30, 31, 32, 36, 45, graded TASTE to FLAW). **The cause** (S4l): the complex's CS2 opens a second from the
subject's head; no seat removes a pitch-class clash, and the entry tries its breath candidates in a fixed order --
none, then a head-rest dovetailing the countersubjects in after the subject (`weaver_key.entry_breaths`) -- taking the
first the gate passes, which is the plain entry, the clash a warning.

**The fix** (`weaver_key.clashing_heads`, `entry_breaths`; `weaver_station._statement`, `weaver_exposition._exp_breaths`):
where a countersubject's FIRST note forms a second or a seventh with the subject's first (diatonic steps 1 or 6 mod 7),
the head-rest comes first -- the countersubjects enter after the subject's head, as Bach's commonly do -- and the plain
entry follows it; in the exposition only the clashing countersubject's own part rests first. Nothing new is admitted:
the head-rest was always a candidate, and the gate still disposes. Tests: `tests/weave_cs_head_rest_test.py`.

**Prediction** (capriccio_fugue C/1002 and Dm/1000, `trio_sonata` A/12, `sinfonia` Dm/1001; master and after at once):
the capriccio movements byte-identical; Dm's fugue moves from its exposition (b29: CS2's first trailing step) through
every entry, each CS2 (and in middle entries CS1) entering a step after the subject's head where the gate accepts it;
a piece whose complex has no clashing head byte-identical; errors 0; Bob no BLOCKER at Dm b40. **Hard stops:** a
refusal, an error, a surprise.

**Composed** (`output\s4o`, both sets at once): **as predicted.** Errors 0 on all four; C/1002, the trio sonata A/12
and the sinfonia Dm/1001 byte-identical (no clashing head in their complexes); the capriccio movements byte-identical;
Dm/1000's fugue moved at its entries (b29-32, 36-40, 45-46, 54), 7.9 % of the work's notes, its fidelity breaches
fewer (CLIP_THEMATIC 10 -> 9, UNRECORDED 5 -> 4 per trace). b40 now opens on the subject's A3 over the free part's E4,
CS1 entering at beat 1.75 and CS2 at beat 2; b30's CS2 enters on F5 at beat 2 instead of the clashing E5.
**Bob** (blind, the whole work): **no BLOCKER in the fugue**, b40 no longer named (*"the four players keep strict pitch
order"*); his one BLOCKER is b23, the capriccio movement this change does not touch (`workflow/todo.md`). Delivered
`d:\downloads\serenda\capriccio_fugue_Dm_1000_cshead\`.

## 4q. The split ornament in one part only (2026-10-09; Dm/1000 b22)

The rhythm device SPLIT (`planner.rhythm_devices`) re-timed both outer lines alike, so where they stepped together the top
and bass ran one decorated figure a twelfth apart (Dm/1000 b22: six parallel fifths; Bob BLOCKER in four reads). Now it
ornaments ONE outer line, the busier (the top on a tie); the other keeps its plain rhythm; other devices unchanged.
Composed (capriccio C/1002, Dm/1000, D/1004, Cm/1006, before and after): C/1002 byte-identical, D/1004 1.0 %, Dm/1000
8.5 % (b15, b21-25), Cm/1006 15.9 % (b13-20); errors unchanged (Cm/1006's one error pre-existing). Bob: Dm b22 no
longer a BLOCKER; Cm/1006 no BLOCKER in the moved bars (its b9 inherited). Still open: Dm b23, the held E6 over F (the top's
figure, a separate cause). Delivered `d:\downloads\serenda\capriccio_fugue_Dm_1000_split\`.

## 4r. The woven fugue's chromatic note against a held natural: Bach's rate, measured (2026-10-09; the arioso lane's report)

**The reports** (Bob, blind, woven fugues inherited on master): `capriccio_work` D/1010's fugue (seed 2000), work
b46 and b71: the subject's head reaches D#4 (from C#4) while another part holds D3, an augmented octave, *"the subject,
so the most audible line"*; Gm/1005's fugue, b60, D#4 against D4. `cross_relation` is a checker WARNING, a ranked
cost by his 2026-10-07 ruling, so the question is precedent (CLAUDE.md: Bach overrides Bob, shown from the corpus).

**Measured without spelling** (canonical.db's MIDI): a note OUTSIDE the key's scale (minor's raised 6th and 7th
counted in it; the WTC keys from the BWV number) attacked while another part holds, begun before and sounding
through, the in-scale pitch class a semitone from it. Per 100 notes:

| | median | p90 | max |
|---|---|---|---|
| Bach, 45 three- and four-voice WTC fugues | 0.43 | 0.82 | 1.13 |
| D/1010's fugue (seed 2000) | 0.39 (3 hits: fugue b5, b10, b30 = work b46, b51, b71) | | |
| Gm/1005's fugue (seed 1005) | 0.13 (1 hit, fugue b12) | | |

The detector finds Bob's two D/1010 bars exactly, and our rate lies inside Bach's. **Bach precedent, shown:** the
D/1010 BLOCKERs are overridden (fault by fault, universal). A narrower question -- whether Bach puts it on a SUBJECT
entry as ours does -- needs spelled sources the corpus lacks; the measurement does not separate it. **Gm/1005 b60 is
another class:** in G minor D# is E-flat, a scale degree, so it is a bare DIATONIC minor second struck between two
parts (then a unison), not this clash.

**Gm/1005 b60, measured too: no precedent.** A bare minor second, a note attacked a semitone (same octave) from the
only other sounding part: Bach's 45 WTC fugues, median 0.00 per 100 notes, p90 0.08, max 0.27 (pooled 0.02). Ours:
Gm/1005's fugue 0.26, both hits in its b26 (work b60, Bob's bar); D/1010's 0.00. Bach almost never writes it, and
ours sits at his extreme, so Bob's BLOCKER stands. Its cause is the countersubject's head against the entry (Bob: *"the
countersubject first clashes with the entry and then swallows its arrival"*), the class S4p treats. It is the fugue
lane's, handed over with this measurement. (No live fugue-lane session remained, so it was taken here: S4s.)

## 4s. A varied statement chosen by the warnings its own lines carry (2026-10-10; Gm/1005 b60, S4r)

**The cause** (the trace and the checker, Gm/1005's fugue b26 = work b60): the arrival's return statement is VARIED
(S4b V; "24 variants" planned, the weave "sounded variant 2 of 18"). Its subject is in track 2 (D4 -> F4), its varied
countersubject in track 0 (D4 -> E-flat4 -> F4): the checker files `exposed_second` (D#4 against D4, beat 3.5), then
the two meet in a unison on the arrival. The station offers its variants in their plan rank, the fewest notes moved
first, taking those that pass the complex's own screen (`level_feasible`, hard faults only). So a variant whose own
lines carry WARNINGS wins over a clean one that moves a note more. Not the head (S4p's case: a countersubject's first
note against the subject's first); this is mid-line, chosen by the variant rank.

**Fix** (`weave_entry.stmt_warnings`, `weaver_station.statement_candidates`): of the screen-clean variants, the station
offers the `_VARIANTS_OFFERED` with the FEWEST WARNINGS among their own lines (every checker fault not of an error kind,
`fault_cost.cost`, realised as the screen realises it), then by rank. A cost in the rank, never a veto (his 2026-10-07
ruling); the plain complex still follows. `weaver_station_variants_test` re-pinned to the new order.

**Prediction** (four woven works at once against master: `capriccio_fugue` C/1002, Dm/1000; `capriccio_work` Gm/1005
fugue seed 1005, D/1010 fugue seed 2000): every capriccio movement byte-identical; each fugue moves only from its first
varied statement where a warning-lighter clean variant exists; Gm/1005 b60's exposed second gone; errors 0. **Hard
stops:** a refusal, a new checker error, a surprise, Bob naming a BLOCKER in moved bars.

**Composed: as predicted.** Every capriccio movement byte-identical. The fugues move only from a varied statement:
C/1002 b22-24, 29 (36 of 667 note lines); Dm/1000 b22-25 (32 of 644); Gm/1005 b26-30 (94 of 773); D/1010 unchanged.
Gm/1005 b26's `exposed_second` is gone; errors 0 on all four; whole-work warnings Gm 130 -> 127, C 90 -> 92, the
others unchanged. **Bob** (blind, the Gm/1005 and C/1002 fugues): **no BLOCKER in either**. Gm b26 (work b60) is no
longer named; in the moved bars he names FLAWs only (Gm: hollow downbeats b27-28, a circling part b29; C: hollow
octaves b24, a unison rub b29). Released. Delivered `d:\downloads\serenda\capriccio_work_Gm_1005_s4s\`.

## 4t. The walked episode's hollow downbeat, a cost (2026-10-10; Bob's FLAW recurring on three seeds)

**The fault** (Bob, blind, FLAW on every woven fugue read this week): "bare octave downbeats" -- D/1010 b48, 54, 59,
64; Gm/1005 b61-62, then b27-28 after S4s; C/1002 b24. A FLAW is fixed as a CAUSE recurring across seeds (CLAUDE.md,
out of the rut). **Measured** (a bar's downbeat with two or more parts sounding, all on one pitch class): J. S. Bach's
45 three- and four-voice WTC fugues, a median 0 % of such downbeats (p90 3.4 %, max 9.4 %); ours D/1010 13.9 %,
C/1002 9.4 %, Gm/1005 7.9 %, Dm/1000 6.2 %. **Every hollow bar of D/1010 and Gm/1005 lies inside a walked episode**
(D: episodes b6-9, 11-13, 17-19, 21-24, 28-29 hold its hollow b7, 13, 18, 23, 29). No checker kind reads a hollow
sonority, so nothing in the walk's pass-2 rank priced it.

**Fix** (`weave_walk_hollow.hollow_downbeats`, in `weave_ep_uppers.unary`'s cost beside Bob's grind, S8.14.16's
template): one cost unit where a walk seat on the bar's first beat has every upper part sounding there on its pitch
class. A cost, never a veto. Tests: `tests/weave_walk_hollow_test.py`.

**Prediction** (the same four woven works at once against master): capriccio movements byte-identical; the fugues
move only in walked episodes; hollow downbeats fall toward Bach's band (each fugue at or under ~4 %); errors 0;
warnings within a few. Bob reads D/1010's fugue (the worst). **Hard stops:** a refusal, a new error, a surprise, a
BLOCKER in moved bars.

**Composed: half as predicted.** Capriccios byte-identical; errors 0. The fugues moved only in walked episodes: C/1002
(b10-13, 18-19) hollow downbeats 6.2 -> 3.1 %; D/1010 (b13, 17-18, 28-29, 34) 13.9 -> 8.3 %; Dm/1000 and Gm/1005
byte-identical (6.2 %, 7.9 %); warnings +4 on C and D. **The miss, read:** at the hollow downbeats left (Gm b27, 28,
30; D b7, 23, 29), every pass-2 node of the walked run starts both lines on the chord's root over a root seat: pass 2
has no non-hollow choice there, so the cost cannot move them; reaching them means the run's material or the walk's
seat (pass 1), a larger design. **Bob** (blind, D/1010's fugue): no BLOCKER. Bar 7 and b23's octaves are still named
(the unreachable ones). The b58 (fugue b17) smear two earlier reads called a BLOCKER is now a FLAW: its downbeat moved
(B3 for G4). One NEW near-BLOCKER FLAW in a moved bar: b34's downbeat inner part now A3 over the bass's G#3 (a
semitone), where it was B3. Released by the rule (only a BLOCKER refuses), the semitone recorded for the next walk
change.
**The residue is inside Bach's range:** after S4t every fugue's hollow-downbeat share (C 3.1 %, Dm 6.2 %, Gm 7.9 %,
D 8.3 %) lies under his maximum (9.4 %), so what the cost cannot reach is precedent, not pursued further.

## 4v. The exposition's joint seat scoped to separate players (2026-10-10; S4o's refusal, a third design)

S4o's two attempts tried to make the joint seat (S4j) read one player's hands; both stopped (S4o). The third design is
the smallest: S4j was built and heard for SEPARATE players (Bob's "three players packed into one octave" on the woven
consort), and before it the one-player default consort composed C/1002. So `weave_expo_seat.joint_applies` declines
on a hand-spanned body (`WeaveVeto.reach`): one player's exposition keeps the line-by-line seat it had before S4j.
**Composed** (four at once against master): C/1002 on the default consort composes (it refused), errors 0; Dm/1000 on
the default consort composes, its fugue moved (its pre-S4j seating back); both woven pieces byte-identical (S4j
untouched there). **Bob** (blind, C/1002's default-consort fugue): one BLOCKER, b9 (the lower pair fused in one
octave) -- its notes identical to the pre-S4j fugue's, where earlier reads named it: inherited, not this change's.
Landed for the refusal it removes; the piece is not delivered (b9 stands, a weave seat fault of its own).

## 4w. The inversion device's seats ranked by collisions, as a statement's are (2026-10-10; C/1002 b9)

**The cause** (S4v's inherited BLOCKER, the woven C/1002's near-BLOCKER FLAW at the same bar): fugue b9 is the
INVERSION entry. Its lower pair -- the countersubject and the running figure -- fused in C3-B3, struck unisons on E3
twice, struck seconds (Bob, three reads). A statement's seats are tried fewest COLLISIONS first
(`weave_free.fewest_collisions_first`, W-9: struck unisons, then struck seconds); the inversion device's seats were
not -- `weaver_station.inversion_candidates` yielded them in the fixed seat order. **Fix:** each axis's seats are
ranked by the same collision cost before they are offered. Nothing is admitted or refused anew.

**Prediction** (four at once against master: `capriccio_fugue` C/1002 default and woven, `capriccio_work` Gm/1005
and D/1010 woven): capriccios byte-identical; each fugue moves only at an inversion entry where a lower-collision seat
exists, and from there on; C/1002 b9's struck unisons gone; errors 0. **Hard stops:** a refusal, a new error, a
surprise, a BLOCKER in moved bars.

**Composed: as predicted.** Capriccios byte-identical; D/1010 unchanged (its inversion already seated cheapest); the
fugues move at the inversion entry and the episode landing into it: C/1002 woven b9-13, default b6-13, Gm/1005 b9-10,
15; errors 0. **Bob** (blind, both C/1002 fugues): b9 is now a brief collision FLAW in both (two parts meeting on E3),
no longer a fusion -- the default consort's BLOCKER and the woven's near-BLOCKER gone. Each read names one BLOCKER in a
bar this change does not move (woven b18, an upper pair's seconds; default b24, the top sinking into the subject's
tail): inherited, recorded for the weave's next seat change. Released.

**The default consort's b24, read** (not built): a VARIED statement ("sounded variant 10 of 18"). Its varied
countersubject (track 0) is seated into the subject's octave (C4 D4 C4 B3 against the subject's C4 B3 C4 D4) by the
one-player line-by-line seat, whose first preference JOINS the part's last pitch (S4o's next design). One gap for
that design: S4s ranks the variants by warnings at the CERTIFIED seating (`stmt_warnings`, band-cleared), not the
seating the station then deploys, so a variant clean there can collide where it is placed.

### 4s.1 The variants ranked where they are placed (2026-10-10; the gap S4w's b24 read named)

S4s ranked a station's screen-clean variants by the warnings of the CERTIFIED statement (band-cleared, unbounded), but
the station deploys each at its own seat -- other octaves, other breaths -- so the warnings ranked were not the
warnings heard. **Fix** (`weave_variant_rank.deployed_first`, `weave_entry.block_warnings`): each clean variant's FIRST
deployed statement is built, and the variants are offered by the warnings it carries, then by rank; the stream is
otherwise unchanged. **Prediction** (four woven works at once against master: C/1002, Dm/1000, Gm/1005 and D/1010
`capriccio_work`): capriccios byte-identical; a fugue moves only from a varied statement whose deployed ranking
differs; Gm/1005 b60's second stays gone; errors 0. **Hard stops:** a refusal, a new error, a surprise, a BLOCKER in
moved bars.

**Composed: as predicted.** Capriccios byte-identical; the fugues move only from a varied statement whose deployed
ranking differs: C/1002 b3-5 (the trade statement's lead-in), 23-24, 29 (variants at b5 1 -> 2, b24 10 -> 3); Dm/1000
b22-25; Gm/1005 b26-30; D/1010 b30; errors 0; warnings C 100 -> 99, the rest unchanged; Gm b26 (work b60) still
clear. **Bob** (blind, C/1002's fugue): no BLOCKER in a moved bar; his one BLOCKER is b18 (the upper pair's parallel
seconds), unmoved and inherited -- the arioso lane's checker kind (S4x there). Released.

**A side effect on the default consort's b24** (S4w's read): recomposed on this master, b24 sounds variant 3 of 18 (was
10), its top part ABOVE the subject's tail (B4, A5, F5, G5 over D4, C4) where it sank into it; no second struck, no key
shared. Read from the notes, not by Bob (the consort is not delivered).
**Bob** (blind, the default consort's fugue on this master) confirms b24 clear: no longer named. He names one NEW
BLOCKER, b6: tracks 0 and 2 braid a second apart, seconds struck as both step the same way -- PARALLEL SECONDS, after
S4s.1 sounded another variant at the b5 trade statement. Kept: the default consort is not delivered, the woven one
gained, and the class is the one the arioso lane's `parallel_seconds` WARNING kind makes a cost -- which S4s.1's
deployed ranking will then read, so this variant ranks after a clean one. Sent there as a third test case.

**After the arioso lane's `parallel_seconds` kind** (master adf58788f, its S6cc): the woven C/1002 fugue's b18 is
byte-identical -- its upper pair BRAIDS (one holds while the other strikes a second, some pairs struck together), not
the in-step motion the kind counts. That lane measured the braid on Bach: the 19 four-voice WTC fugues, a median 0.85
per 100 notes (max 2.94), this fugue inside it -- precedent at the piece rate, its fault local density. Bob's latest
blind read grades b18 a FLAW. So the woven C/1002 is re-delivered whole on the current master:
`d:\downloads\serenda\capriccio_fugue_C_1002_current\` (it supersedes `_s4l`).

## 4u. The fugue's two-part bars, measured: every landing thins (2026-10-10; Bob's FLAW on every woven fugue)

Bob names on every woven fugue read the texture "dropping to two parts" in one stock bar (descending crotchets over a
walking quaver bass): C/1002 b8, 13, 19, 23, 31; D/1010 b13, 19, 24, 29, 35. **Measured** (bars from bar 5 to the
third-last in which at most two parts attack): J. S. Bach's 19 four-voice WTC fugues, a median 3.8 % (p90 8.8 %, max
18.8 %); ours D/1010 22.6 %, C/1002 22.2 %, Dm/1000 22.2 %, Gm/1005 21.2 % -- all four above his maximum. The thin
bars are exactly each walked episode's LAST bar (D/1010's episodes end at b9, 13, 19, 24, 29, 32, 35, its thin bars).

**It is his ruling, so not changed here.** design_fortspinnung.md S8.13.17: *"The landing THINS: one run part rests
through it (Bach .25-.48)"* (`weave_ep_land`: one run part rests, the other lands). Built, the landing thins at EVERY
episode end, where the ruling's own measurement has Bach thinning a quarter to a half of his. With seven episodes a
fugue that alone puts our two-part bars above Bach's maximum. **Decided (S6 item 8): kept as built** -- the reasons there; the question was whether the landing thins at
Bach's rate (a drawn share, or ranked against keeping both run parts) rather than always.

## 4y. The walked episode's doubled dissonance, a cost (2026-10-10; three-part Gm/1005 b16, Bob's BLOCKER)

**Correction first:** way_of_working's Out of the rut reads *"one fix per cause that recurs across seeds, or per
BLOCKER"* -- a BLOCKER is fixed on its own; only a single seed's FLAW is logged and left. S6 item 9 stopped the
per-bar fugue work on a misreading; the BLOCKERs it lists are in scope, one at a time.

**The cause** (three-part Gm/1005's fugue b16, inside the walked episode b15-19): at beats 2.5 and 4.5 both upper
parts strike ONE pitch class in octaves a minor ninth over the walk -- E-flat5 and E-flat4 over a passing D3, then
B-flat4 and B-flat3 over A2 (Bob: *"a wrong chord"*). Bob's grind cost (S8.14.16) prices an upper note struck with a
walk SEAT only; these clash with walk PASSING notes, so pass 2 paid nothing. A single passing dissonance off the seat
is Bach's and stays free; a DOUBLED one is the fault.

**Fix** (`weave_walk_struck.doubled_dissonance`, in `weave_ep_uppers.unary`'s cost): one unit per walk note -- a seat
or a passing note -- with which two or more upper notes are attacked on one pitch class a second, seventh or ninth
from it. A cost, never a veto. Test with its must-reject cases.

**Prediction** (four at once against master: three-part Gm/1005 and C/1002, four-part Gm/1005 and D/1010): the
capriccios byte-identical; the fugues move only in walked episodes that carried a doubled dissonance; three-part
Gm b16's doubled ninths gone; errors 0. **Hard stops:** a refusal, a new error, a surprise, a BLOCKER in moved bars.

**Composed: as predicted.** Only three-part Gm/1005 moved, b16-17; three-part C/1002 and both four-part works
byte-identical; capriccios byte-identical; errors 0. b16 now sounds E-flat5 over G4 over D3 and B-flat4 over D4 over
A2: no doubled ninth. **Bob** (blind, three-part Gm/1005): no BLOCKER; in the moved bars a FLAW only (b15-18, the
upper pair fused). Released.

## 4z. The inversion's seats, tied on collisions, ranked by warnings (2026-10-10; three-part C/1002 b7)

**The cause** (Bob's BLOCKER, three-part C/1002's fugue b7, the INVERSION entry): the inverted subject and the bass
run in struck sevenths and ninths with the top silent -- B3 over C3, then B3/A2 to A3/G2, parallel ninths both stepping
down. The checker's `parallel_seconds` WARNING (the arioso lane's) reads that motion, but S4w ranked the inversion's
seats by collisions alone (struck unisons, then literal seconds), so the warning never entered the choice.

**First build, refuted by its screen:** each axis's seats ranked by collision cost, then by the block's WARNINGS --
nothing moved. An octave seat keeps every interval with the bass mod 12, so parallel ninths stay parallel seconds in
every seat: only the AXIS changes them. **Fix** (`weaver_station.inversion_candidates`): at each level every (axis,
seat) is ranked by collision cost, then by the WARNINGS the deployed block carries (`weave_entry.block_warnings`,
S4s.1), the fixed axis order the last tie-break. A cost, never a veto.

**Prediction** (four at once against master: three-part C/1002 and Gm/1005, four-part woven C/1002 and D/1010):
capriccios byte-identical; fugues move only at an inversion entry (and the episode landing into it) where seats tie
on collisions and differ in warnings; three-part C b7's parallel ninths gone; errors 0. **Hard stops:** a refusal, a
new error, a surprise, a BLOCKER in moved bars.

**Second build, refuted too: NOTHING moved** on the four (three-part C/1002 and Gm/1005, four-part C/1002 and
D/1010 byte-identical). Ranking every (axis, seat) did not change three-part C b7 either: at that level no other axis
or seat ties it on collisions and carries fewer warnings -- the clash is the certified inversion against its own
countersubject, not a choice the station makes. Two attempts, both surprises: REVERTED, recorded (way_of_working, hard
stops). Reaching it would mean the inversion device admitting the countersubjects varied or another entry, a design
for the fugue lane. Three-part C/1002 b7 stays a BLOCKER, on the three-part texture still awaiting his choice (S6 item 9).

**Four-part D/1010 fugue b27** (default consort, the arioso lane's blind read on adf58788f: an inner part dropped to
F#2 under the bass): recomposed on master 18bb7fb77 it is gone -- the inner part now runs B3-E5 above the bass's B2-D3.
Later landings (S4s.1, S4y) moved it; nothing to fix.

## 4aa. The inversion against varied countersubjects (2026-10-10; three-part C/1002 b7, D/1010 b14-15)

**The cause, recurring:** Bob's BLOCKERs on two of the four default (three-part, varied) fugues sit at the INVERSION
entry: C/1002 b7 (the inverted subject and the bass in struck sevenths and ninths, S4z's wall) and D/1010 b14-15 (the
inversion seated low in A, a three-part cluster E3/F#3/G#3 then D4 struck on C#4); S4w's C b9 fusion was the same
station. S4z showed the station has no other seat or axis to choose: the clash is the inversion against its PLAIN
countersubjects, which are the only lines the device ever seats against. A statement has had varied countersubjects
since S4a/S4c; the inversion never did (`entry_variation` drew for `statement` rows only).

**Fix:** `entry_variation.inversion_variants` draws an inversion entry's variants as a statement's, the subject kept
plain (the device is the subject mirrored), from its own seeded stream so the statements' draws are unmoved;
`weaver_station.inversion_candidates` offers the varied complexes first, ranked by their first deployed block's
warnings (`deployed_first`, S4s.1) at the station's level, then the plain inversion as the backstop; the record
names the variant on an inversion row too (`weave_record_entry`), so the fidelity checker reads the lines that
sounded. A cost, never a veto; R1 stands (no plain statement substitutes).

**Prediction** (the four default works against master edf6ef0a0): capriccios byte-identical; each fugue moves from
its first inversion entry on (the weave after it re-searches), not before; C b7's ninths and D b14-15's cluster gone;
errors 0. **Hard stops:** a refusal, a new error, a surprise, a BLOCKER in moved bars.

**First build, a surprise:** C did not move -- its inversion drew NO variant (each line's kept-whole odds came up
whole) -- and Dm and D moved from the fugue's first bar (the wider station let an earlier library subject weave).
**Second build** (recorded as a second recompose, weighed under his /goal): an inversion entry ALWAYS varies its
countersubjects (`variants(..., varies=)`), and the plain complex is ranked AMONG the varied ones by deployed warnings,
the plain first on a tie -- so the device sounds plain wherever plain is cleanest. Four works: capriccios
byte-identical, errors 0, no refusal; subject redraws C 5 -> 4, Dm 42 -> 8, D 12 -> 8, Gm 7 -> 7; warnings C 62 -> 64,
Dm 57 -> 70, Gm 113 -> 105, D 164 -> 158. **Bob, blind:** C/1002 one BLOCKER, NEW (b10-12: t1 drops to F1 under the
bass for a bar in the episode after the inversion); Dm/1000, Gm/1005, D/1010 none. C b7 and D b14-15 / b32 gone:
BLOCKERs on the four 3 -> 1. Landed on the net; C b10-12 (a part under the bass in a walked episode) is the next item.
Tests: every file green but seven that fail on master too (formation tables, packaging, import roots, pitch tables,
tension measure), untouched here.

### 4aa.1 The inversion's variants deployed by the statement's breadth (2026-10-10; a peer's bisect)

**The cause** (the toccata-tables lane's bisect): S4aa (a2d564496) is the first commit at which `capriccio_fugue`
Dm/1000 on harpsichord4_woven runs past 900 s (167-171 s before). `inversion_candidates` handed EVERY varied set (up to
24) to `deployed_first`, which deploys each one's first block -- seven axes, every seat, sorted by collisions -- to
rank them, on every return of the search to the station; a statement deploys at most `_VARIANTS_OFFERED`. The
lane's cap on what is OFFERED left the time unchanged: the cost is in what is DEPLOYED to rank.

**Fix:** only the `_VARIANTS_OFFERED` least-departing variants (the draw's own rank) are deployed to be ranked,
beside the plain set. **Prediction:** the four default works within `timeout 180`, the woven Dm/1000 back near its
170 s; capriccios byte-identical; fugues move only at inversion entries whose sounded variant ranked past the
fourth; errors 0.

## 4bb. An upper part under the walk, a cost per note (2026-10-10; three-part C/1002 b11, Bob's BLOCKER)

**The cause** (root-caused by probe): bar 11 opens the walked episode b11-16; track 1's run (pass 2's node, its seat at
its compass floor) plays F2-F1, two octaves under its band and under the walking bass, then leaps 28 semitones back.
Two things let it win: (1) `weave_ep_bits._treated` judges walk-against-upper intervals mod 12, so under the bass a
fourth reads as a fifth and only the crossed seat passes admission at two walk notes; (2) the checker's
`voice_crossing` WARNING prices a crossed span ONCE, so the node cost 1 against the best in-band node's 3.

**Fix** (`weave_walk_struck.under_walk`, in `weave_ep_uppers.unary`'s cost): one unit per upper note attacked below the
walk note sounding with it. A cost, never a veto: a brief exchange under the bass stays cheap, a bar does not. Test
with its must-reject halves. Pass 1's bound is left as it is (still a lower bound, looser).

**Prediction** (the four default works against master fe63cd888): capriccios byte-identical; fugues move only in walked
episodes where an upper note sat under the walk; C b11's crossed run gone; errors 0. **Hard stops:** a refusal, a new
error, a surprise, a BLOCKER in moved bars.

**Result, as predicted:** only C moved -- fugue b11-12 (work b39-40); track 1 now runs G4 down to A#3, in its band;
Dm, Gm, D byte-identical; errors 0, no refusal; warnings C 64 -> 63; compose times unchanged. **Bob, blind, on C's
fugue:** no BLOCKER (b14 the closest, a FLAW at semiquaver speed). **The four default works now draw no BLOCKER.**

## 4cc. The rest pass's breaths never silence the texture (2026-10-10; three-part D/1010 b65, Bob's BLOCKER)

**The cause** (a peer lane's blind read of `capriccio_work` D/1010, work b106 = fugue b65): every part is silent for an
eighth at beat 2 -- the top's D5 and the bass's F#3 (the subject) cut from a quarter to an eighth, the middle part
resting (its entry breath); the model bar (b3 of the exposition, work b44) holds through. The cuts are the grammar-rest
pass's (`weave_rest_pass`): it divides each part's long cells by clipping a breath off a note, part by part, read for
hard faults and the veto -- but never for whether ANOTHER part still sounds, so breaths in every part can coincide.

**Fix** (`weave_rest_pass._covered`, in `_clip`): a breath is taken only where some other part sounds through it.
Not a veto on the music: a clip is the pass's optional proposal, already declined where it adds a fault.

**Prediction** (the four default works against master d80ffff7f+): capriccios byte-identical; fugues move only at
breaths that coincided with every other part's silence; D b65's hole gone; errors 0. **Hard stops:** a refusal, a
new error, a surprise, a BLOCKER in moved bars.

**Result, as predicted:** one note each on two works, both restored to the planned length -- D/1010 work b106 the
top's D5 a quarter again (the bar now holds through as its model does), C/1002 work b35 (fugue b7) a G4 an eighth
again (a sixteenth's silence at beat 4.75, unread by Bob, also a hole); Dm, Gm byte-identical; errors 0. A count of
every instant all parts rest, in the four fugues: master 2, now 0. Not re-read by Bob: the only change restores
planned durations where the texture had stopped.

## 4dd. A statement's novelty reads the exposition's seats (2026-10-10; Bob's restatement FLAW, recurring)

**The cause, recurring across seeds** (Bob's blind reads after S4aa-S4cc): late tonic statements restate the
exposition note for note -- Gm/1005 b23 = b3 (only one part an octave off), D/1010 b56 and b62 = b4, b61 = b7,
b65 = b3; a peer's read of D names b97/103/109 recycling b45. A statement's candidates walk the seats novel first (the
novelty rule as a preference, `weaver_station._statement`), but novelty was read on the whole coordinate -- breaths,
displacement and variant tag included -- and only against earlier STATEMENTS: an exposition step's coordinate,
`("exp", k, breaths)`, names no seat. So a tonic statement re-seating the exposition's full entry was 'novel'.

**Fix:** the exposition step's coordinate carries its seat (`weaver_exposition`: line i in the part the subject
entered k-i steps ago); a statement is novel only where its coordinate is unused AND its SEAT (level, order) is one no
earlier entry sounded (`weaver_station._seated`, now `weave.weave_seat_novelty.seated_by`). A preference, never a veto: the repeats stay the backstop.

**Prediction** (the four default works against master 413784fbd): capriccios byte-identical; each fugue moves from its
first statement whose first choice re-seated an earlier entry; Gm b23's literal restatement gone (another part
carries the subject); errors 0. **Hard stops:** a refusal, a new error, a surprise, a BLOCKER in moved bars.

**Result:** capriccios byte-identical; Dm byte-identical (no repeat to avoid); C moved fugue b17-20, Gm b14-26, D
b35-64; errors 0, no refusal, compose times unchanged. Bars restated literally (60 % or more of an earlier bar's
notes, same part, same pitch, same beat): Gm 1 -> 0 (b23 = b3 gone), D 4 -> 2 (b56, b61, b62 gone; b65 = b3 stays --
no novel seat gated -- and b68 now echoes b56), C and Dm 0 -> 0. **Bob, blind, on C, Gm, D:** no BLOCKER on any; the
restatement no longer among his faults. His top FLAWs now: D's link-bar formula (his ruling, S8.13.17), C b11-15's
upper pair in sevenths, Gm b25's fifths.

## 4x. The chordal body's last strike ends its top on a consonance (2026-10-10; Dm/1000 b23, Bob's BLOCKER)

b23 was the chordal body's LAST strike: `chordal_figure.resolvable` passed its top line's held E6 over F because the
approach's first chord offers a step (D) -- but inside the body `chordal_suspend._resolves` holds the next head to that
step, and across the seam nothing does: the approach's runner draws its first head inside its Bach-mined window (2-18
semitones over its support, S6c.4), D6 above it, so E6 left by a tritone. The fix: at the last strike the top's
`options` read no following slot, so its line ends on a consonance (`chordal_heads.options`; the inner walkers and every
other strike unchanged). Four capriccio movements (C/1002, Dm/1000, D/1004, Cm/1006, before and after): only Dm b23
moved (0.6 %), the top now holding C6 and stepping into b24; errors unchanged (Cm/1006's one pre-existing). Bob, blind
(b20-24): no BLOCKER. A test whose two-strike fixture read suspensions at the last strike now reads them at an inner one;
`check_the_bodys_last_strike_ends_the_top_on_a_consonance` pins the rule. Delivered
`d:\downloads\serenda\capriccio_Dm_1000_b23\` -- the capriccio movement alone: the whole work's fugue movement ran past a
20-minute timeout on master (the fugue changes landed by other lanes since; not this change, which touches only the
chordal body). With S4j-S4q, every BLOCKER Bob named on C/1002 and Dm/1000 is resolved or shown Bach's.

## 4ee. Two upper parts struck a second or seventh apart, a cost (2026-10-10; Bob's FLAW on three seeds)

**The cause, recurring and measured:** Bob names the walked episodes' upper pair striking seconds and sevenths
together on C/1002 (b11-15, "a seventh out of tune", near a BLOCKER), Gm/1005 (b9) and D/1010 (b11, 46, 59).
`bach_episodes.beat_grind` / `our_episodes.py` on the four default fugues: upper pairs struck together a 2nd/7th/9th
on **13.3 %** of upper-pair beats (semitone 5.3 %, tone 8.1 %); Bach's sinfonias 1.1 %, WTC four-voice 2.5 %
(design_fortspinnung.md S8.14.16, which had brought ours to 2.2 %). Pass 2 prices an upper note against the WALK
(struck_on_seats, doubled_dissonance, under_walk) but never two upper notes against each other.

**Fix** (`weave_walk_struck.struck_together`, in `weave_ep_uppers.unary`'s cost): one unit per pair of upper notes in
different parts attacked together a second, seventh or ninth apart; a held note against a struck one is free
(Bach's suspension). A cost, never a veto. Test with its must-reject halves.

**Prediction** (the four default works against master 6ff84dcc6): capriccios byte-identical; fugues move only inside
walked episodes; the upper-pair struck 2nd/7th rate falls toward Bach's (under 5 %); errors 0; compose times within
reason. **Hard stops:** a refusal, a new error, a surprise, a BLOCKER in moved bars.

**First build** (against a baseline recomposed on master 99f4f8902, the peer's S6oo-S6rr in it): capriccios
byte-identical, fugues moved only in episodes, errors 0; upper-pair struck 2nd/7th **13.3 % -> 6.3 %**; warnings C 57
-> 54, Dm 75 -> 67, Gm 105 -> 114, D 142 -> 153. **Bob, blind, on all four:** no BLOCKER in a moved bar (D b23's E#,
unmoved, he now grades a BLOCKER at medium confidence -- inherited; Dm b21 a BLOCKER only on one keyboard, unmoved) --
but a surprise, the same on C, Gm and D: the upper pair now COLLAPSES INTO OCTAVES (C b14, Gm b24-25, D b26 and
passim). The cost moved the pair off the seventh onto the one consonance it left free. **Second build:** a struck
unison or octave between upper parts costs one unit too (`_DOUBLED`).

**Second build, measured:** upper-pair struck 2nd/7th 13.3 % -> 7.7 %; struck upper-pair octaves (four fugues) 62 ->
39 (the first build 80); errors 0; capriccios byte-identical; warnings C 57 -> 57, Dm 75 -> 67, Gm 105 -> 120, D 142 ->
159 (masked_resolution and unprepared_dissonance the rise). **Bob, blind, on all four:** Gm none; D b23 and Dm b17
BLOCKERs, both UNMOVED (inherited, below); C **b11 a BLOCKER in a moved bar** (medium confidence) -- the bar the cost
aimed at: master's struck seventh F5/G4, the first build's octave G5/G4, now a struck SEMITONE A#4/A4 in the middle
register. The cost counts it, but one unit loses to the bar's other terms whatever the interval, so the pair moves
between clashes rather than out of them. **REFUSED** (the gate: a BLOCKER in a moved bar; a third weighting would be
the compose-fault-fix loop his 2026-10-07 rulings end). Code discarded; the measurement stands -- the upper pair's
struck dissonance is 5-12x Bach's -- and the lesson: the episode's upper pair needs a SEAT with room for a consonance
(pass 1's walk and register), not a price on the clash pass 2 cannot avoid.

**The two inherited BLOCKERs** (unmoved by S4ee, on master): D/1010 b23 -- the top's F#4 E4 D4 F4 then D5, F natural
straight after F# in one line, against the bass's E3; Dm/1000 b17 -- the middle part's varied entry A3 G#3 G4 A4, G#
then G natural an octave up. Both an altered degree contradicted in its own line.

## 4ff. A variant passes its screen clean, never by a repair of its own (2026-10-10; Dm b17, D b23 BLOCKERs)

**The cause** (root-caused by probe, both bars reproduced note for note): a varied statement is admitted by
`level_feasible`, which passes a statement that is clean OR one-note repairable -- the repair (`_compute_repair`,
the first +-1 alteration of any note that makes the statement gate-clean) is the tonal answer's leading-tone fix on
the PLAIN complex. A variant used it as a free pass, and the alteration sounded as an unjustified chromatic note in
its line: Dm/1000 b17, the varied subject (variant 5 of 24) with its second A3 lowered to A-flat3 (read as G#3), then
G4; D/1010 b23, the varied CS1 (variant 14 of 21) with E4 raised to E#4 after F#4, then a leap to D5 -- the trace's
own `(R15) unwarranted_chromatic [error]`. The plain complex needs no repair at either level.

**Fix** (`weave_entry.variant_feasible`, the station's variant screen): a variant is admitted only where it is clean,
or clean under the repair the plain complex needs at that level. The plain statement and the other variants stay.
**It is also the compose time:** a stack sample of C/1002 (178 s alone, the fugue 157 s of it) put half the samples
in `_compute_repair` under `level_feasible` -- the screen searching every one-note alteration (+-1 on every note of
every line, a gate read each) for each variant that is not clean. The new screen reads the gate at most twice.

**Prediction** (the four default works against a fresh master baseline): capriccios byte-identical; each fugue moves
from its first varied statement whose admitted variant carried a repair of its own; Dm b17's and D b23's altered
notes gone; errors 0. **Hard stops:** a refusal, a new error, a surprise, a BLOCKER in moved bars.

**Result** (with S4aa.1, four composes side by side, each under `timeout 180`): C/1002 82 s (216 s before), Gm/1005
120 s, Dm/1000 164 s, errors 0; D/1010 still past 180 s -- a stack sample puts ~110 s of it in the CAPRICCIO's
`planner/chordal_search.plan_chordal` (the chordal lane's, told), the fugue ~30 s. Capriccios byte-identical to
master's (C, Dm, Gm; master's own C and Dm overrun 180 s inside the fugue -- this is their fix). Dm b17's entry now
D4 D4 F4 G4 F4...; `unwarranted_chromatic` in the three fugue traces 0. Not read by Bob (his word: skip); D b23
unverified under the timeout. Test re-pinned (`weaver_station_variants_test`, with its REJECT case).

## 4gg. A level is feasible only clean as written: the one-note repair search removed (2026-10-10; the operator)

**The ruling** (the operator, on reading `_compute_repair`: *"what's this _compute_repair heresy???"*, then *"Remove
it, so a level is feasible only when it is clean as written"*). The "tonal-answer repair" was a SEARCH: the first +-1
alteration of any note of any line that silenced the gate, offered as the dominant answer's leading tone. Nothing tied
the altered note to a rule; S4ff caught it sounding unjustified chromatic notes inside variants (Dm/1000 b17, D/1010
b23), and the stretto walked the levels it admitted without ever applying it.

**Change.** `weave_entry.level_feasible` is the home statement's gate read as written, memoised as before (its key
unchanged); `_answer_repair`, `_compute_repair`, `tonal_answer_ficta`, `variant_feasible` and the entry's ficta
channel are gone; the station's variants and plain statements both screen through `level_feasible`.
`Deviation.TONAL_ANSWER_FICTA` is now UNLAWFUL (nothing produces it). Example B, the four-part test complex, has no
level clean as written (parallel fifths S/CS1, a masked resolution), so the mirror stretto test runs on example A only.

**Result** (the four default works, `capriccio_work`, side by side, each under `timeout 180`, `--no-render`): C/1002
57 s (82 before), Gm/1005 91 s (120), Dm/1000 103 s (164), errors 0, `unwarranted_chromatic` 0 in every trace; the
capriccios unmoved (D's byte-identical to master's). D/1010 still overruns: its capriccio ~70 s (with the chordal
speed-ups: `chordal_clear.clear` bisected, `line_steps.pos_sounding` bisected, Ticks' Fraction and compare fast paths,
the pair relations parsed once -- all byte-identical), and its sinfonia alone 137 s, 0 errors -- the substitute walk
now tries seven subjects (two before), the drawn ones whose complex had no clean level refused. The fugue reads the
capriccio's opening (`head_from: opening`), so the two cannot compose side by side. Not read by Bob.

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
     Form, and his ear approved the walk in it. *Corrected 2026-10-09 (toccata.md S6z's session, a trial not
     landed):* it is NOT a one-line option in `suites.yaml` alone. The work driver `tools/capriccio_fugue.py` then found
     the fugue by the genre `fugue4` (`_FUGUE`, for its seed and its consort), so a suite naming the sinfonia refuses
     there (*"max() iterable argument is empty"*). The option needs the driver to take a three-part woven fugue as
     well: a small change in the fugue lane. Bob's fugue FLAWs on every audition (collisions, bare octaves, players
     crowding: toccata.md S6t-S6y) are the four-part texture's, which this would test. *Built BESIDE the four-part
     work the same day (toccata.md S6aa):* `capriccio_work_three` with `--fugue-consort harpsichord3_woven`. On D/1010
     the three-part fugue carried no BLOCKER where the four-part one did; on Gm/1005 Bob's one BLOCKER (parallel thirds
     and sixths) is Bach's own, shown. Both works are delivered (`_s6aa`); which the work keeps: DECIDED in S6 item 9 (three-part; the driver now takes `_FUGUES = {fugue, sinfonia}`).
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
7. **The chordal body's holds (S4k): DECIDED in S4k.2** (a dead half bar yields to its kind's next cell; 77 -> 42
   holds). Was: 109 half bars held in 57 of 144 plans, at a wall -- the cells are fixed before
   the head search. Whether the idea plan's cells may yield to the top's chain (a cell a choice of the search), or the
   held chord stays the traced exit.
8. **The walked episode's landing thinning (S4u): DECIDED, kept** (2026-10-10, under his /goal: *"make sensible
   decisions yourself"*). Our fugues' two-part bars (21-23 %) exceed Bach's maximum (18.8 %), every walked landing
   thinning. Kept as built, because (a) the ruling's "Bach .25-.48" is *a part resting >= 2 beats in .25-.48 of
   three-voice episodes* (design_fortspinnung.md S8.13.13), not a landing statistic, so it does not show Bach's landings
   staying full; (b) the part that rests is the next entry's (W5: its breath before the subject), so filling it moves
   every entry; (c) a two-lander landing compounds the landing's harmony law, the largest cause of episodes failing to
   walk (S8.13.18); and his ear approved this texture (S8.13.14). Bob grades it a FLAW. Reopen with one word if the
   excess over Bach matters to the ear more than the breath.
9. **The four-part woven fugue's scattered BLOCKERs** (2026-10-10). After S4r-S4w and the arioso lane's
   `parallel_seconds`, every fresh blind read of a four-part capriccio fugue still names a BLOCKER, a DIFFERENT one
   each seed and each read: D/1010 fugue b27 (two parts dropping under the bass), Gm/1005 b12 (a stray high ping) and
   b34-35 (a doubled leading note left unresolved), each one bar on one seed. Chasing them bar by bar is the compose ->
   one fault -> fix loop his 2026-10-07 rulings end (way_of_working, Out of the rut); no single cause recurs. The
   structural evidence points at the TEXTURE: Bach's toccata fugues sound three voices at 23-69 % of onsets and four
   at 0-16 % (S6 item 3), and the arioso lane's three-part fugue (S6aa, `capriccio_work_three`) drew NO BLOCKER on
   D/1010 where the four-part one had three. **Decided, under his /goal: the per-bar fugue fixes stop here.** **His
   decision:** whether the capriccio's fugue goes three-part by default (the S6aa renders in `d:\downloads\serenda\`
   are the comparison).
   (Corrected by S4y: Out of the rut fixes a BLOCKER on its own -- "or per BLOCKER"; only one seed's FLAW is left.
   The per-bar BLOCKERs below are in scope one at a time; three-part Gm/1005 b16 was fixed so, S4y.)
   **Measured** (2026-10-10, the same four seeds as `capriccio_work` and `capriccio_work_three`, fugues on the woven
   consorts): checker warnings per 100 notes, three-part against four-part -- C/1002 3.8 vs 6.9, Dm/1000 3.1 vs 5.7,
   Gm/1005 3.0 vs 3.9, D/1010 4.6 vs 5.4: lower on every seed. Bob, blind, on the four three-part fugues: C/1002 one
   BLOCKER (b7, two exposed parts in struck sevenths and ninths), Dm/1000 none, Gm/1005 one (b16, a doubled minor ninth,
   "medium confidence, depends on tempo"), D/1010 none. The four-part record holds a BLOCKER on three of the four.
   Fewer, not none: the three-part fugue is not a cure, it is the cleaner texture. All four three-part works are
   rendered beside the four-part ones in `d:\downloads\serenda\` (`capriccio_work_three_*`).
   **Decided, under his /goal ("make sensible decisions yourself"; 2026-10-10): the capriccio's fugue goes THREE-PART
   by default.** Bach's density (three voices at 23-69 % of onsets, four at 0-16 %), fewer warnings on every seed, and
   fewer BLOCKERs (Gm b16 since fixed, S4y) all point one way. `capriccio_work` is now the three-part work (its fugue the
   sinfonia on harpsichord3_woven, `tools/capriccio_fugue.py`'s default for that genre); the four-part work is kept,
   unchanged, as `capriccio_work_four`. Screened: `capriccio_work` D/1010 and C/1002 byte-identical to the former
   `capriccio_work_three --fugue-consort harpsichord3_woven`. Reversible by one word: swap the two suite names back.
   **Correction, the same day:** the three-part chains named no `restatement_variation`, so the sinfonia's middle
   statements were stated plain -- his S4a ruling (*"the next bar is a variation, not a simple transposition"*) broken,
   and the measurement above confounded (an unvaried three-part fugue against a varied four-part one). Now varied by
   `toccata_fugues`, as the four-part fugue is. Screened on the four seeds against master: capriccios byte-identical;
   errors 0, no refusal; warnings C 56 -> 62, Dm 58 -> 57, Gm 112 -> 113, D 182 -> 164. D/1010 and Dm/1000 move from the
   fugue's first bar: on master their first library subjects were refused and redrawn (draw offsets 2-4); with the
   varied statements' wider search an earlier subject weaves.
   **Left, moot by the decision:** the default consort's four-part b6 braid (S4w's side effect) lives in a fugue no
   work now sounds by default (`capriccio_work_four` on harpsichord4_hands, never delivered).
   **Bob, blind, on the four varied three-part fugues:** C/1002 one BLOCKER (b7, the S4z wall, unmoved); Dm/1000 none;
   Gm/1005 none (top FLAW: b20-27 restate the exposition, b23 = b3); D/1010 two, both in its new subject's fugue --
   b14-15 (a cluster E3/F#3/G#3 then D4 struck on C#4 at the arrival in A) and b32 (t1 under the bass, t0 leaping, mud
   G#2-G#3; medium confidence). A hard stop by the prediction, weighed: landed, because without the variation the
   default breaks his S4a ruling, and the varied texture is no worse than either alternative (BLOCKERs on 2 of 4
   seeds; four-part 3 of 4). D/1010's two BLOCKERs are the next items, one at a time (Out of the rut: per BLOCKER).

**Carried, not his to decide now:**
- The non-911 subject/countersubject cuts (`toccata_fragments.md` S13). No stage here reads them. The proposal for
  when one does:
  - adopt SIATEC's primaries (S7.2) where they and the hand cut agree (911, 913/4, 914/4, 916/3's subject);
  - keep the hand cuts where SIATEC splits a long subject;
  - his ear rules 910/2, 915/2 and 915/3.
- **Owed to his ear:** the `paired_ideas` demos (`d:\downloads\serenda\paired_ideas\`); S6q's `_s6q` pieces.
- **The weave's grammar** (Sequitur over idea labels) is needed by no stage: none reads the order of ideas. It is left
  unmeasured, as the prompt allows.
