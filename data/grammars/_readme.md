# grammars

**Promoted, corpus-stamped grammars (and one authored operator ruling, `peer_rhythm_refusals.yaml`)
that composition reads at plan time** — as opposed to the
mined artefacts under `data/mined/<slice>/`, which are analysis output. Promotion (copying a
mined file here) is a separate, deliberate act: re-mining a file here moves the corresponding
decision for *every* piece, so each file re-asserts its own published statistics at load and
rejects a re-mine against a different population rather than adopting it silently.

Three files sit at this root (two promoted grammars and one ruling); four subfolders hold their own stacks: two
promoted (`device_schedule/`, `bowed_prelude/`) and two authored (`cello_prelude/`, `violin_prelude/`).

## Map

- **`device_schedule/`** — the live device-schedule grammars, figure-realisation recipes and cell
  vocabularies for the schedule Forms (preludes, motion_preludes, inventions). See its `_readme.md`.
- **`bowed_prelude/`** — the bowed solo preludes' SHARED harmony, `walk_free.yaml` (the hand-read free walk
  and applied-dominant shares of BWV 1007/1-1009/1), which every `solo_line` genre names as its
  `walk_grammar:`; promoted verbatim from `data/mined/cello_preludes/census.yaml` and re-proved by
  `tests/analysis/bowed_prelude_grammar_test.py`. A change to its tables moves notes of both preludes. See
  its `_readme.md`.
- **`cello_prelude/`** — the solo cello prelude's FRAME and PASSAGE rules, read by the `solo_line` Form's
  passage engine (`docs/Tier3_Design/cello_prelude_passage.md` §7, C1). AUTHORED, like the violin's: every value a
  record holding witnesses from two pieces or a door tagged with its ruling. The weave's promoted walk, line,
  style and form grammars left with the weave (§5.5). See its `_readme.md`.
- **`violin_prelude/`** — the solo violin prelude's FRAME and PASSAGE rules, read by the `solo_line` Form's
  passage engine (`docs/Tier3_Design/violin_prelude.md` §11). AUTHORED: V1 carries no violin-mined number, so
  every value is a record holding witnesses from two pieces or a door tagged with the operator's ruling that
  admitted it (`composition_model/solo_line_frame_records.py`), never a band. See its `_readme.md`.

A solo-line slice declares its population in a `_population.yaml`, which the piece-free valve
(`tests/analysis/solo_line_rules_piece_free_test.py`) reads: no catalogue number of the population may
sit where the composer can read it. Every slice a `solo_line` genre reads -- the one it plans from
(`plan_models:`) and the one its walk follows (`walk_grammar:`) -- must declare one. The instrument is not
restated there: it is the one the genre's consort binds.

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

## `peer_rhythm_refusals.yaml` — figure currencies a dialogue piece may never run in

**Authored, not mined, and not corpus-stamped** — the one file at this root that is a ruling rather
than a promoted measurement. The moving peer of a `spun_dialogue` span is drawn from
`data/mined/_corpus/peer_rhythm.yaml`'s profile for the METRE, whatever the figure runs in
(`docs/Tier3_Design/peer_rhythm_grammar.md` §6, the split ruling). A (figure currency, metre)
listed here is one whose peer the ear refused: `planner.peer_rhythm_table.PeerRhythmTable.serves`
answers no for it, so the cell draw (`planner.peer_rhythm_source.serves_figure`) never gives a
dialogue piece a figure in that currency in that metre, and the peer stamp throws on a span that
slipped past the gate. It governs the figure a span is SEATED with -- its cell and an augmented
liquidation; a one-bar relief breath is exempt (the same day's ruling). It lives here, not beside the artefact, because a re-mine must not be able
to drop a ruling. Loaded with the table by `planner/peer_rhythm_refusals.py::load_peer_refusals`;
`set(data)` must equal exactly `{refusals}`.

- `refusals` — a list; each entry carries exactly `{currency, metre, ruled, reason}`. `currency`
  must be a `common.figure_currency.FIGURE_CURRENCIES` value and `reason` non-blank. Each entry
  must name a metre the mined table profiles: a refusal in a metre no dialogue piece is composed
  in refuses nothing, is STALE and throws, so a re-mine that drops the metre forces the entry to be
  deleted rather than forgotten. A pair may be refused once.

One entry today: **8ths in 3/8** (operator ruling 2026-09-23), after prelude 15's peer struck with
its running-8th figure in 15 of 29 bars. Bach's own 3/8 8th-figure bars (100, 74 of them from BWV
848/777/830) average two textures, and even that profile left the peer in lockstep in 52% of bars
against Bach's 13%.
