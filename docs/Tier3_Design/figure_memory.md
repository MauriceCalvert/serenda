# Figure memory -- the parts core's M1 (design, 2026-09-30; folded 2026-10-01; landed as M1-S, without the carry, 2026-10-01)

**Status: M1c LANDED (2026-10-02) -- the carry, LINE only.** LINE (S3.2) carries the runner's statements on the
prelude (`runner_companions_2v`); it carried the praeludium (`leaping_bass_2v`) too until the praeludium was deleted
(2026-11-25, below). Its layer b0 replaced the approved entry programme a0 (`planner/figure_entry_plan.py`, deleted
after b0 equalled it on all 201 rows). CHORALE (S3.3) was built with R34 and his 2026-10-02 widening and REFUSED by
Bob on the arch, which keeps `figure_carry: rotation`; it was DELETED when M1p closed (2026-10-06, S3.6). S3.0 is the
as-built record; where S3.1-S3.3 still read as design, S3.0 governs.

> **Note (2026-12-07):** commit d762c8905 (2026-11-25) deleted the praeludium genre and everything only it used: the
> texture `leaping_bass_2v`, the leaping-bass family (`realizer/spun_leapbass.py`, `planner/spun_line_bass.py`, the
> drawn-bass planner `planner/leapbass_*.py`, `common/domain_leapbass.py`, `data/mined/_corpus/leapbass_bar_rhythm.yaml`)
> and the voice-led figure entry (the `figure_entry` preset key, `FigureEntry`, `common/domain_figure_entry.py`, LINE's
> b0 `approved_line` and its fifth rules). Every mention of them below is the record of its day. Current: the two
> spun presets in `data/grammars/device_schedule/textures/` (`runner_companions_2v`: `figure_carry: line`; `arch_2v`:
> `rotation`), LINE in `planner/spun_runner_carry.py` and `planner/spun_runner_line.py`, each window opening on its own
> rule (`phrase_breath_approach.window_opening`: the root or the third).

**Earlier status: M1 LANDED AS M1-S (2026-10-01), WITHOUT THE CARRY.** Bob refused attempt 1's carried statement (S12.1).
Asked the fork, he answered the same day "Land without the carry (Recommended)" (S10, `nvoice_parts.md` S10.6 item
197).
- **What landed** (the M1-S commit; `output/nvoice_parts/m1/m1s/spec.md`): the line plan object and its door (S3.5);
  fill 1, the RUNNER, planning TODAY's figure -- the rotation on the 2026-08-05 member, or on a `figure_entry:
  voice_led` preset (the praeludium) the ear-approved entry programme, now planned INSIDE fill 1
  (`planner/spun_runner_entry.py` over `planner/figure_entry_plan.py`) and recorded on the window's `RunnerPlan`,
  its notes built by today's figure builder `realizer/spun_bar.py`; the planned seat and its one accessor (S3.4);
  fill 2, G with its three declared changes and L with the class cure on the sounding surface (S4; A.0 R33, R33b);
  the render EMITTING the plan, the plan trace, the echo marks, the plan mirror and the reporter (S5-S7); the
  deletions of today's render path, the companion thread and S1.5a/S1.5b (S6). It is exactly the reporter's side
  layer a3l (S7.3's (a''), (a'3) plus L): every feature of layer (c) but `runner_carries`.
- **What did NOT land: the carried statement.** S3.1-S3.3 and S3.6, LINE and CHORALE, the preset keys `figure_carry`
  and `opening_members`, `RunnerPlan.carry`, A.0 R2 and R13-R19 where they bind the carry, R31 and R32. They stay below as
  the DESIGN RECORD of stage **M1c** (figure memory on top of M1w's second voice; `nvoice_parts.md` S10.2), whose
  code is preserved as `refs/snapshots/m1-carry-attempt1` (`7ce224cc`). Attempt 2 (S12) is CLOSED, not built: his
  answer superseded its premise (repair the carry), and its analysis is M1c's input.
- **The record of the build.** M1.0 is on master (`a5e871daa`, `24de3ac8b`). M1.1 built the planners and the dark
  reporter in the worktree behind a layer switch and walked the attribution chain (S7.3) to layer (c), with A.0
  R31-R33 decided on its measurements (`output/nvoice_parts/m1/m1_1/`; the final (c) is `r33b.md`). M1.2's first tree
  (attempt 1) shipped (c) and Bob refused it; M1-S is (c) without the carry, composed byte-identical to a3l (S8 "As
  run"). Where the build departed from the text, the text below is the build's (the module map, S3.5; the
  factoring, S6 "As built"; the reporter, S7.6; the gate, S8.7). A section that describes the carry states,
  at its head, that it is M1c's design and not the running code.

The design history: critiqued TWICE and folded twice (lane practice). Round 1: panel `wf_a56a8b32-3f9` (2026-09-30:
3 fatal, 19 major), folded by writers `wf_1ded676c-b82`. Round 2: critics `wf_3a85dd32-0d7` (2026-10-01: 1 fatal,
about 35 major), folded by writers `wf_6e91ee3e-e1c` under the coordinator's binding decisions (Appendix A.0 R1-R30).
Owner: the N-voice parts lane (`nvoice_parts.md` S10.2, rows M1, M1h, M1w, M1c and M1p; decisions S10.6 items 169-199;
build card `nvoice_parts_build.md` `### M1`). Evidence: `output/nvoice_parts/m1/` (`understand/`, `panel/`, `fold/`,
`critique2/`, `fold2/`, `m1_1/`, `m1s/` and their probes; gitignored). M1.0 commits every Bach number the prediction
reads (S2.1).

## 0 · Verdict

1. **After M1 the spun path is decided by the plan, end to end.**
   - The planner plans every note of every spun chord window: the runner's figure (fill 1) and the principal second
     voice (fill 2), into ONE plan object keyed by part (S3.5).
   - The render spells and emits them. Nothing in the SPUN render reads a note that was realised earlier. The pedal
     walk's within-span `low_seat` (`realize_span.py:216, 224-225`) is kept, outside M1, by ruling item 2.
   - Nothing renders twice to judge a choice. Each plan evaluates its candidates with the pure geometry the render
     used to run, and that geometry now runs only there (L017).
2. **The runner is planned in TODAY's figure (M1-S).** Fill 1 plans every runner window before any note is
   rendered, with today's builder (`realizer/spun_bar.py`) and today's choice: the rotation on the 08-05 member, or on
   the praeludium the ear-approved voice-led entry programme (`planner/figure_entry_plan.py`, ear-approved
   2026-09-29), now planned inside fill 1 (`planner/spun_runner_entry.py`). Each window records its planned seat,
   the bar's shift, its opening member and each starting statement's anchor (a develop window: its first;
   `RunnerPlan`, S3.5). The runner's notes
   are today's. The cell stays literal (the 2026-07-13 ruling). Every reader of the figure seat reads the planned seat,
   shift included, through one accessor (S3.4), so the support is seated against the root the figure sounds on.
3. **The second voice is planned over the span, in layers:** the runner first, then the principal against it (the
   2026-06-23 "sequential layering" shape, S4.1).
   - **G** restates today's greedy line at plan time, with three declared changes in M1, one reporter layer each
     (S4.2; A.0 R20).
   - **L** is an exact Viterbi that departs from G only to cure metric-parallel members, and never adds a fault
     instance G lacks, so its worst outcome is G (S4.3). It judges the sounding surface (A.0 R33).
   - This is ratified decision 5 ("priced, tiered under the safety prefix") restated at span scale. It closes both of
     C2 attempt 1's refused mechanisms.
4. **`echo` enters the spun palettes as a reported mark.** The plan marks each owner turn whose first full statement
   is the same drawn cell as the outgoing turn's last, whatever the role or voicing (A.0 R27). It records the plan and
   cures nothing (S5). Marks stay `report` at N=2.
5. **The carried statement is M1c's: designed, NOT built** (his answer 2026-10-01; S12 closed). The design of record,
   kept for M1c (which re-designs it at its start on top of M1w):
   - *The runner carries its statement from bar to bar in one of two ways, by texture* (his ruling 2026-09-30, item
     169), as far as the figure leaves it a choice (S3.2 "One-statement windows").
   - *LINE* (the praeludium; the prelude until M1p) GENERALISES the ear-approved praeludium entry programme rather
     than replacing it (A.0 R13). Each window's first statement is chosen among exactly the approved programme's
     candidates (a member of its row at a leash-admitted octave, built by the render's own builder), by the approved
     programme's own cost, over every statement seam of the part, gaps included. Where two or more statements start
     in one window, the later ones take the kept rung that continues the line. Where one statement fills the window,
     the plan chooses only the bar's octave (and on the praeludium its approved member): one statement starts in
     every statement-bearing window of seven N2 preludes, in 25 of Bb_3's 33 and 36 of 006's 43. The approved rows
     are reproduced bar for bar (layer b0). The cell's intervals stay literal (07-13 binds LINE).
   - *CHORALE* (the arch). The cell is read once as a SHAPE (strands and ornaments, with its rhythm and rank order)
     and voiced per statement over a planned, voice-led chorale; a voicing keeps every note's class (A.0 R16). A bar's
     first statement opens on the 08-05 member; S3.3 states per cell and role what freedom that leaves.
   - *M1p* (his answer D1, 2026-09-30): the one-statement preludes read as CHORALE and may open on a perfect fifth
     under #0415's owed conditions. It follows M1c, whose CHORALE it needs, and is designed at its own start (S3.6).
     [CLOSED 2026-10-06 at its design stop (S3.6, his ruling): a literal cell opened on the fifth changes the bar's
     harmony; CHORALE, refused on the arch and unused, is DELETED.]
6. **The build.**
   - **M1.0** (its own commit, no `src/` change) measured Bach and committed the numbers (S2.1).
   - **M1.1** (never committed) built the planners and the dark reporter. Its fidelity layer reproduced today's
     surface from the plan note for note, then walked one declared change per layer (S7).
   - **M1-S** is the ruled move and the stage's one commit: every layer of (c) but the carry (a3l). It moves 8 of the
     55 spun `.note`: D_7 (A1's planned seat) and F_1007, Bb_1010, F_1014, F_1015, Eb_1016, C_1018, Bb_1021 (L's
     cures). Bob reads those 8 beside their BEFORE (16 reads); the session runs Q1 under his /goal delegation (S8
     "As run").
   - The lane after it (`nvoice_parts.md` S10.2): **M1h** (the held support's quality want; as built, S8.6), **M2**,
     **M1w** (the second voice's weak-beat choices, design-first), **M1c** (the carry, on top of M1w), **M1p** (after
     M1c), each its own stage (S8.6).

## 1 · What binds it

**Rulings.**
- The 2026-09-28 rulings (`prelude_voices.md` S9):
  - item 1: a played note never chooses a seat; the plan decides;
  - item 2: at a planned pedal's parallels nothing gives way;
  - item 3: figure memory, cured with span-level planning of the second voice; Bob gates; he re-auditions; E011
    does not bind.
- **His 2026-09-30 answers** (S10): the carry by texture (item 169), parallels only (item 190), M1h (item 188), Bob's
  subset (item 184, revised), and D1 "Stage it as M1p" (item 191).
- **His 2026-10-01 answers** (S10): "Land without the carry" (item 197: M1 lands as M1-S; the carry is M1c's, after
  M1w), "Forbid (09-28 stands)" for M2 (item 198), and the /goal delegation (item 199).
- 2026-07-13: the cell's literal contour sounds, and weak notes are never snapped (`spun_cell.py:10-28`). **It binds
  LINE.** CHORALE was to supersede it on the arch (item 169) and on the one-statement preludes at M1p (item 191);
  Bob refused it on the arch (A.0 R42) and M1p closed (S3.6), so CHORALE is deleted and 07-13 binds every preset. The
  strong-beat snap on elaborate spans and the quality-tone weave are the standing, ear-approved exceptions to
  "literal" (`spun_cell.py:10-18`; `spun_weave.py:117-142`).
- 2026-08-05: an upper figure opens on the third so that the root is the uniquely best bass note
  (`spun_cell.py:83-91`).
- The #0415 rulings:
  - "MAKE THE FIGURE TRAVEL ... scrambling is not the same as going somewhere";
  - "stop hard-anchoring the figure to the chord ROOT".
- **#0415's refused builds** (`workflow/findings/archive/0415-*.md:766, 860, 986`): the anchor line alone (the peer
  drops the root under a fifth, 0/88), plus the root-first peer (diminished fifths open on the tritone, guard 0.797),
  plus perfect fifths only (every number landed; Bob 0/3: new parallel fifths across the barline, replays survive).
  Do not re-propose any row of that table, a bare ban on replaying a bar, moving the seat, or bending a cell. #0415's
  own reopen condition is "the prelude's voices seated jointly ... re-run from `ef404b4a4` then" (`:983-985`). M1
  meets its SUBSTANCE by layering, never by the refused joint solve: the principal is planned at plan time against a
  fixed, planned runner, sees every spun seam, and vetoes the fifths the root makes across the barline (S4.2 change
  3). M1p was the re-run, under the shape reading, by his D1; it closed at its design stop (S3.6).
- `metric_parallels.md` decisions 1-14, ratified 2026-09-28. Decision 5 is the tiering (S4.3).
- The Bach precedent for off-phase one-beat perfects stands (2026-09-28).

**Laws:** E001, E008, A005, A009, D003, D008, D016, L017, L022, L030, L031, V001, M001(b)/(d), M008 (cites in
`understand/critic.md` S3.8).

**Refused routes this design must not re-propose** (`planner_authority_rejected.md`):
- a whole-surface constraint solve (S8, `:206-207`);
- a joint N-voice DP (S4, `:86-93`, 2026-06-23: "solver = sequential layering");
- a repair layer or lookahead reseats (S8, `:203-205`);
- realised-feedback seating (S8);
- tuned DP weight ratios (S8, D016);
- C2 attempt 1's seat-local tiered trade (`metric_parallels.md` C2).

M1 stays clear of each:
- two layered plans, each over one part's own positions, each fixed once planned (S4.1, S4.5);
- the plan IS the line, so nothing re-seats after it;
- it REMOVES the spun render's realised reads;
- lexicographic tiers in integer unit sums;
- a span view, never a seat-local trade; L is one plan-time exact solve over a stated domain, not a repair window
  (S4.3 "What L is not").

The excision record (`c45aacb3:docs/Tier3_Design/three_voice_texture.md`) concerns an INNER voice's material. M1
adds no voice, so that question first arises at KB3.

## 2 · The corpus facts

Every number below is re-measured and committed at M1.0 (S2.1); until then each is quoted from its source.

- **Two carry regimes** (not the statement regime of S3.1). Over 11 figuration preludes (307 bar pairs, `understand/corpus.md` S2.3):
  - **Pattern** (846, 847, 999): the bar's rank-order and rhythm are restated in 74/114 pairs. Equal-rank strands
    hold or step in .82 (846), .76 (847) and .87 (999) of moves, against .43-.54 four bars apart. Common tones stay at
    pitch 60/61 (846), 138/176 (847) and 96/101 (999). The barline itself is a pattern restart (846: 1/34 within
    2 st).
  - **Running line** (850, 872, 939, 940): the shape is carried 2/193. The next bar opens within 2 st of where the
    last ended in 98/193 pairs (850: 30/34).
  - A SEMITONE-exact transposed copy occurs 0/307 (#0415: 4/161). Diatonic re-anchoring, which is what ours does,
    reads as shape-same there and is not separated by that run (`understand/critic.md` C10).
  - Ours re-anchors one cell per chord. Chaz, S1.6 root 1: "the figure realised bar by bar, nothing carried", about
    15/16.
- **Why the barline jumps.** The barline move = the opening move minus the travel, two independent 5 st
  quantities. Ours crosses within 2 st 21% of the time; Bach's slice 51% (`praeludium_figure_entry.md` S2).
- **The #0415 replays.** Bach's runner .145/bar, and .046 without 846 and 999, whose replays are planned. Ours .222/bar
  over both voices.
- **Metric class.** The checker over Bach (P1, committed): prel2fig 2 members in 5 checkable works, 0.66 per 100 bars.
  C0's scratch census reads prel2fig 1.40 per 100 bars and BWV 850 0; ours P 4.10, A 11.89, K 8.60
  (`metric_parallels.md` S1.2).
- **Weak attacks of the slower voice** (prel2fig; context, never a target):
  - dissonant .246 in Bach, .370 in ours;
  - held unresolved 5.0% in Bach, 20.5% in ours.

  They come from the beat-parallels archive, which dies with M1, so M1.0 F4 re-measures them first.
- **A part's continuity with itself across a turn it does not lead:** median 3.5 st, against 17.0 from the outgoing
  hand (`figure_register_trajectory.py:75-82`). It is measured from the incoming hand's bar BEFORE the swap, while it
  accompanied, not from its last running statement. It grounds a part's continuity with itself; it does not measure a
  carried statement. M1.0 F3 measures the carried statement (S2.1).

### 2.1 · M1.0: what is measured and committed

**Verdict.** M1.0 is its own commit, made before any M1.1 code: one miner run over the corpus, no `src/` change, no
compose. It commits every Bach number this design and its predictions read. It also commits the one number that only
the beat-parallels archive holds, the weak attacks, before M1.2 deletes the archive. Each number is context or a
pre-registered decision rule over Bach alone. None is a target: his 2026-09-19 ruling makes a corpus gap a diagnostic,
never the work item. M1.0 measures Bach only; every "ours" side is the M1.1 reporter's (A.0 R29).

**The convention** (S0's, `tools/research/nvoice_preregistration.py`):
- **Home.** `data/mined/nvoice/figure_memory/`, with one `preregistration.yaml` (schema `figure_memory/1`). It is read
  whole and key-checked before the corpus is opened, and a registration the tool does not implement stops the run.
- **Artefacts.** One per item, as `{summary, rows}`. `provenance.json` is written last and holds:
  - the corpus DB stamp;
  - each population as (catalog, number, ordinal) triples;
  - the registration's sha256;
  - the code state (`nvoice_code_state.code_state`);
  - each definition, with its source file.
- **Populations** are named in `data/selection/populations.yaml`, re-derived and staged by `tools/research/nvoice_corpus.py`
  (`populations.yaml:20-21`), and never listed in code. M1.0 adds two:
  - `m1_pilot`: the pilot's 11 movements, BWV 846 847 850 851 855 872 999 939 940 941 942, preferred ordinal 1
    (`understand/corpus_carry_probe.py:44`), kept exactly (the `from: members` form, `populations.yaml:209-219`);
  - `m1_carry` (CARRY below): motion_preludes ∪ prel2fig ∪ fig13 ∪ lute, preferred ordinal 1
    (`understand/corpus.md` S2.4). It does NOT contain 855, 939, 940, 941 or 942, so it cannot reproduce the pilot.
  - Both mix 2- and 3-actuator movements (846 sounds 3 actuators, 847 2; fig13 is `voices: 3`), and the schema takes
    one `voices` count (`tools/research/nvoice_population_load.py:34-35, 58`). M1.0 extends it to a list of counts, with a
    must-reject fixture, rather than narrow either set. A member a recipe refuses is a stop, never a silent drop.
  - The archive's `c2b_bach/bach_run.py` hard-codes prel2fig; that literal is not harvested.
- **The tool.** `tools/research/mine_figure_memory.py` is a CLI carrying the `# lawcheck: M008` analysis marker, with one module
  per item, and it opens `canonical.db` read-only. `tools/research/mine_figure_memory_test.py` holds must-reject fixtures:
  - an extra or a missing registration key;
  - a population member absent from the corpus;
  - a movement with a `tMovementMetre` row, refused and counted;
  - a double-stopping actuator, refused and counted.
- **Bands.** A number outside a registered band is a hard stop for interpretation. It is reported, never tuned.
- **Ours.** An item with an "ours" side is measured on our `.note` by the SAME module, called from the M1.1 reporter
  (S7), never by M1.0. No M1.0 decision reads an "ours" number.
- **Gate.** Lawcheck and M008 on each new file, the tool's tests, `validate.py`. Nothing composes, so there is no Q1
  read. The commit also carries the two population entries (staged by `nvoice_corpus.py`) and the
  `nvoice/figure_memory/` row of `data/mined/_readme.md`.

**The items.** CARRY is `m1_carry`, with metre changes refused and counted. Double stops are KEPT and counted, as the
pilot reads them (the probe merged every actuator and read the runner's highest pitch per onset): refusing a whole
movement for one doubled onset dropped 26 of 41, BWV 847 among them (decided at M1.0, 2026-10-01).

**F1 · Carry per carry regime** (M1.1: S2's quotes, S3.3's grounding, and the Bach reference beside S7.4 item 8)
- **Populations:** `m1_pilot` for the reproduction; CARRY for the reading, reported separately.
- **Definitions** (`understand/corpus.md` S2.3, statistics 1-9), read per bar AND per chord window (tHarmony):
  - shape carried;
  - rank strands held or stepped, adjacent and at b+4;
  - common pitch classes kept at pitch;
  - opening move ≤ 2 st;
  - barline move ≤ 2 st and ≥ 8 st;
  - centre move;
  - the opening over the bass;
  - literal repeats, for the runner and for the merged texture.

  The running actuator is the one with the most onsets in the movement, pinned. Statistic 12 is added on the pattern
  carry regime: strand motion by root motion (fifth, third, step, same).
- **Registration, fixed before reading:**
  - **The carry-regime rule.** A movement is pattern iff its shape is carried in ≥ .20 of its bar pairs. The pilot is
    bimodal: ≥ .29 against ≤ .07. A movement within ±.05 of the threshold is reported as unclassified.
  - **A prior to reproduce.** The tool, run on `m1_pilot`, must reproduce the pilot's 11 rows exactly
    (`understand/corpus_carry_probe.out`). A mismatch is a stop. CARRY's rows are a reading, with no prior.
- **Artefact:** `carry.yaml`, one table per population. Its module is harvested from
  `understand/corpus_carry_probe.py`.

**F2 · The opening member, conditioned** (M1p's design stop; the unconditional mix is context for M1.1)
- **Definitions** (statistics 10 and 11 of `understand/corpus.md` S2.4):
  - the opening member (root, third, fifth, other), read against the non-circular bass-function root,
    `src/corpus/tools/canonical/interpret_chords.py:115` `call_root` (`planner_authority_measurements.md:1286-1305`),
    both unconditionally and conditioned on the previous statement's last note;
  - P(a perfect over the bass is followed by a perfect across the barline, in similar motion).
- **Registration:** the pilot's unconditional mix (third .29, sixth .18, fifth or octave .24) as a prior. No band.
- **Artefact:** `opening.yaml`.

**F3 · A hand's carry across a companion turn** (M1.1: S3.1's carry across gaps, and its design stop)
- **Population:** prel2fig. Owner changes come from `texture_2v`'s runner states.
- **Definitions,** at each owner change INTO hand X, over the same changes:
  - OWN: |X's first running note − X's last RUNNING note before its companion turn|;
  - OUTGOING: |X's first running note − the outgoing hand's last running note|;
  - also read against X's last sounding note.
- **Registration, a decision rule over Bach alone** (S3.1's design stop, A.0 R29): the carry across gaps stands iff
  Bach's OWN median is below his OUTGOING median. Otherwise S3.1's premise fails: a design stop before M1.1 builds it.
- **Context, not a prior:** 3.5 st against 17.0 st (`figure_register_trajectory.py:78-81`). That is another object
  (the hand's previous BAR, while it accompanied) over another population (50 two-actuator movements, 15 inventions
  among them), so F3 is not asked to reproduce it.
- **Artefact:** `hand_carry.yaml`.

**F4 · Weak attacks of the slower voice** (M1.1: c1's grounding and S7.4 item 5. It must land before M1.2 deletes the
archive.)
- **Populations:** prel2fig; accepted_2v_preludes as a POST-HOC sensitivity, staged apart and not the measurement
  until his ruling (`populations.yaml:227-230`).
- **Definitions** (the archive's: `c2b_bach/gcore.py`, `report.py`, `report2.py`):
  - the top-note convention, with the slower voice chosen per bar;
  - a weak attack, ranked imperfect, perfect or dissonant;
  - held;
  - held and not resolved by the faster voice's step into a consonance;
  - each counted per 100 bars and at a weak beat.
- **Registration:** the archive's prel2fig values are a prior the committed module must reproduce exactly
  (`c2b_bach/report.txt`, `report2.txt`):
  - 2,599 weak attacks;
  - 24.6% dissonant and 16.1% perfect;
  - 384 held;
  - 130 held and unresolved, i.e. 18.15 per 100 bars.
- **Artefact:** `weak_attacks.yaml`. Harvested: `gcore.py`, `bach_run.py` (with its prel2fig literal replaced by the
  population name), `report.py` and `report2.py`.

**F5 · The ≤ 2-beat perfect family** (M1.1: the relative form of S4.3's two-beat protection, A-M7)
- **Populations:** prel2fig; accepted_2v_preludes as a post-hoc sensitivity (as F4). F4's reader.
- **Definition:** pairs of walk verticals (`piece_checker_timeline._sounding_walk`) that satisfy the checker's own
  `is_metric_parallel_pair` (L017), counted per 100 bars in two bands: at most one beat apart, and more than one but at
  most two beats apart.
- **Registration:**
  - Prior: 41.6 per 100 bars for the ≤ 1-beat family (`c2b_plan.md:112`, a scratch figure). No band.
  - Context for S4.3 item 8 only: the protection stays relative to G (decision 5, "priced, never vetoed"; A.0 R8).
- **Artefact:** `perfect_family.yaml`.

**F6 · The pattern voicing** (CONTEXT for S3.3; no decision rule, A.0 R29)
- **Population:** F1's pattern carry regime over CARRY, which includes at least BWV 846, 847 and 999 (ordinal 1).
- **Definitions,** per bar and per chord window, each read on Bach alone (Bach has no home statement and no cell, so
  nothing is set against one):
  - every triad member of the tHarmony chord is struck;
  - a doubled leading tone;
  - a doubled diminished fifth;
  - the running actuator's struck span;
  - adjacent strand gaps, counted in chord tones, and each gap's change from the previous bar.
- **Registration:** none. The rates are reported beside S3.3's rules for Chaz; they revise nothing.
- **Artefact:** `voicing.yaml`.

**F7 · Echo at N=2 owner changes** (M1.1: S5's column, report only, C4)
- **Population:** prel2fig. Owner changes come from `texture_2v`'s runner states (129, `clock.yaml:14-15`).
- **Definition:** the census ruler, `tools/research/nvoice_parts_lead.handoff_marks` (`echo_intervals: 4`, semitone-exact).
- **Registration:** a prior of .139 (the N=3/4 keyboard baseline, `parts_census/census.yaml:8171`). No band.
- **Artefact:** `echo.yaml`.

**F8 · RUB** (CONTEXT for a follow-on; RUB is no cost in M1, A.0 R13)
- **Population:** prel2fig.
- **Definition:** the running actuator's notes on the beat grid, and separately on the subdivision grid, that lie a
  semitone class {1, 11} (`constants_piece.py:42`) from the window's root. The window's chord tones (the seventh
  included) are excluded. A note counts only where the other actuator sounds the root's pitch class. The rate is per
  100 grid notes.
- **Registration:** none. Bach's rate is committed as context; the M1.1 reporter reads ours with the same module.
- **Artefact:** `rub.yaml`.

**Already committed; no M1.0 work:**
- **The metric class over Bach.** `checker_bach_calibration.md` S5 (P1) gives prel2fig 2 members in 5 checkable works,
  0.66 per 100 bars. S2's figure of 1.40 comes from C0's scratch census and is quoted as that.
- **The texture census.** The owner-change rate .34, the roles and the arcs (`data/mined/nvoice/texture_2v/`).
- **The root guard,** .82-.85 (`harmonic_grammar_campaign.md` S5.15).

**Which stage needs what:**
- M1.1 needs F3 (its design stop) and F4 (c1's grounding and S7.4 item 5's reference), with F1, F5, F6, F7 and F8 as
  context and F2's unconditional mix beside them.
- F1's pilot and F4's archive reproductions are stops at M1.0 itself.
- M1p's design stop reads F2. M1h needs none.

## 3 · The runner's carried statement (M1-C)

### 3.0 · As built at M1c (2026-10-02)

- **Fill 1 carries** (`planner/spun_runner_carry.py`): the preset's `figure_carry` picks `line` or `rotation` (no
  carry; `chorale` was deleted when M1p closed, S3.6). `runner_companions_2v` carries LINE (and `leaping_bass_2v` did
  until the praeludium was deleted, 2026-11-25); `arch_2v` keeps `rotation`.
- **LINE** (`spun_runner_line.py`: `line_step`, b0 = `approved_line` until 2026-11-25; `spun_runner_line_nodes.py`: the nodes and
  `plan_line`; `spun_runner_solve.py`: the one Viterbi): one solve per runner part over every statement, S3.2's
  rules and cost; the shift-0 bars (`spun_runner_pins.py`: commas, develop windows, the shadow and its seed bar);
  under a breath only the statements before P are nodes, and an approach window with none is one candidate.
- **The breath** (design A2 S4): every window a breath touches is PINNED to b0's (member, shift), else its opening
  rule at shift 0, and today's rotation; BR reads those entries. BR's builder as LINE's candidate filter (design A2
  S10 build M4 (b)) was NOT built: unpinning could move only the statements before a P off the downbeat (43 of 47
  breaths put P on one), far under E011's 2%, and no listener named a fault there.
- **a0 deleted**: `planner/figure_entry_plan.py` and `spun_runner_entry.plan_entries`; `spun_runner_entry.py` keeps
  the voice-led flag, the rows and `free_bars`. The `figure_entry` key, `FigureEntry` (BR's accessor type) and
  `domain_figure_entry` stayed: the key selected the voice-led row (opening members third and fifth). *(All three,
  the voice-led flag and rows, b0 `approved_line` and its fifth rules went with the praeludium, 2026-11-25:
  `spun_runner_entry.py` now holds `free_bars` alone, and every window opens on its own rule.)*
- **CHORALE** (`spun_runner_chorale.py`, `spun_runner_shape.py`): built with R34, the free re-entry, R31 binding
  everywhere (A.0 R41: the forced restatement refused) and the widened step licence (A.0 R41). Bob refused it on
  the arch (A.0 R42; `output/nvoice_parts/m1c/chorale/STOP.md`): AFTER NOT FIT on C_1000, Bb_1021, C_1018 and
  F_1015, BEFORE better on all five read. His answer to the arch question (2026-10-06): (i) -- the arch keeps
  rotation with item 205's variety. M1p then closed at its design stop (S3.6), so CHORALE had no user and was
  DELETED (2026-10-06); S3.3 is its record.
- **Measured** (M1c STATUS): b0 == a0 on 201 rows; Q1 vs M1w's AFTER moves 11 files / 322 notes (B_006, D_7, F_14,
  G_4, Bb_1, Bb_22), R38 introduced 0, E010 only the inherited duetto_G_1000; Bob preferred LINE on 4 of 4.

**Status (M1-S, 2026-10-01; superseded by S3.0 where they disagree): S3.1-S3.3 and S3.6 are NOT BUILT -- they are
the design record of stage M1c** (his
answer "Land without the carry", S10; the attempt's code is `refs/snapshots/m1-carry-attempt1`, `7ce224cc`). What M1
built of fill 1 is TODAY's figure planned (S0 item 2; S3.5 "As built (M1-S)"): its statements, tail windows and
statement anchors are S3.1's facts, recorded with no carry choice among them. S3.4 (who reads the planned seat) and
S3.5 (the plan object) are BUILT; where they name LINE, CHORALE or a carried anchor, that clause is M1c's.

### 3.1 · One plan per part, over all its running windows

- **Domain.** Every spun chord window in which a part runs the figure, across the piece, in time order.
  - Gaps are allowed. While another part leads, or a pedal span sounds (its figure is the VM's), this part's last
    planned statement is still the one it continues. A carrier swap never resets a part's memory.
  - The gap's grounding is figure memory by ruling (item 169). Bach's 3.5 st is another object: the incoming hand's
    bar BEFORE the swap, while it accompanied (`figure_register_trajectory.py:75-82`). M1.0 F3 measures the carry
    itself: the carry across gaps stands iff Bach's median displacement from the hand's own last RUNNING note is
    below his median from the outgoing hand's; otherwise it is a design stop before M1.1 (S2.1; A.0 R29).
- **Statements and windows** (the facts both modes read).
  - A STATEMENT is one tiling of the cell from the barline (`spun_cell.py:320-345`). The relief rhythm scales its
    durations and keeps its notes (`spun_elaboration.bar_rhythm_cell`). No statement crosses a barline: the tiling
    truncates at the bar's end (`spun_cell.py:115-127`).
  - A statement belongs to the window it STARTS in, as the render already makes it (`spun_cell.py:312-319`).
  - A window in which k statements start is:
    - k = 0, a TAIL window: its notes are the B3 refit of a statement begun in the bar's earlier window
      (`spun_bar.py:129-133`);
    - k = 1, a ONE-STATEMENT window;
    - k >= 2, a MULTI-STATEMENT window.
  - A window's FIRST statement is the one that starts first in it; its first note is the RUNNER OPENING, and a bar's
    first window's is the BARLINE OPENING (A.0 R28). The others are its LATER statements.
- **The statement regime** (so named apart from Bach's pattern and running-line CARRY regimes of S2). A piece is
  ONE-STATEMENT when its head cell's statement, at its base rhythm, lasts at least its clock's grain: the bar on the
  bar clock, the half bar on the half-bar clock (3/4, 3/8 and 9/8 have none, `brief_resolver_genre.py:34-40`).
  Equivalently: were every grain its own window, none would hold two starts. Otherwise it is MULTI-STATEMENT.
  - The head is the piece's governing cell (`device_schedule_seat.py:278-280`; the arch's one cell,
    `prelude_arch.py:352-373`).
  - It is defined on the bar and half-bar clocks, the only ones a spun genre declares (`prelude.yaml:133`,
    `praeludium.yaml:58`, `prelude_arch.yaml:78`). `beat` (`brief_resolver_genre.py:28`) gets its grain when a spun
    genre first declares it; whatever reads the regime asserts the clock (m5).
  - **At M1 the regime selects nothing** (A.0 R19): each preset runs one mode. It is the fact M1p acts on (S3.6), and
    the reporter's column (S7.4 item 8).
- **The Q1 table** (`D:\q1\k12c`, statements STARTING per window; `critique2/probes/stmt_per_window_k12c.py`,
  `fold2/probes/arch_chorale_class.py`):

  | Pieces | Metre, clock | Cell notes | Statements per window | Regime |
  |---|---|---|---|---|
  | preludes Bb_1, Bb_4, Bb_15 | 3/8, bar | 6 | 1 in every window | one |
  | preludes Eb_23, F_2, Bb_21, Eb_7, F_10, Eb_13, C_9 | 3/4, bar | 12 | 1 in every window | one |
  | preludes Eb_5, Bb_20 | 2/4, half bar | 8 | 1 in 23 and 15; 0 (tail) in 17 and 8 | one |
  | preludes C_12, C_17 | 2/4, half bar | 6 | 1 in 15 and 18; 0 in 15 and 14 | one |
  | preludes Bb_8, Eb_16 | 4/4, half bar | 16, 12 | 1 in 35 and 18; 0 in 29 and 16 | one |
  | prelude F_19 | 2/2, half bar | 16 | 1 in 29, 0 in 23 | one |
  | preludes Bb_3, C_24 | 4/4, half bar | 4, half a bar | 1 in 25 and 29; 2 in 8 each (a held chord) | one |
  | 006 | 6/8, half bar | 6 | 1 in 36, 2 in 7, 0 in 6 | one |
  | praeludia C_2, D_7, F_5, G_3, G_8, G_1, SD D/1 | bar | 12, 12, 8, 12, 9, 16, 16 | 1 in every window | one |
  | praeludium G_4 | 4/4, bar | 6 (half a bar) | 2 on 13 bars, 1 on 6 relief bars | multi |
  | preludes F_14, Bb_22 | 9/8, bar | 6, 3 | 3 in every window | multi |
  | arches in 3/8 and 3/4 (9 of 25) | bar | 6; F_1019 12 | 1 in every window | one |
  | arches in 6/8, 2/2, 4/4 (13) and 9/8 (3) | bar | 6 | 2, and 3 in 9/8, in every window | multi |

  - Of Q1's 22 prelude pieces, 20 are ONE-STATEMENT; F_14 and Bb_22 are MULTI. Of the eight praeludia, G_4 alone
    is MULTI.
- **The texture's carry, as data** (A.0 R19). Two preset keys replace `figure_entry` (`constants_texture.py:74-76`,
  `texture_preset_load.py:24-25, 73`; `domain_texture_preset.py:86, 107-108`). There is no default (L031).

  ```yaml
  figure_carry: line      # the preset's one carry mode: line | chorale
  opening_members:        # the rows that mode reads, by runner role; data order is the tie order
    upper: [third]
    foundation: [root]
    shadow: [root]        # LINE only; CHORALE has no shadow row at M1 (S3.3)
  ```
  - **Tokens:** `root` (offset 0), `third` (2), `fifth` (4, of any quality). `perfect_fifth` is M1p's (S3.6).
  - **Rows**, by the runner's role, tested in this order (`figure_opening_offset`'s own, `spun_cell.py:112`):
    - `foundation` where the runner is the formation's foundation part;
    - `shadow` where the span's principal material is `shadow` (`PRINCIPAL_BY_FAMILY`, `constants_texture.py:138-145`);
    - `upper` otherwise.
  - **The presets at M1:**

    | Preset | `figure_carry` | `upper` | `foundation` | `shadow` |
    |---|---|---|---|---|
    | `arch_2v` | chorale | [third] | [root] | -- |
    | `runner_companions_2v` | line | [third] | [root] | [root] |
    | `leaping_bass_2v` | line | [third, fifth] (the approved entry) | [root] | [root] |

  - **The loader refuses** each of these, with one must-reject fixture per row:
    - a missing, extra or repeated key; a mode outside {line, chorale};
    - a row set other than the mode's: {upper, foundation, shadow} for `line`, {upper, foundation} for `chorale`;
    - an empty list; a duplicate; an unknown token (`seventh`, `perfect_fifth`); a non-list;
    - `root` in `upper` (08-05: an upper figure on the root doubles the bass root, `spun_cell.py:83-91`);
    - an `upper` row without `third` (`[fifth]` alone would open every other window on a fifth);
    - `fifth` in a `chorale` preset (a fifth opening in the arch's chorale is D2's, M1p's design stop);
    - `foundation` other than [root]: when the foundation runs, no other voice owes the downbeat root
      (`spun_request.py:116-117, 127-128`);
    - `shadow` other than [root] (#0329: its locked sixth below spells the third, `spun_parallel.py:207-219`).
  - **Deleted, as second homes of the same rules:**
    - `_BASS_FIGURE_OPENING`, `_UPPER_FIGURE_OPENING` and `figure_opening_offset` (`spun_cell.py:90-112`);
    - `entry_opening` (`spun_bar.py:64-72`);
    - `FIGURE_ENTRY_MEMBERS` (`domain_figure_entry.py:14`) and `FIGURE_ENTRY_*` (`constants_texture.py:74-76`);
    - the `opens_on_root` parameter (`spun_gesture.py:76, 92`; `spun_parallel.py:219`).
- **Solver.** Per part, a deterministic Viterbi over its statements in time order (`planner/spun_runner_plan.py`,
  fill 1 of S3.5).
  - **Node:** one statement. A tail window has no node: its notes follow from the spanning statement's choice.
  - **Choice:** in LINE an anchor, in CHORALE a voicing. Each choice carries its bar's shift (S3.2) and its window's
    opening member.
  - **State:** (the previous statement's choice, this statement's), the approved programme's shape
    (`figure_entry_plan.py:42`). A transition sees three consecutive statements; with the opening member carried,
    the fifth rule reaches the part's previous window-first statement however many statements back it lies (m3). So
    every hard rule below is exact in the state, except the three-BAR loop horizon, asserted on the finished line.
  - **Cost:** LINE's is the approved programme's own integer sum (S3.2; A.0 R13), a declared inheritance, not a new
    tuned ratio (D016). CHORALE's is the tuple (VL, that sum) (S3.3). Exact ties keep the first path in candidate
    order, the approved programme's own rule (`figure_entry_plan.py:75, 100`).
  - **Geometry:** RAW, the approved programme's: the builders' notes with the relief rhythm, without the strong-beat
    snap or the weave (`spun_bar.bar_raw_figure`, `:149-161`). On a tail, RAW is the B3 refit without its snap
    (`refit_tail` with `snap_offsets=None`; on elaborate spans the refit snaps its own strong-beat notes,
    `spun_refit.py:97-98`) (m1). RAW agrees with the full builder's first and last notes in 1,406 of 1,428 WHOLE-bar
    variants (`praeludium_figure_entry.md:94-96`). The snap and the weave then act on the built window as today. The
    raw-versus-sounding seam gap is an M1.1 column, the half-bar clock's tails included.
  - **No draw, no salt.**
- **Refusals (L030).** Each is an M1.1 prediction (0) and an M1.2 stop.
  - `runner v{part} bar {b} w{w} s{s}: no candidate`, with the count each hard rule removed.
  - `runner v{part} bar {b} w{w} s{s}: every path breaks {rules}`, for a layer with no state.
  - `runner v{part} bars {b-2}-{b}: hard literal loop`. The finished line is asserted with the checker's scanner
    over every three JOINED bars of raw notes, the approved horizon (`_LOOP_BARS`, `figure_entry_plan.py:40`): a
    registered stop, predicted 0 per piece.
  - CHORALE's window-kind asserts (S3.3) and LINE's fifth guard (S3.2).
- **Budget.** Before the runner is wired, M1.1 measures its states, transitions and wall time on arch Bb_1021
  (CHORALE, 3 statements per window), preludes F_14 and Bb_22 (LINE, 3 per window), praeludium G_4 and prelude Bb_3,
  each against its own compose's baseline from M1.1's base batch (A.0 R23): the plan may not take a compose past
  twice its baseline. If it does not fit, the restructure is a smaller EXACT domain: a design stop, never a local
  repair.
- **Placement** (fill 1, S3.5).
  - device_schedule: the last pass of `stamp_spans` (`device_schedule_stamps.py:71-72`), where
    `stamp_figure_entries` stands. `apply_gather` after it rewrites the gather's pedal span only
    (`device_schedule_gather.py:179-185`).
  - arch: in `build_spans` after `plan_texture` and before `_trace_turns` (`prelude_arch.py:397-400`), so the turn
    lines can print the echo mark (S5).
  - It reads the final spans (the cell, develop mode, relief, family, and the planned texture's runner and side)
    and the grid's windows.
  - It reads each bar's `BarSeat` as carried from `stamp_figure_register`, the one decision. The entry stamp's
    re-run and its equality assert (`device_schedule_entry.py:57-59, 101-104`) are deleted (C5).
  - `stamp_figure_entries`, `planner/figure_entry_plan.py`, `FigureEntry` and `GaitVariant.figure_entries` are
    SUBSUMED and deleted at M1.2 (item 172). Until then the reporter's layer (a0) runs them. *(As built at M1-S,
    without the carry: only `stamp_figure_entries` (with `device_schedule_entry.py`) and `GaitVariant.figure_entries`
    are deleted; the programme and `FigureEntry` stay, planned inside fill 1, S3.5 "As built (M1-S)".)*

### 3.2 · LINE mode (the praeludium and the prelude)

> **Note (2026-12-07):** the praeludium, its approved rows, layer b0 and the fifth rules (the approved one and R32's
> guard) were deleted on 2026-11-25 (d762c8905); LINE now plans the prelude alone, every row opening on the window's
> own rule (the root or the third). Current: `planner/spun_runner_line.py` (its docstring states the rules and the
> cost that remain).

**Verdict: LINE generalises the ear-approved entry programme (`planner/figure_entry_plan.py`, 2026-09-29); it does
not replace its geometry** (A.0 R13). On the praeludium's approved rows it IS that programme (layer b0).

**What is planned.**
- **Each window's first statement:** its member and the bar's shift, among exactly the approved programme's
  candidates.
- **Each later statement's anchor** (multi-statement windows), among today's kept rungs.
  - On a develop window only the first statement is a choice. The rosalia's step march inside the window is the
    device and stays (`spun_bar.py:185-199`; `spun_rosalia.py:99-115`).
- **What is kept:**
  - the tiling from the barline;
  - the relief rhythm;
  - the B3 refit;
  - on elaborate spans, the strong-beat snap and the weave on the built window.

  The snap and the weave are the standing, ear-approved exceptions to "literal" (the snap is the one clause 07-13
  kept, `spun_cell.py:10-18`; the weave states owed quality tones on weak onsets, `spun_weave.py:145-153`).
  `theory.cell_attack`, `relief_schedule` and `spun_seat` are untouched (`understand/figure.md` S3.3 C1).
- **The seam.** The plan carries the anchors per (part, bar, w).
  - `spin_bar_figure` takes them in place of `rotation_anchors`' output (`spun_bar.py:206-217`). It asserts that
    their count equals the statements starting in the window; today `anchors[s % len(anchors)]` wraps a short list
    silently (`spun_cell.py:335`).
  - The B3 refit reads the spanning statement's PLANNED anchor from fill 1's own solve: `_refitted_tail` no longer
    reaches `rotation_anchors` (`spun_bar.py:236-239`).
  - The rosalia's `start_anchor` is the planned first anchor, `_in_compass_anchor(seat + member)`.

**Candidates** (A.0 R13):
- **A window's FIRST statement: exactly the approved programme's candidates.** For each member of its row (data
  order) and each shift the bar admits, the window as the render's own raw builder builds it at the shifted seat
  (`device_schedule_entry.py:110-132` -> `spun_bar.bar_raw_figure`, `:149-161`):
  - a state window: the rotation opened on that member (`spun_cell.py:206-210`: the member itself where the compass
    keeps it, else the nearest kept rung, as today);
  - a develop window: the rosalia from `_in_compass_anchor(seat + member)` (`spun_bar.py:193-199`;
    `spun_rosalia.py:53-70, 108-110`), its later statements marching;
  - relief applied, no snap, no weave; a candidate with a note outside the runner's compass is not one
    (`device_schedule_entry.py:127-131`).
  - **Members match by EXACT diatonic offset over the seat, never mod 7**: a fifth is +4, never the -3 rung.
  - Measured (`fold2/probes/line_candidates_r13.py`, `D:\q1\k12c`, the eight praeludia): all 189 approved rows decode
    as candidates at their seat, and all 38 develop-bar fifth openings (32 on the seven harpsichord praeludia, 6 on
    SD D/1) are among them. The kept-rung envelope of the previous draft excluded 21 of the 38 (16 of the 32, round
    2's F1: C_2 b14; F_5 b2, b14; G_3 b7, b15, b18, b20; G_1 b2, b11, b14, b20, b23; D_7 b2, b30; G_8 b24, b28).
  - **Fixture:** praeludium F_5 bar 2 (a Bb chord; the develop bar opens on F5, the fifth, at shift 0) is a
    candidate, and its F4 kept rung is not the fifth member.
- **A window's LATER statements** (multi-statement windows only): on a state window each takes one of today's kept
  rungs at the window's seat (`rotation_anchors`' three, `spun_cell.py:191-205`), today's rotation order first; on
  a develop window they march.
- **The shift is the BAR's** (A.0 R14). The leash and `BarSeat` are per bar (`admitted_shifts`,
  `figure_entry_plan.py:59-65`; moved beside `REGISTER_LEASH` = 7, `figure_register_trajectory.py:134`).
  - Every window of a bar takes the bar's shift, each at its own seat (today's per-window `figure_seat`) plus one
    octave per unit. A tail window takes the bar's seat and shift and has no node (round-2 runner M3).
  - A shift is admitted where `admitted_shifts` admits it on the bar's `BarSeat` and every window of the bar has a
    candidate at it. Shift 0 always has today's.
  - Every reader of the figure seat (`pair_seats`, `pair_seats_at`, `register_later_windows`, A1's `runner_roots`)
    reads the door's planned seat (S3.4): one source.

**Hard rules:**
- the compass;
- a window's first statement on a member of its row;
- **the fifth rule, the approved one** (`figure_entry_plan.py:95-96`): no window-first statement opens on a fifth
  after the part's previous window-first statement did, where the two are JOINED (the same bar or consecutive bars).
  Across a gap there is no fifth rule. On the praeludium this is "a fifth never follows a fifth across a barline"
  verbatim.
- **no NEW altered-fifth opening** (A.0 R32): a window-first statement on a fifth member that sounds a diminished or
  augmented fifth over the window's root (`planner_authority.md` S12.6's refusal) is a candidate only where the
  approved objective's own optimum, (b0), opens that bar on it at that shift: the praeludium's ear-approved openings
  (C_2 b2, G_8 b26) stay, and the full objective never adds one (the G_4 bar 4 stop at layer b).
  - **The guard** (L030): fill 1 refuses a `fifth` candidate on a window the pin table does not pin at every window
    (`root_pin.py:69-75`, read through a public accessor). On M1's presets only the praeludium's leaping bass meets a
    fifth row. The peer's and the suspension's fifth conditions are M1p's (S3.6).
- **No restatement inside a window.** Among any three consecutive statements of one window, no two share an anchor.
  If the rotation offers fewer rungs than this requires, LINE also admits chord tones within its octave
  envelope whose actual statement and continuation fit the instrument's compass.
  Today's rotation opens them on distinct rungs by construction; a restated statement wriggles in place
  (`workflow/bob.md:39`).
- **No hard literal loop** in the raw notes of three consecutive statements of joined bars (`find_loops_in_notes`,
  `hard=True`), exact in the state. A gap restarts the window, as the approved `joined`/`deeper`
  (`figure_entry_plan.py:87-93`). The three-bar horizon is asserted on the finished line (S3.1).
- **The extreme.** The window's planned extreme toward the second voice lies within today's envelope at its seat:
  the cell stated from each kept rung on a state window, the march from each first-statement candidate on a develop
  window. Every LINE candidate is a window today's builders build, so it holds by construction for both builders;
  it is asserted (L030). In CHORALE it is a filter (S3.3).
- A later statement may open on any kept rung, vii°'s diminished fifth included, as today's rotation does
  (`spun_cell.py:335`: F_14, Bb_22, G_4). LINE adds no rule there; S7.4 counts those openings apart from runner
  openings (A.0 R28, CON-10).

**Cost: the approved programme's own integer sum, generalised to every statement seam of the part** (A.0 R13;
`figure_entry_plan.py:36-38, 99, 108-109`), summed over the path:

`1000 * SEAM + 10 * MEMBER + 1 * SHIFT`

- **SEAM:** |first raw note - the previous statement's last raw note|, in semitones, at every statement seam of the
  part: the barline, inside a window, and across a gap from the part's own last planned statement.
- **MEMBER:** 1 per window-first statement not on its row's first member.
- **SHIFT:** 1 per bar on a shifted seat.
- **Ties:** exact ties go to the earlier candidate in candidate order, as the approved DP breaks them: member in row
  order, shift in `FIGURE_ENTRY_SHIFTS` order (-1, 0, +1), then a later statement's anchor in today's rotation
  order. Today's choice is never in an exact tie with another first-statement candidate (the MEMBER and SHIFT terms
  separate them), so today's choice comes first wherever it ties.
- The 1000:10:1 is the approved build's own, not a new ratio (D016). Its edge, ten shifts tying one member and eleven
  outweighing it, is inherited and declared.
- **RUB and HOME are dropped** (A.0 R13): RUB had no Bach rate (M1.0 F8 measures it as context for a follow-on) and
  HOME flipped approved ties. The sawtooth is bounded by the kept-rung envelope; the within-bar monotone runs stay a
  registered column.

**What (b0) and (b) predict** (A.0 R15; registered per piece before (b) runs; `fold2/probes/praeludium_b_moves.py`
on `D:\q1\k12c`):
- **(b0)** runs LINE with its node widened to the approved row (a whole runner-above bar, its later statements in
  today's rotation order), the approved objective (barline seams of joined rows only, no gap seam) and the approved
  rules (the fifth and three-bar loop rules across joined rows). It is asserted EQUAL to (a0) on every praeludium,
  bar for bar, the (member, shift) of all 189 approved rows. A failure is a stop.
- **(b)** is LINE on its full domain. A cause enters only at these bars, each with ONE reason, by precedence
  runner-below > gap > later statement:

  | Praeludium | Runner-below (migration, newly planned) | Gap seam (from) | Later statement (within-bar seam) |
  |---|---|---|---|
  | G_4 | v1 b11-14 | v0 b15 (from b10) | v0 b1, 2, 4, 5, 6, 8, 9, 10, 16 |
  | D_7 | v1 b12-15 | v0 b16 (from b11), b30 (from b25) | -- |
  | G_8 | v1 b10-13 | v0 b14 (from b9) | -- |
  | C_2, F_5, G_3, G_1, SD D/1 | -- | -- | -- |

  *(M2, 2026-10-01: the praeludium's migration is forbidden, so after M2 no praeludium has a runner-below bar, nor
  the gap seam that followed it (G_4, D_7 and G_8's runs are one plain line; a foundation D.solo has no second voice).
  This table, like S8 item 9, is M1c's unbuilt design record on the pre-M2 tree: it is re-derived at M1c's start on
  M2's AFTER.)*

  - A cause reaches every bar of its part's line (the gap seam joins the line across the gap), so on G_4, D_7 and
    G_8 any runner bar may move. A moved bar with no cause of its own carries the reason of the nearest listed bar on
    its part's line.
  - On C_2, F_5, G_3, G_1 and SD D/1, (b) is (b0): 0 moved bars predicted, and any move is a stop.

**The trajectory still owns the register.**
- Every anchor is one today's builders build at a leash-admitted seat. So the figure sits where the trajectory puts
  it, plus the octave the leash admits.
- A carry that cannot continue inside the envelope pays one seam. That is Bach's pattern restart (846 crosses
  within 2 st 1/34), not a drift.
- Constant-travel cells cannot march out of the bar (G_4 +5 positions a statement, Bb_3 -7; round-1 music critique
  M3): each later statement re-opens on a kept rung. The sawtooth's tooth is the kept envelope, about a fifth.

**One-statement windows** (A-F1). Where one statement fills a window, LINE's only choice is the bar's shift, plus
the praeludium's member (S3.1's table).
- So M1's LINE moves a one-statement prelude window only where a second seat is admitted: 15.2% of bars on
  average (`figure_register_trajectory.py:130-131`).
- The praeludium measured exactly this variant, the third always with the octave the leash admits: barline <= 2 st
  went from 25% to 28%, "marginal, because the member is where the freedom was"
  (`praeludium_figure_entry.md:137-139`).
- Figure memory on those preludes is M1p's (S3.6). S0 item 2 and S9 say so.
- No reading widens past the envelope. Widening is "moving the seat", refused at 0415:986, and a wider leash
  "makes it wander" (`figure_register_trajectory.py:126-133`, #0244).

**The shadow** (A-M10: planned, not excluded).
- A parallel (shadow) span is planned in LINE on its row, `shadow: [root]`. That is #0329's root opening, the one
  upper runner exempt from the no-root rule, because its locked sixth below spells the third
  (`spun_parallel.py:207-219`).
- The entry programme's assert refusing the family (`device_schedule_entry.py:74-76`) goes with the stamp.
- Planning it keeps each part's carry through the shadow spans. They sound in 7 of 9 pieces (N2's eight preludes
  and 006), and excluding them would break the line at every one.

### 3.3 · CHORALE mode (the arch at M1)

**DELETED 2026-10-06 (M1p closed, S3.6): this section is the record of what was built.** As built at M1c
(2026-10-02): built, tested, UNWIRED -- Bob refused it on the arch (A.0 R42). Two changes to
the text below were built: R31 binds everywhere (no forced restatement, his ruling: the 846 exemption refused) and
R34's licence is widened (A.0 R41).

**Scope: exactly what Q1's arches present** (A.0 R17). Measured on the 25 arches of `D:\q1\k12c`
(`fold2/probes/arch_chorale_class.py`, `arch_openings.py`):
- **the bar clock only:** one harmony per spun bar (`prelude_arch.yaml:78`), so every window is a whole bar and none
  is a tail;
- **the rotation only:** no develop in any trace; `_spun_span` sets no `spun_develop` (`prelude_arch.py:147-150`);
- **non-elaborate:** one runner onset pattern per arch (no relief) and `elaborate` unset (`prelude_arch.py:51-52`),
  so no snap and no weave;
- **two runner roles:** upper (439 soprano-led bars, every one opening on the third today) and foundation (308
  bass-led bars, every one on the root). The arch is all-peer: no shadow;
- **statements per window:** 1 in 3/8 and 3/4 (9 arches), 2 in 6/8, 2/2 and 4/4 (13), 3 in 9/8 (Bb_1021, C_1023,
  Eb_1012).

CHORALE asserts (L030) that each window it plans is a whole bar, a state window, not elaborate, and not a shadow
span. The tail, the develop march, relief with the snap and the weave, the half-bar clock and the shadow row are
M1p's, designed and built there (S3.6); none reaches master inert.

**The shape** (read once per cell and runner role, deterministic):
- **The home statement.** The cell from its row's member over a root-position triad, the root at level 0: an upper
  runner opens on the third (2), a foundation runner on the root (0).
- **Every note has a CLASS** (A.0 R16).
  - A note whose level is a chord tone of the home (level mod 7 in {0, 2, 4}) is a STRAND note. Each distinct strand
    level is a strand (two levels an octave apart are two), ranked by pitch; K is the strand count.
  - Every other note is an ORNAMENT: a diatonic offset from its nearest strand. On a tie it belongs to one of the
    TIED strands only (round-1 music m2):
    1. the one the NEXT note reads (for a statement's last note, the next statement's first);
    2. else the one the previous note reads;
    3. else the lower.
  - `spun_refit.cell_strands` stays the refit's two-strand reading; a shape needs every level.
- **The result** is the SHAPE: per note (onset, duration, class, strand rank, ornament offset). The first note's rank
  is the shape's OPENING rank.

**The chorale: a voicing per STATEMENT** (A-F3).
- **The voicing.** K strand positions, strictly increasing, each a chord tone of the window's chord
  (`chord_snap_offsets`; the arch plans triads). The note of rank r and offset o sounds at position p_r + o.
- **A voicing keeps every note's class** (A.0 R16): every ornament note lands on a NON-chord tone of the window's
  chord. This is what "the same shape" means. It refuses, for instance, the 1-5-8 bass reading of [2,3,-5,2,3],
  whose "+3" ornament would land on the octave root.
- **Inside a window.** The window's statements are voice-led like consecutive windows, at the same cost. They share
  the window's seat and the bar's shift.

**Candidates** for one statement:
- a window's FIRST statement: the opening strand on the seat plus the row's member, exactly, at the bar's seat (the
  trajectory's, or a leash-admitted shift, S3.2); the other strands as the rules allow.
  - On every Q1 arch bar that member is the rotation's own opening today (439 of 439 upper bars on the third, 308
    of 308 bass-led bars on the root; `arch_openings.py`), so the home voicing at shift 0 is today's statement. A
    (bar, shift) whose rotation does not keep the member offers no candidate.
- a LATER statement: the opening strand on one of the window's three kept rungs (S3.2); the other strands as the
  rules allow.

**Hard rules** (A-F2, A-M14, A.0 R16):
- the compass, for the whole shape;
- **the class:** every ornament note on a non-chord tone of the window's chord;
- **completeness:** the voicing states at least as many distinct chord members as the home's strands do (three on a
  K = 3 reading, two on a K = 2 one);
- **doubling:** a member sounds at most as often as the home sounds that same member (at most once where the home
  does not double it), and never the leading tone, a diminished or augmented fifth, or a seventh doubled (m4);
- **spacing:** each adjacent strand gap is the home's gap plus or minus one chord-tone step, never zero. The outer
  span is at most the home's plus one chord-tone step (round-1 music M5: a spread voicing stretches the figure to
  19-23 st, against 8-9 today);
- **the tritone:** no two strands a tritone apart where the home voicing on the same chord has none. It keeps vii°'s
  B-F out of the K = 2 bass readings (F_1019's (root, fifth), [2,3,-5,2,3]'s (fifth, root)), which the class rule
  alone admits there. The K = 3 readings keep their own root-fifth tritone on vii°, as today;
- **the runner opening** (a window's first statement's first note, A.0 R28) is on its row's member and never a
  diminished or augmented fifth over the root (#0415 `dd6571e7f`; `planner_authority.md` S12.6). The arch's rows
  hold no fifth, so S3.2's fifth rule binds no CHORALE window at M1.
  - A LATER statement may open on vii°'s diminished fifth, as today's rotation does. On a 9/8 arch's vii° window the
    three close voicings open on the root, the third and the fifth, one each; a ban at every statement would leave
    two voicings for three statements, and the restatement rule would then refuse every vii° bar of Bb_1021, C_1023
    and Eb_1012.
- no two CONSECUTIVE statements of one window share a voicing (A.0 R31: on the 9/8 arches the extreme filter leaves
  two later voicings for three statements, so A-B-A is admitted; it is no hard loop, which needs three copies);
- no hard literal loop in the raw notes of three consecutive statements; the three bars are asserted (S3.1);
- **the extreme:** the window's planned extreme toward the second voice lies within S3.2's envelope extreme at the
  same seat. It is a FILTER here: the chorale never reaches further toward the second voice than today's rotation
  can, so A1's seat-to-root proof keeps its meaning (S3.4).

**Cost, lexicographic:** (VL, the LINE sum).
1. **VL.** The sum over strands of |position - the same rank's previous position|, in semitones; a held common tone
   costs 0. Across a gap it is measured from the part's own last planned voicing.
2. **The LINE sum** (S3.2): `1000 * SEAM + 10 * MEMBER + 1 * SHIFT`. On the arch MEMBER is always 0 (one-member rows).
3. **Ties:** candidate order, shift (-1, 0, +1), then the opening strand ascending.

**Why this order.** VL leads because the voice-led chorale IS the mode: 846's strands hold or step .82, and its
common tones stay at pitch 60/61. SEAM follows, because in the pattern carry regime the barline is a restart (846:
1/34 within 2 st). RUB and HOME are dropped from both modes (A.0 R13).

**What the rules leave on the arch, per cell and role** (A.0 R16; `arch_chorale_class.py`; voicings are strand
positions over the root, per octave). The four cells:
- **A** [2,-4,4,-5,4]: 11 arches (Bb_1009, Bb_1010, Bb_1021, C_1004, C_1018, C_1023, Eb_1012, F_1007, F_1014,
  F_1015, F_1020);
- **B** [2,-2,-2,4,-5]: 4, all 3/4 (Bb_1022, Eb_1016, F_1001, F_1024);
- **C** [2,3,-5,2,3]: 9, 2/2 and 4/4 (C_1000, C_1002, C_1003, C_1005, C_1008, C_1013, C_1017, Eb_1006, Eb_1011);
- **D** F_1019's [2,-3,3,-2,3,-5,5,-4,4,-3,3]: 1, 3/4.

| Cell | Role | K: strands | Window-first voicings | Later-statement voicings |
|---|---|---|---|---|
| A | upper | 3: root, third, fifth | 1: (0,2,4), today's | the 3 close positions |
| A | foundation | 3: fifth below, root, third | 1: (-3,0,2), today's | the 3 close positions |
| B | upper, foundation | 3 | 1 each: (0,2,4), (-3,0,2) | none (one statement a bar) |
| C | upper | 3: third, fifth, root; no ornament | 1: (2,4,7) | the 3 close positions |
| C | foundation | 2: root, third (5 = third +3) | 1: (0,2); the 1-5-8 (0,4) fails class | (0,2), (2,7), (4,7)*, (4,9) |
| D | upper | 3 | 1: (0,2,4) | none |
| D | foundation | 2: root, third (ornaments +-1, -2) | 2: (0,2), (0,4)* | none |

\* not on vii°: the tritone rule.

- **The downbeat** statement is today's statement, at the octave the chorale's cost chooses among the admitted
  shifts, on every cell and role but one: F_1019's bass-led bars, which may open (root, fifth) for (root, third).
- **Close positions only** holds for the K = 3 readings. The K = 2 bass reading of C also reaches (third, root),
  (fifth, root) and (fifth, third) on its later statements.
- **Declared, new:** on the 2-statement arches a bass-led later statement may open on the FIFTH: cell A's (2,4,7),
  and cell C's (4,7) and (4,9), whose lowest strand is the fifth (a six-four). Today's two-statement rotation never
  does: it opens statement 2 on the third (`spun_cell.py:205-210`), and only the 9/8 arches' third statement reaches
  the fifth. M1.1 counts them per piece, a declared move for Bob's read.
- **One-statement arches** (3/8 and 3/4: 9 of Q1's 25; C_1004 in N2): eight move by octave only; F_1019's bass-led
  bars have the second voicing. Loosening the rest needs a fifth opening (D2) or a wider span, both M1p's design
  stop.
- **Multi-statement arches** (13 with 2 statements a window, 3 with 3): the later statements move to other voicings,
  voice-led, and never restate inside the window. Bb_1021's three statements are three voicings, so its hard loop
  is gone by construction.
- Whether a piece is "fully moved" is read from the Q1 `.note` diff, never assumed (A.0 R17; S8.5).

**What the ear hears.**
- The same shape on every statement: every note keeps its class, rhythm and rank order, while the strands move as
  a close chorale.
- The downbeat keeps the third over the root (08-05), and the bass-led turns keep the root.
- A returning chord may arrive in another octave, or on a later statement in another inversion. But the arch's SPIN
  harmony is a period-5 cycle (IV vii iii vi ii, F_1007 trace `L2h`), and an optimum over periodic harmony is
  periodic. So the replays fall only in part (round-1 music M6: a complete close chorale keeps 15-16 of F_1007's 18
  pairs), and they end only with Chaz's root 2 (S9 item 3).
- The arch plans triads: `prelude_arch.py:377-380` calls `plan_harmonic_grid` with no `quality`. Its vii° comes
  every fifth SPIN bar (132 bars over the 25 arches). The diminished fifth is a strand of the K = 3 readings there,
  never a runner opening, never doubled, and never a new tritone between strands.
- Measured at M1.1, not assumed.

**The rulings it bends.**
- The shape's intervals change with the voicing. His ruling of 2026-09-30 (item 169) supersedes the 07-13 literal
  ruling on the arch. LINE keeps 07-13. (D1 bends it on M1p's preludes, S3.6.)
- #0415's "bending a cell" (0415:986) is re-opened by that ruling, for the arch only.
### 3.4 · Who reads the runner plan

**The runner plan is fill 1 of the plan object (S3.5). Every reader reads that object, and none re-derives the
figure. Every reader of the figure SEAT reads the door's planned seat through one accessor, shift included (A.0
R14).**

- **The planned seat** is `RunnerPlan.seat_midi` of the runner window (bar, w): the window's own trajectory seat
  (`figure_seat` over its chord, `register/support_seat.py:115-133`) plus 12 x the BAR's shift. The shift is decided
  per bar, because the leash and `BarSeat` are per bar (`figure_entry_plan.py:59-65`), so every window of a bar, a
  tail window included, carries the bar's shift (S3.5).
  The cell draw, trajectory and figure seat share the compass budget for the actual root and
  frame. They measure the lower reach in that frame's exact diatonic steps. The upper reserve
  protects the highest playable key where the chord colouring can raise that key.
- **One accessor**, `register.support_seat.planned_runner_root(*, spec, bar, w) -> int`, reads the door
  (`GaitVariant.line_plan`, the span's runner part, (bar, w)). It refuses a door-less span or a missing window
  (L031). These are ALL the readers of the figure seat at master (grep of `figure_seat`, `pair_seats`,
  `pair_seats_at` and `runner_roots` over `src/`, `tools/`, `tests/`):
  1. **A1** (`planner/register_principal_clearance.py:45-58`, `runner_roots`). The body reads the accessor where it
     re-ran `figure_seat` (`:55-56`). `scoring` drops, since it served only `figure_seat`'s compass. Its three
     callers each drop that keyword: the A1 hook (`register_script_costs.py:163`), the ledger's `principal_runner`
     anchor (`register_ledger_build.py:127`) and `tools/research/nvoice_s1_3_plan.py:125`.
  2. **The support seat** (`pair_seats`, `support_seat.py:136-181`). `support_octave` picks against the planned
     root, never `figure_seat`'s (`:222-228`), and the lane assert (`:176-180`) stays.
     - Why it must: today a `voice_led` shift moves the figure (`spun_gesture.py:251`) while the support is seated
       against the UNSHIFTED root (`:246`). With A1 alone on the shifted seat, the walk DP could take a lane that
       clears the shifted root and not the unshifted one, and the lane assert would refuse a piece that composes
       today (layer a'1 on the `voice_led` praeludia; layer b on every shifted window).
  3. **The later-window lane** (`pair_seats_at`, `:214-229`, called by `register_later_windows._span_later`,
     `:55-59`). It is derived against the planned root of that (bar, w). So A1's later-window rows
     (`register_principal_clearance.py:79-81`) and the lane the support seats on judge one root.
  - **Their figure half dies.** After M1 nothing reads the figure seat that `pair_seats` / `pair_seats_at` return
    (fill 1 builds the figure). They become `planned_support_seat` and `planned_support_seat_at`, which gain `w` and
    return the support seat alone. The census tools that call them take the new names: `tools/research/nvoice_s1_1a_plan.py:182`,
    `nvoice_s1_3_plan.py:327` and `plan_census_arch.py:119`.
  - **Not readers.**
    - Fill 1 seats the figure with `figure_seat` alone and writes the door. It cannot read a lane: `support_target`
      asserts the lane door (`support_seat.py:198-204`), and fill 1 runs before `attach_register_plan`.
    - The draw-time gate `realizer.spun_seat.cell_seats_spans` predicts the UNSHIFTED seat, and shift 0 is always
      admitted (`figure_entry_plan.py:63`).
  - **Fixtures** (`tests/support_seat_test.py`, rewritten):
    - an upper runner shifted +1, whose lane clears the shifted root only, seats its support on the lane;
    - must reject: the same lane under a door holding shift 0 trips the lane assert;
    - must reject: a spec with no door, or a door without the (bar, w), is refused by `planned_runner_root`.
- **A1's arithmetic is unchanged.** It compares the walk SEAT with the runner ROOT, whole octaves apart
  (`support_seat.py:93-97`, `support_octave` `:51`). A1 never reads the planned extreme, for three reasons:
  - An extreme read changes A1's verdict on TODAY's figure too, because the figure reaches `down` below its
    anchors. It would move lanes on every spun piece for a cause other than the carry.
  - That would re-open S1.3's measured rule: moving walks with no clearance reason was rejected
    (`register_principal_clearance.py:8-11`).
  - The extreme is the runner's own business (S3.2, S3.3), never A1's row.
- **Item 176.** Today A1 reads the UNSHIFTED seat, so a praeludium bar with a `voice_led` shift was never proven
  clear. The one accessor closes that gap at every window, the later windows included.
- **CHORALE windows** carry their planned seat too, shift included (A.0 R2), and every reader reads them alike.
- **Walk seats and lanes move** only where a planned shift is non-zero (A1 is a register-DP row, so both can move),
  later-window lanes included.
  - On today's figure that is the `voice_led` praeludia's shifted bars (layer a'1).
  - On the carried statement it is every shifted window of either mode (layer b).
  - They are declared per piece, and the census rows that read them are declared by name (S3.5 "The plan mirror").
- **Order.** The accessor asserts that the door holds the window. Fill 1 precedes `attach_register_plan` (S3.5),
  whose script (A1), later windows and ledger read it. So the assert names a planner-order defect, never a render
  fallback.
- **The second-voice plan** (fill 2, S4) reads the runner windows as FIXED input: their notes, their extreme, and
  each part's own previous planned notes (S6, `SpunWindow`).
- **The hand-over approach is not a reader.** It keeps today's target, `register_targets` (A.0 R20). The
  reporter's A-M13 column compares that target with the entry bar's first planned runner note.
- **The echo stamp** (S5) reads each window's planned statements.
- **The render** emits the windows (S6), and **the trace** prints their provenance (S7.5).

### 3.5 · The plan object

**One frozen object holds every planned note of every spun chord window, per part, with that part's seat class and
role.**
- It rides the register carrier as a door, `GaitVariant.line_plan`.
- Fill 1, the runner, is written in the model's `build_spans`. Fill 2, the principal, is written right after the
  register plan.
- The render reads the object and nothing else. KB3's secondaries and A3b's co-runner join it without a new key.
  M3 reuses its line kernel and its provenance types (S4.5).

**The types** (`src/common/domain_line_plan.py`, NEW). All are frozen (L022). The render reads them, so under A009
they live in `common/`.
- They are plain data and import nothing from `checker/` or `planner/`. A `PieceFault` field would close a cycle:
  `common.domain` -> `domain_plan` -> `domain_line_plan` -> `checker.piece_checker_faults`, which imports
  `common.domain` (`piece_checker_faults.py:12`).
- `RawNote = tuple[Fraction, Fraction, int, int]`: (onset, duration, natural MIDI, 1-based degree).
  - This is its one home (L017). Five local copies re-point to it in the same commit, one import line each,
    byte-inert: `realizer/spun_cell.py:56`, `realizer/realize_context.py:19`, `surface/surface_types.py:26`,
    `exordium/exordium_span_assembly.py:16` and `exordium/exordium_span_events.py:18`.
  - The sixth copy, `realizer/seam_carry.py:38`, is DELETED with `window_close` (`:93-108`), its only user.
- `PlannedWindow`: one part's notes in one chord window.
  - `klass`: `runner` or `principal`. `secondary` is refused until KB3.
  - `role`: R, C or H. T never has a window.
  - `win_start`, `win_end`.
  - `notes: tuple[RawNote, ...]`: onset-ordered, non-empty, every onset in [win_start, win_end).
  - `runner: RunnerPlan | None`: set iff the class is runner.
  - `line: LinePlan | None`: set iff the class is principal.
  - `breath: BreathTouch | None` (stage BR.1, `common/domain_breath.py`): the phrase breath touching the window --
    fill 1 sets the runner's, fill 2 copies it onto the principal's -- else None. A window holding the breath's
    landing lands there jointly (the BR design's S6 as critique 2 revised it): its last note sounds at the landing,
    unbroken to the release and no further, attacked at the landing, at a thinning comma's arrival, at P by the
    residual's runner, or on a held voice's own earlier strike (`BreathTouch.landed`).
  - `__post_init__` asserts each of these.
- `RunnerPlan(seat_midi, shift, opening, statements)`, the runner's provenance (as built at M1-S; the design's
  `carry` field, LINE or CHORALE, is M1c's and is not built):
  - `seat_midi`: the window's planned root, shift included (S3.4). Every reader of the figure seat reads it.
  - `shift`: the BAR's whole-octave shift. At M1-S it is the voice-led entry's (admitted by the leash on the bar's
    `BarSeat`, `admitted_shifts`), and 0 on every rotation window. Every window of one bar holds the same shift; the
    door asserts it.
  - `opening: int | None`: the window's first statement's member, a diatonic offset over the root (the rotation's,
    or the voice-led entry's). It is None exactly when `statements == ()`.
  - `statements: tuple[int, ...]`: the anchor (one diatonic position) each statement that STARTS in the window
    opens on, today's kept rungs in rotation order from the opening. A develop window records its first statement
    only; the rosalia marches the rest.
    - A TAIL window (no statement starts in it) holds `()`. Its notes are the refit of the statement begun earlier
      in the bar, at the bar's shift.
    - *M1c's design (not built):* under LINE a later statement's anchor is a CHOSEN kept rung (S3.2; A.0 R13); under
      CHORALE each statement holds a voicing, K strand positions from low to high, so the field becomes
      `tuple[tuple[int, ...], ...]`.
- `LinePlan`, the principal's provenance:
  - `family`: whose ranker G is.
  - `solver`: `greedy` (G stands: suspension and shadow) or `planned` (L).
  - `departures: tuple[Departure, ...]`, each `Departure(onset, reference_midi, planned_midi, cures)`, where
    `cures: tuple[MemberRef, ...]`.
  - `residuals: tuple[Residual, ...]`, each `Residual(member: MemberRef, blocked_by: str)`. `blocked_by` names the
    first block that excludes every cure, one of `LINE_BLOCKS` (asserted; built in `common/constants_texture.py`, the cross-module home): `fixed` (no line
    note may move), `breath` (stage BR.1: the line notes that could cure it are a phrase breath's fixed points, held
    for L, `planner/phrase_breath_held.py`), `compass`, `spelling` (every cure needs a departure that is not spelling-neutral, A.0 R33), the 13
    protections of S4.3 in their order, `domain` (outside D_d), and `trade` (a cure passing every test, which would
    not lower L's objective; asserted never to lower it).
  - `MemberRef(onset, voices, pitches)`: one `metric_parallels` member as plain data. It holds the checker's own
    address (the onset the fault is reported at, as `PieceFault.onset`, and the voice pair) and its four SOUNDING
    pitches `(a1, b1, a2, b2)` (A.0 R33), the arguments of `is_metric_parallel_pair`; the trace prints them (S7.5).
  - A departure or residual is charged to the window of its latest onset (S4.3's instance rule).
  - A `greedy` window has neither.
- `LinePlanDoor = Mapping[int, Mapping[tuple[int, int], PlannedWindow]]`: part -> (bar, w) -> window.
- **Field counts.** `PlannedWindow` 7, `RunnerPlan` 4 (5 with M1c's `carry`), `LinePlan` 4, `Departure` 4, `Residual` 2 and `MemberRef` 3,
  all within M001(d)'s 15.

**Keying: by part, then (bar, w), with the role riding the entry.** This is the `LaneDoor` shape (`domain_lane.py:29`).
- A part's memory is its own line in time order. It follows the part across a carrier swap, where the part changes
  class. It never follows a rank.
- `klass` and `role` are COPIED from the span's `SeatRole` and asserted equal at each fill. The texture's decision
  stays the one decision; the precedent is `FigurationSpec`'s `principal_family` assert
  (`domain_plan_figuration.py:187`).
- KB3 adds `secondary` entries, and A3b adds its co-runner through its own principal family (S4.5). Neither changes
  the key. **Built (A3b, 2026-10-02; A3b.2):** the co-runner is fill 2's third SOLVED family -- its derivation of the
  head gives the rhythm and a `contour` preference, M1w's solve the pitches against the runner
  (`planner.spun_line_corun`, `planner.spun_corun_fill`: every derivation solved over the turn, the cheapest kept);
  each span is L-fixed (every layer held); its octave band and its barline seams are the register's
  (`planner.register_corun_turns`), and a solved peer closing into it reads its first note -- the bar's root at the
  seat, the pin -- as a known successor (`spun_corun_known.corun_known`). (A3b.1 built it as a TURN-planned FIXED
  family emitting the derivation literally; Bob refused the vertical, `output/nvoice_parts/a3b/STOP.md`.)

**The carrier: a door on `GaitVariant`, `line_plan: LinePlanDoor | None = None`.**
- It REPLACES `figure_entries` (`domain_plan.py:317`), which is deleted (item 172). *(As built at M1-S:
  `FigureEntry` itself stayed, `common/domain_figure_entry.py`, the voice-led entry's value; fill 1 recorded it on the
  bar's runner windows, `RunnerPlan.opening` and `shift`. Both went with the praeludium, 2026-11-25.)*
- Chosen over the alternatives:
  - **GaitVariant** has 13 fields and keeps 13. `domain_plan.py` is 80/80 and NEW, so M008 binds (measured); the
    swap keeps it at 80 and no split is needed. The render already holds `spec.gait_variant`. The precedent is the
    `lanes` door: stamped on every span's shared carrier, read-only (`register_lanes.py:52-61`).
  - **A `FigurationSpec` field** is refused. FigurationSpec has 23 fields against M001(d)'s 15, and a 24th deepens
    the debt. A per-span object would also cut one part's line at every span seam, which is exactly where the seam
    context lives.
  - **`FormalPlan`** (20 fields) is refused: `render_spun_span` receives `spec` only.
  - **`WindowLane`** is refused: it is the register plan's seat, and a note line there would state the register
    twice.
- The door rides every span's carrier, pedal spans included, because the carrier is piece-wide
  (`figure_register_trajectory.py:386-403`). No pedal span reads it.

**Fill 1, the runner** (`planner/spun_runner_plan.py`, NEW, `plan_spun_runners`).
- **Placement.**
  - Device schedule: fill 1 replaces `stamp_figure_entries` as the last planning pass of
    `device_schedule_stamps.stamp_spans` (`:71-72`). The echo stamp (S5) follows it, because it reads fill 1's
    statements. *(As built: the echo stamp runs in the model, after the gather, where it hands its owner schedule
    to `PlanSpans`, so it never enters `stamp_spans`, whose last pass stays fill 1; since stage BR.0
    (`nvoice_parts.md` item 216) `stamp_spans` returns `(spans, breath_plan)`, the phrase breaths planned just
    before fill 1.)*
  - Arch: in `prelude_arch.build_spans`, fill 1 runs after `plan_texture` (`:397`), then the echo stamp, then
    `_trace_turns` (`:400`).
  - So fill 1 runs before `stamp_root_pins` (`formal_planner.py:282`) and before `attach_register_plan`
    (`driver.py:331`), whose A1 reads it.
  - It reads the relief, the texture and the grid that the stamps produced.
  - `apply_gather` runs after it but rewrites only the gather's PEDAL span and its bars' authored harmony
    (`device_schedule_gather.py:147-160, 164-185`).
    Fill 2 re-checks every runner window's bounds against the final grid.
- **BarSeat is carried, not re-run, and it decides the shift per bar** (A.0 R14).
  - `stamp_figure_register` returns `(spans, seats)`: the `plan_bar_seats` decision it already makes
    (`figure_register_trajectory.py:309`), one `BarSeat` per spun bar. Both models hand `seats` to fill 1.
  - `admitted_shifts(seat)` tests the bar's chosen root against its home (`figure_entry_plan.py:59-65`). It and its
    shift tuple move beside `REGISTER_LEASH` (`figure_register_trajectory.py:134`). *(As built: the function
    moved; the shift tuple stayed `common.domain_figure_entry.FIGURE_ENTRY_SHIFTS` until 2026-11-25, and is now
    `_RUNNER_SHIFTS` beside the function, `planner/figure_register_trajectory.py`.)*
  - Every window of the bar takes the bar's shift. Each window's seat is its own `figure_seat` plus 12 x that shift.
  - The entry stamp's re-run and its equality assert go with `device_schedule_entry.py` (`:57-59`, `:102-104`).
  - *As built (2026-11-23, d9f0dd8de):* for ordinary paired device figures, cell selection checks that each chord
    window leaves a physically seatable runner and principal under the principal's register bounds
    (`planner/register_spun_cell_admission.py`). The compass reserve uses the same chord snap as the figure builder
    (`register/chord_snap.py`) to determine its lowest possible root-anchored pitch. Before fill 1 binds the complete
    runner, the register plan checks each octave across all windows against the support's own admissibility rows
    (`planner/register_joint_spun.py`). It keeps the trajectory's preferred octave where possible and hands only
    compatible whole-bar shifts to the carry.
- **As built (M1-S): the entry programme is planned INSIDE fill 1.** *(Superseded: M1c replaced the programme by
  LINE's b0 (S3.0), and the voice-led entry went with the praeludium, 2026-11-25; every window now opens on
  `phrase_breath_approach.window_opening`.)* On a `figure_entry: voice_led` preset,
  `planner/spun_runner_entry.plan_entries` builds HEAD's rows and candidates (the rows/candidates half of the deleted
  `device_schedule_entry.py`: every whole runner-above bar, each leash-admitted member and octave built by
  `realizer.spun_bar.bar_raw_figure`) on the `BarSeat`s fill 1 is handed, and HEAD's programme
  (`planner.figure_entry_plan.plan_figure_entries`) chooses. Every other window opens on the rotation's member
  (`realizer.spun_bar.entry_opening`). `planner/spun_runner_geometry.today_notes` builds each window's sounding notes
  with today's `realizer.spun_bar.bar_fig_notes` at the bar's shift, the B3 refit of a statement begun in an
  earlier window included.
- **Completeness assert.**
  - For every spun span and every runner-class seat of its texture: exactly one window per (bar, w) of
    `bar_windows`, and no runner-class window anywhere else.
  - Every window of one (part, bar) holds one shift.
  - `opening` is None exactly on a window starting no statement before its limit: a tail window, or one a phrase
    breath reaches at or before its first statement (below).
- **The phrase breaths (stage BR.1, the BR design's S4, S6).** `plan_spun_runners` takes the plan's breaths
  (`planner.phrase_breath_plan`, stamped just before it) and builds each at source in every runner window it touches
  -- the windows overlapping [P, barline):
  - today's figure with the builder's own limit moved from the barline to P (`today_notes(rw, shift, opening,
    limit)`; the tiling phase stays the barline's, `spun_cell.py` is not edited, nothing built is trimmed); a window
    starting at or after P holds the breath alone;
  - the runner's part of the breath from P (`planner/phrase_breath_runner.py`, dispatching per tier to
    `phrase_breath_comma`, `phrase_breath_thinning` and its plain gesture over `phrase_breath_approach`,
    `phrase_breath_clausula` and `phrase_breath_seat`): the slowed approach built toward its landing at the planned
    seat's anchor, the comma's hold or 2 -> 7 -> 1 (the upper walk ends on the leading tone at the tonic's planned
    seat wherever V is seated: BR.1b's one-seat refusal was dropped by his answer 6, 2026-10-07), the landing held
    to the release (the
    thinning comma's settle on W's third), the residual one-window landing at P;
  - a lower runner's hold written as its own earlier strike continued where that strike sounds the hold's pitch into
    P (`phrase_breath_held.continue_hold`);
  - its `RunnerPlan` records the seat, the shift and only the statements starting BEFORE P (the register plan reads
    `seat_midi` alone, so the register script is unchanged), and the window carries the breath's `BreathTouch`.
  - The voice-led entry prices no barline the breath frees: every bar whose downbeat lies in (P, barline] is a free
    entry (`spun_runner_entry.free_bars`, `EntryBar.free`; `praeludium_figure_entry.md`). *(Since 2026-11-25 LINE
    reads `free_bars` alone; the voice-led entry, `EntryBar` and `praeludium_figure_entry.md` went with the praeludium.)*
- **Refusal moved from render to plan.** A runner-alone span of the parallel family is refused here
  (`realize_spun_delegate.py:149-153`). Its figure option is still unstated. The mirror shows this refusal at stage
  `plan`, predicted on 0 plans (below).

**Fill 2, the principal** (`planner/spun_lines.py`, NEW, `plan_spun_lines(*, plan, scoring, brief) -> FormalPlan`).
- **One function, three callers.** There is no third statement of the order:
  - `driver.compose` calls it right after `attach_register_plan` (`driver.py:331-333`), one line more. The module is
    grandfathered, so M008 does not bind.
  - The plan mirror calls it as a new stage, `lines` (below).
  - The reporter (S7) calls it too.
- **On a plan with no spun span it returns the plan UNCHANGED.** So I, R, X, CN, CS, C, V and N2's invention never
  meet it.
- **It writes no trace line.** The render writes every line from the object (S6, S7.5), so a plan read through the
  mirror carries its departures as data.
- **It refuses (L030) a spun span with no `root_pin` or no `spun_cell`.** This is #0381's guard, today the render's
  (`spun_gesture.py:141-151`). The render that held it is deleted, and `window_root_pin` returns None on a None rule
  without a word (`spun_request.py:127-128`), so the guard moves here. The comment at `planner/root_pin.py:66-68`
  names the new coupling: this refusal, plus `spun_line_families`' key set asserted equal to
  `SPUN_FIGURE_FAMILIES`. Its must-reject fixture is in `spun_lines_test.py`.
- **Completeness assert:**
  - for every spun span whose principal sounds (not `runner_alone`), exactly one principal window per (bar, w);
  - no principal window on a runner-alone span, and no `secondary` window at all;
  - every runner window's bounds equal the final grid's.
- **Both fills stamp one read-only door on every span.** The helper is `planner/spun_line_door.py` (NEW):
  `stamp_door`, the completeness domain `spun_windows`, and `assert_filled`, each stated once for both fills.

**The plan mirror** (A.0 R25).
- **The chain.** `tools/research/nvoice_plan_read.py`'s `STAGES` gains `lines` (`:53`), and `_chain` calls
  `plan_spun_lines` after `attach_register_plan` (`:155-157`). Fill 1 runs inside `formal_planner.plan`, so its
  refusals fall in stage `plan`.
- **The printer comes under the repo.** Today it is `serenda-wt\_prompts\nvoice_parts_tools\mirror_run.py`
  (`:19-28`), outside the repo, and it prints `stage_reached turns= textured=` and the refusal. It becomes
  `tools/research/nvoice_plan_mirror.py`, and each plan's line gains the `lines` stage's counts, read from the door:
  - `runner=` and `principal=`: the windows per class;
  - `shifted=`: runner windows on a non-zero shift, the rows A1's seat read can move;
  - `departures=` and `residuals=`.

  A non-spun plan prints zeros.
- **The declared mirror move** (S8.1):
  - every line gains those fields;
  - `stage_reached`, `turns` and `textured` are identical;
  - the parallel D.solo refusal, now at stage `plan`, is predicted on 0 plans;
  - a `lines` refusal is predicted on 0 plans.
- **The census rows the seat read moves, by name** (G2-06). These are the S0 census rows that read the DP walk seat
  and lane: `seat_clearance.yaml` item (i), `ladder.yaml` and `arch_bass_seats.yaml`, at every window whose
  planned shift is non-zero.
  - At (a'1): the praeludium plans of the population (seeds 1-8, `leaping_bass_2v`, `voice_led`), at their shifted
    bars.
  - At (b): every shifted LINE or CHORALE window.
  - The reporter's runner columns list them per plan before the census is re-read (S8.2).
- **The mirror's own contract** (`nvoice_plan_read.py:12-14`) asks for one confirming compose per genre whenever
  compose's plan prefix changes. M1 changes it, so one compose per population genre (prelude, praeludium,
  prelude_arch, invention) compares the compose's plan with the mirror's:
  - on the M1.1 tree, once the `lines` stage exists;
  - on the M1.2 tree, before the gate reads the mirror (S8.2).

**Build order.**
- **M1.1 is NOT a commit.** The planners, the door and the reporter are built and measured on `s/nvoice-parts`
  uncommitted. An unwired planner on master is the inert-thread pattern item 179 deletes. A dark REPORTER is lane
  practice; an unwired production path is not.
- **The M1.1 tree holds both implementations** (A.0 R26):
  - today's render path, untouched, through which layer (a) composes;
  - the planners, the door, the kernel and the per-onset family functions, in their M1.2 modules.

  (a0) compares the new per-onset G with the untouched render, window by window. Nothing on the old path is edited
  in M1.1. *(As built, wave A factored the families' window loops in place over their per-onset functions,
  byte-inert, rather than keeping the old loops beside them: S6 "As built".)*
- **M1.2** lands them wired in one commit, together with the render conversion and every deletion in S6.
- **M1.0** commits measurement data and docs only.

**The module map.**
- Counts are lawcheck's own: "now" is master `5234e80e6`, measured by `fold2/probes/plan_module_map.py`. Every module
  is NEW under `gitdate` unless marked, so the 80/30 caps bind.
- **M008 is measured on the commit tree** (A.0 R26): every new or edited module below, directly
  (`check_m008._statement_lines`).
  - The M1.1 tree holds both paths, so an edited module may exceed its budget there. New modules are measured as
    they are written.
  - On the commit tree, any module over 80 or any function over 30 is a stop (S11).
- **The map is complete.** It lists every module this design names as edited, new or deleted: the result of a grep
  of every section for the modules it edits (A.0 R26). "Budget" is a ceiling.
- **As built (the map below is the M1-S tree's, measured 2026-10-01).** "Before" is master `5234e80e6` as the design
  measured it (equal at `24de3ac8b`, M1-S's base); "Built" is the M1-S tree, measured directly with
  `check_m008._statement_lines` (`, marker`: an analysis tool under the `# lawcheck: M008` marker). M008 split the
  design's modules further: the kernel is TWELVE modules (the design named two) and fill 2 five (two). Fill 1 is
  three at M1-S (`spun_runner_plan`, `spun_runner_geometry`, `spun_runner_entry`); attempt 1's five held LINE,
  CHORALE and their solver, deleted for M1-S and kept in `refs/snapshots/m1-carry-attempt1` (`7ce224cc`) for M1c. The
  design's budgets were ceilings for its own cut; three new modules came in above theirs and every one under the cap:
  `domain_line_plan` (budget 50), `spun_line_families` (30) and `spun_peer_rank` (40).
  `realizer/spun_bar.py` is HEAD's, restored whole (attempt 1 deleted it): today's figure builder, its one caller
  now fill 1.

| Module | Before | Built (M1-S) | Change |
|---|---|---|---|
| `common/domain_line_plan.py` | -- | 57 | NEW: the six types and `RawNote`'s one home; their closed sets live in `constants_texture` (design budget 50); `RunnerPlan` without `carry` |
| `planner/spun_line_door.py` | -- | 25 | NEW: the door's stamp and completeness (one shift per bar included), shared by both fills |
| `planner/spun_runner_plan.py` | -- | 26 | NEW: fill 1, `plan_spun_runners`: the runner windows of every spun span in TODAY's figure (the rotation, or the voice-led entry), the door |
| `planner/spun_runner_geometry.py` | -- | 38 | NEW, a split the design did not name: a runner window's facts, its seat at the bar's shift, today's kept rungs (`rotation`, `first_anchor`) and its sounding notes from today's builder (`today_notes`) |
| `planner/spun_runner_entry.py` | -- | 16 | NEW at M1-S: the voice-led entry planned inside fill 1, `plan_entries` (the rows and candidates of HEAD's `device_schedule_entry`) |
| `planner/spun_lines.py` | -- | 47 | NEW: fill 2, `plan_spun_lines`, with #0381's guard |
| `planner/spun_line_families.py` | -- | 76 | NEW: family -> adapter, each handing the kernel its family's veto and protection keys; key set asserted equal to `SPUN_FIGURE_FAMILIES` (design budget 30: the four adapters grew with the protections) |
| `planner/spun_line_span.py` | -- | 68 | NEW, a split the design did not name: G over one span's windows, the seeds and the span start |
| `planner/spun_line_solve.py` | -- | 63 | NEW, a split the design did not name: the chain cut into segments, L per segment, the sounding assert |
| `planner/spun_line_spelling.py` | -- | 20 | NEW (A.0 R33b): what the speller can re-spell around each G onset |
| `planner/line_kernel.py` | -- | 52 | NEW, the kernel: the contract, G and the ordinal |
| `planner/line_kernel_types.py` | -- | 33 | NEW, the kernel: the protection set, `Mark`, `Place`, `Spelling` and `spelling_neutral` |
| `planner/line_kernel_solve.py` | -- | 61 | NEW, the kernel: L's exact Viterbi (S4.3) |
| `planner/line_kernel_segment.py` | -- | 78 | NEW, the kernel: the segment prepared once before the solve |
| `planner/line_kernel_windows.py` | -- | 23 | NEW, the kernel: the segment's windows, apex and quality tones |
| `planner/line_kernel_view.py` | -- | 76 | NEW, the kernel: the units the protections, CLASS and the assert read |
| `planner/line_kernel_edge.py` | -- | 62 | NEW, the kernel: L's transitions and node keys |
| `planner/line_kernel_predicates.py` | -- | 27 | NEW, the kernel: items 7 and 9-12, one home each |
| `planner/line_kernel_members.py` | -- | 19 | NEW, the kernel: the class members as `MemberRef` data |
| `planner/line_kernel_cures.py` | -- | 51 | NEW, the kernel: the provenance (cures and residuals) |
| `planner/line_kernel_probe.py` | -- | 73 | NEW, the kernel: one move judged as the solve judges it (a residual's `blocked_by`) |
| `planner/line_kernel_assert.py` | -- | 15 | NEW, the kernel: the final assert on the sounding line |
| `planner/echo_stamp.py` | -- | 23 | NEW: the echo stamp (S5; the A.3 table's `spun_echo_marks.py`), run where each model hands its owner schedule to `PlanSpans` |
| `planner/texture_preset_handoffs.py` | -- | 18 | NEW: the `handoffs` parser and its must-rejects, the realisability table (S5); attempt 1's `texture_preset_carry.py` less the carry keys |
| `realizer/spun_window.py` | -- | 33 | NEW: `SpanFrame`, the seats, the lane, one window's figure and its `SpunWindow` (design budget 36) |
| `realizer/spun_peer_rank.py` | -- | 45 | NEW, the split: the peer's candidates and order at one onset (design budget 40) |
| `realizer/spun_plan_trace.py` | -- | 24 | NEW: the S7.5 formatter |
| `common/domain_plan.py` | 80 | 80 | `figure_entries` -> `line_plan` |
| `common/domain_texture_preset.py` | 45 | 51 | `handoffs` (`HandoffPolicy`) in; `figure_entry` kept |
| `common/domain_figure_entry.py` | 7 | 7 | kept (attempt 1 deleted it): `FigureEntry`, the voice-led entry's value; `FIGURE_ENTRY_SHIFTS`, the leash's shifts, one home |
| `common/constants_texture.py` | 50 | 53 | the hand-off marks and the line plan's closed sets (`LINE_SOLVERS`, `LINE_PROTECTIONS`, `LINE_BLOCKS`); `FIGURE_ENTRIES` kept |
| `planner/texture_preset_load.py` | 46 | 46 | `handoffs` through `texture_preset_handoffs` |
| `planner/texture_plan.py` | 44 | 45 | `turn_line` prints the marks (S5) |
| `planner/figure_register_trajectory.py` | 65 | 69 | `stamp_figure_register` returns the seats; `admitted_shifts` in |
| `planner/figure_entry_plan.py` | 48 | 46 | kept (attempt 1 deleted it): the programme, its rows now built by fill 1; `admitted_shifts` out |
| `planner/register_principal_clearance.py` | 25 | 23 | `runner_roots` reads the door; `scoring` out |
| `planner/register_later_windows.py` | 24 | 22 | the later-window lane against the planned root (S3.4) |
| `planner/register_script_costs.py` | 79 | 79 | `runner_roots` without `scoring` |
| `planner/register_ledger_build.py` | 64 | 64 | `runner_roots` without `scoring` |
| `planner/root_pin.py` | 11 | 11 | the pin table's public accessor; the coupling comment |
| `register/support_seat.py` | 35 | 41 | `planned_runner_root`; the pair seats -> `planned_support_seat` / `planned_support_seat_at` (S3.4) |
| `composition_model/device_schedule_stamps.py` | 8 | 8 | fill 1 last; the seats from `stamp_figure_register` |
| `composition_model/prelude_arch.py` | 72 | 73 | fill 1 and the echo stamp after `plan_texture`; `thread_companions` out |
| `composition_model/device_schedule_model.py` | 68 | 68 | the echo stamp; `thread_companions` out |
| `realizer/spun_gesture.py` | 75 | 19 | emit only: `render_spun_span`, 5 params, returns `SpunEmit` (S6) |
| `realizer/spun_request.py` | 39 | 64 | out: `SecondVoiceRequest`, `SpunSpanRender`, `SecondVoice`; in: `SpunWindow`, `SpunOnset`, `WindowSeat`, `WindowChord`, `PeerWindow`, `SpunEmit`; kept: `window_root_pin`, `owes_root`. M1h (66): in `unstated_quality`, the second voices' quality want's one home (S8.6) |
| `realizer/spun_peer.py` | 76 | 21 | per-onset functions; ranking split out |
| `realizer/spun_dialogue.py` | 31 | 17 | `peer_window`; `_window_onsets` reads `SpunWindow.peer` |
| `realizer/spun_support.py` | 35 | 39 | per-onset (the held support's `want` restated empty). M1h (50): the held support's own state `SupportState` with `support_start` / `support_advance`, its want read from `spun_request.unstated_quality`; `HeldState` the leaping bass's and the suspension's (S8.6) |
| `realizer/spun_leapbass.py` | 34 | 25 | per-onset |
| `realizer/spun_parallel.py` | 57 | 76 | per-onset parts and the FIXED layer's window step `spin_bar_parallel` (S6 "As built") |
| `realizer/spun_suspension.py` | 59 | 59 | span renderer out; its window step stays |
| `realizer/spun_vertical.py` | 35 | 55 | the per-onset context; the veto as one per-candidate predicate, seeded |
| `realizer/span_render_loop.py` | 31 | 28 | the companion thread out; `SpanTally(voices, lines)` |
| `realizer/seam_carry.py` | 38 | 26 | `window_close`, `spun_prior` and `RawNote` out |
| `realizer/realize_spun_delegate.py` | 16 | 11 | one emit call and a label table |
| `realizer/realize_span.py` | 69 | 68 | `seed` out; returns `SpunEmit` |
| `realizer/realize_authored.py` | 18 | 18 | `NO_SEED` out |
| `realizer/spun_cell.py` | 78 | 77 | `RawNote` re-points; the opening constants and `figure_opening_offset` KEPT (today's opening rule) |
| `realizer/spun_bar.py` | 42 | 42 | HEAD's, restored whole: `bar_fig_notes` public (was `_bar_fig_notes`), `bar_raw_figure` gains an optional `window`; its one caller is fill 1 |
| `realizer/spun_rosalia.py` | 36 | 36 | `RawNote` re-points |
| `register/skeleton.py` | 45 | 41 | `key_midi_pos` out (the companion thread's mirror, item 179) |
| `realizer/realize_context.py` | 41 | 40 | `RawNote` re-points |
| `surface/surface_types.py` | 13 | 12 | `RawNote` re-points |
| `exordium/exordium_span_assembly.py` | 11 | 10 | `RawNote` re-points |
| `exordium/exordium_span_events.py` | 17 | 16 | `RawNote` re-points |
| `checker/piece_checker_applicator.py` | 19 | 19 | `verticals_for_pair` public |
| `checker/piece_checker_beat_octaves.py` | 71 | 71 | `grid_verticals_for_pair` public |
| `checker/piece_checker_parallels.py` | 26 | 26 | the rename |
| `planner/entry_planner_crossing.py` | 19 | 19 | the rename |
| `device_schedule/device_schedule_plan_tree_block.py` | 37 | 37 | the seed text out; the tally's lines |
| `driver.py` | 66, grandfathered | 68 | fill 2's one call |
| `tools/research/nvoice_plan_read.py` | 75 | 77 | stage `lines` |
| `tools/research/nvoice_plan_mirror.py` | -- | 25, marker | NEW: the mirror printer brought under the repo (M008 marker) |
| `tools/research/figure_memory_report.py` | -- | 57, marker | NEW: the reporter's CLI (M008 marker), with its eight column modules below (S7.6) |
| `tools/research/figure_memory_report_read.py` | -- | 59 | NEW: one compose read |
| `tools/research/figure_memory_report_plan.py` | -- | 34 | NEW: the plan rebuilt by the mirror and proved the compose's own |
| `tools/research/figure_memory_report_vertical.py` | -- | 35 | NEW: D013, the class, the named sites, the pedal seams |
| `tools/research/figure_memory_report_open.py` | -- | 26 | NEW: the openings and the barline perfects |
| `tools/research/figure_memory_report_surface.py` | -- | 12 | NEW: weak attacks, root rate, replays, the barline move |
| `tools/research/figure_memory_report_runner.py` | -- | 34 | NEW: the runner columns (no `free`: the carry's, M1c's) |
| `tools/research/figure_memory_report_marks.py` | -- | 22 | NEW: hand-over, echo, L's provenance |
| `tools/research/figure_memory_report_out.py` | -- | 48 | NEW: the pooled row, the table, the compare |
| `tools/research/nvoice_reporter_shell.py` | 44 | 29 | `spun_models`, `spun_population` and `provenance_record` deleted |
| `tools/research/nvoice_s1_1a_plan.py` | 80 | 79 | `planned_support_seat` / `_at` (S3.4) |
| `tools/research/nvoice_s1_3_plan.py` | 156, marker | 156, marker | `planned_runner_root` and `planned_support_seat` / `_at` (S3.4) |
| `tools/research/plan_census_arch.py` | 68 | 67 | `planned_support_seat` / `_at` (S3.4) |
| `tools/research/plan_census_seats.py` | 67 | 75 | the planned root read from the door (S8.1) |
| `tools/research/plan_census_ladder.py` | 75 | 76 | the register stage named, not `STAGES[-1]` (`lines` follows it) |
| `tools/research/nvoice_plan_blocks.py` | 80 | 80 | the owner comparison reads the turns without their echo marks (S5) |
| `tools/research/probe_bar_repeats.py` | 147, marker | 191, marker | the arch's flat trace read, and the runner's barline move (S7.2, S7.4 item 8) |
| `workflow/tools/lawcheck/check_a009.py` | 40 | 40 | `LAYER_MAP` gains `realizer` |
| `composition_model/device_schedule_entry.py` | 51 | DELETED | DELETED: its rows and candidates are fill 1's `planner/spun_runner_entry.py`; its stamp and `GaitVariant.figure_entries` go (item 172) |
| `realizer/companion_state.py` | 50 | DELETED | DELETED (item 179) |
| `tools/nvoice_s1_5a_{render,rows,reporter}.py`, `tools/nvoice_s1_5b_{reporter,seams}.py` | -- | DELETED | DELETED with their tests and staged data (item 179, S6) |
| `planner/spun_runner_line.py`, `spun_runner_chorale.py`, `spun_runner_solve.py` | -- | not built | attempt 1's LINE (70), CHORALE (64) and their Viterbi (41); deleted for M1-S, kept in `7ce224cc` for M1c |
| `planner/texture_preset_carry.py` | -- | not built | attempt 1's parser of `figure_carry`, `opening_members` and `handoffs` (39); M1-S keeps the hand-off half as `texture_preset_handoffs.py` |
| `common/m1_switch.py` | -- | 11 | M1.1 scaffolding, DELETED at M1.2 (never committed) |
| `planner/spun_runner_b0.py` | -- | DELETED | M1.1 scaffolding, (b0)'s assert against the entry programme, DELETED at M1.2 (never committed) |

The runner's own geometry is S3.2's and S3.3's to edit, measured here: `spun_cell` 78, `spun_weave` 77 (its largest
function, `weave_quality_tones`, 25), `spun_refit` 48, `spun_bar` 42, `spun_rosalia` 36. `spun_cell` must shed
`rotation_anchors`' rotation and its two opening constants (`:90-91`, which move to preset data, C1) before it gains
anything. `spun_weave` and `spun_refit` are not edited in M1 (CHORALE's tail branch is M1p's, A.0 R17).
*(As built at M1-S: the runner's geometry is TODAY's, so `spun_cell` keeps its rotation and its opening constants
(they move to preset data only with M1c), `spun_bar` is restored, and fill 1 reads the builders through
`planner/spun_runner_geometry.py` and `planner/spun_runner_entry.py`. `spun_weave` and `spun_refit` are edited only
to import `RawNote` from its one home (and `spun_weave`'s docstring); the other modules the tree edits for a docstring, a comment,
an import or a renamed call alone -- `spun_seat`, `spun_peer_change`, `register/seat_window`, `common/domain_harmony`,
`common/domain_plan_figuration`, `device_schedule_seat`, `theory/harmony_scale`, `checker/piece_checker` (the
re-export's rename), `tools/research/nvoice_cells`, `tools/research/plan_census_candidates`, `tools/research/plan_census_solo`,
`tools/research/probe_lower_chordtone` and `tools/research/probe_notes_moved` -- keep their statement counts and are not rowed above.)*

### 3.6 · M1p: the one-statement preludes -- CLOSED at its design stop (2026-10-06), CHORALE deleted

**Verdict: M1p is CLOSED, not built (his ruling 2026-10-06, "Stop M1p"). The wall: a LITERAL cell cannot open on
another chord member without changing its harmony, and the shape reading that keeps the harmony (CHORALE) has no
freedom on a one-statement window. CHORALE, unused anywhere, is DELETED (address or delete); S3.3 stays as the record
of what it was. The one-statement preludes keep M1's LINE on `[third]` -- the octave the leash admits.**

**What was designed** (one critique round: a build critic and a music/gate critic, 2026-10-06). His answer to the arch
question (i) kept the arch on `rotation`, so M1p's route was his "LINE + perfect fifth": on a ONE-STATEMENT prelude
(S3.1's regime: every spun cell at least the clock's grain; 19 of Q1's 21 preludes, F_14 and Bb_22 multi) an upper
runner's window offers `(third, fifth)` to LINE's own seam price -- the praeludium's ear-approved voice-led entry,
restricted to perfect fifths (R32 as built refuses every altered fifth on a preset without b0) and to the windows whose
second voice states the root first under a fifth (the held support at every window; the moving peer at a bar-start
window, with S4.2's change 5). CHORALE was set aside because, under its class rule, a one-statement window's voicing
is pinned by its opening: a fifth voicing on 4 of the 9 N2-and-006 cells, none on the Eb_23 / F_2 cell (C_9, Eb_7,
Eb_13, F_10) or the Eb_5 cell (Bb_20).

**Why it stopped (the critique, before any build).**
1. **The fifth opening changes the bar's harmony (music, FATAL).** The cell's intervals apply literally from the
   opening note (`spun_cell._cell_positions`), so a figure opened on the fifth outlines the chord a fifth higher: the
   upper part plays the dominant over the tonic bass. Bb_4's `(-1,1,-3,3,2)` on F over Bb is F-Eb-F-C-F-A, an F7;
   the 3/4 arpeggio cell `(4,-4,1,1,-2,4,...)` (F_2, F_10, Eb_13, Eb_23, Eb_7, C_9) puts the chord's seventh on beat
   2. The critic's nearest-seam estimate on the 21 BEFORE preludes: 49 bars would take the fifth; in 32 of them the
   upper part drops the chord's third (3 for the same bars opened on the third); on-beat non-chord notes 31 -> 48 of
   147 beats. It is the fault on record twice: `praeludium_figure_entry.md` S6 ("a fifth opening sounds the dominant
   triad over the tonic", Bob on D/23 -- his ear overruled it there, 2026-09-29) and #0415's refused C/18 ("the two
   hands are playing different chords"). A filter admitting only the fifth openings that keep their on-beat notes on
   chord tones and sound the third would leave about 17 bars over 19 pieces.
2. **On a state window the "fifth" candidate sounds the third (build, FATAL).** `rotation_anchors` keeps the three
   rungs nearest the seat -- the root, the third above, the fifth BELOW -- and opens on the kept rung nearest the
   wanted offset, so `member = 4` opens on +2 and is recorded as a fifth. The live fifth is the -3 rung (or +4 where
   the compass drops -3). The praeludium's own state-bar "fifths" carry the same label; its approved bars are untouched.
3. Majors folded into the record, never built: the pinned-seam D013 check at a span seam into a pinned bar
   (`spun_line_problem._close` passes no seam there); the note that replaces a vetoed root under a fifth is judged
   only by the pin tier (`spun_line_tiers` skips the chord and consonance costs at a pinned onset); new literal
   bar repeats from cells that end on their opening note (estimate 1 -> 8 of 143 joined pairs); a half-bar crash
   in `phrase_breath_assert_seat._opening` (it unions the bar's recorded openings, `:118-121`); change 5 leaking onto
   the praeludium (its windows record b0's fifths).

**His decision (2026-10-06):** stop, record the wall, delete CHORALE; neither the filtered fifth (about 2-3% of notes)
nor the unfiltered one (the praeludium's dominant-over-tonic colour, which Bob would refuse) is built.

**Do not re-propose** without a new basis: a fifth opening of the literal cell on the preludes, filtered or not; CHORALE
on one-statement windows; D1's "read as a shape" on these pieces. The basis that would reopen it is a figure whose
notes are re-derived from the bar's chord per member (S3.3's class, with a freedom a one-statement window lacks) --
the generative-model change `praeludium_figure_entry.md` S6 names, not a row.

**BEFORE, recorded** (master `43b76ce48`, `D:\q1\m1p_before`, the 21 Q1 preludes; `probe_bar_repeats`): 0 errors, 45
warnings; the lowest downbeat voice on the planned root 423/502 = 0.843; upper opening move median 5.00 st; barline
<= 2 st 81, >= 8 st 111 of 323; literal pairs 153 (#0415's definition 102); soprano-led bars dialogue 227, parallel 57,
suspension 27, gesture 20, co-run 20. Bach's figural openings (`data/mined/nvoice/figure_memory/opening.yaml`, 41
movements): root 32%, third 21%, fifth 23%; ours, soprano-led downbeats: third 77%, sixth 17%, fifth or octave 1%.

**Found on the way** (not M1p's): the figure-memory reporter refused every prelude with an A3b co-run as "composed
by another tree" (prelude seed 1: its door states 31 trace lines, the compose 27). The plan mirror was right; the
reporter's trace reader (`figure_memory_report_plan._DOOR_LINE`) kept only `plan` and `line` lines and missed the
`corun b.. w..` line A3b added (2026-10-02). FIXED here, with a test; the reporter now measures all 21 Q1 preludes
(pooled downbeat root 0.843 and replays 153, as `probe_bar_repeats`). SD's prelude C/1 on `violin_cello` still refuses at the register DP (bar 12, no admissible seat),
before fill 1: the refusal S7.2 item 2 records, inherited.
## 4 · The second voice's line (M1-S)

**Verdict.** The second voice is planned in two passes over the piece.
- **G** restates today's greedy choice at plan time. It has three declared changes in M1, one per reporter sub-layer
  (a'1)-(a'3) (S4.2; A.0 R20). M1p adds change 5, the pinned root at a fifth opening, specified in S4.2 and built
  only with M1p (A.0 R4, R18).
- **L** is an exact Viterbi. It departs from G only to cure metric-class members, and it never carries a fault
  instance that G lacks.

Pedal notes are out of view. The ranker state resets at every span start, as today. Nothing reads a realised note.

### 4.1 The plan

- **Where.** One planner function, `plan_spun_lines`, runs after `attach_register_plan` (`driver.py:331-333`).
  By then the lanes, the root pins and the runner plan (S3) exist. It has three callers, so nothing restates the
  order a third time (A-M17):
  - `driver.compose`;
  - the plan mirror's `_chain`, as a new stage (`tools/research/nvoice_plan_read.py:53, 141-157`);
  - the reporter (S7).
- **What it writes.** Per spun (bar, w), the principal part's planned notes (`RawNote`: onset, duration, natural
  MIDI, degree), into the plan object's principal fill (S3.5). The runner's planned notes are fixed input.
- **The chain.** The piece's spun second-voice onsets, in time order, whichever part holds the principal.
  - It breaks at a pedal span (S4.4): a spun span reads a pedal close as EMPTY (`spun_prior`,
    `seam_carry.py:111-116`).
  - It breaks at the close: a `CadenceSpec` never reaches the span loop (`span_render_loop.py:84-85`).
  - It breaks at a T span: the principal sounds nothing there (the loop asserts it,
    `span_render_loop.py:111-115`), so no second-voice note straddles the span. Its close is still spun and still
    carries the runner's tail (`span_close`, `seam_carry.py:74-90`); only the tacet part's silence breaks the pair.
  - It breaks at a gap between spans. **This is a declared difference from today:** today's loop hands each
    figuration span the previous one's close with no adjacency test (`span_render_loop.py:88-116`; only the seed
    tests adjacency, `companion_state.py:96`). Q1 has no such gap on its spun population (0 set-items,
    `critique2/probes/second_history_probe.py` (3)), so nothing moves.
  - Each unbroken run is a SEGMENT. L solves each segment whole.
- **The onsets are each family's own, and pitch-independent**, so G and L share them:
  - the peer: the strong-beat figure onsets plus the drawn slots (`spun_peer.py:85-106`); a split window also
    attacks its start (`spun_dialogue.py:108-127`); since M1w none over a phrase breath's approach finer than the
    approach rhythm (`realizer/spun_approach_grid.py`, design C3 S5.4);
  - the held support: `window_strikes` (`spun_request.py:96-102`);
  - the leaping bass: from 2026-10-02 a drawn Bach-bar rhythm (`spun_leapbass.drawn_onsets`, design C, S4.2
    "M1w") on every 2/4, 3/4 and 4/4 praeludium; a 6/8 praeludium (under the hull floor) kept BWV 850's
    every beat, half a beat long (`spun_leapbass.leap_onsets`). *(M1w's first drawn bass was built but not enabled
    2026-10-01: Bob refused it. The family was deleted with the praeludium, 2026-11-25.)*
  - the shadow: every other figure note (`spun_parallel.py:58-73, 149`).
  - The suspension's lean onset depends on its own pitch (`spun_suspension.py:103-108`), so the suspension is
    G-only (S4.2).
- **Candidates.** Each family's own set and hard filters: the band or the chord-tone octaves, the compass, its own
  side and the raised-pc exclusion (`spun_peer.py:119-139`; `spun_support.py:104-122`). The peer's off-side seat
  fallback (`spun_peer.py:139`) is a one-candidate set, so L takes it only as G's own note. The reporter counts it.
- **The layering contract** (C8; the 2026-06-23 "sequential layering", `planner_authority_rejected.md:86-93`):
  1. The layers are planned in order: the runner (S3), the principal (this section), then KB3's secondaries.
  2. Each layer reads every earlier layer as fixed input and writes only its own part.
  3. No layer re-plans an earlier one. A secondary with no admissible line against the planned principal is an
     L030 refusal naming its onset, never a re-request of the principal.
  4. So S4.7's conflict-directed re-request (`prelude_voices.md:1367-1370`) is REPLACED at KB3, not moved to plan
     time. What a secondary needs of the principal must be stated as a constraint before the principal is planned.
     That is KB3's design stop.
- **The kernel** (C8). The line plan is a kernel plus adapters, so M3 reuses it without importing any spun code.
  - **The kernel:** G as a greedy walk over an adapter's per-onset functions; the Viterbi, its domain and its
    per-layer ordinal; the relative instances (S4.3); the new predicates (S4.3); the final assert; the refusal. It
    takes no `FigurationSpec` and imports no `spun_*` module.
  - **The spun adapter:** per family, the onsets, the candidates, the candidates ordered for a given (prev,
    prev_dir, want), the state-free keys, the edge keys and the safety prefix. This is the per-onset factoring of
    S6.
  - **M3's imitative adapter** was NOT built: M3b refuted the per-note unit, and the episode seat's pricing was
    withdrawn (M3 closed 2026-10-06; the entry seat prices the class, `entry_planner_build.py`, and the subject
    library is M3c's; `nvoice_parts.md` S10.2's M3 row).
  - The module map is S3.5's.

### 4.2 G, the reference line

- **What G is.** Today's greedy choice, computed at plan time on the plan's figure: each family's ranker and D013
  veto, threaded exactly as today.
  - `prev_pos` threads onset to onset, and window to window inside a span.
    - It RESETS at every span start, because the companion seed is NONE in production (`spun_gesture.py:163,
      171-173`; `span_render_loop.py:103, 117`).
    - `thread_companions` is False in both models (`device_schedule_model.py:118`; `prelude_arch.py:298`).
  - The peer's `prev_dir` restarts every window (`spun_peer.py:345`). Its `want` is the window's quality tones
    less the figure's (`:353`).
  - The suspension's `want` shrinks per window (`spun_suspension.py:144, 179`). The leaping bass reads the full,
    never-shrunk set (`spun_leapbass.py:92`). The held support read none (`spun_gesture.py:321-326`) until M1h
    (S8.6, S9 item 7): since then it wants the window's quality tones less the figure's and shrinks them as it
    states them, the peer's rule, from their one home `spun_request.unstated_quality`.
  - The leaping bass's move class reads the previous strike. A span's first strike has none
    (`spun_leapbass.py:70`).
- **One chain in time.** G is computed for EVERY family first, span by span over the whole piece. Each span's
  seeds are G's own previous close. *(Since M1w a dialogue span is SOLVED before G walks it (the drawn leaping
  bass's solve too, from design C, 2026-10-02, until the praeludium's deletion, 2026-11-25), and chains of known successors are solved last-first: "M1w: G is a solve
  per span", below. G still walks every span in time order with its real seeds.)*
- **G is the whole line** for two families, and neither is ever recomputed from L (S4.3 "Fixed layers"):
  - the suspension, whose lean makes its rhythm pitch-dependent;
  - the shadow, a locked sixth with no veto (`spun_parallel.py:9-19`).
- **G's declared changes from today: three**, numbered as the reporter's sub-layers (a'1)-(a'3) that walk them one
  at a time, in pipeline order (S7.3; A.0 R20):
  1. **(a'1) A1 reads the planned SEAT root, shift included** (S3.4; A.0 R1; item 176).
     - A1 is a register-DP row (`principal_runner`), not a ranker. G reads its output: the walk seat every family
       ranks from, and the peer's lane (`spun_dialogue.py:85-100`).
     - On today's figure only the `voice_led` praeludia carry a shift, so only their shifted bars can move. The
       windows are listed from the plan mirror before the layer runs (S7.3).
  2. **(a'2) The seam context is the plan's own, in natural pitches: the span seam and the shadow's octave joint,
     one cause** (item 178; A.0 R21, R22).
     - Today a span start reads the previous span's RENDERED close, spelled (`span_render_loop.py:116`;
       `seam_carry.py:74-90`; spelling replaces the MIDI pitch, `emission/emit.py:41-54`). A window seam already
       reads natural pitches (`window_close`, `seam_carry.py:93-108`).
     - Two readers take it. The seeded families' D013 veto reads `prev_fig` and `prev_sup`: the held support, the
       suspension and the leaping bass (`spun_support.py:188-189, 202-204`; `spun_suspension.py:139, 175-177`;
       `spun_leapbass.py:81, 100-102`). The shadow's octave joint reads `prev_sup[-1].pitch`
       (`spun_parallel.py:194`) and nothing else of the close (`:183-189`). The peer reads neither
       (`spun_dialogue.py:94-103`).
     - **The shadow's joint reads the plan's previous note of the SAME PART** (A.0 R22), as today's voice-keyed carry
       does (`spun_gesture.py:283`; `seam_carry.py:19-23`). Without a carrier swap that is the principal's last
       note; after one, it is the part's own last runner note (fill 1).
     - **Exposed: 21 distinct span starts** (the probe counted 22 and 40 set-items, a non-existent "Bb_1 b22"
       included; below). Of the 250 set-items whose start reads a spelled close,
       these hold an off-scale pitch in the close tail, over every spun set of `D:\q1\k12c`
       (`critique2/probes/seam_probe_all_spans.py`, which also reads one-span device blocks and sharp keys; A.0 R21):
       - leaping bass (11): praeludia C_2 b8, b14, b19 (N2, P); F_5 b10, b16 (N2, T5); G_4 b17 (N2, T5); G_1 b15
         (P); G_8 b10, b24, b29 (L, T); SD D/1 b15;
       - suspension (3): preludes Bb_8 b18 (N2, P), F_2 b19 (N2, P), C_17 b17 (L);
       - held support (3): preludes F_14 b19 (L, S), Bb_21 b20 (K), F_19 b24 (S);
       - shadow (4): preludes Bb_8 b24 (N2, P), Eb_23 b25 (N2, P), Eb_5 b16 and b17 (N2, P). (Integration measured:
         "Bb_1 b22" does not exist -- Bb_1's shadow starts at b24 and its close is diatonic -- so the exposure is 21
         starts, not 22.)
     - **Predicted, per start.**
       - A seeded family may move only from one of its 17 starts. A move begins at the start and may run to that
         span's end, never into another span (A.0 R28).
       - Four shadow starts are unmoved by construction: their joint note is diatonic, and the shadow reads nothing
         else of the close.
       - At Eb_5 b17 (N2, P) the joint note itself is raised: E2 = 40 spelled, D#2 = 39 natural. Predicted
         unmoved: `_seam_shift` tries only octaves -2..+2 of the first shadow note, A4 (`spun_parallel.py:98-104`),
         and A2 = 45 is the nearest to 40 and to 39 alike.
       - The four shadow starts after a carrier swap (C_17 b16 in L; Eb_13 b16 in L; F_10 b16 in K, L and T; C_9
         b16 in P; `critique2/probes/second_history_probe.py` (2)) read a diatonic runner note: unmoved here. They
         are layer (b)'s exposure (S4.3 "Fixed layers").
  3. **(a'3) Every family's D013 veto is seeded at every spun window seam and every spun->spun span seam, the
     peer's included.**
     - `prev_fig` joins `fig_objs` and `prev_sup` becomes `seed_objs`, as the held families already do (change 2's
       cites). Today the peer passes neither (`spun_peer.py:347-348, 368-370`), so this change reaches the peer alone.
     - **Predicted ZERO moves, measured** (CON-21). The peer never sounds a raised pc (`spun_peer.py:135-136`), so
       its natural and spelled seam walks differ only at a raised runner note. Over every peer window seam (1,495)
       and every peer span start after an adjacent spun span (867) of every spun set of `D:\q1\k12c`, arches
       included, the natural walk (the last 4 notes per voice, then the new window, through
       `find_pair_parallels`) holds no parallel perfect across the seam. 137 of those seams have a raised note in
       reach (`fold2/probes/peer_seed_exposure.py`).
     - The spelled surface agrees: its only `parallel_perfect` are arch C_1002 and C_1008 bar 32 (pedal->pedal, in
       AA and K) and praeludium G_1 bar 28 (spun->close, P).
     - It makes L = G a feasible line by construction (S4.3).
     - *Since M1w* the seeded veto is also judged from the other side of a seam at a KNOWN successor: the
       predecessor's close is solved with D013 hard against the successor's first notes (S4.2 "M1w"), so the
       successor's seeded veto finds the solved close clean.
- **What G keeps: the hand-over approach.** On a hand-over bar the peer's final onset aims at today's target,
  `register_targets[entry_bar - 1]` (`spun_dialogue.py:76-84`; `spun_peer.py:365`), unchanged (A.0 R20; item 190).
  - A registered column (A-M13; S7.4) counts, per piece, the approaches whose target lies more than an octave from
    the plan's first runner note of the entry bar.
  - It reads the device-schedule preludes and 006 only. The arch stamps no hand-over bars (`prelude_arch.py:397-399`
    passes no `handover`, default empty, `peer_rhythm_source.py:139`). The praeludium's second voice is the leaping
    bass, whose strike order has no approach key (`spun_leapbass.py:68-71`).
- **G's refusal.** Where a family's veto finds no clean candidate (today's #0278 assert, `spun_vertical.py:164-169`),
  the plan refuses (L030), naming `second_voice v{p} bar {b} onset {t}`. Predicted: 0 in layers (a') and (b).

**M1w: G is a solve per span** (stage M1w, `output/nvoice_parts/m1w/design_c3.md` S2-S6 over `design_c.md` S2-S5).
For the moving peer G is no longer ranked onset by onset (LIVE). The same solve served the leaping bass under a
drawn Bach bar (the last item): built but not enabled 2026-10-01, live from design C (2026-10-02) on every 2/4,
3/4 and 4/4 praeludium until the praeludium's deletion (2026-11-25); a 6/8 praeludium kept BWV 850's greedy bass.
Since A3b.2 it also solves the swell's
CO-RUNNER (`planner.spun_line_corun`), and each solved family hands the solve a LINE PROFILE
(`planner.spun_line_profile`) in place of the one `bass` flag (the rock and see-saw ride its `rocks`; the peer's
alone since 2026-11-25).
- **The weighted sum (2026-10-07, out of the rut; supersedes the lexicographic tiers below).** The solve minimises
  ONE finite weighted sum in the unit "one checker warning" (`planner/spun_line_tiers.py` the terms, `spun_line_weights.py` the weights, their module tables the
  catalogue): a term that IS a checker warning or its one cause costs the unit (`d013`, `class`, `pinned`, `role`,
  `apex`); a term the checker does not report costs Bach's own rate of it against his rate of a parallel perfect,
  read on the 2-part inventions (`unit x min(1, r(parallel_perfect) / r(term))`, `data/mined/inventions/
  spun_cost_rates.yaml`, `tools/research/mine_spun_cost_rates.py`: 30 parallel line-charges over 7,972 moves); a plan fact
  read at every opportunity (`lane`, `floor`, `contour`, `want`, `step`) the unit's own per-move rate; `seat`, M1w's
  last tie-break, one point (a span's summed distance never outweighs a priced term). Measured weights, in warnings:
  pdiss 1 (Bach 17 struck parallel seconds / sevenths in 7,972 moves, under his parallels), tritone .29, repeat .22,
  hidden .15, sits .10, attack .09, rub .074, shape .065, seesaw .055, perf .019, clear .016, diss .015, persist
  .007, contrary .005. **ONE leap cost** (his answer 7): a move wider than its family's cap (`LineProfile.max_step`,
  a sixth; the bass an octave; a HAND-OVER join an eleventh) pays `unit x min(1, r(parallel_perfect) / S(s))`, S(s)
  Bach's share of moves of s diatonic steps or more -- a seventh .08, an octave .14, a ninth .81, a tenth and beyond
  a whole unit; it replaces `tier`'s cap, `compound` and `octave_carry` (an octave carried a second octave pays two
  octave leaps). **No term is a veto**: D013 -- in every move, at the seeded first onset, across a known seam and at
  the co-run's exit -- is the `d013` term, the top cost; the metric class at a carried breath note is `class` like
  any other (the solve's old `hard_class` skip is gone); the apex is the `apex` term (no filter); the only hard
  rules left are BR's breath ROLES (`spun_line_gates.breath_refused`), the family's candidates and the co-run's
  ORDER (his ruling 3). Since `persist` became cheap (Bach reverses on 54% of his moves), Bob's churn (C3 S17,
  prelude 14 b2 A2-C3-A2-C3, a see-saw then a pivot) is priced where it lives: the PEER carries the rock (`seesaw`)
  as the drawn bass does. A pinned onset LEFT pays the skeleton's chord terms for the note it takes. G's walk ranks
  a warning-kind fault last (`faulted`: its own seeded D013, a carried note's metric member) and never refuses on
  one; a walk bound to its solve is PRICED (`bind_solved`) and takes every solved note. Three corrections came from
  the confirming composes: `rub` and `clear`, first priced at the unit as if warnings, moved the pin off bar 1 of
  four preludes (F_2 b1 D3 under F major), so both were re-based on Bach's rates; `seat`, first a `move` price,
  bought circling (Bob on Bb_8), so it fell back to the tie-break; and the lexicographic `diss` had kept parallel
  sevenths out by accident, so Bob refused arch Bb_1021 b30's strand of struck sevenths (a BLOCKER) until `pdiss`
  priced it. Q1 sets N2+DA+S against the tree before: 673 of 9,124 notes moved (7.38%, every one in a solved span;
  invention C/1000 and duetto D/37 byte-identical), 0 errors, 0 parallel_perfect; `metric_parallels` 36 -> 35;
  `chord_not_stated` 25 -> 28 at unpinned mid-bar changes (Eb_5, Bb_8: the root of the new chord, which the solve
  has never priced off a pin; the old tie-breaks stated it by accident) and a leap-isolated A3/G3 second in arch
  Bb_1021 b13/b23 (`exposed_second` 0 -> 2, `exposed_second_over_sustain` 0 -> 2). Bob, blind: Eb_5, Bb_8 and
  arch Bb_1021 carry no BLOCKER (the arch's FLAWs -- one key, a mosaic at the same pitch -- are its plan's).
- **The solve.** Each span is solved ONCE, exactly, before G walks it
  (`planner/spun_line_skeleton.py`, assembled by `spun_line_problem.py`): one part against the fixed runner, the
  shape of L itself, never the joint DP. *(Until 2026-10-07 the terms were lexicographic tiers, `TIERS`, most
  significant first:)* `pinned`,
  `role`, `clear`, `rub`, `tritone`, `class`, `compound`, `sits`, `attack`, `hidden`, `repeat`, `floor`, `seesaw`,
  `contour`, `tier`, `persist`, `shape`, `diss`, `perf`, `want`, `lane`, `step`, `contrary`, `seat` (`lane` the
  peer's only; `floor`, `seesaw` and `contour` the bass's only; `attack` -- a dissonance against a runner note struck
  at the same onset, at EVERY common attack (A3b.3) -- the co-run's only; `tritone` the peer's into a change onset
  and the co-run's on every move; `compound` the peer's and the co-run's; `persist` read through each family's TURN
  rule, A3b.3: every reversal for the peer and the bass, a reversal by leap for the co-run's line, none for its
  outline). `persist` (a reversal) sits ABOVE the consonance
  preferences and `class` above `sits` because Bob refused the first build's line as churning: the consonance tiers
  chose among a window's few chord tones and turned them over (design_c3.md S17). `compound` (M1w.3: a LINE move
  beyond an octave, `spun_line_tiers.leap_cost`) sits under `class` and over `sits` and `repeat` because Bob named
  B_006's 20-semitone leap into its cadence, which `tier` alone priced as a sixth and below a repeated note. A
  HAND-OVER -- a carrier-swap close into the part's own next runner note, or a span's entry -- pays `compound` only
  beyond an eleventh: a hand moving to a new role is not a leap in a line, and Bob heard Bb_1010 b25's two tritones
  against the figure, bought to shorten such a join, as worse than the ninth (and prelude_Bb_8 b12's rocking struck
  ninth as worse than an eleventh), while two octaves at one (prelude_Bb_3 b10-11) were NOT FIT. Hard, until
  2026-10-07: D013 (the checker's `is_parallel_perfect_pair`; the span's first onset by the real seeded veto) and
  BR's breath veto (`spun_breath_veto`, a transition it refuses is no transition). Since then only BR's role rules
  are hard (the weighted sum, above); the pruning to the leading tiers went with the lexicographic order, and an
  onset with no path refuses (L030).
- **The skeleton and its fill.** The SKELETON is the pinned, change and strong onsets (`spun_line_facts.row_of`);
  every other onset is FILL, licensed by census C's R1-R4 (`sits`, `shape`, `repeat`): a fill note off its chord is
  stepped into and out of and forms no bare fourth with the figure; a weak-beat fill note is a chord tone; a lone
  subdivision note is a chord tone or a passing note. Only skeleton notes are laned (`lane`): the fill may leave the
  lane.
- **The pinned row** is today's pinned key read at the span-start reading (the seat as the previous note:
  `spun_line_peer.pinned_pick`), so a pinned note is the plan's root at the plan's octave; the solve leaves it only
  where D013 forbids it.
- **The class at every grid point.** `class` reads a metric-class member arriving from ANY earlier note holding a
  grid point one beat or one subdivision back, through the memo (`spun_line_memo.py`: a referenced note's position
  is stored only where it can start a member, so the compression is exact).
- **Chains, last-first** (`spun_line_chain.py`). A close reads its part's next planned note where it is KNOWN: a
  pinned successor's pinned pick, or -- at a carrier swap, or a same-part continuation into an unpinned first onset
  -- the successor's solved first note. Over each maximal chain of the second kind the LAST span is solved first;
  the chain's first span reads its own seeds, every later span is solved unseeded. At a known successor D013 is hard
  across the seam and the class is read at the seam's grid points; the close is charged on the melodic tiers and the
  fill rule, never forced. A successor whose first window carries a breath ends the chain (its landing reads this
  span's last note through its seed), and across a breath's release the melodic join is freed. *M1w.1, the hand-over
  join:* the close also prices a melodic tritone into the known next note, and a span's FIRST note is charged on
  `tritone` and `tier` against its part's last planned note before the span (`spun_line_ahead.lead_in`,
  `spun_line_moves.entry_charge`) -- a successor solved first at a carrier swap otherwise never reads the part's own
  last runner note (Q1: flagged hand-over joins 2 introduced / 47 removed against M1w). *M1w.2, the planned
  successor:* a dialogue span that runs into an adjacent PEDAL span or the closing CADENCE closes on that span's own
  first notes, per part (`spun_line_planned.planned_successors`: the pedal span realized alone, the cadence rendered,
  both pure functions of the plan before fill 2), read exactly as a known successor (D013 hard, the class at the
  seam's grid points, the melodic tiers). Before it such a close was open (Q1 against M1w.1: 35 files, 316 notes
  moved, R38 members introduced 0 / cured 6, hand-over joins introduced 0). A cadence seated above the span's
  figure clearance (B_006, bars 29-30: the cadence's bass at D4 over a span cleared below C♯4) still costs a leap;
  the leap cost (M1w.3's `compound` until 2026-10-07, above) keeps that leap within an octave.
- **The apex.** An UPPER second voice above its part's planned apex (`RegisterFrame.breaks_apex`,
  `spun_line_gates.above_apex`) pays the `apex` term, one unit (a cap, a filter, until 2026-10-07).
- **The breath.** The solve reads onsets, candidates and roles through BR's `BreathAdapter`; BR's in-filter role
  preference is the `role` term; the landing's octave is the solve's. Over a full COMMA's approach a second-voice
  note sounding a felt beat or more is a chord tone (`spun_line_gates.approach_chord_tones`, BR S7.2 at source; at
  every tier until 2026-10-07, now the comma's anatomy only: elsewhere `sits` and `diss` price it).
- **The peer's grid** (`realizer/spun_peer_grid.py`, Bob's W3 "the left hand limps"). From the drawn slots the peer
  keeps no onset finer than the window's figure value, no off-beat note tied over the next beat, and -- one level
  down -- an onset off the beat's subdivision only inside a figure-speed run and never tied over the next
  subdivision; the window start and a breath's approach (its own grid) are exempt. Pitch-independent, so G and L
  share the onsets.
- **The walk.** G then walks every span in time order with its real seeds, the SOLVED note first
  (`spun_line_peer.solved_order`, the co-run's `corun_order`; the bass's `spun_line_bass.bass_order` until
  2026-11-25); its seeded veto still walks past a solved note it
  refuses. At the gate the walk takes every solved note.
- **The leaping bass under a drawn bar -- LIVE from design C (2026-10-02) until 2026-11-25.** *(Deleted with the
  praeludium (d762c8905), with every module and table named here; the `seesaw` term lives on as the peer's,
  `planner/spun_line_rock.py`, `planner/spun_line_weights.py`.)* (`spun_line_bass.py`,
  `planner/leapbass_rhythm.py`, `planner/leapbass_population.py`). Per piece a HULL of `HULL_BLEND_K` (3) Bach
  keyboard-prelude bass models under a running figure (`data/mined/_corpus/leapbass_bar_rhythm.yaml`), bounded
  simplex weights, as a `LeapBassGrammar` (`common/domain_leapbass.py`); each drawn onset carries its model's
  contour, priced (`contour`); the planned low root its floor (`floor`); candidates in the second voice's band.
  **Bob refused both blind preview reads of the first build (D_7, G_4, 2026-10-01)**: a bar-by-bar patchwork of
  three models' rhythms (one model bar per bar), and model contours re-fitted into see-saws (D-A-D-A; a
  12-semiquaver B2-F3 tritone bounce). Under C3 S14's pre-registered separability rule M1w landed the peer only,
  `device_schedule_stamps` stamping no drawn bar and every praeludium keeping BWV 850's every-beat bass.
  **Design C** (`output/nvoice_parts/bass/design_c.md`, his ruling 2026-10-02: one Bach model per run is acceptable
  against the quote gate, its units drawn out of Bach's order) cures both:
  - **Per RUN, one model.** Per run of contiguous leaping-bass bars (`BassRun`, `LeapBassGrammar.runs`) ONE hull
    model, among those with at least as many units as the run has bars (else the hull's largest). Each bar one of
    the model's SLOWER units (design C.1: a unit striking under half the bar's 16ths; populations 2/4 54, 3/4 21,
    4/4 51 models; 6/8 9, under the floor of 16). A later bar restates the previous bar's RHYTHM at the model's OWN
    restatement rate (its consecutive slower units' share of equal onset slots), else takes a rhythm of the model's
    that differs; a restated rhythm takes a fresh Bach contour of that rhythm. The coins on a third stream,
    `SEED_AXIS_LEAPBASS_UNIT_SALT` (757).
  - **The `seesaw` tier** (`planner/spun_line_rock.py`, `rock_step`), between `floor` and `contour`, BASS only: a
    note ROCKS when it returns to the pitch class two back and the note before it returned too (a see-saw x-y-x-y)
    or the note two back did (a pivot x-y-x-z-x); octave alternation is free; exempt where the drawn model rocks
    there itself. The state is seeded from the bass's notes in the two bars before the span
    (`spun_line_ahead.rock_seed`).
  - The empty drawn unit (Bach's bass holding through the bar) gives `drawn_move` no first onset, never a crash.
  - `device_schedule_stamps` stamps it right after the peer grammar, on every 2/4, 3/4 and 4/4 praeludium. A 6/8
    praeludium (G_3, G_8) keeps BWV 850's every-beat bass (`spun_leapbass.leap_onsets` / `leap_ordered`): 6/8 is
    under the floor (his old Q1 stands).
  - **Gate:** Q1 moved exactly the four 2/4-3/4-4/4 praeludia's BASS tracks (C_2, F_5, G_4, D_1), runner untouched,
    G_3 byte-identical, 0 errors. Bob, blind, preferred the drawn bass to 850's strike on D_7, G_4 and D_1, each by a
    wide/clear margin: the drawn bass fit, 850's NOT FIT (a mechanical every-beat pulse, rocking). His residual notes:
    some x-y-x returns and bar-head pivots (D_7 b17 A2-A1-A2, D_1 b20-23), a one-off dotted "hiccup" rhythm, D_7
    still largely crotchets.

**Change 5, M1p's: the pinned root at a fifth opening** (#0415's owed condition). Specified here once; S3.6 cites
it. It is built with M1p, never in M1 (A.0 R4, R18). [NOT BUILT: M1p closed at its design stop, 2026-10-06, S3.6;
the specification stays as the record.]

- **The key.** At the pinned onset of a peer window whose PLANNED opening member is a fifth, the peer ranks
  `(clash, clear, root, cons, tier, approach, seat, step, contrary)`.
  - The pinned onset is `owes_root`: the first onset of a bar-start window (`spun_peer.py:260-283`).
  - `clash` means `cons` is the dissonance rank (2). That rank is stated once, in `spun_vertical`, when the key
    lands; today it is private to `spun_suspension.py:43`.
  - It is `dd6571e7f`'s key (#0415:789-800).
  - Every other pinned onset keeps today's `(cons, clear, root, tier, approach, seat, step, contrary)`
    (`spun_peer.py:283`).
- **Why it is owed.**
  - Without the key the peer states the root under a fifth opening 0/88 (`1714fc477`, #0415:730, 766).
  - With it: 70/71 on a PERFECT fifth, 0/17 on a diminished one (`dd6571e7f`, #0415:820-825).
  - With perfect fifths only: 70/71, and the 2026-08-05 guard (the lowest downbeat voice on the planned root,
    0.82-0.85, #0415:718) measured 0.836 (`ef404b4a4`, #0415:887, 893).
- **Why it is scoped to the fifth.** `dd6571e7f` replaced the pinned key everywhere, and the two keys also differ
  under a THIRD.
  - The case: every root misses the clearance, and the only clear candidate is a perfect consonance. Today's key
    takes the unclear root; the new key takes the clear perfect note.
- **Why it waits for M1p.** No inert production code reaches master (A.0 R4), and keyed on the plan's opening
  member the key has nothing to act on before M1p opens a peer window on a fifth. On M1's surfaces none does:
  - preludes and 006 open on the third;
  - the arch opens on the third or the root;
  - the shadow opens on the root;
  - the praeludium's fifths all sit over the leaping bass (321 of 321 WS2 praeludium bar rows are
    `spun_leapbass`).
  - M1's opening-member column (S7.4 item 8) is predicted to show no peer window opening on a fifth on any Q1 piece.
- **What Bob refused in `ef404b4a4`.** New barline fifths that the unseeded peer veto let through (#0415:922-929);
  change 3 closes that route, since the peer's veto is seeded across the barline. The replays he heard (:930-937)
  are not this key's.
- **The other families under a fifth opening.**
  - The held support is root-first already: `owe_root` is its outermost key (`spun_support.py:140`), 7/7
    (#0415:730).
  - The suspension states the root 11/14 under a fifth, as under a third (:728-730). Its lean owns onset 0
    (`spun_suspension.py:148-153`).
  - The shadow opens on the root, never on a fifth (#0329, `spun_parallel.py:208-219`).
- **The leaping bass: nothing changes.**
  - Its pin is the first key of the support order (`spun_support.py:140`). The move class and the floor rank above
    it (`spun_leapbass.py:68-71`, BWV 850's contract).
  - Measured on the 7 distinct WS2 praeludia (`fold/probes/leapbass_root_probe.py`), its first strike states the
    root under a third opening 110/127, under a perfect fifth 28/33 and under a diminished fifth 2/2.
  - So the fifth costs it no root, and 28/33 = .85 clears the 0.82 guard.
  - M1p does not reach the praeludium, which keeps LINE and its approved entry.
- **Built with the key:** its must-reject fixture. A pinned onset under a perfect-fifth opening where today's key
  takes an imperfect non-root must fail on today's key, and the new key must take the root. The same onset under a
  third opening must rank as today. Its layers, predictions and Bob set are fixed at M1p's design stop (S3.6).

### 4.3 L, the planned line (peer, held support, leaping bass)

> **DELETED 2026-10-07** (survey_2026-10-07_constraints S4, his answer 8): L made ONE departure in the whole Q1
> (prelude_F_14 b9, curing one metric_parallels WARNING), far under E011's 2%. `planner/line_kernel_{solve,cures,edge,members,probe,segment,
> windows,view,assert,part_units,predicates}.py`, `spun_line_solve.py`, `spun_line_spelling.py`, `Departure`,
> `Residual` and `MemberRef` are gone, with the adapters' protection keys, the trace's departure lines and the
> breath's held layers. G's line (S4.2) is the principal. This section is the design record of what L was.

**Verdict.** L is one exact Viterbi per segment over G's shared onsets.
- Its objective is lexicographic: class members, then departures from G, then the rankers' own order.
- It may carry a fault instance only where G carries that same instance.
- Suspension and shadow notes sit in its chain as fixed, one-candidate layers.

**Fixed layers.**
- A suspension or shadow span is a run of one-candidate layers holding G's notes, never recomputed from L. L's
  seeded D013 and its protections cover the seams into and out of it, so a close that L changes is checked against
  the fixed span after it.
- **Before a shadow span, without a carrier swap,** L keeps G's last note of the shadow's part, because the
  shadow's octave joins that note (`spun_parallel.py:93-104`, change 2). So a fixed shadow never joins a note that
  L moved.
- **After a carrier swap** the joint reads the part's own last runner note, fill 1 (A.0 R22), and L freezes no note.
  In layer (b) the runner's re-planned last note can move the shadow's octave there. That is (b)'s exposure, four
  starts on Q1: C_17 b16 (L), Eb_13 b16 (L), F_10 b16 (K, L, T) and C_9 b16 (P).

**The span start (ruling item 1).**
- At every span start G and L both reset the ranker state, as today:
  - `prev_pos` is None, so the peer ranks from its seat (`spun_peer.py:213`) and the held support from its base
    (`spun_support.py:123`);
  - `prev_dir` is 0;
  - `want` comes from the window;
  - the leaping bass's first strike has no move class (`spun_leapbass.py:70`); under a drawn bar (built, not
    enabled, S4.2 "M1w") its first onset would have no drawn contour (the model's move came from its own previous bar).
- **Since M1w** a solved span's pinned onset reads the span-start reading (the seat as the previous note), and
  inside a chain of known successors (S4.2 "M1w") every span after the chain's first is SOLVED unseeded; G still
  walks it with its real seeds. The successor's first note enters a predecessor's CLOSE (D013 hard, the class at the
  seam's grid points, the melodic tiers) -- never a ranking key of the successor.
- The previous span's notes enter no ranking key and no reset state. They enter L only through the hard D013, the
  relative protections and CLASS's count of straddling members, as planned notes; ruling item 1 bars played ones
  (`prelude_voices.md:1872`).
  - CLASS is the objective's first tier, so a straddling member can make L choose a departure at the new span's
    first onset (c7 wants exactly that).
  - Where G states a pinned root, item 5 fixes it, so no straddling member moves a first strike's root octave. That
    keeps the S1.5a `seat_choice` stop (`prelude_voices.md:2361`) closed.
- History is keyed by PART, as the seam carry is (`seam_carry.py:19-23`).
  - Verticals are the checker's part-indexed pairs, so a pair across a carrier swap compares each part with itself.
  - x-y-x-y and the circle are read per part.
  - At a principal change, the outgoing part's last notes are kept for these relational checks ONLY.

**Candidates, pruned (exact).** At each onset L's candidates are G's note plus every family candidate that is at
least as clean as G's note on every state-free protection below. A candidate worse than G's note on any of them
would carry an instance G lacks, so pruning removes no feasible line.

**Instances.** An instance is (kind, the part, onset and pitch of every note of both voices that forms it). It is
charged to its latest second-voice onset.
- **Relational kinds** (D013, near successions, direct octaves, x-y-x-y, the circle, the seventh). L may carry one
  only if it is one of G's, note for note. So every instance that involves a departure is L-only, and refused.
- **Onset-local comparisons** (the dissonance forms, the prefix keys, the lane, the apex, the owed root). These are
  judged at the same onset against G's note. The dissonance forms also compare the semitone class,
  `abs(interval) % 12`, the rank's own reduction (`spun_vertical.py:129`). So a major seventh never stands in for a
  minor second, and a worse dissonance never substitutes for an inherited one (preserve P3).

**Hard.**
- **D013.** The segment adds no `parallel_perfect` at any common offset, seeded across every window seam and every
  spun->spun span seam. G satisfies this by change 3, so L = G is always a path.
- The compass, the own side and the raised-pc exclusion are candidate filters.

**Protected, relative to G.** Every item is decline-only, so the worst outcome is G's note. State-free items prune
the candidates; edge items are tested on each transition.

1. **Consonance at the attack (c1), dissonance form, on every row, the weak row included** (attempt 1's gap).
   - L's attack is dissonant (`_consonance_rank` 2, `spun_vertical.py:126-132`) only where G's is dissonant, and
     only with the same semitone class (`abs(interval) % 12`, `:129`).
   - State-free.
2. **Consonance over the held note (c2).** The same test at every common offset while the note sounds, including
   figure attacks under it. State-free.
3. **Every key of each family's safety prefix, compared key by key.** L's key at the onset, under L's own state,
   is no worse than G's key under G's state on each key. A lexicographic comparison would let a better `tier` buy
   a worse `cons`, which is C2's mechanism 1.

   | Family, onset | Prefix | Where |
   |---|---|---|
   | peer, pinned | `cons, clear, root, tier` | `spun_peer.py:283` |
   | peer, pinned, fifth opening (change 5; M1p, not built in M1) | `clash, clear, root, cons, tier` | #0415:789-800 |
   | peer, change onset (window inside the bar) | `tritone, cons, clear, chord, tier` | `spun_peer_change.py:39-40` |
   | peer, strong | `tier, cons, clear, rub` | `spun_peer.py:292` |
   | peer, weak | `tier, melodic, clear, rub` | `spun_peer.py:293-294` |
   | held support | `root_owed, cons, clear` | `spun_support.py:140-143` |
   | leaping bass (850's: every praeludium until 2026-10-02, a 6/8 praeludium since design C) | `move, floor`, then the support's `root_owed, cons, clear` | `spun_leapbass.py:68-71` |
   | **M1w** solved peer, pinned | `cons, clear, root \| tier` (today's, untouched) | `spun_line_peer.solved_prefix` |
   | **M1w** solved peer, skeleton (strong, change) | `clear, rub, chord, cons \| tier, repeat, hidden`; the change row's edge led by `tritone` | `spun_line_peer.skeleton_prefix` |
   | **M1w** solved peer, fill | `clear, rub \| tier, repeat, hidden` | `spun_line_peer.skeleton_prefix` |
   | **M1w** drawn leaping bass, root owed (LIVE since design C, 2026-10-02; its solve adds the `seesaw` tier) | the held support's `root_owed, cons, clear`, edge: a leap beyond the octave | `spun_line_bass.bass_prefix` |
   | **M1w** drawn leaping bass, skeleton / fill (LIVE since design C, 2026-10-02; its solve adds the `seesaw` tier) | the solved peer's rows, no `tritone` | `spun_line_bass.bass_prefix` |

   - Since M1w (`design_c3.md` S8) every key of the solved rows protects a Bob- or law-named fault (state-free \|
     edge); `chord` is a skeleton note off its window chord, `hidden` a perfect entered by similar motion with the
     figure.
   - The change-onset row is reached through `spun_peer.py:287-290`.
   - `rub` is the peer's own ranker key, a semitone against a sounding figure note (`spun_peer.py:259`, S1.0 C30).
     It is today's code, not the runner's RUB cost that A.0 R13 drops.
   - These are the prefixes of `metric_parallels.md:334-339`: decision 5's "tiered under each ranker's safety
     prefix" (`:444`).
   - `tier`, `melodic`, `tritone` and `move` read the previous note, so they are edge tests. The rest are
     state-free.
4. **The lane** (S1.0 C14; ruling item 1, the plan decides the register). Where G's note lies inside the walk
   voice's planned lane (`spun_peer.py:258`; `spun_dialogue.py:85-100`), L's note does too. State-free.
5. **The owed root and its octave (#0381).** At a pinned onset where G states the root, L's note is G's.
   State-free.
6. **The quality tones (c8).** Every quality tone that G states in a window, L states in that window. The state
   carries the window's stated set.
7. **The apex (c10, Bob, F_1019 bar 9).** In every window where G sounds three notes or more:
   - L keeps G's highest note at the first onset where G sounds it;
   - L sounds nothing above it.

   State-free. A window of one or two strikes has no contour to fall away.
8. **Near successions within TWO beats** (c4, widened). No pair of common-offset verticals at most two beats apart
   satisfies `is_metric_parallel_pair` (`piece_checker_beat_octaves.py:76-85`) unless G has that pair. This covers:
   - the 1.5- and 2-beat perfects Bob refused (Bb_1 B5; `c2.md:315, 403`);
   - off-phase one-beat perfects;
   - off-grid adjacent contrary octaves.
9. **Direct octaves (c5).** L makes no pair of consecutive common-offset verticals that arrives on a beat-grid
   point on an octave class from a non-octave, with both voices moving the same way and the upper one by more than
   `PIECE_STEP_MAX_SEMITONES` (`constants_piece.py:56`), unless G has it.
10. **x-y-x-y (c6).** No four consecutive notes of the part with p0 = p2, p1 = p3 and p0 != p1, unless G has them.
11. **The circle (Bob, Bb_1021 bars 10 and 15).** No four consecutive notes of the part with p3 = p0, three
    distinct pitches and a span of at most a major third, unless G has them.
12. **The seventh (Bob, Bb_1 bar 7, "led upward").** A note on the window chord's seventh may be left other than by
    a step down or a repeat only where G has that instance.
13. **The licence (M1w; R3/W6), on a solved line.** A fill note off its window chord that is not stepped into and
    out of, or that forms a bare fourth with the figure note at its attack (`is_unlicensed`), only where G has that
    instance.
14. **The apex leap (M1w; R37's exception, c10), on a solved peer.** The note after G's window apex leaves it by a
    fourth or more (`leaps_from_apex`) only where G has that instance.

   Items 10-14 are one part's units (`planner/line_kernel_part_units.py`); 13 and 14 read the `Place`'s `fill` and
   `apex` facts (`spun_line_chain.mark_solved`) and are empty on an unsolved line.
   **R37 as built by M1w** (S12.6, A.0 R37): the solved fill leaps onto chord tones, and L's fill row protects
   `tier` and `repeat` (not the old weak row's `melodic`), so L may leap only where its prefix and item 13 allow, and
   never away from G's window apex where G does not (item 14).

- **Registered, not guarded (c9).** Bob named none of these as a trade's fault (`c2.md:428`): leaps beyond a
  fourth, a melodic tritone away from the change onset, wider barline leaps, re-strikes, imperfect to perfect on a
  weak onset, and direct fifths.
- **Bach's rate.** M1.0 states Bach's rate of item 8's family: a relative guard, never a veto (S2).

**The cure clause.** A member counts as cured only if L leaves no succession of item 8's kind for its voice pair,
within two beats, that G lacks. Item 8 implies this: a displaced perfect contains a departure, so it is L-only and
refused. The final assert checks it.

**Objective, lexicographic:**
1. **CLASS.** The count of `metric_parallels` class members in L's view (`find_pair_metric_parallels`,
   `piece_checker_beat_octaves.py:196-203`).
   - A member's arrival is charged to the latest second-voice onset whose note forms it.
   - A pair with a pedal-span or close note is out of view (S4.4).
2. **CHANGES.** The count of onsets where L differs from G.
3. **The rankers' own order, read in time.** At the first onset where two lines differ, the choice ranked better
   under that line's own state wins.
   - It is computed exactly with a per-layer ordinal: (the parent's ordinal, the choice's rank in the family's full
     ranked list).
   - The rankers are memoised per (prev, prev_dir, want).
   - **On a solved line (M1w)** the family's ranked list is the span's SOLVED note first, the rest by
     `(clear, rub, off-chord, tier, repeat, cons, step, seat)` under L's own previous note
     (`spun_line_peer.local_key`; the drawn bass, LIVE since design C, the same).

**The state (exact).** It holds exactly what the edge tests read:
- the last note's position (for `tier`, `melodic`, `tritone`, `move` and the seventh);
- the peer's `prev_dir` within the window;
- the window's stated quality set (for `want` and item 6);
- the pitches of the DEPARTURES among the history notes. The history notes are the second-voice notes sounding in
  the two beats before the onset, plus the part's last three notes. They serve items 8-11 and CLASS's grid points.

A history note equal to G's needs no storage, because G is fixed. Two paths with equal departures in the history
therefore have equal history, so the representation is exact.

**Since M1w** a solved line's ranker state is the previous position only (`spun_line_peer.LineState`; the drawn
bass's `HeldState`, LIVE since design C): its edge keys read nothing else. The class MEMO is G's solve's state, not L's -- (position, the
previous move's direction, the pending-NCT flag, the seam memo, the class memo; `spun_line_skeleton`, S4.2 "M1w") --
and L keeps its own departure history above unchanged.

**The predicates: one home each (CON-5; S7.2 says the same).**
- **The checker's own, for D013 and the class.** The common offsets and the grid points are pitch-independent. They
  are computed once per segment, with the runner's pitches fixed, by the checker's own walks, promoted to public
  names (a rename that moves nothing; built: `verticals_for_pair`, `grid_verticals_for_pair`):
  - `_verticals_for_pair` (`piece_checker_applicator.py:26-52`);
  - `_grid_verticals_for_pair` (`piece_checker_beat_octaves.py:88-101`).

  An edge substitutes the candidate pitches into those verticals and calls `is_parallel_perfect_pair`
  (`piece_checker_parallels.py:32-57`), `is_metric_parallel_pair` and `motion_name`
  (`piece_checker_beat_octaves.py:55-85`). Item 8 is `is_metric_parallel_pair` (L017, #0163).
- **c1 and c2** read `spun_vertical`'s consonance rank (`_consonance_rank`, `spun_vertical.py:126-132`).
- **Items 7 and 9-12 are NEW predicates** with one home, the line-plan kernel, written from the definitions above
  (`planner/line_kernel_predicates.py`). The reporter imports them from there. *(As built, no reporter column reads
  them: the c1-c6 counts were not built, S7.6 "As built".)*
- **The archive's functions are references only, never ported:** `broad_pairs`, `hidden_octaves`, `hidden_metric`,
  `walk_diss_bad` and `osc_set` (`_archive\beat-parallels\c2r\variant_seat.py:65-123`, `patch_c2r_v12.py:34-48`).
  The archive's screens (`c2r/screens/osc.py`, `wide_screen.py`) stay independent checks in the reporter. *(Not built:
  S7.6 "As built".)*

**The sounding surface (A.0 R33).** L judges what SOUNDS, as the checker does. Fill 2 spells each span's G surface
(runner and principal) with the pure `spell_lines`, exactly as the render's `spell_and_emit` would, and every fixed
note and every note where L keeps G is read at its G-spelled pitch. A departure must be SPELLING-NEUTRAL. With R(s)
the slot's `raised_natural_pcs` (`spell_line` pass 1) and G2(s) the pitch classes G's own first-pass spelling (passes
1-2 over every line of the span) raises in slot s, let X(s) = R(s) | G2(s). At onset t in slot s:
1. L's candidate's pitch class is not in X(s);
2. G's note's pitch class is not in X(s);
3. G's previous note in the SAME span is not in R of its own slot (pass 1's stepwise-descent exception reads the NEXT
   note); not applied across a span start or a carrier swap, where the previous note belongs to another spelling;
4. where G's first-pass spelling actually raises G's next note in the same span, neither G's note nor the candidate lies exactly
   two semitones below that note's natural form (pass 2 and the augmented-second reverts read neighbour pairs, and a
   span is spelled as one line across its windows, so the neighbour may sit in the next slot).

One candidate filter states all four (the caller supplies X(s) and the neighbour facts per onset). Then the departure
sounds its natural pitch, re-spells no neighbour, and can neither trigger nor lift a suppression (`spell_lines`
suppresses a raise wherever the natural form of that pitch class sounds in the slot window, in any voice). A candidate
that is not spelling-neutral is no departure (its residual block is `spelling`). Measured cause: at layer (c) L moved
two notes of 006 bar 29 to "cure" a natural fifth that sounds as an augmented fifth (A#4), a member the checker never
counted. Two shorter rules were tried and refuted on paper and by `spell_lines` on two-slot grids (R alone: pass 2
within the slot; R plus a slot-local sixth: pass 2 and the reverts across a slot boundary, holes H1-H4); each hole is
a must-reject fixture.

**The final assert.** Before it is stored, the finished segment is checked four ways:
- re-spelled with L's line, every non-departure note keeps its G-spelled pitch and every departure sounds natural
  (R33; a failure is L030, never a fallback);
- `find_pair_parallels` (`piece_checker_parallels.py:94-120`) finds no parallel beyond the seeds' own;
- `find_pair_metric_parallels` counts exactly the plan's CLASS total;
- every relational instance set, recomputed on the whole line, is contained in G's.

A disagreement refuses (L030), naming the walk and the onset. It is never corrected.

**The refusal.** A layer with no node refuses (L030), naming `second_voice v{p} bar {b} onset {t}`. Predicted: 0.
G is always a path (by change 3, and because every protection is relative to G). M1.2's prediction counts
refusals.

**The domain, and the runtime stop** (A.0 R23).
- **The history L must hold,** measured on all 55 spun composes of `D:\q1\k12c` under the state defined above
  (`critique2/probes/second_history_probe.py` (1)):
  - history notes per onset, pooled: median 4, p90 7, p99 10, max 13;
  - deepest: arches Bb_1010 and F_1020 (6/8; median 7, max 13) and Eb_1006 (median 7, max 12);
  - Bb_8 median 4 (max 10), Bb_1021 6 (max 10), 006 6 (max 11).
- **The bound.** States per onset are at most the product of the pruned candidate counts over the history notes
  (departures only are stored). At two candidates a note, the deepest onset holds 2^13 = 8,192.
- **Forward pass first.** M1.1's first act on L is its forward pass alone: it walks every state and edge the
  Viterbi walks, counts them per onset, and stores no choice.
  - It runs first on Bb_1010, F_1020 and Eb_1006 (the deepest histories), then Bb_8, Bb_1021 and 006; then on all
    55 composes.
  - **Registered before it runs** (`output/nvoice_parts/m1/prediction.md`): per piece, its maximum history and the
    bound above. **The stop:** a forward pass that takes longer than its piece's own baseline compose time. The
    baselines are all 55 composes timed once on the base tree (S7.1 item 4). The compose stop is twice the baseline
    (S11), so the baseline is the whole allowance for the new planning, and the Viterbi repeats the forward pass
    plus a backtrack.
- **If the full domain does not fit.** The restructure is a smaller EXACT domain, stated for the whole segment.
  - It is D_d: the lines with at most d departures among any onset's history notes, trying d = 2 first, then 1.
  - D_d narrows what L can cure. A named site whose cure needs more departures is reported as
    "residual: outside D_d".
  - Choosing D_d is a design stop, recorded in S10.6. It is never a local repair window (B3, below).

**What that means musically.**
- L is G, except where a class member can be cured without any new fault. It then cures with as few changed notes
  as possible.
- Each maximal run of departures is attributed to the G members it removes within two beats (the trace, S7).
- Where no clean cure exists, G's note stands. The member is reported with the protection that blocked it; it is
  not traded.

**This is decision 5's tiering, restated for the span:**
- "Priced, never vetoed": CLASS is a cost, never a filter.
- "Under each ranker's safety prefix": every prefix key is protected, key by key, at every onset of L under L's own
  state, cascade included (c3). Consonance in its dissonance form is protected on every row, the weak row included.
- Mechanism 2 is closed. The relocated perfects Bob heard contain a departure, and items 8-11 identify an instance
  by its notes, so a relocated perfect is L-only and refused.
- The seam is owned (c7). A segment is one solve, so the next span is in view, which is what V9's horizon lacked.

**What L is not (B3).**
- L is one plan-time exact solve over a stated domain. It reads no realised note, and nothing re-seats after it.
- It is not the refused "smarter repair layer (partner-aware octave shifts, lookahead reseats)"
  (`planner_authority_rejected.md:203-205`), which is post-render repair with unowned boundaries between local
  windows. D_d is a domain of the one solve, not a window.
- It is not the refused joint N-voice DP (`:86-93`) or the whole-surface solve (`:206-207`). It plans one part's
  line against a fixed runner: the 2026-06-23 layering.
- So it meets #0415's reopen condition in SUBSTANCE (a second voice planned against the runner at plan time, seeing
  the barline, vetoing the fifths the root makes) by layering, never by the refused joint solve (S1; CON-22).

### 4.4 Pedals

**Verdict.** Pedal notes are out of the line plan's view in both directions, exactly as today. Nothing in G or L
is bent toward or away from a pedal.

- **Why out of view.** Pedal notes are not plan data.
  - The VM renders them bar by bar (`realize_span.py:217-226`).
  - The walk holder threads its seat from its own last rendered note (`low_seat`, `realize_span.py:216, 224-225`).
  - Seeing them at plan time would mean rendering the pedal at plan time, which M1 does not do.
- **pedal->spun.** A spun span after a pedal starts EMPTY in both G and L (S1.1b, `seam_carry.py:111-116`;
  `prelude_voices.md:1392`). The chain breaks there (S4.1).
- **spun->pedal.** The verticals from a spun close into a pedal are not L's: they are not vetoed, not priced and
  not protected.
  - Ruling item 2: at a planned pedal's parallels NOTHING gives way (`prelude_voices.md:1873`).
  - The pedal span's seam LOG, pedal->pedal only, stays (`seam_carry.py:131-137`, via `realize_span.py:232-237`).
  - The checker's `parallel_perfect` and `metric_parallels` report the pedal seams as today (arch C_1002 and C_1008
    bar 32 on WS2).
- **"The approach"** (item 180).
  - The word is the old M1 row's, not the ruling's: "never moves a planned pedal, its holder or its approach"
    (`nvoice_parts.md:1791` at master). The ruling says only that NOTHING gives way (`prelude_voices.md:1873`). The
    design commit's M1 row drops the word: "pedal notes out of view, nothing given way at a planned pedal".
  - The spun windows into a pedal are planned by the same rules as any other window. They cannot be bent to avoid
    a pedal-seam fault, because the pedal's notes are not in view.
  - The stricter reading, which keeps the spun close into a pedal byte-identical, is refused. It would freeze notes
    that the carry and L move for their own reasons.
- **Counted, never cured.**
  - The class members whose pair touches a pedal note stay: 16 of the 31 unreachable on C2's population are
    pedal/VM or gather (`c2.md:253-254, 430`).
  - The reporter keeps a pedal-seam column. The S1.5b census reads 35 spun->pedal, 26 pedal->pedal and
    2 pedal->spun seams (`prelude_voices.md:2373`).
- **Kept, outside M1.** The pedal walk's `low_seat` is a realised read inside a pedal span, frozen by ruling item 2.
  S0 item 1 is scoped to the SPUN render (CROSS-SECTION, S0).
- The `off_pedal` stop (`prelude_voices.md:2373`) is not M1's.

### 4.5 · The plan object, second layer, and the layering contract

- **Fill 2 writes the principal's windows into the same door** (S3.5), with `LinePlan` provenance.
- **The layering contract, at every N.** It is stated now because KB3, M3 and A3b build on it:
  1. The layers are planned in order: the runner (fill 1), the principal (fill 2), then the secondaries (KB3's
     fill 3).
  2. Each layer reads every earlier layer as FIXED input, and no layer changes an earlier one. "The plan IS the
     line" (S1); the 2026-06-23 ruling is "solver = sequential layering" (`planner_authority_rejected.md` S4).
  3. A layer that finds no admissible line refuses (L030), naming its part, bar and onset. It never re-requests an
     earlier layer.
- **`prelude_voices.md` S4.7's conflict-directed re-request is SUPERSEDED for planned principals**
  (`prelude_voices.md:1367-1370`). It re-called the principal family with an Exclusion after the secondaries
  exhausted, which re-plans a lower layer after a higher one. That is a joint N-voice solve by iteration, the refused
  route.
  - If KB3 measures secondary refusals, the cure is a property the principal layer plans for ITSELF before the
    secondaries exist. It is designed at KB3's stop, never as a re-plan.
  - This is recorded in `prelude_voices.md` S4.7 in the M1 DESIGN commit (S6's list). S4.7 states a design, not
    behaviour (KB3 is not built), so it and FM would disagree from the commit that makes FM the design of record.
- **KB3.**
  - Secondaries are `klass = secondary` windows, added after fill 2 in the same door.
  - M1's fills assert that none exists.
  - `render_spans` keeps its `sounding_secondaries` refusal until S3a renders them (`span_render_loop.py:99-102`).
- **M3.**
  - M3's imitative spans carry no `FigurationSpec`, so M3 reuses the KERNEL (`planner/line_kernel.py`,
    `line_kernel_solve.py`) and the provenance types (`LinePlan`, `Departure`, `Residual`, `MemberRef`) -- IF its
    unit is per-note, which M3b decides at its own design stop on the census (M3 design S5.2). The episode's
    SUPPORT is G's co-chosen line held fixed, not an earlier planned layer; the episodes themselves are realised at
    plan time since M3a (`planner.episode_cascades`), a later layer reading the stamps and the earlier episodes as
    fixed. R33's surface maps onto an episode as M3 design S5.1 states once: span = one episode; the neighbours
    are the voice's own, across carrier swaps inside the episode, never across its start.
    [2026-10-06: M3 CLOSED without this reuse. M3b refuted the per-note unit and the episode seat's pricing was
    withdrawn (`nvoice_parts.md` S10.2's M3 row); M3a's plan-time episodes stand.]
  - M3 brings its own adapter, and its own carrier on its own spec (M3's design).
  - The kernel imports no spun module: no `realizer.spun_*`, no `composition_model`, no `FigurationSpec`. A test
    rejects a fixture that does.
  - Its D013 is the checker's own predicate (S4.3). A family's own veto reaches the kernel only through its adapter
    (S6), so M3's adapter hands in its own.
- **A3b.**
  - The derived-cell co-runner is a PRINCIPAL family (its `PRINCIPAL_BY_FAMILY` row), planned in fill 2 through its
    own adapter in `spun_line_families.py`.
  - Its onsets are its derived cell's tiling, which is pitch-independent, so it is a per-onset family (S6).
  - If it plans only G, it declares so, as the suspension does.
- **The phrase breaths (stage BR.1, the BR design's S5).** Fill 2 lands with fill 1's breath, at source:
  - `span_line` hands each window the `BreathTouch` of the door's RUNNER window at the same (bar, w)
    (`SpunWindow.breath`), and `spun_lines._window` copies it onto the principal's `PlannedWindow`, whose invariant
    then holds the joint landing (S3.5).
  - ONE role table (`realizer/spun_breath.py`, over `spun_breath_segments.py`) says which onsets the principal sounds
    from P and what each does -- hold, carry, landing -- per tier, per side and per CALLING family (the window's own
    span's, never the landing span's): a comma's lower principal holds the dominant root and lands on the tonic root;
    its upper one carries the approach rhythm into the leading tone (2 -> 7 -> 1) and lands by step, at a thinning
    comma resolving at the arrival and settling a felt beat later; at a plain breath a held family lands on its own
    last strike at or before the landing, a moving upper family steps into its landing (carrying the approach rhythm
    where its step note would be a felt beat on a felt beat), and a lower family or the shadow keeps its onsets.
  - The adapter families read it through `planner/phrase_breath_line.py`'s `BreathAdapter` (`spun_lines._lines`
    wraps every adapter): its onsets, its onset contexts re-timed by the role, its candidates and order kept to the
    role by the same filter (`realizer/spun_breath_filter.py`; an empty filter refuses, L030; at a comma's last
    carried onset `admitting` lifts the window chord's exclusion of the leading tone's raised natural, so the family's
    own candidates and ranker admit and rank it -- never appended after its order; the thinning comma's settle keeps
    W's third alone), and G's veto (`realizer/spun_breath_veto.py`: a landing never the
    pitch just played and, moving into it as the upper part, a step from it; the leading tone within
    `LEADING_TONE_APPROACH` of its previous note; the arrival's resolution by step; a carried on-beat note never a
    metric-class pair with the runner, the checker's own `is_metric_parallel_pair`).
  - **Since M1w** the span solve (S4.2 "M1w") sits INSIDE the wrapper: it reads the wrapped family's onsets,
    contexts and filtered candidates, BR's veto is a hard transition of the solve, BR's in-filter preference is its
    `role` tier, and the moving peer strikes nothing over `[P, t)` finer than the approach rhythm
    (`realizer/spun_approach_grid.py`; design C3 S5; the drawn leaping bass read it too, from design C until the
    praeludium's deletion, 2026-11-25).
  - After G walks a window its breath's fixed points are HELD for L (`BreathAdapter.held` over
    `phrase_breath_held.held_layers`): every landing and hold, the leading tone and the note before it, the
    resolution, the step into a landing, and a lower part's onset before its plain landing.
  - The fixed families read the breath inside their own window steps: the suspension never leans at a breath onset
    and its ranked positions there are kept to the role, never the pitch just played and, as the upper part, a step
    from it into its own last strike (`realizer/spun_suspension_breath.py`; the held families' landing segment
    `step_in`, BR.1b); the shadow takes a hold's or landing's member at its own seat in the seat's own octave only,
    never its locked sixth (L025: no octave dodge), and refuses to carry, to seat out of compass, or to land
    re-striking the pitch it just played (`realizer/spun_parallel_breath.py`; its seat geometry moved to
    `realizer/spun_parallel_seat.py`).
  - A comma's lower principal's hold continues its own same-pitch note into P as one note
    (`phrase_breath_held.continue_hold`, in `spun_lines._window`).
  - After fill 2 the finished door's gesture is NOT re-asserted: the post-hoc audit (`phrase_breath_assert.py`,
    `phrase_breath_assert_seat.py`, `phrase_breath_parts.py`, the BR design's S7.2, ~20 asserts restating the
    source filters) was DELETED 2026-10-07 (survey_2026-10-07_constraints S4, his answer 8). The gesture is built
    at source by the filters above; whether a planned breath is heard is the breath report's MISSED line
    (`checker/breath_report.py`).

## 5 · Echo

**Verdict.** `echo` enters the spun palettes as a REPORTED mark, computed from the plan by CELL IDENTITY (A.0 R27).
Figure memory does not produce it, and M1 forces none.
- One cell is spun per piece: the arch draws one (`prelude_arch.py:352-373`), and each prelude has one head plus its
  `~inv`, `~retro` and `~run` variants.
- So a hand-off restates the outgoing cell whenever the cell is unchanged, whatever the anchor, voicing or role.
- Today's census reads echo at 50 of 90 N2 hand-offs by its semitone ruler: arches 27/30, preludes 22/58, praeludia
  1/2 (`output/nvoice_parts/k2_report_N2.yaml`).

**The mark.** An owner turn is marked `echo` iff its first FULL statement is the same DRAWN cell as the outgoing turn's
last FULL statement:
- the same diatonic interval run as drawn (the span's `spun_cell`, before voicing, the snap and the weave);
- the same durations, the relief scale included;
- whatever the runner's role (upper, foundation, shadow) and whatever its anchor (LINE) or voicing (CHORALE).

A FULL statement states every note of the cell inside its turn: not a B3 refit tail, not cut by the turn's end. A
phrase breath cuts the figure at its approach P (stage BR.1): a statement is FULL iff it starts on the tiling before
P and ends by `min(barline, P)` -- exactly the statements the breath window's `RunnerPlan` records -- so a turn whose
outgoing last full statement a breath cuts reads its last full one before it. The turn is unmarked when either side
has no full statement (a pedal phase: its figure is the VM's, not a planned
statement), or when the cells or durations differ (a companion figure, an inversion, a relief bar).

**Where it is stamped.** One stamp, `planner/echo_stamp.py` (NEW), `stamp_echo(*, owners, figurations) ->
OwnerSchedule`. It reads each turn's planned statements from the door and rebuilds the schedule with
`replace(turn, mark=...)`, which `common/domain_owner_schedule.py:41-58` accepts (a mark is one of `HANDOFF_MARKS`, and
only a turn that hands over carries one).
- **Device schedule:** in `device_schedule_model.build_spans`, on the final spans, where `PlanSpans` takes
  `owner_schedule` (`device_schedule_model.py:376-377`): after `stamp_spans`, whose last pass is fill 1, and after
  `apply_gather`. The echo stamp never enters `stamp_spans` (which returns `(spans, breath_plan)` since stage BR.0,
  `nvoice_parts.md` item 216), so its order test still ends with fill 1.
- **Arch:** at the end of `build_spans`, after fill 1. `_trace_turns` (`prelude_arch.py:285-288`, called at `:400`)
  moves after the stamp, so the turn lines print the marks.

**The census's semitone echo** (`tools/research/nvoice_parts_lead.handoff_marks`, 4 exact intervals) is reported beside the
plan's mark, on Bach (M1.0 F7) and on ours (the M1.1 reporter). It is never required.

**N=2 marks are `report`** (`nvoice_parts.md` S4.3). M1 forces no echo: where the incoming span carries a different
cell, the mark is absent and nothing bends to make it.

**The palette as data.**
- **The key.** Each spun preset (`arch_2v`, `runner_companions_2v`, `leaping_bass_2v`) gains the REQUIRED top key
  `handoffs`, with no default (L031); `texture_preset_load._TOP_KEYS` (`:24`) gains it. Its names are the lane's
  (`handoffs.marks` and the mark palette, `nvoice_parts.md:695, 829`), and its policy block is `turns.every_part`'s
  grammar (`nvoice_parts.md:802-806`):

  ```yaml
  handoffs:
    palette: [echo]         # the marks this preset's plan may stamp
    marks:                  # the policy: hard | report
      mode: report
      formations: [...]     # the formations the report covers: the preset's own, as turns.every_part names them
      provenance: "..."
  ```
- **The realisability table** in the loader (or its split, S11):
  - `echo` is REPORTABLE ONLY, never guaranteed: it is admitted in a `report` policy, and a `hard` policy naming it
    is refused until a producer forces it. The lane's marks are those "the plan can GUARANTEE" (`nvoice_parts.md`
    S4.3), so a later hard spun palette cannot accept a mark no producer guarantees;
  - `entry` is refused on a spun preset until T1's `PresenceRest`;
  - `yield` is refused until a texture plan guarantees it *(as built at KB3.3: the texture plan guarantees it,
    `planner.texture_yield`, so `yield` is admitted under `hard` and only there; the policy is per mark,
    `marks.modes`)*.
- **Must-reject fixtures:**
  - a preset without `handoffs`, or a `handoffs` key missing or extra;
  - a `marks.mode` other than `report` at N=2, and `echo` under `hard` *(as built at KB3.3: a mode PER MARK,
    `marks.modes`, every one `report` at N=2; `yield` only under `hard`; a policy with a hard mark covers the new
    formations, an all-report one the pre-core formations)*;
  - a `report` without provenance, or bound to a formation outside the preset's own *(as built: outside the
    formations the pre-core genres hold today, `texture_preset_handoffs._REPORT_FORMATIONS`, since a new formation's
    marks are `hard`; the preset's own formations are not cross-checked)*;
  - `entry` or `yield` in a spun palette;
  - an unknown mark.
- **Where it is written down** (M1.2, with the behaviour; S6's list): `definitions.md` gains the `handoffs` section,
  `grammar.md`'s `texture_preset` rule its production, and `data/grammars/device_schedule/_readme.md:199-206` names
  `figure_carry`, `opening_members` and `handoffs` in place of `figure_entry`. *(As built at M1-S: it names
  `figure_entry` and `handoffs`; the carry keys are M1c's, S6 "As built". Today it names `figure_carry` and
  `handoffs`, and records `figure_entry`'s deletion with the praeludium, 2026-11-25.)*

**The trace.** Every turn line prints its marks after the cause, for example
`turn b8-10  runner v1 (phase) mark echo | v0 peer principal`. `texture_plan.turn_line` (`planner/texture_plan.py:107`)
is the one writer, in tree and flat modes alike. The census tool's turn regex (`tools/research/nvoice_parts_ours.py:43`) reads
up to the cause's parenthesis, so it still matches.

**Predicted at M1.1,** per piece, registered before the stamp runs and computed without it (from the plan's turns,
phases, device blocks and relief bars):
- **The arches:** every hand-off between two spun turns is marked (one cell, and the arch stamps no relief,
  `device_schedule_stamps.py:30-32`); a hand-off into or out of the gather and pedal phases is not. On N2's four arches
  that is 29 of 30: all but F_1007's b29 turn, which enters the gather (the k12c turn and phase lines).
- **The preludes and praeludia:** the share of hand-offs whose two sides lie in one device block's cell, with no relief
  bar on either side.
- A mismatch between the stamp and this count is a stop. Bach's N=2 rate (M1.0 F7) is context.
## 6 · The render after M1

**`render_spun_span` emits the plan; nothing in the SPUN render reads a realised note.**
- **The render.** `render_spun_span(*, spec, scoring, harmonic_grid, label, tracer) -> SpunEmit` has 5 parameters
  where it had 11 (M001(b)).
  - `SpunEmit(notes, lines)` is frozen and lives in `spun_request.py`, replacing `SpunSpanRender` (`:79`): the
    spelled notes and the S7.5 trace lines.
  - It refuses a span whose carrier has no door, or whose sounding seat lacks a window (L031: there is no plan-less
    spun path).
  - For each sounding seat of the span's texture, it collects that part's windows for the span's bars from the door.
  - It spells them jointly (`spell_and_emit`, unchanged) and range-guards them.
  - It traces the span's `L2s` line as today (`spun_gesture.py:179-184`), then builds S7.5's lines from the windows'
    provenance and the spelled notes (`realizer/spun_plan_trace.py`, NEW).
- **The one trace route** (A.0 R24), verified at master. The loop reaches the render only through `realize_span` and
  the delegate (`span_render_loop.py:107-110` -> `realize_span.py:196-200` -> `realize_spun_delegate.py:119-124,
  146-156`), so each of them returns the emit:
  1. `render_spun_span` returns `SpunEmit`.
  2. `realize_spun_delegate.spun_span_notes(*, spec, scoring, harmonic_grid, tracer) -> SpunEmit`.
     - Its runner-alone branch and family dispatch (`:119-124`, `:138-156`) collapse to one call.
     - A family -> label table keeps the `L2s` labels, with its key set asserted equal to `SPUN_FIGURE_FAMILIES`.
       A D.solo span keeps `SpunRunnerAlone` (`:64`).
     - It stamps the key on the notes as today (`:132-135`) and passes the lines through.
  3. `realize_span(...) -> SpunEmit` (`:176-243`).
     - The spun branch returns the delegate's emit.
     - The pedal branch returns its notes with `lines=()`.
     - `seed` goes. The spun branch reads no carry (`spun_prior` is deleted); the pedal branch keeps the carry for
       its seam LOG (`:232-237`).
  4. `span_render_loop.render_spans` (`:107-121`) takes each span's lines two ways:
     - it traces each with `tracer.trace_decision`, which is flat mode's route: the arch's lines follow the span's
       `L2s` line, which the render traced before returning;
     - it keeps them on `SpanTally(voices, lines)` (`:52-58`; `seed` and `companion_label` go). Tree mode REPLACES
       the flat dump (`tracer_pipeline.py:83-89`), so the tally is its only route:
       `device_schedule_tree.emit_plan_tree` hands the tallies to `device_schedule_plan_tree_block._realise_leaf`
       (`:85-96`), which prints the lines as the realise leaf's children.
- **The pedal walk is kept.** Its within-span low seat (`realize_span.py:216-225`) is outside M1 and kept by ruling
  item 2. Pedal notes stay out of the line plan's view in both directions (S4.4).

**The families, factored into per-onset functions (A-M16).**
- **The contract** is ONE per-onset context object, `SpunOnset`, over one per-window object, `SpunWindow`, built once
  per window by fill 2. Both live in `realizer/spun_request.py` and replace `SecondVoiceRequest` (18 fields, `:45`).
  Every field is required, and every field is pitch-independent of the second voice.
- **`SpunWindow`** (14 fields). Verified field by field against what these read today: `spin_bar_peer`
  (`spun_peer.py:299-376`), its binder `_make_moving_peer` (`spun_dialogue.py:36-105`), `spin_bar_support`
  (`spun_support.py:158-164`), `_leaping_bass` (`spun_leapbass.py:76-107`) and `_parallel_shadow`
  (`spun_parallel.py:175-194`).
  - `part` and `runner`: the second voice's part and the runner's.
  - `key`: (bar, w). `bounds`: the window's. `bar_span`: the bar's (the peer's rhythm is drawn per bar). `metre`.
  - `runner_notes`: the window's PLANNED runner notes (today's `fig_notes`).
  - `runner_above` (today's `fig_is_upper`), and `clear_midi`, the figure's extreme (`figure_clear_midi`,
    `spun_vertical.py:73`).
  - `seat: WindowSeat` (4 fields): `base_pos`, the support seat against the planned root (S3.4); the compass
    (`inst_low`, `inst_high`); `pos_midi`; the `lane` (lo, hi).
  - `chord: WindowChord` (4 fields): `raised_pcs`, `quality_pcs`, `chord_pcs`, and `root_pin` from
    `window_root_pin`, unchanged.
  - `peer: PeerWindow | None` (3 fields). None exactly on a non-dialogue family (asserted per family).
    - `pattern`, the bar's DRAWN slots, and `rates`, the metre's slot rates (`spun_dialogue.py:68-70, 96`; read by
      `_window_onsets`, `:108-127`);
    - `approach: int | None`: today's hand-over target, `register_targets[entry_bar - 1]`, on the window that ends a
      hand-over bar, else None (`:71-84`; kept by A.0 R20).
  - `prev_runner` and `prev_second`: the two SEEDS, keyed by PART as today's seam is (`spun_gesture.py:282-283`;
    `seam_carry.py:48-55`).
    - Each is the part's own last `PARALLEL_SEAM_TAIL_NOTES` planned notes before the window, in whatever class
      the part then held. At a carrier swap the incoming runner's tail is its own principal notes.
    - At a window seam inside a span they are natural pitches, as today (`window_close`, `seam_carry.py:93-108`).
      At a span's first window they are the previous spun span's close: spelled at (a0), as today
      (`span_render_loop.py:116`), and natural from (a'2) (S4.2).
    - They are EMPTY at the piece's start, after a pedal span or the close, across a gap, and for a part that did
      not sound in the window before (a T seat).
- **`SpunOnset`** (11 fields): its window; its index `j`, onset and end; `strong`; the figure note sounding at the
  attack (`_fig_sounding`) and the figure's direction (`_fig_dir_at`); the rub pitch classes (`semitone_rub_pcs`);
  `states_root` (`owes_root`); the change chord (`chord_pcs` at the first onset of a window that starts inside its
  bar, else empty); and the approach target (the window's `approach` at its last onset, else None). These are
  exactly the per-onset values `spun_peer.py:354-367` builds inline today.
  **Since 2026-11-16 the figure note and the rub classes are read off the figure AS IT SOUNDS**
  (`spun_vertical.sounding_figure`: each natural pc the window's slot raises, a semitone up), as the line plan
  already hears its metric class (A.0 R33); the window keeps its notes as written. Read natural, every interval
  against an applied dominant's raised notes was a semitone off: arch Dm/1003 b4's bass C3, read against Bb4 and
  sounding under B4, was Bob's BLOCKER (harmonic_journey_spine.md S9).
- **Sizes.** 14 and 11 fields, with sub-objects of 4, 4 and 3, all within M001(d)'s 15.
- **Each of the peer, the held support, the leaping bass and the shadow exposes the same functions:**
  - `onsets(window)`. Peer: `_window_onsets` over `window.peer`. Held: `window_strikes`. Leaping bass: the beats.
    Shadow: its grain. All are pitch-independent.
  - `onset(window, j, onsets) -> SpunOnset`.
  - `candidates(onset)`: the hard filters (band, compass, own side, raised pc).
  - `ordered(onset, state)`: the ranker's order under state. The ordinal is its index.
  - `start(window, span_start)`. At a span's first window it resets the RANKER state only: `prev_pos` to None,
    `prev_dir` to 0, `want` from the window, and the leaping bass's move class. The seeds and the shadow's octave
    anchor (the second-voice part's own last planned note, A.0 R22) cross a spun->spun seam (S4.2; S4.3 "The span
    start"). The peer's `prev_dir` also resets at every window, as today (`spun_peer.py:345`).
  - `advance(state, onset, pos)`: the next state (the peer's `want`, and since M1h the held support's, loses the
    tone it stated).
  - *Since M1w* the peer's `ordered` is the span's SOLVED note first, then L's local order (S4.2 "M1w"), its state
    the previous position only. The leaping bass kept 850's functions above on a 6/8 praeludium only; the drawn
    bass's adapter (`spun_leapbass.drawn_onsets`, the solved order), built but not enabled 2026-10-01, was live from
    design C (2026-10-02) on every 2/4, 3/4 and 4/4 praeludium. *(The leaping bass went with the praeludium,
    2026-11-25: the families today are the peer, the held support, the suspension, the shadow and the co-runner.)*
- **One D013 authority, the checker's, and the kernel imports no `realizer.spun_*`** (S4.5):
  - G's veto is each family's own: `spun_vertical._first_parallel_free` over `find_pair_parallels`
    (`spun_vertical.py:135-170`), made one per-candidate predicate and seeded with the window's two tails. The
    adapter (`planner/spun_line_families.py`) hands it to the kernel with the family's functions.
  - L's hard D013 edge calls the checker's `is_parallel_perfect_pair` over the checker's own walks (S4.3).
- **G is `line_kernel.greedy_line` over exactly those functions.** At M1.2 the window loops are deleted:
  `spin_bar_peer`, `spin_bar_support`, `_leaping_bass` and `spin_bar_parallel`. The M1.1 tree keeps them beside
  the new functions, and (a0) compares the two (A.0 R26).
  - **As built: the families were factored IN PLACE, not kept beside** (M1.1 wave A, `wf_cfac6fed-b3a`). Each window
    loop was rewritten, byte-inert, as a walk over its family's own new per-onset functions (112 of 112 files
    identical to the base batch), so from wave A on today's render ran through those functions and no second copy
    of the old loop existed. (a0) then compared the plan-time restatement (G over the kernel, fed by the door) with
    that render, and reproduced every spun window of all 55 composes (`m1_1/integrate_b.md`). The comparison still
    had two independent paths -- the render's window walk and the kernel's G over the door -- but not two copies of
    each family's ranker; the one ranker is the property M1 keeps (L017). M1.2 deleted the loops with the render,
    but one: the SHADOW, like the suspension, is a FIXED layer, so G runs its window step `spin_bar_parallel` and no
    adapter (its `shadow_ordered` seats the one locked sixth by the window's seam shift, an octave its state-free
    candidates do not list; the wave-A review's item, `planner/spun_line_families.py`). The shadow's per-onset
    functions stay as that step's parts.
- **The suspension alone keeps one window step,** `spin_bar_suspension`, which becomes (window, state) -> (notes,
  state). Its lean makes its onsets pitch-dependent (S4.2), and only G calls it, so it states nothing twice.
- **The `spun_peer` split (M008).** `spun_peer.py` keeps the onsets, the per-onset context, `start` and `advance`
  (~43). The candidates and the order move to `spun_peer_rank.py` (~40). `_ranked_peer_positions` goes from 17
  keyword parameters to `(onset, state)`.

**The geometry's layer.**
- The figure geometry and the family functions stay in `realizer/` as pure, executor-layer note geometry: `spun_cell`,
  `spun_bar`, `spun_refit`, `spun_weave`, `spun_rosalia`, `spun_window`, the families, `spun_vertical` and
  `spun_request`.
- The planner calls them at plan time. That is A009's allowed direction, and the precedent is
  `device_schedule_entry.py:27`'s import of `realizer.spun_bar`, now general. The render after M1 calls none of them.
- `check_a009.LAYER_MAP` (`:51-61`) gains `"realizer": "executor"`, so a realizer -> planner import now fails
  statically. Today there are 0 such imports (grep). The must-reject fixture is
  `check_a009_rejects_realizer_importing_planner` in `lawcheck_test.py`.
- *As built (M1-S):* `spun_bar` is among them, HEAD's, restored whole. Attempt 1 deleted it, because its carried
  statement composed each window from the builders under it; M1-S plans today's figure, so fill 1 calls `spun_bar`
  itself (`planner/spun_runner_geometry.py`, `planner/spun_runner_entry.py`). The precedent import moved with the
  entry: `device_schedule_entry.py` is deleted and `planner/spun_runner_entry.py` imports `realizer.spun_bar`.
- Why not move the geometry to `planner/`:
  - `window_root_pin` serves the imitative executor (`episode/render_root_pin.py:18`);
  - moving 17 modules re-stamps nothing (`gitdate` follows renames) but churns every import for no behaviour;
  - direction, which is what A009 governs, is now enforced.

**Deleted at M1.2 (spun spans):**
- `spun_gesture`: `_spin_window`, `_planned_entry`, `_opening`, `_strong_beat_support`,
  `_render_spun_gesture_span`, the `prev_sup_pos` and `seam` threading, and the closes (`:163-178`, `:190-198`). The
  frame and seat move to `spun_window`.
- `spun_request`: `SecondVoiceRequest` (`:45`), `SpunSpanRender` (`:79`, replaced by `SpunEmit`) and `SecondVoice`
  (`:93`).
- The family span renderers: `_render_spun_{dialogue,leapbass,parallel,suspension}_span`, `_make_moving_peer`,
  `_walk_lanes`, `_parallel_shadow` and `_suspension_support`.
- `seam_carry`: `window_close`, `spun_prior` and `RawNote` (`:38`).
- `realize_spun_delegate`: `_SPUN_FAMILIES` (`:69`) and `_rendered` (`:138`).
- `span_render_loop`: the companion thread (its imports; `companion_seed`, `companion_label`, the `L2c` line and the
  threading at `:103-107` and `:117`), `thread_companions`, and `SpanTally.seed` / `companion_label`.
- `realize_span`: the `seed` parameter and its pedal assert (`:204-206`). It returns `SpunEmit`.
- `device_schedule_plan_tree_block.py:95`: the seed text. It was never printed in production (0 of 169 WS2
  `.trace`), so the change is byte-identical.
- `thread_companions` on both models, and `companion_state.py` whole (item 179).
- `device_schedule_entry.py`, `figure_entry_plan.py`, `domain_figure_entry.py` and `GaitVariant.figure_entries`
  (item 172). *(As built at M1-S: only `device_schedule_entry.py` and `GaitVariant.figure_entries` are deleted. The
  entry programme is planned inside fill 1, so `figure_entry_plan.py` and `domain_figure_entry.py` are KEPT, and the
  stamp's rows and candidates moved to `planner/spun_runner_entry.py`. The `figure_entry` key stood. M1c deleted
  `figure_entry_plan.py`; `domain_figure_entry.py`, the key and the rows went with the praeludium, 2026-11-25.)*

**Kept, outside M1:**
- `SeamCarry`, `empty_carry`, `span_close`, `seam_faults` and `seam_parallels`. They are the pedal seam LOG
  (`realize_span.py:232-237`) and the reporter's pedal-seam column. The loop still builds every close, and a pedal
  span still logs against a pedal close only.
- `realize_authored` keeps `empty_carry` and drops `NO_SEED`, so the chromatic probe is identical.
- `window_root_pin` and `owes_root` stay in `spun_request`, with the signature unchanged, so the imitative path is
  identical.
- The pedal walk's `low_seat` (ruling item 2).

**S1.5a and S1.5b are deleted, not archived.** Their measurements stand in `prelude_voices.md` S10 with their commit
pins (`aaffec60b`, `4892475d6`), and git keeps the artefacts ("either we address or delete", 2026-09-28).
- **Data:** `data/mined/nvoice/s1_5a_companion/` (12 tracked files) and `s1_5b_seam/` (2), plus the
  `data/mined/_readme.md:113-114` rows.
- **Tools:** `nvoice_s1_5a_render.py`, `nvoice_s1_5a_reporter.py` and its `_test.py`, `nvoice_s1_5a_rows.py`,
  `nvoice_s1_5b_reporter.py` and its `_test.py`, and `nvoice_s1_5b_seams.py` and its `_test.py`.
- **`tools/research/nvoice_reporter_shell.py` is kept,** still used by the S1.1a, S1.3 and S1.4 reporters and by
  `census_nvoice_plans`; its docstring (`:2-3`) is edited.
  - Its `spun_models`, `spun_population` and `provenance_record` (`:73-90`, `:114-136`) are DELETED with their
    tests (`nvoice_reporter_shell_test.py:55`, `:62`, `:97`). Once the S1.5a and S1.5b reporters go they have
    no caller, and the M1 reporter needs none of them: its population is the Q1 composes, and it stages no data.
- **`tools/research/plan_census_candidates.seam_class` is kept.**
- **The pedal-seam census lives on as a column of the M1 reporter (S7).** Per piece it gives the seams by class
  (`seam_class`) and each pedal-entered seam's entry parallels (`seam_carry.seam_parallels`), before and after.

**Tests.**
- **Deleted with their code:**
  - `companion_state_test.py`;
  - `figure_entry_plan_test.py` *(KEPT at M1-S, while the programme stood; deleted with it at M1c)*;
  - `spun_seed_test.py`;
  - the three shell helpers' cases in `tools/research/nvoice_reporter_shell_test.py`;
  - `spun_second_voice_contract_test.py`, replaced by a new contract test: every `SpunWindow` / `SpunOnset` field
    required, every adapter accepting it, and a must-reject fixture with a defaulted field.
- **Rewritten, because their subject changed** (E008: never new-equals-old):
  - `seam_carry_test.py`: the `window_close` / `spun_prior` cases go, and `_CARRY_TAKERS` (`:190-191`) becomes
    `realize_span` alone (the delegate and the render take no carry).
  - `span_render_loop_test.py`: the thread and seed cases go; the tally carries the lines.
  - `spun_runner_alone_test.py`, `root_pin_test.py` and `texture_of_test.py`: plan-then-emit.
  - `pedal_holder_plan_test.py` and `texture_trace_test.py`: no `NO_SEED`.
  - `half_bar_clock_test.py`, `spun_leapbass_test.py` and `spun_peer_test.py`: on `SpunOnset` and the G walk.
  - `prelude_siblings_test.py` (`:13`, `:65`, `spin_bar_parallel`): on the shadow's per-onset functions.
  - `support_seat_test.py` (`:23`, `:109-110`: `_seat`, `_span_frame`, `_strong_beat_support`, `opens_on_root=`):
    on `spun_window`'s seats and the door, with S3.4's fixtures.
  - `spun_peer_line_test.py` and `spun_peer_rub_test.py`: import from `spun_peer_rank`.
  - `device_schedule_stamps_test.py`: the order ends with `plan_spun_runners` (the echo stamp runs outside
    `stamp_spans`, S5; since stage BR.0 the order holds `plan_breaths` just before it, and `stamp_spans` returns
    `(spans, breath_plan)`).
  - The fixtures carry a runner door, because `runner_roots` and the later-window lane read it:
    `register_principal_clearance_test.py`, `register_apex_seat_test.py`, `register_ladder_test.py`,
    `register_tacet_span_test.py`, `register_lanes_test.py` (`:69`), `register_ledger_test.py` (`:307`, `:333`,
    `:382`), `register_later_windows_test.py` (`:80`, `:150`) and `tools/research/nvoice_s1_3_reporter_test.py` (`:57`).
  - S3.2's own: `spun_rotation_opens_on_root_test.py`, `spun_rotation_ladder_is_chord_derived_test.py` and
    `spun_snap_states_the_seventh_test.py`.
  - The import path in `tools/research/probe_lower_chordtone.py`.
- **New, each with the fixtures it must reject:**
  - `domain_line_plan_test.py`: a class/provenance mismatch, a secondary, a T role, unsorted notes, an onset outside
    the window, an empty window, an `opening` without a statement or a statement without an `opening`, a
    `blocked_by` outside the kernel's names.
  - `spun_line_door_test.py`: a missing (bar, w), an extra window, a principal window on a runner-alone span, a class
    or role off the `SeatRole`, bounds off the final grid, two windows of one (part, bar) with different shifts.
  - `spun_lines_test.py`: the identity on a plan with no spun span; a `lines` refusal recorded by the mirror; a spun
    span with no `root_pin` or no `spun_cell` refused (#0381).
  - `line_kernel_test.py`: G is the first unvetoed candidate in the family's order; the kernel imports no spun module.
  - A render test: a door-less spun span is refused; a pedal span's emit carries no lines.
  - `tools/research/nvoice_plan_mirror_test.py`: a non-spun plan prints zero counts; a refused plan prints its stage.

**Doc drift, fixed in the M1.2 commit** (the behaviour changes there, A.0 R11):
- `src/realizer/_readme.md:16-32`, `src/common/_readme.md:57`, `src/planner/_readme.md:12` (plus the new modules),
  `src/common/testing/_readme.md:16`, `src/composition_model/_readme.md:42` (`device_schedule_entry`),
  `src/register/skeleton.py:36` (`realizer.companion_state`);
- `data/mined/_readme.md:113-114`, `data/grammars/device_schedule/_readme.md:199-206` (`figure_entry` becomes the
  three keys `figure_carry`, `opening_members` and `handoffs`);
- `tools/research/nvoice_cells.py:3`, `tools/research/plan_census_candidates.py:24` and `tools/research/probe_notes_moved.py:62` (the deleted
  S1.5b tools);
- `docs/Tier3_Design/recipe_driven_realizer.md:216` (`spun_prior`, `window_close`) and `:516`, `:1201`
  (`SpunSpanRender`);
- `praeludium_figure_entry.md`, marked superseded by FM S3;
- `prelude_voices.md` S10's S1.5a/S1.5b records (the tools are deleted; the numbers and pins stand);
- `docs/Tier4_Specs/metric_parallels.md`: the status line (`:3`); decision 5's "[NOT BUILT -- see C2 status]"
  (`:444`), now built at span scale by L (S4.3); and S5 item 1 (`:525`), the peer's window seam, now seeded
  (S4.2).
- **The Tier-1 edits (A.0 R11), with the behaviour, in M1.2:**
  - `definitions.md:887-895`: § *Figure Entry* becomes § *Figure Carry* (`figure_carry`: the two modes, ONE per
    preset, and the per-preset table) and § *Opening Members* (the tokens `root`, `third`, `fifth`; the rows; the
    forced rows and why). Its "Read today" paragraph (`:921-926`) names `figure_carry` and `opening_members`, read by
    fill 1 on both spun Forms. A new § *Handoffs* states the block S5 defines: the palette, `mode: report` at N=2, and
    the realisability table.
  - `grammar.md:404-405`, the `texture_preset` rule (A.0 R19: no regime split and no `perfect_fifth` in M1):

    ```
    figure_carry    ::= "line" | "chorale"
    opening_members ::= upper: [MEMBER+]  foundation: ["root"]  shadow: ["root"]
    MEMBER          ::= "root" | "third" | "fifth"     # upper: no "root"
    handoffs        ::= the block S5 defines           # mode: "report" at N=2
    ```
  - `vocabulary.md` S7 (`:188-221`) gains the terms **LINE**, **CHORALE**, **shape**, **strand**, **ornament**,
    **opening member** / `opening_members`, **statement**, and **one-statement / multi-statement / tail window**
    (the window classes fill 1 plans). "Regime" is M1p's term, not M1's (A.0 R19).
  - `vocabulary.md:203-209` gains the CHORALE exception (item 169; M1p extends it by D1).
  - `vocabulary.md:111-112`, **rotation**: the owner rotation only (the figure's `figure_entry: rotation` retires).
- **As built (M1-S, the commit):** attempt 1's tree made every item above, `praeludium_figure_entry.md` marked
  SUBSUMED by S3.2. M1-S reverts what the carry made true and keeps the rest:
  - `definitions.md` keeps § *Figure Entry* (`figure_entry`, read by fill 1 on both spun Forms; the entry recorded
    on the runner window's `RunnerPlan`) and § *Handoffs* (parsed by `planner.texture_preset_handoffs`); § *Figure
    Carry* and § *Opening Members* are gone, a note there naming them M1c's;
  - `grammar.md`'s `texture_preset` rule keeps `figure_entry: "rotation" | "voice_led"` and gains `handoffs_block`;
  - `vocabulary.md` keeps the runner plan's terms that the running code uses (**statement**, **one-statement /
    multi-statement / tail window**, **runner / barline opening**, **opening member**) and lists **carry**, **LINE**,
    **CHORALE**, **shape**, **strand** and **ornament** as "designed, not built: M1c"; **rotation** keeps both senses
    (the owner rotation; the preset's `figure_entry: rotation`);
  - `praeludium_figure_entry.md` is LIVE, planned inside fill 1; `data/grammars/device_schedule/_readme.md` names
    `figure_entry` and `handoffs`; the `src/common`, `src/planner`, `src/realizer` and `src/composition_model`
    readmes name `spun_runner_entry.py`, `figure_entry_plan.py`, `domain_figure_entry.py`, `spun_bar.py` and
    `texture_preset_handoffs.py`;
  - `nvoice_parts.md` S10.2 (rows M1, M2, M1w, M1c, M1p), S10.3 and S10.6 items 197-199; `nvoice_parts_build.md`'s
    `### M1` card; `prelude_voices.md` S9 (2026-09-28 item 4 STANDS).

  The deleted and renamed names were swept from the docs that state current behaviour, each mention marked with the
  stage that deleted it (`planner_authority.md`, `root_pin.md`, `register_authority.md`,
  `register_authority_specs.md`, `piece_checker.md`, `prelude_voices.md` §4.3/§4.7/§10, `prelude_break_plan.md`,
  `nvoice_parts.md` rows M1 and M1h and item 55, the `src/register`, `src/theory` and `data/mined` readmes). Design
  and measurement RECORDS that name the code of their day (`harmonic_grammar_campaign.md`, `vm_migration.md`,
  `voice_layout_unify.md`, `device_schedule_executor.md`, `dialogue_texture_grounding.md`, the stage specs) keep it.

**The DESIGN commit** carries FM and these edits:
- `nvoice_parts.md`: S4.3's `echo` row (M1 reports echo and never produces it), the S10.2 rows M1, M1h and M1p, and
  the S10.6 items 169-196 that FM cites;
- `nvoice_parts_build.md`: §1.4 step 6's M1 re-audition, step 8, and the `### M1` card (the stub at `:547`);
- `prelude_voices.md` S4.7 (`:1367-1370`): the re-request superseded for planned principals (S4.5). S4.7 states a
  design, not behaviour, so it moves with the design;
- two edits that describe TODAY's behaviour (A.0 R11):
  - `vocabulary.md:203-209` says "never reshape or snap", while the strong-beat snap on elaborate spans has stood
    since 2026-07-13 (`spun_cell.py:10-18`). It names the snap and the weave as the standing exceptions;
  - `planner_authority_rejected.md:213-218` calls the last realised-feedback instance CLOSED. It names the pedal
    walk's within-span `low_seat` (`realize_span.py:216, 224-225`) as the ruled exception (ruling item 2).

## 7 · The dark reporter (M1.1) and the trace

**Verdict.** M1.1 builds the planners and a dark reporter in the worktree and commits NEITHER: M1.1 is not a
production commit, so nothing inert reaches master. The M1.1 tree holds both implementations: today's render path
stays beside the new planners until M1.2's conversion, so the fidelity layer compares the new per-onset G against it
(A.0 R26). The reporter does two things before any note moves:
- it proves that the plan-time restatement reproduces today's surface note for note;
- it then walks one declared change per layer, so every moved note has one cause (`nvoice_parts.md:1813`).

### 7.1 Before any layer

1. **The BEFORE surface is `D:\q1\k12c`.** It is his Q1 of M1's base (`5234e80e6`, K12c): all 19 sets, performed pass.
   - It is identical to `D:\q1\ws2` (`6c43e8aa9`) in 1633 files. Only 007's three refusal logs differ, and only by
     checkout path (`nvoice_parts_build.md`, K12c). So the evidence read on ws2 holds on it.
   - If master moves before M1.2, the BEFORE becomes his Q1 of the new base (S8.2).
2. **The population is every spun Q1 compose, de-duplicated: 55 composes.**
   - 21 preludes, 7 praeludia, 25 arches, 006, and SD's praeludium D/1.
   - SD's prelude C/1 and arch G/1000 refuse today (`D:\q1\k12c\SD_*\_compose_stderr.txt`). C/1 refuses at the
     register DP on exactly the rows M1 changes (`apex_supremacy v0 bar 12`, `principal_runner v0/v1 bar 12 w0`).
     G/1000 refuses with `No octave places degree 4 in register (67, 68)`.
   - M1.1 composes both at (c), one process each, and the prediction states each outcome before Q1 (A.0 R30):
     "refuses at <stage> with <message>" with its partial `.trace` lines, or "composes" with its `.note` equal to (c),
     spelled.
3. **The archive's five unreproduced windows are recorded as undiagnosed history** (A.0 R30).
   - The windows: Eb_5 bar 9 [17/4, 9/2); G_1 bar 21; Eb_16 bars 10, 14 and 18 (`_archive\beat-parallels\c2r\
     compile.out:40, 43, 57`).
   - The archive ran on its own BEFORE surface (`q1_c2_before`, base `28fa45632`, `c2r\run_all.sh:5`), which is other
     music: Eb_5 b9 and Eb_16 b10 and b18 differ from `D:\q1\k12c`, and G_1 has no bar 21 there
     (`critique2/probes/archive_vs_k12c.py`). No reading at k12c can diagnose it, and the archive dies at M1.2.
   - (a0) must reproduce every spun window of `D:\q1\k12c`. It runs first on Eb_5 and Eb_16, a targeted test of the
     half-bar clock's second window. A miss is the fidelity stop (S7.3).
4. **Runtime** (A.0 R23).
   - **The baseline batch,** M1.1's first step, before any `src/` edit: the 55 spun composes on the base tree
     (`5234e80e6`), one process each with BLAS threads 1, at up to 32 workers once free memory is checked. It is not
     Q1. Each wall time is recorded with its command in `output/nvoice_parts/m1/runtime_baseline.md`, whose three
     idle-machine rows (taken at `6c43e8aa9`) it replaces; its last sentence becomes "the stop is twice each
     compose's own baseline" (the flat 13 s is retracted, A.4 G24).
   - **The forward passes,** each measured on one process before it is wired, with its states and edges per onset:
     - L's on the deepest two-beat histories, arches Bb_1010, F_1020 and Eb_1006 (median 7, maximum 12-13;
       `critique2/probes/second_history_probe.out`), plus Bb_8, Bb_1021 and 006;
     - the runner plan's on Bb_1021, F_14, Bb_22, G_4 and Bb_3 (S3.1).
   - **Over budget:** a pass whose wall time exceeds its piece's compose baseline. That is a design stop: a smaller
     EXACT domain (S3.1, S4.3), never a local repair window.
   - The compose stop is taken at M1.2 (S8.4 step 2).

### 7.2 What is harvested, what is new, what dies

**Harvested** from `serenda-wt\_archive\beat-parallels\`:
- **The `evaluate` column logic** (`c2r/piece_sim_flags.py:319-409`).
- **The screens** `c2r/screens/osc.py` and `wide_screen.py`, kept as independent checks in the reporter. They share no
  code with L's predicates, so they check them without circularity.
- **The Bach weak-attack measure** (`c2b_bach/`), which becomes M1.0 F4.

*(As built: only the weak-attack measure was harvested, as M1.0 F4, whose module the reporter's `weak` column runs on
our surfaces. The `evaluate` columns and the two screens were not: S7.6 "As built".)*

**Not ported; references only:** the archive's c1-c6 instance predicates (`c2r`: `broad_pairs`, `hidden_metric`,
`walk_diss_bad`, `osc_set`). L's protections have one home each (S4.3):
- D013 and the class: the checker's own `is_parallel_perfect_pair` (`checker/piece_checker_parallels.py:32`) and
  `is_metric_parallel_pair` (`checker/piece_checker_beat_octaves.py:76`), over the checker's walks made public
  (`piece_checker_timeline._sounding_walk`, `:120`);
- c1 and c2: `spun_vertical`'s consonance rank (`_consonance_rank`, `realizer/spun_vertical.py:126`);
- items 7 and 9-12: NEW predicates with one home in the kernel, written from S4.3's definitions.

The reporter counts instances with those same production functions: one authority, never a scratch copy (L017).

**Dead, not harvested:**
- `site_reader`'s text reconstruction;
- the approach-target calibration;
- `choose()` and V1-V12;
- `NAMED` and `BOB`, keyed to stems and sites that are gone (`understand/critic.md` C1-C2);
- `snap28`.

**New:**
- **The context builder.** The plan mirror (`tools/research/nvoice_plan_read.plan_read`) plus its new `lines` stage
  (`plan_spun_lines`, S4.1), so the reporter restates no driver order.
- **The reporter's own machinery:** the layer switches (S7.3), the fidelity comparison, the named-site reader keyed to
  S8.3, and the runtime batch (S7.1).
- **`tools/research/probe_bar_repeats.py`, extended:**
  - to the arch: it reads the `Faults:` line, takes bars and leads from `L2p Phase`, and takes roots from
    `L2h Harmony bar` through the canonical numeral reader;
  - with a fourth statistic, the runner's barline move (≤ 2 st and ≥ 8 st);
  - with must-reject fixtures.
- **The runner columns,** read from the plan object: the free-anchor share, the opening members, the within-bar
  monotone opening runs (the sawtooth, A.0 R13), and altered fifths at later statements' first notes (S7.4 item 2).
- **The hand-over approach column** (A.0 R20, A-M13): per piece, the hand-over approaches whose target lies more than
  an octave from the planned first runner note of the entry bar.
- **Pedal seams.** A pedal-seam count replaces `tools/nvoice_s1_5b_reporter.py`'s census (C9).
- **Form.** `tools/research/figure_memory_report.py` is a CLI carrying the `# lawcheck: M008` analysis marker, with its
  modules. It runs one process per piece, on up to 32 workers.

### 7.3 The layers: one cause per moved note

Each chain layer is the previous one plus ONE change. Chaz attributes each moved note to the first layer that moves
it. A note that moves in the Q1 compose but in no layer is a stop.

- **(a) Today.** A fresh in-process compose of the piece from the M1.1 tree, through today's render path (A.0 R26). Its
  `.note` must equal `D:\q1\k12c`'s byte for byte; if it does not, the working tree has leaked a change, and that is a
  stop.
- **(a0) The plan-time restatement, under TODAY's context.**
  - **The runner** runs in each preset's own `figure_entry` mode: `rotation`, or `voice_led` through today's entry
    programme (`data/grammars/device_schedule/textures/leaping_bass_2v.yaml:37`).
  - **G** (S4.2), the new per-onset walk, reads the previous span's close spelled by the pure `spell_lines` over the
    planned span. Today's seam is the spelled `span_close` (`span_render_loop.py:116`; `seam_carry.py:74-90`), and
    spelling replaces the MIDI pitch (`emission/emit.py:41-54`).
  - **Everything else is today's:** A1 on the root, the peer's unseeded veto, today's hand-over target.
  - **The test.** (a0) reproduces every spun window of (a) note for note, after spelling. A miss is a hard stop: it is
    diagnosed, never frozen.
- **(a') Today's figure with G's declared changes,** one per sub-layer, in pipeline order (A.0 R20; S4.2 numbers them
  alike). **Each prediction is a set of listed onsets, and a move may cascade from one to the end of its span**: G
  threads `prev_pos` window to window and seeds each window's veto from the one before (`spun_gesture.py:163-178`). A
  move BEGINNING anywhere else, or in any other span, is a stop (A.0 R28).
  1. **(a'1) A1 reads the planned SEAT root, shift included** (S3.4; A.0 R1, R14). It is a register-DP row
     (`principal_runner`), not a G change, so walk seats may move as well as lanes.
     - On today's figure only the `voice_led` praeludia carry a shift, so only their shifted bars can move (item 176).
     - Listed onsets: each span's first window whose walk seat or lane changes, from the plan mirror alone, before
       (a'1) runs.
     - Predicted identical outside the spun spans: A1 is a piece-level row (`register_ledger_build.py`'s
       `principal_runner` anchor, beside `apex_supremacy`), so every non-spun span's register targets and the close's
       request are read from the mirror and must not change. A change is a stop.
  2. **(a'2) The seam context comes from the plan, in natural pitches:** the span seam and the shadow's octave joint,
     one cause (S4.2; item 178). The joint reads the plan's previous note of the SAME part, which at a carrier swap
     is its own last runner note (A.0 R22).
     - Listed onsets: the 21 span starts whose spelled close tail holds an off-scale pitch (the probe's 22 and 40 set
       items, "Bb_1 b22" included, of the 250
       starts that read a spelled close; `critique2/probes/seam_probe_all_spans.py`; A.0 R21):
       - preludes: Bb_8 b24, Eb_5 b16, Eb_5 b17 and Eb_23 b25 (shadow; "Bb_1 b22" does not exist, 21 starts); Bb_8 b18, C_17 b17 and F_2 b19
         (suspension); Bb_21 b20, F_14 b19 and F_19 b24 (gesture);
       - praeludia (leaping bass): C_2 b8, b14 and b19; F_5 b10 and b16; G_1 b15; G_4 b17; G_8 b10, b24 and b29;
         SD D/1 b15.
     - The joint's own exposure is Eb_5 b17 (N2, P): the note it reads is raised (E2 = 40). Its octave is predicted
       unmoved, because A2 = 45 is the nearest to 40 and to 39. The four carrier-swap shadow starts (C_17, Eb_13 and
       F_10 at b16 in K, L and T; C_9 b16 in P) read a clean note: unmoved here.
  3. **(a'3) Every family's D013 veto is seeded** at every spun window seam and every spun->spun span seam, the
     peer's included (S4.2, A-M2).
     - Predicted ZERO moves. The traces carry no spun->spun `parallel_perfect`. The three present, C_1002 and C_1008
       b32 (pedal->pedal, AA and K) and G_1 b28 (spun->close, P), are beyond a seeded veto's reach.
     - A move could begin only at a seam whose previous notes hold an off-scale pitch, which can hide a natural perfect
       from the spelled checker. For the seeded families and the shadow those are (a'2)'s 21 starts. The peer
       (unseeded today, and the arches' whole second voice) was read by no probe, so the reporter lists its exposed
       seams from the plan before (a'3) runs. Any move is a stop.
- **(a'') A SIDE layer, not on the chain:** (a'3) plus L. It answers C2's question on today's figure: for each named
  site (S8.3), cured, or residual together with the protection that blocked the cure. `understand/c2.md` S4.3 found
  no clean same-safety cure at 7 of 8 sites.
- **(b0) An ASSERT, not on the chain** (A.0 R15): the runner plan with LINE restricted to the approved rows
  (runner-above whole bars) and the approved objective (no gap seam; the fifth rule across joined rows only), on every
  praeludium, SD D/1 included. Its (member, shift) must equal (a0)'s entry programme on every row, bar for bar. A
  failure is a stop, diagnosed before (b) runs. Its fixture: F_5 bar 2 (a Bb chord, F5 opening, shift 0) is a
  candidate (A.0 R13).
- **(b) The carried statement under G, with all of G's changes.** The carried statement is S3's: LINE, CHORALE, the
  shadow's root opening, and the praeludium's entry. The runner plan runs alone first, and its columns and its
  praeludium list are registered (S7.4 items 8-9) before G runs on it.
- **(b') (b) under L with CLASS off, computed and ASSERTED equal to (b)** (A.0 R6).
  - Predicted: ZERO departures. G's veto is now seeded, so L's hard set admits G's line.
  - Any departure is a stop, and the trace names the edge that excluded G's note.
- **(c) Everything: L with CLASS on.**
  - Each departure is a class cure, traced with the member it cures.
  - Each uncured member is traced with its blocking protection (S7.5).
- **The Q1 prediction** (S8.1): every moved `.note` is (a)'s surface with its spun windows replaced by (c), spelled.

### 7.4 Registered before (b) runs: predictions and stops for (b) − (a'3)

These go into `output/nvoice_parts/m1/prediction.md`, with the per-piece (a'3) values, BEFORE (b) is computed.

**Terms** (A.0 R28). A RUNNER OPENING is the first note of a window's first statement. A BARLINE OPENING is the runner
opening of a bar's first window.

1. **D013 residuals:** every `parallel_perfect` whose first vertical lies in a spun span, the spun->close seam
   included.
   - Predicted: no piece above its (a'3) count. Stop: any above. (Measured at M1.1: the (a'3) counts are G_1 1, to
     the close, and C_1002 and C_1008 1 each, a spun->pedal seam by the checker's own walk -- not pedal->pedal as S4.2
     first said; the reporter splits within / spun seam / to the close / to a pedal.)
2. **A diminished or augmented fifth over the root at a runner opening** (A.0 R3).
   - Predicted 0 outside the praeludium. On the praeludium, none beyond (a0)'s: the approved entry opens on any fifth
     (C_2 bar 2, vii's diminished fifth, approved by his ear). Stop: any beyond those.
   - Beside it, a column for a LATER statement's first note, reported per piece with no prediction in both modes:
     today's rotation already opens later statements on the fifth rung (`spun_cell.py:205-210, 335`), and S3.3 admits
     vii's fifth on a CHORALE later statement (A.1, CON-10). Measured at M1.1: 47 at (a'3), 55 -> 70 at (b).
3. **Barline perfects:** bars whose barline opening forms a P5 or P8, compound included, over the lowest downbeat note.
   - Predicted: no piece above its (a'3) count. Stop: any piece above.
   - Reason: this is what #0415's refused builds added.
4. **The downbeat root rate** (`probe_bar_repeats` statistic 3; #0415's guard is .82).
   - Predicted: per piece ≥ its (a'3) value − .05, and pooled ≥ .82. Stop: either fails.
   - Reason: the refused anchor build fell from .839 to .567; .05 is one bar in twenty.
5. **Weak attacks held and not resolved** (F4's definition and module).
   - Reported per piece. Stop: ANY pooled rise of (b) over (a'3) (A.0 R28).
   - Reason: the refused build bought less than any tolerance would admit. C2 attempt 1 raised the pooled count from
     801 to 838 over its 49 pieces (+37, +4.6%; `_archive\beat-parallels\c2b_bach\report.txt`), its priced rows alone
     from 2 to 36, and Bob refused 4 of 11 pieces for new faults at moved bars, held dissonance first among them
     (`docs/Tier4_Specs/metric_parallels.md:623-652`).
6. **Replay pairs** (`probe_bar_repeats`' literal pairs, both voices, arches included).
   - Reported per piece. Stop: any pooled rise of (b) over (a'3).
   - Reason: #0415's first build removed 28 pairs and created 24.
7. **Class members** (`metric_parallels`).
   - Reported per piece and per site. Not a stop at (b): (c) cures each, or names it with its protection.
8. **The runner's own columns** (A-F1), computed from the runner plan alone and registered before G runs:
   - per piece, the free-anchor share, split into statements with a choice of member or rung, and statements whose
     only choice is the octave;
   - the opening members;
   - the barline move, ≤ 2 st and ≥ 8 st, read only across a barline where the same part runs the figure on both
     sides (a hand-off barline is not a barline move; Bach's reference: F1);
   - the within-bar monotone opening runs (A-M12).

   Predicted before the runner plan runs, per class (S3.1's one-/multi-statement definition, stated per piece in the
   prediction file):
   - **one-statement LINE** (27 composes: 20 of Q1's 22 prelude pieces, Bb_3 and 006 included, and the praeludia
     C_2, F_5, G_3, G_1, D_7, G_8 and SD D/1): the barline ≤ 2 st share moves by at most 5 points POOLED over the
     class. The praeludium measured exactly this variant at 25% -> 28% (`praeludium_figure_entry.md:137-138`), a
     pooled number; read per piece (9-20 barlines each) one octave choice moves 5-22 points, so the per-piece reading
     registered at M1.1 was ill-posed (ruled pooled after the fact, recorded in `prediction.md`; measured .332 -> .347);
   - **multi-statement LINE** (G_4, F_14, Bb_22): the summed SEAM is at most (a0)'s wherever (a0)'s own path passes
     LINE's hard rules, because that path is then a candidate of the approved cost (A.0 R13); where it does not, the
     rule it breaks is listed. Their shares are reported, with no prediction;
   - **CHORALE** (the 25 arches): reported, with no prediction (VL, not SEAM, leads its cost).

   A miss is a surprise: stop and diagnose.
9. **The praeludia** (A.0 R15). (b0) has asserted the approved rows. Every praeludium bar whose (member, shift) or
   anchors move in (b) is listed with ONE reason, per piece:
   - a later statement: G_4's second statements;
   - a runner-below (migration) bar, never an approved row (`device_schedule_entry.py:70-77`): G_4 b11-14, D_7 b12-15,
     G_8 b10-13 *(none after M2, which forbids the praeludium's migration; re-derived at M1c's start)*;
   - a gap seam, the part's first statement after a turn it did not run (no fifth rule across a gap, A.0 R13): G_4
     b15, D_7 b16 and b30 (after the migration and the b26-29 pedal), G_8 b14;
   - a split bar (two chord windows, never an approved row, `device_schedule_entry.py:99-101`): any the reporter finds.

   Predicted: nothing else moves. C_2, F_5, G_3, G_1 and SD D/1 have no later statement, no runner-below bar and no
   gap (the k12c turn lines), so (b) equals (b0) there.
10. **The hand-over approach column** (A.0 R20): reported per piece, with no prediction and no stop.

### 7.5 The trace (D003)

**Verdict.** Every planned choice and every departure is stated from the plan object, by one formatter, into both
trace modes, along the one route S6 defines (A.0 R24).

**The formatter** is `realizer/spun_plan_trace.py` (NEW), called by `render_spun_span` after `spell_and_emit`, so its
pitches read exactly as the FAULTS lines spell them.

**The route.** `render_spun_span` returns `SpunEmit(notes, lines)`; the delegate and `realize_span` return it (a pedal
span's lines are empty); `span_render_loop` puts the lines on `SpanTally` and writes each with `tracer.trace_decision`.
- **Tree mode (the device schedule):** the lines are children of the span's realise leaf, read from `SpanTally`
  (`device_schedule/device_schedule_plan_tree_block.py:85`, `_realise_leaf`; the module has 37 statements). The
  `trace_decision` copies vanish at serialise, because tree mode discards the flat lines (`tracer_pipeline.py:41, 151`).
  - The bar leaves do not change, so every reader of `bN F.x lead-led` (`probe_bar_repeats`, the seam probes) keeps
    working.
  - `tracer_pipeline.py` and `device_schedule_plan_tree.py` stand at 80/80 (measured) and gain no statement.
- **Flat mode (the arch):** the `trace_decision` lines, each prefixed `L2s`, follow the span's own `L2s` line, which
  the render writes (`spun_gesture.py:180`). The arch discards the loop's tallies (`prelude_arch.py:417`), so this is
  its only route.

**The lines:**
- **per window:**
  - LINE: `plan b{bar} w{w} LINE {member}{shift:+d} s1 {anchor} · s2 {anchor} ...`
  - CHORALE: `plan b{bar} w{w} CHORALE s1 [{strands}] · s2 [...]`

  Every statement's anchor or voicing is stated. The separator is built from `\u00b7` (code stays ASCII, L026).
  *As built (M1-S):* the runner's line names no mode -- `plan b{bar} w{w} {member}{shift:+d} s1 {anchor} \u00b7 s2
  {anchor} ...`, `{member}` the opening member's word (`third`, `root`, `fifth`), each anchor a diatonic position (a
  develop window: its first); a tail window `plan b{bar} w{w} tail{shift:+d}`. The `LINE` / `CHORALE` words return
  with M1c. That word is the only `.trace` difference from attempt 1's side layer a3l (S8.7).
  *Stage BR.1:* a window a phrase breath touches states only the statements starting before its approach P and
  ends in its breath marks -- `breath:approach`, `breath:hold` or `breath:lands_at_p` on the window holding the
  approach, `breath:land comma|thinning|plain` on the one holding the landing (both on one window where it holds
  both), e.g. `plan b2 w0 third+0 s1 9 · s2 11 breath:approach breath:land plain`; a statement recorded in a
  window starting at or after P is refused there (`realizer/spun_plan_trace.py`).
- **per departure:** `line {at} v{part} G {g} -> L {l} cures {member}`.
- **per uncured member:** `line {member} uncured: {protection}`. The protection named is the first, in S4.3's order,
  that excludes every cure.
- **`{at}`** is the checker's own `at(onset=..., metre=...)` (`checker/piece_checker_render.py:53-56`): `bar 8 beat 3`,
  or `bar 8` on a downbeat. **`{member}`** is the kind, its `{at}` and its pitches as the FAULTS line spells them, e.g.
  `metric_parallels bar 8 beat 3 F5/A#2 -> E5/A2` (F_1007 at k12c: `bar 8 beat 3: [warning] metric_parallels ...
  F5/A#2 -> E5/A2`). A trace line and a FAULTS line therefore name one place alike.

**Also:**
- **Turn lines** print their marks (S5).
- **The arch's turn lines** move after the echo stamp (`prelude_arch.py:400`), so they can print marks. Its
  `L2p Phase` and `L2h Harmony bar` lines keep their format, because the extended probe reads them.
- **Refusals** are L030 messages, not trace lines: the runner plan's own, and `second_voice v{p} bar {b} onset {t}`
  (S4.3).

### 7.6 When M1 lands (M1.2)

**Deleted:**
- the layer chain and the fidelity comparison. They restate the render that M1.2 deletes, and E008 forbids them as a
  durable assert;
- the archive `serenda-wt\_archive\beat-parallels\` with its scratch surfaces, but ONLY after M1.0's
  `weak_attacks.yaml` has reproduced its report.

**Kept, as the stage's measuring tool over any composed surface.** These columns:
- the named sites;
- replays and the barline move;
- the per-piece registers;
- weak attacks;
- RUB (context, A.0 R13);
- echo;
- the hand-over approach column and the later-statement altered fifths;
- the c1-c6 instance counts, through the production predicates;
- the independent screens;
- the pedal-seam count;
- the runtime batch.

M1h and M1p run the tool on their own before and after surfaces.

**As built at M1.2.**
- **Deleted with the switch** (`common/m1_switch.py`, the layer chain's one home): every layer below (c), the side
  layer (a3l), the fidelity comparison, the reporter's `--layer` and its plan proof's layer check, and (b0)'s
  equality assert (`planner/spun_runner_b0.py`, which compared LINE's approved objective with the entry
  programme). *(At M1-S the tree IS a3l's features, always on, with no switch; LINE, its approved objective and R32's
  guard, `spun_runner_line.approved_line`, are not in the tree: `7ce224cc`, for M1c.)*
- **Kept: `tools/research/figure_memory_report.py`** (`measure` over a folder of composes, `compare` of two reports), built to
  the columns S7.4's registered predictions and stops and S8.3's named sites read, each from the module that owns
  its definition: D013 by place (within a span, at a spun seam, to the close, to a pedal); runner, barline and
  later-statement openings on an altered fifth, and the barline perfects; the downbeat-root rate, replays and the
  barline move (`probe_bar_repeats`); weak attacks held and not resolved (M1.0 F4's own module); the metric class,
  per piece and at each named site; the runner columns (opening members, the barline move, the within-bar monotone
  opening runs; the `free` column, the free-anchor share read off the carry's candidate nodes, is DROPPED with the
  carry at M1-S and returns with M1c, `tools/research/figure_memory_report_runner.py`); the hand-over approach column; echo; the pedal-seam count; L's departures,
  cures and residuals; E010.
- **Not built**, though S7.2 and the list above name them: the RUB column (A.0 R13 dropped RUB as a cost; Bach's
  rate is M1.0 F8's, committed as context), the c1-c6 instance counts, the archive's independent screens
  (`osc`, `wide_screen`) and its `evaluate` columns. No registered prediction or stop read them, and L's final assert
  reads every finished segment with the checker's own detectors (S4.3). The runtime batch stayed a scratch script
  (`output/nvoice_parts/m1/runtime/baseline_batch.py`, gitignored), whose folder layout the reporter reads. **The
  screens and `evaluate` exist only in the archive:** deleting it (above) loses them, which is a decision, not a
  side effect.

## 8 · Declared moves and the gate (M1.2)

**S8.1-S8.5 are the gate as designed for attempt 1 (the carry); M1-S's gate, as run, is S8.7.** M1c re-reads S8.1-S8.5
as its own gate's starting point.

### 8.1 Declared moves

**Moves.** Every spun compose: N2's 16 spun pieces, B's 006, and the spun composes of P, A, AA, S, P13, L, T, T5, K and
SD's praeludium. That is 55 distinct composes.
- **Per piece:** `.note`, `.mid`, `.human.mid`, `.ly`, `.mxl`, `.trace` and `.artefacts`.
  - The `.artefacts` file is computed from the notes.
  - Every spun `.trace` moves, even where no note moves, because it gains the plan lines.
- **Per moved set folder:** `batch_summary.txt`, and the `_compose_stdout.txt` / `_compose_stderr.txt` logs through
  their per-piece count lines (`tools/q1_diff.py` compares the logs rooted and sorted).
- **Each piece's `.note` is predicted exactly:** (a)'s surface with only its spun windows replaced by (c), spelled
  (S7.3). Every note outside the spun spans (the pedal spans, the close) is identical to (a)'s; the mirror checks it
  at (a'1) and at (c), where every non-spun span's register targets and the close's request are unchanged. A piece
  whose (c) equals (a) is predicted identical in `.note`, `.mid`, `.human.mid`, `.ly`, `.mxl` and `.artefacts`, and is
  named.
- **SD's prelude C/1 and arch G/1000:** each outcome as M1.1 composed it and the prediction states it (S7.1 item 2).
  Any other outcome is a stop.

**Identical:**
- every file of I, R, X, CN, CS, C and V;
- N2's invention;
- B's non-spun bundles;
- every `.brief` and every `.formation`;
- the chromatic probe;
- `q1.py published`: 006 MOVES and every other bundle is IDENTICAL. 003 and 007 keep their refusals, and 007's three
  logs differ from `D:\q1\k12c` by checkout path only, as at K12c.

**The plan mirror** (A.0 R25). The mirror comes into the repo as `tools/research/nvoice_plan_mirror.py` (NEW, `# lawcheck: M008`
analysis marker), replacing the out-of-repo `serenda-wt\_prompts\nvoice_parts_tools\mirror_run.py`. Like that script it
is run from each tree with that tree's `src` and `tools` on the path. Per plan of the S0 population (82 plans):
- **Its plan line,** as `mirror_run.py` prints it today (stage reached, turns, textured spans, refusal; 82 plans, 78
  built, 4 refused at every stage K3-K9d). Predicted identical.
- **A NEW `lines` line** for every plan past the new `lines` stage (`nvoice_plan_read.STAGES` gains it): the door's
  windows per class (runner, principal), its departures and its residuals. A refusal at `lines` prints as the refusal.
  Predicted: 0 refusals at `lines` and 0 at fill 1 (the parallel D.solo refusal, moved from the render, S3.5).
- **Every census item's rows** (`census_nvoice_plans.measured`), written per artefact and diffed. The census CLI refuses
  a dirty draw path (`tools/research/nvoice_code_state.py:110-114`), so the uncommitted M1.2 tree is read through the mirror.
  The moving rows, declared by name:
  - `seat_clearance.yaml` (item (i)): every row at a window whose planned shift is non-zero, since `pair_seats` reads
    the door (A.0 R14). `tools/research/plan_census_seats.py` reads its planned root from the door too (`RunnerPlan.seat_midi`
    for `register_targets`, `:137, 150`), so a shifted window is never classed `mismatch` (`:118`);
  - `arch_bass_seats.yaml`: `legacy_seat` and `moves` at the bass-led SPIN bars with a non-zero shift (`pair_seats_at`
    reads the door);
  - `ladder.yaml`: the entry and rung counts, and only in a plan with a shifted window (A1's row);
  - every other row and artefact: identical.
  - Stop: a moved row outside these, or a `seat_clearance` row at a shifted window that does not move.
- **The mirror's own contract** asks for one confirming compose per genre whenever compose's plan prefix changes
  (`tools/research/nvoice_plan_read.py:12-14`). Q1's prelude Bb_1, praeludium G_4 and arch F_1007 serve: the mirror's `lines`
  counts for each equal the plan lines of its Q1 `.trace`.

**Stops:** a CN move, an undeclared difference, or a declared difference that does not appear.

### 8.2 The Q1 read, run by him

**His run.** At the gate the session hands him this command, to run in PowerShell from the checkout root
`D:\projects\serenda-wt\nvoice-parts`:

```
.venv\Scripts\python.exe tools\q1.py compose D:\q1\m1 N2,B,P,A,AA,I,X,CN,CS,C,V,S,P13,R,L,T,T5,K,SD --performed
```

**The BEFORE.**
- It is `D:\q1\k12c` while M1's base is `5234e80e6`.
- If the branch has been rebased, the BEFORE is his Q1 of the new base.
- If no such Q1 exists, he composes it with `--tree` on a checkout of that commit that has its own `.venv`. The main
  checkout serves only while its HEAD is the base (`git -C D:\projects\serenda rev-parse HEAD`):

  ```
  .venv\Scripts\python.exe tools\q1.py compose D:\q1\m1_before N2,B,P,A,AA,I,X,CN,CS,C,V,S,P13,R,L,T,T5,K,SD --tree D:\projects\serenda --performed
  ```

**The session's reads:**
1. It runs `q1.py diff <BEFORE> D:\q1\m1` and `q1.py published D:\q1\m1`.
2. It compares every moved `.note` with the reporter's prediction (S8.1).
3. A folder that holds `_q1_INVALID.txt` is never read (`tools/q1_diff.py`); he re-runs the compose.
4. It reads the plan mirror on the base tree and on the M1.2 tree (`tools/research/nvoice_plan_mirror.py`, S8.1), and the
   chromatic probe (`tools/research/probe_retrieved_chromatic.py`).

### 8.3 The named sites (re-anchored on the BEFORE; item 183)

- **Listener-named, and present:**
  - prelude Bb_3 bar 2;
  - Eb_23 bar 8;
  - arch C_1004 bars 8 and 21;
  - F_1007 bars 8 and 21;
  - Bb_1021's 10 members, at bars 8, 9 (two), 10 (two), 15, 16, 19, 22 and 26.
- **Reported beside them:** F_2 bars 9-10, Eb_23 bar 6.
- **Pedal members and the close,** predicted unmoved, since each is outside the plan: F_1007 b32, C_1004 b30
  (`beat_octaves`), C_1000 b34 and b36.
- **Gone since #0527:** prelude 1 bars 6 and 12-13, prelude 3 bar 14, toccata G_4 bar 5. The design commit rewrites
  the M1 row (`nvoice_parts.md:1791`) with the sites above.

### 8.4 The gate, in order

1. The reporter's layers are clean (S7.3-S7.4), and the prediction is written, SD's two outcomes included.
2. **Runtime** (A.0 R23): the 55 composes re-timed on the M1.2 tree, as one batch under the baseline's conditions and
   commands (S7.1 item 4). Stop: any compose above twice its own baseline.
3. His Q1 read and its diff (S8.2); the plan mirror, its confirming composes and the chromatic probe.
4. Targeted tests. Lawcheck; M008 on every new or edited module of the M1.2 tree, measured directly with
   `check_m008._statement_lines` (A.0 R26, S11). `validate.py`.
5. **E010:** `error_count` is 0 on every moved piece (each `.trace`'s FAULTS line). Bob never reads a piece that has
   an error.
6. **Measured beside the gate** (reported; E011 does not bind):
   - `metric_parallels` at the named sites, each cured, or residual with its protection;
   - per piece, over all 55 composes, arches included: the free-anchor share, the barline move ≤ 2 st and ≥ 8 st, the
     replay pairs (extended `probe_bar_repeats`) and the downbeat root rate;
   - `every_part_turn`, which stays `report`.
7. Bob (S8.5), then Chaz, who attributes by the layers.
8. **He re-auditions** (ruling item 3):
   - the moved N2 pieces and 006, B alone, in the WIP condition (unhumanised `.mid` forced to harpsichord), delivered to
     `d:\downloads\serenda\M1_figure_memory\`;
   - his verdict is an asynchronous veto;
   - 006's republish is his call;
   - the five praeludium prototypes he approved on 2026-09-29 are organ composes of seeds 1, 10, 12, 15 and 23, outside
     Q1. They move unheard, and he is told.
9. **Log, then commit and ff** under his standing instruction of 2026-09-30, "Build, commit and ff each stage".

### 8.5 Bob's read (his answer, revised 2026-09-30, item 184)

**13 pieces, 28 reads:**
- **The arches** carry all four of Q1's arch cells:
  - from N2: Bb_1021 (9/8), C_1000 (2/2, [2,3,-5,2,3]), C_1004 (3/8) and F_1007 (6/8);
  - from AA (the same composes as K's): F_1024 (3/4, [2,-2,-2,4,-5]), F_1019 (3/4, the 11-note cell) and Bb_1010
    (6/8).
- **The preludes:** Bb_1, Bb_3, Eb_23.
- **The praeludia:**
  - C_2, whose bars 22-23 exercise the leaping bass's cure;
  - G_4, which is in N2 and T5 (the same bytes). It is the praeludium with more than one statement a bar, the one
    where LINE plans later statements, and it migrates (turn b11-14).
- **006.**
- **How each is read:** blind, with the FORMATION line (`tools/bob_sheet.py`), beside its pre-stage piece from the
  BEFORE, under the same prompt. That makes 26 reads.
- **FIRST, two isolated reads of the pre-stage arch F_1007**, unchanged, to size his read-to-read variance. With its
  control read, that gives three reads of one surface.

**What counts as introduced:**
- **A partially moved piece** is judged per arrival (c15): a fault that touches a moved note's onset or sustain, and
  that the control does not name at the same bar and class.
- **A fully moved piece** is one with a moved note in at least half of its spun bars, read from the Q1 `.note` diff and
  never assumed (A.0 R17). It is judged per fault CLASS across the piece: a class the AFTER names and the control names
  nowhere. Chaz then checks each such class twice:
  - against the variance reads: a class that one variance read names and the other does not is a noise class;
  - against the layers: a noise class he cannot tie to a moved note is variance, and is reported. One he can tie is
    introduced.
- **An introduced fault ENDS the stage.** Inherited faults are reported and do not end it.
- **The other 42 moved composes** are not read by Bob.

### 8.6 The stages after M1, each its own stage, in this order: M1h, M2, M1w, M1c, M1p

*(His answer of 2026-10-01, item 197, put M1w and M1c between M1h and M1p, and M2 after M1h, item 198; the Q1 reads
below are the session's while his /goal delegation holds, item 199.)*

**M1h** (item 188). The held support receives its quality want. Before it, `_strong_beat_support` forwarded none
(`spun_gesture.py:318-326`), and M1 restated that as-is: its ranker `spun_support.support_ordered`, under the line
kernel, passed an empty want.
- **Prediction:** made at M1h's start, from the plan mirror, before any note moves (A.0 R30). It names the composes and
  windows that can move: the held-support windows whose want is non-empty and whose pick the want key changes (the key
  ranks under `owe_root`, `cons` and `clear`, and is empty on a triad, `spun_support.py:140-150`), plus L's re-solve of
  those windows' segments. Each moved note's one cause is the want.
- **Q1:** AFTER `D:\q1\m1h`, BEFORE `D:\q1\m1s` (M1-S's AFTER, while M1h's base is M1-S's commit).
- **Then:** E010; Bob, blind, reading each moved N2 piece (and 006, if it moves) beside its M1 piece; Chaz; his
  re-audition; log; commit.
- **As built (2026-10-01; design and probes `output/nvoice_parts/m1h/`).**
  - **The rule.** The held support's want is the window's quality tones (7th, dim/aug 5th: `WindowChord.quality_pcs`)
    its planned figure does not sound, over the whole window's runner notes, and each tone the support states leaves
    it: exactly the peer's rule and the suspension's plain path's, so a held-support strike and a suspension's plain
    strike are one function of one window. The leaping bass keeps its own rule, the window's full set, never shrunk
    (S4.2), untouched.
  - **The mechanism.** `spun_request.unstated_quality` is the formula's one home (L017): the peer's `peer_start` and
    the suspension's window step, which each wrote it inline, read it (byte-identical by construction), and so does
    the held support. The held support has its own state, `spun_support.SupportState(prev_pos, want)`, with
    `support_start` / `support_advance`; `support_ordered` reads `state.want`. `HeldState` (`held_start` /
    `held_advance`) is now the leaping bass's and the suspension's alone, its one field unchanged, so the leaping
    bass's state carries no value it never reads. The gesture adapter (`planner/spun_line_families.py`) begins and
    steps on `SupportState`. `_held_prefix` is unchanged: it cuts `support_key`'s first three terms (root owed,
    consonance, clearance), which never read the want, so the want stays a preference, the key's fourth term, and
    never enters L's protections. L changes no code: it ranks every node under its own state and keys the node on
    it, so where L departs from G its tie-break now reads the support's want.
  - **The prediction** (the plan mirror, `m1h/scratch/probe_want.py`, BEFORE the tree, AFTER the gesture adapter
    swapped, nothing else): **byte-inert on Q1.** Of the 57 spun Q1 composes, 55 plans build (C/1 violin_cello and
    G/1000 recorder_duo refuse before fill 2 on both sides, as they compose); 30 of their 1,615 principal windows are
    held-support windows, in 10 preludes; 4 carry a quality tone, and the figure sounds it in all 4, so the want is
    empty in 30 of 30. Three filters make it inert: the held support is rare (1.9% of principal windows, only in
    `prelude`); a quality tone is rare in its windows and the figure states it (S1.1b measured the same on the arch);
    and the want ranks under the pinned root, which 30 of the 36 held strikes owe. **Beyond Q1** (prelude seeds
    1-1000, praeludium 1-60, arch 1000-1059): 1,095 plans built, 1,115 held windows (all preludes'), 159 with a
    quality tone, **2 with a non-empty want** (prelude Bb_146 b22, C_643 b19), each losing on consonance, a key above
    the want; **0 G changes, 0 moved notes.**
  - **Q1** (run by the session under item 199, 2026-10-01): the 57 spun composes byte-identical to M1-S's
    (`output/nvoice_parts/m1h/proof` vs `m1/m1s/proof1`, 167/167 `.note`/`.mid`/`.trace`); `q1.py diff D:\q1\m1s
    D:\q1\m1h`: 2303 files identical, none differ; the plan mirror identical. Bob: nothing moved, nothing to read;
    the architectural read (the one home, the state split, L and the leaping bass untouched) is the session's.
  - **Tests:** `tests/spun_support_want_test.py` (the unstated set, its shrink, the order reaching for it, its rank
    under the prefix, the leaping bass's full set, the one home, L keying the state, each with its must-reject);
    `tests/spun_line_families_test.py` (`support_start` refuses a peer window). M008: `spun_support` 39 -> 50,
    `spun_request` 64 -> 66, `spun_peer` 21 -> 20.
  - **The gate with nothing moved:** no moved piece leaves Bob nothing to read (S1.1b's precedent, "nothing to hear;
    no audition"); Chaz reads the diff.

**M2** (item 198): as its `nvoice_parts.md` S10.2 row and build card state.

**M1w** (item 197, his option (a)). The second voice's weak-beat choices, redesigned beyond "Parallels only" (item 190):
designed and critiqued at its start (E001), from Bob's refusal of attempt 1 (S12.1) and S12's analysis (S12.6, L's weak
row, A.0 R37; S12.11 Q1's (a): the peer's weak-eighth order, the leaping bass's order, the hand-over join). Fill 2
only; the runner is untouched. Its own prediction, Q1 read (BEFORE = M2's AFTER), E010, Bob beside the BEFORE, Chaz,
log, commit.
- **As built (2026-10-01; design of record `output/nvoice_parts/m1w/design_c3.md` over `design_c.md` S2-S5, critique 2's
  probes folded in C3 S17).** LIVE: fill 2's dialogue peer (the arches, the preludes, B_006) is SOLVED once per
  span (S4.2 "M1w"): exact and lexicographic (a weighted sum in checker warnings since 2026-10-07, S4.2) over a
  skeleton (pinned / change / strong onsets) and its fill (R1-R4), chains of known successors last-first so a close
  reads its successor's first note (D013 hard across the seam, a cost since 2026-10-07), the metric class read at
  every grid point through the memo, the apex cap on an upper second voice (the `apex` term since 2026-10-07), BR's
  breath veto hard and its role preference priced, no second-voice onset over a breath's approach
  finer than the approach rhythm, and the change onset's "no melodic tritone" kept as the `tritone` tier (C3 S17).
  G walks the solved note first; L protects relative to it with per-row prefixes (S4.3) and items 13-14. The peer's
  rhythm thresholds are the figure currency's profile (`peer_rhythm_grammar.md` S6, ruling 2's condition met).
  BUILT, NOT ENABLED at M1w (live from design C, below, until 2026-11-25): the praeludium's drawn bass (a hull of 3 Bach
  keyboard-prelude bass models per piece, S4.2 "M1w"). Bob refused both blind preview reads (D_7, G_4, 2026-10-01:
  a bar-by-bar patchwork of three models' rhythms; contours re-fitted into see-saws), so under C3 S14's
  separability rule it was not stamped and EVERY praeludium kept BWV 850's every-beat bass; the machinery stayed,
  tested, for its own redesign (one model per span
  with its consecutive bars; a fit that cannot turn octaves into see-saws). The registration, gate and Q1 read are
  C3 S10 and S14, with BEFORE = BR.1's AFTER (BR landed between M2 and M1w).
- **The drawn bass, design C (2026-10-02, `output/nvoice_parts/bass/design_c.md`): LIVE** on every 2/4, 3/4 and 4/4
  praeludium until the praeludium's deletion, 2026-11-25 (6/8 kept 850's: under the floor). One hull model per run of leaping-bass bars (his ruling: acceptable
  against the quote gate), its slower units, the previous bar's rhythm restated at the model's own rate (stream 757);
  the bass solve's `seesaw` tier (S4.2 "M1w"). Q1 moved only C_2, F_5, G_4, D_1's bass tracks, 0 errors; Bob, blind,
  preferred it to 850's strike on D_7, G_4 and D_1 by a wide/clear margin.

**M1c** (item 197). Figure memory's carried statement, on top of M1w's second voice: S3.1-S3.3 are its design record,
S12 its analysis, `refs/snapshots/m1-carry-attempt1` (`7ce224cc`) its preserved attempt. Re-designed and critiqued at
its start, then gated like M1: its own prediction from the reporter's carry layers re-run on M1w's AFTER, its Q1 read
(BEFORE = M1w's AFTER), E010, Bob beside same-prompt controls, Chaz, his re-audition (ruling item 3), log, commit.

**M1p** (D1, 2026-09-30). Its own stage after M1c, whose CHORALE it needs, designed at its start (A.0 R18): S3.6 holds
its scope, its ruled conditions and the open issues its design stop must answer. It is gated like M1: its own
prediction and dark layers, its own Q1 read (AFTER `D:\q1\m1p`, BEFORE M1c's AFTER), E010, Bob beside same-prompt
controls from M1c's AFTER, Chaz, his re-audition, log, commit.

### 8.7 As run: the M1-S gate (2026-10-01)

S8.1-S8.5 are the gate as designed for attempt 1, whose carry moved every spun compose; attempt 1 ran it to Bob's read
(S12.1). M1-S lands without the carry (S10, item 197), so its declared moves are a3l's and its gate is this one
(`output/nvoice_parts/m1/m1s/spec.md`).

**The proof** (`output/nvoice_parts/m1/m1s/compare_a3l.py`, `proof*`): the M1-S tree composes every spun compose
byte-identical to the reporter's side layer a3l (`output/nvoice_parts/m1/m1_1/r33b_a3l`) in `.note` and `.mid`, and its
`.trace` is identical after the deleted `LINE` word (S7.5 "As built"); the non-spun composes are identical to the base.

**Declared moves** (against the BEFORE, `output/nvoice_parts/m1/runtime/base2`):
- **8 of the 55 spun `.note` move:** D_7 (A1's planned seat, S3.4) and F_1007, Bb_1010, F_1014, F_1015, Eb_1016,
  C_1018 and Bb_1021 (L's cures, S4.3), each with its `.mid`, `.human.mid`, `.ly`, `.mxl` and `.artefacts`.
- **Every spun `.trace`** gains the plan lines (S7.5), whether or not a note moved; the set summaries and logs move
  through their count lines.
- **The plan mirror** gains its `lines` line (S8.1's mirror prediction, with no `shifted` row outside the voice-led
  praeludia: on today's figure only the entry shifts).
- **Identical:** every other `.note`, and S8.1's "Identical" list, except that, unlike attempt 1's, 006's notes do not
  move.

**The gate, in order:**
1. E010: `error_count` 0 on every moved piece.
2. Bob on the 8 moved pieces, each beside its BEFORE, blind, same prompt and the FORMATION line: 16 reads. S8.5's
   rules decide what is introduced; a fault Bach writes, shown from the corpus, does not end the stage
   (`way_of_working.md` item 4).
3. Chaz, by the layers (a3l's features: the planned seat, the natural seam, the seeded veto, L).
4. Targeted tests; lawcheck; M008 measured directly on every new or edited module (S3.5's map); `validate.py`.
5. Rebase onto master.
6. **Q1, run by the session under his /goal delegation** (S10, item 199), its memory watched: AFTER `D:\q1\m1s`, BEFORE
   `D:\q1\m1s_before` (master `fa3099e6e`, the rebase base, composed by the session); `q1.py diff` and `q1.py published`; the plan mirror and the chromatic probe.
7. Log; commit; ff; rebase `maurice`.

S8.4's runtime batch and his re-audition are not steps of this gate (the spec's list).

**Results** (2026-10-01, session 127f4ebd):
- **Proof:** 167/167 files identical to a3l (`.note`, `.mid`; `.trace` after the `LINE` word); SD's C/1 and G/1000
  refuse with a3l's messages; the 13 non-spun composes identical to the base (25 files).
- **E010:** 0 errors on all 8 moved pieces.
- **Bob + Chaz** (`output/nvoice_parts/m1/m1s/bob/chaz.md`): PASS -- 0 introduced, 0 noise, 0 Bach-precedent; every
  AFTER fault inherited; FIT 0/8 on each side (the NOT FIT causes are S9 items 1 and 3's classes). 10 notes moved,
  no onset or duration. Cures he named in the BEFORE and no longer names: C_1018's b22 octaves; Bb_1021's b9 and
  b22 octaves and repeated notes; Bb_1010's b4 lower-voice repeated note; F_1014's b3 bare parallel fifths; F_1015's
  b3-4 bass seventh leap; F_1007's b21 octaves (named in 2 of its 4 BEFORE reads).
- **Tests:** 92 targeted files, 1578 passed; `validate.py` OK; lawcheck clean on the changed files bar
  `prelude_arch`'s pre-existing M009; M008 measured directly, every new or edited module within 80 / 30.
- **Q1** (`output/nvoice_parts/m1/m1s/q1_diff.txt`): exactly the declared moves -- 18 `.note` (the 8 pieces in
  every set that holds them: A, AA, K, N2, T), each byte-identical to the proof compose, with their `.mid`,
  `.human.mid`, `.ly`, `.mxl`, `.artefacts` and set logs; every other spun piece `.trace` only (006 included); 007's
  refusal logs by checkout path only; nothing else. `q1.py published`: 006 IDENTICAL; 004 and 005 MOVE on the
  BEFORE too (the subject lane's `fa3099e6e`), 003 and 007 refuse as before. The plan mirror's 82 plan lines
  identical to the base's `mirror_run.py` (0 refusals at `lines`); the chromatic probe identical.

## 9 · What the goal requires that this design does not address

1. **The second voice's line quality beyond the class.** Bob named the peer rocking in its lane, the stuck and
   re-struck upper voice, the bare fourths and the "different chord". L keeps G's line wherever no class member is
   cured, so these stay inherited: his answer 2026-09-30, "Parallels only" (item 190). A follow-on on the same line
   plan cures them once a Bach second-voice census exists (`understand/corpus.md` S4.3). *(Since 2026-10-01 that
   follow-on is a ruled stage, M1w, the second voice's weak-beat choices, before M1c: item 197, S8.6. M1w BUILT
   it as a solve per span over a skeleton and its fill on census C's R1-R4, S4.2 "M1w"; rocking is registered per
   piece, not priced: Bach's rocking is a per-movement character with no rule to price, `design_c3.md` S9.)*
2. **The shadowing Bob heard** in preludes Eb_5, Eb_23, Bb_3 and F_14. It is the D.sequence device's locked sixth
   (`spun_parallel`, #0329), a device choice, not a ranking (`understand/critic.md` C4).
3. **Chaz's root 2** (a harmony with no destination and no resolution contract) has NO owner. The arch's replays
   follow its harmony's period-5 cycle (IV vii iii vi ii), and an optimum over periodic harmony is periodic, so the
   chorale lowers them only in part and cannot end them while the harmony repeats.
4. **The arch's 3-bar swap clock** ("a schedule, not a dialogue") is `SPIN_SWAP_BARS`; changing it is an S1.B row,
   only by ruling.
5. **Forced echo:** a cell change at a hand-off is not forced (S5).
6. **N at or above 3.** The plan object is keyed by part and role, and every layer is fixed once planned (S4.5). KB3
   plans its secondaries as a third fill; `prelude_voices.md` S4.7's render-time re-request of the principal is
   REPLACED by the layering contract, not moved to plan time. M3 reuses the line kernel (no spun import). A3b's
   co-runner is a planned-line principal family.
7. **The held support's inert quality want** (`spun_gesture.py:321-326`): S1.1b says the want applies on every spun
   Form, and the held support never receives it. M1 restates it as-is, so each moved note keeps one cause. It is
   fixed RIGHT AFTER M1 as its own step, M1h, with its own Q1 read (his answer 2026-09-30, item 188). *(CLOSED at
   M1h, 2026-10-01: the held support wants the window's quality tones its figure did not sound, shrinking as it
   states them -- the peer's and the suspension's rule, from the one home `spun_request.unstated_quality`. Inert on
   Q1: no Q1 held-support window wants a tone its figure does not already sound (S8.6).)*
8. **Figure memory on the one-statement preludes.** One statement fills every statement-bearing window of seven N2
   preludes, 25 of Bb_3's 33 and 36 of 006's 43, so M1's LINE gives them the leash-admitted bar octave (and Bb_3's
   and 006's few two-statement windows their later statement) and the parallels cure. The freedom there is the
   opening member: M1p (item 191, S3.6).
9. **The one-statement arches** (C_1004 in N2; 9 of Q1's 25): eight move by octave only in M1, because the 08-05
   opening and the class and spacing rules leave their downbeat one voicing; F_1019's bass-led bars keep a second
   voicing (S3.3's per-cell table). Loosening the rest needs a fifth opening (D2) or a wider span, both decided at
   M1p's design stop.
10. **The hand-over approach and the arch's swap-bar joins** Bob named (`prelude_voices.md:2302`) are not reached. G
    keeps today's approach target (A.0 R20: retargeting it moved today's ranker line on today's figure, against item
    190), and the arch stamps no hand-over bars (`prelude_arch.py:397-399`). A registered column counts the
    approaches whose target lies more than an octave from the planned first runner note (A-M13). Inherited.
11. **RUB** (a runner note a semitone from the root against the bass) is not a cost in M1 (A.0 R13): it had no Bach
    rate, and as a tie-break it flipped approved choices. M1.0 F8 measures Bach's rate as context for a follow-on.

## 10 · His answers

- **2026-09-30, at the design stop (session 69d086f5):**
  - **Carry model: "Both, by texture"** (item 169). The arch carries the shape over a voice-led chorale; preludes and
    praeludia carry the line.
  - **Second voice: "Parallels only"** (item 190). M1-S cures the metric class and keeps the ranker's line elsewhere.
  - **Held want: "Right after M1"** (item 188). Step M1h.
- **2026-09-30, at the fold (session 2f58626d):**
  - **D1: "Stage it as M1p"** (item 191). M1 ships the one-statement preludes with the octave choice and the parallels
    cure only; right after M1 and M1h (since 2026-10-01: after M1c, item 197), M1p gives them the arch's CHORALE reading, opening on the third or a PERFECT
    fifth under #0415's owed conditions. It revises item 169 for those pieces and bends 07-13 there. Asked with the
    synthesis's count ("7 of 8"); measured, Bb_3 is one-statement too, so all eight N2 preludes and 006 are in (he is
    told).
  - **Bob's gate: "13 pieces, 28 reads"** (item 184, revised; S8.5).
  - **His delegation:** finish M1, then the whole lane; "Build, commit and ff each stage"; then /goal: "continue
    unattended as far as possible ... unlimited permissions, including to commit, merge, ff, prune. If you need
    musical opinion, ask Bob. Make sensible decisions yourself." He still runs Q1 (the session hands him the command).
- **Queued for M1p's design stop:** D2 (fifth openings in the arch's chorale), asked only if M1p's design wants them;
  whether the praeludium's approved `fifth` becomes `perfect_fifth` (C_2 opens bar 2 on vii's diminished fifth, which
  his ear approved on 2026-09-29).
- **2026-10-01, after Bob refused attempt 1 (session 127f4ebd):**
  - **The M1 fork: "Land without the carry (Recommended)"** (`nvoice_parts.md` S10.6 item 197). M1 lands as M1-S, the
    planning architecture and L's parallels cure on TODAY's figure (S0); then a stage that redesigns the second
    voice's weak-beat choices beyond "Parallels only" (M1w); then figure memory, the carry, on top of it (M1c); M1p
    after M1c. Attempt 2 (S12) is closed, not built.
  - **M2: "Forbid (09-28 stands)"** (item 198). Migration stays forbidden in the praeludium (`prelude_voices.md` S9,
    2026-09-28 item 4); the "Keep migration" answer at the leaping-bass session's start (2026-09-29) is superseded,
    scoped to that session.
  - **/goal** (item 199): "continue unattended as far as possible ... unlimited permissions, including to commit,
    merge, ff, prune. if you need musical opinion, ask Bob. Make sensible decisions yourself." Under it the session
    runs M1's Q1 itself (S8.7).

## 11 · Risks and hard stops

- **M1.0 misses a prior** (F1 does not reproduce the pilot's 11 rows on `m1_pilot`, or F4 the archive's report) -> stop
  (S2.1). **F3's rule fails** (Bach's own-hand carry is not the smaller) -> a design stop before M1.1 builds S3.1's
  carry across gaps.
- **The plan-time restatement misses** ((a0) does not reproduce a window of `D:\q1\k12c`) -> stop and diagnose; never
  freeze.
- **(b0) differs from (a0)** on any praeludium row -> stop (A.0 R15).
- **A layer moves a note outside its prediction** -> stop: an (a') move that begins outside its listed onsets, or in
  any other span (S7.3, A.0 R28), or (b') ≠ (b).
- **One of S7.4's registered stops fires** -> stop.
- **A moved `.note` in the Q1 compose differs from S8.1's prediction,** or a note outside the spun spans moves -> stop.
- **SD's C/1 or G/1000 ends otherwise than M1.1 predicted** -> stop (S7.1 item 2).
- **The chorale reads a cell badly** -> Bob names it in a moved arch: end the stage. S8.5 reads every one of Q1's arch
  cells.
- **Runtime** (A.0 R23).
  - Before either pass is wired, S7.1 item 4 times L's forward pass (Bb_1010, F_1020, Eb_1006, Bb_8, Bb_1021, 006) and
    the runner plan's (Bb_1021, F_14, Bb_22, G_4, Bb_3). A pass above its piece's compose baseline is over budget: a
    design stop, and a smaller EXACT formulation stated as the domain (L: D_2, then D_1, S4.3; the runner: S3.1).
    Never a local repair window.
  - At M1.2, any of the 55 composes above twice its own baseline -> stop (`output/nvoice_parts/m1/runtime_baseline.md`,
    S7.1's batch, re-timed under the same conditions at S8.4 step 2).
- **Where S3.3's per-cell table leaves the arch one downbeat voicing,** the downbeat is today's statement at a chosen
  octave, so Bob may hear no change there -> reported, not a stop (S9 item 9).
- **M008** (A.0 R26), measured on the M1.2 commit tree, every new or edited module, directly with
  `check_m008._statement_lines`: a green lawcheck proves nothing for a new module (CLAUDE.md, Testing).
  - At the cap: `tracer_pipeline.py` 80, `device_schedule_plan_tree.py` 80, `domain_plan.py` 80.
  - Near it: `spun_cell` 78, `spun_peer` 76, `spun_gesture` 75, `nvoice_plan_read` 75, `prelude_arch` 72 (fill 1, the
    echo stamp's call and `_trace_turns` moved: about 75).
  - `planner/texture_preset_load.py` 46 takes `figure_carry`, `opening_members` with its refusal rows, and `handoffs`
    with its realisability table: 25-30 statements more before R19's cut (`critique2/probes/m008_extra.py`). Its split
    is planned: `planner/texture_preset_carry.py` (NEW) parses the three keys, and the loader calls it.
  - Any module over 80 or function over 30: split before continuing, measured directly.
  - *As built:* the commit tree's counts are S3.5's map. The preset loader's split was built as planned
    (`texture_preset_carry`, attempt 1); at M1-S, without the carry keys, it is `texture_preset_handoffs` (18), and
    M008 split the kernel and fill 2 further than the design named.
- **Walk seats or lanes move under A1's planned seat** -> declared per piece ((a'1), (b)). A lane refusal on a piece
  that composes today is a stop.
- **The runner plan or the line plan refuses (L030) a piece that composes today** -> stop. Predicted: 0 refusals.
- **A published bundle other than 006 moves, or a CN file moves** -> stop.
- **The archive is deleted before `weak_attacks.yaml` reproduces its report** -> not allowed (S7.6).
- **Few cures** -> reported, not a stop. E011 does not bind; Bob's sentence is the spec.
- **Any other failed prediction, or a surprise** -> stop (`way_of_working.md`).

## 12 · Attempt 2 (after Bob's refusal of attempt 1)

**Status: CLOSED, NOT BUILT (2026-10-01).** His answer to the fork, "Land without the carry (Recommended)" (S10),
superseded attempt 2's premise -- repair the carried statement inside M1 -- so nothing below was built or composed. M1
landed as M1-S (header, S0, S8.7). This section stays as the ANALYSIS M1c restarts from: Chaz's attribution of
the refusal, the four causes, R34-R40 and the predicted outcome are M1c's input, never its decisions (M1c re-designs
on top of M1w's second voice, and R37, L's weak row, is M1w's input too). Attempt 1's code is
`refs/snapshots/m1-carry-attempt1` (`7ce224cc`).

*(The text as written at the design stop:)* This is the coordinator's revision of the carried statement after Bob
refused attempt 1. It decides four rules (A.0 R34-R37) and moves the class into the gate per arrival (R38). It then
shows that the fourth cause lies outside the ruled layering (R39), and stops at his question Q1 (S12.11). Nothing is
built or composed before his answer.

The tree in `D:\projects\serenda-wt\nvoice-parts` was then attempt 1: layer (c), converted, uncommitted, with no layer
switch (since M1-S, the tree is a3l; attempt 1 is the snapshot ref above). Its compose path was the M1 path; the old
path is `output/nvoice_parts/m1/runtime/base2`.

Evidence:
- Chaz's attribution, `output/nvoice_parts/m1/bob/chaz.md`;
- the four analyses in `output/nvoice_parts/m1/attempt2/` (`chorale_bass.md`, `register.md`, `replay.md`, `class.md`),
  with their probes in `scratch/`;
- the coordinator's two probes beside them: `scratch/coord_inst_chords.py`, and `scratch/coord_replay_chord_sim.py`
  with its `.out`.

### 12.1 · The refusal

Bob read attempt 1 blind (S8.5): 13 moved pieces, each beside its BEFORE under the same prompt, plus two variance reads
of the pre-stage F_1007, 28 reads in all. FIT / NOT FIT moved on no piece: G_4 alone is FIT, on both sides. Chaz
(`chaz.md`, log `workflow/completed/20261001-065026401895_*`) traced every INTRODUCED fault to layer (b), the carried
statement. L (layer c) and a1 introduced none. The introduced faults:
- **C_1000.** Fault 6: CHORALE's bass-led second statements put a seventh in the bass, strike minor ninths (b8, b13,
  b27), rise a seventh at the barline, stack fourths (b7, b9, b14, b19) and set a suspension against its own
  resolution. This is S11's registered stop, "the chorale reads a cell badly". Fault 8 is the gap between the hands.
  Fault 4 is the bass tritone B2-F2 at b24>25.
- **Bb_1010:** parallels at b12, b13, b20, b22, new members that L left residual.
- **G_4:** octaves at b16; a bounce at b18 (weak).
- **Eb_5:** the bass at G1/F1 in b18.
- **D_7:** "bars 30 and 21 = bar 6".
- **Bb_22:** "bars 5-6 repeat bars 2-3".

The carry also cured faults Bob had named in the BEFORE:
- Bb_1021's nine parallels and its opening restart;
- F_1007's b2, b3 and b21 parallels;
- F_1019 b8 and F_1024 b7, octaves and left-hand replays;
- C_1000's unsupported 6/4 at b1/b4;
- 006's b19>20 maj7 leap;
- D_7's b29>30 maj7 leap and its C#6 ninth over B2.

The stage ended there.

### 12.2 · Verdict

- **Chaz's four causes, re-analysed:** three are faults of fill 1 and get one rule each; the fourth is not a fill-1
  fault.
  1. **C_1000 (Chaz cause 1).** R16's class rule is the wrong invariant for a LEAPT ornament. **R34** gives a leapt
     ornament its licence instead of its class. 117 bass-led bars of the nine cell-C arches return to base2, note for
     note. Nothing else moves.
  2. **Eb_5 b18 (Chaz cause 4), re-attributed.** The low notes are the parallel SHADOW's, not the runner's tail. The
     shadow is the one second voice whose octave nothing plans. **R35:** a shadow-principal bar admits shift 0 only.
     Eb_5 b18-19, Bb_15 b21-24 and C_17 b16 return to base2.
  3. **D_7 b30 and Bb_22 b6 (Chaz cause 3).** Fill 1 remembers one window, so a returning chord replays its
     statement. **R36** adds a relative replay rule over the SAME chord, judged on the sounding statement and made
     exact by branch-and-bound in fill 1's solver. Seven bars in four LINE pieces return to their pre-stage
     statement. D_7's leap cure is given up (decided); 006's is kept.
  4. **The class (Chaz cause 2: Bb_1010, G_4 b16).** The carry re-ranks G, and G's own fault classes land at new
     arrivals. L is exact, so these members are proven uncurable under Bob-grounded protections, and fill 1 may not
     read fill 2. C_1000's fault 4 and G_4's fault 5 come from the same mechanism. **R39.**
- **One L change on its own grounds (R37).** L's weak row stops protecting the LEAP half of `melodic`, and the window
  apex is guarded. It reaches S8.3's listener-named C_1004 b8 and b21 and F_1007 b8, which attempt 1 left residual and
  Bob named again.
- **The class enters the gate per arrival, at plan level (R38).** Attempt 1 pooled it, 117 -> 107, and that hid
  Bb_1010 6 -> 8.
- **Predicted outcome.** With R34-R37 built, three Bob-named introduced faults stay: Bb_1010's parallels, G_4 b16 (and
  b18), and C_1000 b24>25. R38 fires on 10 pieces.
  - By `way_of_working.md`, a named fault that is neither Bach's nor inherited ends the change. Bach writes the class
    at 0.66 per 100 bars and the arches redraw it at 11.89, so no precedent can be shown.
  - Attempt 2 as designed is therefore refused before it is built: a design stop, and his Q1.
- **Not re-proposed (#0415):**
  - no bare ban on replaying a bar: R36 is decline-only against an in-process reference;
  - no seat move: R35 only withholds a shift;
  - no cell bent outside the ruled CHORALE: R34 un-bends cell C, whose bass-led statement 2 sounds its literal +2 +3.

### 12.3 · Cause 1: CHORALE's bass-led statements (C_1000) -- A.0 R34

**Root** (`chorale_bass.md`).
- CHORALE keeps every ornament off the chord in every voicing (`spun_runner_chorale.py:90`, `_admits`; R16).
- Cell C [2,3,-5,2,3] read from the root has two strands, root and third, and one ornament, the sixth. The sixth is
  LEAPT: in by +3, out by -5.
- In a bass-led window the lowest strand is the texture's bass. Every later voicing that `_voicings` admits, other
  than the home voicing and the 1-5-8 that R16 refuses, puts the sixth a m7, M9, m9 or P4 over that bass. The one
  consonant respacing is (third, fifth), with the leapt note on the root. That is today's statement, and R16 refuses it.
- R31 then refuses s2 = s1, and VL takes the cheapest illegitimate voicing left: the bass a fourth down. Every
  fault-6 event follows from that, and so do fault 8's gaps.
- The s1 pin is not a cause. The rising seventh is the lowered s2 bass returning to the pinned root.

**The rule** (refines S3.3's "the class" and R16).
- Each ornament note of the SHAPE is STEPPED or LEAPT. It is leapt when the motion into it AND the motion out of it
  each exceed one diatonic step, read cyclically as the tie rule reads it. One step is the corpus boundary,
  `LEAP_OR_STEP_SEMITONES = 2`.
- In every voicing:
  - **a stepped ornament** lands on a non-chord tone of the window's chord, as built;
  - **a leapt ornament** lands on a chord tone of the window's chord. Off the chord, it lies a third or a sixth (3, 4,
    8 or 9 semitones, by class) above the voicing's lowest strand, or at the interval class the home voicing gives it
    over the home's lowest strand;
  - **doubling** is counted over the SOUNDING positions: the strands, plus every ornament that lands on a chord tone.
    So the 1-5-8 bass reading of [2,3,-5,2,3] is still refused, because its leapt +3 doubles the root.
- Completeness, spacing, the tritone, the runner opening, R31 and the extreme filter are unchanged.
- **Home:** `planner/spun_runner_chorale.py`. `Shape` gains a per-note leapt flag; `_admits` gets the licence clause
  and doubling over sounding positions. The consonance set {3rd, 6th} is module-private.

**Grounding.**
- **Leapt notes are chord tones.** In Bach's preludes a note leapt into and out of is a chord tone in 15662 of 16585
  cases (.944). A step-bounded note is one in 15799 of 23312 (.678) (`realizer/spun_cell.py:24-26`, #0404).
- **Inside one harmony the bass holds.** This was read from canonical.db read-only, because data/mined holds no
  within-window statistic:
  - BWV 846 keeps one bass in 25 of 25 harmony windows of two or more statement slots, and restates the half-bar
    literally in 32 of 32 one-harmony bars;
  - BWV 847 keeps one bass in 24 of 24, and is literal in 23 of 24;
  - Bach never puts a six-four, or any new bass, under a harmony's second statement.
- **Across the barline,** on the cell-C bass-led barlines (79):

  | | (b) | R34 |
  |---|---|---|
  | sixths and sevenths | 49 | 8 (octave-displaced steps on the Eb arches, inherited from base2) |
  | steps | 16 | 52 |
  | thirds | 14 | - |
  | same-pitch-class octaves (ii to IV) | - | 14 |
  | holds | - | 5 |

  Bach holds same-root strands across the barline .89 in the pilot and .91 in CARRY (F1, statistic 12).

**Prediction.** Confirmed at plan level on all 25 arches (`scratch/cb_probe.py`, which reproduces r33b_c's runner in
base mode, 9 of 9 pieces) and by one compose of C_1000 (`scratch/c1000_f1/`).
- **Every bass-led later statement of a cell-C arch becomes the one licensed voicing:** (third, fifth) with the root,
  base2's own, a 6/3. Both hands return to base2 note for note in these bars:

  | Arch | Bass-led bars | Count |
  |---|---|---|
  | C_1000 | 7-9, 13-15, 19-21, 25-27 | 12 |
  | C_1002, C_1005, C_1008, C_1017 | 8-10, 14-16, 20-22, 26-28 | 12 each |
  | C_1003, Eb_1011 | 8-10, 14-16, 20-22, 26-29 | 13 each |
  | C_1013 | 7-9, 13-15, 19-21, 25-27, 31-33 | 15 |
  | Eb_1006 | 8-10, 14-16, 20-22, 26-28, 32-35 | 16 |

- **Nothing else moves:** the other 16 arches stay put, F_1019's (root, fifth) included (it is admitted, at a
  sixth), and so do every upper bar and every prelude and praeludium.
- **The C_1000 compose:**
  - It equals base2 in those 12 bars and attempt 1 in the other 18.
  - The checker gives 0 errors and attempt 1's 3 warnings.
  - Faults 6 and 8 are gone. Fault 4 stays: it is not this cause (S12.7).
- **The class:**
  - C_1002 goes 2 -> 1: the b22 member that (b) made is gone.
  - C_1003 goes 0 -> 1: its b28 member G4/C3 -> B4/E3 is base2's own, inherited.

**What it keeps.**
- Every cure in S12.1, since none lies in a cell-C bass-led bar: C_1000's 6/4 and its b12, b18, b22 and b23 cures
  stay.
- The rules: R17 and R28 (the s1 pin) are unchanged. R31 still binds, and s2 never equals s1 on any of the 25 arches,
  with no plan refused. R1's extreme filter stays, and R13, R32 and R33 are untouched.

**Build owes:**
- **Must-reject fixtures:** the m9 (fifth, third), the seventh (fifth, root), the ninth (third, root) and the 1-5-8.
  Must-admit: (third, fifth) with the root, and F_1019's (root, fifth).
- **Test rename:** `check_the_class_rule_refuses_the_one_five_eight_bass_reading` becomes the doubling clause.
- **Docs:**
  - S3.3: the class rule; row "C foundation", whose later voicings become (2,4) only; and the "Declared, new" bullet,
    which loses cell C's (4,7) and (4,9);
  - `vocabulary.md:243-244`, "Ornament".

### 12.4 · Cause 4: Eb_5 bar 18, the shadow -- A.0 R35

**Root** (`register.md`). **Chaz misread the trace.**
- `plan b18 w1 LINE tail-1` is the right hand's own tail: D4-F4, MIDI 62-65, inside [53, 84].
- The left hand's 38 31 29 31 is the SHADOW, from fill 2's G layer.
- The shadow (`realizer/spun_parallel.py`) takes a diatonic sixth below each struck runner note. `_seam_shift`
  (l.65-91) picks the octave within -2..+2 of the runner, nearest its OWN previous note. `_seat_shadow` (l.112-130)
  clamps the result into the hard compass [29, 65]. It reads neither `seat.base_pos` nor `seat.lane`.
- Every other second voice sits on a lane that the register plan re-solves against the planned, shifted runner root
  (A1; `spun_support.py:98,122`, `spun_suspension.py:120`, `spun_peer_rank.py:56,163`, `spun_leapbass.py:98`).
- **So in a shadow span the bar's shift is an unplanned octave move of the second voice.**
  - In the base at b18, the shadow wanted D2, the end of b17, but the window stopped at D3.
  - The -1 shift moved the window an octave down, and the shadow continued its falling line: D2 G1 F1 G1, then A#1 at
    b19.
  - The b18 lanes are [43, 49].
- **The same mechanism elsewhere:**
  - Bb_15 b21 (-1): the left hand sits at 36-43 over b21-24, against 48-55 in the base;
  - C_17 b16 (+1): 60 57 64, against a [42, 48] lane.

**The rule** (refines S3.2 "The shift is the BAR's" and R14).
- **A bar's shift is admitted only where the register plan seats every voice the shift moves.**
- The shadow's octave follows the runner and reads no lane. So a bar of a span whose principal material is `shadow`
  (`PRINCIPAL_BY_FAMILY[family][1] == "shadow"`, the test `runner_windows` already makes) admits shift 0 only.
- **Home:** `planner/figure_register_trajectory.admitted_shifts`, the one statement (A007). `BarSeat` carries the fact
  from `plan_bar_seats`, which reads `spec.figure_family`.
- The shadow span stays planned and its seams stay priced (A-M10); its later statements keep their anchors.

**Chaz's tessitura floor is refused.**
- It never touches Eb_5 b18, whose tail is in the right hand.
- As a rule on runner notes, it would refuse 13 chosen arch -1 windows and G_4 b12, F_1024 b7 among them, and F_1024 b7
  is a cure that must stay.
- It is #0244's planning-floor seat, twice refused, reached by another route.

**Grounding.** The population is canonical.db read-only: the preferred prelude movements of BWV 846-893, 924-943 and
999, 69 movements and 3,002 bars.
- **A visit below F2 is common.** The bar's lowest bass note is below F2 in 11.3% of bars, and never below B1 (35).
- **Living below F2 is rare.** The bar MEAN is below F2 in 5 bars (0.2%), and never in two bars running.
- Ours has no precedent: Eb_5 b18 reaches F1 (29) with a bar mean of 32, and Bb_15 b21-22 have bar means of 36 and 39.
  The ruling #v1_5 OD-C applies: "lines visit below F2, they do not live there".

**Prediction** (plan level, confirmed by the analyst's probe, which patches `line_nodes` in one process and edits no
`src/`):
- **Eb_5:** v0 b18 returns to A#5 F5 D#5 F5 D5 F5 D#5 F5, v1 b18 to D3 G2 F2 G2, and v1 b19's beat 1 to A#2. The trace
  reads `plan b18 w0 LINE root+0`, `w1 tail+0`. Eb_5 then differs from base2 only at v0 b23 (`third-1`).
- **Bb_15:** v0 b21 returns to 81 79 81 75 81 84, and v1 b21-24 to 48, 51, 53, 55.
- **C_17:** b16 returns in both hands, so the piece equals base2.
- **F_10:** b16 admits -1 but chose 0, so nothing moves.
- **Every other Q1 compose is unchanged:** only 4 of the 1,456 runner bars are shadow bars that admit a shift.
- **What it gives up:** the carry's right-hand seam smoothing in shadow spans (Eb_5 b17>18 +10 and b18>19 -10; Bb_15
  b21>22 -12; C_17 b16>17 +12). Each is base behaviour, and Bob named none of them.

**What it keeps.**
- **The cures.** Every one sits on an arch, dialogue or leaping-bass bar, never on a shadow bar.
- **The rules:**
  - R13 and R14 hold: candidates at each admitted shift, the shift per bar;
  - R15 holds: no praeludium shadow bar admits a shift;
  - R17 holds: CHORALE has no shadow;
  - R31-R33 are untouched.
- **Must-reject fixture:** a shadow bar on two leash seats gives `(0,)`; a dialogue bar on the same seat gives
  `(-1, 0)`.
- **Docs owed:** S3.2 ("The shift is the BAR's", "The shadow") and the `admitted_shifts` docstring.

**Registered stop (decided; the analyst's Q2).** The ascend lift's leash admits three bass candidates a whole bar
under F2: F_2 v1 b10 and b11 at -1 (33-40, 34-41), and C_12 v1 b12 at -1 (35-45). None is chosen today.
- If attempt 2 chooses any of them, that is a surprise and a stop.
- No rule is added now: none binds, and a floor there is the refused seat.

### 12.5 · Cause 3: the carry's new replays (D_7 b30, Bb_22 b6) -- A.0 R36

**Root** (`replay.md` S1).
- A runner bar is a function of its chord, seat and shift, member and anchors. Two bars on one chord and one seat
  therefore share one candidate set.
- LINE's SEAM and CHORALE's VL choose inside that set with a memory of one window (`spun_runner_line.py:56`; the
  Viterbi state holds two statements). Where the approach repeats, the argmin repeats.
- The carry only chooses WHICH bars coincide (#0415's finding).
- **The census, base2 -> attempt 1, sounding, per statement at its position:**
  - instances went 1411 -> 1371: 65 gone, 25 new;
  - all 25 new are in LINE pieces: 006 1, G_4 1, D_7 2, Bb_1 4, F_14 3, Bb_15 6, Bb_21 1, Bb_22 7;
  - the arches have none.
- **A count cannot see either named fault:**
  - D_7 holds 26 -> 26 pairs;
  - Bb_22 goes 2 -> 1;
  - so an instance has to be the statement at its position, judged one at a time.

**The coordinator's finding: the named replays are the same-chord ones.** Of the 25 new instances, 9 start in windows
over the SAME chord in both bars (`scratch/coord_inst_chords.py`, read from attempt 1's traces):
- D_7 b6/b30 and b21/b30, B minor (b21 sits in A, b30 in D);
- Bb_1 b5/b17 (Bb), b13/b23, and v1 b9/b11;
- Bb_15 b2/b4 and b2/b7;
- Bb_22 v1 b3/b6 (Eb).

Both of Bob's introduced replays are among them. 006's b17/b19 is not: b17's second window is F#m and b19's is A, and
Chaz classed that replay as inherited.

**Grounding.**
- **Bach replays a runner across chords:** CARRY has 71 runner literal pairs in 1393 bars, the pilot 6 in 201.
- **He never replays it on a returning chord.** #0415's census (`workflow/findings/archive/0415-*.md:105-111`) took bar
  pairs whose downbeat chord agrees in root and quality: 5 of 161 are replayed note for note, all 5 in BWV 846, whose
  replays are planned. The other 19 motion preludes are **0 of 120**.
- **The same-chord replay is the one that replays the whole texture.** G follows an identical runner on an identical
  chord, so D_7 b30 = b6 = b21 in both hands. Across chords the bass differs.

**The rule (R36).**
- **The instance.** An INSTANCE of a runner part is (X, Y, p): two bars X and Y whose statements at position p
  (counted from the barline; a statement belongs to the window it starts in) satisfy two conditions:
  1. they SOUND the same notes: the same onset from the statement start, MIDI and duration, as fill 1's
     `window_notes(..., sounding=True)` builds them (raw, snap, weave);
  2. they start in windows over the same chord: the slot's `root_pc` and `chord_pcs`.
- **The constraint.** A part's finished line holds no instance that its REFERENCE line lacks.
- **The reference** is the pre-stage statement per window, built in-process by fill 1's own geometry (`rotation`,
  `first_anchor`, `node_raw`, `window_notes`):
  - on a praeludium row, (b0)'s (member, shift);
  - elsewhere, row[0] at shift 0;
  - later statements in today's rotation order, and develop windows marching.
- **It is decline-only.** It forbids none of the reference's own instances and forces no pre-stage bar to change. It is
  therefore not #0415's bare ban.
- **It is judged on the SOUNDING statement** (R33's lesson):
  - Bb_22's v1 b3/b6 exists only in the sounding notes: the raw frontier on that part is 0;
  - a raw judge reverts C_24 b18 for a collision that does not sound.

**Exactness: a branch-and-bound in fill 1's solver.** The relation is global; partners lie up to 24 bars apart.
- **What fails:**
  - no Viterbi state holds it affordably: the frontier reaches 10^8.1 on Bb_22 v0;
  - a state-free filter against the fixed reference is inexact, because the partner is itself a choice. In the
    any-chord form it refused chosen voicings on Bb_1021, C_1023 and Eb_1012 and left their v0 with no path;
  - a post-solve assert only refuses.
- **Home:** `planner/spun_runner_solve.py` gains a best-first search over `solve`. The relation and the reference live
  in one new module, `planner/spun_runner_replay.py`, called from `spun_runner_plan._part`.
- **The search:**
  1. Solve.
  2. Build the finished line's sounding statements.
  3. If an instance is new against the reference, take the earliest (by Y, then X, then p). Branch on the choices
     that make its two windows' sounding notes. The disjunction is expanded node by node: Y's window's nodes first,
     then X's.
  4. Re-solve each child with `solve` over its restricted nodes, and pop the cheapest child (ties go to the earlier
     branch).
- **Why it is exact:** the first child whose line holds no new instance is the exact optimum of the unchanged
  objective under the rule.
- **Why it is not a repair layer:** it is an exact search over a stated constraint inside one part's plan. It edits
  nothing after the solve and reads no other part.
- **The assert (L030):** wherever the search branches, the reference must be a path of the mode's own domain.
  Predicted: the search branches only on LINE parts, where the reference is the shift-0 candidate in today's order.

**The D_7 b30 trade, decided.** At D_7 b30 fill 1 has two sounding candidates (`replay.md` S3):
- third+0, attempt 1's choice, which equals b6 and b21;
- fifth+0, base2's, which carries the b29>30 maj7 G4->F#5 and the C#6 ninth over B2.

The cure and the introduced fault are one choice. **The replay goes, and the leap returns:**
1. **The gate.** The replay is introduced (Bob's AFTER) and the leap is inherited (Bob's BEFORE). Only an introduced
   fault ends a stage.
2. **Bach.** Same-chord runner replays are 0 of 120. Barline moves of 8 st or more are 133 of 1338.
3. **The approved programme.** fifth+0 at b30 is (b0)'s own opening, on R13's list of develop-bar fifth openings
   (D_7 b30), which his ear approved on 2026-09-29.

A third candidate there needs opening-member freedom (M1p) or #0415's cell variation, not M1.

**006 b19 keeps its cure.** Its new instance is cross-chord, so the rule does not see it.

**Prediction vs attempt 1.**
- **The method:** `scratch/coord_replay_chord_sim.py` on all 55 Q1 plans, RAW, in the filter form. That form is exact
  here, because every partner is unmoved. For Bb_22, the sounding census plus `replay.md` S3: only two orders exist.
- **Every move reverts to the pre-stage statement:**
  - **D_7:** v0 b30 to fifth+0, and the leaping bass follows. b30 = b1 = b4 = b32 again, the reference's own
    cross-chord instances; Bob's BEFORE control named b4 = b1 alone.
  - **Bb_1:** v0 b1 (+1 -> 0), b5 (-1 -> 0) and b23 (-1 -> 0), and v1 b9 (+1 -> 0). The second voice follows, the b24
    shadow included, so Bb_1 is predicted identical to base2.
  - **Bb_15:** v0 b2 (-1 -> 0). With R35, Bb_15 is identical to base2.
  - **Bb_22:** v1 b6's s2/s3 return to base2's order, [G2, A#1]. b6 then matches b3 on 4 of 13 onset-pitch pairs, as
    before, and Bob's "b5-6 = b2-3" is gone.
- **After the rule:** 0 new same-chord instances on any part.
- **Unchanged vs attempt 1:**
  - 006 b19, where the leap cure is kept;
  - G_4 b9, F_14 b25 and Bb_21 b2;
  - Bb_22 v0 b15-16, where the cure stands: D6 is used twice, not three times;
  - every arch: the frontier is 0 on every arch part;
  - every other piece.
- **Cures lost, each inherited (Bob's BEFORE):**
  - D_7's b29>30 maj7 and its C#6 ninth;
  - Bb_1's b23 octave displacement (control item 4);
  - Bb_1's single apex moves back to b5 (letter-only).

**What it keeps.**
- **R13:** the candidates are unchanged; only paths are refused.
- **R14:** whole-bar reverts keep one shift per bar.
- **R15:** (b0) = (a0) is untouched, and D_7 b30 returns to (b0)'s own choice.
- **R31:** no arch part branches.
- **R32:** D_7 b30's fifth is (b0)'s, a perfect fifth over B.
- **R33:** L re-plans on the reverted runner.

**Docs owed:** S3.1 "Solver" and S3.2 "Hard rules".

### 12.6 · L's weak row: the leap half of `melodic` -- A.0 R37

**Root** (`class.md` S2).
- The peer's weak key is `(tier, melodic, clear, rub, ...)` (`spun_peer_rank.py:179`). `melodic` is 0 for a 2nd or a
  3rd and 1 for a repeat or a 4th or more (`:31`).
- The adapter protects the weak row's `tier` and `melodic` as edge keys and `clear` and `rub` as state-free keys
  (`spun_line_families.py:59-62`).
- `melodic` sits in the prefix only because `metric_parallels.md` S2.3's lexicographic same-safety scan needed a TUPLE
  prefix to reach `clear` (#0264) and `rub` (C30). S4.3 item 3 now compares key by key, so that need is gone.
- c9 (`understand/c2.md:427-428`; S4.3 "Registered, not guarded") lists leaps beyond a fourth and re-strikes as
  registered, not guarded. Item 3 contradicts c9 on both.

**The rule.** On the peer's weak row, L protects `melodic`'s REPEAT half: L's note repeats only where G's does. It no
longer protects the leap half. `tier`, `clear` and `rub` stay.
- **Exception:** at the onset that follows G's window apex (item 7's note), `melodic` stays whole.
- The exception rests on c10: "do not make the apex fall away" (`understand/c2.md:429`; Bob, F_1019 b9, "the Bb5 apex
  now falls away at once", `_archive/beat-parallels/chaz_c2.md:526`). Item 7 keeps the apex note itself. A leap away
  from it at the next onset is the fault Bob named.
- **Home:** the weak row's protection list in `spun_line_families.py`. The kernel's closed protection names
  (`common/domain_line_plan.LINE_BLOCKS`) gain the repeat half's name.

**Grounding.**
- **Bach** (prel2fig, 716 bars, M1.0 F4's reader). The configuration: the slower voice's previous attack is a perfect,
  and the faster voice steps before its next attack (n = 110).

  | Next motion | Share |
  |---|---|
  | contrary step | .527 |
  | leap of a 4th or more | .173 |
  | same-direction third | .118 |
  | same-direction step into the same perfect | .109 |
  | repeat | 0 of 110 |

- **Ours** (the arches): no leaps at any layer. A same-direction step into the same perfect runs .267 at (a'3), .474 at
  (b) and .404 at (c).
- So Bach leaps where ours steps in parallel. The repeat half stays protected: Bach does not repeat there, and Bob
  names re-strikes in the Bb_1010, F_1007 and Bb_22 controls.

**Prediction.** The base is the single-note cures on attempt 1's plans (`class_cure_probe.py`). L is exact, so its
optimum cures at least these. The exact list is registered from `plan_read` before any compose (S12.9).
- **The cures:**
  - the analyst's 12 leap cures, less 3 that leave the window apex and are now refused by the exception (Bb_1010 b20,
    F_1007 b10, C_1023 b10), give **9**;
  - they are prelude Eb_7 b15, and arches C_1004 b8 and b21, F_1007 b8, Eb_1012 b16, F_1015 b8 and b33, F_1019 b9, and
    F_1020 b21;
  - C_1004 b8 and b21 and F_1007 b8 are S8.3's listener-named sites, and Bob named them again in attempt 1's AFTER.
- **Per piece:**
  - C_1004 2 -> 0;
  - F_1007 5 -> 4 (b27's cascade may make it 3);
  - Eb_1012 4 -> 3;
  - F_1020 7 -> 6;
  - F_1015, F_1019 and Eb_7 lose their listed members.
- **The moved notes:** a treble peer dropping a fourth at a weak eighth in a bass-led window.

**What it keeps.**
- **The cures:** L moves no runner note. An instance G lacks is L-only and refused by item 8, so no cured member
  returns.
- **The closed mechanisms:**
  - c1 and c2 keep consonance on every row, independent of the prefix, so C2's mechanism 1 stays closed;
  - item 8 keeps the relocations out, so mechanism 2 stays closed.
- **R33:** the spelling-neutrality filter is unchanged. On these single-key major arches X = {}.

**Risk for Bob.** The peer's new fourth-leaps could be heard as the "upper line wriggling", F_1007's stable class. They
are listed beside the read.

**Docs owed:** S4.3 item 3's table row "peer, weak" and the "Registered, not guarded" bullet, plus
`metric_parallels.md` S2.3's note on the tuple prefix.

### 12.7 · Cause 2: the class, and why attempt 2 stops -- A.0 R39

**Root** (`class.md` S1, S3). The carry is blind to the class by construction, so it REDRAWS the class rather than
raising it.
- On the arches, (b) made 36 new members and removed 36: 88 -> 88, and 77 at (c). On LINE it made 1 (G_4).
- The per-piece risers and the fallers are one coin:
  - risers: Bb_1010 6 -> 8, F_1007 3 -> 5, C_1023 4 -> 7, C_1017 2 -> 4, Eb_1011 1 -> 3, C_1002 1 -> 2, G_4 0 -> 1;
  - fallers: Bb_1021 10 -> 4, and 11 others.
  - Bb_1021's cure is the other side of that same coin.
- **The shape.** 22 of the 28 new residual members have one shape: both voices step the same way between consecutive
  subdivision points, from a perfect.
  - The runner's step is the cell's own: in (2,-4,4,-5,4) every group's last eighth steps down.
  - The peer's step is G's weak-eighth order (`spun_peer_rank.py:179`), where `persist` ranks ahead of contrary and
    `cons`.
  - The carry changes only the pitch at t1.
- **Both notes are G's.** 35 of the 37 new members arrive off the downbeat, with both notes chosen by G.
- **L cannot cure them.** L is exact, so a residual is proven uncurable under its protections:
  - 17 of the 28 have no single-protection cure at all;
  - Bob's Bb_1010 b12 and b13 survive every principled L change; b12 is blocked only by item 8's reach (S12.11 Q4);
  - G_4 b16 survives too: its cure, D2, fails the leaping bass's `move`/`floor` and its apex.

**Not a fill-1 fault.**
- Fill 1 runs inside the planner (`prelude_arch.py:401`, `device_schedule_stamps.py:72`), before
  `attach_register_plan` (`driver.py:338`).
- It holds the root pins and the peer's rhythm, but no lane and no second-voice pitch. The lane's A1 row reads fill 1's
  own seat.
- To price the class in fill 1 it would have to simulate G and L. Re-planning fill 1 from fill 2 is refused by the
  layering contract (A.3; the 2026-06-23 ruling). A cap in generation would only add L030 refusals.

**The same mechanism outside the class.**
- **C_1000 fault 4.** b24 is an upper bar, which R34 leaves alone.
  - Under the carried b23 (third-1) and b24 statements, G's peer re-ranks from b23 on (b23 A2 G2 A2 C3, against
    base2's A2 B2 C3 D3). At b24 it runs D3 E3 F3 D3 C3 B2 into its own runner's pinned F2 at b25; base2 ran D2 E2 F2
    G2 B2 C3 into it.
  - This is a hand-over join, S9 item 10's inherited gap (`chorale_bass.md`: "it is not this cause").
- **G_4 fault 5.** Under the b17-18 octave move, the leaping bass at b18 plays A3 A2 A3 A2, against base A3 E3 A2 E3.
  - That is x-y-x-y. L guards it only relative to G, and G made it.

**So attempt 2 stops at design.** With R34-R37 built, these introduced faults remain, all Bob-named:
- Bb_1010: b12, b13, b20 and b22;
- G_4: b16, and b18 (weak);
- C_1000: b24>25.

R38 fires on about 24 members in L's view, plus 2 at spun->pedal seams, in 10 pieces:

| Piece | Members (bars) |
|---|---|
| G_4 | b16 |
| C_1002 | b11 |
| F_1007 | b10, b13, b27 |
| Bb_1010 | b12, b13, b20, b22 |
| Eb_1011 | b18, plus the b30 seam |
| Eb_1012 | b15, b23 |
| C_1017 | b11, b13 |
| F_1020 | b7, b25, b29, b32 |
| Bb_1021 | b25, b27, b29 |
| C_1023 | b10, b24, b25, plus the b26 seam |

The list is `class.md` S1's table less R34's and R37's cures. It is re-read per arrival against the BEFORE at
registration.

No Bach precedent can be shown: Bach writes the class at 0.66 per 100 bars. Under `way_of_working.md`, each named fault
ends the change. The revision therefore ends here, with his Q1 (S12.11).

### 12.8 · The combined prediction (the 57 spun composes)

This holds if his Q1 keeps the carry (answer (a) or (b)). The 57 are the 55 composes plus SD's C/1 and G/1000.

| Composes | vs attempt 1 | vs base |
|---|---|---|
| arches C_1000, C_1002, C_1003, C_1005, C_1008, C_1013, C_1017, Eb_1006, Eb_1011 | the bass-led bars of S12.3 return to base2, both hands (R34) | moved: the upper bars |
| prelude Eb_5 | v0 b18, v1 b18, v1 b19 beat 1 (R35) | moved: v0 b23 |
| prelude C_17 | b16 (R35) | IDENTICAL |
| prelude Bb_15 | v0 b2 (R36); v0 b21, v1 b21-24 (R35) | IDENTICAL |
| prelude Bb_1 | v0 b1, b5, b23; v1 b9; the second voice and the b24 shadow that followed them (R36) | IDENTICAL |
| praeludium D_7 | v0 b30 and its leaping bass (R36) | moved: v1 b17 (a1) |
| prelude Bb_22 | v1 b6, the s2/s3 order (R36) | moved: v0 b15, b16 |
| prelude Eb_7 | the peer at b15 (R37) | moved (NEW) |
| arches C_1004, F_1007, Eb_1012, F_1015, F_1019, F_1020 | L at C_1004 b8 and b21; F_1007 b8; Eb_1012 b16; F_1015 b8 and b33; F_1019 b9; F_1020 b21 (R37), each with its segment re-solved | moved |
| 006, G_4, F_14, Bb_21, C_24; arches F_1001, Bb_1009, Bb_1010, F_1014, Eb_1016, C_1018, Bb_1021, Bb_1022, C_1023, F_1024 | identical | moved, as attempt 1 |
| praeludia C_2, F_5, G_3, G_8, G_1, SD D/1; preludes F_2, Bb_3, Bb_4, Bb_8, C_9, F_10, C_12, Eb_13, Eb_16, F_19, Bb_20, Eb_23 | identical | IDENTICAL |
| SD C/1, G/1000 | the same refusal | the same refusal |

The counts:
- **vs attempt 1:** 22 composes move and 33 are identical;
- **vs base:** 34 move and 21 are identical;
- **R37's exact list** also covers any further cure it finds on the cell-C arches' new runner. It is registered at plan
  level before any compose.

**If his answer is (c)** (no carry), this table is void. Fill 1 becomes the reference, and R34-R36 have no work. R37
and R38 apply over today's runner, and the prediction is re-registered from the plan mirror.

### 12.9 · The gate

1. **Plan level, before any compose.** One process per plan (`tools/research/nvoice_plan_read.plan_read`), registered in a
   prediction file first:
   - **Fill 1's moves vs attempt 1 per piece**, exactly S12.8. Every moved bar is a revert to the pre-stage
     statement, except R37's second-voice notes.
   - **R36's sounding, same-chord census:** 0 new instances on every part. The search branches on exactly D_7 v0, Bb_1
     v0 and v1, Bb_15 v0 and Bb_22 v1, and every other part solves once.
   - **R37's departures and cures** per piece.
   - **R38** per piece.
   - **Any difference is a stop.**
2. **R38, the class gate: a stop before Bob.** On every moved piece, per arrival, a residual member is INTRODUCED when
   all of these hold:
   - it is fill 2's `Residual.member` (sounding pitches; the checker's address);
   - its arrival onset holds a note the stage moved;
   - the BEFORE's Q1 `.note`, read by the checker's own `find_pair_metric_parallels`, has no member at the same arrival
     and voice pair.

   This is Chaz's revert test per instance. It moves no note. It is predicted to FIRE on S12.7's 10 pieces, which is
   why S12.11's Q1 comes first.
3. **Runtime** (R23): every compose stays under twice its baseline, R36's search included.
4. **Checks:** targeted tests and their must-reject fixtures (S12.3-S12.6); lawcheck; M008 measured directly on every
   edited or new module (`spun_runner_solve`, `spun_runner_replay`, `spun_runner_chorale`,
   `figure_register_trajectory`, `spun_line_families`); `validate.py`.
5. **His Q1 run** (S8.2): `q1.py diff` against the BEFORE, `q1.py published`, the plan mirror, and the chromatic
   probe.
6. **E010:** `error_count` is 0 on every moved piece.
7. **Measured beside the gate:**
   - R36's census on the Q1 `.note`: 0 new same-chord instances;
   - the class per piece and per arrival;
   - S8.3's named sites;
   - no shadow bar whose mean lies below F2 two bars running.
8. **Bob,** blind, each AFTER beside its BEFORE under the same prompt (R40): 24 pieces, 48 reads.
   - **The 13 of attempt 1, less Bb_1,** which is identical to its BEFORE: C_1004, Bb_22, F_1019, 006, F_1024, Eb_5,
     G_4, D_7, Bb_1021, C_1000, Bb_1010, F_1007.
   - **Every piece attempt 2 newly moves that Bob has not read:**
     - R34's C_1002, C_1003, C_1005, C_1008, C_1013, C_1017, Eb_1006 and Eb_1011;
     - R37's Eb_7, Eb_1012, F_1015 and F_1020.
   - Bb_15 and C_17 return to base and are not read. F_1007's two attempt-1 variance reads stand.
   - **Chaz** then attributes each fault by cause (R34-R37, the redraw) with the revert test (S8.5, `chaz.md`
     "Method"). An introduced fault ENDS the stage; an inherited one is reported. A Bach precedent, SHOWN, overrides.
9. **The end of the gate:** his re-audition (S8.4 item 8), the log, then commit and ff under his standing
   instruction.

### 12.10 · Hard stops

- A fill-1 move outside S12.8, or a predicted revert that does not equal the pre-stage statement.
- **R36:**
  - the search branches on a part outside the five, or refuses (L030);
  - the reference is not a path where the search branches;
  - a new same-chord instance appears in the Q1 `.note` census (a collision that spelling makes and fill 1 cannot
    see).
- **R35:** a shadow bar admits a shift; a shadow bar's mean lies below F2 two bars running; one of the three latent
  ascend-bass seats is chosen.
- **R34:** an arch plan refuses; an upper bar of a cell-C arch moves; an arch other than the nine moves.
- **R37:** a departure falls outside the registered list, or a leap leaves G's window apex.
- **R38** fires on a piece or member outside S12.7's list.
- SD's C/1 or G/1000 ends otherwise than in its refusal.
- E010 above 0 on any moved piece.
- The second recompose, or any surprise (`way_of_working.md`).

### 12.11 · His questions

**Q1 (gates attempt 2): the redraw.**
- **The problem.** The carry moves runner notes. The second voice is today's ranker line (R20; his "Parallels only",
  item 190), re-ranked under those notes, so its own faults land in new places:
  - about 24 metric-parallel members in 10 pieces, which L provably cannot cure;
  - C_1000's b24>25 bass tritone and G_4's b18 bounce.
- Bob names these as introduced, so the carry cannot pass while the second voice is today's. Which does he want?
- **(a) Fix the second voice first, at source,** as its own stage before the carry composes:
  - the peer's weak-eighth order: Bach steps into the same perfect .11, ours .40-.47, and it is the shape of 22 of the
    28;
  - the leaping bass's order (G_4 b16 and b18);
  - the hand-over join (C_1000; S9 item 10).

  It moves the second voice in every piece that has one, under its own Bob gate. R34-R37 are then built with the carry
  on the new G.
- **(b) Count a redraw as inherited.** A new instance of a fault class that the same piece's BEFORE already carries
  would not end the stage, and Chaz would report each piece's net.
  - R38 then reads per class.
  - It clears Bb_1010 and the unread arches.
  - It does not clear G_4 b16, because G_4's BEFORE has no member, nor C_1000's tritone unless its BEFORE has one.
- **(c) Land M1 without the carry.** M1 would be the plan object, G's three declared changes and L with R37, over
  today's runner (layer a3l: class 109, 9 departures, unread by Bob). The carry waits for (a).
  - It gives up the carry's cures: Bb_1021's nine, F_1007's, F_1019 b8, F_1024 b7 and 006's leap.
- Only (c) unblocks M1 on its own. (a) needs its stage to find the cures; (b) leaves G_4 and C_1000.
- **The coordinator recommends (a).** The carry exposed these faults, it did not make them. (a) is Bach-grounded and
  improves every piece's class whether or not the carry lands. (b) ships a coin flip, and (c) defers his item 169.
- **His answer (2026-10-01, at the fork as put to him): "Land without the carry (Recommended)"** (S10; `nvoice_parts.md`
  S10.6 item 197). It joins (c) and (a) in sequence: M1 lands now over today's runner (as built, layer a3l WITHOUT
  R37, which was attempt 2's and is not built: M1-S), then (a)'s second-voice stage, M1w, then the carry on its new
  line, M1c. (b) is not taken. Q2-Q4 below stay recorded for M1c and M1w.

**Not gating; recorded for his convenience:**
- **Q2 (`chorale_bass.md`).** R34 restores today's bass-led statement 2, a 6/3 with the bass moving a third. Bach's
  pattern holds the bass and restates literally (846 32 of 32; 847 23 of 24). That would need R31 to yield where a
  window's first voicing is its only licensed one. Does he want the 846 hold, as a later declared move?
- **Q3 (`register.md` Q1).** Should the shadow be seated on its lane, with its octave priced against |m - lane| +
  |m - prev| (#0331)? It moves today's notes in every piece with a shadow, so it would be its own stage. It would then
  let the carry shift a shadow span again.
- **Q4 (`class.md` Q2).** In compound metre, item 8's "two beats" is a whole 6/8 bar, while Bob's evidence is at most
  one compound beat. Narrowing that reach frees only Bb_1010 b12. It is a reach decision, not analysis.

## Appendix A · The fold's decisions

The four writers' decision tables follow (A.1 runner, A.2 second voice, A.3 plan object, A.4 gate), after the
coordinator's decisions (A.0): R1-R12 reconcile the first fold's writers, R13-R30 decide critique round 2
(`output/nvoice_parts/m1/fold2/DECISIONS.md` holds their full text). `nvoice_parts.md` S10.6 items 169-196 point into
these tables.

### A.0 · The coordinator's decisions

**Status at M1-S (2026-10-01).** R2, R13, R15, R16, R17, R19's `figure_carry` half, R31 and R32 bind the carried
statement: NOT BUILT, the design record of M1c. R14 is built in its seat half (the shift per bar on the bar's
`BarSeat`, and every reader of the figure seat on the door's planned seat) over today's figure, where only the voice-led
entry shifts. R34-R40 are attempt 2's: CLOSED, not built, M1c's input (R37 is M1w's input too). R4, R5, R10 and R18
are M1p's. Every other decision is built as written. A.1's rows on LINE and CHORALE are M1c's in the same way.

| # | Point | Decision, with its reason |
|---|---|---|
| R1 | What A1 reads: the planned runner EXTREME (the synthesis, the gate draft) or the planned SEAT root (the runner and plan drafts) | **The planned seat root, shift included** (S3.4). A1's arithmetic is seat against root (`support_seat.py:93-98`); an extreme read would move lanes on today's figure for a cause other than the carry and re-open S1.3's measured rule. The runner bounds its own extreme within today's envelope, so the proof keeps its meaning. Layer (a'1) is "A1 on the planned seat": it moves walk seats or lanes only where a planned shift is non-zero (today: the `voice_led` praeludia) |
| R2 | CHORALE's octave shift: always 0 or leash-admitted | **Leash-admitted, as LINE** (per bar, R14). Where one downbeat voicing remains the octave is the chorale's only downbeat choice; at shift 0 a one-statement arch would be byte-identical |
| R3 | The stop "any diminished or augmented fifth at a runner opening" against the praeludium's approved entry (C_2 bar 2, vii's diminished fifth, approved by his ear 2026-09-29) | **"No altered-fifth opening beyond (a0)'s"**: zero outside the praeludium; on the praeludium none the approved entry does not already make. CHORALE refuses an altered fifth by rule. The praeludium's `perfect_fifth` is his, at M1p's design stop |
| R4 | The peer's root-first key at a fifth opening: built inert in M1 or with M1p | **Built with M1p**, scoped to a pinned onset whose planned opening member is a fifth (S4.2 change 5, specified there ONCE). No inert production code reaches master (item 179's lesson) |
| R5 | M1p's scope | **By regime (S3.1): all eight N2 preludes (Bb_3 included), 006, and every other set's one-statement prelude**; F_14 and Bb_22 (9/8, multi-statement) stay LINE. Detail at M1p's design stop (R18) |
| R6 | (b') as a layer or an assert | **Computed and asserted equal to (b)**: with G's veto seeded, CLASS-off L is G. A departure is a stop naming the excluding edge |
| R7 | The span starts whose spelled close can move under natural pitches | (SUPERSEDED by R21: 22 exposed starts, not 6.) 6 distinct starts, 10 compose items |
| R8 | M1.0 F5's clause "an absolute veto would be Bach-safe" | **Dropped.** Decision 5 is "priced, never vetoed"; F5 is context for S4.3 item 8 only |
| R9 | Where the render's trace lines travel | (SUPERSEDED by R24: the one route the plan writer verified against the code.) `SpunEmit(notes, lines)` |
| R10 | A dark M1p side layer in M1.1 | (SUPERSEDED by R19: no M1p scaffolding in M1; it needs the key R4 builds only at M1p.) |
| R11 | When the Tier-1 edits land | **With M1.2**, where the behaviour changes. Two edits describe TODAY's behaviour and land with the design commit: `vocabulary.md:203-209`'s "never snap" and `planner_authority_rejected.md:213-218` (the pedal walk's `low_seat` is the ruled exception) |
| R12 | Bob's variance reads | Two isolated reads of pre-stage F_1007 first, then the 26 paired reads |
| R13 | LINE's candidates and cost (round 2's FATAL: the kept-rung envelope excluded 16 of 32 approved develop-bar fifth openings) | **LINE generalises the approved entry programme.** A window's first statement: exactly the approved candidates (each member of its row at each leash-admitted shift, built by `spun_bar.bar_raw_figure`, develop windows included; members by exact offset). Later statements of a state window: today's kept rungs, today's order first; develop windows march. Cost: the approved integer sum `1000 * SEAM + 10 * member + 1 * shift` over every statement seam of the part (gaps included); ties to candidate order. **RUB and HOME dropped** from both modes (no Bach rate; they flipped approved ties); the approved fifth rule across joined rows only |
| R14 | The shift's unit, and who reads the seat | **Per BAR** (the leash and `BarSeat` are per bar); a tail window takes the bar's seat and shift. Every reader of the figure seat (`pair_seats`, `pair_seats_at`, `register_later_windows`, `runner_roots`) reads the door: one source |
| R15 | Reproducing the approved praeludium | **Layer (b0)**: LINE restricted to the approved rows and objective, asserted EQUAL to (a0) on every praeludium; (b) lists every moved praeludium bar with one reason (later statement, runner-below bar, gap seam) |
| R16 | CHORALE's bass-led readings (1-5-8 arpeggios, the vii bass tritone) | **A voicing keeps every note's CLASS**: strands on chord tones, ornaments never on a chord tone. The arch's freedom is stated per cell and role (S3.3) |
| R17 | CHORALE's branches no arch reaches | **Built only as the Q1 arches need them**; tail, develop, relief and half-bar branches are M1p's |
| R18 | M1p's detail | **Designed at its own start** (E001): FM S3.6 holds its scope, ruled conditions and the open issues its design stop must answer |
| R19 | M1p scaffolding | **None in M1**: `figure_carry` is one value per preset; the regime split, `perfect_fifth` and the side layer are M1p's |
| R20 | G's change 4 (the hand-over approach retarget) | **Dropped**: on today's figure it moved today's ranker line, against item 190. A registered column instead. G has three declared changes in M1, matching (a'1)-(a'3) |
| R21 | The natural-seam exposure | **22 exposed starts** (round 2's probe over single-span blocks), listed in S4.2. M1.1 measured 21: "Bb_1 b22" does not exist (Bb_1's shadow starts at b24, its close diatonic) |
| R22 | The shadow's octave joint at a carrier swap | Reads the plan's previous note of the SAME PART (its own last runner note at a swap) |
| R23 | Runtime | All 55 spun composes timed once on the base tree (a baseline batch, not Q1); stop above twice a compose's own baseline; L's forward pass first on the deepest histories (Bb_1010, F_1020, Eb_1006) plus Bb_8, Bb_1021, 006 |
| R24 | The trace route | One route from `render_spun_span` to `SpanTally`, verified against the code (S6, S7.5) |
| R25 | The mirror's declared move | A `lines` stage line per plan with its counts; the census rows A1's seat read moves are declared by name |
| R26 | The M1.1 tree | Holds both implementations until M1.2's conversion; M008 measured on the M1.2 tree, every edited or new module |
| R27 | Echo | Marked by CELL IDENTITY (the same drawn cell and rhythm), whatever the role or voicing |
| R28 | Registered stops | Held-unresolved: any pooled rise; (a') moves begin only at listed onsets and may cascade to the span's end; D013 covers spun->close seams; "runner opening" and "barline opening" defined |
| R29 | M1.0 | F1 reproduces the pilot on `m1_pilot`; F6 and F8 are context; F3's rule reads Bach alone; "ours" is the M1.1 reporter's |
| R30 | Decided at M1.1's or M1h's start | SD C/1 and G/1000's outcome (composed at M1.1, stated before Q1); M1h's prediction (from the mirror). The archive's five-window diagnosis is dropped: (a0) must reproduce every `D:\q1\k12c` window |
| R31 | M1.1's design stop at layer b: on the 9/8 arches (Bb_1021, C_1023, Eb_1012) CHORALE's extreme filter leaves two admissible later voicings for three statements, so "no two of three share a voicing" refuses | **CHORALE's rule is "no two CONSECUTIVE statements share a voicing"** (A-B-A admitted); the hard-literal-loop ban stays. Grounds: 846, the pattern regime's reference, restates its pattern inside the bar; the checker's hard loop needs three copies; Bob's "circles in place" named identical consecutive statements. The extreme filter stays (relaxing it breaks A1's seat-to-root proof, R1). LINE keeps the three-statement rule (its kept rungs give three). Bob reads Bb_1021 |
| R32 | M1.1's registered stop at layer b: LINE opened praeludium G_4 bar 4 (vii, a develop window) on its DIMINISHED fifth, where (a0) and (b0) open on the third; the full objective's inner march seams broke the tie the approved barline-only objective gave to the third | **No NEW altered-fifth opening**: a window-first fifth that sounds a diminished or augmented fifth over the root is a LINE candidate only where (b0) opens that bar on it at that shift (S3.2). Grounds: `planner_authority.md` S12.6 refuses the flattened fifth as an opening; his ear approved the praeludium's own (C_2 b2), so those stay; S7.4 item 2 registered exactly this. A blanket `perfect_fifth` would strike the approved openings ((b0) != (a0)); pricing a develop window's barline seams only would revise S3.2's continuity measure for one bar's sake |
| R33 | M1.1 layer (c): L judged NATURAL pitches while the checker judges the SPELLED surface; it moved two notes of 006 bar 29 to "cure" a natural fifth that sounds as an augmented fifth, and a natural diminished fifth with a raised upper note (a sounding perfect) would be invisible to it | **L judges the sounding surface** (S4.3 "The sounding surface"): fixed notes and kept G notes at their G-spelled pitches (`spell_lines` over the planned span); a departure only where it is spelling-neutral (S4.3's four clauses: candidate and G's note outside X(s) = the slot's raised set plus what G's own spelling raises there; G's previous note outside R; no whole-step-below a raisable next note), so it sounds natural and re-spells nothing (two shorter rules were refuted by fixtures before any Q1 piece met them); a post-solve re-spelling assert (L030). `MemberRef` holds sounding pitches, and the trace prints them (S7.5). Spelling is joint and context-dependent (suppression across voices, augmented-second reverts, a fixpoint), so it cannot be a per-candidate function; the neutrality rule makes the per-candidate view exact and the assert proves it |
| R34 | Attempt 2, Chaz cause 1 (Bob, C_1000 faults 6 and 8; S11's "the chorale reads a cell badly"): under R16 every bass-led later voicing of cell C puts its leapt sixth a m7/M9/m9/P4 over the bass, and R31 then takes the bass a fourth down | **A leapt ornament keeps its licence, not its class** (S12.3; refines R16). A stepped ornament stays off the chord. A leapt one lands on a chord tone, or off the chord a third or sixth over the voicing's lowest strand (or at the home's own interval class). Doubling is counted over sounding positions, so the 1-5-8 stays refused. Grounds: leapt notes are chord tones .944 against stepped .678 (#0404); 846 and 847 keep one bass inside a harmony (25/25, 24/24). Home: `spun_runner_chorale._admits` plus a leapt flag on `Shape`. 117 bass-led bars of the nine cell-C arches return to base2, confirmed on 25 arches and one compose; nothing else moves. C_1000 fault 4 is not this cause (R39) |
| R35 | Attempt 2, Chaz cause 4 (Bob, Eb_5 b18 "G1 and F1"), attributed by Chaz to LINE's tail | **Re-attributed to the parallel SHADOW** (S12.4). Its octave reads no seat or lane, so a runner shift moves it unplanned. **A bar admits a shift only where the register plan seats every voice the shift moves:** a shadow-principal bar admits 0 (`admitted_shifts`; the fact rides on `BarSeat`; refines R14). Chaz's tessitura floor is refused: it misses b18 (the tail is the right hand's), refuses F_1024 b7's cure, and is #0244's seat. Bach: a bar mean below F2 in 0.2% of bars, never two running. Eb_5 b18-19, Bb_15 b21-24 and C_17 b16 return to base. The latent ascend-bass seats (F_2 v1 b10-11, C_12 v1 b12) are a registered stop, not a rule |
| R36 | Attempt 2, Chaz cause 3 (Bob, D_7 "bars 30 and 21 = bar 6", Bb_22 "bars 5-6 repeat bars 2-3"); `replay.md` advised against a relative replay rule, because at D_7 b30 and 006 b19 the replay and the leap cure are one choice | **The relative SAME-CHORD replay rule, exact by branch-and-bound in fill 1's solver** (S12.5). It refuses any instance the in-process pre-stage reference lacks. An instance is the same SOUNDING statement at the same position over the same chord (slot root and chord pcs). Grounds: Bach replays a runner across chords (71/1393) but never on a returning chord outside 846 (0/120, #0415). Both named replays are same-chord; 006's is cross-chord and was judged inherited, so 006 keeps its cure. **D_7 b30's trade, decided:** the replay goes and the inherited maj7 leap returns. Reasons: only the introduced fault ends the stage; Bach; fifth+0 is (b0)'s ear-approved opening. It moves D_7 b30, Bb_1 v0 b1/b5/b23 and v1 b9, Bb_15 b2, and Bb_22 v1 b6, each back to its pre-stage statement. It is decline-only, so not #0415's bare ban. Homes: `spun_runner_solve` (the search) and `spun_runner_replay` (NEW: the relation and the reference). **REPEALED by item 204 ("Accept as Bach's"), M1c design A2 S3: not built; D_7 b30 keeps its cure** |
| R37 | Attempt 2, the class's one principled L change (`class.md` (c)) | **L's weak row protects `melodic`'s REPEAT half only, except at the onset after G's window apex, where it stays whole** (S12.6). Reasons for releasing the leap half: it entered the prefix as a tuple artifact of `metric_parallels.md` S2.3; c9 registers leaps and does not guard them; Bach leaps .173 in that configuration and ours never does. The repeat half stays: Bach 0/110, and Bob names restrikes. The apex exception is c10, Bob's F_1019 b9 "the apex now falls away at once"; it withdraws 3 of the analyst's 12 cures. Reaches S8.3's C_1004 b8 and b21 and F_1007 b8. Home: `spun_line_families.py`'s weak row |
| R38 | How the class enters the gate. Attempt 1 registered it pooled (117 -> 107), which hid Bb_1010 6 -> 8 and G_4 0 -> 1 | **Per arrival, at plan level, a stop before Bob** (S12.9 step 2). A residual member at an arrival the stage moved, with no BEFORE member at that arrival and voice pair (the checker's own detector on the BEFORE's `.note`), is INTRODUCED. This is Chaz's revert test per instance, and it moves no note. Chosen over a per-piece count, which lets a redraw trade a new fault for an old cure. Under Q1 (b) it would read per class |
| R39 | Attempt 2, Chaz cause 2 (Bob, Bb_1010 b12/13/20/22, G_4 b16) and its siblings (C_1000 fault 4, G_4 fault 5) | **Not a fill-1 fault, and not curable inside the ruled layering** (S12.7). The carry re-ranks G, and G's classes land at new arrivals (arches: 36 new and 36 gone). L is exact, so these members are proven uncurable under its protections. Fill 1 cannot price the class without reading fill 2, which the layering contract refuses. With R34-R37 built, Bob-named introduced faults remain and R38 fires on 10 pieces. **Design stop:** nothing is built or composed before his Q1 (S12.11: (a) fix G at source first, recommended; (b) count a redraw as inherited; (c) land M1 without the carry) |
| R41 | M1c's CHORALE design stop (2026-10-02): under R34 four cell-A arches (1012, 1018, 1021, 1023) left a window ONE licensed voicing; his ruling: "give the bass more shapes" -- widen the licence, not the 846 literal-repeat exemption, not `rotation` | **A leapt ornament the home puts a diatonic step above or below its lowest strand is licensed at the same step, same side, from any voicing's lowest strand, at EITHER size; the forced restatement is refused (R31 binds everywhere).** Grounds: Bach's leapt non-chord tones a step from their stream's low are m2 and M2 alike (over 56/90 of 146, under 39/58 of 97; `output/nvoice_parts/m1c/chorale/leapt_over_low.out`). Every arch then plans. Home: `spun_runner_chorale._admits` |
| R42 | Bob's read of CHORALE with R41 on the arch (2026-10-02, five arches blind + a Bach calibration) | **REFUSED: the arch keeps `figure_carry: rotation`; CHORALE stays built and unwired.** AFTER NOT FIT on C_1000, Bb_1021, C_1018, F_1015; Bb_1010 worse; BEFORE better 5/5. Root: CHORALE re-voices the SAME triad where rotation's member shift implied a second harmony ("restated inside its bar"), and a re-voiced bass figure sits on a six-four. Bach's answer inside one harmony (846's literal hold) is the one he refused. The arch question is his (STOP.md: (i) rotation + item 205's variety, recommended; (ii) a CHORALE that moves the harmonic member; (iii) the 846 hold). **ANSWERED 2026-10-06: (i)** -- CHORALE goes to M1p's one-statement preludes only, deleted if Bob refuses it there. M1p closed at its design stop the same day, and CHORALE was DELETED (S3.6) |
| R40 | Bob's set for attempt 2 | The 13 attempt-1 pieces again, less Bb_1 (identical to its BEFORE), plus every piece attempt 2 newly moves that Bob has not read: R34's eight other cell-C arches and R37's Eb_7, Eb_1012, F_1015 and F_1020. That makes 24 pieces and 48 same-prompt paired reads. F_1007's attempt-1 variance reads stand. Chaz attributes by cause with the revert test (S8.5, `chaz.md` "Method"); Bb_15 and C_17 return to base and are not read |

### A.1 · The runner (S3.1-S3.3, S3.6)

| Question | Disposition, with its reason |
|---|---|
| S0 item 2's promise (A-F1) | Scoped to what is delivered: LINE carries a window's LATER statements; a one-statement window gets its bar's octave (and the praeludium's member) only; M1p carries the one-statement preludes. Measured on `D:\q1\k12c`: one statement starts in every statement-bearing window of 7 of N2's 8 preludes, and in 25 of Bb_3's 33 |
| What "one-statement window" means | A spun chord window in which exactly ONE statement STARTS (the cell tiling from the barline). 0 is a TAIL window (the B3 refit of a statement begun earlier); >= 2 is MULTI. This is the render's own unit (`spun_cell.py:312-319`), and only a starting statement carries a choice |
| The piece's statement regime (CON-19, m5) | ONE-STATEMENT when the head cell's base-rhythm statement lasts at least the clock's grain (bar; half bar on the half-bar clock), else MULTI. Named "statement regime" apart from Bach's "carry regime" (S2). Defined on the bar and half-bar clocks, the only ones a spun genre declares; `beat` gets its grain when one does. At M1 it selects nothing (R19): it is the fact M1p acts on, with S3.1's Q1 table |
| How M1p selects what it moves | M1p's (R18): per PIECE, by statement regime. Per window would change the figure's generative model mid-piece at every split bar (a fault class nobody has heard); per preset would move F_14 and Bb_22 (LINE carries there) against item 169; D1 names "those pieces" |
| Bb_3 and 006 at M1p | IN. Bb_3's statement is its clock's half bar and 25 of its 33 statement-bearing windows hold one; 006: 36 of 43 (6 more windows are tails) (CON-15) |
| A-F3: voicing per statement, or ranks rotated through the strands | Per STATEMENT, voice-led at the same cost. It keeps item 169's invariant (the same shape on every statement). A rank rotation r -> r+k mod K permutes the contour, and it is an index-modulus choice of a musical value: the per-bar rotation phase was reverted for manufacturing a 3-bar loop (`planner_authority_rejected.md` S3) |
| Restatement inside a window | Hard in both modes: among any three consecutive statements of a window, no two share a choice. Today's rotation guarantees it; restating is wriggling in place (`workflow/bob.md:39`). Exact in the state (Q1's windows hold at most 3). Predicted within-window restatements per arch at M1.1: 0 |
| The runner's node and state (A-M8, m3) | Node = one statement; state = (previous choice, this choice), the approved programme's shape. Each choice carries its bar's shift and its window's opening member, so the fifth rule reaches the part's previous window-first statement however far back it lies (a diminished head, G_4's two statements a bar). Every rule is exact in the state but the three-bar loop horizon |
| The loop rule's horizon (A-M8, m3) | Exact over three consecutive statements of JOINED bars (a gap restarts it, as the approved `joined`); the approved three BARS (`_LOOP_BARS`) asserted on the finished line, a registered stop predicted 0 per piece. (b0) runs the approved three-bar rule on its widened node |
| Raw or sounding geometry (m1) | RAW, the approved programme's (relief; no snap, no weave), validated 1,406 of 1,428 on WHOLE bars. On a tail, RAW = `refit_tail` with `snap_offsets=None` (the refit snaps its own strong-beat notes on elaborate spans). The raw-versus-sounding gap is an M1.1 column, the half-bar clock included |
| The refit and the anchor count | The refit reads the planned anchor; `spin_bar_figure` asserts `len(anchors)` equals the statements starting in the window |
| The snap and the weave | The standing ear-approved exceptions to "literal", named in S1 and S3.2 |
| The candidate envelope (A-M9) | (SUPERSEDED by R13.) A window's first statement: exactly the approved programme's candidates (each row member at each admitted shift, built by `bar_raw_figure`, develop windows included, members by exact offset); later statements: today's three kept rungs. Measured: 189 of 189 approved praeludium rows and 38 of 38 develop-bar fifth openings are candidates; the kept-rung envelope missed 21 (round 2's F1) |
| A1: hard filter on the planned extreme, or a predicted refusal count (A-M9) | The PREDICTED COUNT, on the plan mirror before the build, with A1 reading the planned SEAT (S3.4). The runner bounds its own extreme within today's envelope, defined per builder (the kept rungs on a state window, the march on a develop one): asserted in LINE, a filter in CHORALE. A runner filter on A1's lane candidates would move runner notes for a second-voice reason and invert the layering |
| The shadow's root opening (A-M10) | PLANNED in LINE on its row `shadow: [root]`, exempt from the no-root rule (#0329). Excluding it would cut the carry at every shadow span (7 of 9 prelude-family gate pieces). The rule is data, not `opens_on_root`. CHORALE has no shadow row at M1 (R17) |
| LINE's cost order (A-M11) | (SUPERSEDED by R13.) The approved programme's integer sum, `1000 * SEAM + 10 * MEMBER + 1 * SHIFT`, over every statement seam of the part, gaps included; ties to the approved candidate order |
| RUB's definition (A-M11, C10) | (SUPERSEDED by R13.) RUB is no cost in either mode; M1.0 F8 measures Bach's rate as context for a follow-on |
| The home tie-break (A-M12) | (SUPERSEDED by R13.) HOME dropped: it could flip approved ties. The sawtooth stays bounded by the kept-rung envelope |
| CHORALE's cost order | (VL, the LINE sum), lexicographic. VL is the mode (846 .82, 60/61); RUB and HOME are dropped (R13) |
| Completeness (A-M14) | Relative to the home: the voicing states as many distinct members as the home's strands do. Three on a K = 3 reading, two on a K = 2 one (the arch's bass readings of cells C and D) |
| Doubling (A-M14, m4) | A member sounds at most as often as the home sounds that same member (at most once where the home does not double it); never the leading tone, a diminished or augmented fifth, or a seventh doubled |
| Spacing (A-M14) | Gaps: the home's plus or minus one chord step, never zero; outer span at most the home's plus one step (music M5's bound added to the synthesis's gap rule). Its consequence is stated per cell and role (S3.3), not as a blanket claim (R16) |
| The arch's opening (A-F2) | Rows `upper: [third]`, `foundation: [root]`; a runner opening is never an altered fifth. Arch fifths only by D2, at M1p's design stop |
| Where a fifth member may open | (SUPERSEDED by R13.) The approved rule: no fifth after a fifth between JOINED window-first statements; none across a gap. The pin table is kept as a guard (L030): a `fifth` candidate only on a window pinned at every window; on M1's presets, the leaping bass alone |
| Octave shifts in CHORALE | ADMITTED, per BAR (R2, R14), as LINE. `RunnerPlan.shift` and `seat_midi` carry it, and A1 reads it as for LINE |
| The opening rules as data | (Revised by R19.) `figure_carry`: one mode per preset; `opening_members`: that mode's rows (`line`: upper, foundation, shadow; `chorale`: upper, foundation); tokens `root`, `third`, `fifth`; the forced rows validated with their reasons. The code constants are deleted (one home, m-9) |
| The carry key | (SUPERSEDED by R19.) One value per preset at M1; the regime split is M1p's |
| The praeludium's fifth | `fifth` (any quality) kept: it is the approved programme and (a0) must reproduce it. `perfect_fifth` there is his call at M1p's design stop |
| The gap seam | From the part's own last planned note (figure memory, item 169). M1.0 F3's decision rule reads Bach alone: the carry across gaps stands iff his OWN median is below his OUTGOING median, else a design stop (R29) |
| A tail window in CHORALE | (SUPERSEDED by R17.) No Q1 arch has a tail; the tail branch is M1p's. m2's misattributed strand rule leaves with it |
| A develop window in CHORALE | (SUPERSEDED by R17.) No Q1 arch develops; the march, exempted by name from the chord-tone voicing, is M1p's |
| The ornament tie (C6) | Tied strands only: the next note's strand, else the previous note's, else the lower |
| The seventh sentence and "no longer the same bar" (C6) | Replaced: the arch plans triads; vii° is handled by the runner-opening, doubling and tritone rules; the replays fall only in part and end with root 2 (S9 item 3) |
| 07-13's scope (C1) | Binds LINE. CHORALE supersedes it on the arch (item 169) and, at M1p, on its preludes (D1) |
| M1p's gate shape | (SUPERSEDED by R18.) M1p's layers, predictions and Bob set are fixed at its own design stop; S3.6 holds its scope, conditions and open issues |
| The runner's budget | Measured on Bb_1021, F_14, Bb_22, G_4 and Bb_3 before wiring, against each compose's own baseline from M1.1's base batch (R23); a smaller exact domain if over, as a design stop |
| The shift's unit (R14; round 2 M3, CON-11) | Per BAR: `admitted_shifts` reads the bar's `BarSeat`. Every window of the bar takes it at its own seat; a tail takes the bar's seat and shift and has no node; a shift is admitted only where every window of the bar has a candidate at it |
| Reproducing the approved praeludium (R15; round 2 M1, CON-2) | (b0) = LINE on the approved rows and objective, asserted equal to (a0) on all 189 rows. (b)'s causes registered per piece: G_4 (v1 b11-14 below, v0 b15 gap, nine later-statement bars), D_7 (v1 b12-15, v0 b16 and b30), G_8 (v1 b10-13, v0 b14); C_2, F_5, G_3, G_1, SD D/1 predicted unmoved |
| A note's class (R16; round 2 M2) | Strand notes on chord tones, ornaments never on one. Re-derived on the 25 arches per cell and role (S3.3): the downbeat is today's statement at an octave everywhere but F_1019's bass-led bars (two voicings); the 1-5-8 bass of cell C is refused |
| What CHORALE builds at M1 (R17; round 2 M7, m2) | Measured on the 25 arches: whole-bar windows, the rotation only, non-elaborate, roles upper and foundation. CHORALE asserts those (L030); tail, develop, relief, half-bar clock and shadow are M1p's |
| The vii° bass tritone (new; R16's residue) | The class rule refuses cell C's 1-5-8 but admits F_1019's bass (root, fifth), whose ornaments never touch a chord tone. A tritone rule (no two strands a tritone apart where the home voicing on the same chord has none) refuses it on vii° only; the K = 3 readings keep today's own tritone. Chosen over a blanket "no melodic tritone between strands", which would refuse today's upper figures on vii° |
| The runner opening in CHORALE (new; CON-10) | The altered-fifth ban binds a window's FIRST statement, as in LINE. Banned at every statement, a 9/8 arch's vii° window has two voicings for three statements and the restatement rule refuses it (Bb_1021, C_1023, Eb_1012, every vii° bar). Later statements open on vii°'s fifth as today's rotation does |
| CHORALE's first-statement candidate | The opening strand on the seat plus the row member exactly. On Q1's arches that is today's opening on every bar (439 of 439 upper, 308 of 308 bass-led), so the home voicing at shift 0 is today's statement |
| Bass-led six-fours (new, declared) | On the 2-statement arches a bass-led later statement may open on the fifth, which today's two-statement rotation never does. A declared move, counted per piece at M1.1 for Bob's read |
| The loader's must-rejects (m4) | Added: `fifth` in a `chorale` preset; an `upper` row without `third`; `perfect_fifth` (M1p's token). Row precedence stated: foundation, then shadow, then upper (`figure_opening_offset`'s order) |
| M1p's grounds (round 2 M6) | An open issue of M1p's design stop (R18), stated per cell under R16: the free strand holds on 4 of the 9 N2-and-006 pieces (Bb_4, Bb_15, 006, Bb_3) and fails on Bb_1, Eb_23, F_2, Eb_5, Bb_8. Eb_23 / F_2 fail under the class rule, where round 2 counted them free |
| The suspension under a fifth (round 2 M5) | An open issue of M1p's design stop (R18): 10 of the 20 M1p preludes sound it, and it states the root 11/14 under a fifth. Two routes named; the count of suspension windows a fifth would open is registered |
### A.2 · The second voice (S4.1-S4.4)

| # | Question | Disposition, with its reason |
|---|---|---|
| 1 | Seed G's peer veto? | Yes, for every family at every window seam and spun->spun span seam (change 3, layer a'3): L = G stays feasible |
| 2 | Is seeding G a move? | Declared, predicted 0 and measured (CON-21): no natural perfect straddles any of 2,362 peer seams (137 with a raised note in reach); the spelled `parallel_perfect` are pedal->pedal and spun->close only |
| 3 | Order of G-only families vs L | G first for all, one chain; suspension/shadow = fixed 1-candidate layers of L |
| 4 | Shadow after an L span | Without a swap L keeps G's last note of the shadow's part, since the joint joins it; after a swap the joint reads fill 1 and no L note is frozen (A.0 R22) |
| 5 | Ranker state at span starts | Reset in G and L exactly as today; ruling item 1 (`seat_choice` stays closed) |
| 6 | What crosses a spun seam | Planned notes, keyed by part, through D013, the relative protections and CLASS only; no ranking key, no reset state. CLASS may choose a departure there; item 5 keeps a pinned root |
| 7 | Where the chain breaks | Pedal (the carry reads EMPTY), close (never in the loop), T span (the principal is silent), gap (a declared difference: today's carry crosses a gap; 0 on Q1) |
| 8 | Pedal notes in L's view? | No, both ways (item 2, S1.1b): not plan data; the pedal->pedal LOG stays |
| 9 | L's state | The exact history, stored relative to G (departures only): exact, and smaller than raw positions |
| 10 | Instance identity | Relational: by notes, charged to latest onset. Onset-local: by onset + semitone class `abs(interval) % 12`, the rank's own reduction (P3) |
| 11 | Prefix comparison | Key by key, not lexicographic: lexicographic lets `tier` buy `cons` (C2 mechanism 1) |
| 12 | c4 reach | Two beats, relative: Bob refused 1.5/2-beat perfects; the cure clause is relative too ("that G lacks") and asserted |
| 13 | Apex (c10) | G's highest note kept at its first onset, nothing above; windows of >= 3 G notes only |
| 14 | Circle, seventh | Circle: 4 notes, p3 = p0, 3 pitches in a M3. Seventh: left not by step down/repeat. Relative |
| 15 | Lane | Protected relative to G: ruling item 1; the other c9 columns stay registered (B5) |
| 16 | Edge predicates | One home each (CON-5): the checker's walks and pair predicates for D013 and the class; c1/c2 through `_consonance_rank`; items 7 and 9-12 new, in the kernel; the archive's functions are references only, its screens independent checks |
| 17 | Solve too big | Forward pass first on Bb_1010, F_1020, Eb_1006, then Bb_8, Bb_1021, 006, then all 55 (A.0 R23); registered stop: a forward pass longer than its piece's own baseline; then D_2, then D_1: a design stop, never a window |
| 18 | L's refusal | L030 `second_voice v{p} bar {b} onset {t}`; predicted 0 by construction; G's #0278 named the same |
| 19 | Approach target (A-M13) | (SUPERSEDED by A.0 R20.) Today's target kept; a registered column counts approaches aimed more than an octave from the plan's first runner note of the entry bar |
| 20 | Root-first key scope | Only at fifth-opening pinned onsets: `dd6571e7f`'s global key differs under a third too. Specified once, S4.2 change 5 (A.0 R18) |
| 21 | Key build timing | (SUPERSEDED by A.0 R4, R18: built with M1p; its layers are fixed at M1p's design stop.) Was: built in M1, inert by plan data |
| 22 | Leaping bass and fifths | No change: root 28/33 under a fifth, 110/127 under a third (probe) |
| 23 | KB3 re-request (C8) | Replaced by the layering contract: no layer re-plans an earlier one; conflicts refuse |
| 24 | M3 reuse (C8) | Kernel (no spun import, no FigurationSpec) plus adapters; M3 writes the imitative adapter |
| 25 | Is L a repair layer? (B3) | No: one plan-time exact solve over a stated domain; reads no realised note |
| 26 | Peer off-side fallback | L takes it only as G's note (one-candidate set); the reporter counts firings |
| 27 | G's declared changes (A.0 R20) | Three, one per sub-layer: (a'1) A1 on the planned seat; (a'2) the natural seam context, the span seam and the shadow joint as one cause; (a'3) the seeded veto |
| 28 | The natural-seam exposure (A.0 R21) | 22 distinct starts, 40 set-items, listed in S4.2 change 2: the 17 seeded-family starts may move; the 4 shadow starts (5 with the non-existent "Bb_1 b22") are predicted unmoved, Eb_5 b17 per start (A2 is nearest to 40 and 39) |
| 29 | Shadow starts after a carrier swap (A.0 R22) | Four on Q1 (C_17, Eb_13, F_10, C_9, each at b16): unmoved in (a'2); layer (b)'s exposure, since the runner's planned last note sets the octave |
| 30 | The "approach" to a planned pedal (item 180) | The old M1 row's word, not the ruling's: nothing is bent toward or away from a pedal; the stricter freeze of the spun close is refused |
| 31 | The peer's `rub` key | Today's ranker key (S1.0 C30), kept in the prefix; not the runner's RUB cost, which A.0 R13 drops |

### A.3 · The plan object, the render, the mirror (S3.4, S3.5, S4.5, S6)

| Question | Disposition, with its reason |
|---|---|
| Where the plan object's types live | `common/domain_line_plan.py` (NEW; M006 name unique). A009: the render reads them; L022 frozen. Plain data, importing nothing from `checker/` (a `PieceFault` field would close a cycle through `common.domain`) |
| Carrier: a FigurationSpec field, or a door | A door, `GaitVariant.line_plan`, replacing `figure_entries`. M001(d): GaitVariant stays at 13 fields, where FigurationSpec would go 23 -> 24. M008: `domain_plan.py` stays at 80/80 with no split. The `lanes` precedent. One part's line is not cut at span seams |
| Keying | part -> (bar, w) -> window, the `LaneDoor` shape. The role is on the entry (`klass`, `role`), copied from the `SeatRole` and asserted. Memory follows the part through a swap, never a rank |
| `RawNote` | One home in the new common module. Five local aliases re-point, byte-inert (L017; CLAUDE.md "never duplicate a constant"); the sixth, `seam_carry.py:38`, is deleted with `window_close`, its only user (plan P11) |
| Fill 1 placement | Last planning pass of `stamp_spans`, then the echo stamp, which reads its statements; after `plan_texture` on the arch, before `_trace_turns`. Before A1 (which reads it) and before the root pins. `apply_gather` touches only the pedal gather span and its bars' harmony; fill 2 re-checks the bounds |
| BarSeat (C5) | `stamp_figure_register` returns its seats. The re-run and equality assert are deleted with `device_schedule_entry`. The shift is decided per BAR on it (A.0 R14; plan P2, CON-11): every window of a bar, a tail included, takes the bar's shift, and each window's seat is its own trajectory seat + 12 x shift |
| Fill 2 and the mirror (A-M17) | One function, `plan_spun_lines`, with three callers: the driver after `attach_register_plan`, `_chain` stage `lines`, the reporter. The identity without spun spans. It writes no trace |
| What A1 reads (A-M9, S3.4) | The planned SEAT ROOT (shift included), through `runner_roots`, which drops its unread `scoring`; its three callers (`register_script_costs.py:163`, `register_ledger_build.py:127`, `tools/research/nvoice_s1_3_plan.py:125`) drop one keyword. **Corrects the synthesis's "extreme"**: A1's arithmetic is seat-to-root (`support_seat.py:93-97`), and an extreme read moves lanes on today's figure (not one cause; re-opens S1.3). The extreme is the runner's own business |
| Every reader of the figure seat (A.0 R14; plan P1) | ONE accessor, `planned_runner_root`, reads the door, and A1, the support seat (`pair_seats` -> `planned_support_seat`) and the later-window lane (`pair_seats_at` -> `planned_support_seat_at`, via `register_later_windows`) all read it. Reason: with A1 alone on the shifted seat, a lane clearing only the shifted root trips the support seat's lane assert on a piece that composes today, and the later-window lanes stay judged against the unshifted root. The figure half of the pair seat has no reader after M1, so the two return the support seat alone |
| Completeness | Asserted at each fill over the texture's seats of that class and the spun (bar, w). A secondary is refused at M1. Runner-alone: runner windows only. One shift per (part, bar); `opening` None exactly on a tail window |
| Render contract | `render_spun_span` emits the door with 5 params, returns `SpunEmit(notes, lines)`, and refuses a door-less span. The family dispatch collapses to one call plus a label table |
| The trace route (A.0 R24; plan P4, CON-4) | ONE route, verified at master: `render_spun_span` -> `spun_span_notes` -> `realize_span` each return `SpunEmit` (a pedal span: no lines), because the loop reaches the render only through them (`span_render_loop.py:107-110`, `realize_span.py:196-200`). The loop traces the lines flat and keeps them on `SpanTally.lines`, which tree mode's realise leaf prints (tree mode replaces the flat dump). **SUPERSEDES** "returning `list[Note]`" and "`realize_span` returns notes only" |
| Per-onset contract (A-M16; plan P3) | `SpunOnset` (11 fields) over `SpunWindow` (14) in `spun_request.py`, which keeps `window_root_pin` for the imitative path. Verified field by field against `spin_bar_peer` and its binder: the window carries the peer's drawn `pattern`, slot `rates` and today's hand-over `approach` (A.0 R20), and the two seeds keyed by PART. `SecondVoiceRequest`, `SecondVoice` and `SpunSpanRender` are deleted |
| The span start (plan P3) | `start` resets the ranker state only (`prev_pos`, `prev_dir`, `want`, the move class). The seeds and the shadow's octave anchor cross a spun->spun seam, as S4.2's changes and S4.3 require. **SUPERSEDES** "a span start resets everything" |
| One D013 authority (plan P11) | The checker's. G's veto is each family's `_first_parallel_free` over `find_pair_parallels`, handed to the kernel by the adapter; L's edge calls `is_parallel_perfect_pair`. The kernel imports no `realizer.spun_*` |
| Suspension | Keeps one window step (G only). Its lean makes its onsets pitch-dependent, and nothing restates it |
| `spun_peer` split (M008) | `spun_peer` (onsets, context, state) and `spun_peer_rank` (candidates, order) |
| Kernel placement (C8) | `planner/line_kernel.py` (the contract, G, the ordinal) and `line_kernel_solve.py` (L). Part-agnostic, with a test-enforced import ban on spun modules. The spun adapter is `spun_line_families.py` plus `spun_lines.py` |
| Layering contract (C8) | Layers are fixed once planned. An exhausted layer refuses (L030). S4.7's re-request is superseded for planned principals. Reason: the 2026-06-23 "sequential layering" ruling and FM S1 "the plan IS the line" |
| When S4.7's supersession is recorded (plan P11, CON-14) | In the DESIGN commit. S4.7 states a design, not behaviour (KB3 is not built), so FM and S4.7 would disagree from the commit that makes FM the design of record |
| Provenance types (plan P10) | `Departure.cures` and `Residual.member` are `MemberRef`: the checker's address (reported onset, voice pair) and four SOUNDING pitches (A.0 R33), plain frozen data. `blocked_by` is a protection name from the kernel's closed set. Reason: a `PieceFault` field would import the checker into `common` and close a cycle |
| #0381's unstamped-pin guard (plan P7) | Moves from the deleted render to fill 2: a spun span with no `root_pin` or no `spun_cell` is refused (L030), with a must-reject fixture; `root_pin.py:66-68` names the new coupling |
| A3b's co-runner | A principal family planned in fill 2 by its own adapter (a per-onset family) |
| M3 | Reuses the kernel and provenance types, not the door (imitative spans have no FigurationSpec) |
| Geometry's layer (C5) | Stays in `realizer/` as executor-layer pure geometry called at plan time. `LAYER_MAP` gains `realizer: executor`, with a must-reject fixture |
| M1.1 (C5) | Not a commit. M1.2 is the one commit: wired planners, render conversion, deletions |
| The M1.1 tree and M008 (A.0 R26; CON-8) | The M1.1 tree holds BOTH implementations: today's render path untouched (layer (a) composes through it) and the new modules; (a0) compares the new per-onset G with it. M008 is measured on the M1.2 commit tree, every new or edited module, directly. **SUPERSEDES** "budgets measured at M1.1" |
| The module map (A.0 R26; plan P13, CON-12) | Complete: every module the design edits, found by grep, including the preset loader and type (the carry parsers split up front into `texture_preset_carry.py`), `support_seat`, `register_later_windows`, `root_pin`, the echo stamp (`spun_echo_marks.py`), the trace formatter (`spun_plan_trace.py`), the renamed checker walks and their importers, and the tools. `spun_request` is re-estimated at ~62 |
| Parallel D.solo refusal | Moves from the render (`realize_spun_delegate.py:149-153`) to fill 1, so it falls in the mirror's stage `plan`. Predicted on 0 plans (declared, A.0 R25) |
| The mirror's declared move (A.0 R25; plan P5) | The printer comes under the repo as `tools/research/nvoice_plan_mirror.py`, and each plan's line gains the `lines` stage's counts from the door (windows per class, `shifted`, departures, residuals); refusals at `plan` and `lines` predicted 0. The S0 census rows that read the walk seat and lane (`seat_clearance.yaml` item (i), `ladder.yaml`, `arch_bass_seats.yaml`) move at every shifted window and are declared by name: the praeludium plans (seeds 1-8) at (a'1), every shifted window at (b). One confirming compose per population genre, on the M1.1 and M1.2 trees (the mirror's own contract) |
| `seam_carry` | Keeps the pedal-log half; `window_close`, `spun_prior` and its `RawNote` are deleted |
| S1.5a/S1.5b data and tools (C9) | DELETED. The records keep the numbers and pins; git keeps the files. The pedal-seam count moves into the M1 reporter as a column |
| The reporter shell's dead helpers (plan P9) | `spun_models`, `spun_population` and `provenance_record` are DELETED with their tests: no caller once S1.5a/S1.5b go, and the M1 reporter's population is the Q1 composes, with no staged data ("either we address or delete") |
| Tree trace | The companion seed text is deleted: 0 of 169 WS2 traces print it, so it is byte-identical |
| Doc drift and design-commit lists (plan P6, P8, P12; CON-14) | Completed in S6: the missed importers in the test lists, the stamps test's order and tuple return, the stale docs (`_readme.md` files, `skeleton.py:36`, `recipe_driven_realizer.md`, the S1.5b tools' mentions, `metric_parallels.md` status, decision 5 and S5 item 1, a `definitions.md` § *Handoffs*), and the design commit's owner-document edits (NP items 169-196, the `### M1` card) |

### A.4 · Echo, the reporter, the trace, the gate, M1.0 (S2.1, S5, S7, S8, S11)

| question | disposition, with its reason |
|---|---|
| G1. Which BEFORE surface does M1 read? | `D:\q1\k12c` (his Q1 at M1's base `5234e80e6`). K12c was identical on Q1 to `D:\q1\ws2` (1633 files; only 007's path-only logs differ), so the ws2 evidence holds; a rebase re-names the BEFORE as his Q1 of the new base |
| G2. What does the fidelity layer compare against? | A fresh in-process compose of the same (M1.1) tree through today's render path, which that tree still holds (A.0 R26), and whose `.note` must also equal k12c's. That is reproducibility, not comparison with the past (E008, B7), and it ties (a) to the Q1 BEFORE |
| G3. How are G's declared changes attributed? | (SUPERSEDED by R20.) Three cumulative single-change sub-layers in pipeline order: (a'1) A1 on the planned seat (a register row, not G), (a'2) the seam context from the plan in natural pitches (the span seam and the shadow joint, one cause), (a'3) the seeded veto. The hand-over retarget is dropped; its A-M13 gap is a reported column |
| G4. Is (a'') on the attribution chain? | No, it is a side layer: (a'3) plus L. It runs on today's figure, which (b) replaces; it answers only C2's question (does L reach the named sites) |
| G5. What does (b') predict? | Identical to (b), with zero departures. Once G's veto is seeded (A-M2), L's hard set admits G's line, so any departure is a defect, and the trace names the excluding edge |
| G6. Where do the seam-exposed windows come from? | (SUPERSEDED by R21.) 22 distinct starts, 40 set items, of the 250 that read a spelled close (`critique2/probes/seam_probe_all_spans.py`, which reads one-span blocks and sharp keys the fold's probe missed); the shadow joint's own exposure is Eb_5 b17, predicted unmoved |
| G7. The (b) − (a'3) stop thresholds | Root rate: per piece −.05, pooled ≥ .82 (#0415's refused build fell by .27; .05 is one bar in twenty). Held-unresolved: ANY pooled rise (R28; C2's refused build was +4.6%, below the old +10%). Replays: any pooled rise (#0415's first build). Barline perfects and altered-fifth openings: any rise / any beyond (a0)'s. D013: any piece above its (a'3) count, spun->close seams included (G_1 1) |
| G8. How is the runner's column prediction made without circularity? | The runner plan runs alone and its columns are registered before G runs, per class: one-statement LINE, the barline ≤ 2 share within 5 points (the praeludium's measured +3 for exactly that variant); multi-statement LINE, summed SEAM ≤ (a0)'s wherever (a0)'s path passes the hard rules; CHORALE reported. The barline move is read only where one part runs both sides |
| G9. Where is the trace written? | (Route per R24.) One formatter (`realizer/spun_plan_trace.py`), called at render after spelling; its lines ride `SpunEmit` to the span loop, which puts them on `SpanTally` (the tree's realise leaf) and writes them with `trace_decision` (the arch's flat `L2s` lines: it discards the tallies). Bar leaves are unchanged; `tracer_pipeline` and `device_schedule_plan_tree` are at 80/80 and untouched (D003, L017, M008) |
| G10. How is a member addressed in the trace? | By the checker's own `at()` ("bar 8 beat 3") and pitches, so a trace line and a FAULTS line name one place alike |
| G11. How is echo defined? | (SUPERSEDED by R27.) By CELL IDENTITY: the same drawn interval run and durations as the outgoing turn's last full statement, whatever the role or voicing. A role-keyed shape would have left every arch SPIN hand-off (upper <-> foundation) unmarked |
| G12. Where does echo live? | `planner/echo_stamp.py`, run where each model hands `owner_schedule` to `PlanSpans` (the arch at the end of `build_spans`, with `_trace_turns` moved after it). The echo stamp stays outside `stamp_spans`, so its order test still ends with fill 1 (its return became `(spans, breath_plan)` at stage BR.0, `nvoice_parts.md` item 216). The mark prints after the turn's cause parenthesis, which keeps `nvoice_parts_ours.py:43` matching |
| G13. How is the palette keyed? | `handoffs` is a REQUIRED preset key with no default (L031), named as the lane names it (`palette`, and a `marks` policy in `turns.every_part`'s grammar), with a realisability table (`echo` reportable only, never guaranteed) and must-reject fixtures |
| G14. How are M1.0, M1.1 and M1.2 committed? | M1.0 is its own commit (tools and data, no src, no compose). M1.1 is never committed. M1.2 is the stage commit. The archive's numbers must be committed before it dies, and no inert production code reaches master (m-5) |
| G15. What is M1.0's regime rule? | (Populations per R29.) Pattern iff shape carried ≥ .20 of bar pairs, fixed before reading (the pilot is bimodal: ≥ .29 against ≤ .07); ±.05 is unclassified. The pilot's 11 rows are reproduced on `m1_pilot`; CARRY omits five of them and is read separately |
| G16. Does RUB stay? | (SUPERSEDED by R13, R29.) RUB is no cost in M1; F8 commits Bach's rate as context for a follow-on, and the reporter reads ours |
| G17. How is CHORALE's gap rule checked? | (SUPERSEDED by R29.) F6 is context: Bach has no home statement to set a gap against, so no decision rule reads it |
| G18. What happens to the c1-c6 predicates? | (SUPERSEDED by the coordinator's predicate decision, CON-5.) Not ported: D013 and the class use the checker's own predicates, c1/c2 `spun_vertical`'s consonance rank, items 7 and 9-12 new kernel predicates. The archive's screens are kept as the independent check |
| G19. How are the archive's five windows diagnosed? | (SUPERSEDED by R30.) Not at all: the archive ran on other music (`archive_vs_k12c.py`), so they are recorded as undiagnosed history. (a0) must reproduce every k12c window, Eb_5 and Eb_16 first as a targeted test of the half-bar second window |
| G20. Which arch takes Bob's variance reads? | F_1007: it is unchanged in the BEFORE, carries named sites and has the longest read history, and its control read is a third sample of the same surface |
| G21. What is "fully moved" for Bob's test? | A moved note in ≥ half of the spun bars, read from the Q1 `.note` diff, never assumed (R17): a one-statement arch may be partially moved. At that reach the per-arrival test cannot separate variance by position (`understand/bob.md` S4.4) |
| G22. How is a noise class resolved? | By Chaz, against the two variance reads and the layers, with no extra Bob reads, which keeps his "28 reads" |
| G23. Is G_4 a "T5 praeludium"? | It is in N2 AND T5 (T5 composes seeds 3-5, byte-identical to N2's). His pick stands (13 distinct pieces). The reason is restated: the one praeludium with multi-statement bars, and it migrates *(until M2, 2026-10-01, which drops its BWV 925 run)* |
| G24. What is the runtime stop? | (SUPERSEDED by R23.) All 55 spun composes timed once on the base tree as a batch, re-timed on the M1.2 tree under the same conditions; stop above twice a compose's own baseline. A forward pass above its piece's compose baseline is over budget (a design stop) |
| G25. What are the declared moves? | Add `.artefacts`, `batch_summary.txt` and the `_compose_*` log lines. Every spun `.trace` moves. `.brief` and `.formation` are identical. The mirror (R25): a new `lines` line per plan, and the census rows A1's seat read moves, named |
| G26. What is the Q1 prediction? | Every moved `.note` is (a)'s surface with its spun windows replaced by the reporter's (c), spelled; every non-spun note identical: one confirming compose (`way_of_working.md`) |
| G27. What happens to the reporter at M1.2? | The layer chain and the fidelity comparison are deleted (E008). The columns stay as the stage's measuring tool, which M1h and M1p reuse |
| G28. Q1 set list and command | All 19 sets including SD, performed pass. He runs it from the checkout root, and the session runs `diff` and `published` (his memory rule: he runs Q1) |
| G29. When does the operator hear, and who commits? | His re-audition (ruling item 3) is an asynchronous veto on the moved N2 pieces and 006. The commit and ff follow his 2026-09-30 standing instruction. 006's republish is his call |
| G30. Are the approved prototypes in Q1? | No: they are organ composes of seeds 1, 10, 12, 15 and 23, and Q1's praeludia are harpsichord. They move unheard, and he is told |
| G31. How does `probe_bar_repeats` cover the arches? | It is extended to the arch trace (`Faults:`, `L2p Phase`, `L2h Harmony bar`) and given the barline statistic, with must-reject fixtures |
| G32. What replaces the S1.5b reporter's pedal-seam census? | A pedal-seam count, kept as a reporter column (C9's second half; the data folders are S6's decision) |
| G33. How are M1h and M1p gated? | Each has its own prediction, made at its own start (M1h from the mirror, R30; M1p by its design stop, R18), its own Q1 read run by him (BEFORE = the previous stage's AFTER) and Bob beside controls. No M1p layer, prediction or Bob set is fixed in FM |
| G34. How are SD's refused C/1 and G/1000 predicted? | M1.1 composes both at (c) and states each outcome before Q1 (R30); another outcome is a stop. C/1 refuses today on exactly the rows A1's planned seat changes |
| G35. How is the approved praeludium kept? | Layer (b0), an assert off the chain (R15): LINE on the approved rows and objective equals (a0) bar for bar. (b) lists every other moved praeludium bar with one reason: later statement, migration bar, gap seam, split bar |
| G36. What is a "runner opening"? | The first note of a window's first statement; a "barline opening" is that of a bar's first window (R28, CON-10). Later statements' altered fifths are a separate column: CHORALE 0, LINE reported |
| G37. How far does an (a') prediction reach? | From each listed onset to the end of its span, because G threads window to window (R28). A move beginning anywhere else, or in another span, is a stop |
| G38. What about notes outside the spun spans? | Predicted identical: A1 is a piece-level register row, so every non-spun span's register targets and the close's request are checked from the mirror at (a'1) and (c) |
| G39. Which populations does M1.0 add? | `m1_pilot` (the 11 pilot movements) and `m1_carry` (CARRY), in `populations.yaml`. Both mix 2- and 3-actuator movements, so the schema's single `voices` count becomes a list, never a narrowed population |
| G40. What does F3 decide, and on what? | S3.1's carry across gaps stands iff Bach's own-hand median is below his outgoing-hand median over the same owner changes: Bach alone (R29, CON-7). The 3.5 st is context from another object and population |
| G41. How is the mirror read on an uncommitted tree? | Through `tools/research/nvoice_plan_mirror.py` (the out-of-repo `mirror_run.py`, brought in), which calls `census_nvoice_plans.measured` per plan: the census CLI refuses a dirty draw path. `plan_census_seats` reads the planned root from the door, so a shifted window is not `mismatch` |
| G42. Where do the preset's new keys fit under M008? | A planned split, `planner/texture_preset_carry.py`: the loader is at 46 and the three keys add 25-30 statements |
| G43. What replaces change 4? | A reported column (R20): hand-over approaches whose target lies more than an octave from the planned first runner note of the entry bar, per piece |
