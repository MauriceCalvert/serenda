# mined/_corpus

**Cross-slice mined tables.** The sibling `data/mined/<slice>/` folders each hold one
genre-coherent slice's grammar (documented by `data/mined/_readme.md`, which governs those and
is not repeated here). This `_corpus/` folder is different: it holds mined tables that are
**corpus-wide, not tied to one slice** — each is measured over a population that spans the
canonical corpus (or a texture-defined subset of it), and each is regenerable by its own
`tools/mine_*.py` script. Every file carries a `corpus:`/`meta.corpus` stamp (schema, db
label, `derivations`) so a stale artefact read against a later corpus is caught.

Nine are read live straight from here (a deliberate choice — the engine reads what was actually
mined, not a promoted copy nobody compared against): `chord_quality`, `peer_rhythm`,
`canon_rhythm`, `canon_register`, `countersubject_figures`, `countersubject_span` and, since
2026-09-29, `subject_heads` (its class prior orders every subject-library sweep frame, and the library
composer draws its heads from it) and `subject_spin` (its spin census, `endings` and `close` sections, loaded
by `counterpoint.spin_table` and `counterpoint.subject_endings`, which the library subject composer reads
since 2026-09-30: subject_quality_first.md P5/P6 and addendum). A ninth, `leapbass_bar_rhythm` (M1w,
design_c3.md S6), is loaded by `planner.leapbass_table` and drawn from by `planner.leapbass_rhythm` for the
praeludium's drawn bass -- built but not enabled 2026-10-01, LIVE since design C (2026-10-02) on every 2/4,
3/4 and 4/4 praeludium (below). Two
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

`subject_heads.yaml` and `subject_spin.yaml` were first mined on 2026-09-29, on the current corpus
(the 2026-09-23 derivations), so neither carries a #0523 debt.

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

## peer_restate.yaml

The PEER's bar-to-bar RESTATEMENT (his Q2 ruling, 2026-10-02: a rhythmic unit per span; peer_rhythm_grammar.md §7):
per two-actuator clavier movement, the share of its consecutive two-voice bars in which the peer attacks the same
16th slots as the bar before (248 movements, median .256, deciles .06-.63). Read **live from here** by
**`planner/peer_rhythm_source.py`** (`PEER_RESTATE_PATH`), parsed via `planner/peer_restate_table.py`; a piece draws
its rate from the population. Mined by `analysis.device.extract_peer_restate` with the population query and reader of
`peer_rhythm.yaml`, written by the same tool, `tools/mine_peer_rhythm.py`. A piece draws ONE movement's rate
and uses it as the chance a later bar of a span restates the span's first bar (a different quantity from the
mined previous-bar repeat; peer_rhythm_grammar.md §7).

**Stamped against the 2026-09-29 corpus, `peer_rhythm.yaml` against 2026-09-21.** The 2026-10-02 run of the tool
would also have re-mined `peer_rhythm.yaml`, and the rebuilt corpus moves it (251 -> 250 rows: BWV 1006's Bourree
leaves as a solo-string source; the 2/2 profiles shift by a few thousandths); that file was restored, because
re-mining it re-rolls every peer rhythm and is its own ear-gated change, owed to the operator. Until then the
two files stamp two corpora (250 vs 251 movements), and the next run of the tool re-mines both.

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

## subject_heads.yaml

J.S. Bach's opening HEADS read **voice-faithfully**: one part's own single line, the subject part
chosen by imitation, so no note leaks in from another part (operator rulings R2 and Q1, 2026-09-29;
`docs/Tier3_Design/subject_quality_first.md` P2). It replaces nothing: the canons' head vocabulary
stays `data/counterpoint/subject_geometry.yaml`'s `head_source`, byte-identical. Read **live** by
**`counterpoint/subject_heads_library.py`**, whose `library_prior` orders every subject-library sweep
frame (`subject_dcp_result_rank`) and sets the library composer's class quota, and whose drawable heads
the library composer draws (`gesture_head.draw_library_head`, since 2026-09-30; every committed frame
predates it). Mined by
`analysis.device.extract_subject_openings` and its siblings (`extract_subject_restatement`,
`extract_subject_extent`, `extract_subject_openings_io`, `subject_heads_table`, `note_value_class`).

**Population.** Every PREFERRED movement over the canonical chain (joins, never tick windows), junk
excluded, bar-bearing notes only, onset order. Kept: catalogue BWV only; the key is `tMovement.key`
where it parses to one key, else the catalogue `tWork.work_key` (reading the DB directly recovers the
101 work-keyed movements the `corpus/samples` read withholds, 33 of the 48 WTC fugues among them).
Everything else is SKIPPED AND COUNTED by the gate's own words, never defaulted. 2026-09-29 (as
committed, after the metre-map fix below): 1,351 movements read, 948 heads — 529 `imitated`, 369
`melody`, 50 `one_part` (the first mine read 531 / 367: reading the subject part in the metre IN FORCE
at the origin moved BWV 248's '4.Aria' and BWV 661 to `melody`, their answers at 6 and 7 whole notes
lying outside twelve bars of 3/8 and 2/4, and BWV 1060's Adagio from part 4 to part 3); skipped 33 non-BWV (Anh
20, Wq 7, F 4, H 2), 88 with no bar-bearing note, 20 keyless, 137 plodding, 17 whose subject is
under 3 notes, 108 whose single line is under 3 notes. The inventions give 15/15 and the sinfonias
15/15 heads, all `imitated`; the WTC fugues give **41 of 48** (37 `imitated`, 4 `melody`: BWV 870,
880, 881 and 890, whose answers the five-note test misses). The seven stile-antico fugues (BWV 849,
857, 867, 876, 878, 891, 892) are refused by the plodding gate the design keeps.

**The subject part (`selection`).** A PART is one actuator, one `(track, channel)` stream. Its
SINGLE-LINE PREFIX stops at its first chord, or at its first attack made while an earlier note of the
part still sounds (`durationDoubt = 1` with the gate past the gap). Candidates are the parts entering
within the first bar, ordered by entry beat (3/den in a compound metre, else 1/den), then highest
first note, then ordinal. The first whose five-note opening another part RESTATES within twelve bars
— identical attack gaps and diatonic intervals, the FIRST interval allowed one step off (a tonal
answer), sought in the top and the bottom notes of every other part — is `imitated`, and
`answer_onset` is the EARLIEST such restatement. No restatement: `melody`, the highest first note
among the parts entering within one beat of the first attack (ties to the lower ordinal). A one-part
movement is `one_part`. The plodding gate (`subject_extract.reject`) judges the part's opening bars.

**Spelling and time.** Pitch levels in diatonic steps from the first note, transposed to C major /
A minor and spelled with sharps; durations are the notes' own `Duration` values, speed-normalised by
`subject_extract.scale_factor` and snapped to the note-value classes (`note_value_class`); a value
no class lies near is `irregular`, kept here and dropped at every draw. Text scalars are written as
ASCII JSON strings: some corpus movement titles carry Mac-Roman mojibake control characters (BWV
150's aria title holds `0x9F`), which `yaml.safe_load` refuses raw.

**Where a head starts (`start`, 2026-09-29, the subject-quality metre addendum).** The class of the
bar position the head's first note sounds at, one of `common.constants.HEAD_STARTS`: `downbeat` (on
the bar line), `beat` (on a later beat: 3/den in a compound metre, else 1/den), `half_beat` (on the
beat's first division: its half in a simple metre, its third in a compound one), `finer` (anywhere
else). It is read in the metre the corpus has IN FORCE at that note — the movement's own metre map
(`analysis.io.canonical_grid.movement_grid`, the authority that stamped `tNote.bar`), never the header
alone, because a `tMovementMetre` row at the origin overrides the header (BWV 78's opening chorus is
headed 4/4 and barred in 3/4) — so it is metric and needs no speed normalisation
(`analysis.device.extract_subject_extent.head_start`). 2026-09-29, the first mine: of the 948 openings
427 started on the downbeat, 104 on a later beat, 236 on a half beat, 181 finer. As committed, the 579
population openings are 253 / 55 / 177 / 94, so 308 (53.2%) start on a beat. BWV 776 starts `half_beat`
(1/8), BWV 784 `finer` (1/16), BWV 872's fugue `half_beat` (1/8). Not fixed here: 11 preferred BWV
movements -- BWV 1066's Courante, Gavotte, Forlane and Bourree, 1067's Rondeau, 1069's Gavotte and
Rejouissance, 1070's Capriccio, two of BWV 212, 1028's Andante; 8 of them in this table -- write their
pickup bar as a partial-bar signature at the origin (numerator above 1, e.g. 2/4 before 4/4), which the
corpus's anacrusis convention (a numerator-1 signature) does not mark, so their candidate window,
imitation window and head start are read in the pickup bar.

- `meta` — `corpus` stamp, `population`, `subject_part`, `head` and `head_start` (each rule in
  words), `movements_read`, `heads`, `by_selection`, `skipped` `{reason: n}`.
- `heads` — `{n: [row]}` for n = 3..6: the FULL **joint** distribution, no top-N cut, one row per
  `(shape, rhythm, selection, chromatic_unison, start)`, ordered by count descending, then shape,
  rhythm, selection, chromatic_unison, start. A row is `{shape, rhythm, selection, class, repeats,
  chromatic_unison, start, count}`: `rhythm` a list of note-value names; `class` =
  `counterpoint.gesture_source.classify(shape)`; `repeats` = the shape's pitch-level zeros (what the
  diatonic composer sounds as a re-strike); `chromatic_unison` = one of those zeros is a same-letter
  chromatic pair (G then G-sharp) — a row key, not a property of the shape; `start` = where Bach
  started it (above) — a row key too, so a shape stays paired with its bar position. The loader
  checks `class`, `repeats` and `start` on every row and throws naming the regenerate command.
- `movements` — provenance, one row per head in catalogue order: `{bwv, title, selection,
  part_ordinal, parts, shape, rhythm, chromatic_unison, start, start_offset, start_metre,
  answer_onset}` (`start_offset` in whole notes from the bar line of the bar the first note sounds
  in, as written; `start_metre` the `num/den` in force there; `answer_onset` in whole notes from the
  bar-1 downbeat, `null` unless `imitated`).

**What the library reads (`subject_heads_library`).** The POPULATION (Q1) is the `imitated` and
`one_part` rows (`common.constants.LIBRARY_HEAD_SELECTIONS`: 579 openings, 2,316 heads over n =
3..6, as committed; 581 / 2,324 in the first mine); the `melody` rows are labelled provenance, never
read. R3: `library_prior` is Bach's class shares over EVERY population head, counted BEFORE the repeat
cap — scale .1887, neighbour .1675, hammer .1727, arpeggio .2509, resolved_leap .1503, octave_frame
.0699 (the first mine's .1880 / .1661 / .1721 / .2534 / .1497 / .0706) — and `library_schedule(12,
'mixed')` is arpeggio 3, hammer 2, neighbour 2, resolved_leap 2, scale 2, octave_frame 1. The
DRAWABLE heads (R2) are the population rows with at most `LIBRARY_LINE_RESTRIKE_MAX` (1) repeat and no
chromatic pair; shapes are served from those rows, and RHYTHMS only from those Bach STARTED ON A BEAT
(`lends_rhythm`: `start` in `LIBRARY_RHYTHM_STARTS`, downbeat or beat; 2026-09-29). The library seats
every head on its frame's downbeat, and a rhythm Bach played from a pickup, seated there, displaces
the metre; the shapes and `library_prior` stay R2's full vocabulary, since no ruling cuts shapes by
where they started. Measured on the committed table: distinct
shapes at n = 3/4/5/6 are 100/271/470/639 over all rows, 79/194/302/398 in the population, 78/172/
251/320 drawable; distinct rhythms 193/295/377/435 over all rows, 102/138/179/199 on the drawable
heads, 71/87/113/124 lending (on-beat starts only; measured on the first mine, library heads seated
at 0 with an 8th-or-longer note on an odd 16th fall from 20.8% to 6.5% under the 2-bar distinctive
policy and from 4.7% to 2.2% under the 1-bar corpus policy, 6,000 draws each); the drawable rows keep
1,994 of the population's 2,316 heads (86.1%); chromatic pairs are 1.0/2.1/2.6/3.3% of population
heads. Hammer keeps its .1727 share and draws only its 57 distinct one-repeat shapes.

Spot rows (facts about Bach, E008): BWV 776 `imitated`, part 1 of 2, (0,-1,0,1,2,3) scale; BWV 872's
fugue `imitated`, part 3 of 3, (0,2,0,4,3,2) resolved_leap, `answer_onset` 25/8; BWV 784 `imitated`,
part 1 of 2, (0,3,5,4,0,4) arpeggio; BWV 827's Scherzo `melody`, E C A G♯ A B (0,-2,-4,-5,-4,-3)
arpeggio, never drawn.

Regenerable, from a WORKTREE against the main checkout's corpus (opened read-only; about 32-38 s; the
same run writes `subject_spin.yaml` below and reads both back through their loaders):
`.venv\Scripts\python.exe tools\mine_subject_openings.py --db D:\projects\serenda\corpus\canonical.db`.
Two runs are byte-identical.

## subject_spin.yaml

Bach's SPIN CENSUS: what his subjects do AFTER their heads, as the distributions the library
composer's operation chain draws from (operator ruling R4, 2026-09-29; `subject_quality_first.md` P4-P6).
Loaded and checked by **`counterpoint/spin_table.py`** and read, since 2026-09-30, by the library
composer's operations and chain (`counterpoint.spin_line`, `spin_figure`, `spin_restate`, `spin_chain*`). Mined by
`analysis.device.spin_parse` (with `spin_parse_cells`, `spin_parse_figures`), `spin_census` and
`spin_census_params`; the printed report is `spin_census_report`. Written by the same run as
`subject_heads.yaml`. Its `endings` and `close` sections (Bach's subject endings and closes, below) are
mined by `analysis.device.subject_endings_census` and `subject_close_census` and loaded by
**`counterpoint/subject_endings.py`**, read by the library composer's close (`counterpoint.library_close`).

**Population.** The `imitated` openings of `subject_heads.yaml`: each subject part's single line
from its first attack to `answer_onset` (the true subject extent), 16 notes at most, its values
speed-normalised like the heads' (notated `Duration` values, not inter-onset intervals). ONE census
per head length h = 3..6, and a subject enters h's census only with at least h + 3 notes: 474 / 444
/ 439 / 416 subjects at h = 3 / 4 / 5 / 6 as committed (476 / 446 / 441 / 418 in the first mine, before
the metre-map fix moved two openings to `melody`). Nothing is pooled across h, so nothing is counted twice.

**The parser.** The notes after an h-note head are segmented into spin operations
(`common.constants.SPIN_OPERATIONS`) at MINIMUM COST (integer costs; ties to the first option: OTHER,
then the cell operations, then the figure operations, shortest first); a note no operation holds is OTHER, a
measurement and never an operation. Cell operations read `theory.cell_sequence`'s one "stated in sequence" rule
(run continuation excluded): `seq` / `inv` the head cell or its mirror restated, `retro` backwards
(or backwards mirrored), `seq_mod` one interval moved a step or every interval DOUBLED (x2 only),
`frag` a shorter sub-cell of the head's (so it is empty at h = 3), `seq_new` a fresh zero-free cell of
2-4 intervals stated twice or more. Figure operations: `osc` (a PEDAL whose moving notes all lie a third or
more from it, or the two-pitch ALTERNATION, counted and never drawn — D006), `leap_fill`, `neigh`
(neighbour, turn4, turn5), `arp` (one triad, else one seventh chord) and `run`. Hand-labelled
fixtures (the 15 inventions plus BWV 846, 847, 849, 851, 857 and 861, at h = 3) pin the parse in
`tests/analysis/spin_parse_test.py`.

- `meta` — `corpus` stamp, `population`, `parser` (each in words), `subjects_by_h`,
  `endings_population` and `close_population` (the `endings` and `close` sections' populations, in
  words).
- `spin` — `{h: table}`, every leaf a COUNT:
  - `subjects`, `no_operation` (subjects whose continuation holds no operation);
  - `roles[operation]` `{only, first, mid, last}` — the operation's place in each subject's chain (adjacent
    segments of one operation merged, OTHER dropped);
  - `k[band]` `{distinct operations: subjects}` — bands are the continuation's DURATION in whole notes,
    cut at 1/2, 1 and 3/2 (`0-1/2`, `1/2-1`, `1-3/2`, `3/2+`: the half-bar grid of the 4/4 frames
    the library sweeps, an operator-ruled frame), compared time against time (L028);
  - `entry[operation]` `{signed diatonic interval: count}` from the note before the operation into its first
    note; the unison stays a measured count and is never offered;
  - one parameter mapping per operation, one marginal per parameter: `run` {length, direction}; `neigh`
    {form, direction}; `arp` {length, shape turning/up/down, root (scale degree 1-7 in the subject's
    key), quality triad/seventh}; `leap_fill` {leap (diatonic steps, 3 = a fourth), direction, fill,
    at seam/inside}; `osc` {form pedal/alternation, length, direction (pedals only)}; `seq` {step,
    restatements}; `seq_new` {kind run/neighbour/turn/other, length (intervals), step, statements};
    `seq_mod` {how one/scaled}; `retro` {form retrograde/retro_inversion};
  - `rhythm_kept[restatement operation]` `{kept, fresh}` — whether every restated block keeps its
    source's values in order (`SPIN_RESTATEMENT_OPERATIONS`);
  - `hold[band]` `{held, total}` — subjects with a HELD note after the head (not the last note, at
    least twice the subject's median value); `hold_role` `{start, inside, end}` — where in its operation
    each held note falls (a held OTHER note left out); `hold_operation` `{first, later}`.

**No phrase, no transitions.** The table stores NO interval list, level list or operation sequence, and
no bigram or transition section: a fresh cell is its kind, length and step, never the cell Bach
wrote (sg_engaging_subjects_solution.md §10), and the chain is to be drawn by position role, never by
the previous operation. The loader REFUSES a section named for a bigram or a transition, a list-valued
leaf, a negative count, a `SPIN_OPERATIONS` operation missing from any h's roles or entry, and an operation whose
roles and entries disagree (role mass and no entry, or entries and no role mass; addendum A9, which
replaced the refusal of an entry table offering only the unison). `SpinTable.entries` never offers
the unison; `SpinTable.offered` leaves out the alternation and `seq_new` kind `other`;
`SpinTable.drawable` is false for an operation with no role mass or no non-unison entry at that h, so a
rare operation Bach entered only by the unison loads and is never drawn there. Sequence restatement
counts are MEASURED as Bach writes them; the composer's draw is bounded by `SEQUENCE_STATEMENTS_MAX`,
never by these.

**Headline numbers, as committed** (operation shares over every operation occurrence;
`analysis.device.spin_census_report.headlines`). h = 3: run .190, arp .190, neigh .184, seq .116,
seq_mod .077, leap_fill .064, osc .060, seq_new .045, inv .043, retro .031, frag 0; the head restated
first or only .124; unison entries .132; a hold in .447 of subjects; arpeggios turning .889; leap-fill
a fourth .400, rising .629; sequence steps up .401 / down .299 / same .299; OTHER .158 of notes; 2.30
operations per subject. h = 4: arp .210, neigh .202, run .168, frag .081, seq .073; sequence steps same
.447, up .318. h = 5 and 6: frag .192 / .260 leads or nears the top, and seq falls to .013 / .020. The
first mine (531 imitated) read h = 3 arp .193, run .187, seq_mod .078, leap_fill .065, osc .059, seq_new
.046, inv .042, unison .131, turning .886, leap-fill fourth .394, rising .62, steps .405 / .297 / .297:
the metre-map fix moved each operation share by at most 0.3 points. Against the 330-subject design prototype
every h = 3 share lands within 3.4 points. Two secondary numbers miss the prototype's bands, each
explained by measurement: the hold (.447 against .53-.56: about 5 points because notated values are
read, not inter-onset intervals, and about 3 from the cut at `answer_onset`) and sequence same-step
(.299 against .15-.25; the prototype's own parser gives .278 on this population, a population effect,
not a parser change). Leap-fill fourths, .394 against the prototype's .40 in the first mine, read .400
as committed.

**The `endings` section — Bach's SUBJECT ENDINGS (operator ruling 2026-09-29, E1;
`subject_quality_first.md` P4 *Extended* and addendum E1).** Where each imitated subject ENDS, by
where it opened.

- `subjects` — the subjects counted; `skipped` `{reason: n}` — a subject whose part's single line
  stops before the answer (a chord, or an attack under a held note) has no known end, and is skipped
  and counted, never defaulted.
- `by_opening[d0][d]` — the subjects opening on scale degree `d0` whose LAST note is degree `d`:
  all 49 cells, every `d0` and `d` in 1..7, zeros included, so the loader can refuse a missing cell.
  The last note is the part's single-line note last before `answer_onset`, read UNCAPPED
  (`extract_subject_extent.subject_ending`: the spin census's 16-note cap does not cut it, so a long
  subject still ends on its own last note). Degrees are 1-based in the subject's own key, read by
  LETTER from the C major / A minor spelling, so a raised leading note is 7 as a natural one is.

The loader (`read_endings`) refuses a table without the section, a missing cell, a negative or
non-integer count, or a `subjects` that does not sum the cells, naming the regenerate command.
`ending_weights(arrival_degrees, opening_degree)` is the opening degree's row restricted to the
given degrees and renormalised; a set Bach never ends on is refused, never defaulted to uniform.
Under ruling E1 the library passes ALL seven degrees, so a library subject may end OFF the final
chord (library path only; the canons keep the 2026-09-15 uniform chord-tone arrival).

As committed: 508 subjects, 21 skipped (the 529 imitated openings; the first mine read 509 / 22 of
531; re-mined 2026-09-30 on the WTC-II-keys corpus, the five re-keyed fugues moving four cells). Opening on
degree 1 (256 subjects) the last note is degree 1 23.8%, 2 11.7%, 3 15.6%, 4 14.8%, 5 19.5%, 6 9.4%,
7 5.1% — 41.0% end off the tonic triad; opening on degree 5 (136): 19.9 / 19.9 / 17.6 / 11.0 / 12.5 / 8.1
/ 11.0%. Thirteen of the 508 (2.6%) have no lead: the "answer" enters right after
the subject's first note (BWV 13, 202 twice, 245's '24.Aria', 352, 532's Prelude, 596, 972's Larghetto,
988's variations 6 and 18, 1033's Adagio, 1046's Adagio, 1053's '3.Allegro'), mostly echoes or doublings
the five-note imitation test takes for an answer; they sit in this grid with their first note as their
ending. A precision question for the imitation test, recorded, not fixed.

**The `close` section — Bach's SUBJECT CLOSES (`subject_quality_first.md` addendum A5).** How each
subject of the endings population reaches its last note (`analysis.device.subject_close_census`, the
two notes read by `extract_subject_close.subject_close`): the FINAL is the last note before
`answer_onset`, read uncapped, and the LEAD the line's note before it.

- `subjects` — the closes counted; `skipped` `{reason: n}` — a subject whose only note before the
  answer is its first has no lead, skipped and counted, never defaulted.
- `approach[steps][semitones]` — the signed diatonic interval from the lead INTO the final, read on the
  sharp-spelled C major / A minor positions, with the semitones Bach wrote (so a clean leap and an
  altered one of the same step count stay apart). The unison (steps 0: a re-strike, or a same-letter
  chromatic pair the diatonic composer would sound as one) is MEASURED and never offered (R1).
- `values[lead][final]` — the two notes' note-value classes, speed-normalised like the heads' and
  snapped by `note_value_class`; `irregular` kept so the counts stay whole, dropped at the draw.

The loader (`subject_endings.read_close` -> `CloseTable`) refuses a table without the section, a
malformed key, a negative or non-integer count, an `approach` or `values` total that does not equal
`subjects`, an approach whose semitones run against its steps, and a close offering nothing but the
unison, naming the regenerate command. `close_approaches()` serves every approach but the unison;
`close_value_pairs(admissible)` the (lead, final) pairs, as whole-note Fractions, whose both values the
caller admits -- empty when Bach closed with none of them, and the caller refuses its draft (D008).
The library's close (`counterpoint.library_close`) draws the two values before its chain and the
approach by these counts over the seats that qualify.

As committed: 495 closes, 13 skipped (the lead-less subjects above). Bach reaches his last note by
step 63.0% (312), by a skip between two tonic-triad tones 12.1%, by another leap 18.0%, by a repeat
6.9% (34: 32 re-strikes and 2 same-letter chromatic pairs). The commonest approaches (steps,
semitones): (-1, -2) 108, (1, 2) 79, (-1, -1) 63, (1, 1) 61, (-2, -3) 20, (-4, -7) 20, (3, 5) 18; 64
(lead, final) value pairs, led by 1/16 > 1/16 (124), 1/8 > 1/8 (110), 1/16 > 1/8 (41), 1/8 > 1/4 (39):
Bach's final is usually as short as its lead, because his subject runs on into its countersubject. Read
on sharp spellings, a flat-side note reads a letter low: (-2, -2), (2, 2) and the two (0, 1) "unisons"
(at most 4 of 495) may be seconds.

## leapbass_bar_rhythm.yaml

Bach's BASS BARS under a running figure — the units the fixed-division praeludium's drawn bass draws from
(design_c3.md S6, stage M1w). Loaded by **`planner/leapbass_table.py`** (`LEAPBASS_RHYTHM_PATH`) and drawn from by
**`planner/leapbass_rhythm.py`** (a hull of `HULL_BLEND_K` models per piece, then one unit per bar, as
`FigurationSpec.leapbass_grammar`). Built but not enabled 2026-10-01: Bob refused both blind preview reads (D_7, G_4:
a bar-by-bar patchwork of three models' rhythms; contours re-fitted into see-saws), so every praeludium kept BWV
850's every-beat bass pending the bass's redesign. **LIVE since design C (2026-10-02,
`output/nvoice_parts/bass/design_c.md`):** read by the live draw, which `device_schedule_stamps` stamps on every 2/4,
3/4 and 4/4 praeludium (6/8, 9 models, is under the floor and keeps 850's). `planner/leapbass_population.py` keeps
each model's SLOWER units only (a unit striking under half the bar's 16ths: 2/4 54, 3/4 21, 4/4 51 models) and
measures each model's restatement rate over them in stored order (the artefact carries no bar index, so a pair may
straddle a skipped bar: stated, not cured); the draw takes ONE hull model per run of leaping-bass bars. Read from `canonical.db` (read-only) by
`tools/mine_leapbass_bar_rhythm.py`, the transcription of `output/nvoice_parts/m1w/scratch_c3/bass_bars_c3.py` with
each movement counted once; it reproduces that reading's deduplicated output (`bass_bars_c3_dedup.json`) exactly. Regenerable: `python tools/mine_leapbass_bar_rhythm.py --db <canonical.db>`.

**The population** is every Bach keyboard prelude-type movement whose bass runs slower than a running figure:
`FD` (the fixed-division members of the motion_preludes slice), `PRAE` (BWV 921-943), `TOCC` (BWV 910-916, every
movement), `WTC` (the other WTC preludes), `PF` (BWV 894-902) and `SUITE` (the English-suite and partita openings);
BWV 850 is not in it. **A movement counts ONCE** (ruling 2026-10-01): a model is keyed by its movement (BWV number +
ordinal); a movement several groups name (899 in FD and PF, 927 and 937 in FD and PRAE) is kept once, under the first
of those groups in sorted group-name order (`FD:899.1`, `FD:927.1`, `FD:937.1`), and the mine REFUSES if its listings'
units differ (then the reading is not one movement). The scratch reading the design measured counted those three
twice. A movement is read only with a metre of numerator >= 2 and no metre change.

**The bar rule**: the movement's lowest actuator (by mean pitch) is the bass, the busiest other actuator in the bar
the figure; a bar counts when the figure's modal gap is a 16th or an 8th and the bass strikes fewer onsets. Onsets
come from every note; a doubtful length (`vNoteStrict.Duration` NULL) keeps its onset and is never called detached.
**A bar with a bass onset off the 16th grid is refused and counted** (178 on the 2026-09-29 corpus build). A bar whose
length is a whole multiple of a unit metre with the same beat yields units of that metre (12/8 halves serve 6/8, 4/4
halves serve 2/4).

- `meta` — the `corpus` stamp, `groups` (group -> catalogue numbers) and the `census` (`bars_kept`,
  `bars_refused_off_grid`, `onsets_doubtful_length`, `movements_refused_metre`, `movements_one_actuator`,
  `movements_listed_twice`), each movement counted once.
- `floor_exceptions` — metre -> an operator ruling admitting it under `HULL_MIN_POPULATION`, stamped by
  `--floor-exception <metre>=<ruling>`. Empty: **6/8 holds 9 models and would not be drawn from until he rules**
  (S6.2 Q1). 2/4 (56 models), 3/4 (21) and 4/4 (54) clear the floor.
- `models` — `<GROUP>:<BWV>.<ordinal>` -> `{group, metre, units}`; `units` maps a unit metre to its units, each a
  list of onsets `[16th slot from the unit's start, detached, move]`, the move in semitones from the previous bass
  onset's lowest pitch (null at the movement's first note). A unit may be empty (a half bar the bass did not strike).

## close_shape.yaml

The piece-CLOSE grammar (how many bars the close runs, and its two-voice final interval).
Read by **`close/close_shape.py`** — whose live path is `data/grammars/close_shape.yaml`; the
`_corpus` copy here is the STAGED mine (its header says so). Regenerable:
`tools/mine_close_shape.py`. No compose path calls `load_close_shape` today (measured 2026-10-09: only
`tests/close_engine_test.py` loads it, and nothing calls `close_length.plan_close_length`), so a promotion
moves no piece until a caller is wired; promotion stays deliberate all the same.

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
