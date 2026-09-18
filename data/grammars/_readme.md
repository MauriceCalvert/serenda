# grammars

**Promoted, corpus-stamped grammars that composition reads at plan time** — as opposed to the
mined artefacts under `data/mined/<slice>/`, which are analysis output. Promotion (copying a
mined file here) is a separate, deliberate act: re-mining a file here moves the corresponding
decision for *every* piece, so each file re-asserts its own published statistics at load and
rejects a re-mine against a different population rather than adopting it silently.

Two files sit at this root; two subfolders hold their own stacks.

## Map

- **`device_schedule/`** — the live device-schedule grammars, figure-realisation recipes and cell
  vocabularies for the schedule Forms (preludes, motion_preludes, inventions). See its `_readme.md`.
- **`cello_prelude/`** — the solo cello prelude's promoted walk, line and style grammar (each with
  its M007 companion), every number a verbatim copy of a `data/mined/cello_preludes/` leaf and
  re-proved by `tests/analysis/cello_prelude_grammar_test.py`. See its `_readme.md`.

## `close_shape.yaml` — the corpus-wide close

The one shared close for every piece: how long the closing gesture runs and what interval sounds
over the dominant bass. Loaded by `close/close_shape.py::parse_close_shape` into a `CloseShape`;
`set(data)` must equal exactly the four keys below (unknown or missing key is a hard error).
Promoted from `data/mined/_corpus/` on 2026-08-06; regenerate with `tools/mine_close_shape.py`.

- `population` — int, the movement count behind `length_cdf` (currently `433`).
  `close_statistics.assert_close_statistics` re-derives the three-cell masses, seven quantiles,
  mean/sd and 1..15 span from the CDF and asserts them against the published header values — the
  file's falsifiability gate (it caught the retired 752-movement population, #0283).
- `corpus` — the corpus stamp (`schema`, `db_label`, `derivations`), parsed by
  `parse_corpus_stamp`. Pins the file to a corpus generation.
- `length_cdf` — list of `[bars, cumulative]` pairs, **strictly ascending in bars**,
  non-decreasing in mass, last cumulative exactly `1.0`. The inverse-CDF the close length is
  drawn from. Over 433 movements.
- `dominant_upper` — list of `[interval_name, mass]` pairs. Every name must be in
  `CLOSE_INTERVALS`, names unique, masses summing to `1` (within tolerance — an unnamed remainder
  would be an interval the draw cannot emit, and a fallback would violate L021). A **separate**
  measurement over the 68 two-voice closes that yielded a nameable interval — its masses are
  shares of *that* population, not of `population`; do not read the two as one number.

## `genre_length.yaml` — per-genre piece length

Per-genre empirical distributions of **total piece bars** from `canonical.db`, corpus-wide (not
per slice). Loaded by `planner/genre_length.py::parse_genre_lengths` into `GenreLengths`;
`draw_debt_body_bars` draws a piece total by inverse-CDF and subtracts the close to get the body.
This is the debt-draw route (S4.3b): a better *input* than the authored `GENRE_BARS_RANGE`, still
a length decided up front, not the R1 output-length conversion. Regenerate with
`tools/mine_genre_length.py`. `set(data)` must equal exactly `{corpus, counts, lengths}`.

- `corpus` — the corpus stamp, as above.
- `counts` — mapping `genre -> int`, the movement count behind each genre. A genre carried in
  `lengths` must have a count `>= HULL_MIN_POPULATION` (16); genres below the floor are listed
  here (with a `# below the floor` comment) but **omitted from `lengths`**, so they take the
  authored route instead.
- `lengths` — mapping `genre -> [[bars, cumulative], ...]`. Each CDF validated exactly like
  `close_shape.length_cdf`: ascending bars, non-decreasing mass, last cumulative `1.0`. A genre
  present here must have a matching `counts` entry. A genre absent from `lengths` draws from
  `GENRE_BARS_RANGE`, and that authored table shrinks entry by entry as this file grows.
