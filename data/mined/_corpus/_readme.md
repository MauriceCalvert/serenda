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
