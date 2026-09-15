# mined/_corpus

**Cross-slice mined tables.** The sibling `data/mined/<slice>/` folders each hold one
genre-coherent slice's grammar (documented by `data/mined/_readme.md`, which governs those and
is not repeated here). This `_corpus/` folder is different: it holds mined tables that are
**corpus-wide, not tied to one slice** — each is measured over a population that spans the
canonical corpus (or a texture-defined subset of it), and each is regenerable by its own
`tools/mine_*.py` script. Every file carries a `corpus:`/`meta.corpus` stamp (schema, db
label, `derivations`) so a stale artefact read against a later corpus is caught.

Five of the seven are read live straight from here (a deliberate choice — the engine reads what
was actually mined, not a promoted copy nobody compared against): `chord_quality`,
`peer_rhythm`, `canon_rhythm`, `canon_register` and `countersubject_figures`. The other two
(`close_shape`, `genre_length`) have their live loader pointed at `data/grammars/`, and the
`_corpus` copy is the **staged** mine output awaiting a separate, considered promotion.

## chord_quality.yaml

`P(quality | degree, mode)` for the harmonic-colour draw. Read **live from here** by
**`planner/quality_source.py`** (`QUALITY_TABLE_PATH = .../data/mined/_corpus/chord_quality.
yaml`), parsed via `planner/quality_table.py`. Population is the `preludes` SLICE (chord quality
is texture-dependent: a four-note chord cannot sound in two voices, so it is mined over
<=4-actuator movements). Regenerable: `tools/mine_chord_quality.py --slice preludes`.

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

- `meta` — `corpus` stamp, `movements`, `two_voice_bars`, and the `excluded` /
  `profile_excluded` census.
- `density_population` — one row per movement: `{catalog_number, ordinal, title, metre, bars,
  density, equal_rate, curve}`. `density` is the movement's median peer:figure onset ratio (a
  piece draws its density from this population); `curve` is that ratio's median in each of 8
  equal position bins — the density SHAPE used to give a spun piece an arc.
- `metre_profiles` — per metre, `{slots, bars, rates}`: the pooled peer attack rate at each
  16th (or metre-appropriate) slot. Density is metre-blind, so a metre-changing movement
  contributes a density but no profile; a metre below the profiling floor is dropped and
  counted.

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
§4.7). Nothing on master reads it yet: its consumer, the line countersubject composer
(`counterpoint.cs_build_table`), is held unlanded at that section's hard stops. Mined by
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
only sizes. BWV 873's catalogue key (C♯ major for a C♯ minor fugue) is used as it stands — a known
catalogue defect. The beat is 3/den in a compound metre (numerator divisible by 3 and above 3, 6/4
included), else 1/den; every beat table reads only the beats lying wholly inside a window.

- `meta` — `corpus` stamp, `population` (the rule in words), `movements` (queried), `used`,
  `skipped` `{reason: n}`, `windows`, `beats` (whole beats counted), `beats_4_4` (those in 4/4
  windows), and `excluded` `{reason: n}` for every exclusion below.
- `beat_attacks` — `{answer_bucket: [n_cs0, n_cs1, n_cs2, n_cs3, n_cs4]}`: per whole beat, the
  answer's attacks starting in it (the key) against the CS's (the list position), buckets 0–4, 4
  meaning 4 or more. The rhythmic conversation: a row is what the CS does while the subject attacks
  that often.
- `beat_patterns` — `{k: {'SSSS': n}}`, k = 1–4: 4/4 windows only, per crotchet beat, the CS attacks
  as four characters over the beat's 16th slots (`'1'` struck, `'0'` not; `'1010'`), keyed by the
  beat's attack count. A beat with any attack off the 16th grid (a triplet, a 32nd) is excluded and
  counted; a beat with no attack is not recorded. Slot strings are quoted so they load as strings.
- `figures_by_attacks` — `{bucket: {figure: n}}`, bucket = the CS attacks starting in the beat (0–4,
  4 meaning 4 or more), each figure under the bucket its beats actually had: `rest` (nothing
  sounding) and `hold` (a note sustains) under 0; `single` under 1; `two-step` (1–2 st), `two-leap`,
  `two-octave` and `repeat` (every move 0) under 2; `repeat`, `run` (all steps, one way), `turn` (all
  steps, turning), `arpeggio` (every move 3–5 st) and `mixed` under 3 and 4. Summed over the buckets
  it is the flat per-beat figure mix over `meta.beats`.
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

## close_shape.yaml

The piece-CLOSE grammar (how many bars the close runs, and its two-voice final interval).
Read by **`close/close_shape.py`** — whose live path is `data/grammars/close_shape.yaml`; the
`_corpus` copy here is the STAGED mine (its header says so). Regenerable:
`tools/mine_close_shape.py`. Moves the close of every piece, so promotion is deliberate.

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

- `corpus` — the corpus stamp.
- `counts` — movement count per genre (inline comments mark those below the 16-movement floor,
  which are omitted from `lengths`).
- `lengths` — `genre -> [bars, cumulative_prob]` CDF, only for genres at or above the floor.
