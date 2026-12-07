# Spec: metric parallels — one class on two metric grids, a warning kind, priced tiered at the spun seat

**Status:** C1 (the checker arm) BUILT and LANDED (2026-09-25): every registered prediction held at its confirming compose (see *C1 measured*) and it moved no note. C2 (the seat's price) ANALYSED and NOT BUILT (2026-09-25): attempt 1 was refused by Bob, and every variant a greedy seat can make either buys a fault Bob names or needs the render loop this lane may not touch (see *C2 status* at the end). **The cure is BUILT at span scale by the N-voice parts core's M1 (landed as M1-S, 2026-10-01, his answer "Land without the carry"): the runner is TODAY's figure, planned unchanged at plan time, and the second voice is planned over the span against it (`docs/Tier3_Design/figure_memory.md` S4); its layer L departed from the ranker's line only to cure a `metric_parallels` member -- decision 5 at span scale, priced under the safety prefix, never vetoed.** **Since 2026-10-07 the second voice's solve is ONE finite weighted sum in one unit, "one checker warning" (`src/planner/spun_line_weights.py`), and the class is a `unit` term (`W["class"]`, added per completed member in `planner.spun_line_moves` and `planner.spun_line_skeleton`): priced at the cost of one warning, never vetoed, and no longer lexicographically under a safety prefix.** **A second pricing seat (2026-10-10, scarlatti G3d.2p, `docs/Tier3_Design/scarlatti_grips/design_g3d2.md` S4.3):** the keyboard `beat_bass` line search prices the whole class (`find_pair_metric_parallels`) beside W4 (`find_pair_beat_octaves`), each arrival once, as a cost -- the least-warning legal line, never a veto (`surface.surface_beat_bass_price`). **Where the class is read today (2026-12):** it is PRICED by the spun line solve (above), `surface.surface_beat_bass_price`, the toccata's support texture (`realizer/support_cost.py`, a cost of one per member), the subject library (`subject_generator/subject_dcp_class.py`, M3c.1), the countersubject CP-SAT fill (`counterpoint/law_metric_class.py`, `counterpoint/solve_class.py`, M3c.2) and every search that prices warnings through `checker.fault_cost`. It is VETOED by one seat: the accompanied canon's free bass, whose pair gate (`canon/canon_bass_pair_gate._bass_pair_clean`, since 2026-11-24) refuses a bass candidate that makes any `find_pair_metric_parallels` or `find_pair_beat_octaves` member against either strict voice. That veto breaks the price-never-veto rule this design and D012/D013 (`docs/Tier1_Normative/laws.md`) state, and no ruling retires the rule for the canon; it is recorded as a code defect, and the rule stands.

**Ruling:** no new ruling from the operator. The lane follows W4's precedent (2026-09-18, approved:
W4's `beat_octaves` is a WARNING kind, and the seats PRICE its class and never veto it). Everything this
design adds to that precedent was decided under the operator's unattended `/goal` delegation of
2026-09-25, and §4 lists each decision for him. Bob's sentence is the spec (2026-09-19), so the
target is the named instances of §1.3, never a mined ratio. A listener named the fault (Bob, blind,
N-voice S1.6), so E011's 2% bar does not bind the spun reach (2026-09-22). Nobody named an invention
instance, so E011 does bind the I/X reach (§2.4).

**Responsibility:** Report and price the parallel perfects that neither D013's common-offset walk
nor W4's `beat_octaves` can see. The class is two verticals one metric step apart, on the beat grid
or its first subdivision, both in one perfect class, with both pitch classes moved and any notes
between them: similar motion into fifths or octaves (the spine), or contrary octaves (the partner).
It is ONE class with ONE authority, `find_pair_metric_parallels`. A new warning kind,
`metric_parallels`, reports only what no sibling kind already reports. The spun vertical seat prices
the whole class under each ranker's safety keys, never above them. D013, W4's kind and its seats,
the subject library, the CP-SAT law, the episode solver's price and every gate set stay unchanged.
[That was C1's scope. The seats that read the class today are listed in the Status.]

**Design:** this file is the design of record (C0). It was settled from the session's plan after
three critics (music, law, tests). The fault is root 3 of the N-voice S1.6 whole-set read
(`docs/Tier3_Design/prelude_voices.md` §10 S1.6): "D013 blind to parallels across an intervening
note". Bob named it blind: fifths in bar 6 and beat octaves in bars 12-13 of prelude 1, octaves in
bar 14 of prelude 3, parallels at bars 8 and 21 of arch 1007. Siblings: `fingerprints_w4_octaves.md`
(§1.2 left fifths out as "a ruling on those numbers"; §4.3 is the deferred prelude arm this design
replaces) and `algorithmic_fingerprints.md` §4 W4. The plan, the census and the instrument are
scratch and are not committed. Every number this design rests on is stated here with its query
(§1.2). C1's P1 run commits the checker's own Bach counts to `checker_bach_calibration.md`.

**Prerequisites:** the base is `master` `97fe7d523` on branch `s/beat-parallels`. W4's imitative
arm is on `master` (`is_beat_octave_pair`, `motion_name`, `find_pair_beat_octaves`, the tier-partition
assert, `PIECE_OCTAVE_SEMITONES`). The n-voice preludes' S1.0 is on `master`; W4's prelude arm
waited for it (`algorithmic_fingerprints.md` §5.1 item 1). C2 follows C1, and C2's BEFORE is C1's
AFTER. Coordination: session "Continue S2" (afba71d3) builds in `spun_gesture` and `spun_dialogue`.
C2 adds one keyword argument to `spun_gesture._strong_beat_support`, and that hunk is sent to S2
before C2 is committed. `spun_dialogue` is not touched.

**Depends on** (the C0 base `97fe7d523`; several of these have since been renamed or deleted:
the class walk reads `checker.piece_checker_timeline._walk_ticks`, the peer ranker is
`realizer.spun_peer_rank.ranked_peer_positions`, and `spun_leapbass`, `_strike_order`,
`spun_gesture._strong_beat_support`, `spin_bar_support` and `spun_suspension._suspension_support`
are gone, the second voice now being solved by `planner.spun_line_*`): `checker.piece_checker_beat_octaves` (the home), `checker.piece_checker_parallels`
(`is_parallel_perfect_pair`, `find_pair_parallels`), `checker.piece_checker_applicator`
(`verticals_for_pair`, `_all_voice_pairs`), `checker.piece_checker_timeline._sounding_walk`,
`checker.piece_checker` (`check_piece`), `common.constants_piece`, `theory.metre` (`beat_length`,
`bar_length`, `is_compound_metre`), `theory.metre_beats`, `realizer.spun_vertical`
(`_first_parallel_free`), the four rankers (`realizer.spun_peer._ranked_peer_positions`,
`realizer.spun_peer_change.change_rank`, `realizer.spun_support._ranked_support_positions`,
`realizer.spun_leapbass._strike_order`) and their callers (`spun_peer`, `spun_support`,
`spun_suspension`, `spun_leapbass`, one keyword in `spun_gesture`), `planner.entry_planner_build`
(read only, never edited) and `tools/check_piece_cli.py`.

---

## 1 · The rule

Conventions. Bars are 1-based. A piece is named `<genre> <key>_<seed>`, after its file stem
`<genre>_<key>_<seed>`, so prelude B♭_1 is `prelude_Bb_1.note`. Pitch names are the `.note` file's
own names: the internal sharp spelling (`definitions.md` §9), written with the glyph. The engraved
spelling can differ; A♯2 in a B♭ piece engraves as B♭2. Onsets are whole notes from the bar-1
downbeat, as in the `.note` file's `offset` column.

### 1.1 Statement

Each voice pair is sampled on two grids. Both are phased on the bar lines from the bar-1 downbeat,
as W4's beat walk is.

- The **beat grid** steps by `theory.metre.beat_length`, the one beat authority (#0476).
- The **subdivision grid** steps by half a simple beat or a third of a compound one. That is the
  grouping `theory.metre` states at `metre.py:147`. `is_compound_metre` treats 3/8 as simple
  (`metre.py:67-75`).

| Metre | Beat grid step | Subdivision grid step |
|---|---|---|
| 4/4, 3/4 | quarter | eighth |
| 2/2 | half | quarter |
| 3/8 | eighth | sixteenth |
| 6/8, 9/8, 12/8 | dotted quarter | eighth |

The rule decides, not the table: a metre not listed is derived the same way. Every grid step must
divide the bar evenly, and the grid walk asserts it.

A **grid pair** is two points exactly one step apart on one grid, with both voices sounding at both.
A voice sounds at a point when it has a note live there (`_sounding_walk`). A point where either
voice is silent breaks the chain, as in W4.

**The class** (`is_metric_parallel_pair`). A grid pair `(a1, b1) -> (a2, b2)` is in the class if and
only if BOTH voices changed pitch class, and either the spine or the partner holds. Pitch class
changed means `a1 % PIECE_OCTAVE_SEMITONES != a2 % PIECE_OCTAVE_SEMITONES`, and the same for b, with
the L028 marker the sibling uses. This is identical to the census's `pcmove == "moved"` (§1.2).

- **Spine:** `is_parallel_perfect_pair(a1, b1, a2, b2)`, verbatim. That is D013's predicate: the
  same perfect class by `abs(a - b) % 12`, both voices moved, the same direction. It covers fifths
  and octaves/unisons.
- **Partner:** `is_beat_octave_pair(...)` and `motion_name(...) == "contrary"`. Both verticals are
  an octave/unison class and the voices move in opposite directions.

The pitch-class clause is the only new clause. The class never includes:

- held pairs;
- oblique pairs, where one voice's pitch is unchanged, so the pitch-class clause excludes them by
  construction (the octave ones are the re-voicings W4 reports);
- contrary fifths;
- pitch-class-static pairs.

Notes between the two points are allowed.

**Multiplicity.** The event is the ARRIVAL: the two notes sounding at t2. There is one class member
per (voice pair, arrival). A beat pair and a subdivision pair ending on the same t2 are one member,
and so is an arrival sampled at a subdivision and again at the next beat while both notes hold.
The earliest grid point that samples the arrival names it; on a tie (one t2 on both grids) the
fault detail names the beat grid. (Decision 13, §4: the design first read one member per (voice
pair, t2).)

**The checker kind reports the class minus its siblings' reports.** The kind `metric_parallels` is
emitted for a member unless a sibling already names its arrival:

- **D013 already reports it.** `parallel_perfect` names the arrival: a pair of consecutive
  verticals on D013's own common-offset walk (`verticals_for_pair`) ends on it and satisfies
  `is_parallel_perfect_pair`, whatever vertical it starts from. That covers a member whose own two
  verticals are consecutive on the walk (no intervening note, so D013 sees the pair itself), and
  also one whose last step D013 sees from an intervening re-struck or off-grid note into the same
  arrival. Put the other way, the kind needs an arrival D013 does not name, which is Chaz's
  "across an intervening note".
- **W4 already reports it.** `beat_octaves` names the arrival: a beat-grid pair ending on it
  satisfies `is_beat_octave_pair`.

So the kind never names an event a sibling names, and names each of its own once. A beat-grid
octave that both `parallel_perfect` and `beat_octaves` name keeps both of their lines: that overlap
is W4's and predates this kind.

**The seat prices the whole class, not the kind.** Adjacent similar pairs never reach the price,
because the D013 veto refuses them first. Contrary adjacent octaves and the octaves W4 also reports
are priced. That is how the seat reaches two named events: prelude B♭_1 bars 12-13, and toccata
G_4's "octave locking", which is contrary beat octaves with no intervening vertical.

### 1.2 Grounding in Bach

**Query definitions.** The Bach rows read `corpus/canonical.db` read-only through the committed
loaders `analysis.io.mined_slice` (`slice_movements`, `works_to_movements`) and
`analysis.io.movement_voices` (`voice_rows`, `metre_or_refusal`, `mean_midi`), exactly as
`tools/research/mine_beat_verticals.py` reads them. A movement whose metre is refused, or that does not have
exactly two actuator streams, is skipped. The upper stream is the one with the higher mean MIDI.

- **Sounding pitch:** the TOP note live at t (`offset <= t < offset + duration`), the convention of
  `analysis.form.beat_grid.sounding_at`. The checker reads the lowest note of a chord, so P1 below
  can differ from these figures there.
- **Grid:** the two grids of §1.1, stepped from 0, the movement's own bar-1 downbeat. An anacrusis
  is not re-phased.
- **Bars:** the latest note end divided by the bar length.
- **Class (seat view):** a beat or subdivision pair with both pitch classes moved that is similar
  in either perfect class, or contrary octaves.
- **Kind (report view):** the class, minus similar pairs with no walk vertical strictly between t1
  and t2 (the census's `inter` flag), minus beat-grid octave pairs. The `inter` flag is not C1's
  test: C1 drops a member whose ARRIVAL a sibling names (§1.1, decision 13). The C0 instrument uses
  C1's test.
- **Counting:** distinct t2 per work. For our pieces, every track pair is read, the metre comes from
  the piece's `.brief`, and distinct t2 are counted per piece across all its pairs.

Populations:

- **prel2fig:** `data/selection/populations.yaml` `prel2fig`, the 15 keyboard R1-figural two-voice
  preludes: BWV 847, 848, 856, 858, 860, 871, 875, 877, 879, 882, 889, 924, 935, 937, 938.
- **accepted_2v:** `accepted_2v_preludes`, which is prel2fig plus the lute works BWV 995, 997 and
  999, plus BWV 893.
- **Inventions:** the `inventions` slice's two-actuator movements.
- **The 20 other two-actuator preludes:** the `preludes` slice's two-actuator movements outside
  prel2fig. This population includes BWV 893. It is counted per grid pair, without the partition,
  and is not de-duplicated by t2.
- **Ours:** the session's first BEFORE compose (base `dd44bf99f`), as its `.note` files, on the Q1
  sets. P is prelude 1-5,
  8, 9, 15 and 23, plus praeludium 1-2. A is prelude_arch 1000, 1004, 1007 and 1021. S is
  prelude 14, 19 and 22. T5 is praeludium 3-5. K is prelude 7, 10, 12, 16, 20 and 21, praeludium 7,
  and prelude_arch 1001-1003, 1005, 1006, 1008-1020 and 1022-1024. I is invention C/1000, E♭/1084
  and Am/1003. Every one of these `.note` files is byte-identical in the BEFORE on `97fe7d523` (the two
  differ only in the cello set, not read here, and in one dropped line of 60 `.brief` files).

| Population | Class (seat view) | Kind (report view) | Where |
|---|---|---|---|
| prel2fig (15 works, 716 bars) | 10, 1.40 per 100 bars, 4/15 works | 9, 1.26, 3/15 | BWV 879 ×5 (a written-out trill), 856 ×2 (the partner, one figure), 889 ×2 (one passage restated), 937 ×1 (the final cadence, D013-adjacent) |
| accepted_2v (19 works, 981 bars) | 15, 1.53, 5/19 | 14, 1.43, 4/19 | adds **BWV 893 ×5** (2/2): the staggered anticipation, exactly the shape of Bob's B♭_3 bar 14 |
| the 20 other two-actuator preludes (1384 bars) | spine 16 in 6/20, partner 2 in 2/20 (unpartitioned) | not measured | spine in BWV 809, 811, 829, 893, 934, 942 (BWV 811, in 9/8: three leaping subdivision fifths at bars 80, 137 and 189, plus two octaves); partner in 806, 942. **BWV 850, the leapbass model, has 0 in 35 bars.** |
| inventions (15 works, 510 bars) | 23, 4.51, 11/15 | 14, 2.75, 8/15 | |
| ours P / A / S / T5 / K / I (per 100 bars) | 4.10 / 11.89 / 3.57 / 5.80 / 8.60 / 19.27 | 1.71 / 11.89 / 3.57 / 0.00 / 6.53 / 15.60 | |

**P1 replaces these Bach figures.** C1 runs the checker over Bach, read-only, before its compose:
`tools/analysis/corpus_check_cli.py --catalog BWV --work-genre invention`, and
`--catalog BWV --numbers <the 15 prel2fig works> --ordinals 1 --max-actuators 2`. For each work,
`metric_parallels:warning` must equal the C0 instrument's kind count on the same movements. It may
differ only through the top-note/lowest-note choice in a polyphonic voice (as W4's BWV 779 did) or
through an anacrusis phase. The `beat_octaves`, `parallel_perfect` (16), `voice_crossing` (10) and
`voice_unison` (5) counts, and the error counts, stay unchanged. The P1 counts, not the scratch
census, are the committed provenance, and decision 1 in §4 is restated on them.

**P1, as run (2026-09-25, `canonical.db` read-only; committed in `checker_bach_calibration.md` §5).**

| Population | Checked | `metric_parallels` | Fifths / octaves | Where |
|---|---|---|---|---|
| inventions | 14 of 15 barrable (BWV 779 refused: a double-stopping actuator), 475.6 bars | **11** in 7 works, 2.31 per 100 bars | 5 / 6 | 772 ×1 (P5), 774 ×1 (P5), 777 ×2 (P5), 782 ×1 (P8, contrary), 784 ×1 (P8), 785 ×4 (P8, contrary), 786 ×1 (P5) |
| prel2fig | 5 of 15 (nine refused for a double-stopping actuator; BWV 858 refused for its 12/16 metre), 304 bars | **2** in 1 work, 0.66 per 100 bars | 2 / 0 | 889 ×2 (P5, one passage restated) |

The sibling counts are unchanged: `beat_octaves` 10, `parallel_perfect` 15 (the 16 above is the
pre-rebuild corpus, as W4 recorded), `voice_crossing` 10, `voice_unison` 5, 0 errors.

- **Per work, P1 equals the C0 instrument's checker column** (its rule read over `movement_notes`,
  the tool's own reading), in both populations. That column was built AFTER P1 ran, so P1 confirms
  the instrument post hoc: it is not a prediction registered before the run, and it is recorded as
  such.
- **A third deviation class, delegated:** ORNAMENT COLLAPSE (#0235, `movement_notes`). The corpus
  writes a trill as alternating semiquavers; the tool reads one sign, so the trilling voice is
  oblique and its census hits go. Against the census: BWV 879 5 to 0, BWV 781 2 to 0, BWV 786 2
  to 1. The two named deviations did not cover it; it is the tool's settled reading of real Bach,
  not a checker defect, and is recorded here rather than treated as a surprise.
- **BWV 858 is refused, not measured.** The instrument's checker column read it (kind 0, W4 1)
  because the instrument never calls `check_piece`; the tool first ENDED the whole run on
  `check_piece`'s denominator assert (16 is not 2, 4 or 8). Fixed at source under fix-what-you-surface:
  `analysis.proof.corpus_check.movement_metre_refusal` refuses a metre `check_piece` cannot judge,
  beside the double-stop refusal, with must-reject fixtures (`tests/analysis/corpus_check_test.py`).
  prel2fig is therefore checkable in 5 of its 15 works.

**What the numbers support, and what they do not:**

- Across about 35 keyboard preludes the class is a minority habit: about 1.3 per 100 bars, in
  roughly a third of the works. **It is not rare in the inventions** (11/15 works). So the class
  is **priced, never vetoed, and reported as a warning.** The numbers justify not being stricter
  than Bach. They are not the target. (The accompanied canon's free bass vetoes the class today,
  against this rule; see the Status.)
- The target is Bob's sentence (the 2026-09-19 ruling: "Bob's sentence is the spec, never a mined
  ratio").
- **Bach writes Bob's B♭_3 bar 14 shape (BWV 893, 2/2) five times.** Pricing it trades Bob's
  named fault against one Bach sequence, and §4 records that trade as decision 8.
- 2/2 (arch C_1000 and C_1003) is where the rule is least grounded in Bach. BWV 893 has 7.6 per 100
  bars; BWV 995 and 818a have 0.

**What the class leaves out, because Bach does it routinely:**

- skip-one common-offset pairs that are off the grid;
- off-phase one-beat spans (17 in 4/15 prel2fig works: BWV 848, 879, 935, 938);
- contrary fifths;
- pitch-class-static re-voicings. All six of W4's prel2fig hits are pitch-class static: 5 are
  oblique, and 1 is a similar octave drop (BWV 937 bar 10).

### 1.3 Every named instance, and what catches it

All read off the BEFORE compose, with 1-based bars; the grid flags come from the census. Every
instance has an intervening vertical except toccata G_4. Onsets are in whole notes. MIDI numbers are
in parentheses.

| Named instance | Metre | Verticals | Grid | Report | Peer attack re-chosen by the seat |
|---|---|---|---|---|---|
| prelude B♭_1 bar 6, "fifths" | 3/8 | A5/D3 (81/50, beat 2) → F5/A♯2 (77/46, beat 3) | beat | `metric_parallels` (fifths) | lower A♯2 at 2.0625 (weak) |
| B♭_1 bars 12, 13, "beat octaves" | 3/8 | A♯4/A♯2 (70/46) → D5/D3 (74/50) | beat | `beat_octaves` (W4, today); the seat prices it | upper D5 at 4.375, lower D3 at 4.75 (weak) |
| arch C_1004 bar 8, "parallels" | 3/8 | C5/F3 (72/53) → B4/E3 (71/52) | beat | `metric_parallels` | upper B4 at 2.875 (weak) |
| C_1004 bar 8, the half-beat octave | 3/8 | C5/C4 (72/60) → B4/B3 (71/59), an off-phase one-beat span | none | not in the class (Bach writes it 17 times) | gone only if the re-chosen pitch class is not B (it shares the peer's B4) |
| prelude B♭_3 bar 14, "octaves" | 4/4 | G4/G3 (67/55, at 13.25) → F4/F3 (65/53, at 13.375); the upper voice moves a sixteenth early | subdivision | `metric_parallels` | lower F3 at 13.375 (weak) |
| B♭_3 bar 2 (contrary octaves) | 4/4 | F5/F2 (77/41) → A4/A2 (69/45) | subdivision | `metric_parallels` (partner) | lower A2 at 1.875 (weak) |
| arch F_1007 bar 8 | 6/8 | F5/A♯2 (77/46) → E5/A2 (76/45) | subdivision | `metric_parallels` | upper E5 at 5.5 (weak) |
| F_1007 bar 21 | 6/8 | E5/E3 (76/52) → D5/D3 (74/50) | subdivision | `metric_parallels` | upper D5 at 15.625 (weak) |
| toccata G_4 bar 5, "octave locking" | 4/4 | A5/A3 (81/57, beat 2) → E5/E4 (76/64, beat 3) → A5/A3 (81/57, beat 4); contrary, no intervening vertical | beat | `beat_octaves` (W4, today); the seat prices it | the second voice's attacks in bar 5; C0 names them |

**The tiered price decides what is re-chosen, and C0 registers it.** For every named site, C0 reads
the ranker's keys by hand. It registers either the predicted replacement pitch, or "residual: every
same-safety alternative is D013-vetoed or priced". The evidence so far:

- The music critic hand-read three sites. All are weak onsets, and on each the replacement ties on
  `(tier, melodic, clear, rub)`:
  - B♭_3 bar 14: A3.
  - B♭_1 bar 6: probably F3.
  - C_1004 bar 8: D5 or A4.
- The tiered price clears all three.

**Not claimed:**

- prelude F_2 bar 7, "direct octaves". That is a different class: the N-voice rule (d),
  `nvoice_checker_rules.md` §4.
- Chaz's pieces 13 and 14, which have no instance on either grid.
- close, pedal and gather bars, which the seat cannot reach.
- Chaz's "10 of 16". It is not adopted, and claims are limited to named instances.

---

## 2 · Where it lives, the severity, the price, the reach

### 2.1 One statement (L017, A007)

- **`src/theory/metre_beats.py`** (19 statements at base) gains two functions:
  - `subdivision_length(*, metre)`, which is `beat_length / (3 if is_compound_metre else 2)`. It
    carries an L028 marker citing the grouping at `metre.py:147`. `metre.py` is grandfathered past
    the cap, so it is not grown.
  - `grid_onsets_in_range(*, start, end, metre, step)`, which asserts that `step` divides the bar
    evenly.

  `beat_onsets_in_range` delegates to `grid_onsets_in_range` unchanged. Its four readers at base
  stayed byte-identical, because the beat always divides the bar: `analysis/form/beat_grid.py`,
  `checker/piece_checker_dissonance.py`, `subject_generator/subject_dcp_stretto_points.py` and
  `realizer/spun_leapbass.py` (since deleted). Its readers today are the first three and
  `theory/metric_grid.py`.
- **`src/checker/piece_checker_beat_octaves.py`**, D013's metric arm (38 statements at base; a new
  module, so the 80 cap applies), holds:
  - `is_metric_parallel_pair`;
  - the grid walk generalised by step (`grid_verticals_for_pair`; W4 passes the beat, so W4 is
    identical);
  - `find_pair_metric_parallels(a_notes, b_notes, *, metre, va=0, vb=1)`, the class. The seat reads
    it. `metre` is required, an empty voice gives `[]`, and it asserts that every duration is
    greater than 0.
  - `_check_metric_parallels(by_voice, *, metre)`, the class minus the two siblings' reports. The
    checker reads it.

  Both read one walk, so the class is stated once and the report partition is a filter on it. Since
  M3.0 (2026-10-01; its design note was scratch under `output/`, and `nvoice_parts.md` S10.2's M3
  row is the committed record) that walk is public, `metric_members`,
  returning a `MetricMember` record per member (t1, t2, the grid, the four notes, `reported`), so a
  corpus miner or a seat reads the class's one home rather than parsing a fault's detail; every
  detail stays byte-identical.
- **`check_piece`** was at its 30-statement cap. The kind was a third term in its one existing
  D013/W4 statement, so it added no statement. [Today `check_piece` dispatches through check
  groups (`checker.piece_checker.run_groups`), and the kind is its own group, `metric_parallels`,
  beside `parallel_perfects` and `beat_octaves` (`checker/piece_checker_groups.py`).]
- These stay byte-stable: `beat_octaves`, `find_pair_beat_octaves`, `law_beat_octaves`,
  `solver_costs_beat`, `subject_dcp_statement_gate` and `episode_exchange`.
- **Vocabulary.** The grid is called the "subdivision", because `vocabulary.md` reserves "section"
  for the rhetorical division (§1, §8). `vocabulary.md` gains "metric parallels" and "subdivision"
  at C1; this design adds nothing to it.

### 2.2 Severity: a WARNING

- The kind goes into `PIECE_FAULT_KINDS` and `PIECE_WARNING_KINDS`. It goes into none of
  `TWO_VOICE_HARD_ERROR_KINDS`, `PAIR_GATE_HARD_KINDS` or `SUBJECT_CLASS_HARD_KINDS`. The
  tier-partition assert enforces the tiering.
- This follows the 2026-09-18 precedent. An error tier would bar most ear-approved pieces, and Bach
  writes the class.

### 2.3 The seat's tiered price (`spun_vertical._first_parallel_free`, 35 statements at base)

[2026-09-25: NOT BUILT. This section is the design attempt 1 built and Bob refused; see *C2 status*.]

[Stage M1w (2026-10-01): the peer's per-onset ranker is no longer what fill 2 walks. The dialogue peer is SOLVED
once per span with the class as a lexicographic tier under the safety and harmony tiers, read at every grid point
(`figure_memory.md` S4.2 "M1w"); L's protected prefixes for a solved line are per row -- pinned `cons, clear, root
| tier`, skeleton `clear, rub, chord, cons | tier, repeat, hidden` (a change row's edge led by `tritone`), fill
`clear, rub | tier, repeat, hidden` (FM S4.3). The table below stays the record of the rankers' own prefixes;
`peer, weak onset`'s `melodic` is no longer protected on the solved peer. The leaping bass was unchanged then: 850's
`(move, floor)` bound every praeludium (M1w's drawn, solved bass was built but not enabled -- Bob refused it). Since
2026-10-07 the solved line is one weighted sum (`planner/spun_line_weights.py`), so these prefixes are history, and
the leapbass ranker (`realizer/spun_leapbass.py`, `_strike_order`) has been deleted.]

- **Input.** Each ranker returns `(pos, safety)` pairs in rank order. `safety` is the ranker's own
  safety prefix: the keys that protect a Bob-named or law-named fault. The ranker's sort key nests
  the prefix as its first element, so the order is byte-identical to today's flat key.
- **The prefixes** (the names are the rankers' own key terms):

  | Ranker | Safety prefix |
  |---|---|
  | peer, strong onset | `(tier, cons, clear, rub)` |
  | peer, weak onset | `(tier, melodic, clear, rub)` |
  | peer, root branch | `(cons, clear, root, tier)` |
  | `change_rank` | `(tritone, cons, clear, chord, tier)` |
  | support, and the suspension's plain path | `(root_owed, cons, clear)` |
  | leapbass (`_strike_order`) | `(move, floor)` plus the support's prefix |

- **The seat.** The D013 veto runs first and is unchanged. Then:
  1. `top` is the first D013-clean candidate.
  2. The seat scans, in rank order, the D013-clean candidates whose safety equals `top`'s.
  3. It returns the first one that adds no class pair. The added count is
     `|class(fig, trial)| - |class(fig, prev)|`, which is never negative, because the added note only
     adds verticals.
  4. Otherwise it returns `top`. There is no "fewest added" rule: when every same-safety candidate
     is priced, `top` wins.
- **Signature.**
  `_first_parallel_free(*, ranked: list[tuple[int, tuple[int, ...]]], ..., metre: tuple[int, int], seed_objs: tuple[Note, ...] = ())`.
  `metre` is required (L031). There is no `beat_onsets` default and no local helper.
- **Callers.** `spun_peer` already has `metre` in scope. `spun_leapbass` passes `req.metre`.
  `spin_bar_support` and `spin_bar_suspension` gain a required `metre`, passed by
  `spun_gesture._strong_beat_support` and `spun_suspension._suspension_support`.
- **Consequences, derived from the code:**
  - The price never trades a candidate for one that is worse on any safety key: consonance,
    melodic step, clearance (#0264), rub (C30), owed root, step tier (#0278) or the leapbass move
    class (BWV 850).
  - It can move a peer out of its lane, because `in_window` sits below the prefix. The D013 veto
    already does this.
  - There is no new assert. #0278's assert (every candidate D013-vetoed) is unchanged.
  - A residual is a D015/D012 warning, not an L021 fallback. D012 records the 2026-09-18 ruling
    that seats price W4's class and never veto it, and decision 5 (§4) extends that to this class.
- **What it retires:**
  - W4 §4.3's placement of the price above every rank key is superseded. W4's own episode price
    sits BELOW a strong dissonance (`beat_octave_cost` 90 < 120, W4 §4.1).
  - The law critic's cadence-span risk goes with it, because `cons` is in every prefix.

### 2.4 The reach it keeps: invention, sinfonia and duetto entries (C1)

- `src/planner/entry_planner_build.py:315-386` ranks candidate entries by the count of every warning except
  `voice_crossing` and the ending-scoped kinds. So `metric_parallels` steers entries with no planner
  edit.
- A candidate can only gain faults. The chosen entry therefore moves only if its own JUDGED surface
  gains a `metric_parallels` fault over the context baseline. The judged surface is the entry plus
  the adjacent cadence or entry stamps, with the episodes still unplanned. This monotonicity argument
  was checked against `:381-386`.
- The partition means entries do not move twice for events that D013 or W4 already weigh.
- The planner's own design justifies the reach: every non-exempt warning steers. The draft's ratio
  argument ("21 vs 4.5") is withdrawn.
- Excluding the kind from the planner would need a planner edit, which this lane may not make.
- **Provenance:** no listener named an invention instance, so **E011 binds this reach** (superseded for the
  imitative seats by his 2026-09-28 ruling, §4 question 5: E011 does not bind there). It is
  measured, recorded, and gated by Bob. If it moves under 2% of notes, it goes to the operator as
  "E011 would revert; the lane cannot without a planner edit" (§4, decision 7).

### 2.5 Byte-identical by construction

[The C1 record. Since then the subject library and the countersubject CP-SAT fill price the class
(M3c.1, M3c.2) and the accompanied canon's free bass vetoes it (Status); the episode solver alone
still does not read it.]

- C (the cello, now on the passage engine) and V are one voice each, so they have no pairs.
- The subject library, the CP-SAT law and the episode solver's price do not read the kind.
- The canon's notes are filtered by gate kinds only.
- S2's modules: `solve_layered` reads `law_beat_octaves`, which is unchanged.
- C1 moves I/X only, because nothing on the spun path calls `check_piece`. C2 moves spun pieces
  only: the `.note` and `.trace` of I and X stay identical, because no imitative genre renders
  through `spun_*`. A C2 move inside an I/X piece is a surprise.

### 2.6 The seat's surface (#0008)

The seat judges natural-scale MIDI. The checker judges the spelled surface
(`emission.emit.spell_and_emit`, then `theory.grid_harmony_spelling.spell_lines`). A raised figure note can create
or remove a perfect after the seat has chosen. D013's veto accepts the same convention
(`piece_checker_parallels.py:104-107`). Such sites are **predicted residuals**, registered by C0's
spelling column, never surprises.

---

## 3 · Hard stops (the operator is away)

A stop ends that commit's attempt, and it is written up here and in the log. A fix after a stop is
a new, registered change with its own single compose, never a knob.

| Stop | Trigger | What the session does |
|---|---|---|
| **Follow-on fault** | In moved bars, any of: a new `exposed_second`, `literal_repeat`, `bar_shape_repeat`, `chord_not_stated`, `unrooted_arrival` or D013 `parallel_perfect`; a Bob refusal (Bob, blind, names a fault at a moved bar that his same-prompt control on the BEFORE piece does not name at the same bar and class); a new E010 error | Do not land that commit. **C1 stands without C2**, because their reach is disjoint. No re-design is pre-authorised: the tiered price, the draft's fallback, is already the default. Park the branch and report. |
| **Surprise** | A registered prediction fails. That includes: a file predicted identical moves; a predicted move is absent; the first moved row is earlier than registered; a figure row moves; an unregistered residual appears, or a member count rises; I/X moves at C2, or moves before a flagged entry at C1; an R refusal flips; a clean pin goes red; a P1 per-work count is off outside the three named deviations (§1.2); a safety key predicted 0 is breached (a new C30 semitone rub, a clearance breach, a strong-onset second-voice dissonance, a tier-1 peer step, a leapbass move beyond 12 semitones, an owed root unstated or moved to another octave); a direct perfect appears that C0 did not register (a registered one goes into Bob's scope) | Stop, and diagnose by reading, never by recomposing. Register a new prediction as a new change and compose once. |
| **#0278 assert, or a non-zero compose exit** | The #0278 assert fires, or a compose exits non-zero. The canon's known engrave assert (`src/output/staff_assign.py:58`) is excepted. | Stop. Read the bar and the candidate set: it is a design error. |
| **Second recompose of the same change** | | Never. |
| **Reaching for a knob** | a seat, band, lane, weight, or prefix membership | Never. |
| **Master moved** | | Not a stop. Rebase, rebuild the BEFORE, compose the AFTER. |

---

## 4 · Delegated decisions

Every decision below was taken under the operator's unattended `/goal` delegation on 2026-09-25
("Make sensible decisions yourself"). None of them is his ruling. Each is recorded here and in the
log, and goes on his list.

1. **Fifths enter the class.** W4 had said that extending the kind to fifths "is a ruling on those
   numbers" (`fingerprints_w4_octaves.md` §1.2). The decision was taken on the census (prel2fig
   about 1.3 per 100 bars, in 3 or 4 of its 15 works) and is RESTATED on C1's P1 raw counts
   (§1.2): the engine's own checker reports the kind 13 times in Bach's checked two-voice keyboard
   works, **7 of them fifths** and 6 octaves. The inventions carry 11 (5 fifths, in BWV 772, 774,
   777 ×2 and 786; 6 octaves), 2.31 per 100 bars in 7 of 14 works; prel2fig carries 2, both fifths
   in BWV 889, 0.66 per 100 bars, but only 5 of its 15 works are checkable (nine double-stop, BWV
   858 is 12/16). Bach writes metric fifths, so they are reported as a warning and priced, never
   vetoed; the census's hand classification (§1.2) is commentary. *Delegated under `/goal`,
   2026-09-25.*
2. **The subdivision grid is added.** Bob's named 4/4 and 6/8 instances need it (B♭_3 bars 2 and
   14, F_1007 bars 8 and 21 lie on no beat pair). *Delegated under `/goal`, 2026-09-25.*
3. **Motion.** Similar motion is the spine and contrary octaves are the partner. Oblique pairs,
   contrary fifths and pitch-class-static pairs are excluded, and both pitch classes must move.
   *Delegated under `/goal`, 2026-09-25.*
4. **Warning tier**, after the 2026-09-18 precedent. *Delegated under `/goal`, 2026-09-25.*
5. [2026-09-25: NOT BUILT at the seat -- see *C2 status*. BUILT at span scale by the parts core's M1 (`figure_memory.md` S4.3): L prices the class with the span in view, lexicographically under G's safety, and never vetoes it.] **Priced, never vetoed, and TIERED under each ranker's safety prefix.** This supersedes W4 §4.3's
   placement above every key. The seat prices the metric class, not all of `beat_octaves`: oblique
   and pitch-class-static re-voicings are Bach's, and they are not priced.
   *Delegated under `/goal`, 2026-09-25.*
6. **A new kind that reports the class minus its siblings' reports**, rather than an in-place
   extension. Two alternatives were rejected.
   - Chaz's literal fix, which extends `find_pair_beat_octaves` to fifths in place, clears only 4 of
     the 8 named sites. It would also reach the subject gate, the episode exchange and the CP-SAT
     law.
   - A skip-one rule (any two common-offset verticals with one between them) forbids what Bach
     writes all the time: 72 in prel2fig's 716 bars, in 13 of 15 works, every one of them off the
     metric grid.

   *Delegated under `/goal`, 2026-09-25.*
7. **The I/X reach is kept**, because excluding it would need a planner edit this lane may not
   make. E011 binds it (superseded by his 2026-09-28 ruling, §4 question 5). If it moves under 2% of notes, it
   is recorded as "E011 would revert", and
   the operator decides. Not landing the kind at all would leave the seat pricing a class the
   checker does not report, against D010 ("guards detect, generators prevent").
   *Delegated under `/goal`, 2026-09-25.*
8. **Bob's B♭_3 bar 14 shape is priced although Bach writes it** (BWV 893 ×5, 2/2). This sets Bob's
   sentence against one Bach sequence. *Delegated under `/goal`, 2026-09-25.*
9. **The `check_piece_cli` fixes.** The CLI hard-codes `metre=(4, 4)`, so every beat and metric
   arm is wrong on a non-4/4 file. It gets a required `--metre N/D` with a format assert. Its
   return value was `len(faults)`, against its own docstring's "hard-fault count", and it becomes
   the error count. This is a fix-what-you-surface item, and no programmatic caller exists.
   *Delegated under `/goal`, 2026-09-25.*
10. **Dropped:** the window-seam seeding (§5, item 1) and the census re-mine. No ceiling is read for
    this kind, and P1's checker counts are the provenance. *Delegated under `/goal`, 2026-09-25.*
11. **Chaz's "10 of 16" is not adopted**, and claims are limited to named instances.
    *Delegated under `/goal`, 2026-09-25.*
12. **Tell him:** C_1004's off-phase octave is cured only through its shared note. The named sites
    that the tiered price leaves as residuals are listed with their reasons (Registered
    predictions). *Delegated under `/goal`, 2026-09-25.*
13. **The partition and the multiplicity are keyed on the ARRIVAL** (the two notes sounding at t2),
    not on the member's own two verticals being consecutive on D013's walk, and not on t2 alone.
    The first wording ("a spine member whose two verticals are CONSECUTIVE") let D013 and this
    kind both name one event when D013 reaches the arrival from an intervening re-struck or
    off-grid note: 4 kind lines in the BEFORE compose (invention C_1000 bar 32 beat 3, E5/A3 →
    D5/G3 with A3 re-struck; R's invention D_1006 bar 20 and invention G_1022 bar 16 beat 3 and
    bar 24 beat 3), each with a `parallel_perfect` line on the same pitches. It also let one
    arrival held from a subdivision to the next beat count twice, and a subdivision member name
    an arrival W4 reports at the next beat; neither occurs in the BEFORE or in Bach, and both are
    pinned by fixtures. The re-keyed rule drops the 4 (231 kind lines, from 235), changes no class
    member (338) and no Bach count (P1 unchanged), and makes the checker and the C0 instrument one
    rule: the implementer's "either grid's member" OR and the instrument's "the beat member only"
    differed on a shape the BEFORE never met, and both are subsumed, because both grids' members
    at one t2 share one arrival. *Delegated under `/goal`, 2026-09-25 (the C1 fixer, on the
    review's finding).*
14. **C2 (the seat's price) is not built.** Attempt 1 cured every predicted instance, and blind Bob
    refused 4 of the 11 moved pieces for faults the trade itself bought (held dissonances at weak
    attacks; perfects relocated off the grids). A variant simulator, validated note for note on
    attempt 1, shows every seat-local trade rule keeps that mechanism, and the only rules clean of it
    need a judge that renders the rest of the span -- the render loop this lane was scoped out of --
    for 9 to 30 cures of 119 and 1 of the 8 named sites. The cure is span-level planning of the
    second voice, handed to the N-voice lane and the operator (*C2 status*). *Delegated under
    `/goal`, 2026-09-25.*

**Departures recorded at C1** (none changes a registered count):

- `find_pair_beat_octaves` shares a new helper with the class walk (`_sorted_pair`), so its
  behaviour is unchanged but its zero-duration assert now reads "sounds on no grid point" for
  "sounds on no beat"; no test matched the old text. §2.1's "byte-stable" holds for its behaviour,
  not its source.
- `subdivision_length` states the binary division of a simple beat itself (the literal 2, an L028
  marker naming this design as its authority); a compound beat's subdivision is the denominator
  unit `beat_length` is three of. `theory.metre`'s accent grouping (`metre.py:147`), which the first
  wording cited, groups denominator units into accents and says nothing about halving a beat.
- `grid_onsets_in_range` phases on the bar line at or before `start` by a floor, not a truncation,
  so a negative start is walked correctly (no C1 reader passes one; the result for start ≥ 0 is
  unchanged).
- The `check_piece_cli` exit status is 1 when any file carries an error and 0 otherwise (decision
  9 said "the error count"): a status is read modulo 256, and argparse's usage error is 2.
  `tools/analysis/corpus_check_cli.py` returns its status the same way.

---

## 5 · Not this lane (D014 analysis)

These are what the goal needs that this design does not address. They are analysis, not deferral,
and no finding is filed without asking the operator.

1. **The moving peer's window seam is unseeded.** `spun_peer.spin_bar_peer` calls the veto without
   `seed_objs`. `spun_dialogue.py:63-64` records this as a decision: "`prev_fig` is unread: every
   live parallel_perfect of finding 0177 sits in a HELD-support span". No named instance needs the
   seed, E011 binds it, and `spun_dialogue` is a module S2 builds in.
   - C0 counts the straddles: members whose t1 falls in the previous chord window.
   - Before the commit, that count goes into the outstanding list's resolution: "recorded decision,
     measured N straddles; S2 (the module's builder) and the operator told".
   - [2026-09-25, resolved: C0 measured 0 peer straddles on the Q1 surfaces (1 seeded leapbass
     straddle, inside the tail). The C2 redesign found the larger seam: prelude Bb_1 bars 12 and 13 and
     Bb_3 bar 2 have a clean cure a seat could take only with the NEXT span in view, which renders after
     this one (*C2 status*). S2 (Continue S2) and the operator are told.]
   - [The parts core's M1, 2026-10-01: SEEDED. Every family's D013 veto, the peer's included, is seeded with the window's two planned tails at every spun window seam and every spun->spun span seam (`figure_memory.md` S4.2 change 3); `spin_bar_peer` is deleted with the window loops, the peer now a per-onset family under the line kernel.]
2. **Off-phase one-beat perfects.** Bach writes them (§1.2), so they are outside the class. C_1004
   bar 8's half-beat octave is one of them. [2026-09-25: a listener has now named this shape: in both
   of his C2 reads of prelude Bb_1 (the AFTER and its control, blind), Bob named the fifths at bars 17
   and 19 (A2/E4 to C3/G4, G3/D5 to Bb3/F5, both voices rising a minor third through one passing
   sixteenth, medium-high), which the class leaves out by this decision. Whether a named Bach-shaped
   instance outranks the Bach grounding is the operator's question, asked, not taken.]
   [2026-09-28, RULED: the BACH PRECEDENT STANDS -- off-phase one-beat perfects stay outside the class.]
3. **Pedal, gather, close and `spun_parallel` instances.** The seat cannot reach them. The checker
   reports them, and C0 lists them as unreachable.
4. **Direct octaves** (prelude F_2 bar 7). They belong to the N-voice rule (d),
   `nvoice_checker_rules.md` §4, which is spec-only.
5. **Whether the imitative seats, or the subject and episode solvers, should price the class.** The
   inventions write it in 11 of 15 works (§1.2). This is the operator's question. [2026-09-28, RULED
   **YES**, against the recommendation: the invention, subject and episode seats price the class too. E011
   does not bind (his ruling). **Its owner is the N-voice parts lane's M3** (`nvoice_parts.md` S10.2,
   its scratch design note under `output/nvoice_parts/m3/` is uncommitted: M3.0 and M3a landed, the episode seat M3b's, the library M3c's); the
   N-voice parts build
   (`nvoice_parts.md`) names its owner in its staged plan, since those seats are converted there.]
   [2026-10-06, M3 CLOSED (his (a)): the entry seat and the subject library price the class (M3c.1-M3c.3);
   the EPISODE seat does not. M3b (per-note, then slot-shape), M3b' (the head rule on the support) and Q4 (the
   carriers chosen jointly over the episode) each stopped, and Q4 was withdrawn for good on 2026-10-02, so
   episode members stay a reported, unpriced warning (`nvoice_parts.md` S10.2's M3 row).]
6. **T3's census is not extended.** No ceiling is read for this kind.

---

## Registered predictions

Registered from the C0 instrument before the C1 compose. The instrument is scratch: its rule is
`c0_rule.py` (v2, sha256 `54d724ef618c3f0d857b7696e608976c78c606bb57dea0f0ec7ea6f38b1671e5`),
driven by `c0_main.py`, `c0_run.py`, `c0_trace.py` and `c0_bach.py`, every predicate imported
verbatim from a `git archive 97fe7d523 src data` snapshot, and run read-only over the BEFORE
compose `q1_before2` (81 `.note` files, base `97fe7d523`). v1 (the per-t2, consecutive-walk rule
of the first wording) is kept beside it; v2 differs from it by exactly decision 13's four rows. The
rule quoted: a grid pair on the beat or subdivision grid (§1.1), both pitch classes moved, spine or
partner; one member per (voice pair, arrival), the earliest t2 naming it and the beat on a tie;
the kind drops a member whose arrival D013 (a consecutive common-offset pair satisfying
`is_parallel_perfect_pair`) or W4 (a beat pair satisfying `is_beat_octave_pair`) names. The
instrument reproduces the checker's own `.trace` lines exactly (131/131 `beat_octaves` and 18/18
`parallel_perfect` lines, R included), and the built checker equals it member for member on the BEFORE.

**C1 (the checker arm).** Kind lines = the `metric_parallels` `.trace` lines C1 adds; class = the
seat's view (C2).

| Set | Pieces | Class | Kind lines (pieces) | Per piece, kind/class where nonzero |
|---|---|---|---|---|
| P | 11 | 12 | 5 (4) | prelude Bb_1 1/3, Bb_3 2/2, C_9 1/1, Eb_23 1/1; class only: Eb_5 0/1, F_2 0/2, toccata C_2 0/2 |
| A | 4 | 17 | 17 (4) | arch Bb_1021 10/10, C_1000 2/2, C_1004 2/2, F_1007 3/3 |
| S | 3 | 3 | 3 (2) | prelude F_14 2/2, F_19 1/1 |
| T5 | 3 | 4 | 0 (0) | class only: toccata F_5 0/2, G_4 0/2 |
| K | 28 | 83 | 59 (22) | arch Bb_1010 6/6, Bb_1022 1/2, C_1003 1/2, C_1005 3/3, C_1008 1/1, C_1013 2/2, C_1017 2/2, C_1018 3/4, C_1023 3/4, Eb_1006 1/1, Eb_1012 3/4, Eb_1016 3/3, F_1001 1/1, F_1014 1/2, F_1015 3/6, F_1019 9/15, F_1020 7/7, F_1024 2/4; prelude Bb_21 4/5, Eb_16 1/1, Eb_7 1/1, F_10 1/3; class only: arch C_1002 0/1, Eb_1011 0/1, prelude Bb_20 0/1, C_12 0/1 |
| I | 3 | 21 | 15 (3) | invention Am_1003 5/5, C_1000 4/6, Eb_1084 6/10 |
| X | 3 | 24 | 19 (3) | canon_third_accompanied G_1 9/10, duetto G_1000 8/10, sinfonia C_1000 2/4 |
| R | 21 | 174 | 113 (21) | invention A_1000 6/9, A_1003 5/7, A_1004 3/6, A_1005 5/6, A_1013 9/12, C_1001 1/4, C_1007 4/6, C_1015 9/13, C_1019 4/6, C_1020 9/10, D_1006 2/4, D_1011 1/4, D_1012 2/3, D_1016 10/17, F_1002 8/10, F_1008 7/12, F_1010 1/7, F_1014 10/12, F_1021 9/12, G_1009 3/4, G_1022 5/10 |
| C, V | 5 | 0 | 0 | one voice each |
| **All** | 81 | **338** | **231** | |

- Every P/A/S/T5/K/C/V `.note` is byte-identical. Their `.trace` fault lines gain exactly the kind
  lines above, and nothing else in `.trace` changes; `warns` in `batch_summary.txt` and the
  "W warning(s)" of `_compose_stdout.txt` rise by the same count per seed; scores are unchanged.
- **I/X, one-sided.** A flagged entry is one whose judged bars (the entry plus its adjacent cadence
  or planned-entry stamps) hold a kind member's t2. Flagged: invention Am_1003 bar 32; invention
  Eb_1084 bars 7 and 17; sinfonia C_1000 bar 20. A piece with no flagged entry (invention C_1000,
  canon_third_accompanied G_1, duetto G_1000) is byte-identical except its kind lines and `warns`.
  A flagged piece moves nothing before its first flagged entry's bar; after it, anything may move.
  Scores change only on moved seeds.
- **R.** Flagged: invention D_1012 bar 16, F_1008 bar 27, G_1022 bars 16, 20 and 24; every other R
  piece (invention D_1006 among them: its only flagged entry under v1 was decision 13's bar 20
  member) is byte-identical except its kind lines and `warns`. The refusal count is unchanged.
- Any other differing file in a piece whose `.note` is identical is a surprise (§3).
- P1 (Bach) is registered in §1.2 above.

### C1 measured (the confirming compose, 2026-09-25, base `97fe7d523`)

BEFORE `q1_before2`, AFTER `q1_c1_after`, the same day, sets P, A, S, T5, C, I, X, V, K and R.

- **Kind lines: 231 predicted, 231 reported**, piece for piece and line for line (bar, beat, voices).
- **No `.note` moved in any set**, the six flagged I/X/R pieces included (the one-sided prediction
  allowed them to move after their flagged entry; none did). 538 files byte-identical; the only
  differences are the 59 `.trace` files (the kind lines plus their `Faults:` / `FAULTS` header count)
  and the compose logs' `warns` column (`batch_summary.txt`, `_compose_stdout.txt`,
  `_compose_stderr.txt`), each rising by exactly its piece's kind lines. Scores unchanged.
- **E010:** unchanged -- 0 errors everywhere except invention Eb_1084's baseline
  `unwarranted_chromatic` (1 before, 1 after).
- **R:** 21 composed, the same 4 refused (1017, 1018, 1023, 1024, the development key walk).
- **E011 for the I/X reach (§2.4): 0 notes moved** on every Q1 and R seed. The entry planner's
  warning count sees the new kind, but no chosen entry's judged surface added a member over its
  context, so the reach is real in principle and nil on this population.
- **P1** (`tools/analysis/corpus_check_cli.py`, read-only on `canonical.db`): the 14 checked two-part
  inventions report `metric_parallels` 11 (772 1, 774 1, 777 2, 782 1, 784 1, 785 4, 786 1), with
  `beat_octaves` 10, `parallel_perfect` 15, `voice_crossing` 10, `voice_unison` 5 and 0 errors
  unchanged; prel2fig checks 5 of 15 movements (9 refused for double stops, BWV 858 for its 12/16
  metre) and reports `metric_parallels` 2, both BWV 889.

### C2 attempt 1 measured -- REFUSED by Bob (2026-09-25); not landed

Confirming compose `q1_c2_after` against `q1_c2_before` (base `28fa45632`), the tiered price as §2.3
states it.

- **The registration held where it was read.** 142 of 27,683 notes moved (0.51%), all second-voice
  rows (no figure row moved); I, X, C and V byte-identical. P, A and S moved exactly the registered
  rows, every named site included. Seven K arches differ from the registered simulation in a few rows,
  every one either the final onset of a hand-over bar (whose `approach` key reads the next bar's
  planned figure target, which no trace prints -- the registration flagged the dependence) or inside
  a window the simulation had flagged unreproduced before the compose (arch Eb_1016 bar 16, F_1020
  bar 10). E010 0 errors on every moved piece; no fault kind rose in any piece; `metric_parallels`
  fell P 5 to 2, A 17 to 4, S 3 to 0, K 59 to 9, `beat_octaves` fell (prelude Bb_1 bars 12-13 gone).
- **Bob (blind, isolated, a same-prompt control of each BEFORE), 11 moved pieces:** PASS on the named
  fault for arch C_1004 and F_1007 and preludes Bb_3, Eb_23, F_14 and F_19; BASELINE for arch
  F_1020; **REFUSAL for prelude Bb_1 and arches Bb_1021, Bb_1010 and F_1019.** In every refused piece
  the control named the predicted instances and the AFTER did not -- the cure worked -- but the AFTER
  named new faults at moved bars the control did not.
- **Root (Chaz), two mechanisms of the trade itself:**
  1. **The weak peer prefix `(tier, melodic, clear, rub)` holds no consonance key.** The same-safety
     replacement may therefore be dissonant at its attack and held there: prelude Bb_1 bar 13 (a
     fourth D5/A2), arch F_1019 bars 2 and 8 (ninths A4/G3, E5/D3), and through the cascade of
     `prev_pos` / `persist` prelude Bb_1 bar 7 (a tritone E5/A#2). The §2.3 sentence "the price never
     buys a worse candidate on consonance" is FALSE for the weak peer row.
  2. **The trade relocates perfects to positions the class cannot see.** The replacement or its
     cascade makes an off-phase one-beat perfect (arch Bb_1010 bar 21, octaves C5/C4 to Bb4/Bb3 across
     A4/Eb3; F_1019 bar 6, F4/F3 to E4/E3) or contrary octaves on adjacent off-grid sixteenths (arch
     Bb_1021 bar 16, C5/C4 to Eb5/Eb3) -- shapes the class leaves out (§1.2) because Bach writes them,
     so the seat's `<= priced` test and the checker are both blind to what the trade made.
- **Consequence (hard stop, "the first follow-on fault"):** C2 attempt 1 is not landed. C1 stands on
  master. The attempt's branch was deleted 2026-09-28; this section is its record. The re-design must make the
  TRADE at least as clean as the top on consonance at the attack and on every perfect succession near
  it, measured on the simulation before any new compose.

### C2 status: analysed, NOT built (2026-09-25)

**Decision (under the operator's delegation, decision 14):** C2 is not built. C1 stands on master, so the
class is reported in every trace; no seat prices it. [As of 2026-09-25. The seats that price it
since are listed in the Status.]

**The measurement behind it.** A variant simulator (scratch `c2b\`, then `c2r\`) replays every spun
window of the 49 spun pieces of the Q1 sets, threading `prev_pos`, `prev_dir` and the seam tail as the
render does; run with attempt 1's rule over `q1_c2_before` it reproduces `q1_c2_after` note for note
(142 moved, 0 rows different). Over the 119 class members of that surface:

| Trade rule | Notes moved | Class cured | Bought at the trade (dissonance / broad perfect) | Cascade faults |
|---|---|---|---|---|
| V1 attempt 1 (same-safety, first unpriced) | 142 | 83 | 45 / 5 | 22 dissonance, 19 perfect |
| V2 + consonance no worse than the top's, at the attack and over held figure notes | 96 | 55 | 0 / 26 | 16 / 10 |
| V3 + no perfect succession within one beat anywhere on the walk | 79 | 48 | 0 / 0 | 13 / 8 |
| V4 + lookahead over the rest of the chord window | 46 | 32 | 0 / 0 | 2 / 1 (and 3 across the window seam) |
| V6 lookahead to the end of the span | 38 | 30 | 0 / 0 | 0 / 1 (across the span seam) |
| V12 V6 + no new direct octave on the beat, no new x-y-x-y, no change reaching the next span | 9 | 9 | 0 / 0 | 0 / 0 |

- Every seat-local rule (V1-V3) keeps the mechanism Bob refused: the trade or its cascade buys held
  dissonances and perfects the class does not see.
- Every rule clean of Bob's refused faults (V6, V12) needs a JUDGE that renders the rest of the SPAN twice
  per trade -- a factoring of `spun_gesture.render_spun_span`'s window loop, the render loop this lane
  was scoped out of (its coordination with the N-voice S2 lane, whose S2.14 edits that function), and
  replay contracts in `spun_request`. V12 would then move 9 of 27,683 notes and cure 1 of the 8 named
  sites (F_1007 bar 21); prelude Bb_1 bars 12 and 13 and Bb_3 bar 2 have a clean cure the seat cannot
  take only because the next span renders after this one.
- **Where the cure lives (the hand-off).** The metric parallels Bob named are made by a second voice
  chosen one note at a time with no view of what follows. A clean alternative exists where the voice's
  line is chosen with the rest of its span in view (and across the span seam: the moving peer is unseeded
  there, §5 item 1). That is span-level planning of the second voice -- Chaz's S1.6 roots 1 and 2 (the
  figure tiled bar by bar with no carry; no harmonic resolution contract) and the peer's seam seed, all in
  the N-voice lane's modules. The simulator, its validation and every variant's per-piece rows are the
  starting point (`serenda-wt\_archive\beat-parallels\c2r\variants.txt` / `.json`, V12's plan
  `c2b_plan.md` beside it -- held ONLY until the N-voice lane that owns the cure lands or drops it,
  then deleted); attempt 1's code and its registered predictions were deleted 2026-09-28.
- **[2026-09-28, RULED] the cure rides the N-voice PARTS core.** Figure memory -- span-level planning of
  the second voice -- is built INSIDE the new core (`nvoice_parts.md`), as its own note-moving stage after
  the note-identical N=2 restatement; that stage is where this simulator is harvested, and the archive is
  deleted when it lands. The 14 delegated decisions of §4 were RATIFIED the same day and are now the
  operator's rulings.
- **[2026-10-01, BUILT: the parts core's M1, landed as M1-S.]** The second voice is PLANNED over the span at plan
  time against TODAY's runner figure (`docs/Tier3_Design/figure_memory.md` S4; the carried statement is M1c's, not
  built): G restates the ranker's line with every family's veto seeded at
  every spun seam, and L, one exact solve per segment of the span chain with the runner fixed, departs from G only
  where a departure cures a `metric_parallels` member and adds no fault instance G lacks (its relational
  protections are the faults Bob refused in attempt 1). L judges the SOUNDING surface, so a departure re-spells
  nothing (A.0 R33). As landed, each uncured member was traced with the first protection that blocked every
  cure (`line {member} uncured: {protection}`); no such line is emitted by `src/` today, the solve having become
  one weighted sum on 2026-10-07 (`planner/spun_line_weights.py`). The archive's Bach weak-attack measure was reproduced and committed as
  M1.0 F4 (`data/mined/nvoice/figure_memory/weak_attacks.yaml`), the class and its named sites are columns of the
  figure-memory reporter (`tools/research/figure_memory_report.py`), and the archive is deleted with M1's landing (S7.6).
- **What stands.** C1: the class is reported (`metric_parallels`), so every piece's trace names the
  instances Bob hears; the named sites stay residual, as they were before this lane. [2026-09-25. Since
  M1 (2026-10-01) the spun second voice prices the class; see the Status.]
