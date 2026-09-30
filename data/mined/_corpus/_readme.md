# mined/_corpus

**Cross-slice mined tables.** The sibling `data/mined/<slice>/` folders each hold one
genre-coherent slice's grammar (documented by `data/mined/_readme.md`, which governs those and
is not repeated here). This `_corpus/` folder is different: it holds mined tables that are
**corpus-wide, not tied to one slice** — each is measured over a population that spans the
canonical corpus (or a texture-defined subset of it), and each is regenerable by its own
`tools/mine_*.py` script. Every file carries a `corpus:`/`meta.corpus` stamp (schema, db
label, `derivations`) so a stale artefact read against a later corpus is caught.

Six are read live straight from here (a deliberate choice — the engine reads what was actually
mined, not a promoted copy nobody compared against): `chord_quality`, `peer_rhythm`,
`canon_rhythm`, `canon_register`, `countersubject_figures` and `countersubject_span`. Two
(`close_shape`, `genre_length`) have their live loader pointed at `data/grammars/`, and the
`_corpus` copy is the **staged** mine output awaiting a separate, considered promotion. One
(`tonal_answer`) is **evidence**: no code loads it, and the rule it grounds is written in
`counterpoint.answer` — the reason it is committed is that the previous answer measurement's
scripts were destroyed and its numbers could not be re-derived (#0510). `final_sonority.yaml`
and `half_bar_clock.yaml` carry **no section below** — a documentation gap that predates this
sentence and is not filled by guessing.

**Which tables are on the current corpus, after #0523 (2026-09-21).** Seven are:
`chord_quality`, `countersubject_figures`, `half_bar_clock`, `peer_rhythm`, `canon_rhythm`,
`canon_register`, `final_sonority` (and `tonal_answer`, mined the same day). Each was
regenerated and each moved only where it was predicted to — see its own section. Two of them,
`tonal_answer` and `countersubject_figures`, read `tMovement.key` and were re-mined again on the
**2026-09-29** WTC-II-keys corpus: the first moved exactly BWV 883's and 893's degree labels, the
second its stamp alone (their sections). The other five read no movement key and keep their
2026-09-21 stamps; the rebuild changed no table they read (`data/mined/_readme.md`, *The
2026-09-29 re-mine*). **Three were
deliberately NOT regenerated**, and that is a hard stop under the operator's 2026-09-21 ruling,
not an oversight:

- `countersubject_span.yaml` — its `span_draw` section is the counterpoint solver's live DATA
  CONTRACT (`src/counterpoint/span_draw.py`, whose loader refuses any other shape), so every
  countersubject solve would change. Its header no longer reads as a claim about the catalogue
  NOW — the catalogue was fixed at source, and the header says so while recording that THIS
  STAGED TABLE predates the fix and keeps the old reading for BWV 873's rows alone. That is
  exactly why regenerating it is a change and not a refresh. The bound is small and stated: a
  span or a leap is a letter count, so no value can move by more than a letter at a chromatic tone.
- `close_shape.yaml` — its population is corpus-WIDE (`length_cdf` over 433 movements,
  `dominant_upper` over 68 two-voice closes). The #0461 rebuild's roster change moves it to
  441 / 71, i.e. for a reason that is neither BWV 873 nor the ruled solo-string exclusion. That
  is the `register_frame.yaml` class of stop, and it moves the close of every piece.
- `genre_length.yaml` — likewise corpus-wide and likewise roster-moved: the split cello suites
  and the solo violin works add whole movements to nine genres (allemande 35 → 40, courante
  32 → 37, sarabande 36 → 41, gigue 31 → 35, prelude 126 → 132, and gavotte and bourree cross
  the 16-movement floor). Those are real Bach bar counts and the growth may well be correct —
  which is precisely why it is a decision and not a refresh.

All three stay on the **2026-08-03** stamp. Every reader of a raw movement id out of one of them
checks that stamp, so a stale read fails loudly (L017).

## chord_quality.yaml

`P(quality | degree, mode)` for the harmonic-colour draw. Read **live from here** by
**`planner/quality_source.py`** (`QUALITY_TABLE_PATH = .../data/mined/_corpus/chord_quality.
yaml`), parsed via `planner/quality_table.py`. Population is the `preludes` SLICE (chord quality
is texture-dependent: a four-note chord cannot sound in two voices, so it is mined over
<=4-actuator movements). Regenerable: `tools/mine_chord_quality.py --slice preludes`.

Regenerated 2026-09-21 (#0523) and decomposed exactly: the same 96 works, the same 9,791 chords,
the same `marginal`, and **not one of the 95 `profiles` rows moved a value** — 94 of them moved
only their movement id, which is the finding's own subject. `rows` shifts 29 chords from `major`
to `minor`, and BWV 873 accounts for all 29: adding its own contribution back cell by cell gives
a non-negative implied old row everywhere and sums to exactly its 247 chords. The cause is the
catalogue key fix (C♯ major → C♯ minor) reaching `tHarmony.local_key`, which is what `rows` is
keyed on — never the movement's own key label.

- `corpus` — the corpus stamp.
- `population` — `slice`, `movements`, `chords`, `profile_movements`, `profile_min_chords`.
- `qualities` — the ordered quality alphabet (`dom7`, `major`, `minor7`, ...); the order the
  `profiles` rows follow.
- `marginal` — the pooled `P(quality)` over the whole slice.
- `rows` — the shared conditional grammar: `rows[mode][degree]` is `{n, <quality>: share ...}`
  keyed by scale degree (including altered degrees like `+#4`). `mode` is `major`/`minor`.
- `profiles` — per-movement colour rows a piece blends to draw its own palette (R4e hull
  blend); each row is `[movement_id, work, n, <one share per quality in `qualities` order>]`.
  Not keyed by mode.

## peer_rhythm.yaml

The two-voice PEER RHYTHM grammar — how the accompanying voice attacks against the figure.
Read **live from here** by **`planner/peer_rhythm_source.py`** (`PEER_RHYTHM_TABLE_PATH =
.../data/mined/_corpus/peer_rhythm.yaml`), parsed via `planner/peer_rhythm_table.py`; stamped
onto every `spun_dialogue` span. Mined over the two-actuator clavier corpus by
`analysis.device.extract_peer_rhythm`. Regenerable: `tools/mine_peer_rhythm.py`.

**The population is CLAVIER, and since 2026-09-21 the query says so (#0523).**
`actuators == 2` alone is a texture test, and an unaccompanied violin or cello is ONE line whose
double stops the encoding spreads across two actuators — read as a two-voice dialogue it never
was. `tools/mine_peer_rhythm.py` now ANDs in `selection_source.solo_string_clause`, imported
rather than restated (a second spelling of "which sources" is a second authority, L017). The
2026-09-21 re-mine decomposes exactly: 262 → 251 density rows, the 11 that left are every one a
BWV 1002 / 1003 / 1004 / 1007 movement, **none entered, and not one shared row moved**; the four
metres those 11 sat in (4/4, 3/4, 6/8, 12/8) are the only profiles whose bar counts change, and
`excluded` / `profile_excluded` are unchanged. Without the clause the same re-mine reads 272
movements, gaining BWV 1008-1012 — the cello suites the #0461 rebuild split.

**Split by the FIGURE's currency since 2026-09-23, and not drawn from** (peer_rhythm_grammar.md
§6). The mine also classes each bar by its figure's currency — the figure actuator's modal onset
gap, binned by `common.figure_currency.modal_currency`, the rule the planner classes a drawn cell by —
and pools per (currency, metre) under the same 100-bar floor. The re-mine was ADDITIVE:
`density_population` and `metre_profiles` are byte-identical to the 2026-09-21 file; only
`currency_profiles` and two `meta` counts were added. **The split is measured and NOT drawn from**
(operator ruling 2026-09-23): the peer's rates stay the metre's, because a sparser peer drawn from
the 8th split holds notes across figure onsets its pitch was never checked against (prelude 24
gained eight clashes). What the figure's currency decides is whether a dialogue piece may run in it
at all: 8ths in 3/8 are refused by ruling in `data/grammars/peer_rhythm_refusals.yaml`, which lives
there because a re-mine must not be able to drop a ruling.

- `meta` — `corpus` stamp, `movements`, `two_voice_bars`, the `excluded` / `profile_excluded`
  census, `currency_profile_excluded` (per currency, the metres under the floor and their bar
  counts) and `single_onset_bars` (pooled bars whose figure struck once, so carry no currency).
- `density_population` — one row per movement: `{catalog_number, ordinal, title, metre, bars,
  density, equal_rate, curve}`. `density` is the movement's median peer:figure onset ratio (a
  piece draws its density from this population); `curve` is that ratio's median in each of 8
  equal position bins — the density SHAPE used to give a spun piece an arc.
- `metre_profiles` — per metre, `{slots, bars, rates}`: the pooled peer attack rate at each
  16th (or metre-appropriate) slot. Density is metre-blind, so a metre-changing movement
  contributes a density but no profile; a metre below the profiling floor is dropped and
  counted.
- `currency_profiles` — per figure currency (`8th`, `16th`, `32nd`, `other`), per metre,
  `{slots, bars, rates}`: the same rates over only the bars whose figure runs in that currency.
  Against 8ths Bach's peer keeps to the beats (3/4 slot 2: 0.21 against 0.46 pooled). Loaded and
  validated by `planner/peer_rhythm_table.py`; read by no draw (the split ruling).

## canon_rhythm.yaml

How Bach's canonic voices BREATHE, per metre class. Read **live from here** by
**`counterpoint/gesture_rhythm_table.py`** (`_TABLE_PATH = .../data/mined/_corpus/canon_rhythm.
yaml`) and drawn from by `counterpoint.gesture_rhythm`, which gives the product-A subject composer
its duration window, its seam breath, that breath's rest and its close arrival value -- so a subject
composed for a canon can hold a minim and stop, which the invention constants it used to carry made
impossible. Population is every `canon` movement of 2 or 3 actuators (the bare pair, and the
accompanied pair plus free bass); which actuator is the bass is ASSERTED by register, never taken
from its ordinal. Regenerable: `python tools/mine_canon_rhythm.py`.

- `meta` — the `corpus` stamp, the `population` query verbatim, the `movement_floor` below which a
  table is unusable, and the `excluded` census (a movement whose metre is absent or changes
  mid-piece has no single bar length, so its 2-bar windows cannot be measured).
- `classes` — `class -> role -> table`. The classes are `simple` (denominator 2 or 4),
  `triple_simple` (3/8) and `compound` (a dotted beat); the roles are `canonic` (the strict pair,
  actuator ordinals 1-2) and `bass` (the free bass, ordinal 3). A table with fewer movements than
  `movement_floor` is written `{insufficient_n: true, movements: n}` and REFUSES at the draw.
- Each table carries `value_share` (the inter-onset value mix), `long_value_share` (the relative
  mix of the values a voice HOLDS -- 1/4, 3/8, 1/2, 3/4, 1 -- with `long_unlisted` counting the
  long values outside that alphabet), `rest_time_share` (`median_low`/`p10`/`p90` of the share of
  a voice's time that is silence), `rest_length_share`, `two_bar_window`
  (`with_minim`/`with_quarter`/`with_rest` over sliding 2-bar windows, the unit the composer draws
  at), and the per-voice census behind them (`rest_per_voice`, `longest_ioi_per_voice`).

> **Known defect, #0364:** `canonic` above is taken to be actuator ordinals 1-2 and `bass`
> ordinal 3. Ordinal is MIDI order, not role. `tools/mine_canon_register.py` DETECTS the pair
> from the notes and finds it at other ordinals in several movements (clearest: movement 536,
> BWV 1087/8, where the pair is ordinals 3 and 1 at perfect match, so ordinal 2 is not canonic
> at all) — so those movements are pooled into the wrong role here. Re-mining moves every
> composed canon subject, hence every canon, so it is its own ear-gated session.

## canon_register.yaml

The REGISTER relationship of Bach's canonic pairs, and the shape of his canon SUBJECTS. Read
**live from here** by **`canon/canon_select.py`** (`BANDS_PATH = .../data/mined/_corpus/
canon_register.yaml`), which ranks the canon draw's admitted candidates against it before any is
solved. Same population as `canon_rhythm.yaml` — but the canonic pair is **DETECTED** here (a
strict time lag between two actuators, scored symmetrically over both voices' onsets), never taken
from an ordinal; the movement title is the independent check on that detection and never its
source. Regenerable: `python tools/mine_canon_register.py`.

- `meta` — the `corpus` stamp, the `population` query verbatim, how many movements were
  `detected` of those queried, and `min_subject_notes` (a one-note subject's median IS its
  opening by construction, so it carries no shape evidence and is excluded from the band).
- `direct` — the canons whose follower is a TRANSPOSITION. `gap_error` is the residue of
  `median(follower) - median(leader)` against the interval the maps name: **min -2, max +2 over
  eleven canons from the unison to the twelfth**. The realised gap IS the canonic interval; Bach
  does not seat the image a register away from its model.
- `inverted` — the canons whose follower is a MIRROR. `target: none`, and that is the
  load-bearing line: `gap = axis - 2 * median(leader)`, so a PITCH sets the register rather than
  an interval, and `gap_values` scatters across 27 semitones. **Do not average it into a target** —
  a selection aimed at one would be aiming at a number Bach does not observe.
- `subject_median_offset` — the subject's `median - opening` in semitones, over the leader's
  material through one lag. `zero_share` 0.067: Bach's canon subject LEAVES its opening, in
  fourteen of his fifteen shaped ones. `abs_band` is the range he observes when it is not zero.

## countersubject_figures.yaml

The figures of Bach's GENUINE countersubjects — the line the first voice plays against the first
answer, not the lowest part under a subject's opening bars (mostly an accompanying bass) — which
the line countersubject is constructed from (`docs/Tier3_Design/sg_engaging_subjects_solution.md`
§4.7). Its consumer is the line countersubject composer (`counterpoint.cs_build_table`, landed
2026-09-16), reached from a `--invertible false` subject sweep. Mined by
`analysis.device.extract_countersubject` and its siblings (`_streams`, `_tables`, `_motion`, `_io`;
records in `countersubject_types`). Regenerable: `python tools/mine_countersubject_figures.py`.

**Population (P1).** The preferred movements of BWV 772–801 of corpus genre `invention` or
`sinfonia` and BWV 846–893 of genre `fugue` (78, asserted; none changes metre, asserted). Voice A is
the actuator whose first note sounds first (tie: lower MIDI ordinal), voice B the next to start;
L = onset(B) − onset(A), and the window is [onset(B), onset(B) + L). The countersubject (CS) is A's
line in the window, the answer B's, one note per onset, each keeping the note on the side away from
the other voice (CS above = A's median attacked MIDI in the window over B's). Skipped and counted in
`meta.skipped`: L under one beat, A silent for more than half the window, fewer than 3 CS attacks.
Pitch is transposed by the movement's key label (`tMovement.key`, else the catalogue `work_key`) to
C major / A minor and spelled with sharps, so motion KIND is decided in semitones and letters give
only sizes. **BWV 873's catalogue key WAS the defect named here** — C♯ major for a C♯ minor fugue,
spelling its countersubject three accidentals off. It was fixed at source in `bach_catalogue.yaml`
and the 2026-09-21 re-mine reads the corrected key (#0523). That is the whole of this table's
movement since the 2026-08-03 mine, measured against a control that forced the old label back and
reproduced the committed file exactly: one leap re-spells from an augmented second to a third
(`leap_sizes` 2: 88 → 89, `excluded` augmented-second 3 → 2). Every other table is unchanged.
`countersubject_span.yaml` still carries the OLD reading and says so.
**Re-stamped on the 2026-09-29 WTC-II-keys corpus, content unchanged.** That build keys BWV 883's
and 893's fugues F♯ minor and B minor where the MIDI byte read A major and D major (see
*tonal_answer.yaml*). Each wrong key is the RELATIVE major of the right one, so the transposition to
C major / A minor is the same number of semitones either way (+3, −2) and every note spells as
before. Measured: mined on main's 2026-09-23 corpus and on the rebuild, the two files differ in
`meta.corpus` alone, and the 2026-09-23 file equals the committed 2026-09-21 one but for that line.
The beat is 3/den in a compound metre (numerator divisible by 3 and above 3, 6/4
included), else 1/den; every beat table reads only the beats lying wholly inside a window.

**The three per-beat tables are taken over the CROTCHET beat, and that is their whole key** (#0493,
measured 2026-09-21). `beat_attacks`, `beat_patterns` and `figures_by_attacks` read 4/4, 3/4 and 2/4
beats and no other width. The beat — not the metre — is what they are distributions of: the 16th-slot
placement inside a crotchet beat is metre-INVARIANT (3/4 against 4/4 p = 0.20; 3/4 + 2/4 p = 0.16,
stratified label permutation over 20000 shuffles), so the old 4/4-only filter on `beat_patterns`
discarded 61 of Bach's 244 crotchet beats for nothing, while beat WIDTH is decisively not invariant
(crotchet against every other width: p < 0.0001 on the attack counts, p = 0.0086 on the figures) and
its two siblings were pooling 176 incommensurable beats. The metre difference INSIDE the crotchet
class is real (`figures_by_attacks` p = 0.0061, `beat_attacks` p = 0.0073 over 3/4 + 2/4, and not the
answer's doing at p = 0.12) and is deliberately NOT keyed, because the corpus cannot pay for it: 61
beats against 183 leaves the minority `beat_attacks[0]` EMPTY and four more blocks in single digits.
That is a measured negative — do not re-propose the split without more corpus.

- `meta` — `corpus` stamp, `population` (the rule in words), `movements` (queried), `used`,
  `skipped` `{reason: n}`, `windows`, `beats` (every whole beat counted), `beats_crotchet` (those the
  three per-beat tables are taken over), `beats_by_beat_width` (`{16th slots: whole beats}`, so the
  beats no table reads are named), and `excluded` `{reason: n}` for every exclusion below.
- `beat_attacks` — `{answer_bucket: [n_cs0, n_cs1, n_cs2, n_cs3, n_cs4]}`: per whole beat, the
  answer's attacks starting in it (the key) against the CS's (the list position), buckets 0–4, 4
  meaning 4 or more. The rhythmic conversation: a row is what the CS does while the subject attacks
  that often.
- `beat_patterns` — `{k: {'SSSS': n}}`, k = 1–4: per crotchet beat, the CS attacks as four characters
  over the beat's 16th slots (`'1'` struck, `'0'` not; `'1010'`), keyed by the beat's attack count. A
  beat with any attack off the 16th grid (a triplet, a 32nd) is excluded and counted; a beat with no
  attack is not recorded. Slot strings are quoted so they load as strings.
- `figures_by_attacks` — `{bucket: {figure: n}}`, bucket = the CS attacks starting in the beat (0–4,
  4 meaning 4 or more), each figure under the bucket its beats actually had: `rest` (nothing
  sounding) and `hold` (a note sustains) under 0; `single` under 1; `two-step` (1–2 st), `two-leap`,
  `two-octave` and `repeat` (every move 0) under 2; `repeat`, `run` (all steps, one way), `turn` (all
  steps, turning), `arpeggio` (every move 3–5 st) and `mixed` under 3 and 4. Summed over the buckets
  it is the flat per-beat figure mix over `meta.beats_crotchet`.
- `strong_attack_verticals` — at every CS attack on a strong beat (beat 1, and beat 3 of a four-beat
  bar) against the answer note sounding then, |CS − answer| mod 12 grouped: `unison-octave` 0,
  `third` 3–4, `sixth` 8–9, `fifth` 7, `fourth` 5, `second-seventh` 1, 2, 10, 11, `tritone` 6. An
  attack over an answer rest has no vertical.
- `skeleton_moves` — the CS pitch sounding at each whole beat (attacked or held); between adjacent
  beats that both sound: `repeat` (same pitch), `step` (0–1 letters, the pitch changing), `third`
  (2), `fourth-fifth` (3–4), `sixth+` (5 or more). `skeleton_turns` — `continue` / `turn` between the
  directions of consecutive non-repeat moves on that beat line; a beat in a rest breaks it. The composer
  does NOT draw from these two: its beat line is what its note moves make, and a sweep's constructed
  countersubjects are checked against them (sg_engaging_subjects_solution.md §4.7, the hard stop that
  retired the independent beat-line draw).
- `note_moves` — over consecutive CS attacks in the window: `repeat` (0 st), `step` (1–2 st), `leap`
  (3 st or more). `note_turns` — `continue` / `turn` over consecutive non-repeat moves (a repeat is
  not a move).
- `leap_sizes` — `{2: n, ..., 7: n}`, each leap's size in diatonic steps (2 = a third … 7 = an
  octave). An augmented second (1 step, 3 st) and a leap wider than an octave (more than 7 steps) are
  excluded and counted.

## countersubject_span.yaml

How wide Bach's countersubject lines range over ONE subject length, and how far apart the lines of
an exposition sit, through the first THREE entries (2026-09-17). **READ LIVE by the counterpoint
solver's span law**: `src/counterpoint/span_draw.py` loads its `span_draw` section and every
countersubject solve draws its span bound from it (`counterpoint_solver_legal_set.md` §20). A
change to that section changes composed output. Same
population and same P1 reader as `countersubject_figures.yaml` (it reuses `read_movements` /
`streams_of` / `metre_of`). Spans are in diatonic steps of the key-transposed sharp spelling (the
sweep's own line-span arithmetic), distances in semitones. Regenerable: `python
tools/mine_countersubject_span.py --db <main checkout>/corpus/canonical.db`; the tool's docstring
states every definition. The 2026-09-29 WTC-II-keys rebuild moves NOTHING here (it reads the key
only to transpose, as `countersubject_figures.yaml` does; measured on main's 2026-09-23 corpus and
the rebuild, the two re-mines differ in `meta.corpus` alone), so this table stays on its 2026-08-03
stamp for the reason the top of this file gives, and no new reason joins it.

**Two entry detectors, one set of measures.** Both locate entries 1-3 and measure the same windows:
window 2 = [entry 2, +L) with the answer and **cs1** = entry 1's voice; window 3 = [entry 3, +L) with
the entry, **cs1** = entry 2's voice and **cs2** = entry 1's voice; `subject` = entry 1 over
[entry 1, entry 2). The skip rules are P1's, applied to every countersubject line of the window;
window 3 is judged independently of window 2.

- **First-onset census** (the top-level tables, kept for comparability): A, B, C by first sounding
  onset, L = onset(B) − onset(A). Its window 2 reproduces `countersubject_figures.yaml`'s census (54
  used, 23 + 1 skipped). It is blind wherever a voice sounds within a beat of the subject: every
  sinfonia and 9 of 15 inventions skip, so its window-3 tables are the fugues' alone, and in BWV 850
  and 870 its window 3 sits on free counterpoint, not on the third entry.
- **Imitation-located entries** (`imitation_located`, the population `span_draw` pools): each actuator
  reduced to its highest note per onset; a HEAD = the next 4 inter-onset intervals and 4 move signs.
  The leader is the first actuator (by first onset) whose head at its first onset is stated in
  another actuator within 4 bars; entry 2 is the earliest such statement, entry 3 the earliest in a
  third actuator after it. A statement sits a whole number of beats from the leader's first onset
  and matches the head exactly, or with only the first interval differing (a shortened or
  lengthened first note, BWV 849). Inversions, sign changes (a tonal answer) and subjects longer
  than 4 bars are not located: `meta.no_leader` and `meta.lost` name the movements.

**Known corpus defect: a note stored on another voice's actuator.** An entry's first note, or a
note in unison with another voice, sits on the wrong actuator: BWV 788 (the alto's first note at bar
3 on the bass), 789 (the alto's unison notes on the soprano, so no leader is found), 792 (the alto's
first note on the bass, so the entries sit an eighth late) and 801 (the bass entry's first note at
bar 4 on the soprano). In 801 the bass's relaxed statement is located a bar early (L = 2 bars, not
3), and the soprano's cs1_w2 span of 14 includes that stray bass note. No window is filtered: the
defect is fixed at source, not here.

Sections:

- `meta` — `tool`, `git_rev` and `git_worktree_clean` at mining time, the `corpus` stamp,
  `population`, `per_population`, `definitions` (one line each), `skipped` per window by reason,
  `used` (all and imitative), `intruders` (an actuator outside the window's voices attacking inside
  it) and `chordal_onsets` (where the one-note-per-onset reduction had a choice to make).
- `span`, `span_per_bar` (span / L in bars), `span_by_length` and `span_per_bar_by_length` (split
  `le_1_bar` / `gt_1_bar`), `line_shape` (semitone span, notes, largest leap, leaps of a seventh or
  wider, net direction) — each `table -> all|imit -> inventions|sinfonias|fugues|pooled`, the tables
  being `subject`, `answer_w2`, `cs1_w2`, `entry_w3`, `cs1_w3`, `cs2_w3`. A distribution is `n`,
  `min`, `q05`…`q95` (type-7 interpolation), `max`, `mean`; a span also carries `over_N` (share with
  span > N; N = 8, 10, 13 and 16, the last two the retired sweep soft target and safety ceiling,
  frozen so the census stays comparable) and its `hist`. `imit` keeps the windows whose entering line
  imitates the first entry's head exactly (4 IOIs and move signs).
- `vertical` — per adjacent pair of voices ranked by median pitch (`w2_pair`, `w3_upper_pair`,
  `w3_lower_pair`): the per-window median, minimum and maximum upper-minus-lower distance sampled at
  every attack of either voice, the median `gap`, and pooled crossed and unison sample shares;
  `w3_outer` (all three lines' compass in steps and semitones); `w2_order`, `w3_order`,
  `w3_lowest` and the role pairs, as counts.
- `entry_order` (first-onset census only) — per population, `<voices>v bass entry <k>`: where the
  lowest actuator (by whole-movement median) enters.
- `movements` — every movement's census: entries, register ranks, L, and per window its skip
  reason or its shapes, pairs, order and flags, so a named piece can be checked by hand.
- `imitation_located` — the same `meta` (plus `max_search_bars`, `no_leader`, `contributing` windows
  per population, `relaxed` statements, `head_chordal_onsets`, `lost` per looser rule, `disagree`),
  the same span / shape / vertical tables, and `movements`, where each movement also lists both
  detectors' entries side by side (`first_onset`, `imitation`: actuator, 1-based bar, `at` = whole
  notes into the bar, and the head match) and whether they `agree`.
- `span_draw` — **the solver's data contract**: `population`, `roles` (`cs1_w2`, `cs1_w3`, `cs2_w3`
  pooled, one line per movement and role, over the imitation-located windows of all three
  populations, no window filtered) and `classes`, each `length_bars` (the windows with L in
  (previous class, length_bars] bars: 1, 2, 4), `n` (= the number of lines) and `lines`: one
  `[notes, span]` pair per countersubject line (its attacks in the window, its diatonic span), sorted
  ascending by (notes, span). The solver reads the lines of its length class whose note counts share
  the tercile of the drawn rhythm's. The loader refuses any other shape.
- `adjacent_distance_max` — over the same windows (both), the per-window maximum upper-minus-lower
  semitone distance of any adjacent pair: its largest value with the `bwv`, `window` and `pair` it
  came from, the `windows` measured, and `q50` / `q90` of that per-window maximum.

## close_shape.yaml

The piece-CLOSE grammar (how many bars the close runs, and its two-voice final interval).
Read by **`close/close_shape.py`** — whose live path is `data/grammars/close_shape.yaml`; the
`_corpus` copy here is the STAGED mine (its header says so). Regenerable:
`tools/mine_close_shape.py`. Moves the close of every piece, so promotion is deliberate.

**Still on the 2026-08-03 stamp: a #0523 HARD STOP, see the top of this file.** A re-mine
today reads 441 movements and 71 nameable two-voice closes against the staged 433 / 68 --
the #0461 roster change, not BWV 873 and not the solo-string exclusion.

- `population` — the movement count behind `length_cdf` (433).
- `corpus` — the corpus stamp.
- `length_cdf` — `[bars, cumulative_prob]` pairs; the distribution of close length.
- `dominant_upper` — `[interval_name, share]` over the narrower 68-movement two-voice
  population that yielded a nameable dominant-to-upper interval. Its shares are of THAT 68, not
  of `population` — do not read the two as one number.

## genre_length.yaml

Per-genre whole-PIECE bar counts, corpus-wide. Read by **`planner/genre_length.py`** — whose
live path is `data/grammars/genre_length.yaml`; the `_corpus` copy here is the staged mine.
Regenerable: `tools/mine_genre_length.py`. A genre absent here draws from the authored
`GENRE_BARS_RANGE` instead.

**Still on the 2026-08-03 stamp: a #0523 HARD STOP, see the top of this file.** A re-mine
today adds the split cello suites and the solo violin works to nine genres, and two of them
(gavotte, bourree) cross the 16-movement floor into `lengths` -- again the roster change.

- `corpus` — the corpus stamp.
- `counts` — movement count per genre (inline comments mark those below the 16-movement floor,
  which are omitted from `lengths`).
- `lengths` — `genre -> [bars, cumulative_prob]` CDF, only for genres at or above the floor.

## tonal_answer.yaml

What Bach's TONAL ANSWER does to the subject, note by note — the fresh corpus read behind
findings #0489 and #0510 (2026-09-21). **Evidence, not a live table**: nothing loads it, and the
rule it grounds is written in `counterpoint.answer` (`tonal_notes`, whose docstring states every
count below). It is committed because the 2026-09-16 answer measurement's scripts were destroyed
by a `worktree remove --force` and its two numbers could not be re-derived. Regenerable:
`python tools/mine_tonal_answer.py --db <main checkout>/corpus/canonical.db`; the tool's
docstring states every definition.

**Re-mined 2026-09-29 on the WTC-II-keys corpus** (operator, in chat: *"Fix source now, rebuild
after K10"*). Two of its 78 fugues were keyed WRONG until then: BWV 883's read A major for F♯ minor
and BWV 893's D major for B minor, so their `answers` rows and their share of every degree count
were labelled a third off. The catalogue divides every WTC pair into a prelude and a fugue with no
key of its own, so each movement took its source's key-signature byte, whose mode flag those files
leave at zero. Corrected AT SOURCE in `docs/Tier6_Reference/bach_catalogue.yaml` (duetto D/37 lane):
every movement record of BWV 883 and 893, and of the three other WTC pairs whose preferred reading
the byte misreads the same way (872 D♭ for C♯ major, 879 G major for E minor, 881 A♭ major for F
minor -- 879's and 881's fugues carry no MIDI key and read the work key, and 872's D♭ is its C♯
enharmonically, so this table's rows for those three were right), now carries its work's key
(`tests/corpus/canonical_plan_key_test.py`). The corpus was rebuilt and certified on it, and this
table re-mined, as PREDICTED: the two fugues' `degrees` rotate up two letters (both subjects now
open on degree 5, not 3), their MIDI, `levels` and `steps` are untouched, and the 381 notes of
`degree_by_reach` / `degree_by_context` only change bins -- `deg3_opening` (2 at the fourth) empties
into `deg5_opening`. Every run, interval and head-outline table is unchanged, and nothing else moved:
the same mine on main's 2026-09-23 corpus equals the 2026-09-21 file but for its stamp. The other
tables that read a WTC movement's key are listed in `data/mined/_readme.md`, *The 2026-09-29
re-mine*.

**Population.** `countersubject_figures.yaml`'s P1 reader and its 78 movements (it reuses
`read_movements` / `streams_of` / `metre_of`), but a different window: the SUBJECT is voice A's
line over [onset(A), onset(B)) and the ANSWER voice B's over [onset(B), onset(B) + L). The two
are paired by offset from their own entries, and the pairing STOPS at the first offset that
disagrees — a varied tail is excluded, never measured. 53 movements pair; 23 are skipped because
B enters less than a beat after A and 2 pair fewer than 4 notes.

A paired note's TRANSPOSITION is `(answer position − subject position) mod 7`: 4 a fifth, 3 a
fourth, 0 the octave. The modulus is deliberate — an answer entering a fifth BELOW states each
degree at the fourth above it, and the tonal question is about degrees, never octaves. By it the
53 answers are 24 `tonal`, 17 `real`, 5 `octave` and 7 `varied`.

- `degree_by_reach` — `deg<N>_<opening|repeat|step_up|step_down|leap_up|leap_down>` → how many
  notes of that degree, reached that way, the answer states at the fourth against the fifth. The
  cut `tonal_notes` has to make. An opening degree 5 mutates 12 of 12; a degree 5 reached by a
  leap 10 of 30; one reached by a step 3 of 41; a tonic opening 0 of 11 (2026-09-29; the
  2026-09-21 mine, with BWV 883 and 893 a third off, read 10 of 10, 10 of 27 and 3 of 37).
- `degree_by_context` — the same notes cut by their fuller context (`passing`, `from_leap`,
  `rise_arrival` = stepped up into and left by a leap, `fall_arrival`, `final`). #0510's third
  case is `deg5_rise_arrival`: 2 of 14 (2 of 13 before the 2026-09-29 re-key).
- `fourth_runs_per_answer`, `fourth_run_lengths` — the fourth is a contiguous RUN: 22 of the 24
  tonal answers hold exactly one, and 21 of the 26 runs are a single note.
- `fourth_run_starts_at` / `fourth_run_ends_at` / `subject_move_at_switch` — the subject's own
  move at each boundary. **No run begins on a rising step: 0 of 26.** They begin at the subject's
  first note (12), at a leap (10), at a falling step (3) or at a repeat (1).
- `first_interval`, `every_interval` — what the answer does to each subject interval: `kept`,
  `opened` (a step widened to a leap), `closed` (a leap narrowed) or `FLATTENED` (a step
  collapsed to a repeat). **FLATTENED is 1 of 357** — the spine both findings turn on. The
  first interval is opened 7 times, closed 6 and kept 11 of 24, which is what REFUTED #0489.
- `meta.flattened` — the one flattening answer NAMED (BWV 876), because a rule is only as good
  as its exceptions are known.
- `head_outline_*`, `head_fresh_tritone` — the semitone interval across the first three notes,
  subject against answer. The answer outlines a tritone its subject does not in 1 of 24: #0489's
  second sentence, and as rare as its first.
- `answers` — every used movement's row: its degrees, its levels relative to its own first note,
  the per-note transposition, and both lines' MIDI, so any count above can be re-derived by hand.
