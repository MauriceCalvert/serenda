# G3d build log -- what each build step of `design.md` did, its Q1, and the OUTSTANDING list it hands on

*Reading note (2026-12-07):* this is a dated record. The genre it calls `scarlatti` is `essercizio` since 2026-10-11:
`data/genres/scarlatti.yaml` below is today's `data/genres/essercizio.yaml`. The capriccio's sequence idiom (its
"sequence stacks") was deleted on 2026-10-09, and grips are placed by phrase since 2026-10-10 (the last two sections).

## B0a+B0b -- Census and proof set, then the mining (dark)

2026-10-09. Worktree `serenda-wt\scarlatti-chords`, branch `s/scarlatti-chords` at HEAD `9630dcaee` (nothing
committed by this step).

### The BEFORE roots (every later step compares against them)

- **`D:\q1\g3d_before`** -- MECHANICAL (no `.human.mid`), composed FIRST, before any source edit: the engine and
  `tools/compose.py` were HEAD's; only the Q1 tooling (`tools/q1_sets.py`, `tools/q1_compose.py`) and its sets file
  carried B0a's `idiom` key and `G3D` set. Command, from the worktree root:

      .venv\Scripts\python.exe tools\q1.py compose D:\q1\g3d_before N2,X,SQ,DA,CS,T,K,C,V,G3D

  Valid (no INVALID marker), 54 item folders, log `D:\q1\g3d_before.log`. Its four scarlatti `.note` files equal
  `output\g3c_base\`'s byte for byte (S11's baseline). Refusals and errors it carries (pre-existing, other lanes,
  compared like any outcome): invention Am and Dm seed 1008 refuse (64 walk draws over the development's key),
  invention Dm 1005 carries 1 checker error, `X_canon_third_accompanied` refuses (3 voices native to staff 1), the
  duetto on the `harp` and `violin_duo` consorts refuse (S10 register overlap at bar 2).
- **`D:\q1\g3d_before_perf`** -- the same sets `--performed` (with `.human.mid`), for B4's `--performed` proof:

      .venv\Scripts\python.exe tools\q1.py compose D:\q1\g3d_before_perf N2,X,SQ,DA,CS,T,K,C,V,G3D --performed

  Composed after B0b on a tree whose compose path is still HEAD's (B0 adds only modules nothing on the compose path
  imports -- grep: no `src/` importer of `analysis.keyboard_grips*` or `common.grip_eligibility` outside themselves;
  the mechanical Q1 below is identical). Valid (no INVALID marker), 54 folders, log `D:\q1\g3d_before_perf.log`;
  its 160 `.note` files equal `g3d_before`'s byte for byte; 159 `.human.mid` (the refused canon writes none).

**Comparing later.** Two sinfonia items' `_compose_stderr.txt` (`CS_sinfonia_recorder_trio_C`, `SQ_sinfonia_Am`)
are NOT reproducible run to run: the woven body's speculative substitute walk (`driver_weave_walk.first_woven`, a
process pool of the machine's workers for a one-seed compose) logs the attempts it ran past the winner, and how many
it ran depends on machine load. Measured on ONE tree (this step's): 371 stderr lines inside the 16-way Q1, 381 in
each of two quiet serial composes; the BEFORE root logged 379; the `.note` is identical in all four. A later step's
diff showing only these two logs has moved nothing.

### B0a -- the proof set and the census

- `data/selection/q1_sets.yaml`: set `G3D` (S8.1) -- scarlatti C/1, G/2, Am/2, Dm/4; duetto C, G, Am, Dm x 1000-1001;
  capriccio C and Dm x 1000-1001 in its default idiom (sequence; no `idiom` key, so the genre's own path) and with
  `idiom: chordal` and `idiom: arioso`. The header documents `idiom?`.
- `tools/q1_sets.py` (20 statements, `load_sets` 16): `_OPTIONAL` gains `idiom` (a non-empty text, as `consort`).
- `tools/q1_compose.py` (68 -> 69; `_item_job` 9, unchanged: `idiom` joins the `subject`/`affect` flag tuple and
  passes `--idiom`; `jobs_of` 17 -> 18: the folder is `<set>_<genre>[_<consort>][_<idiom>]_<key>`).
- `tools/research/grip_scan.py` (new, M008 opt-out marker as a reporting tool: 108 statements, largest function
  `scan_piece` 22): `census <root>` (co-onset same-track groups per genre: sizes, spans over the ruled 12, members
  raised against the home signature, octave splits -- two pitches on one sharp-default letter in different octaves
  with different pitch classes, A's G#3/G2) and `scan <folder>` (S11.4 item 3: off the mined grid, on a line note
  shorter than the mined value, outside the trace's `L2s surface bars` spans, an upper member at or above its line /
  a lower member at or below it, a group its hand cannot hold -- `ActuatorReach.can_hold` on the harpsichord hand at
  `ruled_hand_span()` -- and a member on a key the other hand sounds). It reads `<stem>.lines` (`offset,track,midi`,
  S7.1) itself until B3 lands the decoder (OUTSTANDING 2).
- **Census of the BEFORE root** (`tools\research\grip_scan.py census D:\q1\g3d_before`):

  | genre | pieces (with groups) | groups by size | spans > 12 | raised | octave splits |
  |---|---|---|---|---|---|
  | capriccio | 12 (5) | {2: 81} | -- | 16 | 0 |
  | duetto | 38 (5) | {2: 10} | {15: 8, 16: 2} | 0 | 0 |
  | invention, praeludium, prelude, prelude_arch, scarlatti, sinfonia, violin_prelude, cello_prelude, canon_third_accompanied | 145 (0) | -- | -- | -- | -- |

  **The prediction holds**: groups only in the capriccio and the duetto; Device D's one-hand spans 15-16; none
  elsewhere; no octave split. Attributed (`output\build_scratch\census_detail.py`): the capriccio's 81 are 80 SEQUENCE
  STACK thirds in the runner (voice 0, the default-idiom items C and Dm x 2) and 1 ARIOSO octave double in the bass
  (`capriccio_arioso_C_1001`); the 16 raised groups are stack members carrying the witness's raise (D#5+F#5 in C,
  G#5+B5 in Dm) -- B5's `unwarranted_chromatic` on members must license them (OUTSTANDING 4). The duetto's 10 are
  Device D's tenth-above doubles in voice 1 (DA D/37 and SQ duetto seeds 1002/1004), none in G3D's own duetto items
  (1000-1001 draw no tenth): the Q1 root still covers Device D because every step composes SQ and DA with G3D.
  **The struck support strikes no member anywhere**: `sectional_sections._opening` asks `with_members=not
  roles.inner`, the approach `with_members=False`, and every capriccio (alone or in `capriccio_fugue`,
  `capriccio_arioso_fugue`, `capriccio_work`) is four parts on `harpsichord4_hands` -- no `L2v support` line in any
  capriccio trace. The chordal body writes one note per voice. So G3D's live same-voice producers are the stacks,
  the arioso octaves and Device D; the chordal items carry no group (they still measure B6's `bass_window`). Recorded
  in `design.md` S8.1.

### B0b -- the mining (dark)

- `src/common/grip_eligibility.py` (new, 12; functions <= 3): `is_eligible` (the one onset predicate),
  `eligible_indices`, `cell_signature` (a figure-plan cell's eligible offsets, the `subsets` key the loader will look
  up), `table_key`.
- `src/analysis/keyboard_grips.py` (new, 51; `_grip_bar` 12, `staff_grips` 11): per staff the eligible onsets
  (value to the bar's next onset or the bar line), hand-safety (upper: the lower staff sounds), lockstep grips (>= 2
  pitches, one release, span <= `ruled_hand_span()` passed in by the tool), `GripBar`s (signature, observable,
  gripped positions, classes, line) and `HandGrips` (counted eligible, grips, (context, class) per grip, class-kept
  pairs).
- `src/analysis/keyboard_grips_shape.py` (new, 32): the classes and contexts -- `upper_interval` (third 3-4, sixth
  8-9, octave 12, fifth 7, else other), `line_role` (the label's root + DCML `chord_type` members; `It` above its
  bass; an unknown type refused), `lower_shape` (octave, third, fifth, sixth, `triad_53/63/64` by semitones above
  the bass, else other), `lower_class` (triads lumped), `band` (edges 48, 55, 60).
- `src/analysis/keyboard_grips_chain.py` (new, 31; `row` 12): the CHAIN (observable bars whose signature was ever
  chorded; the walk starts plain, a skipped bar carries the state), PASSAGES and their majority class, the ROW and
  its exclusions, `rate`, `chord_using` (R3's floor 0.05, module-private).
- `src/analysis/keyboard_grips_table.py` (new, 32): the per-metre fold (`grip_table`) and `assert_covers` (every
  figure-plan cell of the metre with an eligible onset has a `subsets` entry, asserted at the mine).
- `tools/research/mine_keyboard_texture.py` (47 -> 74; `main` 17 -> 20, `_staff_bars` 8 -> 6, `_staff` 3, `_staff_onsets` 6,
  `_sounding` 3, `_single_metre` 2, `_grip_movements` 9, `_write` 3): `_staff` factored out of `_staff_bars`;
  `_staff_onsets` returns `{tick: (bar, offset, {pitch: release})}` (gate > 0); `--grips-out` (default
  `data/mined/scarlatti_binary/grip_plan.yaml`); one run writes both tables; the grip metres are module-private
  (`_GRIP_METRES`: 3/8 only, the 8th grid and value).
- `data/mined/scarlatti_binary/grip_plan.yaml` (new): 3/8, 22 movements, `eligible: {grid: 1/8, shortest: 1/8}`.
- **`figure_plan.yaml` re-mines BYTE-IDENTICAL** to HEAD's blob (`cmp` against `git show HEAD:...`; the working copy
  was restored to its checkout so only line endings ever differed).

**The reproductions** (`output\build_scratch\grips_repro.py`, `grips_chain.py`, `grips_summary.py`,
`grips_check2.py`, through the built modules):

- c01, exactly: RH 658/2684, per sonata 0.169 [0.039, 0.239; 0 to 0.81], 6 under 0.05; LH 1034/4033, 0.229 [0.109,
  0.361; 0 to 0.66], 4 under 0.05 -- with the RH's eligible onsets counted only where the lower staff sounds (counting
  every RH eligible onset gives 658/3318, median 0.088: c01 did not).
- bE's persistence, exactly, on bE's chain (consecutive notated bars that both have an eligible onset; an ineligible
  bar BREAKS it; LH span uncapped): RH 234/300 = 78.0% vs 52/684 = 7.6%; LH 402/510 = 78.8% vs 120/1148 = 10.5%. c01's
  0.672/0.053 is the same reader over every bar.
- W1-07 c's role table, exactly, over W1-07's population (every lockstep RH dyad, n = 1,038, intervals mod 12): role
  shares root 21.8, third 25.9, fifth 26.1, seventh 4.8%; root sixth 60.2 octave 24.8; third third 62.5 sixth 21.2
  octave 15.2; fifth third 69.4 fifth 14.0; seventh third 82.0. Its non-member row (16.8% there, 21.4% here) differs
  by W1-07's lenient "+changes" membership; the strict members are the ones the planner can build.

**R3 applied** (`rows_excluded.near_chordless`): **RH 16 rows survive** (6 excluded: rates 0, 0, 0, 0.013, 0.031,
0.035), **LH 18** (4 excluded: 0, 0, 0.012, 0.043); no row was excluded for an unobserved stay or (RH) unbuilt classes.
Medians of the surviving rows' rates per eligible onset: **RH 0.212 [Q1 0.143, Q3 0.273; 0.051 to 0.807]**, **LH
0.276 [0.170, 0.373; 0.085 to 0.663]**. Pooled over the surviving rows: RH stay 238/313 = 76.0%, enter 79/628 =
12.6%; LH 399/524 = 76.1%, 130/1103 = 11.8% (per-row stay median RH 0.50, LH 0.78). Over all 22 on the same chain:
RH 75.5% / 9.3%, LH 75.6% / 10.0%. Pooled facts: RH passages third 47, sixth 18, octave 5; class kept 465/615; restate
34/46; LH class kept 672/849; 157 LH grips of an unbuilt shape (12 / 44 / 29 / 72 by band) are not in
`shape_by_band`.

**Docs:** `scarlatti_genre.md` S2.8 written (the mined grip facts, S6.2's study) and its Status line; `design.md`
S11.2 RESTATED from the R3 rows and marked *restated for R3*, with the statements quoting it (S0 item 9, S11.4 item
7, S13.2 item 4) and S6.2's rate and persistence rows annotated with the B0b numbers; S8.1 gains the census;
`data/mined/_readme.md` (`grip_plan.yaml`), `src/analysis/_readme.md`, `src/common/_readme.md` (the new modules).

### Tests (E008/E009; run at the end of the step, only these files)

- `tests/keyboard_grips_test.py` (new): eligibility (cells, signatures, the key; MUST-REJECT a non-positive grid or
  value), lockstep (MUST-REJECT unequal release, span 13), an upper grip with the lower staff silent neither counted
  nor observable (MUST-REJECT), off-8th and 16th onsets ineligible (MUST-REJECT), classes and contexts, the lower
  shapes, the Italian sixth, an unknown chord type refused (MUST-REJECT), the walk starting plain and carrying across
  an off-chain bar, an unobservable bar off the chain, rows excluded as near-chordless / unobserved stay / no built
  class (MUST-REJECT each), a row's passage counts and integer-only format (no identifier), a never-chorded
  signature listed empty, restate counting, `assert_covers` refusing a figure cell the subsets miss (MUST-REJECT).
- `tools/research/mine_keyboard_texture_test.py` (new): on an in-memory database, a zero-gate duplicate dropped, the staves by
  mean pitch, `_sounding` onset to release.
- `tools/research/grip_scan_test.py` (new): a clean two-hand piece scans clean; one MUST-REJECT twin per scan fault (off the
  grid, short line, outside the body, the lost `.lines` mark, a lower member below its line, span 13, four notes, a
  shared key); a malformed `.lines` (wrong columns, two named rows) and an unmeasured metre refused; the census's
  counts and the octave-split rule.
- `tools/q1_test.py` (edited): `idiom` passed as `--idiom` and naming the folder; MUST-REJECT an empty `idiom` and the
  typo `idioms`; the committed sets hold `G3D`.
- **Result: 113 passed** (`pytest tests/keyboard_grips_test.py tools/research/mine_keyboard_texture_test.py
  tools/research/grip_scan_test.py tools/q1_test.py`). Lawcheck (`workflow/tools/lawcheck/lawcheck_run.py`, every new and
  edited module): clean. M008 by `check_m008._statement_lines` (`output\build_scratch\m008.py`): every count above.

### Q1 (the proof, S8.2 row B0a/B0b: everything identical)

`.venv\Scripts\python.exe tools\q1.py compose D:\q1\g3d_b0_after N2,X,SQ,DA,CS,T,K,C,V,G3D` (valid, 54 folders) then
`tools\q1.py diff D:\q1\g3d_before D:\q1\g3d_b0_after` (`D:\q1\g3d_b0_diff.txt`): **1,444 files identical**; the
only differences are the two sinfonia `_compose_stderr.txt` logs above, the speculative walk's load-dependent log
(shown on one tree), every `.note`, `.mid`, `.trace`, `.ly`, `.mxl` identical. Nothing moved. (Two cosmetic line
wraps in `keyboard_grips_table.py` and the miner, and the grip table's header comment, came after this compose: none
is on the compose path; the miner re-ran with `figure_plan.yaml` byte-identical and the grip table's body unchanged.)

### What differed from the design, and why

1. **The chain's persistence is not bE's 78.0 / 78.8.** S6.3 defines the chain as the planner walks it (a bar off
   the chain is SKIPPED and the state carries across), and adds two cuts (a signature ever chorded; the RH bar
   observable). bE's chain is consecutive eligible bars, a gap breaking it. Both are measured above: the reader gives
   bE's numbers exactly on bE's definition, and S6.3's chain gives 75.5 / 9.3 and 75.6 / 10.0 (all 22). The table
   carries S6.3's, so miner and planner mean the same thing by stay and enter (S6.3's own requirement). S6.2's row is
   annotated.
2. **`rows_excluded` gains `near_chordless`** (R3, with the count) before `unobserved_stay` and (upper)
   `no_built_class`, the first reason counting each excluded row: the design's principle "excluded and COUNTED, never
   defaulted" applied to the ruling. The grip table's header names the floor. B7's loader must hold these exact keys
   (OUTSTANDING 1).
3. **Only the 3/8 metre is mined.** Eligibility is measured for 3/8 only (W1-07, W1-02); other metres' chords sit on
   other grids (3/4's on off-beat 8ths), so writing them a beat-unit eligibility would publish an unmeasured rule.
   `_GRIP_METRES` in the miner holds the measured ones.
4. **Pooled facts are over all 22 sonatas; only the rows are filtered** (R3 names the rows). A near-chordless sonata
   adds little to a pooled count.
5. **Definitions the design left open, fixed here and tested:** an RH bar is on the chain only when every eligible
   onset of it is hand-safe (31 of 354 RH grip bars fall off this way; the rate still counts their hand-safe grips,
   c01's definition); the first chain bar is an ENTER trial (the walk starts plain, S6.4 step 2); a passage is a run
   of chain-consecutive grip bars, its class its grips' majority among third / sixth / octave / other with ties to
   the earlier; a row's third / sixth / octave are its PASSAGE counts (S6.4 step 5 draws a class per passage); the
   RH grip's role is its line's in the STRICT label chord; a dyad tritone above a bass is `other` (a fourth or a fifth
   by letter), inside a triad the third decides (a diminished 5/3); the LH class kept chord to chord lumps the three
   triads (W1-02 f's "3+"), counted over consecutive eligible onsets both gripped.
6. **`_staff_onsets` carries each onset's bar and offset** (`{tick: (bar, offset, {pitch: release})}`) beside S6.3's
   `{tick: {pitch: release}}`: the bar reading is the same `bar`/`beat` columns `_staff_bars` reads, so the figure and
   the grips see one bar grid.
7. **`assert_covers` lives in `analysis/keyboard_grips_table.py`**, not the tool: the tool reached exactly 80
   statements with it, and the coverage rule is the table format's.
8. **`common/grip_eligibility.py` holds two helpers beyond `eligible_indices`** (`cell_signature`, `table_key`): the
   loader's coverage check and the miner must key `subsets` one way (L017).

### OUTSTANDING (carried to the next steps; none is G3d-blocking for B1-B3)

1. **B7, the loader and `GripPlan`'s rates.** The row is S6.3's exact shape and carries no rate, yet S6.4's
   `GripPlan.upper_rate` / `lower_rate` are "the drawn rows' measured rates per eligible onset (traced)". B7 must
   either trace a rate derivable from the row (the chain's stationary grip-bar share, enter / (1 - stay + enter)) or
   extend the row by `[grips, eligible]` together with the loader's exact shape -- a re-mine of a dark table, cheap.
   B0b kept S6.3's shape rather than decide it. Also: the loader's exact keys are the mined ones -- `rows_excluded`
   upper `{near_chordless, unobserved_stay, no_built_class}`, lower `{near_chordless, unobserved_stay}`;
   `shape_by_band` `{edges, "<48", "48-54", "55-59", ">=60"}`; keys quoted by YAML where they look like numbers
   (`'0'`).
2. **B3, one `.lines` decoder.** `tools/research/grip_scan.py` parses `<stem>.lines` itself (`_named_lines`, `groups_of`'s line
   choice); when B3 lands `output/note_lines.mark_lines`, grip_scan must read through it (L017), and B3's format must
   be the one grip_scan reads (`offset,track,midi` with that header row) or grip_scan follows B3's.
3. **B8, one class definition.** The style tables are keyed by `analysis.keyboard_grips_shape` (`upper_interval`,
   `lower_shape`, `lower_class`, `band`, by semitones). B8's candidates are diatonic positions (S6.5); its classes
   must come from the same functions (moved to `common/` if `surface/` may not import `analysis/`), or a candidate
   could be priced under another class than the one mined.
4. **B5, the stack members' raises.** 16 capriccio stack groups carry a member raised against the home signature
   (the witness's raise, e.g. F#5 over D#5 in C). S4.3 predicts no new ERROR; B5 must see `unwarranted_chromatic`
   license each through the line's ascent and harmonic warrant -- a new ERROR there is that step's hard stop.
5. **B4, its BEFORE.** B4's proof is `--performed`; compare against `D:\q1\g3d_before_perf` (above), never the
   mechanical root.

## B1 -- Representation: Note.grip, the line rule, voice_members, marker survival

2026-10-09. Same worktree and HEAD (`9630dcaee`); nothing committed by this step.

### What changed (statement counts by `check_m008._statement_lines`, `output\build_scratch\m008.py`)

- `src/common/domain_note.py` (30 -> **32**; `__post_init__` 5 -> **6**): the trailing field `grip: bool = False` with
  S1.1's comment, and `__post_init__` asserts `not (grip and ornament is not None)` (a grip tone carries no sign; the
  message names the grip channel and S7.5). The stale ornament comment (:33-35, "the .note/.mid writers ignore it") is
  corrected: the `.note` writer and the checker keep the sign, the `.mid` and the humanise sidecar SOUND it
  (`output.ornament_realise`); the seam comment now counts the assert.
- `src/theory/voice_line.py` (21 -> **26**): `_chord_head` -> **`_line_note`** (8): an unmarked group reads its lowest
  (`min` by pitch, today's exact object), a marked group its ONE unmarked member, refused with 0 or 2+ unmarked (the
  message names a lost or doubled marker and the producer to fix); the equal-duration assert unchanged. New
  **`_groups`** (5): per voice, the co-onset groups in onset order, each in pitch order (`sorted` by `(onset.ticks,
  pitch)` then `itertools.groupby` on the onset -- the same grouping the old `while` loop made). **`_line`** (12 ->
  5) now takes the groups; its monophony assert is unchanged. **`voice_lines`** (5 -> 2) and the new
  **`voice_members`** (6) both read `_groups`, and `voice_members` runs `_line` too, so it refuses exactly what
  `voice_lines` refuses; it maps EVERY voice (an empty dict for a chordless one) to `{line note onset tick: the
  group's non-line members in pitch order}`. Module docstring rewritten: the line rule, the engraver's anchor as a
  notation fact, lines vs sonority.
- `src/theory/harmony_realise.py` (47 -> **48**; `tie_suspensions` 18 -> **19**): in the merge branch, beside the
  ornament assert, `assert not any(m.grip for m in vnotes if m.onset in (out[-1].onset, n.onset))` -- refuses tying a
  grip tone, or a held or re-struck note whose onset strikes a grip (one statement covers both of S9's cases); the
  docstring says so. `.grip` is False on every Note today, so no merge changes.
- Docstrings: `checker/piece_checker_timeline._split_by_voice` (the line rule; the members invisible to the line
  kinds, read through `voice_members`); `checker/piece_checker_final.py` (:23 named `_chord_head`).
- Docs (S10, B1's rows): `docs/Tier1_Normative/vocabulary.md` S5 -- **Grip**, **Grip tone**, **Line note** after
  **Part**; `docs/Tier4_Specs/domain.md` Note spec rewritten from `domain_note.py` (Ticks timings, `local_key`,
  `ornament`, `grip` and its invariants; the dead `apply_treatment` sentence dropped -- no such function in `src/`);
  `docs/Tier3_Design/toccata/toccata_implement.md` S4f item 5 (the arioso arrival's line reading, S1.3) and its M4
  (named `_chord_head`); `src/theory/_readme.md` (`voice_line.py`).

### Tests (E008/E009; run at the end of the step)

- `tests/domain_note_test.py` (new): MUST-REJECT a grip tone with an ornament, at construction and through
  `replace()`; the default unmarked; equality and `replace` kept, the marker part of equality; pickle round trip.
- `tests/voice_line_test.py` (new): MUST-REJECT a marked group with 0 unmarked members, with 2 unmarked + 1 marked
  (both readers), unequal durations (marked and not), an overlap (both readers); an RH grip reads its unmarked TOP, an
  LH grip its bass, an unmarked group its lowest; the readings independent of input order; members = group minus
  line in pitch order; a chordless voice `{}`; line + members = every note of the voice at each onset (one grouping).
- `tests/grip_marker_test.py` (new): `render_surface`'s key stamp keeps the marker (the siciliano fixture, with
  `surface_render.spell_and_emit` wrapped to add one grip tone, since the tail's grip channel is B2's); the driver's
  `(onset, voice)` sort keeps it and the line (members listed before their line notes); `apply_breaths` on a keyboard
  returns them verbatim; MUST-REJECT `tie_suspensions` on a gripped held note, a gripped re-struck note and a grip tone
  tied as the line, beside the twin without a grip that is tied.
- `tests/duetto_devices_test.py` (edited: one docstring named `piece_checker_timeline._chord_head`).
- **Result: 60 passed** (`pytest tests/domain_note_test.py tests/voice_line_test.py tests/grip_marker_test.py
  tests/duetto_devices_test.py`). S9's line-rule row also names the committed corpus-chord tests as "unchanged", so
  they were run too (not edited): `tests/piece_checker_parts_test.py`, `tests/piece_checker_repeat_runs_test.py`,
  `tests/analysis/checker_bowed_preludes_test.py` with `SERENDA_CORPUS=D:\projects\serenda\corpus` -- **50 passed, no
  skip**. Lawcheck (`lawcheck_run.py` over every edited and new module and test): clean.

### Q1 (S8.2 row B1: everything identical)

`.venv\Scripts\python.exe tools\q1.py compose D:\q1\g3d_b1_after N2,X,SQ,DA,CS,T,K,C,V,G3D` (valid: no INVALID
marker, 54 folders, log `D:\q1\g3d_b1_after.log`; the pre-existing refusals as in the BEFORE root) then `tools\q1.py
diff D:\q1\g3d_before D:\q1\g3d_b1_after` (`D:\q1\g3d_b1_diff.txt`): **1,443 files identical** -- every `.note`,
`.mid`, `.trace`, `.ly`, `.mxl` -- and three `_compose_stderr.txt` logs differ: B0's two (`CS_sinfonia_recorder_trio_C`
+4 lines, `SQ_sinfonia_Am` +2) and a THIRD, `SQ_sinfonia_C` (+10: nine `episode_planner_build` and one
`key_planner_arrival_jitter` INFO line, the planning of speculative attempts). It is the same mechanism, now shown on
that item too: `output\build_scratch\weave_log_twice_sq.py` composes the item exactly as `q1_compose` does (sinfonia
C, seeds 1000-1004, 5 workers, mechanical, no pdf) twice on THIS tree -- **5 `.note` identical, stderr 351 vs 362
lines**. `driver_weave_walk._speculative` keeps workers in flight past the winner and terminates them when the answer
is known, so how many attempts log first depends on the machine's load. **Nothing moved.** Every woven sinfonia item
in the sets (`SQ_sinfonia_C`, `SQ_sinfonia_Am`, `CS_sinfonia_*`) can show this log difference in any later step.

### What differed from the design, and why

1. **`_line` shrinks (12 -> 5) and the module is 26, not ~34.** S1.2 asks for both "`_line` unchanged (12)" and "a
   private `_groups(notes)` serves both [readings]". The old `_line` held the co-onset grouping loop; keeping it there
   would make `voice_members` group a second time. The intent (ONE grouping, #0378) wins: the loop moved into `_groups`
   (the identical grouping: onset-then-pitch sort, consecutive equal onsets), and `_line` keeps its monophony assert.
2. **`voice_members` maps every voice**, a chordless one to `{}` (S1.2: "Empty for a chordless voice"), and applies
   the full line rule, so the sonority reading never accepts a voice the line reading refuses.
3. **The `tie_suspensions` assert reads the merge's two onsets**, not only the two notes: a "gripped note" is a line
   note whose GROUP holds a grip tone, which only the group shows. It runs inside the merge branch, so it costs
   nothing off a merge.
4. **Marker survival is proven per step, not end to end**: no producer can mint a grip until B2 (channel) and B7/B8
   (family), so `render_surface`'s stamp is tested with the emission wrapped, and the driver's sort -- inline in
   `driver.compose` -- by its own key. B8/B9's compose re-proves it end to end (11.4, item 3's scan and the line-row
   check).
5. **Docs beyond S10's B1 rows**, each naming the renamed `_chord_head`: `piece_checker_final.py`'s docstring,
   `toccata_implement.md` M4, `tests/duetto_devices_test.py`. Archived findings and log entries that cite it are
   records and stay. The vocabulary entry names the later steps' terms (`grip:`, `.lines`, `L1 Grips`, `L2g`) as
   the names those steps take, not as built behaviour.

### OUTSTANDING (carried; none blocks B2-B3)

1. **B7, the loader and `GripPlan`'s rates** -- unchanged from B0 (above).
2. **B3, one `.lines` decoder** -- as B0 wrote it, and now sharper: `tools/research/grip_scan.groups_of` also re-implements
   the line rule (`chosen[0] if chosen else min(...)`) that B1 landed in `theory.voice_line`. When B3 lands
   `output/note_lines.mark_lines`, grip_scan reads rows through it and then takes its groups from
   `voice_lines` / `voice_members` (L017: one line rule), retiring its own choice.
3. **B8, one class definition** -- unchanged from B0.
4. **B5, the stack members' raises** -- unchanged from B0.
5. **B4, its BEFORE** -- unchanged from B0 (`D:\q1\g3d_before_perf`).

(Not a defect, so not on the list: a later step's diff whose only differences are the `_compose_stderr.txt` of the
woven sinfonia items -- `SQ_sinfonia_C`, `SQ_sinfonia_Am`, `CS_sinfonia_recorder_trio_C` -- has moved nothing; any
other differing file is that step's to attribute.)

## B2 -- Spelling channel: spelled_lines, window mode, chord letters

2026-10-09. Same worktree and HEAD (`9630dcaee`); nothing committed by this step.

### What changed (statement counts by `check_m008._statement_lines`, `output\build_scratch\m008.py`)

- `src/emission/emit.py` (Gf; 12 -> **13**): the onset sort and the `spell_lines` call move verbatim into
  **`spelled_lines(raw, harmonic_grid)`** (6) -> `[(voice, onset-sorted raw tuples, spelled pitches)]`, voices
  ascending, the raw lists still sorted IN PLACE as before. **`spell_and_emit(raw, harmonic_grid, grips=None)`** (11 ->
  **6**) builds the line Notes from it by the same zip in the same order, extends them with
  `grip_notes(grips=grips or {}, ...)` and sorts `(onset, voice)` (stable: a line note before its grip tones).
  `RawVoices` is now `dict[int, list[RawNote]]` with `RawNote` from its one home `common.domain_line_plan` (the same
  tuple type). Module docstring: the grip channel.
- `src/emission/grip_emit.py` (new, **14**; `grip_notes` 14): each grip tone (voice -> RawNote) must sit on a line note
  of its own voice at exactly its onset and duration, at a natural other than the line note's (both asserted, naming
  the producer); its pitch is `grip_pitch` over every line note, any voice, attacked in its slot's window; minted
  `Note(..., grip=True)` with the caller's degree.
- `src/theory/grip_spelling.py` (new, **13**; `grip_pitch` 10): S3.2's window mode exactly (the latest same-natural-pc
  line note at or before the onset, else the earliest after; none -> raised iff in `raised_natural_pcs`), plus input
  asserts: the onset and every window line inside the slot, each line form natural or +1 (sharp-only).
- `src/theory/chord_letters.py` (new, **24**; `member_letters` 10, `_alteration` 3, `_stack` 2, `letter_degree` 4):
  S3.3's stacked-thirds letters (the interval -> letter-step table, each member within one accidental; rank by
  altered count, then the sharp side = the larger signed alteration sum, then root letter), a chord no letter stacks
  refused, the root asserted a member; `letter_degree` from `NOTE_LETTERS` (the tree's idiom `NOTE_LETTERS.index(key[0])`;
  `output.pitch_letters.base_letter_of` is not imported, theory never imports output).
- `theory/grid_harmony_spelling.py` **untouched** (79/80); `spell_lines` receives exactly today's input.
- Docs (S10, B2's row): `docs/Tier3_Design/surface_algebra.md` S4 (the tail's grip channel, after "The tail is fixed");
  `src/theory/_readme.md` (`grip_spelling.py`, `chord_letters.py`). `src/emission/` has no `_readme.md` (none before
  this step either); its modules are documented in their docstrings and in surface_algebra.md.

### Tests (E008/E009; run at the end of the step, only these files)

- `tests/emit_test.py` (new): `grips=None` and `grips={}` give the same Notes as the no-argument call, unmarked and
  `(onset, voice)`-sorted; `spelled_lines` is `spell_lines` on the onset-sorted input and sorts the raw lists in place;
  grips are minted marked at their onset/duration/degree, the line Notes equal the gripless call's, `voice_lines` reads
  the RH top and LH bass, `voice_members` the grips. MUST-REJECT: a grip with no line note at its onset, one whose
  duration is not its line note's, one in a voice with no line, one at its line note's natural.
- `tests/grip_spelling_test.py` (new): A minor V, line F5 G5 A5 -> F#5 G#5 A5 (pass 2): a grip F is previewed F#; the
  lines spell the same with and without grips; the TWIN showing why grips stay out of the call (the same F as a
  line inside `spell_lines` makes the melody F5 G#5 A5, an augmented second); an octave grip of a raised line note is
  raised; the mode in force (latest at or before, else earliest after, through a raised-then-natural line); no line in
  the window -> the slot rule. MUST-REJECT: a window line outside the slot, an unspelled (+2) window line, an onset
  outside the slot.
- `tests/chord_letters_test.py` (new): bII in C -> Db F Ab, degree 2, `spell_voice` "D" alter -1 (not C#); bII in A minor
  -> Bb; V/V in C -> F#; V of A minor -> G#; vii-dim7 of A minor -> G# B D F (degree 7); F# major ties Gb major on three
  alterations -> the sharp side; a diatonic ii spells naturals; `letter_degree` in G. MUST-REJECT: a chord no letter
  stacks (B F G over B), a root outside its chord, a letter index 7.
- **Result: 21 passed** (`pytest tests/emit_test.py tests/grip_spelling_test.py tests/chord_letters_test.py`).
  Lawcheck (`lawcheck_run.py` over the four modules and three tests): clean.

### Q1 (S8.2 row B2: everything identical)

`.venv\Scripts\python.exe tools\q1.py compose D:\q1\g3d_b2_after N2,X,SQ,DA,CS,T,K,C,V,G3D` (valid: no INVALID marker,
54 folders, log `D:\q1\g3d_b2_after.log`; the pre-existing refusals as in the BEFORE root -- five `exit 1` items, as
B1's) then `tools\q1.py diff D:\q1\g3d_before D:\q1\g3d_b2_after` (`D:\q1\g3d_b2_diff.txt`): **1,443 files identical**
-- every `.note`, `.mid`, `.trace`, `.ly`, `.mxl` -- and only the three woven-sinfonia `_compose_stderr.txt` logs
differ (`CS_sinfonia_recorder_trio_C`, `SQ_sinfonia_Am`, `SQ_sinfonia_C`: the load-dependent speculative-walk log shown
in B0/B1). **Nothing moved**, as predicted: every caller passes no grips.

### What differed from the design, and why

1. **Smaller than estimated:** `emit.py` 13 (not ~20; `spell_and_emit` 6, `spelled_lines` 6), `grip_spelling.py` 13
   (not ~25), `grip_emit.py` 14, `chord_letters.py` 24. Nothing near a cap.
2. **`grip_emit.grip_notes` types its inputs as `Mapping`/`Sequence` of `RawNote`** rather than importing
   `RawVoices` from `emission.emit` (which imports it: a cycle).
3. **One must-reject beyond S9's row:** a grip in a voice with no line (the same assert as "no line note at its
   onset"), and `grip_pitch` asserts its window (S3.2 states the window's contents as a precondition; the assert
   makes it falsifiable).
4. **The "sharp side" tie-break is read as the larger signed alteration sum** (F# A# C# over Gb Bb Db), with the root
   letter as the final deterministic tie; S3.3 names the side, not the measure.
5. **Not built here (by the design's step split):** the passing grip tone's position letter and the octave grip's
   line degree (S3.3 bullets 2-3) are the candidates' (B8, S6.5); the "minting key agrees with `from_key`" grip contract
   is B8's `assert_grips`.

### OUTSTANDING (carried; none blocks B3)

1. **B7, the loader and `GripPlan`'s rates** -- unchanged from B0.
2. **B3, one `.lines` decoder** -- unchanged from B1 (grip_scan reads rows through `note_lines.mark_lines` and takes its
   groups from `voice_lines` / `voice_members`).
3. **B8, one class definition** -- unchanged from B0. B8 also calls this step's `emission.emit.spelled_lines` for the
   preview (S6.5) and `theory.chord_letters` for member degrees; its `sounding pitch == preview` assert (S6.6 item 5)
   holds only if the preview passes `grip_pitch` the same window `grip_emit` builds (every line note, any voice, in
   `[slot.start, slot.end)`), so B8 should reuse one window builder rather than restate it.
4. **B5, the stack members' raises** -- unchanged from B0.
5. **B4, its BEFORE** -- unchanged from B0 (`D:\q1\g3d_before_perf`).

## B3 -- Round trip: the .lines sidecar, CLI parity, publish allow-list, q1_diff

2026-10-09. Same worktree and HEAD; nothing committed by this step. **Q1 NOT YET READ** (see below).

### What changed (statement counts by check_m008._statement_lines, output\build_scratch\m008.py)

- src/output/note_lines.py (new, **38**; _named 4, write_lines 8, _named_rows 8, mark_lines 17): write_lines names each line note above a member of its group (read through theory.voice_line.voice_lines / voice_members, L017), CSV offset,track,midi with that header, offsets by note_decimal; no such group -> no file, and a stale sidecar of the stem is removed. mark_lines: named row = line, else lowest, every other row grip=True; refused: a row matching no note, a named note alone at its onset, two named rows in one group, a wrong header, a doubled row.
- src/driver_outputs.py (76 -> **77**; _write_outputs 18 -> **19**): write_lines beside _write_formation; docstrings.
- tools/check_piece_cli.py (Gf; 29, load_note_csv **6**): returns mark_lines(notes, path.with_suffix('.lines')); parity documented.
- src/publisher/publish.py (58): _BUNDLE_SUFFIXES gains .lines; docstring. tools/q1_diff.py (59): TEXT_SUFFIXES gains .lines.
- tools/research/grip_scan.py (OUTSTANDING 2 cleared): its own .lines parser and line choice retired; rows through load_note_csv (mark_lines), groups through voice_lines/voice_members. Census re-run on D:\q1\g3d_before: identical to B0a's table.
- Docs: corpus/samples/README.md, workflow/bob.md (part paragraph), workflow/runbook.md S1 table, S4 bundle list, S5 bundle + 'Reading a chord'; src/output/_readme.md.

### Tests

- tests/note_lines_test.py (new), tests/check_piece_cli_test.py (parity + load-bearing twin), tools/research/grip_scan_test.py (off-grid fixture made a legal voice: the old one was an unequal-duration overlap the line rule refuses), tools/q1_test.py (.lines diffed as text, one-sided reported), tests/publisher_bundle_test.py (.lines staged). **104 passed.** Lawcheck clean over all touched files.

### Q1 (S8.2 row B3: everything identical)

tools\q1.py compose D:\q1\g3d_b3_after N2,X,SQ,DA,CS,T,K,C,V,G3D was STILL RUNNING when this builder had to return (log D:\q1\g3d_b3_after.log). Prediction: no .lines file anywhere (every legacy group reads its lowest), every file identical bar the woven-sinfonia _compose_stderr.txt logs. The diff (tools\q1.py diff D:\q1\g3d_before D:\q1\g3d_b3_after) is OUTSTANDING.

### OUTSTANDING

0. **B3's Q1 diff** -- read it once the compose finishes valid; any move other than the sinfonia stderr logs, or any .lines file, is B3's hard stop.
1. B7, the loader and GripPlan's rates -- unchanged from B0.
2. (cleared) one .lines decoder.
3. B8, one class definition -- unchanged (B2's note on the window builder stands).
4. B5, the stack members' raises -- unchanged.
5. B4, its BEFORE -- D:\q1\g3d_before_perf.
6. B4/B5: section_join's docstring must record that a joined genre that ever grips carries .lines (S7.1; S10 assigns it there).

## B3 -- Q1 proof (orchestrator)
The builder's Q1 compose died with it (INVALID root). Re-run by the orchestrator: `tools\q1.py compose D:\q1\g3d_b3_after N2,X,SQ,DA,CS,T,K,C,V,G3D`, diff against D:\q1\g3d_before in D:\q1\g3d_b3_diff.txt: 1,443 files identical; only the three woven-sinfonia `_compose_stderr.txt` logs differ (the load-dependent noise B0-B2 recorded); no `.lines` file anywhere. B3 PASSES; its first OUTSTANDING item is cleared.

## B4 -- Shared writer and performance fixes (S7.2-S7.5, S7.6's probe)

2026-10-09. Same worktree, HEAD `9630dcaee`; nothing committed by this step. **Q1 read: PASSES** (below).

### What changed (statement counts by `check_m008._statement_lines`, `output\build_scratch\m008.py`)

**Engraving (S7.2).**
- `src/output/ly_note_tokens.py` (36 -> **37**; `note_token` 16 -> **13**, new `glyph_mark` 4): the chord list is
  `(note, tag)` pairs and every pitch of `< ... >` takes its OWN A5 glyph (`glyph_mark`: `!` forced, `?` cautionary);
  the anchor's glyph no longer leaks onto its members.
- `src/output/ly_voice.py` (73, unchanged; `_chord_members` 8, now typed): returns `(note, tag)` pairs.
- `src/output/stem_assign.py` (54 -> **64**; new `_chords` 6, `_opposed` 7 -> **8**, `_solo` 3 -> **4**,
  `_group_direction` 13 -> **14**, `assign_stems` 26 -> **27**): a lone chord and a beamed group stem from the member
  farthest from the middle line (equidistant -> down); two voices on one staff are opposed by each chord's TOP (REJECT
  2's reading). A note in no chord is its own chord, so a chordless score stems as before. Module docstring.
- `src/output/chord_staff.py` (new, **6**; `align_chord_staves` 6): every member takes its anchor's staff, clef and
  engraving voice number; a chordless assignment is returned as is; a `member_of` of another length refused.
- `src/output/staff_layout.py` (50 -> **51**; `resolve_layout` 19 -> **20**): calls it right after A1; passes
  `member_of` to A4. Docstring's fold.
- `src/output/cross_staff.py` (21 -> **22**; `flag_cross_staff` 18 -> **19**): a cross-staff beam's first/last notes
  and anchor staff are read on the chord anchors; members are still flagged with their group.
- `src/output/chord_group.py` (22, docstring): the anchor is a notation fact, never the line.

**Member spelling (S7.3).** `src/output/spelling.py` (30 -> **35**; new `spell_member` 5: own letter, folded alter,
no neighbour rule; `local_key`/degree asserted); `src/output/score_spelling.py` (new, **6**; `spell_part` 6: the LINE
notes through `spell_voice`, by `theory.voice_line`, every other member through `spell_member`, in input order);
`src/output/score_source.py` (47; `build_score_source` **24**: the `spell_voice` call is now one `spell_part` call).

**Performance (S7.4).**
- `src/driver_sidecar.py` (63 -> **73**; new `_line_split` 7, `build_humanise_sidecar` **6**,
  `humanise_events_and_articulation_from_sidecar` 10 -> **12**): the sidecar writes `"grip": true` on a marked note only
  (absent otherwise: chordless and legacy sidecars unchanged); the replay asserts the key is never anything but true,
  splits each voice by the line rule (`voice_lines` / `voice_members` over probe Notes), humanises the LINES only, and
  appends `member_events`. `_SidecarNote` gains `grip: bool = False`. Module docstring.
- `src/humanisation/grip_perform.py` (new, **16**; `member_events` 10, `_by_voice` 5): each member takes its line
  note's performed onset, duration and velocity at its own pitch; pairs the k-th line note by composed onset with the
  k-th performed note of its voice by performed onset; refuses a count mismatch, a pitch mismatch (a re-ordered
  voice) and a member whose line was not humanised.
- `src/exordium/exordium_played_length.py` (53 -> **52**; `_performed_note` 11 -> **10**): `inter` runs to the voice's
  next STRICTLY later onset (the filter replaces the `inter <= 0: return ev` exit), so every member is phrased.
- `src/humanisation/chords.py` (14, docstring): `snap_chord_onsets` is a no-op on the compose path, kept for
  `tools/humanise_midi.py` (whose bare `.mid` reads an RH grip by its lowest note: documented limitation).

**Ornaments (S7.5).** `src/output/ornament_realise.py` (28 -> **30**; `realise_ornaments` 9 -> **11**): one set of
grip `(voice, onset tick)`, and a trill striking a grip in its voice is refused naming the grip channel.

**Probe (S7.6).** `tools/research/probe_notes_moved.py` (51 -> **52**; `compare` 4 -> **5**): moved = max(removed, added), so an
additions-only change no longer reads 0%; module docstring.

**Docstrings and docs (S10's B4 rows):** `docs/Tier4_Specs/notation_output.md` S3.10 rewritten (the live producers;
the stale `close_pac` sentence deleted; anchor vs line; one staff per chord; stems as implemented; member
accidentals) and S4 (a part spelled as line + members); `docs/Tier4_Specs/prelude_planner.md:244` (`close_pac` marked
deleted code); `docs/Tier5_Guides/humanisation.md:37` (lines monophonic; a member performs as its line note);
`src/output/_readme.md` (`chord_staff.py`, `score_spelling.py`, `spell_member`, stems), `src/humanisation/_readme.md`
(`grip_perform.py`, `chords.py`); docstrings of `humanisation/chords.py`, `output/chord_group.py`,
`assembly/section_join.py` (`.lines` is not joined; a joined genre that ever grips must carry it -- OUTSTANDING 6
cleared), and of the three legacy producers from S10's shared B4/B5 row: `realizer/realize_support.py`,
`episode/pseudo_third.py`, `planner/arioso_struck.py` (their members are UNMARKED and read by the line rule as the
lowest member). `playability/playability.py`'s "nothing triggers it yet" stays B5's (it is per-part reach).

### Tests (E008/E009; run at the end of the step, only these files)

- `tests/ly_chord_test.py` (new): MUST-REJECT a raised member over an unaltered anchor printed without its sharp
  (`<e' gis'!>4`), and the twin (`<gis'! b'>4`, the anchor's glyph not leaked); MUST-REJECT a chord split across an
  excursion edge (the LH strikes C4+G4 and runs on above the split: the member committed the excursion, the anchor
  stayed home), every member on its anchor's staff and voice number, the run still migrating; `align_chord_staves`
  unit cases, a chordless assignment returned as is, MUST-REJECT a `member_of` of another stream; stems: a lone E4+A5
  stems down from its farthest member (the lone-E4 twin stems up); shared-staff opposition by the chord's top.
- `tests/score_spelling_test.py` (new): MUST-REJECT a D-flat member respelled C# by the next chord's D (the whole-voice
  twin shown printing C#); a line's repeated E-flat held across a co-onset grip tone (the whole-voice twin printed D#);
  a chordless voice equals `spell_voice`; MUST-REJECT another voice's note, a member without its key.
- `tests/grip_perform_test.py` (new): through the real replay seam, every grip tone struck at its line note's
  performed onset with its duration and velocity; `.mid`/`.human.mid` `(channel, pitch)` multisets equal; the
  MUST-REJECT twin (the pre-G3d seam, every note humanised as a melody, performs some chord apart); an unmarked
  Device-D tenth performs as its lowest member; a `"grip": false` key refused; `member_events` unit cases (copy, no
  member no event, MUST-REJECT a dropped line note and a re-ordered voice); played length: MUST-REJECT the pre-G3d
  pass that left the first-listed member unphrased (both members phrased alike, not whole).
- `tests/ornament_grip_test.py` (new): MUST-REJECT a trill striking a grip; a trill beside an unmarked member realises;
  a grip in another voice does not refuse it.
- `tests/probe_notes_moved_test.py` (edited): MUST-REJECT an additions-only diff reading 0 moved (3 added -> 3); the
  inserted-note case restated (1 moved, nothing after it).
- **Result: 31 passed** (`pytest tests/ly_chord_test.py tests/score_spelling_test.py tests/grip_perform_test.py
  tests/ornament_grip_test.py tests/probe_notes_moved_test.py`). **Falsified against HEAD** by the patch recipe
  (`git diff` of the six engraving/played-length modules, `git checkout --` them, run, `git apply`): the six
  must-reject engraving and played-length cases FAIL on HEAD's code and pass on B4's; the spelling and humanising
  must-rejects carry their own whole-voice twins. Lawcheck (`lawcheck_run.py --new-only` over every touched module and
  test): clean (a direct run reports only pre-existing L028 in `ornament_realise._trill` and the tool's L016 prints).

### Q1 (S8.2 row B4: `.note`/`.mid`/`.trace` identical everywhere; `.ly`/`.mxl`/`.pdf`/`.human.mid` may move only in B0a's chord-carrying pieces)

`.venv\Scripts\python.exe tools\q1.py compose D:\q1\g3d_b4_after_perf N2,X,SQ,DA,CS,T,K,C,V,G3D --performed` (foreground,
valid: no INVALID marker, 54 folders, log `D:\q1\g3d_b4_after_perf.log`; the same five pre-existing `exit 1` items as
the BEFORE root) then `tools\q1.py diff D:\q1\g3d_before_perf D:\q1\g3d_b4_after_perf` (`D:\q1\g3d_b4_diff.txt`):
**1,587 files identical** -- every `.note`, `.mid`, `.trace` and `.mxl` everywhere, and every file of every chordless
piece. Differing: `{'.txt': 3, '.mid': 10, '.ly': 5}`:

- the three woven-sinfonia `_compose_stderr.txt` (the load-dependent speculative-walk log, B0-B3): nothing moved;
- **10 `.human.mid`, exactly B0a's ten chord-carrying pieces** (`DA duetto_D_37`; `capriccio_arioso_C_1001`;
  `capriccio_C_1000/1001`, `capriccio_Dm_1000/1001`; `SQ duetto_Am_1002`, `duetto_Dm_1002`, `duetto_G_1002/1004`):
  S7.4, the line-only humanisation (the humaniser now receives the lines; every member performs as its line note) and
  the played length (members phrased alike). Measured (`output\build_scratch\b4_human_check.py` on both roots): the
  `.mid`/`.human.mid` `(channel, pitch)` multisets are equal in all ten, before and after; of the 91 chords (16 + 24 +
  16 + 24 stacks, 1 arioso octave, 10 Device D tenths) **0 released together BEFORE, 91 of 91 AFTER**, each struck at
  one onset;
- **5 `.ly`**, S7.2 item 1 (member accidentals) only -- every hunk is a member's glyph suffix: `capriccio_C_1000`,
  `_1001`, `capriccio_Dm_1000`, `_1001` -- the stack `<dis'' fis''>` now `<dis'' fis''!>` (the F#5 member engraved F
  natural before: a wrong printed note) and in Dm 1001 `<gis'' b''>` now `<gis'' b''!>` (the B natural member
  engraved B-flat under the key signature; the hunk also re-wraps the line); `SQ duetto_G_1002` `<cis,! e!>` now
  `<cis,! e>` (the anchor's natural no longer forced onto the E). The other five chord pieces' members had their
  anchor's glyph by coincidence, so their `.ly` is unchanged.

Not moved, and why: no `.mxl` (MusicXML already wrote each member's own glyph; no chord in the set is split by an
excursion, so `chord_staff` and the anchor-read A4 change nothing; no stem moved, since every chord here is a
same-direction third, octave or tenth whose farthest member stems as its anchor did; member spelling changed no
letter); no `.pdf` (Q1 composes none). **B4 PASSES.** (The three legacy producers' docstrings were written after
this compose: docstrings only, re-lawchecked.)

### What differed from the design, and why

1. **`assign_stems` 26 -> 27** (S12: "untouched"): one statement builds the chord map once (`_chords(member_of)`), so
   `_solo`/`_opposed`/`_group_direction` look a chord up in O(1) instead of each scanning the stream per note (the
   stem pass is already O(n^2) through `_others_at`). Far under the cap.
2. **`note_token` 16 -> 13**, not 17: the glyph moved into a 4-statement `glyph_mark` both branches call.
3. **`chord_staff` also copies the engraving voice number**: A1 derives it from the staff, so a member moved to its
   anchor's staff must take the anchor's number too (S7.2 item 3 names staff and clef).
4. **`build_score_source` stays 24** (S12: 24 -> 23): the five-line `spell_voice` call became one `spell_part` call,
   one statement either way.
5. **The line split lives in `driver_sidecar` (`_line_split`, 63 -> 73), not in `grip_perform`**: the humanisation
   layer never imports domain types (A006; `humanisation.engine.SourceNote` is a Protocol for that reason), and the
   line rule (`theory.voice_line`) reads `Note`s. `grip_perform` pairs by position only. The probe Notes carry degree
   1: the sidecar holds no degree and no line reader reads one (the `.note` re-read's convention, S4.6).
6. **`_performed_note` 11 -> 10, not 12; "the group's fill" is not computed separately.** With `inter` measured to the
   next strictly later onset, every member reads the same record (keyed by the shared performed onset), the same
   label, lead role, `inter` and next note; its own pitch enters the fill only through a string's ring
   (`string_ring.fill_into`) and a connection fill's re-attack cap (`_connection_fill`, which lowers only a fill above
   1). Every keyboard mix has no ring and fills at or below 1 (`data/humanisation/mix/harpsichord.yaml`: 1.0 / 0.5 /
   0.92), so a keyboard chord's members share one fill -- measured: 91 of 91 Q1 chords release together. On a bowed
   double stop the member whose own pitch re-attacks would release at that re-attack, which is the string's physics;
   no chord is composed on a bowed instrument today. Documented in the docstring.
7. **`compare`'s "moved" is max(removed, added)**, so a changed note counts once (as before) and an added note counts
   once; the committed test "an inserted note moves nothing" is restated to 1 (the inserted note itself).
8. **S10's shared B4/B5 docstring row is split**: the three legacy producers (their members unmarked, read lowest) are
   written here; `playability/playability.py` (per-part reach) is B5's (OUTSTANDING 7).

### OUTSTANDING (carried)

1. **B7, the loader and `GripPlan`'s rates** -- unchanged from B0.
2. (cleared in B3) one `.lines` decoder.
3. **B8, one class definition** -- unchanged (B2's note on the window builder stands).
4. **B5, the stack members' raises** -- unchanged from B0 (16 capriccio stack groups carry a raised member; B5's
   `unwarranted_chromatic` on members must license each through the line's ascent).
5. (cleared) B4's BEFORE -- read against `D:\q1\g3d_before_perf`. **For every later step:** B4 MOVED 5 `.ly` and 10
   `.human.mid` (listed above). A later step's mechanical Q1 diffed against `D:\q1\g3d_before` will show those 5 `.ly`
   as moved (B4's, attributed here); diff it against a B4-tree compose instead (`D:\q1\g3d_b4_after_perf`, performed,
   holds every file) or subtract exactly those five.
6. (cleared) `section_join`'s docstring records `.lines` (S7.1).
7. **B5, `playability/playability.py:1-12`'s "nothing triggers it yet"** -- S10's shared B4/B5 docstring row; it
   speaks of per-part reach, which B5 builds.

## B5+B6 -- Checker sonority and per-part reach, then the span 12

2026-10-09. Same worktree, HEAD `9630dcaee`; nothing committed by this step. **Both Q1s read: B5 PASSES, B6 PASSES**
(below). Two Q1s, one per step, so each move is attributed to its own cause.

### B5 -- what changed (statement counts by `check_m008._statement_lines`, `output\build_scratch\m008.py`)

- `src/checker/piece_checker_sonority.py` (new, **10**; `sounding` 2, `hands_cross` 2, `shared_key` 2, `steps_on_any`
  2): S4.3's predicates exactly, plus the `Members` type and `NO_MEMBERS` (an immutable empty mapping: the line-only
  reading, the default every sonority function takes so the episode crossing gates and every partial fixture read as
  before).
- `src/checker/piece_checker.py` (Gf; 38 -> **39**; `check_piece` 28 -> **29/30**): `members = voice_members(notes)`
  after `by_voice`, passed as `members=` to `_check_ranges`, `_check_exposed_seconds`, `_check_chromatic_warrant`,
  `_check_cross_relations`, `voice_crossing_faults`, `voice_unison_faults` (0 statements); facade docstring (lines vs
  sonority).
- `piece_checker_geometry.py` (10 -> **11**; `_check_ranges` 11): one `range` fault per out-of-range SOUNDING pitch.
- `piece_checker_chromatic.py` (58 -> **64**; `_check_cross_relations` 22 -> **20**, new `_natural_against` 2;
  `_check_chromatic_warrant` 16 -> **11**, new `_line_note_licit` 7 and `_unwarranted` 4): a member takes the HARMONIC
  warrant with its line note's ascent (`_ascent_slot`, unchanged and importable); members join both sides of the cross
  relation, across voices; the line's three warrants and its message text are byte-identical.
- `piece_checker_struck_second.py` (29 -> **29**; `_pair_faults` 14 -> **13**, `_steps_on` 5): builds its own
  `voice_members`; the first (line or member) pitch pair a literal 2nd apart that neither part steps on from, through
  `steps_on_any` on the next contiguous attack's sounding pitches.
- `piece_checker_crossing.py` (36, unchanged; `_persistent_relation_faults` 26 **untouched**): the two relations are
  `hands_cross(sounding(na), sounding(nb))` and `shared_key(...)`; docstrings.
- `piece_checker_exposed_seconds.py` (38 -> **41**; `_check_exposed_pair` 19 -> **20**, new `_exposed_at` 2): the 2nd
  between any sounding pitches; the pedal test reads the part sounding the second's LOWER pitch; leap isolation stays
  the line note's.
- `src/playability/playability_part_reach.py` (new, **34**; `part_reaches` 13, `_hand_of` 7, `part_reach_faults` 9):
  S5.3. A part of a body stating no hand_span rides the actuator of its instrument whose compass is the part's (the
  `bass_window` precedent) when the instrument is a keyboard (2+ actuators, every one a `span` hand); each co-onset
  group of 2+ pitches must pass `ActuatorReach.can_hold`.
- `piece_checker_hand_reach.py` (6 -> **8**): `hand_reach_faults(..., parts=())` appends one `hand_reach` per part hit
  ("one hand strikes [..], which it cannot hold: at most 3 keys within N semitones, inside its own range").
- `src/driver_pipeline.py` (78/80, **+0**; `_gate_and_score` 18): the one call gains `parts=part_reaches(scoring)`
  (an import, which M008 does not count).
- `src/driver_capability.py` (53 -> **54**; `part_instrument` 8 -> **9**): `monophonic=fields["max_simultaneous"] ==
  1`.
- Docstrings: `playability/playability.py` (the reach is live; OUTSTANDING 7 cleared), `realizer/realize_support.py`,
  `episode/pseudo_third.py`, `planner/arioso_struck.py` (their unmarked members are read by the sonority kinds; R2's
  record in the first two).
- Docs (S10's B5 rows): `docs/Tier4_Specs/piece_checker.md` (input invariants with the line rule; which kinds read
  lines, which the sonority, `hand_reach` per part); `docs/Tier1_Normative/laws.md` L004 (read on the sounding
  envelope, R1); `docs/Tier2_Architecture/playability.md` S7 (the live keyboard reach: hand-spanned bodies, per part,
  the bass window; "The single live check" retitled "The range check"; `monophonic` derived) and S7's "Consequence for
  new instruments"; `docs/Tier3_Design/duetto_genre.md` S3.3a (the double is an unmarked member; the sonority kinds
  and the per-part reach read it; **R2: the one-hand tenth and `_drop_parallels`' WARNING veto recorded, no finding**)
  and S9.2; `docs/Tier3_Design/toccata.md` S6c "Head-only vertical checks" (no longer head-only; **R2: `certify`'s
  WARNING veto recorded beside Device D's, no finding**); `src/checker/_readme.md`, `src/playability/_readme.md` (the
  new modules, and the missing `playability_hand_reach.py` entry).

### B6 -- what changed

- `data/instruments/harpsichord.yaml:35, 48` `span: 10 -> 12`; header (:4-13) restated: 12 is the general harpsichord
  hand span by the 2026-10-09 ruling, equal to R8's; `body_reach` still substitutes a formation's stated span; its
  readers named. `sectional_chordal.bass_window` (7) **untouched**.
- `tools/research/census_nvoice_seats_test.py:154-164` restated: the instrument's span EQUALS `R8_HAND_SPAN` (the
  `body_reach` identity kept).
- Docs: `docs/Tier2_Architecture/playability.md` S10 (span 12 recorded; organ/clavichord keep 10, piano 12) and its
  `span` method text (:175 called 10 "a tenth" and 12 "an octave-and-a-fourth": both wrong, now a minor seventh and
  the octave); `docs/Tier3_Design/nvoice_parts.md:1348` (the general span is 12 for the harpsichord now);
  `docs/Tier3_Design/toccata.md` S6c ("Doubling is not drawn at T1", T1's span-10 record annotated), S6c.5 and S6d.2
  item 5; `tests/instrumentation_playability_test.py:284` comment (span 12; the test holds at 12).

### Tests (E008/E009; run at the end, only the added and edited files)

- `tests/piece_checker_grip_test.py` (new): one MUST-REJECT per sonority kind, each with its line-only twin shown
  silent (`range`, `unwarranted_chromatic`, `unresolved_struck_second`, `voice_crossing`, `voice_unison`,
  `cross_relation`, `exposed_second`), and an UNMARKED Device-D-shaped double crossing on the envelope; accept: the
  struck-second twin stepping on through its next grip, an LH grip in octaves with the RH line NOT `parallel_perfect` /
  `beat_octaves` / `metric_parallels`, the predicates' unit cases.
- `tests/playability_part_reach_test.py` (new): keyboard_2's two parts ride right/left hand at span 12, max 3;
  `keyboard_4_hands` and `recorder_duo` have no per-part reach; MUST-REJECT an LH dyad of 13, four keys in one hand,
  Device D's tenth (filed `hand_reach`, warning, voice 1); an octave (12) passes -- it FAILED at span 10 before B6's
  yaml change (run then: the falsifier); a chordless part, even one visiting the other hand's keys, reports nothing;
  `monophonic` False for a harpsichord hand, True for a recorder.
- `tools/research/census_nvoice_seats_test.py` (restated), `tests/instrumentation_playability_test.py` (comment).
- **Result: 110 passed.** **Falsified against HEAD** (the six edited checker modules copied aside, `git checkout --`,
  run, copied back): all 8 checker must-rejects FAIL on HEAD's checker, 11 of 11 pass on B5's. Lawcheck
  (`lawcheck_run.py`, plain and `--new-only`, every touched module and test): clean.

### Q1 B5 (S8.2: `.note`/`.mid`/`.ly`/`.human.mid` identical everywhere; chordless `.trace` identical; capriccio/duetto `.trace` new WARNING lines only)

`tools\q1.py compose D:\q1\g3d_b5_after_perf N2,X,SQ,DA,CS,T,K,C,V,G3D --performed` (foreground, valid, 54 folders,
log `D:\q1\g3d_b5_after_perf.log`), then `tools\q1.py diff D:\q1\g3d_b4_after_perf D:\q1\g3d_b5_after_perf`
(`D:\q1\g3d_b5_diff.txt`): **1,538 files identical** -- every `.note`, `.mid`, `.human.mid`, `.ly`, `.mxl`; differing
`{'.trace': 5, '.txt': 62}`.

- **5 `.trace`, exactly B0a's five Device D duetto pieces**, each gaining only `hand_reach` WARNING lines from the
  per-part reach (one per tenth double, 10 in all = B0a's 10 groups) and its count line: `DA duetto_D_37` bar 33
  beat 4.25 [35, 50]; `SQ duetto_Am_1002` bar 21 beat 4.5 [33, 48]; `duetto_Dm_1002` bar 21 beat 3.5 [38, 53];
  `duetto_G_1002` bar 21 beats 4.25 [38, 54] and 4.5 [37, 52]; `duetto_G_1004` bar 19 beats 3.5 [42, 57], 4.5 [42, 57],
  4.75 [40, 55], bar 20 [40, 55], bar 20 beat 1.5 [38, 54] -- all 15-16 semitones in the lower part's one hand.
  **No envelope crossing, unison, cross relation or exposed second anywhere; no new ERROR in any genre** (the one
  error in the root is invention Dm 1005's, present in the BEFORE root).
- **The capriccio's traces are unchanged**: its 80 sequence-stack thirds (16 with a raised member) and its arioso
  octave add no fault of any kind -- every raised stack member carries the harmonic warrant (OUTSTANDING 4 cleared).
- `.txt`: the four duetto items' `batch_summary.txt`/`_compose_stdout.txt` (the warning counts) and their
  `_compose_stderr.txt` (the console's copy of the new lines). **A shell quoting slip** wrote this root to
  `D:q1g3d_b5_after_perf` (drive-relative, inside the worktree); it was moved to `D:\q1\g3d_b5_after_perf` before the
  diff, but every `_compose_stderr.txt` logs its output paths, so all of them read as differing.
  `output\build_scratch\b5_txt_paths.py` normalises each root's path spelling and compares line MULTISETS (a
  multi-seed item interleaves its workers' logs): what remains is the duetto lines above and the woven sinfonias'
  load-dependent speculative-walk log (B0-B4). Nothing else moved.

### Q1 B6 (S8.2: everything but the capriccio identical; capriccio notes move via `bass_window` only)

`tools\q1.py compose D:\q1\g3d_b6_after_perf ... --performed` (foreground, valid, 54 folders, log
`D:\q1\g3d_b6_after_perf.log`), `tools\q1.py diff D:\q1\g3d_b5_after_perf D:\q1\g3d_b6_after_perf`
(`D:\q1\g3d_b6_diff.txt`): **1,459 files identical**; differing `{'.note': 11, '.mid': 22, '.ly': 11, '.mxl': 11,
'.artefacts': 9, '.trace': 16, '.txt': 66}`.

- **11 of the 12 capriccio pieces moved** (all six G3D capriccio items; `capriccio_Dm_1000` of the default idiom is
  unchanged). Notes moved (`tools\research\probe_notes_moved.py`, B5 -> B6): sequence C 18/1557 (1000: 15, 1001: 3), Dm 2/1517;
  arioso C 357/1211 (1000: 90, 1001: 267), Dm 47/1156; chordal C 112/1389, Dm 85/1369. **All via `bass_window`**: it is
  the one composing reader of the instrument span (grep: every other `load_instrument_reach` caller reads compass or
  strings, and every `body_can_hold` caller passes `body_reach`/`reach_bodies` at a stated span), and
  `sectional_sections.stamp_plans` hands its window to EVERY capriccio's opening support (its inner parts), its
  chordal body (the arioso's too) and its approach -- not only the chordal idiom, which is why the sequence and arioso
  items move as well (design S8.2 says "struck-support / chordal-body notes"; the opening support and the approach
  are struck supports). The traces show exactly that: `L2s inner part` (opening, approach), `L2s chordal body`,
  `L2v chordal`, `L2s close seat` (the bass the approach ends on), the arioso entry's octave (`capriccio_C_1001`
  arioso: "the hands cannot hold 35 with what sounds" -- the hand-spanned body at 12, against the changed inner
  parts), and the fault lists that follow. No new ERROR; warning counts move both ways (e.g. chordal C 1000 39 -> 35,
  arioso C 1000 19 -> 22).
- **5 duetto `.trace`** (and their stderr): exactly the 10 `hand_reach` lines B5 added, the span in their text
  reading `within 12 semitones` instead of 10 -- the ruled value itself; nothing else (compared with CR stripped).
  Predicted before the run. S8.2's B6 row lists only "duetto per-part reach lines for 11-12 st spans (if any) vanish":
  none vanish (B0a: every tenth is 15-16 st), and the text move is the ruling's own number in the line B5 writes.
- `.txt`: the capriccio items' summaries, stdout and stderr; the duetto stderr (the span text); the woven sinfonias'
  noise. Everything else in every other genre identical, scarlatti included.

### What differed from the design, and why

1. **Smaller/split functions**: `_check_chromatic_warrant` 16 -> 11 (not ~20: the line's three warrants moved to
   `_line_note_licit`, the message to `_unwarranted`, so the member check is one statement); `_check_cross_relations`
   22 -> 20 (not ~25: `_natural_against`); `_pair_faults` 13 (not ~19); no `_exposed_at` growth beyond 2.
2. **A member has no retrieved-gesture warrant either** (S4.3 names "no figural warrant"; the retrieved-final key
   contract reads a line's next note, and a retrieved final is stamped soprano + bass). Harmonic warrant only.
3. **Per-part reach treats a single key as always holdable** (the `body_can_hold` convention): the design's "a
   chordless keyboard_2 piece ... always fits" holds only so, since `can_hold` also tests the hand's RANGE and a line
   may visit the other hand's keys (S001, the union compass). A group of 2+ is held to the hand's count, span AND range,
   as S5.3 states.
4. **`members` is a defaulted keyword (`NO_MEMBERS`)** on every sonority function, not required: the episode crossing
   gates (`render_certified_context`, `render_finalise`) call the two detectors directly on line-only `by_voice`, and
   their behaviour must not change; `check_piece` always passes the real members.
5. **`hand_reach_faults(parts=())`** defaults to no parts (the committed `tests/hand_reach_test.py` calls it without).
6. **The per-part line names the span and the key count**, so B6 moved its text in five duetto traces (above). Kept:
   the operator reads the hand's limit in the line.
7. **Docs beyond S10's rows** (each was stating the old behaviour): `playability.md` S7's "single live check" and
   "Consequence for new instruments", the :175 interval names; `nvoice_parts.md:1348`; the toccata.md span-10 records
   annotated (not rewritten: they are T1's record); `src/playability/_readme.md`'s missing `playability_hand_reach.py`.

### OUTSTANDING (carried)

1. **B7, the loader and `GripPlan`'s rates** -- unchanged from B0.
2. (cleared in B3) one `.lines` decoder.
3. **B8, one class definition** -- unchanged (B2's note on the window builder stands). B8's search reads THIS step's
   predicates (`checker.piece_checker_sonority`) and `piece_checker_chromatic._ascent_slot`, and holds each hand by
   `playability_part_reach`'s hand (`part_reaches`), so the search and the checker share one reading (L017).
4. (cleared) the stack members' raises: licensed (Q1 B5, no `unwarranted_chromatic`).
5. **Every later step's BEFORE is `D:\q1\g3d_b6_after_perf`** (performed, the B6 tree, every file). Do not diff
   against `D:\q1\g3d_b5_after_perf`: its `_compose_stderr.txt` files log the mangled root path (above).
6. (cleared) `section_join`'s docstring.
7. (cleared) `playability/playability.py`'s "nothing triggers it yet".
8. **`tools/research/census_nvoice_seats.py:884`'s provenance string** still says R8's 12 is "not harpsichord.yaml's own span
   of 10", and the committed `data/mined/nvoice/seat_census_3v/census.yaml:14481` carries it. True when mined, stale
   since B6 (the file's span IS 12 now). The census's numbers do not move (it reads `body_reach` at R8's span), but
   changing the string changes what a re-run writes, so the fix is the string plus a census re-stage (a heavy pool,
   machine-locked) -- outside B6's file list. `tools/research/nvoice_finals_census.py:277` is a dated history entry and stays.

## B7+B8 -- Recipe key and plan (dark, grip: none), then the lockstep family (dark)

2026-10-09. Same worktree, HEAD `9630dcaee`; nothing committed. **Q1 read: B7+B8 PASS** (one Q1 for both steps:
both are dark; below). `data/genres/scarlatti.yaml` says `grip: none` at the end of the step (verified before the Q1).

### B7 -- what changed (statement counts by `check_m008._statement_lines`, `output\build_scratch\m008.py`)

- `src/common/domain_surface.py` (11 -> **13**): `SurfaceRecipe.grip`, `_FAMILIES` gains `"grip"`, `GRIP_NONE = "none"`
  (the one name the planner and the GRIP table share); docstring (six families).
- `src/surface/surface_recipe.py` (12): the constructor passes `grip=block["grip"]`; messages say six families.
- `tests/surface_fixtures.py`, `tests/genre_block_keys_test.py`, `tests/surface_contract_test.py`: their recipe / block
  fixtures gain `grip` (the block is closed and now requires it).
- `data/genres/scarlatti.yaml`: `grip: none` with its comment.
- `src/common/domain_grip_plan.py` (new, **38**; `grips_fit` 8, `_fits_hand` 4): `GRIP_CLASSES_UPPER`, `GripHabit`,
  `GripStyle` (with `share`), `GripPlan`, `grips_fit`.
- `src/common/domain_figure_plan.py` (22 -> **24**; `__post_init__` 13 -> **14**): `grips: GripPlan | None = None` and
  the `grips_fit` assert.
- `src/planner/grip_plan_load.py` (new, **79**; `parse_grip_plan` 16, `_hand` 11, `load_grip_plan` 9): S6.3's exact
  keys (with B0b's mined `rows_excluded` keys, OUTSTANDING 1), rows as counts only (width 8 / 5, stay + enter == chain
  bars, hits <= trials, an upper row with a built class), subsets parsed to (signature -> (positions, count)), the
  style tables against `common.grip_classes`' rows/columns, `shape_by_band.edges` asserted equal to `BAND_EDGES`, and
  coverage of `figure_plan.yaml`'s cells (both hands).
- `src/planner/grip_plan.py` (new, **60**; `_walk` 21, `draw_grip_plan` 12): `grip_body_bars`, `draw_grip_plan`
  (S6.4 steps 1-5 on salts 923/929), `trace_grip_plan` (`L1 Grips`, returns at once without grips), `_style` (the
  table's style facts carried on the plan).
- `src/planner/figure_plan.py` (48 -> **51**; `figure_plan_for_piece` 2 -> **5**; `draw_figure_plan` 23 untouched):
  `grip_bars=` (empty draws nothing) -> `replace(plan, grips=draw_grip_plan(...))`.
- `src/composition_model/periodic.py` (Gf, 102 -> 103; `build_spans` 17 -> **18**): `grip_bars=grip_body_bars(...)` at
  the figure-plan call and `trace_grip_plan(...)` after it.
- `src/surface/surface_grip.py` (new): the `GRIP` table (B8 completes it).
- `src/surface/surface_render.py` (29 -> **30**; `render_surface` 20 -> **21**): the grip family after the contracts,
  `spell_and_emit(..., grips=grips)`; the `L2s` line is not extended.
- Docs: `docs/Tier1_Normative/grammar.md` surface_block ("all six required", `grip: "none" | "lockstep"`);
  `docs/Tier3_Design/surface_algebra.md` S3 (the dispatch sketch) and S4 (the sixth family, S6.7's content, after the
  grip channel; "No family passes grips yet" replaced); `data/genres/_readme.md` (six keys); `src/surface/_readme.md`,
  `src/planner/_readme.md`, `src/common/_readme.md`.

### B8 -- what changed

- `src/common/grip_classes.py` (new, **20**): OUTSTANDING 3 cleared -- the grip CLASSES (`upper_interval`,
  `lower_shape`, `lower_class`, `band`, `OTHER`, `UPPER_INTERVALS`, `ROLES`, `LOWER_SHAPES`, `BAND_EDGES`, `BANDS`)
  moved verbatim from `analysis/keyboard_grips_shape.py` (now **12**: `Label`, `line_role` only), so the miner and the
  candidates price one class (the surface may not import `analysis/`, A009). Importers repointed:
  `analysis/keyboard_grips.py`, `_chain.py`, `_table.py`, `tests/keyboard_grips_test.py`; `src/analysis/_readme.md`.
- `src/emission/grip_emit.py` (14 -> **18**; `grip_notes` 12, new `line_attacks` 2, `window_pitch` 4): B2's note --
  the ONE window builder the emission and the search's preview both call.
- `src/surface/surface_grip_context.py` (new, **50**; `_planned_hand` 14, `grip_scene` 12): the SCENE -- the lines
  spelled by `spelled_lines` on a copy of exactly the tail's input, each planned onset asserted on a line note of
  exactly the planned value, each part's hand from `part_reaches` (B6's OUTSTANDING 3 note).
- `src/surface/surface_grip_candidates.py` (new, **55**; `candidates` 24): S6.5 -- RH third/sixth/octave/fifth below,
  LH octave/third/fifth/sixth/5-3/6-3/6-4 above, at window-mode pitch; dropped and counted by `class` (the sounding
  class is not the built one: `common.grip_classes`), `member`, `warrant` (`pitch_is_licit` with the line's
  `_ascent_slot`), `reach` (`can_hold`), `unmeasured` (P = 0 in the mined table); style in nats; degree = chord letter
  (member) or position letter, read in the span's stamped key.
- `src/surface/surface_grip_cost.py` (new, **71**; `_struck` 20, `verdict` 17): hard `key` and `struck 2nd` (decided,
  or PENDING to the next planned onset, departure past the span for the RH, failed for the LH); marginal warnings
  (envelope crossing per overlapping note, weak-beat exposed 2nd with the checker's leap-isolation and pedal tests,
  cross relation against the other hand's lines in the slot window).
- `src/surface/surface_grip_search.py` (new, **76**; `search_grips` 24, `_step` 21): the exact joint DP over the union
  timeline, state = each hand's last decision + open obligations, cost (W, U, S) lexicographic, "none" first in
  candidate order, no budget, no greedy completion; the LH class relation to the previous grip of its run.
- `src/surface/surface_grip.py` (**36**; `lockstep_grips` 16, `_none_reason` 9, `_trace` 8): `GRIP = {"none":
  no_grips, "lockstep": lockstep_grips}`; lockstep emits once more to run `assert_grips` on the emitted notes against
  the preview, and traces `L2g` with every none's reason.
- `src/surface/surface_contract.py` (18 -> **38**; `assert_grips` 14, `_grip_groups` 6): S6.6 item 5 on emitted notes;
  the pre-existing `(pc + 1) % 12` line got its `# lawcheck: L028` justification (the lawcheck flagged the edited
  module).

### Tests (E008/E009; only the added and edited files, at the end)

- `tests/grip_plan_load_test.py` (new): the mined table loads and covers its figure plan; MUST-REJECT a missing key (x3),
  an extra key, a negative count, stay_hits > stay_n, a movement identifier in a row (text and number), a band edge
  off the class definition, a figure cell without its subsets entry; a six-16th cell needs none.
- `tests/grip_plan_test.py` (new): MUST-REJECT `FigurePlan` with a grip on a 16th, off the 8th grid, misaligned, a class
  on a bar without RH grips, RH grips without a class; a zero-rate row draws nothing; RESTATE copies the bar before's
  indices (with the no-restatement twin); five seeds: eligible, seeded, body bars only, the figure plan's roles/cells/
  shifts/lower cells identical with and without grips; `grip_body_bars` by recipe; the trace silent without grips.
- `tests/surface_recipe_test.py` (new): MUST-REJECT a block without `grip`, an empty `grip`, an unknown key at dispatch;
  `none` strikes nothing; the shipped scarlatti declares a bound key.
- `tests/surface_grip_test.py` (new): **the role-table worked bar** (E F G over I in a third passage -> C D E below, the
  F's third passing; the root C5 -> the sixth E4, all from the mined table); an LH octave of G3 refused by compass
  (`reach`) and a member taken; **an unresolved struck 2nd never chosen** (ii, F4 over the LH's E4, both leaping;
  the octave would cross, so none wins, traced `struck 2nd`) with its stepping-on twin struck; **a crossing grip loses
  to none** with its low-LH twin struck; **none traced with its reason** (`reach`) when every candidate is illegal;
  the contract: MUST-REJECT an RH grip above its line, at its line's pitch, an LH grip below its bass, span 13, four
  keys, a key in both hands, a grip off its planned onsets (a 16th / a cadence span), a preview mismatch.
- Edited, re-run: `tests/keyboard_grips_test.py`, `tools/research/mine_keyboard_texture_test.py`, `tests/surface_contract_test.py`,
  `tests/genre_block_keys_test.py`, `tests/emit_test.py` (grip_emit refactor).
- **Result: 114 passed.** Lawcheck (`lawcheck_run.py`, every touched module and test): clean. M008: every count above;
  the tightest are `grip_plan_load.py` 79/80 and `surface_grip_search.py` 76/80.

### Q1 (S8.2 rows B7 and B8: everything identical, including scarlatti)

**Predicted before the run** (from one `grip: none` compose of scarlatti C/1 into `output\build_scratch\b7_none`:
`.note`, `.mid`, `.ly`, `.trace` equal B6's): every file identical except the four scarlatti `.brief` files, which
serialise the resolved brief's `surface:` recipe and so gain the one line `grip: none` -- the recipe key itself, the
step's object -- plus the woven-sinfonia stderr noise.

`tools\q1.py compose D:\q1\g3d_b8_after_perf N2,X,SQ,DA,CS,T,K,C,V,G3D --performed` (waited on another worktree's
machine lock, then valid: no INVALID marker, 54 folders, log `D:\q1\g3d_b8_after_perf.log`), `tools\q1.py diff
D:\q1\g3d_b6_after_perf D:\q1\g3d_b8_after_perf` (`D:\q1\g3d_b8_diff.txt`): **1,598 files identical** -- every `.note`,
`.mid`, `.human.mid`, `.trace`, `.ly`, `.mxl` in every genre, scarlatti's four included (no `L1 Grips`, no `L2g`, no
`.lines`). Differing: `{'.txt': 3, '.brief': 4}` -- the three woven-sinfonia `_compose_stderr.txt` (the known noise)
and exactly the predicted `+  grip: none` in `scarlatti_{C_1,G_2,Am_2,Dm_4}.brief`. **B7 and B8 PASS.** (B7 was not
proven separately: one root covers both dark steps, the task's allowance.)

### REHEARSAL (not the gate): lockstep switched on locally, three seeds

`scarlatti.yaml` set to `lockstep`, C/1, Dm/4, G/2 composed (`--mechanical --no-pdf`) into
`output\build_scratch\b8_rehearse\`, the switch reverted (verified `grip: none`) before the Q1. The family runs end to
end on all three (one bug found and fixed on the way: `assert_grips` called `voice_lines` positionally).

| Piece | RH grip onsets (S11.2 pred.) | LH grip onsets (pred.) | none RH / LH | errors | warnings vs G3c |
|---|---|---|---|---|---|
| C/1 | **0** (16 [11-21]) | **0** (22 [14-30]) | -- | 0 | 12 = 12, identical file |
| Dm/4 | 21 (20 [14-26]) | **86** (36 [22-48]) | 2 / 15 | 0 | 13, the same list |
| G/2 | **5** (15 [10-19]) | 33 (37 [23-50]) | 1 / 9 | 0 | 15, the same list |

- Every line row equals G3c's (`output\build_scratch\b8_line_rows.py`: grips stripped through `.lines` /
  `mark_lines`, the rest equal B6's `.note` multiset), 0 errors, the warning lists identical to G3c's;
  `tools\research\grip_scan.py scan` over the three: no fault; `.lines` written for Dm/4 and G/2 only (RH grips below a line).
- RH classes struck: thirds and sixths, an octave and a fifth (Dm/4); LH: octaves, thirds, a few sixths and fifths --
  **no triad at all**. None reasons: `key` (a grip on a key the other hand sounds), `reach`, `member`, one `warning`.
- **Three departures from S11's prediction, each a B9 hard stop or near it** (OUTSTANDING 9-11): C/1 grips nowhere
  (11.4 item 7); pooled none shares RH 3/29 = 10.3% (at 11.4 item 6's 10% line) and LH 24/143 = 16.8% (prediction
  <= 15%, stop at 30%); LH density on Dm/4 2.4x the median prediction.

### What differed from the design, and why

1. **`GripHabit` and `GripStyle` on `GripPlan`** in place of the bare `upper_rate` / `lower_rate` (OUTSTANDING 1
   cleared): the rate is the row's STATIONARY grip-bar share on the chain, enter / (1 - stay + enter), derivable from
   the row S6.3 mined (no re-mine of a dark table); the habit also carries stay, enter and the piece's chain bars,
   onsets and passages, which `L1 Grips` traces. The style tables ride the plan because the surface reads no table
   and knows no slice (A005: the plan carries what the executor needs).
2. **`GripPlan` carries `grid` and `shortest`**: `grips_fit` cannot test "a grip only on an eligible onset" without the
   mined eligibility.
3. **New modules beyond S12's list**: `common/grip_classes.py` (OUTSTANDING 3), `surface_grip_context.py` and
   `surface_grip_cost.py` (the search would cross 80 otherwise).
4. **Candidate drops beyond S6.5's words**: `class` (a diatonic third that sounds 2 or 5 semitones after the window
   mode is no mined third) and `unmeasured` (P = 0: the corpus never wrote it, so no ranking can price it). Both are
   construction of the candidate set, not checker-severity vetoes.
5. **Degrees are read in the span's stamped key** (`spec.from_key`, what `render_surface` stamps), by letter, so a grip
   engraves its own letter even in a bar minted in another key; the design's "assert the two keys agree where a grip
   is minted" is therefore not needed and would have crashed a re-keyed bar.
6. **`assert_grips` runs inside `lockstep_grips` on a second (identical) emission** rather than in `render_surface`,
   keeping `render_surface` at 21 statements and `none` byte-identical.
7. **The warning units are marginal counts per overlapping note pair** (crossing, exposed 2nd), and the cross relation
   is read against the other hand's LINES in the slot window only -- approximations of the checker's report in the
   conservative direction; the rehearsal's warning lists equal G3c's on every piece.
8. **`.brief` moves in Q1** (four files, `grip: none`): the resolved recipe is serialised there; predicted, not a
   surprise, and not a musical file.

### OUTSTANDING (carried; 1 and 3 cleared here)

1. (cleared) `GripPlan`'s rates -- the stationary share (above).
2. (cleared in B3) one `.lines` decoder.
3. (cleared) one class definition -- `common.grip_classes`; the window builder shared (`grip_emit.window_pitch`).
4. (cleared) the stack members' raises.
5. **Every later step's BEFORE** -- now `D:\q1\g3d_b8_after_perf` (performed; the B8 tree; its scarlatti `.brief`
   carries `grip: none`).
6. (cleared) `section_join`'s docstring. 7. (cleared) `playability.py`.
8. **`tools/research/census_nvoice_seats.py:884`'s provenance string** -- unchanged from B6.
9. **B9: a piece can draw no grip.** The plan follows S6.4 exactly, and a drawn row with a low ENTER over a piece's
   short chain may never enter: C/1 draws RH stay 0.89 / enter 0.04 over 32 chain bars and LH 0.90 / 0.06 over 41 ->
   P(no entry) ~ 0.27 and ~ 0.08, and both happened. The rows' rate floor (R3, 0.05 per eligible onset) is a SONATA's
   long-run rate; a 50-bar piece has a third of a sonata's chain, so S11.4 item 7 ("every piece grips") is not a
   property of the draw. A design decision (e.g. condition the chain walk on at least one entry, or scale by length)
   for the B9 owner / operator; not a builder's fix.
10. **B9: the LH never strikes a triad.** S6.6's style term is -log P(shape | band), minimised per onset, so the mode
    of each band always wins (third over 5/3, octave below 48) -- the search is mode-seeking, never sampling the
    measured mix. S11.3 predicts triads ~15-30% of LH grips; the rehearsal struck 0 of 119. A design question (the
    objective cannot reproduce a distribution), not a code fault.
11. **B9: "none" shares at or near the S11.4 item 6 line.** RH 10.3% pooled (`key` dominates: an RH grip below its
    line meets the LH line's key) and LH 16.8%; and LH density on Dm/4 (86 onsets, 47% of LH onsets) far above
    S11.2's 36 [22-48] -- its drawn LH row (stay 0.90) is one long passage over 57 chain bars. Three pieces are a
    rehearsal, not the gate; B9's four-piece compose decides.

## B8b -- Orchestrator rulings D1 (a piece grips in both hands) and D2 (the LH shape is sampled), dark

2026-10-09. Same worktree, HEAD `9630dcaee`; nothing committed. Two design decisions taken by the orchestrator under
the operator's unattended mandate on OUTSTANDING 9 and 10, recorded at the top of `design.md` as **orchestrator
rulings D1 and D2** with their reasons, and built. Both DARK: `data/genres/scarlatti.yaml` says `grip: none`
(verified before the Q1). **Q1 PASSES** (below); the rehearsal shows D1 working and D2 NOT delivering triads (a
departure reported for B9, OUTSTANDING 10).

### What changed (statement counts by `check_m008._statement_lines`, `output\build_scratch\m008.py`)

- `src/planner/grip_plan.py` (60 -> **72**; new `_gripping_walk` **8**, `draw_grip_plan` 12 -> **14**, `_habit` 2,
  `_walk` 21 untouched): **D1** -- `_gripping_walk` runs `_walk` on the hand's stream as before; while the walk grips
  nowhere it is redrawn, the row kept, on `random.Random("grip-redraw:<seed>:<salt>:<k>")` (k = 1, 2, ...; a string
  seed is sha512-derived, deterministic across processes and clear of every integer salt stream), at most
  `_REDRAWS = 64` times, then `assert any(gripped)` naming the row, the chain length and ruling D1. **D2** -- after both
  walks, one uniform per LH grip onset in bar and index order on `random.Random(seed + _TARGET_SALT)`, `_TARGET_SALT =
  937` (clear of 907/911/919/923/929), carried as `GripPlan.lower_u`; the walks' streams are untouched, so a plan
  that needed no redraw is the B8 plan plus its uniforms. `L1 Grips` gains `, <n> redraws` per hand. Module docstring
  steps 2 and 6.
- `src/common/domain_grip_plan.py` (38 -> **53**; new `GripStyle.target` **11**, `grips_fit` 8 -> **10**):
  `GripHabit.redraws`; `GripPlan.lower_u: tuple[tuple[float, ...], ...]`; `GripStyle.target(band, u)` -- the first
  shape, in the mined table's order (`shape_by_band` as loaded, `common.grip_classes.LOWER_SHAPES` order), whose
  integer cumulative count exceeds `u * total` (no float accumulation), `""` for a band never filled, `u` asserted in
  [0, 1); `grips_fit` refuses `lower_u` misaligned with the bars, a per-bar count other than the LH grip count, or a u
  outside [0, 1). Module docstring.
- `src/surface/surface_grip_context.py` (50 -> **51**; `_planned_hand` **14**): `Planned.u` (None for the RH) from
  `lower_u[b][j]`.
- `src/surface/surface_grip_candidates.py` (55 -> **60**; `candidates` 24 -> **26**, `_style` 7 -> **9**): the LH
  onset's target (`style.target(band(bass), u)`, an LH planned onset without a u refused) costs 0 in `_style`, and the
  candidate is marked `Candidate.target`; every other shape keeps -log P. Module docstring.
- `src/surface/surface_grip_search.py` (76 -> **76**; `_class_term` 6): the target's class relation is 0 too (its
  WHOLE style cost is 0), one condition added to an existing statement. Docstring. W, U, hard rules unchanged.
- `src/planner/grip_plan_load.py` **untouched** (79/80).
- Docs: `design.md` -- the rulings block (top), S0 item 6, S6.1's table (the target row), S6.4 step 2 (D1), step 6
  (D2 targets), step 7 (trace), the data shape (`lower_u`, the as-built habit), S6.6's LH style term (the target, and
  the consequence for class keeping), S9's plan-draw row, S11.2 (restated for D1), S11.3 (restated for D2), S11.4
  item 7 (restated for D1); `docs/Tier3_Design/surface_algebra.md` S4 (the sixth family); `src/planner/_readme.md`,
  `src/surface/_readme.md`.

### Tests (E008/E009; only the edited files, at the end)

- `tests/grip_plan_test.py` (edited): MUST-REJECT a `lower_u` at 1.0, below 0, two uniforms for one LH onset, none for
  it, one on a bar without an LH grip, misaligned bars (with the fitting twin carried); MUST-REJECT a row that never
  enters -- the redraw bound's assert ("gripped nowhere"; it replaces B7's "a zero-rate row draws nothing", which
  ruling D1 makes a refusal); a sparse row (stay 0.5, enter 0.2) on a two-bar chain whose FIRST walk enters nowhere in
  either hand (seed 1: RH 1 redraw, LH 3, found by `output\build_scratch\b8b_sparse_seed.py`) ends with >= 1 grip
  onset per hand, the row unchanged, and the same plan on the same seed (redraws and uniforms included); the five-seed
  figure-plan check also asserts >= 1 onset per hand and one u in [0, 1) per LH onset.
- `tests/surface_grip_test.py` (edited): the scene builder gives LH onsets a u; every measured shape of each band is
  its own target at its quantile's midpoint (u = 0 the first, u near 1 the last); MUST-REJECT u = -0.01 and 1.0 at
  the mapping; under vi with a bass A3 (band 55-59) the target THIRD, FIFTH and the **5/3 triad A C E** are each struck
  at their quantile (it was the third every time before D2); the target SIXTH (F4, off vi) is dropped as `member`
  and the best survivor by -log P -- the third -- is struck, as without a target.
- Re-run, not edited: `tests/grip_plan_load_test.py`, `tests/surface_recipe_test.py`, `tools/research/grip_scan_test.py`.
- **Result: 79 passed** (47 in the two edited files, 32 in the three re-run). Lawcheck (`lawcheck_run.py` over the
  five modules and two tests): clean (exit 0). M008: every count above; tightest `surface_grip_search.py` 76/80,
  `grip_plan_load.py` 79/80 untouched.

### Q1 (dark: everything identical, scarlatti included)

Predicted: identical (at `grip: none` the planner draws no grip plan, so neither the redraw nor the uniforms run;
the recipe and so the `.brief` are unchanged). `tools\q1.py compose D:\q1\g3d_b8b_after_perf
N2,X,SQ,DA,CS,T,K,C,V,G3D --performed` (foreground, valid: no INVALID marker, 54 folders, the same five pre-existing
`exit 1` items as the BEFORE root; log `D:\q1\g3d_b8b_after_perf.log`), then `tools\q1.py diff D:\q1\g3d_b8_after_perf
D:\q1\g3d_b8b_after_perf` (`D:\q1\g3d_b8b_diff.txt`): **1,603 files identical**; differing `{'.txt': 2}` --
`CS_sinfonia_recorder_trio_C` and `SQ_sinfonia_C` `_compose_stderr.txt`, the known woven-sinfonia noise. Nothing
moved. **B8b PASSES.**

### REHEARSAL (not the gate): lockstep switched on locally, the four pieces

`scarlatti.yaml` set to `grip: lockstep`; C/1, G/2, Am/2, Dm/4 composed in parallel (`tools\compose.py --genre
scarlatti --home-key <K> --seed <N> --out output\build_scratch\b8b_rehearse --mechanical --no-pdf`, logs
`output\build_scratch\b8b_rehearse_<K>.log`); the switch REVERTED and `grip: none` verified before the Q1. Read with
`output\build_scratch\b8b_rehearse_report.py` (trace, line rows against the B8 Q1's scarlatti `.note` = G3c's,
warnings against `output\g3c_base\log_*.txt`, shapes through `common.grip_classes`) and
`output\build_scratch\b8b_targets.py` (the plan recomputed from seed and body bars, each LH target against what was
struck).

| Piece | RH grip onsets planned / struck (S11.2) | LH planned / struck (S11.2) | none RH / LH (reasons) | redraws RH / LH | errors | warnings vs G3c |
|---|---|---|---|---|---|---|
| C/1 | 7 / 6 (16 [11-21]) | 26 / 23 (22 [14-30]) | 1 (key) / 3 (reach 2, key 1) | **1 / 1** | 0 | 12 = 12, same list |
| G/2 | 6 / 5 (15 [10-19]) | 42 / 33 (37 [23-50]) | 1 (key) / 9 (reach 6, member 3) | 0 / 0 | 0 | 15 = 15, same list |
| Am/2 | 6 / 6 (same plan as G/2) | 42 / 38 | 0 / 4 (reach 2, member 2) | 0 / 0 | 0 | 20 = 20, same list |
| Dm/4 | 23 / 19 (20 [14-26]) | 101 / 88 (36 [22-48]) | 4 (key 3, warning 1) / 13 (member 5, reach 5, key 3) | 0 / 0 | 0 | 13 = 13, same list |

- **Line rows unchanged** in all four (grips stripped through `.lines`, the rest equal the B8 Q1's `.note` multiset);
  **0 checker errors**; every warning list identical to G3c's; `tools\research\grip_scan.py scan output\build_scratch\
  b8b_rehearse`: **no fault**; `.lines` written for all four (RH grips below their line).
- **D1 works:** C/1, which gripped nowhere in B8's rehearsal, now grips in both hands after one redraw each (RH 7
  planned in one passage, LH 26 in three). G/2, Am/2 and Dm/4 needed none, so their plans are B8's (Dm/4's 101 LH
  planned = B8's 86 struck + 15 none).
- **"none" pooled:** RH 6 / 42 = **14.3%** (`key` 5 of 6: an RH grip below its line on a key the LH line sounds), above
  S11.4 item 6's 10% line; LH 29 / 211 = **13.7%** (`reach` 15, `member` 10, `key` 4), inside the 15% prediction.
- **RH intervals struck:** third 25, sixth 9, octave 1, fifth 1 -- a mix, as before.
- **LH shape mix struck** (182 grips): octave 80 (44%), third 79 (43%), sixth 16 (9%), fifth 6 (3%), **triad 1 (0.5%)**
  (Dm/4, a 5/3) -- against the corpus 3rd 32%, 8ve 28%, 3+ 21%, 6th 7%, 5th 7%. Per piece: C/1 8ve 12 3rd 9 5th 1 6th
  1; G/2 3rd 19 8ve 12 6th 2; Am/2 3rd 16 8ve 16 6th 5 5th 1; Dm/4 8ve 40 3rd 35 6th 8 5th 4 5/3 1.
- **Why D2 did not deliver the mix** (`b8b_targets.py`, all 211 LH planned onsets): the TARGETS are the measured mix
  (octave 77, third 62, fifth 23, sixth 17, triads 32 = 15%), and the target was struck at 122 (58%): octave 72 of 77,
  third 39 of 62 (18 went none), sixth 6 of 17, fifth 4 of 23, **triads 1 of 32** -- 21 triad targets struck a third
  instead, 3 an octave or a sixth, 7 none. A triad target yields when S6.5 drops it: each close triad is legal only on
  ONE bass role (5/3 on the root, 6/3 on the third, 6/4 on the fifth: every tone a member) and within the LH compass
  (top <= 65, so a 5/3 needs a bass <= 58 and a 6/3 or 6/4 <= 56-57), whereas `shape_by_band` is conditioned on the
  band only, not on the bass's role; the same holds for fifth and sixth targets. The per-candidate drop reasons are
  not traced (L2g names a reason only when EVERY candidate drops), so the attribution to `member` / `reach` is read
  from the rule, not measured per onset.
- **LH class kept** on consecutive gripped LH line notes: C/1 7/14 (50%), G/2 16/22 (73%), Am/2 13/30 (43%), Dm/4
  31/64 (48%) -- below the corpus's 79-83%, as S6.6 now predicts (independent targets).

### What differed from the design (as the task stated it), and why

1. **The target's WHOLE style cost is 0, its LH class relation included** (D2 says "the target costs 0"). Kept, the
   class-relation term (-log(1 - 0.79) = 1.56 nats on a class change) beats the target whenever the previous grip's
   class has P(shape | band) above ~0.2 -- the search would stay mode-seeking inside runs and "the target is chosen
   when legal" would not hold. Every other shape keeps its full cost, class term included.
2. **The redraw streams are string-seeded** (`"grip-redraw:<seed>:<salt>:<k>"`), not integer salts: `seed + salt + k`
   collides with the LH stream (923 + 6 = 929) and with other pieces' streams. Deterministic in the seed (sha512).
3. **The uniforms ride their own salt (937)** rather than the hand's walk stream, so a redraw never shifts them and a
   plan that needed no redraw is B8's plan unchanged.
4. **B7's test "a zero-rate row draws nothing" became a must-reject** (D1 refuses such a row at the bound). No mined row
   has enter 0 (the first chain bar is an enter trial and every kept row has grips).
5. **No test of a target losing on W** was kept: the fixture tried (vi, bass A3, RH line D4) also makes every
   alternative an unresolved struck second, so it proves nothing about W; the W-before-S ranking is unchanged code,
   covered by B8's "a crossing grip loses to none".

### OUTSTANDING (carried; 9 cleared here)

1-4, 6, 7. (cleared earlier.)
5. **Every later step's BEFORE** -- now `D:\q1\g3d_b8b_after_perf` (performed; the B8b tree).
8. **`tools/research/census_nvoice_seats.py:884`'s provenance string** -- unchanged from B6.
9. (cleared) a piece can draw no grip -- ruling D1: C/1 grips in both hands after one redraw each.
10. **B9: D2 does not produce LH triads.** The targets follow P(shape | band), but 31 of 32 triad targets (and 19 of 23
    fifth, 11 of 17 sixth) are dropped by S6.5 -- one bass role per triad shape, members only, the LH compass at 65 --
    and yield to the third or octave: struck mix 8ve 44% / 3rd 43% / 6th 9% / 5th 3% / 3+ 0.5% against the corpus's
    28 / 32 / 7 / 7 / 21. The cause is that the target's distribution is not conditioned on what the onset can
    legally take (the bass's chord role, the room under 65); a remedy is a design decision for B9 (e.g. the target
    drawn from P(shape | band) restricted to the onset's LEGAL shapes, renormalised -- still the planner's u, mapped
    at the surface over the survivors; or the miner's shape table keyed by the bass's role). Also: LH class keeping
    falls to 43-73% (corpus 79-83%) with independent targets.
11. **B9: "none" shares.** RH pooled 14.3% (`key` 5 of 6), over S11.4 item 6's 10% hard-stop line; LH 13.7%, inside.
    LH density on Dm/4 (101 planned, 88 struck) stays far above S11.2's 36 [22-48] (its row: stay 0.90 over 57 chain
    bars). RH counts on C/1, G/2, Am/2 (6-7 planned) sit under S11.2's quartiles (the drawn RH rows are sparse: C/1's
    enter 0.04, G/2's stay 0.00). B9's four-piece compose decides.

## R -- Review findings

2026-10-09. Same worktree, HEAD `9630dcaee`; nothing committed. Two reviews of B0a-B8b (architecture, correctness)
returned 13 findings; each was re-verified against the source before it was touched. **Q1 read: R PASSES** (below);
`data/genres/scarlatti.yaml` still says `grip: none`. Debris removed first: `tools/check_piece_cli.py.orig` / `.rej`,
left by the correctness review's mutation patch (the live file was confirmed to carry `mark_lines`).

### The findings, verdict by verdict

| # | Lens, sev. | Finding | Verified? | Verdict |
|---|---|---|---|---|
| A1 | arch, major | the scorer reads grip tones as the line (S13.2 risk 1 missed it) | **Yes**: `_melodic_intervals` walked raw voice notes; `_harmonic_quality` took the first co-onset member in list order; `tension_measure.carriers`' register averaged every top-voice note. The design's "read one note per voice per attack" was false | **fixed** |
| A2 | arch, major | the grip search keeps copies of the checker's per-vertical rules (L017) | **Yes**: `_cross_relations` called `licit_raise_of` without `into_slot` and read only the other hand's lines; `_exposed` re-implemented `_check_exposed_pair`; `_SECONDS` duplicated `_SECOND_CLASSES` (as did `piece_checker_exposed_sustain`) | **fixed** |
| A3 | arch, major | the line ROLE defined twice (miner vs candidates) | **Yes** (`keyboard_grips_shape.line_role` vs `surface_grip_candidates._ROLE_BY_INTERVAL`) | **fixed** |
| A4 | arch, minor | `part_reach_faults` and `surface_contract._grip_groups` group co-onset notes themselves | **Yes** | **fixed** |
| A5 | arch, minor | doc drift: S13.2's "recorded in their `_readme`s" (no record existed); `common/_readme` silent on D1/D2; `snap_chord_onsets` docstring | **Yes**, all three | **fixed** |
| A6 | arch, minor | `scarlatti_genre.md` has no S4 G3d entry, against S10 | **Yes** | **fixed** |
| A7 | arch, minor | OUTSTANDING 8: `census_nvoice_seats.py:884`'s "span of 10" | **Yes** | **string fixed**; the census RE-STAGE is OUTSTANDING (below) |
| C1 | corr, major | `tests/perf_render_chord_roll_test.py:178` asserts the played length B4 removed | **Yes**: offs {60: 883, 64: 883, 67: 883}; the test was never restated at B4 (a miss in B4's gate: its test list ran only the files it added/edited) | **fixed** (restated) |
| C2 | corr, major | B6's span 12 breaks `tools/research/nvoice_finals_census_test.py:112`; design S5.2's "no other reader" is false; `runtests.cmd` never runs `tools/*_test.py` | **Yes**, all three: `hold_models`' `instrument_file_span` model reads the file's span | **fixed** (test restated, strings, S5.2, a `tools` root in `runtests.cmd`); the finals census re-stage OUTSTANDING |
| C3 | corr, major | the search's hard `key` rule has no falsifying test | **Yes** | **fixed** (must-reject test, falsified) |
| C4 | corr, minor | an octave grip engraves its chord letter, not its line's (S3.3) | **Yes**: the probe's G#3 octave got degree 6 (A) under a G# line | **fixed** |
| C5 | corr, minor | the search's cross relation reads another warrant than the checker | **Yes** (same as A2) | **fixed** with A2 |
| C6 | corr, minor | `assert_grips` checks one direction only | **Yes** | **fixed** |
| C7 | corr, minor | the candidates' `member` drop is a veto beyond ERROR kinds and playability; the LH boundary counts a struck 2nd failed | **Yes** -- and it is a DESIGN rule (S6.5 "members only"; S6.6 item 4 "the one conservative boundary") | **OUTSTANDING** (a design decision for B9's owner, analysis below) |

No finding was rejected.

### What changed (statement counts by `check_m008._statement_lines`, `output\build_scratch\m008.py`)

**A1 -- the scorer reads LINES.** `src/scorer/evaluation_scorer_smoothness.py` (25 -> **21**; `_melodic_intervals` 11
-> **7**): each voice's `theory.voice_line.voice_lines` line, contiguous pairs only, so a grip tone (or a legacy
unmarked member) is never a melodic step; `_smoothness_by_voice` and `_mean_interval` read it through it.
`evaluation_scorer_harmonic.py` (32 -> **28**; `_harmonic_quality` 25 -> **21**): the two voices' interval is between
their line notes (the accumulation order unchanged). `tension_measure.py` (39 -> **43**; new `_by_bar` 7, `carriers`
13 -> **10**): the REGISTER carrier averages the top voice's LINE notes; density and dissonance still read every
sounding note (a chord is denser and sounds against the other part), as does `_key_correlation`. Module docstrings and
`src/scorer/_readme.md` (lines vs sonority; `tension_measure.py` listed). Design S13.2 risk 1 corrected (the scorer
named, what reads lines and what reads the sonority, and why).

**A2/C5 -- one home for the per-vertical rules.** `src/checker/piece_checker_sonority.py` (10 -> **38**): `SECOND_CLASSES`
and `struck_second` (2), `raised_natural(pitch, slot, into_slot)` (5: None when diatonic, else `licit_raise_of` WITH the
line's ascent), `leap_isolated` (9, moved verbatim from `piece_checker_exposed_seconds._leap_isolated_index`),
`exposed_second(...)` (11: the whole one-vertical weak-beat test -- beat, minimum length, pedal on the second's lower
pitch, leap isolation -- in the checker's order). The checker calls them: `piece_checker_exposed_seconds.py` (41 ->
**18**; `_check_exposed_pair` 20 -> **8**; `_exposed_at` and `_leap_isolated_index` gone into the sonority module),
`piece_checker_chromatic._check_cross_relations` (20 -> **17**; `raised_natural`, the ascent slot read once per line
note), `piece_checker_struck_second.py` (29 -> **28**) and `piece_checker_exposed_sustain.py` (Gf, 43 -> **42**; its own
`_SECOND_CLASSES` copy folded too). The search calls the same functions: `src/surface/surface_grip_cost.py` (71 ->
**70**; `_exposed` 5, `_cross_relations` 13, `verdict` 17): the struck 2nd by `struck_second`; the exposed 2nd by
`exposed_second` on the grip's sounding pitches where the line note alone made none; the cross relation by
`raised_natural` with the grip line's `_ascent_slot` for the grip's tones and each other-hand note's own `_ascent_slot`
for its raise, over the other hand's line notes AND its grip tones the state holds (`other_grips`). The module
docstring states the two over-counting approximations that remain (a crossing / exposed 2nd once per overlapping note
pair; a natural tone against a raise the grip's own line already meets) and the one reading the state bounds
(grip-against-grip reads the other hand's grips the state carries; two grips of one natural in one slot share one
window mode, so they differ only where the lines change form inside the slot). Design S4.3 records the module as
built; `src/checker/_readme.md`, `src/surface/_readme.md`.

**A3 -- one role reading.** `src/common/grip_classes.py` (20 -> **23**): `chord_role(pc, reference_pc, members)` (3;
asserts every role is a mined `ROLES` name), with the one-home `PITCH_CLASSES`. The miner's
`analysis/keyboard_grips_shape.line_role` (12 -> **11**) calls it with the DCML label's members (unchanged table);
`surface_grip_candidates.line_role` (**7**) calls it with the slot chord's members, each member's role its stacked-third
LETTER step above the root letter (`theory.chord_letters.member_letters`: 0/2/4/6 -> root/third/fifth/seventh, an odd
step no role). `_ROLE_BY_INTERVAL` deleted. The letter steps equal the deleted table on every interval, so no candidate
moves. **Re-mined into scratch** (`tools\research\mine_keyboard_texture.py --db D:\projects\serenda\corpus\scarlatti.db --out
output\build_scratch\r_figure_plan.yaml --grips-out output\build_scratch\r_grip_plan.yaml`): `grip_plan.yaml` byte-
identical (`cmp`), `figure_plan.yaml` identical modulo line endings. `src/common/_readme.md`.

**A4/C6 -- one grouping; the contract both ways.** `src/playability/playability_part_reach.py` (34 -> **36**;
`part_reach_faults` **11**): each part's line notes (`voice_lines`) with their `voice_members`, so a lost marker or an
unequal-duration overlap is refused here as in every sonority reader (playability may import `theory`; lawcheck A009
clean). `src/surface/surface_contract.py` (38; `_grip_groups` 6 -> **3**, `assert_grips` 14 -> **17**): the groups
are `voice_lines` + `voice_members` (any marked member); `assert_grips` also asserts every PREVIEWED onset was emitted
("lost between the search and the tail's grip channel").

**C4 -- the octave's degree.** `surface_grip_candidates.candidates` (26, unchanged count): an `octave` candidate
carries its line note's own degree (`line.degree`, stamped with the line in the span's key, so it engraves the line's
letter); member tones keep their chord letter, a passing tone its position's. Module docstring; module 60 -> **63**.

**A5 -- doc drift.** `src/analysis/device/_readme.md` (`device_recover` reads a track's rows raw -- bass by mean pitch,
density by row count; off the grip path) and `src/mix/_readme.md` (`duo_trades_plan._seat_move`; trades ride only
two-harpsichord formations); design S13.2 names the two tools there (tools carry no `_readme`); `src/common/_readme.md`
(`domain_grip_plan.py`: `lower_u`, `GripHabit.redraws`, `GripStyle.target`, the `lower_u` fit); `humanisation/chords.py`
(`snap_chord_onsets`: the lowest member is the head of an UNMARKED group -- a bare `.mid` -- never of a marked grip).

**A6 -- the genre doc.** `docs/Tier3_Design/scarlatti_genre.md` S4 item 3 gains the **G3d** entry (the design's
pointer, the rulings R1-R4 / D1 / D2, S11's prediction as restated, the B8b rehearsal's departures, Bob's spot-check,
what is not addressed, status DARK); G3's "does not address" points at it; the Status line names G3d. Design S10
records why the entry lands now (the dark steps moved no scarlatti note; B9 is the audible step).

**A7/C2 -- the census strings, the test, the gate.** `tools/research/census_nvoice_seats.py` (`hand_span_source`: the file now
states R8's 12, which the census does not read) and `tools/research/nvoice_finals_census.py` (`span_source`, the `HOLD_FILE`
model text and `hold_models`' docstring: the file model now equals `r8_span12`; the dated 2026-09-18 history entry at
:277 stays, a record). `tools/research/nvoice_finals_census_test.py::check_hold_models_read_the_instrument_and_apply_r8`
restated as B6 restated the seat census test: the file model's span IS `R8_HAND_SPAN`; an octave stretch is held by
both models; a 13-semitone stretch refused by both. Design S5.2 corrected (the one tool reader of the file span).
**`runtests.cmd`** gains a `tools` root (`tools` from the repo root, `--ignore tools\lab --ignore tools\callgraph`, which
keep their own roots; collection verified: 1,343 tests) with the header's record of why.

**C1.** `tests/perf_render_chord_roll_test.py::check_a_rolled_chord_in_a_consort_voice_is_phrased_before_the_roll`
restated for S7.4 item 4: every member releases together at the group's phrased length (inter x fill); its must-reject
half kept (the phrased length is far longer than the 9-tick roll gap it was once phrased against).

### Tests (E008/E009)

- `tests/surface_grip_test.py` (edited): **MUST-REJECT a grip on a key the other hand holds** (C3: the best-styled
  third C4 under the RH E4 on the LH's held C4 -> none, traced `key`, `verdict(...).hard == "key"`); **an octave grip
  carries its line's degree** (C4: iv borrowed in C, the line G#4 degree 5 -> octave G#3 degree 5, the chord letter A /
  degree 6 shown as the rejected reading); **the cross relation reads the other hand's ASCENT** (A minor, the LH F#3
  stepping to G#3 into V: an RH grip F4 is 1 warning; the no-ascent reading is shown None; the falling twin 0);
  **it reads the other hand's GRIPS** (V of A minor, an RH grip G4 against an LH grip G#3: 1 warning, 0 line-only);
  **the contract refuses a chosen grip the emission lost** (C6); **the surface and the miner read one role** (V7 of C,
  all twelve pcs agree; MUST-REJECT a role outside `ROLES`).
- `tests/scorer_line_reading_test.py` (new): a grip tone is no melodic step (smoothness 1.0 with or without it; the
  raw walk's 0.5 shown); an unmarked group reads its lowest; harmonic quality reads the line note (a grip listed
  before its line changes nothing); the register carrier ignores grips while density counts them.
- `tests/playability_part_reach_test.py` (edited): the groups are the line rule's -- a marked LH grip reported; MUST-
  REJECT a lost marker (two unmarked members beside a grip tone).
- `tests/perf_render_chord_roll_test.py`, `tools/research/nvoice_finals_census_test.py` (restated, above).
- **Falsified** (`output\build_scratch\r_falsify.py`, monkeypatching the guarded rule back): the key test FAILS with the
  key veto deleted, the ascent test FAILS with `_ascent_slot` returning None, the grips test FAILS with `other_grips`
  emptied.
- **Run** (the touched files, the two the review reported failing, and every test file importing an edited module --
  42 files): **601 passed, 4 failed** -- the 4 are `tests/tension_measure_test.py`'s pre-existing fixture failures (its
  `Fraction(step, 7)` onsets are off the 3840-tick grid, `ticks_identity`; the same 4 fail at HEAD, the correctness
  review's list), unchanged. Lawcheck (`lawcheck_run.py --new-only`, every edited module, test and tool): clean (exit 0);
  a plain run reports two L028 on lines R did not write (`evaluation_scorer_harmonic.py`'s return, `tension_measure.
  _dissonance_of`'s `% 12`). M008: every count above; nothing near a cap (largest `surface_grip_cost.py` 70/80).

### Q1 (dark; predicted before the run)

**Predicted** (`output\build_scratch\r_scorer_predict.py` over `D:\q1\g3d_b8b_after_perf`: every chordless piece's
pre-R reading reproduces its trace and the new reading equals it exactly; the pieces with same-voice groups listed with
their new values): only the SCORER lines move, in exactly the nine pieces with same-voice chords -- the four
default-idiom capriccios (sequence stacks: smoothness, smoothness_v0, mean interval, harmonic quality, tension_dtw)
and the five Device D duettos (smoothness, smoothness_v1, mean interval) -- with their items' `batch_summary.txt` and
`_compose_stdout.txt` summary rows; the checker refactor, the per-part grouping and the surface changes byte-identical
(the search is dark at `grip: none`).

`tools\q1.py compose D:\q1\g3d_r_after_perf N2,X,SQ,DA,CS,T,K,C,V,G3D --performed` (foreground, valid: no INVALID
marker, 54 folders, the same five pre-existing `exit 1` items; log `D:\q1\g3d_r_after_perf.log`), `tools\q1.py diff
D:\q1\g3d_b8b_after_perf D:\q1\g3d_r_after_perf` (`D:\q1\g3d_r_diff.txt`): **1,581 files identical** -- every `.note`,
`.mid`, `.human.mid`, `.ly`, `.mxl`, every scarlatti file; differing `{'.trace': 9, '.txt': 15}`:
- **9 `.trace`, exactly the predicted nine** (`DA duetto_D_37`; `G3D capriccio_C_1000/1001`, `capriccio_Dm_1000/1001`;
  `SQ duetto_Am_1002`, `duetto_Dm_1002`, `duetto_G_1002`, `duetto_G_1004`), every changed line a score line
  (`smoothness`, `smoothness_v*`, `mean_interval_st`, `harmonic_quality`, `tension_dtw` -- checked: no other line), each
  value the predicted one (e.g. `capriccio_C_1000` smoothness 0.5504 -> 0.5632, harmonic quality 0.6108 -> 0.6145;
  `duetto_D_37` mean interval 3.3499 -> 3.3308). The capriccio's stacks are thirds in its runner (voice 0), so its
  line now steps where the raw walk read the third as a leap; Device D's tenth sits in voice 1.
- 12 `.txt`: those six items' `batch_summary.txt` and `_compose_stdout.txt` -- only the summary rows' smooth / stepw /
  mean_iv / harm_q columns; and the three woven-sinfonia `_compose_stderr.txt` (the known noise).
Nothing else moved. **R PASSES.** Every move is A1's fix, the design's own correction of S13.2 risk 1 (R1 allows the
capriccio and duetto to move by a shared-path fix, attributed here).

### What differed from the reviews' wording, and why

1. **`_harmonic_quality` was changed too** (A1 named it only as the design's false claim): one defined pitch per voice
   is the line note; reading "whichever member the list holds first" was order-dependent (the predictor could not
   even reproduce the duetto's traces from its `.note` without that order).
2. **`piece_checker_exposed_sustain`'s own `_SECOND_CLASSES`** -- a third copy the review did not name -- folded into
   `SECOND_CLASSES` with the other two.
3. **The roles come from the slot chord's stacked-third letters** (`member_letters`), the design's spelling authority
   (S3.3), so the surface keeps no interval -> role table; on every interval the letter step equals the deleted table.
4. **The cross relation is still a marginal approximation** (documented in `surface_grip_cost`'s docstring): exact
   reading of every other-hand grip in the slot would put the whole slot's decisions in the DP state; the window mode
   makes the missing case (two grips of one natural pc in one slot, different forms) arise only where the lines
   themselves change form in the slot.
5. **The census artefacts were not re-staged** (OUTSTANDING 12): a re-stage records the code state of the tree it runs
   on, and this tree is uncommitted and mid-change.

### OUTSTANDING (carried; 8 superseded by 12)

1-4, 6, 7, 9. (cleared earlier.)
5. **Every later step's BEFORE** -- now **`D:\q1\g3d_r_after_perf`** (performed; the R tree).
8. (superseded by 12) the census provenance string -- the string is fixed in the tool.
10. **B9: D2 does not produce LH triads** -- unchanged from B8b, and now joined to 13: the `member` rule is the cause of
    most dropped triad targets.
11. **B9: "none" shares** -- unchanged from B8b.
12. **Re-stage the two N-voice censuses** (`tools/research/census_nvoice_seats.py` -> `data/mined/nvoice/seat_census_3v/
    census.yaml`; `tools/research/nvoice_finals_census.py` -> `data/mined/nvoice/finals_census/`), machine-locked, on the tree to
    be committed, each with a dated re-stage note. Analysis: the seat census's numbers do not move (it reads
    `body_reach` at R8's 12), only `inputs.hand_span_source`'s text; the finals census's `instrument_file_span` column
    moves (measured at the file's 10, now the file's 12 = `r8_span12`) and its `hands.span_source` / `models` text.
    Neither is on any compose path. To do at the commit gate, not in a dark step.
13. **B9 (design decision): the candidates' `member` drop and the LH boundary.** S6.5 builds LH grips from chord members
    only and admits an RH non-member only as the parallel passing third/sixth of a non-member line note; `_rejection`
    drops anything else as `member`. That is a CONSTRUCTION rule of the design, but it vetoes music no checker ERROR
    kind and no playability rule refuses (a diatonic non-member is not `unwarranted_chromatic`), against the
    2026-10-07 ruling unless S6.5 counts as an operator ruling (the operator approved the design, not this rule by
    name). It is also the measured cause of D2's missing triads (B8b: 31 of 32 triad targets dropped; one bass role
    per triad shape). Options for B9's owner: (a) rule `member` an explicit construction rule and record it under *Out
    of the rut*; (b) price a non-member tone in S (its corpus share: 90% of LH added tones are members, W1-02 a)
    instead of dropping it, leaving the ERROR kinds and playability the only hard rules -- this changes the search's
    candidate set and must be predicted before B9's compose. Separately, the LH's last attack in a span counts an open
    struck 2nd as failed (S6.6 item 4, "the one conservative boundary"): stricter than the checker at that one attack;
    the cure is the cadence's first bass pitch as an LH `departure` (plumbed like the RH's from
    `driver_pipeline.cadence_notes` through `render_surface`), a signature change across the render path -- also B9's
    owner's call. Neither moves anything at `grip: none`.

## B9 -- Audible (first attempt: HARD STOP on S11.4 item 6)

2026-10-09. Same worktree, HEAD `9630dcaee`; nothing committed. **Verdict: STOPPED, nothing delivered.** Every check of
S11 passes except one: the RH "none" share pooled over the four pieces is 6 of 42 planned onsets = **14.3%**, over S11.4
item 6's line (RH > 10%: "the register model is wrong"). B9's own written prediction (`scarlatti_genre.md` S4 G3d,
committed before the switch) said this line was expected to fire. `data/genres/scarlatti.yaml` is back at
`grip: none` (verified; `tests/surface_recipe_test.py` 6 passed after the revert), so the tree is the R tree plus docs.
No Bob (the operator, 2026-10-09: *"no need for bob, i'll audition"*), so S11.5 was not run.

### What changed (no source module edited by B9)

- `docs/Tier3_Design/scarlatti_genre.md` S4 G3d, FIRST: **B9's own prediction** (R's search changes can only add
  warning units, so the four repeat B8b's rehearsal or strike a few fewer; RH "none" ~14%, so S11.4 item 6 expected to
  fire), the operator's **no-Bob** ruling replacing S11.5's read; after the run, the B9 outcome under *Status* (no *As
  built*: B9 has not passed). G3's "What G3 does not address" already points at G3d (R).
- `docs/Tier3_Design/scarlatti_grips/design.md` S11.5: superseded for B9 by the no-Bob ruling (the paragraph kept as
  the record of what a read was to look for).
- `data/genres/scarlatti.yaml`: `grip: lockstep` for the gate, Q1 and the four composes; then **back to `none`** with a
  comment naming this stop. `docs/Tier3_Design/surface_algebra.md` S4's last line and `tests/surface_recipe_test.py`'s
  docstring follow the yaml (each said "none until B9"; now "none until B9 passes").
- Statement counts: none changed. M008 re-measured on all 77 new or edited modules of G3d (`output\build_scratch\
  m008.py` over `git status`): over a cap only `composition_model/periodic.py` 103 (grandfathered, added 2026-06-22;
  +1 at B7) and three tools carrying an M008 opt-out marker (`tools/research/grip_scan.py` 92, `census_nvoice_seats.py`,
  `nvoice_finals_census.py`); no function over 30 outside those opt-out tools. Lawcheck on all 110 new or edited `.py`
  (modules, tests, tools): `--new-only` clean (exit 0); a plain run reports only the three pre-existing L028 already
  recorded at B4 and R (`ornament_realise.py:42`, `evaluation_scorer_harmonic.py:62`, `tension_measure.py:63`).

### The gate: the FULL test suite (every runtests.cmd root, 6 parallel pytest processes)

`output\build_scratch\b9_gate.py` under `tools\machine_lock.py run` (4 engine shards by file size, the `tools` root, the
three flat roots): **14,780 passed; 10 failed and 1 collection error, none caused by G3d**, each attributed:

| Failure | Why it is not this change's |
|---|---|
| `tests/score_video_test.py` (collection) | `publisher/video_letterbox.py` imports `imageio_ffmpeg`, absent from this venv; neither file is touched. The shard was re-run with `--continue-on-collection-errors` (`b9_gate_shard1.py`): 3,881 passed, 1 failed (next row) |
| `tests/counterpoint/law_metric_class_test.py::check_the_priced_solve_is_decline_only_and_removes_members` | fails identically on HEAD's tree (`git archive HEAD` into scratch, run with that tree's `src` first on the path); no import of a touched module |
| `tests/packaging_test.py::check_py_modules_lists_every_loose_src_module` | fails identically on HEAD: eight committed `src/` modules of other lanes (`driver_route`, `driver_weave_*`, ...) missing from `pyproject.toml`; no G3d module is a loose `src/` module |
| `tests/tension_measure_test.py` x4 | pre-existing (R: off-grid `Fraction(step, 7)` fixture onsets; the same 4 fail at HEAD) |
| `tests/import_root_test.py::check_only_the_sanctioned_bootstraps_survive`, `tests/pitch_table_single_home_test.py::check_each_pitch_table_is_written_once` | both scan committed, unmodified tools of other lanes (`tools/fortspinnung/*`, `tools/research/mine_journey_transitions.py`, `tools/toccata_*`) |
| `tools/blas_caps_test.py` x2 | first run in a suite since R added the `tools` root: a stale `argparse.Namespace` fixture without `walk_workers` (unmodified `tools/compose.py`), and two unmodified `tools/fortspinnung` scripts spelling a BLAS cap |

Out of G3d's scope (other lanes' committed files), so not fixed here; OUTSTANDING 14 below.

### Q1 (final, incl. B)

`tools\q1.py compose D:\q1\g3d_b9_after_perf N2,X,SQ,DA,CS,T,K,C,V,G3D,B --performed` (valid: no INVALID marker; log
`D:\q1\g3d_b9_after_perf.log`), `tools\q1.py diff D:\q1\g3d_r_after_perf D:\q1\g3d_b9_after_perf`
(`D:\q1\g3d_b9_diff.txt`): **1,562 files identical**; differing `{'.txt': 15, '.brief': 4, '.mid': 8, '.ly': 4, '.mxl':
4, '.note': 4, '.trace': 4}` plus 4 `.lines` AFTER-only and set B AFTER-only:
- **Every genre but scarlatti identical**, bar the three woven-sinfonia `_compose_stderr.txt` (known noise). The same
  five pre-existing `exit 1` items as every root (invention Am/Dm seed 1008, the accompanied canon, the duetto on harp
  and violin duo).
- **Scarlatti's four, all within S8.2's B9 row:** `.note` -- ADDED rows only (76 hunks, no row removed or changed);
  `.lines` new; `.trace` -- `L1 Grips` and `L2g` lines added, `L3` note counts, and the two scorer values that read
  every sounding note on purpose (R: `key_correlation`, `tension_dtw`); `batch_summary`/stdout the note count and
  `key_corr`; `.mid`, `.human.mid`, `.ly`, `.mxl` the grips themselves (`.ly` hunks are chords `<d'' f''>` where a note
  stood); `.brief` the recipe line `grip: none` -> `grip: lockstep` (the key itself, as B7's `.brief` move).
- **Set B** (absent from the BEFORE root, so its own counts only; `tools\q1.py published D:\q1\g3d_b9_after_perf`,
  `D:\q1\g3d_b9_published.txt`): 004 duetto A 0 errors / 15 warnings, 005 invention D 0/14, 006 prelude Bm 0/5, 008 0/0,
  009 cello Dm and Fm 0/0, 011 prelude_arch C 0/3, 012 organ trio C 0/7, 013 partite Dm 0/20, 014 partite Am 0/21;
  REFUSED: 003 (an invention: 64 walk draws over the development's keys, the BEFORE root's invention refusal), 007
  (consort `sinfonia_trio` no longer exists), 010 (weave: no subject admits its plan for seed 13). Against the
  published bundles 3 IDENTICAL, 7 MOVES (pre-existing drift of other lanes since publication; no B piece is scarlatti
  and the only B9 change is scarlatti's yaml, which no other genre reads).

### The four composes (S11) and the checks

`output\build_scratch\b9_compose4.py` under one machine-lock job (waited ~25 min on other sessions): C/1, G/2, Am/2,
Dm/4, performed, PDFs, into `output\g3d\` (logs `log_<K>_<seed>.txt`); all exit 0. Each `.note`, `.lines` and
`.human.mid` equals the Q1's G3D item byte for byte. Read with `output\build_scratch\b9_report.py flat output\g3d`
(`b9_report_g3d.txt`) and `tools\research\grip_scan.py scan output\g3d`. The numbers equal B8b's rehearsal exactly: R's search
changes moved no grip on these seeds.

| S11 item | Predicted | Measured | |
|---|---|---|---|
| 11.1 line rows | 0 moved | **0**: all four `.note` minus their grip rows (`.lines` + `mark_lines`) equal G3c's byte for byte (342 / 514 / 514 / 428 rows) | pass |
| 11.1 line-reading warnings | = G3c | the four warning lists equal G3c's (12 / 15 / 20 / 13), `literal_repeat` 0 | pass |
| 11.2 RH grip onsets C/1 | 16 [11-21], 8% | planned 7, struck **6** (2.9%) | below |
| 11.2 RH G/2, Am/2 | 15 [10-19], 4.5% | planned 6, struck **5** / **6** (1.5% / 1.8%) | below |
| 11.2 RH Dm/4 | 20 [14-26], 8% | planned 23, struck **19** (7.7%) | inside |
| 11.2 LH C/1 | 22 [14-30], 17% | planned 26, struck **23** (17.2%) | inside |
| 11.2 LH G/2, Am/2 | 37 [23-50], 20.5% | planned 42, struck **33** / **38** (18.3% / 21.1%) | inside |
| 11.2 LH Dm/4 | 36 [22-48], 20% | planned 101, struck **88** (48.6%) | far above (its row: stay 0.90 over 57 chain bars) |
| 11.2 accounting | realised = planned - none | holds per hand per piece (asserted) | pass |
| 11.3 RH intervals | thirds most, then sixths | third 25, sixth 9, octave 1, fifth 1 | pass |
| 11.3 LH shapes | triads appear (not 0); octaves low | octave 80 (44%), third 79 (43%), sixth 16 (9%), fifth 6 (3%), **triad 1** | triads 1 of 182 (OUTSTANDING 10) |
| 11.3 LH class kept | below 79-83% | 50% / 73% / 43% / 48% | as predicted |
| 11.3 both hands one onset | 0-5 per piece | 3 / 1 / 2 / **12** | Dm/4 above (its dense LH) |
| 11.3 "none" | RH <= 5%, LH <= 15% | **RH 14.3%** (key 5, warning 1), LH 13.7% (reach 15, member 10, key 4) | RH over |
| 11.4.1 errors | 0 | 0 in all four | pass |
| 11.4.2 new warnings | none | none (lists equal) | pass |
| 11.4.3 scan | no fault | `grip_scan scan`: no fault (Q1 items and `output\g3d`) | pass |
| 11.4.4 line row moved | none | none | pass |
| 11.4.5 CLI parity | equal | `check_piece` with the CLI's arguments on `.note` + `.lines` = on G3c's `.note` in all four (13 / 16 / 19 / 11 faults); the no-sidecar twin differs in all four (12 / 17 / 17 / 20): the sidecar is load-bearing | pass |
| **11.4.6 "none" pooled** | RH <= 10%, LH <= 30% | **RH 6 / 42 = 14.3%**; LH 29 / 211 = 13.7% | **STOP** |
| 11.4.7 a piece with no grip | none | every piece grips in both hands | pass |
| 11.4.8 Q1 | S8.2's list | inside it | pass |

### Diagnosis (the stop)

RH "none" is 6 onsets: `key` 5 (C/1 1, G/2 1, Dm/4 3) and `warning` 1 (Dm/4). A `key` none is an onset whose every RH
candidate below the line (third, sixth, octave, fifth) that survives membership, warrant and reach lands on a key the
LH sounds during it (S6.6 hard rule 2, playability) -- G3c's LH sits high (basses median 52-55, LH thirds and octaves
above them), so the RH's sixth or octave below a line around 64-72 meets the LH's line or grip. `s_g3c_room.py`'s
96-97% "clean candidate" figure, from which S11.3 predicted RH <= 5%, was counted BEFORE the no-shared-key rule and
before the LH's own grips existed, so it over-states the room. Two further facts bear on the line: the drawn RH rows
are sparse on three of four pieces (6-7 planned onsets: C/1's enter 0.04, G/2's stay 0.00), so the pooled denominator
is 42 and one onset moves the share by 2.4 points (a 95% binomial interval on 6/42 is about 5-29%); and the `key`
refusals are correct playability, not a fault of the search. Not a surprise (B8b measured it; B9's prediction named
it), so no second attempt was made: the cure is a design decision, not a builder's fix. Options for the orchestrator:
(a) give the RH candidates room the LH does not hold -- e.g. admit the RH grip ABOVE the line where every below-line
tone is on an LH key (W2-02: 47-58% of Scarlatti's RH holds sit above; S1.5 deferred it), or let a sounding LH
grip yield to an RH grip (the joint DP already prices both hands; today a planned LH grip and an RH grip compete only
through the key rule); (b) restate S11.4 item 6 for the sample size (a line on struck share per piece, or a minimum
of planned onsets before the pooled share binds). Either changes a ruled design line and must be predicted first.

### Deviations, and why

1. **The yaml was put back to `none` after the stop** (the task's allowed list names only the switch): a stopped
   audible step should not leave the shipped genre composing the refused music; the R root stays every next step's
   valid BEFORE.
2. **The four composes ran though the Q1 had already composed the same four** (the task's order): they are byte-equal
   to the Q1's items, so the checks hold for both; S11.4 item 9's "second recompose" is the order's, not a retry.
3. **S11.4.5 parity measured as the CLI's argument set on both trees** (G3d `.note` + `.lines` vs G3c `.note`): the
   compose's in-memory notes are not persisted, and the compose gate's own faults use arguments the CLI never passes
   (grid, spans); G3c's lines equal G3d's, so equal CLI faults is the parity S4.6 defines, and the no-sidecar twin
   shows the decoder is what makes it hold.
4. **No delivery, no README, no *As built*** (S11.4: a hard stop). `output\g3d\` keeps the four with PDFs for the
   orchestrator.

### OUTSTANDING (carried; 11 is now the stop)

1-4, 6, 7, 9. (cleared earlier.) 8. (superseded by 12.)
5. **Every later step's BEFORE** -- still `D:\q1\g3d_r_after_perf` (the yaml is back at `none`, so this tree composes
   it; `D:\q1\g3d_b9_after_perf` is the lockstep tree's root, with set B).
10. **D2 does not produce LH triads** -- unchanged: 1 of 182 struck (B9 = B8b), with 13.
11. **THE B9 STOP: RH "none" 14.3% pooled over S11.4 item 6's 10%** -- diagnosis and options above; the orchestrator's
    decision before B9 is attempted again. With it: S11.2's RH counts sit below their quartiles on C/1, G/2, Am/2
    (sparse drawn rows) and Dm/4's LH (88 struck, 48.6% of LH onsets; 12 onsets with both hands gripping) far above.
12. **Re-stage the two N-voice censuses** -- unchanged from R (at the commit gate).
13. **The candidates' `member` drop and the LH boundary** -- unchanged from R (a design decision; the measured cause of
    most dropped triad targets).
14. **Pre-existing suite failures in other lanes' committed files** (the gate table above): `blas_caps_test` x2,
    `import_root_test`, `pitch_table_single_home_test`, `packaging_test`, `law_metric_class_test`, `tension_measure_test`
    x4, and the venv's missing `imageio_ffmpeg`. None touches G3d; each fails on HEAD's tree or scans HEAD's unmodified
    files. They block "the full suite green" at any commit gate of this worktree; owner: the lanes named, or a
    housekeeping change -- the operator's call (no finding filed).

## B9-close -- rulings, delivery, census re-stage

2026-10-09. Same worktree, HEAD `9630dcaee`; nothing committed. The orchestrator took six decisions on B9's stop and
OUTSTANDING 10-14 under the operator's unattended mandate (2026-10-09: *"continue unattended as far as possible ... if
you need musical opinion, ask Bob. Make sensible decisions yourself"*), recorded as **ORCHESTRATOR RULINGS R-a..R-f**
at the top of `design.md` and in `scarlatti_genre.md` S4 G3d. **Verdict: B9 PASSES (on R-a), delivered; the census
re-stage (R-f) STOPPED on a corpus rebuild -- OUTSTANDING holds that one item for the orchestrator.**

### What changed

- `data/genres/scarlatti.yaml`: `grip: lockstep` (comment: B9 passed on R-a); `docs/Tier3_Design/surface_algebra.md` S4's
  last line and `tests/surface_recipe_test.py`'s docstring say lockstep is on.
- `design.md`: the R-a..R-f rulings block and a *Status* line (top); S6.5 *Construction rules, not vetoes* (R-c: `member`
  beside `class` and `unmeasured`); S6.6 hard rule 4 (R-d, accepted); S11.4 item 6 restated (R-a); S11.5 (R-b); S12's
  B10 row and B10 itself (R-c: LH triads by bass role, LH density, then the repeated chords); new S14 *As built*.
- `scarlatti_genre.md`: Status line; S4 G3d -- the rulings, *As built*, Bob's FLAWs attributed, *Status*.
- No source module changed. `tools/research/census_nvoice_seats.py` and `tools/research/nvoice_finals_census.py` received dated re-stage
  notes for R-f and were RESTORED (to R's text) when the re-stage stopped, so they claim no re-stage that did not happen.
- Scratch (`output\build_scratch\`): `close_none_key.py` (the unstruck planned onsets and what the other hand sounds),
  `close_key_probe.py` (R-a's attribution, below), `close_runs.py` (the confirming compose and the probes),
  `close_bob_bars.py` (Bob's bars: lines vs grip tones).

### R-a -- the "none" line re-read (no recompose)

The trace's `key` reason does not say WHICH of the other hand's notes holds the key (`_none_reason` reads the verdict
of the best-styled candidate against the other hand's line AND its grips). `close_key_probe.py` wraps the
`surface.surface_grip.verdict` that `_none_reason` calls (the search imports its own, so no decision changes) and, on
each `key`, re-reads the same verdict with the other hand's grips removed: still `key` -> the LINE holds it. Composed
`--mechanical --no-pdf` for the three pieces with a `key` none: each `.note` and `.lines` equals `output\g3d`'s byte for
byte, so the probe read B9's own decisions.

| Piece | RH `key` refusals | LH `key` refusals |
|---|---|---|
| C/1 | bar 50 (line E4, tone C4 = the LH line's C4): LINE | bar 50 (line C4, tone E4 = the RH line's E4): LINE |
| G/2 | bar 57 (line C5, tone E4 = the LH line's E4): LINE | -- |
| Dm/4 | bar 9 (A4, tone C#4 on the LH line): LINE; bar 32 (B♭3, tone G3): LINE; **bar 59 (G4, tone B♭3 = the LH's GRIP tone B♭3 over its G3): GRIP only** | bar 9, bar 58, bar 62: LINE |

So, by R-a's definition (exclude the `key` refusals against the other hand's LINE): **RH 2 / 42 = 4.8%** (Dm/4's grip
`key` and its `warning` still count), **LH 25 / 211 = 11.8%**. The orchestrator's first reading excluded all five RH
`key` refusals (1 / 42 = 2.4%); the probe shows one is against a grip the joint search chose, so it stays in. Either
reading is under the line (RH 10%, LH 30%): **S11.4 item 6 passes, and with it B9.** Per piece (all reasons ->
excluding LINE `key`): C/1 RH 1/7 -> 0/7, LH 3/26 -> 2/26; G/2 RH 1/6 -> 0/6, LH 9/42 -> 9/42; Am/2 RH 0/6, LH 4/42;
Dm/4 RH 4/23 -> 2/23, LH 13/101 -> 10/101.

### S11, predicted vs measured (the four of B9, unchanged)

| S11 item | Predicted | Measured | |
|---|---|---|---|
| 11.1 line rows | 0 moved | 0 (342 / 514 / 514 / 428 rows equal G3c's byte for byte) | pass |
| 11.1 line-reading warnings | = G3c | equal lists (12 / 15 / 20 / 13), `literal_repeat` 0 | pass |
| 11.2 RH grip onsets C/1, G/2, Am/2, Dm/4 | 16 [11-21], 15 [10-19], 15, 20 [14-26] | struck 6, 5, 6, 19 (planned 7, 6, 6, 23) | three below (sparse rows), Dm/4 inside |
| 11.2 LH grip onsets | 22 [14-30], 37 [23-50], 37, 36 [22-48] | struck 23, 33, 38, 88 (planned 26, 42, 42, 101) | three inside, Dm/4 2.4x (G3d.2) |
| 11.2 accounting | realised = planned - none | holds per hand per piece | pass |
| 11.3 RH intervals | thirds most, then sixths | third 25, sixth 9, octave 1, fifth 1 | pass |
| 11.3 LH shapes | triads appear | octave 44%, third 43%, sixth 9%, fifth 3%, triad 1 of 182 | NOT met -> G3d.2 (R-c) |
| 11.3 LH class kept | below 79-83% | 50 / 73 / 43 / 48% | as predicted |
| 11.3 both hands one onset | 0-5 per piece | 3 / 1 / 2 / 12 | Dm/4 above -> G3d.2 (density) |
| 11.3 "none" | RH <= 5%, LH <= 15% | R-a reading: RH 4.8%, LH 11.8% (all reasons: 14.3%, 13.7%) | inside on R-a |
| 11.4.1-5 errors, new warnings, scan, line rows, CLI parity | none / equal | 0 errors; no new warning; `grip_scan` clean; no line row moved; parity in all four | pass |
| 11.4.6 "none" pooled (restated, R-a) | RH <= 10%, LH <= 30% | RH 4.8%, LH 11.8% | **pass** |
| 11.4.7 a piece with no grip | none | every piece grips in both hands | pass |
| 11.4.8 Q1 | S8.2's list | inside it (B9's Q1, `D:\q1\g3d_b9_after_perf`) | pass |
| 11.4.9 second recompose / surprise | none | see *Step 2* and *R-f* below | -- |

### Step 2 -- the four were composed on this tree

The yaml switch is the only change since B9's composes. C/1 recomposed with B9's command (`tools\compose.py --genre
scarlatti --home-key C --seed 1 --out output\build_scratch\closeout_check`, performed, PDF; through `close_runs.py`):
`.note`, `.lines`, `.mid`, `.human.mid` and `.trace` equal `output\g3d`'s byte for byte (the `.pdf` differs in its
embedded metadata only). `close_runs.py` ran twice (the first run's probe printed nothing: the seed composes in a
spawned pool worker, so the probe's list stayed in the worker; it now prints from the worker), so C/1 was confirmed
twice, identically. The probe composes and the confirmation are measurements of unchanged pieces, not recomposes of
a change: the delivered four are B9's.

### R-b -- Bob (G/2 and Dm/4, in the dark): NO BLOCKER on either

Which of his FLAWs the grips cause (`close_bob_bars.py`: each named bar's line notes and grip tones):

| Piece | FLAW (Bob) | Cause |
|---|---|---|
| G/2 | one neighbour-note cell drives about half the bars | G3c (the RH figure) |
| G/2 | bar 50's cadence leaves its C#4 shake unresolved into the reprise | G3c (the cadence stamp; no grip at cadences) |
| G/2 | bass tritone F#2-C3 at 56-57 and 59-60 | G3c (LH line notes) |
| G/2 | hands muddy at 19-22 | G3c (no grip in 19-22) |
| G/2 | flash to E6 at 65-67 | G3c (RH line) |
| Dm/4 | RH sags into the LH register at 2-4, 23-24, 32, 56-60 | G3c's RH line; the RH grips below it reach A3/G3/B♭3 at 24, 32, 60 (grip-deepened there) |
| Dm/4 | **bars 57-60: both hands strike two-note grips on every quaver ("chordal hammering")** | **grip-caused**: LH grips on every 8th of 57-60, RH grips at 59-60 -- Dm/4's LH density (88 vs 36 predicted) |
| Dm/4 | V -> VII false relation bar 10 -> 11 | **grip-caused**: the C#4 is the LH grip tone over A3 in bar 10 (no line note sounds C#) |
| Dm/4 | outer parallel octaves 19 -> 20 | G3c (its `beat_octaves` A4/A2 -> B♭4/B♭2, in G3c's warning list), doubled by the LH grip tones A3 -> B♭3 |
| Dm/4 | no bass at 40-42 | G3c (the LH line sits at C4-F4; its grips sit above it) |
| Dm/4 | thin final tag 65-66 | G3c (no grip) |

The one grip-caused cause with weight is the LH density (one long Dm/4 passage); it is G3d.2's (R-c, design B10). The
false relation is a single onset (a FLAW on one seed: logged, left, per *Out of the rut*).

### R-c, R-d, R-e -- closed

- **OUTSTANDING 10 + 13a (LH triads, the member drop): CLOSED here.** D2 was the one attempt at the wall and struck 1
  triad of 182; its analysis is now design B10's scope (triads by bass role: mine the LH shape by bass role, or draw
  the target over the onset's legal shapes renormalised), with the LH density and the repeated chords. The member
  drop is ruled a construction rule (design S6.5).
- **OUTSTANDING 13b (the LH struck-2nd boundary): CLOSED, wontfix** -- stricter than the checker in the safe direction
  only (it yields "none", never a fault); design S6.6 rule 4 records it.
- **OUTSTANDING 14 (pre-existing suite failures): CLOSED for this change** -- other lanes' files, failing identically on
  HEAD or needing `imageio_ffmpeg`; recorded in B9's gate table, not this change's list.
- **OUTSTANDING 11 (the B9 stop): CLOSED** by R-a (above). **OUTSTANDING 5 (the BEFORE root): CLOSED** -- the change is
  complete; `D:\q1\g3d_b9_after_perf` is the lockstep tree's root.

### R-f -- the census re-stage: STOPPED (a surprise, no second attempt)

Prediction (R's analysis): seat census -- only `inputs.hand_span_source`'s text moves (plus the re-stage note);
finals census -- the `instrument_file_span` column becomes equal to `r8_span12`, plus `hands.span_source` / models
text. Run: `.venv\Scripts\python.exe tools\machine_lock.py run --label "G3d B9-close: seat census re-stage" --
.venv\Scripts\python.exe tools\research\census_nvoice_seats.py --db D:\projects\serenda\corpus\canonical.db` (waited ~6 min
on another worktree's chordal-yield sweep). **It refused before writing anything:**

    AssertionError: preludes_3v/register_frame.yaml: mined from corpus {... 'derivations': ['decorate@2.0.0@2026-09-29T22:20:21',
    ..., 'select@2.0.0@2026-09-29T22:20:21']} but this run's DB stamps {... ['decorate@2.1.0@2026-10-08T23:23:47',
    'inputs@1.1.0@...', 'load@2.4.0@...', 'pin@2.2.0@...', 'quantise@2.0.0@...', 'select@2.2.0@2026-10-08T23:23:47']}.
    Re-mine the frame against this DB ... never census a frame across a rebuild

**Diagnosis.** The main checkout's `canonical.db` was rebuilt on 2026-10-08 23:23 with new derivation versions (load
2.4.0, pin 2.2.0, select 2.2.0, decorate 2.1.0). Every committed N-voice artefact -- on this branch AND on master
(`git show master:data/mined/preludes_3v/register_frame.yaml`: the 2026-09-29 stamp; master's last re-stamp of these
files is 41bf86686 / 6f1b1d339, 2026-09-30) -- predates it, and the census gates on the frame's stamp equalling the
live DB's. A re-stage now needs the frame ranks re-mined (`tools\research\mine_register_frame_ranks.py --db <db> --voices 3`)
and every artefact downstream re-stamped, as the WTC-II re-stamp of 2026-09-30 did across the nvoice lane -- a
cross-lane re-stamp whose values may move with the rebuild, not the two text moves R predicted and not this change's
files. The finals census was not run (it reads the same frame; no second attempt). `data/mined/nvoice/` is
untouched (`git status`: clean; a copy of both folders is in `output\build_scratch\census_before\`). The census tools
carry R's string fixes, so whichever re-stamp runs next writes the corrected text.

### Delivery

`d:\downloads\serenda\scarlatti_g3d\` (new): for C/1, G/2, Am/2, Dm/4 the `.mid`, `.human.mid`, `.pdf`, `.note`,
`.lines`, `.trace`, `.formation` (copied from `output\g3d`, B9's composes), and `README.txt` -- per piece and hand the
grip onsets against S11.2, the shapes, the "none" shares with and without the LINE `key` refusals, Bob's verdict per
piece (C/1 and Am/2 not read: the spot-check), the known shortfalls (no LH triads, Dm/4's LH density -> G3d.2).

### Tests (E009: the step's files)

- `tests/surface_recipe_test.py` (docstring), the grip files (`tests/grip_marker_test.py`, `grip_perform_test.py`,
  `grip_plan_load_test.py`, `grip_plan_test.py`, `grip_spelling_test.py`), `tests/surface_grip_test.py`,
  `tests/surface_contract_test.py`, `tools/research/grip_scan_test.py`, `tools/research/census_nvoice_seats_test.py`,
  `tools/research/nvoice_finals_census_test.py`: **195 passed** with `grip: lockstep`; after the census tools were restored, the
  two census tests and the recipe test re-run: **77 passed**.
- Lawcheck (`workflow/tools/lawcheck/lawcheck_run.py --new-only` on `tests/surface_recipe_test.py`,
  `tools/research/census_nvoice_seats.py`, `tools/research/nvoice_finals_census.py`): clean (exit 0).

### OUTSTANDING

1-11, 13, 14: closed (B0a-B9 above; 10 and 13a moved into design B10 as G3d.2's scope, 13b wontfix, 14 not this
change's, 11 closed by R-a, 5 closed with the change).
12. **The two N-voice census re-stages (R-f): CLOSED, superseded** (orchestrator, 2026-10-10). The re-stage cannot run
    on the rebuilt corpus without re-mining the nvoice frame and re-stamping the whole lane, which every committed
    N-voice artefact needs anyway since the 2026-10-08 rebuild, independently of G3d. G3d's part (the two span strings
    in the census tools, corrected in R) is done; the committed census files keep their 2026-09-29 provenance text
    until that re-stamp writes them anew. Moved to a separate N-voice re-stamp change (offered to the operator as a
    task); no G3d value reads either census.

**OUTSTANDING for this change: empty.**

## Rebase onto master 4dd7a362a -- proof (2026-10-10)

Two code conflicts resolved: `checker/piece_checker_struck_second.py` merges master's `decided_from` and "a repeated
note is no step" (toccata.md S6s.9) with G3d's sonority reading; the shared `piece_checker_sonority.steps_on_any`
(read by the grip search too, L017) adopts the repeat rule. `realizer/realize_support.py` takes master's (the two-part
support deleted); toccata.md S6c and duetto_genre.md S3.3a say so.

Q1 `D:\q1\g3d_master_perf` (master, via export) vs `D:\q1\g3d_rebased_perf` (`D:\q1\g3d_rebased_diff.txt`): 1,433
identical; every move is G3d's (scarlatti's four: the grips; the five Device-D duettos: B4/B5/B6/R; the capriccio
items: B6's span 12 through `bass_window`, proved by a span-10 hybrid equal to master byte for byte). No new ERROR.
**The span shifts which capriccio seeds compose:** default and chordal Dm_1001 now compose (0 errors), arioso Dm_1001 is
newly refused ("support BWV 911/1 approach: no runner over the inner parts", a reason master already gives); refusals
4 -> 3. The repeat rule moved no note. The four scarlatti pieces are byte-identical to the approved delivery
(`d:\downloads\serenda\scarlatti_g3d\`). Full suite: every failure also fails on master's export (the known list, plus
master's own `keyboard_3_woven` formation tables x3 and M006 `arioso_accompaniment.py` x2).

## G3d.2 design

2026-10-10, worktree `serenda-wt\scarlatti-g3d2` (branch `s/scarlatti-g3d2` off master `76f3cda96`). The design of
B10 / ruling R-c is **`design_g3d2.md`** beside this log; no source, data or test file changed. Measured on
`scarlatti.db` (read-only) and by in-process probes of the four B9 pieces with each option patched in (scratch
`output\build_scratch\g3d2_*.py`; the unpatched probe is byte-equal to the delivered four). Recommendations:
**Part 1** -- the LH target drawn from P(shape | bass role, band) over the onset's legal shapes, with a class chain
(triads on the four 1 / 182 -> 31 / 182, Scarlatti 16.0%; option (b) alone 7); **Part 2** -- each LH passage capped at
the drawn row's own longest measured passage (Dm/4's LH 88 -> 57 struck, both-hands onsets 12 -> 3; both hands are
independent in the corpus, observed / expected 0.97, so they need no term); **Part 3** -- a per-bar RESTRIKE flag (B10's
"hold", renamed) at the row's own rate, read by `beat_bass` as a ranking preference (G/2, Am/2 class keeping 80% / 74%;
C/1 untouched). Two audible changes, G3d.2a (grip rows only) then G3d.2b (moves LH line notes; G/2 +3 / -2 line-reading
warnings). Walls recorded: the LH compass 65 (half of Scarlatti's triads stand over a bass >= 60) and G3c's arpeggiating
bass (the previous class is legal at the next onset in 59% of pairs). Rulings for the operator / orchestrator: G-1
(cap LH only), G-2 (rows with no measured re-strike), G-3 (G3d.2b's warning ripple) -- `design_g3d2.md` Appendix A.

**Design revised (2026-10-10)** for the judge's findings and the operator's rulings: the loader's key-set edit moved
into C0; the LH cost back on P(shape | band), the role table for the target only (band row under 10 grips); the class
chain gated (>= 5% of the new cell) at per-class chance-corrected keeps (re-probed: G3d.2a triads 20 / 151 = 13.2%,
rare shapes 6 -> 1, no forced "none"); a loop guard at the bass line's selection; G-1, G-2 confirmed; G-3 ruled "price
them first" -- a new audible change **G3d.2p** (`beat_bass` as an exact least-`beat_octaves`/`metric_parallels` search
through the checker's own finders, two-note state; probed: warnings 12 / 15 / 20 / 13 -> 2 / 9 / 4 / 7, LH line onsets
moved 26 / 9 / 52 / 47, 3 unpriced or seam warnings added) between G3d.2a and G3d.2b; G3d.2b on the priced tree adds no
warning. Build order C0, C1, C2 (2a), C3 (2p), C4, C5 (2b).

## G3d.2 C0 -- mine + accept (dark), 2026-10-10

**Built.** Miner: `analysis/keyboard_grips.HandGrips` gains `roles` (each grip's line role in the expert label in
force, the one role reading `line_role` -> `common.grip_classes.chord_role`; the upper staff's equal its contexts' role)
and `built_pairs` (lower: the class pairs of consecutive eligible grips whose two shapes are both in `LOWER_SHAPES`);
`_class_pairs` factored out of `staff_grips`. `analysis/keyboard_grips_chain`: `longest(hand, chorded)`,
`restrikes(hand, chorded)` (from `GripBar.gripped` and `.line`). `analysis/keyboard_grips_table`: `_lower` writes
`shape_by_role_band` and `class_keep`, `_lower_rows` writes `rows_longest` / `rows_restrike` aligned with the sorted
`rows` (rows asserted distinct). `common/grip_classes.RESTRIKE_MIN_GRIPS = 2`. Loader: `planner/grip_plan_load`
names `LOWER_TEXTURE_KEYS` in the lower hand's exact key set (Major 1). Docs: `scarlatti_genre.md` S2.8 (the role
table, longest passages, class persistence, both hands, re-strikes), `data/mined/_readme.md`, the three `src`
`_readme.md` entries; `design_g3d2.md`'s "five keys" corrected to four (it always named four).

**Deviations from the design (named).** (1) `RESTRIKE_MIN_GRIPS` lands in C0, not C1: the miner's `restrikes`
reads it. (2) `grip_plan_load.py` is **80/80** (M008, within the limit), not 79: the key names are a module constant
(`LOWER_TEXTURE_KEYS`, 1 statement) so that C1's `grip_plan_lower_load` imports the one list rather than re-listing
it (L017); no later step edits this module.

**Re-mine** (`tools\research\mine_keyboard_texture.py --db D:\projects\serenda\corpus\scarlatti.db`): `figure_plan.yaml`
unchanged; `grip_plan.yaml` +52 lines, **additions only**, after `shape_by_band`. Every value equals the design's
(S1.1 table cell by cell, summed over roles == `shape_by_band`, triads 140; `class_keep` n / kept 210/203, 255/237,
45/31, 41/34, 106/78 and into 204/263/49/43/98 -- the S1.5 p_c exactly; `rows_longest` and `rows_restrike` as S1.2 /
S1.4).

**Q1** (`N2,X,SQ,DA,CS,T,K,C,V,G3D`, mechanical; the git_sop patch recipe in this checkout -- `src`/`data` reverted,
`D:\q1\g3d2_c0_before`, re-applied, `D:\q1\g3d2_c0_after`; `D:\q1\g3d2_c0_diff.txt`): **1,431 files identical**,
scarlatti included; the one difference is `CS_sinfonia_recorder_trio_C\_compose_stderr.txt`, the speculative weave
walk's load-dependent log (this log, "Comparing later": which refused draws are logged depends on load; its `.note`,
`.mid`, `.trace`, `.mxl` identical).

**Tests** (E009): `tests/keyboard_grips_test.py` (+5: an LH grip's role -- root, a 6/3's third; re-strike counted only
on >= 2 grips on one bass; longest = the longest chain run across an off-chain bar; MUST-REJECT a built pair into
`other`; the four keys appended after `shape_by_band` and aligned with sorted rows), `tests/grip_plan_load_test.py`
(missing `shape_by_role_band` / `rows_restrike` refused; the existing unknown-key refusal), and every test file importing
the touched modules: **154 passed**. Lawcheck `--new-only` on the seven files: clean. M008: `keyboard_grips` /
`_chain` / `_table` / `grip_classes` within limit, `grip_plan_load` 80/80.

**OUTSTANDING:** empty. Next: C1 (the lower-texture loader and the carriers, dark).

## G3d.2 C1 -- the lower-texture loader and the carriers (dark), 2026-10-10

**Built.** `planner/grip_plan_lower_load.py` (new, 46): `LowerTexture` and `parse_lower_texture` /
`load_lower_texture` -- exact keys ROLES x BANDS x LOWER_SHAPES, the role table summing to `shape_by_band` cell by
cell, `class_keep` coherent (`kept <= n`, `n, into >= 1`, `sum(n) == sum(into)`) and read as k_c, rows pairwise
distinct with both lists aligned, each longest in [ceil(grip bars / passages), grip bars], each re-strike
re-struck <= bars <= grip bars, `[0, 0]` read as None (NONE MEASURED, G-2). It imports `LOWER_TEXTURE_KEYS` from
`grip_plan_load` (C0), one list. `planner/grip_plan_lower.py` (new, 4): `keep_uniforms` on salt 947.
`common/domain_grip_plan.py` (53 -> 77): `SPARSE_CELL`, `KEEP_FLOOR`; `GripStyle.shape_by_role_band`, `class_keep`,
`lower_cell`, `lower_target` (unread); `GripPlan.lower_keep`, `lower_restrike` (all False); `grips_fit` refuses a
misaligned or out-of-range keep uniform and a re-strike on a bar of fewer than `RESTRIKE_MIN_GRIPS` LH grips.
`planner/grip_plan.draw_grip_plan` takes the `texture`; `figure_plan_for_piece` loads it after `load_grip_plan`.
Docs: `design.md` (the G3d.2 rulings block, S6.4 step 6a), `src/common`, `src/planner` `_readme.md`.

**Deviation.** `domain_grip_plan.py` is 77/80, not ~66: the old `GripStyle.target` (11) is still read by the surface
until C2 moves the target pass onto `lower_target`; C2 deletes it (back to ~66).

**Q1** (10 sets, mechanical; BEFORE = `D:\q1\g3d2_c0_after`, composed from exactly HEAD `ea03b7de0`'s tree; AFTER
`D:\q1\g3d2_c1_after`; `D:\q1\g3d2_c1_diff.txt`): **1,430 files identical**, scarlatti included; the two differences
are `_compose_stderr.txt` of `CS_sinfonia_recorder_trio_C` and `SQ_sinfonia_C`, extra `episode_planner_build` /
`weave` lines only -- the speculative walk's load-dependent log ("Comparing later" above, and B0's third item).

**Tests** (E009): `tests/grip_plan_test.py` (+12: keep uniforms misaligned / out of range refused; a re-strike on 0 or 1
LH grips or of another length refused, on 2 carried; the 937 stream unchanged and the 947 stream one u per LH grip
onset, no re-strike yet; `lower_target` over the role row and the legal shapes; a sparse cell reads its band row, an
unmeasured legal set targets ""; u = 1 refused; k_c to three places), `tests/grip_plan_load_test.py` (+14: the
mined texture loads aligned, `[0, 0]` is None; a role / band / shape / class missing; the role sums drifting; kept >
n; sum(n) != sum(into); either list misaligned; two equal rows; a longest of 0, 2 or 16 on row 0; a re-strike [3, 4]
or [16, 0]); `tests/surface_grip_test.py` (the style with the texture). Every test file touching grips or the figure
plan (30 files): **475 passed**. Lawcheck `--new-only` (8 files): clean. M008: `grip_plan_lower_load` 46,
`grip_plan_lower` 4, `grip_plan` 72, `figure_plan` 52, `domain_grip_plan` 77.

**OUTSTANDING:** empty. Next: C2 (G3d.2a, audible): its S10.1 prediction into `scarlatti_genre.md` S4 first.

## G3d.2 C2 -- G3d.2a, audible: LH triads by bass role and the LH passage cap, 2026-10-10

**Prediction first:** `scarlatti_genre.md` S4 G3d.2a, committed `b2af4fb81` before the compose.

**Built.** `planner/grip_plan.py` (72 -> 78): the row drawn as an index (`choice(range(n))`, the same draw on the same
stream, tested), `_walk`'s LH passage cap (`run >= longest` turns a drawn grip bar plain, counted), `GripHabit.longest`
/ `capped`, `L1 Grips` LH `longest <n> (capped <k>x)`. `surface/surface_grip_target.py` (new, 25):
`with_lower_targets` -- the target from `GripStyle.lower_target` over the onset's surviving shapes, or the gated
class chain (k_c, `KEEP_FLOOR`, broken across an unplanned LH line note); counts traced. `surface_grip_candidates`
(63 -> 59): the target logic out, the LH cost unchanged (-log P(shape | band)), so the candidate set is today's.
`surface_grip.py`: the target pass between `candidates` and `search_grips`; `L2g` LH `targets <t> (chain-kept <k>,
band-row <s>)`. `surface_grip_context.Planned.keep` from `lower_keep`. `domain_grip_plan` (77 -> 69): the old
`GripStyle.target` deleted; `sparse(role, band)` is the one sparse-cell test, read by `lower_cell` and the trace.
Docs: `surface_algebra.md` (the LH target), `design.md` S6.4 step 6 + the cap, S6.6's LH term restated,
`src/surface/_readme.md`.

**The four** (`output\g3d2a`, performed, PDF; one machine-lock job, each under `timeout 180`): every `.note` and
`.lines` **byte-identical to the probe `ABg-O2L-off`** the prediction was measured on, so S10.1 holds number for
number: 0 errors; warnings 12 / 15 / 20 / 13, fault lists identical in kind and place to the B9 probe `D2-O0-off`;
rows moved 2.4 / 0.9 / 2.3 / 7.1%; Dm/4 LH planned 66 (`capped 1x`, `longest 18`), C/1 `longest 18 (capped 0x)`,
G/2 and Am/2 `longest 11`. `grip_scan scan`: no fault. CLI parity (`check_piece_cli` on `.note` + `.lines`): equal
to the B9 files' in all four (no line moved). Trace note: `band-row` counts every onset whose role cell is sparse
(5 over the four, chain-kept ones included); the design's "band 4" counted band-sourced targets not kept by the
chain -- a counting definition, the notes are the probe's.

**Q1** (10 sets, mechanical; `D:\q1\g3d2_c1_after` vs `D:\q1\g3d2_c2_after`, `D:\q1\g3d2_c2_diff.txt`): 1,397
identical; every move is the G3D set's scarlatti four (their `.note` equal `output\g3d2a`'s byte for byte; Dm/4's
`.lines` for its new RH grip at bar 59) and two sinfonia `_compose_stderr.txt` (`CS_sinfonia_recorder_trio_C`,
`SQ_sinfonia_Am`: speculative-walk log lines only, the known class). No other genre moved.

**Full gate** (`runtests.cmd`'s five roots, 12 parallel pytest processes under the machine lock; `output\g3d2a_gate`):
**14,841 passed, 4 failed, all known and none this change's** -- `law_metric_class_test` (fails on HEAD, B9 table),
`tools/blas_caps_test.py` x2 (B9 table), `lawcheck_test::check_m006_holds_across_the_project` (master's own
`arioso_accompaniment.py` pair, recorded at the rebase). Lawcheck `--new-only` (8 files): clean. M008: `grip_plan`
78, `domain_grip_plan` 69, `surface_grip_target` 25, `surface_grip_candidates` 59, `surface_grip` 36,
`surface_grip_context` 52.

**Tests** (E009): `tests/surface_grip_test.py` (the D2 section restated: a sparse role maps each band quantile; u
outside [0, 1) refused; a target is always legal; the root row's target struck at each legal quantile, the 5/3 A C E
included; a third-role bass targets its 6/3; the pass keeps the candidate set and every other cost; the chain keeps
a third under k_third and draws afresh over it; MUST-REJECT a kept 5/3 over a root at 48-54 and a kept open fifth
over a root below 48; the chain breaks across an unplanned LH note), `tests/grip_plan_test.py` (+4: a stay-0.99 row
capped at 3 never passes it, still grips, counts its caps, and leaves the RH plan identical; the index draw equals
`choice(rows)`).

**Bob** (blind, Dm/4 = piece A, C/1 = piece B; `tools/bob_sheet.py`): **NO BLOCKER on either.** Dm/4's "chordal
hammering" (57-60) is not named: bars 52-58 carry no grip tone now. Attribution (`bob_bars.py`: each named bar's rows
before / after): every FLAW is on line notes this step did not move (C/1: RH octaves with the bass 10-12, 31, 41-42;
bare downbeats 18-20 -- the downbeats are line notes, only beat-3 grip tones changed there; stuck treble 9-12,
22-26; tritone leaps; Dm/4: outer octaves 54, 19-20, 40-41, 52-53, 59; thin 40-43; threadbare material; the A7 -> F
turns; thin final cadence; bar 61's octave is an unchanged RH grip), **except Dm/4 bar 59's low RH grip B-flat 3** --
the RH grip the prediction named (struck now that the LH grip no longer blocks it), the kind G3d already struck at
32 and 60: a FLAW, one bar, logged.

**Delivered:** `d:\downloads\serenda\scarlatti_g3d2a\` (the four: `.mid`, `.human.mid`, `.pdf`, `.note`, `.lines`,
`.trace`, `.formation`, `README.txt`).

**OUTSTANDING:** empty. Next: C3 (G3d.2p), its S10.2p prediction into S4 first.

## G3d.2 C3 -- G3d.2p, audible: `beat_bass` prices `beat_octaves` and `metric_parallels` (ruling G-3), 2026-10-10

**Prediction first:** `scarlatti_genre.md` S4 G3d.2p, committed `5f099eb8c` before the compose.

**Built.** `gait/gait_bass.py` (72 -> 75): `_reach_sets` factored out of `_gait_bass_line` (its behaviour unchanged;
the gait keeps calling `_gait_bass_line`). `gait/gait_bass_priced.py` (new, 34): `priced_line` -- the reach sets, every
(k-2, k-1) state of a completable prefix enumerated forward, the least warning total computed backward (iterative, no
recursion), the extraction in today's order (with `_swept`) filtered to least-warning completions; the price asserted a
non-negative integer. `surface/surface_beat_bass_price.py` (new, 20): `warning_units` -- the note and up to two bass
notes before it against the overlapping lead, through `find_pair_beat_octaves` + `find_pair_metric_parallels`, the
distinct arrival onsets in the note's own span, memoised. `surface/surface_beat_bass.py`: `priced_line(beats,
price=warning_units(lead=events, beats, metre=mf.metre))`. Docs: `surface_algebra.md` (beat_bass), `scarlatti_genre.md`
S4 G3 (the motion preference now orders the least-warning lines), `metric_parallels.md` (the second pricing seat),
`piece_checker_beat_octaves.py` docstrings, `src/gait` and `src/surface` `_readme.md`.

**The four** (`output\g3d2p`, performed, PDF): every `.note` and `.lines` **byte-identical to the probe
`ABg-O2L-offP`**: S10.2p holds number for number -- 0 errors; warnings 2 / 9 / 4 / 7; `beat_octaves` 34 -> 1 (G/2 bar
69, the cadence seam), `metric_parallels` 7 -> 0, `exposed_second` Dm/4 bar 58 and `chord_not_stated` Dm/4 bar 60
added. `grip_scan scan`: no fault.

**Q1** (`D:\q1\g3d2_c2_after` vs `D:\q1\g3d2_c3_after`): 1,394 identical; the G3D scarlatti four moved (their `.note`
equal `output\g3d2p`'s) and three sinfonia `_compose_stderr.txt` (`CS_sinfonia_recorder_trio_C`, `SQ_sinfonia_Am`,
`SQ_sinfonia_C`: speculative-walk / episode / weave log lines only, the known class). No other genre moved.

**Full gate** (`output\g3d2p_gate`): **14,851 passed, 4 failed** -- the same four known failures as C2, none this
change's. Lawcheck `--new-only` (6 files): clean. M008: `gait_bass` 75, `gait_bass_priced` 34,
`surface_beat_bass_price` 20, `surface_beat_bass` 20.

**Tests** (E009): `tests/gait_bass_priced_test.py` (new: MUST-REJECT a span with no legal line and a negative or
fractional price; V -> iii under G5 -> E5: today's G2 -> E3 contrary beat octave yields to G3, total 1 -> 0 (fails on
today's code); a zero price returns `_gait_bass_line`'s line on every live span of a 375-span sweep; an unavoidable
unit is taken, not refused; the priced total never exceeds today's and equals today's line where today's is least),
`tests/surface_beat_bass_price_test.py` (new: a contrary beat octave is one unit of the arriving note, none of the
note before; a sixth costs 0; a held octave costs 0; an octave a beat back through two 16ths is seen only through the
two-note state).

**Bob** (blind, Am/2 = piece C, C/1 = piece D): **NO BLOCKER on either.** C/1's hand-shadowing octaves (bars 10-12, 31,
41-42 -- his biggest problem at G3d.2a) are no longer named: the priced line moved exactly those bars. Attribution
(LH rows before / after): two of his items are this step's, both the risk S10.4 named (a bass that now leaps where it
stepped): **Am/2 bars 22-23**, the bass B3 F3 F2 -> C3 (was B2 D3 F3 -> C3; FLAW, one seed, logged) and **C/1 bar 10**,
C3 -> F#2 (was C3 -> A2; graded TASTE). Am/2 bar 28's LH leap was there before (B2 D3 B3 ...); 55-59 he reads as a
marked role swap, no fault; every other item is on unchanged notes (the repeated-note figure, the stalled middle of
C/1, thin final cadences, the C-major turn at Am/2 55 -- the RH line).

**Residual, recorded (not outstanding):** the two unpriced kinds the least-warning line can now leave
(`exposed_second`, `chord_not_stated`, Dm/4 bars 58, 60) and the seam arrival (G/2 bar 69) are the measured price of
pricing two kinds only, as the design records (S4.3); extending the price to them is not ruled -- a question for the
operator, not a defect of this step.

**Delivered:** `d:\downloads\serenda\scarlatti_g3d2p\` (the four + `README.txt`).

**OUTSTANDING:** empty. Next: C4 (re-strike plumbing, dark), then C5 (G3d.2b).

## G3d.2 paused after C3 -- the chord-placement study W4 (2026-10-10)

The operator, hearing G3d.2a/2p: *"it's unclear why chords are struck where they are, seems random"*. It is: the grip
planner's stay/enter walk reads only a bar's rhythm. C4/C5 (re-struck chords) would add chords to that same placement,
so they are paused. The study (`studies/W4-01_placement_design.md`, `W4-02_placement_findings.md`, the reusable-code map
`studies/analysis_toolkit.md`; code `src/analysis/pattern/`, tools `scarlatti_chord_placement.py`,
`scarlatti_chord_context.py`, `scarlatti_chord_predict.py`), on all 69 sonatas and every onset, verified by an
independent pass: chording follows the MATERIAL (a chorded earlier occurrence more than two bars back: 51.5% vs 4.8%
RH), PERSISTS through a phrase, and STARTS only at accents (phrase openings after a cadence, the cadential approach);
where nothing is accented a chord never starts. Held out by sonata the findings rank chords at AUC 0.97 (starts 0.92)
and recover half of Scarlatti's own passage starts exactly. Next: a grip planner driven by exclusion, material,
persistence and accents, replacing the walk.

## G3d.2 CLOSED after C3 (2026-10-10, the operator agreeing)

The W4 study moved the chord decision from the bar to the phrase, so G3d.2 is no longer applicable beyond C3. C4 and
C5 (re-struck chords) are SUPERSEDED by the phrase plan's P3 (`docs/Tier3_Design/scarlatti_phrase_design.md` S2.3: the
left hand's repeated-chord accompaniment at a phrase's start is a texture decision inside a chorded phrase, at the
row's measured rate). G3d.2a's passage cap is superseded by the phrase boundaries (P3: a chorded run ends at its
phrase's end). What G3d.2 built STAYS: G3d.2a's shape choice (the role-based legal target, the gated class chain) and
G3d.2p's priced bass. No C4 / C5 code was written; nothing is reverted.

