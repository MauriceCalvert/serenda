# mined/_corpus

**Cross-slice mined tables.** The sibling `data/mined/<slice>/` folders each hold one
genre-coherent slice's grammar (documented by `data/mined/_readme.md`, which governs those and
is not repeated here). This `_corpus/` folder is different: it holds mined tables that are
**corpus-wide, not tied to one slice** — each is measured over a population that spans the
canonical corpus (or a texture-defined subset of it), and each is regenerable by its own
`tools/mine_*.py` script. Every file carries a `corpus:`/`meta.corpus` stamp (schema, db
label, `derivations`) so a stale artefact read against a later corpus is caught.

These are **staged** mine outputs. Two of the four are read live straight from here (a
deliberate choice — the engine reads what was actually mined, not a promoted copy nobody
compared against); the other two have their live loader pointed at `data/grammars/`, and the
`_corpus` copy is the staging output awaiting a separate, considered promotion.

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
